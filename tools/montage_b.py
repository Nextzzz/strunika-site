"""Concept B of docs/store/screenshots-research.md (sideman): the first store
frames as close-ups. A big caption on top (7-9 % of the frame per line), the
phone enlarged to the frame's sides and cut by its bottom edge (or faded at
its top), and one element of the screen enlarged and breaking out of the
phone with a shadow and a gold glow. A trial next to montage.py: it reads the
same shots and writes shots/store-b/<lang>/<nn>_<name>.png.

    python tools/montage_b.py [lang]
"""
import sys, pathlib
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from montage import (ground, font, _width, _rich_line, _parts, SRC, ROOT, W, H,
                     TEXT, TEXT2, GOLD, BEZEL, RIM, KEY_BODY, KEY_FACE, KEY_LIGHT)

OUT = ROOT / "shots" / "store-b"
SIDE = 70                                   # caption side margin

# Regions of the 1290x2796 shots, in shot pixels.
SONG_CHORD = (150, 1150, 590, 1830)         # current chord: name + diagram + fingering
SONG_TILE = (250, 1868, 395, 2008)          # the current chord's tile on the track
LIVE_CHORD = (950, 520, 1225, 965)          # the chord just heard (E)

FRAMES = {
    "en": [
        ("song", "Chords of\n**any song**", 250, "YouTube · files · Music · mic"),
        ("song2", "Play what\n**you hear**", 246, None),
        ("live", "Play a chord.\n**See its name.**", 200, None),
    ],
    "uk": [
        ("song", "Акорди\n**будь-якої пісні**", 238, "YouTube · файли · Музика · мікрофон"),
        ("song2", "Грай те,\n**що чуєш**", 246, None),
        ("live", "Зіграй акорд —\n**побачиш назву**", 200, None),
    ],
}


def caption(canvas, text, size, pill=None, top=110):
    """Centred, shrunk to fit; returns the y under it."""
    d = ImageDraw.Draw(canvas)
    lines = text.split("\n")
    f = font("Vollkorn-Bold.ttf", size)
    while max(_width(d, l, f) for l in lines) > W - 2 * SIDE:
        size -= 2
        f = font("Vollkorn-Bold.ttf", size)
    leading = int(size * 1.08)
    y = top
    for line in lines:
        _rich_line(d, W / 2, y, line, f)
        y += leading
    if pill:
        fp = font("Vollkorn-SemiBold.ttf", 64)
        tw = d.textlength(pill, font=fp)
        box = [W / 2 - tw / 2 - 40, y + 70, W / 2 + tw / 2 + 40, y + 70 + 104]
        d.rounded_rectangle(box, 52, fill=(34, 22, 14), outline=(120, 90, 46), width=3)
        d.text((W / 2, box[1] + 52), pill, font=fp, fill=TEXT2, anchor="mm")
        y = box[3]
    return y


def phone_layer(shot, px, py, sw):
    """The whole phone (bronze rim, bezel, side buttons, screen) on a
    transparent layer the size of the frame, its parts off the frame cut."""
    scale = sw / W
    sh = int(H * scale)
    bezel = int(46 * scale / 0.77)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    radius = int(165 * scale)
    body = [px - bezel, py - bezel, px + sw + bezel, py + sh + bezel]
    out, inn = int(22 * scale / 0.77), int(12 * scale / 0.77)
    for side, y0, y1 in ((-1, 102, 132), (-1, 162, 228), (-1, 242, 308), (1, 182, 292)):
        ya, yb = py + int(y0 * 3 * scale), py + int(y1 * 3 * scale)
        box = [body[0] - out, ya, body[0] + inn, yb] if side < 0 else [body[2] - inn, ya, body[2] + out, yb]
        d.rounded_rectangle(box, 10, fill=KEY_BODY)
        face = [box[0] + 3, box[1] + 4, box[2] - 3, box[3] - 4]
        d.rounded_rectangle(face, 7, fill=KEY_FACE)
    d.rounded_rectangle(body, radius + bezel, fill=RIM)
    inner = [body[0] + 7, body[1] + 7, body[2] - 7, body[3] - 7]
    d.rounded_rectangle(inner, radius + bezel - 7, fill=BEZEL, outline=(44, 34, 20), width=3)
    screen = shot.resize((sw, sh), Image.LANCZOS)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius, fill=255)
    layer.paste(screen, (px, py), mask)
    return layer, body


def shadow_of(box, radius, spread=60, alpha=170, dy=40):
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([box[0] + 10, box[1] + dy, box[2] - 10, box[3] + dy], radius, fill=(16, 8, 0, alpha))
    return s.filter(ImageFilter.GaussianBlur(spread))


def callout(canvas, shot, region, k, x, y, radius=48):
    """The region of the shot, k times as big, as a card at (x, y) with a
    shadow, a gold glow and a bronze rim — the element breaking out."""
    crop = shot.crop(region)
    cw, ch = int(crop.width * k), int(crop.height * k)
    crop = crop.resize((cw, ch), Image.LANCZOS)
    box = [x, y, x + cw, y + ch]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([box[0] - 10, box[1] - 10, box[2] + 10, box[3] + 10], radius + 10, fill=(255, 196, 90, 110))
    canvas.alpha_composite(shadow_of(box, radius, 50, 200, 50))
    canvas.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
    mask = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, cw - 1, ch - 1], radius, fill=255)
    canvas.paste(crop, (x, y), mask)
    ImageDraw.Draw(canvas).rounded_rectangle(box, radius, outline=(190, 150, 80), width=5)


def frame(lang, name, text, size, pill):
    canvas = ground(flip=False).convert("RGBA")
    src = "song" if name == "song2" else name
    shot = Image.open(SRC / lang / f"{src}.png").convert("RGB")
    under = caption(canvas, text, size, pill)
    sw = 1180                                            # screen 91 % of the frame, rim to the edges
    scale = sw / W
    if name == "song":
        py = under + 110
        layer, body = phone_layer(shot, (W - sw) // 2, py, sw)
        canvas.alpha_composite(shadow_of(body, 200))
        canvas.alpha_composite(layer)
        # the chord being played, twice as big, out over the left edge
        r = SONG_CHORD
        cy = py + int(r[1] * scale) - 160
        callout(canvas, shot, r, 1.55, 24, cy)
    elif name == "song2":
        # closer still: the page wider than the frame, from the chord panel
        # down, its top dissolving into the ground under the caption and its
        # bottom cut by the frame; the current chord's tile breaks out
        sw2 = 1600
        k2 = sw2 / W
        px = (W - sw2) // 2
        py = under + 60 - int(1150 * k2)
        layer, body = phone_layer(shot, px, py, sw2)
        fade = Image.new("L", (W, H), 255)
        fd = ImageDraw.Draw(fade)
        f0, f1 = under + 20, under + 300
        for yy in range(0, f1):
            fd.line([(0, yy), (W, yy)], fill=0 if yy < f0 else int(255 * (yy - f0) / (f1 - f0)))
        layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", (W, H), 0), fade))
        canvas.alpha_composite(layer)
        r = SONG_TILE
        k = 2.6
        cx = px + (r[0] + r[2]) / 2 * k2
        cy = py + (r[1] + r[3]) / 2 * k2
        cw, ch = (r[2] - r[0]) * k, (r[3] - r[1]) * k
        callout(canvas, shot, r, k, int(cx - cw / 2), int(cy - ch / 2), radius=60)
    else:
        py = under + 120
        layer, body = phone_layer(shot, (W - sw) // 2, py, sw)
        canvas.alpha_composite(shadow_of(body, 200))
        canvas.alpha_composite(layer)
        r = LIVE_CHORD
        k = 2.2
        cw = int((r[2] - r[0]) * k)
        callout(canvas, shot, r, k, W - cw - 24, py + int(r[1] * scale) + 120)
    return canvas.convert("RGB")


def main(argv):
    for lang, items in FRAMES.items():
        if argv and argv[0] != lang: continue
        for i, (name, text, size, pill) in enumerate(items, 1):
            out = OUT / lang / f"{i:02d}_{name}.png"
            out.parent.mkdir(parents=True, exist_ok=True)
            frame(lang, name, text, size, pill).save(out, optimize=True)
            print(out.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
