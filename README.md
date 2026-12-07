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
