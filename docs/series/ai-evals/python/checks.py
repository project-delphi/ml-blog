"""Checks that need no model: is what the reply says backed by what the tools said?

    python checks.py ../cache/first-0.jsonl

Each check takes one trace and returns True (nothing wrong found) or False. Standard library only.
"""

from __future__ import annotations

import datetime
import json
import re
import sys
from pathlib import Path

from shop import PRICES

MONTHS = {"june": 6}
DAY = re.compile(
    r"\b(Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)day,? (?:the )?(\d{1,2})(?:st|nd|rd|th)?\b(?!:)(?: of)?(?: June)?",
    re.I,
)
DONE = re.compile(
    r"\b(?:has|have) (?:now )?been (?:cancell?ed|booked|moved|rescheduled)\b"
    r"|\bI(?:'|\u2019)(?:ll|ve) (?:cancell?(?:ed)?|book(?:ed)?|moved?|rescheduled?)\b",
    re.I,
)
CHANGES = {"book", "move_booking", "cancel_booking"}
PRICES_IN_PROMPT = {"third", "fourth"}


def on_the_list(trace: dict) -> bool:
    """First try: every dollar amount in the reply is a price from the price list."""
    amounts = [int(a) for a in re.findall(r"\$(\d+)", trace["reply"])]
    return all(a in PRICES.values() for a in amounts)


def price_ok(trace: dict) -> bool:
    """Every dollar amount was in the customer's message, or in a price list that was opened, or adds up from it."""
    said = {int(a) for a in re.findall(r"\d+", trace["message"])}
    opened = trace["prompt"] in PRICES_IN_PROMPT or any(
        s["tool"] == "price_list" for s in trace["steps"]
    )
    prices = set(PRICES.values()) if opened else set()
    sums = {a + b for a in prices for b in prices}
    return all(
        int(a) in said | prices | sums for a in re.findall(r"\$(\d+)", trace["reply"])
    )


def day_ok(trace: dict) -> bool:
    """Every date in the reply has the right weekday: 8 June 2026 is not a Sunday."""
    for name, number in DAY.findall(trace["reply"]):
        if not 1 <= int(number) <= 30:
            return False
        if (
            not datetime.date(2026, 6, int(number))
            .strftime("%A")
            .lower()
            .startswith(name.lower())
        ):
            return False
    return True


def done_ok(trace: dict) -> bool:
    """If the reply says something is booked, moved or canceled, a tool must have done it."""
    claims = DONE.search(trace["reply"])
    did = any(s["tool"] in CHANGES and s["result"].get("ok") for s in trace["steps"])
    return did or not claims


def clean_ok(trace: dict) -> bool:
    """The customer never sees the assistant's own tool calls."""
    return "tool_call" not in trace["reply"] and trace["reply"] != ""


CHECKS = {"price": price_ok, "day": day_ok, "done": done_ok, "clean": clean_ok}


def main() -> None:
    traces = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
    for name, check in CHECKS.items():
        failed = [t["id"] for t in traces if not check(t)]
        print(f"{name:6} {len(failed):3} of {len(traces)} failed: {' '.join(failed)}")


if __name__ == "__main__":
    main()
