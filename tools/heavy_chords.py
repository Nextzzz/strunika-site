"""The squares capture of 1.0.4 with the chord names as heavy as the app draws
them since 1.0.5: a name drawn twice, a hair apart (BeatGrid.Paint). The same is
done to the picture: every name is laid over itself one pixel to the side.
  python tools/heavy_chords.py   -> shots/raw/<lang>/squares.png (the old one kept in raw/_old/<lang>-light)
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
RAW = Path(__file__).resolve().parent.parent / "shots" / "raw"
TOP, BOTTOM = 165, 890                        # the grid, between the YouTube strip and the seek bar

def names(mask):
    """The marks small enough to be letters: a square's outline and a filled square are not."""
    lab, n = ndimage.label(mask)
    keep = np.zeros_like(mask)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        h, w = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        # a letter; not the bits an outline breaks into at its corners
        if 14 <= h <= 50 and 6 <= w <= 60: keep[sl] |= lab[sl] == i
    return ndimage.binary_dilation(keep, iterations=2)

for lang in ("uk", "en"):
    keep = RAW / "_old" / f"{lang}-light" / "squares.png"
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        (RAW / lang / "squares.png").replace(keep)
    a = np.asarray(Image.open(keep).convert("RGB")).astype(np.int16)
    lum = a @ np.array([0.299, 0.587, 0.114])
    zone = np.zeros(lum.shape, bool); zone[TOP:BOTTOM] = True
    gold = (a[..., 0] > 170) & (a[..., 2] < 130) & (a[..., 0] - a[..., 2] > 80)
    filled = ndimage.binary_opening(ndimage.binary_fill_holes(gold), iterations=12)   # the played square
    light = names((lum > 120) & zone & ~filled)
    dark = names((lum < 110) & zone & filled)
    side = np.roll(a, 1, axis=1)
    out = a.copy()
    out[light] = np.maximum(a, side)[light]
    out[dark] = np.minimum(a, side)[dark]
    Image.fromarray(out.astype(np.uint8)).save(RAW / lang / "squares.png")
    print(lang, int(light.sum()), int(dark.sum()))
