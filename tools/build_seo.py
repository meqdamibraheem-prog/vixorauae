#!/usr/bin/env python3
"""Builds SEO files from store/products.json:
- store/p/<code>/index.html : one shareable, indexable page per product
- store/feed.xml            : Google Merchant Center product feed (prices incl. VAT)
- sitemap.xml, robots.txt
Run from the repo root: python3 tools/build_seo.py  (also runs automatically on GitHub)."""
import json, html, os, shutil
from datetime import datetime, timezone

SITE = "https://www.vixorauae.com"
WA = "971501471644"
D = json.load(open("store/products.json", encoding="utf-8"))
VAT = D.get("vat", 0.05)
offer = D.get("offer") or {}
ends = offer.get("ends")
now = datetime.now(timezone.utc)
offer_on = bool(ends) and now < datetime.fromisoformat(ends)
cats = {c["k"]: c for c in D["cats"]}
items = [i for i in D["items"] if not i.get("x")]
e = html.escape

def money(v):
    return f"{v:,.0f}" if float(v).is_integer() else f"{v:,.2f}"

def inc(v):
    return round(v * (1 + VAT), 2)

PAGE = """<!DOCTYPE html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{na} | {c} | متجر فيكسورا</title>
<meta name="description" content="{na} ({ne}) – {dim}السعر {now} AED شامل الضريبة. توصيل وتركيب في كل الإمارات من فيكسورا.">
<link rel="canonical" href="{url}"><link rel="icon" type="image/png" href="/logo-icon.png">
<meta property="og:type" content="product"><meta property="og:title" content="{na} – {now} AED">
<meta property="og:description" content="{ne} · {c} · Vixora UAE"><meta property="og:image" content="{img}"><meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{ld}</script>
<style>
body{{margin:0;font-family:"IBM Plex Sans Arabic",system-ui,sans-serif;color:#2A1550;background:#F3EEFC}}
.w{{max-width:980px;margin:0 auto;padding:16px}}header{{display:flex;justify-content:space-between;align-items:center;padding:8px 0}}
header a{{font-weight:700;color:#7B3FE4;text-decoration:none}}.card{{background:#fff;border-radius:18px;display:grid;grid-template-columns:1fr 1fr;gap:24px;padding:20px}}
img{{width:100%;border-radius:14px;background:#F4F1F8}}h1{{font-size:24px;margin:4px 0}}.en{{color:#4A3A66;margin:0 0 8px}}
.m{{color:#4A3A66;font-size:14px}}.p{{font-size:30px;font-weight:700;margin:14px 0 2px}}.p s{{font-size:17px;color:#8a7fa0;font-weight:400;margin-inline-start:8px}}
.b{{display:block;text-align:center;padding:14px;border-radius:12px;font-weight:700;text-decoration:none;margin-top:12px}}.v{{background:#7B3FE4;color:#fff}}.g{{background:#1FA855;color:#fff}}
ul{{padding-inline-start:18px;font-size:14px;color:#4A3A66}}@media(max-width:700px){{.card{{grid-template-columns:1fr}}}}
</style></head><body><div class="w">
<header><a href="/store/">← متجر فيكسورا</a><a href="/store/#c-{k}">{cat}</a></header>
<div class="card"><img src="{img}" alt="{na}" width="800" height="800">
<div><h1>{na}</h1><p class="en" lang="en" dir="ltr">{ne}</p>
<div class="m">{c}{dimline}</div>
<div class="p" dir="ltr" style="text-align:right" id="pr">{now} AED{strike}</div><div class="m">شامل ضريبة القيمة المضافة 5%</div>
<a class="b v" href="/store/#p-{c}">اطلب من المتجر / Order in store</a>
<a class="b g" href="https://wa.me/{wa}?text={wamsg}" rel="noopener">اسأل على واتساب / Ask on WhatsApp</a>
<ul><li>توصيل وتركيب في كل الإمارات</li><li>توصيل مجاني للطلبات من AED {free_inc}</li><li>دفع آمن بالبطاقة أو Apple Pay</li></ul>
</div></div></div>
<script>/* offer ended before this page was rebuilt: show the regular price */
(function(){{var E="{ends}";if(E&&Date.now()>new Date(E).getTime()){{document.getElementById("pr").textContent="{reg} AED"}}}})();</script>
</body></html>
"""

from urllib.parse import quote
from PIL import Image

def gimg(c):
    """800x800 white square copy for Google (min size rules); store images stay untouched."""
    src, dst = f"store/img/{c}.jpg", f"store/img/g/{c}.jpg"
    if os.path.exists(src) and (not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src)):
        os.makedirs("store/img/g", exist_ok=True)
        im = Image.open(src).convert("RGB"); im.thumbnail((10000, 10000))
        k = 740 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        bg = Image.new("RGB", (800, 800), "white"); bg.paste(im, ((800 - im.width) // 2, (800 - im.height) // 2))
        bg.save(dst, quality=88)
    return f"{SITE}/{dst}"

shutil.rmtree("store/p", ignore_errors=True)
urls = [f"{SITE}/", f"{SITE}/store/", f"{SITE}/store/policies/"]
feed = []
for it in items:
    c = it["c"]; k = it["k"]
    url = f"{SITE}/store/p/{c}/"
    img = gimg(c)
    now_p = it["o"] if offer_on else it["r"]
    cat = cats.get(k, {}).get("ar", k); cat_en = cats.get(k, {}).get("en", k)
    dim = it.get("d") or ""
    ld = {
        "@context": "https://schema.org", "@type": "Product", "name": it["ne"],
        "alternateName": it["na"], "sku": c, "image": img, "category": cat_en,
        "brand": {"@type": "Brand", "name": "Vixora"},
        "description": f"{it['ne']}{' – ' + dim if dim else ''}. Delivered and installed across the UAE.",
        "offers": {"@type": "Offer", "url": url, "priceCurrency": "AED", "price": inc(now_p),
                   "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
                   "seller": {"@type": "Organization", "name": "Vixora UAE"}},
    }
    if offer_on:
        ld["offers"]["priceValidUntil"] = ends[:10]
    os.makedirs(f"store/p/{c}", exist_ok=True)
    open(f"store/p/{c}/index.html", "w", encoding="utf-8").write(PAGE.format(
        na=e(it["na"]), ne=e(it["ne"]), c=c, k=k, cat=e(cat), url=url, img=img,
        dim=e(f"المقاس {dim}. ") if dim else "", dimline=e(f" · {dim}") if dim else "",
        now=money(inc(now_p)), reg=money(inc(it["r"])), free_inc=f"{round(D.get('free_over',3500)*(1+VAT)):,}",
        strike=f"<s>{money(inc(it['r']))}</s>" if offer_on and it["o"] < it["r"] else "",
        ends=ends if offer_on else "", wa=WA,
        wamsg=quote(f"Hello Vixora, I'm interested in {c} – {it['ne']}"),
        ld=json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")))
    urls.append(url)
    sale = ""
    if offer_on and it["o"] < it["r"]:
        sale = (f"<g:sale_price>{inc(it['o']):.2f} AED</g:sale_price>"
                f"<g:sale_price_effective_date>2026-01-01T00:00+04:00/{ends[:19]}+04:00</g:sale_price_effective_date>")
    feed.append(
        f"<item><g:id>{c}</g:id><title>{e(it['ne'])}</title>"
        f"<description>{e(it['ne'] + (' – ' + dim if dim else '') + '. Delivered and installed across the UAE by Vixora.')}</description>"
        f"<link>{url}</link><g:image_link>{img}</g:image_link><g:availability>in_stock</g:availability>"
        f"<g:condition>new</g:condition><g:price>{inc(it['r']):.2f} AED</g:price>{sale}"
        f"<g:brand>Vixora</g:brand><g:mpn>{c}</g:mpn><g:identifier_exists>no</g:identifier_exists>"
        f"<g:product_type>{e(cat_en)}</g:product_type><g:google_product_category>Toys &amp; Games &gt; Toys &gt; Activity Toys</g:google_product_category></item>")

# Hidden (old) products: keep their old links working by sending visitors to the same category
for it in D["items"]:
    if not it.get("x"): continue
    os.makedirs(f"store/p/{it['c']}", exist_ok=True)
    open(f"store/p/{it['c']}/index.html", "w", encoding="utf-8").write(
        f'<!DOCTYPE html><html lang="ar"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
        f'<meta http-equiv="refresh" content="0;url=/store/#c-{it["k"]}"><title>متجر فيكسورا</title></head>'
        f'<body><a href="/store/#c-{it["k"]}">متجر فيكسورا</a></body></html>')

open("store/feed.xml", "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>'
    f"<title>Vixora Store</title><link>{SITE}/store/</link><description>Vixora UAE play equipment</description>"
    + "\n".join(feed) + "</channel></rss>\n")
open("sitemap.xml", "w", encoding="utf-8").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "\n".join(f"<url><loc>{u}</loc></url>" for u in urls) + "\n</urlset>\n")
open("robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"{len(items)} product pages, offer_on={offer_on}")
