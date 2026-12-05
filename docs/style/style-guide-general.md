# Style guide (general, project-neutral)

Written 2026-10-10 (US Central) by Claude Opus 5.5. Source: the NFL Big Data Bowl 2027 style guide, with the football specifics removed. Intended home: `1_Strategy\context\` or `0_Architect\` (Dominic moves it; it was written inside the NFL project folder only). Use it for reports, writeups, handoffs, and any prose meant for other people.

## Author
Write as one person: "I", never "we" or "our". Where the author is not the point, make the data the subject.

## Voice in one paragraph
Write like an analyst briefing a decision-maker who is short on time and good with numbers. Put the answer in the first sentence and the evidence in the second. Use short, concrete sentences in the reader's own units, and attach an interval or a range to every estimate that matters. Rank things: say which result matters most and which ones are side notes. Show the check next to the claim, so the reader sees why to believe it. Name what the data cannot tell before the reader has to ask. When a comparison helps, borrow from markets (price, base rate, signal versus noise, what is already priced in). Use that lens sparingly and never as decoration. Voice never costs clarity: when a stylish sentence and a plain one compete, the plain one wins.

## Three layers and the dial

| layer | what it adds | where it shows |
|---|---|---|
| 1. Clear analyst (base) | answer first, short sentences, intervals, no AI tells | everywhere, always on |
| 2. Thinking habits | ranking, show-the-check, decision framing, the market lens | body text, more as the dial rises |
| 3. Character seasoning | a cadence or framing borrowed from a chosen character | intro and captions only; off until a character is chosen |

| dial | adds | use for |
|---|---|---|
| 0 plain | layer 1 only | methods, tables, technical appendices, code docs |
| 1 light | ranking, show-the-check, decision framing | default |
| 2 flavored | all of layer 2, at most one analogy per section | openings, "why it matters", recommendations |
| 3 full | dial 2 plus character traits in intro and captions | only once a character is picked |

## Rules (do / don't)

1. **Answer first.** Don't: "To better understand churn, we first examined..." Do: "Churn is driven by the first-week experience; onboarding completion explains most of it."
2. **One idea per sentence, 12 to 20 words.** Split a sentence when it carries a second "and" or a second number that is not a comparison.
3. **Every estimate gets a unit and an interval.** Don't: "strongly associated (r = 0.41)". Do: "each extra week of tenure lowers churn by [X] points (95% CI [X] to [X])."
4. **Size first, certainty second.** Lead with how big the effect is, then how sure. Prefer intervals to p-values.
5. **Rank results.** Say which finding carries the piece and which are supporting or tentative.
6. **Show the check next to the claim.** The sentence after a claim says why to believe it (a holdout, a replication, a reconciliation to a known total).
7. **Name the limit early.** Put each limit beside the result it limits, then gather them in one section.
8. **Use the reader's words, defined once.** Define a metric the first time (what, how measured, over what), then use the short name.
9. **Concrete beats abstract.** A named case, a dated event, a number.
10. **Plain verbs.** shows, predicts, adds, misses, matches, costs. Not "underscores", "leverages", "unlocks".
11. **Claims no louder than the evidence.** "Predicts" needs out-of-sample support; "is associated with" for in-sample; never "proves" or "causes" from observational data.
12. **End on the use, not a summary.** The last sentence of a section says what the reader would do with it.
13. **Captions carry a takeaway.** One sentence of finding, then what is plotted. Label series directly.
14. **Vary rhythm on purpose.** Do not open three paragraphs the same way; do not end every paragraph on a punchline.
15. **Cut, then cut 10%.** Delete warm-ups, restated questions, and sentences that announce the next sentence.

## Banned list (AI tells)

**Words.** delve, dive into, landscape, realm, tapestry, intricate, multifaceted, nuanced (as filler), showcase, underscore, highlight (as a verb about results), pivotal, crucial, vital, paramount, robust (except a named check), leverage (verb), harness, unlock, unleash, empower, elevate, seamless, game-changer, groundbreaking, cutting-edge, holistic, synergy, testament to, a myriad of, plethora, navigate (the challenges), journey, ever-evolving, at its core, the power of, sheds light on, paves the way, stands as.

**Throat-clearing.** "It's important to note", "It is worth noting", "Notably,", "Interestingly,", "Importantly,", "In today's world", "When it comes to", "Let's take a look", "In this section, we will", "As mentioned above".

**Closers.** "In conclusion", "In summary", "Overall,", "Ultimately,", "All in all", "The bottom line is", "Only time will tell".

**Structures.** Stacked triplets (three adjectives or three parallel clauses); tidy contrast closers ("It's not X, it's Y", "This isn't just X"); rhetorical-question openers; em dashes beyond one per 300 words; colon-reveal headlines ("X: The Hidden Key to Y"); bold-label bullet lists where prose would do; hedging stacks ("may potentially suggest"); a one-liner after every paragraph; emojis, exclamation marks, "Let's".

Grep:
```
delve|landscape|tapestry|showcase|underscore|pivotal|crucial|leverage|harness|unlock|seamless|game-chang|groundbreaking|testament|myriad|plethora|navigate|journey|important to note|worth noting|in conclusion|in summary|ultimately|interestingly|notably|it's not .* it's|isn't just|—
```

## Before and after

**1. Opening.** Before: "In today's fast-paced business landscape, understanding customer behavior is more crucial than ever. What drives retention? In this report, we delve into the data." After: "Customers who finish onboarding in week one stay [X] months longer. That single step explains more retention than price or plan size."

**2. Result.** Before: "Our robust model showcases a strong, significant, and actionable relationship between engagement and revenue." After: "Each extra active day per month adds [X] in revenue per user (95% CI [X] to [X]; n = [N]). The effect holds in both years of data taken separately."

**3. Limits.** Before: "It is important to note that there are limitations. Ultimately, this isn't just about data, it's about people." After: "Two limits matter. The data covers paying users only, so it says nothing about free-tier churn. And the period includes a price change, which I control for but cannot fully separate."

## Dial samples (same paragraph: why a forecast matters)

**Dial 0.** The current forecast uses last year's sales plus a growth rate. It misses seasonal swings by [X]% on average. I test whether adding weekly order data reduces that error on a holdout year. If it does, the planning team can set inventory with a smaller buffer.

**Dial 1.** The forecast's biggest cost is the buffer stock it forces the business to hold, so error is what matters most here. Adding weekly order data cuts holdout error from [X]% to [X]%. That gain held in both test years, which is the check that matters. The planning team can lower the buffer by [X] weeks.

**Dial 2.** A forecast error is a cost the business pays every month in idle inventory. The current model pays [X]% of it. Weekly order data is cheap and already collected, and it cuts the error to [X]% on a holdout year. Small edge, large position: on [X] in inventory, that is [X] freed up.

**Dial 3.** Dial 2 plus a chosen character's cadence in the opening line and captions only. Not defined until a character is picked.

## Character seasoning (placeholder)
If a character is chosen: write 2 to 3 traits (cadence, framing, temperament), never lines or catchphrases. Apply only to the intro and captions. No names, quotes, or references. If the plain version reads clearer in a side-by-side, ship the plain version.

## Final checklist
1. Does each section's first sentence state its point?
2. Does every main number have a unit, an interval, and an n?
3. Any banned word, triplet, contrast closer, or rhetorical question?
4. Does each section end on a use?
5. Read aloud: rewrite any sentence you would not say across a desk.
