"""The first three store frames as one scene (user, 2026-12-01): a canvas of
three frames side by side, cut into three. A golden sound wave starts from
the song's sources on the left, runs behind the three phones, turns into
chord tiles on its way and opens into chord diagrams on the right; things
cross the seams, so in the store's row the three read as one picture.
Everything is drawn here, no photographs.

    python tools/montage_scene.py [lang]

Reads shots/appstore/<lang>/{library,song,live}.png, writes
shots/store-scene/<lang>/0{1,2,3}_*.png and a preview of the whole canvas.
"""
import sys, math, random, pathlib
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from montage import font, _width, _parts, SRC, ROOT, W, H, TEXT, GOLD, BEZEL, RIM, KEY_BODY, KEY_FACE

OUT = ROOT / "shots" / "store-scene"
CW = 3 * W                                   # the canvas: three frames
BEZEL = 42                                   # the black frame round the screen, px at the 0.77 scale
WAVE_Y = 2060                                # the wave's axis in frame 1
ENTRY_X = 1560                               # where the wave goes into the second phone
CREAM = (250, 234, 198)
PILLS = [(36, 1240), (24, 1590), (40, 1940), (60, 2290)]
STRAND_STARTS = [(330, 1240), (300, 1590), (320, 1940), (330, 2290)]

FRAMES = {
    "en": [("library", "Chords for\n**any song**"), ("song", "Play what\n**you hear**"), ("live", "Play it —\n**see the chord**")],
    "uk": [("library", "Акорди\n**будь-якої пісні**"), ("song", "Грай те,\n**що чуєш**"), ("live", "Зіграй —\n**побачиш акорд**")],
}
SOURCES = {"en": ["YouTube", "Files", "Music", "Mic"], "uk": ["YouTube", "Файли", "Музика", "Мікрофон"]}

# Diagrams: frets per string low E → high e (-1 muted, 0 open), barre fret or None.
CHORDS = {
    "Am": ([-1, 0, 2, 2, 1, 0], None), "F": ([1, 3, 3, 2, 1, 1], 1), "C": ([-1, 3, 2, 0, 1, 0], None),
    "G": ([3, 2, 0, 0, 0, 3], None), "Em": ([0, 2, 2, 0, 0, 0], None), "D": ([-1, -1, 0, 2, 3, 2], None),
}


def ground():
    """Dark at the top for the captions, a copper ember along the wave, warm
    gold at the bottom; the spots run across the seams."""
    sw, sh = 3 * 135, 240
    img = Image.new("RGB", (sw, sh), (34, 21, 15))
    d = ImageDraw.Draw(img)
    spots = [
        (0.10, 0.62, 0.22, 0.20, (110, 52, 30)), (0.42, 0.70, 0.25, 0.22, (128, 64, 34)),
        (0.80, 0.64, 0.24, 0.20, (118, 56, 32)), (0.28, 1.02, 0.30, 0.22, (150, 104, 44)),
        (0.68, 1.05, 0.32, 0.22, (160, 112, 46)), (0.98, 0.98, 0.20, 0.18, (130, 84, 38)),
        (0.50, 0.00, 0.80, 0.22, (26, 16, 12)),
    ]
    for (cx, cy, rx, ry, c) in spots:
        d.ellipse([(cx - rx) * sw, (cy - ry) * sh, (cx + rx) * sw, (cy + ry) * sh], fill=c)
    img = img.filter(ImageFilter.GaussianBlur(22)).resize((CW, H), Image.BICUBIC)
    rnd = random.Random(7)
    noise = Image.frombytes("L", (CW // 2, H // 2), bytes(118 + b % 20 for b in rnd.randbytes((CW // 2) * (H // 2)))).resize((CW, H))
    return Image.blend(img, Image.merge("RGB", (noise, noise, noise)), 0.03).convert("RGBA")


def glow_layer(draw_fn, blur, alpha_scale=1.0):
    layer = Image.new("RGBA", (CW, H), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    g = layer.filter(ImageFilter.GaussianBlur(blur))
    if alpha_scale != 1.0:
        g.putalpha(g.getchannel("A").point(lambda a: int(a * alpha_scale)))
    return g, layer


def wave_y(x):
    """The wave's axis: low in frame 1, rising gently into the second phone."""
    return WAVE_Y + 120 * math.cos(min(1.0, x / ENTRY_X) * math.pi) - 120


def wave(canvas):
    """Four thin strands (the sound) from the sources merge into the app's
    own waveform, which runs into the second phone."""
    merge_x = 640

    def strands(d):
        for i, (x0, y0) in enumerate(STRAND_STARTS):
            pts = []
            for x in range(x0, merge_x + 1, 6):
                t = (x - x0) / (merge_x - x0)
                ease = t * t * (3 - 2 * t)
                y = y0 + (wave_y(merge_x) - y0) * ease + math.sin(x / 38 + i) * 40 * (1 - ease)
                pts.append((x, y))
            d.line(pts, fill=(255, 204, 104, 230), width=7, joint="curve")

    def bars(d):
        x = merge_x
        while x < ENTRY_X:
            env = 0.45 + 0.55 * abs(math.sin(x / 210)) * (0.7 + 0.3 * math.sin(x / 47))
            t = min(1.0, (x - merge_x) / 300)
            hgt = int((30 + 300 * env) * t + 20)
            y = wave_y(x)
            d.rounded_rectangle([x, y - hgt / 2, x + 22, y + hgt / 2], 11, fill=(255, 196, 96, 235))
            x += 36

    g, l = glow_layer(lambda d: (strands(d), bars(d)), 30)
    canvas.alpha_composite(g)
    canvas.alpha_composite(l)


def morph(canvas, x0, y0):
    """Out of the second phone: bars shrinking into squares, the squares
    turning into chord tiles — the moment the sound becomes chords."""
    def draw(d):
        x = x0
        for i in range(7):
            k = i / 6
            hgt = 260 * (1 - k) + 70 * k
            wid = 22 + 48 * k
            y = y0 - 40 * i
            d.rounded_rectangle([x, y - hgt / 2, x + wid, y + hgt / 2], min(wid, hgt) / 2 * (1 - 0.5 * k), fill=(255, 196, 96, 235))
            x += wid + 22
    g, l = glow_layer(draw, 26)
    canvas.alpha_composite(g)
    canvas.alpha_composite(l)


def pill(canvas, text, x, y, size=58):
    d = ImageDraw.Draw(canvas)
    f = font("Vollkorn-Bold.ttf", size)
    tw = d.textlength(text, font=f)
    box = [x, y - 56, x + tw + 90, y + 56]
    g, _ = glow_layer(lambda gd: gd.rounded_rectangle(box, 56, fill=(255, 190, 90, 120)), 26)
    canvas.alpha_composite(g)
    d.rounded_rectangle(box, 56, fill=(40, 26, 16), outline=(214, 168, 88), width=4)
    d.ellipse([x + 30, y - 10, x + 50, y + 10], fill=GOLD)
    d.text((x + 66, y), text, font=f, fill=CREAM, anchor="lm")
    return box


def tile(canvas, name, cx, cy, s=190, current=False):
    d = ImageDraw.Draw(canvas)
    box = [cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2]
    sh = Image.new("RGBA", (CW, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([box[0], box[1] + 24, box[2], box[3] + 24], 44, fill=(10, 4, 0, 170))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    if current:
        g, _ = glow_layer(lambda gd: gd.rounded_rectangle(box, 44, fill=(255, 196, 90, 200)), 40)
        canvas.alpha_composite(g)
    d.rounded_rectangle(box, 44, fill=GOLD if current else (46, 32, 20), outline=None if current else (120, 92, 50), width=3)
    f = font("Vollkorn-Bold.ttf", int(s * 0.42))
    d.text((cx, cy), name, font=f, fill=(30, 18, 8) if current else CREAM, anchor="mm")


def diagram(canvas, name, x, y, s=1.0, lit=False):
    """A chord card: name, six strings by four frets, dots, open/muted marks."""
    frets, barre = CHORDS[name]
    gw, gh = int(300 * s), int(380 * s)
    pad = int(48 * s)
    card = [x, y, x + gw + 2 * pad, y + gh + int(300 * s)]
    sh = Image.new("RGBA", (CW, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([card[0], card[1] + 40, card[2], card[3] + 40], 56, fill=(10, 4, 0, 190))
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40)))
    if lit:
        g, _ = glow_layer(lambda gd: gd.rounded_rectangle(card, 56, fill=(255, 196, 90, 150)), 50)
        canvas.alpha_composite(g)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle(card, 56, fill=(30, 20, 13), outline=(214, 168, 88) if lit else (110, 84, 46), width=5)
    ink = GOLD if lit else (220, 196, 150)
    d.text(((card[0] + card[2]) / 2, y + int(110 * s)), name, font=font("Vollkorn-SemiBold.ttf", int(150 * s)), fill=ink, anchor="mm")
    gx, gy = x + pad, y + int(240 * s)
    lw = max(3, int(6 * s))
    for i in range(6):
        xx = gx + gw * i / 5
        d.line([(xx, gy), (xx, gy + gh)], fill=ink, width=lw)
    for j in range(5):
        yy = gy + gh * j / 4
        d.line([(gx, yy), (gx + gw, yy)], fill=ink, width=lw * (3 if j == 0 and barre is None else 1))
    r = int(26 * s)
    if barre:
        yy = gy + gh * (barre - 0.5) / 4
        d.rounded_rectangle([gx - r, yy - r * 0.8, gx + gw + r, yy + r * 0.8], r, fill=ink)
    for i, fr in enumerate(frets):
        xx = gx + gw * i / 5
        if fr == -1:
            d.text((xx, gy - int(40 * s)), "×", font=font("Vollkorn-SemiBold.ttf", int(54 * s)), fill=ink, anchor="mm")
        elif fr == 0:
            d.ellipse([xx - r * 0.7, gy - int(40 * s) - r * 0.7, xx + r * 0.7, gy - int(40 * s) + r * 0.7], outline=ink, width=lw)
        elif fr != barre:
            yy = gy + gh * (fr - 0.5) / 4
            d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=ink)
    return card


def phone(canvas, shot, cx, cy, sw, angle=0.0):
    """The whole phone as in montage.py, centred on (cx, cy), turned by angle
    degrees (counter-clockwise), with its shadow."""
    scale = sw / W
    sh = int(H * scale)
    bezel = max(4, int(BEZEL * scale / 0.77))
    out, inn = int(18 * scale / 0.77), int(11 * scale / 0.77)
    m = bezel + out + 4
    img = Image.new("RGBA", (sw + 2 * m, sh + 2 * m), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    px, py = m, m
    radius = int(165 * scale)
    body = [px - bezel, py - bezel, px + sw + bezel, py + sh + bezel]
    for side, y0, y1 in ((-1, 102, 132), (-1, 162, 228), (-1, 242, 308), (1, 182, 292)):
        ya, yb = py + int(y0 * 3 * scale), py + int(y1 * 3 * scale)
        box = [body[0] - out, ya, body[0] + inn, yb] if side < 0 else [body[2] - inn, ya, body[2] + out, yb]
        d.rounded_rectangle(box, 10, fill=KEY_BODY)
        d.rounded_rectangle([box[0] + 3, box[1] + 4, box[2] - 3, box[3] - 4], 7, fill=KEY_FACE)
    d.rounded_rectangle(body, radius + bezel, fill=RIM)
    d.rounded_rectangle([body[0] + 6, body[1] + 6, body[2] - 6, body[3] - 6], radius + bezel - 6, fill=BEZEL, outline=(44, 34, 20), width=3)
    screen = shot.resize((sw, sh), Image.LANCZOS)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius, fill=255)
    img.paste(screen, (px, py), mask)
    img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - img.width / 2), int(cy - img.height / 2)
    shadow = Image.new("RGBA", (CW, H), (0, 0, 0, 0))
    a = img.getchannel("A").point(lambda v: 200 if v > 0 else 0)
    shadow.paste((12, 6, 0, 255), (x + 10, y + 60), a)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(56)))
    # and a small close one along the body's edge (user, 2026-12-02)
    edge = Image.new("RGBA", (CW, H), (0, 0, 0, 0))
    edge.paste((6, 3, 0, 255), (x + 4, y + 14), img.getchannel("A").point(lambda v: 230 if v > 0 else 0))
    canvas.alpha_composite(edge.filter(ImageFilter.GaussianBlur(14)))
    canvas.alpha_composite(img, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))


def caption(canvas, x0, text, size=176):
    d = ImageDraw.Draw(canvas)
    lines = text.split("\n")
    f = font("Vollkorn-Bold.ttf", size)
    while max(_width(d, l, f) for l in lines) > W - 140:
        size -= 2
        f = font("Vollkorn-Bold.ttf", size)
    y = 150
    for line in lines:
        parts = _parts(line)
        widths = [d.textlength(t, font=f) for t, _ in parts]
        x = x0 + W / 2 - sum(widths) / 2
        for (t, gold), w in zip(parts, widths):
            d.text((x, y), t, font=f, fill=GOLD if gold else TEXT, anchor="la")
            x += w
        y += int(size * 1.12)


def scene(lang):
    canvas = ground()
    shots = {n: Image.open(SRC / lang / f"{n}.png").convert("RGB") for n, _ in FRAMES[lang]}
    sw = 800
    # frame 1: the library, leaning back, the sound passing behind it
    wave(canvas)
    phone(canvas, shots["library"], 900, 1600, 720, angle=7)
    for label, (x, y) in zip(SOURCES[lang], PILLS):
        pill(canvas, label, x, y)
    # frame 2: the song page takes the sound in on its left...
    phone(canvas, shots["song"], W + 700, 1640, sw, angle=-6)
    # ...and lets chords out on its right, across the seam into frame 3
    phone(canvas, shots["live"], 2 * W + 820, 2050, 640, angle=8)
    morph(canvas, 2 * W - 110, 1930)
    tile(canvas, "Am", 2 * W + 450, 1610, 150)
    tile(canvas, "C", 2 * W + 620, 1360, 190, current=True)
    # frame 3: the tiles grow into diagrams over the Live tab
    diagram(canvas, "C", 2 * W + 690, 600, 0.82, lit=True)
    diagram(canvas, "G", 2 * W + 70, 760, 0.6)
    for i, (name, head) in enumerate(FRAMES[lang]):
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
