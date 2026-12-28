"""Which drawing a train gets: operator and class together, and the plain train."""
import json

import pytest
from stub import NOW, make_snapshot

from trainframe import artdata, render
from trainframe.data import classes
from trainframe.render import art
from trainframe.render.styles import orange_side
from trainframe.settings import AppSettings


def show(*rows):
    return render.build_scene(make_snapshot(list(rows)), AppSettings(), NOW)


@pytest.mark.parametrize("operator,train_class,folder", [
    ("XR", "345", "elizabeth-class345"), ("SW", None, "swr-class701"), ("GW", None, "gwr-class800"), ("GW", "802", "gwr-class800"),
    ("GW", "800", "gwr-class800"), ("GR", "800", "lner-class801"), ("DLR", None, "dlr-b23"), ("BAKERLOO", None, "bakerloo-1972"),
    ("BAKERLOO", "1972", "bakerloo-1972"), ("SE", "466", "class465-southeastern"), ("GX", "387", "class387-gatwick-express"),
    ("SE", "707", "class707-southeastern"), ("ZZ", None, "plain-train"), ("CC", None, "class357-c2c"), ("HT", None, "class802-hull-trains")])
def test_operator_and_class(operator, train_class, folder):
    assert art.drawings()[art.key_for(train_class, operator)].folder == folder


def test_every_everyday_drawing_can_come_for_a_departure():
    for d in art.drawings().values():
        for operator in d.operators:
            assert show(("KGX", "X", operator, d.classes[0], [5])).art == d.key


@pytest.fixture
def two_158s(monkeypatch):
    def d(key, operator, *names):
        return art.Drawing(key, key, "", None, None, None, names, (operator,), names[0])
    have = [d("158", "SW", "158"), d("158-SR", "SR", "158"), d("170", "SR", "170")]
    monkeypatch.setattr(art, "drawings", lambda: {x.key: x for x in have})
    monkeypatch.setattr(artdata, "rules", lambda: {"groups": {}, "similar": {"159": "158", "172": "170"}, "usual": {"SR": "170"}, "rules": []})


@pytest.mark.parametrize("operator,train_class,key", [
    ("SR", "158", "158-SR"), ("SW", "158", "158"), ("NT", "158", "158"), ("SR", "159", "158-SR"), ("NT", "172", "170"),
    ("SR", "999", "170"), ("SR", None, "170"), ("NT", "999", "plain"), ("NT", None, "plain")])
def test_order_of_the_choice(two_158s, operator, train_class, key):
    assert art.key_for(train_class, operator) == key


def test_plain_train_shows_the_operator_and_no_class():
    s = show(("KGX", "Oban", "ZZ", None, [5]))
    assert (s.art, s.caption, s.fact) == ("plain", "ZZ", "")          # the sample operator name is its code
    s = show(("KGX", "Oban", "ZZ", "999", [5]))
    assert s.art == "plain" and "Class" not in s.caption and s.fact == ""
    assert "Class" not in orange_side.svg(s, 1200, 1600)
    assert art.icon("plain") and "plain-train" not in art.all_trains()


def test_a_possible_class_gives_only_the_picture():
    snap = make_snapshot([("KGX", "Leeds", "GR", None, [5])])
    snap.departures[0].operator_code, snap.departures[0].possible_class = "NT", "156"
    s = render.build_scene(snap, AppSettings(), NOW)
    assert s.art == "156" and "156" not in s.caption and s.fact == "These trains take people around the north of England."


def test_facts_are_for_the_class_and_the_operator():
    ta = art._trainart()

    def texts(subject, operator, kind):
        return {art.name_and_fact(subject, str(i), None, operator, kind)[1] for i in range(200)}
    for kind, key in (("nerdy", "facts"), ("fun", "fun")):
        everywhere = {f["text"] for f in ta.load_facts()["800"][key]}
        own = {f["text"] for f in ta.load_facts()["800-GW"][key]}
        assert texts("800", "GR", kind) == everywhere and texts("800", "GW", kind) == everywhere | own
    assert art.name_and_fact("999", "x") is None


@pytest.fixture
def files(monkeypatch, tmp_path):
    """Write rules files of batches, and forget them after the test."""
    def write(**batches):
        for n, rules in batches.items():
            d = tmp_path / "batches" / n.replace("_", "-")[1:]
            d.mkdir(parents=True)
            (d / "rules.json").write_text(rules if isinstance(rules, str) else json.dumps(rules))
        artdata.rules.cache_clear()
    monkeypatch.setattr(artdata, "ART_DIR", tmp_path)
    yield write
    artdata.rules.cache_clear()


def test_rules_of_all_the_batches(files):
    files(b0_first={"groups": {"g": ["AAA"]}, "usual": {"X": "1", "Y": "9"}, "rules": [{"operator": "X", "class": "1"}, {"operator": "X", "at": ["g"], "class": "2"}]},
          b2_two={"usual": {"X": "3"}, "rules": [{"operator": "X", "class": "3"}, {"operator": "X", "to": ["Far Town"], "coaches": [2], "class": "4"}]},
          b10_ten={"rules": [{"operator": "Z", "one_of": ["5", "6"]}]}, b11_bad="{broken")
    assert artdata.batches() == ["0-first", "2-two", "10-ten", "11-bad"]
    assert artdata.rules()["usual"] == {"X": "3", "Y": "9"}
    e = classes.estimate_class
    assert e("X", "BBB", None) == "3" and e("X", "AAA", None) == "2"        # more conditions first, then the later batch
    assert e("X", "AAA", 2, "Near & far town") == "4" and e("X", "AAA", None, "Far Town") == "2"
    assert e("Z", "AAA", None) is None and e("Q", "AAA", None) is None
    found = {classes.find("Z", "AAA", None, "T", f"10:{m}") for m in range(10, 40)}
    assert found == {(None, "5"), (None, "6")}
    assert classes.find("Z", "AAA", None, "T", "10:10") == classes.find("Z", "AAA", None, "T", "10:10")
