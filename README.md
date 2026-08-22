# On Point Mechanical & PDR — website

Static site. Source in `gen/`, generated site in `docs/`.

**This repository is currently a DRAFT PREVIEW.** Every page carries
`noindex,nofollow` and `robots.txt` disallows everything, so the GitHub Pages
preview cannot be indexed or compete with the live site. See *Go-live* below.

```
gen/data.py    ← every piece of copy, contact detail and town. Edit this.
gen/build.py   ← structure, CSS, JS. Edit only for layout/behaviour changes.
gen/brand/     ← assets derived from the supplied logo artwork
gen/img/       ← drop real photos here (filenames in PHOTOS-NEEDED.md)
docs/          ← generated output. GitHub Pages serves this. Do not hand-edit.
```

Anything you change in `docs/` is destroyed on the next build. Change `gen/`
and rebuild.

## Publishing

Push this repo, then **Settings → Pages → Source: Deploy from a branch →
`main` / `/docs`**. Nothing else to configure — `docs/` is committed, so there
is no build step and no Actions workflow to maintain.

```bash
git init -b main
git add -A && git commit -m "On Point Mechanical & PDR — draft site"
git remote add origin git@github.com:yherhr/OnPoint-Mechanical.git
git push -u origin main
```

The preview lands at `https://yherhr.github.io/OnPoint-Mechanical/`.

## Rebuilding

```bash
pip install pillow potracer playwright && playwright install chromium
python3 gen/build.py
git add -A && git commit -m "rebuild" && git push
```

21 pages + a 404, favicons, sitemap and robots, written to `docs/`.

## Paths

Every internal link and asset is **depth-relative**, so the same build works at
a domain root, under a GitHub Pages repo prefix, and off the local filesystem
with no configuration.

`404.html` is fully self-contained — inline styles, inline mark, no external
assets at all. A 404 is served from arbitrary depths and, on a project site,
from under a repo prefix, so it can rely on neither depth-relative nor
root-relative paths. The only thing needing a base path is the home link, and a
three-line script derives that from the URL.

## Brand assets

Everything visual derives from the logo artwork the client supplied:

| Asset | How it was made |
|---|---|
| `gen/brand/ute-path.txt` | Ute silhouette vectorised from the logo with potrace, embedded as one SVG path. Used in the hero, emblem, favicons and photo placeholders. |
| `gen/brand/logo-full.png` | Full lockup, trimmed, background alpha-keyed so it sits on any dark surface. Footer, contact page, share card. |
| Emblem / favicons | Shield bracket + ute drawn in SVG, rasterised through headless Chromium at 3x, downsampled. |

Palette — **black `#070707` · orange `#D86B2A` · bracket grey `#737373` ·
white**. Type is Michroma (matches the logo's squared letterforms), Barlow for
body, JetBrains Mono for data.

Michroma is a very wide face. The type scale is tuned for it and headline line
breaks are hand-set — if you change a heading, keep the lines short.

## Before go-live

1. **Photos** — done. All slots carry real photos from the shoot. `gen/img/`
   holds 2400px masters; the build crops, resizes and optimises them into
   `docs/assets/img/` (197MB of camera files down to 3.2MB of derivatives).
   See `PHOTOS-NEEDED.md` for how cropping, plate redaction and the dormant
   before/after slider work, plus the three shots still worth capturing.
2. **Form** — create a free Web3Forms key against `blake@onpointmechanicalpdr.com`,
   paste into `WEB3FORMS_KEY` in `gen/data.py`, rebuild, send a test. Left blank
   the form falls back to a pre-filled `mailto:`.
3. **Confirm with Blake** — opening hours, the Instagram handle, whether the
   mobile on the logo (0427 036 611) is current, and whether they hold AUVIS
   authorisation for pink slips. The site currently states they do not do them.
4. **Listings** — `LOCAL-SEO-BRIEF.md` covers the stale Moss Vale address still
   sitting on Google, Facebook, Instagram and Birdeye. Hand it to Blake as-is.

## Go-live

1. Set `DRAFT = False` in `gen/data.py`. This removes `noindex` from all
   21 pages and restores a permissive `robots.txt`.
2. Confirm `SITE` in `gen/data.py` matches the live origin — it drives
   canonicals, `og:url` and the sitemap.
3. Rebuild, commit, push.
4. Add `docs/CNAME` containing `onpointmechanical.com.au`, point DNS at GitHub,
   and tick *Enforce HTTPS* once the certificate issues. Note that adding a
   CNAME moves the site off the `/OnPoint-Mechanical/` preview path.
5. Submit `https://onpointmechanical.com.au/sitemap.xml` in Search Console.

**Migrating from the existing site:** crawl the current
`onpointmechanical.com.au` first and map every live URL to its new equivalent.
Any path that changes needs a 301, and **GitHub Pages cannot issue redirects** —
so either keep the old paths identical or host on Cloudflare Pages, where a
`_redirects` file handles it.
