"""The site's hero screenshot (assets/screens/<lang>/song.png, 640 x 1386) is
the store's song frame scaled down, so it gets the same paused look
(user, 2026-12-03): YouTube's red play button over the video and our play
glyph instead of pause — montage_photo.paused(). The Songs tab
(library.png) likewise gets 1.0.2's frames round the add-a-song cards and
its filled star — montage_photo.framed() (user, 2026-12-04). Run webp.py after."""
import pathlib
from PIL import Image
from montage_photo import paused, framed

ROOT = pathlib.Path(__file__).resolve().parent.parent
for lang in ("en", "uk"):
    for name, fix in (("song", paused), ("library", framed)):
        src = Image.open(ROOT / "shots/appstore" / lang / f"{name}.png").convert("RGB")
        out = ROOT / "assets/screens" / lang / f"{name}.png"
        size = Image.open(out).size
        fix(src).resize(size, Image.LANCZOS).save(out, optimize=True)
        print(out.relative_to(ROOT).as_posix(), size)
