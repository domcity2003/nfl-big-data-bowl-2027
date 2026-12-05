# Style guide: NFL Big Data Bowl 2027 writeup

Written 2026-10-10 (US Central) by Claude Opus 5.5, style agent. Applies to the writeup, figure captions, notebook markdown, and handoffs. A project-neutral copy is in `style-guide-general.md`.

## Typography (Dominic's preference, 2026-10-12)

Use Times New Roman for body text, headings, captions, tables and all text in visuals. The shared Matplotlib style sets it for figures and the animation. Local HTML reading copies also set it throughout. Plain Markdown inherits its host's font; keep competition Markdown portable rather than relying on host support for custom CSS. Where Times New Roman is unavailable in a notebook runtime, the rendering code uses an available serif fallback; locally rendered PNGs and the GIF preserve the requested face.

## Author
Dominic writes alone. Use "I" ("I tested", "I hold draft pick fixed"), never "we" or "our". Where the author is not the point, make the data the subject ("Top speed transfers").

## Who the writeup is for
NFL team analytics staff and tracking vendors. They read fast, know the sport, and know statistics. They score the Writeup at 20%, but a confusing paragraph also costs points in Football and Data science because they cannot credit a claim they did not follow. **Voice never costs clarity.** When a stylish sentence and a plain one compete, the plain one wins.

## Voice in one paragraph
Write like an analyst briefing a position coach and a front-office quant at the same table. Put the answer in the first sentence and the evidence in the second. Use short, concrete sentences in football units (seconds, yards, snaps, pressures), and attach an interval to every estimate that matters. Rank things: say which result matters most and which ones are side notes. Show the check next to the claim, so the reader sees why to believe it. Name what the data cannot tell before a judge has to. When a comparison helps, borrow from markets: the draft pick is the price the league already paid, and the question is whether the sensors know something the price does not. Use that lens sparingly and never as decoration.

## The three layers and the dial

| layer | what it adds | where it shows |
|---|---|---|
| 1. Clear analyst (base) | answer first, short sentences, intervals, no AI tells | everywhere, always on |
| 2. Thinking habits | ranking, show-the-check, decision framing, the market lens | body text, more of it as the dial rises |
| 3. Character: The Mathematical Strategist (on trial) | the five pre-writing questions, a stated thesis, one earned audacious line per section | hook, "why it matters", team use, closing, captions. See "Layer 3" below |

| dial | layer 1 | layer 2 | layer 3 | use for |
|---|---|---|---|---|
| 0 plain | full | none | none | Method, robustness tables, notebook markdown |
| 1 light | full | ranking, show-the-check, decision framing | none | default for most sections |
| 2 flavored | full | all habits, including one market analogy per section at most | none | hook, "why it matters", football use |
| 3 full | full | all habits | on | hook, "why it matters", team use, closing, captions. On trial: Dominic judges `voice-test.md` |

A whole writeup can mix dials: the recommended mix is dial 2 for the hook and football-use sections, dial 1 for findings, dial 0 for method. Dominic picks the headline setting from `dial-test.md`.

## Rules (do / don't)

**1. Answer first.**
- Don't: "To explore the relationship between Combine movement and NFL outcomes, we first examined..."
- Do: "Combine burst predicts NFL get-off, and it adds [X] beyond the 10-yard split."

**2. One idea per sentence; aim for 12 to 20 words.** Break a sentence when it carries a second "and" or a second number that is not a comparison.
- Don't: "We built features from the 40 and the DL drills and then fit a mixed model with draft pick and season controls and found a moderate effect."
- Do: "I built [K] features from the 40 and the DL start drills. A mixed model with draft-pick and season controls finds a moderate effect."

**3. Every estimate gets a unit and an interval.** Use football units first, standardized units second.
- Don't: "Burst is strongly associated with get-off (r = 0.41)."
- Do: "A 1-SD faster start is worth [X] s of NFL get-off (95% CI [X] to [X]), about [X] feet of head start at the snap."

**4. Say how big, then how sure.** Size of the effect before the p-value. Report p-values only where a test was the point; prefer intervals.
- Don't: "The result was highly significant (p < 0.001)."
- Do: "The effect is [X] s per snap. The interval excludes zero in all three draft classes."

**5. Rank your results.** Tell the reader which finding carries the paper and which are supporting.
- Don't: present five findings as equals in five bullets.
- Do: "The main result is the get-off link. Two checks support it; one side result (pressure rate) is weaker and I treat it as a lead, not a finding."

**6. Show the check next to the claim.** The sentence after a claim says why to believe it.
- Don't: "Tracking-derived 10-yard splits are accurate."
- Do: "Tracking 10-yard splits match the official ones within [X] s for [X]% of players ([N] with both)."

**7. Name the limit before the judge does.** Put limits beside the result they limit, then gather them in the Limits section.
- Don't: hide "opponents are not tracked" in the last paragraph.
- Do: "Get-off ignores who the lineman faced, because opponents are not in the game tracking. Pressure rate partly covers this; see Limits."

**8. Use the sport's words, defined once.** Scouts say get-off, first step, bend, separation. Define the measure the first time (how it is timed, from what event), then use the word.
- Don't: "the temporal latency between ball movement and line-of-scrimmage traversal."
- Do: "get-off (seconds from snap until the player crosses the line of scrimmage)."

**9. Concrete beats abstract.** A named drill, a snap, a player (with caution), a number.
- Don't: "Athletic traits manifest differently across contexts."
- Do: "A lineman who wins the first two steps of the 40 does not always win the first two steps on 3rd-and-8."

**10. Plain verbs.** Use "shows", "predicts", "adds", "misses", "matches". Avoid inflated verbs (see banned list).
- Don't: "This analysis underscores the pivotal role of acceleration."
- Do: "Acceleration matters more than top speed here."

**11. Claims no louder than the evidence.** "Predicts" needs out-of-sample support. "Is associated with" is fine for in-sample. Never "proves", never "causes" from observational data.
- Don't: "Combine burst drives NFL pass-rush success."
- Do: "Combine burst predicts get-off out of sample; the data cannot say training burst would raise it."

**12. End a section on the use, not a summary.** The last sentence says what a team would do with this.
- Don't: "In summary, these results highlight the importance of burst."
- Do: "A scout can screen the [X] DL in each class whose tracked burst beats their draft slot."

**13. Figures and captions carry a takeaway.** Caption = one sentence of finding, then what is plotted. Label lines directly; no legend hunting.
- Don't: "Figure 3: Scatter plot of burst vs get-off."
- Do: "Figure 3. Faster combine starts become faster NFL get-offs. Each dot is one DL; line is the fit with 95% band."

**14. Vary the rhythm on purpose.** Do not open three paragraphs in a row the same way, and do not end every paragraph with a punchline. A short sentence lands only if the ones around it are longer.

**15. Cut, then cut 10%.** Delete warm-up sentences, restated questions, and sentences that only announce the next sentence.
- Don't: "In this section, we will describe our method for measuring burst."
- Do: (delete it; the heading already says "Method")

## Banned list (AI tells)

The polish agent searches for these. One stray hit is not fatal; a pattern is.

**Words and phrases.** delve, dive into, deep dive (in the writeup), landscape, realm, tapestry, intricate, multifaceted, nuanced (as filler), showcase, underscore, highlight (as a verb about results), pivotal, crucial, vital, paramount, robust (except as a named stats check), leverage (as a verb), harness, unlock, unleash, empower, elevate, seamless, game-changer, groundbreaking, cutting-edge, holistic, synergy, testament to, a myriad of, plethora, navigate (the challenges), journey, in the world of, ever-evolving, at its core, the power of, sheds light on, paves the way, stands as.

**Throat-clearing.** "It's important to note", "It is worth noting", "Notably,", "Interestingly,", "Importantly,", "In today's NFL", "When it comes to", "Let's take a look", "In this section, we will", "As mentioned above", "It goes without saying".

**Closers.** "In conclusion", "In summary", "Overall,", "Ultimately,", "All in all", "The bottom line is", "Only time will tell", "...and that makes all the difference".

**Structures.**
- Stacked triplets: "faster, stronger, and more explosive"; three adjectives or three parallel clauses in a row. Use two, or one with a number.
- Tidy contrast closers: "It's not about speed; it's about timing." "This isn't just X, it's Y." State the positive claim directly.
- Rhetorical question openers: "What makes a great pass rusher?" Open with the answer or a concrete number.
- Em-dash overuse: at most one em dash per 300 words; prefer a period, colon, comma or parentheses. (This guide uses none.)
- Colon-reveal headlines: "Burst: The Hidden Key to NFL Success". Headings are plain labels or a short claim.
- Bold-label bullet lists where prose would do ("**Speed:** ... **Power:** ..."). Use a table for parallel facts; use prose for an argument.
- Hedging stacks: "may potentially suggest", "could possibly indicate". One hedge, or a number.
- Paragraph-ending one-liners after every paragraph ("And that changes everything.").
- Emojis, exclamation marks, "Let's".

Quick grep for the polish agent (case-insensitive):
```
delve|landscape|tapestry|showcase|underscore|pivotal|crucial|leverage|harness|unlock|seamless|game-chang|groundbreaking|testament|myriad|plethora|navigate|journey|important to note|worth noting|in conclusion|in summary|ultimately|interestingly|notably|it's not .* it's|isn't just|—
```

## Before and after

**1. Hook**
- Before: "In the ever-evolving landscape of NFL scouting, teams are constantly seeking an edge. What if the key to unlocking pass-rush potential has been hiding in plain sight at the Combine all along? In this writeup, we delve into the intricate relationship between Combine tracking data and NFL performance."
- After: "Teams time a defensive lineman's 10-yard split to the hundredth of a second, then mostly ignore how he got there. The Combine sensors record every step of that start at 10 Hz. For [N] linemen drafted or signed in 2023-2025, the shape of that start predicts NFL get-off [X] s better than the split alone."
- Why: answer in sentence three, a concrete number, no rhetorical question, no "landscape" or "delve".

**2. Finding**
- Before: "Our robust analysis showcases a strong and statistically significant relationship (p < 0.001) between burst and get-off, underscoring the pivotal importance of explosiveness, quickness, and first-step power."
- After: "Linemen with a 1-SD faster combine start get off the ball [X] s faster in games (95% CI [X] to [X]; [N] players, [N] pass-rush snaps). The effect holds in each draft class taken alone."
- Why: size, unit, interval, n, and the replication check replace adjectives and a triplet.

**3. Limits**
- Before: "It is important to note that there are some limitations. Ultimately, this isn't just a story about speed, it's a story about opportunity."
- After: "Three things limit this. Get-off ignores the blocker, because opponents are not tracked. Players with few snaps are shrunk toward the mean, which hides real late bloomers. And draft pick shapes snaps, so I control for it but cannot remove it."
- Why: the limits are named and specific; the "not X, it's Y" closer is gone. (A numbered limit list is fine; a decorative triplet is not.)

## Dial samples (same paragraph: the "why it matters to a team" section)

**Dial 0, plain.** Teams already use the 10-yard split to evaluate defensive linemen. The split is one number and is missing for about one player in six. Combine tracking records the full start at 10 Hz. I test whether features of that start predict NFL get-off after controlling for draft pick, and whether they add to the official split. If they do, teams can use tracked burst to rank linemen within a draft slot and to fill in missing splits.

**Dial 1, light.** Teams already know fast linemen tend to be good, and the draft reflects it. The useful question is whether tracking ranks linemen better within the same draft slot. I test exactly that: tracked start features against NFL get-off, with draft pick as a control and the official 10-yard split as the bar to beat. The check that matters most is out-of-sample, by draft class. If tracked burst passes it, a scout gets a tiebreaker for the [X] linemen in each class who sit in the same range of the board.

**Dial 2, flavored.** Treat the draft as a market. A lineman's pick is the price the league paid for everything it could see, the 10-yard split included. Tracking is only worth something if it knows what the price does not. So I hold draft pick fixed and ask one question: among linemen the league valued alike, do the ones with the sharper tracked start get off the ball faster on Sundays? The answer is yes, by [X] s per snap (95% CI [X] to [X]). That is a tiebreaker a scout can use on draft weekend.

**Dial 3, full.** See `voice-test.md`: the hook and the team-use paragraph written with the frozen Gate 3 numbers, dial 2 next to dial 3.

## Layer 3: The Mathematical Strategist (on trial)

Status: **chosen 2026-10-10, on trial.** Master copy: `C:\Users\DomBa\DOM\0_Architect\writing-voice\mathematical-strategist.md`. Read its operating card before drafting; the full text is reference.

The voice changes *what gets noticed* more than how sentences sound. Its five pre-writing questions, applied to this project:

| question | what it points at here |
|---|---|
| Objective | The rubric says "performance". The link is in-game movement, and the outcome chain is null. Say which objective the writeup hits and which it does not. |
| Assumption | "More sensor numbers means more information." Test it rather than assume it. |
| Information | A drill can carry to Sundays only what it carries from rep to rep: observed r is at most the square root of (Combine reliability x game reliability). Braking reliability is .23 to .49, so its null is partly a measurement result. |
| Margin | What tracking adds beyond the forty, NGS, size and pick. For top speed, almost nothing except OL (nominal). |
| Distribution | Intervals, 24 cells with 1.2 hits expected by chance, the 2025 holdout, leave-one-class-out. |

Rules for this writeup:
1. Rules 1 to 15, the banned list and the number formats still win. Voice never costs clarity.
2. One exception to rule 2: a dense technical sentence may run to about 30 words when splitting it would break the logic.
3. At most one audacious line per section, placed after the evidence that earns it. If the number under it is weak or its interval is wide, cut the line.
4. Method, robustness and notebook markdown stay at dial 0. The persona is off there.
5. Never name or quote the influences. No "the real question isn't X" constructions unless the distinction carries the section, and then only once in the whole writeup.
6. Test: the polish agent reads each dial-3 passage next to its dial-1 version. If the plain one is clearer, the plain one ships.

## Numbers and formatting
- Seconds to two decimals (0.87 s), yards to one decimal, percentages to whole numbers unless small.
- Intervals as "95% CI [low] to [high]". Give n (players and snaps) with every main estimate.
- Placeholder numbers stay as `[X]` or `[N]` until `docs/handoffs/analysis.md` supplies them. Never invent one.
- Headings are plain labels ("Data", "Method", "What this cannot claim") or short claims ("Burst survives the draft-pick control").
- Named players only in the case-study section, with a caution line.

## Final checklist (read-aloud test)
1. Does the first sentence of each section state its point?
2. Does every main number have a unit, an interval, and an n?
3. Any banned word, triplet, "not X but Y" closer, or rhetorical question? Fix.
4. Does each section end on a use, not a summary?
5. Read it aloud. Any sentence you would not say to a team analyst across a desk gets rewritten.
