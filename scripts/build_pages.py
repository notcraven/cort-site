"""Build simple text pages (like the Notice of Privacy Practices) from pages/*.md.

Each file starts with front matter (title, h1, description, optional eyebrow),
then Markdown. Write {{EMAIL}} where the email address belongs: on the website
it becomes a link to the contact page, so the address never appears in the
page source.

Run:  python3 scripts/build_pages.py
Writes <slug>.html for each file, using the same page chrome and text styles
as the blog.
"""
import html
import pathlib
import re
import sys

import markdown

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_blog import BASE_URL, B, chrome, page  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "pages"
EMAIL_WEB = '<a href="contact.html">use the Email button on my Contact page</a>'


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not m:
        raise SystemExit(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip().lower()] = v.strip()
    for k in ("title", "h1", "description"):
        if not meta.get(k):
            raise SystemExit(f"{path.name}: front matter needs '{k}'")
    body = markdown.markdown(m.group(2), extensions=["extra", "sane_lists", "smarty"])
    meta["html"] = body.replace("{{EMAIL}}", EMAIL_WEB)
    meta["slug"] = path.stem
    return meta


def main():
    head, tail = chrome()
    built = []
    for f in sorted(SRC.glob("*.md")):
        p = parse(f)
        eyebrow = (f'<span style="background: #FFF8E7; border: 3px solid #141414; padding: 6px 12px; font-weight: 900; '
                   f'font-size: 13px; letter-spacing: 2px; text-transform: uppercase">{html.escape(p["eyebrow"])}</span>\n') if p.get("eyebrow") else ""
        main_html = (f'<section class="ht-yellow" style="border-bottom: 4px solid #141414">\n'
                     f'<div style="max-width: 860px; margin: 0 auto; padding: 56px 24px; display: flex; flex-direction: column; align-items: flex-start; gap: 16px">\n'
                     f'{eyebrow}<h1 style="margin: 0; background: #FFF8E7; border: 5px solid #141414; box-shadow: 10px 10px 0 #141414; padding: 14px 26px; '
                     f'font-family: {B}; font-weight: 400; font-size: clamp(34px, 5vw, 58px); line-height: 1.05; letter-spacing: 1.5px; max-width: 100%; box-sizing: border-box; overflow-wrap: anywhere">{html.escape(p["h1"].upper())}</h1>\n'
                     f'</div>\n</section>\n'
                     f'<section style="background: #FFF8E7; border-bottom: 4px solid #141414">\n'
                     f'<article class="post-body" style="max-width: 760px; margin: 0 auto; padding: 56px 24px 72px">\n{p["html"]}\n</article>\n</section>')
        title = f'{p["title"]} · Creative Mode Counseling'
        (ROOT / f'{p["slug"]}.html').write_text(page(head, tail, title, p["description"], BASE_URL + f'{p["slug"]}.html', main_html), encoding="utf-8")
        built.append(p["slug"])
    print("Built page(s): " + ", ".join(built))


if __name__ == "__main__":
    main()
