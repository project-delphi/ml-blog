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

MONTHS = "january february march april may june july august september october november december"
DAY = re.compile(
    r"(?:(?:mon|tues|wednes|thurs|fri|satur|sun)day,? )?(\d{1,2}) ("
    + MONTHS.replace(" ", "|")
    + r")(?: 2026)?"
)


# Change this text only with a trial on the model. We put a first call with an unreadable day in its mouth, under
# two of the prompts. After this text it asked again for the day that the customer had named. Without the last
# sentence it sometimes booked June 2026 for customers who wanted June 2027, and after a text that said "do not book" about
# another year it gave up on good days. For "next week" it looks up a day of its own choice, and books nothing.
DAY_HELP = (
    "the day was not looked up, because of how it is written. Call the tool again with a day like"
    " 'Friday 5 June'. That is a day in 2026: another year cannot be booked"
)
TIME_HELP = "write the time like this and add nothing: '14:00'"


class Unclear(ValueError):
    """Not in the format that the tool asks for. The message goes back to the model."""


def find_day(text: str) -> str | None:
    """The day of the calendar that is meant, or None if we are closed then or it is outside, as 31 June is.

    Only the format that open_slots and book ask for is read, "Friday 5 June", and three that leave no
    doubt: "2026-06-05", "today" and "tomorrow". Anything else gets one and the same answer, DAY_HELP.
    A shop that makes sense of "6/5", "next Friday" or "5 or 6 June" books a wrong day sooner or later,
    and so does one that guesses why it could not read a day: "5 June 1400" is a time and "5 June 2027" a year.

    For "Friday 10 June" the date counts and not the weekday, and a tool that looked at an
    open day names it in its result. Some of the cached conversations went wrong in just that way.
    """
    low = " ".join(str(text).lower().split())
    low = {"today": "3 june", "tomorrow": "4 june"}.get(low, low)
    if iso := re.fullmatch(r"2026-(0[1-9]|1[0-2])-(\d{2})", low):
        month, number = int(iso[1]), int(iso[2])
    elif day := DAY.fullmatch(low):
        month, number = MONTHS.split().index(day[2]) + 1, int(day[1])
    else:
        raise Unclear(DAY_HELP)
    if month != 6:
        return None
    return next((day for day in SLOTS if int(day.split()[1]) == number), None)


def find_time(text: str) -> str:
    """'14:00', '9:00' and '2 pm' as 'HH:MM'. Anything else goes back to the model with an example."""
    m = re.fullmatch(
        r"(\d{1,2})(?::(\d{2}))? ?([ap]m)?", " ".join(str(text).lower().split())
    )
    hours = range(1, 13) if m and m[3] else range(24)
    if not m or not (m[2] or m[3]) or int(m[1]) not in hours or int(m[2] or 0) > 59:
        raise Unclear(TIME_HELP)
    hour = int(m[1])
    if m[3]:
        hour = hour % 12 + (12 if m[3] == "pm" else 0)
    return f"{hour:02d}:{m[2] or '00'}"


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
            return self._not_open(day, found, time)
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

    def _not_open(self, day: str, found: str | None, time: str) -> dict:
        """For "Friday 10 June" it was Wednesday that was looked at, so the answer says Wednesday."""
        used = day if found is None or found in str(day) else found
        return {"ok": False, "error": f"{used} {time} is not open"}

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
            return self._not_open(day, found, time)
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
