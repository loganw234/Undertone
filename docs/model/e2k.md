# Stage E2's noise-colour form for the fabric's learner, in software: `tests/test_e2k_*.py`

Written by parcel E2K in round 9, 2026-12-07, from its design as the lead ruled it. The design is in the round's ledger, E2K.md: the entry of 07:44 and its corrections of 07:46. The lead's rulings are its messages of 07:48, 07:51, 07:59 and 08:03, copied into the same ledger. The ledger is not in the tree. Labels are those of [the design D0](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure on this page is in the register at the end, with the command or test that prints or holds it, or the file it is read from.

## What this is, and what it is not

D0's stage E2 asks what happens when, "mid-run, the pulse shape or the noise colour changes". Round 7 cast the first half for the fabric's learner ([e2f.md](e2f.md)): the pulse drifts from e0 to e1 in white noise. **This page is the second half.** The pulse stays e0. The noise is white until E2's change, frame 131,072, and from there it takes the ruled colour. Everything else is E2F's: the layout, the learner and its 34 operations, the split run, the probe, and the comparison functions. They are imported, not copied.

**What it asks:** does the fabric's learner, reset at the change, recover what the frozen model loses in the colour?
- The frozen model, e0's matched filter, is the white noise's optimum.
- The colour's optimum over the core's 64-tap window is the whitened filter, the window's C^-1 e0.
- The learner's set is a difference of the two labels' mean windows. It estimates the pulse, not the noise's covariance, so it is not predicted to whiten (the prediction below, committed before any full run).

Six things are here:
1. **The generator** (`model/colour.py`) and its tests (`tests/test_e2k_colour.py`): the model's white noise, then the ruled law from a named frame, in integers.
2. **The experiment** (`tests/test_e2k_drift.py`): a short form the gate runs, and a full form the lead runs. Each part's noise is written as recordings and read back through the model's own replay, so the files the card replays are the frames the model ran on.
3. **The prediction**, with numbers, committed here before the full run, in software or on the card (the lead's ruling, 07:48).
4. **The card's side** (`hw/e2k/`, `tests/test_e2k_cut.py`, `tests/test_e2k_card.py`, `tests/test_e2k_refusals.py`): the cut into replay pieces, the cases, the model's expectations, the stand-in, the box's script and the judge, and every refusal of `hw/e2k/e2k.py` with each clause taken out. Its section is below.
5. **The judge** (`tests/test_e2k_judge.py`): the verdict and the try's findings, with each figure from parcel STW's `stats/coloured.py`. The card's judge prints it on the card's part, byte for byte against its software output.
6. **The seam test** (`tests/test_e2k_seam.py`): the model's coloured stream against STW's figure for the whitened filter, under the gate `statistics-coloured`.

The judge and the seam test came after STW was merged into the round's branch (r9 at dc0c10f), and that branch into this one (the lead's rulings of 07:51 and 10:15).

**What a pass here is evidence of.** Sensitivity, by D8's authority, in software, for the learner the fabric holds: one colour, one pulse, one noise level, `s16x1`. **It is not evidence that the fabric is correct.** The card's result will be bit identity against this run, and adds nothing about sensitivity to it. **Only the short form has been run.** Every figure here about the full run is COMPUTED or an ESTIMATE, and says so. *Restated by the lead on 2026-12-07, after the merge:* the full run was made that day, 11:45 to 11:51, at `d87f2c1`, and its judge printed PASS with T1 to T4 HELD. Its record is [E2K-software.md](../studies/E2K-software.md), held by `tests/test_e2k_full_run.py`. This page's figures about the full run stay as they were written before it.

## Where it sits

| file | what | imports |
|---|---|---|
| `model/colour.py` | the generator: `Drift`, white then coloured from a frame K; `recurse` and `begin`, the recursion alone over given innovations; `check_law` | the model alone (`source`, `stream`, `refusal`); its rounding, half to even, is its own |
| `tests/test_e2k_colour.py` | the generator's known answers, its fixed-point bound, its frames against their rules, its start and its second moments, its recordings, its refusals; 22 tests | the model, numpy, `fractions`; its reference rounds by `weights.round_half_even`, not by the module's own division |
| `tests/test_e2k_drift.py` | the plan, the recordings, the run, the whitened model, the prediction, the part, the instruments; rules 1, 2, 3 and 5; one clause taken out of the instruments and one of the plan; `--record`, `--full`, `--predict` | the model, the statistics' exact filter, `learn/`, E1's, E2's and E2F's scripts |
| `vectors/e2k/injection_sets.json` | each form's injection set, hashed before any run | written by code that imports nothing of the project |
| `vectors/e2k/recordings.json` | each form's recordings: file, first frame, frames, payload SHA-256 | written by the experiment's own writer |
| `hw/e2k/e2k.py` | the card's side on the desktop: `cases`, `expect`, `compare`, `short` | the model, the statistics' exact filter, `learn/`'s refusals, the experiment, E0C's, E1C's, E2C's and E3C's card code |
| `hw/e2k/standin.py` | the first size's card: E2C's reset card taught round 8's replay, and E3C's replay card | the model, the host, E2C's and E3C's stand-ins |
| `hw/e2k/box_e2k.sh` | the box's day, on E3C's pattern with E2C's learner arguments | runs `hw/e0c/run_piece.py`, `hw/e3c/keep.py`, `hw/manifest.py` |
| `hw/e2k/errors.py` | the card side's refusals | the standard library and `spec/` |
| `tests/test_e2k_cut.py` | the stated cut of both forms, each of the cut's refusals, the box's script read; each of its eleven refusals held by its condition's exact lines, with a clause taken out of a copy for each | the above; 31 tests |
| `tests/test_e2k_card.py` | both forms through every step on a small plan, the stand-in the card; the judge's controls; the JUDGE line's two clauses, each alone and each taken out | the above; 14 tests |
| `tests/test_e2k_refusals.py` | each of the 32 places where `hw/e2k/e2k.py` refuses, by its detail; each term of each place's condition taken out of a copy of the file | the above, `ast`; 45 tests |
| `tests/test_e2k_judge.py` | the judge: the verdict and T1 to T4 on a part; each clause of the verdict and each of its three other FAIL paths alone, and each taken out of a copy; `--judge`, `--judge-short` | the experiment, `stats/coloured.py` for every figure, `stats.tolerance`, E2's paired error; 22 tests |
| `tests/test_e2k_seam.py` | the seam: the model's coloured stream, the whitened set counted, judged by `check_whitened`; the named colour and every figure two codes' | the model (`colour`, `inject`, `source`, the core), `stats/coloured.py`, `stats.matched`, `stats.recovery`, `stats.tolerance`; 4 tests |

Nothing of `spec/`, `rtl/`, `host/`, `stats/` or `learn/` changed, nothing of `model/` but the new `model/colour.py` (the lead's ruling, 07:48), and nothing of another parcel's `hw/` folder. The tests claim the gate `comparison-rules`, which has a row already, so `tests/gates.toml` gains none (the same ruling). The seam test claims `statistics-coloured`, whose row is STW's.

## The colour

**The law,** on each channel:

    v[n] = (367/200) v[n-1] - (361/400) v[n-2] + w[n]

w is the model's own white discrete Gaussian at sigma_w = 167,943/1,000, its own table (`source.gaussian_table`). In the code a law is five integers, (p1, p2, q, sigma_num, sigma_den) = (734, -361, 400, 167943, 1000).
- **Its poles** are at radius 19/20 exactly (a2 = -(19/20)^2), at a period of 23.952 frames.
- **Its marginal variance** is sigma_w^2 x 24,352,000 / 314,847 = 2,181,518.444. **The marginal sigma is COMPUTED from the law, 1476.9964:** its variance is 10.556 below 1477^2 = 2,181,529, a relative difference of 4.839e-6. It is not held at 1477 (the lead's ruling, 07:48).
- **Its lag-1 correlation** is a1 / (1 - a2) = 734/761 = 0.96452.

**In integers, in fixed point, each sample rounded once.** The state V[n] is the process times 2^32, an int:

    V[n] = round_half_even(p1 V[n-1] + p2 V[n-2], q) + (w[n] << 32)
    y[n] = round_half_even(V[n], 2^32)

The state's own rounding is at most half a unit a step. Summed through the law's impulse response, whose absolute sum is 49.803, that bounds the state at 24.902 units of 2^-32 from the real recursion over the same innovations. A 128-bit reference over 20,001 frames found it within 8.700, and every sample the reference's, rounded once.

**White, then coloured from frame K, from one seed.** Frames 0 to K - 1 are `source.Noise`'s at sigma 1477, frame for frame. Frame n, channel c of the coloured stretch takes the same seed's word n x channels + c, the source's own rule. So one seed makes the whole stream, and no word is used twice.

**The start, ruled stationary** (the lead's ruling, 07:59). The first coloured frame is made from the last white frame alone, by the law's own lag-1 correlation:

    v[K] = (734/761) v[K-1] + w',   w' of sigma' = 19,497/50

The law runs from K + 1.
- **Where sigma' comes from:** gamma0 (1 - rho1^2) is 152,052.8387, a sigma of 389.939532, and the ruled 19,497/50 is 389.94. In fixed point, V[K] = round_half_even(p1 V[K-1], q - p2) + (w' << 32).
- **The stream is stationary to 1e-5 from K on.** Worked exactly from the three tables' own variances, Var / gamma0 is 1.000004669 at K, then 1.000004204, 1.000003533 and 1.000002788, and no higher after. **The start's peak is 1.000004669, at K.** Every |Cov(x_n, x_n-1) / gamma1 - 1| from K on is at most 4.839e-6.
- **What the ruling cured.** The first build began the law from two independent white frames, whose pair has no correlation where the law's has 0.96. Var / gamma0 at K to K + 5 was then 4.19, 8.87, 13.30, 16.15, 16.77 and 15.21: **a burst peaking at 16.77 gamma0 at K + 4.** STW found it, and the lead checked it.
- **The cost:** a third table, of 3,571 entries, built in 0.011 s.

**Refusals,** declared names only:
- **NOISE_SIGMA** for a law the module cannot make: an order other than 1 or 2, q below 1, a coefficient that is not an int, or a pole on or outside the unit circle. The name is reused (the lead's ruling, 07:48), so `spec/` does not change.
- STREAM_LENGTH for a K outside 0 to the frame count.
- SAMPLE_RANGE for an output outside the profile's range, at its frame.
- CHANNELS, and the source's own refusals.

## The experiment

**The layout is E2F's, whole; only the noise changes.** Profile `s16x1`, white sigma 1477/1, amplitude 1/1, 64 taps, a false-alarm probability of 0.01, a trial every 128 frames with its pulse at frame 64 of the 128. **Every trial is e0,** before the change and after it.

| stretch of a part's one stream | frames | what is in it |
|---|---|---|
| training blocks 0 to 7 | 0 to 131,071 | white noise; e0 at 128 trials a block |
| training blocks 8 to 15 | 131,072 to 262,143 | the colour, from its start at 131,072; e0 at 128 trials a block |
| the wait and the probe | 262,144 to 278,527 | the colour, no injection; the last commit at 270,336; the probe's records 270,336 to 278,527 |
| calibration | H = 278,528 to B - 1 | the colour; m1 signal-free reads, one every 64 frames |
| test | B to L - 1 | the colour; n trials of e0 at B + 64 + 128 i; a read at each, and a signal-free read between |

| form | m1 | n | B | L | m, signal-free reads | seed | truth records | recordings |
|---|---|---|---|---|---|---|---|---|
| short, in the gate | 8,000 | 4,000 | 790,528 | 1,302,528 | 12,000 | 2026120701 | 6,048 | 33 |
| full, the lead's | 100,000 | 50,000 | 6,678,528 | 13,078,528 | 150,000 | 2026120700 | 52,048 | 217 |

**The learner and its 34 operations are E2F's,** from E2F's `the_script`:
- an update at u_t = 16,384 (t + 1), and a commit at u_t + 8,192;
- a reset with the updates before blocks 4 and 12, each with its update's argument u_t;
- each operation placed at its window's lo + 1,024.

The second reset, at 196,608, is block 12's, so the named set is made from coloured blocks alone.

**The run is E2F's split:** `model.run.learning` over [0, H), then the same learner's core alone over [H, L). The frames come from the part's recordings through `source.Replay`, in order. The injector is the model's.

## The models

| entry | the set | where its reads come from |
|---|---|---|
| **the named model** | the reset learner's set made at u_15 = 262,144 from blocks 12 to 15, committed at 270,336, epoch 16; **named before the run** (rule 5) | the core's own records in the stream |
| the frozen model | `weights.matched_filter(profile, e0)`, epoch 0 | a replay of H |
| the whitened filter | the window's exact C^-1 e0 for the ruled law, packed by `weights.matched_filter`, epoch 0 | a replay of H |
| the curve, g = 0 to 7 | the learner's sets made at u_7 to u_14 | a replay of H, in software only |

Each entry's threshold comes from H's signal-free reads under its own weights. The models are compared only at an equal false-alarm rate.

**The whitened filter is worked two ways, and they agree exactly.**
1. **In Fractions:** sigma_w^2 times the window's precision is the stationary pair's on frames 0 and 1, plus v_t v_t^T for each later frame t (v_t holds 1 at t, -a1 at t - 1, -a2 at t - 2). Times q^2 = 160,000 every entry is an integer, so the filter is q^2 sigma_w^2 C^-1 e0, in integers. Then 160,000 sigma_w^2 d^2 = 18,182,669,317, and d^2 = 454,566,732,925 / 112,819,404,996, d = 2.0072752146.
2. **Against STW and numpy:** these are STW's closed form and STW's integer taps (READ, STW's ledger, 07:56): the peak 2,062,988 at tap 35; taps 0 to 3 [717200, -178862, -853489, -52987]; taps 60 to 63 [398136, 745683, 452854, -712400]. Numpy's solve of the window's covariance is proportional to them within 1e-8.

**E2's other two models.**
- **Model 2, the frozen model with its input scaling updated,** is the frozen model at an equal false-alarm rate (e2l.md). The power is held across the change to 5e-6, so there is nothing for a scaling to follow. It is not run.
- **E2's adaptive model** has no form in the fabric (e2f.md). The curve's g = 1 to 4 are the nearest thing: sets of blocks 4 to t, which keep the white blocks across the change.

## The prediction, committed before any full run

**The lead's ruling of 07:48, as it must be read:** the named set **0.135**, against the frozen model's **0.1535** and the whitened filter's **0.375**. **A single training draw decides the sign** of the named set's gain over the frozen model. **A gain over +4 paired standard errors comes in 21% of trainings at the full run's size.**

**The reasoning.** The pulse does not change, so after its reset the learner learns e0 again, but from coloured windows.
- Its set is e0 plus the difference of the two labels' mean noise windows. With N windows of each label, that error has covariance 2/N times the blocks' mean covariance: sigma^2 I for a white block, C for a coloured one.
- To first order the set's deflection in the colour is then <s, s> / sqrt(s C s + tr(C Cov)), with Cov that error's covariance. This is E2's formula (e2l.md) with the window covariance in place of sigma^2 I.
- So a coloured record is worth about a tenth of a white one to the learner: tr(C^2) / (sigma^2 tr C) = 9.657, because its error is coloured like the noise.
- **The named set** (coloured blocks 12 to 15 only) is predicted just below the frozen model, and it does not whiten. The sets of g = 1 to 4, which keep blocks 4 to 7 (white), sit near the frozen model. The whitened filter is 0.22 above all of them.

**The figures,** worked before any run (the round's ledger, 07:44). The first order is `prediction` in `tests/test_e2k_drift.py`, held there to the ledger's digits. The draws are 300 simulated trainings of each set in floats, each set's P_D in the stationary colour at a known threshold. They come from scratch scripts in the round's scratch folder (`two_colours.py`, its output `two_colours.out`, and `named_odds.py`), not in the tree.

| g | made at | blocks | first order | draws' mean | draws' P10 to P90 | draws above the frozen model |
|---|---|---|---|---|---|---|
| 0 | 131,072 | 4-7, white | 0.1513 | 0.1514 | 0.1400 to 0.1639 | 0.377 |
| 1 | 147,456 | 4-8 | 0.1488 | 0.1510 | 0.1317 to 0.1687 | 0.437 |
| 2 | 163,840 | 4-9 | 0.1479 | 0.1487 | 0.1285 to 0.1702 | 0.390 |
| 3 | 180,224 | 4-10 | 0.1477 | 0.1485 | 0.1296 to 0.1677 | 0.380 |
| 4 | 196,608 | 4-11 | 0.1478 | 0.1487 | 0.1284 to 0.1677 | 0.410 |
| 5 | 212,992 | 12 | 0.0999 | 0.1109 | 0.0719 to 0.1561 | 0.110 |
| 6 | 229,376 | 12-13 | 0.1204 | 0.1280 | 0.0887 to 0.1666 | 0.200 |
| 7 | 245,760 | 12-14 | 0.1295 | 0.1365 | 0.0987 to 0.1697 | 0.237 |
| **8, named** | 262,144 | 12-15, all coloured | **0.1347** | **0.1396** | **0.1085 to 0.1730** | **0.313** |
| the frozen model | | | 0.153507 | | | |
| the whitened filter | | | 0.374836 | | | |

**What a run is predicted to show:**
- **The named set:** 0.0188 below the frozen model at first order, and 0.0139 below on the draws' mean.
- **Its sign against the frozen model is a draw:** above it in 31% of trainings. Its gain over the frozen model passes +4 paired standard errors in 2.3% of trainings at the short form's size and **21% at the full run's**. It falls below -4 in 27% at the short form's size.
- **The whitened filter** leads the frozen model by 0.221329 at pfa 0.01, and the named set by about 0.24.

**The prediction judges nothing.** The verdict is the instruments' (below), and T4 prints the named set's found fraction beside the draws' P10 to P90. The lead's message of 08:03 named two limits of the prediction for this page. What follows is this parcel's paraphrase, not the message's words, which are not kept here:
- **The prediction's burn-in assumed a stationary start, as the cure now makes it.** The draws drew each coloured block as a stationary stretch after a burn-in of 2,048 frames. The stream now starts within 4.7e-6 of stationary, so the start the prediction assumed is the stream's.
- **The blocks were drawn independently, where the stream is one process.** The draws made each coloured block alone, where blocks 8 to 15 are one process, correlated across each seam for some tens of frames. **That is an ESTIMATE of no visible effect, and the software run is what settles it.**

## The verdict, and the try's findings

The two are kept apart (the lead's ruling, 07:48). The judge is `tests/test_e2k_judge.py`: `python tests/test_e2k_judge.py --judge <part>` for the full run, `--judge-short` for the short form.

**The verdict, PASS or FAIL, is the instruments' alone.** It needs all of these:
- the part is the stated experiment (`not_as_stated`), and no record carries a flag;
- the training stretch's records are the statistics' filter of its frames, under each set from its commit;
- the probe's rank is 64, and its set is the named set;
- the named model's reads are the statistics' filter of its frames, and the core is each replay's on its first 256 test trials;
- e0 was added at every trial and nothing elsewhere, and every recording replayed is the committed one;
- **every entry but the whitened filter is INSIDE its own coloured figure,** and not refused: `stats.tolerance.check_efficiency` at STW's `deflection` of its own coefficients, at pfa_effective with m;
- **the whitened filter is INSIDE its own figure through STW's `check_whitened`,** and not refused, the frozen model's d its rival. That is the same check at the same figure, with the refusal added, so the whitened filter is judged there alone.

**Three more paths print FAIL,** before or beside those clauses. Each is a part the judge cannot read, not a clause about a figure:
- **A part without one entry for every model and set:** the frozen model, the whitened filter and the reset learner at each g. The judge prints "not every model and set has one entry; nothing of it is read", and reads nothing more of that part.
- **Figures that cannot be worked:** `result` raises StatRefusal, KeyError or TypeError. The judge prints "its figures could not be worked" with the error, and reads nothing more of that part.
- **The reported model refused by `D.report`** (rule 5): the judge prints "THE REPORTED MODEL: refused" with the refusal.

A part missing an entry is also not as stated: `not_as_stated` names its entries against the experiment's. Rule 5's test holds `report`'s refusal (`test_control_comparison_rules__e2k_rule_5_any_other_model_is_refused`). **Each of the three is now held in the judge's file, `tests/test_e2k_judge.py`, in the clauses' own table and by the same two tests** (the lead's message of 11:32). Its `ok = False` carries a mark, as a clause's line does. Its case reaches it alone: before the judge runs, `paths_taken` shows that the case's part takes that path and neither of the other two. The case then FAILs by that path's line and no other (`test_e2k_judge_control_each_clause_alone_fails_the_verdict_by_its_own_line`). Its control takes the marked line out of a copy (below):

| path | the case | the line it printed (11:40 to 11:41) |
|---|---|---|
| an entry missing | the judge's lookup answers None for the reset learner at g = 0 (stood in for one call: a part without that entry would also be NOT AS STATED) | `part short: not every model and set has one entry; nothing of it is read` |
| figures that cannot be worked | the reset learner's set at g = 0 made all zero, carried with its own blob hash: a stated part, nothing stood in | `part short: its figures could not be worked: ZERO_SET: every coefficient is zero` |
| the reported model refused | the judge's call of `D.report` asks for g = 0, not the named g = 8 (stood in for one call: a part that passes the entry check has the named entry, and `D.report` refuses nothing else of it) | `THE REPORTED MODEL: refused, NOT_THE_NAMED_MODEL: reset at g = 0 was asked for; ...` |

The zero set is a stated part because `not_as_stated` holds a reset set's coefficients to their own blob hash, not to the learner (limit 13).

**Each clause has a case that fails it alone, and a control that takes it out.** The judge has six clauses: the instruments; an entry's own figure refused; an entry's own figure OUTSIDE; the whitened filter refused by `check_whitened`; the whitened filter OUTSIDE through it; and the parts not as stated. Each case fails the verdict by that clause's line and no other:

| clause | the case | the line it printed (10:24) |
|---|---|---|
| the instruments | a flag on a record | `a record carries flags 1` |
| an entry's own figure refused | the statistics refuse the frozen model's own figure (stood in for one call) | `frozen g=None: its own figure REFUSED by the statistics, TOLERANCE_UNDEFINED` |
| an entry's own figure OUTSIDE | reset g = 0 found 250 more, its pairs' counts moved with it | `reset g=0: OUTSIDE its own figure, +5.71 se` |
| the whitened filter refused | `check_whitened` refuses (stood in for one call) | `the whitened filter: check_whitened REFUSED, TOLERANCE_UNDEFINED` |
| the whitened filter OUTSIDE | the whitened filter found 500 fewer, its pairs' counts moved with it | `the whitened filter: OUTSIDE its figure through check_whitened, -6.45 se` |
| the parts not as stated | the named set's coefficients each moved by one | `the parts against the experiment as stated: NOT AS STATED` |

The control takes each clause, and each of the three paths, out of a copy of the judge's file in tmp_path in turn: the line that carries its mark becomes `pass`, or for the instruments and the plan `reasons = []`. A mark not found exactly once is refused, PLANT-DOES-NOT-APPLY. It runs all nine cases against the copy. In each of the nine (11:40 to 11:41), the clause's or path's own case PASSED, and the other eight FAILED by their own lines. A path's line is still printed when its `ok = False` is out, and decides nothing. This is STW's pattern (cba8628). The two refusals cannot be reached by a stated part, whose sizes are fixed, so each case stands in for one call of the statistics.

**The try's findings,** each printed HELD or NOT HELD with its z. None of them fails the verdict.

| | finding | predicted |
|---|---|---|
| T1 | the colour is there: the whitened filter gains over the frozen model by more than 4 paired standard errors | HELD in both forms |
| T2 | both fall short of the whitened filter: the named model OUTSIDE, below the whitened filter's figure | HELD in every simulated training, both forms |
| T3 | W4's "gains nothing beyond chance": the named model's gain over the frozen model is not more than 4 paired standard errors above zero | HELD; NOT HELD in 21% of trainings at the full run's size, by the draw alone, and in 2.3% at the short form's |
| T4 | the named model against its prediction | its found fraction beside the draws' P10 to P90, reported |

## The sizes

These are the tolerances at the whitened filter's figure, from `stats.tolerance.tolerance` at z = 4. A threshold measured from m scores hands the tolerance its effective false-alarm probability, (k + 1)/(m + 1) (`stats/tolerance.py`'s docstring; the lead's correction of 08:03). "Gap" is the whitened filter's figure less the frozen model's, both at the form's pfa_effective, as `check_whitened` works it. It is 0.221768 for the short form and 0.221364 for the full; at pfa 0.01 it is 0.221329 for both.

| form | n | m | pfa_effective | se, binomial | se, threshold | se, total | tolerance | catch margin, twice it | gap | gap, in se |
|---|---|---|---|---|---|---|---|---|---|---|
| short | 4,000 | 12,000 | 121/12,001 | 0.007659 | 0.012894 | 0.014997 | 0.0600 | 0.1200 | 0.221768 | **14.79** |
| full | 50,000 | 150,000 | 1,501/150,001 | 0.002165 | 0.003654 | 0.004247 | 0.0170 | 0.0340 | 0.221364 | **52.12** |

**Which figure the table gives, and a correction (the lead's of 09:37).**
- **The table gives 14.79:** the gap at pfa_effective, 0.221768, over se_total 0.014997. That is the figure `check_whitened` works. For the full form it is 52.12, from 0.221364 over 0.004247.
- **The gap at pfa 0.01, 0.221329, over the same se gives 14.7585.** This table gave that figure, as 14.76 (and 52.11 for the full form), until 09:38, and 14.76 was ruled at 08:04 as the instrument's figure. It is not.
- No verdict moves: each figure is far above the catch margin of 8 se.

So **both forms can see whitening:** in each, the catch margin is well under the gap. Neither can resolve the named set against the frozen model by size alone; a training draw decides it (the prediction).

## The noise on file

Each part's noise is written by `write_recordings` with `source.record`, and read back by `replayed` through `source.Replay`:
- the training stretch, [0, H), in 17 recordings of 16,384 frames;
- the held-out stretch in recordings of 64,000 frames.

So H and B, where the card's pieces meet, are each a recording's first frame.

**`vectors/e2k/recordings.json` lists every file** of both forms, 33 and 217, each with its first frame, its frames and its payload's SHA-256. They were written by the experiment's own writer on 2026-12-07, 08:18 to 08:21: the short form's 33 in 17.1 s, the full run's 217 (13,078,528 frames, 26,157,056 payload bytes) in 126.6 s.

A run is refused before any figure:
- a file whose payload is not its header's: `source.Replay`, REPLAY_HASH;
- a file whose payload is not the listing's: REPLAY_HASH;
- a file of another length, or a listing that does not cut the part as `recording_blocks` does: REPLAY_SIZE.

**Where the files live:**
- the short form's recordings are written at each run into a temporary folder and removed after;
- the full run's are written into the lead's folder, never into the tree.

## The comparison rules, as a gate

| rule of the design's section 8 | what holds it | its control, and what it showed |
|---|---|---|
| 1. the injection set is fixed and committed, with its hash, before the run | `vectors/e2k/injection_sets.json`. Two digests were worked at 08:07:37 by code that imports nothing of the project, and written in the round's ledger before any run read them. They are held against `model.records.digest` and E1's `independent_digest`. A run digests its schedule before a frame source is made | eight other sets, each refused INJECTION_SET before a frame source was made (the replay and the generator replaced by a class that fails if made): E2F's own short set (e1 from the change); one trial e1; one amplitude changed; one index a sample later; one injection dropped; one added; the full form's set; none |
| 2. the stream is split by time | every update at or before E = 262,144; no window taken after E; every read at or after H + 63, under the final set | records at 278,590 (H + 62), 278,527 (H - 1), 270,336 (the last commit), 262,207 (E + 63) and 131,135 (the change + 63), each refused TRAINED_ON |
| 3. a threshold for each weight epoch; models compared at an equal false-alarm rate | every entry's threshold from H's 12,000 signal-free reads under its own weights, 120 above each, naming its epoch | the frozen model counted at the whitened filter's threshold had 1,788 of 12,000 above it, where an equal rate is 120; the whitened filter at the frozen model's had 0. Each was refused UNEQUAL_FALSE_ALARM_RATE, both ways. The frozen model's threshold on the named model's reads: THRESHOLD_STALE |
| 4. a rate below D10's floor is labelled | E1's `rate_label`: 0.01 in 12,000 reads is 120 crossings, twelve times the floor | a part calling a rate of 5e-4 counted is not as stated |
| 5. the reported model is named before the run | the reset learner's set at g = 8; `report` refuses any other | g = 0, g = 7, the frozen model, the whitened filter (the entry that found most, 1,617), "8" as a string, and an adaptive model: each NOT_THE_NAMED_MODEL. A part naming g = 7 is not as stated |

## What the short form found, beside what was predicted

The short form was run once before this page, 2026-12-07 08:21:39 to 08:23:12, after the prediction was written (07:44) and before this page committed it (the round's ledger, 08:23). It was run again at 08:27, with the same counts. **The prediction is not changed by it.**

| entry | predicted, first order | draws' P10 to P90 | found, of 4,000 | its own threshold |
|---|---|---|---|---|
| the frozen model | 0.1535 | | 574, 0.1435 | 2,876,463,251 |
| the whitened filter | 0.3748 | | 1,617, 0.4043 | 1,293,271,361 |
| g = 0 | 0.1513 | 0.1400 to 0.1639 | 568, 0.1420 | 2,758,108,973 |
| g = 1 | 0.1488 | 0.1317 to 0.1687 | 546, 0.1365 | 2,737,048,851 |
| g = 2 | 0.1479 | 0.1285 to 0.1702 | 526, 0.1315 | 2,751,527,654 |
| g = 3 | 0.1477 | 0.1296 to 0.1677 | 570, 0.1425 | 2,744,447,478 |
| g = 4 | 0.1478 | 0.1284 to 0.1677 | 555, 0.1388 | 2,833,875,394 |
| g = 5 | 0.0999 | 0.0719 to 0.1561 | 312, 0.0780 | 3,860,059,776 |
| g = 6 | 0.1204 | 0.0887 to 0.1666 | 388, 0.0970 | 3,506,042,571 |
| g = 7 | 0.1295 | 0.0987 to 0.1697 | 385, 0.0963 | 3,590,316,690 |
| **g = 8, named** | **0.1347** | **0.1085 to 0.1730** | **408, 0.1020** | 3,456,179,685 |

**The instruments held:**
- every record's flags were 0, and the training stretch's 278,528 records were the statistics' filter of its frames, each epoch from its commit (none differed);
- the probe had rank 64, was exact on all 8,192 records, and solved to the named set; every epoch's first 64 windows had rank 64;
- the named model's reads were the statistics' filter, and the core was each replay's on its first 256 test trials;
- e0 was added at all 6,048 trials and nothing elsewhere, and the 33 recordings replayed were the committed ones;
- the script's run was the plan's: its operations, updates, resets and epochs.

**Each count against its own figure.** Each set's figure is the probability of detection that its own coefficients give in the colour, at the part's measured threshold: k = 120 of m = 12,000 signal-free reads, so pfa_effective = 121/12,001.
- **d** is this parcel's code: (h . s) / sqrt(h' C h), with C the law's window covariance (`test_e2k_drift.covariance`) and s the pulse as added. It is the formula STW's `deflection` states.
- **The tolerance** is the statistics': `stats.tolerance.check_efficiency(found, 4000, 121/12001, d, 12000)`. Its se_total holds the binomial error and the threshold's.
- **The verdict's figures are the judge's,** from STW's module after its merge. These come from the same formula, and the seam test holds the two equal on the frozen and the whitened sets.

| set | made from | found of 4,000 | fraction | d in the colour | its figure at 121/12,001 | deviation | in se_total |
|---|---|---|---|---|---|---|---|
| the frozen model | the white pulse, before the run | 574 | 0.1435 | 1.304838 | 0.15424 | -0.01074 | -1.09, INSIDE |
| the whitened filter | the law, before the run | 1,617 | 0.4043 | 2.007275 | 0.37601 | +0.02824 | +1.88, INSIDE |
| reset g = 0 | blocks 4 to 7, white | 568 | 0.1420 | 1.283078 | 0.14913 | -0.00713 | -0.74, INSIDE |
| reset g = 1 | blocks 4 to 8: 4 white, 1 coloured | 546 | 0.1365 | 1.218635 | 0.13466 | +0.00184 | +0.20, INSIDE |
| reset g = 2 | blocks 4 to 9: 4 white, 2 coloured | 526 | 0.1315 | 1.205210 | 0.13177 | -0.00027 | -0.03, INSIDE |
| reset g = 3 | blocks 4 to 10: 4 white, 3 coloured | 570 | 0.1425 | 1.229099 | 0.13694 | +0.00556 | +0.60, INSIDE |
| reset g = 4 | blocks 4 to 11: 4 white, 4 coloured | 555 | 0.1388 | 1.224517 | 0.13594 | +0.00281 | +0.31, INSIDE |
| reset g = 5 | block 12, coloured, after the second reset | 312 | 0.0780 | 0.869031 | 0.07294 | +0.00506 | +0.81, INSIDE |
| reset g = 6 | blocks 12 to 13, coloured | 388 | 0.0970 | 1.007480 | 0.09412 | +0.00288 | +0.39, INSIDE |
| reset g = 7 | blocks 12 to 14, coloured | 385 | 0.0963 | 1.029170 | 0.09782 | -0.00157 | -0.21, INSIDE |
| **reset g = 8, named** | **blocks 12 to 15, coloured** | **408** | **0.1020** | **1.045067** | **0.10059** | **+0.00141** | **+0.18, INSIDE** |

**What it found.** The named set found 408 of 4,000, 0.1020.
- That is 166 fewer than the frozen model, which found 574.
- It is 1,209 fewer than the whitened filter, which found 1,617.

Every set the learner made after the second reset, from coloured windows alone, found fewer than the frozen model: 312 to 408. Each count is what its own coefficients give in the colour, within 0.81 se_total, and each figure, 0.0729 to 0.1006, is below the frozen model's 0.1542. **In this colour, the fabric's reset learner, as cast, made sets that find fewer injections than the frozen model,** and far fewer than the whitened filter. The sets made before the colour or across the change, g = 0 to 4, found 526 to 570, near the frozen model. The first-order prediction (above) put the named set at 0.1347, below the frozen model's 0.1535.

**Whose result this is.** It is sensitivity in software: the counts are the experiment's on the model's records, judged by the statistics' tolerance. The same counts came through the stand-in's path in the stated short form (09:23 to 09:29), whose records were the model's, bit for bit. Nothing of the card is claimed until the card's day.

**The judge on the short form** (`tests/test_e2k_judge.py`, 2026-12-07 10:24, its figures STW's). It printed `== E2K SOFTWARE VERDICT: PASS`: the part as stated, the instruments held, every entry INSIDE its own figure, and the whitened filter INSIDE through `check_whitened`, at +1.88 se. For `check_whitened` the rival was 0.1542, the gap 0.2218 and the catch margin 0.1200. Each d from STW's `deflection` is this page's table's to six places. The findings:

| | printed | its figures |
|---|---|---|
| T1 | HELD | the whitened filter's gain over the frozen model +0.26075, paired se 0.01596, z +16.34 |
| T2 | HELD | the named model 0.10200 against the whitened filter's figure 0.37601, -18.27 se |
| T3 | HELD | the named model's gain over the frozen model -0.04150, paired se 0.00841, z -4.93 |
| T4 | NOT HELD | the named model's 0.10200, outside the draws' P10 to P90, 0.1085 to 0.1730; the prediction 0.135 |

**T3 holds because the gain is not above +4 paired se.** It is 4.93 paired se below zero: in this draw the named set found significantly fewer than the frozen model, on the same injections. The sets after the second reset, g = 5 to 8, are each below the frozen model by 4.93 to 6.88 paired se. The sets before it, g = 0 to 4, are within 1.65. Each g's gain is printed by the judge.

**Read with its limits.** This is one draw under one seed.
- **Every entry found less than its first-order figure, the frozen model by 0.0100.** The entries share H's noise and injections (e2l.md, limit 3), so their deviations are not independent figures.
- **The named set's 0.1020 is below the draws' P10 of its figure,** 0.1085. A found fraction at n 4,000 carries a binomial and a threshold error that the draws' spread of figures does not. T4 reports the two side by side; this page draws nothing from it.

## The controls, with what each printed

Besides the rules' controls above. Each control is built inside its test; each line is the test's own printed line, from the run of 08:27 (the plan's, with rule 4's change added, from 08:37).

**The generator** (`tests/test_e2k_colour.py`):

| control | the broken thing | what the check showed |
|---|---|---|
| hand-worked samples | a tie rounded upward; the state rounded to whole samples each step; the law's step from the two frames before in place of the start | [2, 1, 1, 0] where the hand gives [2, 1, 0, 0]; [1, 1, 1, 0] where [1, 2, 2, 1]; [2, -2, -2] where [3, -2, -3] |
| fixed point | the state rounded to whole samples each step | 3.239e10 units of 2^-32 from the 128-bit reference, where the bound is 24.902 |
| each coloured frame against its rule (bound 1.8688) | a stream of p1 = 735; another seed; a start of sigma' 1477; the law's step from two white frames at the change | largest residuals 11.565 after the change; 954.9; 93.1 at the change; 2,059.1 |
| the start, worked exactly | the law's step from two independent white frames | Var / gamma0 at K to K + 5: 4.19, 8.87, 13.30, 16.15, 16.77, 15.21 |
| the start, measured over 4,000 starts | the same | Var / gamma0 at K to K + 8: 4.13, 8.69, 12.98, 15.70, 16.26, 14.68, 11.61, 7.95, 4.57, where the ruled start's were 0.969 to 0.994, within -1.39 standard errors |
| second order over 200,000 frames from the change | the white stream; a law of a1 = 7/4 | rho1 -5,126.8 standard errors and rho2 -1,242.1; the variance -51.8, rho1 -237.3, rho2 -229.6 |
| refusals | 26 cases, each its name; SAMPLE_RANGE at the frame the innovations predict; CHANNELS | each refused by its name |

**The experiment** (`tests/test_e2k_drift.py`):

| control | the broken thing | what the check showed |
|---|---|---|
| the whitened model | the whitened filter of one pole at 12/13; of p1 one more; of the conjugate law | each a blob other than the ruled one's |
| the recordings | block 9 written again from another seed; a listing a file short | REPLAY_HASH; REPLAY_SIZE |
| the instruments | ten faults, each alone: a flag; a training record out of place; the probe inexact, another set, short of rank; the core's reads not the statistics'; the core not a replay; an e1 added; a sample added between trials; a recording replayed that is not the listed one | each seen |
| the plan | 25 changes to the short form's part, each alone: the seed, law, start, white sigma, injection set or definition; a recording of another listing, or missing; an operation refused; a commit one index late; a reset made a frame late, or missing; never committed over H; an epoch's first windows short of rank; a set of other blocks; other coefficients; the whitened model another blob; a tie at a threshold; counts that do not add up; a pair left out; an entry missing; a replay called the core's own; another named model; another probe stretch; a rate below the floor called counted | each not as stated |
| the sets | a reset a block late at g = 5; a block early at g = 8; no second reset at g = 8 | each another blob than the part's |
| the second reset, on the small plan (coloured from frame 4,096) | its argument at u + 1 | **the same sets**, and not as stated by the run's record of the resets it made |
| | at u + 64; at u - 1; left out; a block late | other sets, first differing after block 12, 11, 12 and 12; each not as stated |

**The reset at u + 1 is invisible in the sets, by the layout.** In E2's layout every argument from u to u + 63 clears the same sums (e2f.md, limit 9). The control shows that the layout hides the fault; it is seen only because the run's own record names where each reset was made. On the card, the host's script carries the argument, and E2C's judge holds each operation's argument to the model's script, by text.

## The full run, which is the lead's

    python tests/test_e2k_drift.py --record full <folder>
    python tests/test_e2k_drift.py --full <folder> --out e2k-part.json
    python tests/test_e2k_judge.py --judge e2k-part.json

The first command writes the 217 recordings and holds them to `vectors/e2k/recordings.json`. The second runs the part from them, 13,078,528 frames under seed 2026120700. The third is the judge, `tests/test_e2k_judge.py`, in the tree since 4aaf2ef.

**Its time is an ESTIMATE of 8 to 14 minutes of one core** for the first two. The recordings took 126.6 s. The short form's file of 23 tests, the short form's run among them, took 81.43 s for a tenth of the frames.

*Restated by the lead on 2026-12-07:* the lead's run, from a worktree clean at `d87f2c1`, took 11:45:12 to 11:51:20 for the three commands, beside a gate, so no timing is claimed. Its part and the judge's output are under `docs/studies/e2k/`, and the record is [E2K-software.md](../studies/E2K-software.md).

## The seam: the model's colour against the statistics' figure

`tests/test_e2k_seam.py` claims the gate `statistics-coloured`, whose row is parcel STW's. Its two authorities meet there and nowhere else: `model/colour.py` makes the colour in integers, as the card replays it, and `stats/coloured.py` says from a textbook's formula what a set finds in it. Neither imports the other. **The whitened filter's figures are STW's,** never the model's.

**The figures, two codes each** (2026-12-07 10:19):
- **The ideal whitened filter's d squared,** s' C^-1 s, worked exactly by each code: E2K's from the window's precision by Yule-Walker, STW's `whitened_d2` from its closed form. The two Fractions are equal.
- **The set the model runs, the whitened filter in 18 bits:** d 2.007275214622 by STW's `deflection` and by E2K's covariance, to 1e-12. The ideal is 2.007275214648.
- **The frozen set:** d 1.304838275663 by both. The pulse itself gives 1.304838208359 by both. Its 18 bits move the frozen set's d by +5.16e-08 of it, upward: the pulse is the optimum only in white noise. No set exceeds the whitened filter's ideal.
- **The named colour:** STW's `NAMED` is this parcel's law, white sigma, amplitude, pulse, taps, Pfa and profile.

**The stream.** The model's own: white for 64 frames, then the ruled law from the ruled start. Then 12,000 signal-free windows, one every 64 frames, and 2,000 injections of e0 by the model's injector, one every 128 frames. Seed 2026120720.
- **Scoring.** Each set is scored by the statistics' exact filter at every read, and held to the model's core on the 64 reads either side of the change from noise to injections. Its threshold is measured from the signal-free reads.

| set | found of 2,000 | its figure, STW's | | |
|---|---|---|---|---|
| the whitened filter, through `check_whitened` | 766, 0.38300 | 0.37601 | +0.42 se | INSIDE; the rival 0.15424, the gap 0.22177, the catch margin 0.13471 |
| the frozen set, its own | 272, 0.13600 | 0.15424 | -1.60 se | INSIDE |

The core agreed with the statistics' filter at every read held, for both sets.

**Its controls:**
- **The white stream**, the colour left out, seed 2026120721. The whitened filter found 500, 0.25000, against the coloured figure 0.37601: -7.48 se, OUTSIDE.
- **The frozen set's count claimed as the whitened filter's:** 272 against 0.37601, -14.25 se, OUTSIDE.

**What it cannot see.** A colour near the named one: STW's sweep passes periods 22 to 28 at radius 0.95, and radii 0.93 to 0.98. Nor anything of the learner, or of the card.

## The card's side

**What the card runs.** Round 8's image, l-r8a, in `s16x1`, at its own clock. Nothing is new in the fabric. The card replays each form's recordings from HBM through `krnl_replay`, in the source's place, as E3C's runs did ([e3c.md](../host/e3c.md)). The colour is in the files, so the fabric never makes it. Each run goes through `hw/e0c/run_piece.py` and `host.run_case`, unchanged, with `--replay` and `--recordings`. The learner's run adds E2F's script with `--learn`, as E2C's did ([e2c.md](../host/e2c.md)).

**What it can show.** Bit identity: every record the model's, every learner operation and register the model's, and the named set solved from the card's own score words. The experiment's part on the card's reads is then the software part, count for count. **That adds nothing about sensitivity:** the card's counts equal the software's exactly when every read is the model's.

*Restated by the lead at round 9's close:* **the card day has run,** on 2026-12-08, on Logan's word that day, "Yes, today". Round 8's image, l-r8a, replayed both forms from HBM; the short form's 4 runs and the full form's 6 were each the model's word for word, every learner operation and register the model's, the named set solved from the card's own score words the model's at all 64 taps, the s-changed control SEEN at its predicted record, and `== E2K VERDICT short: PASS` and `== E2K VERDICT full: PASS` ([CARD-e2k.md](../studies/CARD-e2k.md); this page's K50). That is bit identity on one card, in s16x1, at its image's 100 MHz, whose authority is the model. The experiment's figures on the card's reads are [E2K-software.md](../studies/E2K-software.md)'s, given again, and add nothing about sensitivity.

### The cut

The cut is on the grid of 64 from H, each bound a recording's first frame. So every piece's reads, its records at local 63 + 64 q, are the continuous stream's reads, and every pulse lies inside one piece. Every piece is under 7,894,923 frames, the most one segment holds beside its replay under `s16x1` (`hw/e3c/cut.py`, `most_frames`).

| form | run | frames | first frame | recordings | truth records | set, epoch |
|---|---|---|---|---|---|---|
| short | s-learner | 1,302,528 | 0 | 33 | 6,048 | the frozen blob, 0; E2F's 34 operations |
| short | s-frozen | 1,024,000 | 278,528 (H) | 16 | 4,000 | the frozen model, 0 |
| short | s-whitened | 1,024,000 | 278,528 | 16 | 4,000 | the whitened filter, 0 |
| short | s-changed | 1,024,000 | 278,528 | 16, one changed | 4,000 | the whitened filter, 0 |
| full | f-learner-p0 | 6,678,528 | 0 | 117 | 2,048 | the frozen blob, 0; E2F's 34 operations |
| full | f-named-p1 | 6,400,000 | 6,678,528 (B) | 100 | 50,000 | the named set, 16 |
| full | f-frozen-p0 and f-whitened-p0 | 6,400,000 each | 278,528 | 100 | 0 | each its own, 0 |
| full | f-frozen-p1 and f-whitened-p1 | 6,400,000 each | 6,678,528 | 100 | 50,000 | each its own, 0 |

The short form is 4,374,528 frames in all, and the full form 38,678,528. **The full form's learner runs to B, not to L:** 13,078,528 frames do not fit one segment. From B the named set is loaded by the host at epoch 16, as E2C's full form did. That is the learner's own core from B: no operation follows c_15. The learner's run of the short form is one piece, 0 to L, so its reads from H are the named model's live reads.

### The steps, and whose each is

All are the lead's, the card day among them. On the desktop, for the short form:

    python tests/test_e2k_drift.py --record short <rec>
    python tests/test_e2k_drift.py --short <rec> --out <part>
    python hw/e2k/e2k.py cases  <cases> --form short --data <rec> --part <part>
    python hw/e2k/e2k.py expect <cases> --form short --data <rec>

For the full form, `--record full` and `--full`, which is the full run itself: its part is the one the card is judged against. Then `cases` and `expect` with `--form full`. On the box, `hw/e2k/box_e2k.sh`, started detached as its header says. On the desktop after the copy back:

    python hw/e2k/e2k.py compare <cases> <runs> --form short --data <rec>

`python hw/e2k/e2k.py short <folder>` runs every step of the short form on the desktop, with the stand-in as the card.

**`cases`** writes, for each run, its piece, its schedule (the form's truth records in it, moved to its first frame) and its replay list (the recordings that tile it, in order). It also writes the three blobs, the script, the software part, the order file, `recordings.sha256` and `cases.json`. It refuses a software part that is not this layout's, by its name, seed, length or recordings (CASE_SET). The named set is packed from the part's coefficients and held to its blob hash (NAMED_SET).

**`expect`** runs each run through the model, from the same files through `model.source.Replay`. It keeps the records' SHA-256, whole and by blocks of 65,536 records, their flags, the reads and the first 64 records, in the shape `hw/e3c/keep.py` reads on the box. For the learner it also keeps:
- every operation's outcome at its canonical placement, each taken (SCRIPT_WINDOW otherwise);
- its registers at the end, its counts held to E2C's window rules (CASE_SET);
- its last set, held to the software part's named set (NAMED_SET).

**THE PREMISE:** each model's reads of its pieces, put in stream order, are the statistics' reads of the continuous stream from H, every one once (E1's `stat_scores_at_reads`, exact for integer sets; PIECE_READS otherwise).

### What the box keeps

The short form keeps every file. In the full form, f-learner-p0 keeps its records (140,249,088 bytes) and its trace: the probe and the training replay read the records, and the trace times each operation. A host-loaded run of the full form has its records (134,400,000 bytes) and its trace removed once keep finds it IDENTICAL; its reads, head and hashes stay. The first run keep does not find IDENTICAL stops the day, and nothing of it is removed.

Before any run, the script refuses a /data with fewer bytes free than `cases.json` asks. That figure is 5 GB plus five quarters of four things: the records kept, the largest removed, 15 MB for each run's trace (E3C's ESTIMATE), and the recordings.

### The judge's lines

- **`== E2K RUN <run>`**: IDENTICAL, or what is not. A block that differs is made again by the model (`remake`), and its first differing record is named, field and values.
- **Each learner operation**: its outcome and its bracket inside its window; then the registers at the end. These are E2C's lines.
- **`== E2K PROBE`**: the named set solved from the card's own score words, against the model's, tap by tap.
- **`== E2K READS <model>`**: every read against the statistics' read of the continuous stream: index, epoch, flags and score.
- **`== E2K CONTROL s-changed`**: the short form only.
- **`== E2K PART`**: `test_e2k_drift.evaluate`, unchanged, run on the card's records. The learner's records before H and each model's reads are the card's. The continuous stream and the learner's run of [0, H), whose sets the curve replays, are the model's. Every entry's counts, the part's checks and the instruments' verdict must be the software part's. It runs only when every line above passed.
- **`== E2K JUDGE`**: the experiment's judge, `tests/test_e2k_judge.py`, run on the card's part and on the software part. Its output must be the same byte for byte, and its exit code the same. These are two clauses, each with a case alone and a control that takes it out. The judge's lines follow, indented. The card passes when the judge prints what it printed in software, whatever the experiment's own verdict: that is bit identity, not sensitivity. On the small plan the judge's own verdict is FAIL on both parts, since the small plan is not the stated experiment.
- **`== E2K VERDICT <form>: PASS`**, or FAIL.

### The s-changed control

**What is changed.** One sample is moved by one, down at the range's top: the held piece's local frame 100,017, stream index 378,545. Its recording is written again beside the form's own, its header's hash made again.

**What the model predicts.** The control's run is the whitened filter on the held piece with that recording in place. It is the model's, and it differs from s-whitened's run first at record 100,017, in the score, with every record before it the same. `expect` checks this prediction before any card runs (CASE_SET otherwise), and the judge holds the card's two runs to it.

**With the hash left as it was,** the model's replay and the host library each refuse the recording, REPLAY_HASH, before a frame is read. This is shown on the small plan.

### The small plan through every step, and the controls

The tests run both forms through every step on a small plan:
- **The plan:** E2C's small plan, 96 calibration blocks and 8 test trials, with E2K's colour. H = 8,704, B = 14,848, L = 15,872.
- **The recordings:** 31, of 512 frames each.
- **The floor:** the statistics' floor of crossings is lowered to 1 for that module, as E2C's tests do.
- **The card:** the stand-in, `hw/e2k/standin.py`. It is E2C's reset card taught round 8's replay: at krn_start with rpl_mode 1 the learner's frames are the replay buffer's. A host-loaded run uses E3C's replay card.

Each form's judge printed PASS. Each control was seen. **Where a control's fault falls on a record, the model predicted that record before the stand-in ran the fault**, and the judge named the same one.

| control | what the judge printed |
|---|---|
| one record of s-frozen's moved by one | `== E2K RUN s-frozen: NOT AS IT MUST BE: DIFFERENT: {"record": 4000, "field": "score", "card": 687812233, "model": 687812232}`; the verdict FAIL; the part not run |
| s-changed's records s-whitened's | `== E2K CONTROL s-changed: NOT SEEN: the card's two runs differ first at None, not at record 3601, score` |
| a reset made 128 frames late, in the stand-in's learner | predicted by the model, before the run: record 2,944, the score, 368,020,317 where the canonical run has 75,902,655. That is the commit of update 2,560, the first set whose sums the late reset changed. And lrn_count0 23 where the canonical run has 24: one trial's pair of windows is judged and then cleared. The judge: `DIFFERENT: {"record": 2944, "field": "score", "card": 368020317, "model": 75902655}`, and `lrn_count0 23 where the model has 24; lrn_count1 23 where the model has 24` |
| s-frozen's frames read from the replay buffer's guard | predicted by the model: record 1, the score, 6,245,370 where it is 92,610. Record 0 is the same in both: its window holds one frame, and the frozen set's two end taps are each 0. The judge names the same record |
| one named read moved to the bottom, in the card's part alone | `== E2K PART: NOT the software's: reset g=8 found 3 where the software's is 2; reset g=8 threshold 3477865393.0 where the software's is 4216402316.0; ...` |
| one read of s-frozen's expectation moved by one | `PIECE_READS: frozen: ... the first at odds is stream index 9087`, the premise |
| the changed sample with its hash left | `REPLAY_HASH: the payload's SHA-256 is not the header's`, the model; `REPLAY_HASH: recording 0: the payload's SHA-256 is not the header's`, the library |
| an unaligned replay buffer at the stand-in's start | REPLAY_ALIGN latched, krn_status refused; krn_reset clears the five replay rows |
| the named set's update index moved by one in the card's part alone, a field the PART line does not compare | the PART line passed; `== E2K JUDGE: NOT the software's: the experiment's judge on the card's part: its output differs from its software output from line 15: '    g 8, made at 8193: ...'`; the code the software's |

### Every refusal of the card's side, each alone and each clause taken out

`hw/e2k/e2k.py` refuses at 32 places under nine names, so a name alone does not say which place refused (the lead's message after 10:36, ledgered at 10:38). `tests/test_e2k_refusals.py` holds each place by the detail it prints.

**The table is checked against the file.** A test reads e2k.py's own syntax tree, and holds that:
- every `raise E2KRefusal` ends the body of an `if`;
- every place is one key's, and every key one place's;
- each place carries the name the table gives it;
- there is one row for each term of each place's condition. That is 44 rows: 22 places of one term, 9 of two (an `or`, or for SCRIPT_WINDOW's "never reached" an `and`), and one of four.

The 32 places by name:

| name | places |
|---|---|
| CASE_SET | 10 |
| PIECE_SET | 6 |
| PIECE_CUT | 5 |
| NAMED_SET | 3 |
| PIECE_READS | 3 |
| SCRIPT_WINDOW | 2 |
| PIECE_LENGTH | 1 |
| RUN_LENGTH | 1 |
| RECORD_ORDER | 1 |

Before this, 13 of the 32 had a test that reached each alone, and none had a clause taken out.

**Each row has a case** on the small short form, through `cases` and `expect`. The tree's e2k.py refuses it with its place's name, and the detail holds the text the row works from the case.

**Each term taken out.** For each row, e2k.py is copied into tmp_path with that one term made False. The copy differs from the tree's in that one line, and is run as a module of its own on the same case. It never refuses the case at that place. What it does instead is asserted, row by row:

| what the copy does | rows | what it says of the clause |
|---|---|---|
| returns | 36 | it is the only thing between the fault and a result |
| raises another exception | 6 | it turns a crash into a refusal by name |
| refused at another place | 1 | the fault has a second guard further on |
| the other way round | 1 | it is a scope, not a fault |

The six that raise:

| row | the copy raises |
|---|---|
| no bound | IndexError |
| a stranger in the replay list | TypeError |
| no named entry | TypeError |
| a form the folder does not hold | KeyError |
| s-changed the same as s-whitened | TypeError |
| `short`'s listing | `Reached`: the copy has passed the place, to `software_part` |

The one refused at another place: a learn run sharing its case with a load run, without its clause, runs the learner and is refused at RUN_LENGTH, "case short/learner: 0 records of 15872 frames".

The one the other way round: SCRIPT_WINDOW's term `stop is None` is the scope of its place, since `remake` stops a run early. Its case is a stopped run. The tree returns, and the copy, the term made True, refuses it.

**Three places are reached by a shim,** since no input of the experiment's makes their fault:
- RUN_LENGTH: the model's injector one frame short. It refuses a short stream itself, STREAM_LENGTH.
- PIECE_SET's "replayed": the replay dropping the last hash it saw. It refuses another hash itself, REPLAY_HASH.
- PIECE_READS's "not exact": the statistics' exactness answering no.

`expect`'s six places are given the fixture's learner run, so that none runs the learner again.

**What this cannot see:**
- a refusal raised another way;
- a fault that meets no place;
- a term taken out by another edit than False;
- whether each case is the only input its place refuses.

**The judge's other refusals.** The drift test's `instruments` and `not_as_stated` each had every fault alone (10 and 25), but no clause taken out. Each now has one clause taken out of a copy of `tests/test_e2k_drift.py`, the same way, not every fault:
- **The instruments' flags clause:** the copy does not see a flag of 2, and sees the probe made inexact as the tree's does.
- **The plan's recordings clause:** the copy does not see a recording of another listing, and sees another seed as the tree's does.

### The stated short form through every step, on the stand-in

The lead allowed it at 09:05 and booked it (B0748). `python hw/e2k/e2k.py short <folder>` ran on 59cb23e, one process under `timeout 1500`, from 09:23:02 to 09:29:36 by `date`, and exited 0. **No timing is claimed from it:** two gates of the round ran beside it. Its verdict is the stand-in's, so it is bit identity between the model and the stand-in, and the card's day remains the card's.

| step | what it printed or left |
|---|---|
| recordings | no line: the 33 written are the committed listing, or the step refuses, CASE_SET; each replayed as listed |
| the software part | no line: the page's short form, count for count, frozen 574, whitened 1,617, the named set 408 of 4,000; flags 0, the probe rank 64 and the named set |
| cases | no line: cases.json, the order file and recordings.sha256 |
| expect | the four runs' records, 1,302,528 and three of 1,024,000, flags 0; the premise EQUAL, 16,000 reads a model; s-changed differing from s-whitened first at record 100,017, score -191,358,038 where it is -191,312,776 |
| the stand-in | four runs, each `run_case exit 0, keep exit 0` |
| compare | each run IDENTICAL; the probe's set the named set at all 64 taps; each model's 16,000 reads the continuous stream's; s-changed SEEN, as predicted; the PART the software's, count for count; `== E2K VERDICT short: PASS` |

**The learner's 34 operations,** 16 updates, 16 commits and 2 resets, were each taken where the model's was, each inside its window, with 6,876 frames or more left. Its 20 registers at the end were the model's. Its counts were 4,512 each: 512 labelled pairs from the last reset to the training's end, then the 4,000 held-out trials, as the layout gives. It made 16 sets and refused nothing.

**The changed sample** is frame 36,017 of `e2k-short-018.rec`, stream index 378,545. The model (`source.Replay`) and the host library (`host.library.check_recording`) each read -1,039 in the form's file and -1,038 in the changed one, whose own header hash was made again.

## Limits

Each is stated by the behaviour it concedes. A fault inside one of these passes the gate.

1. **Sensitivity is software's.** The card adds bit identity only.
2. **The fabric's learner on replayed frames is not shown on this branch,** in a bench or on the card. A bench of it was ruled in at 07:55, and parcel S24C built it at e55c2df, which is not in this branch. This page claims nothing from it. *Restated by the lead at round 9's close:* both are shown in the round. The bench, S24C's replay row (`s24c-learn-replay-s16x1`, in s16x1 only), is in r9 since S24C's merge, f89c328 ([s24c.md](../host/s24c.md), section 8). And the card day of 2026-12-08 fed the fabric's learner from the replay, in s16x1, on this page's coloured recordings: each learner run's 34 operations and 20 registers the model's ([CARD-e2k.md](../studies/CARD-e2k.md), CK2, CK3 and CK10; this page's K50).
3. **One draw a form.** The named set's figure varies by training, P10 0.1085 to P90 0.1730. T3 is a draw with the stated odds.
4. **The prediction's burn-in, which assumed a stationary start, as the cure now makes it.**
5. **The blocks drawn independently where the stream is one process.** That they make no visible difference is an ESTIMATE; the software run settles it.
6. **The prediction is first order, and the draws are float simulations of this parcel's,** not `stats/`'s.
7. **The model's stream is not the textbook's process:** integers, a discrete Gaussian, one rounding a sample. Their sizes are bounded (the fixed-point bound, the tables' variances to 1e-19), not measured beyond what a tolerance can see.
8. **The start is the law's to 1e-5, not exactly:** frames K to K + 3 are above gamma0 by up to 4.67e-6.
9. **A colour near the named one is not seen by a figure.** The experiment judges the stream against the named law's figures. What holds the stream to the law frame by frame is the generator's residual test (p1 one more: 11.565 against the bound 1.8688).
10. **The tolerance's reads are taken as independent.** In the colour the frozen model's adjacent reads correlate 0.0417. Its crossings at the threshold then correlate about 0.0033, a factor of 1.0066 on the count's variance (the round's ledger, 07:44).
11. **The reset's equivalent arguments, u to u + 63, are a property of E2's layout** (the controls above).
12. **The seeds' check reads the tree's literal seeds and the generator tests' run-time seeds.** A seed made by other arithmetic is not seen.
13. **The judge will take counts on trust,** as E1's, E2's and E2F's do (e2l.md, limit 7). `not_as_stated` holds a reset set's coefficients to their own blob hash, not to the learner. The gate makes the short form's sets again from the learner (`test_gate_comparison_rules__e2k_each_set_is_the_learner_on_its_named_blocks`), but nothing in the judge does that for a part read from a file. A set of all zeros with its own hash is a stated part. The judge FAILs it only because the statistics refuse its figure (the path "figures that cannot be worked", above).
14. **E2F's limits 1, 2, 4 to 7 and 9 to 14 hold here as there.** One colour, one pulse, one sigma; `s16x1` on the card, `s24x3` in the generator's tests only.
15. **The stand-in is the model.** A PASS on it says that the cases, the expectations, the box's path and the judge agree with each other and with the model's own run. It says nothing about the card. It models no clock, no AXI, no HBM bank, no MEMORY_READ and no late replay (rpl_late reads 0); a write lands at once. These are E2C's and E3C's stand-ins' limits.
16. **On the card's part, the curve's sets are software's.** The judge runs the model's learner over [0, H) for g = 0 to 7. The card's records before H are held to the model's by SHA-256, and the probe solves only the named set from them, as in E2C's judge.
17. **keep and the judge cannot see a difference that keeps a block's SHA-256,** nor the card's frames, which never come back: only its records do.
18. **The box's need for /data takes 15 MB for each run's trace,** E3C's ESTIMATE.
19. **The full form's card day needs the full run's part first.** `cases` refuses any other part.
20. **The s-changed control's first difference rests on two facts.** The whitened filter's end taps are not 0, and the injected frame does not saturate at the changed sample. `expect` checks the predicted record before any card run, and refuses otherwise.
21. **The experiment's own judge on the card's part has run only on the stand-in.** It is in the tree since 4aaf2ef: `compare`'s JUDGE line runs it on the card's part and on the software part, and holds its output byte for byte and its code. On the card it is the card day's, and it adds bit identity, not sensitivity. *Restated by the lead at round 9's close:* it has run on the card's part of both forms, on 2026-12-08: each time it printed the software part's output byte for byte, 22 lines, and returned the same code ([CARD-e2k.md](../studies/CARD-e2k.md), CK4; the round's ledger, 2026-12-08 14:01 and 14:05; this page's K50).

## Register

"The parcel's tests" is `python -m pytest -q -p no:cacheprovider -s tests/test_e2k_colour.py tests/test_e2k_drift.py`. Scratch scripts are in the round's scratch folder, not in the tree.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| K1 | The law (734, -361, 400, 167943, 1000): a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000; white before K | DECISION | the lead's ruling, 07:48, in the round's ledger | the lead or the owner deciding otherwise |
| K2 | The marginal variance 2,181,518.444, sigma 1476.9964; the variance 10.556 below 1477^2 = 2,181,529, a relative 4.839e-6; rho1 734/761 = 0.96452; the poles at 19/20, period 23.952 | COMPUTED | `test_e2k_colour_the_ruled_law_and_its_variance_computed_from_its_rationals`, the line "E2K law" | that test |
| K3 | The start: v[K] = (734/761) v[K-1] + w', sigma' = 19,497/50 | DECISION | the lead's ruling, 07:59 | the lead deciding otherwise |
| K4 | From K on, Var / gamma0 is 1.000004669, 1.000004204, 1.000003533, 1.000002788 and no higher; every Cov within a relative 4.839e-6 of gamma1; the start's peak 1.000004669 at K | COMPUTED | `test_e2k_colour_from_the_start_on_the_second_moments_are_the_laws_to_1e_5`, worked exactly from the tables' variances | that test |
| K5 | The old start's Var / gamma0 at K to K + 5: 4.19, 8.87, 13.30, 16.15, 16.77, 15.21; its peak 16.7708 at K + 4 | COMPUTED | `test_e2k_colour_control_the_start_from_two_white_frames_bursts` | that test |
| K6 | The start measured over 4,000 starts at K to K + 8: 0.969 to 0.994 of gamma0, within -1.39 standard errors; the old start's 4.13 to 16.26 | MEASURED | the parcel's tests, 2026-12-07 08:27, the lines "E2K the start measured" and its control | a rerun, which gives the same: the seeds are fixed |
| K7 | The state within 8.700 units of 2^-32 of a 128-bit reference over 20,001 frames; the bound 24.902, from the impulse response's absolute sum 49.803; every sample the reference's rounded once | MEASURED | `test_e2k_colour_the_state_is_the_128_bit_reference_within_the_bound_and_each_sample_is_rounded_once` | that test |
| K8 | Each coloured frame within 1.8688 of its rule: at the change 0.1064 (`s16x1`) and 0.3587 (`s24x3`), after it 1.7200 and 1.7425 | MEASURED | `test_e2k_colour_every_coloured_frame_is_its_rule_driven_by_the_sources_draw` | that test |
| K9 | Second order over 200,000 frames from the change: the variance -1.41 standard errors, rho1 -0.68, rho2 -0.51 | MEASURED | `test_e2k_colour_the_streams_second_order_statistics_are_the_laws` | that test |
| K10 | sigma' 19,497/50 against gamma0 (1 - rho1^2) = 152,052.8387, a sigma of 389.939532; each table's variance its sigma^2 to within 1e-19 | COMPUTED | `start_check.py` (scratch), 2026-12-07 08:01, recorded in the round's ledger | the formula worked again |
| K10a | The third table has 3,571 entries and was built in 0.011 s | MEASURED | `start_check.py` (scratch), 2026-12-07 08:01, recorded in the round's ledger | a rerun; the time moves with the desktop's load |
| K11 | 160,000 sigma_w^2 d^2 = 18,182,669,317; d^2 = 454,566,732,925 / 112,819,404,996, d = 2.0072752146; the integer taps' peak 2,062,988 at tap 35 and taps 0 to 3 and 60 to 63 as written | COMPUTED | `test_e2k_drift_the_whitened_model_is_the_windows_inverse_worked_two_ways` | that test |
| K12 | The same d^2 and taps are STW's | READ | the round's ledger, STW.md, 07:56 | STW's figures changed |
| K13 | The frozen model's d 1.304838, P_D 0.153507; the whitened filter's d 2.007275, P_D 0.374836; the gap at pfa 0.01, 0.221329 (0.221328 until 09:38, one off in its last place) | COMPUTED | `test_e2k_drift_the_whitened_model_is_the_windows_inverse_worked_two_ways`, the line "E2K figures from the law"; the lead's own check, 07:48 | that test |
| K14 | The first-order prediction 0.1513, 0.1488, 0.1479, 0.1477, 0.1478, 0.0999, 0.1204, 0.1295, 0.1347 for g = 0 to 8 | COMPUTED | `prediction` in `tests/test_e2k_drift.py`, held by `test_e2k_drift_the_prediction_is_the_ledgers` to the ledger's 07:44 | the formula worked again |
| K15 | The draws' means, P10 to P90 and fractions above the frozen model of the prediction's table; a record of the colour worth 1/9.657 of a white one | COMPUTED | `two_colours.py` (scratch), its output `two_colours.out`, 2026-12-07 07:37 to 07:43 | the simulation run again with another seed, within its own spread |
| K16 | The named gain over the frozen model passes +4 paired standard errors in 2.3% of trainings at the short form's size and 21% at the full run's, and falls below -4 in 27% at the short form's | COMPUTED | `named_odds.py` (scratch), 2026-12-07, before the design of 07:44; recorded in the round's ledger at 07:44 and 07:46 | the simulation run again |
| K17 | The prediction: the named set 0.135 against the frozen 0.1535 and the whitened 0.375; a single training draw decides the sign; a gain over +4 paired standard errors in 21% of trainings at the full size | DECISION | the lead's ruling, 07:48: the prediction to be committed in this page before the full run | the lead deciding otherwise |
| K18 | The tolerances at the whitened filter's figure: short 0.0600, se 0.014997, the gap 0.221768, 14.79 se; full 0.0170, se 0.004247, the gap 0.221364, 52.12 se; each at pfa_effective, 121/12,001 and 1,501/150,001, as `check_whitened` works it | COMPUTED | `sizes.py` (scratch), 2026-12-07 08:31, through `stats.tolerance.tolerance`; the gaps at pfa_effective through `stats.theory.pd_matched`, 09:38. The lead's correction of 09:37: 14.76 and 52.11 took the gap at pfa 0.01 | the function called again |
| K19 | E = 262,144; H = 278,528; the probe 270,336 to 278,527; B and L of both forms, 790,528 and 1,302,528, 6,678,528 and 13,078,528; m 12,000 and 150,000; 33 and 217 recordings; 6,048 and 52,048 truth records | COMPUTED | `test_e2k_drift_the_setup_is_the_one_stated` asserts each from `plan` | that test |
| K20 | The injection sets' digests, 0add1895... (short, 6,048 records) and 19975e1d... (full, 52,048), written in the round's ledger at 08:07 before any run | READ | the round's ledger, E2K.md, 08:07; `vectors/e2k/injection_sets.json`; `test_gate_comparison_rules__e2k_rule_1_every_injection_set_is_the_committed_one_by_two_implementations` | a digest that differs |
| K21 | The recordings: 33 in 17.1 s and 217 in 126.6 s; the full run's 26,157,056 payload bytes | MEASURED | `make_recordings.py` (scratch), 2026-12-07 08:18:49 to 08:21:26, recorded in the round's ledger at 08:23 | a rerun; the times move with the desktop's load |
| K22 | The short form: the frozen model 574 of 4,000, the whitened filter 1,617, the curve 568, 546, 526, 570, 555, 312, 388, 385, the named model 408; each entry's threshold as in the table; the instruments as listed | MEASURED | `test_gate_comparison_rules__e2k_the_short_form_is_the_stated_experiment_and_its_instruments_hold`, the lines "E2K short form", 2026-12-07 08:21 and 08:27, the same both times | a rerun, which gives the same counts: the stream is the model's and the rule exact |
| K23 | Every control's output in the tables above | MEASURED | the parcel's tests, the lines "CONTROL E2K", 2026-12-07 08:27; the plan's 25 changes, with rule 4's added, at 08:37 | a rerun |
| K24 | The seeds: 66 in the tree with this parcel's (the seam's two among them, after r9's merge), the closest two 20,640,666,476,960,412 words apart | MEASURED | the setup test's line "E2K seeds", 2026-12-07 10:28 (62 at 08:21) | a seed added nearer |
| K25 | The full run's two commands take 8 to 14 minutes of one core | ESTIMATE | the recordings' 126.6 s (K21) and the short form's file, 81.43 s for a tenth of the frames | the lead's run |
| K26 | The full run's size, m1 100,000 and n 50,000; NOISE_SIGMA reused; the verdict the instruments' and T1 to T4 printed apart; no row in `tests/gates.toml`; the s-changed control on the card | DECISION | the lead's ruling, 07:48 | the lead deciding otherwise |
| K27 | The two blocks' independence in the draws makes no visible difference to the prediction | ESTIMATE | this parcel's, stated at the lead's word of 08:03 | the software run |
| K28 | The card runs round 8's image l-r8a in `s16x1`, replaying the recordings from HBM; nothing new in the fabric | DECISION | the brief, E2K.md, item 6 | the lead deciding otherwise |
| K29 | The stated cut: the short form's 4 runs, 4,374,528 frames; the full form's 6 runs, 38,678,528; each run's frames, first frame, recordings and truth records as in the table | COMPUTED | `test_e2k_cut_the_stated_short_form_is_one_learner_piece_and_three_held_runs_of_1024000_frames` and its full form's twin | those tests |
| K30 | One segment holds 7,894,923 frames beside a replay under `s16x1` | READ | `hw/e3c/cut.py`, `most_frames`, held by `test_e2k_cut_every_stated_piece_is_under_one_segments_bound_beside_its_replay` | E3C's figure changed |
| K31 | The box keeps 91,865,088 bytes of records in the short form; in the full form the learner's 140,249,088, with 134,400,000 at most held before a removal | COMPUTED | `box_records`, held by the two stated-cut tests | those tests |
| K32 | A run's trace.json is taken as 15 MB in the box's need | ESTIMATE | E3C's `TRACE_BYTES`, `hw/e3c/e3c.py`, from E0C's 14 MB a piece of 6.4 million frames | a card day's traces |
| K33 | Each run under `timeout 900`; the first run keep does not find IDENTICAL stops the day; records removed only in the full form, only for a host-loaded run, only after keep's exit 0 | DECISION | this parcel's, on E3C's pattern (the lead's ruling of 2026-12-02 for E3C, read from `hw/e3c/box_e3.sh`'s header) and E2C's learner arguments | the lead deciding otherwise |
| K34 | The s-changed sample at the held piece's local frame 100,017, stream index 378,545, predicted to differ first at record 100,017 in the score | COMPUTED | `layout`'s `changed_at`, held by the short stated-cut test | that test |
| K35 | On the small plan both forms' judges printed PASS, and every control the line in its table, each predicted record the model's before the run | MEASURED | `python -m pytest -q -s -p no:cacheprovider tests/test_e2k_card.py tests/test_e2k_cut.py`, 2026-12-07 09:02 to 09:04 (24 passed); the controls of a predicted record 09:07 to 09:10 | a rerun |
| K36 | The small plan: H 8,704, B 14,848, L 15,872, 31 recordings, 112 reads a model, the probe's records 8,576 to 8,703 | COMPUTED | `test_e2k_card_the_short_form_on_the_stand_in_is_every_line_the_models` | that test |
| K37 | The stated short form through every step on the stand-in printed `== E2K VERDICT short: PASS`, every line as in its table; the 34 operations taken; the end counts 4,512 | MEASURED | `python hw/e2k/e2k.py short <folder>` on 59cb23e, 2026-12-07 09:23:02 to 09:29:36, under the lead's booking B0748 | a rerun |
| K38 | The changed sample reads -1,039 in the form's file and -1,038 in the changed one, by the model and by the host library | MEASURED | a scratch read of the run's two files, 2026-12-07 09:30 | a rerun |
| K39 | The full form's `expect` takes about 17 minutes of one core on this desktop: the short form's 117 s by the frames' ratio, 8.84 | ESTIMATE | the short form's step from 09:23:55 to 09:25:52, its files' times, beside two gates | the lead's run |
| K40 | Each short-form count against its own figure in the colour, at pfa_effective 121/12,001: the d, the figure and the deviation in se_total of the table; every entry INSIDE; the named set 408 against the frozen model's 574 and the whitened filter's 1,617 | COMPUTED | `test_e2k_drift_each_short_count_against_its_own_figure_is_the_pages_table`, 2026-12-07 09:33; the judge's d from STW's `deflection` the same to six places, 10:24 | the judge's figures from STW's module |
| K41 | The judge on the short form: PASS; the whitened filter +1.88 se through `check_whitened`, the rival 0.1542, the gap 0.2218, the catch margin 0.1200; T1 HELD (+16.34), T2 HELD (-18.27 se), T3 HELD (-4.93), T4 NOT HELD (0.10200); each g's paired gain over the frozen model | MEASURED | `test_e2k_judge_the_short_form_is_judged_and_every_finding_printed`, 2026-12-07 10:24 | a rerun |
| K42 | Each of the judge's six clauses fails its case alone by its own line; with each taken out its own case passes unseen and the other five fail by theirs; the moves +5.71 and -6.45 se | MEASURED | `test_e2k_judge_control_each_clause_alone_fails_the_verdict_by_its_own_line` and `test_e2k_judge_control_with_one_clause_taken_out_its_case_passes_unseen_and_every_other_is_caught`, 2026-12-07 10:24, and 10:32 under these names (the file 15 passed in 55.43 s) | a rerun |
| K43 | The seam's figures: the ideal whitened d squared equal by two codes; the whitened set 2.007275214622 and the frozen set 1.304838275663 by two codes to 1e-12; the pulse 1.304838208359; the frozen set's 18 bits +5.16e-08 | MEASURED | `test_gate_statistics_coloured__e2k_the_named_colour_is_the_models_law_and_its_figures_e2ks`, 2026-12-07 10:19 | a rerun |
| K44 | The seam's stream: the whitened filter 766 of 2,000, +0.42 se INSIDE through `check_whitened`; the frozen set 272, -1.60 se INSIDE its own; the core the statistics' at every read held; the white stream 500, -7.48 se OUTSIDE; the frozen count as the whitened's -14.25 se OUTSIDE | MEASURED | `tests/test_e2k_seam.py`, 2026-12-07 10:19 to 10:20, 4 passed in 14.06 s | a rerun |
| K45 | The JUDGE line's two clauses each alone, each taken out; the judge's output on the card's part, the named set's update index moved, differing from line 15 | MEASURED | `tests/test_e2k_card.py`, 2026-12-07 10:26 to 10:27, 14 passed in 31.79 s | a rerun |
| K46 | `hw/e2k/e2k.py` refuses at 32 places under nine names, 22 of one term, 9 of two and 1 of four: 44 rows; each place's case refused by its own name and detail; each term taken out of a copy: 36 return, 6 raise another exception, 1 refused at RUN_LENGTH, 1 the other way round | MEASURED | `tests/test_e2k_refusals.py`, 2026-12-07 10:51:57 to 10:52:24, 45 passed in 24.28 s, one process | a rerun |
| K47 | One clause taken out of the drift test's `instruments` (flags) and one of `not_as_stated` (recordings): each copy misses its own fault and sees another as the tree's does | MEASURED | `tests/test_e2k_drift.py`, 2026-12-07 10:52:30 to 10:53:20, 26 passed in 46.76 s, one process | a rerun |
| K48 | The box script's eleven refusals held by their conditions' exact lines, in order, before the one line that starts a run, with `refuse`, `field` and `formfield`, and the count of refusing lines 11; 17 copies in tmp_path, one clause taken out of each refusal (each of two clauses on its own for the definition, the manifest's check and its control) or one helper weakened, each named by the holder and no other | MEASURED | `tests/test_e2k_cut.py`, 2026-12-07 11:26:53 to 11:27:01, 31 passed in 5.39 s, one process; the script never started | a rerun |
| K49 | The judge's three other FAIL paths each alone: before the judge runs, its part takes that path and neither of the other two; then FAIL by that path's line and no other. Nine copies in tmp_path, one marked line taken out of each: its own case PASSED and the other eight FAILED by their own lines; the zero set a stated part | MEASURED | `tests/test_e2k_judge.py`, 2026-12-07 11:40:48 to 11:41:50, 22 passed in 59.34 s, one process | a rerun |
| K50 | *The lead's, round 9's close.* The card day, 2026-12-08, the box's logs 14:00:21 to 14:03:40, on l-r8a's image (DATA_CLK 100 MHz in its Scalable Clocks; that the card ran at it is BELIEVED): the short form's 4 runs and the full form's 6 each IDENTICAL to the model's; each learner run's 34 operations taken as the model's and its 20 registers the model's; the probe the model's named set at all 64 taps; s-changed SEEN at record 100,017; the JUDGE line on each form, the software part's output byte for byte, 22 lines; `== E2K VERDICT short: PASS` and `== E2K VERDICT full: PASS` | READ | [CARD-e2k.md](../studies/CARD-e2k.md), CK1 to CK4, CK8 and CK10; the round's ledger, `lead.md`, 2026-12-08 13:48, 14:01 and 14:05 | that page's record, `docs/studies/e2k-card/` |
