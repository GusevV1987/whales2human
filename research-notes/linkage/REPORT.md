# Earlier clicks recover both disputed May links in the archive

**Conditional timing result, 20 May 2018.** In two previously reported examples, the earlier click history pointed to one other recording and one short interval. Each interval contained exactly the proposed partner’s first mark. This held with both recordings truncated before the target, supplying only the local trigger time, even after discarding call boundaries. **Zero of two links can be certified as available live.** The time origins, travel delays, completeness of the candidate list and real-time availability of marks are unverified.

## What changed the answer

The two [#538](https://github.com/SergeyRolich/whales2human/blob/9b775b2e58a29f6525a1ede16e9016eb78ed37f0/theories/current/paired-pull.md) forecasts ask about the third click after the second. Assessing a match from the entire call lets the outcome affect which forecasts count. We tested linkage separately, without changing either forecast. Both cases came from one window on one previously used date. Dropping that date or window leaves no cases.

| Information used to link recordings | What survived |
|---|---|
| Completed calls, seven sheets | 22 links, including both cues and both disputed returns |
| Completed calls, all 21 sheets | 25 candidates, 19 unique links. Both cues remained. Both returns had a rival. Six short repeats, zero switches |
| First gap on both tags, all sheets | 708 candidate pairs. 22 had at least one prior match. Two disjoint prior calls supported 20, all mutually unique, including both returns |
| History before the return, local first click only | Each return projected to one sheet and interval before checking the remote first mark. Both projected intervals contained only that mark |

The first-gap screen started with 5 and 26 candidates sharing at least one endpoint with the respective proposed links. Only the original links had prior support. This screen still assumes access to click two on both recorders. The last row drops that assumption. A **link** associates recordings of a possible event. Focal flags, direct paths, animal identity and hearing are separate questions.

## The hardest tests

- **Remove call boundaries.** Trigger on every timestamp and seek two earlier, nonoverlapping blocks of four adjacent marks on each recorder. The two projections survived erasing the target and later marks on both putative streams. They also survived removing the history contributed by both disputed calls and their cues. These checks share the same recordings.
- **Move the windows.** Shifting either way by one second found no mark for either case. But **+250 ms found one mark for both**, each a later click of the very same call. Across 50 projected starts, 45 original windows and 28 displaced by +250 ms hit a mark. The shifted windows fall outside the assumed timing range. This offline control shows why finding one mark alone cannot identify a click.
- **Add a rival.** Copying just the earlier history to another sheet with a different origin made both choices ambiguous. Separate synthetic rhythms also passed both historical checks and failed both one-second shifts despite having no common event. Unknown coverage matters.
- **Vary the clock allowance.** Both expected marks remained unique at assumed bounds of 2, 15 and 30 ms. At 15 ms the full projected intervals ended at least 78.6 ms before the earliest possible decision under the model. There is no independent measurement supporting any of these bounds.

## Coverage and verdict

With earlier annotated prefixes and a 15 ms allowance, 50 of 675 views had a projected interval. The other 625 had insufficient support. Of those 50, 44 contained one annotated start and six contained none. Searching every mark instead gave 45 single hits and five empty windows. The method retrieved 15/19 previously uncontested links in each direction and abstained on four. Directions share events. In the boundary-free pass, 273 of 3,986 individual trigger marks produced a projection. Of those, 242 contained one mark, 10 multiple marks and 21 none. No third-click deadline is assigned to arbitrary triggers. Empty annotations provide no evidence of silence.

**Verdict.** The archived histories disambiguate both returns under stated assumptions. They cannot establish prospective eligibility or independent support for a listener forecast. The original 53.22 to 44.64 ms error comparison reproduces on the same two retrospectively selected cases. [#538’s](https://github.com/DenisSergeevitch/whales2human/pull/538) post hoc rule using the recipient’s own opening alone reached 44.52 ms. Neither comparison transfers to new observations here.

The next decisive observation is a synchronized pair with measured clock and propagation bounds, independently marked arrivals, verified overlapping coverage and independent source tracks. Record all candidate assignments and abstentions at the decision time, before revealing either third click. Use new encounter dates and the recipient’s own timing as a competitor.

[Methods, scripts, input terms and credits](METHODS.md) · [S04, Gubnitsky et al. (2025)](https://doi.org/10.1038/s41598-025-97009-z) · [#534 competing matches](https://github.com/weals-theater/whales2human/blob/e8c8cd0419507535033f8aa738087bfe0439025c/theories/current/switch-transfer.md)
