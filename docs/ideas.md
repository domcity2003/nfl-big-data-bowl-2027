# Question ideas (pitch only, no modeling yet)

2026-10-10 (US Central), Claude Sonnet 5.5. Judges weight Football 30%, Data science 30%, Writeup 20%, Visualization 20%, and the Overview asks for one narrow, actionable question. Each idea below pairs one combine movement measure with one NFL outcome that measures the same skill, so the story is "same skill, measured twice".

## 1. Get-off: does a lineman's combine first step show up as an NFL get-off? (DL, ~115 players) **recommended**
- Combine side: burst out of the start in the 40-yard dash (first 10 yards from tracking) and in the DL start drills (front-start wave, pass rush, run the hoop).
- NFL side: `player_get_off` (seconds from snap to crossing the line, 44,002 rows) and `time_to_pressure` / quick pressure, per snap on pass rushes.
- Pitch: "Teams time the 10-yard split to the hundredth. The sensors show *how* a lineman gets there. Does the way he accelerates in the first two steps predict how fast he actually gets off the ball on Sundays?"
- Why it can win: a like-for-like linkage (a timing in both), directly usable by scouts, and tracking can fill in 10-yard splits missing for about 1 in 6 players. Risk: DL sample is about 83 players with 200+ plays.

## 2. Pass-block footwork: does mirror-drill quickness predict pressure allowed? (OL, ~120 players)
- Combine side: lateral shuffle speed, direction-change time and stance recovery in the pass-pro mirror and slide drills.
- NFL side: pressure allowed per pass-block snap (60,803 rows), adjusted for rushers encountered, time to pressure, and draft pick.
- Pitch: "Does the lineman who mirrors best in Indianapolis get beat less often in the fall?"
- Why: OL has the most snaps in the data (median 513 plays), so the best statistics. Risk: pressure is also a team and scheme outcome, so use an adjusted rate and show the uncertainty honestly.

## 3. Cut sharpness: does deceleration into a break predict separation? (WR, ~106 players, plus DB)
- Combine side: speed lost and regained around the break in the combine route drills (comeback, curl, speed out, slant), tracked at 10 Hz.
- NFL side: `separation_at_pass_forward` (46,737 rows) by `route_ran`, matching drill to route type where possible.
- Pitch: "Fast is not the same as open. Does the receiver who brakes hardest and re-accelerates quickest win more separation on the same route type in the NFL?"
- Why: closest to what the host lists first and easiest to draw. Risk: separation depends on the defender and coverage (use `team_coverage_man_zone` and `cushion` as controls), and WR is the thinnest group at 200+ plays (62).

## What I would do next
Pick one, then run the first sanity checks before committing: (a) rebuild the 40-yard time and 10-yard split from tracking and compare to the official figures; (b) check the combine-to-NFL correlation of the simple official measures (forty, ten_yd_split, three_cone) with the target outcome so we know what "adds value" has to beat; (c) fix the snap floor and the draft-pick control. A fourth angle, "where tracking adds to a missing official time", can be folded into any of the three as a section.

## Cautions for all of them
- With roughly 100 players per group, show confidence intervals and a simple model (regularized regression or mixed model with player-level shrinkage) before anything fancy. Do not overfit; judges check "claims backed up by data".
- Control for draft capital, exposure (snap counts), and season. Say plainly what we cannot conclude.
