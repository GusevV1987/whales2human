# A strong-looking echo had equally strong controls

The pressure-copy test is unsuitable for corroborating the two
directions in our [candidate sequence](../repeat/results.md#six-complete-timestamp-matches-are-one-cluster).
Of 17 distinct peaks, one had a qualifying later inverted copy at
both sensors. One also passed when looking for a copy with the wrong
sign, and one with the second receiver displaced by 50 ms. No earlier
copy passed. That solitary result is weak even before asking whether
the geometry fits the actual instrument.

Read [the development plan](pilot-plan.md) and [the changed polarity
test](sign-check.md). We checked a necessary geometric inequality
in 25,000 ideal stationary configurations. On the first 40 signals,
a side lobe gave seven false detections of positive copies. On fresh
seeds, the new absolute-peak test recovered 159/160 inverted copies
to within two 96 kHz samples and accepted 0/160 wrong-sign copies
and 0/160 noise-only examples. Moving the virtual surface by 3 m
also left 159/160. These are easy, deliberately matched pulses in
noise. Sea surface roughness and angular changes in the source waveform
can defeat this check in real water. The field controls illustrate
why a clean simulation does not establish a true echo.

The one apparent hit on the development file was 60.375 ms after
a pulse with a 2.469 ms lead on the nominal lower sensor. In the
later pair that sensor lagged by 5.292 ms. Under the vertical geometry
in the plan, these figures and the stated 9.1 m spacing give an upper
hydrophone depth between 51.9 and 70.8 m. Even 10 m gives an upper
limit below 78 m. The signal's RMS on each sensor was below the median
RMS of the searched windows. The archive's independent pressure record
is far deeper. This comparison is conditional on the sensor geometry
and the assumed clock and logger association.

## Check the depth record

[NOAA Southwest Fisheries Science Center, CCES 2018](https://doi.org/10.25921/dyh7-sb91)
and [Simonis et al. 2020](https://doi.org/10.25923/w5xx-jz73),
section 2.1 and Tables 1 and 2. The GCS [OpenTag 6 depth series for
drift 4](https://storage.googleapis.com/noaa-passive-bioacoustic/swfsc/audio/cces/swfsc-cces_4/ancillary/other/depth/CCES_004_OT_Depth.csv)
is outside the FLAC directory. Retain only its time, source log identity
and depth to check the time span. Use the source's terms and liability
notice. The field report describes an approximate 100 m deployment.
This is a nominal description. Actual values from the depth logger
over the two minutes with ±3 minutes of padding span 123.88–124.31 m
(median 124.08). All 96 samples in that interval came from one log.
Logger and hydrophone need not occupy the same point. No synchronization
error or time-dependent tilt estimate is supplied here. The full
table includes backwards time steps. Do not extend these readings
after September 21, when this file ends.

## Replay

With the [additional California records](../repeat/results.md#reproduce)
and their ten-mark output available, use the same P, D and K. Here
P is Python with NumPy, SciPy and soundfile. The commands also require
the original scripts in K. Keep the pressure file in D.

```sh
export OPENBLAS_NUM_THREADS=1
mkdir -p "$D/reflection"
"$P" -I research-notes/repeat/ten.py "$D" "$K" > "$D/repeat/ten.json"
"$P" -I research-notes/reflection/echo.py legacy
"$P" -I research-notes/reflection/echo.py synthetic
"$P" -I research-notes/reflection/echo.py pilot --root "$D" --code "$K" > "$D/reflection/pilot.json"
"$P" -I research-notes/reflection/depth.py "$D/reflection/pilot.json" "$D/CCES_004_OT_Depth.csv"
```

A time difference between the two instruments can also be examined
without assuming a surface reflection. It cannot distinguish two
animals from switching propagation paths by itself.
