"""The two sets of facts, nerdy and fun, and the setting "Facts"."""
from datetime import timedelta

import pytest
from stub import NOW, make_snapshot

from trainframe import artdata, render
from trainframe.schedule import slot_number
from trainframe.service import Service
from trainframe.settings import AppSettings, SettingsError, Store, merge

SETS = {"nerdy": "facts", "fun": "fun"}
GENERAL = {t for t, _ in render.scene.general_facts()}
TEXTS = {kind: {f["text"] for v in artdata.facts().values() for f in v.get(key, [])} for kind, key in SETS.items()}
for _text, _kind in render.scene.general_facts():
    TEXTS[_kind].add(_text)


def kinds(scene):
    """The set of each fact on the picture: below the large train, then the fact boxes."""
    facts = [scene.fact, *(b.train.fact for b in scene.boxes if b.train)]
    assert all(facts)
    return ["fun" if f in TEXTS["fun"] else "nerdy" for f in facts]


def settings(**kw):
    return AppSettings(**{"layout": "boxes4", "boxes": ["special", "facts", "facts", "facts"], **kw})


def scene(now=NOW, avoid=lambda k: "", **kw):
    return render.build_scene(make_snapshot([("KGX", "A", "LO", "378", range(0, 60 * 48, 10))]), settings(**kw), now, avoid_fact=avoid)


def test_the_two_sets_have_no_fact_in_common():
    assert not TEXTS["fun"] & TEXTS["nerdy"]


@pytest.mark.parametrize("wanted", ["fun", "nerdy"])
def test_one_set_only(wanted):
    for i in range(12):
        assert kinds(scene(NOW + timedelta(minutes=15 * i), fact_set=wanted)) == [wanted] * 4


def test_the_sets_take_turns_in_each_place():
    seen = [kinds(scene(NOW + timedelta(minutes=15 * i))) for i in range(12)]
    assert AppSettings().fact_set == "turns" and all(len(set(s)) == 2 for s in seen)
    assert all(x != y for a, b in zip(seen, seen[1:]) for x, y in zip(a, b))
    assert kinds(scene(NOW)) == kinds(scene(NOW + timedelta(minutes=10)))      # the same refresh


def test_the_last_step_of_the_day_can_be_short():
    s = AppSettings(start_hour=6, end_hour=20, interval_minutes=180)
    day = NOW.replace(minute=0)
    numbers = [slot_number(s, day.replace(hour=h)) for h in (6, 9, 12, 15, 18, 20)]
    assert numbers == list(range(numbers[0], numbers[0] + 6))


@pytest.mark.parametrize("wanted", ["turns", "fun", "nerdy"])
def test_a_fact_of_a_train_does_not_repeat_and_is_kept_in_a_refresh(tmp_path, wanted):
    clock, last = [NOW], {}
    store = Store(tmp_path)
    store.update({"night_picture": False, "fact_set": wanted})
    service = Service(store, lambda s, n: make_snapshot([("KGX", "A", "LO", "378", range(0, 60 * 48, 10))]), lambda: clock[0])
    for i in range(30):
        clock[0] = NOW + timedelta(minutes=15 * i)
        s = service.scene(store.get())
        clock[0] += timedelta(minutes=3)
        assert service.scene(store.get()).fact == s.fact
        key = s.fact_key
        assert key == "general" and s.fact in GENERAL and s.fact != last.get(key) and s.fact not in list(last.values())[-1:]
        last.pop(key, None)
        last[key] = s.fact


def test_a_train_with_one_set_uses_that_set(monkeypatch):
    nerdy_only = {k: {a: b for a, b in v.items() if a != "fun"} for k, v in artdata.facts().items()}
    monkeypatch.setattr(render.art._trainart(), "load_facts", lambda: nerdy_only)
    assert kinds(scene(fact_set="fun")) == ["fun", "nerdy", "nerdy", "nerdy"]


def test_setting(tmp_path):
    store = Store(tmp_path)
    store.update({"fact_set": "fun"})
    assert Store(tmp_path).get().fact_set == "fun"
    with pytest.raises(SettingsError):
        merge(AppSettings(), {"fact_set": "silly"})


def test_the_fact_below_the_large_train_comes_again_only_after_the_others():
    s = AppSettings(fact_set="fun", start_hour=0, end_hour=23)
    total = sum(k == "fun" for _, k in render.scene.general_facts())
    seen = [render.scene.general_fact(s, NOW.replace(hour=1, minute=0) + timedelta(minutes=15 * i)) for i in range(80)]
    assert total >= 80 and len(set(seen)) == len(seen)


def test_every_general_fact_is_short_has_a_source_and_a_set():
    import json
    from pathlib import Path

    rows = json.loads((Path(render.__file__).parent.parent / "data" / "general_facts.json").read_text("utf-8"))
    assert len({r["text"] for r in rows}) == len(rows) >= 200
    assert all(len(r["text"]) <= 90 and r["source"].startswith("http") and r["kind"] in ("fun", "nerdy") for r in rows)
