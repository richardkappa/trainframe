import pytest

from trainframe.categories import CATEGORIES, category
from trainframe.render import art, scene
from trainframe.settings import AppSettings, SettingsError, merge


@pytest.mark.parametrize("folder,kind", [
    ("class377-southern", "local"), ("class390-avanti", "highspeed"), ("class374-eurostar", "international"),
    ("bakerloo-1972", "underground"), ("jubilee-1996", "underground"), ("dlr-b23", "trams"), ("tram-cr4000", "trams"),
    ("class92-caledonian-sleeper", "sleeper"), ("tornado", "steam"), ("freight-class66", "freight"), ("tamper", "work"),
    ("bus-routemaster", "bus"), ("tram-manchester-m5000", "trams"), ("glasgow-subway", "trams"), ("class555-tyne-wear", "trams"),
    ("class3000-ni-railways", "local"), ("enterprise-201", "international")])
def test_category(folder, kind):
    assert folder in art.all_trains() and category(folder) == kind


def test_every_drawing_has_a_category_and_the_box_uses_the_selection():
    assert {category(f) for f in art.all_trains()} <= set(CATEGORIES)
    fact = lambda subject, place, operator="": ("Name", "A fact.", "key")
    for wanted in (["freight"], ["work"], ["international"]):
        for slot in map(str, range(20)):
            found = scene._train_fact(slot, 1, set(), lambda key: None, fact, wanted)
            assert category(found.art) == wanted[0]


def test_setting():
    assert "bus" not in AppSettings().random_kinds
    assert merge(AppSettings(), {"random_kinds": ["work", "freight"]}).random_kinds == ["freight", "work"]
    for bad in ([], ["x"], "work"):
        with pytest.raises(SettingsError):
            merge(AppSettings(), {"random_kinds": bad})


def test_selected_stations_have_names_before_the_first_picture(tmp_path):
    from trainframe.service import Service
    from trainframe.settings import Store
    store = Store(tmp_path)
    store._value = merge(store.get(), {"stations": ["KGX"]})
    assert Service(store).station_names()["KGX"] == "London King's Cross"


def test_trains_of_the_world_are_only_in_the_fact_box():
    """They are international trains with two sets of facts. No departure and no special train can use them."""
    from trainframe import artdata, specials
    world = {f for f, line in artdata.trains().items() if line["batch"] == "11-world"}
    assert world and world <= set(art.all_trains())
    abroad = world - {"great-orme-tramway"}           # in Wales: it is in the type "Trams and DLR"
    assert all(category(f) == "international" for f in abroad) and category("great-orme-tramway") == "trams"
    assert all(artdata.facts()[f]["facts"] and artdata.facts()[f]["fun"] and art.whole(f) for f in world)
    assert not world & {d.folder for d in art.drawings().values()} and not world & set(specials.names().values())
    assert not artdata.read("11-world", "rules")
    fact = lambda subject, place, operator="": ("Name", "A fact.", "key")
    shown = {scene._train_fact(str(i), 1, set(), lambda key: None, fact, ["international"]).art for i in range(400)}
    assert abroad <= shown
