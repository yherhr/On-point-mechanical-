# -*- coding: utf-8 -*-
"""
On Point Mechanical & PDR — static site generator.
Run:  python3 gen/build.py      Output: dist/
All copy lives in data.py. This file is structure, style and behaviour only.
"""
import os, re, shutil, html, hashlib, math
from datetime import date
import data as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GEN = os.path.join(ROOT, "gen")
IMG_SRC = os.path.join(GEN, "img")
DIST = os.path.join(ROOT, "docs")
TODAY = date.today().isoformat()

BIZ = D.BIZ
ADDR_ONE_LINE = f"{BIZ['street']}, {BIZ['suburb']} {BIZ['state']} {BIZ['postcode']}"

# ════════════════════════════════════════════════════════════ small helpers
def rel(depth):
    """Depth-relative prefix. Keeps the site working at a domain root, on a
    GitHub Pages sub-path, and from the local filesystem."""
    return "./" if depth == 0 else "../" * depth

def esc(s):
    return html.escape(str(s), quote=True)

def write(path, content):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

# ════════════════════════════════════════════════════════════ icons (inline SVG only — no emoji anywhere)
def _svg(body, sw="1.6"):
    return ('<svg class="ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" '
            'aria-hidden="true" focusable="false">' + body + '</svg>')

ICONS = {
    "phone": _svg('<path d="M6.5 3h3l1.5 4-2 1.4a12 12 0 0 0 5.6 5.6L16 12l4 1.5v3a2 2 0 0 1-2.2 2A16.5 16.5 0 0 1 3.5 5.2 2 2 0 0 1 5.5 3Z"/>'),
    "mail": _svg('<rect x="2.5" y="4.5" width="19" height="15"/><path d="m2.5 6.5 9.5 7 9.5-7"/>'),
    "pin": _svg('<path d="M12 21s7-6.3 7-11a7 7 0 1 0-14 0c0 4.7 7 11 7 11Z"/><circle cx="12" cy="10" r="2.6"/>'),
    "clock": _svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5.3l3.3 2"/>'),
    "arrow": _svg('<path d="M4 12h15"/><path d="m13 6 6 6-6 6"/>'),
    "check": _svg('<path d="m4 12.5 5 5L20 6.5"/>', sw="2"),
    "board": _svg('<rect x="3" y="4" width="18" height="16"/><path d="M6 8.5h12M6 12h4.6c1 0 1.4 3 2.6 3s1.6-3 2.6-3H18M6 15.5h12"/>'),
    "rod": _svg('<path d="M3 20 14 9"/><path d="m12.5 7.5 4 4"/><path d="M16 4.5 19.5 8 17 10.5 13.5 7Z"/>'),
    "spanner": _svg('<path d="M15.5 3.5a5 5 0 0 0-5.9 6.6L3.6 16a2.1 2.1 0 0 0 3 3l5.9-6a5 5 0 0 0 6.6-5.9l-3.1 3.1-2.9-.6-.6-2.9Z"/>'),
    "gauge": _svg('<path d="M4 18a9 9 0 1 1 16 0"/><path d="m12 14 4-4"/><circle cx="12" cy="15" r="1.4"/>'),
    "book": _svg('<path d="M4 5.5A2 2 0 0 1 6 3.5h13v14H6a2 2 0 0 0-2 2Z"/><path d="M4 19.5a2 2 0 0 1 2-2h13v3H6a2 2 0 0 1-2-1Z"/>'),
    "cloud": _svg('<path d="M7.5 17.5a4 4 0 0 1-.4-8 5.5 5.5 0 0 1 10.6 1.3 3.4 3.4 0 0 1-.7 6.7Z"/><path d="M9 20.5v1M12.5 20v1.5M16 20.5v1"/>'),
    "shield": _svg('<path d="M12 3 5 6v5.5c0 4.3 3 8 7 9.5 4-1.5 7-5.2 7-9.5V6Z"/><path d="m9 12 2 2 4-4"/>'),
    "facebook": _svg('<path d="M14.5 8.5V6.9c0-.8.4-1.4 1.4-1.4H17V2.8h-2.3c-2.5 0-3.6 1.6-3.6 3.7v2H9v2.9h2.1V21h3.4v-9.6h2.3l.4-2.9Z" fill="currentColor" stroke="none"/>'),
    "instagram": _svg('<rect x="3.2" y="3.2" width="17.6" height="17.6" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.1" cy="6.9" r="1.1" fill="currentColor" stroke="none"/>'),
}
SERVICE_ICON = {
    "paintless-dent-removal": "rod",
    "hail-damage-repair": "cloud",
    "mechanical-repairs": "spanner",
    "logbook-servicing": "book",
    "performance-and-tuning": "gauge",
}

def star_row(n=5):
    """Star ratings as real inline SVG paths — never a ★ text glyph."""
    star = ('<svg class="star" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
            '<path d="m12 2.6 2.9 5.9 6.5.95-4.7 4.6 1.1 6.5L12 17.5 6.2 20.5l1.1-6.5-4.7-4.6 6.5-.95Z"/></svg>')
    return '<span class="stars" role="img" aria-label="%d out of 5">%s</span>' % (n, star * n)

# ════════════════════════════════════════════════════════════ images
# Real photos go in gen/img/ with the filenames used in data.py. Anything
# missing gets a branded stripe-board placeholder written to the same path
# (as .svg) so preview is never broken and nothing ever 404s.
NEEDED = []

def _placeholder_svg(label, w=1600, h=1000):
    """Missing-photo placeholder drawn from the logo: shield bracket + ute."""
    sw, sh = w * 0.34, h * 0.52
    sx, sy = (w - sw) / 2, (h - sh) / 2 - h * 0.03
    uw = sw * 0.66
    us = uw / UTE_W
    ux, uy = sx + (sw - uw) / 2, sy + sh * 0.30
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="#0B0B0B"/>'
            f'<path d="M{sx:.0f} {sy:.0f} H{sx+sw:.0f} V{sy+sh*0.68:.0f} '
            f'L{sx+sw/2:.0f} {sy+sh:.0f} L{sx:.0f} {sy+sh*0.68:.0f} Z" '
            f'fill="none" stroke="#2A2A2A" stroke-width="{max(4, w/200):.0f}"/>'
            f'<g transform="translate({ux:.1f} {uy:.1f}) scale({us:.4f})" opacity="0.30">'
            f'<path d="{UTE_D}" fill="#D86B2A" fill-rule="evenodd"/></g>'
            f'<text x="{w/2:.0f}" y="{h-52}" fill="#5A5A5A" font-family="monospace" '
            f'font-size="{max(18, w/56):.0f}" letter-spacing="6" text-anchor="middle">'
            f'PHOTO — {esc(label).upper()}</text></svg>')

def _prepare(src, out, tw, th):
    """Crop a source photo to fill a slot, redact customer plates, downsize and
    re-encode. Straight off the camera these are 8-17MB each; the site needs
    ~150KB. Cropping happens here rather than via object-fit so the subject is
    chosen deliberately — the portrait shots lose two thirds of their height
    going into a landscape slot, and centre-cropping them lands on a wheel."""
    from PIL import Image, ImageOps, ImageFilter
    im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
    W, H = im.size

    for x0, y0, x1, y1 in getattr(D, "REDACT", {}).get(os.path.basename(src), []):
        box = (int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H))
        patch = im.crop(box)
        k = max(6, (box[2] - box[0]) // 8)
        im.paste(patch.resize((max(1, patch.width // k), max(1, patch.height // k)),
                              Image.BILINEAR).resize(patch.size, Image.NEAREST), box)

    fx, fy = getattr(D, "FOCUS", {}).get(os.path.basename(src), (0.5, 0.5))
    want = tw / th
    if W / H > want:                      # source too wide — trim the sides
        cw, ch = int(H * want), H
    else:                                 # source too tall — trim top/bottom
        cw, ch = W, int(W / want)
    left = min(max(int(fx * W - cw / 2), 0), W - cw)
    top = min(max(int(fy * H - ch / 2), 0), H - ch)
    im = im.crop((left, top, left + cw, top + ch))

    ow = min(tw, D.IMG_MAX_W)
    im = im.resize((ow, max(1, round(ow / want))), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.0, percent=55, threshold=3))
    im.save(out, "JPEG", quality=D.IMG_QUALITY, optimize=True, progressive=True)


_IMG_CACHE = {}

def image(name, label, depth, w=1600, h=1000):
    """Depth-relative src for a slot. Real photos are processed into a derivative
    sized for that slot; anything not supplied yet gets a branded placeholder so
    preview is never broken."""
    if not name:
        return ""
    out_dir = os.path.join(DIST, "assets", "img")
    os.makedirs(out_dir, exist_ok=True)
    src = os.path.join(IMG_SRC, name)
    if os.path.exists(src):
        stem = os.path.splitext(name)[0].lower().replace(" ", "-").replace("_", "-")
        stem = re.sub(r"-+", "-", stem).strip("-")
        fn = f"{stem}-{w}x{h}.jpg"
        key = (name, w, h)
        if key not in _IMG_CACHE:
            _prepare(src, os.path.join(out_dir, fn), w, h)
            _IMG_CACHE[key] = fn
        return rel(depth) + "assets/img/" + fn
    stem = os.path.splitext(name)[0] + ".svg"
    with open(os.path.join(out_dir, stem), "w", encoding="utf-8") as f:
        f.write(_placeholder_svg(label, w, h))
    if name not in NEEDED:
        NEEDED.append(name)
    return rel(depth) + "assets/img/" + stem

# ════════════════════════════════════════════════════════════ CSS
CSS = r"""
/*  On Point Mechanical & PDR
    Built from the logo: their black (#070707), their orange (#D86B2A),
    their bracket grey (#737373), and the squared Eurostile-family letterforms
    of the wordmark. The shield bracket that frames the ute in the logo becomes
    the framing system for the whole site — dividers, image corners, the hero.
    The one interactive idea stays: a PDR reflection board, restyled in their
    colours, because that is literally how the trade finds a dent.            */

:root{
  --ink:#070707;        /* their exact logo black */
  --carbon:#0E0E0E;     /* raised panel */
  --carbon-2:#161616;
  --orange:#D86B2A;     /* their exact logo orange */
  --orange-lift:#EC7E36;
  --steel:#737373;      /* their exact bracket grey */
  --white:#FFFFFF;
  --dim:#9A9A9A;
  --line:rgba(255,255,255,.11);
  --line-hard:rgba(115,115,115,.75);

  --display:"Michroma","Eurostile","Square721 BT","Bank Gothic",Tahoma,sans-serif;
  --body:"Barlow","Helvetica Neue",Helvetica,Arial,sans-serif;
  --mono:"JetBrains Mono",ui-monospace,"SFMono-Regular",Menlo,Consolas,monospace;

  --pad:clamp(20px,5vw,64px);
  --measure:60ch;
  --shell:1320px;
}

*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-padding-top:92px}
[id]{scroll-margin-top:92px}
body{
  margin:0;background:var(--ink);color:var(--white);
  font-family:var(--body);font-size:17px;line-height:1.68;
  font-weight:400;-webkit-font-smoothing:antialiased;overflow-x:hidden;
}
img,svg{max-width:100%;display:block}
img{height:auto}
a{color:inherit}
h1,h2,h3,h4{margin:0;font-weight:400;overflow-wrap:break-word}
h1,h2{font-family:var(--display);text-transform:uppercase;line-height:1.16;
  letter-spacing:.005em}
h3{font-family:var(--body);font-weight:600;line-height:1.25;letter-spacing:.005em}
p{margin:0 0 1.05em}
p:last-child{margin-bottom:0}
::selection{background:var(--orange);color:#fff}

.shell{max-width:var(--shell);margin-inline:auto;padding-inline:var(--pad)}
.ic{width:1em;height:1em;flex:none}
.band__icon,.point__ic,.rel-card>.ic{display:block}
.band__icon .ic,.point__ic .ic{width:100%;height:100%}
.sr{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;
    clip:rect(0 0 0 0);white-space:nowrap;border:0}
:focus-visible{outline:2px solid var(--orange);outline-offset:3px}

/* ── the bracket: their shield, used as the divider ─────────────────── */
.rule{display:flex;align-items:center;padding:clamp(26px,3.4vw,44px) 0}
.rule i{flex:1;height:2px;background:var(--steel);opacity:.55}
.rule svg{width:54px;height:20px;flex:none;stroke:var(--steel);stroke-width:2;
  fill:none;opacity:.55}

/* ── corner brackets on media, echoing the logo frame ───────────────── */
.frame{position:relative}
.frame::before,.frame::after{content:"";position:absolute;width:clamp(18px,2.4vw,32px);
  height:clamp(18px,2.4vw,32px);border:2px solid var(--steel);pointer-events:none;z-index:2}
.frame::before{top:-2px;left:-2px;border-right:0;border-bottom:0}
.frame::after{bottom:-2px;right:-2px;border-left:0;border-top:0}

/* ── type scale (Michroma is wide — sizes are tuned to it) ──────────── */
.eyebrow{font-family:var(--mono);font-size:11px;letter-spacing:.24em;
  text-transform:uppercase;color:var(--orange);margin:0 0 18px;font-weight:500}
.eyebrow--mute{color:var(--steel)}
.h-xl{font-size:clamp(19px,3.1vw,38px)}
.h-lg{font-size:clamp(18px,2.5vw,30px)}
.h-md{font-size:clamp(15px,1.8vw,21px)}
.lede{font-size:clamp(16.5px,1.5vw,20px);color:#CFCFCF;max-width:var(--measure)}
.small{font-size:14.5px;color:var(--steel)}
.data{font-family:var(--mono);font-size:12.5px;letter-spacing:.06em;color:var(--steel)}

/* ── buttons ────────────────────────────────────────────────────────── */
.btn{display:inline-flex;align-items:center;gap:10px;padding:15px 26px;
  font-family:var(--body);font-weight:600;font-size:14.5px;letter-spacing:.09em;
  text-transform:uppercase;text-decoration:none;border:2px solid transparent;
  cursor:pointer;transition:background .18s,color .18s,border-color .18s,transform .18s}
.btn .ic{width:17px;height:17px}
.btn--primary{background:var(--orange);color:#fff;border-color:var(--orange)}
.btn--primary:hover{background:var(--orange-lift);border-color:var(--orange-lift);
  transform:translateY(-2px)}
.btn--ghost{background:transparent;color:var(--white);border-color:var(--line-hard)}
.btn--ghost:hover{border-color:var(--orange);color:var(--orange);transform:translateY(-2px)}
.btn--dark{background:var(--ink);color:var(--white);border-color:var(--ink)}
.btn--dark:hover{background:#000;border-color:#000;transform:translateY(-2px)}
.btn-row{display:flex;flex-wrap:wrap;gap:12px;margin-top:30px}

/* ── header ─────────────────────────────────────────────────────────── */
.hdr{position:sticky;top:0;z-index:60;background:rgba(7,7,7,.94);
  backdrop-filter:blur(10px);border-bottom:2px solid rgba(115,115,115,.4)}
.hdr__in{display:flex;align-items:center;gap:22px;min-height:78px}
.brand{display:flex;align-items:center;gap:14px;text-decoration:none;flex:none}
.brand__mark{width:52px;height:52px;flex:none}
.brand__txt{display:flex;flex-direction:column;line-height:1}
.brand__name{font-family:var(--display);font-size:13px;letter-spacing:.05em;
  text-transform:uppercase;white-space:nowrap}
.brand__sub{font-family:var(--mono);font-size:8.2px;letter-spacing:.2em;
  color:var(--steel);text-transform:uppercase;margin-top:6px;white-space:nowrap}
.nav{margin-left:auto;display:flex;align-items:center;gap:2px}
.nav a{text-decoration:none;font-size:14px;font-weight:500;letter-spacing:.03em;
  white-space:nowrap;
  padding:9px 12px;color:#CFCFCF;transition:color .16s,background .16s}
.nav a:hover{color:var(--white);background:rgba(255,255,255,.06)}
.nav a[aria-current]{color:var(--orange)}
.hdr__call{display:inline-flex;align-items:center;gap:9px;text-decoration:none;
  font-family:var(--mono);font-size:13px;padding:11px 16px;
  border:2px solid var(--line-hard);margin-left:8px;white-space:nowrap;
  transition:border-color .16s,color .16s}
.hdr__call:hover{border-color:var(--orange);color:var(--orange)}
.burger{display:none;margin-left:auto;background:none;border:2px solid var(--line-hard);
  color:var(--white);width:48px;height:46px;align-items:center;justify-content:center;
  cursor:pointer}
.burger .ic{width:22px;height:22px}

/* ── hero ───────────────────────────────────────────────────────────── */
.hero{position:relative;padding:clamp(44px,6.5vw,84px) 0 clamp(38px,5.5vw,68px);
  border-bottom:1px solid var(--line)}
.hero__grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.92fr);
  gap:clamp(30px,4.5vw,64px);align-items:center}
.hero h1{margin-bottom:24px}
.hero h1 em{font-style:normal;color:var(--orange)}
.hero__ute{width:min(100%,420px);margin-bottom:26px;opacity:.95}
.hero__chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:32px}
.chip{display:inline-flex;align-items:center;gap:8px;font-family:var(--mono);
  font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--steel);
  border:1px solid var(--line);padding:8px 13px}
.chip .ic{width:14px;height:14px;color:var(--orange)}

/* ── the instrument: reflection board ───────────────────────────────── */
.board{background:var(--carbon);border:2px solid rgba(115,115,115,.5);padding:14px 14px 0}
.board__stage{position:relative;touch-action:none;cursor:grab;background:#000}
.board__stage:active{cursor:grabbing}
.board__stage svg{width:100%;height:auto;display:block}
.board__read{display:grid;grid-template-columns:repeat(3,1fr);
  border-top:1px solid var(--line);margin-top:14px}
.board__cell{padding:14px 6px 16px;border-right:1px solid var(--line)}
.board__cell:last-child{border-right:0}
.board__k{font-family:var(--mono);font-size:9.4px;letter-spacing:.18em;
  text-transform:uppercase;color:var(--steel);display:block;margin-bottom:7px}
.board__v{font-family:var(--mono);font-size:16px;color:var(--white);
  font-variant-numeric:tabular-nums}
.board__v.is-ok{color:var(--orange)}
.board__ctl{display:flex;gap:10px;padding:0 0 14px}
.board__btn{flex:1;background:transparent;border:2px solid var(--line-hard);
  color:var(--white);font-family:var(--body);font-weight:600;font-size:12.5px;
  letter-spacing:.12em;text-transform:uppercase;padding:12px;cursor:pointer;
  transition:border-color .16s,color .16s}
.board__btn:hover{border-color:var(--orange);color:var(--orange)}
.board__btn[disabled]{opacity:.45;cursor:default}

/* ── section frame ──────────────────────────────────────────────────── */
.sec{padding:clamp(52px,7vw,96px) 0}
.sec--tight{padding:clamp(38px,4.6vw,64px) 0}
.sec--steel{background:var(--carbon)}
.sec__head{max-width:800px;margin-bottom:clamp(32px,4vw,54px)}
.sec__head p{margin-top:18px}

/* ── service bands ──────────────────────────────────────────────────── */
.band{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);
  align-items:center;gap:clamp(26px,4vw,60px);
  padding:clamp(34px,4.4vw,58px) 0;border-top:1px solid var(--line)}
.band:last-of-type{border-bottom:1px solid var(--line)}
.band__media{position:relative;aspect-ratio:16/10;overflow:hidden;background:#000}
.band__media img{width:100%;height:100%;object-fit:cover;
  transition:transform .7s cubic-bezier(.2,.7,.3,1)}
.band:hover .band__media img{transform:scale(1.035)}
.band__tag{position:absolute;left:0;top:0;background:var(--orange);color:#fff;
  font-family:var(--mono);font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;
  padding:7px 12px;z-index:3}
.band__body h3{font-family:var(--display);text-transform:uppercase;font-weight:400;
  font-size:clamp(15.5px,1.8vw,22px);line-height:1.2;margin-bottom:18px}
.band__body h3 a{text-decoration:none}
.band__body h3 a:hover{color:var(--orange)}
.band__link{display:inline-flex;align-items:center;gap:9px;margin-top:22px;
  font-weight:600;font-size:13.5px;letter-spacing:.1em;text-transform:uppercase;
  text-decoration:none;color:var(--orange);border-bottom:2px solid transparent;
  padding-bottom:3px;transition:border-color .18s,gap .18s}
.band__link:hover{border-color:var(--orange);gap:14px}
.band--flip .band__media{order:2}
.band__icon{width:30px;height:30px;color:var(--orange);margin-bottom:18px}

/* ── process ────────────────────────────────────────────────────────── */
.steps{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;
  background:var(--line);border:1px solid var(--line)}
.step{background:var(--ink);padding:clamp(24px,2.6vw,34px)}
.sec--steel .step{background:var(--carbon)}
.step__n{font-family:var(--mono);font-size:11px;letter-spacing:.2em;
  color:var(--orange);display:block;margin-bottom:20px}
.step h3{font-size:18px;margin-bottom:11px}
.step p{font-size:15px;color:var(--dim);margin:0}

/* ── point rows ─────────────────────────────────────────────────────── */
.points{border-top:1px solid var(--line)}
.point{display:grid;grid-template-columns:38px minmax(0,1fr);gap:20px;
  padding:26px 0;border-bottom:1px solid var(--line);align-items:start}
.point__ic{width:24px;height:24px;color:var(--orange);margin-top:3px}
.point h3{font-size:18.5px;margin-bottom:8px}
.point p{color:var(--dim);font-size:15.5px;margin:0}

/* ── three-up ───────────────────────────────────────────────────────── */
.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:clamp(22px,3vw,44px)}
.trio h3{font-size:17.5px;margin-bottom:10px}
.trio p{color:var(--dim);font-size:15.5px;margin:0}
.trio__bar{width:34px;height:3px;background:var(--orange);margin-bottom:18px}

/* ── triage tool ────────────────────────────────────────────────────── */
.triage{background:var(--carbon);border:2px solid rgba(115,115,115,.5);
  padding:clamp(24px,3.2vw,42px)}
.triage__q{border-top:1px solid var(--line);padding:24px 0}
.triage__q:first-of-type{border-top:0;padding-top:0}
.triage__q h3{font-size:18px;margin-bottom:6px}
.triage__help{font-size:14px;color:var(--dim);margin-bottom:16px}
.triage__opts{display:flex;flex-wrap:wrap;gap:9px}
.triage__opt{background:transparent;border:2px solid var(--line-hard);
  color:var(--white);font-family:var(--body);font-size:14px;font-weight:500;
  padding:11px 17px;cursor:pointer;transition:all .16s}
.triage__opt:hover{border-color:var(--white)}
.triage__opt[aria-pressed="true"]{background:var(--orange);border-color:var(--orange);
  color:#fff}
.triage__out{margin-top:26px;border-top:2px solid var(--line-hard);padding-top:26px}
.triage__verdict{font-family:var(--display);text-transform:uppercase;
  font-size:clamp(15px,1.9vw,22px);line-height:1.2;margin-bottom:14px;color:var(--orange)}
.triage__note{color:var(--dim);font-size:15.5px;max-width:56ch}
.triage__out[hidden]{display:none}

/* ── before / after comparator ──────────────────────────────────────── */
.compare{position:relative;overflow:hidden;touch-action:none;
  border:2px solid rgba(115,115,115,.5);background:#000;user-select:none}
.compare img{width:100%;display:block;pointer-events:none}
.compare__after{position:absolute;inset:0;clip-path:inset(0 50% 0 0)}
.compare__after img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.compare__grip{position:absolute;top:0;bottom:0;left:50%;width:2px;
  background:var(--orange);transform:translateX(-1px);pointer-events:none}
.compare__knob{position:absolute;top:50%;left:50%;width:46px;height:46px;
  transform:translate(-50%,-50%);border:2px solid var(--orange);
  background:rgba(7,7,7,.8);display:grid;place-items:center;pointer-events:none;
  color:var(--orange)}
.compare__knob .ic{width:20px;height:20px}
.compare__lbl{position:absolute;bottom:12px;font-family:var(--mono);font-size:10.5px;
  letter-spacing:.16em;text-transform:uppercase;background:rgba(7,7,7,.85);
  padding:6px 10px;pointer-events:none}
.compare__lbl--b{left:12px}
.compare__lbl--a{right:12px;color:var(--orange)}

/* ── before / after pair ────────────────────────────────────────────── */
.ba{display:grid;grid-template-columns:1fr 1fr;gap:clamp(12px,1.6vw,22px)}
.ba__item{margin:0;position:relative;background:#000;overflow:hidden}
.ba__item img{width:100%;height:100%;object-fit:cover;display:block}
.ba__tag{position:absolute;left:0;bottom:0;font-family:var(--mono);font-size:11px;
  letter-spacing:.18em;text-transform:uppercase;background:rgba(7,7,7,.9);
  color:var(--white);padding:8px 13px;z-index:3}
.ba__tag--a{background:var(--orange);color:#fff}
.ba figcaption{margin:0}

/* ── gallery ────────────────────────────────────────────────────────── */
.filters{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:30px}
.filter{background:transparent;border:2px solid var(--line-hard);color:#CFCFCF;
  font-family:var(--mono);font-size:11px;letter-spacing:.14em;text-transform:uppercase;
  padding:10px 16px;cursor:pointer;transition:all .16s}
.filter:hover{border-color:var(--white);color:var(--white)}
.filter[aria-pressed="true"]{background:var(--orange);border-color:var(--orange);
  color:#fff}
.grid-g{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
.shot{position:relative;overflow:hidden;background:#000;aspect-ratio:4/3;margin:0}
.shot img{width:100%;height:100%;object-fit:cover;transition:transform .6s}
.shot:hover img{transform:scale(1.04)}
.shot figcaption{position:absolute;left:0;bottom:0;right:0;
  background:linear-gradient(transparent,rgba(0,0,0,.92));
  padding:28px 14px 12px;font-size:13.5px;color:#DEDEDE}
.shot__tag{position:absolute;left:0;top:0;background:rgba(7,7,7,.9);
  color:var(--orange);font-family:var(--mono);font-size:10px;letter-spacing:.16em;
  text-transform:uppercase;padding:6px 10px;z-index:3}
.shot[hidden]{display:none}

/* ── FAQ: native <details>, so it still opens with JS off ───────────── */
.faq{border-top:1px solid var(--line);max-width:900px}
.faq details{border-bottom:1px solid var(--line)}
.faq summary{list-style:none;cursor:pointer;padding:22px 44px 22px 0;position:relative;
  font-family:var(--body);font-weight:600;font-size:17.5px;line-height:1.35;
  transition:color .16s}
.faq summary::-webkit-details-marker{display:none}
.faq summary:hover{color:var(--orange)}
.faq summary::after{content:"";position:absolute;right:8px;top:29px;width:12px;height:12px;
  border-right:2px solid var(--orange);border-bottom:2px solid var(--orange);
  transform:rotate(45deg);transition:transform .2s}
.faq details[open] summary::after{transform:rotate(-135deg);top:33px}
.faq p{color:var(--dim);font-size:16px;max-width:68ch;padding:0 44px 26px 0;margin:0}

/* ── towns ──────────────────────────────────────────────────────────── */
.towns{display:grid;grid-template-columns:repeat(2,1fr);gap:1px;
  background:var(--line);border:1px solid var(--line)}
.town{background:var(--ink);padding:22px 24px;text-decoration:none;display:block;
  transition:background .18s}
.sec--steel .town{background:var(--carbon)}
.town:hover{background:var(--carbon-2)}
.town__top{display:flex;align-items:baseline;justify-content:space-between;gap:14px}
.town__n{font-family:var(--display);text-transform:uppercase;font-size:15px;
  letter-spacing:.02em}
.town__m{font-family:var(--mono);font-size:11.5px;color:var(--orange);white-space:nowrap}
.town p{font-size:14.5px;color:var(--dim);margin:10px 0 0}

/* ── reviews ────────────────────────────────────────────────────────── */
.stars{display:inline-flex;gap:3px}
.star{width:15px;height:15px;fill:var(--orange)}
.quote{border-left:3px solid var(--orange);padding-left:24px}
.quote p{font-size:clamp(18px,2vw,24px);line-height:1.45;color:var(--white)}

/* ── contact / form ─────────────────────────────────────────────────── */
.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.85fr);
  gap:clamp(30px,4.5vw,64px);align-items:start}
.form{display:grid;gap:16px}
.field{display:grid;gap:8px}
.field label{font-family:var(--mono);font-size:10.5px;letter-spacing:.16em;
  text-transform:uppercase;color:var(--steel)}
.field input,.field select,.field textarea{
  background:var(--carbon);border:2px solid var(--line-hard);color:var(--white);
  font-family:var(--body);font-size:16px;padding:13px 15px;width:100%;
  border-radius:0;transition:border-color .16s}
.field textarea{min-height:132px;resize:vertical}
.field select option{background:#0E0E0E;color:#fff}
.field input:focus,.field select:focus,.field textarea:focus{
  border-color:var(--orange);outline:none}
.field input::placeholder,.field textarea::placeholder{color:#6A6A6A}
.field--2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.form__note{font-size:13px;color:var(--steel)}
.det{border-top:1px solid var(--line)}
.det__row{display:grid;grid-template-columns:26px minmax(0,1fr);gap:16px;
  padding:18px 0;border-bottom:1px solid var(--line);align-items:start}
.det__row .ic{width:19px;height:19px;color:var(--orange);margin-top:4px}
.det__row a{text-decoration:none;border-bottom:1px solid var(--line-hard)}
.det__row a:hover{border-color:var(--orange);color:var(--orange)}
.det__k{font-family:var(--mono);font-size:10.5px;letter-spacing:.16em;
  text-transform:uppercase;color:var(--steel);display:block;margin-bottom:6px}
.hours{width:100%;border-collapse:collapse;font-size:15px}
.hours th,.hours td{text-align:left;padding:11px 0;border-bottom:1px solid var(--line);
  font-weight:400}
.hours th{color:var(--dim)}
.hours td{text-align:right;font-family:var(--mono);font-size:13.5px}
.map{border:2px solid rgba(115,115,115,.5);background:var(--carbon);
  aspect-ratio:21/9;max-height:460px;width:100%}
.map iframe{width:100%;height:100%;border:0;display:block;filter:grayscale(.4) contrast(1.05)}
.lockup{width:min(100%,300px);height:auto;margin-bottom:30px}

/* ── CTA band ───────────────────────────────────────────────────────── */
.cta{background:var(--orange);color:#fff}
.cta h2{color:#fff;margin-bottom:16px}
.cta p{color:rgba(255,255,255,.9);max-width:52ch}
.cta__in{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:32px;
  align-items:center;padding:clamp(38px,4.6vw,64px) 0}
.cta .btn-row{margin-top:0}

/* ── page hero ──────────────────────────────────────────────────────── */
.phero{padding:clamp(38px,5vw,72px) 0 0}
.phero__grid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,.9fr);
  gap:clamp(28px,4vw,56px);align-items:end}
.phero h1{margin-bottom:22px}
.phero__media{aspect-ratio:16/10;overflow:hidden;background:#000}
.phero__media img{width:100%;height:100%;object-fit:cover}
.crumbs{font-family:var(--mono);font-size:11px;letter-spacing:.12em;
  text-transform:uppercase;color:var(--steel);margin-bottom:26px}
.crumbs a{text-decoration:none}
.crumbs a:hover{color:var(--orange)}
.crumbs span{color:#4A4A4A;margin:0 8px}

/* ── related strip ──────────────────────────────────────────────────── */
.rel-strip{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;
  background:var(--line);border:1px solid var(--line)}
.rel-strip--5{grid-template-columns:repeat(5,1fr)}
.rel-card{background:var(--ink);padding:24px;text-decoration:none;
  transition:background .18s}
.sec--steel .rel-card{background:var(--carbon)}
.rel-card:hover{background:var(--carbon-2)}
.rel-card>.ic{width:24px;height:24px;color:var(--orange);margin-bottom:16px}
.rel-card h3{font-size:16.5px;margin-bottom:6px}
.rel-card p{font-size:14px;color:var(--steel);margin:0}

/* ── footer ─────────────────────────────────────────────────────────── */
.ftr{background:#040404;border-top:2px solid rgba(115,115,115,.4);
  padding:clamp(44px,5.2vw,68px) 0 30px}
.ftr__grid{display:grid;grid-template-columns:1.5fr 1fr 1fr 1.2fr;
  gap:clamp(26px,3.5vw,48px)}
.ftr h4{font-family:var(--mono);font-size:10.5px;letter-spacing:.2em;
  text-transform:uppercase;color:var(--steel);margin:0 0 18px;font-weight:500}
.ftr ul{list-style:none;margin:0;padding:0;display:grid;gap:11px}
.ftr a{text-decoration:none;color:#CFCFCF;font-size:15px}
.ftr a:hover{color:var(--orange)}
.ftr__blurb{font-size:14.5px;color:var(--dim);margin-top:18px;max-width:34ch}
.ftr__logo{width:min(100%,215px);height:auto}
.ftr__social{display:flex;gap:10px;margin-top:20px}
.ftr__social a{width:44px;height:44px;border:2px solid var(--line-hard);
  display:grid;place-items:center;transition:border-color .16s,color .16s}
.ftr__social a:hover{border-color:var(--orange);color:var(--orange)}
.ftr__social .ic{width:18px;height:18px}
.ftr__base{display:flex;flex-wrap:wrap;gap:14px 26px;justify-content:space-between;
  align-items:center;border-top:1px solid var(--line);margin-top:44px;padding-top:24px;
  font-size:13px;color:var(--steel)}
.ftr__base a{font-size:13px;color:var(--steel)}

/* ── 404 ────────────────────────────────────────────────────────────── */
.nf{min-height:56svh;display:grid;align-content:center;
  padding:clamp(46px,7vw,100px) 0}

/* ── motion ─────────────────────────────────────────────────────────── */
.js .reveal{opacity:0;transform:translateY(16px)}
.reveal.in{opacity:1;transform:none;
  transition:opacity .7s ease,transform .7s cubic-bezier(.2,.7,.3,1)}

/* ══ responsive ═══════════════════════════════════════════════════════ */
@media (max-width:1280px){
  .nav a{padding:9px 9px;font-size:13px}
  .hdr__call{padding:10px 12px;font-size:12px}
}
@media (max-width:1180px){
  .hdr__call{display:none}
  .brand__sub{display:none}
  .brand__mark{width:46px;height:46px}
}
@media (max-width:1120px){
  .hero__grid,.phero__grid,.split{grid-template-columns:1fr}
  .hero__grid{gap:38px}
  .steps,.rel-strip,.rel-strip--5{grid-template-columns:repeat(2,1fr)}
  .grid-g{grid-template-columns:repeat(2,1fr)}
  .ftr__grid{grid-template-columns:1fr 1fr}
}
@media (max-width:1080px){
  .nav,.hdr__call{display:none}
  .burger{display:flex}
  .nav.is-open{display:flex;position:absolute;left:0;right:0;top:100%;
    flex-direction:column;align-items:stretch;gap:0;background:#0A0A0A;
    border-bottom:2px solid rgba(115,115,115,.4);padding:8px 0 14px}
  .nav.is-open a{padding:14px var(--pad);font-size:16px}
  .nav.is-open .hdr__call{display:inline-flex;margin:10px var(--pad) 0;
    justify-content:center}
  .band,.band--flip .band__media{grid-template-columns:1fr;order:0}
  .band__media{order:-1}
  .trio{grid-template-columns:1fr;gap:26px}
  .towns{grid-template-columns:1fr}
  .cta__in{grid-template-columns:1fr;gap:24px}
}
@media (max-width:640px){
  body{font-size:16px}
  .ba{grid-template-columns:1fr}
  .steps,.rel-strip,.rel-strip--5{grid-template-columns:1fr}
  .grid-g{grid-template-columns:1fr}
  .field--2{grid-template-columns:1fr}
  .board__read{grid-template-columns:1fr}
  .board__cell{border-right:0;border-bottom:1px solid var(--line);padding:12px 4px}
  .board__cell:last-child{border-bottom:0}
  .compare__lbl{font-size:9.5px;padding:5px 8px;bottom:8px}
  .compare__lbl--b{left:8px} .compare__lbl--a{right:8px}
  .compare__knob{width:38px;height:38px}
  .btn{padding:14px 18px;font-size:13px;letter-spacing:.06em}
  .btn-row .btn{flex:1 1 100%;justify-content:center}
  .rule svg{width:40px}
}
@media (max-width:560px){
  .ftr__grid{grid-template-columns:1fr;gap:32px}
  .ftr__base{flex-direction:column;align-items:flex-start;gap:10px}
  .hero__chips .chip{font-size:10px;padding:7px 10px}
  .shot__tag,.band__tag{font-size:9.5px;padding:5px 8px;letter-spacing:.12em}
  .town__top{flex-wrap:wrap}
  .frame::before,.frame::after{width:16px;height:16px}
}
@media (max-width:420px){
  .h-xl{font-size:clamp(17px,5.2vw,22px)}
  .h-lg{font-size:clamp(17px,5.2vw,22px)}
  .brand__name{font-size:11.5px}
  .brand__mark{width:40px;height:40px}
}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation-duration:.001ms!important;transition-duration:.001ms!important}
  .js .reveal{opacity:1;transform:none}
}
@media print{
  .hdr,.ftr,.cta,.board__ctl,.btn-row{display:none}
  body{background:#fff;color:#000}
}
"""

# ════════════════════════════════════════════════════════════ JS
JS = r"""
(function(){
  'use strict';
  var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion:reduce)').matches;

  /* ── mobile nav ─────────────────────────────────────────────── */
  var burger = document.querySelector('.burger'), nav = document.getElementById('nav');
  if (burger && nav) {
    burger.addEventListener('click', function(){
      var open = nav.classList.toggle('is-open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function(e){
      if (e.target.tagName === 'A') { nav.classList.remove('is-open');
        burger.setAttribute('aria-expanded','false'); }
    });
  }

  /* ── scroll reveal ──────────────────────────────────────────── */
  var rev = document.querySelectorAll('.reveal');
  if (rev.length && 'IntersectionObserver' in window && !RM) {
    var io = new IntersectionObserver(function(en){
      en.forEach(function(x){ if (x.isIntersecting){ x.target.classList.add('in'); io.unobserve(x.target); } });
    }, {rootMargin:'0px 0px -8% 0px'});
    rev.forEach(function(el){ io.observe(el); });
  } else { rev.forEach(function(el){ el.classList.add('in'); }); }

  /* ══ THE REFLECTION BOARD ══════════════════════════════════════
     A PDR tech finds a dent by reflecting a striped board onto the
     panel: where the metal is low, the lines bend. This draws that.  */
  var board = document.getElementById('board');
  if (board) {
    var svg   = board.querySelector('svg'),
        gLines= board.querySelector('#boardLines'),
        stage = board.querySelector('.board__stage'),
        outD  = document.getElementById('bDepth'),
        outP  = document.getElementById('bPos'),
        outV  = document.getElementById('bVerdict'),
        btn   = document.getElementById('bPush'),
        hint  = board.querySelector('.board__hint');
    var W = 640, H = 420, N = 13, GAP = H/(N+1);
    var dent = {x: W*0.56, y: H*0.47, a: 0, s: 74};
    var TARGET_A = 30, raf = null, repaired = false;

    for (var i=0;i<N;i++){
      var p = document.createElementNS('http://www.w3.org/2000/svg','path');
      p.setAttribute('stroke','#F0F1F3');
      p.setAttribute('stroke-width', (GAP*0.40).toFixed(1));
      p.setAttribute('fill','none');
      p.setAttribute('stroke-linecap','butt');
      p.setAttribute('opacity', 0.90 - Math.abs(i-(N-1)/2)/N*0.42);
      gLines.appendChild(p);
    }
    var paths = gLines.querySelectorAll('path');

    function draw(){
      var STEP = 16;
      for (var i=0;i<N;i++){
        var y0 = GAP*(i+1), d = 'M 0 ' + y0.toFixed(1);
        for (var x=STEP; x<=W; x+=STEP){
          var dx = x - dent.x, dy = y0 - dent.y;
          var g = Math.exp(-(dx*dx + dy*dy)/(2*dent.s*dent.s));
          var off = dent.a * g * (dy/dent.s) * 1.5;
          d += ' L ' + x + ' ' + (y0 + off).toFixed(2);
        }
        paths[i].setAttribute('d', d);
      }
      var mm = (dent.a/TARGET_A*0.9);
      outD.textContent = mm.toFixed(1) + ' mm';
      outP.textContent = Math.round(dent.x/W*100) + ' / ' + Math.round(dent.y/H*100);
      if (mm < 0.05){ outV.textContent = 'Straight'; outV.classList.add('is-ok'); }
      else { outV.textContent = mm > 0.55 ? 'Dent found' : 'Slight low'; outV.classList.remove('is-ok'); }
    }

    function animate(from, to, ms, done){
      if (RM){ dent.a = to; draw(); if(done) done(); return; }
      var t0 = performance.now();
      cancelAnimationFrame(raf);
      (function tick(now){
        var t = Math.min(1,(now-t0)/ms), e = 1-Math.pow(1-t,3);
        dent.a = from + (to-from)*e; draw();
        if (t<1) raf = requestAnimationFrame(tick); else if (done) done();
      })(t0);
    }

    function setBtn(){
      btn.textContent = repaired ? 'Put it back' : 'Push it out';
    }

    btn.addEventListener('click', function(){
      btn.disabled = true;
      if (!repaired){ animate(dent.a, 0, 1100, function(){ repaired = true; setBtn(); btn.disabled = false; }); }
      else { animate(0, TARGET_A, 700, function(){ repaired = false; setBtn(); btn.disabled = false; }); }
    });

    function move(e){
      if (repaired) return;
      var r = stage.getBoundingClientRect();
      var cx = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
      var cy = (e.touches ? e.touches[0].clientY : e.clientY) - r.top;
      dent.x = Math.max(60, Math.min(W-60, cx / r.width * W));
      dent.y = Math.max(50, Math.min(H-50, cy / r.height * H));
      if (hint) hint.style.opacity = '0';
      draw();
    }
    var down = false;
    stage.addEventListener('pointerdown', function(e){ down = true; stage.setPointerCapture(e.pointerId); move(e); });
    stage.addEventListener('pointermove', function(e){ if (down) move(e); });
    stage.addEventListener('pointerup',   function(){ down = false; });
    stage.addEventListener('pointercancel',function(){ down = false; });
    stage.addEventListener('keydown', function(e){
      var k = e.key, step = 22;
      if (k==='ArrowLeft')  dent.x = Math.max(60, dent.x-step);
      else if (k==='ArrowRight') dent.x = Math.min(W-60, dent.x+step);
      else if (k==='ArrowUp')    dent.y = Math.max(50, dent.y-step);
      else if (k==='ArrowDown')  dent.y = Math.min(H-50, dent.y+step);
      else return;
      e.preventDefault(); if (hint) hint.style.opacity='0'; draw();
    });

    setBtn(); draw();
    if (RM){ dent.a = TARGET_A; draw(); }
    else { setTimeout(function(){ animate(0, TARGET_A, 900); }, 420); }
  }

  /* ── PDR triage ─────────────────────────────────────────────── */
  var tri = document.getElementById('triage');
  if (tri) {
    var VERDICTS = JSON.parse(tri.getAttribute('data-verdicts'));
    var picks = {};
    tri.addEventListener('click', function(e){
      var b = e.target.closest('.triage__opt'); if (!b) return;
      var q = b.getAttribute('data-q');
      tri.querySelectorAll('.triage__opt[data-q="'+q+'"]').forEach(function(o){
        o.setAttribute('aria-pressed', o === b ? 'true' : 'false');
      });
      picks[q] = parseInt(b.getAttribute('data-w'), 10);
      var qs = tri.querySelectorAll('.triage__q').length;
      if (Object.keys(picks).length < qs) return;
      var sum = 0; for (var k in picks) sum += picks[k];
      for (var i=0;i<VERDICTS.length;i++){
        if (sum >= VERDICTS[i][0] && sum <= VERDICTS[i][1]){
          document.getElementById('tVerdict').textContent = VERDICTS[i][2];
          document.getElementById('tNote').textContent = VERDICTS[i][3];
          var out = document.getElementById('tOut');
          out.hidden = false;
          if (!out.dataset.seen){ out.dataset.seen = '1';
            out.scrollIntoView({behavior: RM ? 'auto' : 'smooth', block:'nearest'}); }
          break;
        }
      }
    });
  }

  /* ── before / after comparator ──────────────────────────────── */
  document.querySelectorAll('.compare').forEach(function(c){
    var after = c.querySelector('.compare__after'),
        grip  = c.querySelector('.compare__grip'),
        knob  = c.querySelector('.compare__knob'), on = false;
    function set(pct){
      pct = Math.max(3, Math.min(97, pct));
      after.style.clipPath = 'inset(0 ' + (100-pct) + '% 0 0)';
      grip.style.left = pct + '%'; knob.style.left = pct + '%';
      c.setAttribute('aria-valuenow', Math.round(pct));
    }
    function at(e){
      var r = c.getBoundingClientRect();
      var x = (e.touches ? e.touches[0].clientX : e.clientX) - r.left;
      set(x / r.width * 100);
    }
    c.addEventListener('pointerdown', function(e){ on = true; c.setPointerCapture(e.pointerId); at(e); });
    c.addEventListener('pointermove', function(e){ if (on) at(e); });
    c.addEventListener('pointerup', function(){ on = false; });
    c.addEventListener('pointercancel', function(){ on = false; });
    c.addEventListener('keydown', function(e){
      var v = parseFloat(c.getAttribute('aria-valuenow') || 50);
      if (e.key === 'ArrowLeft')  { set(v-5); e.preventDefault(); }
      if (e.key === 'ArrowRight') { set(v+5); e.preventDefault(); }
    });
    set(50);
  });

  /* ── gallery filters ────────────────────────────────────────── */
  var fw = document.querySelector('.filters');
  if (fw) {
    fw.addEventListener('click', function(e){
      var b = e.target.closest('.filter'); if (!b) return;
      var tag = b.getAttribute('data-tag');
      fw.querySelectorAll('.filter').forEach(function(x){
        x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      document.querySelectorAll('.shot').forEach(function(s){
        s.hidden = !(tag === 'all' || s.getAttribute('data-tag') === tag); });
    });
  }

  /* ── booking form ───────────────────────────────────────────── */
  var form = document.getElementById('bookForm');
  if (form && form.getAttribute('data-mode') === 'mailto') {
    form.addEventListener('submit', function(e){
      e.preventDefault();
      var f = new FormData(form), lines = [];
      f.forEach(function(v,k){ if (k.charAt(0) !== '_' && v) lines.push(k + ': ' + v); });
      window.location.href = 'mailto:' + form.getAttribute('data-to')
        + '?subject=' + encodeURIComponent('Website enquiry — ' + (f.get('Job type') || 'General'))
        + '&body=' + encodeURIComponent(lines.join('\n'));
    });
  }

  /* ── current year ───────────────────────────────────────────── */
  var y = document.getElementById('yr'); if (y) y.textContent = new Date().getFullYear();
})();
"""

# ════════════════════════════════════════════════════════════ brand mark
UTE_VB, UTE_D = open(os.path.join(GEN, "brand", "ute-path.txt"), encoding="utf-8").read().split("\n", 1)
UTE_W, UTE_H = [int(v) for v in UTE_VB.split()]
UTE_D = UTE_D.strip()

def ute_svg(cls="ute", fill="var(--orange)"):
    """Their ute silhouette, vectorised from the supplied logo artwork."""
    return (f'<svg class="{cls}" viewBox="0 0 {UTE_W} {UTE_H}" xmlns="http://www.w3.org/2000/svg" '
            'aria-hidden="true" focusable="false">'
            f'<path d="{UTE_D}" fill="{fill}" fill-rule="evenodd"/></svg>')

def mark(depth, cls="brand__mark"):
    """The logo emblem: the grey shield bracket with the orange ute inside."""
    inner_h = 100 * UTE_H / UTE_W
    y = 50 - inner_h / 2
    return (f'<svg class="{cls}" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg" '
            'aria-hidden="true" focusable="false">'
            '<path d="M10 12 H110 V78 L60 110 L10 78 Z" fill="none" stroke="#737373" stroke-width="8"/>'
            f'<g transform="translate(20 {y * 0.62 + 26:.1f}) scale({80 / UTE_W:.4f})">'
            f'<path d="{UTE_D}" fill="#D86B2A" fill-rule="evenodd"/></g>'
            '</svg>')

def bracket_rule():
    """Divider drawn from the bottom point of their shield."""
    return ('<div class="rule" aria-hidden="true"><i></i>'
            '<svg viewBox="0 0 54 20"><path d="M0 2 H16 L27 17 L38 2 H54"/></svg>'
            '<i></i></div>')

NAV = [("index.html", "Home", 0)]  # replaced below

def nav_items():
    items = [(f"services/{s['slug']}.html", s["nav"]) for s in D.SERVICES]
    return [("index.html", "Home")] + items + [
        ("gallery.html", "Gallery"),
        ("service-areas.html", "Areas"),
        ("about.html", "About"),
        ("contact.html", "Contact"),
    ]

# ════════════════════════════════════════════════════════════ page shell
def head(depth, title, desc, path, extra_ld=None, og_img=None):
    r = rel(depth)
    canon = SITE_URL + "/" + path.replace("index.html", "").lstrip("/")
    if canon.endswith("/index.html"):
        canon = canon[:-10]
    ld = {
        "@context": "https://schema.org",
        "@type": "AutoRepair",
        "@id": SITE_URL + "/#business",
        "name": BIZ["name"],
        "url": SITE_URL + "/",
        "telephone": BIZ["phone_display"],
        "contactPoint": [{"@type": "ContactPoint", "telephone": BIZ["mobile_display"],
                          "contactType": "customer service"}],
        "email": BIZ["email"],
        "image": SITE_URL + "/assets/img/og.png",
        "priceRange": "$$",
        "address": {"@type": "PostalAddress", "streetAddress": BIZ["street"],
                    "addressLocality": BIZ["suburb"], "addressRegion": BIZ["state"],
                    "postalCode": BIZ["postcode"], "addressCountry": "AU"},
        "geo": {"@type": "GeoCoordinates", "latitude": BIZ["lat"], "longitude": BIZ["lng"]},
        "areaServed": [{"@type": "City", "name": t["name"]} for t in D.TOWNS],
        "sameAs": [s["url"] for s in D.SOCIAL],
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification",
             "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
             "opens": "08:00", "closes": "17:00"}],
        "identifier": {"@type": "PropertyValue", "name": "NSW Motor Vehicle Repairer Licence",
                       "value": BIZ["licence"]},
    }
    import json
    blocks = [json.dumps(ld, ensure_ascii=False)]
    if extra_ld:
        blocks.append(json.dumps(extra_ld, ensure_ascii=False))
    ldjson = "".join('<script type="application/ld+json">%s</script>' % b for b in blocks)
    robots_meta = ("\n<meta name=\"robots\" content=\"noindex,nofollow\">"
                   if getattr(D, "DRAFT", False) else "")
    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canon)}">
<meta name="theme-color" content="#070707">{robots_meta}
<meta name="format-detection" content="telephone=no">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(BIZ['name'])}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(canon)}">
<meta property="og:image" content="{SITE_URL}/assets/img/og.png">
<meta property="og:locale" content="en_AU">
<meta name="twitter:card" content="summary_large_image">
<meta name="geo.region" content="AU-NSW">
<meta name="geo.placename" content="{esc(BIZ['suburb'])}">
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="icon" href="{r}favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="{r}apple-touch-icon.png">
<link rel="manifest" href="{r}site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&family=Michroma&display=swap">
<link rel="stylesheet" href="{r}assets/site.css">
<script>document.documentElement.className="js"</script>
{ldjson}
</head>
<body>
<a class="sr" href="#main">Skip to content</a>
"""

def header(depth, active):
    r = rel(depth)
    links = "".join(
        '<a href="%s%s"%s>%s</a>' % (r, href, ' aria-current="page"' if href == active else "", esc(label))
        for href, label in nav_items())
    return f"""<header class="hdr">
<div class="shell hdr__in">
  <a class="brand" href="{r}index.html" aria-label="{esc(BIZ['name'])} — home">
    {mark(depth)}
    <span class="brand__txt">
      <span class="brand__name">On&nbsp;Point</span>
      <span class="brand__sub">Mechanical &amp; PDR</span>
    </span>
  </a>
  <button class="burger" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu">
    {_svg('<path d="M4 7h16M4 12h16M4 17h16"/>', sw="1.8")}
  </button>
  <nav class="nav" id="nav" aria-label="Main">
    {links}
    <a class="hdr__call" href="tel:{BIZ['phone_tel']}">{ICONS['phone']}{esc(BIZ['phone_display'])}</a>
  </nav>
</div>
</header>
<main id="main">
"""

def cta_band(depth, title="Book it in", body=None):
    body = body or ("Call the workshop or send the details through. We will tell you "
                    "whether it is a paintless job before you drive anywhere.")
    return f"""<section class="cta">
<div class="shell cta__in">
  <div>
    <h2 class="h-lg">{esc(title)}</h2>
    <p>{esc(body)}</p>
  </div>
  <div class="btn-row">
    <a class="btn btn--dark" href="tel:{BIZ['phone_tel']}">{ICONS['phone']}{esc(BIZ['phone_display'])}</a>
    <a class="btn btn--dark" href="{rel(depth)}contact.html">{ICONS['arrow']}Send details</a>
  </div>
</div>
</section>"""

def footer(depth):
    r = rel(depth)
    svc = "".join('<li><a href="%sservices/%s.html">%s</a></li>' % (r, s["slug"], esc(s["title"]))
                  for s in D.SERVICES)
    towns = "".join('<li><a href="%sareas/%s.html">%s</a></li>' % (r, t["slug"], esc(t["name"]))
                    for t in D.TOWNS[:6])
    social = "".join('<a href="%s" rel="noopener" target="_blank" aria-label="%s">%s</a>'
                     % (s["url"], esc(s["label"]), ICONS[s["icon"]]) for s in D.SOCIAL)
    hours = "".join("<li>%s <span class=\"data\">%s</span></li>" % (esc(a), esc(b)) for a, b in D.HOURS)
    return f"""</main>
<footer class="ftr">
<div class="shell">
  <div class="ftr__grid">
    <div>
      <a href="{r}index.html" aria-label="{esc(BIZ['name'])} — home">
        <img class="ftr__logo" src="{r}assets/img/logo.png" alt="{esc(BIZ['name'])}"
             width="839" height="784" loading="lazy">
      </a>
      <p class="ftr__blurb">{esc(BIZ['tagline'])} Paintless dent removal and a full mechanical workshop on Main Street, Mittagong.</p>
      <div class="ftr__social">{social}</div>
    </div>
    <div><h4>Services</h4><ul>{svc}<li><a href="{r}faq.html">Common questions</a></li></ul></div>
    <div><h4>Areas</h4><ul>{towns}<li><a href="{r}service-areas.html">All areas</a></li></ul></div>
    <div>
      <h4>Workshop</h4>
      <ul>
        <li><a href="https://www.google.com/maps/search/?api=1&amp;query={esc(BIZ['map_query']).replace(' ', '+').replace(',', '%2C')}" target="_blank" rel="noopener">{esc(ADDR_ONE_LINE)}</a></li>
        <li><a href="tel:{BIZ['phone_tel']}">{esc(BIZ['phone_display'])}</a></li>
        <li><a href="tel:{BIZ['mobile_tel']}">{esc(BIZ['mobile_display'])}</a></li>
        <li><a href="mailto:{BIZ['email']}">{esc(BIZ['email'])}</a></li>
      </ul>
      <h4 style="margin-top:26px">Hours</h4>
      <ul>{hours}</ul>
    </div>
  </div>
  <div class="ftr__base">
    <span>&copy; <span id="yr">{date.today().year}</span> {esc(BIZ['name'])} · Licensed NSW repairer {esc(BIZ['licence'])}</span>
    <span>Site by <a href="https://yherhr.github.io/Max-Portfolio/" target="_blank" rel="noopener">Max Builds Websites</a></span>
  </div>
</div>
</footer>
<script src="{r}assets/site.js" defer></script>
</body>
</html>"""

def page(depth, path, title, desc, body, active, extra_ld=None):
    write(path, head(depth, title, desc, path, extra_ld) + header(depth, active) + body + footer(depth))

SITE_URL = D.SITE.rstrip("/")

# ════════════════════════════════════════════════════════════ components
def board_widget():
    """Hero instrument — a live PDR reflection board."""
    return f"""<div class="board" id="board">
  <div class="board__stage" tabindex="0" role="application"
       aria-label="Reflection board. Drag or use the arrow keys to move the dent across the panel.">
    <svg viewBox="0 0 640 420" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="pnl" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stop-color="#1A1A1A"/><stop offset="1" stop-color="#050505"/>
        </linearGradient>
      </defs>
      <rect width="640" height="420" fill="url(#pnl)"/>
      <g id="boardLines"></g>
    </svg>
  </div>
  <div class="board__read">
    <div class="board__cell"><span class="board__k">Depth</span><span class="board__v" id="bDepth">0.0 mm</span></div>
    <div class="board__cell"><span class="board__k">Position x / y</span><span class="board__v" id="bPos">56 / 47</span></div>
    <div class="board__cell"><span class="board__k">Reading</span><span class="board__v" id="bVerdict">Straight</span></div>
  </div>
  <div class="board__ctl"><button class="board__btn" type="button" id="bPush">Push it out</button></div>
</div>"""

def band(s, depth, flip):
    img = image(s["img"], s["nav"], depth)
    ic = ICONS[SERVICE_ICON[s["slug"]]]
    href = f'{rel(depth)}services/{s["slug"]}.html'
    return f"""<article class="band{' band--flip' if flip else ''} reveal">
  <div class="band__media frame">
    <span class="band__tag">{esc(s['kicker'])}</span>
    <img src="{img}" alt="{esc(s['img_alt'])}" loading="lazy" width="1600" height="1000">
  </div>
  <div class="band__body">
    <span class="band__icon">{ic}</span>
    <h3><a href="{href}">{esc(s['title'])}</a></h3>
    <p class="lede">{esc(s['lede'])}</p>
    <a class="band__link" href="{href}">See the detail {ICONS['arrow']}</a>
  </div>
</article>"""

def trio(items):
    out = []
    for t, b in items:
        out.append(f'<div class="reveal"><div class="trio__bar"></div><h3>{esc(t)}</h3><p>{esc(b)}</p></div>')
    return '<div class="trio">%s</div>' % "".join(out)

def related(depth, exclude=None, cls=""):
    cards = []
    for s in D.SERVICES:
        if s["slug"] == exclude:
            continue
        cards.append(
            f'<a class="rel-card" href="{rel(depth)}services/{s["slug"]}.html">'
            f'{ICONS[SERVICE_ICON[s["slug"]]]}<h3>{esc(s["title"])}</h3>'
            f'<p>{esc(s["kicker"])}</p></a>')
    return '<div class="rel-strip%s">%s</div>' % (cls, "".join(cards))

def crumbs(depth, trail):
    parts = []
    for label, href in trail[:-1]:
        parts.append(f'<a href="{rel(depth)}{href}">{esc(label)}</a><span>/</span>')
    parts.append(esc(trail[-1][0]))
    return '<p class="crumbs">%s</p>' % "".join(parts)

# ════════════════════════════════════════════════════════════ HOME
def build_home():
    d = 0
    bands = "".join(band(s, d, i % 2 == 1) for i, s in enumerate(D.SERVICES))
    steps = [
        ("Read the panel", "A striped board goes over the damage. Where the metal is low the lines bend, and that bend tells us the shape, depth and edges of the dent."),
        ("Get in behind", "Trim, a light, and the smallest access we can find. Sometimes a door card, sometimes an existing hole in the frame."),
        ("Push and relax", "Hundreds of small pushes with a rod, each one read back under the board. The metal goes home in stages, never in one shove."),
        ("Check it under light", "Board back on, panel read from every angle. If a line still bends, it is not finished."),
    ]
    stephtml = "".join(
        f'<div class="step reveal"><span class="step__n">{i+1:02d}</span><h3>{esc(t)}</h3><p>{esc(b)}</p></div>'
        for i, (t, b) in enumerate(steps))
    towns = "".join(
        f'<a class="town" href="{rel(d)}areas/{t["slug"]}.html">'
        f'<span class="town__top"><span class="town__n">{esc(t["name"])}</span>'
        f'<span class="town__m">{esc(t["mins"])} min</span></span>'
        f'<p>{esc(t["blurb"])}</p></a>' for t in D.TOWNS)

    reviews = ""
    if D.REVIEWS:
        q, n, sub = D.REVIEWS[0]
        rest = "".join(
            f'<div class="reveal"><div class="trio__bar"></div><p style="color:#C9CED6">{esc(rq)}</p>'
            f'<p class="data" style="margin-top:12px">{esc(rn)} · {esc(rs)}</p></div>'
            for rq, rn, rs in D.REVIEWS[1:4])
        reviews = f"""<section class="sec sec--steel">
  <div class="shell">
    <div class="sec__head"><p class="eyebrow">What people say</p>
      <div class="quote">{star_row()}<p>{esc(q)}</p>
      <p class="data" style="margin-top:14px">{esc(n)} · {esc(sub)}</p></div></div>
    <div class="trio">{rest}</div>
  </div></section>"""

    body = f"""
<section class="hero">
  <div class="shell hero__grid">
    <div>
      <p class="eyebrow">{esc(BIZ['suburb'])} · Southern Highlands · Licence {esc(BIZ['licence'])}</p>
      {ute_svg("hero__ute")}
      <h1 class="h-xl">A dent is<br>light bent<br><em>wrong</em>.</h1>
      <p class="lede">Paintless dent removal, a full mechanical workshop and an engine build bench, all on Main Street. We push the metal back where it started and leave your factory paint exactly where the factory left it.</p>
      <div class="btn-row">
        <a class="btn btn--primary" href="{rel(0)}services/paintless-dent-removal.html">{ICONS['rod']}Dent removal</a>
        <a class="btn btn--ghost" href="tel:{BIZ['phone_tel']}">{ICONS['phone']}{esc(BIZ['phone_display'])}</a>
      </div>
      <div class="hero__chips">
        <span class="chip">{ICONS['shield']}No filler, no respray</span>
        <span class="chip">{ICONS['clock']}Most dents same day</span>
        <span class="chip">{ICONS['pin']}82 Main St, Mittagong</span>
      </div>
    </div>
    <div>{board_widget()}
      <p class="small" style="margin-top:14px">This is how the job actually starts. Move the dent, then push it out.</p>
    </div>
  </div>
</section>

<section class="sec">
  <div class="shell">
    <div class="sec__head">
      <p class="eyebrow">What we do</p>
      <h2 class="h-lg">Two trades,<br>one shop.</h2>
      <p class="lede">The dent bench is where On Point started. The workshop grew around it, so the car that comes in for a service can leave with the door ding gone as well.</p>
    </div>
    {bands}
  </div>
</section>

{bracket_rule()}

<section class="sec sec--steel">
  <div class="shell">
    <div class="sec__head">
      <p class="eyebrow">How paintless works</p>
      <h2 class="h-lg">Four stages,<br>no paint.</h2>
      <p class="lede">People assume there is a trick to it. There is not — it is reading light, getting access, and a lot of very small pushes.</p>
    </div>
    {f'<div class="steps">{stephtml}</div>'}
  </div>
</section>

{reviews}

<section class="sec">
  <div class="shell">
    <div class="sec__head">
      <p class="eyebrow">Where we work</p>
      <h2 class="h-lg">Braemar to<br>Bundanoon.</h2>
      <p class="lede">Mittagong workshop, Southern Highlands customers. Drive times below are from your place to our roller door.</p>
    </div>
    <div class="towns">{towns}</div>
    <div class="btn-row"><a class="btn btn--ghost" href="{rel(0)}service-areas.html">{ICONS['pin']}All service areas</a></div>
  </div>
</section>

{cta_band(0)}
"""
    page(0, "index.html",
         "Paintless Dent Removal & Mechanic Mittagong | On Point",
         "Paintless dent removal, hail repair, logbook servicing, mechanical repairs and performance builds in Mittagong NSW. Licensed repairer MVRL64232 serving the Southern Highlands.",
         body, "index.html")

# ════════════════════════════════════════════════════════════ SERVICE PAGES
def triage_block():
    import json
    qs = []
    for q in D.TRIAGE["questions"]:
        opts = "".join(
            f'<button class="triage__opt" type="button" data-q="{q["id"]}" data-w="{w}" '
            f'aria-pressed="false">{esc(label)}</button>' for _, label, w in q["options"])
        qs.append(f'<div class="triage__q"><h3>{esc(q["q"])}</h3>'
                  f'<p class="triage__help">{esc(q["help"])}</p>'
                  f'<div class="triage__opts">{opts}</div></div>')
    vd = json.dumps(D.TRIAGE["verdicts"])
    return f"""<div class="triage" id="triage" data-verdicts='{esc(vd)}'>
  <p class="eyebrow">Quick check</p>
  <h2 class="h-md" style="margin-bottom:26px">Can it be pushed out?</h2>
  {"".join(qs)}
  <div class="triage__out" id="tOut" hidden>
    <p class="eyebrow eyebrow--mute">Likely answer</p>
    <p class="triage__verdict" id="tVerdict"></p>
    <p class="triage__note" id="tNote"></p>
    <div class="btn-row"><a class="btn btn--primary" href="{rel(1)}contact.html">{ICONS['arrow']}Send photos through</a></div>
  </div>
</div>"""

def compare_block(depth):
    c = D.COMPARE
    if not (c.get("before") and c.get("after")):
        return ""
    b = image(c["before"], "before", depth)
    a = image(c["after"], "after", depth)
    return f"""<div class="compare" tabindex="0" role="slider" aria-label="Before and after"
     aria-valuemin="0" aria-valuemax="100" aria-valuenow="50">
  <img src="{b}" alt="Panel before paintless dent removal" loading="lazy" width="1600" height="1000">
  <div class="compare__after"><img src="{a}" alt="The same panel after paintless dent removal" loading="lazy" width="1600" height="1000"></div>
  <span class="compare__grip"></span>
  <span class="compare__knob">{_svg('<path d="M9 6 4 12l5 6M15 6l5 6-5 6"/>')}</span>
  <span class="compare__lbl compare__lbl--b">Before</span>
  <span class="compare__lbl compare__lbl--a">After</span>
</div>
<p class="small" style="margin-top:12px">{esc(c['caption'])} Drag the handle, or use the arrow keys.</p>"""

def before_after_block(depth):
    ba = getattr(D, "BEFORE_AFTER", None)
    if not (ba and ba.get("before") and ba.get("after")):
        return ""
    b = image(ba["before"], "before", depth, 1200, 900)
    a = image(ba["after"], "after", depth, 1200, 900)
    return f"""<div class="ba">
  <figure class="ba__item frame">
    <img src="{b}" alt="Panel before the dent was removed" loading="lazy" width="1200" height="900">
    <figcaption><span class="ba__tag">Before</span></figcaption>
  </figure>
  <figure class="ba__item frame">
    <img src="{a}" alt="The same panel after paintless repair" loading="lazy" width="1200" height="900">
    <figcaption><span class="ba__tag ba__tag--a">After</span></figcaption>
  </figure>
</div>
<p class="small" style="margin-top:16px;max-width:62ch">{esc(ba["caption"])}</p>"""

def build_service(s):
    d = 1
    img = image(s["img"], s["nav"], d)
    ic = SERVICE_ICON[s["slug"]]
    points = "".join(
        f'<div class="point reveal"><span class="point__ic">{ICONS["check"]}</span>'
        f'<div><h3>{esc(t)}</h3><p>{esc(b)}</p></div></div>' for t, b in s["points"])
    extra = ""
    if s["slug"] == "paintless-dent-removal":
        extra = f"""<section class="sec sec--steel">
  <div class="shell">{triage_block()}</div>
</section>"""
        proof = compare_block(d) or before_after_block(d)
        if proof:
            extra += f"""<section class="sec"><div class="shell">
  <div class="sec__head"><p class="eyebrow">Proof</p><h2 class="h-lg">Before, after.</h2></div>
  {proof}</div></section>"""

    ld = {"@context": "https://schema.org", "@type": "Service",
          "name": s["title"], "serviceType": s["title"],
          "provider": {"@id": SITE_URL + "/#business"},
          "areaServed": [{"@type": "City", "name": t["name"]} for t in D.TOWNS],
          "description": s["lede"]}

    body = f"""
<section class="phero">
  <div class="shell">
    {crumbs(d, [("Home", "index.html"), (s["title"], "")])}
    <div class="phero__grid">
      <div>
        <p class="eyebrow">{esc(s['kicker'])}</p>
        <h1 class="h-lg">{esc(s['title'])}</h1>
        <p class="lede">{esc(s['lede'])}</p>
        <div class="btn-row">
          <a class="btn btn--primary" href="tel:{BIZ['phone_tel']}">{ICONS['phone']}{esc(BIZ['phone_display'])}</a>
          <a class="btn btn--ghost" href="{rel(d)}contact.html">{ICONS['arrow']}Book it in</a>
        </div>
      </div>
      <div class="phero__media frame"><img src="{img}" alt="{esc(s['img_alt'])}" width="1600" height="1000"></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="shell">
    <div class="sec__head"><span class="band__icon">{ICONS[ic]}</span>
      <p class="eyebrow">What this covers</p></div>
    <div class="points">{points}</div>
  </div>
</section>

{extra}

<section class="sec sec--steel">
  <div class="shell">
    <div class="sec__head"><p class="eyebrow">Why it is worth doing here</p></div>
    {trio(s['why'])}
  </div>
</section>

<section class="sec sec--tight">
  <div class="shell">
    <div class="sec__head"><p class="eyebrow">Also in the workshop</p></div>
    {related(d, s['slug'])}
  </div>
</section>

{cta_band(d)}
"""
    page(d, f"services/{s['slug']}.html",
         f"{s['title']} — Mittagong NSW | On Point",
         s["meta"], body, f"services/{s['slug']}.html", ld)

# ════════════════════════════════════════════════════════════ GALLERY
def build_gallery():
    d = 0
    tags = []
    for _, _, t in D.GALLERY:
        if t not in tags:
            tags.append(t)
    filters = '<button class="filter" type="button" data-tag="all" aria-pressed="true">All</button>' + \
              "".join(f'<button class="filter" type="button" data-tag="{esc(t)}" aria-pressed="false">{esc(t)}</button>' for t in tags)
    shots = "".join(
        f'<figure class="shot" data-tag="{esc(tag)}"><span class="shot__tag">{esc(tag)}</span>'
        f'<img src="{image(fn, tag, d, 1040, 780)}" alt="{esc(alt)}" loading="lazy" width="1040" height="780">'
        f'<figcaption>{esc(alt)}</figcaption></figure>' for fn, alt, tag in D.GALLERY)
    body = f"""
<section class="phero">
  <div class="shell">
    {crumbs(d, [("Home", "index.html"), ("Gallery", "")])}
    <p class="eyebrow">The work</p>
    <h1 class="h-lg">Panels,<br>engines,<br>everything.</h1>
    <p class="lede">Dents that are no longer there are hard to photograph, which is the whole point of the trade. Here is what we can show you.</p>
  </div>
</section>
<section class="sec sec--tight">
  <div class="shell">
    <div class="filters">{filters}</div>
    <div class="grid-g">{shots}</div>
  </div>
</section>
{cta_band(d, "Want yours in here?", "Bring the car past, or send a photo of the damage and we will tell you what it needs.")}
"""
    page(d, "gallery.html", "Gallery — dent removal & workshop photos | On Point",
         "Photos of paintless dent removal, hail repair, servicing and engine work at On Point Mechanical & PDR, Mittagong NSW.",
         body, "gallery.html")

# ════════════════════════════════════════════════════════════ ABOUT
def build_about():
    d = 0
    a = D.ABOUT
    img = image(a["img"], "about", d)
    body_p = "".join(f"<p>{esc(t)}</p>" for t in a["body"])
    stats = "".join(
        f'<div class="reveal"><div class="trio__bar"></div><h3>{esc(k)}</h3><p>{esc(v)}</p></div>'
        for k, v in a["stats"])
    body = f"""
<section class="phero">
  <div class="shell">
    {crumbs(d, [("Home", "index.html"), ("About", "")])}
    <div class="phero__grid">
      <div>
        <p class="eyebrow">About</p>
        <h1 class="h-lg">Started at the<br>dent bench.</h1>
        <p class="lede">{esc(BIZ['tagline'])}</p>
      </div>
      <div class="phero__media frame"><img src="{img}" alt="{esc(a['img_alt'])}" width="1600" height="1000"></div>
    </div>
  </div>
</section>
<section class="sec">
  <div class="shell">
    <div style="max-width:var(--measure);font-size:17.5px;color:#C9CED6">{body_p}</div>
  </div>
</section>
<section class="sec sec--steel">
  <div class="shell"><div class="trio">{stats}</div></div>
</section>
{cta_band(d)}
"""
    page(d, "about.html", "About the workshop — On Point Mechanical & PDR",
         "On Point Mechanical & PDR is a licensed repairer on Main Street, Mittagong — paintless dent removal, servicing, repairs and engine builds for the Southern Highlands.",
         body, "about.html")

# ════════════════════════════════════════════════════════════ CONTACT
def build_contact():
    d = 0
    opts = "".join(f'<option>{esc(o)}</option>' for o in D.FORM_SUBJECTS)
    hours = "".join(f'<tr><th scope="row">{esc(a)}</th><td>{esc(b)}</td></tr>' for a, b in D.HOURS)
    key = D.WEB3FORMS_KEY.strip()
    if key:
        form_open = ('<form class="form" id="bookForm" method="POST" action="https://api.web3forms.com/submit">'
                     f'<input type="hidden" name="access_key" value="{esc(key)}">'
                     f'<input type="hidden" name="subject" value="Website enquiry — {esc(BIZ["name"])}">'
                     '<input type="checkbox" name="botcheck" class="sr" tabindex="-1" autocomplete="off">')
        note = "Goes straight to the workshop inbox. We usually reply the same day."
    else:
        form_open = ('<form class="form" id="bookForm" data-mode="mailto" '
                     f'data-to="{esc(BIZ["email"])}">')
        note = "Opens a pre-filled email in your mail app so you can check it before it sends."
    map_q = BIZ["map_query"].replace(" ", "+").replace(",", "%2C")
    body = f"""
<section class="phero">
  <div class="shell">
    {crumbs(d, [("Home", "index.html"), ("Contact", "")])}
    <img class="lockup" src="{rel(d)}assets/img/logo.png" alt="{esc(BIZ['name'])}"
         width="839" height="784">
    <p class="eyebrow">Get in touch</p>
    <h1 class="h-lg">Tell us what<br>happened to it.</h1>
    <p class="lede">A photo of the damage saves everyone a trip. Send it through and we will tell you whether it is a paintless job, a panel job or a workshop job.</p>
  </div>
</section>

<section class="sec sec--tight">
  <div class="shell split">
    <div>
      {form_open}
        <div class="field--2">
          <div class="field"><label for="f-name">Your name</label>
            <input id="f-name" name="Name" type="text" autocomplete="name" required></div>
          <div class="field"><label for="f-phone">Phone</label>
            <input id="f-phone" name="Phone" type="tel" autocomplete="tel" required></div>
        </div>
        <div class="field"><label for="f-email">Email</label>
          <input id="f-email" name="Email" type="email" autocomplete="email" required></div>
        <div class="field--2">
          <div class="field"><label for="f-job">What do you need?</label>
            <select id="f-job" name="Job type">{opts}</select></div>
          <div class="field"><label for="f-car">Car (year, make, model)</label>
            <input id="f-car" name="Vehicle" type="text" placeholder="2018 Ranger XLT"></div>
        </div>
        <div class="field"><label for="f-msg">The details</label>
          <textarea id="f-msg" name="Message" placeholder="Where the dent is, how big it is, whether the paint is broken — or what the car is doing." required></textarea></div>
        <button class="btn btn--primary" type="submit">{ICONS['arrow']}Send it through</button>
        <p class="form__note">{esc(note)} Prefer to talk? Call {esc(BIZ['phone_display'])}.</p>
      </form>
    </div>
    <div>
      <div class="det">
        <div class="det__row">{ICONS['pin']}<div><span class="det__k">Workshop</span>
          <a href="https://www.google.com/maps/search/?api=1&amp;query={map_q}" target="_blank" rel="noopener">{esc(ADDR_ONE_LINE)}</a></div></div>
        <div class="det__row">{ICONS['phone']}<div><span class="det__k">Workshop</span>
          <a href="tel:{BIZ['phone_tel']}">{esc(BIZ['phone_display'])}</a></div></div>
        <div class="det__row">{ICONS['phone']}<div><span class="det__k">Mobile</span>
          <a href="tel:{BIZ['mobile_tel']}">{esc(BIZ['mobile_display'])}</a></div></div>
        <div class="det__row">{ICONS['mail']}<div><span class="det__k">Email</span>
          <a href="mailto:{BIZ['email']}">{esc(BIZ['email'])}</a></div></div>
        <div class="det__row">{ICONS['shield']}<div><span class="det__k">Licence</span>
          <span>NSW motor vehicle repairer {esc(BIZ['licence'])}</span></div></div>
      </div>
      <h2 class="h-md" style="margin:38px 0 18px">Hours</h2>
      <table class="hours"><tbody>{hours}</tbody></table>
    </div>
  </div>
</section>

<section class="sec sec--tight">
  <div class="shell">
    <div class="map"><iframe title="Map to {esc(ADDR_ONE_LINE)}" loading="lazy"
      referrerpolicy="no-referrer-when-downgrade"
      src="https://www.google.com/maps?q={map_q}&amp;output=embed"></iframe></div>
  </div>
</section>
"""
    page(d, "contact.html", "Contact & bookings — On Point Mechanical & PDR",
         f"Book paintless dent removal or workshop time at On Point Mechanical & PDR, {ADDR_ONE_LINE}. Phone {BIZ['phone_display']}.",
         body, "contact.html")

# ════════════════════════════════════════════════════════════ FAQ
def build_faq():
    d = 0
    rows = "".join(
        f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>"
        for q, a in D.FAQ)
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q,
                          "acceptedAnswer": {"@type": "Answer", "text": a}}
                         for q, a in D.FAQ]}
    body = f"""
<section class="phero">
  <div class="shell">
    {crumbs(d, [("Home", "index.html"), ("Common questions", "")])}
    <p class="eyebrow">Before you book</p>
    <h1 class="h-lg">Common<br>questions.</h1>
    <p class="lede">The things people ring up and ask. If yours is not here, call the workshop — we would rather answer it than have you guess.</p>
  </div>
</section>
<section class="sec sec--tight">
  <div class="shell"><div class="faq">{rows}</div></div>
</section>
<section class="sec sec--steel sec--tight">
  <div class="shell">
    <div class="sec__head"><p class="eyebrow">Straight to it</p></div>
    {related(d, cls=' rel-strip--5')}
  </div>
</section>
{cta_band(d, "Still not sure?", "Send a photo of the damage. We will tell you whether it is paintless, panel work or a workshop job before you drive anywhere.")}
"""
    page(d, "faq.html", "Common questions — dent removal & servicing | On Point",
         "Answers on paintless dent removal in the Southern Highlands — cost, timing, insurance, what cannot be fixed paintlessly, and whether servicing here affects your new car warranty.",
         body, "faq.html", ld)

# ════════════════════════════════════════════════════════════ AREAS
def build_areas_hub():
    d = 0
    towns = "".join(
        f'<a class="town" href="{rel(d)}areas/{t["slug"]}.html">'
        f'<span class="town__top"><span class="town__n">{esc(t["name"])} {esc(t["postcode"])}</span>'
        f'<span class="town__m">{esc(t["mins"])} min</span></span>'
        f'<p>{esc(t["blurb"])}</p></a>' for t in D.TOWNS)
    body = f"""
<section class="phero">
  <div class="shell">
    {crumbs(d, [("Home", "index.html"), ("Service areas", "")])}
    <p class="eyebrow">Southern Highlands</p>
    <h1 class="h-lg">Who we look<br>after.</h1>
    <p class="lede">The workshop is on Main Street in Mittagong. Everything below is a short run in — and for dent work, most of it is done while you wait or the same day.</p>
  </div>
</section>
<section class="sec sec--tight"><div class="shell"><div class="towns">{towns}</div></div></section>
{cta_band(d)}
"""
    page(d, "service-areas.html", "Service areas — Southern Highlands | On Point",
         "Paintless dent removal and mechanical work for Mittagong, Bowral, Moss Vale, Berrima, Burradoo, Bundanoon, Robertson, Colo Vale, Braemar and Hill Top.",
         body, "service-areas.html")

def build_town(t):
    d = 1
    svc = "".join(
        f'<div class="point reveal"><span class="point__ic">{ICONS[SERVICE_ICON[s["slug"]]]}</span>'
        f'<div><h3><a href="{rel(d)}services/{s["slug"]}.html" style="text-decoration:none">{esc(s["title"])}</a></h3>'
        f'<p>{esc(s["lede"])}</p></div></div>' for s in D.SERVICES)
    others = "".join(
        f'<a class="rel-card" href="{rel(d)}areas/{o["slug"]}.html"><h3>{esc(o["name"])}</h3>'
        f'<p>{esc(o["mins"])} min from the workshop</p></a>'
        for o in D.TOWNS if o["slug"] != t["slug"])[:100000]
    ld = {"@context": "https://schema.org", "@type": "WebPage",
          "name": f"Car dent removal & mechanic — {t['name']} NSW",
          "about": {"@id": SITE_URL + "/#business"},
          "breadcrumb": {"@type": "BreadcrumbList", "itemListElement": [
              {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
              {"@type": "ListItem", "position": 2, "name": "Service areas", "item": SITE_URL + "/service-areas.html"},
              {"@type": "ListItem", "position": 3, "name": t["name"]}]}}
    body = f"""
<section class="phero">
  <div class="shell">
    {crumbs(d, [("Home", "index.html"), ("Service areas", "service-areas.html"), (t["name"], "")])}
    <p class="eyebrow">{esc(t['name'])} {esc(t['postcode'])} · {esc(t['mins'])} minutes from the workshop</p>
    <h1 class="h-lg">Dent removal<br>in {esc(t['name'])}.</h1>
    <p class="lede">{esc(t['blurb'])}</p>
    <div class="btn-row">
      <a class="btn btn--primary" href="tel:{BIZ['phone_tel']}">{ICONS['phone']}{esc(BIZ['phone_display'])}</a>
      <a class="btn btn--ghost" href="{rel(d)}contact.html">{ICONS['arrow']}Book it in</a>
    </div>
  </div>
</section>

<section class="sec">
  <div class="shell">
    <div class="sec__head">
      <p class="eyebrow">What we see from {esc(t['name'])}</p>
      <p class="lede">{esc(t["note"])}</p>
    </div>
    <div class="points">{svc}</div>
  </div>
</section>

<section class="sec sec--steel sec--tight">
  <div class="shell">
    <div class="sec__head"><p class="eyebrow">Also nearby</p></div>
    <div class="rel-strip">{others}</div>
  </div>
</section>

{cta_band(d, f"Coming in from {t['name']}?", "Give us a call first — for most dent work we can tell you over the phone whether it will go paintless.")}
"""
    page(d, f"areas/{t['slug']}.html",
         f"Dent Removal & Mechanic {t['name']} NSW | On Point",
         f"Paintless dent removal, hail repair, servicing and mechanical repairs for {t['name']} NSW {t['postcode']}. {t['mins']} minutes from our Mittagong workshop. Licensed repairer {BIZ['licence']}.",
         body, f"areas/{t['slug']}.html", ld)

# ════════════════════════════════════════════════════════════ 404
def build_404():
    """Fully self-contained: inline styles, inline mark, no external assets.

    A 404 is served from arbitrary depths and, on a GitHub Pages project site,
    from under a repo prefix. Depth-relative paths break at unknown depths and
    root-relative paths break under a prefix, so this page depends on neither.
    The only thing that needs a base path is the home link, and a three-line
    script works that out from the URL."""
    css = """
html,body{margin:0;height:100%}
body{background:#070707;color:#fff;font-family:"Barlow","Helvetica Neue",Arial,sans-serif;
  font-size:17px;line-height:1.6;display:grid;place-items:center;
  padding:40px 24px;box-sizing:border-box;-webkit-font-smoothing:antialiased}
.w{max-width:560px;text-align:center}
svg.m{width:96px;height:96px;margin:0 auto 34px}
.k{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:11px;
  letter-spacing:.24em;text-transform:uppercase;color:#D86B2A;margin:0 0 18px}
h1{font-family:"Michroma","Eurostile",Tahoma,sans-serif;font-weight:400;
  text-transform:uppercase;font-size:clamp(19px,5vw,30px);line-height:1.2;margin:0 0 20px}
p{color:#9A9A9A;margin:0 0 30px}
.r{display:flex;flex-wrap:wrap;gap:12px;justify-content:center}
a.b{display:inline-flex;align-items:center;gap:9px;padding:14px 24px;text-decoration:none;
  font-weight:600;font-size:14px;letter-spacing:.09em;text-transform:uppercase;
  border:2px solid transparent}
a.p{background:#D86B2A;color:#fff;border-color:#D86B2A}
a.g{color:#fff;border-color:rgba(115,115,115,.75)}
a.g:hover{border-color:#D86B2A;color:#D86B2A}
.f{margin-top:40px;font-size:13px;color:#737373}
.f a{color:#737373}
@media (prefers-reduced-motion:reduce){*{transition:none!important}}
"""
    emblem = _emblem_svg(120, pad=0.04).replace('<svg ', '<svg class="m" ').replace(
        ' width="120" height="120"', '')
    doc = f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Page not found — {esc(BIZ['name'])}</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#070707">
<style>{css}</style>
</head>
<body>
<div class="w">
  {emblem}
  <p class="k">Error 404</p>
  <h1>That page<br>is not here.</h1>
  <p>The link is bent out of shape, and unlike a dent we cannot push this one back
     out. Everything else is one tap away.</p>
  <div class="r">
    <a class="b p" id="home" href="/">Back to the workshop</a>
    <a class="b g" href="tel:{BIZ['phone_tel']}">{esc(BIZ['phone_display'])}</a>
  </div>
  <p class="f">{esc(ADDR_ONE_LINE)} · Licensed NSW repairer {esc(BIZ['licence'])}</p>
</div>
<script>
(function(){{
  var seg = location.pathname.split('/')[1];
  var sub = location.hostname.indexOf('github.io') > -1 && seg && seg.indexOf('.') < 0;
  document.getElementById('home').setAttribute('href', sub ? '/' + seg + '/' : '/');
}})();
</script>
</body>
</html>"""
    write("404.html", doc)

# ════════════════════════════════════════════════════════════ icons / og / meta files
def _emblem_svg(size=512, pad=0.06):
    """Square emblem: their shield bracket with their ute inside."""
    b = size * pad
    W = size - 2 * b
    sw = max(3, size * 0.062)
    top, bot, tip = b + W * 0.06, b + W * 0.62, b + W * 0.92
    uw = W * 0.74
    us = uw / UTE_W
    ux = b + (W - uw) / 2
    uy = top + (bot - top) * 0.52 - (UTE_H * us) / 2
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
            f'width="{size}" height="{size}">'
            f'<rect width="{size}" height="{size}" fill="#070707"/>'
            f'<path d="M{b:.1f} {top:.1f} H{b+W:.1f} V{bot:.1f} '
            f'L{b+W/2:.1f} {tip:.1f} L{b:.1f} {bot:.1f} Z" fill="none" '
            f'stroke="#737373" stroke-width="{sw:.1f}"/>'
            f'<g transform="translate({ux:.1f} {uy:.1f}) scale({us:.4f})">'
            f'<path d="{UTE_D}" fill="#D86B2A" fill-rule="evenodd"/></g></svg>')

FAVICON_SVG = _emblem_svg(64, pad=0.03)

def _render_svg(svg, size, out, scale=3):
    """Rasterise an SVG with headless Chromium so the icon is the real mark.
    Rendered at 3x into a zero-margin page, then downsampled for clean edges."""
    from playwright.sync_api import sync_playwright
    tmp = os.path.join(DIST, "_tmp_icon.html")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write('<!DOCTYPE html><meta charset="utf-8">'
                '<style>html,body{margin:0;padding:0;background:#070707}'
                'svg{display:block;width:100vw;height:100vh}</style>' + svg)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": size, "height": size},
                        device_scale_factor=scale)
        pg.goto("file://" + os.path.abspath(tmp))
        pg.wait_for_timeout(200)
        pg.screenshot(path=out)
        b.close()
    os.remove(tmp)
    from PIL import Image
    im = Image.open(out)
    if im.size != (size, size):
        im.convert("RGB").resize((size, size), Image.LANCZOS).save(out)

def build_icons():
    from PIL import Image
    write("favicon.svg", FAVICON_SVG)
    tmpdir = os.path.join(DIST, "_icons")
    os.makedirs(tmpdir, exist_ok=True)
    big = os.path.join(tmpdir, "e512.png")
    _render_svg(_emblem_svg(512, pad=0.05), 512, big)
    src = Image.open(big).convert("RGB")
    src.save(os.path.join(DIST, "icon-512.png"))
    src.resize((192, 192), Image.LANCZOS).save(os.path.join(DIST, "icon-192.png"))
    src.resize((180, 180), Image.LANCZOS).save(os.path.join(DIST, "apple-touch-icon.png"))
    # small sizes get a tighter, thicker-stroked emblem so they stay legible
    small = os.path.join(tmpdir, "e128.png")
    _render_svg(_emblem_svg(128, pad=0.02), 128, small)
    sm = Image.open(small).convert("RGBA")
    sm.resize((64, 64), Image.LANCZOS).save(os.path.join(DIST, "favicon.ico"), format="ICO",
        sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])

    # the supplied lockup, used in the footer, on contact and as the share card
    os.makedirs(os.path.join(DIST, "assets", "img"), exist_ok=True)
    lock = Image.open(os.path.join(GEN, "brand", "logo-full.png")).convert("RGBA")
    lock.save(os.path.join(DIST, "assets", "img", "logo.png"))
    og = Image.new("RGB", (1200, 630), (7, 7, 7))
    L = lock.copy()
    L.thumbnail((620, 470), Image.LANCZOS)
    og.paste(L, ((1200 - L.width) // 2, (630 - L.height) // 2), L)
    og.save(os.path.join(DIST, "assets", "img", "og.png"))
    shutil.rmtree(tmpdir)

    write("site.webmanifest",
          '{"name":"%s","short_name":"On Point","icons":['
          '{"src":"icon-192.png","sizes":"192x192","type":"image/png"},'
          '{"src":"icon-512.png","sizes":"512x512","type":"image/png"}],'
          '"theme_color":"#070707","background_color":"#070707","display":"standalone"}'
          % BIZ["name"])

def build_meta(paths):
    urls = []
    for p, pri in paths:
        loc = SITE_URL + "/" + p
        if loc.endswith("/index.html"):
            loc = loc[:-10]
        urls.append(f"<url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><priority>{pri}</priority></url>")
    write("sitemap.xml",
          '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>'
          % "\n".join(urls))
    if getattr(D, "DRAFT", False):
        write("robots.txt", "# DRAFT PREVIEW — not for indexing.\n"
                            "User-agent: *\nDisallow: /\n")
    else:
        write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    write(".nojekyll", "")

# ════════════════════════════════════════════════════════════ main
def main():
    if os.path.isdir(DIST):
        shutil.rmtree(DIST)
    os.makedirs(DIST, exist_ok=True)

    build_icons()
    build_home()
    for s in D.SERVICES:
        build_service(s)
    build_gallery()
    build_about()
    build_contact()
    build_faq()
    build_areas_hub()
    for t in D.TOWNS:
        build_town(t)
    build_404()

    write("assets/site.css", CSS)
    write("assets/site.js", JS)

    paths = [("index.html", "1.0")]
    paths += [(f"services/{s['slug']}.html", "0.9") for s in D.SERVICES]
    paths += [("gallery.html", "0.7"), ("about.html", "0.6"),
              ("contact.html", "0.8"), ("service-areas.html", "0.7"),
              ("faq.html", "0.7")]
    paths += [(f"areas/{t['slug']}.html", "0.6") for t in D.TOWNS]
    build_meta(paths)

    if NEEDED:
        lines = ["# Photos still needed", "",
                 "Drop real photos into `gen/img/` using these exact filenames, then run",
                 "`python3 gen/build.py` again. Until then each one shows a branded",
                 "stripe-board placeholder — nothing is broken, it just is not a photo yet.",
                 "", "| File | Where it appears | Shoot |", "|---|---|---|"]
        where = {}
        for s in D.SERVICES:
            where[s["img"]] = (f"{s['title']} page + home band", s["img_alt"])
        where[D.ABOUT["img"]] = ("About page hero", D.ABOUT["img_alt"])
        for fn, alt, tag in D.GALLERY:
            where[fn] = (f"Gallery ({tag})", alt)
        for k in ("before", "after"):
            fn = D.COMPARE.get(k)
            if fn:
                where[fn] = ("PDR before/after slider", f"Same panel, {k} — identical angle, framing and light")
        for n in NEEDED:
            w, alt = where.get(n, ("—", "—"))
            lines.append(f"| `{n}` | {w} | {alt} |")
        lines += ["", "Landscape, at least 1600px wide, JPG. The before/after pair must be",
                  "shot from the identical position or the slider will not line up."]
        with open(os.path.join(ROOT, "PHOTOS-NEEDED.md"), "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    n = sum(len(f) for _, _, f in os.walk(DIST))
    print(f"Built {len(paths)} pages -> {DIST}")
    print(f"Placeholders generated for {len(NEEDED)} missing photos (see PHOTOS-NEEDED.md)")

if __name__ == "__main__":
    main()
