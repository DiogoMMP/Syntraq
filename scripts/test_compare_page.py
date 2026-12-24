"""Tests for compare_page.py. Run: python scripts/test_compare_page.py

Everything happens in temporary folders, --state included.
"""
import contextlib
import copy
import io
import json
import re
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "plugins" / "everyday" / "scripts" / "compare_page.py"
sys.path.insert(0, str(SCRIPT.parent))
import compare_page as cp  # noqa: E402

NOW = datetime(2026, 12, 24, 18, 0, tzinfo=timezone.utc)
SEEN = "2026-12-24T16:05:00+00:00"
LATER = "2026-12-24T17:30:00+00:00"


def offer(shop="Worten", price=89.99, shipping=0, **extra):
    o = {"shop": shop, "url": f"https://www.{shop.split()[0].lower()}.pt/rato", "price": price, "seen_at": SEEN}
    if shipping is not None:
        o["shipping"] = shipping
    o.update(extra)
    return o


def no_price(shop="Amazon.es", note="a loja não permite que o agente a abra"):
    return {"shop": shop, "url": "https://www.amazon.es/rato", "price": None, "note": note}


def comparison(offers=None, **extra):
    data = {"name": "ratos", "title": "Ratos até 80 €",
            "items": [{"id": "mx", "name": "Logitech MX", "offers": [offer()] if offers is None else offers}]}
    data.update(extra)
    return data


def service(offers):
    return comparison(offers, kind="service")


def sections(page):
    """The bands of the page by name, in order."""
    return {m.group(1): m.group(2) for m in re.finditer(r'<section class="band (\w+)[^"]*">(.*?)</section>', page, re.S)}


def rows(page):
    """The (classes, content) of each shop row."""
    return re.findall(r'<li class="offer([^"]*)">(.*?)</li>', page)


def text(html):
    """What the reader sees: no tags, single spaces (non-breaking ones kept)."""
    return re.sub(r" +", " ", re.sub(r"<[^>]+>", " ", html)).strip()


def cards(page):
    """The content of each model card, by name."""
    found = re.findall(r'<article class="model[^"]*">(.*?)</article>', page)
    return {re.search("<h3>(.*?)</h3>", card).group(1): card for card in found}


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.state = self.tmp / "state"
        patch = mock.patch.object(cp, "now", return_value=NOW)
        self.clock = patch.start()
        self.addCleanup(patch.stop)

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cp.main([*args, "--state", str(self.state)])
        return code, out.getvalue(), err.getvalue()

    def save(self, data):
        path = self.tmp / "data.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return self.cli("save", str(path))

    def stored(self, name="ratos"):
        return json.loads((self.state / name / "data.json").read_text(encoding="utf-8"))

    def html(self, name="ratos"):
        return (self.state / name / "index.html").read_text(encoding="utf-8")


class Proof(Case):
    def test_price_needs_proof(self):
        def without(key):
            o = offer()
            del o[key]
            return o

        cases = {"url": without("url"), "seen_at": without("seen_at"), "shop": without("shop"),
                 "no timezone": offer(seen_at="2026-12-24T16:05:00"),
                 "future": offer(seen_at="2026-12-24T18:06:00+00:00")}
        for label, bad in cases.items():
            with self.subTest(label):
                code, out, _ = self.save(comparison([bad]))
                self.assertEqual(code, 1)
                self.assertRegex(out, r"(?m)^problem: items\[0\]\.offers\[0\]")
                self.assertFalse((self.state / "ratos").exists())

    def test_times_the_computer_prints(self):
        # date -Iseconds, Get-Date -Format o (7 digits of fraction) and Z, within the 5 minutes of margin
        for stamp in ("2026-12-24T18:04:00+00:00", "2026-12-24T16:05:00.1234567+01:00", "2026-12-24T16:05:00Z"):
            with self.subTest(stamp):
                self.assertEqual(cp.check(comparison([offer(seen_at=stamp)]), NOW), [])

    def test_unknown_keys_and_bad_numbers(self):
        extra = comparison()
        extra["items"][0]["colour"] = "black"
        twice = comparison()
        twice["items"].append(copy.deepcopy(twice["items"][0]))
        cases = {"extra key": extra, "boolean": comparison([offer(price=True)]),
                 "nan": comparison([offer(price=float("nan"))]), "infinite": comparison([offer(shipping=float("inf"))]),
                 "negative": comparison([offer(price=-1)]), "huge": comparison([offer(price=10 ** 400)]),
                 "repeated id": twice, "pick": comparison(pick={"item": "nope"}),
                 "others": comparison(others=[{"item": "nope"}]), "no price, no note": comparison([no_price(note="")]),
                 "service without period": service([offer()]), "period in a product": comparison([offer(period="month")]),
                 "surrogate": comparison(title="\ud800"), "not an object": [1], "no items": comparison(items=[])}
        for label, data in cases.items():
            with self.subTest(label):
                self.assertNotEqual(cp.check(data, NOW), [])
        self.assertEqual(cp.check(comparison(), NOW), [])

    def test_bad_urls(self):
        for url in ("javascript:alert(1)", "data:text/html,x", "file:///c:/x", "https://a.pt/a b", "https://a.pt/\n",
                    "https://a.pt/\x01", "https://", "https:///x", "https://a.pt@evil.pt/x", "https://:80/", "https://[x",
                    "https://a.pt\uff03x/"):
            for data in (comparison([offer(url=url)]),
                         comparison(items=[{"id": "mx", "name": "M", "offers": [], "sources": [{"url": url}]}])):
                with self.subTest(url=url):
                    self.assertEqual(len(cp.check(data, NOW)), 1)

    def test_names_stay_in_the_state_folder(self):
        for name in ("../x", "a/b", "CON", "con", "lpt1", "", "a" * 61, "x\n"):
            with self.subTest(name=name):
                code, out, _ = self.save(comparison(name=name))
                self.assertEqual(code, 1)
                self.assertIn("problem: name:", out)
        self.assertEqual([p.name for p in self.tmp.iterdir()], ["data.json"])

    def test_unreadable_data_is_wrong_usage(self):
        path = self.tmp / "data.json"
        path.write_text("{", encoding="utf-8")
        for args in (("save", str(path)), ("save", str(self.tmp / "none.json")), ("publish",)):
            with self.subTest(args=args):
                code, _, err = self.cli(*args)
                self.assertEqual(code, 2)
                self.assertIn("error: ", err)


class Choice(Case):
    def pick(self, offers, **extra):
        data = comparison(offers, **extra)
        index = cp.best(data["items"][0], data)
        return None if index is None else offers[index]["shop"]

    def test_totals_and_unknown_shipping(self):
        self.assertEqual(cp.total(offer(price=89.99, shipping=6.03), "product"), Decimal("96.02"))
        self.assertEqual(cp.total(offer(price=89.99, shipping=None), "product"), Decimal("89.99"))
        self.assertEqual(cp.total(offer(price=0.125, shipping=0), "product"), Decimal("0.13"))
        self.assertIsNone(cp.total(no_price(), "product"))
        self.save(comparison([offer(shipping=None)]))
        self.assertIn("portes por confirmar", self.html().lower())

    def test_best_offer(self):
        base = offer("Worten", 90)
        cases = {
            "cheapest total": ([base, offer("Darty", 80, 15), offer("Fnac", 85)], {}, "Fnac"),
            "sold out": ([base, offer("Darty", 10, stock="no")], {}, "Worten"),
            "refurbished": ([base, offer("Darty", 10, condition="refurbished")], {}, "Worten"),
            "any condition": ([base, offer("Darty", 10, condition="used")], {"condition": "any"}, "Darty"),
            "refurbished asked": ([base, offer("Darty", 95, condition="refurbished")], {"condition": "refurbished"}, "Darty"),
            "unknown shipping": ([base, offer("Darty", 10, None)], {}, "Worten"),
            "tie": ([base, offer("Darty", 90)], {}, "Darty"),
            "only unknown shipping": ([offer("Worten", 90, None), offer("Darty", 80, None)], {}, "Darty"),
            "none": ([offer("Darty", 10, stock="no"), no_price()], {}, None),
        }
        for label, (offers, extra, expected) in cases.items():
            with self.subTest(label):
                self.assertEqual(self.pick(offers, **extra), expected)

    def test_offer_without_price(self):
        self.assertEqual(self.pick([no_price(), offer("Worten", 500)]), "Worten")
        code, out, _ = self.save(comparison([no_price()]))
        self.assertEqual(code, 0)
        self.assertIn("best: mx -\n", out)
        page = self.html()
        for text in ('href="https://www.amazon.es/rato"', "a loja não permite que o agente a abra", "Sem preço visto"):
            self.assertIn(text, page)

    def test_service_first_year(self):
        monthly, yearly = offer("Render", 10, None, period="month"), offer("Railway", 100, None, period="year")
        self.assertEqual(cp.total(monthly, "service"), Decimal("120.00"))
        self.assertEqual(cp.total(yearly, "service"), Decimal("100.00"))
        self.assertEqual(cp.total(offer(price=30, shipping=5, period="once"), "service"), Decimal("35.00"))
        _, out, _ = self.save(service([monthly, yearly]))
        self.assertIn("best: mx Railway 100,00 €", out)
        page = self.html()
        self.assertIn("120,00 €", page)
        self.assertIn("primeiro ano", page)
        self.assertNotIn("portes por confirmar", page.lower())


class History(Case):
    def test_second_save_keeps_history(self):
        self.save(comparison())
        self.assertEqual(self.cli("published", "ratos", "abc-123")[0], 0)
        second = comparison([offer(price=84.99, seen_at=LATER)])
        _, out, _ = self.save(second)
        self.assertIn("change: mx Worten 89,99 € -> 84,99 €", out)
        self.assertIn("artifact: abc-123\n", out)
        self.assertIn("desceu 5,00 €", self.html())
        self.save(second)
        stored = self.stored()
        self.assertEqual(stored["artifact"], "abc-123")
        self.assertEqual(stored["items"][0]["offers"][0]["history"], [{"price": 89.99, "shipping": 0, "seen_at": SEEN}])
        self.assertIn("desceu 5,00 €", self.html())

    def test_price_going_up_and_history_limit(self):
        for minute in range(60):
            self.save(comparison([offer(price=10 + minute, seen_at=f"2026-12-24T16:{minute:02}:00+00:00")]))
        history = self.stored()["items"][0]["offers"][0]["history"]
        self.assertEqual((len(history), history[-1]["price"]), (50, 68))
        self.assertIn("subiu 1,00 €", self.html())

    def test_offer_not_seen_again(self):
        self.save(comparison([offer("Darty", 50), offer("Worten", 90)]))
        _, out, _ = self.save(comparison([offer("Worten", 90, seen_at=LATER)]))
        self.assertIn("best: mx Worten 90,00 €", out)
        darty = [o for o in self.stored()["items"][0]["offers"] if o["shop"] == "Darty"]
        self.assertEqual([o["missing"] for o in darty], [True])
        self.assertIn("Não vista desta vez", self.html())
        self.assertIn("24/12, 16:05", self.html())

    def test_updating_from_the_saved_file(self):
        # Step 6 starts from the saved data.json, which carries what the script wrote
        self.save(comparison([offer("Darty", 50), offer("Worten", 90)]))
        self.save(comparison([offer("Worten", 90, seen_at=LATER)]))
        code, out, _ = self.save(self.stored())
        self.assertEqual(code, 0, out)
        self.assertIn("best: mx Worten 90,00 €", out)
        self.assertEqual([o.get("missing", False) for o in self.stored()["items"][0]["offers"]], [False, True])

    def test_read_again_with_the_old_mark_left_in(self):
        self.save(comparison([offer("Darty", 50)]))
        self.save(comparison([]))
        data = self.stored()
        data["items"][0]["offers"][0].update(price=45, seen_at=LATER)
        _, out, _ = self.save(data)
        self.assertIn("change: mx Darty 50,00 € -> 45,00 €", out)
        self.assertNotIn("missing", self.stored()["items"][0]["offers"][0])

    def test_failed_save_keeps_the_old_one(self):
        self.save(comparison())
        folder = self.state / "ratos"
        before = (folder / "data.json").read_bytes()
        with mock.patch("os.replace", side_effect=OSError("disk full")):
            code, _, err = self.save(comparison([offer(price=1, seen_at=LATER)]))
        self.assertEqual(code, 2)
        self.assertIn("error: ", err)
        self.assertEqual((folder / "data.json").read_bytes(), before)
        self.assertEqual(sorted(p.name for p in folder.iterdir()), ["data.json", "index.html"])

    def test_list_and_published(self):
        self.assertEqual(self.cli("list")[1], "no comparisons yet\n")
        self.save(comparison())
        self.clock.return_value = NOW + timedelta(hours=1)
        self.save(comparison(name="portateis", title="Portáteis"))
        link = "https://claude.ai/public/artifacts/abc"
        self.assertEqual(self.cli("published", "ratos", link)[0], 0)
        self.assertEqual(self.cli("list")[1].splitlines(),
                         ["portateis\tPortáteis\t2026-12-24 19:00\t-", f"ratos\tRatos até 80 €\t2026-12-24 18:00\t{link}"])
        for name, value, message in (("nada", "abc", "no comparison named nada"), ("../x", "abc", "no comparison named"),
                                     ("ratos", "a b", "artifact"), ("ratos", "https://evil.pt/x", "artifact")):
            with self.subTest(name=name, value=value):
                code, _, err = self.cli("published", name, value)
                self.assertEqual(code, 2)
                self.assertIn(message, err)


class Stale(Case):
    OLD = "2026-12-24T11:59:00+00:00"            # more than 6 hours before NOW
    EDGE = "2026-12-24T12:00:00+00:00"

    def darty(self):
        return [o for o in self.stored()["items"][0]["offers"] if o["shop"] == "Darty"][0]

    def test_an_old_reading_copied_again_was_not_read(self):
        self.clock.return_value = NOW - timedelta(hours=5)
        data = comparison([offer("Darty", 50, seen_at=self.OLD), offer("Worten", 90, seen_at=self.EDGE),
                           no_price()])
        self.save(data)
        self.clock.return_value = NOW
        data["items"][0]["offers"][1]["seen_at"] = LATER
        _, out, _ = self.save(data)
        self.assertIn("best: mx Worten 90,00 €", out)
        self.assertTrue(self.darty()["missing"])
        self.assertNotIn("missing", self.stored()["items"][0]["offers"][1])      # no seen_at: never stale
        self.assertIn("Não vista desta vez", self.html())

    def test_the_same_file_within_the_session_stays(self):
        data = comparison([offer("Darty", 50, seen_at=self.EDGE)])
        for _ in range(2):
            _, out, _ = self.save(data)
        self.assertIn("best: mx Darty 50,00 €", out)
        self.assertNotIn("missing", self.darty())

    def test_old_readings_stay_old_in_another_currency_or_kind(self):
        for label, extra in (("currency", {"currency": "USD"}), ("kind", {"kind": "service"})):
            with self.subTest(label):
                seen = "2026-12-19T12:00:00+00:00"
                self.clock.return_value = datetime(2026, 12, 19, 12, 5, tzinfo=timezone.utc)
                self.save(comparison([offer("Darty", 50, seen_at=seen)], name=label))
                self.clock.return_value = NOW
                copied = offer("Darty", 50, seen_at=seen, **({"period": "month"} if label == "kind" else {}))
                code, out, _ = self.save(comparison([copied], name=label, **extra))
                self.assertEqual(code, 0, out)
                self.assertIn("best: mx -", out)

    def test_one_reading_in_two_time_zones(self):
        self.save(comparison([offer("Darty", 60, seen_at="2026-12-24T15:00:00+00:00")]))
        self.save(comparison([offer("Darty", 50)]))
        self.save(comparison([offer("Darty", 50, seen_at="2026-12-24T17:05:00+01:00")]))
        self.assertEqual([h["price"] for h in self.darty()["history"]], [60])
        # and copied from the saved data with the mark, written in another zone, it is still not read
        self.save(comparison([]))
        _, out, _ = self.save(comparison([offer("Darty", 50, seen_at="2026-12-24T17:05:00+01:00", missing=True)]))
        self.assertIn("best: mx -", out)


class Keys(Case):
    def test_each_offer_keeps_its_own_history(self):
        cases = {"sellers": ("product", [{"seller": "A"}, {"seller": "B"}]),
                 "conditions": ("product", [{"condition": "new"}, {"condition": "used"}]),
                 "plans": ("service", [{"plan": "Free", "period": "month"}, {"plan": "Pro", "period": "month"}]),
                 "periods": ("service", [{"plan": "Pro", "period": "month"}, {"plan": "Pro", "period": "year"}])}
        for label, (kind, pair) in cases.items():
            with self.subTest(label):
                first = [offer("Darty", 10 + i, **extra) for i, extra in enumerate(pair)]
                second = [offer("Darty", 20 + i, seen_at=LATER, **extra) for i, extra in enumerate(pair)]
                for offers in (first, second):
                    code, out, _ = self.save(comparison(offers, name=label, kind=kind))
                    self.assertEqual(code, 0, out)
                stored = self.stored(label)["items"][0]["offers"]
                self.assertEqual([[h["price"] for h in o["history"]] for o in stored], [[10], [11]])

    def test_the_same_offer_twice_is_a_problem(self):
        for label, second in (("same", offer("Darty", 2)), ("case and seller", offer("DARTY", 2, seller="darty",
                                                                                        condition="new"))):
            with self.subTest(label):
                code, out, _ = self.save(comparison([offer("Darty", 1), second]))
                self.assertEqual(code, 1)
                self.assertIn("problem: items[0].offers[1]: repeats", out)

    def test_another_currency_or_kind_starts_again(self):
        first = comparison([offer("Darty", 50), offer("Worten", 90)])
        cases = {"currency": comparison([offer("Darty", 40, seen_at=LATER)], currency="USD"),
                 "kind": service([offer("Darty", 40, None, period="month", seen_at=LATER)])}
        for label, second in cases.items():
            with self.subTest(label):
                self.save(dict(first, name=label))
                self.cli("published", label, "abc")
                code, out, _ = self.save(dict(second, name=label))
                self.assertEqual(code, 0, out)
                self.assertNotIn("change:", out)
                stored = self.stored(label)
                self.assertEqual(stored["artifact"], "abc")
                self.assertEqual([(o["shop"], "history" in o) for o in stored["items"][0]["offers"]], [("Darty", False)])


class Saved(Case):
    def broken(self):
        self.save(comparison())
        good = self.stored()

        def with_offer(**extra):
            data = copy.deepcopy(good)
            data["items"][0]["offers"][0].update(extra)
            return data

        return {"a list": [], "no items": {"name": "ratos", "title": "x"}, "items not objects": dict(good, items=[1]),
                "offer without shop": with_offer(shop=None), "history not a list": with_offer(history=5),
                "history without time": with_offer(history=[{"price": 1}]), "not json": None}

    def test_a_saved_file_with_the_wrong_shape(self):
        path = self.state / "ratos" / "data.json"
        for label, content in self.broken().items():
            text = "{" if content is None else json.dumps(content)
            path.write_text(text, encoding="utf-8")
            for command in (lambda: self.save(comparison()), lambda: self.cli("published", "ratos", "abc")):
                with self.subTest(label):
                    code, _, err = command()
                    self.assertEqual(code, 2)
                    self.assertIn("error: ", err)
                    self.assertIn(str(path), err)
                    self.assertEqual(path.read_text(encoding="utf-8"), text)

    def test_list_skips_what_it_cannot_read(self):
        self.save(comparison())
        (self.state / "avariada").mkdir()
        (self.state / "avariada" / "data.json").write_text("[]", encoding="utf-8")
        code, out, err = self.cli("list")
        self.assertEqual(code, 0)
        self.assertEqual([line.split("\t")[0] for line in out.splitlines()], ["ratos"])
        self.assertRegex(err, r"warning: .*avariada")

    def test_what_the_input_says_the_script_wrote_is_ignored(self):
        history = [{"price": 1, "shipping": 0, "seen_at": SEEN}]
        self.save(comparison([offer(history=history)], artifact="evil", saved_at="1999-01-01T00:00:00+00:00"))
        stored = self.stored()
        self.assertNotIn("artifact", stored)
        self.assertNotIn("history", stored["items"][0]["offers"][0])
        self.assertTrue(stored["saved_at"].startswith("2026-12-24"))

    def test_published_stays_in_the_state_folder(self):
        outside = self.tmp / "x" / "data.json"
        outside.parent.mkdir()
        outside.write_text(json.dumps(comparison()), encoding="utf-8")
        before = outside.read_bytes()
        self.state.mkdir()
        self.assertEqual(self.cli("published", "../x", "abc")[0], 2)
        self.assertEqual(outside.read_bytes(), before)

    def test_newest_first_whatever_the_name(self):
        self.save(comparison(name="alfa"))
        self.clock.return_value = NOW + timedelta(hours=1)
        self.save(comparison(name="beta"))
        self.assertEqual([line.split("\t")[0] for line in self.cli("list")[1].splitlines()], ["beta", "alfa"])
        self.clock.return_value = NOW + timedelta(hours=2)
        self.save(comparison(name="alfa"))
        self.assertEqual([line.split("\t")[0] for line in self.cli("list")[1].splitlines()], ["alfa", "beta"])


class Skill(unittest.TestCase):
    def test_the_examples_in_the_skill_are_accepted(self):
        text = (SCRIPT.parent.parent / "skills" / "compare-products" / "SKILL.md").read_text(encoding="utf-8")
        examples = [json.loads(block) for block in re.findall(r"^```json\n(.*?)^```", text, re.S | re.M)]
        self.assertEqual([e.get("kind") for e in examples], ["product", "service"])
        for example in examples:
            with self.subTest(example["name"]):
                self.assertEqual(cp.check(example, NOW), [])


class Output(Case):
    def test_shipping_unknown_in_the_best_line(self):
        _, out, _ = self.save(comparison([offer(shipping=None)]))
        self.assertIn("best: mx Worten 89,99 € (shipping unknown)\n", out)
        _, out, _ = self.save(comparison([offer(shipping=0)]))
        self.assertIn("best: mx Worten 89,99 €\n", out)

    def test_terminal_output_has_no_control_characters(self):
        bad = "a\x1b[31m\tb"
        data = comparison([offer(shop=bad, url="https://a.pt/x")], title=bad)
        data["items"][0]["id"] = bad
        _, out, _ = self.save(data)
        data["items"][0]["offers"][0].update(price=1, seen_at=LATER)
        out += self.save(data)[1] + self.cli("list")[1].replace("\t", " ")
        out += self.save(comparison(**{bad: 1}))[1]
        self.assertIn("change: a?[31m?b a?[31m?b", out)
        self.assertNotIn("\x1b", out)
        self.assertNotIn("\t", out)


class Page(Case):
    def test_page_escapes_everything(self):
        bad = "<script>\"'"
        item = {"id": bad, "name": bad, "ean": bad, "ref": bad, "good": [bad], "bad": [bad], "specs": {bad: bad},
                "sources": [{"title": bad, "url": "https://a.pt/?q=\"'<script>"}],
                "offers": [offer(shop=bad, seller=bad + "x", delivery=bad, note=bad, url="https://a.pt/\"'<x>"),
                           offer(shop="S", period="month", plan=bad)]}
        del item["offers"][1]["period"], item["offers"][1]["plan"]
        data = comparison(items=[item], title=bad, needs=[bad], pick={"item": bad, "why": bad},
                          others=[{"item": bad, "when": bad}], not_seen=[{"shop": bad, "why": bad}])
        plan = dict(service([offer(period="month", plan=bad)]), pick={"item": "mx"})
        second = dict(item, id="b", name=bad + "2")
        two = dict(data, items=[item, second], others=[{"item": "b", "when": bad}])
        for label, content in (("product", data), ("two models", two), ("service", plan)):
            with self.subTest(label):
                self.assertEqual(cp.check(content, NOW), [])
                page = cp.page(content)
                self.assertNotIn("<script", page)
                self.assertNotIn(bad, page)
                self.assertNotIn("\"'", page)
                self.assertIn("&lt;script&gt;&quot;&#x27;", page)

    def test_bidi_controls_are_a_problem(self):
        for mark in ("\u202a", "\u202e", "\u2066", "\u2069"):
            bad = f"a{mark}b"
            key, note = comparison(), comparison([offer(note=bad)])
            key["items"][0]["specs"] = {bad: "x"}
            for data in (comparison(title=bad), key, note):
                with self.subTest(mark=hex(ord(mark))):
                    self.assertEqual(len(cp.check(data, NOW)), 1)

    def test_search_line_is_the_fixed_text(self):
        page = cp.page(comparison(title="Segredo", budget=4321))
        line = [x for x in page.splitlines() if 'name="claude:search"' in x]
        self.assertEqual(line, ['<meta name="claude:search" content="A private page that compares a few products or '
                                'services: a recommendation, prices per shop with the time each was seen, price changes, '
                                'features and sources. Also known as a price comparison or buying guide.">'])

    def test_unknown_shipping_wherever_a_total_shows(self):
        items = [{"id": "a", "name": "A", "offers": [offer(shipping=None)]},
                 {"id": "b", "name": "B", "offers": [offer(shipping=None)]}]
        parts = sections(cp.page(comparison(items=items, pick={"item": "a"}, others=[{"item": "b"}])))
        self.assertEqual(list(parts), ["hero", "models", "shops"])
        for name, part in parts.items():
            with self.subTest(name):
                self.assertIn("ortes por confirmar", part)
        self.assertEqual(parts["models"].lower().count("portes por confirmar"), 2)

    def test_marks_order_and_times(self):
        dear = {"id": "a", "name": "Caro", "offers": [offer("Worten", 90, seller="Loja X"), offer("Darty", 95)]}
        cheap = {"id": "b", "name": "Barato", "offers": [offer("Fnac", 10, seen_at=LATER)]}
        cheap["offers"].append(offer("Auchan", 1, seen_at="2026-12-20T09:00:00+00:00", missing=True))
        page = cp.page(comparison(items=[dear, cheap], pick={"item": "a"}))
        cards = re.findall(r'<article class="model([^"]*)">(.*?)</article>', page)
        self.assertEqual([(css.strip(), re.search("<h3>(.*?)</h3>", card).group(1)) for css, card in cards],
                         [("", "Barato"), ("top", "Caro")])
        best_rows = [row for css, row in rows(page) if "best" in css]
        self.assertEqual(len(best_rows), 2)
        self.assertIn("Worten", best_rows[0])
        self.assertIn("Melhor preço", best_rows[0])
        self.assertIn("<mark>Loja X</mark>", best_rows[0])
        self.assertEqual(page.count("Melhor preço"), 2)
        self.assertEqual(sum("<mark>" in row for _, row in rows(page)), 1)
        self.assertIn("vendido por <mark>Loja X</mark>", sections(page)["hero"])
        self.assertIn("Preços vistos a 24/12, entre as 16:05 e as 17:30.", page)

    def test_a_service_has_no_condition(self):
        for lang, unstated in (("pt", "estado não indicado"), ("en", "condition not stated")):
            with self.subTest(lang=lang):
                page = cp.page(comparison([offer("Render", 7, None, period="month")], kind="service", lang=lang))
                self.assertNotIn(unstated, page.lower())

    def test_rows_in_order_with_their_differences(self):
        offers = [no_price(), offer("Gone", 1, missing=True), offer("Sold", 2, stock="no"), offer("Unknown2", 60, None),
                  offer("Unknown1", 40, None), offer("Dear", 80, 5), offer("Used", 30, condition="used"),
                  offer("Best", 50, condition="new", history=[{"price": 55, "shipping": 0, "seen_at": SEEN}])]
        found = rows(cp.page(comparison(offers)))
        self.assertEqual([re.search(r">([^<]+)</a>", row).group(1) for _, row in found],
                         ["Best", "Used", "Dear", "Unknown1", "Unknown2", "Sold", "Gone", "Amazon.es"])
        by = {re.search(r">([^<]+)</a>", row).group(1): row for _, row in found}
        self.assertIn("desceu 5,00 €", by["Best"])
        self.assertNotIn("o mais baixo", by["Best"])                 # two that can't be picked cost less
        self.assertIn("80,00 € + 5,00 €", by["Dear"])
        self.assertIn("+35,00 €", by["Dear"])
        self.assertIn("40,00 € + portes", text(by["Unknown1"]))
        self.assertNotIn("\u2212", by["Unknown1"])
        self.assertIn("Usado", by["Used"])
        self.assertNotIn("novo", by["Best"])
        self.assertIn("Esgotado", by["Sold"])
        self.assertIn("Não vista desta vez", by["Gone"])
        self.assertIn("Sem preço visto", by["Amazon.es"])
        self.assertNotIn("estado", by["Amazon.es"])
        alone = rows(cp.page(comparison([offer("A", 1), offer("B", 2)])))
        self.assertIn("o mais baixo", alone[0][1])

    def test_an_unknown_shipping_total_is_not_compared(self):
        for lang, plus, pill, best_pill, lowest, dear in (
                ("pt", "70,00 € + portes", "Escolha", "Melhor preço", "o mais baixo", "+10,00 €"),
                ("en", "€70.00 + shipping", "Pick", "Best price", "the lowest", "+€10.00")):
            with self.subTest(lang, case="the best has unknown shipping"):
                items = [{"id": "a", "name": "A", "offers": [offer("Worten", 70, None), offer("Sold", 90, stock="no")]},
                         {"id": "b", "name": "B", "offers": [offer("Fnac", 100)]}]
                page = cp.page(comparison(items=items, pick={"item": "a"}, lang=lang))
                best_row, sold = rows(page)[0][1], rows(page)[1][1]
                for part in (sections(page)["hero"], cards(page)["A"], best_row):
                    self.assertIn(plus, text(part))
                self.assertIn(f'<span class="pill">{pill}</span>', best_row)
                self.assertNotIn(lowest, best_row)
                self.assertNotRegex(text(sold), "[+\u2212] ?€?20[.,]00")
            with self.subTest(lang, case="a cheaper row has unknown shipping"):
                offers = [offer("Worten", 80), offer("Fnac", 70, None), offer("Darty", 90)]
                found = rows(cp.page(comparison(offers, lang=lang)))
                self.assertIn(f'<span class="pill">{pill}</span>', found[0][1])
                self.assertNotIn(lowest, found[0][1])
                self.assertIn(dear, text(found[1][1]))                  # both totals known: still compared
                self.assertNotIn("\u2212", found[2][1])
            for label, other in (("dearer", offer("Fnac", 85, None)), ("sold out", offer("Fnac", 70, None, stock="no")),
                                 ("not seen", offer("Fnac", 70, None, missing=True)),
                                 ("another condition", offer("Fnac", 70, None, condition="used"))):
                with self.subTest(lang, case=label):
                    found = rows(cp.page(comparison([offer("Worten", 80), other], lang=lang)))
                    self.assertIn(f'<span class="pill">{best_pill}</span>', found[0][1])

    def test_a_service_change_has_its_unit(self):
        before = [{"price": 8, "seen_at": SEEN}]
        for lang, month, year, once in (("pt", "desceu 1,00 € / mês", "desceu 1,00 € / ano", "desceu 1,00 €"),
                                        ("en", "down €1.00 / month", "down €1.00 / year", "down €1.00")):
            for period, expected in (("month", month), ("year", year), ("once", once)):
                with self.subTest(lang, period=period):
                    one = offer("Render", 7, None, period=period, history=before)
                    items = [{"id": "a", "name": "A", "offers": [one]}, {"id": "b", "name": "B", "offers": []}]
                    page = cp.page(comparison(items=items, kind="service", lang=lang))
                    self.assertIn(expected, text(rows(page)[0][1]))
                    self.assertIn(expected, text(cards(page)["A"]))
                    if period == "once":
                        self.assertNotIn(expected + " once", text(page))
                        self.assertNotIn(expected + " uma vez", text(page))

    def test_the_tag_shows_the_condition_as_the_rows_do(self):
        for wanted, extra, expected in (("new", {}, "Estado não indicado"), ("any", {"condition": "used"}, "Usado"),
                                        ("used", {"condition": "used"}, None), ("new", {"condition": "new"}, None),
                                        ("any", {"condition": "new"}, None)):
            with self.subTest(wanted=wanted, **extra):
                page = cp.page(comparison([offer(**extra)], condition=wanted, pick={"item": "mx"}))
                tag = sections(page)["hero"].partition('class="tag"')[2]
                if expected:
                    self.assertIn(expected, tag)
                else:
                    for word in ("Estado", "Usado", "Novo"):
                        self.assertNotIn(word, tag)
        data = service([offer("Render", 7, None, period="month")])
        self.assertNotIn("Estado", sections(cp.page(dict(data, pick={"item": "mx"})))["hero"])

    def test_an_offer_not_seen_shows_no_change_or_difference(self):
        gone = offer("Darty", 40, missing=True, history=[{"price": 45, "shipping": 0, "seen_at": SEEN}])
        row = text(rows(cp.page(comparison([offer("Worten", 50), gone])))[1][1])
        self.assertIn("Não vista desta vez", row)
        for part in ("desceu", "subiu", "\u2212", "+"):
            self.assertNotIn(part, row)

    def test_model_cards_show_the_change_and_no_price(self):
        cheaper = offer("Worten", 50, history=[{"price": 55, "shipping": 0, "seen_at": SEEN}])
        items = [{"id": "a", "name": "A", "offers": [cheaper]}, {"id": "b", "name": "B", "offers": [no_price()]}]
        found = cards(cp.page(comparison(items=items)))
        self.assertIn("desceu 5,00 €", found["A"])
        self.assertIn("Sem preço visto", found["B"])

    def test_a_condition_the_page_did_not_state(self):
        for extra in ({}, {"condition": "any"}, {"condition": "used"}):
            for lang, unstated, new in (("pt", "estado não indicado", "novo"), ("en", "condition not stated", "new")):
                with self.subTest(lang=lang, **extra):
                    page = cp.page(comparison([offer("Worten", 1)], lang=lang, pick={"item": "mx"}, **extra))
                    self.assertIn(unstated, rows(page)[0][1].lower())
                    self.assertNotIn(new, rows(page)[0][1].lower().replace("noopener", ""))
        self.assertEqual(cp.best(comparison()["items"][0], comparison()), 0)       # it still counts as new
        page = cp.page(comparison([offer(condition="new")]))
        self.assertNotIn("estado não indicado", page.lower())

    def test_one_item_has_no_model_cards(self):
        item = {"id": "mx", "name": "Nome Unico", "offers": [offer()], "good": ["leve"], "bad": ["caro"],
                "sources": [{"title": "Fonte", "url": "https://a.pt/x"}]}
        page = cp.page(comparison(items=[item], pick={"item": "mx"}))
        self.assertNotIn("<article", page)
        self.assertNotIn("<h3>", page)
        self.assertEqual(list(sections(page)), ["hero", "shops", "about"])
        for text in ("leve", "caro", "Fonte"):
            self.assertIn(text, sections(page)["about"])
        self.assertEqual(list(sections(cp.page(comparison()))), ["hero", "shops"])

    def test_without_a_pick_or_an_offer_to_pick(self):
        hero = sections(cp.page(comparison()))["hero"]
        self.assertIn("Preços vistos a 24/12, às 16:05.", hero)
        for part in ('class="tag"', 'class="go"', "<svg"):
            self.assertNotIn(part, hero)
        items = [{"id": "a", "name": "Sem Nada", "offers": [no_price()]}]
        hero = sections(cp.page(comparison(items=items, pick={"item": "a", "why": "porque sim"})))["hero"]
        self.assertIn("Sem Nada", hero)
        self.assertIn("porque sim", hero)
        for part in ('class="tag"', 'class="go"', "Preços vistos"):
            self.assertNotIn(part, hero)

    def test_the_tag(self):
        hero = sections(cp.page(comparison([offer(price=12345, delivery="amanhã")], pick={"item": "mx"}, budget=80)))["hero"]
        for text in ('class="tag"', "Ver na Worten", "12\u00a0345,00 €", "Portes grátis", "amanhã",
                     "acima do orçamento em 12\u00a0265,00 €", "Orçamento: 80,00 €"):
            self.assertIn(text, hero)
        data = service([offer("Render", 7, None, period="month", plan="Starter")])
        hero = sections(cp.page(dict(data, pick={"item": "mx"}, lang="en")))["hero"]
        for text in ("See at Render", "€84.00", "Starter", "First-year cost"):
            self.assertIn(text, hero)

    def test_dates(self):
        old = offer("Darty", 1, seen_at="2025-03-05T09:07:00+01:00")
        new = offer("Worten", 2, seen_at="2026-12-24T15:29:00+00:00")
        same = offer("Fnac", 3, seen_at="2026-12-24T15:27:00+00:00")
        for lang, one_day, days, year in (
                ("pt", "Preços vistos a 24/12, entre as 15:27 e as 15:29. Podem já ter mudado.",
                 "Preços vistos entre 05/03/2025, 09:07 e 24/12, 15:29. Podem já ter mudado.", "05/03/2025, 09:07"),
                ("en", "Prices seen on 24 Dec, between 15:27 and 15:29. They may have changed.",
                 "Prices seen between 5 Mar 2025, 09:07 and 24 Dec, 15:29. They may have changed.", "5 Mar 2025, 09:07")):
            with self.subTest(lang):
                self.assertIn(one_day, cp.page(comparison([new, same], lang=lang)))
                page = cp.page(comparison([old, new], lang=lang))
                self.assertIn(days, page)
                self.assertIn(f"<time>{year}</time>", page)
        # the year is left out when it is the year of the save, not today's
        page = cp.page(comparison([old], saved_at="2025-03-05T10:00:00+01:00"))
        self.assertIn("<time>05/03, 09:07</time>", page)

    def test_no_red_or_pink(self):
        page = cp.page(comparison(pick={"item": "mx"})).lower()
        for colour in ("c2185b", "ff6fa5", "8a1145"):
            self.assertNotIn(colour, page)

    def test_a_bad_address_never_becomes_a_link(self):
        for url in ("javascript:alert(1)", "https://a@b.pt/", "https://[x"):
            with self.subTest(url):
                page = cp.page(comparison([offer(url=url)]))
                self.assertNotIn("href=", page)
                self.assertIn("Worten", page)

    def test_page_is_self_contained(self):
        item = {"id": "mx", "name": "MX", "specs": {"Peso": "141 g"}, "offers": [offer()],
                "sources": [{"title": "RTINGS", "url": "https://www.rtings.com/x"}]}
        other = {"id": "lift", "name": "Lift", "offers": [no_price()]}
        data = comparison(items=[item, other], budget=80, needs=["sem fios"], pick={"item": "mx", "why": "bom"},
                          others=[{"item": "lift", "when": "mão pequena"}], not_seen=[{"shop": "Fnac", "why": "CAPTCHA"}])
        for lang, over in (("pt", "acima do orçamento em 9,99 €"), ("en", "€9.99 over budget")):
            with self.subTest(lang):
                page = cp.page(dict(data, lang=lang))
                self.assertTrue(page.startswith("<!DOCTYPE html>"))
                for forbidden in ("src=", "@import", "url(", "<script"):
                    self.assertNotIn(forbidden, page)
                self.assertEqual(set(re.findall(r'href="([^"]*)"', page)),
                                 {"https://www.worten.pt/rato", "https://www.amazon.es/rato", "https://www.rtings.com/x"})
                self.assertEqual(page.count("<a "), page.count('rel="noopener noreferrer"'))
                for text in (over, "141 g", "—", "Fnac", "mão pequena", 'name="claude:search"', "light-dark(",
                             'name="viewport"', "24/12, 16:05" if lang == "pt" else "24 Dec, 16:05"):
                    self.assertIn(text, page)

    def test_money(self):
        for value, currency, lang, expected in (("89.99", "EUR", "pt", "89,99 €"), ("89.99", "EUR", "en", "€89.99"),
                                                ("89.99", "USD", "pt", "89,99 USD"), ("89.99", "USD", "en", "89.99 USD"),
                                                ("1234.5", "EUR", "pt", "1234,50 €"), ("9999.99", "EUR", "pt", "9999,99 €"),
                                                ("12345", "EUR", "pt", "12\u00a0345,00 €"), ("1234567", "USD", "pt", "1\u00a0234\u00a0567,00 USD"),
                                                ("1234.5", "EUR", "en", "€1,234.50"), ("999", "EUR", "en", "€999.00"),
                                                ("12345", "USD", "en", "12,345.00 USD")):
            with self.subTest(currency=currency, lang=lang, value=value):
                self.assertEqual(cp.money(Decimal(value), currency, lang), expected)


if __name__ == "__main__":
    unittest.main()
