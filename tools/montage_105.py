"""Store frames for 1.0.5 (user, 2026-12-08): the song as its words is the new
frame 3, "Lyrics recognition" (owner, 2026-12-12; it was "Lyrics & Beats"), on the photograph of frames 1-2; the Live frame
moves to 4 and leads the plain-ground frames, which keep their order.

    python tools/montage_105.py <photo> [lang]

Writes shots/store-105/<lang>/NN_name.png (1290x2796), the same at 1179x2556
in shots/store-105-1179/<lang>/, and _preview.png. The 1.0.4 set in
shots/store-photo* is left as it is. The ball in flight on the lyrics and
squares captures is drawn by tools/ball_trail.py.
"""
import sys, pathlib
from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import montage_scene as ms
import montage_photo as mp
import montage_rest as mr
from montage import SRC, ROOT, W, H

OUT = ROOT / "shots" / "store-105"
SMALL = ROOT / "shots" / "store-105-1179"

FIRST = {
    "en": mp.PANORAMA["en"][:2] + [("lyrics", "**Lyrics**\nrecognition")],
    "uk": mp.PANORAMA["uk"][:2] + [("lyrics", "Розпізнавання\n**тексту**")],
    # Russian captions over the English interface (owner, 2026-12-13): the app has no
    # Russian, the store page has. The captures are the English ones, copied (main).
    "ru": [("library", "**YouTube**\nили твоя\n**музыка**"), ("song", "**Аккорды** к\n**песням**"), ("lyrics", "Распознавание\n**текста**")],
}
LIVE = {lang: mp.PANORAMA[lang][2] for lang in ("en", "uk")}
LIVE["ru"] = ("live", "Аккорды\n**вживую**")
mr.FRAMES["ru"] = [
    ("sheet", "**Тон**, капо,\n**темп**"),
    ("editor", "**Редактор**\nаккордов"),
    ("squares", "**Такты**\nи **доли**"),
    ("pdf_lyrics", "**Экспорт**\n**друзьям**"),
    ("setlists", "Твои\n**сетлисты**"),
    ("tuner", "**Тюнер**\nпод рукой"),
    ("dictionary", "**168**\nаккордов"),
]
mp.RELABEL["ru"] = mp.RELABEL["en"]


def rest(lang):
    """montage_rest.frames with the Live frame in front: whole first (frame 3
    is tilted, as it was), then tilted and whole in turn."""
    # "Beats" is frame 3's word now: the squares frame is named for what it is (owner, 2026-12-09).
    grid = {"en": "**Chord**\ngrid", "uk": "Сітка\n**акордів**", "ru": "Сетка\n**аккордов**"}[lang]
    items = [LIVE[lang]] + [(n, grid if n == "squares" else h) for n, h in mr.FRAMES[lang]
                              if n != "setlists"]   # ten frames is the store's limit: the setlists one goes (owner, 2026-12-11)
    n = len(items)
    ms.CW = n * W
    ms.BEZEL = mp.BEZEL
    canvas = mr.ground(n)
    # The part of frame 3's phone that reaches over the seam lies on frame 4, as it did
    # in the 1.0.4 set (montage_rest.frames): without it the phone ended at the frame's edge.
    if mp.LAST_SPILL is not None:
        canvas.alpha_composite(mp.LAST_SPILL.convert("RGBA"), (0, 0))
    for i, (name, head) in enumerate(items):
        shot = Image.open(SRC / lang / f"{name}.png").convert("RGB")
        if name == "editor":
            shot = mr.edit_track(shot)
        angle = 0 if i % 2 == 0 else (6 if i % 4 == 1 else -6)
        mr.place(canvas, i * W, shot, head, angle)
    c = canvas.convert("RGB")
    return [(name, c.crop((i * W, 0, (i + 1) * W, H))) for i, (name, _) in enumerate(items)]


def main(argv):
    photo = argv[0]
    mr.THEME = mr.THEMES["dark"]
    for lang in ("en", "uk", "ru"):
        if len(argv) > 1 and argv[1] != lang: continue
        if lang == "ru":
            import shutil
            shutil.copytree(SRC / "en", SRC / "ru", dirs_exist_ok=True)
        mp.PANORAMA[lang] = FIRST[lang]
        mp.SIZE["lyrics"] = {"en": 210, "uk": 160, "ru": 155}[lang]   # "recognition" / "Розпізнавання" is wider than the frame at 220
        mp.TILT["lyrics"] = -6                   # frame 3 as it was in 1.0.4: tilted and cut (owner, 2026-12-09)
        mp.HAZE = 0.6                              # frames 1-3: the photograph darker behind the words
        first = list(zip(("library", "song", "lyrics"), mp.panorama(photo, lang)))
        mp.HAZE = 0
        fs = first + rest(lang)
        for out, size in ((OUT / lang, None), (SMALL / lang, (1179, 2556))):
            out.mkdir(parents=True, exist_ok=True)
            for old in out.glob("[0-9][0-9]_*.png"): old.unlink()
            for i, (name, f) in enumerate(fs, 1):
                (f if size is None else f.resize(size, Image.LANCZOS)).save(out / f"{i:02d}_{name}.png", optimize=True)
        prev = Image.new("RGB", (6 * (W + 40), 2 * (H + 40)), (255, 255, 255))
        for i, (_, f) in enumerate(fs):
            prev.paste(f, ((i % 6) * (W + 40), (i // 6) * (H + 40)))
        prev.resize((prev.width // 5, prev.height // 5), Image.LANCZOS).convert("RGB").save(OUT / lang / "_preview.jpg", quality=88)
        print((OUT / lang).relative_to(ROOT), len(fs), "frames")


if __name__ == "__main__":
    main(sys.argv[1:])
