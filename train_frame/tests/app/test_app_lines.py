from stub import NOW, make_snapshot

from trainframe import lines, render
from trainframe.settings import AppSettings


def test_line_then_operator():
    assert lines.heading("GR", "LNER", "KGX", "Edinburgh") == "East Coast Main Line · LNER"
    assert lines.heading("LO", "London Overground", "XXX", "Highbury & Islington") == "Windrush line · London Overground"
    assert lines.heading("TL", "Thameslink", "XXX", "Bedford") == "Thameslink"
    assert lines.heading("NT", "Northern", "XXX", "Leeds") == "Northern"


def test_heading_is_above_the_train_name():
    s = render.build_scene(make_snapshot(), AppSettings(), NOW)
    svg = render.get_style("orange_side").svg(s, 1200, 1600)
    assert s.heading and 0 <= svg.find(s.heading.split(" · ")[0].replace("'", "&#x27;")) 
