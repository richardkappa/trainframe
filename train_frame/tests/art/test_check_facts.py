"""The tool that lists, checks and records the facts (tools/check_facts.py)."""
import json
import re
from datetime import date

import pytest

from tools import check_facts as c

DAY = date(2027, 1, 10)
URL = "https://example.org/page"


def fact(text="It has 4 doors.", kind="fun", subject="999", **more):
    return c.make(kind, subject, "Class 999", {"text": text, "source": URL} | more)


def saved(verdict="ok", by="model", day="2027-01-01", **more):
    return {"verdict": verdict, "by": by, "date": day, **more}


def test_a_changed_fact_is_new_again():
    a = fact()
    assert a["id"] == fact()["id"]
    others = [fact("It has 5 doors."), fact(sum="2 + 2 = 4"), fact(subject="998"), fact(source=URL + "2")]
    assert len({a["id"], *(f["id"] for f in others)}) == 5
    assert [f["due"] for f in c.review([a, others[0]], {a["id"]: saved()}, DAY)] == [False, True]


def test_only_a_fact_that_can_become_old_is_checked_again():
    a, b = fact("It is still in use."), fact("It is blue.")
    lines = c.review([a, b], {f["id"]: saved(day="2025-01-01") for f in (a, b)}, DAY)
    assert [f["due"] for f in lines] == [True, False]


@pytest.mark.parametrize("bad, words", [
    (fact(source=""), "no source page"), (fact("a" * 76), "too long"),
    (fact("About 9 buses long.", sum="70 metres / 11.23 = 6.2."), "number not in the sum: 9"),
    (fact("About 7 buses long.", sum="70 metres / 11.23 = 7.2."), "calculation"),
    (fact("About 3 whales.", sum="3 x 24 = 82 metres / 25 = 3.3."), "calculation")])
def test_automatic_checks_find(bad, words):
    assert any(words in p for p in c.problems(bad))


@pytest.mark.parametrize("text, total", [
    ("About 12 trips.", "5,811,605 miles / (2 x 238,900 miles) = 12.2."), ("3 hippos", "6,000 litres x 0.84 kilograms = 5.0 tonnes / 1.5 = 3.4."),
    ("With 5 cars, about 18 buses.", "204.73 metres / 11.23 = 18.2. A bus is 11.23 metres long.")])
def test_automatic_checks_accept(text, total):
    assert not c.problems(fact(text, sum=total))


def test_a_double_is_found_only_in_one_train():
    lines = c.review([fact(), fact(kind="facts"), fact(subject="998")], {}, DAY)
    assert [f["look"] for f in lines] == [["double"], []]          # the two doubles have the same hash: one line


def test_the_page_shows_a_fact_that_only_the_automatic_checks_found():
    lines = c.review([fact("About 9 buses.", sum="70 / 10 = 7.")], {}, DAY)
    assert "number not in the sum: 9" in c.review_page(c.doubtful(lines))


def test_from_the_work_list_to_the_answers_of_the_owner():
    facts = [fact("It is blue."), fact("It is red."), fact("It is <b>green</b>.")]
    ids = [f["id"] for f in facts]
    work = c.work_list(c.review(facts, {}, DAY))
    assert all(i in work for i in ids) and work.count(f"## {URL}") == 1
    record = c.read_answers(f"{ids[0]} | ok |\n{ids[1]} | weak | not on the page\n{ids[2]} | wrong | it is pink\n", set(ids), "model", DAY)
    lines = c.review(facts, record, DAY)
    assert [f["id"] for f in c.doubtful(lines)] == ids[1:] and ids[0] not in c.work_list(lines)
    page = c.review_page(c.doubtful(lines))
    assert "it is pink" in page and "<b>green" not in page and page.count("<section data-id") == 2
    assert not re.search(r"<link|<img|<iframe|@import|url\(|fetch\(|<script[^>]", page)     # no other files, no network
    record |= c.read_answers(f"{ids[1]} | good | \n{ids[2]} | bad | ", set(ids), c.OWNER, DAY)
    assert not c.doubtful(c.review(facts, record, DAY)) and record[ids[2]]["verdict"] == "wrong"


@pytest.mark.parametrize("line", ["0000 | ok |", "ID | perhaps |", "ID | wrong |", "ID"])
def test_an_answer_that_is_not_clear_is_refused(line):
    key = fact()["id"]
    with pytest.raises(ValueError):
        c.read_answers(line.replace("ID", key), {key}, "model", DAY)


def test_the_record_in_the_project(tmp_path):
    text = c.RECORD.read_text("utf-8")
    record = json.loads(text)
    assert all(r["verdict"] in ("ok", "weak", "wrong") and r["by"] and date.fromisoformat(r["date"]) for r in record.values())
    c.save(record, tmp_path / "x.json")
    assert (tmp_path / "x.json").read_text("utf-8") == text
    assert len(c.all_facts()) > 4000
