# Stage E2's noise-colour form for the fabric's learner, in software: `tests/test_e2k_*.py`

Written by parcel E2K in round 9, 2026-12-07, from its design as the lead ruled it. The design is in the round's ledger, E2K.md: the entry of 07:44 and its corrections of 07:46. The lead's rulings are its messages of 07:48, 07:51, 07:59 and 08:03, copied into the same ledger. The ledger is not in the tree. Labels are those of [the design D0](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure on this page is in the register at the end, with the command or test that prints or holds it, or the file it is read from.

## What this is, and what it is not

D0's stage E2 asks what happens when, "mid-run, the pulse shape or the noise colour changes". Round 7 cast the first half for the fabric's learner ([e2f.md](e2f.md)): the pulse drifts from e0 to e1 in white noise. **This page is the second half.** The pulse stays e0. The noise is white until E2's change, frame 131,072, and from there it takes the ruled colour. Everything else is E2F's: the layout, the learner and its 34 operations, the split run, the probe, and the comparison functions. They are imported, not copied.

**What it asks:** does the fabric's learner, reset at the change, recover what the frozen model loses in the colour?
- The frozen model, e0's matched filter, is the white noise's optimum.
- The colour's optimum over the core's 64-tap window is the whitened filter, the window's C^-1 e0.
- The learner's set is a difference of the two labels' mean windows. It estimates the pulse, not the noise's covariance, so it is not predicted to whiten (the prediction below, committed before any full run).

Three things are here now:
1. **The generator** (`model/colour.py`) and its tests (`tests/test_e2k_colour.py`): the model's white noise, then the ruled law from a named frame, in integers.
2. **The experiment** (`tests/test_e2k_drift.py`): a short form the gate runs, and a full form the lead runs. Each part's noise is written as recordings and read back through the model's own replay, so the files the card replays are the frames the model ran on.
3. **The prediction**, with numbers, committed here before the full run, in software or on the card (the lead's ruling, 07:48).

Two more come later in this parcel, each added to this page with its commit:
- **The judge** (`tests/test_e2k_judge.py`) and **the seam test** (`tests/test_e2k_seam.py`). Both read parcel STW's coloured figures (`stats/coloured.py`). They stay out of this parcel's commits until STW is merged into the round's branch and that branch into this one (the lead's ruling, 07:51).
- **The card's side** (`hw/e2k/` and `tests/test_e2k_cut.py`).

**What a pass here is evidence of.** Sensitivity, by D8's authority, in software, for the learner the fabric holds: one colour, one pulse, one noise level, `s16x1`. **It is not evidence that the fabric is correct.** The card's result will be bit identity against this run, and adds nothing about sensitivity to it. **Only the short form has been run.** Every figure here about the full run is COMPUTED or an ESTIMATE, and says so.

## Where it sits

| file | what | imports |
|---|---|---|
| `model/colour.py` | the generator: `Drift`, white then coloured from a frame K; `recurse` and `begin`, the recursion alone over given innovations; `check_law` | the model alone (`source`, `stream`, `refusal`); its rounding, half to even, is its own |
| `tests/test_e2k_colour.py` | the generator's known answers, its fixed-point bound, its frames against their rules, its start and its second moments, its recordings, its refusals; 22 tests | the model, numpy, `fractions`; its reference rounds by `weights.round_half_even`, not by the module's own division |
| `tests/test_e2k_drift.py` | the plan, the recordings, the run, the whitened model, the prediction, the part, the instruments; rules 1, 2, 3 and 5; `--record`, `--full`, `--predict` | the model, the statistics' exact filter, `learn/`, E1's, E2's and E2F's scripts |
| `vectors/e2k/injection_sets.json` | each form's injection set, hashed before any run | written by code that imports nothing of the project |
| `vectors/e2k/recordings.json` | each form's recordings: file, first frame, frames, payload SHA-256 | written by the experiment's own writer |

Nothing of `spec/`, `rtl/`, `host/`, `stats/` or `learn/` changed, and nothing of `model/` but the new `model/colour.py` (the lead's ruling, 07:48). The tests claim the gate `comparison-rules`, which has a row already, so `tests/gates.toml` gains none (the same ruling).

## The colour

**The law,** on each channel:

    v[n] = (367/200) v[n-1] - (361/400) v[n-2] + w[n]

w is the model's own white discrete Gaussian at sigma_w = 167,943/1,000, its own table (`source.gaussian_table`). In the code a law is five integers, (p1, p2, q, sigma_num, sigma_den) = (734, -361, 400, 167943, 1000).
- **Its poles** are at radius 19/20 exactly (a2 = -(19/20)^2), at a period of 23.952 frames.
- **Its marginal variance** is sigma_w^2 x 24,352,000 / 314,847 = 2,181,518.444. **The marginal sigma is COMPUTED from the law, 1476.9964:** its variance is 4.839e-6 below 1477^2. It is not held at 1477 (the lead's ruling, 07:48).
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
- **The whitened filter** leads the frozen model by 0.221328 and the named set by about 0.24.

**The prediction judges nothing.** The verdict is the instruments' (below), and T4 prints the named set's found fraction beside the draws' P10 to P90. Two stated limits of the prediction, in the lead's words of 08:03:
- **"the prediction's burn-in, which assumed a stationary start, as the cure now makes it":** the draws drew each coloured block as a stationary stretch after a burn-in of 2,048 frames. The stream now starts within 4.7e-6 of stationary, so the start the prediction assumed is the stream's.
- **"the blocks drawn independently where the stream is one process":** the draws made each coloured block alone, where blocks 8 to 15 are one process, correlated across each seam for some tens of frames. **That is an ESTIMATE of no visible effect, and the software run is what settles it.**

## The verdict, and the try's findings

The two are kept apart (the lead's ruling, 07:48). The judge (`tests/test_e2k_judge.py`) comes with STW's merge.

**The verdict, PASS or FAIL, is the instruments' alone.** It needs all of these:
- the part is the stated experiment (`not_as_stated`), and no record carries a flag;
- the training stretch's records are the statistics' filter of its frames, under each set from its commit;
- the probe's rank is 64, and its set is the named set;
- the named model's reads are the statistics' filter of its frames, and the core is each replay's on its first 256 test trials;
- e0 was added at every trial and nothing elsewhere, and every recording replayed is the committed one;
- **every entry is INSIDE its own coloured figure** (STW's `deflection` of its own coefficients);
- **the whitened filter is INSIDE its figure through STW's `check_whitened`,** the frozen model's d its rival.

**The try's findings,** each printed HELD or NOT HELD with its z. None of them fails the verdict.

| | finding | predicted |
|---|---|---|
| T1 | the colour is there: the whitened filter gains over the frozen model by more than 4 paired standard errors | HELD in both forms |
| T2 | both fall short of the whitened filter: the named model OUTSIDE, below the whitened filter's figure | HELD in every simulated training, both forms |
| T3 | W4's "gains nothing beyond chance": the named model's gain over the frozen model is not more than 4 paired standard errors above zero | HELD; NOT HELD in 21% of trainings at the full run's size, by the draw alone, and in 2.3% at the short form's |
| T4 | the named model against its prediction | its found fraction beside the draws' P10 to P90, reported |

## The sizes

These are the tolerances at the whitened filter's figure, from `stats.tolerance.tolerance` at z = 4. A threshold measured from m scores hands the tolerance its effective false-alarm probability, (k + 1)/(m + 1) (`stats/tolerance.py`'s docstring; the lead's correction of 08:03). "Gap" is the whitened filter's figure less the frozen model's, 0.221328.

| form | n | m | pfa_effective | se, binomial | se, threshold | se, total | tolerance | catch margin, twice it | gap, in se |
|---|---|---|---|---|---|---|---|---|---|
| short | 4,000 | 12,000 | 121/12,001 | 0.007659 | 0.012894 | 0.014997 | 0.0600 | 0.1200 | **14.76** |
| full | 50,000 | 150,000 | 1,501/150,001 | 0.002165 | 0.003654 | 0.004247 | 0.0170 | 0.0340 | **52.11** |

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

**Read with its limits.** This is one draw under one seed.
- **Each entry's figure in the colour, INSIDE or OUTSIDE, and each paired gain with its standard error, are the judge's,** worked from STW's module after its merge. None is worked here.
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

The first command writes the 217 recordings and holds them to `vectors/e2k/recordings.json`. The second runs the part from them, 13,078,528 frames under seed 2026120700. The third is the judge, which comes with STW's merge.

**Its time is an ESTIMATE of 8 to 14 minutes of one core** for the first two. The recordings took 126.6 s. The short form's file of 23 tests, the short form's run among them, took 81.43 s for a tenth of the frames.

## Limits

Each is stated by the behaviour it concedes. A fault inside one of these passes the gate.

1. **Sensitivity is software's.** The card adds bit identity only.
2. **The fabric's learner has never run on replayed frames,** in a bench or on the card. A bench is asked of S24C first (the lead's ruling, 07:48).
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
13. **The judge will take counts on trust,** as E1's, E2's and E2F's do (e2l.md, limit 7).
14. **E2F's limits 1, 2, 4 to 7 and 9 to 14 hold here as there.** One colour, one pulse, one sigma; `s16x1` on the card, `s24x3` in the generator's tests only.

## Register

"The parcel's tests" is `python -m pytest -q -p no:cacheprovider -s tests/test_e2k_colour.py tests/test_e2k_drift.py`. Scratch scripts are in the round's scratch folder, not in the tree.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| K1 | The law (734, -361, 400, 167943, 1000): a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000; white before K | DECISION | the lead's ruling, 07:48, in the round's ledger | the lead or the owner deciding otherwise |
| K2 | The marginal variance 2,181,518.444, sigma 1476.9964, 4.839e-6 below 1477^2; rho1 734/761 = 0.96452; the poles at 19/20, period 23.952 | COMPUTED | `test_e2k_colour_the_ruled_law_and_its_variance_computed_from_its_rationals`, the line "E2K law" | that test |
| K3 | The start: v[K] = (734/761) v[K-1] + w', sigma' = 19,497/50 | DECISION | the lead's ruling, 07:59 | the lead deciding otherwise |
| K4 | From K on, Var / gamma0 is 1.000004669, 1.000004204, 1.000003533, 1.000002788 and no higher; every Cov within 4.839e-6 of gamma1; the start's peak 1.000004669 at K | COMPUTED | `test_e2k_colour_from_the_start_on_the_second_moments_are_the_laws_to_1e_5`, worked exactly from the tables' variances | that test |
| K5 | The old start's Var / gamma0 at K to K + 5: 4.19, 8.87, 13.30, 16.15, 16.77, 15.21; its peak 16.7708 at K + 4 | COMPUTED | `test_e2k_colour_control_the_start_from_two_white_frames_bursts` | that test |
| K6 | The start measured over 4,000 starts at K to K + 8: 0.969 to 0.994 of gamma0, within -1.39 standard errors; the old start's 4.13 to 16.26 | MEASURED | the parcel's tests, 2026-12-07 08:27, the lines "E2K the start measured" and its control | a rerun, which gives the same: the seeds are fixed |
| K7 | The state within 8.700 units of 2^-32 of a 128-bit reference over 20,001 frames; the bound 24.902, from the impulse response's absolute sum 49.803; every sample the reference's rounded once | MEASURED | `test_e2k_colour_the_state_is_the_128_bit_reference_within_the_bound_and_each_sample_is_rounded_once` | that test |
| K8 | Each coloured frame within 1.8688 of its rule: at the change 0.1064 (`s16x1`) and 0.3587 (`s24x3`), after it 1.7200 and 1.7425 | MEASURED | `test_e2k_colour_every_coloured_frame_is_its_rule_driven_by_the_sources_draw` | that test |
| K9 | Second order over 200,000 frames from the change: the variance -1.41 standard errors, rho1 -0.68, rho2 -0.51 | MEASURED | `test_e2k_colour_the_streams_second_order_statistics_are_the_laws` | that test |
| K10 | sigma' 19,497/50 against gamma0 (1 - rho1^2) = 152,052.8387, a sigma of 389.939532; each table's variance its sigma^2 to within 1e-19 | COMPUTED | `start_check.py` (scratch), 2026-12-07 08:01, recorded in the round's ledger | the formula worked again |
| K10a | The third table has 3,571 entries and was built in 0.011 s | MEASURED | `start_check.py` (scratch), 2026-12-07 08:01, recorded in the round's ledger | a rerun; the time moves with the desktop's load |
| K11 | 160,000 sigma_w^2 d^2 = 18,182,669,317; d^2 = 454,566,732,925 / 112,819,404,996, d = 2.0072752146; the integer taps' peak 2,062,988 at tap 35 and taps 0 to 3 and 60 to 63 as written | COMPUTED | `test_e2k_drift_the_whitened_model_is_the_windows_inverse_worked_two_ways` | that test |
| K12 | The same d^2 and taps are STW's | READ | the round's ledger, STW.md, 07:56 | STW's figures changed |
| K13 | The frozen model's d 1.304838, P_D 0.153507; the whitened filter's d 2.007275, P_D 0.374836; the gap 0.221328 | COMPUTED | `test_e2k_drift_the_whitened_model_is_the_windows_inverse_worked_two_ways`, the line "E2K figures from the law"; the lead's own check, 07:48 | that test |
| K14 | The first-order prediction 0.1513, 0.1488, 0.1479, 0.1477, 0.1478, 0.0999, 0.1204, 0.1295, 0.1347 for g = 0 to 8 | COMPUTED | `prediction` in `tests/test_e2k_drift.py`, held by `test_e2k_drift_the_prediction_is_the_ledgers` to the ledger's 07:44 | the formula worked again |
| K15 | The draws' means, P10 to P90 and fractions above the frozen model of the prediction's table; a record of the colour worth 1/9.657 of a white one | COMPUTED | `two_colours.py` (scratch), its output `two_colours.out`, 2026-12-07 07:37 to 07:43 | the simulation run again with another seed, within its own spread |
| K16 | The named gain over the frozen model passes +4 paired standard errors in 2.3% of trainings at the short form's size and 21% at the full run's, and falls below -4 in 27% at the short form's | COMPUTED | `named_odds.py` (scratch), 2026-12-07, before the design of 07:44; recorded in the round's ledger at 07:44 and 07:46 | the simulation run again |
| K17 | The prediction: the named set 0.135 against the frozen 0.1535 and the whitened 0.375; a single training draw decides the sign; a gain over +4 paired standard errors in 21% of trainings at the full size | DECISION | the lead's ruling, 07:48: the prediction to be committed in this page before the full run | the lead deciding otherwise |
| K18 | The tolerances at the whitened filter's figure: short 0.0600, se 0.014997, gap 14.76 se; full 0.0170, se 0.004247, gap 52.11 se; at pfa_effective 121/12,001 and 1,501/150,001 | COMPUTED | `sizes.py` (scratch), 2026-12-07 08:31, through `stats.tolerance.tolerance`; the 14.76 confirmed by the lead at 08:03 | the function called again |
| K19 | E = 262,144; H = 278,528; the probe 270,336 to 278,527; B and L of both forms, 790,528 and 1,302,528, 6,678,528 and 13,078,528; m 12,000 and 150,000; 33 and 217 recordings; 6,048 and 52,048 truth records | COMPUTED | `test_e2k_drift_the_setup_is_the_one_stated` asserts each from `plan` | that test |
| K20 | The injection sets' digests, 0add1895... (short, 6,048 records) and 19975e1d... (full, 52,048), written in the round's ledger at 08:07 before any run | READ | the round's ledger, E2K.md, 08:07; `vectors/e2k/injection_sets.json`; `test_gate_comparison_rules__e2k_rule_1_every_injection_set_is_the_committed_one_by_two_implementations` | a digest that differs |
| K21 | The recordings: 33 in 17.1 s and 217 in 126.6 s; the full run's 26,157,056 payload bytes | MEASURED | `make_recordings.py` (scratch), 2026-12-07 08:18:49 to 08:21:26, recorded in the round's ledger at 08:23 | a rerun; the times move with the desktop's load |
| K22 | The short form: the frozen model 574 of 4,000, the whitened filter 1,617, the curve 568, 546, 526, 570, 555, 312, 388, 385, the named model 408; each entry's threshold as in the table; the instruments as listed | MEASURED | `test_gate_comparison_rules__e2k_the_short_form_is_the_stated_experiment_and_its_instruments_hold`, the lines "E2K short form", 2026-12-07 08:21 and 08:27, the same both times | a rerun, which gives the same counts: the stream is the model's and the rule exact |
| K23 | Every control's output in the tables above | MEASURED | the parcel's tests, the lines "CONTROL E2K", 2026-12-07 08:27; the plan's 25 changes, with rule 4's added, at 08:37 | a rerun |
| K24 | The seeds: 62 in the tree with this parcel's, the closest two 20,640,666,476,960,412 words apart | MEASURED | the setup test's line "E2K seeds" | a seed added nearer |
| K25 | The full run's two commands take 8 to 14 minutes of one core | ESTIMATE | the recordings' 126.6 s (K21) and the short form's file, 81.43 s for a tenth of the frames | the lead's run |
| K26 | The full run's size, m1 100,000 and n 50,000; NOISE_SIGMA reused; the verdict the instruments' and T1 to T4 printed apart; no row in `tests/gates.toml`; the s-changed control on the card | DECISION | the lead's ruling, 07:48 | the lead deciding otherwise |
| K27 | The two blocks' independence in the draws makes no visible difference to the prediction | ESTIMATE | this parcel's, stated at the lead's word of 08:03 | the software run |
