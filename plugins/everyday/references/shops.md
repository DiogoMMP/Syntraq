# Shops

The base list of `compare-products`: shops that sell in Portugal. Confirmed on 2026-12-24; shops change, so trust what the page shows today over this table.

## Reading rules

- In technology and home, start with KuantoKusta, to find the variants, the shops and their links; in books, start with the bookshops.
- Read up to 8 shops, the closest to the category of the product; say which ones you did not see and offer to read them.
- A shop outside this list with a clearly lower price on the comparison site may be opened too, and counts towards the 8.
- `site search`: use the search box of the shop's own site.
- `web search`: find the product page with a web search (EAN, part number, the shop's own wording) or through the comparison site's link, and open that page. The shop's search addresses are not for robots: never open them, and when nothing else finds the product, the shop was not seen.
- A page that shows a block is not tried more than twice. A CAPTCHA is never solved by you.
- A price on a comparison site is a lead: it is an offer only when read on the shop's own page.
- Match on the EAN or part number, never on the title.
- Marketplaces: at most two offers per shop, the shop's own and the cheapest from another seller when it beats it or the shop has none.
- A price that needs a customer card, a coupon or financing is not the price: take the price without it, or none when there is none.

## Base list

| Shop | Address | Sells | Finding the product | Mind |
| :--- | :--- | :--- | :--- | :--- |
| KuantoKusta | `www.kuantokusta.pt` | price comparison, everything | `site search` | start here for variants, shops and links; its prices are leads |
| Worten | `www.worten.pt` | technology, home | `web search` | marketplace: check the seller |
| Darty | `www.darty.pt` | technology, home | `site search` | — |
| Fnac | `www.fnac.pt` | technology, books | `site search` | marketplace: check the seller |
| Rádio Popular | `www.radiopopular.pt` | technology, home | `site search` | — |
| Auchan | `www.auchan.pt` | technology, home, supermarket | `web search` | marketplace: check the seller |
| PCDiga | `www.pcdiga.com` | computers | `web search` | the price may not come in the text: look at the screen |
| PcComponentes | `www.pccomponentes.pt` | computers, technology | `site search` | marketplace: check the seller |
| Globaldata | `www.globaldata.pt` | computers | `web search` | confirm the warranty and returns |
| Chip7 | `www.chip7.pt` | computers | `web search` | confirm the warranty and returns |
| Coolmod | `www.coolmod.com` | computers | `site search` | confirm delivery to Portugal |
| Aquário | `www.aquario.pt` | electronics, computers | `web search` | — |
| Castro Electrónica | `www.castroelectronica.pt` | electronics, technology | `site search` | — |
| iServices | `iservices.pt` | phones, refurbished, accessories | `web search` | confirm the warranty and returns |
| Back Market | `www.backmarket.pt` | refurbished | `web search` | only when refurbished is accepted; confirm the warranty and returns |
| Amazon.es | `www.amazon.es` | everything | do not open | link only: its `robots.txt` forbids it |
| Temu | `www.temu.com` | low-cost marketplace | `site search` | only when the user asks for it or accepts it; confirm the brand and certification |
| Wook | `www.wook.pt` | books | `site search` | — |
| Bertrand | `www.bertrand.pt` | books | `site search` | — |
| Decathlon | `www.decathlon.pt` | sports | `web search` | — |
| IKEA | `www.ikea.com/pt/pt/` | furniture, home | `web search` | — |
| Leroy Merlin | `www.leroymerlin.pt` | DIY, home | `web search` | marketplace: check the seller |

## The user's file

`~/.syntraq/compare-products/lojas.md`, when it exists, wins over the table above. It has three sections:

- `## Add` — one shop per line: the shop, its address and what it sells. An added shop is found by `web search`.
- `## Skip` — one shop per line: the shop and why.
- `## Preferences` — one preference per line.

Adding a shop removes it from `## Skip`, and skipping one removes it from `## Add`. The skill changes this file only when the user asks, shows the line it added, and never writes personal data in it.
