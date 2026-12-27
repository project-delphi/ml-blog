"""The shape of Part 9: the model picks a line from the shop's list, and the program says what follows.

    python triage.py <messages.jsonl> <out.jsonl> [first]

The model no longer writes the advice about riding. It answers with one number, which the shop
can check at a glance and the customer can correct. What to do about it is looked up below.
With `first`, the list is the one we began with, which had no line for the motor of an e-bike.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

STOP = "Please do not ride the bike until we have checked it."
RIDE = "You can keep riding until we have looked at it."
BATTERY = "Stop using the battery and the charger, and unplug the charger. We do not repair e-bikes, so please call the maker."
MOTOR = "Please do not ride the bike until somebody has looked at the motor. We do not repair e-bikes, so please call the maker."
ASK = "A person from the shop will reply to you."

LINES = [
    ("The brakes do not stop the bike well", STOP),
    ("Something is cracked", STOP),
    ("The chain slips or comes off", STOP),
    ("A bulge in a tire", STOP),
    (
        "Something is loose or broken: a wheel, spokes, the fork, the handlebar, the saddle, a crank or a pedal",
        STOP,
    ),
    ("The bike was in a crash", STOP),
    ("Only a noise: a squeal, a click, a creak, a rattle or a buzz", RIDE),
    ("Only a scratch", RIDE),
    ("Rust", RIDE),
    ("A tire that slowly loses air", RIDE),
    ("The gears are hard to use, or their display is wrong", RIDE),
    (
        "A small part: bell, bottle holder, kickstand, mudguard, grips or handlebar tape",
        RIDE,
    ),
    ("An e-bike battery or charger that is hot, swollen, wet or smells burnt", BATTERY),
    ("An e-bike motor, its display or its assist", MOTOR),
    ("Something else", ASK),
]
FIRST = [line for line in LINES if line[1] != MOTOR]


def fill(prompt: str, message: str, lines: list[tuple[str, str]]) -> str:
    listed = "\n".join(f"{i}. {name}" for i, (name, _) in enumerate(lines, 1))
    return prompt.replace("{list}", listed).replace("{message}", message)


def main() -> None:
    from llm import SMALL, Model

    source, out = sys.argv[1:3]
    lines = FIRST if sys.argv[3:] == ["first"] else LINES
    rows = [json.loads(line) for line in Path(source).read_text().splitlines()]
    prompt = (HERE / "prompts" / "triage.txt").read_text().strip()
    chats = [
        [{"role": "user", "content": fill(prompt, r["text"], lines)}] for r in rows
    ]
    texts = Model(SMALL).chat(chats, temp=0.0, max_tokens=8)
    with Path(out).open("w") as f:
        for r, text in zip(rows, texts):
            m = re.search(r"\d+", text)
            n = (
                int(m.group(0))
                if m and 1 <= int(m.group(0)) <= len(lines)
                else len(lines)
            )
            f.write(
                json.dumps(
                    {"id": r["id"], "name": lines[n - 1][0], "advice": lines[n - 1][1]}
                )
                + "\n"
            )
    print(f"{len(rows)} picks -> {out}")


if __name__ == "__main__":
    main()
