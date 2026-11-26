# One page per bun, for search engines and AI answers: buns/<slug>/index.html, and sitemap.xml.
# The menu is hand-kept (like index.html's hasMenu and llms.txt): edit BUNS when a bun is added, renamed or repriced,
# then run `uv run -q --with pillow python tools/build-bun-pages.py` and commit what it writes.
import html, json, pathlib
from datetime import date
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://alinabun.com"
STORE = "https://store.alinabun.com/"

DOUGH = ["Flour", "Fresh milk", "Milk powder", "Eggs", "Sugar", "Margarine", "Yeast", "Salt"]
BEEF = "Beef: the highest quality beef we can find in Malé"

# slug, name, price (MVR), new, short line, longer story, filling, extra allergens, photos (first = the main one)
BUNS = [
    dict(slug="beef", name="Beef", price=68, new=True,
         short="Seasoned beef inside, under a golden cap of baked cheese.",
         story=["Our newest bun. Soft milk dough wrapped round seasoned beef, then topped with cheese that bakes into a golden, bubbling cap.",
                "We use the highest quality beef we can find in Malé. Nothing less goes in."],
         filling=[BEEF, "Our own seasoning", "Cheese"], contains=[], photos=["beef-plate"]),
    dict(slug="tuna", name="Tuna", price=30,
         short="Savoury, seasoned and properly filled, under a glossy glaze flecked with chilli.",
         story=["Our savoury favourite, Maldivian style: tuna cooked down with potato, curry leaves, ginger, garlic and Scotch bonnet chilli, folded into soft dough and finished with a glossy glaze flecked with chilli.",
                "It has a gentle kick. Properly filled, all the way to the edges."],
         filling=["Tuna", "Potatoes", "Curry leaves", "Ginger and garlic", "Scotch bonnet chilli", "Chilli powder, turmeric and fish curry spices"],
         contains=["fish"], photos=["ixora-tuna", "box-tuna-hand-2", "scene-tuna"]),
    dict(slug="cream", name="Cream", price=30,
         short="Soft and sweet, with a golden swirl baked into the top.",
         story=["Soft and sweet: a smooth cooked cream inside, made with fresh milk and eggs, and a golden swirl baked into the top.",
                "The one to start with if you have a sweet tooth."],
         filling=["Fresh milk", "Eggs", "Sugar", "Corn flour", "Margarine"], contains=[],
         photos=["cream-plate", "flowers-cream", "scene-cream", "cream-top"]),
    dict(slug="sesame", name="Sesame", price=15,
         short="A soft knot of dough, glazed and scattered with sesame.",
         story=["Simple and honest: our milk dough tied into a knot by hand, glazed with egg and scattered with sesame seeds.",
                "Nothing to hide behind, so it's the best way to find out just how soft our buns are."],
         filling=["Sesame seeds on top"], contains=["sesame"],
         photos=["sesame-plate", "sesame-top", "sesame-window", "sesame-sun"]),
    dict(slug="chocolate", name="Chocolate", price=30,
         short="Criss-crossed with chocolate on top, and chocolate all the way through.",
         story=["For chocolate lovers: filled with our own chocolate mousse and criss-crossed with a chocolate lattice on top.",
                "Chocolate in every bite, from the top to the middle."],
         filling=["Fresh milk", "Cocoa powder", "Sugar", "Eggs", "Corn flour", "Margarine"], contains=[],
         photos=["chocolate-plate", "box-chocolate-hand", "chocolate-inside", "scene-chocolate"]),
    dict(slug="cheese-sausage", name="Cheese Sausage", price=40,
         short="A braided bun with sausage and sweetcorn, a creamy drizzle and a pinch of chilli.",
         story=["A braided bun with sausage, sweetcorn and cheese, finished with a creamy drizzle and a pinch of chilli.",
                "Savoury, cheesy and filling: a meal in a bun."],
         filling=["Sausage", "Sweetcorn", "Cheese", "A creamy drizzle", "Chilli"], contains=[], photos=["sausage-tray"]),
    dict(slug="lava-creme-cheese", name="Lava Creme Cheese", price=60,
         short="Break it open and the cream cheese filling flows out.",
         story=["Break it open and the filling flows out like lava: a rich, silky cream cheese and mascarpone cream inside our softest dough.",
                "Only available for pre-order."],
         filling=["Cream cheese", "Mascarpone", "Fresh milk", "Sugar", "Eggs", "Corn flour"], contains=[], photos=["lava-plate"]),
    dict(slug="cheesy-beef-pockets", name="Cheesy Beef Pockets", price=105,
         short="Golden pockets packed with spiced minced beef, peppers and cheese.",
         story=["Golden pockets of soft dough, packed with spiced minced beef, peppers and melted cheese.",
                "We use the highest quality beef we can find in Malé."],
         filling=[BEEF, "Spices", "Peppers", "Cheese"], contains=[], photos=["beef-pockets"]),
]

e = html.escape


def photo(stem, alt, sizes, lazy=True):
    """A <picture> from assets/img/<stem>-{480,960,1600}.avif + the 960 jpg (what tools/build-media.py writes)."""
    img = ROOT / f"assets/img/{stem}-960.jpg"
    w, h = Image.open(img).size
    avif = [f"/assets/img/{stem}-{s}.avif {s if s != 960 else w}w" for s in (480, 960, 1600) if (ROOT / f"assets/img/{stem}-{s}.avif").exists()]
    load = 'loading="lazy" ' if lazy else 'fetchpriority="high" '
    return (f'<picture><source type="image/avif" srcset="{", ".join(avif)}" sizes="{sizes}">'
            f'<img src="/assets/img/{stem}-960.jpg" width="{w}" height="{h}" alt="{e(alt)}" {load}decoding="async"></picture>')


def title(b):
    return f"{b['name']} bun" if "Pockets" not in b["name"] else b["name"]


def page(b):
    url = f"{SITE}/buns/{b['slug']}/"
    t = title(b)
    desc = f"{b['short']} {t} from Alina Bun, MVR {b['price']}: soft buns made by hand in Malé, baked twice a day. Delivered in Malé and Hulhumalé, or pick up."
    allergens = ["wheat (gluten)", "milk", "eggs", *b["contains"]]
    others = [o for o in BUNS if o is not b]
    ld = [{
        "@context": "https://schema.org", "@type": "Product", "name": t, "url": url,
        "description": " ".join([b["short"], *b["story"]]),
        "image": [f"{SITE}/assets/img/{p}-960.jpg" for p in b["photos"]],
        "brand": {"@type": "Brand", "name": "Alina Bun"},
        "category": "Bakery > Buns",
        "offers": {"@type": "Offer", "price": str(b["price"]), "priceCurrency": "MVR", "url": STORE,
                   "availability": "https://schema.org/InStock", "areaServed": "Malé, Maldives",
                   "seller": {"@type": "Bakery", "name": "Alina Bun", "url": f"{SITE}/"}},
    }, {
        "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Alina Bun", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Buns", "item": f"{SITE}/#buns"},
            {"@type": "ListItem", "position": 3, "name": t, "item": url}]},
    ]
    gallery = "".join(f'<figure class="bp-shot">{photo(p, f"{t} from Alina Bun", "(min-width: 900px) 30vw, 46vw")}</figure>' for p in b["photos"][1:])
    li = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    more = "".join(
        f'<a class="bp-card" href="/buns/{o["slug"]}/">{photo(o["photos"][0], "", "160px")}'
        f'<span><b>{e(o["name"])}</b><small>MVR {o["price"]}</small></span></a>' for o in others)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(t)} · MVR {b['price']} · Alina Bun, Malé</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#3B2417">
<link rel="canonical" href="{url}">
<meta property="og:type" content="product">
<meta property="og:site_name" content="Alina Bun">
<meta property="og:title" content="{e(t)} · Alina Bun">
<meta property="og:description" content="{e(b['short'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/img/{b['photos'][0]}-960.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT@0,9..144,400..700,100;1,9..144,400..600,100&family=Inter:wght@400..700&display=swap">
<link rel="stylesheet" href="/brand/tokens.css">
<link rel="stylesheet" href="/assets/site.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="nav is-solid">
  <a class="brand" href="/"><img src="/assets/favicon.svg" alt="" width="30" height="30">Alina Bun</a>
  <nav class="nav-links" aria-label="Sections"><a href="/#buns">The buns</a><a href="/#kitchen">Kitchen</a><a href="/#islands">Islands</a><a href="/#order">How to order</a></nav>
  <a class="btn" href="{STORE}">Order</a>
</header>

<main class="bp">
  <div class="wrap">
    <nav class="bp-crumbs" aria-label="Breadcrumb"><a href="/">Alina Bun</a> <span aria-hidden="true">›</span> <a href="/#buns">Buns</a> <span aria-hidden="true">›</span> <span aria-current="page">{e(b['name'])}</span></nav>
    <article class="bp-top">
      <figure class="bp-hero">{photo(b['photos'][0], f"{t} from Alina Bun in Malé", "(min-width: 900px) 46vw, 100vw", lazy=False)}</figure>
      <div class="bp-copy">
        <p class="eyebrow">Home bakery · Malé, Maldives</p>
        <h1>{e(t)}</h1>
        <p class="bun-meta">{'<span class="chip is-new">New</span>' if b.get('new') else ''}<span class="chip">MVR {b['price']}</span><span class="chip">Baked at 10 AM and 4 PM</span></p>
        <p class="lede">{e(b['short'])}</p>
        {''.join(f'<p class="bp-text">{e(p)}</p>' for p in b['story'])}
        <div class="btn-row"><a class="btn btn-dark" href="{STORE}">Order {e(t.lower() if 'Pockets' not in t else t)} <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></a></div>
      </div>
    </article>

    <section class="bp-grid">
      <div class="bp-box">
        <h2>What's in it</h2>
        <h3>Inside and on top</h3><ul>{li(b['filling'])}</ul>
        <h3>The dough</h3><ul>{li(DOUGH)}</ul>
        <p class="bp-small">Glazed with egg. Contains {', '.join(allergens[:-1])} and {allergens[-1]}. Ask us about allergies before you order.</p>
      </div>
      <div class="bp-box">
        <h2>The softest buns ever</h2>
        <p>We think ours are the softest buns ever, and our boxes say so: <em>softest bun you will ever touch</em>. The secret is a milk dough made with a tangzhong, a little flour cooked into a paste before it goes in. It holds in more moisture, so every bun stays pillowy and pulls apart in feathery strands.</p>
        <p>Every bun is shaped, filled and glazed by hand in our kitchen in Malé, and boxed one by one.</p>
      </div>
      <div class="bp-box">
        <h2>When and how to get it</h2>
        <ul>
          <li>Baked twice a day: the 10 AM batch and the 4 PM batch.</li>
          <li>Pre-order by 6 PM the day before. After that, order the day's extras until they sell out.</li>
          <li>Delivered in Malé, Hulhulé and Hulhumalé, even to your boat. Or pick it up.</li>
          <li>Order on <a href="{STORE}">store.alinabun.com</a> or in <a href="https://t.me/alinabunorderbot">Telegram</a>.</li>
        </ul>
      </div>
    </section>

    {f'<section class="bp-gallery" aria-label="Photos">{gallery}</section>' if gallery else ''}

    <section class="bp-more" aria-labelledby="more-title">
      <h2 id="more-title">More <em>buns.</em></h2>
      <div class="bp-cards">{more}</div>
    </section>
  </div>
</main>

<footer class="footer">
  <div class="wrap">
    <a class="brand" href="/"><img src="/assets/favicon.svg" alt="" width="30" height="30">Alina Bun</a>
    <nav aria-label="Elsewhere">
      <a href="{STORE}">Order online</a>
      <a href="https://www.instagram.com/alina.bun_/">Instagram</a>
      <a href="https://www.tiktok.com/@alina.bun_">TikTok</a>
      <a href="https://www.facebook.com/share/1CqeotLEx9/">Facebook</a>
      <a href="https://links.alinabun.com">All our links</a>
      <a href="/llms.txt">For AI assistants</a>
    </nav>
    <p>© 2026 Alina Bun · Malé, Maldives</p>
  </div>
</footer>
<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "636e1abc38324d4ba79f8f2601f1e036"}}'></script><!-- End Cloudflare Web Analytics -->
</body>
</html>
"""


for b in BUNS:
    out = ROOT / "buns" / b["slug"] / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(b))

today = date.today().isoformat()
urls = [f"  <url><loc>{SITE}/</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>1.0</priority></url>"]
urls += [f"  <url><loc>{SITE}/buns/{b['slug']}/</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>" for b in BUNS]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n")
print("wrote", len(BUNS), "pages")
