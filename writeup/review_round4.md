# Writeup review and revision

2026-10-11, US Central. Reviewer: Codex, GPT-6. Scope: the updated v2 writeup, previous reviews, saved analysis results, figure scripts and notebook prose. No new statistical analyses.

## Verdict

The strongest contribution is a usable game-speed baseline with an explicit opportunity adjustment. The evidence supports top-speed transfer across the pooled classes and little demonstrated sensor gain beyond the official 40. It does not establish football value or reliable transfer to every new class.

The updated v2 had already addressed most round-3 comments. This revision makes the remaining boundaries easier to see and keeps the practical guidance within them. The revised draft is 1,892 whitespace-delimited words including Markdown, captions and tables, with five figures and two tables. Kaggle's editor count still needs confirmation.

## Changes that matter

1. **Distinguish an uncertain gain from no possible gain.** The held-out improvement is 0.01 mph, with 95% CI −0.01 to +0.03. The previous “at most 0.03 mph” treated an interval endpoint as a hard ceiling. The text and Figure 4 now say no clear predictive gain. The tie interval likewise permits a modest edge. Its 274 pairs come from 192 players, now stated explicitly.

2. **Restore the failed new-class check.** Leave-one-class-out fits pool two classes and remain positive. The separate 2025-only DL check is negative (r = −0.38; 13 players). It now sits next to the positive checks. Figure 3's title no longer implies that every sensitivity passes, and its caption no longer claims all estimates clear the shuffled null band.

3. **Keep opportunity and reliability evidence separate.** The 0.17 DB reliability value in the updated draft was correctly labeled as a single 100-play sample, not an all-plays maximum. The 0.37 value measures the 100-sample average. Their comparison supports averaging; it does not directly establish that noisy all-plays maxima caused the C1 gain. The revision removes the “freak plays” mechanism claim, states the mean across four groups, and preserves the inconclusive no-pick sensitivity beside the primary result.

4. **Clarify scope and method.** There are 20 non-top-speed cells: 12 within the equivalence benchmark, seven inconclusive, and one fragile turning association. The ±0.30 benchmark was selected after seeing top speed. Game acceleration-profile intercepts use the same fixed samples but are not maxima. Both distinctions are now explicit.

5. **Make team use concrete.** The 40 card is a baseline conditional on earning sufficient tracked plays. Its approximate 80% ranges describe individual prediction errors, not uncertainty in the mean. Rank changes require role and play context; they do not rank football value. The half-yard illustration is a distance conversion conditional on sustaining the speed difference, not a separation finding. The braking repetition projection now states its comparable-measurements assumption.

## Files and validation

The prior draft is preserved as `writeup_v2_before_review4.md`. The active writeup is `writeup.md`. Notebook summary and relevant methods prose were synchronized in the builder and regenerated notebook. Figure 3 and Figure 4 titles were revised in their source scripts; PNG and SVG outputs were regenerated.

Checked the held-out error and interval, tie counts, equivalence counts, and DL 2025 result directly against source CSVs. All five image paths resolve. Notebook schema and every code cell pass syntax validation. Figure renders were visually inspected. Analysis code and saved statistical results were unchanged; the full analytical pipeline was not rerun for these editorial changes. The earlier 142-check full local run remains the last end-to-end execution.

The project venv launcher currently points to an unavailable Python executable. Figure generation and notebook rebuilding used the bundled Python 3.12 runtime with the existing venv packages; this review did not modify the environment.

## Remaining submission work

Replace the public-notebook `[link]` placeholder after a successful Kaggle run, confirm the editor word count and figure rendering, and complete the existing license-name and cover checks. Nothing was uploaded or submitted.
