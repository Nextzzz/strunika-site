"""Store frames 1-3, variant "gold" (user, 2026-12-01, after the research in
sideman docs/store/screenshots-research.md): a flat brand-gold ground like
Ultimate Guitar's, a big dark caption of a few words, the phones dark and
cut by the frame's bottom edge, and a few big simple shapes (the waveform's
bars, chord tiles) running across the seams, as Chordify's circles do.

    python tools/montage_gold.py [lang]

Writes shots/store-gold/<lang>/0{1,2,3}_*.png and _preview.png.
"""
import sys, math, pathlib
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import montage_scene as ms
from montage import font, _width, _parts, SRC, ROOT, W, H

OUT = ROOT / "shots" / "store-gold"
CW = 3 * W
GOLD_BG = (217, 172, 76)          # #D9AC4C, the brand gold
GOLD_LIGHT = (232, 192, 104)
GOLD_DARK = (196, 150, 58)        # the shapes: a step darker than the ground
INK = (22, 17, 11)                # #16110B
ACCENT = (122, 63, 20)            # deep copper: reads on gold

FRAMES = {
    "en": [("song", "Chords for\n**any song**"), ("live", "Play it —\n**see the chord**"), ("library", "YouTube, files\n**or your music**")],
    "uk": [("song", "Акорди\n**будь-якої пісні**"), ("live", "Зіграй —\n**побачиш акорд**"), ("library", "YouTube, файли\n**чи твоя музика**")],
}


def ground():
    """Flat gold, lighter towards the top so the caption sits in light."""
    img = Image.new("RGB", (CW, H), GOLD_BG)
    top = Image.new("RGB", (CW, H), GOLD_LIGHT)
    mask = Image.linear_gradient("L").resize((CW, H)).point(lambda v: 255 - v)
    return Image.composite(top, img, mask).convert("RGBA")


def shapes(canvas):
    """The waveform's bars, big and a step darker than the ground, along the
    whole canvas; they show between the phones and across the seams."""
    d = ImageDraw.Draw(canvas)
    x, y0 = -20, 1980
    while x < CW:
        env = 0.35 + 0.65 * abs(math.sin(x / 300)) * (0.75 + 0.25 * math.sin(x / 71))
        h = 160 + 900 * env
        d.rounded_rectangle([x, y0 - h / 2, x + 70, y0 + h / 2], 35, fill=GOLD_DARK)
        x += 110


def caption(canvas, x0, text, size=230):
    d = ImageDraw.Draw(canvas)
    lines = text.split("\n")
    f = font("Vollkorn-Bold.ttf", size)
    while max(_width(d, l, f) for l in lines) > W - 120:
        size -= 4
        f = font("Vollkorn-Bold.ttf", size)
    y = 150
    for line in lines:
        parts = _parts(line)
        widths = [d.textlength(t, font=f) for t, _ in parts]
        x = x0 + W / 2 - sum(widths) / 2
        for (t, accent), w in zip(parts, widths):
            d.text((x, y), t, font=f, fill=ACCENT if accent else INK, anchor="la")
            x += w
        y += int(size * 1.06)
    return y


def scene(lang, tiles=True):
    ms.CW = CW
    canvas = ground()
    shapes(canvas)
    shots = {n: Image.open(SRC / lang / f"{n}.png").convert("RGB") for n, _ in FRAMES[lang]}
    sw = 940
    sh = sw * H // W
    top = 780
    ms.phone(canvas, shots["song"], W / 2 + 40, top + sh / 2 + 40, sw, angle=6)
    ms.phone(canvas, shots["live"], W + W / 2, top + sh / 2, sw)
    ms.phone(canvas, shots["library"], 2 * W + W / 2, top + sh / 2, sw)
    # chord tiles on the seams, as on the app's track
    if tiles:
        ms.tile(canvas, "Am", W, 1300, 250, current=False)
        ms.tile(canvas, "E", 2 * W, 1750, 250, current=False)
    for i, (_, head) in enumerate(FRAMES[lang]):
        caption(canvas, i * W, head)
    return canvas.convert("RGB")


def main(argv):
    for lang in FRAMES:
        if argv and argv[0] != lang: continue
        c = scene(lang)
        out = OUT / lang
        out.mkdir(parents=True, exist_ok=True)
        for i, (name, _) in enumerate(FRAMES[lang]):
            c.crop((i * W, 0, (i + 1) * W, H)).save(out / f"0{i + 1}_{name}.png", optimize=True)
        prev = Image.new("RGB", (CW + 80, H), (255, 255, 255))
        for i in range(3):
            prev.paste(c.crop((i * W, 0, (i + 1) * W, H)), (i * (W + 40), 0))
        prev.resize(((CW + 80) // 3, H // 3)).save(out / "_preview.png")
        print(out.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
