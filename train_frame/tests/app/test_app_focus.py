"""Focus times."""
from datetime import datetime

import pytest

from trainframe import focus
from trainframe.data import get_snapshot
from trainframe.render import build_scene
from trainframe.settings import AppSettings, SettingsError, merge

MONDAY = datetime(2027, 2, 1, 7, 30)
RULE = {"days": "weekdays", "from": "07:15", "to": "08:30", "stations": {"KGX": ["Leeds"]}}


def settings(**more):
    return AppSettings(layout="boxes4", boxes=["station:KGX", "station:STP", "facts", "special"], **more)


def test_the_time_and_the_days():
    s = settings(focus_times=[RULE])
    assert focus.active(s, MONDAY) == {"KGX": {"leeds"}}
    assert not focus.active(s, MONDAY.replace(hour=8, minute=30))
    assert not focus.active(s, datetime(2027, 2, 6, 7, 30))        # a Saturday


def test_a_station_shows_only_the_places_with_more_times():
    plain = get_snapshot(settings(), MONDAY)
    snap = get_snapshot(settings(focus_times=[RULE]), MONDAY)
    of = lambda x, crs: [d.destination for d in x.departures if d.station_crs == crs]
    assert set(of(snap, "KGX")) == {"Leeds"} and len(of(snap, "KGX")) > of(plain, "KGX").count("Leeds")
    assert set(of(snap, "STP")) == set(of(plain, "STP"))
    scene = build_scene(snap, settings(focus_times=[RULE]), MONDAY, 80)
    assert scene.title != "Edinburgh"


def test_no_train_agrees():
    s = settings(focus_times=[{**RULE, "stations": {"KGX": ["Nowhere"]}}])
    assert len(get_snapshot(s, MONDAY).departures) == len(get_snapshot(settings(), MONDAY).departures)


def test_the_check_of_the_settings():
    assert merge(AppSettings(), {"focus_times": [RULE]}).focus_times == [RULE]
    for bad in ({**RULE, "to": "07:15"}, {**RULE, "stations": {}}, {**RULE, "stations": {"x": ["Leeds"]}}):
        with pytest.raises(SettingsError):
            merge(AppSettings(), {"focus_times": [bad]})


def test_a_focused_station_uses_the_free_lines_for_more_times():
    """The places that are not shown leave empty lines: the times of the others go on into them."""
    from trainframe.render.styles.orange_side import _spread
    from trainframe.render.scene import Row, Time
    row = Row("Leeds", "", [Time(f"07:{n:02}", False, False) for n in range(10, 20)])
    lines = _spread([row], 4, 3)
    assert [len(r.times) for r in lines] == [4, 4, 2] and [r.destination for r in lines] == ["Leeds", "", ""]
    assert [len(r.times) for r in _spread([row], 4, 2)] == [4, 6]       # the last line says how many more
    assert [len(r.times) for r in _spread([row], 4, 1)] == [10]


def test_travel_time_and_the_large_train_fact():
    from datetime import datetime
    from trainframe.data import get_snapshot
    from trainframe.render.scene import build_scene
    from trainframe.settings import AppSettings
    now = datetime(2027, 2, 3, 7, 30)
    base = {"demo": True, "layout": "boxes4", "stations": ["KGX"], "boxes": ["station:KGX", "facts", "facts", "facts"]}

    def scene(**extra):
        settings = AppSettings(**base, **extra)
        return build_scene(get_snapshot(settings, now), settings, now)
    far = scene(travel_minutes={"KGX": 20})
    clock = far.sentence.split("\n")[1][:5]
    assert clock >= "07:50", far.sentence       # not a train that leaves before you can get there
    fact = scene(big_picture="fact")
    assert fact.sentence.startswith("Train fact\n") and fact.fact and fact.art
    assert not [b for b in fact.boxes if b.train]
    times = [t.text for b in fact.boxes if b.group for r in b.group.rows for t in r.times]
    assert max(times) > "08:10"                 # the list has the trains of the next 90 minutes


def test_a_focus_time_says_when_a_place_has_no_train():
    from datetime import datetime
    from trainframe import focus
    from trainframe.data import get_snapshot
    from trainframe.render.scene import build_scene
    from trainframe.settings import AppSettings
    assert focus.place("London Blackfriars") == focus.place("blackfriars")
    now = datetime(2027, 2, 3, 7, 30)
    settings = AppSettings(demo=True, stations=["KGX"], layout="boxes2", boxes=["station:KGX", "facts", "facts", "facts"],
                           focus_times=[{"days": "all", "from": "07:00", "to": "09:00",
                                         "stations": {"KGX": ["Leeds", "Atlantis"]}}])
    scene = build_scene(get_snapshot(settings, now), settings, now)
    words = [r.destination for b in scene.boxes if b.group for r in b.group.rows]
    assert words == ["Leeds", "No trains to Atlantis in the next 90 minutes"]
