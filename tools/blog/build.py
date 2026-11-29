#!/usr/bin/env python3
"""Build the blog for onpointmechanical.com.au.

Reads the Markdown posts in content/blog/ and writes, inside dist/:

    blog.html                 the index           (served at /blog)
    blog/<slug>.html          one page per post   (served at /blog/<slug>)
    blog/feed.xml             Atom feed
    assets/blog.<hash>.css    the few styles the blog adds

It also keeps the rest of the site pointing at the blog: a Blog link in the
footer of every page (the header navigation is already full at desktop widths,
so the link is deliberately not added there), and the blog entries in
sitemap.xml. Every edit is idempotent: running the build twice changes nothing.

The page chrome (head, header, related-services strip, footer, business
schema) is lifted from dist/faq.html at build time and the call-to-action band
from dist/index.html, so blog pages always match the site as it stands and no
phone number or address is repeated in this file.

    python3 tools/blog/build.py            build
    python3 tools/blog/build.py --check    exit 1 if the committed output is stale
    python3 tools/blog/build.py --prune    also delete pages whose source is gone
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

try:
    import markdown
except ImportError:  # pragma: no cover
    sys.exit("Python-Markdown is missing. Run: pip install -r tools/blog/requirements.txt")

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / "dist"
CONTENT = ROOT / "content" / "blog"
SITE = "https://onpointmechanical.com.au"
SITE_NAME = "On Point Mechanical & PDR"
TITLE_SUFFIX = "On Point"          # matches the rest of the site: "<page> | On Point"
SHELL_PAGE = "faq.html"            # header, related strip, footer and schema come from here
CTA_PAGE = "index.html"            # the "Book it in" band comes from here
RECENT = 5
TITLE_MAX = 65
DESC_RANGE = (70, 160)
MONTHS = ("January February March April May June July August September "
          "October November December").split()

BLOG_CSS = """/* On Point blog. Written by tools/blog/build.py; edit it there, not here.
   Only what the main stylesheet does not already cover. */
.post{max-width:72ch}
.post>*:first-child{margin-top:0}
.post p,.post li{color:#D6D6D6}
.post h2{font-size:clamp(15px,1.7vw,19px);line-height:1.4;margin:2.4em 0 .9em;color:var(--white)}
.post h3{font-size:18.5px;margin:1.9em 0 .6em}
.post a{color:var(--white);text-decoration:none;border-bottom:1px solid var(--orange);transition:color .16s}
.post a:hover{color:var(--orange)}
.post strong{color:var(--white);font-weight:600}
.post ul,.post ol{margin:.4em 0 1.3em;padding-left:1.25em}
.post li{margin:.35em 0;padding-left:.2em}
.post ul li::marker{color:var(--orange)}
.post ol li::marker{font-family:var(--mono);font-size:.82em;color:var(--orange)}
.post blockquote{margin:1.6em 0;padding:.1em 0 .1em 1.2em;border-left:2px solid var(--orange)}
.post blockquote p{color:var(--white);font-size:1.06em}
.post hr{border:0;border-top:1px solid var(--line);margin:2.4em 0}
.post figure{margin:2em 0}
.post figure img{width:100%;height:auto;background:#000}
.post figcaption{margin-top:12px;font-family:var(--mono);font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--steel)}
.post code{font-family:var(--mono);font-size:.88em}
.post pre{overflow-x:auto;padding:16px 18px;background:var(--carbon);border:1px solid var(--line);font-size:14px}
.post .tablewrap{overflow-x:auto;margin:1.6em 0;border:1px solid var(--line)}
.post table{width:100%;min-width:30rem;border-collapse:collapse;font-size:15px}
.post th,.post td{text-align:left;vertical-align:top;padding:12px 14px;border-bottom:1px solid var(--line);color:#D6D6D6}
.post thead th{font-family:var(--mono);font-size:10.5px;font-weight:500;letter-spacing:.16em;text-transform:uppercase;color:var(--steel);background:var(--carbon)}
.post tr:last-child>*{border-bottom:0}
.post__lead{margin:0 0 clamp(30px,4vw,48px)}
.post__lead img{width:100%;height:auto;background:#000}
.phero--post{padding-bottom:clamp(30px,4vw,48px);border-bottom:1px solid var(--line)}
.phero--post h1{max-width:30ch}
.post-rows{border-top:1px solid var(--line);max-width:1000px}
.post-row{display:grid;grid-template-columns:9rem minmax(0,1fr) 28px;gap:8px clamp(18px,3vw,40px);align-items:baseline;padding:26px 6px;border-bottom:1px solid var(--line);text-decoration:none;transition:background .18s,padding .18s}
.post-row:hover{background:var(--carbon);padding-left:16px}
.post-row time{font-family:var(--mono);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--steel)}
.post-row:hover time{color:var(--orange)}
.post-row h3{font-size:clamp(17px,1.7vw,20px);margin-bottom:6px}
.post-row p{font-size:15px;color:var(--dim);margin:0}
.post-row .arr{width:20px;height:20px;color:var(--steel);align-self:center;transition:transform .18s,color .18s}
.post-row:hover .arr{color:var(--orange);transform:translateX(4px)}
.recent{margin-top:clamp(44px,5vw,64px);max-width:72ch;border-top:1px solid var(--line)}
.recent h2{font-family:var(--mono);font-size:10.5px;letter-spacing:.2em;color:var(--steel);margin:22px 0 10px}
.recent ul{list-style:none;margin:0;padding:0}
.recent li{border-bottom:1px solid var(--line)}
.recent a{display:block;padding:14px 0;text-decoration:none;font-weight:600;color:#CFCFCF;transition:color .16s}
.recent a:hover{color:var(--orange)}
@media (max-width:640px){
  .post-row{grid-template-columns:minmax(0,1fr) 22px}
  .post-row time,.post-row div{grid-column:1}
  .post-row .arr{grid-column:2;grid-row:1/span 2}
}
"""

ARROW = ('<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">'
         '<path d="M4 12h15"/><path d="m13 6 6 6-6 6"/></svg>')

warnings: list[str] = []


def fail(message: str) -> None:
    sys.exit(f"blog build failed: {message}")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace('"', "&quot;"))


def nice_date(day: dt.date) -> str:
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def short_date(day: dt.date) -> str:
    return f"{day.day} {MONTHS[day.month - 1][:3]} {day.year}"


def first_sunday(year: int, month: int) -> dt.date:
    first = dt.date(year, month, 1)
    return first + dt.timedelta(days=(6 - first.weekday()) % 7)


def stamp(day: dt.date) -> str:
    """Midnight in Sydney as an Atom timestamp, without needing a time zone database."""
    summer = day > first_sunday(day.year, 10) or day <= first_sunday(day.year, 4)
    return f"{day.isoformat()}T00:00:00+{'11' if summer else '10'}:00"


# ---------------------------------------------------------------- sources --

def read_source(path: Path) -> tuple[dict[str, str], str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    match = re.match(r"---\n(.*?)\n---\n?(.*)\Z", text, re.S)
    if not match:
        fail(f"{rel(path)} must open with a block of 'key: value' lines between two --- lines")
    meta: dict[str, str] = {}
    for line in match.group(1).split("\n"):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, colon, value = line.partition(":")
        if not colon:
            fail(f"{rel(path)}: cannot read the line '{line}' (expected 'key: value')")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key.strip().lower()] = value
    return meta, match.group(2)


def need(meta: dict[str, str], key: str, path: Path) -> str:
    if not meta.get(key):
        fail(f"{rel(path)} has no '{key}:' line")
    return meta[key]


def parse_day(value: str, path: Path) -> dt.date:
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        fail(f"{rel(path)}: '{value}' is not a date; write it as 2026-11-30")
        raise


def image_size(path: Path) -> tuple[int, int] | None:
    """Pixel size of a PNG, JPEG or WebP, read from its header."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", data[16:24])
    if data[:2] == b"\xff\xd8":
        i = 2
        while i + 9 < len(data):
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height, width = struct.unpack(">HH", data[i + 5:i + 9])
                return width, height
            if marker in (0x01, 0xD8, 0xFF) or 0xD0 <= marker <= 0xD7:
                i += 2 if marker != 0xFF else 1
                continue
            i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return (1 + int.from_bytes(data[24:27], "little"),
                    1 + int.from_bytes(data[27:30], "little"))
        if kind == b"VP8 ":
            width, height = struct.unpack("<HH", data[26:30])
            return width & 0x3FFF, height & 0x3FFF
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    return None


def site_target(url: str) -> Path | None:
    """The file in dist/ that a root-relative address is served from (/faq is dist/faq.html)."""
    path = url.split("#")[0].split("?")[0].strip("/")
    if not path:
        return DIST / "index.html"
    for candidate in (DIST / path, DIST / f"{path}.html", DIST / path / "index.html"):
        if candidate.is_file():
            return candidate
    return None


def figure(attrs: dict[str, str], where: str, *, lead: bool = False) -> str:
    src = attrs.get("src", "")
    if not attrs.get("alt"):
        fail(f"{where}: the image {src} has no description; write ![what it shows]({src})")
    if not src.startswith("/"):
        fail(f"{where}: {src} must be a picture on this site, written from the root (/images/blog/...)")
    target = site_target(src)
    if not target:
        fail(f"{where}: {src} does not exist in dist/")
    size = ""
    found = image_size(target)
    if found:
        size = f' width="{found[0]}" height="{found[1]}"'
    else:
        warnings.append(f"{where}: could not read the size of {src}; use JPEG, PNG or WebP")
    hint = ' fetchpriority="high" decoding="async"' if lead else ' loading="lazy" decoding="async"'
    caption = f"<figcaption>{attrs['title']}</figcaption>" if attrs.get("title") else ""
    cls = ' class="post__lead frame"' if lead else ' class="frame"'
    return f'<figure{cls}><img src="{src}" alt="{attrs["alt"]}"{size}{hint}>{caption}</figure>'


def render_body(source: str, where: str) -> str:
    body = markdown.Markdown(extensions=["extra", "sane_lists"], output_format="html").convert(source)
    if re.search(r"<h1[ >]", body):
        fail(f"{where}: start headings at ## (the post title is the page's only top heading)")
    body = re.sub(
        r"<p><img ([^>]*?)\s*/?></p>",
        lambda m: figure(dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1))), where),
        body)
    if "<img" in re.sub(r"<figure.*?</figure>", "", body, flags=re.S):
        fail(f"{where}: put each picture on a line of its own")
    body = body.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    body = re.sub(r"<thead>.*?</thead>", lambda m: re.sub(r"<th(?=[ >])", '<th scope="col"', m.group(0)), body, flags=re.S)
    body = re.sub(r'<a href="(https?://(?!onpointmechanical\.com\.au)[^"]+)"', r'<a href="\1" rel="noopener"', body)
    for url in re.findall(r'(?:href|src)="(/[^"]*)"', body):
        if url.startswith("//") or url.startswith(("/blog/", "/blog#")) or url in ("/blog", "/"):
            continue                      # other posts are checked once every page is built
        if url.split("#")[0].split("?")[0].endswith(".html"):
            fail(f"{where}: write {url} without the .html; the site's addresses have none")
        if not site_target(url):
            fail(f"{where}: {url} does not exist on the site")
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿⭐⭕★☆]", body):
        fail(f"{where}: no emoji or star symbols in posts")
    return body


def localise(markup: str, prefix: str) -> str:
    """Posts are written with addresses from the site root ('/faq'). Rewrite them
    relative to the page, so the site works at the domain root, under a sub-path
    and from a local preview, the same as every other page on the site."""
    markup = re.sub(r'\b(href|src)="/"', rf'\1="{prefix}"', markup)
    return re.sub(r'\b(href|src)="/(?!/)([^"]+)"', rf'\1="{prefix}\2"', markup)


def rebase(markup: str) -> str:
    """Turn a root-level page's './x' addresses into '../x' for a page one folder down."""
    def fix(match: re.Match) -> str:
        attr, url = match.group(1), match.group(2)
        if re.match(r"[a-z][a-z0-9+.-]*:|[#/]", url) or not url:
            return match.group(0)
        if url.startswith("./"):
            url = url[2:]
        return f'{attr}="../{url}"'
    return re.sub(r'\b(href|src)="([^"]*)"', fix, markup)


@dataclass
class Post:
    slug: str
    title: str
    seo_title: str
    description: str
    date: dt.date
    updated: dt.date
    body: str
    minutes: int
    image: str = ""
    image_alt: str = ""

    @property
    def path(self) -> str:
        return f"blog/{self.slug}"

    @property
    def url(self) -> str:
        return f"{SITE}/{self.path}"


def load_posts() -> list[Post]:
    posts: list[Post] = []
    for path in sorted(CONTENT.glob("*.md")):
        if path.name.startswith("_"):
            continue
        meta, source = read_source(path)
        slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            fail(f"{rel(path)}: name the file like 2026-11-30-short-title.md "
                 "(lower-case letters, numbers and hyphens)")
        if slug in ("feed", "index") or any(p.slug == slug for p in posts):
            fail(f"{rel(path)}: the address blog/{slug} is already taken")
        title = need(meta, "title", path)
        description = need(meta, "description", path)
        day = parse_day(need(meta, "date", path), path)
        updated = parse_day(meta["updated"], path) if meta.get("updated") else day
        if updated < day:
            fail(f"{rel(path)}: 'updated' is earlier than 'date'")
        body = render_body(source, rel(path))
        words = len(re.sub(r"<[^>]+>", " ", body).split())
        post = Post(slug=slug, title=title, seo_title=meta.get("seo_title") or title,
                    description=description, date=day, updated=updated, body=body,
                    minutes=max(1, round(words / 220)))
        if meta.get("image"):
            post.image = "/" + meta["image"].lstrip("/")
            post.image_alt = need(meta, "image_alt", path)
            if not site_target(post.image):
                fail(f"{rel(path)}: {post.image} does not exist in dist/")
        if len(f"{post.seo_title} | {TITLE_SUFFIX}") > TITLE_MAX:
            warnings.append(f"{rel(path)}: the search title runs past {TITLE_MAX} characters; "
                            "add a shorter 'seo_title:' line")
        if not DESC_RANGE[0] <= len(description) <= DESC_RANGE[1]:
            warnings.append(f"{rel(path)}: the description is {len(description)} characters; "
                            f"aim for {DESC_RANGE[0]} to {DESC_RANGE[1]}")
        posts.append(post)
    return sorted(posts, key=lambda p: (p.date, p.slug), reverse=True)


# ------------------------------------------------- the site around the blog --

def site_pages() -> list[Path]:
    return sorted(p for p in DIST.rglob("*.html")
                  if p.relative_to(DIST).parts[0] != "blog" and p.name not in ("blog.html", "404.html"))


def with_blog_links(page: str) -> str:
    """Add Blog after 'Common questions' in the footer's Services list."""
    return re.sub(
        r'(<li><a href="([^"]*)faq">Common questions</a></li>)(?!<li><a href="\2blog")',
        r'\1<li><a href="\2blog">Blog</a></li>', page)


@dataclass
class Shell:
    head: list[str]          # theme, geo, icons, fonts, stylesheet and js-class lines
    share_image: str
    opening: str             # <body> through <main id="main">
    related: str             # the "Straight to it" services strip
    cta: str                 # the "Book it in" band
    closing: str             # </main> through </html>
    business: dict


def read_shell(text: str, cta_text: str) -> Shell:
    def grab(pattern: str, source: str, what: str, group: int = 0) -> str:
        found = re.search(pattern, source, re.S)
        if not found:
            fail(f"could not find {what}; the page layout has changed and "
                 "tools/blog/build.py needs updating to match")
        return found.group(group)

    business = json.loads(grab(r'<script type="application/ld\+json">(.*?)</script>', text,
                               f"the business schema in dist/{SHELL_PAGE}", 1))
    if not str(business.get("@id", "")).endswith("#business"):
        fail(f"the first structured data block in dist/{SHELL_PAGE} is not the business")
    business.pop("@context", None)
    keep = (r'<meta name="(?:theme-color|format-detection|geo\.[a-z]+)"[^>]*>'
            r'|<link rel="(?:icon|apple-touch-icon|manifest|preconnect|stylesheet)"[^>]*>'
            r'|<script>document\.documentElement\.className="js"</script>')
    opening = grab(r"<body>.*?<main id=\"main\">", text, f"the header in dist/{SHELL_PAGE}")
    closing = grab(r"</main>\s*<footer.*", text, f"the footer in dist/{SHELL_PAGE}")
    if 'blog">Blog</a>' not in closing:
        fail(f"dist/{SHELL_PAGE} has no Blog link in its footer")
    return Shell(
        head=re.findall(keep, text),
        share_image=grab(r'<meta property="og:image" content="([^"]*)">', text, "the share image", 1),
        opening=opening,
        related=grab(r'<section class="sec sec--steel sec--tight">.*?</section>', text,
                     f"the related-services strip in dist/{SHELL_PAGE}"),
        cta=grab(r'<section class="cta">.*?</section>', cta_text, f"the call-to-action band in dist/{CTA_PAGE}"),
        closing=closing,
        business=business,
    )


def head(shell: Shell, *, nested: bool, title: str, description: str, url: str, kind: str,
         image: str, css: str, graph: list[dict], extra: list[str] = ()) -> str:
    links = [rebase(line) if nested else line for line in shell.head]
    prefix = "../" if nested else "./"
    data = json.dumps({"@context": "https://schema.org", "@graph": [shell.business] + graph},
                      ensure_ascii=False).replace("</", "<\\/")
    stylesheet = [i for i, l in enumerate(links) if "assets/site." in l]
    at = stylesheet[0] + 1 if stylesheet else len(links)
    links[at:at] = [f'<link rel="stylesheet" href="{prefix}{css}">']
    return "\n".join([
        "<!DOCTYPE html>", '<html lang="en-AU">', "<head>", '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">',
        f"<title>{esc(title)}</title>",
        f'<meta name="description" content="{esc(description)}">',
        f'<link rel="canonical" href="{url}">',
        *[l for l in links if l.startswith("<meta")],
        f'<meta property="og:type" content="{kind}">',
        f'<meta property="og:site_name" content="{esc(SITE_NAME)}">',
        f'<meta property="og:title" content="{esc(title)}">',
        f'<meta property="og:description" content="{esc(description)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{image}">',
        '<meta property="og:locale" content="en_AU">',
        *extra,
        '<meta name="twitter:card" content="summary_large_image">',
        *[l for l in links if not l.startswith("<meta")],
        f'<link rel="alternate" type="application/atom+xml" title="{esc(SITE_NAME)} blog" href="{prefix}blog/feed.xml">',
        f'<script type="application/ld+json">{data}</script>',
        "</head>", ""])


def crumbs(trail: list[tuple[str, str]]) -> dict:
    return {"@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": n, "name": name, "item": item}
                                for n, (name, item) in enumerate(trail, 1)]}


# ------------------------------------------------------------------ pages --

def post_page(post: Post, posts: list[Post], shell: Shell, css: str) -> str:
    title = f"{post.seo_title} | {TITLE_SUFFIX}"
    image = f"{SITE}{post.image}" if post.image else shell.share_image
    graph = [
        {"@type": "BlogPosting", "@id": f"{post.url}#post", "headline": post.title, "url": post.url,
         "mainEntityOfPage": post.url, "description": post.description, "inLanguage": "en-AU",
         "author": {"@id": f"{SITE}/#business"}, "publisher": {"@id": f"{SITE}/#business"},
         "datePublished": post.date.isoformat(), "dateModified": post.updated.isoformat(), "image": image},
        crumbs([("Home", f"{SITE}/"), ("Blog", f"{SITE}/blog"), (post.title, post.url)]),
    ]
    extra = [f'<meta property="article:published_time" content="{post.date.isoformat()}">',
             f'<meta property="article:modified_time" content="{post.updated.isoformat()}">']
    top = head(shell, nested=True, title=title, description=post.description, url=post.url,
               kind="article", image=image, css=css, graph=graph, extra=extra)
    meta = f'<time datetime="{post.date.isoformat()}">{nice_date(post.date)}</time> · {post.minutes} min read'
    if post.updated != post.date:
        meta += f' · updated <time datetime="{post.updated.isoformat()}">{nice_date(post.updated)}</time>'
    lead = figure({"src": post.image, "alt": esc(post.image_alt)}, post.path, lead=True) if post.image else ""
    recent = ""
    others = [p for p in posts if p is not post][:RECENT]
    if others:
        items = "".join(f'<li><a href="/{p.path}">{esc(p.title)}</a></li>' for p in others)
        recent = f'\n    <aside class="recent" aria-label="More posts"><h2>More from the workshop</h2><ul>{items}</ul></aside>'
    main = f"""

<section class="phero phero--post">
  <div class="shell">
    <p class="crumbs"><a href="/">Home</a><span>/</span><a href="/blog">Blog</a></p>
    <p class="eyebrow">{meta}</p>
    <h1 class="h-lg">{esc(post.title)}</h1>
  </div>
</section>
<section class="sec sec--tight">
  <div class="shell">
    <article class="post">{lead}{post.body}</article>{recent}
  </div>
</section>
"""
    return (top + rebase(shell.opening) + localise(main, "../") + rebase(shell.related) + "\n"
            + rebase(shell.cta) + "\n" + rebase(shell.closing))


def index_page(posts: list[Post], shell: Shell, copy: dict[str, str], css: str) -> str:
    url = f"{SITE}/blog"
    title = f"{copy['seo_title']} | {TITLE_SUFFIX}"
    graph = [
        {"@type": "Blog", "@id": f"{url}#blog", "name": f"{SITE_NAME} blog", "url": url,
         "description": copy["description"], "inLanguage": "en-AU", "publisher": {"@id": f"{SITE}/#business"},
         "blogPost": [{"@type": "BlogPosting", "headline": p.title, "url": p.url,
                       "datePublished": p.date.isoformat()} for p in posts]},
        crumbs([("Home", f"{SITE}/"), ("Blog", url)]),
    ]
    top = head(shell, nested=False, title=title, description=copy["description"], url=url,
               kind="website", image=shell.share_image, css=css, graph=graph,
               extra=[] if posts else ['<meta name="robots" content="noindex">'])   # kept out of search until there is something in it
    rows = "".join(
        f'\n      <a class="post-row" href="/{p.path}"><time datetime="{p.date.isoformat()}">{short_date(p.date)}</time>'
        f"<div><h3>{esc(p.title)}</h3><p>{esc(p.description)}</p></div>{ARROW}</a>" for p in posts)
    listing = (f'<div class="post-rows">{rows}\n    </div>' if posts
               else '<p class="lede">Nothing has been published yet.</p>')
    heading = "<br>".join(esc(line.strip()) for line in copy["heading"].split("|"))
    main = f"""

<section class="phero">
  <div class="shell">
    <p class="crumbs"><a href="/">Home</a><span>/</span>Blog</p>
    <p class="eyebrow">{esc(copy.get("eyebrow", "Blog"))}</p>
    <h1 class="h-lg">{heading}</h1>
    <p class="lede">{esc(copy["lede"])}</p>
  </div>
</section>
<section class="sec sec--tight">
  <div class="shell">
    {listing}
  </div>
</section>
"""
    return top + shell.opening + localise(main, "./") + shell.related + "\n" + shell.cta + "\n" + shell.closing


def feed(posts: list[Post], copy: dict[str, str]) -> str:
    newest = max((p.updated for p in posts), default=dt.date(2026, 11, 29))
    entries = "".join(
        f"<entry><title>{esc(p.title)}</title><link href=\"{p.url}\"/><id>{p.url}</id>"
        f"<published>{stamp(p.date)}</published><updated>{stamp(p.updated)}</updated>"
        f"<summary>{esc(p.description)}</summary></entry>\n" for p in posts)
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en-AU">\n'
        f"<title>{esc(SITE_NAME)} blog</title><subtitle>{esc(copy['lede'])}</subtitle>\n"
        f'<link href="{SITE}/blog/feed.xml" rel="self"/><link href="{SITE}/blog"/><id>{SITE}/blog</id>\n'
        f"<updated>{stamp(newest)}</updated><author><name>{esc(SITE_NAME)}</name><uri>{SITE}/</uri></author>\n"
        f"{entries}</feed>\n")


def sitemap_xml(text: str, posts: list[Post]) -> str:
    text = re.sub(rf"<url><loc>{re.escape(SITE)}/blog(?:/[^<]*)?</loc>.*?</url>\n", "", text)
    if not posts:
        return text
    def entry(loc: str, day: dt.date, priority: str) -> str:
        return f"<url><loc>{loc}</loc><lastmod>{day.isoformat()}</lastmod><priority>{priority}</priority></url>\n"
    block = entry(f"{SITE}/blog", max(p.updated for p in posts), "0.6")
    block += "".join(entry(p.url, p.updated, "0.5") for p in posts)
    if "</urlset>" not in text:
        fail("dist/sitemap.xml has no closing </urlset>")
    return text.replace("</urlset>", block + "</urlset>", 1)


# ------------------------------------------------------------------- build --

def check_links(outputs: dict[str, str]) -> None:
    for path, markup in outputs.items():
        if not path.endswith(".html"):
            continue
        folder = (DIST / path).parent
        for url in re.findall(r'(?:href|src)="([^"#?]*)[^"]*"', markup):
            if not url or re.match(r"[a-z][a-z0-9+.-]*:", url):
                continue
            if url.startswith("/"):
                fail(f"dist/{path} has an address that starts at the domain root: {url}")
            target = (folder / url).resolve()
            if target != DIST.resolve() and DIST.resolve() not in target.parents:
                fail(f"dist/{path} links outside the site: {url}")
            inside = target.relative_to(DIST.resolve()).as_posix()
            if inside in (".", ""):
                continue
            options = (inside, f"{inside}.html", f"{inside}/index.html")
            if any(o in outputs or (DIST / o).is_file() for o in options):
                continue
            fail(f"dist/{path} links to {url}, which does not exist")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the onpointmechanical.com.au blog.")
    parser.add_argument("--check", action="store_true", help="change nothing; exit 1 if the output is stale")
    parser.add_argument("--prune", action="store_true", help="delete blog pages whose source file is gone")
    args = parser.parse_args()

    index_source = CONTENT / "_index.md"
    if not index_source.is_file():
        fail("content/blog/_index.md is missing")
    copy, _ = read_source(index_source)
    for key in ("heading", "seo_title", "description", "lede"):
        need(copy, key, index_source)
    posts = load_posts()

    outputs: dict[str, str] = {}
    pages = {p.relative_to(DIST).as_posix(): p.read_text(encoding="utf-8") for p in site_pages()}
    for path, text in pages.items():
        linked = with_blog_links(text)
        if linked != text:
            outputs[path] = pages[path] = linked
    for name in (SHELL_PAGE, CTA_PAGE):
        if name not in pages:
            fail(f"the blog borrows its layout from dist/{name}, which cannot be found")
    shell = read_shell(pages[SHELL_PAGE], pages[CTA_PAGE])

    css = f"assets/blog.{hashlib.sha1(BLOG_CSS.encode('utf-8')).hexdigest()[:10]}.css"
    outputs[css] = BLOG_CSS
    outputs["blog.html"] = index_page(posts, shell, copy, css)
    for post in posts:
        outputs[f"{post.path}.html"] = post_page(post, posts, shell, css)
    outputs["blog/feed.xml"] = feed(posts, copy)
    outputs["sitemap.xml"] = sitemap_xml((DIST / "sitemap.xml").read_text(encoding="utf-8"), posts)

    orphans = [p.relative_to(DIST).as_posix() for p in sorted((DIST / "blog").glob("*.html"))
               if p.relative_to(DIST).as_posix() not in outputs]
    orphans += [p.relative_to(DIST).as_posix() for p in sorted((DIST / "assets").glob("blog.*.css"))
                if p.relative_to(DIST).as_posix() != css]
    stale = [path for path, text in outputs.items()
             if not (DIST / path).is_file() or (DIST / path).read_text(encoding="utf-8") != text]

    if args.check:
        problems = [f"out of date: dist/{p}" for p in stale] + [f"no source: dist/{p}" for p in orphans]
        if problems:
            sys.exit("blog output is stale; run python3 tools/blog/build.py\n  " + "\n  ".join(problems))
        print(f"blog output is up to date ({len(posts)} post{'' if len(posts) == 1 else 's'})")
        return

    page_orphans = [p for p in orphans if p.startswith("blog/")]
    if page_orphans and not args.prune:
        fail("these pages have no source file any more: " + ", ".join(page_orphans) + ". A published "
             "address should not just vanish: restore the source, or re-run with --prune and add "
             "a line for the old address to dist/_redirects")

    for path in stale:
        target = DIST / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(outputs[path], encoding="utf-8", newline="\n")
    for path in orphans:
        (DIST / path).unlink()
    check_links(outputs)

    for line in warnings:
        print(f"  note: {line}")
    print(f"blog built: {len(posts)} post{'' if len(posts) == 1 else 's'}, {len(stale)} files written"
          + (f", {len(orphans)} removed" if orphans else ""))


if __name__ == "__main__":
    main()
