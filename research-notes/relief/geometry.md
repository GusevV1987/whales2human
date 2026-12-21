# How near would the last bounce have to be?

A calculation after seeing the three timing cases. This extends,
and does not replace, [the original, looser planar test](plan.md).
It is useful only if the measurements represent the **same pulse**:
a direct path at each hydrophone and then the shortest path in one
specified class of reflections. Assume constant sound speed in still
water, stationary reflectors, and no change in visibility between
phones. The two phones may move.

## Two short bounds

Let X and Y be the receivers frozen at their respective direct
arrivals. Their spacing is at most D. The excess distance over the
direct route is at least L at X and at most S at Y, with L > S ≥ 0.
For this calculation distances, including L and S, are in metres.

**One infinite plane.** Either receiver's perpendicular distance
to the plane is at most

    D L / (L − S).

For a source at height H and receiver at height h on the same side
of the plane, call the image and direct distances I and R. The
excess e = I − R satisfies e(I+R) = 4Hh. The distance between
source and image is 2H. Taking the difference of the two unit
directions and applying the cosine rule gives

    |∇e|² = 4(4H² − e²) / ((I+R)² − e²) ≤ (4H/(I+R))².

The last inequality uses I+R ≥ 2H. Thus |∇ log e| ≤ 1/h.
Start at **either** receiver. If h ≤ D the bound is automatic.
Otherwise after travelling distance t along the segment the height
is at least h−t. Integrating 1/(h−t) gives

    log(L/S) ≤ log(e(X)/e(Y)) ≤ log(h/(h−D)).

This proves the bound. A segment through the source follows by
continuity. If S = 0, either the source is on the plane, which
precludes L > 0, or the shorter receiver is on the plane, so both
heights are ≤ D. Equality for the larger height is possible on a
common normal, with both receivers nearer the plane than the source.
For a tilted reflector this measures distance to the tilted plane,
never necessarily vertical water depth.

**A fixed point or a common family of paths.** Let P be the last
reflection on a minimizing path to Y. The distance r from P to Y
satisfies

    r ≤ D² / (2 (√L − √S)²).

No plane, identified tilt or paths through the same point at X
and Y are needed. The route to P used for Y must remain a candidate
with its last segment going to X. Let the source be A. The path to
P has length a ≥ |A−P|, so it may include earlier reflections.
Put b = |Y−A|. If r = 0 the result is immediate. Let u point from
P to Y and v from A to Y, both unit length. Write
q = |A−P| + r − b. Then 0 ≤ q ≤ a+r−b ≤ S and q ≤ 2r.
For b > 0 the cosine rule gives

    |u−v|² = q(2|A−P|−q)/(r b) ≤ 2q/r ≤ 2S/r.

Here 2|A−P|−q = 2b−2r+q ≤ 2b. When b=0, take v=u,
a valid supporting direction of the norm at zero. With w = X−Y,
a tangent lower bound on |X−A| and the squared distance identity
for |X−P| give

    |X−A| ≥ b + v·w
    |X−P| ≤ r + u·w + |w|²/(2r).

The excess of the chosen class at X cannot exceed that of the
candidate through P. Consequently

    L ≤ a + |X−P| − |X−A|
      ≤ S + D√(2S/r) + D²/(2r)
      = (√S + D/√(2r))².

This proves the distance bound at the short-gap receiver itself.
It also applies if the same fixed point was responsible for the
two selected copies even without minimization. In that case both
routes to P must have the same length up to P. The proof fails
when the shorter path's last point is hidden from the other sensor
or when later, independently selected copies are measured. In
particular, a law requiring a single specular ray at each sensor
without first-path minimization need not let us compare the two
routes. A smooth surface on which the global shortest reflected
path is the intended arrival does allow that comparison.

## Moving receivers and timing error

Let d bound the contemporaneous separation and U each receiver's
speed. With a common emission, direct travel times differ by ≤D/c.
The frozen separation is at most d + UD/c, so use D = dc/(c−U).
During the measured delay t the receiving phone travels at most Ut.
A path length ending in a straight segment is 1-Lipschitz in its
endpoint, as is the minimum over a common set of those paths.
Therefore frozen excess lies between (c−U)t and (c+U)t. If each
arrival time has uncertainty ε, use

    L = (c−U)(longer measured delay − 2ε)
    S = (c+U)(shorter measured delay + 2ε).

If L ≤ S, these tests make no exclusion. Use the adverse endpoints
**inside** each formula. Both distance limits decrease as sound
speed increases when the intervals remain separated. For the
second, √L − √S is then increasing and D nonincreasing. This is
why the lower sound speed is conservative. The scenarios assume
an error cap. They do not establish one from field measurements.

## What would falsify a broader interpretation?

A pressure feature may be a later lobe of a click. The two sensors
can see different lobes or choose different local maxima. If the
direct route is blocked, there is no direct reference. A reflection
off something in the water could lie very close. A multipath
arrival whose last bounce was at the surface is not a last bounce
on the bottom. A numerical exclusion for the last point cannot say
that the path never touched the bottom. Nor can it say whether
two separate emissions came from one or two animals.
