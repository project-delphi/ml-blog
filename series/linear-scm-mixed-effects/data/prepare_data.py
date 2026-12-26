"""Write the two small CSV files that the series reads, from their public copies.

    uv run --no-project --python 3.12 --with pandas --with truststore \
      python series/linear-scm-mixed-effects/data/prepare_data.py

nels88_schools.csv: 519 eighth-graders in 23 schools, the teaching subset of NELS:88
(National Education Longitudinal Study of 1988, US Department of Education) that Kreft and
de Leeuw use in "Introducing Multilevel Modeling" (1998). UCLA hosts it with the authors'
permission. The survey recorded weekly maths homework in bands, coded 0 to 7. The `hours`
column holds the middle of each band. The book's better-known ten-school file is a part of
this one. We don't use it, because one school alone decides its between-school slope.

hsb82.csv: 7,185 students in 160 high schools from High School and Beyond (1982, US
Department of Education), as shipped with the R package nlme (MathAchieve).
"""

from pathlib import Path

import pandas as pd
import truststore

truststore.inject_into_ssl()  # check certificates against the system's own store

HERE = Path(__file__).parent
NELS = "https://stats.oarc.ucla.edu/stat/examples/imm/imm23.dta"
HSB = "https://vincentarelbundock.github.io/Rdatasets/csv/nlme/MathAchieve.csv"

# none, under 1 hour, 1, 2, 3, 4-6, 7-9, 10 or more hours a week
HOURS = {0: 0, 1: 0.5, 2: 1, 3: 2, 4: 3, 5: 5, 6: 8, 7: 10}


def nels() -> pd.DataFrame:
    """The 23 schools, numbered 0 to 22 in the order of their survey ids."""
    raw = pd.read_stata(NELS, convert_categoricals=False)
    assert (raw.math == raw.math.round()).all()
    out = pd.DataFrame(
        {
            "school": raw.schid.rank(method="dense").astype(int) - 1,
            "survey_id": raw.schid.astype(int),
            "homework_band": raw.homework.astype(int),
            "hours": raw.homework.astype(int).map(HOURS),
            "parent_education": raw.parented.astype(int),
            "score": raw.math.astype(int),
        }
    )
    return out.sort_values("school", kind="stable")


def hsb() -> pd.DataFrame:
    """The 160 schools, numbered 0 to 159 in the order of their survey ids."""
    raw = pd.read_csv(HSB)
    out = pd.DataFrame(
        {
            "school": raw.School.rank(method="dense").astype(int) - 1,
            "family_ses": raw.SES,
            "score": raw.MathAch,
        }
    )
    return out.sort_values("school", kind="stable")


if __name__ == "__main__":
    nels().to_csv(HERE / "nels88_schools.csv", index=False)
    hsb().to_csv(HERE / "hsb82.csv", index=False)
