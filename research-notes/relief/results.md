# A quick reflection would need a nearby surface

**A deep, approximately horizontal bottom misses all three
two-pulse timings under the stated conditions.** A single pulse
can reproduce two of these timings on a much shallower model
floor. Other explanations, including a different peak of the same
sound, remain possible. This is a test of propagation assumptions.
It supplies no species, identity or behavior measurement.

[Three timing examples](../reflection/results.md) ·
[Original environmental plan and credits](plan.md) ·
[Later derivation](geometry.md) · [Numerical checks](limits.py)

## Why the floor matters

Consider A's two delays, 25.23 and 22.29 ms. The wave could arrive
directly and then via a reflection. On vertical sensors 9.1 m apart
and with sound speed 1,500 m/s, one exact fit places a model plane
43.34 m below the upper phone. Using a 10 m spacing gives 55.31 m.
B admits a fit with a plane 72.88 m below the upper phone. C does
not admit that vertical bottom fit. These are synthetic geometries
solved from the two lags and one interval. They are not estimated
animal positions.

The independently checked [NOAA ETOPO 2022 model](https://doi.org/10.25921/fd45-gt74)
puts the shallowest grid cell in a 5 km neighborhood at least
2,800 m down for A and 2,300 m for B and C, rounded down to 100 m.
Supporting public navigation fixes bracket the recordings' midpoints
at −60, 0, +60 s and −41, +19 s respectively. No locations were
sent to a map service or kept in the calculations on disk.

| Case | Original cap, m | Sharper plane cap, m | Last reflection point cap, m | 5 km grid floor, m |
| --- | ---: | ---: | ---: | ---: |
| A | 228 | 114 | 712 | 2,800 |
| B | 320 | 160 | 1,200 | 2,300 |
| C | 183 | 92 | 474 | 2,300 |

Each cap assumes no more than 0.1 ms error per pressure mark,
10 m contemporaneous receiver separation, 10 m/s receiver speed
and at least 1,400 m/s sound speed in still water. For the comparison
to the model add 250 m for receiver depth and 100 m for uncertainty.
Even the largest of those distance caps plus 350 m remains below
the shallowest cell. For the point test the **last** bounce must
lie within the examined neighborhood. The calculation assumes that
the spacing, timing, navigation and depth allowances hold. The
global grid does not certify the absence of an unmapped obstruction.

## Try to break the exclusion

- The wider 20 km neighborhoods have minimum bands of 2,700 m and
  600 m. The planned bound no longer excludes B. Nor does the
  more general last-point bound for B or C. The latter allows for
  non-planar reflectors and requires a common candidate path.
- At 0.5 ms timing error the original cap for B is 2,243 m.
  The 5 km exclusion for B then fails after allowances. The sharper
  plane test still excludes it, conditional on an infinite plane.
  The last-point test then excludes none of the three. For B it
  stops excluding a 2,300 m floor at about 0.20 ms per timestamp.
- If the two signals are independently chosen later reflections,
  the derivation fails. A synthetic counterexample in the checker
  puts both reflectors well outside the inferred cap. Rotating a
  reflecting plane changes what its perpendicular distance means.
  A surface reflection, equipment, a nearby scatterer or different
  lobes of the same click require their own checks.
- An initial challenge to the moving-receiver formula used two
  receivers whose separation exceeded the declared bound. Repeating
  the calculation at each phone's own direct arrival with the
  simultaneous spacing limit removed that counterexample. The
  worker's correction and the 20,000 simulated cases in the checker
  support the algebra. Neither measures the real attachment geometry.

## Replay

The first calculation uses only the standard library. The second
needs NumPy 2.5.5 and Rasterio 1.5.2, the entire global bedrock file,
and anonymous reads of two versioned public navigation products.
The code keeps those products in memory and emits only coarse depths
and clock offsets. Avoid remote point queries and geographic exports.

```sh
python3 -I research-notes/relief/limits.py
curl -fLsS 'https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/data/60s/60s_bed_elev_gtif/ETOPO_2022_v1_60s_N90W180_bed.tif' -o "$D/planet.tif"
"$GEO" -I research-notes/relief/check.py "$D/planet.tif"
```

GEO is the interpreter with Rasterio, D an external work directory.
The grid is 478,386,633 bytes. SHA-256
`a2cc72f8a4292dee928f439069457cdefc1fba319876807c626edce40258ba7a`.
The input pins and terms for the audio are in
[the first test](../reflection/survey-plan.md).
