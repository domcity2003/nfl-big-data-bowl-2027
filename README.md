# Game Speed Beyond the 40 Repeats

**The fastest speed a player ever recorded tends to rise with playing time.** I built an equal-snap measure to compare top speeds at the same playing exposure, then tested which speed measure best forecasts the rest of a season.

[Read the study](writeup/writeup.md) · [Open the executed notebook](notebook/nfl-bdb-2027.executed.ipynb) · [See the analysis plan](docs/preregistration.md)

![Two safeties’ selected play paths and their seasonal game speeds relative to predictions from the 40, height and weight](figures/fig1_hero_field.png)

*Two hand-picked plays illustrate the question. The estimates below come from the full eligible samples. [Watch both plays at game speed](figures/fig1_hero_play.gif).*

| Scouting question | What the study found |
| --- | --- |
| How can I compare top speeds across players with different snap counts? | Use the expected fastest play in 100 randomly selected plays. Compared with the raw maximum, it improved next-season speed correlation by **0.16** (95% CI 0.07 to 0.24, 136 players). |
| Does a player’s gap from his 40-based expectation persist? | The gap repeated across the first two seasons at **partial r = 0.42** (95% CI 0.23 to 0.59, 114 players). |
| What can I forecast after week 9? | Adding first-half 95th-percentile game speed to the 40 and size cut held-out late-season forecast error by **0.146 mph** (95% CI 0.084 to 0.205, 151 players). |

## How I tested it

I started with 510 prospects from the 2023–2025 classes and used 10 Hz Combine and regular-season tracking. The equal-snap measure is an exact expected maximum over a fixed sample of 100 plays, so a player with more snaps gets the same number of opportunities in the comparison. Forecasts target late-season 90th-percentile speed. The study covers players with enough tracked snaps and uses week 9 as its forecast checkpoint. Role, scheme and the minimum snap requirement limit how far the estimates generalize. See the [data notes](docs/data-notes.md) and [analysis plan](docs/preregistration.md) for inclusion rules, controls and deviations.

## Review or reproduce

- The [executed notebook](notebook/nfl-bdb-2027.executed.ipynb) provides saved results. The [source notebook](notebook/nfl-bdb-2027.ipynb) and [Python analysis scripts](scripts/) are available for inspection.
- For a full rerun, obtain the official tracking data through Kaggle and place the CSV files under `data/`. Use Python 3.12 and install [the pinned dependencies](requirements.txt) with `python -m pip install -r requirements.txt`. The [notebook handoff](docs/handoffs/notebook.md) describes the workflow. The data directory is ignored by Git.
- The v3.4 write-up was submitted to the Open Track on October 13, 2026. It carries forward the executed analysis from v3.3 with revised prose and figure labels. [Kaggle entry](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/writeups/game-speed-beyond-the-40-repeats)
