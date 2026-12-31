"""The large picture changes each time; buses, trams, and the night picture."""
import io
import re
from datetime import timedelta

import numpy as np
import pytest
from PIL import Image
from stub import NOW, make_snapshot

from trainframe import render
from trainframe.model import Departure
from trainframe.render import art, palette
from trainframe.render.styles import orange_side
from trainframe.schedule import night_of, picture_time
from trainframe.service import Service
from trainframe.settings import AppSettings, Store


def show(rows, last="", buses=(), **kw):
    snap = make_snapshot(rows)
    snap.buses = list(buses)
    return render.build_scene(snap, AppSettings(**kw), NOW, avoid_fact=lambda k: last if k == "big" else "")


ROWS = [("KGX", "Leeds", "GR", "801", [5, 9]), ("STP", "Bedford", "TL", "700", [12]), ("STP", "Paris", "ES", "374", [30])]


def test_the_large_train_is_the_next_one_of_a_different_type():
    s = show(ROWS)
    assert (s.art, s.title, s.subtitle) == ("801", "London King's Cross", "Next train 15:05 to Leeds")
    s = show(ROWS, "801")
    assert (s.art, s.title, s.subtitle) == ("700", "London St Pancras", "15:12 to Bedford")     # not "Next train"
    assert show(ROWS, "700").art == "801"
    assert show(ROWS[:1], "801").subtitle == "Next train 15:05 to Leeds"                        # there is only one type


def test_no_trains_still_changes_the_picture():
    assert show([], "801").art not in ("801", "BUS", "steam") and show([]).subtitle == "No trains are due now"


def test_it_changes_in_the_service_and_after_a_restart(tmp_path):
    clock = [NOW.replace(hour=8)]
    deps = [Departure("KGX", "X", t := NOW.replace(hour=8) + timedelta(minutes=4 * i), t, False, "GR", "LNER", 9, c)
            for i in range(200) for c in [("801", "801", "801", "700", "374")[i % 5]]]
    snap = make_snapshot([])
    snap.departures = deps
    seen = []
    for i in range(30):
        clock[0] = NOW.replace(hour=8) + timedelta(minutes=15 * i)
        first, again = (Service(Store(tmp_path), lambda s, n: snap, lambda: clock[0]) for _ in "ab")
        a, b = (x.scene(x.store.get()) for x in (first, again))
        assert a.fingerprint() == b.fingerprint()
        seen.append(a.art)
    assert all(a != b for a, b in zip(seen, seen[1:]))


def test_replacement_bus():
    rows = [("KGX", "York", "GR", "BUS", [5]), ("KGX", "York", "GR", "801", [20])]
    s = show(rows)
    assert (s.art, s.caption, s.subtitle) == ("BUS", "Rail replacement bus", "Next rail replacement bus 15:05 to York") and s.fact
    assert [(r.destination, r.art) for r in s.groups[0].rows] == [("York", "BUS"), ("York", "801")]
    assert show(rows[::-1], "801").subtitle == "Next rail replacement bus 15:05 to York"
    assert show([rows[1], ("KGX", "York", "GR", "BUS", [25])], "801").subtitle == "Rail replacement bus 15:25 to York"


def test_buses_with_no_times():
    s = show([], buses=["KGX"])
    assert (s.art, s.subtitle, s.groups[0].rows[0].destination) == ("BUS", "Buses replace trams now", "Buses replace trams")
    assert "Buses replace trams" in orange_side.svg(s, 1200, 1600)


def test_trams():
    s = show([("KGX", "Wimbledon", "TRAM", "VARIO", [5])])
    assert (s.caption, s.subtitle, s.note) == ("London Tram Variobahn", "Next tram 15:05 to Wimbledon",
                                               "Powered by National Rail Enquiries and TfL Open Data")
    assert art.key_for(None, "TRAM") == "CR4000" and show([("KGX", "X", "TRAM", None, [5])]).fact in {t for t, _ in render.scene.general_facts()}


# ---- night ----------------------------------------------------------------------

def _late_store(path):
    store = Store(path)
    store.update({"end_hour": 23})
    return store


def test_night_hours():
    s, day = AppSettings(end_hour=23), NOW.replace(hour=0)
    evening = day.replace(hour=23)
    for h, m in ((22, 57), (23, 0), (23, 50), (24, 0), (27, 15), (29, 56)):
        assert picture_time(s, day + timedelta(hours=h, minutes=m)) == evening
    assert picture_time(s, day + timedelta(hours=29, minutes=57)) == day + timedelta(hours=30)
    assert picture_time(s, day.replace(hour=22, minute=50)) == day.replace(hour=22, minute=45)
    assert night_of(AppSettings(night_picture=False), evening) is None


def test_night_is_one_picture_with_no_data(tmp_path):
    clock = [NOW.replace(hour=22, minute=57)]

    def no_data(settings, now):
        raise AssertionError("the night picture needs no train times")
    app = Service(_late_store(tmp_path), no_data, lambda: clock[0])
    assert app.prepare()
    tags = set()
    for minutes in range(0, 7 * 60, 25):
        clock[0] = NOW.replace(hour=22, minute=58) + timedelta(minutes=minutes)
        tags.add(app.frame()[0])
    assert len(tags) == 1
    clock[0] += timedelta(days=1)
    assert app.frame()[0] not in tags


def test_night_station_names():
    day = NOW.replace(day=3)
    plain = render.build_night(day)
    assert len(plain.stations) == 3 and all(plain.stations)
    folder = plain.trains[0][0]
    assert render.build_night(day, local={folder: "Home Halt"}).stations[0] == "Home Halt"


def test_nights_are_different_and_have_three_trains():
    nights = [render.build_night(NOW + timedelta(days=i)) for i in range(20)]
    assert all(len({f for f, _ in n.trains}) == 3 for n in nights) and len({n.fingerprint() for n in nights}) > 15


@pytest.mark.parametrize("folder", art.all_trains())
def test_letters_are_not_mirrored(folder):
    plain, mirrored = art._full(folder), art.full(folder, True)
    texts = re.findall(r"<text ([^>]*)>", mirrored)
    assert len(texts) == plain.count("<text ") and all("scale(-1,1)" in t for t in texts)


def test_night_margins():
    n = render.build_night(NOW.replace(day=14))
    im = np.asarray(Image.open(io.BytesIO(render.render_frame(n, "x"))).convert("RGB"))
    sky = np.isin(im.reshape(-1, 3) @ [1, 256, 65536], [np.dot(palette.PANEL[c], [1, 256, 65536]) for c in (palette.B, palette.K)]).reshape(1600, 1200)
    assert sky[:98].all() and sky[-100:].all()
    for w, h in render.SCREENS:
        assert render.render_screen(n, "x", w, h)[:4] == b"\x89PNG"


def test_the_words_below_the_train_are_short():
    s = show(ROWS)
    assert s.sentence == "Next stop: Leeds!\n15:05 from London King's Cross\nEast Coast Main Line - Class 801"
    svg = orange_side.svg(s, 1200, 1600)
    assert "Next stop" in svg and svg.find("Next stop") > svg.find("</g>")


def test_a_train_card_says_where_the_train_runs():
    from trainframe.render import scene
    assert scene._where("bakerloo-1972", "1972 Tube Stock") == "Bakerloo line"
    assert scene._where("freight-class66", "Class 66").startswith("“The Shed”")
    assert scene._where("class378-overground", "Class 378 Capitalstar") == "Windrush line"
    assert scene._where("class222-lumo", "Class 222") == "West Coast Main Line"
    assert scene._where("leaf-train", "Leaf train") == "Work train"
    assert scene._where("flying-scotsman", "Flying Scotsman") == "Main line tours"


def test_a_train_with_no_known_class_states_no_class():
    s = show([("ZZZ", "Sevenoaks", "SE", "", [5])])
    assert "Class" not in s.sentence and s.art in ("376", "707")      # 5 coaches
    assert " - " not in s.sentence and s.sentence.startswith("Next stop: Sevenoaks!")
    assert s.shown()["general"] == s.fact and s.fact
