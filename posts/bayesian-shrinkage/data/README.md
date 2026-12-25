# Data

`src/prepare_data.py` downloads and trims both files. A render never downloads.

- `radon_mn_basements.csv`: 766 basement radon readings (pCi/L) in Minnesota's 85
  counties, from the State/EPA Residential Radon Survey run by the Minnesota Department
  of Health in 1987–88. Source: `srrs2.dat`, the survey file used by Gelman and Hill, as
  kept in `pymc-devs/pymc-examples`. First-floor readings are dropped. The survey's
  sampling weights are not used.
- `baseball_1970.csv`: hits in the first 45 at-bats of 1970 and the average over the
  rest of the season for 18 batters. Source: `EfronMorris` in the R package `pscl`,
  transcribed from Efron and Morris (1975).

**Williams is Walt, not Billy.** `pscl` names him Billy Williams, but lists Chicago in
the American League with 270 remaining at-bats. Billy played for the Cubs, in the
National League. The `efron-morris-75-data.tsv` copy used in many tutorials goes further
and carries Billy's 591 remaining at-bats and .330 average, which overstates the error
of the raw averages. The published figure is .256.
