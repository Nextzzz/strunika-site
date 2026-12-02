"""Store frames 4-10 (user, 2026-12-02): the gold ground of montage_gold.py
with big simple shapes running across the seams, the same caption rules as
frames 1-3 (montage_photo.py: one size in both languages, as many lines in
both, two words in the accent colour, centred between the frame's top edge
and the phone) and the same phones: tilted and cut on one frame, whole and
straight on the next.

    python tools/montage_rest.py [lang]

Writes shots/store-photo/<lang>/04_*.png ... 10_*.png and _preview_rest.png.
"""
import sys, math, pathlib
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import montage_scene as ms
import montage_photo as mp
from montage import SRC, ROOT, W, H

OUT = ROOT / "shots" / "store-photo"
GOLD_TOP, GOLD_BOTTOM = (234, 194, 106), (210, 164, 70)
SHAPE = (196, 148, 56)                       # a step darker than the ground
SHAPE_LIGHT = (246, 214, 140)                # and one lighter
SHAPE_DARK = (176, 128, 44)                  # low down, under the phones' shadow
INK = (22, 17, 11)
ACCENT = (122, 63, 20)                       # deep copper: reads on gold

FRAMES = {
    "en": [
        ("sheet", "**Key**, capo,\n**speed**"),
        ("editor", "**Fix** any\n**chord**"),
        ("squares", "**Bars** and\n**beats**"),
        ("pdf_bars", "**PDF** in\none tap"),
        ("setlists", "Your\n**setlists**"),
        ("tuner", "Built-in\n**tuner**"),
        ("dictionary", "**168**\nchords"),
    ],
    "uk": [
        ("sheet", "**Тон**, капо,\n**темп**"),
        ("editor", "**Виправ**\n**акорд**"),
        ("squares", "**Такти**\nі **долі**"),
        ("pdf_bars", "**PDF** одним\nдотиком"),
        ("setlists", "Твої\n**сетлісти**"),
        ("tuner", "**Тюнер**\nпід рукою"),
        ("dictionary", "**168**\nакордів"),
    ],
}


def ground(n):
    img = Image.new("RGB", (n * W, H), GOLD_BOTTOM)
    top = Image.new("RGB", (n * W, H), GOLD_TOP)
    mask = Image.linear_gradient("L").resize((n * W, H)).point(lambda v: 255 - v)
    img = Image.composite(top, img, mask).convert("RGBA")
    # Big circles on the seams, a step darker or lighter than the ground, so
    # the frames read as one strip in the store; a few small ones between.
    # The phones take most of each frame, so the shapes live where they do
    # not: the seams (the gutters between phones) and the top corners.
    d = ImageDraw.Draw(img)
    for k in range(n + 1):
        x = k * W
        # a big circle on every seam, high or low in turn
        r = 470
        y = 330 if k % 2 else 2300
        d.ellipse([x - r, y - r, x + r, y + r], fill=SHAPE if k % 2 else SHAPE_DARK)
        # a ring round it, lighter
        R = r + 70
        d.ellipse([x - R, y - R, x + R, y + R], outline=SHAPE_LIGHT, width=18)
    return img


def place(canvas, x0, shot, head, angle):
    """As frames 1-3 place theirs (montage_photo.panorama)."""
    baseline = mp.caption(canvas, x0, head, 220, "center", y=mp.CAPTION_TOP, draw=False)
    body_top = baseline + mp.CAPTION_GAP
    scale = mp.TILT_SCALE if angle else (H - mp.BOTTOM_GAP - body_top) / (H + 2 * ms.BEZEL / 0.77)
    sw, sh = int(W * scale), int(H * scale)
    bezel_px = max(4, int(ms.BEZEL * scale / 0.77))
    m = bezel_px + int(18 * scale / 0.77) + 4
    a = math.radians(abs(angle))
    rot_h = (sw + 2 * m) * math.sin(a) + (sh + 2 * m) * math.cos(a)
    cy = body_top - (m - bezel_px) * math.cos(a) + rot_h / 2
    ms.phone(canvas, shot, x0 + W / 2, cy, sw, angle=angle)
    phone_top_mid = body_top + (sw / 2 + bezel_px) * math.sin(a)
    block = baseline - mp.CAPTION_TOP
    mp.caption(canvas, x0, head, 220, "center", y=(phone_top_mid - block) / 2,
               ink=INK, accent=ACCENT, shade=(90, 60, 20, 90))


def frames(lang):
    items = FRAMES[lang]
    n = len(items)
    ms.CW = n * W
    ms.BEZEL = mp.BEZEL
    canvas = ground(n)
    for i, (name, head) in enumerate(items):
        shot = Image.open(SRC / lang / f"{name}.png").convert("RGB")
        # Frame 4 follows frame 3 (tilted): whole first, then tilted, and so on.
        angle = 0 if i % 2 == 0 else (6 if i % 4 == 1 else -6)
        place(canvas, i * W, shot, head, angle)
    c = canvas.convert("RGB")
    return [(name, c.crop((i * W, 0, (i + 1) * W, H))) for i, (name, _) in enumerate(items)]


def main(argv):
    for lang in FRAMES:
        if argv and argv[0] != lang: continue
        out = OUT / lang
        out.mkdir(parents=True, exist_ok=True)
        fs = frames(lang)
        for i, (name, f) in enumerate(fs, 4):
            f.save(out / f"{i:02d}_{name}.png", optimize=True)
        prev = Image.new("RGB", (len(fs) * (W + 40), H), (255, 255, 255))
        for i, (_, f) in enumerate(fs):
            prev.paste(f, (i * (W + 40), 0))
        prev.resize((prev.width // 4, H // 4)).save(out / "_preview_rest.png")
        print(out.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
