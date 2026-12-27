"""Do the shop's tools understand the days and times that a model may write, and ask when they cannot know?

.venv/bin/python series/ai-evals/checks/days.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

from shop import Unclear, find_day, find_time  # noqa: E402

TODAY, THURSDAY, FRIDAY = "Wednesday 3 June", "Thursday 4 June", "Friday 5 June"
ASKS = "asks"
DAYS = {
    "Friday 5 June": FRIDAY,
    "Friday 5 June 2026": FRIDAY,
    "Friday 5 June, 9-11": FRIDAY,
    "Wednesday 3 June 2026 - 17:00": TODAY,
    "Friday 5 June 9.30": FRIDAY,
    "2026-06-05T14:00:00-04:00": FRIDAY,
    "2026-06-05": FRIDAY,
    "2026-06-05 14:00": FRIDAY,
    "2026\u201106\u201105": FRIDAY,
    "2024-06-05": None,
    "2026-07-05": None,
    "06 05 2026": ASKS,
    "6/5": ASKS,
    "Friday 5/6": ASKS,
    "Friday 12.06": ASKS,
    "5/2026": ASKS,
    "6 / 5": ASKS,
    "06-05": ASKS,
    "6-5-2026": ASKS,
    "2026/06/05": ASKS,
    "3-13 June": ASKS,
    "3 - 13 June": ASKS,
    "June 3-13": ASKS,
    "June 5 or 6": ASKS,
    "June 9-10": ASKS,
    "5 or 6 June": ASKS,
    "5 June or 6 June": ASKS,
    "today or tomorrow": ASKS,
    "Friday, not today": ASKS,
    "Thursday or Friday": ASKS,
    "Friday": FRIDAY,
    "this Friday": FRIDAY,
    "on Friday": FRIDAY,
    "Fri": FRIDAY,
    "Friday at 9": FRIDAY,
    "Friday 9am": FRIDAY,
    "Friday 14:00": FRIDAY,
    "Friday 9": ASKS,
    "9": ASKS,
    "the 5th": FRIDAY,
    "Friday the 12th": "Friday 12 June",
    "next Friday": ASKS,
    "Friday after next": ASKS,
    "a week from today": ASKS,
    "Friday the twelfth": ASKS,
    "June 5": FRIDAY,
    "June 5th, 2 pm": FRIDAY,
    "5th of June": FRIDAY,
    "Fri 5 Jun": FRIDAY,
    "5 Jun.": FRIDAY,
    "5-June": FRIDAY,
    "5\xa0June": FRIDAY,
    "Friday  5  June": FRIDAY,
    "Friday 5. June": FRIDAY,
    "June the 9th": "Tuesday 9 June",
    "14:00 on 5 June": FRIDAY,
    "2 p.m. on Friday 5 June": FRIDAY,
    "today": TODAY,
    "Today at 17:00": TODAY,
    "today, 5pm": TODAY,
    "tomorrow": THURSDAY,
    "tomorrow morning": THURSDAY,
    "tomorrow 9": ASKS,
    "the day after tomorrow": FRIDAY,
    "Friday next week": "Friday 12 June",
    "next week": ASKS,
    "Monday": None,
    "Sunday": None,
    "Monday 8 June": None,
    "Friday 10 June": "Wednesday 10 June",
    "Friday 6 June": "Saturday 6 June",
    "5 May": None,
    "May 5": None,
    "Sept. 5th": None,
    "5 September": None,
    "July 5, 2026": None,
    "the 5th in July": ASKS,
    "the first Friday in July": ASKS,
    "Friday in July": ASKS,
    "the Friday after 5 June": ASKS,
    "maybe Friday": ASKS,
    "Friday may work": ASKS,
    "5 June 2025": None,
    "Friday 5 June 2026 at 14:00": FRIDAY,
    "Friday 5 June at 9": FRIDAY,
    "": ASKS,
    "asap": ASKS,
    "None": ASKS,
    "June 31": None,
    "20 June": None,
    "30th": None,
    "Tuesday 9 June 10:00": "Tuesday 9 June",
    "saturday": "Saturday 6 June",
    "Friday, June 5": FRIDAY,
    "Friday (5 June)": FRIDAY,
    "June 2026": ASKS,
    "wedding": ASKS,
    "Friday 5 June, 2:00 PM - 3:00 PM": FRIDAY,
}
TIMES = {
    "14:00": "14:00",
    "2pm": "14:00",
    "2 p.m.": "14:00",
    "2:00 PM": "14:00",
    "9": "09:00",
    "at 9": "09:00",
    "09:00": "09:00",
    "17:00 please": "17:00",
    "9:00 please": "09:00",
    "12am": "00:00",
    "12 pm": "12:00",
    "12:30 a.m.": "00:30",
    "Friday 5 June 14:00": "14:00",
    "June 5, 2 pm": "14:00",
    "2026-06-05T14:00": "14:00",
    "2026-06-05T14:00:00": "14:00",
    "10": "10:00",
    "3": ASKS,
    "9-11": ASKS,
    "9:00-11:00": ASKS,
    "9 or 10": ASKS,
    "noon": ASKS,
    "": ASKS,
    "None": ASKS,
    "after 3": ASKS,
    "after 14:00": ASKS,
    "not before 14:00": ASKS,
    "5pm or 6pm": ASKS,
    "9.30": ASKS,
    "9:00 and": ASKS,
    "10:00 AM (Friday 5 June)": "10:00",
    "tomorrow 3pm": "15:00",
    "14:00:00": "14:00",
}


def answer(read, text: str) -> str | None:
    try:
        return read(text)
    except Unclear:
        return ASKS


wrong = [
    f"{text!r}: {answer(read, text)}, not {want}"
    for read, table in ((find_day, DAYS), (find_time, TIMES))
    for text, want in table.items()
    if answer(read, text) != want
]
print(
    "\n".join(wrong)
    or f"{len(DAYS)} days and {len(TIMES)} times are read as they should be"
)
sys.exit(bool(wrong))
