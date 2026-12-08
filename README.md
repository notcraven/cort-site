# Cort Craven, LLPC

Personal clinician website. Static HTML, hosted on GitHub Pages.

## Before launch
- Contact: email and text links only (no form). The email address is assembled by script on contact.html so it never appears in the page source.
- Fill every `[BRACKETED]` placeholder (license number, supervisor, address, rates, links).
- Remove `<meta name="robots" content="noindex, nofollow">` from every page so search engines can list the site.
- Remove the "Coming February 2027" banner at the top of each page once the LLPC is active.
- Run `python3 scripts/build_sitemap.py` (only after noindex is gone) to write sitemap.xml and robots.txt, then submit the sitemap in Google Search Console and request indexing.

## SEO
- Every page has a unique `<title>` ending in "· Creative Mode Counseling", a meta description, and a canonical link. Keep that pattern on new pages; the blog and specialty build scripts do it automatically.
- index.html carries schema.org ProfessionalService structured data (JSON-LD in the head). Update it if the phone, prices or services change.

- The site runs on https://creativemodecounseling.com (CNAME file in the repo root). The `og:` tags and BASE_URL in scripts/build_blog.py use that address.

## Pages
`index.html` · `about.html` · `services.html` · `resources.html` · `contact.html`

## Accessible Practice blog
Posts are Markdown files in `posts/` with front matter (`title`, `date` YYYY-MM-DD, `summary`). Run `python3 scripts/build_blog.py` to regenerate `blog.html`, each `blog-<slug>.html`, and the latest-posts box on `resources.html`. Page chrome is copied from `resources.html`.

## Game World Therapy blog
Moved here from Ghost (game-world-therapy.ghost.io) in December 2026. The same `python3 scripts/build_blog.py` run builds it.

- Posts are Markdown files in `gwt-posts/` with the same front matter as above, plus:
  - `guide: yes` puts the post under the "Game guides for therapists" filter and adds the GAME GUIDE badge.
  - `image`, `image_alt` and `image_size` (e.g. `1600x900`) set the cover image. It shows at the top of the post, on the index card and in link previews.
- Images live in `images/gwt/<slug>/` (`cover.jpg`, `01.jpg`, `02.jpg` …). Keep them at most 1600 px wide, saved as JPEG with photo metadata stripped. Every image needs real alt text.
- In a post, an image is written as an HTML figure on its own lines: `<figure><img src="images/gwt/<slug>/01.jpg" alt="…" width="1600" height="900" loading="lazy"><figcaption>Optional caption</figcaption></figure>`.
- Tables are HTML inside `<div class="table-wrap" role="region" tabindex="0" aria-label="…">` so they scroll sideways on phones instead of widening the page.
- `gwt-posts/_about.md` and `gwt-posts/_guides.md` hold the About text and the game guides intro on the index page (files starting with `_` are not posts).
- The script writes `game-world-therapy-blog.html`, each `gwt-<slug>.html`, and the three newest posts on `resources.html` between the POSTS:START / POSTS:END markers. The old daily Ghost feed Action is gone.
- Post slugs match the old Ghost URLs, so `game-world-therapy.ghost.io/<slug>/` maps to `gwt-<slug>.html`.

## Specialty pages

Each specialty has its own page, built from a Markdown file in `specialties/`:
individual-therapy, gender-affirming-therapy, neurodivergent-affirming-therapy,
chronic-illness-therapy, rebuilding-trust-after-harm. (Game-informed therapy
keeps its own hand-built page, game-informed-therapy.html.)

To edit one, change its `.md` file and run `python3 scripts/build_specialties.py`.
The file format is described at the top of that script. The page header, nav and
footer are copied from game-informed-therapy.html, so rebuild after changing the nav.

## Text pages (privacy notice)

Simple text pages live in `pages/` as Markdown (currently `privacy.md`, the Notice of Privacy Practices). Run `python3 scripts/build_pages.py` to rebuild them. Write `{{EMAIL}}` where the email belongs; on the website it becomes a link to the contact page.

## Local page

`specialties/therapy-grand-blanc.md` builds `therapy-grand-blanc.html` with the specialty script. `list: no` keeps it out of the specialty cross-links.

## Footer links

The footer links (including Therapy in Grand Blanc, Notice of Privacy Practices and Good Faith Estimate) are hand-edited in the static pages. The blog, specialty and text pages copy them when rebuilt.

## Quick exit

Every page has a fixed Quick exit button (bottom right) and a double-Esc shortcut. Both open a Google weather search in a new tab and replace the current page, so the back button doesn't return to the site. The button and its script sit right after the skip link in each static page; the blog, specialty and text pages copy them when rebuilt. The Contact page has a Browsing Safely box explaining what it can and can't do.

## Dark mode

The site follows the visitor's device setting (light or dark). The sun/moon button in the nav overrides it for the rest of the visit; the choice is kept in sessionStorage, so nothing about the visit stays in the browser after the tab closes. On phones the button is a "Dark mode" row in the menu.

- `theme.js` (loaded in `<head>` so the page never flashes the wrong theme) sets `data-theme` on `<html>`.
- `theme-dark.css` holds the dark look: bright colors stay as they are and only cream and white areas turn dark. Text and outline colors follow the background they sit on (CSS variables `--ink` and `--edge`), so outlines are cream on the dark page and black inside bright sections. Because the site styles almost everything inline, it overrides inline declarations by matching their text, e.g. `[style*="background: #FFF8E7"]`.
- The `<head>` lines and the toggle button live in each static page; the blog, specialty and text pages copy them when rebuilt.
- After adding a page or a new inline color, run `python3 scripts/check_dark.py`. It lists any inline color pairing with no dark-mode rule, and any page missing the theme files or toggle.
- Run the axe-core check in both themes (emulate `prefers-color-scheme: dark`).
