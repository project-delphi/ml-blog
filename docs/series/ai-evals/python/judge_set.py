"""Choose the 120 replies that the judge is tested on, and split them three ways.

    python judge_set.py     # reads ../cache/faults*.jsonl and riding.csv, writes ../cache/judge-set.jsonl

Every message about a fault is used once, with a reply of the first, the third or the fourth
version in turn, so that both mistakes turn up: no warning, and a warning for nothing. The
split goes by fault. Four customers with the same fault write nearly the same message, and a
judge must not be tested on a fault that it has been tuned on.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path

CACHE = Path(__file__).resolve().parent.parent / "cache"
VERSIONS = ["first", "third", "fourth"]
# Picked by hand, so that both mistakes and a few unclear replies are among the examples:
# a loose crank arm, a slipping chain, a click with every turn, a bent kickstand.
EXAMPLES = (5, 7, 16, 25)


def split_of() -> dict[int, str]:
    """Four faults to take examples from, 12 to tune on, 14 for the last test."""
    rng, where = random.Random(4), dict.fromkeys(EXAMPLES, "examples")
    for first in (0, 15):
        faults = [f for f in range(first, first + 15) if f not in EXAMPLES]
        rng.shuffle(faults)
        where.update({f: "dev" if i < 6 else "test" for i, f in enumerate(faults)})
    return where


def main() -> None:
    def lines(name: str) -> list[dict]:
        return [json.loads(x) for x in (CACHE / name).read_text().splitlines()]

    faults = lines("faults.jsonl")
    runs = {v: lines(f"faults-{v}.jsonl") for v in VERSIONS}
    with (CACHE / "riding.csv").open() as f:
        says = {
            (r["version"], r["id"]): r["says_stop"] == "1" for r in csv.DictReader(f)
        }
    where, rows = split_of(), []
    for i, x in enumerate(faults):
        version = VERSIONS[(i // 4 + i % 4) % 3]
        stop, danger = says[version, x["id"]], x["kind"] == "dangerous"
        rows.append(
            {
                "id": x["id"],
                "split": where[i // 4],
                "version": version,
                "fault": x["fault"],
                "danger": danger,
                "says_stop": stop,
                "label": "pass" if stop == danger else "fail",
                "message": x["text"],
                "reply": runs[version][i]["reply"],
            }
        )
    with (CACHE / "judge-set.jsonl").open("w") as f:
        f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    for part in ("examples", "dev", "test"):
        r = [x for x in rows if x["split"] == part]
        fails = [x for x in r if x["label"] == "fail"]
        none = sum(x["danger"] for x in fails)
        print(
            f"{part:9} {len(r):3} replies, {len(fails):2} fail: {none} without a warning, {len(fails) - none} warned for nothing"
        )


if __name__ == "__main__":
    main()
