"""Store frames only: the ball caught in flight from the beat being played to
the next one, with the path it has flown fading behind it. The app itself
draws the ball without a trail; the resting ball of the capture is painted out.
  python tools/ball_trail.py   -> D:/Temp/strunika/ui/raw/<lang>/lyrics_ball.png
"""
import math
from PIL import Image, ImageDraw, ImageFilter
S = 4                                    # supersampling of the overlay
CREAM = (255, 240, 205)
GOLD = (255, 208, 110)

def arc(p0, p1, lift, t):
    x = p0[0] + (p1[0] - p0[0]) * t
    y = p0[1] + (p1[1] - p0[1]) * t - lift * 4 * t * (1 - t)
    return x, y

def fly(img, p0, p1, lift, at, r, patch=None, fill=None, outline=None):
    img = img.convert("RGBA")
    if patch:                            # the resting ball: covered with a clean strip of the same row
        (sx, sy, sw, sh), (dx, dy) = patch
        img.paste(img.crop((sx, sy, sx + sw, sy + sh)), (dx, dy))
    if fill:                             # ... or with the flat colour around it
        (x0, y0, x1, y1), colour = fill
        ImageDraw.Draw(img).rectangle((x0, y0, x1, y1), fill=colour)
    w, h = img.size
    over = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    n = 220
    for i in range(n):                   # the path: thin and faint where it began, full by the ball
        t = at * i / n
        k = (i / n) ** 1.15
        x, y = arc(p0, p1, lift, t)
        rr = (1.1 + (r * 0.7 - 1.1) * k) * S
        under = img.getpixel((min(w - 1, int(x)), min(h - 1, int(y))))
        if under[0] > 170:               # over the played, gold square a light path is lost: a dark one there
            c = (70, 48, 14)
        else:
            c = tuple(int(GOLD[j] + (CREAM[j] - GOLD[j]) * k) for j in range(3))
        d.ellipse((x * S - rr, y * S - rr, x * S + rr, y * S + rr), fill=c + (int(40 + 200 * k),))
    over = over.filter(ImageFilter.GaussianBlur(0.5 * S))
    x, y = arc(p0, p1, lift, at)
    glow = Image.new("RGBA", over.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    gr = r * 2.3 * S
    g.ellipse((x * S - gr, y * S - gr, x * S + gr, y * S + gr), fill=GOLD + (70,))
    glow = glow.filter(ImageFilter.GaussianBlur(r * 0.9 * S))
    over = Image.alpha_composite(glow, over)
    d = ImageDraw.Draw(over)
    rr = r * S
    d.ellipse((x * S - rr, y * S - rr, x * S + rr, y * S + rr), fill=CREAM + (255,),
              outline=(outline + (255,)) if outline else None, width=int(1.2 * S) if outline else 0)
    return Image.alpha_composite(img, over.resize((w, h), Image.LANCZOS)).convert("RGB")

if __name__ == "__main__":
    R = "D:/Temp/strunika/ui/raw/"
    for lang in ("uk", "en"):
        a = Image.open(R + lang + "/lyrics.png")
        # words view (Drive By at 1:56, 1.0.5 layout of 2026-12-09): from above the third square of the row to above the fourth.
        # The squares frame has no ball (owner, 2026-12-09).
        fly(a, (331, 543), (455, 543), 12, 0.78, 7.5, fill=((422, 531, 450, 553), a.getpixel((60, 543)))).save(R + lang + "/lyrics_ball.png")
    Image.open(R + "en/lyrics_ball.png").crop((0, 400, 538, 700)).resize((1076, 600), Image.LANCZOS).save("D:/Temp/strunika/ui/trail_check.jpg", quality=90)
