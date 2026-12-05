# Data notes

Profiled 2026-10-10 (US Central) by Claude Sonnet 5.5. Scripts: `scripts/00_to_parquet.py`, `01_profile.py`, `02_profile_depth.py`. Raw CSVs are in `data/`, Parquet copies in `data/parquet/` (both gitignored; CC BY-NC 4.0, do not redistribute). Column dictionary: Kaggle Data tab.

## The shape of the data in one paragraph
**510 prospects** across three draft classes (2023: 160, 2024: 177, 2025: 173), in five combine position groups (DB 122, DL 118, OL 121, WR 107, TE 42; counts by group in the next table). Each has Combine results, Combine sensor tracking, and NFL game tracking from 2023-2025. `nfl_id` is the key in every table. All 510 IDs match across `players`, `combine_results`, `player_career_successes` and `combine_tracking`. 497 of them appear in game tracking (13 never played in tracked games: 3 DL, 1 WR, 4 TE, 1 OL, 4 DB).

## Files and what they are for
| file | rows | grain | use |
|---|---|---|---|
| `players` | 510 | player | position, draft round and pick (null = undrafted, 127 of them), college |
| `combine_results` | 510 | player | official measurements and drill times; NGS scores |
| `combine_tracking` | 463,189 frames | player x drill attempt x 0.1 s | the **combine side** of the linkage |
| `game_tracking_2023/24/25` | 22,654,290 frames | player x play x 0.1 s | the **NFL side**, movement |
| `player_play` | 314,197 | player x play | the **NFL side**, outcomes and NGS metrics |
| `games` | 1,002 | game | season, week, teams (per season: 272 REG, 49 PRE, 13 POST) |
| `player_career_successes` | 510 | player | snaps, games, All-Pro, Pro Bowl |

Join keys: `combine_tracking.nfl_id` to `players.nfl_id`; `game_tracking (game_id, play_id, nfl_id)` to `player_play (game_id, play_id, nfl_id)`; `game_id` to `games`.

## Things that will shape any analysis
1. **Game tracking contains only the 510 rookies, not opponents or the ball.** Median 2 tracked players per play (max 11). So distances to defenders, QB position and route-vs-coverage geometry cannot be rebuilt from tracking. The opponent-relative metrics must come from `player_play` (NGS fields): `separation_at_pass_forward`, `cushion`, `pressure_allowed`, `pass_rushers_encountered`, `time_to_pressure_allowed`, `player_get_off`, `time_to_pressure`, `coverage_assignment`, `route_ran`.
2. **Sample size by group is modest.** Players with at least 200 tracked plays: DB 85, DL 83, OL 88, WR 62, TE 19. At least 500 plays: DB 58, DL 45, OL 60, WR 30, TE 6. TE is too thin for a standalone study. Rookies are a selected group (starters get more snaps), so a snap-count floor is a selection choice that must be stated.
3. **Draft classes differ in exposure.** Mean career games active: 2023 class 33, 2024 class 22, 2025 class 11. Any career total must be normalized per snap or per game, and `player_career_successes` should not be pooled across classes without an exposure adjustment. All-Pro and Pro Bowl counts are tiny (about 6 first-team All-Pro and 14 Pro Bowl selections total), so they cannot be modeled; treat them as annotations only. `player_career_successes` is a volume and accolade table, not a quality measure.
4. **Draft capital is a confounder.** High picks get more snaps and better situations, and the combine is partly why they were picked. Control for `draft_overall_pick` (and treat undrafted as its own level) or the "combine linkage" may just be draft position.
5. **Combine missingness is large for some tests:** 3-cone missing 330 of 510, short shuttle 309, bench 318, forty 86, vertical 72, broad 87, ten-yard split 85. Official times are missing for many players but tracking exists for many of them, a real selling point for "what tracking adds".
6. **Combine tracking:** 6,310 drill attempts (confirmed: 6,310 distinct `event_id` among PLAYER rows; 793 forty-yard, 223 short shuttle, 203 three-cone, the rest position drills). Coordinates are **not** confined to the field box: x runs 1.3 to 103.9 and y runs -7.2 to 66.3, so combine positions are in a drill-specific frame; use displacement and speed, not absolute field position. 10 Hz. `entity_type` is PLAYER (431,094 frames) or BALL (32,095). There is no orientation (`o`) column in combine tracking, unlike game tracking. Drill names are inconsistent across years: `OVER_SHOULDER_ADJUST` vs `OVER_THE_SHOULDER_ADJUST`, `PASS_PRO-MIRROR_DRILL` vs `PASS_PRO_MIRROR_DRILL`, `SPEED_OUT_LEFT` vs `SPEED_OUT_ROUTE_LEFT`, `LINE` vs `LINE_DRILL`. Merge before use. Many players have several attempts per drill. Route drills are one-sided (LEFT or RIGHT).
7. **Position labels differ:** `combine_position` (5 groups) vs `players.nfl_position` (17) vs `player_play.lined_up_position` (18, plus 1,383 nulls). A "DB" at the combine can be CB, S or nickel in games.
8. **Counts in the Kaggle text do not exactly match the files** (e.g. it says N=316,338 player-play rows; the file has 314,197). Use the files.
9. Missing values are written `NA` in the CSVs. The Parquet conversion maps them to nulls.

## Outcome fields in `player_play`
Non-null rows: `target` true on 9,842; `separation_at_pass_forward` 46,737; `player_get_off` 44,002; `pressure_allowed` and `pass_rushers_encountered` 60,803; `coverage_assignment` 72,652. `route_ran` is filled on about 53,000 rows (GO 9,715, HITCH 8,816, CROSS 6,756, IN 5,582, OUT 5,179, POST 4,865, CORNER 4,232, SLANT 3,413, FLAT 3,287, SCREEN 1,321, WHEEL 83). Plays include preseason and playoffs; filter to REG for a clean comparison (decision still open).

## Checked by the data-check agent (2026-10-10, Claude Opus 5.5; details in `docs/handoffs/data-check.md`)
- Tracked 40 vs official: r 0.956 (40), 0.62 (10-yd split), 0.979 (10-to-40). Clip runs from just after motion onset to just past the finish; start line x = 10, finish x = 50. No player has a tracked 40 without an official one.
- Coordinate frame: same venue frame in all three years; 2023/24 positions quantized to 1/30 yd, 2025 not.
- Size: weight explains about 70-76% of 40 time within DL, little within other groups. Size-adjusted columns in `clean_forty_tracking`.
- Correction to item 2 above: with REG-only, non-nullified plays and outcome-specific snaps, players at 200 snaps are DL 42, OL 60, WR 44. 96 players have no REG plays at all.
