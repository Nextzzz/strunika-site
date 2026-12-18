"""Store frames for 1.0.6 from the app's own screenshot tour (owner, 2026-12-18): the iPhone build
walks the frames and captures its window (1125x2436, an iPhone 13 at 3 px/pt); this makes them
store frames as shots.py made the Windows ones.

    python tools/compose_phone.py <tour dir> [lang ...]

<tour dir>/<lang>/<name>.png -> shots/appstore/<lang>/<name>.png (1290x2796): scaled to the 6.9"
width (its 47-pt status area becomes the 54 pt the frames have), the real status bar and the home
indicator drawn over it. A YouTube video is drawn by the system outside the window's layers and
comes out black (or with its paused controls): in Hotel California's frames the player gets the
video's own frame (its maxres thumbnail, the album cover, which is all the "Official Audio" shows).
"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shots

W, H = shots.OUT_W, shots.OUT_H
VIDEO = pathlib.Path("D:/Temp/strunika/hc_maxres.jpg")
NAMES = ["library", "song", "lyrics", "live", "sheet", "editor", "squares", "tuner", "dictionary"]


def player_rect(img):
    """The YouTube player's box: the block of pure black the system's video layer leaves behind."""
    a = np.asarray(img.convert("RGB")).astype(int)
    black = a.max(axis=2) <= 2
    rows = np.where(black[:, 100:1000].mean(axis=1) > 0.95)[0]
    rows = rows[(rows > 300) & (rows < 1400)]
    if len(rows) < 100:
        return None
    y0, y1 = rows.min(), rows.max()
    cols = np.where(black[(y0 + y1) // 2])[0]
    return cols.min(), y0, cols.max() + 1, y1 + 1


def put_video(img, rect):
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    frame = Image.new("RGB", (w, h), (0, 0, 0))
    v = Image.open(VIDEO).convert("RGB")
    vw = round(h * v.width / v.height)
    frame.paste(v.resize((vw, h), Image.LANCZOS), ((w - vw) // 2, 0))
    big = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle([0, 0, w * 4 - 1, h * 4 - 1], radius=45 * 4, fill=255)
    img.paste(frame, (x0, y0), big.resize((w, h), Image.LANCZOS))


K = 1290 / 1125                        # capture px -> store px


def play_button(img):
    """Every transport shows Play, not Pause (owner, 2026-12-18): the pause bars painted out with
    the button's own gradient (each row filled in between its two sides), then the app's play glyph
    (Icons.cs "play": M8 5v14l11-7z in a 24 box, size 34 against the pause's 32). Measured on the
    1290-wide frames: the button is centred at (645, 2540), the bars take x 624-664, y 2510-2566."""
    a = np.asarray(img).astype(float)
    xl, xr, y0, y1 = 610, 678, 2496, 2580
    for y in range(y0, y1):
        l, r = a[y, xl - 2:xl].mean(axis=0), a[y, xr:xr + 2].mean(axis=0)
        t = np.linspace(0, 1, xr - xl)[:, None]
        a[y, xl:xr] = l * (1 - t) + r * t
    img = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    cx, cy, unit, s = 645, 2540, 4.0 * 34 / 32, 4
    big = Image.new("RGBA", (300 * s, 300 * s), (0, 0, 0, 0))
    pts = [((150 + (x - 12) * unit) * s, (150 + (y - 12) * unit) * s) for x, y in ((8, 5), (8, 19), (19, 12))]
    ImageDraw.Draw(big).polygon(pts, fill=(22, 17, 11, 255))
    big = big.resize((300, 300), Image.LANCZOS)
    img.paste(big, (cx - 150, cy - 150), big)
    return img


def youtube_button(img, rect):
    """YouTube's own paused button (68 x 48 CSS px, here a 375-pt phone at 3.44 px a point) on the
    video's centre: the store frames show the song paused, as 1.0.5's did (montage_photo.paused)."""
    vx, vy = (rect[0] + rect[2]) / 2 * K, (rect[1] + rect[3]) / 2 * K
    k, s = W / 375, 4
    bw, bh = round(68 * k), round(48 * k)
    btn = Image.new("RGBA", (bw * s, bh * s), (0, 0, 0, 0))
    bd = ImageDraw.Draw(btn)
    bd.rounded_rectangle([0, 0, bw * s - 1, bh * s - 1], radius=int(13 * k * s), fill=(255, 0, 0, 255))
    bd.polygon([(27 * k * s, 14 * k * s), (27 * k * s, 34 * k * s), (45 * k * s, 24 * k * s)], fill=(255, 255, 255, 255))
    btn = btn.resize((bw, bh), Image.LANCZOS)
    img.paste(btn, (int(vx - bw / 2), int(vy - bh / 2)), btn)
    return img


def ball_in_flight(img):
    """The words frame: the ball caught in flight from the played square (the second of the E row,
    centre x 498) to the next (791), with the path it flew fading behind it (tools/ball_trail.py).
    The app's own ball, at (764, 1555) r 13, is where the flight is caught; it is painted out with
    the strip of background beside it and drawn again by fly()."""
    import ball_trail
    at = (764 - 498) / (791 - 498)
    lift = 30
    y0 = 1555 + lift * 4 * at * (1 - at)
    return ball_trail.fly(img, (498, y0), (791, y0), lift, at, 13,
                          patch=((700, 1536, 40, 40), (744, 1536)))


def compose(src, lang, name, rect):
    img = Image.open(src / lang / f"{name}.png").convert("RGB")
    if name in ("song", "sheet") and rect is not None:
        put_video(img, rect)
    canvas = img.resize((W, H), Image.LANCZOS)
    if name in ("song", "squares"):
        canvas = play_button(canvas)
    if name in ("song", "sheet") and rect is not None:     # the sheet too (owner, 2026-12-18)
        canvas = youtube_button(canvas, rect)
    if name == "lyrics":
        canvas = ball_in_flight(canvas)
    top = shots._edge_colour(canvas, "top")
    ink = (255, 255, 255) if shots._lum(top) < 128 else (0, 0, 0)
    shots._status_bar_from_phone(canvas, ink)
    shots._home_indicator(ImageDraw.Draw(canvas), ink)
    out = shots.STORE / lang / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, optimize=True)
    return out


def main(argv):
    src = pathlib.Path(argv[0])
    langs = argv[1:] or ["uk", "en"]
    # The player's box from a capture where it came out black (the same layout in every language).
    rect = None
    for lang in ("uk", "en"):
        for name in ("song", "sheet"):
            p = src / lang / f"{name}.png"
            if p.exists() and rect is None:
                a = np.asarray(Image.open(p).convert("RGB")).astype(int)
                if (a[500:800, 200:900].max(axis=2) < 8).mean() > 0.6:
                    rect = player_rect(Image.open(p))
    print("player", rect)
    for lang in langs:
        for name in NAMES:
            if (src / lang / f"{name}.png").exists():
                print(compose(src, lang, name, rect))


if __name__ == "__main__":
    main(sys.argv[1:])
