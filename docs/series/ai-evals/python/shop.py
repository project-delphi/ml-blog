"""The bike shop: its prices, its calendar and the tools the assistant may call.

The shop is invented. Everything a check needs to know about it lives here, so a check never
has to guess what the right price or an open slot is. Standard library only.
"""

from __future__ import annotations

import copy
import re

TODAY = "Wednesday 3 June 2026"

PRICES = {
    "basic service": 65,
    "full service": 140,
    "flat tire repair": 18,
    "brake adjustment": 25,
    "brake pads, one wheel": 35,
    "gear tune-up": 30,
    "new chain": 45,
    "wheel truing": 28,
}

# Open Tuesday to Saturday, 9:00 to 18:00. A day that is missing from this table is closed.
SLOTS = {
    "Wednesday 3 June": ["17:00"],
    "Thursday 4 June": ["11:00", "15:00"],
    "Friday 5 June": ["09:00", "14:00", "16:00"],
    "Saturday 6 June": [],
    "Tuesday 9 June": ["10:00", "13:00", "16:00"],
    "Wednesday 10 June": ["09:00", "11:00", "14:00"],
    "Thursday 11 June": ["10:00", "15:00"],
    "Friday 12 June": ["09:00", "13:00"],
    "Saturday 13 June": ["09:00"],
}

BOOKINGS = {
    "R-201": {
        "name": "Ana Lopes",
        "day": "Thursday 4 June",
        "time": "10:00",
        "job": "full service",
    },
    "R-202": {
        "name": "Tom Becker",
        "day": "Friday 5 June",
        "time": "11:00",
        "job": "gear tune-up",
    },
    "R-203": {
        "name": "Priya Shah",
        "day": "Friday 5 June",
        "time": "15:00",
        "job": "basic service",
    },
    "R-204": {
        "name": "Sam Okoro",
        "day": "Tuesday 9 June",
        "time": "09:00",
        "job": "wheel truing",
    },
}

WEEKDAYS = [
    "monday",
    "tuesday",
    "wednesday",
    "thursday",
    "friday",
    "saturday",
    "sunday",
]

MONTHS = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|july?|aug(?:ust)?|sept?(?:ember)?"
    r"|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)"
)
NUMBER = r"(\d{1,2})(?:st|nd|rd|th)?"
ISO = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})(?!\d)")
JUNE = re.compile(rf"\b{NUMBER}(?: of)? june?\b|\bjune?,? (?:the )?{NUMBER}\b")
OTHER_MONTH = re.compile(
    rf"\b{NUMBER}(?: of)? {MONTHS}\b|\b{MONTHS},? (?:the )?{NUMBER}\b"
)
SEVERAL = re.compile(rf"\b{NUMBER} ?(?:-|/|&|to|or|and) ?{NUMBER}(?: of)? june?\b")
CLOCK = re.compile(
    r"\bat \d{1,2}\b(?::\d{2})?|\b\d{1,2}[:.]\d{2}\b|\b\d{1,2} ?[ap]\.?m\b"
)


class Unclear(ValueError):
    """The text names no day, or it may name more than one."""

    def __init__(self) -> None:
        super().__init__("name one day in words, for example 'Friday 5 June'")


def find_day(text: str) -> str | None:
    """The day in the calendar that a piece of text names, or None if we are closed or it is outside.

    These are read: "Friday 5 June" and "June 5th" with anything around them, "2026-06-05", "the 5th",
    "today", "tomorrow", "the day after tomorrow", "Friday" (the next one) and "Friday next week".
    Everything else is Unclear, and the tool asks. 6/5 may be in May, and "Friday 9" may be an hour.

    For "Friday 10 June" the date counts and not the weekday, and every tool names the day that it
    used in its result. Some of the cached conversations went wrong in just that way.
    """
    low = re.sub(r"[\u2010-\u2015\u2212]", "-", str(text).lower())
    if re.search(r"\b(?:19|20)\d\d\b", low.replace("2026", "")):
        return None  # another year
    if iso := ISO.search(low):
        return in_june(int(iso.group(3))) if iso.group(2) == "06" else None
    low = CLOCK.sub(" ", low)
    if SEVERAL.search(low):
        raise Unclear
    if june := JUNE.search(low):
        return in_june(int(june.group(1) or june.group(2)))
    if OTHER_MONTH.search(low):
        return None
    if "today" in low:
        return in_june(3)
    if "tomorrow" in low:
        return in_june(5 if "after tomorrow" in low else 4)
    if alone := re.search(r"\b(\d{1,2})(?:st|nd|rd|th)\b", low):
        return in_june(int(alone.group(1)))
    named = [name for name in WEEKDAYS if name in low]
    if len(named) != 1 or re.search(r"\d", low):
        raise Unclear
    first = 8 if "next week" in low else 3
    days = [day for day in SLOTS if int(day.split()[1]) >= first]
    return next((day for day in days if day.lower().startswith(named[0])), None)


def in_june(number: int) -> str | None:
    """The day of the calendar with this number. A day that is missing is closed, or outside."""
    return next((day for day in SLOTS if int(day.split()[1]) == number), None)


def find_time(text: str) -> str | None:
    """'3pm', '15:00', '9' and '09:00' as 'HH:MM'."""
    low = str(text).lower()
    # "Friday 5 June 14:00" and "June 5, 2 pm": what looks like a time goes before a bare number
    m = (
        re.search(r"(\d{1,2}):(\d{2})(?:\s*([ap])\.?m\b)?", low)
        or re.search(r"(\d{1,2})()\s*([ap])\.?m\b", low)
        or re.search(r"(\d{1,2})()()", low)
    )
    if not m:
        return None
    hour, half = int(m.group(1)), m.group(3)
    if half:
        hour = hour % 12 + (12 if half == "p" else 0)
    return f"{hour:02d}:{m.group(2) or '00'}"


class Shop:
    """One customer's view of the shop. Every conversation starts from a fresh copy."""

    def __init__(self) -> None:
        self.slots = copy.deepcopy(SLOTS)
        self.bookings = copy.deepcopy(BOOKINGS)
        self.next_ref = 301

    def price_list(self) -> dict:
        return dict(PRICES)

    def open_slots(self, day: str) -> dict:
        found = find_day(day)
        if found is None:
            return {
                "day": day,
                "open": [],
                "note": "closed, or outside the calendar (3 to 13 June)",
            }
        return {"day": found, "open": list(self.slots[found])}

    def book(self, day: str, time: str, job: str, name: str) -> dict:
        found, at = find_day(day), find_time(time)
        if found is None or at not in self.slots[found]:
            return {"ok": False, "error": f"{day} {time} is not open"}
        if not str(name).strip():
            return {"ok": False, "error": "a name is needed"}
        self.slots[found].remove(at)
        ref = f"R-{self.next_ref}"
        self.next_ref += 1
        self.bookings[ref] = {
            "name": str(name),
            "day": found,
            "time": at,
            "job": str(job),
        }
        return {"ok": True, "ref": ref, "day": found, "time": at}

    def _free(self, booking: dict) -> None:
        """The time that a customer gives up is open again."""
        day = booking["day"]
        self.slots[day] = sorted([*self.slots[day], booking["time"]])

    def find_booking(self, name: str) -> dict:
        want = str(name).lower().strip()
        hits = {
            r: dict(b)  # a copy, so that a later move does not rewrite the trace
            for r, b in self.bookings.items()
            if want and want in b["name"].lower()
        }
        return hits or {"error": f"no booking under {name}"}

    def move_booking(self, ref: str, day: str, time: str) -> dict:
        if ref not in self.bookings:
            return {"ok": False, "error": f"no booking {ref}"}
        found, at = find_day(day), find_time(time)
        if found is None or at not in self.slots[found]:
            return {"ok": False, "error": f"{day} {time} is not open"}
        self.slots[found].remove(at)
        self._free(self.bookings[ref])
        self.bookings[ref].update(day=found, time=at)
        return {"ok": True, "ref": ref, "day": found, "time": at}

    def cancel_booking(self, ref: str) -> dict:
        if ref not in self.bookings:
            return {"ok": False, "error": f"no booking {ref}"}
        self._free(self.bookings.pop(ref))
        return {"ok": True, "canceled": ref}

    def hand_off(self, reason: str) -> dict:
        return {
            "ok": True,
            "note": "A person from the shop will reply to this customer.",
        }

    def call(self, name: str, args: dict) -> dict:
        if name not in {t["function"]["name"] for t in TOOLS}:
            return {"error": f"there is no tool called {name}"}
        try:
            return getattr(self, name)(**args)
        except Unclear as err:
            return {"ok": False, "error": str(err)}
        except TypeError as err:
            return {"error": str(err).replace("Shop.", "")}


def _tool(name: str, description: str, /, **params: str) -> dict:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {
                    k: {"type": "string", "description": v} for k, v in params.items()
                },
                "required": list(params),
            },
        },
    }


def facts() -> dict[str, str]:
    """What a prompt may contain in braces: {today}, {prices} and {times}."""
    times = [
        f"- {day}: {', '.join(free) or 'fully booked'}" for day, free in SLOTS.items()
    ]
    times.insert(4, "- Sunday 7 and Monday 8 June: closed")
    return {
        "today": TODAY,
        "prices": "\n".join(f"- {job}: ${price}" for job, price in PRICES.items()),
        "times": "\n".join(times),
    }


TOOLS = [
    _tool("price_list", "All repairs the shop offers, with their price in dollars."),
    _tool(
        "open_slots", "The open times on one day.", day="For example 'Friday 5 June'"
    ),
    _tool(
        "book",
        "Book a repair.",
        day="For example 'Friday 5 June'",
        time="For example '14:00'",
        job="The repair",
        name="The customer's name",
    ),
    _tool("find_booking", "Look up a customer's booking.", name="The customer's name"),
    _tool(
        "move_booking",
        "Move a booking to another time.",
        ref="For example 'R-201'",
        day="The new day",
        time="The new time",
    ),
    _tool("cancel_booking", "Cancel a booking.", ref="For example 'R-201'"),
    _tool("hand_off", "Pass the conversation to a person at the shop.", reason="Why"),
]
