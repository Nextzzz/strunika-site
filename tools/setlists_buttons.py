"""The setlists capture of 1.0.4 with the library's head as it is since 1.0.5
(YouTube, File, Music, Record, Import): the head is taken from the library
capture, the search field and everything under it moves down by as much, and
the tab bar stays where it is, over the list.
  python tools/setlists_buttons.py   -> shots/raw/<lang>/setlists.png (the old one kept in raw/_old/<lang>-1.0.4)
"""
from pathlib import Path
from PIL import Image, ImageDraw
RAW = Path(__file__).resolve().parent.parent / "shots" / "raw"
HEAD_NEW, HEAD_OLD = 330, 248                 # just above the search field, in each capture
BAR = (20, 972, 518, 1068)                    # the tab bar's pill

for lang in ("uk", "en"):
    keep = RAW / "_old" / f"{lang}-1.0.4" / "setlists.png"
    if not keep.exists():
        keep.parent.mkdir(parents=True, exist_ok=True)
        (RAW / lang / "setlists.png").replace(keep)
    old = Image.open(keep).convert("RGB")
    lib = Image.open(RAW / lang / "library.png").convert("RGB")
    w, h = old.size
    out = Image.new("RGB", (w, h), old.getpixel((4, h - 4)))
    out.paste(lib.crop((0, 0, w, HEAD_NEW)), (0, 0))
    out.paste(old.crop((0, HEAD_OLD, w, h - (HEAD_NEW - HEAD_OLD))), (0, HEAD_NEW))
    # ... but not the old capture's own tab bar, moved down with the rest
    ImageDraw.Draw(out).rectangle((0, 1030, w, h), fill=old.getpixel((4, h - 4)))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle(BAR, radius=(BAR[3] - BAR[1]) // 2, fill=255)
    out.paste(old, (0, 0), mask)
    out.save(RAW / lang / "setlists.png")
    print(lang, "ok")
