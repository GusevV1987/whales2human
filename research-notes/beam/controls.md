# A louder pulse could be an echo of A

Design check before inspecting the new level scores. In an independent
toy example, the other path repeated every 500 ms, the recipient path
every 400 ms. The two nearest projected differences were 140 ms and
40 ms. A copy of A delayed by 140 ms could add energy just after
B's mark without any change in B. Always scoring one pulse early
therefore does not remove all interference. A global far comparison
can miss this because the first difference may be different.

Additional diagnostics keep every primary decision fixed.

- Match near to far examples within UTC date and instrument in
  chronological order without replacement. Require signed first
  differences (B prediction minus nearest A, earlier A on a tie)
  within 10 ms, choosing the closest signed offset, then the closest
  file time and finally the filename and sample. Do not use the
  outcome to select. This checks a fixed echo close to that delay.
- Measure the change in the two parts of each level window separately,
  from −0.5 to 0 and from 0 to 1 ms. A common level change should
  survive both parts. Flag any difference of more than .1 dB from
  the full-window change. Check a shift of the high-band centers by
  one native sample in both directions. Keep all readings on the
  native grid to avoid folding higher frequencies into the band.
- Keep the plan's missing-return and clipping diagnostics. Since
  the level is measured only on returns, neither these tests nor
  a pre-clash gain could establish a whale's intentional response.
  A strong alternate mechanism would preclude such a reading.

For issue-time eligibility use all channel-0 samples through the
decision. The earlier 2016 and 2018 rows use their archived paired
timing decisions. For the two additional 2016 sets, recompute the
same detector with the nominal 10 m spacing, retaining every measured
duration. Clip flags refer to the five measured B marks. The primary
cohort includes cases meeting the real eligibility conditions on a
date with five near and five far returns. The full list additionally
reports sparse dates.
