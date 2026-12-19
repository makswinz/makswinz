"""Generates the animated SVGs for the makswinz profile README.

Run: python assets/build.py  (from the repo root; run assets/logo3d.py first for the 3D sprite)
Outputs: assets/hero.svg (dark hero) and, through cards.py, assets/card-plume.svg and
assets/card-counter.svg (herbarium specimen cards).
"""
import base64
import math
import random
import re
from pathlib import Path

HERE = Path(__file__).parent
random.seed(7)

MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
OWL_W, OWL_H = 316, 416  # assets/owl-hoodie.png, the Plume owl in the P hoodie
INK = "#0B1B3F"


def png_uri(path):
    return "data:image/png;base64," + base64.b64encode(Path(path).read_bytes()).decode()


def owl_img(x, y, h, cls):
    w = h * OWL_W / OWL_H
    return (f'<g class="{cls}"><image href="{png_uri(HERE / "owl-hoodie.png")}" x="{x:.0f}" y="{y:.0f}" '
            f'width="{w:.0f}" height="{h:.0f}" image-rendering="pixelated"/></g>'), w


def sparkles(spots, color="#DBE1FF"):
    """Four-point stars that twinkle around the owl."""
    out = []
    for i, (x, y, s) in enumerate(spots):
        d = f"M{x} {y - s}Q{x} {y} {x + s} {y}Q{x} {y} {x} {y + s}Q{x} {y} {x - s} {y}Q{x} {y} {x} {y - s}z"
        out.append(f'<path class="spk" style="animation-delay:{0.9 + i * 0.37:.2f}s" d="{d}" fill="{color}"/>')
    return "".join(out)


OWL_CSS = """
    .spk{opacity:0;transform-box:fill-box;transform-origin:center;animation:spk 2.6s ease-in-out infinite}
    @keyframes spk{0%,100%{opacity:0;transform:scale(.2) rotate(0)}50%{opacity:1;transform:scale(1) rotate(45deg)}}
    """

# 5x7 pixel font, just the glyphs we need
FONT = {
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
}


def pixel_word(word, x0, y0, px, gap=1):
    rects = []
    cx = x0
    for ch in word:
        for r, line in enumerate(FONT[ch]):
            for c, bit in enumerate(line):
                if bit == "1":
                    d = 0.25 + random.random() * 0.9
                    rects.append(
                        f'<rect class="tp" style="animation-delay:{d:.2f}s" x="{cx + c * px}" '
                        f'y="{y0 + r * px}" width="{px - 2}" height="{px - 2}" rx="2"/>'
                    )
        cx += (5 + gap) * px
    return "".join(rects), cx - gap * px - x0


def particles(n, x0, x1, y0, y1):
    cols = ["#316BF3", "#DBE1FF", "#0051D5", "#7FA4FF"]
    out = []
    for _ in range(n):
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        s = random.choice([3, 4, 5, 6])
        dur = random.uniform(6, 11)
        out.append(
            f'<rect class="pt" style="animation-duration:{dur:.1f}s;animation-delay:{-random.uniform(0, dur):.1f}s" '
            f'x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" fill="{random.choice(cols)}"/>'
        )
    return "".join(out)


# ------------------------------------------------------------------ hero (dark, unchanged design)

def hero():
    W, H = 1200, 420
    oh = 352
    ow = oh * OWL_W / OWL_H
    ox, oy = 1200 - 92 - ow, 34
    owl, _ = owl_img(ox, oy, oh, "hop")
    title, tw = pixel_word("MAX", 72, 92, 15)
    line = "> SEO, trading, gaming and whatnot."
    n = len(line)
    lw = n * 12.6
    css = f"""
    .land{{transform-box:fill-box;transform-origin:50% 100%;animation:land .9s cubic-bezier(.3,1.5,.5,1) .2s both}}
    @keyframes land{{0%{{opacity:0;transform:translateY(-60px)}}55%{{opacity:1;transform:translateY(0) scale(1.06,.9)}}100%{{transform:none}}}}
    .hop{{transform-box:fill-box;transform-origin:50% 100%;animation:hop 4.2s ease-in-out 1.8s infinite}}
    @keyframes hop{{0%,62%,100%{{transform:none}}68%{{transform:scale(1.05,.93)}}76%{{transform:translateY(-22px) scale(.97,1.04) rotate(-2deg)}}84%{{transform:translateY(0) scale(1.05,.94)}}90%{{transform:none}}}}
    .shadow{{transform-box:fill-box;transform-origin:center;animation:shadow 4.2s ease-in-out 1.8s infinite}}
    @keyframes shadow{{0%,62%,100%{{transform:none;opacity:.55}}76%{{transform:scale(.7);opacity:.25}}84%{{transform:scale(1.08)}}}}
    {OWL_CSS}
    .tp{{fill:#EAF0FF;transform-box:fill-box;transform-origin:center;animation:pop .45s cubic-bezier(.2,.9,.3,1.6) both}}
    @keyframes pop{{from{{transform:scale(0);fill:#316BF3}}to{{transform:scale(1)}}}}
    .shine{{animation:shine 4.5s ease-in-out 1.6s infinite}}
    @keyframes shine{{0%{{transform:translateX(-160px)}}45%,100%{{transform:translateX({tw + 160}px)}}}}
    .fade{{opacity:0;animation:fade .8s ease-out both}}
    @keyframes fade{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
    .type{{animation:type 2.6s steps({n}) 2s both}}
    @keyframes type{{from{{width:0}}to{{width:{lw:.0f}px}}}}
    .cur{{animation:move 2.6s steps({n}) 2s both,caret .9s step-end 2s infinite}}
    @keyframes move{{from{{transform:translateX(0)}}to{{transform:translateX({lw:.0f}px)}}}}
    @keyframes caret{{50%{{opacity:0}}}}
    .glow{{animation:glow 6s ease-in-out infinite}}
    @keyframes glow{{0%,100%{{opacity:.45}}50%{{opacity:.8}}}}
    .scan{{animation:scan 5s linear 2.2s infinite}}
    @keyframes scan{{from{{transform:translateY(-40px)}}to{{transform:translateY({H + 40}px)}}}}
    .pt{{opacity:0;animation-name:rise;animation-timing-function:linear;animation-iteration-count:infinite}}
    @keyframes rise{{0%{{opacity:0;transform:translateY(0)}}15%{{opacity:.9}}100%{{opacity:0;transform:translateY(-150px)}}}}
    @media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}}}
    """
    tags = ["SEO", "Trading", "Gaming", "Python", "C# / .NET"]
    tag_svg, tx = [], 72
    for i, t in enumerate(tags):
        w = len(t) * 9.4 + 28
        tag_svg.append(
            f'<g class="fade" style="animation-delay:{4.6 + i * 0.12:.2f}s">'
            f'<rect x="{tx}" y="338" width="{w:.0f}" height="30" rx="15" fill="#0E1C3F" stroke="#24418A"/>'
            f'<text x="{tx + w / 2:.0f}" y="358" text-anchor="middle" font-family="{MONO}" font-size="14" fill="#AFC3F2">{t}</text></g>'
        )
        tx += w + 10
    tx0 = 72 + tw + 26
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Max, student who builds cool stuff: SEO, trading, gaming">
<style>{css}</style>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#050914"/><stop offset=".6" stop-color="#081430"/><stop offset="1" stop-color="#0B1D47"/></linearGradient>
  <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#316BF3" stop-opacity=".55"/><stop offset="1" stop-color="#316BF3" stop-opacity="0"/></radialGradient>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><rect x="11" y="11" width="2" height="2" fill="#5B7CD6" opacity=".18"/></pattern>
  <linearGradient id="scanG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7FA4FF" stop-opacity="0"/><stop offset=".5" stop-color="#7FA4FF" stop-opacity=".22"/><stop offset="1" stop-color="#7FA4FF" stop-opacity="0"/></linearGradient>
  <linearGradient id="shineG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".95"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <clipPath id="titleClip">{title.replace('class="tp" ', '')}</clipPath>
  <clipPath id="typeClip"><rect class="type" x="70" y="262" width="0" height="34"/></clipPath>
</defs>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  <ellipse class="glow" cx="{ox + ow / 2}" cy="{oy + oh / 2}" rx="260" ry="220" fill="url(#halo)"/>
  {particles(18, ox - 60, ox + ow + 60, oy + 160, H)}
  <ellipse class="shadow" cx="{ox + ow / 2}" cy="{oy + oh - 4}" rx="{ow * 0.38:.0f}" ry="12" fill="#000" opacity=".55"/>
  <g class="land">{owl}</g>
  {sparkles([(ox - 30, oy + 70, 13), (ox + ow + 24, oy + 40, 16), (ox + ow + 40, oy + 190, 10), (ox - 46, oy + 220, 9), (ox + ow * 0.62, oy - 6, 8)])}
  <rect class="scan" x="0" y="0" width="{W}" height="40" fill="url(#scanG)"/>

  <g>{title}</g>
  <g clip-path="url(#titleClip)"><rect class="shine" x="0" y="80" width="110" height="130" fill="url(#shineG)" transform="skewX(-20)" opacity=".55"/></g>

  <text class="fade" style="animation-delay:1.3s" x="{tx0}" y="128" font-family="{MONO}" font-size="16" letter-spacing="3" fill="#5B7CD6">@makswinz</text>
  <text class="fade" style="animation-delay:1.45s" x="{tx0}" y="160" font-family="{SANS}" font-size="20" font-weight="600" fill="#DBE1FF">Student.</text>
  <text class="fade" style="animation-delay:1.55s" x="{tx0}" y="186" font-family="{SANS}" font-size="20" font-weight="600" fill="#316BF3">I build cool stuff</text>
  <text class="fade" style="animation-delay:1.65s" x="{tx0}" y="210" font-family="{SANS}" font-size="20" font-weight="600" fill="#7F93C4">when I have time.</text>

  <g clip-path="url(#typeClip)"><text x="72" y="286" font-family="{MONO}" font-size="21" fill="#AFC3F2" textLength="{lw:.0f}" lengthAdjust="spacingAndGlyphs">{line}</text></g>
  <rect class="cur" x="74" y="268" width="11" height="22" fill="#316BF3"/>
  {''.join(tag_svg)}
  <rect width="{W}" height="{H}" rx="18" fill="none" stroke="#1C3470" stroke-width="2"/>
</g>
</svg>"""


if __name__ == "__main__":
    (HERE / "hero.svg").write_text(hero(), encoding="utf-8")
    import cards  # the two project cards live in cards.py
    (HERE / "card-plume.svg").write_text(cards.card_plume(), encoding="utf-8")
    (HERE / "card-counter.svg").write_text(cards.card_counter(), encoding="utf-8")
    for f in ("hero.svg", "card-plume.svg", "card-counter.svg"):
        print(f, (HERE / f).stat().st_size, "bytes")
