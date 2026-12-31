"""Strict checks of each batch of drawings (art/batches/*). One batch only: pytest tests/art -k 1-example"""
import io
import json
import re
import sys
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "art")]

import batch_art  # noqa: E402
import make_all  # noqa: E402
import make_poster  # noqa: E402
from trainframe.categories import category  # noqa: E402
import trainart  # noqa: E402

from trainframe import artdata  # noqa: E402
from trainframe.categories import CATEGORIES  # noqa: E402
from trainframe.data import classes, geo  # noqa: E402
from trainframe.render import art, raster  # noqa: E402

BATCHES = artdata.batches()
HEX = {v[0] for v in trainart.INKS.values()}


def data(batch, kind):
    """One file. A key that is there two times is an error."""
    def once(pairs):
        keys = [k for k, _ in pairs]
        assert len(keys) == len(set(keys)), [k for k in keys if keys.count(k) > 1]
        return dict(pairs)
    path = artdata.ART_DIR / "batches" / batch / f"{kind}.json"
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=once) if path.exists() else {}


@pytest.mark.parametrize("batch", BATCHES)
def test_trains_file(batch):
    lines, drawn = data(batch, "trains"), batch_art.load(batch)
    assert set(lines) == set(drawn.TRAINS) and (artdata.ART_DIR / "batches" / batch / "notes.md").exists()
    for folder, line in lines.items():
        assert set(line) <= {"key", "classes", "operators", "station", "group", "label", "front", "category", "names"}, folder
        assert line.get("category", "local") in CATEGORIES, folder
        assert re.fullmatch(r"[a-z0-9-]+", folder) and artdata.trains()[folder]["batch"] == batch, f"{folder} is in two batches"
        if line.get("key") == artdata.PLAIN:
            continue
        assert line["group"] in make_poster.GROUPS and (line.get("station") or line.get("classes") == ["BUS"]), folder
        assert line.get("key") or not line.get("classes") or line["classes"] == ["BUS"] or line["operators"], folder
        if line.get("classes") or line.get("key"):
            assert folder in drawn.TOYS, f"{folder} has no toy train"
        if not batch.startswith("0-"):
            background = drawn.TRAINS[folder][2]
            assert trainart.contrast(background, line["front"]) >= 2.7, f"{folder}: {background} and {line['front']}"


@pytest.mark.parametrize("batch", BATCHES)
def test_files_are_made_by_the_scripts(batch):
    """If this fails, run make_all.py --batch again."""
    drawn = batch_art.load(batch)
    for folder in drawn.TRAINS:
        d = artdata.ART_DIR / folder
        want = make_all.vector(folder, drawn)
        for kind, svg in {**want, "portrait": want["portrait"]()}.items():
            assert (d / f"{kind}.svg").read_text() == svg, f"{folder}/{kind}.svg is old"
            assert set(re.findall(r"#[0-9a-f]{6}\b", svg)) <= HEX, folder
        assert all((d / f"{n}.png").exists() for n in ("portrait", "portrait-six-colour", "landscape", "cutout")), folder


COMPARISON = re.compile(r"llama|elephant|hippo|giraffe|whale|penguins|\bbuses|London bus\b|cheetah|racehorse|T\. rex|Big Ben|baths|football pitch|lorr(?:y|ies)|Pendolino trains")
BIGGEST_NUMBER = 25                             # a larger number is difficult to imagine
BIG_NUMBER_NAMES = ("102 Dalmatians",)          # names only, for example of films
BIG_WORDS = re.compile(r"\b(?:thirty|forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion)\b", re.I)


def big_numbers(text):
    """The numbers in a fun fact that are too big. A year (1700 to 2099, no comma) is permitted."""
    for name in BIG_NUMBER_NAMES:
        text = text.replace(name, "")
    numbers = re.findall(r"\d+(?:,\d{3})*(?:\.\d+)?", text)
    return [n for n in numbers if float(n.replace(",", "")) > BIGGEST_NUMBER and not re.fullmatch(r"(?:1[7-9]|20)\d\d", n)] + BIG_WORDS.findall(text)


def test_big_numbers():
    for text in ("About 590 llamas", "1,000 buses", "2,000 buses", "its 150th birthday", "26 cars", "25.5 cars", "one million miles"):
        assert big_numbers(text), text
    for text in ("25 elephants", "In 2019, it had 8 doors.", "a tunnel from 1843", "the film 102 Dalmatians", "Thousands of birds"):
        assert not big_numbers(text), text


@pytest.mark.parametrize("batch", BATCHES)
def test_fun_facts_have_small_numbers(batch):
    """Use a bigger thing to compare with, or no number, or put the fact in "facts". See art/README.md."""
    bad = [(subject, f["text"]) for subject, entry in data(batch, "facts").items() for f in entry.get("fun", []) if big_numbers(f["text"])]
    assert not bad, bad


# No comparisons ("as much as 2 blue whales") for these types of train, so they can have few fun facts.
PLAIN_FACTS = ("international", "work", "steam")


@pytest.mark.parametrize("batch", BATCHES)
def test_facts_file(batch):
    lines, facts = data(batch, "trains"), data(batch, "facts")
    for folder, line in lines.items():
        if line.get("key") != artdata.PLAIN:
            entry = artdata.facts().get(artdata.subject(folder), {})
            assert entry.get("facts"), f"{folder}: no nerdy facts"
            assert len(entry.get("fun", [])) >= (1 if category(folder) in PLAIN_FACTS else 4), f"{folder}: more fun facts"
    for subject, entry in facts.items():
        assert artdata.facts()[subject] == entry, f"{subject} is in two batches"
        assert set(entry) <= {"name", "facts", "fun"}, subject
        extra = "-" in subject and subject.split("-")[0] in artdata.facts()     # "377-SE": more facts for one operator
        assert extra or (entry["name"] and len(entry["facts"]) >= (6 if batch.startswith("0-") else 8)
                         and len(entry["fun"]) >= 1), subject
        texts = [f["text"] for kind in ("facts", "fun") for f in entry.get(kind, [])]
        assert len(texts) == len(set(texts)), f"{subject}: a fact is there two times"
        for f in entry.get("fun", []):
            assert {"text", "source"} <= set(f) <= {"text", "source", "sum", "compare"} and len(f["text"]) <= 75, f
            assert all(f.get(k, "https://").startswith("https://") for k in ("source", "compare")), f
            assert f.get("sum") or not COMPARISON.search(f["text"]), f"write the calculation in \"sum\": {f}"
            assert "compare" in f or not f.get("sum") or "We say that" in f["sum"], f"no source for the comparison: {f}"
        for f in entry.get("facts", []):
            assert set(f) == {"text", "source"} and f["source"].startswith("https://") and len(f["text"]) <= 80, f


@pytest.mark.parametrize("batch", BATCHES)
def test_rules_file(batch):
    rules, stations = data(batch, "rules"), geo.station_index()
    assert set(rules) <= {"groups", "similar", "usual", "rules", "examples"}
    for name, codes in rules.get("groups", {}).items():
        assert re.fullmatch(r"[a-z0-9-]+", name) and all(c in stations for c in codes), (name, [c for c in codes if c not in stations])
        assert artdata.rules()["groups"][name] == codes, f"the group {name} is in two batches"
    for r in rules.get("rules", []):
        assert set(r) <= {"operator", "at", "to", "coaches", "class", "one_of", "source"}, r
        assert r["operator"] and r["source"] and ("class" in r) != ("one_of" in r), r
        assert all(isinstance(r.get(k, []), list) for k in ("at", "to", "coaches", "one_of")), r
        assert all(x in stations or classes.group(x) for x in r.get("at", [])), r
        assert all(isinstance(c, str) for c in [r.get("class", ""), *r.get("one_of", [])]), r
    operators = {r["operator"] for r in rules.get("rules", [])}
    assert operators <= {e["operator"] for e in rules.get("examples", [])}, "add an example for each operator"
    for e in rules.get("examples", []):
        sure, possible = classes.find(e["operator"], e["at"], e.get("coaches"), e.get("to", ""), "10:00")
        assert sure == e["class"], e
        assert "one_of" not in e or possible in e["one_of"], e


def test_all_lorries_have_the_same_power():
    """A big lorry has 460 horsepower: art/README.md. The sums must be correct, and agree with the texts."""
    checked = 0
    for subject, entry in artdata.facts().items():
        for f in entry.get("fun", []):
            if not re.search(r"\blorr(y|ies)\b", f["text"]):
                continue
            assert "460" in f["sum"] and "/ 500" not in f["sum"], (subject, f)
            m = re.search(r"([\d,]+)(?: horsepower)? / 460 = (\d+\.\d)", f["sum"])
            if not m:
                continue
            result = float(m[1].replace(",", "")) / 460
            assert abs(result - float(m[2])) <= .051, (subject, f)
            if n := re.search(r"(more power than )?(?:about )?(\d+) (?:big )?lorries", f["text"]):
                assert int(n[2]) < result if n[1] else abs(int(n[2]) - result) <= .55, (subject, f)
            checked += 1
    assert checked > 40


def test_each_operator_and_class_has_one_drawing():
    pairs = [(o, c) for t in artdata.trains().values() for o in t.get("operators", []) for c in t.get("classes", [])]
    assert len(pairs) == len(set(pairs)), sorted(p for p in set(pairs) if pairs.count(p) > 1)
    for d in art.drawings().values():
        assert all(art.key_for(c, o) == d.key for o in d.operators for c in d.classes)


def test_complete_trains():
    for folder, line in artdata.whole().items():
        assert folder in artdata.trains() and set(line) <= {"front", "car", "half", "back", "most", "top", "view", "coach", "least"}, folder
        front, car = line["front"], line.get("car")
        assert front[0] < front[1] and -350 < line["top"] < 200 and (not car or (car[0] < front[1] if line.get("coach") else front[1] <= car[0] + 5) and car[0] < car[1]), folder
        assert car or not ({"half", "most"} & set(line)), folder
    for folder, line in artdata.trains().items():       # without an entry, a blank next car is part of the picture
        assert not line.get("classes") or folder in artdata.whole(), folder


def test_all_folders_belong_to_a_batch():
    assert {p.parent.name for p in artdata.ART_DIR.glob("*/portrait.svg")} == set(artdata.trains())


def test_no_postcode_in_the_batch_files():
    for p in (artdata.ART_DIR / "batches").rglob("*"):
        if p.suffix in (".json", ".md", ".py"):
            assert not re.search(r"\b[A-Z]{1,2}\d[A-Z\d]? \d[A-Z]{2}\b", p.read_text()), p


# ---- the poster ------------------------------------------------------------------

def test_poster_has_every_drawing_and_is_up_to_date():
    on = make_poster.on_poster()
    groups = make_poster.groups_of(on)
    assert sorted(m for _, g in groups for m in g) == sorted(art.all_trains()) and "More" not in dict(groups)
    pages = make_poster.poster_pages("All our trains", groups)
    names = ["", *(f"-{i}" for i in range(2, len(pages) + 1))]
    assert [(artdata.ART_DIR / f"poster-all-trains{n}.svg").read_text() for n in names] == pages, "run make_poster.py"
    special = make_poster.poster_pages(make_poster.SPECIALS, [(None, dict(groups)[make_poster.SPECIALS])])
    assert (artdata.ART_DIR / "poster-specials.svg").read_text() == special[0]


@pytest.mark.parametrize("copies", [3, 4])
def test_poster_with_many_more_drawings(monkeypatch, copies):
    """About 140 and 200 drawings: more pages, nothing lost, nothing outside the page."""
    drawings, lines = dict(make_poster.all_drawings()), dict(artdata.trains())
    lines.pop("plain-train")
    more = {f"{m}--{i}": (m, x) for i in range(copies) for m, x in lines.items()}
    monkeypatch.setattr(make_poster, "all_drawings", lambda: {n: drawings[m] for n, (m, _) in more.items()})
    monkeypatch.setattr(artdata, "trains", lambda: {n: x for n, (_, x) in more.items()})
    monkeypatch.setattr(make_poster, "name_of", lambda m: "Class 999 Long Train Name")
    make_poster.size.cache_clear()
    try:
        scale, pages = make_poster.pages_for(make_poster.groups_of(list(more)))
        assert scale >= make_poster.SMALLEST and 1 < len(pages) <= 1 + len(more) / 40      # a page holds about 45
        rows = [row for page in pages for _, row in page]
        assert sorted(m for row in rows for _, m, _ in row) == sorted(more)
        assert all(make_poster.height(scale, p) <= make_poster.H - make_poster.TOP - make_poster.BOTTOM for p in pages)
        for row in rows:
            x, m, x0 = make_poster.spread(scale, row)[-1]
            assert x + (make_poster.size(m)[1] - x0) * scale <= make_poster.W - make_poster.SIDE + 1
        svgs = make_poster.poster_pages("All our trains", make_poster.groups_of(list(more)))
        assert len(svgs) == len(pages) and all(s.count("<g transform=") for s in svgs)
    finally:
        make_poster.size.cache_clear()


@pytest.mark.parametrize("folder", ["class373-eurostar", "flying-scotsman", "british-pullman", "clan-line"])
def test_a_coach_has_wheels(folder):
    """The coaches that the app adds are cut from the drawing: the cut must have wheels in it."""
    whole = art.whole(folder)
    x0, x1 = whole.car
    body = art.side_view(folder, 1, False)
    left = whole.front[1] - whole.front[0]                  # where the first coach starts
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x1 - x0}" height="12" '
           f'viewBox="{left} 368 {x1 - x0} 12">{body}</svg>')      # just above the rail: only wheels are there
    with Image.open(io.BytesIO(raster.svg_to_png(svg, x1 - x0, 12))) as im:
        alpha = im.convert("RGBA").getchannel("A")
    assert alpha.getbbox()
