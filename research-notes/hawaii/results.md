# A different part of the same Hawaiian second gives a different delay

[PR 433](https://github.com/DenisSergeevitch/whales2human/pull/433)
tests the timing of waveforms at a moving receiver. The study
did not find enough dates with strong pulses to resolve a
near-zero delay between channels 2 and 3. It found a reason
to distinguish timing over a whole second from timing at one pulse.

On detection 60, 44 of 60 whole seconds gave a 2–3 peak near
zero. Yet 94 of the short impulses in **40 of those seconds**
matched the expected channel spacing. A [community contribution](https://github.com/DenisSergeevitch/whales2human/pull/433#issuecomment-7898787395)
suggested this comparison. Two replays gave the same counts.

## When to withhold an interpretation

On 16 July 2017 two neighboring minutes supplied 389 tests. The
near-zero window accounted for 142 matches and the nominal
spacing for 58, with six other delays and 183 unresolved.
A single constant calibration shift cannot put every clear peak
inside the nominal window. The later file-level check on quiet
10 ms segments also flagged both of the July 16 minutes when
we applied it retrospectively. The older pilot below instead
tested a prediction across different parts of its two files.

That day included the development recording. We answered
[the maintainer’s review](https://github.com/DenisSergeevitch/whales2human/pull/433#pullrequestreview-6433894748)
by [recording a separate test](https://github.com/GusevV1987/whales2human/blob/6808251d3c0781685b2590b32cfb0e41156d70e8/experiments/hawaii-center-next.md)
before measuring 24 more minutes on 14 and 15 July.
We found one and eleven eligible pulses. All twelve followed
nominal spacing. Each date needed 25. Mixing the two samples
would conceal the lack of support outside the pilot.

The result is specific to these signals and filters. It does
not diagnose wiring, justify relabeling channels, recover an
independent direction, or identify the emitter.

## Where to reproduce it

Use the [published report](https://github.com/GusevV1987/whales2human/blob/5ab80e863a57ea7ac20753b03eaeb640eff7c883/theories/current/hawaii-center.md)
and [46-file reproduction](https://github.com/GusevV1987/whales2human/blob/5ab80e863a57ea7ac20753b03eaeb640eff7c883/experiments/README.md#hawaii-arrival-check).
The initial 22-file plan and the additional 24-file plan
were preserved. NOAA PIFSC collected the
[HICEAS recordings](https://doi.org/10.25921/e12p-gj65).
The [DCLDE Oʻahu team](https://www.soest.hawaii.edu/ore/dclde/dataset/)
prepared the release and accompanying annotation workbook.
The [S08 credit](../../SOURCES.md#s08-hawaiian-array) and
[development notes](pilots.md) document terms and versions.

The scripts here retain the **earlier two-file development tests**
including the failed swap idea. They are different procedures
from those in the linked report. The pilot's quiet-signal
prediction also failed in both bands.

Use the same Python environment as the published replay. Place
the two original pilot FLACs in a new external directory
`$D/audio` using their original names. The first program verifies
both hashes. It stores its own intermediate timing records, which
the second program checks before reading the middle channels.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
"$P" -I research-notes/hawaii/outer.py "$D/audio" "$D/pilot"
"$P" -I research-notes/hawaii/centers.py "$D"
"$P" -I research-notes/hawaii/mix.py "$D"
```

Expect `ALL_OUTER_MEASUREMENTS_READY`, `MIDDLE_PHONE_CHECK_FINISHED`
and `QUIET_PREDICTION_COMPLETE` with `passed` false. A clean
rebuild of all three sets of intermediate JSON matched on 21
December 2026. The workbook selection scripts document file
choice only. The two published manifests take precedence.
