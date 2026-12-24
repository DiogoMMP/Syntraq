#!/usr/bin/env python3
"""Save a price comparison, keep its price history and write its page. Standard library only, no network.

  python <plugin>/scripts/compare_page.py save <data.json> [--state DIR]
  python <plugin>/scripts/compare_page.py published <name> <artifact> [--state DIR]
  python <plugin>/scripts/compare_page.py list [--state DIR]

save checks the data, joins it with what was saved before under the same name and writes data.json and
index.html in --state/<name> (--state defaults to ~/.syntraq/compare-products). Nothing is written outside it.

Exit code: 0 ran; 1 the data has problems (one "problem:" line each, nothing written); 2 wrong usage or a
file that can't be read or written.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import tempfile
import unicodedata
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from html import escape
from pathlib import Path
from typing import List, Optional
from urllib.parse import urlsplit

BIDI = re.compile("[\u202a-\u202e\u2066-\u2069]")           # reorder the text around them
UNPRINTABLE = re.compile("[\x00-\x1f\x7f-\x9f\u061c\u200e\u200f\u2028-\u202e\u2066-\u2069]")
NAME = re.compile(r"[a-z0-9-]{1,60}")
RESERVED = re.compile(r"con|prn|aux|nul|com[1-9]|lpt[1-9]")      # names Windows keeps for devices
ARTIFACT = re.compile(r"[A-Za-z0-9-]{1,80}")
FIRST_YEAR = {"month": 12, "year": 1, "once": 1}
CONDITIONS = ("new", "refurbished", "used")
MAX_ITEMS, MAX_HISTORY, MAX_NUMBER = 12, 50, 10 ** 12
MARGIN = timedelta(minutes=5)
STALE = timedelta(hours=6)          # a saved reading copied after this long wasn't read again

# The keys of each object. artifact, saved_at, history and missing are written by this script: they are
# accepted, so that an update can start from the saved data.json, and never taken from it.
DATA_KEYS = {"name", "title", "lang", "kind", "currency", "budget", "condition", "needs", "items", "pick", "others",
             "not_seen", "artifact", "saved_at"}
ITEM_KEYS = {"id", "name", "ean", "ref", "good", "bad", "specs", "sources", "offers"}
OFFER_KEYS = {"shop", "seller", "url", "price", "shipping", "condition", "stock", "delivery", "period", "plan",
              "seen_at", "note", "history", "missing"}


class Refused(Exception):
    """Wrong usage or a file that can't be used: exit code 2."""


def now() -> datetime:
    return datetime.now().astimezone()


def clean(text) -> str:
    return UNPRINTABLE.sub("?", str(text))


def parse_time(text) -> Optional[datetime]:
    """An ISO 8601 time with its offset, or None. Takes the Z and the 7-digit fractions that Python 3.9 doesn't."""
    if not isinstance(text, str):
        return None
    text = re.sub(r"[Zz]$", "+00:00", text.strip())
    text = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), text)
    try:
        found = datetime.fromisoformat(text)
    except ValueError:
        return None
    return found if found.tzinfo else None


def when(text) -> str:
    found = parse_time(text)
    return found.strftime("%Y-%m-%d %H:%M") if found else ""


def is_url(value) -> bool:
    if not (isinstance(value, str) and value.startswith(("https://", "http://"))
            and not any(c.isspace() or unicodedata.category(c).startswith("C") for c in value)):
        return False
    try:
        parts = urlsplit(value)
        return bool(parts.hostname) and "@" not in parts.netloc
    except ValueError:
        return False


def is_name(value) -> bool:
    return isinstance(value, str) and bool(NAME.fullmatch(value)) and not RESERVED.fullmatch(value)


# --- checking the data ---------------------------------------------------------------------------

class Checker:
    def __init__(self):
        self.problems: List[str] = []

    def add(self, path: str, reason: str) -> None:
        self.problems.append(f"{path}: {reason}")

    def object(self, value, path: str, keys) -> bool:
        if not isinstance(value, dict):
            self.add(path or "data", "must be an object")
            return False
        for key in value:
            if key not in keys:
                self.add(f"{path}.{key}" if path else key, "unknown key")
        return True

    def list(self, value: dict, key: str, path: str) -> list:
        found = value.get(key)
        if found is None:
            return []
        if not isinstance(found, list):
            self.add(path, "must be a list")
            return []
        return found

    def text(self, value, path: str, required: bool = False) -> None:
        if value is None or value == "":
            if required:
                self.add(path, "required")
        elif not isinstance(value, str):
            self.add(path, "must be text")
        elif any("\ud800" <= c <= "\udfff" for c in value):
            self.add(path, "has a character that can't be written")
        elif BIDI.search(value):
            self.add(path, "has a character that reorders the text")

    def texts(self, value: dict, path: str, required=(), optional=()) -> None:
        for key in required + optional:
            self.text(value.get(key), f"{path}.{key}" if path else key, key in required)

    def number(self, value, path: str) -> None:
        if value is None:
            return
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            self.add(path, "must be a number")
        elif isinstance(value, float) and not math.isfinite(value):
            self.add(path, "must be a finite number")
        elif not 0 <= value <= MAX_NUMBER:
            self.add(path, f"must be between 0 and {MAX_NUMBER}")

    def one_of(self, value, path: str, allowed) -> None:
        if value is not None and value not in allowed:
            self.add(path, "must be one of " + ", ".join(allowed))

    def url(self, value, path: str) -> None:
        if not value:
            self.add(path, "required")
        elif not is_url(value):
            self.add(path, "must be an http:// or https:// address with a host, without spaces or @")

    def offer(self, offer, path: str, kind: str, moment: datetime) -> None:
        if not self.object(offer, path, OFFER_KEYS):
            return
        self.texts(offer, path, required=("shop",), optional=("seller", "delivery", "plan", "note"))
        self.url(offer.get("url"), f"{path}.url")
        self.number(offer.get("price"), f"{path}.price")
        self.number(offer.get("shipping"), f"{path}.shipping")
        self.one_of(offer.get("condition"), f"{path}.condition", CONDITIONS)
        self.one_of(offer.get("stock"), f"{path}.stock", ("yes", "no"))
        priced = offer.get("price") is not None
        seen = offer.get("seen_at")
        if seen is not None or priced:
            found = parse_time(seen)
            if found is None:
                self.add(f"{path}.seen_at", "required, in ISO 8601 with a time zone")
            elif found > moment + MARGIN:
                self.add(f"{path}.seen_at", "is in the future")
        if not priced and not offer.get("note"):
            self.add(f"{path}.note", "required without a price: say why")
        if kind == "service":
            self.one_of(offer.get("period"), f"{path}.period", tuple(FIRST_YEAR))
            if priced and offer.get("period") is None:
                self.add(f"{path}.period", "required with a price")
        else:
            for key in ("period", "plan"):
                if offer.get(key) is not None:
                    self.add(f"{path}.{key}", "only for a service")


def check(data, now: datetime) -> List[str]:
    """The problems of the data, as "<path>: <reason>"."""
    c = Checker()
    if not c.object(data, "", DATA_KEYS):
        return c.problems
    if not is_name(data.get("name")):
        c.add("name", "must be 1 to 60 of a-z, 0-9 and -, and not a name Windows reserves")
    c.texts(data, "", required=("title",))
    c.one_of(data.get("lang"), "lang", ("pt", "en"))
    c.one_of(data.get("kind"), "kind", ("product", "service"))
    c.one_of(data.get("condition"), "condition", CONDITIONS + ("any",))
    currency = data.get("currency")
    if currency is not None and not (isinstance(currency, str) and re.fullmatch("[A-Z]{3}", currency)):
        c.add("currency", "must be three capital letters")
    c.number(data.get("budget"), "budget")
    for i, need in enumerate(c.list(data, "needs", "needs")):
        c.text(need, f"needs[{i}]", True)

    items = c.list(data, "items", "items")
    if not 1 <= len(items) <= MAX_ITEMS:
        c.add("items", f"must have 1 to {MAX_ITEMS} items")
    ids = set()
    for i, item in enumerate(items):
        path = f"items[{i}]"
        if not c.object(item, path, ITEM_KEYS):
            continue
        c.texts(item, path, required=("id", "name"), optional=("ean", "ref"))
        if isinstance(item.get("id"), str):
            if item["id"] in ids:
                c.add(f"{path}.id", "repeated")
            ids.add(item["id"])
        for key in ("good", "bad"):
            for j, text in enumerate(c.list(item, key, f"{path}.{key}")):
                c.text(text, f"{path}.{key}[{j}]", True)
        specs = item.get("specs")
        if specs is not None and not isinstance(specs, dict):
            c.add(f"{path}.specs", "must be an object")
        elif specs:
            for key, value in specs.items():
                c.text(key, f"{path}.specs", True)
                c.text(value, f"{path}.specs.{key}", True)
        for j, source in enumerate(c.list(item, "sources", f"{path}.sources")):
            at = f"{path}.sources[{j}]"
            if c.object(source, at, {"title", "url"}):
                c.text(source.get("title"), f"{at}.title")
                c.url(source.get("url"), f"{at}.url")
        if not isinstance(item.get("offers"), list):
            c.add(f"{path}.offers", "required, a list")
            continue
        keys = set()
        for j, offer in enumerate(item["offers"]):
            at = f"{path}.offers[{j}]"
            c.offer(offer, at, data.get("kind") or "product", now)
            if isinstance(offer, dict) and isinstance(offer.get("shop"), str) and all(
                    isinstance(offer.get(k) or "", str) for k in ("seller", "condition", "plan", "period")):
                key = offer_key("", offer)
                if key in keys:
                    c.add(at, "repeats a shop, seller, condition, plan and period of this item")
                keys.add(key)

    def reference(entry, path, extra):
        if c.object(entry, path, {"item", extra}):
            if not isinstance(entry.get("item"), str) or entry["item"] not in ids:
                c.add(f"{path}.item", "no item has this id")
            c.text(entry.get(extra), f"{path}.{extra}")

    if data.get("pick") is not None:
        reference(data["pick"], "pick", "why")
    for i, other in enumerate(c.list(data, "others", "others")):
        reference(other, f"others[{i}]", "when")
    for i, shop in enumerate(c.list(data, "not_seen", "not_seen")):
        if c.object(shop, f"not_seen[{i}]", {"shop", "why"}):
            c.texts(shop, f"not_seen[{i}]", required=("shop",), optional=("why",))
    return c.problems


# --- choosing and comparing ----------------------------------------------------------------------

def amount(value) -> Decimal:
    return Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def total(offer: dict, kind: str) -> Optional[Decimal]:
    """Price plus shipping (unknown counts as 0); for a service, the cost of the first year."""
    if offer.get("price") is None:
        return None
    times = FIRST_YEAR[offer["period"]] if kind == "service" else 1
    return amount(Decimal(str(offer["price"])) * times + Decimal(str(offer.get("shipping") or 0)))


def unknown_shipping(offer: dict, kind: str) -> bool:
    return kind == "product" and offer.get("price") is not None and offer.get("shipping") is None


def eligible(offer: dict, data: dict) -> bool:
    """A price seen now, for a thing that can be had as asked."""
    wanted = data.get("condition") or "new"
    return (offer.get("price") is not None and offer.get("stock") != "no" and not offer.get("missing")
            and (wanted == "any" or (offer.get("condition") or "new") == wanted))


def best(item: dict, data: dict) -> Optional[int]:
    """The index of the best offer: the cheapest one that can be had as asked, known shipping first."""
    kind = data.get("kind") or "product"
    found = [(unknown_shipping(o, kind), total(o, kind), o["shop"].casefold(), i)
             for i, o in enumerate(item["offers"]) if eligible(o, data)]
    return min(found)[3] if found else None


def offer_key(item_id: str, offer: dict) -> tuple:
    parts = (item_id, offer["shop"], offer.get("seller") or offer["shop"], offer.get("condition") or "new",
             offer.get("plan") or "", offer.get("period") or "")
    return tuple(p.casefold() for p in parts)


def instant(text):
    """A time to compare readings by, whatever zone it was written in."""
    return parse_time(text) or text


def merge(old: dict, new: dict, moment: Optional[datetime] = None) -> dict:
    """The new data with the history of each offer and the old offers that didn't come this time."""
    moment = moment or now()
    # prices in another currency, or of another kind of thing, can't be compared with these
    comparable = all((old.get(key) or default) == (new.get(key) or default)
                     for key, default in (("currency", "EUR"), ("kind", "product")))
    before = {item["id"]: item["offers"] for item in old.get("items", [])}
    # plan and period don't match across kinds: then shop, seller and condition identify a reading
    parts = None if comparable else 4
    result = {k: v for k, v in new.items() if k not in ("artifact", "saved_at")}
    result["items"] = []
    for item in new["items"]:
        earlier = {}
        readings = set()
        for offer in before.get(item["id"], []):
            earlier.setdefault(offer_key(item["id"], offer), offer)
            readings.add((offer_key(item["id"], offer)[:parts], parse_time(offer.get("seen_at"))))
        offers, seen = [], set()
        for offer in item["offers"]:
            key = offer_key(item["id"], offer)
            last = earlier.get(key) if comparable else None
            read = parse_time(offer.get("seen_at"))
            if read and (key[:parts], read) in readings and (offer.get("missing") or moment - read > STALE):
                continue                         # copied from the saved data: it wasn't read again
            offer = {k: v for k, v in offer.items() if k not in ("history", "missing")}
            seen.add(key)
            if last:
                history = list(last.get("history", []))
                if last.get("price") is not None:
                    history.append({"price": last["price"], "shipping": last.get("shipping"),
                                    "seen_at": last.get("seen_at")})
                unique = {instant(h["seen_at"]): h for h in history
                          if instant(h["seen_at"]) != instant(offer.get("seen_at"))}
                if unique:
                    offer["history"] = list(unique.values())[-MAX_HISTORY:]
            offers.append(offer)
        if comparable:
            offers += [dict(o, missing=True) for o in before.get(item["id"], [])
                       if offer_key(item["id"], o) not in seen]
        result["items"].append(dict(item, offers=offers))
    if old.get("artifact"):
        result["artifact"] = old["artifact"]
    return result


def change(offer: dict) -> Optional[Decimal]:
    """The difference to the price of the time before."""
    if offer.get("price") is None or not offer.get("history"):
        return None
    return amount(offer["price"]) - amount(offer["history"][-1]["price"])


def money(value, currency: str, lang: str) -> str:
    value = amount(value)
    number = f"{value:,.2f}"
    if lang == "pt":
        if abs(value) < 10000:                   # Portuguese groups from five digits on
            number = number.replace(",", "")
        number = number.replace(",", "\u00a0").replace(".", ",")
    if currency != "EUR":
        return f"{number} {currency}"
    return f"{number} €" if lang == "pt" else f"€{number}"


# --- the page ------------------------------------------------------------------------------------

TEXT = {
    "pt": {
        "budget": "Orçamento: {0}", "see": "Ver na {0}", "seen_once": "Preços vistos a {0}, às {1}.",
        "seen_day": "Preços vistos a {0}, entre as {1} e as {2}.", "seen_days": "Preços vistos entre {0} e {1}.",
        "changed": "Podem já ter mudado.", "over": "acima do orçamento em {0}", "models": "Os modelos", "options": "As opções",
        "shops": "Preço em cada loja", "about": "A favor e contra", "sources": "Fontes", "specs": "Características",
        "not_seen": "Não vi:", "no_price": "sem preço visto", "no_offers": "Sem ofertas.",
        "unknown": "portes por confirmar", "free": "portes grátis", "shipping": "{0} de portes",
        "first_year": "no primeiro ano", "first_year_cost": "custo do primeiro ano", "seller": "vendido por",
        "best": "Melhor preço", "pick": "Escolha", "plus": "+ portes", "lowest": "o mais baixo", "missing": "não vista desta vez", "down": "desceu {0}",
        "up": "subiu {0}", "no_stock": "esgotado", "unstated": "estado não indicado", "new": "novo",
        "refurbished": "recondicionado", "used": "usado", "month": "/ mês", "year": "/ ano", "once": "uma vez",
        "months": None,
    },
    "en": {
        "budget": "Budget: {0}", "see": "See at {0}", "seen_once": "Prices seen on {0}, at {1}.",
        "seen_day": "Prices seen on {0}, between {1} and {2}.", "seen_days": "Prices seen between {0} and {1}.",
        "changed": "They may have changed.", "over": "{0} over budget", "models": "The models", "options": "The options",
        "shops": "Price at each shop", "about": "For and against", "sources": "Sources", "specs": "Features",
        "not_seen": "Not seen:", "no_price": "no price seen", "no_offers": "No offers.",
        "unknown": "shipping to confirm", "free": "free shipping", "shipping": "{0} shipping",
        "first_year": "in the first year", "first_year_cost": "first-year cost", "seller": "sold by",
        "best": "Best price", "pick": "Pick", "plus": "+ shipping", "lowest": "the lowest", "missing": "not seen this time", "down": "down {0}",
        "up": "up {0}", "no_stock": "sold out", "unstated": "condition not stated", "new": "new",
        "refurbished": "refurbished", "used": "used", "month": "/ month", "year": "/ year", "once": "once",
        "months": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec",       # not the locale's
    },
}

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#06222e);--ink:light-dark(#06222e,#e8f6fb);
--soft:light-dark(#486570,#9dbac6);--line:light-dark(#cfe0e7,#1d4252);--accent:light-dark(#0b6285,#7ad3f2);
--field:light-dark(#0b5f80,#0d5573);--sky:light-dark(#dff1f7,#0b3040);--ok:light-dark(#0b6b4f,#7fdcbb)}
:root[data-theme="light"]{color-scheme:light}
:root[data-theme="dark"]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);overflow-wrap:anywhere;
font:16px/1.5 "Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,sans-serif}
.band{padding:clamp(32px,5vw,64px) max(5vw,16px)}
.band>*{max-width:1120px;margin-inline:auto}
h1,h2,h3,p,ul{margin:0}
ul{padding:0;list-style:none}
a{color:var(--accent);text-underline-offset:3px}
a:focus-visible{outline:3px solid currentColor;outline-offset:3px}
small{display:block;color:var(--soft);font-size:14px}
h1{font-size:clamp(32px,5vw,50px);line-height:1.06;letter-spacing:-.02em;text-wrap:balance}
h2{font-size:clamp(24px,3vw,32px);line-height:1.15;letter-spacing:-.01em;margin-bottom:20px}
.hero{background:var(--field);color:#fff;overflow:hidden}
.hero>div{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:clamp(24px,5vw,72px);align-items:center}
.hero>div.solo{display:block}
.needs{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}
.needs li{border:1px solid #ffffff80;border-radius:999px;padding:3px 12px;font-size:14px}
.model-name{font-size:20px;font-weight:700;margin-top:18px}
.why{font-size:18px;max-width:34em;margin-top:18px}
.go{display:inline-block;background:#fff;color:#0b5f80;font-weight:700;text-decoration:none;padding:12px 22px;
border-radius:999px;margin-top:26px}
.hero small{color:#d5eef7}
.seen{margin-top:18px}
.tag{position:relative;justify-self:center;width:min(100%,340px);padding-top:56px;transform:rotate(3deg);
filter:drop-shadow(10px 14px 0 #00000038)}
.tag svg{position:absolute;top:-42px;left:50%;width:150px;height:130px;margin-left:-20px;overflow:visible}
.card{background:#fff;color:#06222e;padding:74px 26px 28px;text-align:center;
clip-path:polygon(22% 0,78% 0,100% 58px,100% 100%,0 100%,0 58px)}
.card::before{content:"";position:absolute;top:74px;left:50%;width:26px;height:26px;margin-left:-13px;
border-radius:50%;background:var(--field);box-shadow:0 0 0 6px #ffcf40}
.card b{display:block;line-height:1;letter-spacing:-.04em;color:#0b5f80;margin:10px 0 12px}
.nw{white-space:nowrap}
.plus{display:inline-block;font-size:max(14px,.45em);letter-spacing:0}
.card p{font-weight:600}
.card small,.hero .card small{color:#486570}
.card mark{color:#06222e;border-color:#0b5f80}
mark{background:none;color:inherit;border:1px solid var(--accent);border-radius:6px;padding:0 6px;font-weight:600;
display:inline-block;max-width:100%}
.offer{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1.3fr) minmax(8.5em,auto) 7.5em;gap:16px;
align-items:center;padding:16px;border-top:1px solid var(--line)}
.who>a{font-weight:700;font-size:18px}
.offer.best{background:var(--sky);border:0;border-radius:14px}
.offer.best+.offer{border-top:0}
.offer.gone,.offer.none{color:var(--soft)}
.cost{text-align:right}
.cost strong{display:block;font-size:22px}
.best .cost strong{color:var(--accent);font-size:26px}
.none .cost strong{font-size:16px}
.cost .plus{display:block}
time{color:var(--soft);font-size:14px;text-align:right}
.pill{display:inline-block;margin-left:10px;background:#ffcf40;color:#06222e;font-size:13px;font-weight:700;
border-radius:999px;padding:2px 10px;vertical-align:2px}
.shops h3{margin:28px 0 8px}
.miss{margin-top:22px}
.sky{background:var(--sky)}
.models>div,.about>div.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:18px}
.model{background:var(--bg);border-radius:18px;padding:24px}
.model.top{outline:3px solid var(--accent)}
.model h3{font-size:18px;line-height:1.25}
.sum{font-size:clamp(28px,4vw,36px);font-weight:700;letter-spacing:-.03em;margin:8px 0}
.top .sum{color:var(--accent)}
.bar{height:10px;border-radius:9px;background:var(--line);overflow:hidden}
.bar i{display:block;height:100%;background:var(--soft);border-radius:9px}
.top .bar i{background:var(--accent)}
.at{color:var(--soft);margin:8px 0 14px}
.good li::before{content:"+ ";font-weight:700;color:var(--ok)}
.bad li::before{content:"\\2212  ";font-weight:700;color:var(--soft)}
.sources,.when{margin-top:14px}
.scroll{overflow-x:auto}
table{border-collapse:collapse;width:100%}
th,td{text-align:left;vertical-align:top;padding:10px 12px;border-bottom:1px solid var(--line);min-width:7em;
overflow-wrap:normal}
@media(max-width:720px){
.hero>div{grid-template-columns:minmax(0,1fr)}
.tag{margin-top:34px;width:min(100%,300px)}
.offer{grid-template-columns:minmax(0,1fr) auto;gap:4px 14px;padding:16px 12px}
.who{grid-row:1;grid-column:1}
.cost{grid-row:1;grid-column:2}
.how{grid-row:2;grid-column:1}
.offer time{grid-row:2;grid-column:2;align-self:end}
.pill{margin:0 0 0 6px}
}
"""

SEARCH = ("A private page that compares a few products or services: a recommendation, prices per shop with the time "
          "each was seen, price changes, features and sources. Also known as a price comparison or buying guide.")

# the string of the price tag: fixed text, it loads nothing
STRING = ('<svg viewBox="0 0 150 130" aria-hidden="true"><path d="M20 128C6 84 40 60 74 48S140 20 150-30" fill="none" '
          'stroke="#dff1f7" stroke-width="4" stroke-linecap="round"/></svg>')


def esc(text) -> str:
    return escape(str(text), quote=True)


def link(url: str, text: str, css: str = "") -> str:
    if not is_url(url):
        return esc(text)
    attribute = f' class="{css}"' if css else ""
    return f'<a{attribute} href="{esc(url)}" rel="noopener noreferrer">{esc(text)}</a>'


def capital(text: str) -> str:
    return text[:1].upper() + text[1:]


def band(name: str, content: str, title: str = "", extra: str = "") -> str:
    heading = f"<h2>{esc(title)}</h2>" if title else ""
    css = f"band {name} {extra}".strip()
    return f'<section class="{css}">{heading}{content}</section>'


class Page:
    def __init__(self, data: dict):
        self.data = data
        self.lang = data.get("lang") or "pt"
        self.kind = data.get("kind") or "product"
        self.currency = data.get("currency") or "EUR"
        self.wanted = data.get("condition") or "new"
        self.text = TEXT[self.lang]
        self.items = data["items"]
        self.saved = parse_time(data.get("saved_at")) or now()

    def money(self, value) -> str:
        return esc(money(value, self.currency, self.lang))

    def day(self, moment: datetime) -> str:
        """24/12 or 24 Dec, with the year when it isn't the year of the save."""
        other = moment.year != self.saved.year
        if self.text["months"]:
            found = f"{moment.day} {self.text['months'].split()[moment.month - 1]}"
            return f"{found} {moment.year}" if other else found
        return f"{moment:%d/%m}/{moment.year}" if other else f"{moment:%d/%m}"

    def moment(self, text) -> str:
        found = parse_time(text)
        return f"{self.day(found)}, {found:%H:%M}" if found else ""

    def chosen(self, item: dict):
        """The best offer of an item and its total, or (None, None)."""
        index = best(item, self.data)
        if index is None:
            return None, None
        return item["offers"][index], total(item["offers"][index], self.kind)

    def total_text(self, offer: dict, value: Decimal) -> str:
        """A total; without its shipping it says so, so it isn't read as the whole price."""
        found = f'<span class="nw">{self.money(value)}</span>'
        return found + f' <span class="plus">{self.text["plus"]}</span>' if unknown_shipping(offer, self.kind) else found

    def condition_note(self, offer: dict) -> str:
        """The condition, when it isn't the one a buyer would take for granted."""
        condition = offer.get("condition")
        if self.kind == "service" or condition == ("new" if self.wanted == "any" else self.wanted):
            return ""
        return capital(self.text[condition or "unstated"])

    def sure(self, item: dict) -> bool:
        """Whether the best offer is certainly the cheapest: unknown shipping can turn that round."""
        index = best(item, self.data)
        if index is None:
            return True
        chosen = item["offers"][index]
        if unknown_shipping(chosen, self.kind):
            return False
        return not any(unknown_shipping(o, self.kind) and eligible(o, self.data)
                       and total(o, self.kind) < total(chosen, self.kind) for o in item["offers"])

    def shipping(self, offer: dict) -> str:
        if unknown_shipping(offer, self.kind):
            return self.text["unknown"]
        if offer.get("shipping"):
            return self.text["shipping"].format(self.money(offer["shipping"]))
        return self.text["free"] if self.kind == "product" else ""

    def difference(self, offer: dict) -> str:
        """What the price did since the time before, or nothing."""
        found = change(offer)
        if not found or offer.get("missing"):
            return ""
        moved = self.text["down" if found < 0 else "up"].format(self.money(abs(found)))
        if self.kind == "service" and offer["period"] != "once":          # the price of a period, not of the year
            moved += f" {self.text[offer['period']]}"
        return moved

    def third_party(self, offer: dict) -> str:
        seller = offer.get("seller") or offer["shop"]
        if seller.casefold() == offer["shop"].casefold():
            return ""
        return f"{self.text['seller']} <mark>{esc(seller)}</mark>"

    def times(self) -> str:
        seen = [parse_time(o["seen_at"]) for item in self.items for o in item["offers"]
                if o.get("price") is not None and not o.get("missing")]
        if not seen:
            return ""
        first, last = min(seen), max(seen)
        if first.date() != last.date():
            line = self.text["seen_days"].format(self.moment(first.isoformat()), self.moment(last.isoformat()))
        elif f"{first:%H:%M}" == f"{last:%H:%M}":
            line = self.text["seen_once"].format(self.day(first), f"{first:%H:%M}")
        else:
            line = self.text["seen_day"].format(self.day(first), f"{first:%H:%M}", f"{last:%H:%M}")
        return f'<small class="seen">{line} {self.text["changed"]}</small>'

    def tag(self, offer: dict, value: Decimal) -> str:
        """The price tag of the recommended offer."""
        size = min(68, 450 // len(money(value, self.currency, self.lang)))       # a long price still fits
        out = [f"<p>{esc(offer['shop'])}</p>"]
        if self.third_party(offer):
            out.append(f"<small>{self.third_party(offer)}</small>")
        if self.kind == "service" and offer.get("plan"):
            out.append(f"<small>{esc(offer['plan'])}</small>")
        out.append(f'<b style="font-size:{size}px">{self.total_text(offer, value)}</b>')
        budget = self.data.get("budget")
        if budget is not None and value > amount(budget):
            out.append(f"<p>{self.text['over'].format(self.money(value - amount(budget)))}</p>")
        if self.kind == "service":
            out.append(f"<p>{capital(self.text['first_year_cost'])}</p>")
        if self.shipping(offer):
            out.append(f"<p>{capital(self.shipping(offer))}</p>")
        if offer.get("delivery"):
            out.append(f"<small>{esc(offer['delivery'])}</small>")
        if self.condition_note(offer):
            out.append(f"<small>{self.condition_note(offer)}</small>")
        return f'<div class="tag"><div class="card">{"".join(out)}</div>{STRING}</div>'

    def hero(self) -> str:
        data, pick = self.data, self.data.get("pick")
        pills = [esc(need) for need in data.get("needs") or []]
        if data.get("budget") is not None:
            pills.append(self.text["budget"].format(self.money(data["budget"])))
        out = [f'<ul class="needs">{"".join(f"<li>{p}</li>" for p in pills)}</ul>'] if pills else []
        out.append(f"<h1>{esc(data['title'])}</h1>")
        tag = ""
        if pick:
            item = next(i for i in self.items if i["id"] == pick["item"])
            offer, value = self.chosen(item)
            if offer is None or len(self.items) > 1:        # otherwise the title already names it
                out.append(f'<p class="model-name">{esc(item["name"])}</p>')
            if pick.get("why"):
                out.append(f'<p class="why">{esc(pick["why"])}</p>')
            if offer is not None:
                tag = self.tag(offer, value)
                out.append(link(offer["url"], self.text["see"].format(offer["shop"]), "go"))
        out.append(self.times())
        css = "" if tag else ' class="solo"'
        return band("hero", f'<div{css}><div>{"".join(out)}</div>{tag}</div>')

    def notes(self, item: dict) -> str:
        """The good and bad points of an item and where they come from."""
        out = [f'<ul class="{key}">{"".join(f"<li>{esc(t)}</li>" for t in item[key])}</ul>'
               for key in ("good", "bad") if item.get(key)]
        if item.get("sources"):
            links = ", ".join(link(s["url"], s.get("title") or s["url"]) for s in item["sources"])
            out.append(f'<p class="sources">{self.text["sources"]}: {links}</p>')
        out += [f'<p class="when">{esc(o["when"])}</p>' for o in self.data.get("others") or []
                if o["item"] == item["id"] and o.get("when")]
        return "".join(out)

    def models(self) -> str:
        if len(self.items) < 2:
            return ""
        found = [(item, *self.chosen(item)) for item in self.items]
        found.sort(key=lambda c: (c[1] is None, c[2] or 0))
        highest = max((c[2] for c in found if c[1] is not None), default=0)
        pick = (self.data.get("pick") or {}).get("item")
        cards = []
        for item, offer, value in found:
            out = [f"<h3>{esc(item['name'])}</h3>"]
            if offer is None:
                out.append(f'<p class="at">{capital(self.text["no_price"])}</p>')
            else:
                width = value / highest * 100 if highest else Decimal(0)
                at = [link(offer["url"], offer["shop"]), self.shipping(offer)]
                if self.kind == "service":
                    at.append(self.text["first_year"])
                at.append(self.difference(offer))
                out.append(f'<p class="sum">{self.total_text(offer, value)}</p><div class="bar"><i style="width:{width:.1f}%">'
                           f'</i></div><p class="at">{", ".join(a for a in at if a)}</p>')
            css = "model top" if item["id"] == pick else "model"
            cards.append(f'<article class="{css}">{"".join(out)}{self.notes(item)}</article>')
        return band("models", f"<div>{''.join(cards)}</div>", self.text["options" if self.kind == "service" else "models"], "sky")

    def row(self, offer: dict, is_best: bool, best_total, lowest, sure: bool) -> str:
        text, service = self.text, self.kind == "service"
        gone, priced = bool(offer.get("missing")), offer.get("price") is not None
        who = [link(offer["url"], offer["shop"])]
        if is_best:
            who.append(f'<span class="pill">{text["best" if sure else "pick"]}</span>')
        if self.third_party(offer):
            who.append(f"<small>{self.third_party(offer)}</small>")
        if service and offer.get("plan"):
            who.append(f"<small>{esc(offer['plan'])}</small>")
        if offer.get("note"):
            who.append(f"<small>{esc(offer['note'])}</small>")
        if gone:
            who.append(f"<small><strong>{capital(text['missing'])}</strong></small>")

        how = []
        if priced and service:
            how.append(f"<span>{self.money(offer['price'])} {text[offer['period']]}</span>")
        if priced and self.shipping(offer):
            how.append(f"<span>{capital(self.shipping(offer))}</span>")
        if offer.get("delivery"):
            how.append(f"<small>{esc(offer['delivery'])}</small>")
        if offer.get("stock") == "no":
            how.append(f"<small>{capital(text['no_stock'])}</small>")
        if priced and self.condition_note(offer):
            how.append(f"<small>{self.condition_note(offer)}</small>")

        cost = []
        if not priced:
            cost.append(f"<strong>{capital(text['no_price'])}</strong>")
        else:
            value = total(offer, self.kind)
            cost.append(f"<strong>{self.total_text(offer, value)}</strong>")
            if service:
                cost.append(f"<small>{text['first_year']}</small>")
            elif offer.get("shipping"):
                cost.append(f"<small>{self.money(offer['price'])} + {self.money(offer['shipping'])}</small>")
            unknown = unknown_shipping(offer, self.kind)
            if is_best and value == lowest and sure:
                cost.append(f"<small>{text['lowest']}</small>")
            elif not is_best and not gone and not unknown and best_total is not None:
                sign = "+" if value >= best_total else "\u2212"
                cost.append(f"<small>{sign}{self.money(abs(value - best_total))}</small>")
            if self.difference(offer):
                cost.append(f"<small>{self.difference(offer)}</small>")

        css = "offer" + (" best" if is_best else " gone" if gone else "" if priced else " none")
        return (f'<li class="{css}"><div class="who">{"".join(who)}</div><div class="how">{"".join(how)}</div>'
                f'<div class="cost">{"".join(cost)}</div><time>{self.moment(offer.get("seen_at")) if priced else ""}'
                f"</time></li>")

    def rows(self, item: dict) -> str:
        """The offers of an item: the best, then known and unknown shipping by total, then what can't be had."""
        index = best(item, self.data)

        def place(numbered):
            i, offer = numbered
            value = total(offer, self.kind)
            group = (0 if i == index else 4 if offer.get("missing") else 5 if value is None
                     else 3 if offer.get("stock") == "no" else 2 if unknown_shipping(offer, self.kind) else 1)
            return group, value or 0, offer["shop"].casefold()

        ordered = sorted(enumerate(item["offers"]), key=place)
        if not ordered:
            return f"<p>{self.text['no_offers']}</p>"
        totals = [total(o, self.kind) for o in item["offers"] if o.get("price") is not None and not o.get("missing")]
        best_total = None if index is None else total(item["offers"][index], self.kind)
        if index is not None and unknown_shipping(item["offers"][index], self.kind):
            best_total = None                               # nothing to measure the others against
        lowest, sure = min(totals, default=None), self.sure(item)
        rows = "".join(self.row(o, i == index, best_total, lowest, sure) for i, o in ordered)
        return f"<ul>{rows}</ul>"

    def not_seen(self) -> str:
        entries = []
        for shop in self.data.get("not_seen") or []:
            why = f": {esc(shop['why'])}" if shop.get("why") else ""
            entries.append(f"<li><strong>{esc(shop['shop'])}</strong>{why}</li>")
        if not entries:
            return ""
        return f'<div class="miss"><p><strong>{self.text["not_seen"]}</strong></p><ul>{"".join(entries)}</ul></div>'

    def features(self) -> str:
        keys = list(dict.fromkeys(key for item in self.items for key in (item.get("specs") or {})))
        if not keys:
            return ""
        head = "".join(f"<th>{esc(item['name'])}</th>" for item in self.items)
        rows = []
        for key in keys:
            values = "".join(f"<td>{esc((item.get('specs') or {}).get(key, '—'))}</td>" for item in self.items)
            rows.append(f"<tr><th>{esc(key)}</th>{values}</tr>")
        return f'<div class="scroll"><table><tr><th></th>{head}</tr>{"".join(rows)}</table></div>'

    def body(self) -> str:
        several = len(self.items) > 1
        groups = "".join((f"<h3>{esc(item['name'])}</h3>" if several else "") + self.rows(item) for item in self.items)
        specs, missed = self.features(), self.not_seen()
        shops = f"<div>{groups}{'' if specs else missed}</div>"
        out = [self.hero(), self.models(), band("shops", shops, self.text["shops"])]
        if not several and self.notes(self.items[0]):
            out.append(band("about", f"<div>{self.notes(self.items[0])}</div>", self.text["about"], "sky"))
        if specs:
            out.append(band("specs", specs + missed, self.text["specs"]))
        return "".join(out)


def page(data: dict) -> str:
    """The whole page: one HTML file that loads nothing."""
    p = Page(data)
    return (f'<!DOCTYPE html>\n<html lang="{p.lang}">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<meta name="claude:search" content="{SEARCH}">\n<title>{esc(data["title"])}</title>\n'
            f"<style>{CSS}</style>\n</head>\n<body>\n<main>{p.body()}</main>\n</body>\n</html>\n")


# --- the commands --------------------------------------------------------------------------------

def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, RecursionError) as e:
        raise Refused(f"cannot read {path}: {e}")


def write(path: Path, content: str) -> None:
    """Replace a file in one step, so that a failure keeps the one that was there."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def read_saved(path: Path) -> dict:
    """A comparison this script saved, checked again: it may have been edited since."""
    data = read_json(path)
    problems = check(data, datetime(9999, 1, 1, tzinfo=timezone.utc))      # the clock may have moved back
    if not problems:
        offers = (offer for item in data["items"] for offer in item["offers"])
        for offer in offers:
            history = offer.get("history", [])
            if not (isinstance(history, list) and all(
                    isinstance(h, dict) and parse_time(h.get("seen_at")) and type(h.get("price")) in (int, float)
                    and math.isfinite(h["price"]) and 0 <= h["price"] <= MAX_NUMBER for h in history)):
                problems = ["history: must be a list of prices with the time each was seen"]
    if problems:
        raise Refused(f"cannot use {path}: {problems[0]}")
    return data


def dump(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def save(args) -> int:
    data = read_json(Path(args.data))
    moment = now()
    problems = check(data, moment)
    if problems:
        for problem in problems:
            print(f"problem: {clean(problem)}")
        return 1
    folder = args.state / data["name"]
    old = read_saved(folder / "data.json") if (folder / "data.json").exists() else {}
    merged = merge(old, data, moment)
    merged["saved_at"] = moment.isoformat(timespec="seconds")
    content = page(merged)
    args.state.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder.mkdir(mode=0o700, exist_ok=True)
    write(folder / "data.json", dump(merged))
    write(folder / "index.html", content)

    print(f"saved: {folder / 'data.json'}")
    print(f"page: {folder / 'index.html'}")
    print(f"artifact: {clean(merged.get('artifact') or '-')}")
    kind, currency, lang = merged.get("kind") or "product", merged.get("currency") or "EUR", merged.get("lang") or "pt"
    changes = []
    for item in merged["items"]:
        index = best(item, merged)
        if index is None:
            print(f"best: {clean(item['id'])} -")
        else:
            offer = item["offers"][index]
            unknown = " (shipping unknown)" if unknown_shipping(offer, kind) else ""
            print(f"best: {clean(item['id'])} {clean(offer['shop'])} {money(total(offer, kind), currency, lang)}{unknown}")
        for offer in item["offers"]:
            if not offer.get("missing") and change(offer):
                changes.append(f"change: {clean(item['id'])} {clean(offer['shop'])} "
                               f"{money(offer['history'][-1]['price'], currency, lang)} -> "
                               f"{money(offer['price'], currency, lang)}")
    for line in changes:
        print(line)
    return 0


def published(args) -> int:
    path = args.state / args.name / "data.json"
    if not is_name(args.name) or not path.exists():
        raise Refused(f"no comparison named {args.name}")
    if not (ARTIFACT.fullmatch(args.artifact)
            or args.artifact.startswith("https://claude.ai/") and is_url(args.artifact)):
        raise Refused("the artifact must be its id or its https://claude.ai/ link")
    data = read_saved(path)
    data["artifact"] = args.artifact
    write(path, dump(data))
    print(f"artifact: {args.artifact}")
    return 0


def list_command(args) -> int:
    found, skipped = [], False
    for path in args.state.glob("*/data.json"):
        if is_name(path.parent.name):
            try:
                data = read_saved(path)
            except (Refused, OSError) as e:
                print(f"warning: {clean(e)}", file=sys.stderr)
                skipped = True
                continue
            found.append((parse_time(data.get("saved_at")), path.parent.name, data))
    if not found and not skipped:
        print("no comparisons yet")
    oldest = datetime.min.replace(tzinfo=timezone.utc)
    for saved, name, data in sorted(found, key=lambda f: (f[0] or oldest, f[1]), reverse=True):
        print("\t".join((name, clean(data.get("title", "")), when(data.get("saved_at")) or "-",
                         clean(data.get("artifact") or "-"))))
    return 0


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        raise Refused(message)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = Parser(prog="compare_page.py", description="Save a price comparison and write its page.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)

    def command(name, run):
        sub = commands.add_parser(name)
        sub.set_defaults(run=run)
        sub.add_argument("--state", type=Path, default=Path.home() / ".syntraq" / "compare-products")
        return sub

    command("save", save).add_argument("data")
    sub = command("published", published)
    sub.add_argument("name")
    sub.add_argument("artifact")
    command("list", list_command)
    try:
        args = parser.parse_args(sys.argv[1:] if argv is None else argv)
        return args.run(args)
    except (Refused, OSError) as e:
        print(f"error: {clean(e)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
