# Could a bottom echo really arrive this soon?

Private post-score challenge. The selected [pulse interval
study](../reflection/survey-plan.md) found three particularly
different gaps at the two sensors. Two can be reproduced by
a single emission and a flat bottom in a simple synthetic geometry.
The third need not have a flat-bottom fit. All three may reflect
other measurement or source errors. We have seen the interval
bounds, the survey and geometry tables and the independent
synthetic alternatives. We have seen only metadata and headers of
the navigation products for this calculation and have not checked
nearby seabed depths. This check is a consequence of the earlier
timing evidence. It cannot change selection or scores.

## What can be bounded without a tilt measurement?

Let E0 and E1 be the time from the direct signal to a single
specular reflection of that same emission, measured at two
receivers. Write the larger interval as L and the smaller as S.
Assume the medium is stationary with uniform sound speed, the
reflector fixed and planar, and the receivers and emitter on
the same side. If the spacing is at most d, the distance of the
longer-delay receiver to that plane is bounded above by

    d (L + S) / (L − S).

To see this, write R for direct length, I for the distance to the
image source, H for emitter distance from the plane, and h for
the receiver's perpendicular distance. Then (I−R)(I+R)=4Hh.
The two h values differ by at most d. The two I+R values differ by
at most 2d, and I+R is at least 2h by the triangle inequality at
the receiver and its mirror. For the receiver with the longer
delay, S/L ≥ (h−d)/(h+d) if h>d. The claimed bound follows.
For h≤d it is automatic. The other receiver can be up to d farther.
A constant offset between channels has no effect on either interval.

Allow each timestamp an error of 0.1 ms. Reduce the measured longer
interval by twice that allowance and increase the shorter by twice
the allowance. Freeze each receiver at its direct reception. For
motion limited to u=10 m/s in the medium the corresponding static
intervals can change by at most a factor 1±u/c. Use the adverse
endpoints and c=1,400 m/s. Inflate d=10 m to d c/(c−u), since the
two direct receptions need not be simultaneous. If the corrected
intervals no longer separate, abstain. Repeat with timestamp errors
0, .25 and .5 ms. Report the simple stationary geometry separately.

## Independent environmental check

Use the released two-minute observation windows only, from archive
owners [NOAA SWFSC, CCES](https://doi.org/10.25921/dyh7-sb91) and
[NOAA SWFSC, PASCAL](https://doi.org/10.25921/nbme-wn64). See
[Simonis et al.](https://doi.org/10.25923/w5xx-jz73) and
[Keating et al.](https://www.boem.gov/sites/default/files/environmental-stewardship/Environmental-Studies/Pacific-Region/Studies/BOEM-2018-025.pdf)
for the equipment. Combine only a coarsened recorder neighborhood
with the global [ETOPO 2022 model](https://doi.org/10.25921/fd45-gt74),
NOAA National Centers for Environmental Information (2022), 60 arc-second
bedrock GeoTIFF. Use archive terms, citation and original version.
This is a global terrain model with spatially varying input coverage.
It cannot measure the depth directly under the recorder.

Use public navigation file times solely to identify the approximate
recorder neighborhood in a **local** copy of the global grid. Read
the full public file into memory. Do not send any coordinates as
query parameters. Do not print, write or publish coordinates, track
rows, bearing, location maps or derived point positions. Do not
estimate the location of any animal. Report only coarse environmental
bands, the number and time offsets of the supporting fixes and
conditional compatibility. Require a fix on both sides of the clip
midpoint within one hour and no land or invalid cells in the
enclosing 5 km neighborhood of both fixes. Use the shallowest cell
in that full area, rounding down to hundreds of metres. Report
sensitivity to a wider neighborhood of 20 km.

Compare the conservative upper bound for either phone, adding a
generous 250 m receiver-depth allowance and a further 100 m for
model uncertainty, with the rounded shallowest grid depth. If the
rounded depth exceeds their sum, an approximately horizontal floor
in that depth range cannot account for this pair under the model.
Otherwise do not rule out that explanation. These allowances and
the depth range are scenarios, not survey guarantees. A sloping
or moving surface, multiple reflections, water-column scatterers,
mismatched parts of one click or two separate emissions are all
unresolved. No result can promote a pair to two identified animals.
