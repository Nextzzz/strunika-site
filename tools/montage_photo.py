"""Store frames 1-3, variant "photo" (user, 2026-12-01): one photograph of a
guitar played in warm side light runs across frames 1 and 2, graded into the
brand's gold; the song page stands on the seam between them, as GuitarTuna
does; frame 3 is the gold Live frame of montage_gold.py.

    python tools/montage_photo.py <photo> [lang]

Photo used for the trial: Pexels 19840458 (Pexels licence: free for
commercial use, no attribution required), kept out of the repository.
Writes shots/store-photo/<lang>/0{1,2,3}_*.png and _preview.png.
"""
import sys, math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageOps, ImageEnhance, ImageFilter, ImageFont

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


def graded(photo, w, h, photo_h, x0, fade=900, power=1.6):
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
    for y in range(top + fade):
        v = 255 if y < top else int(255 * (1 - (y - top) / fade) ** power)
        d.line([(0, y), (w, y)], fill=v)
    canvas = Image.composite(Image.new("RGB", (w, h), (22, 17, 11)), canvas, shade)
    return canvas.convert("RGBA")


HAZE = 0                                     # 0..1: how dark the photograph gets behind a caption (store set of 1.0.5)


def caption(canvas, x0, text, size, align="left", y=160, draw=True, ink=None, accent=None, shade=(8, 4, 0, 220)):
    ink = ink or CREAM
    accent = accent or GOLD
    d = ImageDraw.Draw(canvas)
    lines = text.split("\n")
    f = font("Vollkorn-Bold.ttf", size)
    widest = max(_width(d, l, f) for l in lines)
    if widest > W - 100:                                 # one size in both languages: never shrunk
        raise ValueError(f"caption too wide ({widest:.0f} px): {text!r}")
    # y is where the ink of the first line starts, not the font's ascender
    # line, which stands well above the letters (user, 2026-12-02: the gap
    # above the caption looked bigger than asked for).
    y -= min(f.getbbox(t, anchor="la")[1] for t, _ in _parts(lines[0]) if t.strip())
    # A small soft shadow under the letters (user, 2026-12-02), drawn first.
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    placed = []
    bottom = 0
    global INK_BOTTOM
    for line in lines:
        bottom = y + f.getmetrics()[0]                 # the baseline: descenders do not move the phone
        # The lowest ink of the line, tails of у, р, g, y included: the
        # caption is centred on its ink, top to bottom (user, 2026-12-02: a
        # tail nearly touched the phone while the room above was large).
        INK_BOTTOM = y + max(f.getbbox(t, anchor="la")[3] for t, _ in _parts(line) if t.strip())
        parts = _parts(line)
        widths = [d.textlength(t, font=f) for t, _ in parts]
        x = x0 + 90 if align == "left" else x0 + W / 2 - sum(widths) / 2
        for (t, gold), w in zip(parts, widths):
            placed.append((x, y, t, gold))
            sd.text((x, y + 8), t, font=f, fill=shade, anchor="la")
            x += w
        y += int(size * 0.98)
    if not draw:
        return bottom                                    # measured only
    if HAZE:
        # The photograph a little darker behind the words, and only there: the
        # words' own shape, spread wide and soft (owner, 2026-12-09).
        wide = shadow.getchannel("A").filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(70))
        haze = Image.new("RGBA", canvas.size, (6, 3, 0, 0))
        haze.putalpha(wide.point(lambda v: int(min(255, v * 1.5) * HAZE)))
        canvas.alpha_composite(haze)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(canvas)
    for x, yy, t, gold in placed:
        d.text((x, yy), t, font=f, fill=accent if gold else ink, anchor="la")
    return bottom                                        # the last line's baseline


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


PANORAMA = {
    "en": [("library", "**YouTube**\nor your\n**music**"), ("song", "**Chords** for\nany **song**"), ("live", "**Play** & see\nthe **chords**")],
    # As many lines as the English (user, 2026-12-02): "Акорди будь-якої
    # пісні" does not go into two at this size, hence "Акорди до пісень".
    "uk": [("library", "**YouTube**\nчи твоя\n**музика**"), ("song", "**Акорди** до\n**пісень**"), ("live", "Акорди\n**наживо**")],
}

# Where each screen is cut by the frame's bottom edge, in shot pixels: at a
# natural break, never through an element (user, 2026-12-02) — the song page
# under its seek bar, the Live tab under its buttons, the library after its
# third song.
CUT = {"library": 2300, "live": 2475}         # the song page (frame 2) is shown whole
CAPTION_TOP, PHONE_TOP = 45, 880            # the letters' top edge, px from the frame's top (user, 2026-12-02: less room)
BOTTOM_GAP = 30                              # under a phone shown whole
CUT_SCALE = 0.80                             # screen 80 % of the frame's width
# A screen not in CUT is shown whole.
CAPTION_GAP = 85                             # last baseline to the phone's top, every frame
TILT = {"library": 6, "live": -6}            # frames 1 and 3: tilted and cut
TILT_SCALE = 0.90                            # their screens 90 % of the frame width: turned, they still fit across
SIZE = {}                                    # a frame whose caption is a long word and cannot be 220: name -> size (store set of 1.0.5)
BEZEL = 10                                   # the black frame round the screen almost gone (user, 2026-12-02)
SPILL = 600                                  # canvas past frame 3, for the phone that reaches into frame 4
SHIFT = {"live": 0}                         # the Live phone moved right, over the seam into frame 4
LAST_SPILL = None


def paused(shot):
    """The song page as it stands paused (user, 2026-12-02, after Chordify's
    frames): the YouTube embed shows its own red play button over the video,
    as it does on the phone when paused, and our big button shows play
    instead of pause. Coordinates measured on shots/appstore/*/song.png."""
    shot = shot.copy()
    d = ImageDraw.Draw(shot)
    # Our button: the pause bars painted over with the button's fill, then
    # the app's play glyph (Icons.cs "play": M8 5v14l11-7z, size 34 against
    # the pause's 32, both in a 24 box centred on the button).
    cx, cy, unit = 644.5, 2570, 4.07 * 34 / 32
    d.ellipse([cx - 80, cy - 80, cx + 80, cy + 80], fill=(217, 172, 76))
    big = Image.new("RGBA", (W * 4, 400 * 4), (0, 0, 0, 0))   # supersampled
    pts = [((cx + (x - 12) * unit) * 4, (200 + (y - 12) * unit) * 4) for x, y in ((8, 5), (8, 19), (19, 12))]
    ImageDraw.Draw(big).polygon(pts, fill=(22, 17, 11, 255))
    big = big.resize((W, 400), Image.LANCZOS)
    shot.paste(big, (0, int(cy - 200)), big)
    # YouTube's paused button: 68 x 48 CSS px at 3x, centred on the video.
    vx, vy, k = 647, 817, 3
    bw, bh = 68 * k, 48 * k
    s = 4
    btn = Image.new("RGBA", (bw * s, bh * s), (0, 0, 0, 0))
    bd = ImageDraw.Draw(btn)
    bd.rounded_rectangle([0, 0, bw * s - 1, bh * s - 1], radius=int(13 * k * s), fill=(255, 0, 0, 255))
    bd.polygon([(27 * k * s, 14 * k * s), (27 * k * s, 34 * k * s), (45 * k * s, 24 * k * s)], fill=(255, 255, 255, 255))
    btn = btn.resize((bw, bh), Image.LANCZOS)
    shot.paste(btn, (int(vx - bw / 2), int(vy - bh / 2)), btn)
    return shot


# The add-a-song cards' labels as 1.0.2 has them (user, 2026-12-05): the
# source alone, no "From". Drawn in the capture's own font (Segoe UI Bold,
# 15 pt at 3 px a point: "From a file" measures 222 px there and 225 here).
RELABEL = {"en": ("File", "Music"), "uk": ("Файл", "Музика")}


def relabel(shot, lang):
    import numpy as np
    shot = shot.copy()
    a = np.array(shot).astype(int)
    f = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 45 * 4)
    card, ink = (33, 26, 16), (246, 227, 176)
    y0, y1 = 600, 700                                   # the cards' middle band: icon and label
    for (x0, x1), text in zip(((60, 630), (660, 1230)), RELABEL[lang]):
        band = a[y0:y1, x0:x1]
        gold = (band.sum(2) > 250) & ((band[..., 0] - band[..., 2]) > 110)
        xs = np.where(gold.any(0))[0]
        icx = x0 + (xs.min() + xs.max()) / 2            # the icon's centre; its box is 22 pt = 66 px
        icon = shot.crop((int(icx - 33), y0, int(icx + 33), y1))
        ImageDraw.Draw(shot).rectangle([x0 + 24, y0, x1 - 24, y1], fill=card)
        # icon, 10 pt, the label; centred in the card as the stack is
        tw = f.getlength(text) / 4
        left = (x0 + x1) / 2 - (66 + 30 + tw) / 2
        shot.paste(icon, (int(round(left)), y0))
        # the label drawn at 4x, brought down to the capture's 1.25 px a point
        # and back up, so it is as soft as the words around it
        lay = Image.new("RGBA", (int(tw * 4) + 80, 100 * 4), card + (0,))
        ImageDraw.Draw(lay).text((40, (632 - 15 - y0) * 4), text, font=f, fill=ink + (255,))
        small = lay.resize((round(lay.width * 1.25 / 12), round(lay.height * 1.25 / 12)), Image.LANCZOS)
        back = small.resize((lay.width // 4, lay.height // 4), Image.LANCZOS)
        shot.paste(back, (int(round(left + 66 + 30 - 10 + 4.5)), y0), back)
    return shot


SURFACE1, RAISED, RAISED_STROKE = (33, 26, 16), (47, 38, 24), (85, 68, 43)   # Tokens.cs, dark


def framed(shot, cards=True):
    """The Songs tab as 1.0.3 draws it (user, 2026-12-04): a thin frame round
    the add-a-song cards in the filter chips' own colour (Separator, 1 pt) and
    a chosen star filled whole, not a thicker outline. Coordinates measured on
    shots/appstore/*/library.png (3 px to the point)."""
    shot = shot.copy()
    s = 4                                              # supersampled
    if not cards:
        return stars(shot, s)
    # The frame: 1 pt drawn inside the card's edge, softened like the chips'
    # own edge in the same capture.
    cards = ((59.5, 365.5, 1230.5, 534), (59.5, 564.5, 630.5, 733.5), (659.5, 564.5, 1230.5, 733.5),
             (59.5, 761.5, 630.5, 930), (659.5, 761.5, 1230.5, 930))
    # The fill (user, 2026-12-05): Surface1 #211A10 -> Raised #2F2618. Every
    # pixel is read as card colour blended with ink (icon, label), and only
    # the card's share moves, so the text and its antialiasing stay as drawn.
    mask = Image.new("L", (W, 1000), 0)
    md = ImageDraw.Draw(mask)
    for x0, y0, x1, y1 in cards:
        md.rounded_rectangle([x0, y0, x1, y1], radius=46, fill=255)
    a = np.asarray(shot, dtype=np.float32)
    top = a[:1000]
    card, raised = np.array(SURFACE1, np.float32), np.array(RAISED, np.float32)
    ink = np.clip(np.linalg.norm(top - card, axis=2) / 90.0, 0, 1)
    share = (1 - ink) * (np.asarray(mask, np.float32) / 255)
    top += share[..., None] * (raised - card)
    shot = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    lay = Image.new("RGBA", (W * s, 1000 * s), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    for x0, y0, x1, y1 in cards:
        ld.rounded_rectangle([x0 * s, y0 * s, x1 * s, y1 * s], radius=46 * s, outline=RAISED_STROKE + (255,), width=3 * s)
    lay = lay.resize((W, 1000), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    shot.paste(lay, (0, 0), lay)
    return stars(shot, s)


def stars(shot, s=4):
    # The chosen stars: Icons.cs "star" in its 24 box at 2.5 px a unit,
    # filled and stroked 1.8 in the star's gold over the old outline.
    star = [(3.3, 9.8), (9.4, 9.1), (12, 3.5), (14.6, 9.1), (20.7, 9.8), (16.2, 14), (17.4, 20), (12, 17), (6.6, 20), (7.8, 14)]
    d = ImageDraw.Draw(shot)
    for cy in (1438.5, 2124.5):
        cx, u = 1133, 2.5
        d.rectangle([cx - 30, cy - 29, cx + 30, cy + 29], fill=(33, 26, 16))
        big = Image.new("RGBA", (80 * s, 80 * s), (0, 0, 0, 0))
        pts = [((40 + (x - 12) * u) * s, (40 + (y - 11.75) * u) * s) for x, y in star]
        bd = ImageDraw.Draw(big)
        bd.polygon(pts, fill=(255, 202, 89, 255))
        bd.line(pts + pts[:1], fill=(255, 202, 89, 255), width=int(1.8 * u * s), joint="curve")
        big = big.resize((80, 80), Image.LANCZOS)
        shot.paste(big, (int(cx - 40), int(cy - 40)), big)
    return shot


def panorama(photo, lang):
    """The photo across all three frames; each frame has its own whole
    phone, straight, cut at a natural break of its screen, under a caption
    of one size set high (user, 2026-12-02: less room above the text, more
    for the screen). All three screens start at the same height."""
    # The canvas runs SPILL past frame 3: the last phone reaches into frame 4
    # (user, 2026-12-02), and that part is handed to montage_rest.py.
    ms.CW = 3 * W + SPILL
    ms.BEZEL = BEZEL                             # thin: the screen as big as the phone allows
    canvas = graded(photo, 3 * W + SPILL, H, H, 160, fade=1500, power=0.9)
    global LAST_SPILL
    for i, (name, head) in enumerate(PANORAMA[lang]):
        shot = Image.open(SRC / lang / f"{name}.png").convert("RGB")
        if name == "song":
            shot = paused(shot)
        if name == "library":
            # Since 1.0.4 the capture itself has the cards as the app draws them
            # (bigger icons filled in gold, labels, fill and frame: 2026-12-07);
            # only the chosen stars of the older list below are filled here.
            shot = framed(shot, cards=False)
        # Measured first: the phone stands under where the caption would be
        # at CAPTION_TOP; the caption is then drawn centred in the room above
        # the phone (see below).
        baseline = caption(canvas, i * W, head, SIZE.get(name, 220), "center", y=CAPTION_TOP, draw=False)
        # The phone's highest point stands the same distance under the
        # caption on every frame (user, 2026-12-02).
        body_top = baseline + CAPTION_GAP
        angle = TILT.get(name, 0)
        if angle:
            # Tilted and cut by the frame's bottom edge (user, 2026-12-02),
            # so the screen can be shown bigger.
            scale = TILT_SCALE
        else:
            # Straight and whole: from under the caption to a small margin
            # above the frame's bottom edge.
            scale = (H - BOTTOM_GAP - body_top) / (H + 2 * ms.BEZEL / 0.77)
        sw = int(W * scale)
        sh = int(H * scale)
        # The phone's image as ms.phone builds it, turned: its height then
        # is what stands under body_top.
        m = max(4, int(ms.BEZEL * scale / 0.77)) + int(18 * scale / 0.77) + 4
        iw, ih = sw + 2 * m, sh + 2 * m
        a = math.radians(abs(angle))
        rot_h = iw * math.sin(a) + ih * math.cos(a)
        cy = body_top - (m - max(4, int(ms.BEZEL * scale / 0.77))) * math.cos(a) + rot_h / 2
        shift = SHIFT.get(name, 0)
        if i == 2:
            # On a layer of its own: what crosses into frame 4 is kept.
            layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            ms.phone(layer, shot, i * W + W / 2 + shift, cy, sw, angle=angle)
            canvas.alpha_composite(layer)
            LAST_SPILL = layer.crop((3 * W, 0, 3 * W + SPILL, H))
        else:
            ms.phone(canvas, shot, i * W + W / 2 + shift, cy, sw, angle=angle)
        # The caption centred between the frame's top edge and the phone
        # (user, 2026-12-02), the phone taken at the middle of the frame: a
        # tilted phone's top edge is lower there than at its highest corner.
        bezel_px = max(4, int(ms.BEZEL * scale / 0.77))
        phone_top_mid = body_top + (sw / 2 + bezel_px) * math.sin(a)
        block = INK_BOTTOM - CAPTION_TOP                   # ink top to the lowest tail
        caption(canvas, i * W, head, SIZE.get(name, 220), "center", y=(phone_top_mid - block) / 2)
    c = canvas.convert("RGB")
    return [c.crop((i * W, 0, (i + 1) * W, H)) for i in range(3)]


def main(argv):
    photo = argv[0]
    for lang in ("en", "uk"):
        if len(argv) > 1 and argv[1] != lang: continue
        out = OUT / lang
        out.mkdir(parents=True, exist_ok=True)
        fs = panorama(photo, lang)
        LAST_SPILL.save(out / "_spill_3to4.png")         # montage_rest.py lays it on frame 4
        for i, (f, name) in enumerate(zip(fs, ("library", "song", "live")), 1):
            f.save(out / f"0{i}_{name}.png", optimize=True)
        prev = Image.new("RGB", (3 * W + 80, H), (255, 255, 255))
        for i, f in enumerate(fs):
            prev.paste(f, (i * (W + 40), 0))
        prev.resize(((3 * W + 80) // 3, H // 3)).save(out / "_preview.png")
        print(out.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
