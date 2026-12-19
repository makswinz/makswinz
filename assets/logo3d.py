"""Renders the Plume "P" feather logo as an extruded 3D object swinging on its Y axis.

Output: assets/plume-3d-sprite.png, a horizontal strip of FRAMES frames that build.py
plays with a steps() animation (SVG on GitHub has no real 3D, so the 3D is pre-rendered).
Run: python assets/logo3d.py
"""
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).parent
SRC = Path.home() / "Downloads/Plumeseo-bluelogo-ai-saas.png"
FRAMES = 24
SIZE = 260          # output frame size in px
SS = 2              # supersampling
SWING = 38          # degrees each way


def logo_mask():
    im = np.asarray(Image.open(SRC).convert("RGB")).astype(float)
    # white logo on blue: whiteness = how far the red channel climbs above the blue background
    m = np.clip((im[..., 0] - 40) / (255 - 40), 0, 1)
    mask = Image.fromarray((m * 255).astype(np.uint8))
    return mask.crop(mask.point(lambda v: 255 if v > 60 else 0).getbbox())


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def solid(size, rgb, mask):
    layer = Image.new("RGBA", size, rgb + (0,))
    layer.putalpha(mask)
    return layer


def render(mask, angle):
    S = SIZE * SS
    h = int(S * 0.72)
    w = int(mask.width * h / mask.height)
    base = mask.resize((w, h), Image.LANCZOS)

    a = math.radians(angle)
    fw = max(2, int(w * math.cos(a)))
    front = base.resize((fw, h), Image.LANCZOS)
    depth = int(w * 0.20)
    dx_per = math.sin(a)            # side face shows on the side we turn toward
    dy_per = 0.22                   # slight top-down camera

    canvas = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    x0 = (S - fw) // 2 - int(depth * dx_per / 2)
    y0 = (S - h) // 2 - int(depth * dy_per / 2)

    # extrusion, back to front, darker at the back
    for k in range(depth, 0, -1):
        col = lerp((18, 58, 170), (5, 16, 60), k / depth)
        canvas.alpha_composite(solid(front.size, col, front), (x0 + int(k * dx_per), y0 + int(k * dy_per)))

    # front face: vertical gradient + specular band that slides as it turns
    yy, xx = np.mgrid[0:h, 0:fw]
    g = yy / h
    top, mid, bot = np.array([92, 146, 255]), np.array([38, 98, 236]), np.array([16, 56, 178])
    rgb = np.where(g[..., None] < 0.5,
                   top + (mid - top) * (g[..., None] / 0.5),
                   mid + (bot - mid) * ((g[..., None] - 0.5) / 0.5))
    band_pos = 0.5 - angle / (2 * SWING) * 0.9
    d = (xx / fw * 0.8 + yy / h * 0.6) - (band_pos + 0.3)
    spec = np.exp(-(d ** 2) / 0.004) * 0.32
    rgb = rgb + (255 - rgb) * spec[..., None]
    face = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    face.putalpha(front)
    canvas.alpha_composite(face, (x0, y0))

    # bevel: bright rim on the top-left edges of the face
    fa = np.asarray(front).astype(float) / 255
    shifted = np.zeros_like(fa)
    o = 3 * SS
    shifted[o:, o:] = fa[:-o, :-o]
    rim = np.clip(fa - shifted, 0, 1)
    rim_img = Image.new("RGBA", front.size, (230, 240, 255, 0))
    rim_img.putalpha(Image.fromarray((rim * 140).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6 * SS)))
    canvas.alpha_composite(rim_img, (x0, y0))

    return canvas.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    mask = logo_mask()
    sheet = Image.new("RGBA", (SIZE * FRAMES, SIZE), (0, 0, 0, 0))
    for i in range(FRAMES):
        sheet.alpha_composite(render(mask, SWING * math.sin(2 * math.pi * i / FRAMES)), (i * SIZE, 0))
    # 256-colour palette keeps alpha and cuts the file ~5x with no visible loss
    sheet = sheet.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    sheet.save(HERE / "plume-3d-sprite.png", optimize=True)
    print("sprite", sheet.size, (HERE / "plume-3d-sprite.png").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
