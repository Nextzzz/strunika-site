"""Store frames only: the ball caught in flight from the beat being played to
the next one, with the path it has flown fading behind it. The app itself
draws the ball without a trail; the resting ball of the capture is painted out.
  python trail.py   -> raw/<lang>/{lyrics,squares}_ball.png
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

R = "D:/Temp/strunika/ui/raw/"
for lang in ("uk", "en"):
    a = Image.open(R + lang + "/lyrics.png")
    # words view (Drive By at 1:55, the player open): from above the first square of the row to above the second
    fly(a, (83, 641), (207, 641), 17, 0.62, 7.5, fill=((120, 628, 150, 652), a.getpixel((60, 641)))).save(R + lang + "/lyrics_ball.png")
    b = Image.open(R + lang + "/squares.png")
    # grid: the ball hops inside the squares, from the foot of the played one to the foot of the next
    bg = b.getpixel((300, 397))
    fly(b, (339, 397), (455, 397), 46, 0.6, 7.5, fill=((320, 380, 358, 408), bg), outline=(60, 44, 18)).save(R + lang + "/squares_ball.png")
im = [Image.open(R + f"en/{n}_ball.png").crop(box).resize((538 * 2, (box[3] - box[1]) * 2), Image.LANCZOS)
      for n, box in (("lyrics", (0, 500, 538, 800)), ("squares", (0, 280, 538, 440)))]
s = Image.new("RGB", (1076, im[0].height + im[1].height + 10), (60, 60, 60)); s.paste(im[0], (0, 0)); s.paste(im[1], (0, im[0].height + 10))
s.save("D:/Temp/strunika/ui/trail_check.jpg", quality=90)
