"""python3 -m tools.check_facts: check the new and changed facts. How to use it: art/README.md, "Check the facts".

    list                    how many facts are new, changed or old, and what the automatic checks find
    work OUT.txt [--max N]  a work list for a second model, sorted by source page
    record ANSWERS.txt --by NAME [--date YYYY-MM-DD]   save the verdicts, or the answers of the review page
    page OUT.html [--max N] a page for a phone, with only the doubtful facts and Good / Bad buttons

The record is tools/checked_facts.json. Its key is a hash of the fact, so a fact that changes is new again.
Uses no network. It is not in the app.
"""
import argparse
import hashlib
import html
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parents[1]
RECORD = Path(__file__).with_name("checked_facts.json")
VERDICTS = {"ok": "ok", "weak": "weak", "wrong": "wrong", "good": "ok", "bad": "wrong"}
OWNER = "owner"                                             # the answers of the review page: they are final
LONGEST = {"fun": 75, "facts": 80, "place": 80, "general": 90}
AGAIN = 365                                                 # days until a fact that can become old is checked again
DATED = re.compile(r"\b(now|still|new|newest|latest|today|currently|soon|202[4-9]|20[3-9]\d)\b", re.I)
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?")

WORK = """Check each fact against its source page. Do not trust the fact: read the page.
Answer with one line for each fact, and no other text:   id | verdict | reason
  ok     the page says this
  weak   the page says only a part of it, does not say it, or you cannot open the page
  wrong  the page says something different
Give a reason for weak and wrong: a few words, and what the page says. For "first", "only" or "fastest", use a
second source also. A line "sum" is the calculation: check its numbers too. A line "look" is from the automatic checks.
"""


def make(kind: str, subject: str, name: str, fact: dict) -> dict:
    # The text of a train fact ("Built in Derby") is only true for its train. The other facts name their subject.
    key = [subject if kind in ("facts", "fun") else kind, *(fact.get(k, "") for k in ("text", "source", "sum", "compare"))]
    return {**fact, "kind": kind, "subject": subject, "name": name,
            "id": hashlib.sha256(json.dumps(key).encode()).hexdigest()[:12]}


def all_facts(root: Path = ROOT) -> list[dict]:
    """Each fact of the trains, the places and the general list, also if it is there two times."""
    out = []
    for path in sorted(root.glob("art/batches/*/facts.json")):
        for subject, entry in json.loads(path.read_text("utf-8")).items():
            out += [make(kind, subject, entry.get("name", subject), f) for kind in ("facts", "fun") for f in entry.get(kind, [])]
    for entry in json.loads((root / "trainframe/data/places.json").read_text("utf-8")):
        place = ", ".join(entry["places"]) + (f" ({entry['title_has']})" if "title_has" in entry else "")
        out += [make("place", place, place, f) for f in entry["facts"]]
    general = json.loads((root / "trainframe/data/general_facts.json").read_text("utf-8"))
    return out + [make("general", "general", "General fact", {k: v for k, v in f.items() if k != "kind"}) for f in general]


def numbers(text: str) -> list[float]:
    return [float(n.replace(",", "")) for n in NUMBER.findall(text)]


def bad_sums(text: str) -> list[str]:
    """The calculations "a / b = c" and "a x b = c" in a 'sum' that are not correct. The words between are ignored."""
    bad = []
    for part in re.split(r"[.;:] (?=\D)|, ", text):
        steps = part.split("=")
        for left, right in zip(steps, steps[1:]):
            left = re.sub(r"(?<=[\d) ])x(?=[ (\d])", "*", left)
            left = re.sub(r"[^\d.()+*/ -]", "", left.replace(",", "")).strip()
            result = numbers(right)
            if not result or not re.search(r"\d[ )]*[*/+-][ (]*\d", left) or "**" in left:
                continue
            try:
                value = eval(left, {"__builtins__": {}})    # only digits, brackets and + - * / are left
            except (SyntaxError, ArithmeticError, TypeError):
                continue                                    # not a calculation that this can read
            if all(abs(v - result[0]) > max(0.06, abs(v) * 0.02) for v in (value, value / 1000)):    # kilograms to tonnes
                bad.append(f"{part.strip()} (this gives {value:.4g})")
    return bad


def problems(fact: dict) -> list[str]:
    """What the automatic checks find in one fact."""
    out = []
    if not all(re.match(r"https?://[^/\s]+\.\w+", u) for u in fact.get("source", "").split() or [""]):
        out.append("no source page")
    if len(fact["text"]) > LONGEST[fact["kind"]]:
        out.append(f"too long: {len(fact['text'])} characters")
    if "sum" in fact:
        have = numbers(fact["sum"])
        lost = [f"{n:g}" for n in numbers(re.sub(r"\d+ cars", "", fact["text"])) if not any(abs(n - h) < 1 for h in have)]
        if lost:
            out.append(f"number not in the sum: {', '.join(lost)}")
        out += [f"calculation: {s}" for s in bad_sums(fact["sum"])]
    return out


def doubles(facts: list[dict]) -> set[tuple]:
    """(subject, text) of the facts that one train or place has two times."""
    count = Counter(same(f) for f in facts)
    return {k for k, n in count.items() if n > 1}


def same(fact: dict) -> tuple:
    return fact["subject"], " ".join(re.findall(r"\w+", fact["text"].lower()))


def review(facts: list[dict], record: dict, today: date) -> list[dict]:
    """One line for each different fact, with: look (automatic checks), saved (verdict or None), due (check it now)."""
    twice, out = doubles(facts), {}
    for f in facts:
        saved = record.get(f["id"])
        look = problems(f) + (["double"] if same(f) in twice else [])
        old = bool(DATED.search(f["text"]))
        due = not saved or (old and (today - date.fromisoformat(saved["date"])).days > AGAIN)
        before = out.get(f["id"])
        if before:
            before["look"] += [x for x in look if x not in before["look"]]
        else:
            out[f["id"]] = {**f, "look": look, "old": old, "saved": saved, "due": due}
    return list(out.values())


def doubtful(lines: list[dict]) -> list[dict]:
    """The facts for the owner: weak, wrong, or found by the automatic checks and not yet checked by the model.
    Not those that the owner has answered."""
    return [f for f in lines if (f["saved"]["verdict"] != "ok" and f["saved"]["by"] != OWNER if f["saved"] else f["look"])]


def work_list(lines: list[dict], most: int | None = None) -> str:
    due = sorted((f for f in lines if f["due"]), key=lambda f: (f["source"], f["subject"]))[:most]
    out, page = [WORK], None
    for f in due:
        if f["source"] != page:
            page = f["source"]
            out.append(f"\n## {page}")
        out.append(f"{f['id']} | {f['name']} | {f['text']}")
        out += [f"    {k}: {f[k]}" for k in ("sum", "compare") if k in f]
        out += [f"    look: {x}" for x in f["look"] + ["can become old: is it true today?"] * f["old"]]
    return "\n".join(out) + "\n"


def read_answers(text: str, known: set[str], by: str, day: date) -> dict:
    """The lines "id | verdict | reason". One bad line stops all, so that nothing is lost without a message."""
    out = {}
    for line in filter(str.strip, text.splitlines()):
        key, verdict, reason = ([p.strip() for p in line.split("|", 2)] + ["", ""])[:3]
        verdict = VERDICTS.get(verdict.lower())
        if key not in known or not verdict:
            raise ValueError(f"cannot read this line, or the fact changed: {line}")
        if verdict != "ok" and not reason:
            if by != OWNER:
                raise ValueError(f"no reason: {line}")
            reason = "Bad on the review page"
        out[key] = {"verdict": verdict, "by": by, "date": day.isoformat(), **({"reason": reason} if reason else {})}
    return out


def save(record: dict, path: Path = RECORD) -> None:
    """One line for each fact, so that git shows the changes clearly."""
    rows = [f"{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(record.items())]
    path.write_text("{\n" + ",\n".join(rows) + "\n}\n", "utf-8")


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Check the facts</title><style>
body{font:18px sans-serif;max-width:40em;margin:auto;padding:1em;color:#111;background:#fff}
section{border-top:1px solid #999;padding:1em 0}p{margin:.4em 0}small{color:#555}a{overflow-wrap:anywhere}
.text{font-size:1.2em}label{display:inline-block;border:2px solid #777;border-radius:.5em;padding:.7em 1.4em;margin:.3em .4em .3em 0}
label:has(:checked){background:#111;color:#fff}input[type=text],textarea{font:inherit;width:100%;box-sizing:border-box;padding:.5em}
button{font:inherit;padding:.8em 1.4em}</style>
<h1>Check the facts</h1><p>COUNT. Good: keep the fact. Bad: it must change.</p>
ITEMS<section><button id="copy">Copy my answers</button> <span id="said" role="status"></span>
<p><textarea id="out" rows="6" readonly aria-label="My answers"></textarea></p></section>
<script>
const out = document.getElementById("out"), said = document.getElementById("said");
document.getElementById("copy").onclick = async () => {
  out.value = [...document.querySelectorAll("section[data-id]")].map(s => {
    const c = s.querySelector(":checked"), why = s.querySelector("[type=text]").value.replace(/\\s+/g, " ").trim();
    return c ? [s.dataset.id, c.value, why].join(" | ") : "";
  }).filter(Boolean).join("\\n");
  if (!out.value) { said.textContent = "No answers yet"; return; }
  let ok = false;
  try { await navigator.clipboard.writeText(out.value); ok = true; }
  catch { out.select(); ok = document.execCommand("copy"); }
  said.textContent = ok ? "Copied" : "Copy the text below";
};
</script></html>
"""


def review_page(items: list[dict]) -> str:
    e, out = html.escape, []
    for f in items:
        why = [f"{f['saved']['verdict']}: {f['saved'].get('reason', '')}"] if f["saved"] else []
        links = " ".join(f'<a href="{e(u)}" rel="noreferrer">source</a>' for u in f["source"].split() if re.match("https?://", u))
        out.append(
            f'<section data-id="{f["id"]}"><small>{e(f["name"])}</small><p class="text">{e(f["text"])}</p>'
            + (f'<p><small>{e(f["sum"])}</small></p>' if "sum" in f else "")
            + "".join(f"<p>{e(x)}</p>" for x in why + f["look"]) + f"<p>{links}</p>"
            + "".join(f'<label><input type="radio" name="{f["id"]}" value="{v.lower()}"> {v}</label>' for v in ("Good", "Bad"))
            + '<input type="text" placeholder="What is wrong?" aria-label="What is wrong?"></section>\n')
    return PAGE.replace("COUNT", f"Doubtful facts: {len(items)}", 1).replace("ITEMS", "".join(out), 1)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="check_facts")
    sub = ap.add_subparsers(dest="do", required=True)
    sub.add_parser("list")
    for name, most in (("work", None), ("page", 20)):
        p = sub.add_parser(name)
        p.add_argument("out", type=Path)
        p.add_argument("--max", type=int, default=most)
    p = sub.add_parser("record")
    p.add_argument("answers", type=Path)
    p.add_argument("--by", required=True, help=f'the model, or "{OWNER}" for the answers of the review page')
    p.add_argument("--date", type=date.fromisoformat, default=date.today())
    a = ap.parse_args(argv)

    record = json.loads(RECORD.read_text("utf-8"))
    lines = review(all_facts(), record, date.today())
    if a.do == "record":
        try:
            new = read_answers(a.answers.read_text("utf-8"), {f["id"] for f in lines}, a.by, a.date)
        except ValueError as error:
            sys.exit(f"Nothing saved: {error}")
        save({**record, **new})
        print(f"Saved: {len(new)}")
    elif a.do == "work":
        a.out.write_text(work_list(lines, a.max), "utf-8")
    elif a.do == "page":
        a.out.write_text(review_page(doubtful(lines)[:a.max]), "utf-8")
    else:
        saved = Counter(f["saved"]["verdict"] for f in lines if f["saved"])
        print(f"Different facts: {len(lines)}. Not checked, changed or old: {sum(f['due'] for f in lines)}. "
              + ", ".join(f"{v}: {saved[v]}" for v in ("ok", "weak", "wrong"))
              + f". Can become old: {sum(f['old'] for f in lines)}. For the owner: {len(doubtful(lines))}.")
        for f in lines:
            for x in f["look"]:
                print(f"{f['id']} | {f['name']} | {f['text']} | {x}")
            if f["saved"] and f["saved"]["verdict"] != "ok":
                print(f"{f['id']} | {f['name']} | {f['text']} | {f['saved']['verdict']}: {f['saved'].get('reason', '')}")


if __name__ == "__main__":
    main()
