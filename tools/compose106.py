"""Store frames for 1.0.6 (2026-12-18): one capture composed as shots.py composes them, and
the tab bar taken from an iPhone screenshot instead of the Windows head's own.

    python tools/compose106.py <lang> <name> [phonebar.png]

shots/raw/<lang>/<name>.png -> shots/appstore/<lang>/<name>.png (1290x2796). With a phone
screenshot (3 px/pt, iPhone with a 375-pt screen; the owner's IMG_3243 for Songs in English)
the Windows bar is painted out with the page's own background (each column carries on the
colour it has above the bar) and the phone's bar is set in its place: its four tabs are cut out
whole and stood at the spacing a 430-pt screen gives them, the plain glass between them
stretched to fill, 22 pt from the sides and 28 pt above the bottom edge (the app's own
PillTabBar numbers). The capture must have nothing under the bar but the page.
"""
import sys, pathlib
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import shots

S = shots.SCALE
W, H = shots.OUT_W, shots.OUT_H

# The bar on the phone screenshot (px): its box and its tabs' cells, the cells wide enough for the
# chosen tab's pane, the plain glass between them.
BAR = (48, 2152, 1077, 2357)
CELLS = [(140, 232), (380, 492), (560, 815), (872, 1005)]
CENTRES = [185, 436, 687, 938]
EDGE = 14            # page rows above and below the bar taken with it, blended into ours


def compose(lang, name):
    from PIL import ImageDraw as D
    f = shots.RAW / lang / f"{name}.png"
    raw = shots._trim_window_edges(Image.open(f).convert("RGB"))
    body = raw.resize((W, shots.PT_H * S), Image.LANCZOS)
    top = shots._edge_colour(raw, "top")
    canvas = Image.new("RGB", (W, H), top)
    canvas.paste(body, (0, shots.STATUS_PT * S))
    ink = (255, 255, 255) if shots._lum(top) < 128 else (0, 0, 0)
    if not shots._status_bar_from_phone(canvas, ink):
        shots._status_bar(D.Draw(canvas), shots._font(17 * S), ink)
    return canvas, raw


def phone_bar(canvas, phone_path, bar_top_pt):
    phone = Image.open(phone_path).convert("RGB")
    x0, y0, x1, y1 = BAR
    strip = phone.crop((x0 - EDGE, y0 - EDGE, x1 + EDGE, y1 + EDGE))
    bw = x1 - x0
    new_bw = W - 2 * 22 * S
    pad = CENTRES[0] - x0 - (bw / 4) / 2            # the bar's own inset before the first slot
    slot = (new_bw - 2 * pad) / 4
    new_c = [22 * S + pad + slot * (i + 0.5) for i in range(4)]
    out = Image.new("RGB", (new_bw + 2 * EDGE, strip.height))
    # pieces in phone-strip coordinates: [left part][cell][gap][cell]...[right part]
    def sx(x): return x - x0 + EDGE                  # phone x -> strip x
    def nx(x): return x - 22 * S + EDGE              # canvas x -> new strip x
    edges = [0]
    for (a, b) in CELLS:
        edges += [sx(a), sx(b)]
    edges.append(strip.width)
    new_edges = [0]
    for i, (a, b) in enumerate(CELLS):
        c = nx(new_c[i]); off = CENTRES[i] - a
        new_edges += [round(c - off), round(c - off + (b - a))]
    new_edges.append(out.width)
    for k in range(len(edges) - 1):
        piece = strip.crop((edges[k], 0, edges[k + 1], strip.height))
        w = new_edges[k + 1] - new_edges[k]
        if w <= 0: continue
        if piece.width != w:                         # a stretch of plain glass (or the bar's ends)
            if k == 0 or k == len(edges) - 2:        # the rounded ends keep their shape: stretch only inside
                cap = 4 * S + EDGE + 36 * S // 3
                if k == 0:
                    a = piece.crop((0, 0, cap, piece.height)); b = piece.crop((cap, 0, piece.width, piece.height)).resize((w - cap, piece.height), Image.BICUBIC)
                    piece = Image.new("RGB", (w, piece.height)); piece.paste(a, (0, 0)); piece.paste(b, (cap, 0))
                else:
                    a = piece.crop((piece.width - cap, 0, piece.width, piece.height)); b = piece.crop((0, 0, piece.width - cap, piece.height)).resize((w - cap, piece.height), Image.BICUBIC)
                    piece = Image.new("RGB", (w, piece.height)); piece.paste(b, (0, 0)); piece.paste(a, (w - cap, 0))
            else:
                piece = piece.resize((w, piece.height), Image.BICUBIC)
        out.paste(piece, (new_edges[k], 0))
    # Paint our own bar out: every column carries on the colour it has above the bar zone.
    ytop = round(bar_top_pt * S) - EDGE - 40 * S
    row = canvas.crop((0, ytop - 1, W, ytop))
    canvas.paste(row.resize((W, H - ytop)), (0, ytop))
    # Only the bar itself goes in, cut along its own outline (a capsule, half its height round, the
    # rim's outer pixel kept), drawn four times larger and brought down so the edge is smooth.
    bh = BAR[3] - BAR[1]
    big = Image.new("L", (out.width * 4, out.height * 4), 0)
    ImageDraw.Draw(big).rounded_rectangle([(EDGE - 1) * 4, (EDGE - 1) * 4, (out.width - EDGE + 1) * 4, (EDGE + bh + 1) * 4],
                                          radius=(bh / 2 + 1) * 4, fill=255)
    mask = big.resize(out.size, Image.LANCZOS)
    canvas.paste(out, (22 * S - EDGE, round(bar_top_pt * S) - EDGE), mask)
    return canvas


def main(argv):
    lang, name = argv[0], argv[1]
    canvas, raw = compose(lang, name)
    if len(argv) > 2:
        bar_h = (BAR[3] - BAR[1]) / S
        canvas = phone_bar(canvas, argv[2], H / S - 28 - bar_h)
    home_ink = (255, 255, 255) if shots._lum(shots._edge_colour(raw, "bottom")) < 128 else (0, 0, 0)
    shots._home_indicator(ImageDraw.Draw(canvas), home_ink)
    out = shots.STORE / lang / f"{name}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
