# Can a second instrument check the source assignment?

21 December 2026 UTC. Exploratory search for *coverage* in the
public NOAA SWFSC CCES 2018 and PASCAL 2016 catalogs used in this
notebook. We know results on selected files, including that a
prior [#443](https://github.com/DenisSergeevitch/whales2human/pull/443)
file list includes stations 24 and 27 starting eight seconds apart
on 25 September 2016. We have not tallied survey-wide simultaneous
marks or checked how close these instruments were at that time.
This is a feasibility check before selecting any new waveforms.

A lag on a stereo recorder is compatible with motion of the receiver
itself. A different recorder at a different place could test whether
a series of arrivals really persists across instruments. It must
be listening at the same time. Use the [CCES](../background/plan.md)
and [PASCAL](../series/plan.md) source records and published clocks.
Do not count a different channel on the same hardware as independent.

Within a survey compare all files on different drifts and different
instrument serials. Use nominal [start,start+120 s) UTC. Count every
file pair with ≥30 s of intersection. In its common time window,
remove 5 s at both ends and count distinct Pm timestamps on each
drift. Require at least 12 on both sides. This is a screen for
checking two track histories. It is deliberately permissive about
spacing and the number of users of a path. Repeat at one mark and
at 30 marks on both sides. Count pairs, instrument pairs and UTC
dates of the later start. List any catalog gaps separately.

For every pair clearing 12 marks, and for the earlier eight-second
example even if it fails, look for two valid navigation fixes per
recorder bracketing the midpoint, each at most one hour away. Include
a midpoint fix if present. Allow further evaluation if **any** choice
of those fixes puts the instruments within 20 km by great-circle
distance (radius 6,371 km). Also report counts at 5 and 50 km.
A missing bracket is unknown. Keep coordinates in memory and report
only aggregate counts and broad distance bands.

If any pair clears both screens, obtain exact file extents and
specify a separate waveform test before scoring the pair. Otherwise
stop this route on this screen. Distances are practical search
limits, not a bound on transmission. Filename clocks, duty coverage,
catalog completeness, unknown acoustic clock offsets and missed
marks can all defeat the screen. A match is an opportunity to check,
never evidence that the same animal was recorded or any whale heard it.
