# STW: the whitened filter's statistics, `stats/coloured.py`

Written by parcel STW in round 9, 2026-12-07. Labels are those of [the design](../studies/D0-rough-design.md). Every figure on this page is in the register at the end, with the test that holds it, the command that prints it, or the ruling it comes from. The source is [D8-coloured.md](../sources/D8-coloured.md), whose rows R1 to R6, C1 to C7 and M1 to M3 this page cites by number.

## What this is, and what it is not

`stats/coloured.py` gives the detection index d, and so the efficiency Pd, of any filter at one known index in stationary Gaussian noise of a known colour: the frozen model's set, the optimum within the core's window (the whitened filter), or any other set. It is the second authority for sensitivity, as `stats/` is for white noise ([stat.md](stat.md)), and it imports nothing from `model/`.

**What a pass of the gate `statistics-coloured` is evidence of.** The code in `stats/`, run on numpy test streams of its own, counts what the coloured figure predicts, and reports a detector that does not. It is not evidence about the reference model, the RTL or the card. It is not evidence about the model's coloured stream either: E2K's seam test is that, and it claims the same gate row. A bit-identity pass is not evidence about sensitivity, and nothing here is evidence that the fabric is correct.

## The module

| function | what it gives |
|---|---|
| `Colour(ar, sigma_w)` | one channel's law: `ar` is `(a1,)` or `(a1, a2)` for v[n] = a1 v[n-1] + a2 v[n-2] + w[n], and `sigma_w` the innovation's standard deviation |
| `NAMED` | the ruled colour (below), with `white_sigma` 1477, `pulse` "e0", `amplitude` 1, `taps` 64, `pfa` 0.01, `profile` "s16x1" |
| `whitened_coefficients(pulse_rows, colours, exact=False)` | the window's optimum, row c = sigma_ref^2 C_c^-1 s_c, in the correlation form; floats, or Fractions with `exact=True` |
| `deflection(coeffs, injected, colours)` | d of any set: d^2 worked exactly and rounded once, d its IEEE square root |
| `threshold_known(pfa, coeffs, colours)` | Q^-1(pfa) sqrt(sum of h_c^T C_c h_c), the stationary noise's threshold |
| `check_whitened(found, n, pfa, d_claim, d_rival, m=None, z=4.0)` | `stats.tolerance.check_efficiency`, refused when it cannot tell the claim from its rival |
| `marginal_variance`, `correlations`, `covariance`, `precision` | the law's own figures, as Fractions when the law is rational |
| `whitened_d2`, `figure` | d^2 of the optimum as a Fraction; the matched and whitened figures together |
| `ar_noise(profile, frames, colours, seed, piece=12_800)` | test streams only: the recursion in float64, each piece begun stationary, each sample rounded once |

The first six are the contract that E2K's seam test calls, ruled by the lead on 2026-12-07 at 07:59. A change to them goes through the lead. The rest may change. Each function's docstring gives its arguments, what it returns and what it refuses. No refusal name is new: a law outside the stationary triangle is SIGMA, and a tolerance that cannot tell a claim from its rival is TOLERANCE_UNDEFINED (the lead, 07:35).

**Exact arithmetic, and where it ends.** Every input is taken at its exact value as a Fraction, a float as the binary fraction it holds.
- Every sum, quadratic form and ratio is worked exactly. Where a float is needed it is rounded once, to the exact rational's nearest float: each coefficient, each d^2, and the h^T C h under a threshold.
- d is the IEEE square root of the rounded d^2. So d is the same float on every platform, whatever numpy's summation order. It is two roundings from the exact root, not one, and can differ in its last place from the nearest float to the exact root.
- A threshold is the square root of the rounded h^T C h times `q_inv(pfa)`, and a Pd is `stats.theory`'s Q of a float. Both are floating point, not exact.

## The named colour

The lead ruled the colour at 07:48, on E2K's law: two poles, at r = 19/20 and a period of 23.95 frames, near e0's band.

| quantity | value |
|---|---|
| a1, a2 | 367/200, -361/400 |
| sigma_w | 167,943/1,000 |
| poles | r = 19/20, period 23.9518 frames |
| gamma0 | sigma_w^2 x 24,352,000 / 314,847 = 2,181,518.444246 |
| marginal sigma | 1476.996427 |
| rho1, rho2 | 734/761 = 0.964520, 0.86739 |
| the stream before frame K | white, sigma 1477 |

**The marginal is computed from the law, never held to a round number.** gamma0 is 10.555754 below 1477^2, 4.839e-6 of it. The marginal sigma is 1476.996427, not 1477.

## The figures

Pfa 0.01, e0 at amplitude 1, 64 taps, the named colour. Each d^2 is exact before its one rounding, and each d is its IEEE square root.

| case | d | Pd |
|---|---|---|
| the frozen model (e0 as the filter) in the colour | 1.3048382084 | 0.153507 |
| **the whitened filter, the 64-tap window's optimum** | **2.0072752146** | **0.374836** |
| the gap, whitened less frozen | | 0.221329 |
| the stream's optimum (14.45b), which the core cannot hold | 2.0073111813 | 0.374849 |
| the whitened set, were it to meet white noise at the marginal | | 0.253197 |
| e0 in white noise at 1477 (D8, for scale) | 2.326864 | 0.500206 |

**In closed form.** With E = 11,811,446, S1 = 10,894,315 and S2 = 8,296,909, e0's energy and its sums of products at lags 1 and 2:

    160,000 sigma_w^2 d_w^2 = 829,077 E - 1,117,148 S1 + 288,800 S2 - 651,605 = 18,182,669,317
    d_w^2 = 454,566,732,925 / 112,819,404,996

The last term is the window's (next section). e0's first and last samples are zero, but s[1] = 1 and s[62] = -2 are not.

## The window's inverse, in closed form

For T of at least 4 taps, sigma_w^2 C_T^-1 is a band of half-width 2. Its interior diagonal is 1 + a1^2 + a2^2, its first off-diagonal a1 a2 - a1, and its second -a2. At each end the corners differ: (0,0) = 1, (1,1) = 1 + a1^2, (0,1) = (1,0) = -a1, the same mirrored at the far end (source, C3).

**Derivation.** Write the window's joint density as that of its first pair times the innovations that follow. For n from 2 to T-1, w[n] = v[n] - a1 v[n-1] - a2 v[n-2] is independent of (v[0], v[1]) and of the others, with variance sigma_w^2. So

    v^T C_T^-1 v = (v0, v1) S^-1 (v0, v1)^T + (1 / sigma_w^2) x the sum over n = 2 .. T-1 of w[n]^2

where S is the stationary pair's covariance, gamma0 [[1, rho1], [rho1, 1]]. Since gamma0 (1 - rho1^2) = sigma_w^2 / (1 - a2^2), sigma_w^2 S^-1 = [[1 - a2^2, -a1 (1 + a2)], [-a1 (1 + a2), 1 - a2^2]]. The sum of squared innovations gives the band. Near the start it is missing what the innovations at n = 0 and 1 would have added, and the pair's term puts back exactly the corners above: 1 - a2^2 + a2^2 = 1, 1 - a2^2 + a1^2 + a2^2 = 1 + a1^2, and -a1 (1 + a2) + a1 a2 = -a1. At the far end nothing follows v[T-1], so the band stops short in the mirror image. T of at least 4 keeps the two ends apart. `test_gate_statistics_coloured__the_closed_form_inverse_is_exact` multiplies C_T by it in Fractions and finds the identity, for five laws at T = 4, 5, 6 and 64. Its control finds that the band without its corners is not the inverse.

**The window against the stream** (source, C4). The stream's figure for a finite pulse is the energy of s[n] - a1 s[n-1] - a2 s[n-2] over sigma_w^2, taken to two samples past the pulse. The window's is that less two end terms over sigma_w^2: (a1 s[0] + a2 s[1])^2 + a2^2 s[0]^2 at the start, and the same of s[T-1] and s[T-2] at the end. For e0 they are a2^2 (1^2 + 2^2), the -651,605 above. Over the stream they would cost 1.36e-5 of efficiency, which no count can see. A pulse with larger end samples loses more, and the gate's window control shows one.

**By hand** (`test_gate_statistics_coloured__the_hand_cases`). For a1 = 1/2, a2 = -1/4, sigma_w = 1:
- a delta mid-window gives 1 + a1^2 + a2^2 = 21/16; at the first sample, 1; at the second, 1 + a1^2 = 5/4;
- the pulse (1, 2, 3) has innovations 1, 3/2, 9/4, -1 and 3/4, so the stream's figure is 79/8;
- the window's is 79/8 - 1/16 = 157/16.

For one pole at 1/2 and sigma_w = 1:
- the pulse (1, 2, 3) gives 19/2 over the stream. Its window in the test is [1, 2, 3, 0], since a window has at least 4 taps. The start's end term is (a1 s[0])^2 = 1/4. At the far end s[3] = 0, so there is no end term there. The window's figure is 19/2 - 1/4 = 37/4;
- a delta mid-window gives 5/4. At unit marginal variance, sigma_w^2 = 3/4, this is Example 14.2's 5/3 (source, M1).

## Several channels: one scale for the set

With the channels' noises independent, d^2 sums over channels and the optimal set is C_c^-1 s_c on each row, under **one** common scale (source, C6). `whitened_coefficients` returns row c = sigma_ref^2 C_c^-1 s_c, with sigma_ref the first row's sigma_w. For one row that is sigma_w^2 C^-1 s.

**The wording of STW's 07:56 entry, "row c is sigma_w,c^2 C_c^-1 s_c", was wrong for more than one row.** It scales each row by its own channel's sigma_w^2, which changes the weights between channels when their sigma_w differ. Each row is then still its channel's optimum, but the set is not the set's optimum, and its d is lower: by more than a thousandth for the s24x3 colours (`test_stw_one_scale_for_the_whole_set`). STW found this while writing the module and proposed one scale. The lead ruled it in at 08:03. For one row the two wordings are the same, so E2K's seam test, in s16x1, sees no change.

## The contract, as ruled

- **A row** is a sequence of `taps` numbers, oldest sample first. A set is one row or a sequence of rows, one per channel, as `stats.theory.deflection` takes them. A number is an int, a Fraction or a float, never a bool.
- **`whitened_coefficients(pulse_rows, colours, exact=False)`** returns the set above. With `exact=False` it is a float64 array of the set's shape; with `exact=True` it is nested lists of Fractions, and every input must be an int or a Fraction. It refuses SHAPE, VALUE_TYPE, NOT_FINITE, SIGMA, ZERO_SET and INEXACT_INPUT.
- **`deflection(coeffs, injected, colours)`** returns (sum of h_c . s_c) / sqrt(sum of h_c^T C_c h_c), signed. Its refusals are those of `whitened_coefficients`, and SHAPE when `coeffs` and `injected` differ in shape: one row against a sequence of rows, a different number of rows, or a different width. Each clause is held alone by `test_stw_deflection_refuses_each_difference_of_shape`. Its control, `test_stw_control__deflection_with_one_shape_clause_taken_out_is_caught`, takes each clause out of a copy of the module and shows that only that clause's case then passes unrefused.
- **`threshold_known(pfa, coeffs, colours)`** returns Q^-1(pfa) sqrt(sum of h_c^T C_c h_c). This is in the units of the score sum h . x, before any shift the model applies to its score. It refuses PROBABILITY_RANGE as well.
- **`check_whitened(found, n, pfa, d_claim, d_rival, m=None, z=4.0)`** returns `check_efficiency`'s dict, plus `rival` (the rival's predicted efficiency), `gap` and `catch_margin`.
  - With `m` given, `pfa` is the `pfa_effective` that `stats.recovery.threshold_from_scores` returned.
  - **It refuses TOLERANCE_UNDEFINED when the catch margin, (z + 4) se, exceeds the gap between the two predicted efficiencies.** A pass would then say nothing about which of the two ran.
  - **Its refusals come in this order, as the code runs:**
    1. `pd_matched` refuses a bad `pfa`, `d_claim` or `d_rival`: PROBABILITY_RANGE, VALUE_TYPE, NOT_FINITE.
    2. `stats.tolerance.catch_margin` refuses a bad `n`, `m` or `z`: COUNT_RANGE, TOO_FEW_NOISE_SCORES, VALUE_TYPE, NOT_FINITE. It also refuses TOLERANCE_UNDEFINED when n Pd (1 - Pd) is below 25.
    3. The rule above refuses TOLERANCE_UNDEFINED.
    4. `check_efficiency` runs last. Only `found` is still unchecked there: COUNT_RANGE.
  - So a bad `found` at sizes the rule refuses gives TOLERANCE_UNDEFINED, not COUNT_RANGE. An `m` of 9,999, too few scores at pfa 0.01, gives TOO_FEW_NOISE_SCORES at those sizes (`test_stw_each_refusal_by_name`).

## The integer form, and 18 bits

sigma_w^2 C_T^-1 e0 is integers over 160,000:
- **the interior:** 829,077 s[k] - 558,574 (s[k-1] + s[k+1]) + 144,400 (s[k-2] + s[k+2]);
- **the corners:** (0,0) 160,000, (1,1) 698,756 and (0,1) -293,600, mirrored at the far end;
- **the set's own taps:** its peak is 2,062,988 at tap 35. Taps 0 to 3 are 717,200, -178,862, -853,489 and -52,987; taps 60 to 63 are 398,136, 745,683, 452,854 and -712,400;
- **the stream's form** would add taps at k = -1 and 64 (144,400 and -288,800), which the core does not have.

`stats.quantise` gives one 18-bit set from the floats and from the integer form.
- **Its peak is 131,071**, its L1 3,180,738, its smallest tap 3,367, and no tap is zero.
- **The largest filter value it can make in s16x1** is 3,180,738 x 32,768 = 2^36.60.
- **Its d is lower by 1.26e-11**, relative, and its Pd by 9.6e-12 (`test_stw_the_integer_form_and_the_18_bit_set`). In the gate the real and 18-bit sets disagreed on 0 of 100,000 injections.

Coarser sets cost what is predicted:

| bits | cost in Pd |
|---|---|
| 3 | 0.03037 |
| 4 | 0.00895 |
| 5 | 0.00045 |
| 6 | 0.00017 |

**Rounding in the model's stream** (`test_stw_the_rounding_bounds`):
- Rounding each output sample once adds about 1/12 to C's diagonal. d falls by 2.8e-8.
- Rounding the state at every step adds an error of variance at most 1/4 to each innovation. d falls by 4.4e-6.

Both are far below anything a count can see. Neither is measured on the model's stream here; that is E2K's.

## The start at frame K

The stream is white at 1477 before K and coloured from K. The figure is for the stationary law, so the start must die away before a judged window.

**E2K's start, as designed, fed the recursion from two independent white samples at 1477.** The stationary pair has lag-1 correlation 0.9645, the white pair 0, and the resonance starts far from its law (`test_stw_the_start_at_k`):
- **the variance** from K to K+5 is 4.1947, 8.874, 13.301, 16.1518, 16.7708 and 15.209 times the marginal's;
- **the state's covariance** is within 1e-7 of the marginal only after 187 frames;
- **the chance** that a sample of the transient leaves s16x1's range is 1.1e-7 per change and channel.

The judged windows are not touched (`test_stw_the_start_does_not_reach_the_judged_windows`). A window starting 64 frames after K moves the whitened Pd by 1.7e-10 and the frozen model's by 3.9e-6; from 256 frames on, by under 1e-14 each. The burst does fall in the first frames that the learner's sets train on, which is E2K's to weigh.

**The cure, ruled at 07:59 into E2K's generator:** one special frame at K, v[K] = (734/761) v[K-1] + w', with w' at sigma' = 19,497/50.
- The exact conditional variance is gamma0 (1 - rho1^2) = 37,606,468,332 / 247,325. Its root, 389.939532, is irrational; 19,497/50 is it to three decimals.
- The peak variance is then 1.0000047 of the marginal's. The residue is the white 1477 against the marginal 1476.996427, and the rounding of sigma'.
- The state is within 1e-7 after 39 frames, and the chance of leaving the range is below 1e-100.

## Independence, and what the tolerance assumes

`stats.tolerance` treats trials, and the m scores of a measured threshold, as independent. In colour they are not exactly, so the correlations are stated here and not corrected for (`test_stw_the_score_correlations`).
- **The whitened set's scores** correlate by +2.6e-6 at 64 frames apart and -4.2e-9 at 128: nothing.
- **The frozen model's** correlate by +0.0417 at 64 and -9.42e-4 at 128.
  - **Crossings 64 apart.** To first order, an indicator's correlation is phi(z)^2 rho / (p (1 - p)), with z the threshold in standard units and p its probability. For noise crossings 64 apart that is 0.026652^2 x 0.0417 / 0.0099 = 3.0e-3. A count of such crossings has its variance raised by about 0.6%, its se by 0.3%.
  - **Hits 128 apart,** at the frozen model's Pd of 0.1535 (z = 1.0215): -4.1e-4.
- **The gate's own layout** takes one signal-free score in each gap of 128, so its frozen model's scores are 128 apart.

## The tolerance, and when the check can tell

At the named figure the gap between the whitened filter and the frozen model is 0.221329. Where m is given, every row below is worked at pfa_effective = (k + 1)/(m + 1), k = floor(0.01 m), which is what `threshold_from_scores` hands on. The lead ruled this at 08:03. Rows with a known threshold keep pfa 0.01.

| n | m | pfa | tolerance | catch margin | gap / se |
|---|---|---|---|---|---|
| 100,000 | known | 0.01 | 0.00612 | 0.01225 | 144.58 |
| 100,000 | 100,000 | 0.0100099 | 0.01892 | 0.03784 | 46.81 |
| 100,000 | 300,000 | 0.0100033 | 0.01201 | 0.02403 | 73.70 |
| 50,000 | 150,000 (E2K's full run) | 0.0100066 | 0.01699 | 0.03398 | 52.12 |
| 4,000 | 12,000 (E2K's short form) | 0.0100825 | 0.05999 | 0.11997 | 14.79 |
| 4,000 | known | 0.01 | 0.03062 | 0.06123 | 28.92 |
| 25,000 | 25,000 | 0.0100396 | 0.03781 | 0.07562 | 23.44 |
| 25,000 | known | 0.01 | 0.01225 | 0.02449 | 72.29 |

Every row is held by `test_stw_the_tolerance_table`. At E2K's short form two figures stand near each other, and the test asserts both:
- **14.79 is the gap at pfa_effective over se, 0.221768 / 0.014997.** It is the table's row, and it is the gap `check_whitened` works: it takes both efficiencies at the `pfa` it is passed, which with m given is pfa_effective.
- **14.7585 is the gap at pfa 0.01, 0.221329, over the same se.** It is the figure the lead ruled for E2K at 08:04. E2K's 14.7584 is the same figure, worked from the rounded 0.221328 / 0.014997. `check_whitened` does not work it.

Both are far above the catch margin's 8 se, so neither moves a verdict.

**`check_whitened` checks from n = 307 with a known threshold, from 390 at m = 12,000, and from 412 at m = 10,000.** Below those it refuses: at n 306, 389 and 411 respectively, the catch margin exceeds the gap (`test_control_statistics_coloured__check_whitened_refuses_where_a_pass_cannot_tell_claim_from_rival`).

## The gate: `statistics-coloured`

**The data** (`tests/test_stw_gate_coloured.py`) is `ar_noise` streams in pieces of 12,800 frames, each piece begun stationary by a joint draw of its first two samples. 128 divides 12,800, so every trial's window and every signal-free score's lies inside one piece.
- **s16x1:** the named law, e0 at amplitude 1, 100,000 injections 128 apart from frame 0, seed 2026120710. One signal-free score sits in each gap, so m = 100,000 from the stream itself.
- **s24x3:** e0 with gains (3, -1, 2), and each channel its own colour and its own draw, seed 2026120711:
  - channel 0 is the named law with sigma_w scaled by 5527.65 / 1477, to 18,566,602,479 / 29,540,000;
  - channel 1 is one pole at -3/5, sigma_w 5527.65 x 4/5;
  - channel 2 is one pole at 4/5, sigma_w 5527.65 x 3/5;
  - each marginal is within 0.02 of 5527.65. There are 25,000 injections 128 apart, so m = 25,000.
  - Here the whitened figure is 0.44472 and the frozen model's 0.17991 (`test_stw_the_setups_are_at_the_stated_operating_point`).

The streams hold their law. Each channel's variance and its correlations at lags 1 and 2 are within 5 se of the law's, the se read from the spread of the pieces. Each piece's first 8 frames are within half the marginal of it.

**The gate's tests, as run on 2026-12-07 at 08:41** (`python -m pytest -s tests/test_stw_gate_coloured.py tests/test_stw_coloured.py`, 91 passed in 21.38 s, the gate's file 33 of them; every figure below as at 08:20, when the gate's file alone passed 33 in 17.3 s):

| test | found of n | efficiency | figure | deviation |
|---|---|---|---|---|
| s16x1 whitened, real and 18-bit, known threshold | 37,294 of 100,000 | 0.37294 | 0.37484 | -1.2 se, INSIDE |
| s16x1 whitened 18-bit, measured threshold, m 100,000 | 37,164 of 100,000 | 0.37164 | 0.37498 | -0.7 se, INSIDE |
| s24x3 whitened, real and 18-bit, known threshold | 11,173 of 25,000 | 0.44692 | 0.44472 | +0.7 se, INSIDE |
| s24x3 whitened 18-bit, measured threshold, m 25,000 | 10,897 of 25,000 | 0.43588 | 0.44531 | -1.0 se, INSIDE |
| s16x1 frozen model, its own figure, known threshold | 15,053 of 100,000 | 0.15053 | 0.15351 | -2.6 se, INSIDE |
| s24x3 frozen model, its own figure, known threshold | 4,504 of 25,000 | 0.18016 | 0.17991 | +0.1 se, INSIDE |
| s16x1 whitened 18-bit at E2K's short form's sizes, m 12,000 | 1,501 of 4,000 | 0.37525 | 0.37601 | -0.1 se, INSIDE |

Noise alone crossed each known threshold at the stated rate: 1,008 and 984 of 100,000 for s16x1's 18-bit whitened set and frozen model, and 267 and 276 of 25,000 for s24x3's.

**The controls,** each judged as if it were the whitened filter, with the frozen model as the rival, at a known threshold unless said:

| control | predicted | found | deviation | verdict |
|---|---|---|---|---|
| tap 17 sign-flipped, the stated margin (0.01688 below, 11.0 se) | 0.35796 | 0.35606 | -12.3 se | OUTSIDE; INSIDE its own prediction |
| the same, judged with a tolerance worked for 5,000 injections (0.02738) | | | -0.01878 | INSIDE: the trap |
| the frozen model, s16x1 | 0.15351 | 0.15053 | -146.5 se | OUTSIDE |
| the frozen model, s16x1, measured threshold | | 0.15162 | -47.2 se | OUTSIDE |
| the frozen model against D8's white figure, 0.50021 | | 0.15053 | -221.2 se | OUTSIDE |
| the frozen model, s24x3 | 0.17991 | 0.18016 | -84.2 se | OUTSIDE |
| the frozen model at E2K's short form's sizes | | 0.16500 | -14.1 se | OUTSIDE |
| whitened for one pole 12/13 | 0.25264 | 0.25029 | -81.4 se | OUTSIDE |
| whitened for r 0.95 at period 18 | 0.28004 | 0.27772 | -63.4 se | OUTSIDE |
| whitened for the conjugate, a1 to -a1 | 0.14710 | 0.14401 | -150.8 se | OUTSIDE |
| whitened for (315/169, -12/13) | 0.374557 | 0.37256 | -1.5 se | INSIDE: a stated limit; `check_whitened` refuses it as the rival |
| s24x3 channel 2 whitened for channel 0's colour | 0.38314 | 0.38856 | -17.9 se | OUTSIDE |
| e0 rolled by 8: the window's optimum against the window's figure | 0.37365 | 0.37324 | -0.3 se | INSIDE |
| the same against the stream's figure | 0.38638 | 0.37324 | -8.5 se | OUTSIDE |
| 3-bit set, paired against the real set | cost 0.03037 | cost 0.03001 | paired se 0.00094 | found; and OUTSIDE as the whitened filter |

**One control was changed from the design, and the lead ruled it as changed (08:35).** The trap shows the same thing at either size: a tolerance worked for fewer injections than were made passes a real fault. Only its reliability differs.
- STW's 07:56 entry named a tolerance worked for 10,000 injections (0.01936). At 100,000 the fault's own se is 0.00152. Its predicted shortfall, 0.01688, is then only 1.6 se inside 0.01936, so the trap's verdict would hang on the seed, failing on about one in twenty.
- Worked for 5,000 injections the tolerance is 0.02738, 6.9 se clear of the shortfall.
- The test also asserts the 10,000 figure.

## The stated limits, as ruled

The lead ruled at 07:59 that these are stated, not cured:
- **Colours near the named one pass as it** (`test_stw_the_near_colours_pass_as_the_named_one`), at 100,000 injections with a known threshold:
  - the filters whitened for r 0.95 at periods 22 to 28, tried every quarter frame, are within 2.1 se of the named figure, the farthest 2.06 se at period 28;
  - those for radii 0.93 to 0.98 at the named period, tried every 0.005, are within 1.7 se, the farthest 1.67 se at 0.98;
  - the filter for (315/169, -12/13) is 0.18 se away (`test_stw_the_near_colour_is_a_fifth_of_a_standard_error_away`).
- **At the short form,** nothing between periods 20 and 30 or radii 0.90 and 0.98 is told apart from the named colour. Tried every half frame and every 0.01, the farthest are 0.90 and 1.15 se, inside the tolerance's 4 se (the same test). The sweep can see: period 18 and radius 0.85 are more than 50 and 30 se away at 100,000.
- **The stream's band form cut to 64 taps** is 0.00105 below the window's optimum, 0.69 se at 100,000: INSIDE (`test_stw_the_stream_band_cut_to_the_window`).
- **The frozen model's scores correlate by +0.0417 at 64 frames.** The effect on a count is above.
- **The s24x3 case is a statistics control on numpy streams,** not a card claim.

The design of 07:56 worked these from scripts outside the tree, at the few points it tried. The lead asked at 08:35 that each be held in the tree, and the tests named above hold them on the grids stated.

## What this cannot see

1. **The model's stream is not the chapter's process.** Its integers, its discrete Gaussian with its table's tails, and its fixed-point recursion are bounded above, not measured. E2K's seam test (the plan's W3) is that measurement.
2. **Rounding that is not independent of the noise.** If an integer recursion's rounding error correlated with the noise, Cauchy-Schwarz would bound its effect on d only at about 1e-3, not 1e-7.
3. **Which colour a filter was whitened for,** near the named one (the stated limits).
4. **A stream that starts, or changes colour, at a frame** is outside every formula here until its start has died away. A window across the change is outside.
5. **Order 1 or 2 only,** every channel independent of every other. A window of at least 4 taps. Nothing below Pfa 0.01 is tested.
6. **A test at one known index.** A detector sliding over a stream is not described, as for D8.
7. **numpy test streams,** not the instrument's ([stat.md](stat.md), limit 9). A seed of numpy's is not promised to give the same stream in every numpy version.
8. **Counts that are not independent.** `check_whitened` cannot tell whether its trials were. The gate's are 128 apart in the stream; the correlations they carry are stated above.
9. **The window form is COMPUTED, not read** (source, C1). Kay's book is unread.

## What the lead must restate elsewhere

- **[stat.md](stat.md):**
  - limit 4 says coloured noise is "outside every formula here": stationary autoregressions of order 1 or 2 are now inside `stats/coloured.py`;
  - the modules table gains a row;
  - limit 15, the source, gains [D8-coloured.md](../sources/D8-coloured.md), which was read on the typeset pages.
- **D0,** section 6, the third limit on D8: the source is now committed.
- **[D8.md](../sources/D8.md):**
  - P5's "no page was given" is page 259;
  - P1 to P4's falsifier, "the typeset page", has been read and agrees (D8-coloured.md, "A by-product").

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| F1 | The named colour is a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000, white at 1477 before frame K: E2K's law | DECISION | the lead, 2026-12-07 07:48, ruled with STW's alternative at 07:59; `stats.coloured.NAMED` | `test_stw_the_named_law_is_the_ruled_one` |
| F2 | gamma0 = sigma_w^2 x 24,352,000 / 314,847 = 2,181,518.444246, 10.555754 below 1477^2; the marginal sigma 1476.996427; rho1 = 734/761; r = 19/20; period 23.9518 | COMPUTED | source C2; `test_stw_the_named_law_is_the_ruled_one`, by the Yule-Walker equations solved in that test | the test |
| F3 | The window's inverse is the band of half-width 2 with the corners stated, exactly, for T of at least 4 | COMPUTED | source C3, derived above; `test_gate_statistics_coloured__the_closed_form_inverse_is_exact` | the test; its control, the band without corners |
| F4 | The window's figure is the stream's less the two end terms stated | COMPUTED | source C4; `test_gate_statistics_coloured__the_window_is_the_stream_less_two_end_terms` | the test |
| F5 | d_w^2 = 454,566,732,925 / 112,819,404,996, d_w = 2.0072752146; the integer sums give 18,182,669,317 | COMPUTED | `test_gate_statistics_coloured__the_named_figure_four_ways` | the test's four routes |
| F6 | The frozen model's d is 1.3048382084, Pd 0.153507; the whitened Pd 0.374836; the gap 0.221329; the whitened set in white noise at the marginal, 0.253197; e0 white at 1477, 0.500206 | COMPUTED | `test_gate_statistics_coloured__the_named_efficiencies` | the test |
| F7 | The stream's figure is d 2.0073111813, Pd 0.374849; the window costs 1.36e-5 | COMPUTED | `test_gate_statistics_coloured__the_window_and_the_stream_differ_by_the_ends_term` | the test, with R6's integral on 2^16 points |
| F8 | The hand cases: 21/16, 1, 5/4, 79/8, 157/16, 19/2, 37/4, 5/4; and Example 14.2's 5/3 | COMPUTED | `test_gate_statistics_coloured__the_hand_cases` and `..._example_14_2`, by elimination in Fractions on each window | the tests |
| F9 | A scale per row lowers d by more than a thousandth for the s24x3 colours; one common scale gives the optimum | COMPUTED | `test_stw_one_scale_for_the_whole_set` | the test |
| F10 | One scale for the set, as worded above, is the contract | DECISION | the lead, 2026-12-07 08:03, on STW's message of 08:03 | a later ruling |
| F11 | The integer form over 160,000: its interior and corner coefficients, peak 2,062,988 at tap 35, taps 0 to 3 and 60 to 63 as stated | COMPUTED | `test_stw_the_integer_form_and_the_18_bit_set` | the test |
| F12 | The 18-bit set has peak 131,071, L1 3,180,738, smallest tap 3,367 and no zero; its largest value in s16x1 is 2^36.60, below 2^37; its d is lower by 1.26e-11 relative, its Pd by 9.6e-12 | COMPUTED | `test_stw_the_integer_form_and_the_18_bit_set`; `test_stw_quantising_to_18_bits_costs_nothing_that_can_be_measured` | the tests |
| F13 | Coarser sets cost 0.03037 (3 bits), 0.00895, 0.00045 and 0.00017 (6 bits) | COMPUTED | `test_stw_the_integer_form_and_the_18_bit_set` | the test |
| F14 | Rounding each output sample once costs 2.8e-8 of d; the state rounded each step, at most 4.4e-6 | COMPUTED | `test_stw_the_rounding_bounds` | the test |
| F15 | E2K's start from two white samples: variance 4.1947 to 16.7708 of the marginal's from K to K+4, 15.209 at K+5; settled to 1e-7 after 187 frames; 1.1e-7 chance of leaving s16x1's range | COMPUTED | `test_stw_the_start_at_k` | the test |
| F16 | The cure: sigma' = 19,497/50, peak variance 1.0000047, settled after 39 frames; the exact root 389.939532 | COMPUTED | `test_stw_the_start_at_k` | the test |
| F17 | The cure goes into E2K's generator | DECISION | the lead, 2026-12-07 07:59 | a later ruling |
| F18 | A window starting 64 frames after K moves the whitened Pd by 1.7e-10 and the frozen model's by 3.9e-6; from 256 frames, under 1e-14 | COMPUTED | `test_stw_the_start_does_not_reach_the_judged_windows` | the test |
| F19 | Score correlations: the frozen model's +0.0417 at 64 and -9.42e-4 at 128; the whitened set's +2.6e-6 and -4.2e-9 | COMPUTED | `test_stw_the_score_correlations` | the test |
| F20 | Indicator correlations to first order: noise crossings 64 apart 3.0e-3; the frozen model's hits 128 apart -4.1e-4 | COMPUTED | phi(z)^2 rho / (p (1 - p)), worked above from F19 | the arithmetic |
| F21 | The tolerance table, with pfa_effective where m is given. At the short form, se 0.014997. The gap at pfa_effective is 0.221768, 14.79 se, which `check_whitened` works. The gap at 0.01 over the same se is 14.7585, the figure ruled for E2K at 08:04 | COMPUTED | `test_stw_the_tolerance_table`, every row; the short form's row also by `test_gate_statistics_coloured__at_e2ks_short_form_sizes_the_whitened_filter_is_inside` | the tests |
| F22 | `check_whitened` checks from n = 307 (known), 390 (m 12,000) and 412 (m 10,000), and refuses one below each | COMPUTED | `test_control_statistics_coloured__check_whitened_refuses_where_a_pass_cannot_tell_claim_from_rival` | the test |
| F23 | The gate's tests and controls found what the two tables above give | MEASURED | `python -m pytest -s tests/test_stw_gate_coloured.py tests/test_stw_coloured.py`, 2026-12-07 08:41, 91 passed (33 the gate's file), every figure as at 08:20 | a rerun; the gate runs it |
| F24 | The control predictions: 0.35796 (tap 17), 0.25264, 0.28004, 0.14710 (wrong colours), 0.374557 (the near colour), 0.38314 (s24x3 channel 2), 0.37365 and 0.38638 (the window) | COMPUTED | `stats.coloured.deflection`, held in each control's test | the tests |
| F25 | The near colours pass: periods 22 to 28 at r 0.95 within 2.1 se (2.06 at 28), r 0.93 to 0.98 within 1.7 se (1.67 at 0.98); at the short form periods 20 to 30 and radii 0.90 to 0.98 within 0.90 and 1.15 se, under 4; the near colour 0.18 se; the cut band 0.00105 below, 0.69 se | COMPUTED | `test_stw_the_near_colours_pass_as_the_named_one`, `test_stw_the_near_colour_is_a_fifth_of_a_standard_error_away`, `test_stw_the_stream_band_cut_to_the_window` | the tests; a finer grid finding a larger value inside the stated ranges |
| F26 | The stated limits are stated, not cured; the s24x3 control is a statistics control, not a card claim | DECISION | the lead, 2026-12-07 07:59, items 4 and 5 | a later ruling |
| F27 | The trap's tolerance is worked for 5,000 injections, not the design's 10,000, which would pass the fault at only 1.6 of its se | DECISION | STW, 2026-12-07, building; ruled as changed by the lead, 08:35 | a later ruling |
