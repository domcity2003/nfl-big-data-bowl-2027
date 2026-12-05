# Voice test: dial 2 vs The Mathematical Strategist

Written 2026-10-10 (US Central) by Claude Opus 5.5. This is the trial for the voice in `C:\Users\DomBa\DOM\0_Architect\writing-voice\mathematical-strategist.md`. Two passages, each written twice with the same facts. Every number is frozen (Gate 3) and comes from `docs/handoffs/analysis.md`. Nothing here is the final writeup.

**How to judge.** Read each pair aloud. Then answer four questions:
1. Which one would a team analyst remember tomorrow?
2. Did the dial-3 version notice something the dial-2 version missed, or did it only sound different? (Only the first counts as a win.)
3. Does any dial-3 line feel performed? Mark it.
4. Did any number lose precision or get louder than its interval?

If dial 3 wins on question 2 and passes 3 and 4, it becomes the default for the hook and the team-use section, and the voice goes global (one line in `DOM\CLAUDE.md` and `AGENTS.md`). If it only sounds different, keep dial 2 and use the persona's pre-writing questions without its cadence.

---

## Passage 1: the hook (budget 150 words)

### Dial 2 (current guide, no persona; about 100 words)
Every Combine drill now produces a stream of tracking numbers: top speed, acceleration, braking, turning. Teams have to decide which ones to believe. I matched each one to the same movement in regular-season games for rookies from the 2023-2025 classes, holding size, draft class and pick fixed. One survived. Each 1 mph of tracked Combine top speed is worth about half a mph on Sundays (+0.54, 95% CI 0.37 to 0.70; n = 232), significant in three position groups and suggestive in the fourth. Acceleration, braking and re-acceleration transfer nowhere. For top speed, the tracking mostly tells teams what the forty already did.

### Dial 3 (The Mathematical Strategist; about 135 words)
Combine sensors now turn every drill into a dozen numbers: top speed, acceleration, braking, turning. Most of them never reach Sundays. A drill can carry to games only what it first carries from one rep to the next, and the braking measure barely agrees with itself (drill-to-drill reliability 0.23 to 0.49). I tested every quality against the same movement in regular-season games for rookies from the 2023-2025 classes, holding size, draft class and pick fixed. Top speed transfers: each 1 mph at the Combine is worth +0.54 mph in games (95% CI 0.37 to 0.70; n = 232), significant in three position groups and suggestive in the fourth. Nothing else does. And for top speed the sensors mostly rediscover the forty; only for offensive linemen do they add anything, and only nominally.

**What dial 3 noticed that dial 2 did not:** the reliability ceiling. It explains *why* most qualities fail (they are noisy before they are irrelevant), which turns a list of nulls into one mechanism. The first draft opened with "The Combine now measures more than it can know." Dominic found it unclear, so it is cut: the opening is now a plain fact, and the one strong line is the short verdict that follows it ("Most of them never reach Sundays"), which the reliability numbers back up in the next sentence.

---

## Passage 2: what a team should do with it (budget about 110 words)

### Dial 2 (about 60 words)
Trust top speed, whether it comes from tracking or the forty. Do not treat drill acceleration, braking or re-acceleration as game-relevant. Receiver turning is a lead to watch: it transfers (+0.37, 95% CI 0.09 to 0.58) but falls to +0.09 in the 2025 class. A scout loses nothing by ignoring the rest of the drill numbers, and saves time.

### Dial 3 (about 105 words)
For a scout, the useful output is a reading list, not a model. Top speed earns trust, and it is cheap: the forty already carries nearly all of it, so the tracked number confirms the stopwatch for DL, WR and DB and upgrades it only for OL (+0.35 beyond the forty, 95% CI 0.10 to 0.58; nominal after correction). Treat acceleration, braking and re-acceleration as noise until a more reliable drill exists. Their failure here is a measurement result before it is a football one. Receiver turning is the one open bet: +0.37 (95% CI 0.09 to 0.58), but +0.09 in the 2025 class. Small stake; keep watching.

**What dial 3 noticed:** the marginal value of tracking over the forty (where the extra cost buys something and where it does not), and the difference between "this quality does not matter" and "this drill cannot measure it". The second is a claim the data supports; the first is not.

---

## Number check
| number | source in `analysis.md` |
|---|---|
| +0.54 [0.37, 0.70], n 232 | section 6, pooled scouting line |
| three groups significant, OL suggestive | section 3 transfer grid (OL BH q .055) |
| braking reliability 0.23 to 0.49 | section 2, Combine column |
| OL +0.35 [0.10, 0.58], nominal | section 3, beyond-official table (BH q .35) |
| WR turning +0.37 [0.09, 0.58]; 2025 +0.09 | section 3 grid; section 4, 2025 row |
