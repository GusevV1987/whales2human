# Frozen detector files used in the replays

These are our earlier public contributions under the upstream
[project license](../../LICENSE). The scripts and input manifest
are copied byte for byte at the revisions below. Two links from
the Pacific plan to theory pages use the original full URLs here
so they still refer to the same pages.

- [California sensor analysis](https://github.com/GusevV1987/whales2human/tree/651d4bdb6da000fa6e4b4da74685c94671bdd3f0/experiments)
  includes the detector, acquisition helper, checks, selected file
  list and its two plans. See [PR 279](https://github.com/DenisSergeevitch/whales2human/pull/279)
  for the results and [NOAA source credits](https://github.com/GusevV1987/whales2human/blob/719a25b225def51a97621d873544abd339d39185/SOURCES.md).
- [Mediterranean detector](https://github.com/GusevV1987/whales2human/blob/74a816a5ab58989705cf8c7de4f4c90315479b3a/experiments/bombyx.py)
  and [source notes](../bombyx/plan.md). See
  [PR 421](https://github.com/DenisSergeevitch/whales2human/pull/421)
  for the measurement, including its negative result.

From the project root run the following in Bash before using the
Pacific or Mediterranean replays. Use a new external directory for
intermediate results. The scripts never require a private location
file from the authors. They will not reproduce without the appropriate
source archives. Read their terms, sizes and hardware limits first.

```sh
(cd research-notes/locked && sha256sum -c versions.sha256)
K="$PWD/research-notes/locked"
M="$K"
```

The same directory can supply both detectors because the filenames
are distinct. The two sample rates, thresholds and recording systems
are separate. Do not apply the Pacific settings to the Mediterranean
examples.

The historical California commands start with `experiments/`.
For the four detector files and their input manifest in this
package, substitute `"$K/"` for that path prefix.
The original study needed at least 20 paired returns on each
of four dates. Only two dates met that count. Repeating the
last gap also beat the adjustment on every scored date.

For both detectors we used Python 3.12.3, NumPy 2.4.6 and SciPy
1.15.3. The Pacific file reader also uses SoundFile 0.13.1.
The [Mediterranean instructions](https://github.com/GusevV1987/whales2human/blob/74a816a5ab58989705cf8c7de4f4c90315479b3a/experiments/README.md#bombyx-two-gaps)
include the original WAV URLs.
