# Two challenges to the shape limit

Added after the first fit on 21 December 2026. We have seen the
anchored monotone optima (1.498345 and 0.137198 ms with clipping)
and that one unit of output per unit of cue change, if allowed
to reverse direction, can save over 2 ms in hindsight.

1. Drop the zero anchor. With fixed inputs, optimize over all
   nondecreasing corrections with any intercept. Repeat for
   nonincreasing corrections. Keep clipping. A gain at or above
   2 ms would limit the exclusion to anchored rules.
2. Give each target, after seeing its prediction, a favorable
   change of up to 500 microseconds within the original horizon,
   holding all other quantities fixed. Include free intercepts.
   This is the scale used in
   [#346](https://github.com/DenisSergeevitch/whales2human/pull/346).
   Repeat at 1,000 microseconds. Also find the smallest whole
   microsecond allowance that permits a gain of 2 ms or more,
   if it exists up to 5 ms. This does not simulate perturbed
   onsets, contexts, memberships, ties or caller labels.

Use the seven-date group, then the 426 clear cases and 106
other-date cases as separate sensitivities. Give every variant
its own answers in advance. A successful adversarial example
does not reinstate a failed forecast. Verify on exhaustive small
integer tables against explicit perturbations.
