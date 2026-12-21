# Does a different voice take the next beat?

Private exploratory test, December 20, 2026. Imagine hearing three
or more clicks and predicting just one more. Could the next click
arrive on schedule as the **start of another voice's coda**?
The challenge is a single regular sequence divided between
annotations. No translator or linguistic meaning is implied.

## Prior exposure

The Dominica recordings have been used repeatedly, including our
[third-click forecast](https://github.com/DenisSergeevitch/whales2human/pull/88).
We have seen many outcomes for other questions. Related tests
include [#91](https://github.com/DenisSergeevitch/whales2human/pull/91),
[#105](https://github.com/DenisSergeevitch/whales2human/pull/105)
and [#394](https://github.com/DenisSergeevitch/whales2human/pull/394).
Here we project the very next beat **without choosing an annotated
last click**, and the target is an entry. We have not measured
these entry errors. Treat this as reanalysis, without fitting.

Use [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues),
[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and the two dates of [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings).
The field and annotation teams and terms are those in the
ledger. Keep raw files and individual timestamps outside the public
tree. Use the hash-checked readers in [#88 and its correction](https://github.com/DenisSergeevitch/whales2human/pull/159).
Do not use the S05 number as a voice. Restrict to one recorder
per development date (106a, 114b, 119a, 061b, 078a, 085a, 090a).
Leave the six later dialogue dates out. A separate transfer uses
only April 2016 tag 103a and May 2018 140b and 143a. Keep 140a as a
sensitivity replacing 140b, never an added date. Drop sheets with
unknown roles and the two disputed files as in #88. These local
labels do not identify a wearer or demonstrate reception.

## Freeze at a prefix

Work within an exact recording. Consider all clicks after the
second in a coda attributed to local role A while the complete
prefix has consecutive gaps in 15–600 ms. Take t as that click
time. Do not use coda length, eventual click count, role persistence
beyond t, or future silence. Require the latest interval P in
30–230 ms. Give each candidate its own decision at t. Use the
immediately preceding *other-role* click in the same recording
(strictly before t) as the last known action by B. Require that
click to be uniquely timed and 50 ms to 20 s earlier, from a call
already started before A's current call. If its within-call gap Q is
unavailable, its prefix invalid or Q outside 30–230 ms, abstain.
Reject a new forecast with a mark within 2 ms before t, or two
marks at t. The primary comparison is a disagreement, |P−Q| ≥20 ms.
Keep more similar rates as a separate diagnostic. Rebuild all
selected inputs with nothing later than t.

Predict a potential B entry at t+P. Alternatives are t+Q and the first
time on B's own Q-spaced clock at least 15 ms after t, extrapolating
from B's last known click. Also compare t+P/2 and t+1.5P. These are
predictions of the next recorded event conditional on its role and
kind. We cannot infer which role will enter from a timing score.

## Score and try to break it

Find the first distinct mark after t. Stop if no next mark was
recorded, the interval lies outside [15,600] ms, or another mark
lies within 2 ms of this candidate in either direction. Count
the type, including A's continuation in the same coda, same-label
restart, B continuing an earlier coda, B beginning a coda or any
other role. Only the B-entry category is the target. Every scored
B onset can have only one immediately preceding anchor.

- Give each recording date equal weight, entries within it equal
  weight. Report error in ms and hit rate within 10 ms inclusive,
  near misses, all exclusions, numbers of calls, recordings and dates.
  Require 20 entries over at least three dates to judge a set.
  Otherwise stay inconclusive. With support, retire the prediction
  unless t+P saves at least 5 ms and gains at least ten percentage
  points in hit rate against both B competitors, beats both wrong
  phases in MAE, and stays better than B's last gap on every deletion
  of one date. No use of the number of clicks as independent evidence.
- Compare the A clock's hits on B entries to its hits on actual A
  continuations. Replacing a split-off tail by a second label can
  make a convincing handoff. Require B's hit rate above the sham of
  relabeling the very next A pulse as B. Remove entries where the
  actual A train has no later mark in the same call. On the remaining
  events compare the distance of the B entry to t+P with the
  distance of A's own later mark to t+P. Also remove cases where
  B's next two gaps and the entry gap are all within 10 ms of P,
  or where those two gaps cannot be checked. These cuts are
  diagnostics using outcomes, never part of the timing inputs.
- Rotate P within the same recording and ordered role pair among
  scored entries. Keep B and all delays fixed. Use only groups with
  two or more entries, sorted by recording and labels, chronological
  order, positive shifts move P later. Draw 9,999 independent shifts
  per group with zero allowed using NumPy default_rng(431). Compare
  the MAE with add-one lower tail including ties. Require ≤.05 on
  20 movable entries across three dates.
- A lead requires all these controls, positive saving over B and
  20 entries over three dates in each of the continuation and
  nonsplittable subsets, and agreement on transfer. Otherwise report
  the label-level result with the failed checks. Differences between
  recording roles can reflect echoes, attribution errors, travel
  time or annotation conventions. No missing mark establishes
  that an animal was quiet.
