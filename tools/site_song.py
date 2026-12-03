"""The site's hero screenshot (assets/screens/<lang>/song.png, 640 x 1386) is
the store's song frame scaled down, so it gets the same paused look
(user, 2026-12-03): YouTube's red play button over the video and our play
glyph instead of pause — montage_photo.paused(). Run webp.py after."""
import pathlib
from PIL import Image
from montage_photo import paused

ROOT = pathlib.Path(__file__).resolve().parent.parent
for lang in ("en", "uk"):
    src = Image.open(ROOT / "shots/appstore" / lang / "song.png").convert("RGB")
    out = ROOT / "assets/screens" / lang / "song.png"
    size = Image.open(out).size
    paused(src).resize(size, Image.LANCZOS).save(out, optimize=True)
    print(out.relative_to(ROOT).as_posix(), size)
