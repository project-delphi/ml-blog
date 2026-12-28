"""Do the shop's tools read the days and times in their own format, and send everything else back?

.venv/bin/python series/ai-evals/checks/days.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from shop import Shop, Unclear, find_day, find_time  # noqa: E402

READ = {
    find_day: {
        "Friday 5 June": "Friday 5 June",
        "friday  5\u00a0june 2026": "Friday 5 June",
        "Friday, 5 June": "Friday 5 June",
        "5 June": "Friday 5 June",
        "2026-06-05": "Friday 5 June",
        "today": "Wednesday 3 June",
        "Tomorrow": "Thursday 4 June",
        "Friday 10 June": "Wednesday 10 June",  # the date counts
        "Monday 8 June": None,  # closed
        "20 June": None,  # outside the calendar
        "31 June": None,
        "Sunday 5 July": None,
        "2026-07-05": None,
    },
    find_time: {
        "14:00": "14:00",
        "09:00": "09:00",
        "9:00": "09:00",
        "2 pm": "14:00",
        "2:30 PM": "14:30",
        "12am": "00:00",
        "12 pm": "12:00",
    },
}
# None of these is in the format of the tools. A person can read some of them, and that is no reason to add them:
# a shop that reads a little more each time ends up with a wrong day.
SENT_BACK = {
    find_day: "2027-06-05|2019-06-05|5 June 2025|5 June 2027|June 5, 2027|5th June 2027|06/05/2027|Friday 5 June 2030|2026-13-06|6/5|06/05/2026|5/2026|06-05|6-5-2026|06 05 2026|Friday 5/6|Friday 12.06"
    "|3-13 June|June 9-10|5 or 6 June|5 June or 6 June|today or tomorrow|Friday, not today|Thursday or Friday"
    "|next Friday|Friday next week|next week|a week from today|the day after tomorrow|Friday|the 5th|9|Friday 9"
    "|the 5th in July|the first Friday in July|Friday 5 June 1400|Friday 5 June, 9-11|Friday 5 June 14:00|maybe|",
    find_time: "9|3|9-11|9:00-11:00|9 or 10|after 14:00|2:00 afternoon|9.30|noon|half past 9|22 am|0 pm|25:00|9:75|Friday 5 June 14:00"
    "|2026-06-05T14:00:00-04:00|",
}
# What the assistant hears about a day that it cannot have. The help has to speak of other years: from the
# example alone the model would leave the year out, and book June 2026 for a customer who wants June 2027.
HELP = (
    "write the day like this and add nothing: 'Friday 5 June'. It is always a day in 2026, and our calendar is"
    " 3 to 13 June 2026. If the customer wants another year, do not book: say that we cannot book it yet"
)
ANSWERS = {
    ("Friday 5 June", "19:00"): "Friday 5 June 19:00 is not open",
    ("Friday 10 June", "16:00"): "Wednesday 10 June 16:00 is not open",
    ("Monday 8 June", "14:00"): "Monday 8 June 14:00 is not open",
    ("Friday 5 June", "2"): "write the time like this and add nothing: '14:00'",
}
CLOSED = "closed, or outside the calendar (3 to 13 June)"
OPEN = {
    "Friday 5 June": {"day": "Friday 5 June", "open": ["09:00", "14:00", "16:00"]},
    "Friday 10 June": {"day": "Wednesday 10 June", "open": ["09:00", "11:00", "14:00"]},
    "Monday 8 June": {"day": "Monday 8 June", "open": [], "note": CLOSED},
}
for text in SENT_BACK[find_day].split("|"):
    ANSWERS[text, "14:00"] = HELP
    OPEN[text] = {"ok": False, "error": HELP}


def sent_back(read, text: str) -> bool:
    try:
        read(text)
    except Unclear:
        return True
    return False


wrong = [
    f"{read.__name__}({text!r}) is not {want!r}"
    for read, table in READ.items()
    for text, want in table.items()
    if sent_back(read, text) or read(text) != want
] + [
    f"{read.__name__}({text!r}) is read, and should be sent back"
    for read, texts in SENT_BACK.items()
    for text in texts.split("|")
    if not sent_back(read, text)
]
for (day, time), want in ANSWERS.items():
    for tool, more in (
        ("book", {"job": "a new chain", "name": "Lee Park"}),
        ("move_booking", {"ref": "R-201"}),
    ):
        got = Shop().call(tool, {"day": day, "time": time, **more})
        if got != {"ok": False, "error": want}:
            wrong.append(f"{tool} on {day} at {time} answers {got}")
for day, want in OPEN.items():
    if (got := Shop().call("open_slots", {"day": day})) != want:
        wrong.append(f"open_slots on {day} answers {got}")
print("\n".join(wrong) or "the shop reads its own format, and sends the rest back")
sys.exit(bool(wrong))
