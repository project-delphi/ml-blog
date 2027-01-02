"""How the pages print numbers and tables."""

import pytest
from ts_metrics_eval import report


@pytest.mark.parametrize(
    ("value", "digits", "text"),
    [
        (60.25, 1, "60.3"),  # a tie goes away from zero, as in the widgets
        (-60.25, 1, "−60.3"),
        (0.125, 2, "0.13"),
        (2.5, 0, "3"),
        (1234.5, 0, "1,235"),
        (12345.678, 1, "12,345.7"),
        (-0.001, 2, "0.00"),  # no minus sign on a zero
        (0.0, 1, "0.0"),
        (None, 2, "undefined"),
        (float("nan"), 2, "undefined"),
        (float("inf"), 2, "∞"),
    ],
)
def test_num(value, digits, text):
    assert report.num(value, digits) == text


def test_pct_is_a_share_times_a_hundred():
    assert report.pct(0.6025, 1) == "60.3%"
    assert report.pct(0.5) == "50%"
    assert report.pct(-0.071, 1) == "−7.1%"


def test_table_gives_each_column_dashes_as_long_as_its_longest_cell():
    text = report.table(
        [["a long first cell", "1"], ["b", "22"]], ["Name", "Count"]
    ).data
    header, rule, first, second = text.splitlines()
    assert header == "| Name | Count |"
    assert rule == "| :" + "-" * 17 + " | " + "-" * 5 + ": |"
    assert first == "| a long first cell | 1 |"
    assert second == "| b | 22 |"


def test_table_prints_the_reference_row_in_bold_and_wants_every_heading():
    text = report.table([["x", "1"], ["y", "2"]], ["A", "B"], bold=1).data
    assert text.splitlines()[-1] == "| **y** | **2** |"
    with pytest.raises(ValueError):
        report.table([["x", "1"]], ["A", " "])


def test_notice_is_empty_unless_a_stand_in_was_used():
    real = {"meta": {"data": {"lynx": {"source": "download"}}}}
    fake = {"meta": {"data": {"lynx": {"source": "synthetic"}}}}
    assert report.notice(real).data == ""
    assert "lynx" in report.notice(real, fake).data
    assert "callout-warning" in report.notice(fake).data
    # A page asks this before it asserts what only the real series shows.
    assert report.real(real) and report.real() and not report.real(real, fake)


def test_table_prints_chosen_cells_in_bold():
    text = report.table(
        [["x", "1", "5"], ["y", "2", ""]], ["A", "B", "C"], bold=[(0, 1), (1, 2)]
    ).data
    body = text.splitlines()[2:]
    assert body[0] == "| x | **1** | 5 |"
    # An empty cell is left empty: bold marks around nothing would print as stars.
    assert body[1] == "| y | 2 |  |"
