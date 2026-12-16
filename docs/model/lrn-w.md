# The learner that whitens, in the model: `model/whiten.py` and the order of `model/learner.py`

Written by parcel LRN-W in round 10, 2026-12-10, from its design as the lead ruled it. The design is LRN-W's ledger entries of 06:01, and the lead's ruling is lead.md's entry of 06:04 (both in the round's folder, not in the tree). The labels are those of [the design D0](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY and DECISION. Every figure on this page is in the register at the end.

## What this is, and what it is not

v1.0's learner ([lrn-b.md](lrn-b.md), with the reset of [lrn-d.md](lrn-d.md)) makes its set from D, the difference of its two labels' sums. In white noise that is the matched filter's set. In coloured noise it is not the window's optimum, which is C^-1 D, C the window's covariance ([stw.md](stw.md)). Round 9's colour try showed the gap in software: the reset learner gained nothing over the frozen model in a new colour, and both fell short of the whitened filter ([e2k.md](e2k.md)). Round 10's plan, v1.1, puts **a learner that whitens** from the model to the card. **This page is that learner, written in the model first,** because the model is the authority. Parcel RTL-W builds it in RTL and is held to it word for word.

**What a pass here is evidence of:**
- the arithmetic does what this page says, and the cases are worked by hand and by independent code;
- the band is the window's exact inverse for each law and each T the tests run (C2). That it is so for every law and every T >= 2p rests on the derivation in LRN-W's design, item 5, and not on a test;
- the law equals, at p 1 and 2, the closed forms that RTL-W's design computes (LRN-W's design, item 3; C1). That is not evidence about the fabric itself, which RTL-W's benches hold. Above 2, each of the law's checks is held alone (C10, C11);
- at order 0 the learner is v1.0's, word for word, on LRN-B's and LRN-D's vectors;
- the restated truth isolation holds with the order in the script.

**It is not evidence about sensitivity.** Sensitivity has its own authority. The whitening learner's runs in software are parcel EW's (E1W, E2W) and parcel E3W's. **Nothing here is in the fabric yet.**

## Where it sits

| file | what |
|---|---|
| `model/whiten.py` | the lag products, the law (Levinson-Durbin in exact rationals), the step-down, the band, the pass, the energies and weights, the widths; general in p |
| `model/learner.py` | `Learner.order(p)`, `order_in_force`, `order_max`; the lag sums, taken with each label-0 window, snapshotted at an update and cleared by the reset; the update's order, latched at its naming; `_set`, which whitens at an order of 1 or more |
| `model/run.py` | `learning`'s script takes ("order", p) beside the other four operations, and `learning` takes `order_max` |
| `vectors/lrn-w/cases.json` | five cases, worked by hand and by independent code (V1) |
| `tests/test_lrn_w_*.py` | the tests below |

## The law

**The order** p is set by the host, `order(p)`, from 0 to `order_max`. The definition's `order_max` is 2 (L2). A learner is made at order 0. A write is taken at any time, an update unfinished included. **An update takes the order in force at its naming.** A later write therefore changes the next update, never the one named, since the making can wait on the truth ([learn.md](../rtl/learn.md), section 2.3).

**The estimate.** Each taken label-0 window, oldest frame first, adds its lag products to each channel's lag sums:

    R_l[c] += sum_{k=l}^{T-1} x[k][c] x[k-l][c]          l = 0 .. order_max

The products are taken inside one window only, since label-0 windows are not contiguous. They are added whatever the order in force. The reset clears them with the sums, and an update snapshots them at u.

**The solve, per channel**, at the update's order p:
1. r_l = R_l / (T - l): **each lag over its own count of products.** One count for every lag biases the law, at any number of windows (L4).
2. Levinson-Durbin in exact rationals: E_0 = r_0; for i = 1..p, k_i = (r_i - sum_{j<i} a_j r_{i-j}) / E_{i-1}, a updated, E_i = E_{i-1}(1 - k_i^2). The step is refused unless E_{i-1} > 0 and |k_i| < 1 at every step, that is, unless the Toeplitz matrix of r_0..r_p is positive definite.
3. A_m = round_half_even(a_m 2^F), F = `law_frac_bits` = 24 (L3). This is the one rounding.
4. The rounded law must be stationary by its step-down, each reflection coefficient |k| < 1. At p <= 2 that is the triangle |A_2| < 2^F, A_1 + A_2 < 2^F, A_2 - A_1 < 2^F.

The fabric's route is the closed forms on r'_l = R_l u_l, u_l = prod_{m=0..p, m != l} (T - m):
- p = 1: positive definite iff |r'_1| < r'_0, and A_1 = round_half_even(r'_1 2^F, r'_0).
- p = 2: Delta = r'_0^2 - r'_1^2, N_1 = r'_1 (r'_0 - r'_2), N_2 = r'_0 r'_2 - r'_1^2. Positive definite iff Delta > 0 and |N_2| < Delta, and A_m = round_half_even(N_m 2^F, Delta).

The tests hold the two routes equal (C1).

## The band, the pass and the weights

With Alpha = (2^F, -A_1, .., -A_p), for T >= 2p,

    B[i][j] = sum_{m=0}^{M} Alpha_m Alpha_{m+|i-j|},   M = min(i, j, T-1-i, T-1-j, p - |i-j|),   0 for |i-j| > p

This is 2^(2F) sigma_w^2 C_T^-1 of the rounded law, exactly, **its corners included**. Below T = 2p the two ends overlap and it is not the inverse, so an update with 2p > T is refused LEARN_ORDER at its naming. **Which part is shown, and which derived:**
- **Derived,** for every law and every T >= 2p, in LRN-W's design (item 5): the first p samples' stationary density times the T - p innovations.
- **Shown** by code written in the tests, not read in a source: for eleven laws of orders 1, 2, 3, 4, 6 and 8, at T in {2p, 2p+1, 2p+2, 2p+5, 16, 64} (C2).
- Nothing tests the general claim beyond those laws and those T. The literature's name for it is BELIEVED to be Siddiqui's (1958), which was **not read**.

For each channel c:
- D_w[c][i] = sum_j B_c[i][j] D[c][j];
- E_c = sum_{m,n} Alpha_m Alpha_n r'_|m-n|, the rounded law's prediction error on the channel's own lag sums, at a scale common to every channel;
- w_c = round_half_even(2^F E_min, E_c);
- Y[c][i] = w_c D_w[c][i].

Y is quantised and packed as D is at order 0. **The weights make the rows the optimum's under one common scale** ([stw.md](stw.md), "Several channels: one scale for the set", its rows F9 and F10). The lead ruled this option B' (L1). Under one channel w = 2^F, a common factor that the quantising cancels exactly.

## Order 0 is v1.0's learner

At order 0 no law is made, no pass is run and no weight is applied: `_set` returns D itself, and the update is `self._pack(self._quantise(D))`, v1.0's two calls on v1.0's values. The only new work on that path is the lag sums' accumulation, which no output reads at order 0. The update's dict gains keys: `order`, `lags`, `law`, `weights` and `whitened`. No reader in the tree holds an update's keys to a list. The reset's dict keeps v1.0's keys, because `tests/test_lrn_d_counts.py` holds them whole. The design's item 11 said no reader compared either whole. That was wrong for the reset, and the pre-check run found it (C7). So a reset's record keeps the sums and counts it cleared, and not the lag sums. The order of 0 is defined as no whitening at all, not as order 0 of the formula: the band does reduce there (B = 2^(2F) I), but the weights would weight by each channel's variance, which v1.0 does not.

## The refusals

- **LEARN_ORDER** (61):
  - `order(p)` with p not an int, a bool, or outside 0..order_max;
  - an update named at an order p with 2p > T, checked last in `update`'s chain, after SWAP_INDEX. It cannot be raised at order 0.
- **WHITEN_LAW** (62), at the making, at an order of 1 or more, when some channel's law cannot be made:
  - no label-0 window taken (r_0 = 0);
  - the channel's label-0 frames all zero;
  - the estimate singular or not positive definite;
  - the rounded law not stationary.

  Channels are tried in order. The update makes no set, the shadow is left as it was, `lrn_unmade` counts it, and the fabric latches the name at the finish, as it latches QUANTISE_INPUT.
- **QUANTISE_INPUT** keeps its meaning: with a law made, a set all zero. **At an order of 1 or more the law is decided before the set's peak,** which is the fabric's order. With no label-0 window the name is therefore WHITEN_LAW, though D is all zero too.
- **LEARN_BOUND:** a learner made with `order_max` outside 0..LEARN_ORDER_MAX.

No width is refused: every value is bounded through the count's bound (FULL), as in LRN-B.

## The definition, as ruled

- `[learn] order_max = 2` and `law_frac_bits = 24`.
- `lrn_order = [0xD58, "rw", 1]`: the order the next update named takes. It reads the last order taken. It is 0 when a learner is made and after `krn_reset`; the learner's own reset does not clear it.
- `lrn_cap_order = [0xD5C, "ro", 1]`: the build's `order_max`. v1.0's image reads 0 there ([learn.md](../rtl/learn.md), section 3).
- The refusals LEARN_ORDER = 61 and WHITEN_LAW = 62. There is no `lrn_law` row (L5).

## The interface for RTL-W, EW and E3W

LRN-W's design item 7, handed on whole by the lead. In short:
- **The order of an update at u, its order p latched at its naming:**
  1. the naming's refusals, with LEARN_ORDER after SWAP_INDEX;
  2. the lag sums, always;
  3. the snapshot at u;
  4. at p = 0, v1.0's update unchanged;
  5. at p >= 1, each channel's law and its checks, G and E; then the weights; then pass A (D, D_w, Y and the peak); then pass B, quantising Y.
- **The widths** are `model.whiten.law_widths` (B1).
- **The time** is an ESTIMATE (T1).
- **EW and E3W** write the order before naming an update and read `lrn_cap_order` at open. An unmade update's name is in `updates[i]["name"]`, and in `lrn_refusal` on the card.
- **`model.whiten` is general in p:** E3W calls it at orders 3, 4, 6 and 8 in software, on lag sums it takes itself (lead.md, 06:14). The bound is held only where the order is written and where a learner is made.

| value | width | s16x1 | s24x3 |
|---|---|---|---|
| R_0, unsigned | N + 2S + 5 | 69 | 85 |
| R_l, l >= 1 | N + 2S + 6 | 70 | 86 |
| u_l, unsigned | at most 128 x 127 | 14 | 14 |
| r'_0, unsigned | | 83 | 99 |
| r'_l | | 84 | 100 |
| Delta (p = 2) | | 167 | 199 |
| N_1, N_2 | | 168 | 200 |
| a dividend, N_m 2^F | | 192 | 224 |
| A_m before the triangle | F + 3 | 27 | 27 |
| A_m after it | F + 2 | 26 | 26 |
| an entry of the band | 2F + 4 | 52 | 52 |
| D_w | S + 2N + 2F + 5 | 133 | 141 |
| E_c, unsigned | | 135 | 151 |
| w_c, unsigned | F + 1 | 25 | 25 |
| Y | S + 2N + 3F + 5 | 157 | 165 |
| the peak of Y, unsigned | | 156 | 164 |
| Y x COEFF_MAX | | 174 | 182 |

At N = count_bits = 32, T = 128, p = 2 and F = 24. The bounds are in `law_ranges`'s docstring. They are upper bounds: a stationary law does not reach the band's bound exactly.

## The vector

`vectors/lrn-w/cases.json` holds five cases, each run whole through the learner by `tests/test_lrn_w_vector.py`:

| case | what |
|---|---|
| W1, s16x1, T = 4, order 1 | label-0 windows (1,1,1,1) and (2,0,0,0): R = (8, 3), a_1 = (3/3) / (8/4) = 1/2, A_1 = 2^23. D = (-4, 8, -8, 2); D_w = 2^46 (-32, 64, -60, 24); the set (-65536, 131071, -122879, 49152), its first value a tie, -65535.5, to the even one. v1.0's set from the same D is (-65536, 131071, -131071, 32768) |
| W2, s24x3, T = 6, order 2 | three channels of three laws, so the three weights differ. Channel 0's label-0 windows give R = (2^24, 0, 1), so a_2 = 3 / 2^25 and a_2 2^24 = 3/2, a tie, rounded to 2 |
| W3, s16x1, T = 4 | the order's writes 3, -1 and a bool refused LEARN_ORDER; WHITEN_LAW for no label-0 window, (1,-1,1,-1) singular at order 1, (1,2,2,1) not positive definite at step 1, (1,2,1,0) at step 2 of order 2; then QUANTISE_INPUT with a law made and no label-1 window, a reset between each |
| W3b, s16x1, T = 3 | an update at order 2 refused LEARN_ORDER at its naming; at order 1 taken, a_1 = 3/5 |
| W4, s16x1, T = 4 | a reset clears record 4's lag sums, so the update at 20 is record 16's alone: R = (7, 2, 1), a_1 = 8/21. An order of 2 written between that update's naming and its making is the next update's: a = (120/377, 62/377) |

W1 was worked by hand in the design. Every case was then worked by `make_vector.py`, a script of the parcel's that imports nothing of the tree, with the law by the closed forms. It is kept at `Data/runs/2026-12-10-r10/scratch/LRN-W/make_vector.py`, in the round's folder and not in the tree. `python make_vector.py <out cases.json>` works the vector again, and its output is `make_vector.out` beside it (V1). The tree's own third route is `tests/test_lrn_w_support.py`.

## The tests, and the controls with what each printed

The gate row is `learner-whitens` (D0's "learner"). Its tests are named `test_gate_learner_whitens__*`, 72 of them, and its controls `test_control_learner_whitens__*`. Truth isolation, restated with the order in the script, is held under D0's row `truth-isolation`, by 8 tests named `test_gate_truth_isolation__*`. Together they are the 80 gate tests counted below.

| file | what it holds |
|---|---|
| `test_lrn_w_whiten.py` | the arithmetic. The band is the exact inverse for eleven laws of orders 1 to 8, corners included, and `stats.coloured.precision`'s own form at p <= 2. Levinson equals at p 1 and 2 the closed forms RTL-W's design computes, and gives back each law. At p 3 to 8 Levinson refuses exactly where a leading minor is not positive, and its law solves the Yule-Walker equations (C11). The step-down is the triangle at p <= 2. At p 3 to 8 it is every root inside the unit circle, on laws built from chosen roots, at the edge, and one unit of 2^-24 across it (C10). Each entry taking an order (`law`, `whitened`, `law_ranges`, `law_widths`) refuses T = 2p - 1 and takes T = 2p. The energy is the fabric's linear form. W1 holds as worked by hand. Also the weights with the least in each channel, the widths, and the edges of the estimate |
| `test_lrn_w_support.py` | the rule worked a third way, with nothing of `model/`, held to every figure of the vector |
| `test_lrn_w_vector.py` | each case run whole through `Learner` |
| `test_lrn_w_learner.py` | order 0 is v1.0's on LRN-B's four cases and LRN-D's two, by learners of `order_max` 2 and 0. Also: under s24x3, an update whose least energy is in channel 1, and one whose least is in channel 2, at orders 1 and 2, held to the rule written a third time; the refusals the vector does not hold, LEARN_ORDER's place last among an update's refusals, `order_max`'s bound, `run.learning` with the order and its `order_max`, and the law on `model.colour`'s own stream of the named colour |
| `test_lrn_w_isolation.py` | truth isolation with an order of 1, an update, a reset, an order of 2 written while that update runs, a second update and two commits, under both profiles |

The controls. Each is built wrong in one place inside its test file and is seen at the figure the vector or the hand working predicts:

| # | the fault | where it is seen |
|---|---|---|
| 1 | at order 0, one value of D changed | in LRN-B's and LRN-D's vectors |
| 2 | a lag sum taken a frame short | a_1 = 1/3, and the set differs |
| 3 | one count for every lag | a_1 = 3/8 on W1 |
| 4 | the positive-definite test removed | only where a divisor is zero: a division by zero at r_0 = 0 at order 1, (0,0,0,0), and at Delta = 0 at order 2, (1,1,1,1). Four estimates that are not positive definite with no zero divisor are refused WHITEN_LAW all the same, by the triangle (limit 12) |
| 5 | the reset leaving the lag sums | W4's update at 20: R = (21, 3, -5), a_1 = 4/21 for 8/21 |
| 6 | the band's corners dropped | W1's set (-73727, ...) for the near corner, (..., 53248) for the far |
| 7 | the step-down removed | a law made at each of the triangle's three edges, each a tie rounded onto it |
| 8 | the weights dropped, or inverted | W2's weights and set differ. Under one channel, W1 is unchanged by either |
| 9 | the order latched at the making | W4's first update takes the order of 2 written after its naming |
| 10 | each condition of the order's write removed alone, and the check at the naming | W3's bool taken, or its 3 and -1 taken; W3b's update named at order 2 and stopped at the making by `model.whiten`'s own ValueError, its words asserted whole: order 2, taps 3 |
| 11 | D's zero checked before the law | W3's first update names QUANTISE_INPUT for WHITEN_LAW |
| 12 | truth reaching a score, and an order that commits | at index 201 (the first record's index + 1), and at index 0 |
| - | a lag taken at the next lag | the law differs (`test_lrn_w_whiten.py`) |

**The five files are 163 tests, and all pass in 10.83 s:** 80 gate tests, 22 controls and 61 others (M1). By file, as collected: whiten 100, support 1, vector 14, learner 36, isolation 12. With LRN-B's and LRN-D's suites, which hold v1.0's learner and the reset, 450 pass in 83.69 s.

**Each of 37 one-place faults in `model/whiten.py`, `model/learner.py` and `model/run.py` fails these files (M3).** The faults cover each step: the estimate, the solve, the band and the pass, the energies and weights, the learner's lag sums, reset, order and refusals, and the runner. Six of them passed the tests of their day:
- Three passed the first commit's 130 tests: LEARN_ORDER checked before SWAP_INDEX; LEARN_ORDER checked before UPDATE_UNFINISHED; and `run.learning` not handing on its `order_max`. Two tests were added for them, and the three now fail.
- Three more passed all 133 tests of c4b1057, as the verifier VLRN-W found:
  - the least energy taken as channel 0's;
  - the step-down saying stationary for any law longer than 2;
  - `model.whiten`'s order check allowing 2p = T + 1.
  The tests for the weights with the least outside channel 0, for the step-down and Levinson at p 3 to 8, and for each entry at T = 2p - 1 were added for them. The control of the order's check at the naming now asserts the error it predicts, whole. The three now fail.

The controls that print, as each printed (M2). Long lines are cut at "...":
- `CONTROL one value of D changed at order 0, seen in: ['s16x1-the-tie', 's16x1-start-and-an-unmade-update', 's24x3-full-at-a-small-count', 's16x1-the-seam', 's24x3-the-reset-at-the-edges']`
- `CONTROL the positive-definite test removed: {'r_0 = 0 at order 1, (0,0,0,0)': 'ZeroDivisionError', 'Delta = 0 at order 2, (1,1,1,1)': 'ZeroDivisionError', '|r_1| = r_0 at order 1, (1,-1,1,-1)': 'WHITEN_LAW', '|r_1| > r_0 at order 1, (1,2,2,1)': 'WHITEN_LAW', 'step 1 at order 2, (1,2,2,1)': 'WHITEN_LAW', 'step 2 at order 2, (1,2,1,0)': 'WHITEN_LAW'}`
- `CONTROL the order's type check removed: ['LEARN_ORDER', 'LEARN_ORDER', None]`
- `CONTROL the order's range check removed: [None, None, 'LEARN_ORDER']`
- `CONTROL the order's check at the naming removed: 'ValueError: whitening is at an order of 1 or more with 2 * order <= taps; order 2, taps 3'`
- `CONTROL truth reaching a score, with orders: ['the real run is not the frozen model with its sets, first at index 201', ...]`, under both profiles
- `CONTROL an order that commits: ['the real run is not the frozen model with its sets, first at index 0', ...]`, under both profiles

The rest assert the figure they predict and print nothing: controls 2, 3 and 6, the lag at the next lag, 5, 7, 8, 9 and 11.

## Limits

Each limit is stated by the behaviour it concedes. A fault inside one of them passes every test here.

1. **Each channel's law alone,** with no covariance between channels. Noise correlated across channels is whitened channel by channel and no further.
2. **Order 2 at most in the definition.** A law of higher order is fitted, not whitened. `model.whiten` itself is general in p, for E3W's software runs. Above 2 the band is held for laws of orders 3, 4, 6 and 8 (C2). The step-down and Levinson's refusal are each held alone at p 3 to 8 (C10, C11).
3. **Lags inside a window of T frames only, and T >= 2p.**
4. **The per-lag estimate is not guaranteed positive definite.** With few windows WHITEN_LAW can refuse a law that a longer training would make. One count for every lag would be guaranteed positive definite, but it is biased: 0.090664 of Pd short at order 2 on the named colour, at any number of windows (C3).
5. **A law within about 2^-(F+1) of the stationarity edge rounds outside it and is refused,** though its exact estimate is stationary.
6. **Under the weights, a channel whose E is 2^(F+1) times the least or more gets weight 0.** Its optimal weight is below 2^-25 of the best channel's.
7. **The law is fitted as stationary.** Windows across a change of colour, before a reset, mix two laws.
8. **Label-0 windows are signal-free only by the injector's labels.** A pulse longer than T leaks into them ([lrn-b.md](lrn-b.md), limit 7) and biases the law.
9. **At a low order on real noise, the learner's own error, carried through the law, can cost more than the whitening gains.** E3W's forecast at HDH: orders 1 and 2 give 0.136 and 0.068, against v1.0's learner's 0.112 (E3W's ledger, 06:13, item 2 (b); an ESTIMATE of E3W's, not measured here) (E1).
   *Restated by the lead at round 10's close:* E3W's full run measured it, in software, on 2026-12-14 ([E3W-software](../studies/E3W-software.md)). At HDH, on the named training stretch of 32 blocks, order 1, the named model, found 0.08724 and order 2 found 0.03161, against v1.0's learner's 0.11216 and the matched filter's 0.41327: both below their forecasts and below v1.0's learner (E2). Order 1 is 1.93 standard errors behind v1.0's, which E3W's judge reads REACHES. At 128 blocks orders 1 and 2 found 0.11906 and 0.12840, still short of the matched filter. That is a result about sensitivity in software, not about the model's arithmetic.
10. **The set is the window's optimum for an estimated law and an estimated pulse,** and both carry training error. What that costs is EW's and E3W's to measure, not the model's.
   *Restated by the lead at round 10's close:* EW and E3W measured it in software, in the full runs of 2026-12-14: E1W PASS, reaching E0's efficiency in white noise ([E1W-software](../studies/E1W-software.md)); E2W PASS, its named set reaching the whitened filter in the colour try's stream within the tolerance its training size allows ([E2W-software](../studies/E2W-software.md)); E3W held at every station, MPP REACHES, CDM AHEAD, HDH SHORT and SRN SHORT against the matched filter ([E3W-software](../studies/E3W-software.md)). Each is a sensitivity result, whose authority is the statistics, not the model.
11. **The model has frames and no clocks.** The update's time is an ESTIMATE (T1), RTL-W's to measure.
   *Restated by the lead at round 10's close:* RTL-W measured it ([rtlw.md](../rtl/rtlw.md), W12). At 128 taps in the seam's chain the whitened update took 3,140 and 3,462 clocks at orders 1 and 2 under s16x1, and 9,277 and 10,291 under s24x3, each inside its F - 1 frames, 5,100 and 15,300 (T2).
12. **At p <= 2 the positive-definite test refuses nothing the rounded law's triangle would let through, except where a divisor is zero.** This is RTL-W's finding (its design, COMPUTED), and a test here holds it on every lag sum of a box (C9).
    - The reason: without a zero divisor, an estimate that is not positive definite gives an exact law strictly outside the triangle, or with |a_2| = 1 exactly, where A_2 is 2^F or -2^F with no rounding. Strictly outside, a rounding of at most a half in each coefficient cannot bring the rounded law back inside.
    - One caveat on the edge A_1 + A_2 = 2^F: there two ties rounded down together could land the law inside. But on that edge a_1 + a_2 - 1 = -(1 - k_1)(1 - k_2) = 0, so k_1 = 1 or k_2 = 1. At k_2 = 1, a_2 = 1 exactly: A_2 = 2^F with no rounding and no tie, and the triangle refuses it. So two ties need k_1 = 1, which is Delta = 0, a zero divisor. On the mirror edge A_2 - A_1 = 2^F, a_2 - a_1 - 1 = -(1 + k_1)(1 - k_2) = 0, so k_1 = -1, again Delta = 0, or k_2 = 1, refused the same way.
    - The test matters at two zero divisors only: r_0 = 0 at either order (no label-0 window, or a channel's frames all zero), and Delta = 0 at p = 2 (|r'_1| = r'_0). There it is what names the refusal WHITEN_LAW.
    - **What this concedes:** a fault that removes the test is seen only at a zero divisor. In the model that is a ZeroDivisionError, never a set made (control 4). In the fabric it would be whatever its divider gives there. So RTL-W's benches must drive both zero divisors: the vector's W3 holds r_0 = 0 at its u = 1, and Delta = 0 at order 2 is held by `test_lrn_w_learner.py` on (1,1,1,1), not by the vector.
    - The removal is also seen at the arithmetic's own level: the test holding Levinson to the closed forms compares the positive-definite verdicts directly (M3's faults `r0-zero-taken` and `singular-taken`).
    - At p >= 3, which only `model.whiten`'s callers in software use, nothing here shows the two equivalent, and the test is kept. What is held there is each check alone, at p 3 to 8:
      - the step-down against laws built from chosen roots, inside, on and outside the unit circle, at the edge, and one unit of 2^-24 across it (C10);
      - Levinson's refusal against Sylvester's criterion on the leading minors (C11).

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| L1 | Across channels, B': each row through its own band, weighted by round_half_even(2^F E_min, E_c) | DECISION | the lead's ruling, lead.md 06:04, Q1 | a later ruling |
| L2 | `order_max` = 2, set by the host through `lrn_order`; order 0 is v1.0's learner | DECISION | the same, Q2 | the same |
| L3 | F = `law_frac_bits` = 24 | DECISION | the same, Q3 | the same |
| L4 | Each lag over its own count of products | DECISION | LRN-W's design items 0 and 2, ruled at 06:04; EW's ledger names the same as its "Hazard 2" | the same |
| L5 | LEARN_ORDER 61, WHITEN_LAW 62, `lrn_order` 0xD58 rw, `lrn_cap_order` 0xD5C ro, no `lrn_law`; the order latched at the naming | DECISION | the same, Q4, Q5 and Q7 | the same |
| C1 | Levinson's law equals the fabric's closed forms, refusals included, on 3,000 random lag sums at each of p = 1 and 2 | COMPUTED | `test_gate_learner_whitens__levinson_is_the_fabrics_closed_forms_on_random_lag_sums` | that test |
| C2 | The band is 2^(2F) sigma_w^2 C_T^-1 exactly for eleven laws of orders 1, 2, 3, 4, 6 and 8, each at T in {2p, 2p+1, 2p+2, 2p+5, 16, 64} and at no other T; equal to `stats.coloured.precision` for p <= 2; not the inverse below 2p | COMPUTED | `test_gate_learner_whitens__the_band_is_the_windows_inverse_exactly_its_corners_included`, `..._the_band_is_the_statistics_own_closed_form`, `test_lrn_w_whiten_below_2p_taps_the_band_is_not_the_inverse` | those tests |
| C3 | One count for every lag: a = (1.53876, -0.62069), Pd 0.284172, 0.090664 short of the whitened filter's 0.374836; each lag over its own count: the law itself in the limit | COMPUTED | `Data/runs/2026-12-10-r10/scratch/LRN-W/design_check.py` part B, floats, in the round's folder and not in the tree. `python design_check.py spec/pulses/e0.toml BD`, from the tree's root, runs it again; its output is `partBD.out` beside it; EW's own figures agree (0.2842, 0.0907) | a rerun |
| C4 | Order 1 on the named colour, at its best law: Pd 0.256399, 0.118436 short | COMPUTED | the same script, part B | a rerun |
| C5 | F = 16 moves Pd by -1.458e-9, F = 20 by -2.882e-13 | COMPUTED | the same script, part D | a rerun |
| C6 | Under STW's three s24x3 colours, exact: the optimum Pd 0.444718, each row its own band with no weight 0.198964, v1.0's rows 0.179911 | COMPUTED | `Data/runs/2026-12-10-r10/scratch/LRN-W/channels_check.py`, in the round's folder and not in the tree. `python channels_check.py spec/pulses/e0.toml`, from the tree's root, runs it again; its output is `channels.out` beside it | a rerun |
| B1 | The widths of the table above at N = 32, T = 128, p = 2, F = 24 | COMPUTED | `model.whiten.law_widths`, held by `test_lrn_w_whiten_the_widths_are_the_designs` | that test |
| C7 | With a sixth key, `lags`, in a reset's record, LRN-D's test of the counts fails under both profiles. With v1.0's five keys, LRN-B's, LRN-D's and these files pass | MEASURED | LRN-W's pre-check runs of 2026-12-10, 06:32 ("3 failed, 284 passed"; two were this, and one was a module missing from the copy) and 06:34 ("417 passed in 77.45s"). They ran on a copy of the tree in LRN-W's scratch, with the lead's uncommitted draft of `spec/constants.py`, before the merge. There is no script: the runs are recorded in LRN-W's ledger, `Data/runs/2026-12-10-r10/ledger/LRN-W.md`, its entry of 06:36. To run it again, put `lags` into the reset's record in `model/learner.py` and run `python -m pytest tests/test_lrn_d_counts.py` | a rerun |
| C8 | On the named colour, 512 label-0 windows of 64 give each coefficient at most 0.044 off the law over 12 seeds, on both sides of it. 2,048 windows give at most 0.029. One count for every lag gives a_1 0.27 to 0.31 short | MEASURED | `Data/runs/2026-12-10-r10/scratch/LRN-W/colour_spread.py`, in the round's folder and not in the tree, run 2026-12-10 06:31 at 512 and 2,048 windows, seeds 2026121004 to 2026121015. `python colour_spread.py <the tree's root> 512 12`, and the same with 2048, run it again; the outputs are `colour_spread_512.out` and `colour_spread_2048.out` beside it | a rerun |
| C9 | At p <= 2, on every lag sum with R_0 from 0 to 12 and R_1, R_2 from -12 to 12, at T = 4 and 6: the law without the positive-definite test is the law with it, made or WHITEN_LAW, except at a zero divisor, where it divides by zero. The counts: 1,800 made, 13,550 refused and 1,550 zero divisors | COMPUTED | RTL-W's design (the lead's message of about 07:20, 2026-12-10); `test_lrn_w_learner_at_order_2_and_below_the_positive_definite_test_matters_only_where_a_divisor_is_zero`, run 07:33 | that test |
| C10 | At p 3 to 8 the step-down says stationary exactly when every root is inside the unit circle, on three sets of laws. First, 300 laws an order built from chosen roots exactly on the 2^-24 grid: a third inside, a third with a root on the circle, a third with one outside. Second, at the edge, a real root or a pair's modulus a step of 2^-(25-p) or 2^-(26-p) inside, on and outside. Third, each law on the edge moved one unit of 2^-24 in one coefficient, either way, judged by numpy's roots: 15 to 38 an order landed inside and as many outside, and 0 to 6 were skipped, within 1e-10 of 1 | COMPUTED | `test_lrn_w_whiten_above_order_2_the_step_down_is_every_root_inside_the_circle` and `..._the_step_down_at_the_edge_and_one_unit_across_it`, run 2026-12-10 11:08:50 after FREE | those tests |
| C11 | At p 3 to 8, on 400 r an order, Levinson makes a law exactly where every leading minor of the Toeplitz matrix of r_0..r_p is positive (Sylvester's criterion), and the law it makes solves the Yule-Walker equations. The r are the learner's own per-lag estimates from random windows, biased autocorrelations, random sequences, and r_0 = 0. 279 to 309 an order were made and 91 to 121 refused | COMPUTED | `test_lrn_w_whiten_above_order_2_levinson_refuses_exactly_where_a_leading_minor_is_not_positive`, run 2026-12-10 11:08:50 | that test |
| T1 | The update gains about 855 clocks under s16x1 and 2,445 under s24x3 at 128 taps with one 89 x 52 multiplier for the pass, about 215 and 525 with five; against T1's spare of 2,401 and 7,481 | ESTIMATE | LRN-W's design item 8 | RTL-W's measurement. *Restated by the lead at round 10's close:* measured, the order-2 update gains 763 and 2,472 clocks, inside the spare (T2) |
| E1 | At HDH, orders 1 and 2 forecast 0.136 and 0.068 against v1.0's learner's 0.112 | ESTIMATE | E3W's ledger, 06:13, item 2 (b), carried here on the lead's word (06:14) | E3W's run. *Restated by the lead at round 10's close:* E3W's run measured 0.08724 and 0.03161 against 0.11216 (E2) |
| E2 | *The lead's, round 10's close (2026-12-15):* at HDH, on the named training stretch of 32 blocks, E3W's full run found 8,933 of 102,400 (0.08724) at order 1, the named model, and 3,237 (0.03161) at order 2, against v1.0's learner's 11,485 (0.11216) and the matched filter's 42,319 (0.41327); the named model 1.93 se behind v1.0's, read REACHES; at 128 blocks orders 1 and 2 found 12,192 (0.11906) and 13,148 (0.12840) | MEASURED | [E3W-software](../studies/E3W-software.md), its tables and rows WC2 and WC3, from [e3w/judge-output.txt](../studies/e3w/judge-output.txt); the run of 2026-12-14 12:36:44 to 12:57:23 (WC6) | that output |
| T2 | *The lead's, round 10's close (2026-12-15):* at 128 taps in the chain the whitened update took 3,140 and 3,462 clocks at orders 1 and 2 under s16x1, and 9,277 and 10,291 under s24x3, against 5,100 and 15,300 in F - 1 frames. Over v1.0's 2,699 and 7,819 ([learn.md](../rtl/learn.md), L2) the order-2 update gains 763 and 2,472 clocks, inside T1's spare of 2,401 and 7,481 | MEASURED | [rtlw.md](../rtl/rtlw.md), W12: the LEARN-MARGIN-W lines of `rtlw-chain-s16x1` and `-s24x3`, 2026-12-10; the gains COMPUTED, 3,462 - 2,699 and 10,291 - 7,819 | that line in the gate's run |
| M1 | The five files are 163 tests: 80 gate tests (72 `test_gate_learner_whitens__*` and 8 `test_gate_truth_isolation__*`) and 22 controls, counted by `--collect-only`, and by file 100, 1, 14, 36 and 12. All pass in 10.83 s. With LRN-B's and LRN-D's suites, 450 pass in 83.69 s | MEASURED | each run after `timesheet.py check desktop --short` said FREE, on 2026-12-10, between 11:17:53 and 11:19:34, one after another: `python -m pytest --collect-only -q -p no:cacheprovider tests/test_lrn_w_*.py`, "163 tests collected"; the five files alone with `-q`, "163 passed in 10.83s"; the same files with `tests/test_lrn_b_*.py tests/test_lrn_d_*.py` and `-q`, "450 passed in 83.69s". The second commit's text gave 11, 28 and 8 for three of the files, which summed to 122 and not to its 132: they were wrong, and these are read from the collection | a rerun; the times move with the desktop's load |
| M2 | The controls' lines above, each as printed | MEASURED | the runs of 06:46:30 and 07:08:46, the lines that hold "CONTROL"; control 4's line from the run of `tests/test_lrn_w_learner.py` with `-s` at 07:33:26 | a rerun |
| M3 | Each of 37 one-place faults fails these files. Three passed the first commit's 130 tests and fail the two tests added for them. Three more, VLRN-W's, passed c4b1057's 133 and fail the tests added for them | MEASURED | `Data/runs/2026-12-10-r10/scratch/LRN-W/mutate.py`, in the round's folder and not in the tree. `python mutate.py <worktree> <copy folder>` runs it again on a copy, never the worktree. On 2026-12-10, 07:04 to 07:08 against the committed 6a28e64, "DONE 31 caught, 3 survived" (`mutate-0705.out`); at 07:08 against the two tests added, "DONE 3 caught, 0 survived" (`mutate-0712.out`); 11:12:11 to 11:17:43, all 37 against these files, "DONE 37 caught, 0 survived" (`mutate-1112.out`). VLRN-W's three alone, by `three_faults.py` beside it, against c4b1057's test files and these: each "SURVIVED" with "133 passed", then each "CAUGHT", every failing test named (`three_faults-1110.out`). Each fault is a one-place text edit that a reader can make by hand, and is listed in the script | a fault of a shape not tried that passes: each limit above names one |
| V1 | The vector's figures: W1 by hand; every case by `make_vector.py`, which imports nothing of the tree; the third route in the tree is `test_lrn_w_support.py` | READ | LRN-W's ledger, 06:01 and the build's entries; `python -m pytest -q -p no:cacheprovider tests/test_lrn_w_support.py` | a figure that differs from what `test_lrn_w_support.py` works out |
