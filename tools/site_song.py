"""The site's hero screenshot (assets/screens/<lang>/song.png, 640 x 1386) is
the store's song frame scaled down, so it gets the same paused look
(user, 2026-12-03): YouTube's red play button over the video and our play
glyph instead of pause — montage_photo.paused(). The Songs tab
(library.png) likewise gets 1.0.2's frames round the add-a-song cards and
its filled star and its labels without "From" — montage_photo.framed(), relabel() (user, 2026-12-04). The editor gets its lighter conveyor — montage_rest.edit_track() (2026-12-05). Run webp.py after."""
import pathlib
from PIL import Image
from montage_photo import paused, framed, relabel
from montage_rest import edit_track

ROOT = pathlib.Path(__file__).resolve().parent.parent
for lang in ("en", "uk"):
    for name, fix in (("song", paused), ("library", lambda im: framed(relabel(im, lang))), ("editor", edit_track)):
        src = Image.open(ROOT / "shots/appstore" / lang / f"{name}.png").convert("RGB")
        out = ROOT / "assets/screens" / lang / f"{name}.png"
        size = Image.open(out).size
        fix(src).resize(size, Image.LANCZOS).save(out, optimize=True)
        print(out.relative_to(ROOT).as_posix(), size)
