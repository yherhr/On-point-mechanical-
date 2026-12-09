# On Point Mechanical & PDR — onpointmechanical.com.au

Static site for On Point Mechanical & PDR, 82 Main Street, Mittagong NSW 2575. Built and managed by Max K Media.

`dist/` is the website exactly as served. It was mirrored from the live site on 29 November 2026 (the 16 September 2026 build) and checked byte-for-byte against the origin. The Cloudflare Worker `opm` serves it (settings in `wrangler.jsonc`).

- Every push to `main` publishes to onpointmechanical.com.au.
- Every other branch gets a preview at `https://<branch-with-slashes-as-hyphens>-opm.krausemax44.workers.dev`.

## Writing a blog post

Add a file to `content/blog/` named `YYYY-MM-DD-short-title.md`. The part after the date becomes the address, so `2026-12-01-hail-repair-insurance.md` is published at `/blog/hail-repair-insurance`.

```
---
title: Is hail repair worth claiming on insurance?
description: One or two sentences, 70 to 160 characters. Shown on the blog's front page and in search results.
date: 2026-12-01
---

The post, in Markdown.

## Headings start at two hashes

Link to pages on this site from the root and without .html, [like this](/services/hail-damage-repair).

![What the picture shows](/assets/img/working-pdr-1600x1000.7fca712c.jpg "An optional caption")
```

Then run `python3 tools/blog/build.py` and commit the Markdown along with everything the build changed in `dist/`. It needs Python 3.10 or newer and `pip install -r tools/blog/requirements.txt`.

- Optional lines: `updated:`, `seo_title:` (a shorter title for search results; the whole title including ` | On Point` should be 65 characters or fewer), and `image:` with `image_alt:` for a picture at the top that is also used when the post is shared.
- Photos already on the site, and what each one actually shows, are listed in `content/blog/_photos.md`. New pictures go in `dist/images/blog/`: upright JPEG, PNG or WebP, no wider than 1600 pixels, a descriptive lower-case hyphenated name, and never reuse a name (they are cached for a week).
- Do not rename a post's file once it is published. The address would change.
- The words on the blog's front page live in `content/blog/_index.md`.
- `python3 tools/blog/build.py --check` changes nothing and fails if `dist/` is out of date with the Markdown.
- No emoji or star symbols. The build refuses them.

What the build touches: `dist/blog.html`, `dist/blog/*`, `dist/assets/blog.<hash>.css`, `dist/sitemap.xml`, and the footer of every page (a Blog link after "Common questions"). It borrows the header, footer, related-services strip and business schema from `dist/faq.html` and the "Book it in" band from `dist/index.html`, so it follows the site if those change.

The Blog link is deliberately **not** in the header navigation: it is full at desktop widths, and an eleventh link pushes the phone button off-screen between 1281 and 1440 pixels.

While there are no posts, `/blog` carries `noindex` and stays out of the sitemap.

## Editing the rest of the site

There is no generator in this repository. The original generator (`gen/data.py`, `gen/build.py`) produced the September build, but the copy committed here before 29 November was an older August draft, so it was removed rather than left to overwrite the live site by accident. It is in this repository's history (commit `99d0cd0`) if needed. Until the September generator is committed, edit pages in `dist/` directly and carefully:

- Internal links and assets are depth-relative (`./contact` at the top level, `../contact` one folder down). Addresses are extensionless; Cloudflare serves `/contact` from `contact.html` and redirects `.html` addresses to them.
- Files in `dist/assets/` carry a content hash in their name and are cached for a year. If you change one, give it a new name and update every page that refers to it.
- `404.html` is fully self-contained on purpose.
- `dist/_headers` and `dist/_redirects` were recreated from what the live site returned. The CSP is report-only.

## Gift cards

`/gift-cards` sells On Point gift cards through Gift Up! (giftup.com), paid into Blake's own Stripe account. Dollar amounts only, no expiry.

- **Turning on online checkout:** in `dist/gift-cards.html`, replace everything inside `<div class="gc-slot">` (marked `GIFT UP CHECKOUT`) with the embed snippet from the Gift Up! dashboard, pasted exactly as generated. Until then the slot asks people to ring or use the form.
- When the snippet goes in, add Gift Up's script and frame hosts to the CSP in `dist/_headers` (it is report-only, so nothing breaks before then).
- In Gift Up!: currency AUD, gift card expiry **never** (the site says the cards never expire), and upload `brand/gift-card/opm-gift-card-2304x1536.png` (plus the Christmas version if wanted). Gift Up asks for 3:2, at least 1152 x 768.
- Australian gift card law: at least 3 years' validity, expiry shown, and no fees after purchase. A fee at checkout is allowed.
- The home page Christmas band is the `<section class="xmas">` straight after the hero in `dist/index.html`. Delete that section after Christmas; its CSS can stay.

## Enquire links

`contact?package=<slug>#bookForm` preselects the `<option data-slug="<slug>">` in the enquiry form, so Blake's email names it (Web3Forms sends every named field). `gift-card` is the first; pricing-page Enquire buttons will use the same mechanism. An option's `data-hint` replaces the message box placeholder.

## Business details (from the site)

On Point Mechanical & PDR · 82 Main Street, Mittagong NSW 2575 · (02) 4861 7953 · 0427 036 611 · blake@onpointmechanicalpdr.com · NSW repairer licence MVRL64232 · Monday to Friday 8:00am to 4:30pm, Saturday by appointment. Pink slips are not offered at the moment.
