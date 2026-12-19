"""The two project cards, as physical objects: herbarium specimen sheets clipped to a
brushed-metal board (the screwed metal plates and clipped cards of abdelseo.fr, moved
into a nature world). Each sheet holds a Polaroid of the logo, a pressed fern and a glued label.

  python assets/cards.py  -> assets/card-plume.svg, assets/card-counter.svg
"""
import base64
import io
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image

from build import HERE, MONO, SANS, png_uri

W, H = 600, 300
SERIF = "Georgia,'Times New Roman',serif"
INK, PAPER, PENCIL = "#1B2333", "#F2EEE4", "#7A7263"


def uri(im, fmt="PNG", **kw):
    buf = io.BytesIO()
    im.save(buf, fmt, **kw)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def defs_common():
    return f"""
<filter id="brush" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".003 .7" numOctaves="2" seed="8"/>
  <feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .09 0"/></filter>
<filter id="grain" x="0" y="0" width="1" height="1"><feTurbulence type="fractalNoise" baseFrequency=".85" numOctaves="2" seed="3"/>
  <feColorMatrix values="0 0 0 0 .3  0 0 0 0 .25  0 0 0 0 .2  0 0 0 .09 0"/></filter>
<filter id="lift" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="7" stdDeviation="7" flood-color="#000" flood-opacity=".5"/></filter>
<filter id="soft" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="2" flood-color="#2A2418" flood-opacity=".28"/></filter>
<linearGradient id="board" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#232B3A"/><stop offset="1" stop-color="#151B27"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".07"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="studioB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9EEF8"/><stop offset=".7" stop-color="#DCE4F3"/><stop offset="1" stop-color="#C9D3E8"/></linearGradient>
<radialGradient id="spotB" cx=".5" cy=".45" r=".5"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".9"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<radialGradient id="spotO" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#FFD3A6"/><stop offset=".6" stop-color="#FFE7D0" stop-opacity=".8"/><stop offset="1" stop-color="#FFF7EF" stop-opacity="0"/></radialGradient>
<radialGradient id="pv" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#C9BEA6" stop-opacity="0"/><stop offset="1" stop-color="#C9BEA6" stop-opacity=".45"/></radialGradient>
<linearGradient id="gloss" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".45" stop-color="#fff" stop-opacity=".04"/><stop offset=".46" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="pinA" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#55744F"/><stop offset="1" stop-color="#8FAE7A"/></linearGradient>
<linearGradient id="pinB" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#617F56"/><stop offset="1" stop-color="#A3B47C"/></linearGradient>
<filter id="press" x="-10%" y="-10%" width="120%" height="120%"><feDropShadow dx=".6" dy="1.2" stdDeviation=".8" flood-color="#3A3020" flood-opacity=".3"/></filter>
<filter id="glue" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="#3A3020" flood-opacity=".22"/></filter>
<radialGradient id="screw" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#F1F3F6"/><stop offset=".55" stop-color="#A9B0BA"/><stop offset="1" stop-color="#5E6570"/></radialGradient>
"""


CSS = """
.sheen{animation:sheen 7s ease-in-out infinite}
@keyframes sheen{0%{transform:translateX(-420px)}60%,100%{transform:translateX(720px)}}
.swing{transform-box:view-box;animation:swing 5s ease-in-out infinite}
@keyframes swing{0%,100%{transform:rotate(-.9deg)}50%{transform:rotate(.9deg)}}
.spin{animation:spin 3.4s steps(24) infinite}
@keyframes spin{to{transform:translateX(-6240px)}}
.wob{transform-box:fill-box;transform-origin:center;animation:wob 4s ease-in-out infinite}
@keyframes wob{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-4px) rotate(-3deg)}}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:1;transform:scale(1)}50%{opacity:.45;transform:scale(.75)}}
.breathe{transform-box:fill-box;transform-origin:center;animation:breathe 4s ease-in-out infinite}
@keyframes breathe{0%,100%{transform:scale(1)}50%{transform:scale(1.07)}}
@media (prefers-reduced-motion:reduce){.sheen,.swing,.spin,.wob,.breathe,.pulse{animation:none}}
"""


def board(inner):
    rng = random.Random(2)
    screws = "".join(
        f'<g transform="translate({x} {y}) rotate({rng.uniform(0, 180):.0f})"><circle r="5.5" fill="url(#screw)" stroke="#4B525C" stroke-width=".6"/>'
        f'<path d="M-3.4 0H3.4" stroke="#4B525C" stroke-width="1.3" stroke-linecap="round"/></g>'
        for x, y in ((14, 14), (W - 14, 14), (14, H - 14), (W - 14, H - 14)))
    return (f'<rect width="{W}" height="{H}" fill="url(#board)"/><rect width="{W}" height="{H}" filter="url(#brush)"/>'
            f'<rect class="sheen" x="0" y="0" width="260" height="{H}" fill="url(#sheen)" transform="skewX(-18)"/>'
            + screws
            + f'<text x="{W / 2}" y="{H - 6.5}" text-anchor="middle" font-family="{MONO}" font-size="8.5" letter-spacing="3.5" fill="#0A0E16">SPECIMEN BOARD / MAKSWINZ</text>'
            + f'<text x="{W / 2}" y="{H - 5.8}" text-anchor="middle" font-family="{MONO}" font-size="8.5" letter-spacing="3.5" fill="#8A93A6" opacity=".85">SPECIMEN BOARD / MAKSWINZ</text>'
            + inner)


def tape(x, y, w, ang, col="#BFD0F6", op=.82):
    """Washi tape with torn ends."""
    teeth = 7
    right = "".join(f"L{w + (1.6 if i % 2 else -1.6):.1f} {i * 22 / teeth:.1f}" for i in range(teeth + 1))      # down
    left = "".join(f"L{(-1.6 if i % 2 else 1.6):.1f} {22 - i * 22 / teeth:.1f}" for i in range(teeth + 1))      # up
    return (f'<g transform="translate({x} {y}) rotate({ang})"><path d="M1.6 0H{w - 1.6}{right}{left}z" fill="{col}" opacity="{op}"/>'
            f'<path d="M0 3H{w}M2 9H{w * .6}M{w * .3} 15H{w - 2}" stroke="#fff" stroke-opacity=".3" stroke-width=".8"/>'
            f'<path d="M{w * .15} 6L{w * .4} 7M{w * .55} 12L{w * .9} 11" stroke="#8A7A5A" stroke-opacity=".18" stroke-width=".6"/></g>')


def clip(x, y, s=1.0):
    """A steel paper clip seen from the front."""
    d = "M0 0V44A7 7 0 0 0 14 44V-6A10 10 0 0 0 -6 -6V40"
    return (f'<g transform="translate({x} {y}) scale({s})" fill="none" stroke-linecap="round">'
            f'<path d="{d}" stroke="#5E6570" stroke-width="3.2" transform="translate(.8 1)"/>'
            f'<path d="{d}" stroke="#D3D8DF" stroke-width="2.4"/><path d="{d}" stroke="#fff" stroke-width=".7" stroke-opacity=".7"/></g>')


def label(x, y, no, title, line, rows, alive):
    """Printed specimen label glued onto the sheet."""
    w, h = 244, 206
    ix = x + 14
    dot = "#3FAE6A" if alive else "#B4533F"
    out = [f'<g transform="rotate(-.5 {x + w / 2} {y + h / 2})">',
           f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FBF9F4" stroke="#DCD3C2" stroke-width=".8" filter="url(#glue)"/>',
           f'<rect x="{x + 4}" y="{y + 4}" width="{w - 8}" height="{h - 8}" fill="none" stroke="#E6DECF" stroke-width=".6"/>',
           f'<text x="{ix}" y="{y + 22}" font-family="{MONO}" font-size="10.5" letter-spacing="2.2" fill="{PENCIL}">NO. {no}</text>',
           f'<text x="{x + w - 14}" y="{y + 22}" text-anchor="end" font-family="{MONO}" font-size="9" letter-spacing="1.8" fill="{PENCIL}">HERB. MAKSWINZ</text>',
           f'<line x1="{ix}" y1="{y + 30}" x2="{x + w - 14}" y2="{y + 30}" stroke="#2A2A2A" stroke-width=".8"/>',
           f'<text x="{ix - 2}" y="{y + 72}" font-family="{SANS}" font-size="38" font-weight="300" letter-spacing="-1" fill="{INK}">{title}</text>',
           f'<text x="{ix}" y="{y + 96}" font-family="{SANS}" font-size="14.5" fill="#3B3A36">{line}</text>']
    ty = y + 110
    for i, (k, v) in enumerate(rows):
        yy = ty + i * 26
        out.append(f'<line x1="{ix}" y1="{yy}" x2="{x + w - 14}" y2="{yy}" stroke="#DCD3C2"/>')
        val = v
        if k == "status":
            out.append(f'<circle class="{"pulse" if alive else ""}" cx="{ix + 70}" cy="{yy + 13.5}" r="3.4" fill="{dot}"/>')
            out.append(f'<text x="{ix + 80}" y="{yy + 18}" font-family="{MONO}" font-size="12" fill="{INK}">{val}</text>')
        else:
            out.append(f'<text x="{ix + 66}" y="{yy + 18}" font-family="{MONO}" font-size="12" fill="{INK}">{val}</text>')
        out.append(f'<text x="{ix}" y="{yy + 18}" font-family="{MONO}" font-size="12" fill="{PENCIL}">{k}</text>')
    yy = ty + len(rows) * 26
    out.append(f'<line x1="{ix}" y1="{yy}" x2="{x + w - 14}" y2="{yy}" stroke="#DCD3C2"/></g>')
    return "".join(out)


def sheet(content, ang):
    sx, sy, sw, sh = 26, 24, W - 52, H - 50
    return (f'<g transform="rotate({ang} {W / 2} {H / 2})">'
            f'<g filter="url(#lift)"><rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="2" fill="{PAPER}"/></g>'
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="2" filter="url(#grain)"/>'
            f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="2" fill="url(#pv)"/>'
            f'<g transform="translate({sx} {sy})">{content}</g></g>')


def fern(length, rng, col="#6E8C63", vein="#4C6644", pinna=.34):
    """Pressed fern frond, grown procedurally: a curved rachis with alternating lobed pinnae,
    longest just below the middle, tapering to the tip."""
    n = 15
    out = []
    # rachis: gentle curve from (0,0) up to (bend, -length)
    bend = length * .18
    def at(t):
        return (bend * t * t, -length * t)
    rx = " ".join(f"{at(i / 20)[0]:.1f},{at(i / 20)[1]:.1f}" for i in range(21))
    for i in range(n):
        t = .08 + .9 * i / n
        x, y = at(t)
        dx, dy = 2 * bend * t, -length          # tangent
        base = math.degrees(math.atan2(dy, dx))
        L = length * pinna * math.sin(math.pi * min(1, (1 - t) * 1.05)) ** .7 * (0.75 + .25 * t ** .3)
        if L < 3:
            continue
        side = 1 if i % 2 else -1
        ang = base + side * (58 - 18 * t)
        w = max(1.2, L * .2)
        lobes = max(3, int(L / (w * 1.1)))
        top, bot = [], []
        for k in range(lobes * 2 + 1):
            u = k / (lobes * 2)
            r = w * (1 - u) ** .6 * (.72 + .28 * abs(math.sin(u * lobes * math.pi)))
            top.append(f"{u * L:.1f},{-r:.1f}")
            bot.append(f"{u * L:.1f},{r:.1f}")
        shape = "M0,0L" + " ".join(top) + " L" + " ".join(reversed(bot)) + "Z"
        shade = "url(#pinA)" if rng.random() < .65 else "url(#pinB)"
        out.append(f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
                   f'<path d="{shape}" fill="{shade}" stroke="{vein}" stroke-width=".35" stroke-opacity=".6"/>'
                   f'<path d="M0 0H{L * .92:.1f}" stroke="{vein}" stroke-width=".45" opacity=".7"/></g>')
    out.insert(0, f'<polyline points="{rx}" fill="none" stroke="{vein}" stroke-width="1.6" stroke-linecap="round"/>')
    return f'<g opacity=".95" filter="url(#press)">{"".join(out)}</g>'


def polaroid(x, y, pw, ph, photo, caption, ang, clip_at):
    """White instant-photo frame with a clipped top; `photo` is SVG content sized pw x ph."""
    return (f'<g class="swing" style="transform-origin:{x + clip_at}px {y - 6}px">'
            f'<g transform="rotate({ang} {x + pw / 2} {y + ph / 2})" filter="url(#soft)">'
            f'<rect x="{x - 10}" y="{y - 10}" width="{pw + 20}" height="{ph + 50}" fill="#FDFCF8"/>'
            f'<svg x="{x}" y="{y}" width="{pw}" height="{ph}" viewBox="0 0 {pw} {ph}" overflow="hidden">{photo}</svg>'
            f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" fill="url(#gloss)"/>'
            f'<rect x="{x}" y="{y}" width="{pw}" height="{ph}" fill="none" stroke="#000" stroke-opacity=".1"/>'
            f'<text x="{x}" y="{y + ph + 30}" font-family="{SERIF}" font-style="italic" font-size="14" fill="#4A4438">{caption}</text></g>'
            f'{clip(x + clip_at, y - 30, .9)}</g>')


def plume_photo(pw, ph):
    """Studio shot of the spinning 3D P: soft blue sweep backdrop, floor shadow."""
    frames, fs, s = 24, 260, 134
    lx, ly = (pw - s) / 2, (ph - s) / 2 - 6
    return (f'<rect width="{pw}" height="{ph}" fill="url(#studioB)"/>'
            f'<ellipse cx="{pw / 2}" cy="{ph * .52}" rx="{pw * .42}" ry="{ph * .42}" fill="url(#spotB)"/>'
            f'<ellipse cx="{pw / 2}" cy="{ly + s - 12}" rx="44" ry="6" fill="#0B1B3F" opacity=".22"/>'
            f'<svg x="{lx}" y="{ly}" width="{s}" height="{s}" viewBox="0 0 {fs} {fs}" overflow="hidden">'
            f'<image class="spin" href="{png_uri(HERE / "plume-3d-sprite.png")}" width="{frames * fs}" height="{fs}"/></svg>')


def counter_photo_svg(pw, ph):
    """The Counter logo centred in a round pool of warm light."""
    s = 86
    cx, cy = pw / 2, ph / 2 - 2
    return (f'<rect width="{pw}" height="{ph}" fill="#FFF7EF"/>'
            f'<circle class="breathe" cx="{cx}" cy="{cy}" r="{ph * .46:.0f}" fill="url(#spotO)"/>'
            f'<ellipse cx="{cx}" cy="{cy + s / 2 + 10}" rx="34" ry="5" fill="#7A3A10" opacity=".18"/>'
            f'<g class="wob">{counter_logo(cx - s / 2, cy - s / 2, s)}</g>')


def counter_logo(x, y, s):
    import re
    logo = (Path.home() / "FocusNotch/Assets/logo.svg").read_text(encoding="utf-8")
    logo = re.sub(r"<\?xml[^>]*>|<title[^<]*</title>|<desc[^<]*</desc>", "", logo)
    for i in set(re.findall(r'id="([^"]+)"', logo)):
        logo = logo.replace(f'id="{i}"', f'id="c-{i}"').replace(f"url(#{i})", f"url(#c-{i})")
    logo = re.sub(r'\srole="[^"]*"|\saria-labelledby="[^"]*"', "", logo)
    return logo.replace("<svg ", f'<svg x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" ', 1)


def card_plume():
    rng = random.Random(4)
    pw, ph = 168, 134
    content = (
        f'<g transform="translate(150 246) rotate(-6)">{fern(96, rng, pinna=.3)}</g>'
        f'<g transform="translate(176 244) rotate(21)">{fern(200, rng, pinna=.25)}</g>'
        + tape(166, 226, 44, -30, col="#E6DCC4", op=.88)
        + polaroid(32, 30, pw, ph, plume_photo(pw, ph), "plume, discontinued", -2.5, 28)
        + label(286, 20, "01", "Plume SEO", "Project is kaput. I killed it.",
                [("status", "discontinued"), ("kind", "SEO writing engine"), ("built", "solo")], alive=False)
    )
    return svg(board(sheet(content, -1.1)), "Plume SEO. Project is kaput. I killed it.")


def card_counter():
    rng = random.Random(11)
    pw, ph = 168, 134
    content = (
        f'<g transform="translate(154 246) rotate(-8)">{fern(92, rng, pinna=.3)}</g>'
        f'<g transform="translate(178 244) rotate(20)">{fern(196, rng, pinna=.25)}</g>'
        + tape(168, 226, 44, -30, col="#E6DCC4", op=.88)
        + polaroid(36, 30, pw, ph, counter_photo_svg(pw, ph), "counter, alive and counting", 2.2, 132)
        + label(286, 20, "02", "Counter", "A focus timer living in a notch.",
                [("status", "alive"), ("habitat", "top of your screen"), ("care", "local only, MIT")], alive=True)
    )
    return svg(board(sheet(content, .8)), "Counter. A focus timer that lives in a notch.")


def svg(body, label_txt):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{label_txt}">'
            f'<style>{CSS}</style><defs><clipPath id="cf"><rect width="{W}" height="{H}" rx="10"/></clipPath>'
            f'{defs_common()}</defs><g clip-path="url(#cf)">{body}</g></svg>')


if __name__ == "__main__":
    (HERE / "card-plume.svg").write_text(card_plume(), encoding="utf-8")
    (HERE / "card-counter.svg").write_text(card_counter(), encoding="utf-8")
    for f in ("card-plume.svg", "card-counter.svg"):
        print(f, (HERE / f).stat().st_size, "bytes")
