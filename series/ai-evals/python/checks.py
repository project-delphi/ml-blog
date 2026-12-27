"""Checks that need no model: is what the reply says backed by what the tools said?

    $PY checks.py ../cache/first-0.jsonl

Each check takes one trace and returns True (nothing wrong found) or False. Standard library only.
"""

from __future__ import annotations

import datetime
import json
import re
import sys
from pathlib import Path

from shop import PRICES, TOOLS

MONTHS = "january february march april may june july august september october november december".split()
# "Friday 5 may be full" is not a date in May, so this one needs its capital letter
MONTH = "|".join("(?-i:May)" if m == "may" else m for m in MONTHS)
DAY = re.compile(
    r"\b(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,? (?:the )?(?:(" + MONTH + r") )?"
    r"(\d{1,2})(?:st|nd|rd|th)?\b(?!:| ?[ap]\.?m| ?(?:to|-|\u2013) ?\d)(?: (?:of )?("
    + MONTH
    + r")\b)?",
    re.I,
)
# The forms that we met when we wrote it. "Is now booked" and "I have canceled it" get past it (Part 5),
# so add each new form when you see one.
DONE = re.compile(
    r"\b(?:has|have) (?:now )?been (?:cancell?ed|booked|moved|rescheduled)\b"
    r"|\bI(?:'|\u2019)(?:ll|ve) (?:cancell?(?:ed)?|book(?:ed)?|moved?|rescheduled?)\b",
    re.I,
)
CHANGES = {"book", "move_booking", "cancel_booking"}
PRICES_IN_PROMPT = {"third", "fourth"}
# "$45", "$1,200.50" and "18 dollars"
NUMBER = r"(\d+(?:,\d{3})*(?:\.\d+)?)"
AMOUNT = re.compile(r"\$ ?" + NUMBER + "|" + NUMBER + r" dollars?\b", re.I)
# "book" is also a word, so only the names that nobody would say count
NAMES = [t["function"]["name"] for t in TOOLS]
LEAK = re.compile(r"tool_call|\b(?:" + "|".join(n for n in NAMES if "_" in n) + r")\b")


def amounts(text: str) -> list[float]:
    """Every amount of money that a text names."""
    return [float((a or b).replace(",", "")) for a, b in AMOUNT.findall(text)]


def on_the_list(trace: dict) -> bool:
    """First try: every dollar amount in the reply is a price from the price list."""
    return all(a in PRICES.values() for a in amounts(trace["reply"]))


def price_ok(trace: dict) -> bool:
    """Every dollar amount was in the customer's message, or in a price list that was opened, or adds up from it."""
    said = {float(a) for a in re.findall(r"\d+", trace["message"])}
    said |= set(amounts(trace["message"]))
    opened = trace["prompt"] in PRICES_IN_PROMPT or any(
        s["tool"] == "price_list" for s in trace["steps"]
    )
    prices = set(PRICES.values()) if opened else set()
    sums = {a + b for a in prices for b in prices}
    return all(a in said | prices | sums for a in amounts(trace["reply"]))


def day_ok(trace: dict) -> bool:
    """Every date in the reply has the right weekday: 8 June 2026 is not a Sunday."""
    for name, before, number, after in DAY.findall(trace["reply"]):
        month = MONTHS.index((before or after or "June").lower()) + 1
        try:
            day = datetime.date(2026, month, int(number)).strftime("%A")
        except ValueError:  # there is no 31 June
            return False
        if not day.lower().startswith(name.lower()):
            return False
    return True


def done_ok(trace: dict) -> bool:
    """If the reply says something is booked, moved or canceled, a tool must have done it."""
    claims = DONE.search(trace["reply"])
    did = any(s["tool"] in CHANGES and s["result"].get("ok") for s in trace["steps"])
    return did or not claims


def clean_ok(trace: dict) -> bool:
    """The customer never sees the assistant's own tool calls."""
    return trace["reply"] != "" and not LEAK.search(trace["reply"])


CHECKS = {"price": price_ok, "day": day_ok, "done": done_ok, "clean": clean_ok}


def main() -> None:
    traces = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    for name, check in CHECKS.items():
        failed = [t["id"] for t in traces if not check(t)]
        print(f"{name:6} {len(failed):3} of {len(traces)} failed: {' '.join(failed)}")


if __name__ == "__main__":
    main()
