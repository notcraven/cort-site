"""One-time downloader for the Game World Therapy Ghost blog.
Runs in GitHub Actions on the ghost-import branch. Saves raw pages,
feeds and original-size images into ghost-import/raw/."""
import hashlib, json, os, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

SITE = "https://game-world-therapy.ghost.io"
OUT = "ghost-import/raw"
UA = {"User-Agent": "Mozilla/5.0 (cort-site ghost migration)"}
os.makedirs(f"{OUT}/pages", exist_ok=True)
os.makedirs(f"{OUT}/images", exist_ok=True)
log = []

def get(url):
    for i in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            err = e
            time.sleep(2)
    log.append(f"FAIL {url}: {err}")
    return None

def locs(xml):
    root = ET.fromstring(xml)
    return [e.text.strip() for e in root.iter() if e.tag.endswith("loc") and e.text]

urls = {}
idx = get(SITE + "/sitemap.xml")
for sm in locs(idx) if idx else []:
    kind = re.sub(r".*sitemap-(\w+)\.xml.*", r"\1", sm)
    data = get(sm)
    if data:
        open(f"{OUT}/sitemap-{kind}.xml", "wb").write(data)
        for u in locs(data):
            if not re.search(r"\.(png|jpe?g|webp|gif)$", u, re.I):
                urls[u] = kind
for extra in ["/", "/page/2/", "/page/3/", "/about/", "/game-series/", "/game-guides/"]:
    urls.setdefault(SITE + extra, "extra")

for n in range(1, 6):
    data = get(f"{SITE}/rss/" + ("" if n == 1 else f"{n}/"))
    if not data or b"<item>" not in data:
        break
    open(f"{OUT}/rss-{n}.xml", "wb").write(data)

pages = {}
for u, kind in urls.items():
    data = get(u)
    if not data:
        continue
    path = urllib.parse.urlparse(u).path.strip("/") or "home"
    name = kind + "__" + path.replace("/", "__") + ".html"
    open(f"{OUT}/pages/{name}", "wb").write(data)
    pages[u] = name

img_urls = set()
def original(src):
    src = urllib.parse.urljoin(SITE + "/", src.strip())
    src = re.sub(r"/size/w\d+(h\d+)?/", "/", src)
    src = re.sub(r"/format/\w+/", "/", src)
    return src

for name in pages.values():
    text = open(f"{OUT}/pages/{name}", encoding="utf-8", errors="replace").read()
    cands = re.findall(r'(?:src|data-src|href|content)="([^"]+)"', text)
    for s in re.findall(r'srcset="([^"]+)"', text):
        cands += [p.strip().split(" ")[0] for p in s.split(",")]
    cands += re.findall(r"url\(['\"]?([^'\")]+)", text)
    for c in cands:
        c = c.replace("&amp;", "&")
        if "/assets/" in c or "/public/" in c:
            continue
        if re.search(r"(/content/images/|\.(png|jpe?g|webp|gif|avif)(\?|$)|images\.unsplash\.com)", c, re.I):
            img_urls.add(original(c))

manifest = {}
for u in sorted(img_urls):
    data = get(u)
    if not data:
        continue
    base = os.path.basename(urllib.parse.urlparse(u).path) or "img"
    if "." not in base:
        base += ".jpg"
    name = hashlib.sha1(u.encode()).hexdigest()[:8] + "-" + base
    open(f"{OUT}/images/{name}", "wb").write(data)
    manifest[u] = name

json.dump({"pages": pages, "images": manifest, "log": log},
          open(f"{OUT}/manifest.json", "w"), indent=1)
print(len(pages), "pages,", len(manifest), "images,", len(log), "failures")
