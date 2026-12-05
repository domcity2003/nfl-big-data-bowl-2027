# Creating Space Before the Throw

*Research draft · October 17, 2026 · Prepared with Codex · Separate from the submitted writeup*

**Status:** The source audit and preliminary results below are complete. The receiver–defender interaction study is proposed and has not been run. This draft states the question and the evidence needed to answer it; it does not claim a new winning result.

## The football question

A receiver can create space without getting the ball. Evaluating only his catches leaves those routes out, while separation at the throw records the distance without showing how it developed. The supplied Combine sensors offer a possible explanation: how the receiver brakes and accelerates through a change of direction.

I propose testing whether that movement explains changes in defender spacing before the throw, after accounting for the receiver's starting situation. The unit of football evidence is a route, including routes that are not targeted. The unit of evidence about a Combine trait is the player.

The intended scouting use is specific. Among receivers with similar timed speed and draft investment, can tracking identify who creates more space through the break? A useful answer would connect a drill movement to a recognizable play on film, then show that the relationship survives evaluation on different players.

That answer is still open. The work completed so far establishes access to opponent geometry and rules out several easy claims.

## What the additional data changes

The 2027 game tracking follows the competition prospects. The earlier [2026 Bowl analytics archive](https://www.kaggle.com/competitions/nfl-big-data-bowl-2026-analytics/data) adds other route runners and coverage defenders on selected passing plays. Its actual tracking covers 14,108 plays from 2023. It does not supply complete tracking for every phase of every play.

The current proximity join contains 5,338 receiver-play rows for 30 WRs, plus 677 rows for nine TEs. These are available rows before the proposed study's route and movement requirements. Thirty receivers is an upper bound for that WR study, not its promised final sample. Thousands of routes can make a player's measurement more precise; they cannot create additional independent prospects.

[FTN charting via nflverse](https://nflreadr.nflverse.com/reference/load_ftn_charting.html) adds context such as screens, motion and play action. Public play-by-play supplies play identifiers and outcomes. A [public Kaggle enrichment pack](https://www.kaggle.com/datasets/dariushafshar/bdb-2027-public-enrichment) matches 509 of the 510 prospects to external identities. Across the broader exploration, all external play joins preserve 240,412 eligible player-play rows. There are 51 disagreements with external on-field membership, which require resolution or exclusion in any player-specific analysis using that membership.

The sources make a closer football comparison possible. They do not establish that nearest-defender distance measures a receiver beating his assigned defender.

## Measure the interaction before testing the trait

The proposed primary outcome is the change in distance to the nearest tracked coverage defender across a receiver's route break, measured in yards. The study must first establish whether the available pre-throw window contains enough of the approach, break and exit to measure that change consistently.

Nearest-defender distance describes the space around the receiver. The nearest defender can change during a route, especially in zone coverage. I would retain that identity change and compare the spacing result with distance to the defender nearest at the start of the window. Neither measure alone establishes a coverage assignment or a route win.

The proposed Combine measure is acceleration after a break in a corresponding route drill. Existing broad acceleration and cutting features are benchmarks. A more detailed drill measure earns a place only if repeated attempts support its reliability and enough receivers have comparable drills. The official 40 and 10-yard split remain baseline measures.

An alignment check has already caught a material timing issue. In the audited week-one sample, the last 2026 input frame precedes the 2027 pass-forward event. The first output frame matches the event coordinates exactly for all 96 matching output trajectories. Across 371 matching player-play release events, the last input position is a median 0.58 yards from the release position. Labeling that input snapshot as release would shift the comparison by a frame. The audit must extend beyond week one before estimating movement around breaks.

## What the first tests have established

The geometry agrees closely with the existing separation measure. Across 6,015 WR/TE rows, nearest tracked coverage-defender distance at the final pre-throw frame has a mean absolute difference of 0.24 yards from supplied separation at pass forward. The correlation is 0.967. These are measurement-agreement checks at different frames, not evidence that a Combine trait predicts separation.

The earlier ball-flight pilot did not establish a sensor-to-performance result. None of its 20 estimable trait/outcome pairs survives the stated false-discovery correction. Only 15–18 players enter those comparisons. I therefore propose using the larger pre-throw route sample before pursuing a ball-flight thesis.

The broader outcome models also set a demanding baseline. Adding six sensor traits to size, draft status and official sprint measures did not establish consistent improvement across six football outcomes. This was a simple retrospective class-transfer test, not proof that every sensor model fails. It gives no reason to expect that adding more features alone will produce a useful paper.

A separate receiver result deserves investigation but cannot carry this draft. Among 43 WRs and 2,877 completed targets, sensor top speed is associated with YAC above expectation at partial r = −0.62 (nominal 95% player-bootstrap CI −0.79 to −0.28). It was selected from 108 exploratory comparisons. On the same catches, the raw-YAC association is −0.15 (CI −0.43 to +0.14), and the unadjusted 2024-class excess-YAC relationship is weak. The base YAC fields were already supplied. This is a measurement and selection question, not evidence that faster receivers are worse after the catch.

## The comparison that would earn a conclusion

The proposed study starts with comparable route situations, using route family and starting geometry. Coverage labels must be checked before interpretation. Screens need a separate treatment because space can come from design and blocking. Targeted and untargeted routes should both enter where the same measurement is available; their inclusion does not remove selection into the archive's passing-play sample.

The first check is repeatability. Does a receiver's context-adjusted spacing change persist across games or season halves? If it does not, relating it to a Combine trait will produce an unstable scouting measure.

The second check is added information. Does the specified sensor measure improve prediction for excluded receivers beyond official times, size and draft status? All fitting and feature selection must stay inside the training sample. Player-level intervals must accompany the improvement in yards, with leave-one-player-out sensitivity to expose dependence on a single receiver.

The final check is football meaning. Synchronized field and distance views should show representative examples, including failures, with the same time window. A judge should be able to see the measured action and distinguish a receiver's movement from a defender exchange or a coverage structure.

## What would justify changing the submission

This draft needs a repeatable interaction measure, an incremental Combine link and a defensible football use. The acquired archive supplies one overlapping season, so cross-class confirmation remains unavailable from this source alone. The 2025 class has already been inspected in the broader exploration and cannot be described as untouched.

If the proposed link holds, the paper can offer a scouting comparison grounded in a drill and an opponent interaction. If it fails, the existing speed work remains the stronger submission. The next decision depends on those tests, not on the appeal of the title.

*Evidence and reproducibility: [completed external-data exploration](../../../docs/handoffs/external-data-exploration-2026-10-17.md) and [executed notebook](../../../notebook/external-exploration-2026-10-17.ipynb). FTN charting and participation are credited to FTN Data via nflverse under CC BY-SA 4.0. Competition data remains subject to its separate terms; this draft contains no raw tracking rows.*
