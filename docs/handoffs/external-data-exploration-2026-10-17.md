# External data: what changes the research opportunity

2026-10-17 (US Central). Codex (GPT-6). Exploratory research, separate from the submitted writeup.

The 2026 Big Data Bowl adds actual opponent geometry, and it is now downloaded and analyzed. This first exploration does not establish a stronger winning thesis. It supplies one receiver lead, useful measurement checks, and several reasons to reject easy extensions. The current writeup and submission were left intact.

## What the current rules permit

I read the live [2027 rules](https://www.kaggle.com/competitions/nfl-big-data-bowl-2027/rules), Data tab and public Code listing on October 17. Section 2.6 permits external data that is public and equally accessible at no cost, or meets the host's reasonable-access/minimal-cost test. I prioritized free sources with explicit provenance. Section 2.5 also distinguishes input-data licences from the winning code licence. External-data permission does not remove source-specific terms or the restriction on redistributing competition rows.

The live Data tab still lists nine competition CSVs, covering 510 prospects from 2023–2025. The public Code list includes speed-transfer, tracking-reliability, route-geometry and agility papers. That observation supports the concern about crowded questions; it is not a count of all competitors or an assessment of their submissions.

The supplied tracking remains necessary. External outcomes alone cannot replace the required Combine-sensor-to-NFL link.

## Sources inspected and their value

| Source | What it adds | Actual status | Research judgment |
|---|---|---|---|
| [BDB 2027 Public Enrichment: IDs, Snaps, Outcomes](https://www.kaggle.com/datasets/dariushafshar/bdb-2027-public-enrichment) | Player ID crosswalk, season-specific offensive/defensive/special-teams snaps, roster availability and production | Downloaded its ZIP and inspected documentation, provenance and tables. The crosswalk matches 509/510 competition prospects; only Roc Taylor is unmatched. | Use the crosswalk and denominators. Its existing companion notebook already studies speed versus playing time, including special teams; that broad thesis is occupied. |
| [FTN charting via nflverse](https://nflreadr.nflverse.com/reference/load_ftn_charting.html) | Screen, play-action, RPO, motion, no-huddle, catchability, contested catches, QB movement, rush numbers and read codes | Downloaded 2023–2025 Parquet files; joined and analyzed. CC BY-SA 4.0, credit FTN Data via nflverse. | Best accessible context source. Read-code meanings need reconciliation before interpreting first versus later reads. |
| [FTN participation via nflverse](https://nflreadr.nflverse.com/reference/load_participation.html) | All on-field identities, personnel, pressure and time to throw | Downloaded 2023–2025, joined and checked membership. CC BY-SA 4.0. | Adds opponent identities, not their coordinates or assigned matchups. Time to throw is not an independent cause: pressure can change it. |
| [nflverse play-by-play](https://github.com/nflverse/nflverse-data/releases/tag/pbp) | QB/receiver identities, dropbacks, outcomes, air yards and play identifiers | Downloaded 2023–2025 and joined. nflverse repository CC BY 4.0; retain upstream attribution. | Necessary foundation for joins and outcome checks, unlikely to differentiate the paper by itself. |
| [2026 Bowl analytics tracking](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/data) | Other route runners and coverage defenders, pre-throw geometry and ball landing location | Downloaded the official 37-file archive after Dominic signed in and explicitly approved acceptance of the separate rules. Analyzed all 18 input/output pairs: 14,108 tracked plays from **2023**. The supplementary file also includes 2024 plays, but those do not establish tracking coverage. | Most useful new measurement source, with a material sample limit: only 15–18 players enter the tested sensor-to-flight comparisons. It cannot by itself provide cross-class replication for 2024/2025 prospects. |
| [CollegeFootballData](https://api.collegefootballdata.com/getting-started) | Pre-draft college production, recruiting and experience | Inspected official access and availability documentation; requires a free API key. No account created or data pulled. | Useful for prospect context and stronger baselines. It does not repair missing opponent geometry; second priority. |
| PFR/Over The Cap-derived public mirrors | Historical Combine, Approximate Value and contract outcomes | Inspected the enrichment pack's source exclusions; no new source-rights verification or analysis performed. | Defer until the desired question requires them and use terms are verified. A freely hosted copy is not proof of reusable rights. |

Participation is published after each season, not live during the season, according to the [maintainer's schedule](https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html). Any live-use claim must reflect that limitation.

## Join checks completed

Population: regular-season `player_play` rows with `play_nullified_by_penalty == N`. Every external join preserves that row count, with uniqueness assertions on each external play key.

| Season | Eligible player-plays | PBP matches | FTN participation matches | FTN charting matches | Listed on external offence or defence |
|---|---:|---:|---:|---:|---:|
| 2023 | 37,644 | 37,644 | 37,644 | 37,644 | 37,644 |
| 2024 | 82,378 | 82,378 | 82,378 | 82,378 | 82,378 |
| 2025 | 120,390 | 120,390 | 120,390 | 120,390 | 120,339 |
| Total | 240,412 | 240,412 | 240,412 | 240,412 | 240,361 |

All 7,843 competition target records agree with the external targeted receiver ID. The 51 membership disagreements are retained as a disclosed exception; their presence does not change the play-level charting join. No nearest-name matching is used. The crosswalk improved ID coverage from 485 players in the standalone nflverse player file to 509.

## Results of the first analysis

### Receiver YAC is the strongest lead, with a narrower interpretation than the headline suggests

Across **43 receivers and 2,877 completed targets**, Combine sensor top speed correlates with YAC above expectation at **partial r = -0.62, 95% player-bootstrap CI -0.79 to -0.28**. Controls are height, weight, draft class, log draft pick and an undrafted indicator. Receivers need at least 15 catches with an expected-YAC value. Each receiver has equal weight.

This is the only pair passing BH q < 0.05 in the **108-pair exploratory family** (q = 0.0051). The six sensor traits and all tested outcomes are exported, including the failures. This was a search, not a preregistered prediction. Bootstrap intervals after selection are nominal and do not provide independent confirmation.

The base YAC and expected-YAC fields were already supplied by the competition. The new charting enables the screen, catchability and contested-catch checks; the core correlation is not an external-data discovery by itself.

| Same-speed association with… | Partial r | 95% interval | Receivers |
|---|---:|---:|---:|
| Raw YAC per catch | -0.15 | -0.43 to +0.14 | 43 |
| Expected YAC per catch | +0.15 | -0.21 to +0.41 | 43 |
| YAC minus expected YAC | -0.62 | -0.79 to -0.28 | 43 |
| YAC minus expectation, screens excluded | -0.53 | -0.75 to -0.16 | 42 |
| YAC minus expectation, contested catches excluded | -0.49 | -0.76 to -0.22 | 41 |

Adding the official 40 changes the main partial correlation to -0.42; this additional adjustment does not have an interval in the current output. Adding mean air yards, screen share and contested-catch share gives -0.62. Dropping any single receiver leaves the original partial r between -0.66 and -0.48. All raw-versus-expected comparisons use the same completed targets with observed expected YAC; 275 of the full 4,096 completed WR targets lack that model field and are excluded from this comparison.

The class-specific raw correlations are -0.61 (19 receivers, 2023), -0.07 (15, 2024) and -0.83 (9, 2025). The 2024 result is a material weakness. These are different calculations from the pooled adjusted estimate and are reported as a replication warning, not pooled evidence of three confirmations.

**Interpretation:** the expectation model and the catch situations matter. The NFL describes expected-YAC modeling as using tracking geometry and movement ([NGS background](https://www.nfl.com/news/next-gen-stats-intro-to-expected-rushing-yards)). The current analysis cannot distinguish model calibration, selection into catches, route usage, or a repeatable player trait. It does not establish that faster receivers are worse after the catch. A possible research question is whether commonly used residual outcomes obscure how athleticism creates opportunity before a catch. That question needs independent evidence before it earns a thesis.

### QB movement changes the context of an offensive lineman's pressure rate

For **63 linemen** with at least 20 recorded pass-block opportunities in each QB-movement category, the equal-player mean pressure-allowed rate is **13.27% when the QB moves out of pocket versus 7.92% otherwise**. The mean within-player difference is **5.35 percentage points, 95% player-bootstrap CI 4.20 to 6.52**.

This supports contextual evaluation, but the comparison is descriptive. A pressure can force the QB out of the pocket; longer plays, opponent quality and other selection also differ. It does not show that moving the QB causes worse blocking, or justify adjusting a prospect's grade by that difference.

Other paired context pilots were weak: receiver separation differs by +0.08 yards for a moving QB (95% CI -0.03 to +0.20; 56 receivers); DL pressure differs by +0.55 percentage points on no-huddle plays (95% CI -0.89 to +2.10; 47 rushers).

### Adding six broad sensor traits does not establish a better outcome predictor

I compared a fixed ridge baseline using height, weight, draft pick, undrafted status, official 40 and 10-yard split with the same baseline plus six existing sensor traits. Imputation and scaling are fitted inside each fold. Each draft class is excluded from training when its players are evaluated. Targets pool each player's observed 2023–2025 seasons, with different exposure by class; this is **retrospective class transfer**, not a prospective time-split forecast. Alpha is fixed at 10, not optimized.

| Outcome | Players | Baseline MAE | With sensors | Improvement and nominal 95% interval |
|---|---:|---:|---:|---:|
| OL pressure allowed | 66 | 2.35 pp | 2.60 pp | -0.25 pp [-0.47, -0.04] |
| DL pressure | 63 | 2.52 pp | 2.40 pp | +0.11 pp [-0.15, +0.37] |
| DL quick pressure | 63 | 1.53 pp | 1.50 pp | +0.04 pp [-0.08, +0.16] |
| WR target rate | 63 | 3.89 pp | 4.38 pp | -0.48 pp [-0.92, -0.07] |
| WR credited target EPA per recorded route | 63 | 0.0442 | 0.0436 | +0.0006 [-0.0034, +0.0044] |
| WR YAC above expectation | 49 | 0.601 yd | 0.566 yd | +0.036 yd [-0.029, +0.097] |

Intervals resample evaluated players' paired errors with fitted predictions fixed. They do not include model-refitting uncertainty, and model comparisons were exploratory. Target EPA credits the entire targeted play to the receiver as a descriptive proxy; it is not causal receiver value. These results reject this simple extension as a demonstrated breakthrough, not every possible sensor model.

### Direct opponent geometry is available, but the first flight tests are too small

The official archive has **14,108 tracked plays** and **75 competition prospects with selected output trajectories**. The all-route proximity join provides **5,338 receiver-play rows for 30 WRs**, plus 677 for nine TEs. These are 2023 observations. The larger supplementary file should not be mistaken for a larger tracking sample.

Nearest-coverage-defender spacing at the final pre-throw frame agrees closely with the supplied separation-at-pass-forward measure: r = 0.967, MAE = 0.241 yards over 6,015 WR/TE rows. The measures refer to different frames and need not be identical.

A week-one coordinate audit explains that distinction. Across 371 matching player-play release events, the last input frame is a median 0.58 yards from the 2027 `pass_forward` position. The **first output frame matches that event exactly for all 96 available matching output trajectories**. The input/output boundary is therefore a frame-alignment issue that must be handled explicitly. It would be wrong to label the last input frame as the release snapshot. This is a week-one check, not a claim that every frame in the archive has been audited.

I tested two descriptive outcomes: distance from the ball's eventual landing point at the last output frame, and the improvement in that distance relative to continuing at the last input velocity. For each, leave-player-out linear context predictions use initial distance, duration, speed, required average travel speed and quadratic terms. Player-average residuals are related to the six sensor traits with the same size/class/draft controls. At least 20 selected trajectories are required. Duration is measured from the last pre-throw input to the last output (N output frames / 10), rather than strictly after release.

**None of the 20 estimable sensor/outcome pairs passes BH q < 0.05.** Eligible trait samples are only 15–18 players. The strongest nominal pair is DB sensor top speed versus context-adjusted terminal distance (r = -0.62, n = 15, p = 0.032, q = 0.64); it is not a finding. The distance improvement over constant velocity repeats at r = 0.74 among nine DBs with ten observations in both season halves, but at -0.32 among 13 WRs. Those tiny, unadjusted repeatability samples cannot support an athleticism-versus-processing thesis.

The result changes the source recommendation: keep the archive for direct geometry and measurement validation, but do not make selected ball-flight trajectories the main paper without more overlapping seasons or a substantially stronger design. All-route pre-throw spacing has more observations and is the better first use of this source. The 2023-only archive does not solve the small number of independently measured Combine prospects.

## What to pursue next

1. **Use the acquired tracking for all-route, pre-throw interactions.** Direct proximity is now measurable. Establish opportunity, leverage and route phase before testing a trait. More overlapping seasons would be valuable, but their actual availability and reuse terms need verification; the inspected analytics archive only supplies 2023 tracking.
2. **Test movement against an actual opponent and a defined opportunity.** Possible questions include whether a DB's transition mechanics help recover an initial leverage deficit, or whether a receiver's acceleration changes defender spacing before the pass. Start with coverage, coordinate/event alignment and player counts. Measure interactions before selecting a paper title. Do not describe the archive as full 22-player/all-phase tracking: its documented roles focus on passing and coverage.
3. **Use FTN to separate situations, not to manufacture causal controls.** Prefer pre-snap scheme/personnel and explicit play families. Treat QB movement, pressure, catchability and time to throw according to when they occur. Resolve read-code semantics before using that field: the downloaded files are dominated by code `1`, while the current dictionary describes `0` as the primary read.
4. **Investigate the YAC result as a measurement question.** Check game-to-game/season-to-season stability, first-season-only samples, matched routes and catch geometry, and a separately specified validation sample. The existing 2025 class is already inspected and cannot now be called untouched.
5. **Keep the present speed work as the benchmark.** Its reliability and exposure controls can support the next study. Do not alter the submitted thesis until a new result survives these checks and improves a football decision.

## Reproducibility and boundaries

Public downloads, hashes and joined analysis outputs are in the ignored `data/external/20261017/` folder. Acquisition: `scripts/explore_external_20261017.py` and `external_kaggle_20261017.py`. Join audit: `external_join_20261017.py`. Complete screen and model checks: `external_pilots_20261017.py`. Selected-result sensitivities: `external_yac_check_20261017.py`. Earlier tracking geometry: `external_geometry_20261017.py`. The companion notebook `notebook/external-exploration-2026-10-17.ipynb` reads these outputs and independently recomputes the main correlation. All five code cells executed without errors; the two rendered figures were visually inspected. The local HTML reading copy is beside the notebook. Browser layout of that HTML was not inspected.

The Kaggle launcher was broken. A task-local official Kaggle client was installed under the ignored exploration folder; normal client authentication was used without printing credentials. Dominic signed in and explicitly approved accepting the separate 2026 rules; Kaggle confirmed acceptance and the downloads then succeeded. The acceptance changed 2026 account access only. No competition data was uploaded and no writeup or submission was edited. The current writeup was not changed.
