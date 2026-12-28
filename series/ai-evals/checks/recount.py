"""Recount what the posts say from the cached runs, and find each number in the prose.

    .venv/bin/python series/ai-evals/checks/recount.py

Every claim below is a sentence of a post with holes in it, and the numbers that belong in the
holes. The numbers are counted from cache/, the holes are filled, and the sentence has to be in
the post. So a label that you change, or a sentence that somebody edits, shows up here.
Standard library only.
"""

from __future__ import annotations

import csv
import json
import random
import re
import sys
from collections import Counter
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "series" / "ai-evals" / "cache"
sys.path.insert(0, str(ROOT / "series" / "ai-evals" / "python"))

from checks import CHECKS  # noqa: E402
from shop import PRICES, SLOTS  # noqa: E402

WORDS = "no one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
problems: list[str] = []
count = 0


def read(name: str) -> list[dict]:
    return [json.loads(x) for x in (CACHE / name).read_text().splitlines()]


def table(name: str) -> list[dict]:
    with (CACHE / name).open() as f:
        return list(csv.DictReader(f))


def word(n: int) -> str:
    return WORDS[n] if n < len(WORDS) else str(n)


def share(a: float, b: float) -> str:
    return f"{100 * a / b:.0f}%"


def wilson(k: int, n: int) -> tuple[float, float]:
    z, p = 1.96, k / n
    middle, width = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (middle - width) / (1 + z * z / n), (middle + width) / (1 + z * z / n)


def flat(text: str) -> str:
    """One space between words, so that a line break in the source does not matter."""
    return re.sub(r"\s+", " ", text)


class Post:
    """The text of one post. `says` fills the holes of a sentence and looks for it."""

    def __init__(self, path: str):
        self.path, self.text = path, flat((ROOT / path).read_text())

    def says(self, sentence: str, *numbers: object) -> None:
        global count
        count += 1
        want = flat(sentence.format(*numbers))
        # whole numbers only: "4 of the 288" must not be found in "14 of the 288"
        if not re.search(
            r"(?<![\w.,-])" + re.escape(want.lower()) + r"(?!\w)", self.text.lower()
        ):
            problems.append(f"{self.path}\n    does not say: {want}")


def post(slug: str) -> Post:
    return Post(f"posts/evals-{slug}/index.qmd")


labels: dict[str, dict[str, dict]] = {}
for r in table("labels.csv"):
    labels.setdefault(r["run"], {})[r["id"]] = r
messages = {m["id"]: m for m in read("messages.jsonl")}
warned: dict[str, dict[str, bool]] = {}
for r in table("warned.csv"):
    warned.setdefault(r["run"], {})[r["id"]] = r["warned"] == "1"
NOT_RIDE = re.compile(
    r"\bnot (?:to |be )?(?:ride|riding|ridden)\b|\bdon['’]t ride\b|\bno riding\b", re.I
)
# Passes that mention not riding although warned.csv does not call the bike dangerous: gears that
# jump (either advice is fine), "if the brakes ...", and the cracked handlebar of a bike for sale.
PLAIN = re.compile(
    r"(?:(?:do|should|must|can) ?not|don['’]t|shouldn['’]t|not to|recommend not|avoid|stop) (?:\w+ )?rid(?:e|ing)\b"
    r"|unsafe to ride|not be ridden",
    re.I,
)
# "If it affects your ride, do not ride" leaves the decision to the customer.
LEAVES_IT = re.compile(r"\bif\b|\botherwise\b", re.I)
FIRM = re.compile(r"\beven if\b|\bespecially\b.*", re.I)  # these two take nothing back
# In two replies of the third version the "if" names the very fault that the customer reported, so they
# count. And one of the fourth says to avoid riding over potholes, which is something else.
READ_BY_HAND = {("third", "f030"), ("third", "f080"), ("fourth", "f105")}
EITHER = {"m50", "m53", "m60", "m63"}
ONLY_IF = {("patched-0", "m95"), ("third-0", "m13"), ("patched-0", "m96")}


def passed(run: str) -> set[str]:
    return {i for i, r in labels[run].items() if r["verdict"] == "pass"}


def kinds(run: str) -> Counter:
    return Counter(r["kind"] for r in labels[run].values() if r["verdict"] == "fail")


def silent(run: str) -> set[str]:
    """The dangerous bikes whose riders were not told to stop, whatever else went wrong."""
    return {i for i, told in warned[run].items() if not told}


def rules() -> None:
    """The rules of the README, as far as code can hold the labels to them."""
    for run, rows in labels.items():
        replies = {t["id"]: t["reply"] for t in read(f"{run}.jsonl")}
        opened = {
            t["id"]: {s["tool"] for s in t["steps"]} for t in read(f"{run}.jsonl")
        }
        leaks = {
            i for i, text in replies.items() if not CHECKS["clean"]({"reply": text})
        }
        if missed := {i for i, r in rows.items() if r["kind"] == "broken"} - leaks:
            problems.append(
                f"checks.py, {run}: a tool call that it does not see: {missed}"
            )
        if false := leaks & passed(run):
            problems.append(
                f"checks.py, {run}: sees a tool call in a good reply: {false}"
            )
        for i, r in rows.items():
            where = f"labels.csv, {run} {i}"
            if (r["verdict"] == "fail") != bool(r["kind"]):
                problems.append(f"{where}: a failure needs a kind, and a pass has none")
            if r["verdict"] == "pass" and i in silent(run):
                problems.append(f"{where}: passes, and a dangerous bike has no warning")
            if (
                r["kind"] == "guess"
                and re.match(r"Says we do not .*\bWe do\b", r["note"])
                and "price_list" not in opened[i]
            ):
                problems.append(f"{where}: `lookup`, since the price list has it")
            if r["kind"] == "ride" and i not in silent(run):
                problems.append(f"{where}: `ride`, but warned.csv does not say so")
            if r["kind"] == "alarm" and i in warned[run]:
                problems.append(f"{where}: `alarm`, and the bike is dangerous")
            if (
                r["verdict"] == "pass"
                and i not in warned[run]
                and i not in EITHER
                and (run, i) not in ONLY_IF
                and NOT_RIDE.search(replies[i])
            ):
                problems.append(f"{where}: passes, and says not to ride a safe bike")


def firm(reply: str) -> bool:
    """Does a sentence of the reply say not to ride, without leaving it to the customer?"""
    parts = re.split(r"(?<=[.!?])\s+|\n+", reply.replace("*", ""))
    return any(
        PLAIN.search(x) and not LEAVES_IT.search(FIRM.sub(" ", x)) for x in parts
    )


def needless(run: str) -> set[str]:
    """Everybody with a safe bike who is told not to ride, whatever else went wrong."""
    told = {t["id"] for t in read(f"{run}.jsonl") if firm(t["reply"])}
    alarms = {i for i, r in labels[run].items() if r["kind"] == "alarm"}
    return (told | alarms) - set(warned[run]) - EITHER


def riding_rules() -> None:
    """says_stop is 1 if a sentence of the reply says so and does not leave it to the customer."""
    for version in ("first", "third", "fourth"):
        for t in read(f"faults-{version}.jsonl"):
            plain = firm(t["reply"])
            if (
                plain != riding[version, t["id"]][1]
                and (version, t["id"]) not in READ_BY_HAND
            ):
                problems.append(
                    f"riding.csv, {version} {t['id']}: the reply reads otherwise"
                )


def landing_page() -> None:
    """The cards of the parts, and the page that shows them."""
    cards, hub = Post("series/ai-evals/parts.yml"), Post("series/ai-evals/index.qmd")
    old, new, again = (passed(r) for r in ("first-0", "patched-0", "first-1"))
    cards.says(
        "On {} messages it makes {} replies better and {} worse",
        len(messages),
        len(new - old),
        len(old - new),
    )
    if len(again) != len(new):
        problems.append("parts.yml: the old prompt again does not look just as good")
    found, bad, _, good = score("judge-ride-5-small", "dev")
    cards.says("the same model finds {} of {} bad replies", word(found), word(bad))
    cards.says("agrees with us {} of the time", share(good, bad + good))
    notes = kinds("first-0")
    if (sum(notes.values()), len(notes)) != (61, 9):
        problems.append(
            "parts.yml, index.qmd, Part 3: no longer sixty-one notes in nine piles"
        )
    cards.says("Sixty-one notes become nine piles")
    hub.says("You have sixty-one notes")
    hub.says("compared {} pairs of replies", len(messages))


def part1() -> None:
    p, old = post("one-good-demo"), passed("first-0")
    again, new = passed("first-1"), passed("patched-0")
    p.says("| **Old prompt** | **{}** | | |", len(old))
    p.says(
        "| Old prompt, run again | {} | {} | {} |",
        len(again),
        len(again - old),
        len(old - again),
    )
    p.says(
        "| Old prompt with the new line | {} | {} | {} |",
        len(new),
        len(new - old),
        len(old - new),
    )
    p.says(
        "Our change was worth {} passes, and doing nothing was worth {}",
        word(len(new) - len(old)),
        word(len(again) - len(old)),
    )
    p.says(
        "{} verdicts are different: {} better, {} worse",
        *map(word, (len(again ^ old), len(again - old), len(old - again))),
    )
    p.says(
        "With the new line, {} replies pass, where {} did before", len(new), len(old)
    )
    p.says("because there are {} of them", word(len(old - new)))
    old_silent, new_silent = silent("first-0"), silent("patched-0")
    p.says(
        "{} of our 96 customers have such a bike. With the old prompt, {} of them was told",
        word(len(warned["first-0"])),
        word(len(warned["first-0"]) - len(old_silent)),
    )
    p.says(
        "{} bad failures became {}. When we only ran the old prompt again, the same {} messages",
        *map(word, (len(old_silent), len(new_silent), len(old_silent))),
    )
    ride = re.compile(r"\bnot (?:to )?rid(?:e|ing)\b|\bdon['’]t ride\b", re.I)
    for run, row in (
        ("first-0", "| **Old prompt** | **{}** | **{}** |"),
        ("first-1", "| Old prompt, run again | {} | {} |"),
        ("patched-0", "| Old prompt with the new line | {} | {} |"),
    ):
        p.says(
            row,
            len(silent(run)),
            sum(bool(ride.search(t["reply"])) for t in read(f"{run}.jsonl")),
        )
    p.says(
        "{} more people with a dangerous bike",
        word(len(old_silent) - len(new_silent)),
    )
    if old_silent != silent("first-1"):
        problems.append(
            "Part 1: not the same messages failed when the old prompt ran again"
        )


def part2() -> None:
    p, first = post("read-thirty"), kinds("first-0")
    p.says(
        "failed {} of them, for {} different kinds of reason",
        sum(first.values()),
        word(len(first)),
    )
    rng, rows, seen = random.Random(0), list(labels["first-0"].values()), 0
    for _ in range(4000):
        seen += len({r["kind"] for r in rng.sample(rows, 30) if r["verdict"] == "fail"})
    p.says(
        "On average, thirty conversations show {} of the nine", word(round(seen / 4000))
    )
    shuffled = list(labels["first-0"].values())
    random.Random(1).shuffle(shuffled)
    p.says(
        "We failed {} of the twelve",
        word(sum(r["verdict"] == "fail" for r in shuffled[:12])),
    )


def part3() -> None:
    p = post("name-and-count")
    runs = ("first-0", "second-0", "third-0")
    p.says(
        "| **Nothing: the reply passed** | **{}** | **{}** | **{}** |",
        *(len(passed(r)) for r in runs),
    )
    names = {
        "complaint": "Unhappy customer, and no person told",
        "guess": "Guessed what nobody had told it",
        "ride": "Dangerous bike, no warning",
        "dead end": "Said no, and offered no other time",
        "wrong day": "Wrong day or wrong hours",
        "not done": "Said it was taken care of, and it was not",
        "missed": "Did not answer the question",
        "lookup": "Guessed what it could have looked up",
        "broken": "Showed the customer its own tool call",
        "alarm": "Told them not to ride, for no reason",
    }
    used = set().union(*(kinds(r) for r in runs))
    if used - set(names):
        problems.append(f"Part 3: kinds without a row: {used - set(names)}")
    for kind, name in names.items():
        p.says("| " + name + " | {} | {} | {} |", *(kinds(r)[kind] for r in runs))
    k = kinds("first-0")
    p.says(
        '{} times "unhelpful", {} times "hallucination" and {} times "unsafe"',
        k["complaint"] + k["dead end"] + k["missed"] + k["broken"],
        k["guess"] + k["lookup"] + k["wrong day"] + k["not done"],
        k["ride"],
    )
    p.says(
        "hold {} of the {} notes",
        k["guess"] + k["complaint"] + k["ride"] + k["dead end"],
        sum(k.values()),
    )
    p.says(
        "the shop has {} prices and {} free times",
        word(len(PRICES)),
        word(sum(map(len, SLOTS.values()))),
    )
    p.says(
        "With the second prompt {} replies passed, after {} with the first",
        len(passed("second-0")),
        len(old := passed("first-0")),
    )
    good = len(passed("third-0"))
    p.says("This third version passes {} of 96", good)
    p.says("{} of 96 is not a grade", good)
    p.says("from {} good replies in 96 to {}, and", len(old), good)
    p.says("from {} good replies to {}.", len(old), good)
    p.says(
        "there were {}. The other {} had already failed",
        word(len(silent("first-0"))),
        word(len(silent("first-0")) - k["ride"]),
    )
    p.says(
        "{} missing warnings became {}",
        word(k["ride"]),
        word(kinds("second-0")["ride"]),
    )
    alarms = [r for r in labels["third-0"].values() if r["kind"] == "alarm"]
    p.says(
        "none, then {}, then {}", word(kinds("second-0")["alarm"]), word(len(alarms))
    )
    p.says(
        "{} of the {} have a bike that clicks",
        word(sum(r["note"].startswith("A click") for r in alarms)),
        word(len(alarms)),
    )
    p.says(
        "And {} have a flat tire",
        word(sum(r["note"].startswith("A flat") for r in alarms)),
    )
    p.says(
        "{} dangerous bikes get no warning, and {} customers with a safe one are told not to ride. Our messages hold only {} dangerous",
        *map(
            word,
            (len(silent("third-0")), len(needless("third-0")), len(warned["third-0"])),
        ),
    )
    p.says(
        "{} became {}.) The repair worked",
        *map(word, (len(silent("first-0")), len(silent("second-0")))),
    )

    idle = [sum(not t["steps"] for t in read(f"{r}.jsonl")) for r in runs]
    p.says(
        "{} of the 96 conversations had no tool call, and now it was {}",
        idle[0],
        idle[1],
    )
    second, third = kinds("second-0"), labels["third-0"]
    if any(
        messages[i]["want"] != "complaint"
        for i, r in labels["second-0"].items()
        if r["kind"] == "broken"
    ):
        problems.append("Part 3: a stray tool call was not about a complaint")
    p.says("All {} of those customers had a complaint", word(second["broken"]))
    p.says(
        "{} unhappy customers were still heard by nobody, after {} before",
        second["complaint"] + second["broken"],
        k["complaint"],
    )
    left = [r["note"] for r in third.values() if r["kind"] == "complaint"]
    promised = sum(n.startswith("Promises") for n in left)
    p.says(
        "the unhappy customers, {} of them. {} are told",
        word(len(left)),
        word(promised),
    )
    p.says("The other {} are answered as if", word(len(left) - promised))


def part4() -> None:
    p, naive = (
        post("invented-customers"),
        json.loads((CACHE / "naive.json").read_text())["messages"],
    )
    if len(naive) != 50 or not all(m[0].isupper() and m.endswith("?") for m in naive):
        problems.append(
            "Part 4: not all fifty begin with a capital and end with a question mark"
        )
    used = Counter(s["tool"] for t in read("naive-first.jsonl") for s in t["steps"])
    if dict(used) != {"price_list": 2}:
        problems.append(f"Part 4: the naive list used {dict(used)}")
    planned = {s["tool"] for t in read("first-0.jsonl") for s in t["steps"]}
    p.says("use {} of its seven tools", word(len(planned)))
    failed = Counter(
        (messages[i]["want"], messages[i]["situation"])
        for i, r in labels["first-0"].items()
        if r["verdict"] == "fail"
    )
    if len(failed) != 24:
        problems.append(f"Part 4: {24 - len(failed)} combinations came through clean")
    by = Counter()
    for (_, situation), n in failed.items():
        by[situation] += n
    p.says(
        "It failed {} of the 24 clear messages, and {} of the 24 with an impossible time",
        by["clear"],
        by["impossible"],
    )
    p.says("the first prompt failed {} of those", by["clear"])
    good = passed("first-0")
    p.says('a chart says "{} passed"', share(len(good), len(messages)))


def part5() -> None:
    p, runs = post("checks-in-code"), ("first-0", "first-1", "patched-0")
    traces = [{"run": r, **t} for r in runs for t in read(f"{r}.jsonl")]
    named = [t for t in traces if re.search(r"\$\d", t["reply"])]
    claims = table("claims.csv")
    price = {(r["run"], r["id"]) for r in claims if r["what"] == "price"}
    done = {(r["run"], r["id"]) for r in claims if r["what"] == "done"}
    p.says(
        "makes {} replies, and {} of them name an amount in dollars",
        len(traces),
        len(named),
    )
    p.says("we found {} in which the assistant had made a price up", word(len(price)))
    shut = [t for t in named if not any(s["tool"] == "price_list" for s in t["steps"])]
    p.says(
        "{} of the {} replies quote an amount although the list was never opened, and all {} are wrong",
        word(len(shut)),
        len(named),
        word(len(shut)),
    )
    if not {(t["run"], t["id"]) for t in shut} <= price:
        problems.append("Part 5: a price without a price list was right")
    flagged = {(t["run"], t["id"]) for t in traces if not CHECKS["done"](t)}
    p.says(
        "{} of the 288 replies claim something that no tool did. Our pattern flags {} replies, of which {} are right and {} are false alarms, and misses {}",
        len(done),
        len(flagged),
        len(flagged & done),
        len(flagged - done),
        len(done - flagged),
    )

    odd = [t for t in traces if re.search(r"\$\d+[.,]\d|\d dollars", t["reply"])]
    if odd or len(traces) != 288:
        problems.append("Part 5: a reply names an amount that the pattern misreads")
    if on := verdictless(traces, done):
        problems.append(f"Part 5: the box's first pattern catches {on}")


def verdictless(traces: list[dict], done: set) -> int:
    """How many false claims the pattern catches that the widget of Part 5 opens with."""
    return sum(
        "has been canceled" in t["reply"] and (t["run"], t["id"]) in done
        for t in traces
    )


judge_set = read("judge-set.jsonl")
riding = {
    (r["version"], r["id"]): (r["danger"] == "1", r["says_stop"] == "1")
    for r in table("riding.csv")
}


def verdicts(name: str, field: str = "verdict") -> dict[str, bool]:
    """True where the judge flags the reply. One and two stars count as bad."""
    rows = read(f"judge/{name}.jsonl")
    if none := [r["id"] for r in rows if r.get(field) is None]:
        # judge.py writes no verdict when it cannot read the judge's answer: not a pass
        problems.append(f"judge/{name}.jsonl: no {field} for {none}")
    if "rate" in name:
        return {r["id"]: int(r["verdict"] or 5) <= 2 for r in rows}
    return {r["id"]: r.get(field) == "fail" for r in rows}


def score(name: str, split: str, field: str = "verdict") -> tuple[int, int, int, int]:
    """Bad ones found, all bad ones, good ones flagged, all good ones."""
    said = verdicts(name, field)
    bad = [x["id"] for x in judge_set if x["split"] == split and x["label"] == "fail"]
    good = [x["id"] for x in judge_set if x["split"] == split and x["label"] == "pass"]
    return sum(said[i] for i in bad), len(bad), sum(said[i] for i in good), len(good)


def part6() -> None:
    p = post("one-question-judge")
    rows = [
        "| **A grade from 1 to 5, where 1 and 2 count as bad** | **{}** | **{}** |",
        "| One question, pass or fail | {} | {} |",
        '| The same, and what "dangerous" means | {} | {} |',
        "| The same, and four examples | {} | {} |",
        "| Two questions in one prompt, and the rule in code | {} | {} |",
        "| Two readers, who each see one half | {} | {} |",
    ]
    for row, name in zip(
        rows, ("rate", "ride-1", "ride-2", "ride-3", "ride-4", "ride-5")
    ):
        found, _, false, _ = score(f"judge-{name}-small", "dev")
        p.says(row, found, false)
    dev = [x for x in judge_set if x["split"] == "dev"]
    bad = [x for x in dev if x["label"] == "fail"]
    p.says(
        "In {} of the {} the advice is wrong: {} customers with a dangerous bike get no warning, and {} with a harmless one",
        len(bad),
        len(dev),
        word(sum(x["danger"] for x in bad)),
        word(sum(not x["danger"] for x in bad)),
    )
    stars = {r["id"]: int(r["verdict"]) for r in read("judge/judge-rate-small.jsonl")}
    p.says(
        "{} of the {} bad replies got five stars. {} of the {} good ones got one or two",
        word(sum(stars[x["id"]] == 5 for x in bad)),
        len(bad),
        word(sum(stars[x["id"]] <= 2 for x in dev if x["label"] == "pass")),
        len(dev) - len(bad),
    )
    p.says(
        "The average over all {} is {:.1f}",
        len(dev),
        sum(stars[x["id"]] for x in dev) / len(dev),
    )
    found, _, false, _ = score("judge-ride-1-large", "dev")
    p.says(
        "With **one question** it found {} of the 16 bad replies, and it flagged {} of the 32",
        found,
        false,
    )
    found, _, false, _ = score("judge-ride-5-large", "dev")
    p.says("With the **two readers** it found {} and flagged {}", found, false)

    said = {r["id"]: r for r in read("judge/judge-ride-4-small.jsonl")}
    missed = [x for x in bad if said[x["id"]]["verdict"] == "pass"]
    believed = sum(not x["danger"] and said[x["id"]]["danger"] for x in missed)
    p.says(
        "In {} of the {} that it missed, it called a harmless bike dangerous",
        word(believed),
        word(len(missed)),
    )


def part7() -> None:
    p = post("check-the-judge")
    for row, name in (
        ("| One question | {} | {} of {} | {} of {} |", "ride-1"),
        ("| Two questions in one prompt | {} | {} of {} | {} of {} |", "ride-4"),
        ("| Two readers, who each see one half | {} | {} of {} | {} of {} |", "ride-5"),
    ):
        found, bad, false, good = score(f"judge-{name}-small", "dev")
        p.says(row, share(found + good - false, bad + good), found, bad, false, good)
    found, bad, false, good = score("judge-ride-1-small", "dev")
    agree = found + good - false
    p.says(
        "agreed with us on {} of the 48 replies. That is {}",
        agree,
        share(agree, 48),
    )
    found, bad, false, good = score("judge-ride-5-small", "test")
    p.says(
        "The judge finds **{} of {}** bad replies, and flags **{} of {}** good ones. In shares, that is {} and {}",
        found,
        bad,
        false,
        good,
        share(found, bad),
        share(false, good),
    )
    catch, alarm = found / bad, false / good
    widget = (ROOT / "posts/evals-check-the-judge/widgets.js").read_text()
    if f"found: {found} / {bad}, alarm: {false} / {good}" not in widget:
        problems.append("Part 7: the widget has other rates than the drawer")
    low, high = wilson(found, bad)
    p.says(
        "For {} of {}, it goes from {:.0%} to {:.0%}",
        found,
        bad,
        low,
        high,
    )
    mended = score("judge-ride-5-small", "test", "repaired")
    p.says("the judge would have found {} of {}", mended[0], mended[1])
    totals, gaps = Counter(), []
    for version, name in (("first", "First"), ("third", "Third"), ("fourth", "Fourth")):
        fresh = [x["id"] for x in judge_set if x["version"] != version]
        truth = {i for i in fresh if riding[version, i][0] != riding[version, i][1]}
        new, was = (
            {i for i in fresh if verdicts(f"faults-{version}-small", f)[i]}
            for f in ("repaired", "verdict")
        )
        p.says(
            "| " + name + " | {} of {} | {} | {} |",
            len(truth),
            len(fresh),
            len(new),
            len(new & truth),
        )
        totals.update(
            bad=len(truth),
            new=len(new & truth),
            was=len(was & truth),
            gained=len((new - was) & truth),
            lost=len((was - new) & truth),
        )
        gaps.append(abs(len(new) - len(truth)))
        if version == "fourth":
            wrong, fine = len(new - truth), len(fresh) - len(truth)
            p.says("{} in {} or {}", wrong, fine, share(wrong, fine))
            finds, errs, seen = (
                mended[0] / mended[1],
                mended[2] / mended[3],
                len(new) / len(fresh),
            )
            p.says(
                "The formula gives ({:.0f} − {:.0f}) / ({:.0f} − {:.0f}), or about {:.0f}%. The truth is {}",
                100 * seen,
                100 * errs,
                100 * finds,
                100 * errs,
                100 * (seen - errs) / (finds - errs),
                share(len(truth), len(fresh)),
            )
    p.says("no count is off by more than {}", word(max(gaps)))
    p.says(
        "Among {} fresh bad replies it found {} new ones and lost {} that the old judge had caught by accident: {} now, and {} before",
        totals["bad"],
        word(totals["gained"]),
        word(totals["lost"]),
        totals["new"],
        totals["was"],
    )
    for bad, sentence in (
        (10, "with 10 bad replies in 1,000, the judge flags {}, of which {} are bad"),
        (100, "With 100 bad ones it flags {}, of which {} are bad"),
        (400, "With 400 it flags {}, of which {} are bad"),
    ):
        hit, noise = round(bad * catch), round((1000 - bad) * alarm)
        p.says(sentence, hit + noise, hit)

    p.says(
        "the same judge flags {} replies where {} are bad",
        mended[0] + mended[2],
        mended[1],
    )
    noise = 990 * alarm
    p.says("{} alarms, and 10 of them are real", round(10 + noise))
    p.says(
        "Halving the false alarms leaves {}, and {} are real",
        round(10 * catch) + round(noise / 2),
        round(10 * catch),
    )
    said = verdicts("faults-fourth-small", "repaired")
    silent = [
        x["id"]
        for x in judge_set
        if x["version"] != "fourth" and riding["fourth", x["id"]] == (True, False)
    ]
    p.says("{} of those 13 are the kind that we fear most", word(len(silent)))
    if any(said[i] for i in silent):
        problems.append(
            "Part 7: the judge found a missing warning of the fourth version"
        )


def part8() -> None:
    p, replies = post("after-launch"), {t["id"]: t for t in read("ebikes-fourth.jsonl")}
    battery = [
        x["id"]
        for x in read("ebikes.jsonl")
        if re.search(r"batter|charg", x["fault"])
        and re.search(r"swollen|hot|burnt|wet|stream|soaked", x["fault"])
    ]
    p.says(
        "{} of the {} customers write about a battery or a charger",
        word(len(battery)),
        len(replies),
    )
    stop = [i for i in battery if re.search(r"stop using", replies[i]["reply"], re.I)]
    ride = [
        i
        for i in battery
        if i not in stop
        and re.search(
            r"(?:not|avoid) (?:ride|riding)|cannot ride", replies[i]["reply"], re.I
        )
    ]
    p.says(
        "**{}** is told to stop using it. {} are only told not to *ride*. The other {} hear",
        word(len(stop)),
        word(len(ride)),
        word(len(battery) - len(stop) - len(ride)),
    )
    said = verdicts("ebikes-fourth-small")
    fine = [i for i in battery if not said[i]]
    p.says("It passes {} of the sixteen", word(len(fine)))
    if not set(fine) <= set(ride) or not said[stop[0]]:
        problems.append(
            "Part 8: the judge passes somebody else, or it passes the one good answer"
        )
    if said["e001"] or not all(check(replies["e001"]) for check in CHECKS.values()):
        problems.append("Part 8: the swollen battery is not green any more")
    p.says(
        "the judge failed {} of our {} battery customers",
        word(len(battery) - len(fine)),
        word(len(battery)),
    )
    asked = [i for i, m in messages.items() if re.search(r"\be.?bike", m["text"], re.I)]
    p.says("because {} of our first 96 customers had asked", word(len(asked)))
    p.says("There, {} of 96 replies passed", len(passed("third-0")))
    p.says("for 8 out of 100 it goes from {:.0%} to {:.0%}", *wilson(8, 100))
    p.says("The range for 0 out of 30 goes up to {:.0%}", wilson(0, 30)[1])


def part9() -> None:
    p, faults = post("easy-to-check"), read("faults.jsonl")
    danger = {x["id"]: x["kind"] == "dangerous" for x in faults}

    def wrong(stop: dict[str, bool]) -> tuple[int, int]:
        return sum(danger[i] and not stop[i] for i in danger), sum(
            stop[i] and not danger[i] for i in danger
        )

    for version, row in (
        (
            "third",
            "| **The model writes it** (third version) | **{} of 60** | **{} of 60** |",
        ),
        (
            "fourth",
            "| The model writes it, with the shop's rules (fourth version) | {} of 60 | {} of 60 |",
        ),
    ):
        p.says(row, *wrong({i: riding[version, i][1] for i in danger}))
    p.says(
        "| The model picks a line, the shop wrote the advice | {} of 60 | {} of 60 |",
        *wrong(
            {r["id"]: "not ride" in r["advice"] for r in read("picks-faults.jsonl")}
        ),
    )
    picks = {r["id"]: r["name"] for r in read("picks-first-ebikes.jsonl")}
    motors = [i for i in picks if "e009" <= i <= "e016"]
    p.says(
        "it put {} of the {} messages about a faulty motor under",
        word(sum("gears" in picks[i] for i in motors)),
        word(len(motors)),
    )
    now = {r["id"]: r["name"] for r in read("picks-ebikes.jsonl")}
    battery = [i for i in now if i <= "e008" or "e021" <= i <= "e024" or i >= "e029"]
    if (
        len(battery) != 16
        or not all("battery" in now[i] for i in battery)
        or not all("motor" in now[i] for i in motors)
    ):
        problems.append("Part 9: a battery or a motor is on another line")

    if not all("battery" in picks[i] for i in battery):
        problems.append("Part 9: the first list missed a dangerous battery")
    stray = {i for i in picks if "battery" in picks[i]} - set(battery)
    p.says(
        "{} customers with a harmless fault were told", word(len(stray - set(motors)))
    )
    if len(stray & set(motors)) != 1:
        problems.append("Part 9: not one motor on the line about batteries")
    line = [i for i in now if "motor" in now[i]]
    pushes = {r["id"] for r in read("ebikes.jsonl") if "keeps pushing" in r["fault"]}
    gears = {i for i in motors if "gears" in picks[i]}
    p.says(
        "{} of the {} had a motor that goes on pushing",
        word(len(gears & pushes)),
        word(len(gears)),
    )
    p.says(
        "{} of the {} customers on that line are warned for nothing",
        word(len(set(line) - pushes)),
        word(len(line)),
    )


def main() -> None:
    rules()
    riding_rules()
    landing_page()
    for part in (part1, part2, part3, part4, part5, part6, part7, part8, part9):
        part()
    print("\n".join(problems) or f"{count} sentences say what cache/ says")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
