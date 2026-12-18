"""The site's screenshots in the store frames' iPhone (owner, 2026-12-18): the phone of
montage_scene.phone with 1.0.5's thin bezel (montage_photo.BEZEL), drawn straight on a
transparent ground without its shadow (the page casts one with CSS drop-shadow), the screen
640 px wide as before.

    python tools/site_frames.py

shots/appstore/<lang>/<name>.png -> assets/screens/<lang>/<name>.png + .webp (alpha). The
setlists frame is 1.0.5's capture (owner: kept as it was for now). Bump ?v= in the pages after.
"""
import pathlib
from PIL import Image, ImageDraw
import montage_scene as ms
import montage_photo as mp
import montage

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = ["song", "library", "lyrics", "squares", "live", "editor", "tuner", "dictionary", "setlists"]
SW = 640


def framed(shot, sw=SW):
    W, H = ms.W, ms.H
    scale = sw / W
    sh = int(H * scale)
    bezel = max(4, int(mp.BEZEL * scale / 0.77))
    out, inn = int(18 * scale / 0.77), int(11 * scale / 0.77)
    m = bezel + out + 2
    s = 3                                              # supersampled body, so the rims are smooth
    img = Image.new("RGBA", ((sw + 2 * m) * s, (sh + 2 * m) * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    px, py = m * s, m * s
    radius = int(165 * scale) * s
    body = [px - bezel * s, py - bezel * s, px + (sw + bezel) * s, py + (sh + bezel) * s]
    for side, y0, y1 in ((-1, 102, 132), (-1, 162, 228), (-1, 242, 308), (1, 182, 292)):
        ya, yb = py + int(y0 * 3 * scale) * s, py + int(y1 * 3 * scale) * s
        box = [body[0] - out * s, ya, body[0] + inn * s, yb] if side < 0 else [body[2] - inn * s, ya, body[2] + out * s, yb]
        d.rounded_rectangle(box, 5 * s, fill=ms.KEY_BODY)
        d.rounded_rectangle([box[0] + 2 * s, box[1] + 2 * s, box[2] - 2 * s, box[3] - 2 * s], 4 * s, fill=ms.KEY_FACE)
    d.rounded_rectangle(body, radius + bezel * s, fill=ms.RIM)
    k = 3 * s
    d.rounded_rectangle([body[0] + k, body[1] + k, body[2] - k, body[3] - k], radius + bezel * s - k,
                        fill=montage.BEZEL, outline=(44, 34, 20), width=2 * s)
    img = img.resize((sw + 2 * m, sh + 2 * m), Image.LANCZOS)
    screen = shot.convert("RGB").resize((sw, sh), Image.LANCZOS)
    mask = Image.new("L", (sw * s, sh * s), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw * s - 1, sh * s - 1], int(165 * scale) * s, fill=255)
    img.paste(screen, (m, m), mask.resize((sw, sh), Image.LANCZOS))
    return img


if __name__ == "__main__":
    for lang in ("en", "uk"):
        for name in NAMES:
            f = framed(Image.open(ROOT / "shots/appstore" / lang / f"{name}.png"))
            out = ROOT / "assets/screens" / lang / f"{name}.png"
            f.save(out, optimize=True)
            f.save(out.with_suffix(".webp"), "WEBP", quality=82, method=6)
            print(out.relative_to(ROOT).as_posix(), f.size)
