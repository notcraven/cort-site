"""Check that dark mode covers every inline color on the site.

The site styles almost everything inline, and theme-dark.css overrides those
inline declarations by matching their text. A new color pairing (say,
"background: #ABCDEF" or "border: 6px solid #141414") stays light in dark mode
until theme-dark.css has a rule for it. Run after adding pages or styles:

    python3 scripts/check_dark.py

Also checks that every page loads theme-dark.css and theme.js and has the toggle.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = (ROOT / "theme-dark.css").read_text(encoding="utf-8")
COVERED = re.findall(r'\[style\*="([^"]+)"\]', CSS)

# Colors that already work on a dark page, so they need no rule
SAFE = ("color: #FFF8E7", "color: #19B8C9", "color: #FFD83B", "color: #CFC8B8",
        "solid #FFF8E7", "solid #3A3A3A", "solid transparent")
COLOR = re.compile(r"#[0-9A-Fa-f]{3,8}\b|rgba?\(")


def main():
    missing, unwired = {}, []
    for page in sorted(ROOT.glob("*.html")):
        text = page.read_text(encoding="utf-8")
        if 'href="theme-dark.css"' not in text or 'src="theme.js"' not in text or 'class="theme-btn"' not in text:
            unwired.append(page.name)
        for style in re.findall(r'style="([^"]*)"', text):
            for decl in (d.strip() for d in style.split(";")):
                if not COLOR.search(decl) or any(s in decl for s in SAFE):
                    continue
                if not any(c in decl or (decl.startswith("background: ") and c == decl) for c in COVERED):
                    missing.setdefault(decl, set()).add(page.name)
    for decl, pages in sorted(missing.items()):
        print(f'No dark-mode rule for "{decl}" ({", ".join(sorted(pages))})')
    for name in unwired:
        print(f"{name}: missing theme-dark.css, theme.js or the toggle button")
    if missing or unwired:
        sys.exit(1)
    print("Dark mode covers every inline color.")


if __name__ == "__main__":
    main()
