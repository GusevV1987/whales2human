# Freeze: May 2018 transfer of the lagged ending test

Frozen 21 December 2026 UTC, before any 2018 interval, covariate, hazard or
score for this question was computed. Exploratory transfer. The May recordings
have been used by earlier tests. PR 516 reports a different endpoint (a 2 s
ending cue, HR about 0.68). That number is known and is not our endpoint.

## Question

Train the reviewed onset models on the original 2014–2016 starts only. Apply
those coefficients unchanged to May 2018. Ask whether a quarter-second-lagged
annotated other ending still ranks wearer starts after activity, eight onset
flags and a prior other click.

Zero 2018 fitting. No threshold is chosen after seeing 2018 scores.

## Inputs

- Training: S19A retagged table and S01 DominicaCodas dates, hashes as in the
  reviewed `compare.py`. Reproduce 996 intervals, 959 events, 135 marked within
  two seconds, 105 with the quarter-second lag. Stop on mismatch.
- May cases: the 27 launch worksheets in the local S04 folder, hashes in the
  public input list. Three overlapping sw140b views (19, 21, 26) are used only
  for the duplicate screen, hash-checked against the published supplement pins.
- Plan text: PR 516 plan at head `604cad354d2d1a4a8485c8b801e095784512972e`,
  plus the review correction that reads those three views for the screen only.
  No contributor program is read or run.
- Scoring code: reviewed `research-notes/onset/compare.py` at field-notes
  release `33ad1c72`, same bytes at HEAD.

## May sample, from the pinned plan text

Dates: 20 May 2018 (sw140a, sw140b) and 23 May 2018 (sw143a). One first
worksheet per file. Columns: coda size, Focal, click times from column five.
Times are exact binary fractions of the stored doubles.

1. A sheet with any Focal other than 0 or 1 supplies no case and no covariate.
   Its rows still count for duplicate flags.
2. Unknown end: coda size differs from the number of listed times, or fewer
   than two times. Blocked span runs from the first listed click to the last
   listed click plus 7 s. Such a row never enters an ending covariate.
3. Cross-view duplicates: a wearer row and a row of any role on another tag of
   the same date, equal click count and every gap within 2 ms, are both
   flagged. Blank-role sheets and the three overlapping views enter this
   screen. The overlapping views supply no cases.
4. Shared clicks: a non-wearer row with at least two clicks within 1 ms of
   clicks of one wearer row in the same sheet, or whose first click is within
   1 ms of any wearer click, is removed from covariates.
5. Echo copy: a non-wearer row with the same click count as a wearer row in
   the same sheet, every gap within 2 ms, and onset strictly after that wearer
   onset by at most 1 s, is removed from covariates.

Clusters are per sheet. A row joins the current cluster if its first click is
at most 30 s after the latest last click so far.

A case starts at the last click of a wearer row. Follow-up ends at the next
wearer start in the same cluster within 60 s (event), else at 60 s, cluster
end, the first click of a flagged row, or entry into a blocked span. A flagged
next wearer row censors at its start and is never an event.

Exclusions, first reason: unknown role sheet; unknown end; duplicate flag using
only marks available at the origin; own overlap; origin blocked; no follow-up.

Risk sets stay inside one tag and one elapsed time since the wearer's last
end. All 2018 views of one date stay together. Dates are the reporting groups.

## Primary and sensitivity

- Primary: omit the disputed sheets `sw140b_Coda_27` and `sw143a_Coda_8`, as
  in PR 88. Those sheets supply no case, covariate or duplicate flag.
- Sensitivity: include those two sheets, matching the full PR 516 sample.

Common startup counts versus PR 516 are required before any score is read:
full sample 244 retained cases and 234 wearer starts; without the two disputed
sheets, 191 starts. Stop on an unexplained mismatch.

## Models, trained only on 2014–2016

Same stratified Breslow likelihood and ridge penalty as the reviewed script.
Fit each model on all 2014–2016 dates. Apply the frozen coefficients to 2018.

Primary contrast: add Z, an annotated other ending in (t−2, t−0.25], to
activity, the eight onset flags and C, any other click in that same window.

Also score:

- the eight onset flags added to activity alone;
- the original activity model with and without the 2 s ending cue;
- Z added to activity alone, and to activity plus the eight flags;
- the observed-pause mark on the primary comparator.

Gains are held-out log-probability differences, nats per start, also averaged
by date. Report exposure: starts, C without Z, Z, and dates.

## Reading rule

The original four-date gate cannot pass on two May dates. Even a negative
coefficient and positive gain leave the transfer inconclusive. Two dates are
not independent animals. A completed annotation is not a real-time forecast.
No annotated start is not silence.

## What this freeze does not do

No public effect, no sibling analysis, no audio, no contributor code.
