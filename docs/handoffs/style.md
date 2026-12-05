# Handoff: style agent

2026-10-10 (US Central), Claude Opus 5.5. Wave 1.

## Result
The style guide is ready. Dominic has two choices to make: the dial setting and whether to use a character. My recommendation is a mixed dial (2 for the hook and football use, 1 for findings, 0 for method) and no character for now.

## Files
| file | what it is |
|---|---|
| `docs/style/style-guide.md` | the guide for this writeup: voice, 15 rules with examples, banned list plus a grep line, 3 before/after rewrites, dial table and samples, character placeholder, number formatting, checklist |
| `docs/style/dial-test.md` | the DL get-off hook written at dial 0, 1 and 2, with placeholder numbers, for Dominic to pick |
| `docs/style/style-guide-general.md` | project-neutral copy, no NFL content. Dominic moves it to `1_Strategy\context\` or `0_Architect\`. I did not write outside this project. |

## How the patterns were found
- I scanned Dominic's prompts in the 11 session transcripts under `C:\Users\DomBa\.claude\projects\` (45 prompts after removing tool output and system text). The safety classifier blocked reading the raw prompt text in bulk, so I used **content-free statistics only**: lengths, sentence lengths, punctuation, opening words, and theme keyword rates. Nothing was quoted, copied or stored; the temporary extract was deleted.
- I also used the working preferences in `CLAUDE.md` and `about-dominic.md` (background only; no personal details went into the guides).

## Patterns found (described, not quoted)
1. **Short and direct.** Median prompt is about 22 words; two thirds are 30 words or fewer; median sentence about 7 words. He gets to the instruction immediately. Guide: answer first, short sentences (12 to 20 words for formal prose).
2. **Directive, rarely rhetorical.** Only about 13% of prompts contain a question; no exclamation marks; almost no em dashes. Guide: no rhetorical openers, no hype, em-dash cap.
3. **Occasional long structured spec.** When the task is big he writes one long, numbered plan. Guide: tables for parallel facts, prose for argument.
4. **Verification habit.** About 20% of prompts ask to check, test or confirm something, and his standing rule is to verify before calling a result good (consistent with a QA and testing role). Guide: "show the check next to the claim".
5. **Ranking and picking.** About 20% use ranking words (best, first, top) and 13% decision words (pick, choose, decide). Guide: rank results; end sections on the decision a reader would make.
6. **Wants the why.** About 18% ask to explain or walk through something; standing rule is "explain simply, teach while coding". Guide: define each metric once in plain words.
7. **Prior art first.** About 13% reference existing or public work. Guide: cite where the idea sits relative to known work (the prior-art agent supplies it).
8. **Finance lens.** Weakly supported by the prompts (about 4% use finance terms) but strong in his background. Treated as an optional dial-2 device ("the draft pick is the price"), at most one analogy per section. Honest note: this is the least evidence-backed habit.
9. **Blunt about uncertainty.** Comes from standing rules (report failing checks and nulls honestly) more than from prompt wording. Guide: "name the limit before the judge does" and "claims no louder than the evidence".
- Not copied on purpose: his informal register (mostly lowercase, conversational openers, typos).

## Decisions for Dominic
1. **Dial setting.** Read `docs/style/dial-test.md` aloud and pick 0, 1 or 2 for the hook (or keep the recommended mix). Caveat: if the final effect is small or the interval wide, the hook should drop to dial 1, because a confident scene with a weak number reads as oversell.
2. **Character or none.** Layer 3 is a placeholder. If he wants one, he names it and the coordinator turns it into 2 to 3 traits (no lines, no names) used only in the intro and captions. Recommendation: none, unless a character fits the market-lens framing naturally.

## Notes for other agents
- Coordinator: write the writeup from `style-guide.md` at the chosen dial; numbers stay `[X]` until `analysis.md` supplies them.
- Viz agent: rule 13 sets the caption format (one-sentence takeaway, then what is plotted; direct labels).
- Polish agent: the banned list ends with a grep line; the final checklist is the read-aloud test.
- Open problem: the habit mining is thin (45 prompts, statistics only). If Dominic wants a closer match, he can approve reading the prompt text, or just mark which dial sample sounds most like him.
