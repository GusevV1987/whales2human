# What the width screen uses

The initial [plan](plan.md) left the standard deviation convention
open. After inspecting the workbook's headers and formulas, before
linking them to forecasts, use population standard deviation of all
numeric F values inside one IPI annotation sequence. Sequence starts
are rows with annotation 1 in D. Check the file and label within
that sequence and all consecutive annotation numbers. Do not use
an average of the H column directly as a standard deviation. For
example, H2 stores a squared residual divided by ten.

We have seen four mismatches between a reported G value and the
mean of the associated sequence, including G179 referring to
measurements in the next labeled group. This is exploratory
and may reflect editing or a different intended subset. Avoid
assuming the mean of every listed observation is a correction.

Primary IPI lookup uses the reported G and the recorded file key.
Require a unique hit within 0.01 ms, including the boundary,
using a rounding tolerance of 0.000000001 ms. Require a finite
nonnegative within-group spread and two different groups.
Compare the two means using the **strict** inequality in the
first plan. Repeat with G replaced by the group's own mean, with
the sample SD in place of population SD, and after removing every
group whose recorded G or I differs by over 0.000001 in its units
from the mean or population variance. The latter removal happens
after matching, without opening another chance for a unique hit.
Keep both the fixed two-gap sine forecast and the repeated-last
comparison in every subset. Make no causal or speaker claim.
