#!/usr/bin/env python3
"""Static generator for ashishtadigiri.com/blog.

  python3 _build/build.py            -> production build into the repo root (served at /blog/)
  python3 _build/build.py --preview DIR  -> self-contained preview (Google Fonts, drafts + planned shown)
"""
import json, os, re, sys, html, datetime
from email.utils import format_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SITE = "https://ashishtadigiri.com"
BASE = SITE + "/blog/"

PREVIEW = "--preview" in sys.argv
OUT = sys.argv[sys.argv.index("--preview") + 1] if PREVIEW else REPO

data = json.load(open(os.path.join(HERE, "posts.json")))
CSS = open(os.path.join(HERE, "templates", "blog.css")).read()
JS = open(os.path.join(HERE, "templates", "blog.js")).read()
PILLARS = data["pillars"]

def esc(s): return html.escape(s, quote=True)
def nice_date(iso): return datetime.date.fromisoformat(iso).strftime("%-d %b %Y")
def site(path): return SITE + path if PREVIEW else path
def post_href(slug, from_post=False):
    if PREVIEW: return ("../" if from_post else "") + slug + "/index.html"
    return "/blog/" + slug + "/"
def index_href(from_post=False):
    if PREVIEW: return "../index.html" if from_post else "index.html"
    return "/blog/"
EXT = ' target="_blank" rel="noopener"' if PREVIEW else ""

def visible(p): return PREVIEW or p.get("status") == "live"
posts = sorted([p for p in data["posts"] if visible(p)], key=lambda p: p["date"], reverse=True)

ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
ARROW_SM = '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
MONO = '<span class="mk" aria-hidden="true">AT</span>' if PREVIEW else '<img src="/assets/img/at-holo-160.webp" width="160" height="90" alt="AT monogram">'
MONO_AUTHOR = '<span class="mk" aria-hidden="true">AT</span>'

def fonts():
    if PREVIEW:
        return ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Martian+Mono:wght@400;500&family=Sora:wght@500;600;700&display=swap">')
    faces = [("Sora", 500, "sora-latin-500-normal"), ("Sora", 600, "sora-latin-600-normal"), ("Sora", 700, "sora-latin-700-normal"),
             ("Instrument Sans", 400, "instrument-sans-latin-400-normal"), ("Instrument Sans", 500, "instrument-sans-latin-500-normal"),
             ("Instrument Sans", 600, "instrument-sans-latin-600-normal"), ("Martian Mono", 400, "martian-mono-latin-400-normal"),
             ("Martian Mono", 500, "martian-mono-latin-500-normal")]
    ff = "".join('@font-face{font-family:"%s";font-style:normal;font-weight:%d;font-display:swap;src:url(/assets/fonts/%s.woff2) format("woff2")}' % f for f in faces)
    return ('<link rel="preload" href="/assets/fonts/sora-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>'
            '<link rel="preload" href="/assets/fonts/instrument-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>'
            "<style>" + ff + "</style>")

GA_ID = "G-MC73MV3GN9"
GA = "" if PREVIEW else ('<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '"></script>'
    '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag("js",new Date());gtag("config","' + GA_ID + '");</script>')

def head(title, desc, url, og_img, extra="", og_title=None):
    og_title = og_title or title
    icons = "" if PREVIEW else '<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="alternate" type="application/rss+xml" title="Ashish Tadigiri · Lab notes" href="/blog/feed.xml">'
    return f'''<title>{esc(title)}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large">
<meta name="theme-color" content="#05060B">
<meta name="author" content="Ashish Tadigiri">
<meta property="og:site_name" content="Ashish Tadigiri">
<meta property="og:title" content="{esc(og_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:site" content="@ashishtadigiri">
<meta name="twitter:title" content="{esc(og_title)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{og_img}">
{icons}
{fonts()}
<style>{CSS}</style>
{GA}
{extra}'''

def header(from_post=False):
    nav = [("Services", site("/#services")), ("Work", site("/#work")), ("Process", site("/#process")), ("Story", site("/story/")), ("Blog", index_href(from_post))]
    links = "".join(f'<a class="nl" href="{h}"{EXT if n != "Blog" else ""}{" aria-current=\"page\"" if n == "Blog" else ""}>{n}</a>' for n, h in nav)
    mlinks = "".join(f'<a class="mlink" href="{h}"{EXT if n != "Blog" else ""}{" aria-current=\"page\"" if n == "Blog" else ""}>{n}{ARROW_SM}</a>' for n, h in nav + [("Contact", site("/#contact"))])
    return f'''<div class="prog" aria-hidden="true"></div><div class="glow" aria-hidden="true"></div>
<svg class="noise" aria-hidden="true"><filter id="gn"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/></filter><rect width="100%" height="100%" filter="url(#gn)"/></svg>
<header class="hdr"><nav class="nav" aria-label="Main">
<a class="brand" href="{site('/')}"{EXT}>{MONO}<span class="brand-name">ASHISH <span class="grad">TADIGIRI</span></span></a>
<div class="links">{links}</div>
<a class="btn btn-p" href="{site('/#contact')}"{EXT}>Get a free plan {ARROW}</a>
<button class="menu-btn" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mobile-menu"><i></i><i></i></button>
</nav></header>
<nav class="mnav" id="mobile-menu" aria-label="Mobile">{mlinks}
<a class="btn btn-p" style="margin-top:24px;min-height:54px" href="{site('/#contact')}"{EXT}>Get your free project plan</a></nav>'''

def footer():
    soc = [("LinkedIn", "https://www.linkedin.com/in/ashishtadigiri/", '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/>'),
           ("X", "https://x.com/ashishtadigiri", None),
           ("Instagram", "https://www.instagram.com/ashishtadigiri", '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5v.01"/>')]
    def ic(p):
        if p is None:
            return '<svg width="16" height="16" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.8 3h3.1l-6.8 7.8L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L1.9 3h6.4l4.4 5.8L17.8 3zm-1.1 16.2h1.7L7.3 4.7H5.5l11.2 14.5z"/></svg>'
        return f'<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{p}</svg>'
    s = "".join(f'<a class="icon-btn" href="{u}" target="_blank" rel="noopener" aria-label="{n}">{ic(p)}</a>' for n, u, p in soc)
    return f'''<footer class="ftr"><div class="wrap"><div class="brand">{MONO}<span class="copy-r">© 2026 Ashish Infotech &amp; Finance Solutions. All rights reserved.</span></div>
<span class="hubs">HYD · DXB · AUS</span><div class="soc">{s}</div></div></footer><div class="toast" role="status" aria-live="polite"></div>'''

def art(pillar):
    """Featured-card artwork drawn per pillar (no stock images, faceless)."""
    if pillar == "prop":
        pts = [(40,120),(90,96),(130,110),(180,70),(220,88),(270,60),(310,104),(350,132),(400,150),(440,138),(490,176),(540,190)]
        path = "M" + " L".join(f"{x},{y}" for x, y in pts)
        return f'''<svg viewBox="0 0 580 340" preserveAspectRatio="xMinYMid slice" aria-hidden="true">
<defs><linearGradient id="fa" x1="0" x2="1"><stop offset="0" stop-color="#19c3ff"/><stop offset="1" stop-color="#b23cff"/></linearGradient>
<linearGradient id="ff" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#19c3ff" stop-opacity=".22"/><stop offset="1" stop-color="#19c3ff" stop-opacity="0"/></linearGradient></defs>
<g stroke="rgba(255,255,255,.06)">{"".join(f'<line x1="0" y1="{y}" x2="580" y2="{y}"/>' for y in range(40, 340, 40))}</g>
<path d="{path} L540,340 L40,340 Z" fill="url(#ff)"/>
<path d="{path}" fill="none" stroke="url(#fa)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<line x1="0" y1="250" x2="580" y2="250" stroke="#ff6b81" stroke-width="1.5" stroke-dasharray="6 6"/>
<text x="24" y="274" font-family="Martian Mono, monospace" font-size="11" fill="#ff6b81" letter-spacing="1.5">FLOOR · $97,000</text>
<line x1="400" y1="150" x2="400" y2="250" stroke="#eef1fa" stroke-width="1" stroke-dasharray="2 4"/>
<text x="390" y="206" text-anchor="end" font-family="Martian Mono, monospace" font-size="11" fill="#eef1fa" letter-spacing="1.5">ROOM</text>
<circle cx="400" cy="150" r="5" fill="#eef1fa"/></svg>'''
    if pillar == "ai":
        tiers = [("T0 · READ", "#3ddc97", 70), ("T1 · WRITE", "#19c3ff", 130), ("T2 · APPROVE", "#ffc46b", 190), ("T3 · NEVER", "#ff6b81", 250)]
        nodes = "".join(f'<rect x="300" y="{y-20}" width="230" height="40" rx="10" fill="{c}" fill-opacity=".1" stroke="{c}" stroke-opacity=".6"/><text x="318" y="{y+4}" font-family="Martian Mono, monospace" font-size="12" letter-spacing="1.5" fill="{c}">{t}</text><path d="M150 160 C 220 160, 230 {y}, 300 {y}" fill="none" stroke="{c}" stroke-opacity=".5" stroke-width="1.5" stroke-dasharray="{"0" if i < 3 else "4 5"}"/>' for i, (t, c, y) in enumerate(tiers))
        return f'''<svg viewBox="0 0 580 340" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<g stroke="rgba(255,255,255,.05)">{"".join(f'<line x1="{x}" y1="0" x2="{x}" y2="340"/>' for x in range(0, 580, 40))}</g>{nodes}
<circle cx="110" cy="160" r="42" fill="#0b0d16" stroke="url(#ag)" stroke-width="2"/><defs><linearGradient id="ag" x1="0" x2="1"><stop offset="0" stop-color="#19c3ff"/><stop offset="1" stop-color="#b23cff"/></linearGradient></defs>
<text x="110" y="166" text-anchor="middle" font-family="Sora, sans-serif" font-weight="600" font-size="18" fill="#eef1fa">AGENT</text></svg>'''
    if pillar == "lab":
        import random
        rnd = random.Random(7)
        paths = []
        for k in range(9):
            y, pts = 190.0, []
            for i in range(0, 581, 20):
                pts.append(f"{i},{y:.0f}"); y += rnd.uniform(-14, 13) if i < 300 else rnd.uniform(-9, 11)
            paths.append(f'<path d="M{" L".join(pts)}" fill="none" stroke="rgba(174,182,202,.22)" stroke-width="1.5"/>')
        y, pts = 190.0, []
        for i in range(0, 581, 20):
            pts.append(f"{i},{y:.0f}"); y += -9 if i < 300 else rnd.uniform(-3, 9)
        best = f'<path d="M{" L".join(pts)}" fill="none" stroke="url(#la)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'
        return f'''<svg viewBox="0 0 580 340" preserveAspectRatio="xMinYMid slice" aria-hidden="true">
<defs><linearGradient id="la" x1="0" x2="1"><stop offset="0" stop-color="#19c3ff"/><stop offset="1" stop-color="#b23cff"/></linearGradient></defs>
<g stroke="rgba(255,255,255,.06)">{"".join(f'<line x1="0" y1="{yy}" x2="580" y2="{yy}"/>' for yy in range(40, 340, 40))}</g>
<rect x="300" y="0" width="280" height="340" fill="rgba(25,195,255,.05)"/><line x1="300" y1="20" x2="300" y2="320" stroke="#ffc46b" stroke-opacity=".7" stroke-dasharray="3 6"/>
{"".join(paths)}{best}
<text x="24" y="300" font-family="Martian Mono, monospace" font-size="11" fill="#eef1fa" letter-spacing="1.5">IN-SAMPLE</text>
<text x="316" y="300" font-family="Martian Mono, monospace" font-size="11" fill="#ffc46b" letter-spacing="1.5">UNSEEN DATA</text></svg>'''
    if pillar == "web":
        pts = [(20,110),(60,104),(100,116),(140,100),(180,108),(220,96),(250,150),(280,132),(310,170),(340,158),(370,176),(400,168),(430,214),(470,196),(510,206),(560,198)]
        path = "M" + " L".join(f"{x},{y}" for x, y in pts)
        marks = "".join(f'<line x1="{x}" y1="40" x2="{x}" y2="300" stroke="#ffc46b" stroke-opacity=".55" stroke-dasharray="3 6"/><text x="{x+6}" y="56" font-family="Martian Mono, monospace" font-size="10" fill="#ffc46b" letter-spacing="1">{t}</text>' for x, t in [(236,"16"),(296,"20"),(356,"24"),(416,"27 OCT")])
        return f'''<svg viewBox="0 0 580 340" preserveAspectRatio="xMinYMid slice" aria-hidden="true">
<defs><linearGradient id="wa" x1="0" x2="1"><stop offset="0" stop-color="#19c3ff"/><stop offset="1" stop-color="#b23cff"/></linearGradient></defs>
<g stroke="rgba(255,255,255,.06)">{"".join(f'<line x1="0" y1="{y}" x2="580" y2="{y}"/>' for y in range(40, 340, 40))}</g>{marks}
<path d="{path}" fill="none" stroke="url(#wa)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
<text x="24" y="290" font-family="Martian Mono, monospace" font-size="11" fill="#eef1fa" letter-spacing="1.5">CLICKS · UPDATE OR SITE?</text></svg>'''
    return '<svg viewBox="0 0 580 340" aria-hidden="true"></svg>'

def card(p, planned=False):
    tag = f'<span class="tag" data-p="{p["pillar"]}">{PILLARS[p["pillar"]]}</span>'
    if planned:
        return f'''<div class="card is-planned spot" data-pillar="{p["pillar"]}">{tag}<h3>{esc(p["title"])}</h3><p>{esc(p["excerpt"])}</p>
<div class="foot"><span>Planned</span><span class="status">In the queue</span></div></div>'''
    has_body = os.path.exists(os.path.join(HERE, "posts", p["slug"] + ".html"))
    status = f'<span class="status">Draft · {nice_date(p["date"])}</span>' if p.get("status") != "live" else f'<span>{p["read"]} min read</span>'
    inner = f'''{tag}<h3>{esc(p["title"])}</h3><p>{esc(p["excerpt"])}</p><div class="foot"><span>{nice_date(p["date"])}</span>{status}</div>'''
    if has_body:
        return f'<a class="card spot" data-pillar="{p["pillar"]}" href="{post_href(p["slug"])}">{inner}</a>'
    return f'<div class="card spot" data-pillar="{p["pillar"]}">{inner}</div>'

def make_og(p):
    """1200x630 share image in the site's look: dark ground, cyan/violet glow, AT tile, Sora title."""
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    F = os.path.join(HERE, "fonts")
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), (5, 6, 11))
    glow = Image.new("RGB", (W, H), (0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((-260, -320, 520, 420), fill=(14, 92, 122)); gd.ellipse((760, 260, 1460, 900), fill=(84, 28, 122))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    img = Image.blend(img, glow, 0.85)
    d = ImageDraw.Draw(img)
    for x in range(0, W, 60): d.line([(x, 0), (x, H)], fill=(14, 16, 26))
    # AT tile with horizontal gradient
    tile = Image.new("RGB", (84, 68)); td = ImageDraw.Draw(tile)
    for x in range(84):
        t = x / 83; c = (int(25 + (178 - 25) * t), int(195 + (60 - 195) * t), 255)
        td.line([(x, 0), (x, 68)], fill=c)
    mask = Image.new("L", (84, 68), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, 83, 67), 16, fill=255)
    img.paste(tile, (72, 64), mask)
    sora7 = ImageFont.truetype(os.path.join(F, "Sora-700.ttf"), 30)
    d.text((114, 98), "AT", font=sora7, fill=(5, 6, 11), anchor="mm")
    d.text((176, 98), "ASHISH TADIGIRI", font=ImageFont.truetype(os.path.join(F, "Sora-600.ttf"), 24), fill=(238, 241, 250), anchor="lm")
    mono = ImageFont.truetype(os.path.join(F, "Martian-500.ttf"), 20)
    d.text((72, 186), ("LAB NOTES  ·  " + PILLARS[p["pillar"]]).upper(), font=mono, fill=(25, 195, 255))
    size = 64
    while True:
        f = ImageFont.truetype(os.path.join(F, "Sora-600.ttf"), size)
        words, lines, cur = p["title"].split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= W - 144: cur = t
            else: lines.append(cur); cur = w
        lines.append(cur)
        if len(lines) * size * 1.12 <= 300 or size <= 44: break
        size -= 4
    y = 236
    for ln in lines:
        d.text((72, y), ln, font=f, fill=(238, 241, 250)); y += int(size * 1.12)
    d.line([(72, 548), (W - 72, 548)], fill=(30, 34, 50), width=1)
    d.text((72, 572), "ashishtadigiri.com/blog", font=mono, fill=(174, 182, 202), anchor="lm")
    d.text((W - 72, 572), "HYD · DXB · AUS", font=mono, fill=(111, 120, 144), anchor="rm")
    out_dir = os.path.join(OUT, p["slug"]); os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "og.png"), optimize=True)

def calc_component():
    S = [("Bulenox Momentum 100K · new", 3000, 4000, 120), ("Bulenox Momentum 50K · new", 2000, 2250, 70), ("Bulenox Momentum 150K · new", 4500, 5500, 150),
         ("Lucid LucidFlex 50K", 2000, 0, 40), ("Lucid LucidFlex 100K", 3000, 0, 60), ("Lucid LucidFlex 150K", 4500, 0, 100)]
    opts = "".join(f'<option data-room="{r}" data-old="{o}" data-cap="{c}">{n} (${r:,})</option>' for n, r, o, c in S) + '<option data-room="" data-old="0" data-cap="0">Custom</option>'
    inst = [("MNQ · $2/pt", 2, "MNQ", 0), ("MES · $5/pt", 5, "MES", 0), ("MGC · $10/pt", 10, "MGC", 0), ("NQ · $20/pt", 20, "NQ", 1), ("ES · $50/pt", 50, "ES", 1), ("GC · $100/pt", 100, "GC", 1)]
    iopts = "".join(f'<option value="{v}" data-sym="{s}" data-mini="{m}">{n}</option>' for n, v, s, m in inst)
    return f'''<div class="calc" data-calc>
<div class="calc-head"><span class="lbl">Risk calculator</span>
<div class="tabs" role="tablist"><button class="tab" role="tab" type="button" data-tab="size" aria-selected="true">Position size</button><button class="tab" role="tab" type="button" data-tab="cons" aria-selected="false">Consistency</button></div></div>
<div class="calc-body" data-pane="size">
<div class="inputs">
<div class="field"><label for="s-preset">Account</label><select id="s-preset">{opts}</select></div>
<div class="field"><label for="s-room">Room to the floor ($)</label><input id="s-room" type="number" inputmode="decimal" min="0" step="50" value="3000"></div>
<div class="field"><label for="s-inst">Instrument</label><select id="s-inst">{iopts}</select></div>
<div class="row2"><div class="field"><label for="s-stop">Stop (points)</label><input id="s-stop" type="number" inputmode="decimal" min="0" step="0.25" value="20"></div>
<div class="field"><label for="s-loss">Losses to survive</label><input id="s-loss" type="number" inputmode="numeric" min="1" step="1" value="5"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Max size</span>
<div class="big"><span class="v" id="s-out">15</span><span class="u" id="s-unit">MNQ contracts</span></div>
<div class="meter" title="Share of the firm's contract cap"><i id="s-meter"></i></div>
<ul class="lines"><li>Loss per contract per stop <b id="s-each">$40</b></li><li>Room each contract needs <b id="s-per">$200</b></li><li>Firm contract cap <b id="s-cap">120 MNQ</b></li><li id="s-oldrow">Before the change <b id="s-old">20 at $4,000</b></li></ul>
<div class="verdict" id="s-verdict"></div>
</div></div>
<div class="calc-body" data-pane="cons" hidden>
<div class="inputs">
<div class="field"><label for="c-preset">LucidFlex account</label><select id="c-preset"><option value="3000">50K · $3,000 target</option><option value="1250">25K · $1,250 target</option><option value="6000">100K · $6,000 target</option><option value="9000">150K · $9,000 target</option></select></div>
<div class="field"><label for="c-target">Profit target ($)</label><input id="c-target" type="number" inputmode="decimal" min="0" step="50" value="3000"></div>
<div class="field"><label for="c-best">Your best day so far ($)</label><input id="c-best" type="number" inputmode="decimal" min="0" step="50" value="1800"></div>
<div class="field"><label>Consistency cap</label><div class="seg"><button type="button" data-cap-pct="0.4" aria-pressed="true">40% · standard</button><button type="button" data-cap-pct="0.5" aria-pressed="false">50% · add-on</button></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Profit you need</span>
<div class="big"><span class="v" id="c-out">$4,500</span><span class="u">to qualify</span></div>
<ul class="lines"><li>Extra beyond target <b id="c-extra">$1,500</b></li><li>Daily stop-win at <span id="c-pctl">40%</span> <b id="c-stop">$1,200</b></li><li>Minimum winning days <b id="c-days">3</b></li></ul>
<div class="verdict" id="c-verdict"></div>
</div></div>
</div>
<p class="note">Educational calculator. It sizes from the room you enter and does not know your firm's intraday rules; check your dashboard before trading.</p>'''

def planner_component():
    rows = [("read_timesheets",0,0,0,0),("read_rate_card",0,0,0,0),("create_invoice_draft",1,1,0,0),("render_invoice_pdf",1,1,0,0),
            ("email_invoice_to_client",1,0,1,0),("mark_invoice_paid",1,0,0,0),("issue_refund",1,0,1,1),("delete_client_record",1,0,0,1)]
    import json as _j
    return f"""<div class="planner" data-planner data-example='{_j.dumps(rows)}'>
<div class="calc-head"><span class="lbl">Agent permission planner</span>
<div class="acts-sm"><button class="chip" type="button" data-act="add">Add tool</button><button class="chip" type="button" data-act="reset">Reset example</button><button class="chip" type="button" data-act="copy">Copy policy</button></div></div>
<div class="tiers-sum" aria-live="polite"><div data-t="0"><b>0</b><span>Tier 0 · runs alone</span></div><div data-t="1"><b>0</b><span>Tier 1 · runs alone, logged</span></div><div data-t="2"><b>0</b><span>Tier 2 · needs approval</span></div><div data-t="3"><b>0</b><span>Tier 3 · agent never holds</span></div></div>
<div class="tablewrap pl-wrap"><table class="data pl"><colgroup><col class="c-name"><col class="c-q"><col class="c-q"><col class="c-q"><col class="c-q"><col class="c-t"><col class="c-x"></colgroup><thead><tr><th>Tool</th><th>Writes data?</th><th>Undo in 5 min?</th><th>Leaves company?</th><th>Money, keys or delete?</th><th>Tier</th><th><span class="sr">Remove</span></th></tr></thead><tbody></tbody></table></div>
<p class="pl-hint">Swipe the table sideways to see each tool's tier.</p><p class="pl-note" id="pl-note"></p>
</div>
<p class="note">Rule: money, credentials, deletion or permission changes are Tier 3; read-only is Tier 0; anything that leaves the company or takes over 5 minutes to undo is Tier 2; everything else is Tier 1.</p>"""

def btcheck_component():
    def f(i, label, v, step="1"):
        return f'<div class="field"><label for="{i}">{label}</label><input id="{i}" type="number" inputmode="decimal" min="0" step="{step}" value="{v}"></div>'
    inst = [("MNQ · $0.50", 0.5), ("MES · $1.25", 1.25), ("MGC · $1", 1), ("NQ · $5", 5), ("ES · $12.50", 12.5), ("GC · $10", 10)]
    iopts = "".join(f'<option value="{v}">{n}</option>' for n, v in inst)
    return f"""<div class="calc" data-btcheck>
<div class="calc-head"><span class="lbl">Backtest trust check</span><div class="acts-sm"><button class="chip" type="button" data-act="ex">Load worked example</button></div></div>
<div class="calc-body">
<div class="inputs">
<div class="row2">{f("b-n","Variations tried",240)}{f("b-y","In-sample years",4,"0.5")}</div>
<div class="row2">{f("b-sr","In-sample Sharpe (annual)",1.6,"0.05")}{f("b-oos","Out-of-sample Sharpe",0.7,"0.05")}</div>
<div class="row2">{f("b-t","In-sample trades",610)}{f("b-m","Avg net trade, 1 contract ($)",15.2,"0.1")}</div>
<div class="row2">{f("b-sd","Std dev per trade ($)",118)}{f("b-c","Commission + fees, round turn ($)",1.5,"0.05")}</div>
<div class="row2"><div class="field"><label for="b-inst">Instrument · tick value</label><select id="b-inst">{iopts}</select></div>{f("b-sl","Slippage, ticks per side",1,"0.5")}</div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Numeric checks passed</span>
<div class="big"><span class="v" id="b-out">2 / 4</span><span class="u">checks 2 to 5</span></div>
<div class="meter" title="Share of the four numeric checks passed"><i id="b-meter"></i></div>
<ul class="lines">
<li>Costs at 2× slippage <b id="b-r2">$14.20 · 4.1× cost</b></li>
<li>Trade t-stat <b id="b-r3">3.18</b></li>
<li>Luck hurdle Sharpe <b id="b-r4">1.41 · DSR 65%</b></li>
<li>Out-of-sample ÷ in-sample <b id="b-r5">44%</b></li>
</ul>
<div class="verdict" id="b-verdict"></div>
</div></div>
</div>
<p class="note">Pass marks: net trade at double slippage still 2× your round-turn cost; t-stat 2 or more; deflated Sharpe (DSR) 95% or more; out-of-sample Sharpe at least 50% of in-sample. The luck hurdle assumes independent variations, normal daily returns and no real skill. Nothing you enter leaves your browser.</p>"""

def triage_component():
    def f(i, label, v, step="1"):
        return f'<div class="field"><label for="{i}">{label}</label><input id="{i}" type="number" inputmode="decimal" min="0" step="{step}" value="{v}"></div>'
    return f"""<div class="calc" data-triage>
<div class="calc-head"><span class="lbl">Ranking drop triage</span><div class="acts-sm"><button class="chip" type="button" data-act="ex-a">Example: CTR drop</button><button class="chip" type="button" data-act="ex-b">Example: ranking loss</button></div></div>
<div class="calc-body">
<div class="inputs">
<div class="row2">{f("t-c0","Clicks before",12400)}{f("t-c1","Clicks after",9300)}</div>
<div class="row2">{f("t-i0","Impressions before",410000)}{f("t-i1","Impressions after",395000)}</div>
<div class="row2">{f("t-p0","Top-query position before",8.1,"0.1")}{f("t-p1","Top-query position after",8.4,"0.1")}</div>
{f("t-fold","Lost clicks in the worst folder (%)",35)}
<div class="field"><label>Manual action or security issue?</label><div class="seg" data-seg="ma"><button type="button" data-v="0" aria-pressed="true">No</button><button type="button" data-v="1" aria-pressed="false">Yes</button></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Diagnosis</span>
<div class="big"><span class="v" id="t-out">Results page</span></div>
<div class="meter" title="Impression share of the drop"><i id="t-meter"></i></div>
<ul class="lines"><li>Click change <b id="t-dc">−25.0%</b></li><li>Impression share of the drop <b id="t-si">13%</b></li><li>CTR share of the drop <b id="t-sc">87%</b></li><li>CTR before → after <b id="t-ctr">3.02% → 2.35%</b></li><li>Position change <b id="t-dp">0.3 lower</b></li></ul>
<div class="verdict" id="t-verdict"></div>
</div></div>
</div>
<p class="note">Rules of thumb: under a 10% click drop is noise; 60% of lost clicks in one folder means a page or template problem; impressions over 50% of the drop with 3+ places lost on top queries means ranking loss. Uses Search Console numbers you enter; nothing leaves your browser.</p>"""

def mcpcheck_component():
    sample = """{
  "mcpServers": {
    "github": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-github"],
                "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "ghp_xxxxxxxxxxxxxxxx" } },
    "puppeteer": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-puppeteer"] },
    "postgres": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-postgres", "postgresql://localhost/app"] },
    "filesystem": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/Users/me/projects"] },
    "memory": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-memory@2.1.0"] },
    "sqlite": { "command": "uvx", "args": ["mcp-server-sqlite", "--db-path", "app.db"] }
  }
}"""
    return f"""<div class="calc" data-mcpcheck>
<div class="calc-head"><span class="lbl">MCP config checker</span><div class="acts-sm"><button class="chip" type="button" data-act="ex">Load worked example</button><button class="chip" type="button" data-act="clear">Clear</button></div></div>
<div class="mc-body">
<div class="field"><label for="mc-in">Paste your MCP config (JSON)</label><textarea id="mc-in" spellcheck="false" rows="12">{esc(sample)}</textarea></div>
<div class="out" aria-live="polite">
<span class="lbl">Result</span>
<div class="big"><span class="v" id="mc-out">4 of 6 archived</span></div>
<div class="meter" title="Share of servers that are archived"><i id="mc-meter"></i></div>
<div class="tablewrap"><table class="data mc"><thead><tr><th>Server</th><th>Package</th><th>Status</th><th>Next step</th></tr></thead><tbody id="mc-rows"></tbody></table></div>
<div class="verdict" id="mc-verdict"></div>
</div></div>
</div>
<p class="note">Checks package names against the 11 npm packages marked deprecated on the registry and the 2 archived Python servers (sqlite, sentry) as of 5 November 2026, flags unpinned npx installs and secrets typed straight into the config. It runs in your browser; nothing you paste leaves the page. Delete real tokens before you paste if you prefer.</p>"""

def split_component():
    return """<div class="calc" data-split>
<div class="calc-head"><span class="lbl">MNQ / NQ split calculator</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="sp-r">Risk budget per trade ($)</label><input id="sp-r" type="number" inputmode="decimal" min="0" step="50" value="1000"></div>
<div class="field"><label for="sp-s">Stop (points)</label><input id="sp-s" type="number" inputmode="decimal" min="0.25" step="0.25" value="30"></div></div>
<div class="row2"><div class="field"><label for="sp-cm">MNQ cost per round turn ($)</label><input id="sp-cm" type="number" inputmode="decimal" min="0" step="0.05" value="1.00"></div>
<div class="field"><label for="sp-cn">NQ cost per round turn ($)</label><input id="sp-cn" type="number" inputmode="decimal" min="0" step="0.05" value="4.00"></div></div>
<div class="field"><label for="sp-t">Trades per month</label><input id="sp-t" type="number" inputmode="numeric" min="0" step="1" value="20"></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Send</span>
<div class="big"><span class="v" id="sp-out">1 NQ + 6 MNQ</span></div>
<ul class="lines"><li>Risk at the stop <b id="sp-risk">$960 (96%)</b></li><li>All-MNQ size <b id="sp-allm">16 MNQ</b></li><li>All-NQ size <b id="sp-alln">1 NQ ($600, 60%)</b></li><li>Cost a trade, MNQ / split <b id="sp-cost">$16.00 / $10.00</b></li><li>Saving per month <b id="sp-save">$120</b></li></ul>
<div class="verdict" id="sp-verdict"></div>
</div></div>
</div>
<p class="note">MNQ is $2 per point and NQ $20 per point (CME contract specifications). The default costs are hypothetical: enter your broker's all-in cost per round turn, including commission and exchange fees. Runs in your browser; nothing you enter leaves the page.</p>"""

def seasonal_component():
    return """<div class="calc" data-seasonal>
<div class="calc-head"><span class="lbl">Core update seasonal check</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="se-a0">This year, week before</label><input id="se-a0" type="number" inputmode="numeric" min="0" step="100" value="8000"></div>
<div class="field"><label for="se-a1">This year, week after</label><input id="se-a1" type="number" inputmode="numeric" min="0" step="100" value="10400"></div></div>
<div class="row2"><div class="field"><label for="se-b0">Last year, week before</label><input id="se-b0" type="number" inputmode="numeric" min="0" step="100" value="7500"></div>
<div class="field"><label for="se-b1">Last year, week after</label><input id="se-b1" type="number" inputmode="numeric" min="0" step="100" value="10500"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Update effect, seasonally adjusted</span>
<div class="big"><span class="v" id="se-out">−7.1%</span></div>
<ul class="lines"><li>Raw change this year <b id="se-raw">+30.0%</b></li><li>Normal seasonal change (last year) <b id="se-season">+40.0%</b></li></ul>
<div class="verdict" id="se-verdict"></div>
</div></div>
</div>
<p class="note">Enter total clicks for each week from Search Console, Performance. "Before" is the week before the update started; "after" is the first full week after it ends. Match last year's weeks by going back 364 days so weekdays line up. Runs in your browser; nothing you enter leaves the page.</p>"""

def consist_component():
    return """<div class="calc" data-consist>
<div class="calc-head"><span class="lbl">Consistency rule check</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="cs-rule">Consistency rule (%)</label><input id="cs-rule" type="number" inputmode="decimal" min="1" max="100" step="1" value="55"></div>
<div class="field"><label for="cs-tgt">Profit target ($)</label><input id="cs-tgt" type="number" inputmode="decimal" min="0" step="100" value="3000"></div></div>
<div class="row2"><div class="field"><label for="cs-best">Biggest winning day ($)</label><input id="cs-best" type="number" inputmode="decimal" min="0" step="50" value="1900"></div>
<div class="field"><label for="cs-win">All winning days added up ($)</label><input id="cs-win" type="number" inputmode="decimal" min="0" step="50" value="3400"></div></div>
<div class="field"><label for="cs-loss">All losing days added up ($, as a positive number)</label><input id="cs-loss" type="number" inputmode="decimal" min="0" step="50" value="400"></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Still to make</span>
<div class="big"><span class="v" id="cs-out">$55</span></div>
<ul class="lines"><li>Your consistency now <b id="cs-now">55.9%</b></li><li>Winning-day total needed <b id="cs-need">$3,455</b></li><li>Net profit vs target <b id="cs-net">$3,000 of $3,000</b></li><li>Daily stop-win for this phase <b id="cs-stop">$1,650</b></li><li>Minimum winning days <b id="cs-days">2</b></li></ul>
<div class="verdict" id="cs-verdict"></div>
</div></div>
</div>
<p class="note">Uses BluSky's method: biggest winning day divided by the sum of winning days, with losing days left out. Some firms divide by net profit instead; check your firm's help page. Runs in your browser; nothing you enter leaves the page.</p>"""

def aiexpose_component():
    checks=[("c1","Nothing AI-related answers from the internet without a login",False),
            ("c2","Default admin keys changed (e.g. LiteLLM master key)",False),
            ("c3","No model key in website code, public repos, packages or images",False),
            ("c4","Every active provider key matches a tool you know",True),
            ("c5","Tools patched (Langflow 1.3.0+, no RAGFlow 0.24.0 or older online)",False),
            ("c6","Usage alert and hard monthly cap set with each provider",False)]
    rows="".join(f'<label class="ck"><input type="checkbox" id="ax-{k}"{" checked" if v else ""}><span>{esc(t)}</span></label>' for k,t,v in checks)
    return f"""<div class="calc" data-aiexpose>
<div class="calc-head"><span class="lbl">AI stack exposure check</span></div>
<div class="calc-body">
<div class="inputs"><p class="ax-hint">Tick each statement that is true for every AI tool you run.</p>{rows}
<div class="row2"><div class="field"><label for="ax-spend">Normal daily AI spend ($)</label><input id="ax-spend" type="number" inputmode="decimal" min="0" step="5" value="40"></div><div class="field"><label for="ax-mult">Alert at (times normal)</label><input id="ax-mult" type="number" inputmode="decimal" min="1" step="0.1" value="1.5"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Checks failed</span>
<div class="big"><span class="v" id="ax-out">5 of 6</span></div>
<ul class="lines"><li>Fix first <b id="ax-first"></b></li><li>Daily spend alert <b id="ax-alert">$60</b></li><li>Monthly hard cap <b id="ax-cap">$1,200</b></li></ul>
<div class="verdict" id="ax-verdict"></div>
</div></div>
</div>
<p class="note">Based on what Amazon's threat intelligence team reported ARTEX agents looking for (13 November 2026). The cap is 30 days of normal spend. Runs in your browser; nothing you tick or enter leaves the page.</p>"""

def aicost_component():
    return """<div class="calc" data-aicost>
<div class="calc-head"><span class="lbl">AI price change calculator</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="ac-in">Input tokens a month (millions)</label><input id="ac-in" type="number" inputmode="decimal" min="0" step="1" value="200"></div>
<div class="field"><label for="ac-out">Output tokens a month (millions)</label><input id="ac-out" type="number" inputmode="decimal" min="0" step="1" value="40"></div></div>
<div class="row2"><div class="field"><label for="ac-pi0">Current input price ($ per million)</label><input id="ac-pi0" type="number" inputmode="decimal" min="0" step="0.05" value="4"></div>
<div class="field"><label for="ac-po0">Current output price ($ per million)</label><input id="ac-po0" type="number" inputmode="decimal" min="0" step="0.05" value="20"></div></div>
<div class="row2"><div class="field"><label for="ac-pi1">New input price ($ per million)</label><input id="ac-pi1" type="number" inputmode="decimal" min="0" step="0.05" value="5"></div>
<div class="field"><label for="ac-po1">New output price ($ per million)</label><input id="ac-po1" type="number" inputmode="decimal" min="0" step="0.05" value="30"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Monthly cost change</span>
<div class="big"><span class="v" id="ac-out-v">+37.5%</span></div>
<ul class="lines"><li><span>Now</span> <b id="ac-c0"></b></li><li><span>After the change</span> <b id="ac-c1"></b></li><li><span>Difference a month</span> <b id="ac-d"></b></li><li><span>Difference a year</span> <b id="ac-y"></b></li><li><span>Share of new bill from output</span> <b id="ac-os"></b></li></ul>
<div class="verdict" id="ac-verdict"></div>
</div></div>
</div>
<p class="note">Take token counts from your provider's usage dashboard for last month, and prices from its current pricing page. Ignores caching and batch discounts, so treat the result as a ceiling. Runs in your browser; nothing you enter leaves the page.</p>"""

def tschal_component():
    return """<div class="calc" data-tschal>
<div class="calc-head"><span class="lbl">Challenge break-even calculator</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="ts-sz">Challenge size</label><select id="ts-sz"><option value="500">$500</option><option value="1500">$1.5K</option><option value="3000" selected>$3K</option><option value="6000">$6K</option><option value="9000">$9K</option><option value="x">Custom</option></select></div>
<div class="field"><label for="ts-fee">Fee you pay ($)</label><input id="ts-fee" type="number" inputmode="decimal" min="0" step="1" value="199"></div></div>
<div class="row2"><div class="field"><label for="ts-t">Profit target = payout ($)</label><input id="ts-t" type="number" inputmode="decimal" min="0" step="100" value="3000"></div>
<div class="field"><label for="ts-l">Maximum loss limit ($)</label><input id="ts-l" type="number" inputmode="decimal" min="0" step="50" value="1000"></div></div>
<div class="row2"><div class="field"><label for="ts-p">Your pass rate per round (%)</label><input id="ts-p" type="number" inputmode="decimal" min="0" max="100" step="1" value="30"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Expected profit per Challenge</span>
<div class="big"><span class="v" id="ts-out-v">+$71</span></div>
<ul class="lines"><li><span>Break-even pass rate</span> <b id="ts-be"></b></li><li><span>Coin-flip pass rate</span> <b id="ts-cf"></b></li><li><span>Chance of the payout</span> <b id="ts-pp"></b></li><li><span>Expected profit at coin flip</span> <b id="ts-ev0"></b></li></ul>
<div class="verdict" id="ts-verdict"></div>
</div></div>
</div>
<p class="note">Sizes, fees, targets and loss limits are from Topstep's Challenges help article as read on 3 December 2026; change any field to match what you see at checkout. The coin-flip rate ignores costs, the 90-day limit and contract caps, so treat it as a ceiling. Runs in your browser; nothing you enter leaves the page.</p>"""

def datafee_component():
    return """<div class="calc" data-datafee>
<div class="calc-head"><span class="lbl">Data fee check for funded traders</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="df-x">Exchanges you need data from</label><select id="df-x"><option value="1" selected>1 (CME only: NQ, MNQ, ES, MES)</option><option value="2">2</option><option value="3">3</option><option value="4">4 (CME, CBOT, NYMEX, COMEX)</option></select></div>
<div class="field"><label for="df-pro">Professional fee per exchange, per month ($)</label><input id="df-pro" type="number" inputmode="decimal" min="0" step="0.1" value="139.20"></div></div>
<div class="row2"><div class="field"><label for="df-np">Non-professional fee per exchange ($)</label><input id="df-np" type="number" inputmode="decimal" min="0" step="0.1" value="1.60"></div>
<div class="field"><label for="df-sp">Your profit split (%)</label><input id="df-sp" type="number" inputmode="decimal" min="0" max="100" step="1" value="90"></div></div>
<div class="row2"><div class="field"><label for="df-g">Your gross profit per month ($)</label><input id="df-g" type="number" inputmode="decimal" min="0" step="100" value="1500"></div>
<div class="field"><label for="df-n">Funded traders at the firm (firm view)</label><input id="df-n" type="number" inputmode="numeric" min="0" step="10" value="200"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Share of your payout the data fee takes</span>
<div class="big"><span class="v" id="df-out">10.3%</span></div>
<ul class="lines"><li><span>Professional data, per month</span> <b id="df-cp"></b></li><li><span>Non-professional data, per month</span> <b id="df-cn"></b></li><li><span>Gross profit needed to cover the fee</span> <b id="df-need"></b></li><li><span>Payout after the data fee</span> <b id="df-net"></b></li><li><span>Firm data bill, per month</span> <b id="df-fm"></b></li><li><span>Firm data bill, per year</span> <b id="df-fy"></b></li></ul>
<div class="verdict" id="df-verdict"></div>
</div></div>
</div>
<p class="note">Fees are from CME Group's fee list effective 1 January 2027; the professional fee is for one real-time display device and is assumed to apply per exchange, so check the package your firm actually uses. The profit, split and trader count are hypothetical. Runs in your browser; nothing you enter leaves the page.</p>"""

def defer_component():
    return """<div class="calc" data-defer>
<div class="calc-head"><span class="lbl">Deferred tier planner</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="df-jobs">Jobs per month</label><input id="df-jobs" type="number" inputmode="numeric" min="0" step="100" value="5000"></div>
<div class="field"><label for="df-turns">Turns per job</label><input id="df-turns" type="number" inputmode="numeric" min="1" step="1" value="8"></div></div>
<div class="row2"><div class="field"><label for="df-in">Input tokens per turn (thousands)</label><input id="df-in" type="number" inputmode="decimal" min="0" step="1" value="30"></div>
<div class="field"><label for="df-out">Output tokens per turn (thousands)</label><input id="df-out" type="number" inputmode="decimal" min="0" step="0.5" value="2"></div></div>
<div class="row2"><div class="field"><label for="df-pi">Standard input price ($ per million)</label><input id="df-pi" type="number" inputmode="decimal" min="0" step="0.05" value="1.5"></div>
<div class="field"><label for="df-po">Standard output price ($ per million)</label><input id="df-po" type="number" inputmode="decimal" min="0" step="0.05" value="9"></div></div>
<div class="row2"><div class="field"><label for="df-share">Share of jobs that can wait (%)</label><input id="df-share" type="number" inputmode="decimal" min="0" max="100" step="5" value="80"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Saving per month</span>
<div class="big"><span class="v" id="df-out-v">$1,008</span></div>
<ul class="lines"><li><span>Bill on Standard</span> <b id="df-std"></b></li><li><span>Bill with Deferred</span> <b id="df-new"></b></li><li><span>Saving per year</span> <b id="df-yr"></b></li><li><span>Chance a job is back within 24 hours</span> <b id="df-ot"></b></li><li><span>Worst case if every turn is slow</span> <b id="df-days"></b></li></ul>
<div class="verdict" id="df-verdict"></div>
</div></div>
</div>
<p class="note">Defaults are the hypothetical research agent in the worked example, priced at Gemini 3.5 Flash's Standard rates on Google's pricing page as read on 7 December 2026. Deferred is taken as 50% of Standard, as Google's Deferred tier page states. The on-time chance is 0.95 to the power of the number of turns, which assumes turns miss independently and treats Google's 95% target as a probability. Change the prices to match your model and invoice. Runs in your browser; nothing you enter leaves the page.</p>"""

def aiclicks_component():
    return """<div class="calc" data-aiclicks>
<div class="calc-head"><span class="lbl">AI click check for Search Console</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="ac-wc">Web clicks (Performance, Search results)</label><input id="ac-wc" type="number" inputmode="numeric" min="0" step="10" value="4200"></div>
<div class="field"><label for="ac-wi">Web impressions (same report)</label><input id="ac-wi" type="number" inputmode="numeric" min="0" step="100" value="210000"></div></div>
<div class="row2"><div class="field"><label for="ac-ac">AI clicks (Generative AI report)</label><input id="ac-ac" type="number" inputmode="numeric" min="0" step="1" value="126"></div>
<div class="field"><label for="ac-ai">AI impressions (Generative AI report)</label><input id="ac-ai" type="number" inputmode="numeric" min="0" step="100" value="18000"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">AI share of your web clicks</span>
<div class="big"><span class="v" id="ac-out">3.0%</span></div>
<ul class="lines"><li><span>AI share of web impressions</span> <b id="ac-is"></b></li><li><span>Click-through rate, AI answers</span> <b id="ac-cta"></b></li><li><span>Click-through rate, everything else</span> <b id="ac-ctr"></b></li><li><span>Clicks per 1,000 impressions, AI</span> <b id="ac-pa"></b></li><li><span>Clicks per 1,000 impressions, the rest</span> <b id="ac-pr"></b></li><li><span>AI rate as a share of the rest</span> <b id="ac-ratio"></b></li></ul>
<div class="verdict" id="ac-verdict"></div>
</div></div>
</div>
<p class="note">The defaults are a hypothetical site over 28 days, not real data. The tool treats AI clicks and impressions as part of the web totals, because Google's report draws on the Web search type; it subtracts them to get "the rest". Enter the same date range in both reports. Runs in your browser; nothing you enter leaves the page.</p>"""

def spamwin_component():
    return """<div class="calc" data-spamwin>
<div class="calc-head"><span class="lbl">Spam update window planner</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="sw-s">Spam update started</label><input id="sw-s" type="date" value="2026-12-08"></div>
<div class="field"><label for="sw-e">Spam update completed</label><input id="sw-e" type="date" value="2026-12-09"></div></div>
<div class="row2"><div class="field"><label for="sw-c">Core update started (blank if not yet)</label><input id="sw-c" type="date" value=""></div>
<div class="field"><label for="sw-n">Your normal weekly swing (%)</label><input id="sw-n" type="number" inputmode="decimal" min="0" step="0.5" value="8"></div></div>
<div class="row2"><div class="field"><label for="sw-a0">Clicks, week before the update</label><input id="sw-a0" type="number" inputmode="numeric" min="0" step="100" value="12000"></div>
<div class="field"><label for="sw-a1">Clicks, week after completion</label><input id="sw-a1" type="number" inputmode="numeric" min="0" step="100" value="11200"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Clean days to measure</span>
<div class="big"><span class="v" id="sw-out">7 days</span></div>
<ul class="lines"><li><span>After</span> <b id="sw-post"></b></li><li><span>Before</span> <b id="sw-pre"></b></li><li><span>Read on</span> <b id="sw-read"></b></li><li><span>Change</span> <b id="sw-chg"></b></li></ul>
<div class="verdict" id="sw-verdict"></div>
</div></div>
</div>
<p class="note">The week after completion starts the day after Google marks the update complete. If a core update starts inside it, the window is cut short, and a window under 7 days is not compared. Your normal swing is the biggest week-on-week change in a quiet stretch with no confirmed update. The example clicks are hypothetical. Runs in your browser; nothing you enter leaves the page.</p>"""

def cuwin_component():
    return """<div class="calc" data-cuwin>
<div class="calc-head"><span class="lbl">Core update window planner</span></div>
<div class="calc-body">
<div class="inputs">
<div class="row2"><div class="field"><label for="cw-ns">November update started</label><input id="cw-ns" type="date" value="2026-11-10"></div>
<div class="field"><label for="cw-ne">November update completed</label><input id="cw-ne" type="date" value="2026-11-24"></div></div>
<div class="row2"><div class="field"><label for="cw-ds">December update starts</label><input id="cw-ds" type="date" value="2026-12-15"></div>
<div class="field"><label for="cw-ly">Adjust with last year's data</label><select id="cw-ly"><option value="1" selected>Yes</option><option value="0">No, no data from last year</option></select></div></div>
<div class="row2"><div class="field"><label for="cw-a0">This year, clicks before</label><input id="cw-a0" type="number" inputmode="numeric" min="0" step="100" value="15000"></div>
<div class="field"><label for="cw-a1">This year, clicks after</label><input id="cw-a1" type="number" inputmode="numeric" min="0" step="100" value="18000"></div></div>
<div class="row2 cw-lyrow"><div class="field"><label for="cw-b0">Last year, clicks before</label><input id="cw-b0" type="number" inputmode="numeric" min="0" step="100" value="14000"></div>
<div class="field"><label for="cw-b1">Last year, clicks after</label><input id="cw-b1" type="number" inputmode="numeric" min="0" step="100" value="18200"></div></div>
</div>
<div class="out" aria-live="polite">
<span class="lbl">Clean window to measure</span>
<div class="big"><span class="v" id="cw-out">14 days</span></div>
<ul class="lines"><li><span>After</span> <b id="cw-post"></b></li><li><span>Before</span> <b id="cw-pre"></b></li><li class="cw-lyrow"><span>Last year, after</span> <b id="cw-lpost"></b></li><li class="cw-lyrow"><span>Last year, before</span> <b id="cw-lpre"></b></li><li><span>Clean days</span> <b id="cw-clean"></b></li><li><span>Update effect</span> <b id="cw-adj"></b></li></ul>
<div class="verdict" id="cw-verdict"></div>
</div></div>
</div>
<p class="note">The default December start is an estimate: 15 UK business days after Google's notice on 24 November 2026. Replace it with the real date when Google announces the rollout. With last year's data on, the window stops before the day that maps onto 11 December 2025, when last year's December core update began. Enter total clicks from Search Console for the windows shown. Runs in your browser; nothing you enter leaves the page.</p>"""

def cta_component(c, from_post=True):
    bullets = "".join(f"<li>{esc(b)}</li>" for b in c["bullets"])
    sec_label, sec_href = c["secondary"]
    return f'''<aside class="cta spot" aria-label="Work with Ashish"><span class="lbl">{esc(c["eyebrow"])}</span>
<h3>{esc(c["heading"])}</h3><p>{esc(c["body"])}</p><ul>{bullets}</ul>
<p>Tell me what you want to build, fix or automate. Within 24 hours I'll send you a free plan with the approach, timeline and a fixed price.</p>
<div class="acts"><a class="btn btn-p" href="{site('/#contact')}"{EXT}>Get your free project plan {ARROW}</a><a class="btn btn-g" href="{site(sec_href)}"{EXT}>{esc(sec_label)}</a></div></aside>'''

def doc(head_html, body_html, full=True):
    if full:
        return f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n{head_html}\n</head>\n<body>\n{body_html}\n<script>{JS}</script>\n</body>\n</html>\n'
    return f"{head_html}\n{body_html}\n<script>{JS}</script>\n"

def build_post(p):
    body = open(os.path.join(HERE, "posts", p["slug"] + ".html")).read()
    body = body.replace("{{CALC}}", calc_component() if "calc" in p.get("components", []) else "")
    body = body.replace("{{PLANNER}}", planner_component() if "planner" in p.get("components", []) else "")
    body = body.replace("{{BTCHECK}}", btcheck_component() if "btcheck" in p.get("components", []) else "")
    body = body.replace("{{TRIAGE}}", triage_component() if "triage" in p.get("components", []) else "")
    body = body.replace("{{AIEXPOSE}}", aiexpose_component() if "aiexpose" in p.get("components", []) else "")
    body = body.replace("{{CONSIST}}", consist_component() if "consist" in p.get("components", []) else "")
    body = body.replace("{{AICOST}}", aicost_component() if "aicost" in p.get("components", []) else "")
    body = body.replace("{{DEFER}}", defer_component() if "defer" in p.get("components", []) else "")
    body = body.replace("{{TSCHAL}}", tschal_component() if "tschal" in p.get("components", []) else "")
    body = body.replace("{{DATAFEE}}", datafee_component() if "datafee" in p.get("components", []) else "")
    body = body.replace("{{AICLICKS}}", aiclicks_component() if "aiclicks" in p.get("components", []) else "")
    body = body.replace("{{SPAMWIN}}", spamwin_component() if "spamwin" in p.get("components", []) else "")
    body = body.replace("{{CUWIN}}", cuwin_component() if "cuwin" in p.get("components", []) else "")
    body = body.replace("{{SEASONAL}}", seasonal_component() if "seasonal" in p.get("components", []) else "")
    body = body.replace("{{SPLIT}}", split_component() if "split" in p.get("components", []) else "")
    body = body.replace("{{MCPCHECK}}", mcpcheck_component() if "mcpcheck" in p.get("components", []) else "")
    body = body.replace("{{CTA}}", cta_component(p["cta"]))
    body = body.replace("{{SITE}}", SITE if PREVIEW else "")
    faq = p.get("faq", [])
    faq_html = ""
    if faq:
        items = "".join(f'<details class="qa"{" open" if i == 0 else ""}><summary>{esc(q)}<span class="pm" aria-hidden="true"></span></summary><p>{esc(a)}</p></details>' for i, (q, a) in enumerate(faq))
        faq_html = f'<h2 id="faq"><span class="no">FAQ</span>Frequently asked questions</h2><div class="faq">{items}</div>'
    body = body.replace("{{FAQ}}", faq_html)
    url = BASE + p["slug"] + "/"
    og = BASE + p["slug"] + "/og.png"
    make_og(p)
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p.get("meta", p["excerpt"]),
          "datePublished": p["date"], "dateModified": p["date"], "mainEntityOfPage": url, "image": og,
          "author": {"@type": "Person", "@id": SITE + "/#ashish", "name": "Ashish Tadigiri", "url": SITE + "/story/"},
          "publisher": {"@type": "Organization", "@id": SITE + "/#org", "name": "Ashish Infotech & Finance Solutions", "logo": {"@type": "ImageObject", "url": SITE + "/assets/img/icon-512.png"}},
          "articleSection": PILLARS[p["pillar"]], "inLanguage": "en-GB"}
    crumbs_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": BASE},
        {"@type": "ListItem", "position": 3, "name": p["title"], "item": url}]}
    if p.get("keywords"): ld["keywords"] = ", ".join([p["keyword"]] + p["keywords"])
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]} if faq else None
    extra = (f'<script type="application/ld+json">{json.dumps(faq_ld)}</script>' if faq_ld else "") + f'<script type="application/ld+json">{json.dumps(ld)}</script><script type="application/ld+json">{json.dumps(crumbs_ld)}</script><meta property="og:type" content="article"><meta property="article:published_time" content="{p["date"]}"><meta property="article:author" content="Ashish Tadigiri">'
    toc = "".join(f'<li><a href="#{i}">{esc(t)}</a></li>' for i, t in p["toc"])
    ret = f' <span class="ret">· retrieved {p["retrieved"]}</span>' if p.get("retrieved") else ""
    sources = "".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(t)}</a>{ret}</li>' for t, u in p["sources"])
    related = [q for q in posts if q["slug"] != p["slug"]][:2]
    rel_html = "".join(card(q).replace(f'href="{post_href(q["slug"])}"', f'href="{post_href(q["slug"], True)}"') for q in related)
    status_note = '<span class="status" style="padding:4px 9px;border-radius:999px;border:1px solid rgba(255,255,255,.14)">Draft preview</span>' if p.get("status") != "live" else ""
    page = f'''{header(True)}
<main>
<section class="post-hero"><div class="orb" style="left:-8%;top:-30%;width:560px;height:560px;background:rgba(25,195,255,.14)"></div><div class="orb" style="right:-10%;top:10%;width:420px;height:420px;background:rgba(178,60,255,.12)"></div>
<div class="wrap" style="position:relative">
<div class="crumbs"><a href="{site('/')}"{EXT}>Home</a><span>/</span><a href="{index_href(True)}">Blog</a><span>/</span><span>{PILLARS[p["pillar"]]}</span></div>
<h1>{p["title_html"]}</h1>
<p class="dek">{esc(p["dek"])}</p>
<div class="byline">
<div class="who">{MONO_AUTHOR}<div><b>Ashish Tadigiri</b><span>Founder · Ashish Infotech &amp; Finance Solutions</span></div></div>
<div class="facts"><span><b>{nice_date(p["date"])}</b></span><span><b>{p["read"]} min</b> read</span><span class="tag" data-p="{p["pillar"]}">{PILLARS[p["pillar"]]}</span>{status_note}</div>
<div class="share">
<button class="icon-btn" type="button" data-copy-link="{url}" aria-label="Copy link"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 13a5 5 0 0 0 7.07 0l3-3a5 5 0 0 0-7.07-7.07l-1 1"/><path d="M14 11a5 5 0 0 0-7.07 0l-3 3a5 5 0 0 0 7.07 7.07l1-1"/></svg></button>
<a class="icon-btn" href="https://www.linkedin.com/sharing/share-offsite/?url={url}" target="_blank" rel="noopener" aria-label="Share on LinkedIn"><svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10v7M8 7v.01M12 17v-4a2 2 0 0 1 4 0v4M12 10v7"/></svg></a>
<a class="icon-btn" href="https://x.com/intent/post?url={url}&amp;text={esc(p["title"])}" target="_blank" rel="noopener" aria-label="Share on X"><svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.8 3h3.1l-6.8 7.8L22 21h-6.2l-4.9-6.4L5.3 21H2.2l7.3-8.3L1.9 3h6.4l4.4 5.8L17.8 3zm-1.1 16.2h1.7L7.3 4.7H5.5l11.2 14.5z"/></svg></a>
</div></div></div></section>
<div class="wrap layout">
<article class="prose">
{body}
<div class="author">{MONO_AUTHOR}<div><b>Ashish Tadigiri</b><p>Founder of Ashish Infotech &amp; Finance Solutions. I engineer algorithmic trading systems, AI agents and fintech platforms. 250+ projects since 2014, including work for teams at Yahoo, Adobe and Nike.</p></div></div>
<h3 id="sources">Sources</h3>
<ol class="sources">{sources}</ol>
<p class="disc">{esc(p["disclaimer"])}</p>
</article>
<aside class="rail">
<nav class="toc" aria-label="Contents"><h4>Contents</h4><ol>{toc}</ol></nav>
<div class="mini-cta spot"><span class="lbl">Free project plan</span><p>Send me the problem. A plan, timeline and fixed price within 24 hours.</p><a class="btn btn-p" style="width:100%" href="{site('/#contact')}"{EXT}>Get my plan {ARROW}</a></div>
</aside>
</div>
<section class="related"><div class="wrap"><span class="lbl">Keep reading</span><h2>More lab notes</h2><div class="grid">{rel_html}</div></div></section>
</main>
{footer()}'''
    out_dir = os.path.join(OUT, p["slug"])
    os.makedirs(out_dir, exist_ok=True)
    open(os.path.join(out_dir, "index.html"), "w").write(doc(head(p.get("seo_title", p["title"]), p.get("meta", p["excerpt"]), url, og, extra, og_title=p["title"]), page, full=True))

def build_index():
    feat, rest = (posts[0], posts[1:]) if posts else (None, [])
    counts = {}
    for p in posts + (data["planned"] if PREVIEW else []):
        counts[p["pillar"]] = counts.get(p["pillar"], 0) + 1
    total = sum(counts.values())
    chips = f'<button class="chip" type="button" data-f="all" aria-pressed="true">All<span class="n">{total}</span></button>' + "".join(
        f'<button class="chip" type="button" data-f="{k}" aria-pressed="false">{v}<span class="n">{counts.get(k, 0)}</span></button>' for k, v in PILLARS.items() if counts.get(k))
    feat_html = ""
    if feat:
        status = f'<span class="status">Draft · {nice_date(feat["date"])}</span>' if feat.get("status") != "live" else f'<span>{feat["read"]} min read</span>'
        feat_html = f'''<a class="feat spot" data-pillar="{feat["pillar"]}" href="{post_href(feat["slug"])}"><div class="feat-art">{art(feat["pillar"])}</div>
<div class="feat-body"><span class="tag" data-p="{feat["pillar"]}">Latest · {PILLARS[feat["pillar"]]}</span><h2>{esc(feat["title"])}</h2><p>{esc(feat["excerpt"])}</p>
<div class="facts"><span><b>{nice_date(feat["date"])}</b></span>{status}</div><span class="btn btn-g" style="width:max-content">Read the note {ARROW}</span></div></a>'''
    cards = "".join(card(p) for p in rest) + ("".join(card(p, planned=True) for p in data["planned"]) if PREVIEW else "")
    url = BASE
    desc = "Lab notes from Ashish Tadigiri: this week's news in AI agents, algorithmic trading, prop firms, fintech and web performance, with the method and numbers to act on it."
    ld = {"@context": "https://schema.org", "@type": "Blog", "name": "Lab notes · Ashish Tadigiri", "url": url, "description": desc,
          "author": {"@id": SITE + "/#ashish"}, "publisher": {"@id": SITE + "/#org"},
          "blogPost": [{"@type": "BlogPosting", "headline": p["title"], "url": BASE + p["slug"] + "/", "datePublished": p["date"]} for p in posts if not PREVIEW]}
    extra = f'<script type="application/ld+json">{json.dumps(ld)}</script><meta property="og:type" content="website">'
    page = f'''{header()}
<main>
<section class="hero"><div class="orb" style="left:-6%;top:-20%;width:560px;height:560px;background:rgba(25,195,255,.16)"></div><div class="orb" style="right:-8%;top:20%;width:440px;height:440px;background:rgba(178,60,255,.14)"></div>
<div class="wrap" style="position:relative">
<span class="lbl">Blog · Lab notes</span>
<h1>The news, then<br><span class="grad">what to do about it.</span></h1>
<p>Twice a week I take one development in AI agents, algorithmic trading, prop firms, fintech or the web, and turn it into a method you can apply: the numbers, the formula and the decision rule. No jargon, no fluff.</p>
<div class="hero-meta"><span><b>Tue &amp; Fri</b> · new notes</span><span><b>{len(posts)}</b> published</span><span>By <b>Ashish Tadigiri</b></span></div>
</div></section>
<div class="wrap">
<div class="tools"><div class="chips" role="group" aria-label="Filter by topic">{chips}</div>
<label class="search" for="q"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><input id="q" type="search" placeholder="Search notes" autocomplete="off"></label></div>
{feat_html}
<div class="grid">{cards}<div class="empty" hidden>No notes match that yet. Try another topic or clear the search.</div></div>
<section class="nl-box spot"><div><span class="lbl">Have a problem like this?</span><h2>Get a free plan in 24 hours.</h2><p>Tell me what you want to build, fix or automate. You get the approach, the timeline and a fixed price, from me directly.</p></div>
<a class="btn btn-p" href="{site('/#contact')}"{EXT}>Get your free project plan {ARROW}</a></section>
</div>
</main>
{footer()}'''
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "index.html"), "w").write(doc(head("Blog | Ashish Tadigiri", desc, url, SITE + "/assets/img/og-image.jpg", extra), page, full=not PREVIEW))

def build_feeds():
    items = "".join(f'''<item><title>{esc(p["title"])}</title><link>{BASE}{p["slug"]}/</link><guid>{BASE}{p["slug"]}/</guid>
<pubDate>{format_datetime(datetime.datetime.fromisoformat(p["date"] + "T08:30:00+05:30"))}</pubDate><description>{esc(p["excerpt"])}</description><author>info@ashishtadigiri.in (Ashish Tadigiri)</author></item>''' for p in posts)
    open(os.path.join(OUT, "feed.xml"), "w").write(f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Ashish Tadigiri · Lab notes</title><link>{BASE}</link><description>The news, then what to do about it.</description><language>en-gb</language>{items}</channel></rss>
''')
    urls = [(BASE, posts[0]["date"] if posts else None)] + [(BASE + p["slug"] + "/", p["date"]) for p in posts]
    body = "".join(f"<url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>" for u, d in urls)
    open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n')

for p in posts:
    if os.path.exists(os.path.join(HERE, "posts", p["slug"] + ".html")):
        build_post(p)
build_index()
if not PREVIEW:
    build_feeds()
print("built", len(posts), "posts ->", OUT)
