"""python3 -m tools.make_samples: make samples/ from the sample times (King's Cross and St Pancras)."""
from datetime import datetime
from pathlib import Path

from trainframe import render
from trainframe.data import get_snapshot
from trainframe.settings import AppSettings

out = Path(__file__).parents[1] / "samples"
out.mkdir(exist_ok=True)
now, s = datetime(2027, 2, 3, 15, 0), AppSettings(layout="boxes4")
scene = render.build_scene(get_snapshot(s, now), s, now, 80)
(out / "frame-1200x1600.png").write_bytes(render.render_frame(scene, s.style))
(out / "frame-how-it-looks.png").write_bytes(render.render_frame(scene, s.style, "looks"))
for w, h in render.SCREENS:
    (out / f"screen-{w}x{h}.png").write_bytes(render.render_screen(scene, s.style, w, h))
night = render.build_night(datetime(2027, 2, 14))
(out / "night_frame.png").write_bytes(render.render_frame(night, s.style, "looks"))
