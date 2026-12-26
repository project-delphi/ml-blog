"""Write widgets/data.js and checks/expected.json from the posts' own functions.

    .venv-linear-scm/bin/python series/linear-scm-mixed-effects/checks/make_widget_data.py

data.js holds the students that the widgets draw, so a widget and the cell beside it work on
the same numbers. expected.json holds what the posts' estimators make of them, for
check_model.mjs to compare with the widgets' JavaScript. No widget draws High School and
Beyond, so its 160 schools go into expected.json, as a harder test of the same code.
"""

import json

import numpy as np

from posts import ROOT, SLUGS, run

HOME = ROOT / "series" / "linear-scm-mixed-effects"


def school_sums(y, x, school) -> list[list[float]]:
    """n, both averages, and the sums of squares and products around them, per school."""
    n = np.bincount(school)
    xm, ym = np.bincount(school, x) / n, np.bincount(school, y) / n
    dx, dy = x - xm[school], y - ym[school]
    sums = [np.bincount(school, v) for v in (dx * dx, dx * dy, dy * dy)]
    return [
        [int(row[0]), *(round(float(v), 5) for v in row[1:])]
        for row in zip(n, xm, ym, *sums)
    ]


def students(y, x, school, places: int) -> dict:
    return {
        "school": [int(j) for j in school],
        "hours": [round(float(v), places) for v in x],
        "score": [round(float(v), places) for v in y],
    }


def main() -> None:
    two = run(SLUGS[1])[0]  # worlds A and B, and the real students
    hsb = np.genfromtxt(HOME / "data" / "hsb82.csv", delimiter=",", names=True)
    hsb = (hsb["score"], hsb["family_ses"], hsb["school"].astype(int))
    data = {
        "A": students(*two["A"], 3),
        "B": students(*two["B"], 3),
        "nels": students(*two["real"], 1),
    }
    body = ",\n".join(
        f"  {k}: {json.dumps(v, separators=(',', ':'))}" for k, v in data.items()
    )
    (HOME / "widgets" / "data.js").write_text(
        "/* data.js -- written by checks/make_widget_data.py; do not edit.\n"
        " * A and B are the posts' two simulated worlds, and nels the 519 real students. */\n"
        f'"use strict";\nvar LS_DATA = {{\n{body}\n}};\n'
    )

    expected = {"slopes": {k: two["three_slopes"](*two[k]) for k in ("A", "B", "real")}}
    three = run(SLUGS[2])[0]
    four = run(SLUGS[3])[0]
    five = run(SLUGS[4])[0]
    for name, d in {
        "A": two["A"],
        "B": two["B"],
        "nels": two["real"],
        "hsb": hsb,
    }.items():
        sigma2, tau2 = three["spreads"](*d)
        theta = three["dial"](*d)
        b, pi = four["mundlak"](*d)
        expected[name] = {
            "pooled": three["pooled_ols"](*d),
            "re": three["random_effects"](*d),
            "re_intercept": three["fit_at"](theta, d[0], [d[1]], d[2])[0],
            "within": three["fixed_effects"](*d),
            "mundlak": b,
            "pi": pi,
            "sigma2": sigma2,
            "tau2": tau2,
            "theta": [theta.min(), theta.max()],
            "half": three["fit_at"](0.5, d[0], [d[1]], d[2])[1],
        }
    expected["hsb"]["schools"] = school_sums(*hsb)
    expected["varying"] = {
        "slope": list(five["slope"]),
        "se": list(five["se"]),
        "tau1": five["tau1"],
        "at0": list(five["average_effect"](five["slope"], five["se"], 0.0)[:2]),
        "at": list(five["average_effect"](five["slope"], five["se"], five["tau1"])[:2]),
        "gaps0": five["gaps"](five["slope"], five["se"], 0.0),
    }
    text = json.dumps(expected, default=float)
    (HOME / "checks" / "expected.json").write_text(text + "\n")
    print("wrote widgets/data.js and checks/expected.json")


if __name__ == "__main__":
    main()
