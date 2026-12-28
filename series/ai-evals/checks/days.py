"""Do the shop's tools read the days and times in their own format, and send everything else back?

.venv/bin/python series/ai-evals/checks/days.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from shop import Unclear, find_day, find_time  # noqa: E402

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
        "2027-06-05": None,  # another year, and not "write it without the year"
        "Saturday 5 June 2027": None,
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
    find_day: "6/5|06/05/2026|5/2026|06-05|6-5-2026|06 05 2026|Friday 5/6|Friday 12.06"
    "|3-13 June|June 9-10|5 or 6 June|5 June or 6 June|today or tomorrow|Friday, not today|Thursday or Friday"
    "|next Friday|Friday next week|next week|a week from today|the day after tomorrow|Friday|the 5th|9|Friday 9"
    "|the 5th in July|the first Friday in July|Friday 5 June 1400|Friday 5 June, 9-11|Friday 5 June 14:00|maybe|",
    find_time: "9|3|9-11|9:00-11:00|9 or 10|after 14:00|2:00 afternoon|9.30|noon|half past 9|22 am|0 pm|25:00|9:75|Friday 5 June 14:00"
    "|2026-06-05T14:00:00-04:00|",
}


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
print("\n".join(wrong) or "the shop reads its own format, and sends the rest back")
sys.exit(bool(wrong))
