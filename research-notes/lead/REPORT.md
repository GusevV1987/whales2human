# At most four of 142 regular openings could lead the full descent measurement from level motion

**This is a conditional upper bound.** All four fit within 7.76 seconds of one recording on 2 March 2015. The single-tag association in [#539](https://github.com/DenisSergeevitch/whales2human/pull/539) remains descriptive. These data cannot establish that a regular opening foretells a change in descent across encounters. This exploratory reanalysis of previously scored recordings uses pressure only.

The bound keeps a wearer context only when the frozen #539 speed is at least 0.5 m/s. A separate five-second rate measures level motion and the delayed forecast. Those two speeds stay distinct.

## How much warning was even possible?

The published study counted 142 regular openings. Our more
permissive screen admits 146 candidates because it lets any
compatible wearer call supply the motion context. The four
survivors are an upper bound, even if none belongs to the
original 142.

@AnvarBakiyev reports 142/338 regular openings near steep wearer calls and 70/653 near level calls. The difference averaged over eight qualifying tags was +0.411. [@weals-theater in #541](https://github.com/weals-theater/whales2human/blob/881ed7c17fcaca1b0b521967be3b9487fe21cd01/theories/current/companion-links.md) reproduced it across six contributing dates. That comparison assigns the nearest qualifying wearer call up to 60 seconds **either way**. The original state includes pitch, so this reconstruction did not independently recover those classifications.

The same 20 recordings were used, with **every** compatible wearer call in the excerpt, even a farther one. The wearer gate requires only the necessary #539 downward speed ≥0.5 m/s at sample `i = round(10 × onset)`:

`(depth[i−10] − depth[i−60]) / 5`

on the trailing five-sample median. The earliest raw sample of that window is `i−64`. Omitting pitch, duplicate vetoes and end exclusions can admit extra openings. Every actual steep match must be inside this larger pool.

Level motion uses a different quantity, the five-second rate at the click sample:

`(depth[j] − depth[j−50]) / 5`

| Successive requirements on regular non-wearer marks | Marks | Dates | Tags | Disjoint 20 s capacity |
|---|---:|---:|---:|---:|
| Any #539-speed wearer call within 60 seconds | 146 | 8 | 12 | 59 |
| Some such call starts later | 101 | 8 | 12 | 42 |
| Click five precedes even the earliest raw sample used for speed | 84 | 8 | 11 | 36 |
| Absolute five-second rate below 0.3 m/s at clicks one and five | **4** | **1** | **1** | **1** |

Thus **at least 138 of the reported 142 cannot meet both the full lead and level requirements**. The actual overlap could be zero to four. Dropping 2 March leaves zero. A second calculation reversed the join and used scalar medians. It found the same four. Even asking only for click five before the wearer starts and downward five-second rate below 0.5 m/s at click five, allowing ascent, leaves six possibilities on that date. This looser check was added after scoring.

**Why the first scores were 146/100/83/4.** The frozen [plan](PLAN.md) names the #539 speed. The first ceiling implementation kept a wearer context when the five-second rate at the wearer sample was at least 0.5 m/s. That substitution left the near set at 146 and dropped one later, fully leading mark. [CHALLENGE.md](CHALLENGE.md) records those first scores. The frozen speed restores 101 later marks and 84 fully leading marks, with capacities 42 and 36. The dropped mark stays near under either gate, because earlier wearer calls in the same excerpt still qualify. Its only later frozen-speed context has #539 speed 0.598 m/s and onset five-second rate 0.310 m/s. That mark remains outside the four: its five-second rate at click one is already at least 0.3 m/s. The four-mark ceiling, the single date and the fail line of 72 stay as first scored.

**Adjacent trigger timing.** The four marks precede the first compatible wearer call by 36.3–44.1 seconds. They precede the earliest raw speed sample by 29.9–37.7 seconds. They precede the already studied [F02](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/theories/failed/descent-command.md) opening by 12.5–20.3 seconds. All four share the same earliest possible wearer context. Two local roles appear. This is a plausible lead in one episode.

## A separate forecast, issued at click five

Use only earlier annotated activity and motion. Require a previous wearer opening and screen for movement already underway. After five seconds, predict a downward five-second rate ≥0.5 m/s in any of three successive five-second intervals. No future wearer call is required. This timed prediction is separate from the ceiling wearer gate and is unchanged by the speed correction.

**Inconclusive.** Seven dates supplied 84 separated forecasts. Outcomes were 0/7 after regular and 0/77 after other openings. Doubling history-based odds for regularity worsened equal-date Brier error from .002066 to .002574. Predicting no events scored zero. Every training fold lacked events, so the loss reflects increasing an already unnecessary probability. It cannot measure a biological effect.

Before spacing, all four positive windows followed other openings (0/32 vs 4/271). They overlapped in two groups on one date. Spacing displaced all four positives **and** the four possible regular leads. None of those regular leads met the delayed endpoint even without spacing. Alternate recorders retained one event, after an irregular opening. The earlier-rhythm control did better than the current cue on the same 70 decisions (.002425 vs .002655).

**F02 references and pre-lockout positives.** The four pre-lockout positives are all nonregular. One of them is F02 row 932. Public F02 gives 6.92 m at the call and +7.10 m after 20 seconds. Those two figures match raw pressure from the call onset. The forecast issues at click five, 0.849 seconds later. Onset + 20 seconds therefore ends inside the click-five follow-up. From that issue the delayed five-second rates are 0.408, 0.443 and 0.510 m/s. The last of those meets the forecast threshold, so row 932 is a delayed event. Lockout covers it, which is why the spaced score stays 0. A locator run with no F02 row list prints `references not supplied`. With rows 932 and 1784 it counts one previously reported reference positive. Proximity is not identity.

## What remains unresolved

The four possible leads have two local labels. An overlapping annotation table agrees on all four non-focal assignments. No competing click was marked within 2 ms and no wearer start was marked from three seconds before onset through click five. Echoes, attribution errors, selective annotation and shared diving still fit. The published two-tag check cannot resolve them. Independently, all seven proposed pairings crossed dates, even the closest elapsed-time match, 359 days apart. [#541](https://github.com/DenisSergeevitch/whales2human/pull/541) and [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/539#pullrequestreview-6437824315) identified that error first.

Pitch was not loaded. Published 338/653 denominators were not reproduced. Roles do not prove a listener heard a call. Wrong paired files can raise the ceiling and add dates; that is a sensitivity, not this bound. The delayed score is exploratory on spent dates.

A decisive test needs new dates with synchronized pressure and posture, independently localized callers and regular and irregular openings before separate descents. Hold the caller’s own motion fixed. [Replay, limitations and data credits](REPLAY.md) · [Frozen plan](PLAN.md) · [Later challenges](CHALLENGE.md)
