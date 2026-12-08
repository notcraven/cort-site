"""Build the clinician blog from Markdown posts.

Posts live in posts/*.md and start with a front-matter block:

    ---
    title: Making Intake Forms Screen-Reader Friendly
    date: 2027-02-14
    summary: One or two sentences shown on the blog list.
    ---
    Post body in Markdown...

Run:  python3 scripts/build_blog.py
Writes blog.html (the list), blog-<slug>.html (one page per post), and
refreshes the "latest posts" box on resources.html between the
BLOG:START / BLOG:END markers. Page chrome (header, nav, footer, fonts)
is copied from resources.html so the blog always matches the site.
"""
import datetime as dt
import html
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
BASE_URL = "https://creativemodecounseling.com/"
BLOG_NAME = "Accessible Practice"
BLOG_TAGLINE = "A blog for clinicians on making therapy accessible."
B = "'Bangers', Impact, 'Arial Narrow', sans-serif"

POST_CSS = """
.post-body{font-size:19px;line-height:1.75;overflow-wrap:break-word}
.post-body h2{font-family:'Bangers',Impact,'Arial Narrow',sans-serif;font-weight:400;font-size:36px;letter-spacing:1px;line-height:1.1;margin:44px 0 12px}
.post-body h3{font-weight:900;font-size:22px;margin:32px 0 8px}
.post-body h4{font-weight:900;font-size:17px;letter-spacing:1px;text-transform:uppercase;color:#5B2FC2;margin:26px 0 8px}
.post-body p{margin:0 0 20px}
.post-body ul,.post-body ol{margin:0 0 20px;padding-left:28px}
.post-body li{margin-bottom:8px}
.post-body a{color:#5B2FC2;font-weight:700}
.post-body a:hover{color:#141414}
.post-body blockquote{margin:28px 0;padding:18px 22px;background:#FFD83B;border:4px solid #141414;box-shadow:6px 6px 0 #141414;font-weight:600}
.post-body blockquote p:last-child{margin:0}
.post-body img{display:block;max-width:100%;height:auto;border:4px solid #141414;margin:28px 0}
.post-body code{background:#FFFFFF;border:2px solid #141414;padding:1px 6px;font-size:.9em}
.post-body table{border-collapse:collapse;width:100%;margin:0 0 24px;background:#FFFFFF;border:3px solid #141414;font-size:17px}
.post-body th,.post-body td{border:2px solid #141414;padding:8px 10px;text-align:left;vertical-align:top}
.post-body th{background:#141414;color:#FFF8E7}
"""


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise SystemExit(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip('"')
    for k in ("title", "date", "summary"):
        if not meta.get(k):
            raise SystemExit(f"{path.name}: front matter needs '{k}'")
    meta["date_obj"] = dt.date.fromisoformat(meta["date"])
    meta["slug"] = meta.get("slug") or re.sub(r"[^a-z0-9]+", "-", meta["title"].lower()).strip("-")
    body = markdown.markdown(m.group(2), extensions=["extra", "sane_lists", "smarty"])
    # external links open in a new tab, announced to screen readers
    body = re.sub(r'<a href="(https?://[^"]+)">(.*?)</a>',
                  r'<a href="\1" target="_blank" rel="noopener">\2<span class="sr-only"> (opens in a new tab)</span></a>', body)
    meta["html"] = body
    return meta


def nice_date(d):
    return f"{d:%B} {d.day}, {d.year}"


def chrome():
    page = (ROOT / "resources.html").read_text(encoding="utf-8")
    head, rest = page.split('<main id="main"', 1)
    tail = rest.split("</main>", 1)[1]
    return head, tail


def page(head, tail, title, desc, url, main):
    e = lambda s: html.escape(s, quote=True)
    h = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", head, count=1)
    for prop, val in (("description", desc),):
        h = re.sub(rf'<meta name="{prop}" content="[^"]*">', f'<meta name="{prop}" content="{e(val)}">', h, count=1)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', h, count=1)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(desc)}">', h, count=1)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', h, count=1)
    h = re.sub(r'<link rel="canonical" href="[^"]*">\n?', "", h)
    h = h.replace("</title>", f'</title>\n<link rel="canonical" href="{url}">', 1)
    h = h.replace("</style>", POST_CSS + "</style>", 1)
    return h + '<main id="main" tabindex="-1" style="outline: none">\n' + main + "\n</main>" + tail


def card(p, heading="h2"):
    return (f'<article style="background: #FFFFFF; border: 4px solid #141414; box-shadow: 8px 8px 0 #141414; padding: 22px 24px; display: flex; flex-direction: column; gap: 8px">'
            f'<span style="font-size: 13px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase; color: #4A4A4A">{nice_date(p["date_obj"])}</span>'
            f'<{heading} style="margin: 0; font-family: {B}; font-weight: 400; font-size: 30px; letter-spacing: 1px; line-height: 1.1"><a href="blog-{p["slug"]}.html" style="color: #141414; text-decoration: none">{html.escape(p["title"])}</a></{heading}>'
            f'<p style="margin: 0; font-size: 17px; line-height: 1.6">{html.escape(p["summary"])}</p>'
            f'<a href="blog-{p["slug"]}.html" style="align-self: flex-start; font-weight: 900; font-size: 15px; text-transform: uppercase; letter-spacing: 0.5px; min-height: 44px; display: flex; align-items: center; color: #141414">Read the post<span class="sr-only">: {html.escape(p["title"])}</span> →</a>'
            f'</article>')


def main():
    POSTS.mkdir(exist_ok=True)
    posts = sorted((parse(p) | {"mtime": p.stat().st_mtime} for p in POSTS.glob("*.md")),
                   key=lambda p: (p["date_obj"], p["mtime"]), reverse=True)  # same date: most recently added first
    head, tail = chrome()

    hero = (f'<section class="ht-yellow" style="border-bottom: 4px solid #141414">\n'
            f'<div style="max-width: 1080px; margin: 0 auto; padding: 64px 24px; display: flex; flex-direction: column; align-items: center; gap: 20px; text-align: center">\n'
            f'<span style="background: #FFF8E7; border: 3px solid #141414; padding: 6px 12px; font-weight: 900; font-size: 13px; letter-spacing: 2px">FOR CLINICIANS</span>\n'
            f'<h1 style="margin: 0; background: #19B8C9; border: 5px solid #141414; box-shadow: 10px 10px 0 #141414; padding: 14px 32px; font-family: {B}; font-weight: 400; font-size: clamp(44px, 6vw, 76px); line-height: 1; letter-spacing: 2px; transform: rotate(-2deg)">{BLOG_NAME.upper()}</h1>\n'
            f'<p style="margin: 0; background: #FFF8E7; border: 3px solid #141414; padding: 14px 20px; font-size: 19px; line-height: 1.6; max-width: 720px; font-weight: 600">{BLOG_TAGLINE}</p>\n'
            f'</div>\n</section>')
    if posts:
        listing = "\n".join(card(p) for p in posts)
    else:
        listing = ('<div style="background: #FFFFFF; border: 4px solid #141414; box-shadow: 8px 8px 0 #141414; padding: 28px; text-align: center">'
                   f'<p style="margin: 0; font-family: {B}; font-size: 32px; letter-spacing: 1px">FIRST POST COMING SOON</p></div>')
    index_main = (hero + '\n<section style="background: #FFF8E7; border-bottom: 4px solid #141414">\n'
                  '<div style="max-width: 860px; margin: 0 auto; padding: 64px 24px; display: flex; flex-direction: column; gap: 28px">\n'
                  + listing + '\n</div>\n</section>')
    (ROOT / "blog.html").write_text(page(head, tail, f"{BLOG_NAME} Blog for Therapists · Creative Mode Counseling", "Accessible Practice, a blog for therapists and counselors on making therapy accessible: telehealth, paperwork, websites, sensory needs, language, and trauma-informed care.", BASE_URL + "blog.html", index_main), encoding="utf-8")

    # remove pages for posts that no longer exist
    keep = {f"blog-{p['slug']}.html" for p in posts}
    for old in ROOT.glob("blog-*.html"):
        if old.name not in keep:
            old.unlink()

    for p in posts:
        post_main = (f'<section class="ht-yellow" style="border-bottom: 4px solid #141414">\n'
                     f'<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px; display: flex; flex-direction: column; align-items: flex-start; gap: 16px">\n'
                     f'<a href="blog.html" style="font-weight: 900; font-size: 15px; text-transform: uppercase; letter-spacing: 0.5px; color: #141414; min-height: 44px; display: flex; align-items: center">← All posts</a>\n'
                     f'<span style="background: #FFF8E7; border: 3px solid #141414; padding: 6px 12px; font-weight: 900; font-size: 13px; letter-spacing: 2px">{BLOG_NAME.upper()} • {nice_date(p["date_obj"]).upper()}</span>\n'
                     f'<h1 style="margin: 0; background: #FFF8E7; border: 5px solid #141414; box-shadow: 10px 10px 0 #141414; padding: 14px 26px; font-family: {B}; font-weight: 400; font-size: clamp(36px, 5vw, 60px); line-height: 1.05; letter-spacing: 1.5px">{html.escape(p["title"])}</h1>\n'
                     f'</div>\n</section>\n'
                     f'<section style="background: #FFF8E7; border-bottom: 4px solid #141414">\n'
                     f'<article class="post-body" style="max-width: 760px; margin: 0 auto; padding: 56px 24px 72px">\n{p["html"]}\n'
                     f'<p style="margin-top: 40px"><a href="blog.html">← Back to all posts</a></p>\n</article>\n</section>')
        (ROOT / f"blog-{p['slug']}.html").write_text(
            page(head, tail, f"{p['title']} · {BLOG_NAME}", p["summary"], BASE_URL + f"blog-{p['slug']}.html", post_main), encoding="utf-8")

    # latest posts box on resources.html
    res = (ROOT / "resources.html").read_text(encoding="utf-8")
    latest = "\n".join(card(p, heading="h3") for p in posts[:2]) if posts else \
        '<p style="margin: 0; font-size: 18px; font-weight: 700">First post coming soon.</p>'
    res, n = re.subn(r"<!-- BLOG:START -->.*?<!-- BLOG:END -->",
                    lambda m: "<!-- BLOG:START -->\n" + latest + "\n<!-- BLOG:END -->", res, flags=re.S)
    if n != 1:
        raise SystemExit("resources.html: BLOG markers not found")
    (ROOT / "resources.html").write_text(res, encoding="utf-8")
    print(f"Built {len(posts)} post(s).")
    build_gwt(head, tail)


# ---------------------------------------------------------------------------
# Game World Therapy blog (moved from Ghost in Dec 2026)
# Posts: gwt-posts/<slug>.md, same front matter plus optional
#   guide: yes            -> shows under the Game guides filter
#   image: images/gwt/<slug>/cover.jpg, image_alt: ..., image_size: 1600x900
# gwt-posts/_about.md and _guides.md hold the intro text on the index page.
# Writes game-world-therapy-blog.html, gwt-<slug>.html, and the three newest
# posts on resources.html between the POSTS:START / POSTS:END markers.
# ---------------------------------------------------------------------------
GWT = ROOT / "gwt-posts"
GWT_INDEX = "game-world-therapy-blog.html"
GWT_NAME = "Game World Therapy"
GWT_TAGLINE = ("Where I write about bringing video games into real clinical frameworks: named interventions, "
               "worksheets, and what games can teach us about grief, courage, and starting over after a hard save.")
GWT_CSS = """
[hidden]{display:none!important}
.gwt-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,340px),1fr));gap:32px}
.gwt-thumb{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;border-bottom:4px solid #141414}
.gwt-badge{align-self:flex-start;background:#FF4FA3;color:#141414;border:3px solid #141414;padding:3px 9px;font-weight:900;font-size:12px;letter-spacing:2px}
.gwt-filter{display:flex;flex-wrap:wrap;gap:14px;align-items:center}
.gwt-filter button{min-height:48px;padding:0 20px;background:#FFFFFF;color:#141414;border:3px solid #141414;box-shadow:4px 4px 0 #141414;font:900 16px 'Nunito',system-ui,sans-serif;letter-spacing:.5px;text-transform:uppercase;cursor:pointer}
.gwt-filter button[aria-pressed="true"]{background:#FFD83B}
.gwt-filter button:focus-visible,.table-wrap:focus-visible{outline:4px solid #7B4AE2;outline-offset:3px}
.gwt-about summary{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:22px 30px;cursor:pointer;list-style:none;min-height:48px}
.gwt-about summary::-webkit-details-marker{display:none}
.gwt-about summary::after{content:"";flex:none;width:36px;height:36px;border:3px solid #141414;background:linear-gradient(currentColor,currentColor) center/16px 3px no-repeat,linear-gradient(currentColor,currentColor) center/3px 16px no-repeat}
.gwt-about[open] summary::after{background:linear-gradient(currentColor,currentColor) center/16px 3px no-repeat}
.gwt-about summary:focus-visible{outline:4px solid #7B4AE2;outline-offset:3px}
.gwt-about-body{padding:0 30px 28px}
.gwt-intro p{margin:0 0 16px;font-size:18px;line-height:1.7}
.gwt-intro p:last-child{margin:0}
.gwt-intro hr{border:0;border-top:3px dashed #141414;margin:22px 0}
.post-body figure{margin:32px 0}
.post-body figure img{margin:0}
.post-body figcaption{margin-top:10px;font-size:15px;line-height:1.5;font-style:italic;color:#4A4A4A}
.post-body hr{border:0;border-top:4px solid #141414;margin:40px 0}
.table-wrap{overflow-x:auto;margin:0 0 24px}
.table-wrap table{margin:0}
"""


def gwt_url(p):
    return f"gwt-{p['slug']}.html"


def gwt_md(text):
    return markdown.markdown(text, extensions=["extra", "sane_lists", "smarty"])


def gwt_badge(p):
    return '<span class="gwt-badge">GAME GUIDE</span>' if p.get("guide") == "yes" else ""


def gwt_card(p):
    w, h = (p.get("image_size") or "1600x900").split("x")
    img = (f'<img class="gwt-thumb" src="{p["image"]}" alt="" width="{w}" height="{h}" loading="lazy">' if p.get("image") else "")
    return (f'<article data-guide="{p.get("guide", "no")}" style="background: #FFFFFF; border: 4px solid #141414; box-shadow: 8px 8px 0 #141414; display: flex; flex-direction: column">{img}'
            f'<div style="padding: 20px 22px 14px; display: flex; flex-direction: column; gap: 8px; flex: 1">'
            f'{gwt_badge(p)}'
            f'<span style="font-size: 13px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase; color: #4A4A4A">{nice_date(p["date_obj"])}</span>'
            f'<h2 style="margin: 0; font-family: {B}; font-weight: 400; font-size: 28px; letter-spacing: 1px; line-height: 1.1"><a href="{gwt_url(p)}" style="color: #141414; text-decoration: none">{html.escape(p["title"])}</a></h2>'
            f'<p style="margin: 0; font-size: 17px; line-height: 1.6; flex: 1">{html.escape(p["summary"])}</p>'
            f'<a href="{gwt_url(p)}" style="align-self: flex-start; font-weight: 900; font-size: 15px; text-transform: uppercase; letter-spacing: 0.5px; min-height: 44px; display: flex; align-items: center; color: #141414">Read the post<span class="sr-only">: {html.escape(p["title"])}</span> →</a>'
            f'</div></article>')


def gwt_page(head, tail, title, desc, url, main, image=None, image_alt=None, size=None):
    out = page(head, tail, title, desc, url, main).replace("</style>", GWT_CSS + "</style>", 1)
    if image:
        e = lambda s: html.escape(s, quote=True)
        w, h = (size or "1600x900").split("x")
        out = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{BASE_URL}{image}">', out, count=1)
        out = re.sub(r'<meta property="og:image:width" content="[^"]*">', f'<meta property="og:image:width" content="{w}">', out, count=1)
        out = re.sub(r'<meta property="og:image:height" content="[^"]*">', f'<meta property="og:image:height" content="{h}">', out, count=1)
        out = re.sub(r'<meta property="og:image:alt" content="[^"]*">', f'<meta property="og:image:alt" content="{e(image_alt or "")}">', out, count=1)
        out = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{BASE_URL}{image}">', out, count=1)
    return out


GWT_SCRIPT = """<script>
(function () {
  var bar = document.getElementById('gwt-filter');
  if (!bar) return;
  bar.hidden = false;
  var buttons = bar.querySelectorAll('button');
  var cards = document.querySelectorAll('[data-guide]');
  var intro = document.getElementById('gwt-guides-intro');
  var count = document.getElementById('gwt-count');
  function show(mode) {
    var n = 0;
    buttons.forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.show === mode)); });
    cards.forEach(function (c) {
      var on = mode === 'all' || c.dataset.guide === 'yes';
      c.hidden = !on;
      if (on) n++;
    });
    intro.hidden = mode !== 'guides';
    count.textContent = 'Showing ' + n + (mode === 'guides' ? ' game guides.' : ' posts.');
  }
  buttons.forEach(function (b) { b.addEventListener('click', function () { show(b.dataset.show); }); });
  if (location.hash === '#game-guides') show('guides');
})();
</script>"""


def build_gwt(head, tail):
    if not GWT.exists():
        return
    posts = sorted((parse(p) | {"mtime": p.stat().st_mtime} for p in GWT.glob("[!_]*.md")),
                   key=lambda p: (p["date_obj"], p["mtime"]), reverse=True)
    about = gwt_md((GWT / "_about.md").read_text(encoding="utf-8")) if (GWT / "_about.md").exists() else ""
    guides = gwt_md((GWT / "_guides.md").read_text(encoding="utf-8")) if (GWT / "_guides.md").exists() else ""
    n_guides = sum(p.get("guide") == "yes" for p in posts)

    hero = (f'<section class="ht-teal" style="border-bottom: 4px solid #141414">\n'
            f'<div style="max-width: 1080px; margin: 0 auto; padding: 64px 24px; display: flex; flex-direction: column; align-items: center; gap: 20px; text-align: center">\n'
            f'<span style="background: #FFF8E7; border: 3px solid #141414; padding: 6px 12px; font-weight: 900; font-size: 13px; letter-spacing: 2px">FOR THERAPISTS AND PLAYERS</span>\n'
            f'<h1 style="margin: 0; background: #FFD83B; border: 5px solid #141414; box-shadow: 10px 10px 0 #141414; padding: 14px 32px; font-family: {B}; font-weight: 400; font-size: clamp(40px, 6vw, 76px); line-height: 1; letter-spacing: 2px; transform: rotate(-2deg)">{GWT_NAME.upper()}</h1>\n'
            f'<p style="margin: 0; background: #FFF8E7; border: 3px solid #141414; padding: 14px 20px; font-size: 19px; line-height: 1.6; max-width: 720px; font-weight: 600">{GWT_TAGLINE}</p>\n'
            f'</div>\n</section>')
    about_box = (f'<details class="gwt-intro gwt-about" style="background: #FFFFFF; border: 4px solid #141414; box-shadow: 8px 8px 0 #141414">'
                 f'<summary><h2 style="margin: 0; font-family: {B}; font-weight: 400; font-size: 34px; letter-spacing: 1px; line-height: 1.05">ABOUT THIS BLOG</h2></summary>\n'
                 f'<div class="gwt-about-body">\n{about}</div></details>') if about else ""
    filt = (f'<div style="display: flex; flex-direction: column; gap: 14px">'
            f'<div id="gwt-filter" class="gwt-filter" role="group" aria-label="Show posts" hidden>'
            f'<button type="button" data-show="all" aria-pressed="true">All posts ({len(posts)})</button>'
            f'<button type="button" data-show="guides" aria-pressed="false">Game guides for therapists ({n_guides})</button>'
            f'</div>'
            f'<p id="gwt-count" class="sr-only" aria-live="polite"></p>'
            f'<div id="gwt-guides-intro" class="gwt-intro" hidden style="background: #FFD83B; border: 4px solid #141414; box-shadow: 8px 8px 0 #141414; padding: 24px 28px">'
            f'<h2 style="margin: 0 0 12px; font-family: {B}; font-weight: 400; font-size: 32px; letter-spacing: 1px; line-height: 1.05">GAME GUIDES FOR THERAPISTS</h2>\n{guides}</div>'
            f'</div>')
    listing = '<div class="gwt-grid">\n' + "\n".join(gwt_card(p) for p in posts) + "\n</div>"
    index_main = (hero + '\n<section id="game-guides" style="background: #FFF8E7; border-bottom: 4px solid #141414">\n'
                  '<div style="max-width: 1180px; margin: 0 auto; padding: 64px 24px; display: flex; flex-direction: column; gap: 36px">\n'
                  + about_box + "\n" + filt + "\n" + listing + '\n</div>\n</section>\n' + GWT_SCRIPT)
    (ROOT / GWT_INDEX).write_text(gwt_page(
        head, tail, f"{GWT_NAME} Blog · Creative Mode Counseling",
        "Game World Therapy: essays, interventions, and therapist game guides on what video games can teach us about grief, identity, anxiety, and growth.",
        BASE_URL + GWT_INDEX, index_main), encoding="utf-8")

    keep = {gwt_url(p) for p in posts}
    for old in ROOT.glob("gwt-*.html"):
        if old.name not in keep:
            old.unlink()

    for p in posts:
        cover = ""
        if p.get("image"):
            w, h = (p.get("image_size") or "1600x900").split("x")
            cover = f'<figure style="margin-top: 0"><img src="{p["image"]}" alt="{html.escape(p.get("image_alt", ""), quote=True)}" width="{w}" height="{h}"></figure>\n'
        badge = gwt_badge(p)
        post_main = (f'<section class="ht-teal" style="border-bottom: 4px solid #141414">\n'
                     f'<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px; display: flex; flex-direction: column; align-items: flex-start; gap: 16px">\n'
                     f'<a href="{GWT_INDEX}" style="font-weight: 900; font-size: 15px; text-transform: uppercase; letter-spacing: 0.5px; color: #141414; min-height: 44px; display: flex; align-items: center">← All posts</a>\n'
                     f'<div style="display: flex; flex-wrap: wrap; gap: 10px"><span style="background: #FFF8E7; border: 3px solid #141414; padding: 6px 12px; font-weight: 900; font-size: 13px; letter-spacing: 2px">{GWT_NAME.upper()} • {nice_date(p["date_obj"]).upper()}</span>{badge}</div>\n'
                     f'<h1 style="margin: 0; background: #FFF8E7; border: 5px solid #141414; box-shadow: 10px 10px 0 #141414; padding: 14px 26px; font-family: {B}; font-weight: 400; font-size: clamp(34px, 5vw, 56px); line-height: 1.05; letter-spacing: 1.5px">{html.escape(p["title"])}</h1>\n'
                     f'</div>\n</section>\n'
                     f'<section style="background: #FFF8E7; border-bottom: 4px solid #141414">\n'
                     f'<article class="post-body" style="max-width: 760px; margin: 0 auto; padding: 56px 24px 72px">\n{cover}{p["html"]}\n'
                     f'<p style="margin-top: 40px"><a href="{GWT_INDEX}">← Back to all Game World Therapy posts</a></p>\n</article>\n</section>')
        (ROOT / gwt_url(p)).write_text(gwt_page(
            head, tail, f"{p['title']} · {GWT_NAME}", p["summary"], BASE_URL + gwt_url(p), post_main,
            p.get("image"), p.get("image_alt"), p.get("image_size")), encoding="utf-8")

    # newest three on resources.html
    small = ('<a href="{link}" style="background: #FFFFFF; border: 4px solid #141414; box-shadow: 6px 6px 0 #141414; '
             'padding: 18px 20px; text-decoration: none; color: #141414; display: flex; flex-direction: column; gap: 6px">'
             '<span style="font-weight: 900; font-size: 19px">{title}</span>'
             '<span style="font-size: 13px; font-weight: 800; letter-spacing: 1px; text-transform: uppercase; color: #4A4A4A">{date}</span>'
             '<span style="font-size: 15px; line-height: 1.5">{summary}</span></a>')
    def short(t, n=150):
        return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",.;:") + "…"
    cards = [small.format(link=gwt_url(p), title=html.escape(p["title"]),
                          date=f'{p["date_obj"]:%b} {p["date_obj"].day}, {p["date_obj"].year}',
                          summary=html.escape(short(p["summary"]))) for p in posts[:3]]
    res = (ROOT / "resources.html").read_text(encoding="utf-8")
    res, n = re.subn(r"(<!-- POSTS:START -->\n).*?(\n<!-- POSTS:END -->)",
                     lambda m: m.group(1) + "\n".join(cards) + m.group(2), res, flags=re.S)
    if n != 1:
        raise SystemExit("resources.html: POSTS markers not found")
    (ROOT / "resources.html").write_text(res, encoding="utf-8")
    print(f"Built {len(posts)} Game World Therapy post(s), {n_guides} guide(s).")


if __name__ == "__main__":
    main()
