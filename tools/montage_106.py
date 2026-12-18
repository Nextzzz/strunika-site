"""Store frames for 1.0.6 (owner, 2026-12-18): 1.0.5's ten frames and captions
(tools/montage_105.py) over the new captures that tools/compose_phone.py makes from the
app's own screenshot tour. Those captures already show what 1.0.5's montage painted in
(YouTube's paused button, Play on the transport, the redesigned cards and stars, the
editor's track), so montage_photo.paused / framed and montage_rest.edit_track are left out:
they draw at 1.0.5's coordinates. pdf_lyrics stays 1.0.5's.

    python tools/montage_106.py <photo> [lang]

Writes shots/store-106/<lang>/NN_name.png (1290x2796) and shots/store-106-1179/<lang>/.
"""
import sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import montage_105 as m
import montage_photo as mp
import montage_rest as mr
from montage import ROOT

mp.paused = lambda shot: shot
mp.framed = lambda shot, cards=True: shot
mr.edit_track = lambda shot: shot
mr.THEMES["dark"] = mr.THEMES["glass"]   # the 1.0.6 ground (montage_rest.glows)
m.OUT = ROOT / "shots" / "store-106"
m.SMALL = ROOT / "shots" / "store-106-1179"

if __name__ == "__main__":
    m.main(sys.argv[1:])
