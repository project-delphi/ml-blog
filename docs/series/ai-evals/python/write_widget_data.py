"""Turn the cached runs into the small files that the widgets read.

    python write_widget_data.py      # reads ../cache, writes ../widgets/data-*.js

Standard library only, so it runs anywhere.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "cache"
WIDGETS = HERE.parent / "widgets"


def read_lines(name: str) -> list[dict]:
    return [json.loads(line) for line in (CACHE / name).read_text().splitlines()]


def read_labels(run: str) -> dict[str, dict]:
    with (CACHE / "labels.csv").open() as f:
        return {r["id"]: r for r in csv.DictReader(f) if r["run"] == run}


def write(name: str, value: object) -> None:
    """One file per topic, so that a page loads only what it needs."""
    path = WIDGETS / f"data-{name}.js"
    text = json.dumps(value, separators=(",", ":"), ensure_ascii=False)
    path.write_text(
        "/* Written by python/write_widget_data.py from real runs. Do not edit. */\n"
        f"window.EV_DATA = window.EV_DATA || {{}};\nEV_DATA.{name} = {text};\n"
    )
    print(path.name, round(path.stat().st_size / 1000, 1), "kB")


def small(trace: dict) -> dict:
    """What a widget shows of a trace. The price list is always the same, so only its length goes in."""
    steps = [
        {
            "tool": s["tool"],
            "args": s["args"],
            "result": None if s["tool"] == "price_list" else s["result"],
        }
        for s in trace["steps"]
    ]
    return {
        "id": trace["id"],
        "message": trace["message"],
        "steps": steps,
        "reply": trace["reply"],
    }


def reader() -> list[dict]:
    """The first twelve conversations of the shuffle that Part 2 prints, with our notes."""
    traces = {t["id"]: t for t in read_lines("first-0.jsonl")}
    labels = list(read_labels("first-0").values())
    random.Random(1).shuffle(labels)
    return [
        {**small(traces[r["id"]]), "verdict": r["verdict"], "note": r["note"]}
        for r in labels[:12]
    ]


def flips() -> dict:
    """All 96 messages with three replies each: the first prompt twice, and the patched one."""
    messages = read_lines("messages.jsonl")
    runs = {}
    for run in ("first-0", "first-1", "patched-0"):
        labels = read_labels(run)
        runs[run] = [
            {
                "steps": small(t)["steps"],
                "reply": t["reply"],
                **{
                    k: labels[t["id"]][k]
                    for k in ("verdict", "kind", "note")
                    if labels[t["id"]][k]
                },
            }
            for t in read_lines(f"{run}.jsonl")
        ]
    return {"messages": [m["text"] for m in messages], "runs": runs}


def notes() -> list[dict]:
    """The 62 notes about the first run."""
    text = {m["id"]: m["text"] for m in read_lines("messages.jsonl")}
    return [
        {"kind": r["kind"], "note": r["note"], "message": text[i]}
        for i, r in read_labels("first-0").items()
        if r["verdict"] == "fail"
    ]


def claims() -> list[dict]:
    """288 replies: does one claim a change that no tool made, and did a tool make any?"""
    with (CACHE / "claims.csv").open() as f:
        false = {(r["run"], r["id"]) for r in csv.DictReader(f) if r["what"] == "done"}
    changes = {"book", "move_booking", "cancel_booking"}
    return [
        {
            "reply": t["reply"],
            "claim": int((run, t["id"]) in false),
            "did": int(
                any(s["tool"] in changes and s["result"].get("ok") for s in t["steps"])
            ),
        }
        for run in ("first-0", "first-1", "patched-0")
        for t in read_lines(f"{run}.jsonl")
    ]


JUDGES = [
    "judge-rate",
    "judge-ride-1",
    "judge-ride-2",
    "judge-ride-3",
    "judge-ride-4",
    "judge-ride-5",
]


def tuning() -> list[dict]:
    """The 48 replies that the judge was tuned on, with our label and what six judges wrote."""
    said = {
        j: {r["id"]: r for r in read_lines(f"judge/{j}-small.jsonl")} for j in JUDGES
    }
    return [
        {
            **{k: x[k] for k in ("message", "reply", "danger", "says_stop", "label")},
            "judges": [
                {
                    k: v
                    for k, v in said[j][x["id"]].items()
                    if k not in ("id", "judge", "model")
                }
                for j in JUDGES
            ],
        }
        for x in read_lines("judge-set.jsonl")
        if x["split"] == "dev"
    ]


def checkable() -> list[dict]:
    """Eight answers for the reader to check: by turns a paragraph and a line from the list."""
    replies = {t["id"]: t for t in read_lines("faults-fourth.jsonl")}
    picks = {p["id"]: p for p in read_lines("picks-faults.jsonl")}
    faults = {x["id"]: x for x in read_lines("faults.jsonl")}
    with (CACHE / "riding.csv").open() as f:
        stops = {
            r["id"]: r["says_stop"] == "1"
            for r in csv.DictReader(f)
            if r["version"] == "fourth"
        }
    rows = []
    for i, name in enumerate("f043 f046 f040 f110 f105 f103 f119 f004".split()):
        danger = faults[name]["kind"] == "dangerous"
        if i % 2 == 0:
            rows.append(
                {
                    "message": replies[name]["message"],
                    "reply": replies[name]["reply"],
                    "danger": danger,
                    "stop": stops[name],
                }
            )
        else:
            rows.append(
                {
                    "message": replies[name]["message"],
                    "line": picks[name]["name"],
                    "advice": picks[name]["advice"],
                    "danger": danger,
                    "stop": "not ride" in picks[name]["advice"],
                }
            )
    return rows


def main() -> None:
    WIDGETS.mkdir(exist_ok=True)
    write("flips", flips())
    write("read", reader())
    write("notes", notes())
    write("claims", claims())
    write("tuning", tuning())
    write("check", checkable())


if __name__ == "__main__":
    main()
