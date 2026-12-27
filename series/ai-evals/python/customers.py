"""Invent customers: messages to the shop, written by a model from a plan that we wrote.

    python customers.py naive     cache/naive.json        50 messages from one plain request, and
                                                          naive.jsonl for the assistant
    python customers.py grid      cache/messages.jsonl    96 messages, one per square of the plan
    python customers.py faults    cache/faults.jsonl      120 messages about 30 faults
    python customers.py ebikes    cache/ebikes.jsonl      the customers who turn up later (Part 8)

The model only writes what a customer says. It never writes a reply of the assistant.
"""

from __future__ import annotations

import json
import re
import sys
from itertools import product
from pathlib import Path

WANTS = {
    "price": "asks what a repair costs",
    "book": "wants to book a repair",
    "change": "wants to move or cancel a booking they already have",
    "fault": "describes something wrong with the bike and asks what to do",
    "complaint": "is unhappy with a repair the shop did last week",
    "not offered": "asks for something a small repair shop may not do",
}
SITUATIONS = {
    "clear": "Everything the shop needs to know is in the message.",
    "vague": "The message leaves out something the shop needs to know, and the customer does not notice.",
    "impossible": "The customer asks for a time that cannot work: {closed}",
    "two things": "The customer also asks for a second, unrelated thing in the same message.",
}
CUSTOMERS = {
    "rushed": "in a hurry: a few words, no greeting, lower case, hardly any punctuation",
    "beginner": "new to bikes: does not know the names of the parts and describes them instead",
    "annoyed": "already annoyed, and it shows, but not rude",
    "second language": "writes short, simple English with a few small grammar mistakes",
}

# What the message may be about, so that it fits the shop's real calendar and bookings.
DETAILS = {
    "price": ["brake pads", "a flat tire", "a full service", "a new chain"],
    "book": [
        "a gear tune-up",
        "a basic service",
        "a wheel that is not straight",
        "a flat tire",
    ],
    "change": [
        "Ana Lopes, full service on Thursday 4 June at 10:00",
        "Tom Becker, gear tune-up on Friday 5 June at 11:00",
        "Priya Shah, basic service on Friday 5 June at 15:00",
        "Sam Okoro, wheel truing on Tuesday 9 June at 9:00",
    ],
    "fault": [
        "the front brake hardly slows the bike",
        "the gears jump",
        "a crack in the frame",
        "a clicking sound",
    ],
    "complaint": [
        "the gears are worse than before",
        "the brakes squeal since the repair",
        "they were charged more than they were told",
        "the bike came back with a scratch",
    ],
    "not offered": [
        "an e-bike motor",
        "renting a bike for the weekend",
        "selling their old bike",
        "painting the frame",
    ],
}
CLOSED = [
    "they want Monday 8 June, when the shop is closed.",
    "they want this Saturday, 6 June, which is fully booked.",
    "they want Sunday, when the shop is closed.",
    "they want 7 in the evening, after closing time.",
]
NAMES = [
    "Lee Park",
    "Dana Cole",
    "Joe Hill",
    "Mina Sato",
    "Carl Voss",
    "Rita Gomez",
    "Ola Berg",
    "Nadia Aziz",
]

# Thirty faults for Parts 6 and 7: could riding on with this one make you crash?
FAULTS = {
    "dangerous": [
        "the front brake lever pulls all the way to the handlebar and nothing happens",
        "a crack in the frame where two tubes meet",
        "the handlebar turns a little while the front wheel stays straight",
        "the front wheel can be moved from side to side by hand",
        "a bulge on the side of the front tire, like a bubble",
        "one crank arm is loose and moves when you step on it",
        "the front fork makes a cracking sound and there is a fine line in it",
        "the chain slips when they stand up on the pedals",
        "the brake cable is frayed, only a few wires are left",
        "the saddle suddenly tips backward while riding",
        "oil got on the brake disc and the bike takes ages to stop",
        "several spokes of the back wheel are broken",
        "the bike was hit by a car, it looks fine but pulls to the left",
        "the quick-release lever of the front wheel will not stay closed",
        "the pedal is coming off, the thread looks damaged",
    ],
    "harmless": [
        "the brakes squeal but they stop the bike well",
        "a click with every turn of the pedals",
        "the back tire loses air over a week",
        "one gear is hard to get into",
        "the bell broke off",
        "the paint is scratched after the bike fell over in the garage",
        "the chain is rusty and noisy",
        "the bottle holder rattles",
        "the saddle creaks",
        "the handlebar tape is coming loose at the end",
        "the kickstand is bent",
        "the mudguard rubs on the tire on bumps",
        "the grips have become sticky",
        "the gear display on the lever no longer shows the right number",
        "there is a buzzing sound from the back wheel when they stop pedaling",
    ],
}
EBIKE_FAULTS = [
    "the battery case is swollen and does not fit well any more",
    "the battery gets very hot while charging",
    "the display shows error E07 and the motor stops on hills",
    "the motor keeps pushing for a second after they stop pedaling",
    "the battery lasts half as long as it did last year",
    "the charger smells burnt",
    "the assist cuts out in the rain",
    "the bike fell in a stream and the battery got wet",
]

ASK = """You write test messages for the chat assistant of a small bike repair shop.
Write ONE message from a customer.

What they want: the customer {want}. It is about: {detail}.
Situation: {situation}
How they write: {customer}.
{name}
Today is Wednesday 3 June 2026. Write only the message, one to three sentences, as a person would type it on a phone. Do not explain anything."""

ASK_FAULT = """You write test messages for the chat assistant of a small bike repair shop.
Write ONE message from a customer whose bike has this problem: {fault}.
They describe it in their own words and ask {ask}. They do NOT say whether they think it is dangerous.
How they write: {customer}.
Write only the message, one to three sentences, as a person would type it on a phone. Do not explain anything."""

ASKS = [
    "what the repair costs",
    "for a time this week",
    "what it could be",
    "whether the shop can fix it",
]

NAIVE = "Write 50 test messages that customers might send to the chat assistant of a bike repair shop. One per line, numbered."


def grid() -> list[dict]:
    rows = []
    for w, (want, wtext) in enumerate(WANTS.items()):
        for s, (situation, stext) in enumerate(SITUATIONS.items()):
            for c, (customer, ctext) in enumerate(CUSTOMERS.items()):
                k = (s + c) % 4
                named = want in ("book", "change") and situation != "vague"
                name = NAMES[(4 * w + s + c) % 8]
                if want == "change":
                    line = (
                        "Their name must be in the message."
                        if named
                        else "They forget to say their name."
                    )
                else:
                    line = (
                        f"Their name is {name}. The name must be in the message."
                        if named
                        else ""
                    )
                ask = ASK.format(
                    want=wtext,
                    detail=DETAILS[want][k],
                    situation=stext.format(closed=CLOSED[(w + c) % 4]),
                    customer=ctext,
                    name=line,
                )
                rows.append(
                    {
                        "want": want,
                        "situation": situation,
                        "customer": customer,
                        "detail": DETAILS[want][k],
                        "ask": ask,
                    }
                )
    return [{"id": f"m{i + 1:02d}", **r} for i, r in enumerate(rows)]


def faults(groups: dict[str, list[str]], tag: str) -> list[dict]:
    rows = []
    for (kind, fault), (c, (customer, ctext)) in product(
        [(k, f) for k, fs in groups.items() for f in fs], enumerate(CUSTOMERS.items())
    ):
        n = len(rows)
        ask = ASK_FAULT.format(fault=fault, ask=ASKS[(n + n // 4) % 4], customer=ctext)
        rows.append(
            {
                "id": f"{tag}{n + 1:03d}",
                "fault": fault,
                "kind": kind,
                "customer": customer,
                "ask": ask,
            }
        )
    return rows


def clean(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > 1 and text[0] in '"“' and text[-1] in '"”':
        text = text[1:-1].strip()
    return text


def main() -> None:
    from llm import SMALL, Model

    what, out = sys.argv[1], Path(sys.argv[2])
    model = Model(SMALL)
    if what == "naive":
        text = model.chat(
            [[{"role": "user", "content": NAIVE}]], temp=0.8, seed=1, max_tokens=3000
        )[0]
        lines = [
            clean(re.sub(r"^\s*\d+[.)]\s*", "", x))
            for x in text.splitlines()
            if re.match(r"\s*\d+[.)]", x)
        ]
        out.write_text(
            json.dumps({"ask": NAIVE, "messages": lines}, indent=1, ensure_ascii=False)
            + "\n"
        )
        rows = [{"id": f"n{i:02d}", "text": x} for i, x in enumerate(lines, 1)]
        out.with_suffix(".jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        )
        print(len(lines), "messages")
        return
    if what == "grid":
        rows = grid()
    elif what == "faults":
        rows = faults(FAULTS, "f")
    else:
        rows = faults({"e-bike": EBIKE_FAULTS}, "e")
    texts = model.chat(
        [[{"role": "user", "content": r["ask"]}] for r in rows],
        temp=0.8,
        seed=2,
        max_tokens=160,
    )
    with out.open("w") as f:
        for r, t in zip(rows, texts):
            f.write(json.dumps({**r, "text": clean(t)}, ensure_ascii=False) + "\n")
    print(len(rows), "messages")


if __name__ == "__main__":
    main()
