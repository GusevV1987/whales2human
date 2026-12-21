# How many different sounds account for the ten-mark matches?

Exploratory after seeing the totals on the 91 recordings. Six of the
570 eligible ten-mark cases agree with ten distinct Pm timestamps to
within 2 ms, compared with none for any of the 40 shifted lists. The
corresponding numbers of cases at 5 and 10 ms are 24 and 81. We have
seen date totals for all forecasts, not the file membership or overlap
of these six. Keep them separate from the registered forecast.

Use the [existing marks and alignment](../cc/tag-alignment.md).
Require each candidate mark to be later than the preceding one in
the archive list. Count solutions with distinct timestamps, ignoring
repeat rows with identical time. For the six primary matches count
recordings, dates, local path pairs, and distinct waveform peaks.
Group same-file cases by any shared peak, transitively. Find the
largest subset using no waveform peak twice by exhaustive enumeration.
Give the two time orders separately. Repeat the grouping as a
sensitivity for the 5 and 10 ms matches. Do not interpret repeated
windows as independent observations.

Reread native audio in just the 2 ms matching files. Verify the
ten marks per case, their interchannel delays from the original
detector and the lower channel arriving first. Assuming a vertical
line and a plane wave, compute nominal sine of arrival angle below
horizontal as (lead in seconds) × 1500 / 9.1. Check whether a pulse
is compatible with the survey's above-20-degree screen and the
physical bound of one. For sensitivity ask whether it stays in
that interval across spacings 9.1–10 m and speeds 1400–1600 m/s.
This speed range is a robustness scenario. No measurement of tilt
or water properties is implied. Compare the two check-band delays
with the full-band delay. No geometry will establish an animal's
identity. Respect [field credits and terms](plan.md).
