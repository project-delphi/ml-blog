"""Does the shop understand the days that a model may write, and ask when it cannot know?

.venv/bin/python series/ai-evals/checks/days.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from shop import Unclear, find_day  # noqa: E402

TODAY, THURSDAY, FRIDAY = "Wednesday 3 June", "Thursday 4 June", "Friday 5 June"
ASKS = "asks"
WANT = {
    "Friday 5 June": FRIDAY,
    "Friday 5 June 2026": FRIDAY,
    "Friday 5 June, 9-11": FRIDAY,
    "Wednesday 3 June 2026 - 17:00": TODAY,
    "Friday 5 June 9.30": FRIDAY,
    "2026-06-05T14:00:00-04:00": FRIDAY,
    "2026-06-05": FRIDAY,
    "2026\u201106\u201105": FRIDAY,
    "2024-06-05": None,
    "2026-07-05": None,
    "06 05 2026": ASKS,
    "6/5": ASKS,
    "Friday 5/6": ASKS,
    "5/2026": ASKS,
    "6 / 5": ASKS,
    "06-05": ASKS,
    "6-5-2026": ASKS,
    "2026/06/05": ASKS,
    "3-13 June": ASKS,
    "5 or 6 June": ASKS,
    "5th and 6th June": ASKS,
    "Friday": FRIDAY,
    "this Friday": FRIDAY,
    "Friday at 9": FRIDAY,
    "Friday 9am": FRIDAY,
    "Friday 14:00": FRIDAY,
    "Friday 9": ASKS,
    "9": ASKS,
    "the 5th": FRIDAY,
    "Friday the 12th": "Friday 12 June",
    "June 5": FRIDAY,
    "June 5th, 2 pm": FRIDAY,
    "5th of June": FRIDAY,
    "Fri 5 Jun": FRIDAY,
    "June the 9th": "Tuesday 9 June",
    "14:00 on 5 June": FRIDAY,
    "at 9 on Friday 5 June": FRIDAY,
    "today": TODAY,
    "Today at 17:00": TODAY,
    "tomorrow": THURSDAY,
    "tomorrow 9": THURSDAY,
    "the day after tomorrow": FRIDAY,
    "Friday next week": "Friday 12 June",
    "next week": ASKS,
    "Monday": None,
    "Sunday": None,
    "Monday 8 June": None,
    "Sunday 8 June": None,
    "Friday 10 June": "Wednesday 10 June",
    "Friday 6 June": "Saturday 6 June",
    "5 May": None,
    "Friday 5 May": None,
    "May 5": None,
    "maybe Friday": FRIDAY,
    "Friday may work": FRIDAY,
    "5 June 2025": None,
    "Friday 5 June 2026 at 14:00": FRIDAY,
    "": ASKS,
    "asap": ASKS,
    "None": ASKS,
    "Thursday or Friday": ASKS,
    "June 31": None,
    "20 June": None,
    "30th": None,
    "Tuesday 9 June 10:00": "Tuesday 9 June",
    "saturday": "Saturday 6 June",
    "5 June or 6 June": FRIDAY,
    "Friday, June 5": FRIDAY,
    "Friday (5 June)": FRIDAY,
    "Friday 5. June": ASKS,
}


def answer(text: str) -> str | None:
    try:
        return find_day(text)
    except Unclear:
        return ASKS


wrong = [
    f"{t!r}: {answer(t)}, not {day}" for t, day in WANT.items() if answer(t) != day
]
print("\n".join(wrong) or f"{len(WANT)} ways to name a day are read as they should be")
sys.exit(bool(wrong))
