"""Store frames 1-3, variant "photo" (user, 2026-12-01): one photograph of a
guitar played in warm side light runs across frames 1 and 2, graded into the
brand's gold; the song page stands on the seam between them, as GuitarTuna
does; frame 3 is the gold Live frame of montage_gold.py.

    python tools/montage_photo.py <photo> [lang]

Photo used for the trial: Pexels 19840458 (Pexels licence: free for
commercial use, no attribution required), kept out of the repository.
Writes shots/store-photo/<lang>/0{1,2,3}_*.png and _preview.png.
"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageOps, ImageEnhance

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import montage_scene as ms
import montage_gold as mg
from montage import font, _width, _parts, SRC, ROOT, W, H, GOLD

OUT = ROOT / "shots" / "store-photo"
CREAM = (250, 234, 198)

CAPTIONS = {
    "en": ["Chords\nfor any\n**song**", "Play what\n**you hear**"],
    "uk": ["Акорди\nбудь-якої\n**пісні**", "Грай те,\n**що чуєш**"],
}


def graded(photo, w, h, photo_h, x0):
    """The photo scaled to photo_h, standing on the bottom edge, the window
    from x0; graded to warm gold (the guitar is blue-grey in the original)
    and darkened at the top, where the captions stand."""
    im = Image.open(photo).convert("RGB")
    k = photo_h / im.height
    im = im.resize((int(im.width * k), photo_h), Image.LANCZOS)
    im = im.crop((x0, 0, x0 + w, photo_h))
    gray = ImageOps.grayscale(im)
    tone = ImageOps.colorize(gray, black=(14, 9, 5), mid=(150, 96, 44), white=(255, 222, 160))
    im = Image.blend(tone, im, 0.18)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    canvas = Image.new("RGB", (w, h), (22, 17, 11))
    canvas.paste(im, (0, h - photo_h))
    shade = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(shade)
    top = h - photo_h
    for y in range(top + 900):
        v = 255 if y < top else int(255 * (1 - (y - top) / 900) ** 1.6)
        d.line([(0, y), (w, y)], fill=v)
    canvas = Image.composite(Image.new("RGB", (w, h), (22, 17, 11)), canvas, shade)
    return canvas.convert("RGBA")


def caption(canvas, x0, text, size, align="left", y=160):
    d = ImageDraw.Draw(canvas)
    lines = text.split("\n")
    f = font("Vollkorn-Bold.ttf", size)
    widest = max(_width(d, l, f) for l in lines)
    if widest > W - 140:                                 # one size in both languages: never shrunk
        raise ValueError(f"caption too wide ({widest:.0f} px): {text!r}")
    for line in lines:
        parts = _parts(line)
        widths = [d.textlength(t, font=f) for t, _ in parts]
        x = x0 + 90 if align == "left" else x0 + W / 2 - sum(widths) / 2
        for (t, gold), w in zip(parts, widths):
            d.text((x, y), t, font=f, fill=GOLD if gold else CREAM, anchor="la")
            x += w
        y += int(size * 1.05)


def frames(photo, lang):
    ms.CW = 2 * W
    canvas = graded(photo, 2 * W, H, 2400, 640)
    song = Image.open(SRC / lang / "song.png").convert("RGB")
    sw = 900
    ms.phone(canvas, song, W, 960 + (sw * H // W) / 2, sw, angle=-5)
    caption(canvas, 0, CAPTIONS[lang][0], 230, "left")
    caption(canvas, W, CAPTIONS[lang][1], 220, "center")
    pair = canvas.convert("RGB")
    third = mg.scene(lang).crop((W, 0, 2 * W, H))     # Live
    return [pair.crop((0, 0, W, H)), pair.crop((W, 0, 2 * W, H)), third]


def main(argv):
    photo = argv[0]
    for lang in ("en", "uk"):
        if len(argv) > 1 and argv[1] != lang: continue
        out = OUT / lang
        out.mkdir(parents=True, exist_ok=True)
        fs = frames(photo, lang)
        for i, (f, name) in enumerate(zip(fs, ("photo", "song", "live")), 1):
            f.save(out / f"0{i}_{name}.png", optimize=True)
        prev = Image.new("RGB", (3 * W + 80, H), (255, 255, 255))
        for i, f in enumerate(fs):
            prev.paste(f, (i * (W + 40), 0))
        prev.resize(((3 * W + 80) // 3, H // 3)).save(out / "_preview.png")
        print(out.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
