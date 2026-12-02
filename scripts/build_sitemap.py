"""Write sitemap.xml listing every public page. Run this AT LAUNCH, after
removing the noindex tags (a sitemap of noindex pages only produces errors
in Google Search Console). Then submit https://creativemodecounseling.com/sitemap.xml
in Search Console.

Run:  python3 scripts/build_sitemap.py
"""
import datetime as dt
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://creativemodecounseling.com/"
SKIP = {"404.html"}


def lastmod(path):
    out = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%cs", "--", path.name],
                         capture_output=True, text=True).stdout.strip()
    return out or dt.date.today().isoformat()


def main():
    urls = []
    for p in sorted(ROOT.glob("*.html")):
        if p.name in SKIP:
            continue
        if 'content="noindex' in p.read_text(encoding="utf-8"):
            raise SystemExit(f"{p.name} still has noindex. Remove noindex from every page before building the sitemap.")
        loc = BASE if p.name == "index.html" else BASE + p.name
        urls.append(f"  <url><loc>{loc}</loc><lastmod>{lastmod(p)}</lastmod></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(urls) + "\n</urlset>\n"
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    print(f"Wrote sitemap.xml with {len(urls)} pages, and robots.txt.")


if __name__ == "__main__":
    main()
