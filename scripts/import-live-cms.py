"""Import the Keswick Equine Clinic CMS content from the live site into the repo.

Sources: the Webflow CMS export (client-docs/webflow/*.json, Webflow Data API shape) for field
values, and the saved published pages (client-docs/live/pages/*.html) for the rendered markup, so
rich text and image attributes stay exactly as Webflow publishes them.

Writes:
  src/content/blog/<slug>.md              blog posts (Blog Post Contract), body = live rich text
  src/assets/blog/<slug>.<ext>            post thumbnails
  src/content/blog-categories/<id>.md     categories referenced by posts
  src/content/doctors/<id>.md             doctors referenced as post authors
  src/data/news.json                      News collection (quarterly newsletters), rendered by
                                          src/pages/news/[slug].astro and listed on /blog
Assets used in the markup are downloaded to public/images/site/ (same naming as scripts/port-home.py).

Usage (repo root): python -I scripts/import-live-cms.py
"""
import html as htmlmod, json, os, re, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding="utf-8")
from bs4 import BeautifulSoup

WF = "client-docs/webflow"
LIVE = "client-docs/live/pages"
PHONE_HREF = "tel:+15408323030"  # phoneHref(site): site.ts's callTrackingNumber
SITE_TZ = timezone(timedelta(hours=-7))  # the Webflow site's time zone (US/Arizona, no DST)
CDN = re.compile(r"https://(?:cdn\.prod\.website-files\.com|uploads-ssl\.webflow\.com|assets-global\.website-files\.com)/[^\s\"'<>,]+")
MAP_FILE = "client-docs/live/asset-map.json"
asset_map = json.load(open(MAP_FILE)) if os.path.exists(MAP_FILE) else {}
local = {}


def fetch(url, path):
    if os.path.exists(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    req = urllib.request.Request(url.replace(" ", "%20"), headers={"User-Agent": "Mozilla/5.0"})
    open(path, "wb").write(urllib.request.urlopen(req, timeout=60).read())


def localise(url):
    url = htmlmod.unescape(url)
    if url in local:
        return local[url]
    base = urllib.parse.unquote(url.split("/")[-1].split("?")[0])
    clean = re.sub(r"^[0-9a-f]{24}_", "", base)
    clean = re.sub(r"[^A-Za-z0-9._-]+", "-", clean).strip("-").lower() or "file"
    path = f"public/images/site/{clean}"
    if asset_map.get(path, url) != url:  # same name, different file: keep the Webflow id
        clean = re.sub(r"[^A-Za-z0-9._-]+", "-", base).lower()
        path = f"public/images/site/{clean}"
    try:
        fetch(url, path)
    except Exception as e:  # noqa: BLE001
        print("  ! download failed", url, e)
    asset_map[path] = url
    local[url] = f"/images/site/{clean}"
    return local[url]


def fix_urls(text):
    return CDN.sub(lambda m: localise(m.group(0)), text)


def localise_tree(el):
    for t in [el, *el.find_all(True)]:  # the element itself too (a card <img> is passed in directly)
        for attr in ("src", "srcset", "style", "href"):
            if t.get(attr):
                t[attr] = fix_urls(t[attr])
        if t.get("href", "").startswith("tel:"):
            t["href"] = PHONE_HREF  # every call link dials the one practice number (phoneHref in src/lib/utils/phone.ts)
        if t.get("href", "").startswith("https://www.keswickequineclinic.com"):
            t["href"] = t["href"][len("https://www.keswickequineclinic.com"):] or "/"
    return el


def page(path):
    return BeautifulSoup(open(f"{LIVE}/{path.strip('/').replace('/', '~')}.html", encoding="utf-8").read(), "html.parser")


def site_day(iso):
    """A Webflow timestamp as the calendar day the site shows (site time zone)."""
    return datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(SITE_TZ).date().isoformat()


def yaml_str(s):
    return json.dumps(s or "", ensure_ascii=False)


def load(name):
    return json.load(open(f"{WF}/{name}.json", encoding="utf-8"))


live_items = lambda rows: [r for r in rows if not r.get("isDraft") and not r.get("isArchived")]
doctors = {d["id"]: d for d in load("doctors")}
categories = {c["id"]: c for c in load("categories")}

# ---------- blog posts ----------
used_doctors, used_categories = set(), set()
os.makedirs("src/content/blog", exist_ok=True)
for post in live_items(load("blog")):
    f = post["fieldData"]
    slug = f["slug"]
    soup = page(f"/blog/{slug}")
    body = localise_tree(soup.select_one(".main-wrapper > .generic-section .w-richtext"))
    thumb = (f.get("post-thumbnail-image") or {}).get("url")
    thumb_line = ""
    if thumb:
        ext = os.path.splitext(urllib.parse.urlparse(thumb).path)[1].lower() or ".jpg"
        fetch(thumb, f"src/assets/blog/{slug}{ext}")
        thumb_line = f'postThumbnail: "../../assets/blog/{slug}{ext}"\n'
    author = doctors.get(f.get("author") or "")
    cats = [categories[c]["fieldData"]["slug"] for c in f.get("category") or [] if c in categories]
    if author:
        used_doctors.add(author["id"])
    used_categories.update(c for c in f.get("category") or [] if c in categories)
    # The list shows the publish day (site time zone); the post page binds "date-post", which may be
    # empty: monthLabel "" renders that empty binding exactly like the live page.
    date_post = f.get("date-post")
    lines = [
        "---",
        f"name: {yaml_str(f['name'])}",
        f"pubDate: {site_day(post.get('lastPublished') or post['createdOn'])}",
        f"titleTag: {yaml_str(f.get('title-tag'))}",
        f"metaDescription: {yaml_str(f.get('meta-description'))}",
        f"postSummary: {yaml_str(f.get('post-summary'))}",
    ]
    md = "\n".join(lines) + "\n" + thumb_line
    if author:
        md += f"author: {yaml_str(author['fieldData']['slug'])}\n"
    md += f"category: {json.dumps(cats)}\n"
    if not date_post:
        md += 'monthLabel: ""\n'
    md += "---\n\n" + body.decode_contents() + "\n"
    open(f"src/content/blog/{slug}.md", "w", encoding="utf-8").write(md)
    print("blog", slug)

for cid in used_categories:
    c = categories[cid]["fieldData"]
    os.makedirs("src/content/blog-categories", exist_ok=True)
    open(f"src/content/blog-categories/{c['slug']}.md", "w", encoding="utf-8").write(f"---\nname: {yaml_str(c['name'])}\n---\n")
    print("category", c["slug"])
for did in used_doctors | {d["id"] for d in live_items(load("doctors"))}:
    d = doctors[did]["fieldData"]
    os.makedirs("src/content/doctors", exist_ok=True)
    open(f"src/content/doctors/{d['slug']}.md", "w", encoding="utf-8").write(f"---\nname: {yaml_str(d['name'])}\n---\n")
    print("doctor", d["slug"])

# ---------- news ----------
def og_crop(local_src, slug):
    """A 1200x630 share (Open Graph) image cropped from the item's thumbnail, like BaseLayout makes
    for collection covers: public/images/og/news-<slug>.jpg. The live template publishes none."""
    if not local_src or not local_src.startswith("/images/"):
        return None
    from PIL import Image, ImageOps
    out = f"public/images/og/news-{slug}.jpg"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with Image.open("public" + local_src) as im:
        ImageOps.fit(im.convert("RGB"), (1200, 630), Image.LANCZOS, centering=(0.5, 0.4)).save(out, "JPEG", quality=82, optimize=True)
    return "/" + out[len("public/"):]


list_page = page("/blog")
cards = {a["href"].rstrip("/").split("/")[-1]: a for a in list_page.select('a.blog-post-wrapper[href^="/news/"]')}
news = []
for item in live_items(load("news")):
    f = item["fieldData"]
    slug = f["slug"]
    soup = page(f"/news/{slug}")
    hero = soup.select_one(".blog-post-hero .blog-thumbnail")
    card = cards[slug]
    card_img = localise_tree(card.select_one("img.blog-post-image"))
    news.append({
        "slug": slug,
        "name": f["name"],
        "titleTag": soup.title.get_text() if soup.title else f["name"],
        "metaDescription": (soup.find("meta", attrs={"name": "description"}) or {}).get("content", ""),
        "date": f["date-posted"][:10] if f.get("date-posted") else None,  # a date-only field (UTC midnight): the day as entered
        "dateLabel": card.select_one(".card-content > div").get_text(),
        "summary": f.get("post-summary-2") or "",
        "heroStyle": fix_urls(hero.get("style", "")) if hero else "",
        "cardImage": {k: card_img.get(k) for k in ("src", "srcset", "sizes", "loading") if card_img.get(k)},
        # the post body: Webflow's own rendering of the five content blocks + images (empty ones included)
        "body": localise_tree(soup.select_one(".blog-post-wrapper.max-w")).decode_contents(),
        "ogImage": og_crop(card_img.get("src"), slug),
    })
    print("news", slug)
news.sort(key=lambda n: n["date"] or "", reverse=True)
os.makedirs("src/data", exist_ok=True)
json.dump(news, open("src/data/news.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(asset_map, open(MAP_FILE, "w"), indent=1)
print(len(local), "assets")
