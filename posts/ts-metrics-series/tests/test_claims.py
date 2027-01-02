"""The numbers a page types by hand must be numbers that the page computes.

The body of a page prints its results from the saved artifacts. Three pieces of text
are typed, because the site shows them where no code runs: the description on the
listing card, the Takeaway, and the description of the cover for a reader who
cannot see it. When an experiment is run again and a result moves, the body follows
and these three do not. This file holds them to the body.
"""

import re

import numpy as np
import pages
import pytest
from ts_metrics_eval import artifacts
from ts_metrics_eval.report import num, pct

NAMES = sorted(path.name for path in pages.ROOT.glob("part-*.qmd")) + ["index.qmd"]
_READ: dict[str, pages.Page] = {}


def page_of(name: str) -> pages.Page:
    if name not in _READ:
        _READ[name] = pages.read(name)
    return _READ[name]


def plain(text: str) -> str:
    """A text without the addresses of its links, which hold numbers of their own."""
    text = re.sub(r"\]\([^)]*\)", "]", text)
    return re.sub(r"https?://\S+", " ", text)


def computed(page: pages.Page) -> str:
    """What the page prints outside its Takeaway and the description of its cover."""
    return plain(page.without(page.section("Takeaway"), page.alt()))


@pytest.mark.parametrize("name", NAMES)
def test_every_page_runs_and_has_the_parts_the_site_reads(name):
    page = page_of(name)
    assert page.meta("title") and page.meta("description")
    assert 60 <= len(page.section("Takeaway").split()) <= 120
    assert page.alt(), "the cover needs a description for a reader who cannot see it"
    assert page.body.count("{{< meta series-nav >}}") == 2
    # No inline value came out empty, and none is a leftover Python object.
    for expression, shown in page.values:
        assert shown.strip(), expression
        assert "np.float64" not in shown and "np.int64" not in shown, expression


@pytest.mark.parametrize("name", NAMES)
def test_the_takeaway_types_only_numbers_the_page_computes(name):
    page = page_of(name)
    missing = pages.unmatched(
        plain(page.section("Takeaway")), computed(page), tuple(DERIVED.get(name, ()))
    )
    assert missing == [], (
        f"{name}: the Takeaway types {missing}, the page never prints them"
    )


@pytest.mark.parametrize("name", NAMES)
def test_the_description_types_only_numbers_the_page_computes(name):
    page = page_of(name)
    missing = pages.unmatched(
        page.meta("description"), computed(page), tuple(DERIVED.get(name, ()))
    )
    assert missing == [], f"{name}: the description types {missing}"


@pytest.mark.parametrize("name", NAMES)
def test_the_cover_is_described_with_numbers_the_page_computes(name):
    page = page_of(name)
    if name == "index.qmd":
        # The guide's cover is Part 1's figure: same picture, same description.
        first = page_of("part-01-splits.qmd")
        cover = (pages.ROOT / "cover.png").read_bytes()
        assert cover == (pages.ROOT / "figs" / "part-01.png").read_bytes()
        assert page.alt() == first.alt()
        page = first
    missing = pages.unmatched(page.alt(), computed(page), tuple(DERIVED.get(name, ())))
    assert missing == [], f"{name}: the description of the cover types {missing}"


@pytest.mark.parametrize("name", NAMES)
def test_the_subtitle_counts_the_parts(name):
    page = page_of(name)
    parts = len(NAMES) - 1
    if name == "index.qmd":
        assert f"in {parts} parts" in page.meta("subtitle")
        assert f'series-length: "{parts} parts"' in page.front
    else:
        number = int(name.split("-")[1])
        assert page.meta("subtitle").startswith(f"Part {number} of {parts}:")
        assert f"order: {number}" in page.front


# ------------------------------------------------- numbers the body does not print
#
# A few typed numbers describe a picture, or are one step away from a printed one.
# Each is named here with the check that it is right, and the tests above let it by.


def lynx_counts() -> np.ndarray:
    stored = artifacts.load("widgets/part03")["series"]["lynx"]
    return np.repeat(stored["values"], stored["counts"])


def ridge_at_noon_plus(block: str) -> str:
    """The ridge's error 12 hours ahead, for forecasts made in one part of the day."""
    return num(artifacts.load("part06")["origin_hour"][block]["mae"]["ridge_rec"][11])


def example10() -> dict[str, np.ndarray]:
    stored = artifacts.load("part10")
    e, loud_at = stored["example"], stored["setup"]["loud_at"]
    gap = np.abs(np.array(e["y"]) - np.array(e["centre"]))
    return {
        "calm": gap[:loud_at],
        "loud": gap[loud_at:],
        "half": np.array(e["half"]),
        "one": np.array(e["one"]),
        "late": np.array(e["late"]),
    }


DERIVED = {
    "part-03-point-metrics.qmd": {
        # Description: the page prints the share at or below MAPE's favourite value.
        "90%": lambda: (
            pct(1 - artifacts.load("part03")["constant"]["lynx"]["share_below_mape"])
            == "90%"
        ),
        # Cover: "piled up below 1,000 with a long tail to 7,000".
        "1,000": lambda: np.mean(lynx_counts() < 1000) > 0.5,
        "7,000": lambda: 6500 < lynx_counts().max() <= 7000,
    },
    "part-04-quantiles-intervals.qmd": {
        "81.5%": lambda: (
            pct(
                artifacts.load("part04")["table"]["births"]["climate"]["0.8"][
                    "coverage"
                ],
                1,
            )
            == "81.5%"
        ),
    },
    "part-06-horizons.qmd": {
        "2.58": lambda: ridge_at_noon_plus("morning") == "2.58",
        "2.25": lambda: ridge_at_noon_plus("evening") == "2.25",
    },
    "part-10-stress-tests.qmd": {
        # Cover: the outcomes "stay within 7 ... and within 17", the clean interval is
        # "2.6 either side of the centre, then 7.7", one spread "4.0 either side",
        # and the late forecast "dips 8 below".
        "17": lambda: 16 < example10()["loud"].max() <= 17,
        "2.6": lambda: num(example10()["half"].min(), 1) == "2.6",
        "7.7": lambda: num(example10()["half"].max(), 1) == "7.7",
        "4.0": lambda: num(float(example10()["one"]), 1) == "4.0",
        "8": lambda: num(-example10()["late"].min(), 0) == "8",
    },
}


@pytest.mark.parametrize(
    ("name", "token"),
    [(name, token) for name, found in DERIVED.items() for token in found],
)
def test_a_typed_number_that_the_body_does_not_print_is_right(name, token):
    page = page_of(name)
    typed = " ".join([page.meta("description"), page.section("Takeaway"), page.alt()])
    assert token in pages.numbers(typed), (
        f"{name} no longer types {token}: drop its check"
    )
    assert DERIVED[name][token]()


# --------------------------------------------------------- claims made in words


def test_part_1_counts_its_shortcuts_and_folds():
    p, page = artifacts.load("part01"), page_of("part-01-splits.qmd")
    assert len(p["leaks"]) == 8
    assert "eight shortcuts" in page.meta("description")
    assert f"{p['setup']['folds']} origins" in page.meta("description")


def test_part_2_every_baseline_is_the_best_somewhere():
    p, page = artifacts.load("part02"), page_of("part-02-baselines-scaled-errors.qmd")
    baselines = [m for m in p["methods"] if m != "ridge"]
    assert len(p["series"]) == 8 and len(baselines) == 4
    best = {}
    for name, series in p["series"].items():
        lowest = min(series["mase"][m] for m in baselines)
        best[name] = {m for m in baselines if series["mase"][m] == lowest}
    assert set().union(*best.values()) == set(baselines)
    assert "each of four baselines" in page.section("Takeaway")
    assert "On eight classic series every baseline is the best one somewhere" in (
        page.meta("description")
    )
    # "A MASE below 1 turns out to be neither needed nor enough": both cases exist.
    lynx, births = p["series"]["lynx"], p["series"]["births"]
    assert lynx["mase"]["ridge"] > 1 and lynx["relative"] < 1  # not needed
    wool = p["series"]["woolyrnq"]
    assert round(wool["mase"]["ridge"], 2) <= 1.0 and wool["relative"] > 1  # not enough
    assert births["mase"]["ridge"] < 1


def test_part_6_six_times_better_and_no_better_from_hour_21():
    p, page = artifacts.load("part06"), page_of("part-06-horizons.qmd")
    S = p["summary"]
    assert num(S["snaive"]["at"]["1"] / S["ridge_rec"]["at"]["1"], 0) == "6"
    runs = [S[k]["behind"]["runs"][0] for k in S if k != "snaive"]
    # Every model is behind the same hour yesterday from its own first hour to hour 24.
    assert all(end == 24 for _, end in runs)
    assert max(start for start, _ in runs) == 21
    for text in (page.meta("description"), page.section("Takeaway")):
        assert "six times better" in text
        assert "none beats it from hour 21 to hour 24" in text


def test_part_9_seven_rules_crown_three_methods():
    p, page = artifacts.load("part09"), page_of("part-09-many-series.qmd")
    weekly = p["rules"]["m4_weekly"]
    shown = [
        ("mae", "mean"), ("mae", "median"), ("scaled", "mean"), ("scaled", "median"),
        ("mae", "gmean"), ("mae", "rank"), ("mae", "best"),
    ]  # fmt: skip
    winners = [weekly[error][rule]["winner"] for error, rule in shown]
    firm = [weekly[error][rule]["winner_first"] for error, rule in shown]
    assert len(shown) == 7 and len(set(winners)) == 3
    assert sum(f < 2 / 3 for f in firm) == 4
    # The two firm verdicts that disagree: mean rank and the share of series won.
    assert weekly["mae"]["rank"]["winner"] != weekly["mae"]["best"]["winner"]
    assert (
        min(
            weekly["mae"]["rank"]["winner_first"], weekly["mae"]["best"]["winner_first"]
        )
        > 0.9
    )
    assert p["top"] == 10
    takeaway = page.section("Takeaway")
    assert "seven rules crowned three methods" in takeaway
    assert "showed four verdicts to be weak, and two firm ones to disagree" in takeaway
    assert "ten series carried" in takeaway
    # "Forecasting no sales had the lowest MAE" on the car parts.
    methods = p["zeros"]["methods"]
    lowest = min(methods, key=lambda m: methods[m]["mae"])
    assert (
        p["zeros"]["labels"][lowest].lower().startswith(("zero", "no sales", "nothing"))
    )


def test_part_10_point_metrics_ring_as_for_a_clean_forecast_and_none_catches_all():
    w, page = artifacts.load("widgets/part10"), page_of("part-10-stress-tests.qmd")
    metrics, alarm = w["metrics"], w["alarm"]
    point = [metrics.index(m) for m in ("mae", "rmse", "bias")]
    for fault in ("narrow", "wide", "one"):
        for row in w["faults"][fault]["power"]["whole"]:
            assert all(row[i] == alarm for i in point), fault
    shown = {k: f["power"]["whole"][f["shown"]] for k, f in w["faults"].items()}
    for i, metric in enumerate(metrics):
        assert min(row[i] for row in shown.values()) < 0.5, metric
    takeaway = page.section("Takeaway")
    assert (
        "rang for three faults of the spread exactly as often as for the clean"
        in takeaway
    )
    assert "No metric caught everything." in takeaway
    # The sizes typed in the Data section are the sizes of the tables.
    data = page.section("Data")
    sizes = {k: f["sizes"][f["shown"]] for k, f in w["faults"].items()}
    assert sizes == {
        "shift": "0.2 sd too high", "narrow": "spread × 0.8", "wide": "spread × 1.25",
        "one": "loud noise × 3", "late": "jump of 4 sd", "input": "weight of 0.3 sd",
    }  # fmt: skip
    for typed in (
        "0.2 sd too high",
        "by 0.8, or by 1.25",
        "a 4 sd jump",
        "learns 30%",
        "weight of 0.3 sd",
    ):
        assert typed in data, typed
    assert artifacts.load("part10")["setup"]["learn"] == 0.3


def test_part_11_the_worst_month_fell_below_all_five_intervals():
    p, w = artifacts.load("part11"), artifacts.load("widgets/part11")
    page = page_of("part-11-portfolio.qmd")
    assert (
        "The month after 7 February 2020 fell below the interval of all five."
        in page.body
    )
    k = w["days"].index("2020-02-07")
    low = w["levels"].index(0.1)
    month = list(w["horizons"]).index("month")
    assert len(w["labels"]) == 5
    for model in w["labels"]:
        assert w["outcome"][month][k] < w["quantiles"][model][month][k][low], model
    assert len(p["stocks"]["chosen"]) == len(p["stocks"]["hindsight"]) == 10
    assert (
        p["setup"]["first_day"][:4] == "2007" and p["setup"]["last_day"][:4] == "2026"
    )
    assert "ten large stocks over twenty years" in page.section("Takeaway")
