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
from PIL import Image, ImageDraw, ImageFilter, ImageChops

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import montage_scene as ms
import montage_photo as mp
from montage import SRC, ROOT, W, H

OUT = ROOT / "shots" / "store-photo"

# Two looks to compare (user, 2026-12-02, after Chordify's store frames:
# plain muted circles running as a wave across the seams, never under the
# caption, so the text stands on a plain ground).
THEMES = {
    "gold": dict(top=(234, 194, 106), bottom=(214, 168, 76), shape=(188, 138, 50),
                 ink=(22, 17, 11), accent=(122, 63, 20), shade=(90, 60, 20, 80)),
    "dark": dict(top=(40, 28, 19), bottom=(24, 17, 12), shape=(92, 66, 32),
                 ink=(250, 234, 198), accent=(255, 204, 104), shade=(0, 0, 0, 200)),
    # 1.0.6's glass (owner, 2026-12-18: "the colours changed a little"): the app's own ground,
    # near-black ink with a warm amber light and a faint olive one, the circles become soft glows.
    "glass": dict(top=(30, 23, 14), bottom=(17, 13, 8), shape=(120, 84, 36), shape2=(44, 54, 42),
                  ink=(250, 234, 198), accent=(255, 204, 104), shade=(0, 0, 0, 200), glow=True),
}
THEME = THEMES["dark"]                       # the user's choice, 2026-12-02
REST_TILT_SCALE, REST_WHOLE_SCALE = 0.90, 1.0      # as frames 1-3 (user, 2026-12-02: their phones, Chordify only for the ground)

FRAMES = {
    "en": [
        ("sheet", "**Key**, capo,\n**speed**"),
        ("editor", "**Edit** your\n**songs**"),
        ("squares", "**Bars** and\n**beats**"),
        ("pdf_lyrics", "**Export**\nfor **friends**"),
        ("setlists", "Your\n**setlists**"),
        ("tuner", "Built-in\n**tuner**"),
        ("dictionary", "**168**\nchords"),
    ],
    "uk": [
        ("sheet", "**Тон**, капо,\n**темп**"),
        ("editor", "**Редагуй**\n**пісні**"),
        ("squares", "**Такти**\nі **долі**"),
        ("pdf_lyrics", "**Експорт**\nдля **друзів**"),
        ("setlists", "Твої\n**сетлісти**"),
        ("tuner", "**Тюнер**\nпід рукою"),
        ("dictionary", "**168**\nакордів"),
    ],
}



def edit_track(shot):
    """The conveyor while editing is a step lighter in 1.0.3 (user, 2026-12-05):
    Surface2 #2C2316 -> EditTrack #4A3B25 on the wave. Each pixel of the band
    is read as the ground (Bg) blended toward Surface2, and keeps its blend
    toward the new colour; anything off that line (the gold pill, the
    cursor) is left as it was."""
    import numpy as np
    a = np.asarray(shot, dtype=np.float32).copy()
    bg, old, new = (np.array(c, np.float32) for c in ((22, 17, 11), (44, 35, 22), (74, 59, 37)))
    band = a[820:1960]
    axis = old - bg
    t = np.clip(((band - bg) @ axis) / (axis @ axis), 0, 1.2)
    off = np.linalg.norm(band - (bg + t[..., None] * axis), axis=2)
    on = (off < 4) & (t > 0.02)
    band[on] = bg + t[on][:, None] * (new - bg)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def ground(n):
    t = THEME
    img = Image.new("RGB", (n * W, H), t["bottom"])
    top = Image.new("RGB", (n * W, H), t["top"])
    mask = Image.linear_gradient("L").resize((n * W, H)).point(lambda v: 255 - v)
    img = Image.composite(top, img, mask).convert("RGBA")
    if t.get("glow"):
        return glows(img, n)
    d = ImageDraw.Draw(img)
    # A wave of circles: on every seam one, in the middle and low in turn,
    # big and smaller in turn, and a small one in the far top corners. Half
    # of each seam's circle is in either frame; none reaches the caption.
    # With phones as big as frames 1-3's, the circles must be big too to show
    # past them: on every seam one, high-middle and low in turn, and a small
    # one in the top corners of every other seam, beside the caption.
    for k in range(n + 1):
        x = k * W
        if k % 2:
            r, y = 560, 1450
        else:
            r, y = 430, 2520
            d.ellipse([x - 190, -150, x + 190, 230], fill=t["shape"])
        d.ellipse([x - r, y - r, x + r, y + r], fill=t["shape"])
    return img


def glows(img, n):
    """The circles' places, lit instead of drawn: blurred discs at an eighth of the size (a blur
    of hundreds of pixels on the whole strip would take minutes), amber on the high seams,
    olive on the low ones, added over the ground."""
    t, q = THEME, 8
    lay = Image.new("RGB", (n * W // q, H // q), (0, 0, 0))
    d = ImageDraw.Draw(lay)
    for k in range(n + 1):
        x = k * W / q
        if k % 2:
            r, y, c = 560 / q, 1450 / q, t["shape"]
        else:
            r, y, c = 470 / q, 2520 / q, t["shape2"]
            d.ellipse([x - 24, -19, x + 24, 29], fill=tuple(v // 2 for v in t["shape"]))
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(v - b for v, b in zip(c, t["bottom"])))
    lay = lay.filter(ImageFilter.GaussianBlur(220 / q)).resize((n * W, H), Image.BICUBIC)
    return ImageChops.add(img.convert("RGB"), lay).convert("RGBA")


def place(canvas, x0, shot, head, angle):
    """As frames 1-3 place theirs (montage_photo.panorama)."""
    baseline = mp.caption(canvas, x0, head, 220, "center", y=mp.CAPTION_TOP, draw=False)
    body_top = baseline + mp.CAPTION_GAP
    # Smaller than on frames 1-3 (Chordify: about 70 % of the frame), so the
    # circles behind show between and around the phones.
    scale = REST_TILT_SCALE if angle else min(REST_WHOLE_SCALE, (H - mp.BOTTOM_GAP - body_top) / (H + 2 * ms.BEZEL / 0.77))
    sw, sh = int(W * scale), int(H * scale)
    bezel_px = max(4, int(ms.BEZEL * scale / 0.77))
    m = bezel_px + int(18 * scale / 0.77) + 4
    a = math.radians(abs(angle))
    rot_h = (sw + 2 * m) * math.sin(a) + (sh + 2 * m) * math.cos(a)
    cy = body_top - (m - bezel_px) * math.cos(a) + rot_h / 2
    ms.phone(canvas, shot, x0 + W / 2, cy, sw, angle=angle)
    phone_top_mid = body_top + (sw / 2 + bezel_px) * math.sin(a)
    block = mp.INK_BOTTOM - mp.CAPTION_TOP           # ink top to the lowest tail
    mp.caption(canvas, x0, head, 220, "center", y=(phone_top_mid - block) / 2,
               ink=THEME["ink"], accent=THEME["accent"], shade=THEME["shade"])


def frames(lang):
    items = FRAMES[lang]
    n = len(items)
    ms.CW = n * W
    ms.BEZEL = mp.BEZEL
    canvas = ground(n)
    # The part of frame 3's phone that reaches over the seam (montage_photo.py).
    spill = OUT / lang / "_spill_3to4.png"
    if spill.exists():
        canvas.alpha_composite(Image.open(spill).convert("RGBA"), (0, 0))
    for i, (name, head) in enumerate(items):
        shot = Image.open(SRC / lang / f"{name}.png").convert("RGB")
        if name == "editor":
            shot = edit_track(shot)
        # Frame 4 follows frame 3 (tilted): whole first, then tilted, and so on.
        angle = 0 if i % 2 == 0 else (6 if i % 4 == 1 else -6)
        place(canvas, i * W, shot, head, angle)
    c = canvas.convert("RGB")
    return [(name, c.crop((i * W, 0, (i + 1) * W, H))) for i, (name, _) in enumerate(items)]


def main(argv):
    global THEME
    theme = "dark"
    if "--gold" in argv:
        theme = "gold"
        argv = [a for a in argv if a != "--gold"]
    THEME = THEMES[theme]
    for lang in FRAMES:
        if argv and argv[0] != lang: continue
        out = OUT / lang if theme == "dark" else ROOT / "shots" / "store-gold-rest" / lang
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
