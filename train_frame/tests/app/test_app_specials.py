"""Which special train is shown, and the refresh times."""
import json
from dataclasses import replace
from datetime import datetime, timedelta

import pytest
from stub import NOW, make_snapshot

from trainframe import artdata, render
from trainframe.data import geo, heritage
from trainframe.model import SpecialTrain, Station
from trainframe.render import art
from trainframe.schedule import cron_rules, picture_time, slot_start, to_prepare
from trainframe.service import Service
from trainframe.settings import AppSettings, Store
from trainframe.specials import GENERIC, choose, gone_at, named, names, picture, place_facts

T = datetime(2027, 2, 12, 10, 55)


def sp(title, when=T, near=None, **kw):
    return SpecialTrain(title, when, "X", kw.pop("kind", "steam"), near, "s", **kw)


FAR = [sp(t, T + timedelta(days=5)) for t in "ABC"]


def test_random_choice_is_stable_in_a_slot_and_not_the_same_two_times():
    last, seen = None, []
    for i in range(60):
        a, b = (choose(FAR, T, str(i), last).title for _ in "ab")
        assert a == b != last
        seen.append(last := a)
    assert set(seen) == {"A", "B", "C"}
    assert choose(FAR[:1], T, "1", "A").title == "A" and choose([], T, "1") is None


def test_a_train_with_many_dates_counts_one_time_and_shows_its_next_date():
    many = [sp("Often", T + timedelta(days=d)) for d in range(20, 0, -1)] + FAR[:1]
    got = [choose(many, T, str(i)) for i in range(60)]
    assert {s.when for s in got if s.title == "Often"} == {T + timedelta(days=1)}
    assert 15 < sum(s.title == "A" for s in got) < 45


@pytest.mark.parametrize("hours", [1, 24, 168])
def test_near_train_is_held_until_it_has_gone_past(hours):
    items = [*FAR, sp("Near", near=True, may_pass="Oxenholme")]

    def names(t, **kw):
        return {choose(items, t, str(i), None, hours, **kw).title for i in range(40)}
    assert len(names(T - timedelta(hours=hours, minutes=1))) == 4
    for t in (T - timedelta(hours=hours), T, datetime(2027, 2, 12, 19, 59)):
        assert names(t) == {"Near"}
    assert "Near" not in names(datetime(2027, 2, 12, 20, 0))
    assert "Near" not in names(datetime(2027, 2, 12, 17, 0), until_hour=17)
    assert names(datetime(2027, 2, 12, 22, 0), until_hour=23) == {"Near"}


def test_zero_hours_is_no_hold():
    items = [*FAR, sp("Near", near=True)]
    assert len({choose(items, T, str(i), None, 0).title for i in range(40)}) == 4


def test_known_time_near_home():
    s = sp("Known", near=True, time_known=True)
    assert gone_at(s) == T + timedelta(minutes=15)
    assert choose([sp("Maybe", T - timedelta(hours=2), True), s], T, "1").title == "Known"
    late = sp("Late", T.replace(hour=22), True)
    assert gone_at(late) == T.replace(hour=22, minute=10) + timedelta(hours=1)      # 22:55 and 15 minutes


def test_ends():
    assert gone_at(sp("Now")) == T
    assert gone_at(sp("Day", T.replace(hour=0, minute=0))).date() == T.date()
    assert gone_at(sp("Days", T, end=T + timedelta(days=3))).date() == T.date() + timedelta(days=3)


def at(title, place, kind="steam", **kw):
    return SpecialTrain(title, T, place, kind, None, "s", **kw)


def test_picture_of_the_engine():
    assert picture(sp("The Swanage Belle")) == GENERIC                      # the engine is not named
    assert picture(sp("Steam British Pullman")) == picture(sp("Clan Line to York")) == "clan-line"
    assert picture(sp("Visit of Flying Scotsman")) == "flying-scotsman"
    assert picture(sp("The Tornado", engine="tornado")) == "tornado"
    assert picture(sp("British Pullman", kind="pullman")) == picture(sp("X", kind="pullman")) == "british-pullman"


HERITAGE = [f for f, t in artdata.trains().items() if t["batch"].startswith("9-")]


@pytest.mark.parametrize("folder", HERITAGE)
def test_the_name_of_each_steam_engine_gives_its_drawing(folder):
    s = at(f"{artdata.facts()[folder]['name']} to York", "London", "other")
    assert picture(s) == named(s) == folder


def test_all_the_special_drawings_have_a_name():
    folders = {f for f, t in artdata.trains().items() if t.get("group") == "Special Trains"}
    assert len(folders) >= 37 and set(names().values()) == folders


def test_other_words_in_a_title():
    for title, folder in [("60007 to York", "moors-sir-nigel-gresley"), ("Wyddfa again", "snowdon-wyddfa"),
                          ("5775 in steam", "worth-valley-5775"), ("The Jacobite", "jacobite"), ("Lyn runs", "lynton-lyn")]:
        assert named(at(title, "London")) == folder
    for title in ("The Earl of Merioneth", "Class 143 farewell", "Lynton trip", "Talyllyn Festive Steam", "Bluebell gala",
                  "Black Five weekend"):
        assert named(at(title, "London")) == ""


def test_an_engine_of_the_same_railway():
    assert picture(at("Gala", "Bluebell Railway", "other")) == picture(at("Gala", "Sheffield Park")) == "bluebell-sinclair"
    assert picture(at("Gala", "Pickering, Yorkshire")) == "moors-sir-nigel-gresley"
    assert picture(at("Gala", "Keighley", "other")) == GENERIC              # possibly a main line train
    assert picture(at("Trip", "London Victoria")) == picture(at("Trip", "York")) == GENERIC     # not a heritage railway
    s = at("Gala", "Kidderminster")
    assert picture(s) == "severn-hagley-hall" and named(s) == ""
    assert picture(at("Tornado visit", "Kidderminster")) == "tornado"


def test_bundled_trains_have_a_correct_picture():
    """Pullman coaches only for the Pullman trains, and an engine of the railway if we have one."""
    items = heritage.specials([])
    assert {s.title for s in items if picture(s) == "british-pullman"} == {"British Pullman New Year's Eve"}
    homes = {t["station"]: t["label"] for t in artdata.trains().values() if t.get("group") == "Special Trains" and t.get("label")}
    for s in items:
        town = s.place.split(",")[0]
        if s.kind == "steam" and town in homes and not named(s):       # a diesel can start a trip there
            assert artdata.trains()[picture(s)]["label"] == homes[town], s
    no_drawing = {s.place.split(",")[0] for s in items if picture(s) == GENERIC and named(s) == "" and "," in s.place}
    assert no_drawing == set()      # each entry of the list has an engine


def box(special, minutes=0):
    s = AppSettings(layout="boxes4", boxes=["special", "facts", "facts", "facts"])
    now = NOW + timedelta(minutes=minutes)
    return next(b.special for b in render.build_scene(make_snapshot(special=special), s, now).boxes if b.special)


def test_the_box_has_a_fact_about_the_line_and_not_about_the_train():
    when = NOW + timedelta(days=5)
    found = [box(replace(at("Gala", "Kidderminster"), when=when), 15 * i) for i in range(20)]
    wanted = set(place_facts("Gala", "Kidderminster"))
    assert {b.line for b in found} <= wanted and len({b.line for b in found}) > 1
    assert all(b.fact_key and len(b.line) <= 70 for b in found)


def test_each_special_train_has_facts_about_its_line():
    for s in heritage.specials([]):
        found = place_facts(s.title, s.place)
        assert found and all(len(t) <= 70 and "example" not in t.lower() for t in found), s


def test_engines_that_a_page_names_have_their_own_drawing():
    found = {(s.title, picture(s)) for s in heritage.specials([])}
    assert {("Watercress Line: Ivatt Farewell", "watercress-41312"), ("Farewell to engine 4144", "didcot-4144"),
            ("Bluebell New Year Steam Up", "bluebell-sinclair"), ("Swanage Winter Warm Up", "swanage-eddystone"),
            ("Deltic Scotsman Farewell", "deltic-tulyar"), ("The Valentine Belle", "clun-castle"),
            ("The Whitby Flyer", "class86-electric"), ("The Night Rider", "great-central-92134")} <= found
    assert named(at("41313 in steam", "Sheffield Park")) == "watercress-41312"        # the same type


def near(*codes):
    index = geo.station_index()
    return [s for s in heritage.specials([Station(c, *index[c]) for c in codes]) if s.near]


def test_bundled_list():
    items = heritage.specials([])
    assert len(items) > 35 and all(s.source.startswith("https://") and s.when.tzinfo for s in items)
    assert all((art.ART_DIR / picture(s) / "strip.svg").exists() for s in items)
    assert all(s.end is None or s.end > s.when for s in items)
    assert not any(s.near or s.may_pass for s in items)


def test_near_comes_from_the_stations_of_the_user():
    assert near("MAN") == near("GRA") == []                        # the trains to York go by Lincoln
    assert {s.may_pass for s in near("CLJ")} == {"Clapham Junction"}
    on_line = near("CTM")
    assert len(on_line) == 9 and {(s.may_pass, s.time_known) for s in on_line} == {("Chatham", False)}
    assert {s.may_pass for s in near("SOO")} == {"Rochester"}             # Strood is near that line, not on it
    assert {(s.title, s.may_pass) for s in near("YRK") if s.may_pass} == {(t, "York") for t in (
        "The Valentines White Rose", "The White Rose", "The Whitby Flyer", "The Yorkshire Coast Explorer")}
    assert "The Waverley" in {s.title for s in near("YRK") if not s.may_pass}                   # it starts there
    assert {s.title for s in near("HGS")} == {"The Sussex Belle"} and len(near("WOK")) == 7
    start = near("KGX")
    assert ("The Valentines White Rose", True) in {(s.title, s.time_known) for s in start}
    assert {s.may_pass for s in start} == {""} and all(s.place == "London King's Cross" for s in start)
    assert not any(s.time_known for s in near("VIC") if "check" in s.place)


def test_special_text_on_the_picture():
    def show(now, special):
        return render.build_scene(make_snapshot(special=special), AppSettings(), now).special
    s = show(T - timedelta(hours=3), sp("P", near=True, may_pass="Oxenholme"))
    assert s.label == "SPECIAL TRAIN · MAY PASS OXENHOLME" and s.detail == "Today 10:55 · X"
    days = sp("J", datetime(2027, 4, 5), end=datetime(2027, 10, 29))
    assert show(NOW, days).detail == "5 Apr to 29 Oct · X" and show(NOW, days).label == "SPECIAL TRAIN"
    assert show(datetime(2027, 6, 1, 9), days).detail == "Until 29 Oct · X"
    assert show(datetime(2027, 10, 29, 9), days).detail == "Last day today · X"


def test_old_settings_are_upgraded_one_time(tmp_path):
    f = tmp_path / "settings.json"
    old = {"title": "Steam British Pullman", "when": "2027-02-12T10:55", "place": "London Victoria (check time)", "kind": "steam"}
    mine = {"title": "Mine", "when": "2027-03-01T10:00", "place": "", "kind": "other"}
    f.write_text(json.dumps({"interval_minutes": 30, "manual_specials": [old, mine], "background": "blue"}))
    s = Store(tmp_path).get()
    assert (s.interval_minutes, s.manual_specials, s.background) == (15, [mine], "blue")
    Store(tmp_path).update({"interval_minutes": 30})            # a person selects 30 after the upgrade
    assert Store(tmp_path).get().interval_minutes == 30
    f.write_text(json.dumps({"interval_minutes": 60}))
    assert Store(tmp_path).get().interval_minutes == 60


# ---- refresh times ------------------------------------------------------------

def test_a_frame_that_is_early_or_late_gets_the_right_picture():
    s = AppSettings()
    for minutes in (-3, -1, 0, 3, 11):
        assert picture_time(s, NOW + timedelta(minutes=minutes)) == NOW
    assert picture_time(s, NOW - timedelta(minutes=4)) == NOW - timedelta(minutes=15)
    assert picture_time(AppSettings(interval_minutes=180), NOW + timedelta(minutes=50)) == NOW + timedelta(minutes=45)


@pytest.mark.parametrize("interval", [15, 20, 30, 60, 120, 180])
def test_slots_are_the_wake_times_of_the_frame(interval):
    from test_app_server import firmware_times
    s = AppSettings(interval_minutes=interval, start_hour=7, end_hour=22)
    for h, m in firmware_times(cron_rules(s)):
        t = NOW.replace(hour=h, minute=m)
        assert slot_start(s, t) == t == picture_time(s, t)
        assert to_prepare(s, t - timedelta(minutes=3)) == t and to_prepare(s, t - timedelta(minutes=4)) != t
    assert to_prepare(s, NOW.replace(hour=2, minute=58)) is None and to_prepare(s, NOW.replace(hour=22, minute=58)) is None


def test_picture_is_ready_before_the_frame_asks(tmp_path, monkeypatch):
    clock, asked, drawn = [NOW - timedelta(minutes=5)], [], []
    draw = render.render_frame
    monkeypatch.setattr(render, "render_frame", lambda *a: drawn.append(1) or draw(*a))

    def provider(settings, now):
        asked.append(now)
        return replace(make_snapshot([("KGX", "Gone", "LO", "378", [-2]), ("KGX", "Next", "LO", "378", [4])]), generated=now)
    app = Service(Store(tmp_path), provider, lambda: clock[0])
    assert not app.prepare()
    clock[0] = NOW - timedelta(minutes=3)
    assert app.prepare() and not app.prepare() and asked == [NOW] and len(drawn) == 1
    scene = app.scene(app.store.get())
    assert scene.subtitle == "Next train 15:04 to Next" and scene.updated == "Train times as at 14:57"
    tags = set()
    for minutes in (-3, 0, 2, 11):
        clock[0] = NOW + timedelta(minutes=minutes)
        tag, make = app.frame("png", 80)
        make()
        tags.add(tag)
    assert len(tags) == 1 and asked == [NOW] and len(drawn) == 1        # nothing new to get or to draw
    clock[0] = NOW + timedelta(minutes=12)
    assert app.prepare() and app.frame()[0] not in tags


def test_preparing_early_does_not_change_the_picture_of_now(tmp_path):
    clock = [NOW]
    app = Service(Store(tmp_path), lambda s, n: make_snapshot(), lambda: clock[0])
    app.store.update({"prepare_minutes": 7})
    tag = app.frame()[0]
    clock[0] = NOW + timedelta(minutes=9)
    assert app.prepare() and app.frame()[0] == tag
    clock[0] = NOW + timedelta(minutes=15)
    assert app.frame()[0] != tag


def test_data_error_is_tried_again(tmp_path, monkeypatch):
    from trainframe import service
    answers = [make_snapshot([], error="x"), make_snapshot()]
    app = Service(Store(tmp_path), lambda s, n: answers.pop(0), lambda: NOW)
    assert app.scene(app.store.get()).groups == []
    monkeypatch.setattr(service, "RETRY_SECONDS", -1)
    assert app.scene(app.store.get()).groups and answers == []


def test_rotation_in_the_service(tmp_path):
    clock = [NOW]
    snap = make_snapshot()
    snap.specials = [sp(t, NOW + timedelta(days=5)) for t in "ABC"]
    app = Service(Store(tmp_path), lambda s, n: snap, lambda: clock[0])
    got = []
    for i in range(20):
        clock[0] = NOW + timedelta(minutes=15 * i)
        got.append(app.scene(app.store.get()).special.title)
    assert all(a != b for a, b in zip(got, got[1:])) and set(got) == {"A", "B", "C"}


def test_only_the_next_two_weeks():
    now = datetime(2027, 1, 1, 12)
    mk = lambda t, days: SpecialTrain(t, now + timedelta(days=days), "X", "steam", None, "s")
    items = [mk("Soon", 3), mk("Later", 40)]
    assert {choose(items, now, f"slot{i}").title for i in range(30)} == {"Soon"}
    assert choose(items[1:], now, "slot").title == "Later"      # none soon: the next one


def _slot_app(tmp_path, clock, asked, **settings):
    """The provider gives the trains from the time that it gets, as the real one does."""
    def provider(s, now):
        asked.append(now)
        snap = make_snapshot([("KGX", "Early", "LO", "378", [5]), ("KGX", "Later", "SN", "377", [9, 14, 21])])
        snap.departures = [d for d in snap.departures if now <= d.expected <= now + timedelta(minutes=s.window_minutes)]
        return snap
    app = Service(Store(tmp_path), provider, lambda: clock[0])
    app.store.update({"layout": "classic", **settings})
    return app


@pytest.mark.parametrize("window", [5, 40])
def test_picture_made_late_in_a_slot_does_not_show_a_train_that_left(tmp_path, window):
    clock, asked = [NOW + timedelta(minutes=9, seconds=30)], []
    app = _slot_app(tmp_path, clock, asked, window_minutes=window)
    scene = app.scene(app.store.get())
    assert scene.updated == "Train times as at 15:09" and asked == [NOW + timedelta(minutes=9)]
    assert scene.subtitle == "Next train 15:09 to Later"       # a train of this minute has not left before it
    times = [t.text for g in scene.groups for r in g.rows for t in r.times]
    assert times == (["15:09", "15:14"] if window == 5 else ["15:09", "15:14", "15:21"])
    tag = app.frame()[0]
    clock[0] = NOW + timedelta(minutes=11)
    assert app.frame()[0] == tag and len(asked) == 1           # the same picture to the end of the slot


def test_early_frame_gets_the_picture_of_the_refresh(tmp_path):
    clock, asked, tags = [NOW], [], set()
    app = _slot_app(tmp_path, clock, asked)
    for minutes in (-3, -1, 0, 6, 11):
        clock[0] = NOW + timedelta(minutes=minutes)
        scene = app.scene(app.store.get())
        assert scene.subtitle == "Next train 15:05 to Early" and scene.updated == "Train times as at 14:57"
        tags.add(app.frame()[0])
    assert len(tags) == 1 and asked == [NOW]


def test_trains_start_at_the_time_on_the_picture():
    """Also if the data came some time after it was asked for."""
    snap = make_snapshot([("KGX", "Gone", "LO", "378", [5]), ("KGX", "Next", "LO", "378", [9])])
    for minutes, first in ((-3, "15:05 to Gone"), (5, "15:05 to Gone"), (6, "15:09 to Next")):
        snap.generated = NOW + timedelta(minutes=minutes)
        scene = render.build_scene(snap, AppSettings(), NOW)
        assert scene.subtitle == f"Next train {first}"


def test_line_fact_agrees_with_the_destination():
    from trainframe import lines

    short = lines.facts("Chatham Main Line", "Sevenoaks")
    assert short and not any("Chatham" in t or "Medway" in t for t in short)
    assert any("Chatham" in t for t in lines.facts("Chatham Main Line", "Dover Priory"))
    assert not any("tunnel" in t for t in lines.facts("South Eastern Main Line", "Sevenoaks"))
    assert all(lines.facts(place, "Nowhere") for place in lines.FACTS)
    assert any("Queen Victoria" in t for t in lines.facts("Chatham Main Line", "London Victoria"))
    assert not any("Queen Victoria" in t for t in lines.facts("Chatham Main Line", "Manchester Victoria"))


def test_page_shows_the_version():
    from trainframe import server

    assert server.app_version() != "unknown"
    assert f"Version {server.app_version()}".encode() in server.PAGE


def test_a_general_fact_has_a_picture_with_no_name():
    s = AppSettings(layout="boxes4", boxes=["facts"] * 4, fact_about="general")
    found = [b.train for b in render.build_scene(make_snapshot(), s, NOW).boxes]
    assert all(t.name == "" and t.art for t in found) and len({t.fact for t in found}) == 4


def test_times_that_are_not_live_say_that_they_are_examples():
    snap = make_snapshot()
    snap.timetable = True
    assert render.build_scene(snap, AppSettings(), NOW).note.startswith("EXAMPLE TIMES ONLY")
