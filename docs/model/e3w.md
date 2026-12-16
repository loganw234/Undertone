# Stage E3 cast for the whitening learner, in software: `tests/test_e3w_*.py`

Round 10, parcel E3W. The design of 2026-12-10 06:13, ruled by the lead at 06:14, A1 to A10 as recommended (the round's ledger). **State:** LRN-W's model is merged (parcel/LRN-W at `b8a4f2c`, on the lead's word); every rule is built and held on the short form; the order step has run and `vectors/e3w/order.json` is committed. The full run and its judge are the lead's, and neither has run. The card form is built on r10, with EW's host call, and runs on the stand-in ([docs/host/e3w.md](../host/e3w.md)); it waits for an image.

*Restated after the lead's full runs (2026-12-14):* **the full run and its judge have run,** from 12:36:44 to 12:57:23 on 2026-12-14, at r10's `4f2a80f` under round 10's definition: `== E3W SOFTWARE: the experiment held at every station`, the readings against the matched filter **MPP REACHES, CDM AHEAD, HDH SHORT, SRN SHORT**. Its record, with the four parts and the judge's output, is [E3W-software.md](../studies/E3W-software.md). The card form has not run.

*Restated by the lead at round 10's close:* **the card form has run,** and no longer waits for an image. On v1.1's card day, 2026-12-15, on `img-v11a` (d12f8e5, s16x1, 100 MHz), E3W's full form ran as D11: 48 runs IDENTICAL, 8 probes the model's named set at all 64 taps, each station's part the software part's key for key, and the experiment's judge printed its output on the software parts byte for byte, `== E3W VERDICT full: PASS` ([CARD-v11.md](../studies/CARD-v11.md); [the host's side](../host/e3w.md), H8). That is bit identity on one card, by the model's authority. The readings it gives again, MPP REACHES, CDM AHEAD, HDH SHORT and SRN SHORT, are this page's software result, and the card adds nothing to them (W15).

## What this is, and what it is not

Stage E3 asked, on real seismic noise at four SCSN stations, whether E1's learner reaches the matched filter (`docs/model/e3s.md`; its result [E3-software.md](../studies/E3-software.md)). Neither model whitened. **E3W asks the same of the whitening learner** (LRN-W's: a short autoregressive law learned from the label-0 windows, the learner's difference of means whitened by the window's inverse of that law), against two models: e0's matched filter, and v1.0's learner, which is the whitening learner at order 0.

It is a try, recorded whatever it finds (question 5 of the round's plan, answered as recommended). Its prediction is committed before any run, and **it predicts a SHORT at HDH** under the ruled bound, `order_max` = 2.

A reading here is evidence about sensitivity, on these records, by the statistics' authority (`stats/empirical.py`). It is not evidence that any fabric is correct. The card form (`docs/host/e3w.md`) is bit identity, and adds nothing to what software says about sensitivity.

## What E3W keeps of E3S, unchanged

Everything but the learner and the learner's run (`vectors/e3w/rule.json`, which holds E3S's three vectors by their SHA-256):
- **the stations, blocks and recordings:** E3S's 544 committed blocks a station (`vectors/e3s/blocks.json`), each payload held to its SHA-256 before use;
- **the amplitudes and injection sets:** MPP 3569, CDM 3101, HDH 932, SRN 7465, of 65,536 (`vectors/e3s/injection_sets.json`). **MPP stays blind** at its amplitude (E3S's limit 2);
- **the layout:** training trials of 128 frames with e0 at frame 64; held-out trials of 256 frames with e0 at frame 192, read every 64 frames, three signal-free reads then the injection's;
- **the counts and the judge:** n 102,400, m 307,200, k 3,072, pfa 0.01; `stats.empirical.compare` with 1,000 resamples of whole blocks; readings at 4 paired standard errors; the carry, alternate and by halves; the joins of four blocks.

## The models

| model | its set | its held-out reads |
|---|---|---|
| the matched filter | e0, given | the statistics' reads, exact for an integer set; the model's core held to them on the first 256 trials |
| v1.0's learner | the model's learner at order 0, from the learner's run below; held by value to E3S's committed coefficients | the same |
| **the whitening learner, THE NAMED MODEL** | the model's learner at the station's order in `vectors/e3w/order.json`, from the learner's run below | the same |

## The learner's run

E1F's arrangement (`docs/model/e1f.md`), the same in software and on the card. One run of the model's learner from the first frame of training block 96 (`hw/e3w/cut.py`, `stream`):

| stretch | frames | what |
|---|---|---|
| training blocks 96 to 127 | 0 to E - 1, E = 2,097,152 | E3S's training schedule: 16,384 truth records |
| calibration block 15, the gap | E to H - 1, H = 2,162,688 | no injection. The order is written before the naming; the update is named at E, placed at its window's lo; the commit at c = E + 8,192 = 2,105,344, placed at lo + 1,024 |
| the probe | c to H - 1 | 57,344 records under the named set, no injection |
| held-out blocks 0 to 399 | H to H + 26,214,400 | E3S's held-out schedule: the reads at H + 63 + 64 g, E3S's windows |

**Why a calibration block in the gap.** E3S's stream has no gap at A, and the fabric's update and commit need frames between the training's last window and the first held-out read. No held-out read's window meets the gap (the first is H to H + 63). The gap is a whole committed recording, because every bound of a card piece is a recording's first frame, and no model's figure reads it.

**The named training stays E3S's 32 blocks of 128.** The card's learner run must hold its training beside its records in one segment: 32 blocks fit (7,864,320 frames with held-out blocks 0 to 86, against 7,894,923); 128 do not (8,388,608 frames of training alone). Logan's "longer training windows if needed" is answered by the curve, which carries 128 blocks in software, and by the prediction: a longer stretch does not close HDH at order 2 or below.

## The order, chosen from the training stretch alone

Ruled (A1, A2): the candidates are orders 1 and 2, `order_max`. Order 0 is v1.0's learner, already in the comparison. At each station:
1. make the named blocks' set at order 1 and at order 2 with the model's own learner;
2. judge each on training blocks 64 to 95, laid out as the held-out stretch is, e0 injected in the fourth window of each trial at E3S's amplitude;
3. give each set its own threshold, k = floor(0.01 m) of its signal-free reads above it;
4. the set that finds the most injections wins; a tie goes to the smaller order.

The scores and counts are integers, so the choice is exact. The step reads training blocks 64 to 127 and nothing else. **It is E3W's, on the lead's word** (A8). It ran from E3W's tree once LRN-W's model was merged and this file's code committed and gated, so that its result is the tree's by commit. It ran under a booking the lead made, as E3W's only run then (the lead's rulings, recorded in the round's ledger, E3W.md, 07:35 and 10:48). Its `order.json` is committed with its sum before any full run, and its output is kept in the ledger.

**Its model is LRN-W's READY model.** The step ran on LRN-W's `b8a4f2c`, merged into E3W's tree. LRN-W's branch then moved on: the lead read `git diff b8a4f2c c4b1057` and found a docstring of `model/learner.py` and one line of `docs/model/lrn-w.md`, and no code (READ, the lead's ledger, 12:03). To LRN-W's READY `a309ad2`, which r10 merged, `model/` changes only in that docstring; the rest is LRN-W's page and tests (READ by E3W, `git diff b8a4f2c a309ad2`, between 12:22 and 12:26). So the order was made by the model's code that r10 holds. VE3W found no code path that reads a held-out block before `order.json`, and found the file the rule's own choice on its counts.

**The step's run** (MEASURED, 2026-12-10 10:43:23 to 10:47:09, 3 min 46 s, one process, from `bcb390e`, under the lead's booking B1064; `vectors/e3w/order.json`). It counts injections found of 8,192 on training blocks 64 to 95, each set at its own threshold:

| station | order 1 | order 2 | THE ORDER |
|---|---|---|---|
| MPP | 5,011 | 5,245 | **2** |
| CDM | 4,956 | 4,915 | **1** |
| HDH | 1,420 | 549 | **1** |
| SRN | 505 | 481 | **1** |

The counts are on the training stretch and say nothing about the held-out stretch; that is the full run's. The step took 3 min 46 s against its ESTIMATE of 5 to 7 minutes (the ledger, 10:48).

**They are the prediction's counts.** `predict.py`'s docstring says its float choice "may differ (CDM's, by 0.005)" from the step's. It did not differ at any station: `prediction.json`'s `found_64_95` at orders 1 and 2, times 8,192, is the step's integer count at each of the four stations, and both choose the same order (`test_e3w_prediction_the_order_step_counted_what_the_prediction_had`). `predict.py` stays as committed, since rule 8 holds its sum.

*Built:*
- the rule's counting, choice and refusals (`tests/test_e3w_experiment.py`: `found_on`, `choose_order`, `check_order_rows`). The count is held there to an integer count made by other code. It was tried on the short form's 64 calibration blocks, where the whitened filter found 3,693 of 4,096 against the matched filter's 2,033 (MEASURED, 06:42);
- the step itself, `order_step`, and its command, `python tests/test_e3w_experiment.py --order MPP CDM HDH SRN --data <recordings> --out <file>`. At each candidate it runs the model's learner over frames 0 to E - 1 alone, the order written at 0 and the update named at E, with no commit. On the short form those runs make, at orders 1 and 2, the sets the whole learner run makes (`test_e3w_experiment_the_order_steps_runs_over_the_training_alone_make_the_full_runs_sets`). Its time is above.

## The prediction, committed before any run

**Committed** as [`vectors/e3w/prediction.json`](../../vectors/e3w/prediction.json), the output of [`vectors/e3w/predict.py`](../../vectors/e3w/predict.py), before any run of the experiment: the script ran on 2026-12-10 from 06:20:30 to 06:20:37 (MEASURED; the ledger's entry headed 06:29, whose time the entry after it corrects to 06:28), and its output was committed with it as `98e4609` at 06:29:08 (READ, `git log`). The script imports the standard library, numpy and `spec.constants` only (rule 8), and opens E3S's 128 training blocks of each station and nothing else.

**From the training blocks, anchored on E3S's held-out result.** `predict.py`'s docstring and `prediction.json`'s `what` say the forecast is "from the training blocks alone". No held-out recording was opened, but the anchor of every forecast is E3S's held-out found of the matched filter and of v1.0, READ from E3S's [judge-output.txt](../studies/e3/run/judge-output.txt), and CDM's se is E3S's held-out se. Read "alone" so; both files stay as committed (rule 8 holds the script's sum).

**The method, an ESTIMATE.**
- The whitening sets are float approximations of the ruled learner: the label-0 windows' lag products, raw, each lag over its own count; the law by Levinson; the exact inverse of the law's 64-frame window covariance applied to D = S1 n0 - S0 n1; one rounding to COEFF_MAX. v1.0's sets are exact, in integers, and equal E3S's committed coefficients at all four stations.
- A set's deflection on a training stretch is d = h.s / sqrt(h'Ch). The held-out deflections of the matched filter and of v1.0 are READ from E3S's judge output. A set's held-out forecast is Q(z - (d_h / d_ref) d_ref,held), anchored to the matched filter.
- The paired se is estimated on training blocks 0 to 95 laid out as the held-out stretch, 400 resamples of whole blocks, scaled to 400 blocks. At CDM that estimate is 14 times too small against E3S's own pair, so CDM's readings use E3S's held-out se, READ.

**The committed table,** under the ruled `order_max` = 2 (the order by the rule, on the float sets):

| station | order | forecast | against the matched filter: cost, se, reading | against v1.0: cost, se, reading |
|---|---|---|---|---|
| MPP | 2 | 0.0125 | +0.0005, 0.0057, REACHES (blind) | +0.0001, 0.0061, REACHES (blind) |
| CDM | 1 | 0.7017 (0.7805 anchored to v1.0) | -0.0377, 0.0508, REACHES | -0.0517, 0.0508, REACHES |
| HDH | 1 | 0.1355 | **+0.2778, 0.0284, SHORT** | -0.0161, 0.0054, REACHES |
| SRN | 1 | 0.1369 | +0.0169, 0.0069, REACHES | +0.0168, 0.0068, REACHES |

- **SRN's reading is the least sure:** on blocks 64 to 95 as the basis, order 1's cost against the matched filter is +0.042, SHORT at 6 se. **CDM's is the next:** the method failed there on E3S's own figures (below).
- **Why HDH is short, as the kept blocks say it:** the learner's own training error, carried through a law of order 1 or 2, is about twice the pulse's whitened power there (e'QCQe / s'QCQs 1.93 at order 1 and 2.06 at order 2, against 0.66 at order 4 and 0.33 at order 8; COMPUTED, the ledger's 06:13 entry). At order 2 the law's own pulse, Q s, forecasts 0.344; the learner's Q D, 0.118. Why order 2 falls below order 1 at HDH is not explained.

**The method, checked against E3S's sixteen figures** for v1.0's learner (forecast COMPUTED, measured READ, at 2, 8, 32 and 128 training blocks; `method_check_v1`): close at HDH, all four within 0.021; close at SRN at 8, 32 and 128 blocks, within 0.004, and 0.056 off at 2; blind at MPP, every figure within 0.002 of the others and under 0.014; **wrong by 0.5 or more at CDM twice** (forecast 0.546 and 0.649 where E3S measured 0.023 and 0.042 at 8 and 128 blocks). Something in CDM's held-out stretch is not in its training stretch, and this prediction cannot see it.

**The forecast by order, beyond the bound, for the record** (anchor the matched filter; nothing above order 2 is built):

| station | 1 | 2 | 3 | 4 | 6 | 8 | 12 | 16 |
|---|---|---|---|---|---|---|---|---|
| MPP | 0.0121 | 0.0125 | 0.0128 | 0.0128 | 0.0129 | 0.0126 | 0.0127 | 0.0130 |
| CDM | 0.7017 | 0.7045 | 0.7012 | 0.7026 | 0.7081 | 0.7029 | 0.7282 | 0.7781 |
| HDH | 0.1355 | 0.0681 | 0.3877 | 0.4790 | 0.5264 | 0.5500 | 0.5791 | 0.0526 |
| SRN | 0.1369 | 0.1338 | 0.1414 | 0.1427 | 0.1439 | 0.1493 | 0.1514 | 0.1561 |

**The curve at HDH, by training blocks** (forecast; v1.0's measured READ from E3S): order 1 0.024, 0.078, 0.136, 0.205 at 2, 8, 32, 128 blocks; order 2 0.017, 0.045, 0.068, 0.212; v1.0 forecast 0.015, 0.032, 0.118, 0.209, measured 0.014, 0.026, 0.112, 0.188. At 128 blocks orders 1 and 2 stay SHORT of the matched filter's 0.413.

**The prediction judges nothing.** The verdict is the instruments'. The page will print the run's figures beside these.

*Restated after the lead's full runs (2026-12-14):* the run's figures are printed beside these in [E3W-software.md](../studies/E3W-software.md), "The result". Two readings are as predicted, MPP REACHES (blind) and HDH SHORT. CDM is AHEAD where REACHES was predicted: the named model found 0.80903 against the forecast 0.7017. SRN, the least sure, is SHORT where REACHES was predicted: 0.09796 against 0.1369, and SHORT against v1.0 too. At HDH the named model is 0.025 below v1.0's learner, where this page forecast it 0.0161 above. The figures in this section stay what was forecast before the run.

**Which of `prediction.json`'s fields are held** (`tests/test_e3w_prediction.py`). Held to the figures this page gives:
- the committed table and the forecasts by order;
- `resamples`, 400; `orders` and `curve_blocks`;
- `stationary_through`: Levinson's steps were stationary through order 16 at every station, so every order of the table has a set;
- `rule`: the choice under bounds 2, 4, 8 and 16, each the most found on blocks 64 to 95 among the orders up to the bound, a tie to the smaller. MPP 2, 4, 6, 16; CDM 1, 4, 8, 16; HDH 1, 4, 8, 12; SRN 1, 4, 8, 16;
- `se_estimate`: each committed se, and CDM's replaced by E3S's, 14 times the estimate;
- `forecast` on blocks 64 to 95 as the basis, at SRN: +0.042, 6 se;
- `curve` at HDH;
- `method_check_v1`: its forecasts the curve's, its measured figures E3S's judge output's, parsed again;
- `found_64_95`: the order step's counts;
- `held_read`, `training_blocks_sha256` and the seed.

The top-level `basis` and `what` are the file's own labels, printed and not held: the register below gives each figure's basis.

## Beyond the bound, measured in software for the record

Ruled (lead.md 06:14): orders 3, 4, 6 and 8 at each station on the named blocks, made by `model.whiten`'s own law and pass, on lag sums the experiment takes over the named label-0 windows. Those sums are held equal to the learner's own `updates[i]["lags"]` at orders 1 and 2 before any higher lag is used. Each set is quantised by the learner's own `quantise`, read on the held-out stretch as the named model is, at its own threshold, and reported in a table of its own. The named model, the readings and the judge are unchanged. **If `model.whiten` cannot take p above 2 without a change to `model/`, the extension is dropped and that is written here as a limit;** a WHITEN_LAW at a higher order is reported, not refused around.

**It needs no change to `model/`:** `model.whiten.whitened(d, lags, taps, channels, order, frac_bits)` is general in p (2p at most T), and its docstring names E3W's orders. *Built:* `sums_of` takes D and the label-0 lags 0 to 8 over the named windows. At the named blocks they are held to the learner's own update: its counts, D, and lags 0 to `order_max`. `set_at` then makes each set by `whiten.whitened` and the learner's `quantise`. In the full run the rows are the part's `curve` rows with `beyond_the_bound` true; the judge prints them and judges none.

On the short form, orders 3, 4, 6 and 8 each made a set. They found 7,376, 7,377, 7,381 and 7,383 of 8,192 against order 2's 7,387, each AHEAD of the matched filter, and there was no WHITEN_LAW (MEASURED, 07:03 in E3W's scratch copy with LRN-W's model, and in the gate). In that colour, whose law is of order 2, nothing above order 2 adds anything.

## The comparison rules, as a gate

E3S's five rules, under E3W's name, and three more. Tests named `test_gate_comparison_rules__e3w_...` and their controls `test_control_comparison_rules__e3w_...` hold them under the gate row E3S's tests already hold; **no new gate row** (A9).
1. Every injection set is the committed one, before a frame is drawn. *Built:* `vectors/e3w/injection_sets.json` holds each station's set on E3W's stream and the short form's, each digest worked by four codes that agree (the cut's, E3S's `e3sets.py`, E1's independent digest and the model's `records.digest`); a station's set, moved back to E3S's stream, is E3S's committed set on those blocks (`tests/test_e3w_cut.py`); its control plants six schedules that are not the committed one, each refused INJECTION_SET (`tests/test_e3w_experiment.py`).
2. Every figure is read from the held-out stretch: the learner is handed frames below E and their truth records; the order step, training blocks 64 to 127. *Built:* E3S's `split` refuses a read before H, TRAINED_ON; the run's facts hold the one update at E and the last window judged at E. Its control: a record moved to H - 1 is TRAINED_ON, and an update named after E gives two reasons.
3. Each model has its own threshold at pfa 0.01; a comparison at an equal threshold is refused. *Built:* E1's recount, `compare_at_equal_rate`, before the judge. Its control: the named model at the matched filter's threshold is UNEQUAL_FALSE_ALARM_RATE.
4. A rate below the floor is labelled. *Built:* `not_as_stated` holds the part's label to E1's for its m.
5. The reported model is the named one at every station: the learner at `order.json`'s order, made at E and committed at c by the learner's run, its set held to the probe and to the part. *Built:* `not_as_stated` holds the plan, the order, the named model, the definition's hash, the injection set's, every model's set to its blob hash, the run's facts, the training replay (0 records differ), the probe (rank 64, exact, the named set) and each judge's counts, cost, reading, seed and sizes. v1.0's set is held to E3S's committed coefficients, and v1.0's and the matched filter's counts to E3S's own. `holds` refuses a run that raised a flag. `report` refuses, NOT_THE_NAMED_MODEL, a station left out, v1.0 reported in the named model's place, and a part whose named run is not the plan's at its order, naming the run's reasons.
6. *(new)* Every recording read is the committed one: each payload's SHA-256 is `blocks.json`'s, for the training blocks, the gap and the held-out blocks alike. *Built:* the experiment's reader replays each recording by the model's source and refuses it, RECORDING_SET with the file named, before any of its frames is handed on, unless its payload's SHA-256 and its frames are the cut's listing's (`tests/test_e3w_experiment.py`, on recordings it makes; the full run reads E3's recordings in place).
7. *(new)* The order is fixed before the run from the training stretch alone, `order.json` committed with its sum. *Built:*
   - `committed_order` reads a station's order from `vectors/e3w/order.json` and refuses, ORDER_SET, a missing file, a missing station, and an order that is not an int of the candidates (True and 1.0 among them, which equal 1). Its control plants seven such faults, each ORDER_SET; a committed order of 1 reads 1.
   - `order_file_reasons` holds an order file to be the step's under this definition: each station of the rule, its two candidates' counts integers, its order the rule's choice on those counts, its recordings training blocks 96 to 127 and 64 to 95 by the cut's listing and `blocks.json`. The gate holds the committed file so. Its control plants six faults, each refused by one reason: the other candidate as the order, a block short, a station left out, another definition, a count written as a float, a count missing.
   - **The full run holds both before it opens a recording** (`full_part`): the station's order by `committed_order`, then the file by `order_file_reasons`, ORDER_SET otherwise. Its control replaces the run's reader by one that fails if called, and plants four order files: none, HDH's order the other candidate, HDH at order 3, another definition's. Each is ORDER_SET and no recording is opened; with the committed file the run reaches its reader.
   - What it cannot see: whether the counts are the recordings' (the step made again is the check for that); the file's sum, which `vectors/e3w/SHA256SUMS` and the gate hold, and the full run does not.
8. *(new)* The prediction is committed before the run, with its script, which imports nothing of `model/`, `learn/` or `stats/`. *Built:* `tests/test_e3w_prediction.py`, `rule_8_reasons`: the script's imports, and `prediction.json`'s `script_sha256` the script's own sum. Its control plants seven imports and refuses each, and holds copies of the script: as committed, no reason; one more line, one; importing the model, two; another prediction's sum, one.

Every rule is built. The tests of rules 2 to 5 run on the short form's part, made once a session (about 50 s with LRN-W's model; MEASURED in E3W's scratch copy, 07:03).

## The short form, in the gate

Ruled (A7): E3S's short plan with the learner's run at its scale and **the noise coloured by E2K's law** (`model/colour.py`, two poles), the order 2, the law's own. Its particulars (`vectors/e3w/rule.json`, "short"; DECISION, E3W's, 06:35):
- **the blocks:** 16,384 frames each; 64 calibration, 32 training, 128 held-out. The learner's run is training blocks 0 to 31 (E = 524,288), calibration block 63 as the gap (c = 532,480, H = 540,672), then the held-out blocks to L = 2,637,824; n 8,192, m 24,576;
- **the noise:** `model.colour.Drift` at E2K's law (734, -361, 400, 167,943, 1,000) and start (19,497 / 50), white 1,477 before the change at frame 1, seed 2026121040. That seed's stream is 7.8e17 words of the generator from the nearest of the 31 seeds named before it, against E3S's floor of 2^57 (COMPUTED, `tests/test_e3w_experiment.py`);
- **the amplitude:** E3S's rule on the short form's own calibration blocks, **118,120 / 65,536** (H 1,748), committed in `vectors/e3w/injection_sets.json` and worked again in the gate;
- **its seeds:** 2026121014 against the matched filter, 2026121024 against v1.0, 2026121034 for the carry (see "The seeds" below).

**Its known answer is the statistics'** (`stats.coloured.figure`, worked at 06:35 before any run; held at nine digits): at this amplitude in this colour **the matched filter's d is 2.35147541, P_D 0.510; the whitened filter's 3.61748687, P_D 0.902.** E2K's first-order formula for a learner's error at 4,096 windows a label (COMPUTED, an ESTIMATE of what a learner reaches): v1.0's learner d 2.345, P_D 0.508; a learner that whitens by the law known exactly, d 3.613, P_D 0.901. So the named model at order 2 is expected to reach the whitened filter and to be AHEAD of the matched filter and of v1.0, and v1.0 to REACH the matched filter.

**What the run gives** (MEASURED with LRN-W's model; `test_gate_statistics__e3w_the_short_form_whitens_in_e2ks_colour_and_v1_reaches_the_matched_filter`):

| model | found of 8,192 | P_D | the statistics' figure, `check_whitened` |
|---|---|---|---|
| the matched filter | 4,229 | 0.5162 | inside d_matched's, z 0.55 |
| v1.0's learner | 4,297 | 0.5245 | inside d_matched's, z 1.31 |
| **the named model, order 2** | **7,387** | **0.9017** | inside d_whitened's: 0.90173 against 0.90173, z 0.00006 |

- **The comparisons:** named against matched -0.3855, se 0.0118, AHEAD; named against v1.0 -0.3772, se 0.0108, AHEAD; v1.0 against matched -0.0083, se 0.0044, REACHES.
- **The learned law** is (30,696,628, -15,056,422) / 2^24 = (1.8297, -0.8974), against the colour's (1.835, -0.903).
- **Each run is the plan's:** one update [524,288, 4,096 pairs a label, made], the training replay 0 records differing, the probe rank 64, exact, the named set.

The colour's 3,670,016 frames took 11.4 s (MEASURED, 06:35).

## The seeds

Ruled (DECISION, the lead's ruling of 06:14; `vectors/e3w/rule.json`): three bases, 2026121010 against the matched filter, 2026121020 against v1.0 and 2026121030 for the carry, each + the station's index (MPP 0 to SRN 3), + 4 for the short form; the prediction's 20261210; the short form's noise, 2026121040.
- **A part draws on these:** one seed against the matched filter, which every comparison against it takes (the named model's, v1.0's and the curve's rows); one against v1.0; and six carries, the carry's seed + 0, 1 or 2 by model (matched, v1.0, named), + 4 by halves. So E3W draws 21 seeds: 2026121010 to 14, 2026121020 to 24, and 2026121030 to 40.
- **Derived seeds are shared.** The carry's bases rise by one a station, so one derived seed can be several parts' carries. 2026121034 is MPP's matched-by-halves, HDH's named-alternate, SRN's v1-alternate and the short form's matched-alternate; every seed from 2026121031 to 2026121039 is two to four parts' (COMPUTED, `tests/test_e3w_experiment.py`).
- **That is harmless, and held so.** A seed two parts share is numpy's generator on two stations' own blocks: the same block positions drawn in each, and no figure joins two stations. The one seed shared inside a part is the short form's named-by-halves carry, 2026121040, which is also its noise's seed. The generators differ there: the noise is the model's, the carry numpy's. `test_e3w_experiment_every_seed_a_part_draws_is_e3ws_and_a_shared_one_draws_other_blocks_or_another_generator` holds both cases, and fails on any other share inside a part. VE3W found the shares and judged them harmless; the seeds are not changed, since `rule.json` is committed before the run.
- **No other file under the guard's nine tops holds any of the 22** (the 21 and the prediction's), but the one exemption of limit 9 (`tests/test_e3w_prediction.py`, `ALL_SEEDS` and `SEED_TOPS`: tests, vectors, hw, model, learn, stats, host, docs and tools). The guard does not read `rtl/`, where one bench holds 2026121020 and is not moved (limit 10).
  *Restated after the lead's full runs (2026-12-14):* the run's four parts, committed under `docs/studies/e3w/` with [E3W-software.md](../studies/E3W-software.md), hold the seeds their judge drew, and the guard found them as holders. `docs/studies/e3w/` was added to the guard's own files (`OWN` in `tests/test_e3w_prediction.py`), with a comment saying why; the guard is otherwise unchanged.

## The controls

Each names the fault it plants; what each prints is recorded here at the build.

| control | fault planted | refused as | state |
|---|---|---|---|
| C1 | a training block's file carrying another committed block's payload | its payload hash against `blocks.json`, the file named | **built:** RECORDING_SET, the file named, no frame of it handed on (`tests/test_e3w_experiment.py`) |
| C2 | the training stretch one block short | NOT_THE_NAMED_MODEL: 15,872 pairs, not 16,384 | **built, on the short form:** the update named a block early holds 3,968 pairs a label, not 4,096; the run gives exactly two reasons, its outcomes and its updates not the plan's; each is carried into the part's NOT AS STATED; and `report` refuses the part, NOT_THE_NAMED_MODEL, naming its station and both reasons |
| C3 | a recording with one sample changed: (a) header hash as it was, (b) made again, (c) on the card, s-changed | (a) REPLAY_HASH; (b) `blocks.json`'s hash; (c) the first differing record, SEEN | **(a) and (b) built:** REPLAY_HASH by the model's parse, and RECORDING_SET; a recording one frame short, RECORDING_SET. **(c) built on the stand-in** (`tests/test_e3w_card.py`): s-changed's records replaced by s-matched's, NOT SEEN ([docs/host/e3w.md](../host/e3w.md)) |
| C4 | a piece cut off its bound, each condition alone | PIECE_CUT, PIECE_LENGTH, PIECE_SET by name | **built:** 25 plants in `tests/test_e3w_cut.py`, each check of the cut alone, each refused by its name and held to its reason: a gap and a repeat in a replay list, both PIECE_SET, each name the recording and the two frames |
| C5 | a named model changed after its hash: a coefficient, `order.json`'s order, the prediction | NOT_THE_NAMED_MODEL; the sums check; the full run's refusal | **built:** in a part after its run, a coefficient of the named set moved gives 2 reasons, and another order reported gives 1; `order.json` without the station, or naming order 0, 3, "2", true or 1.0, is ORDER_SET, and the full run refuses an order file not the step's before it opens a recording (rule 7's control); the prediction's script is held by its sum in `prediction.json` (rule 8's control plants a script with one more line), and both files by `vectors/e3w/SHA256SUMS` |
| C6 | the order step handed a held-out block | TRAINED_ON | **built:** a held-out block, held-out block 100 (numbered inside 64 to 127, so only the role test refuses it), training block 63, the gap's calibration block, and training block 128 (made for the plant, since E3S has none above 127, so only the upper bound refuses it), each TRAINED_ON with the block named; orders 0 and 3 offered to the rule, each NOT_THE_NAMED_MODEL |
| C7 | an update named after H | rule 2's refusal | **built:** an update named after E: the run's updates and its last window judged are not the plan's (two reasons); a read moved to H - 1, TRAINED_ON |
| C8 | a comparison at an equal threshold | rule 3's refusal | **built:** UNEQUAL_FALSE_ALARM_RATE |
| C9 | the probe: 63 records; a score moved; the set moved | rank 63; not exact; the moved set | **built:** 63 records rank 63 and solve no set; one score moved by one is not exact; v1.0's set's records solve to v1.0's set and not to the named one |
| C10 | one record of a card run moved by one | DIFFERENT at that record, its field and values | waits |
| C11 | `predict.py` importing what it predicts | the import test | **built:** seven planted imports, each refused; and copies of the script: as committed, 0 reasons; one more line, 1 (its sum); importing the model, 2; another prediction's sum, 1 |
| C12 | order 0's set with one tap moved | its hold against E3S's coefficients | **built:** HDH's committed part with one tap of v1.0's set moved: "v1.0's set is not E3S's named set"; one of v1.0's counts moved: "v1.0 and the matched filter do not count E3S's own found" |
| C13 | a part changed after its run in one field | NOT AS STATED | **built** (rules 4, 5 and 7's control), each by its count of reasons: the gap's block not the listing's (training block 0's hash in its place), the last held-out recording not read, a judge's count moved, the probe on 63 records, a counted rate labelled an extrapolation, the training replay one record differing, a reading not its cost and se's, another injection set, another definition, the judge's seed moved, another order: 1 each; a coefficient moved: 2; a flag raised in the named run: 0 reasons, and `holds` refuses it |

*Restated by the lead at round 10's close:* C10's "waits" was for the card. **The card form has run** (W15), and no fault was planted on the card's own records, which are not committed. C10 stands as built on the stand-in, record 4,000 of s-matched's records with its score + 1, DIFFERENT at that record ([the host's side](../host/e3w.md), section 5, "The judge's lines").

## The full run, which is the lead's

    python tests/test_e3w_experiment.py --order <S> --data <recordings>
    python tests/test_e3w_experiment.py --full <S> --data <recordings> --out <part>
    python tests/test_e3w_experiment.py --judge <the four parts>

The order step first (it has run; `order.json` is committed), then a part a station, then the judge. `--full` reads the station's order from `order.json` and holds the file to be the step's, and refuses either, ORDER_SET, before any recording is opened (rule 7).

**Its time, an EXTRAPOLATION of about 5 to 6 minutes a station,** 20 to 25 one after another:
- two learner runs over [0, H), about 1 minute, at 79,674 frames a second (MEASURED, 06:50);
- the judge, about 214 s of a part's 17 model reads, 17 comparisons and 3 carries. One read took 1.0 s, one comparison with its joins 10.2 s and one carry 7.8 s, on synthetic reads of HDH's sizes with no recording opened (MEASURED, 07:08; `e3w_judge_cost.py` in the round's scratch);
- the replay of 433 recordings and E3S's 128 training blocks.

`E3W-software.md` is written by E3W after the lead's run, on his word (A10).

*Restated after the lead's full runs (2026-12-14):* **the run took 20 minutes 39 seconds,** 12:36:44 to 12:57:23: MPP 5 min 26 s, CDM 5 min 14 s, HDH 4 min 57 s and SRN 5 min 01 s, one after another, and the judge 1 second. It ran beside E1W's and E2W's full runs on a desktop another project's compiles shared, so no timing is claimed beyond that load. Parcel E3W's agent had gone by then, so [E3W-software.md](../studies/E3W-software.md) was written by an agent of the lead's, on Logan's word that day, "Yes record them".

## Limits

1. **The held-out stretch's noise.** The prediction opened no held-out recording. CDM's held-out stretch holds something its training does not, so the CDM forecast is weak.
2. **The forecast is first-order and Gaussian, with an anchor,** E3S's held-out result. On E3S's 16 figures for v1.0 it was close at HDH (4 of 4, within 0.021) and SRN (3 of 4, within 0.004), blind at MPP, and wrong by 0.5 or more at CDM (2 of 4).
3. **The se is the training stretch's,** 14 times too small at CDM for E3S's pair.
4. **The prediction's sets are floats approximating the ruled learner.** Its F = 24, its one rounding, its refusals and its widths are not modelled. The full run is what measures.
5. **Above order 2 the prediction tried orders 3, 4, 6, 8, 12 and 16 only,** for the record; the ruling builds 1 and 2.
6. **One amplitude a station,** so MPP is blind; and the days are not exchangeable (E3S's limit 3).
7. **On the card, bit identity only.** The card's readings are the software's, read again.
8. **The learner's run is not E3S's continuous stream at A:** calibration block 15 sits in the gap. No held-out read sees it.
9. **Seed 2026121010 is used twice in the tree, by different generators.**
   - In E3W it is the against_matched seed at MPP. It feeds numpy's PCG64, which resamples MPP's held-out blocks (`stats/empirical.py`).
   - In `vectors/lrn-w/cases.json` it is named in a hand-worked vector's "worked" text. LRN-W's script drew that vector's channels 1 and 2 with Python's Mersenne Twister, `random.Random(2026121010)` (its `make_vector.py`, line 247, in the round's scratch, READ).

   They share no generator, frame, read or index, and nothing E3W measures reads that vector. The lead ruled the reuse harmless on 2026-12-10. `tests/test_e3w_prediction.py` exempts exactly that file and that seed, and only where every occurrence of the seed is inside that text. Any other holder of any E3W seed still fails, and a control plants three such holders.
   *Restated after the lead's full runs (2026-12-14):* E3W's own files are not holders, and since the run's record they include `docs/studies/e3w/`, its four parts ("The seeds").
10. **E3W's derived seeds are shared between parts** (2026121031 to 2026121039, two to four parts each), and the short form's noise seed is its named model's carry by halves ("The seeds"). Each share draws other blocks or another generator, and the gate holds that no share does neither. What it cannot see: a figure that one day joins two stations' resamples, which the shared draws would then correlate.
    - **One holder outside the guard: `rtl/tb/bench_rtlw_rtle.py`'s `SEED = 2026121020`**, MPP's against_v1 (RTL-W's bench, READ at `a59d222`). Its streams draw Python's Mersenne Twister, `random.Random`, at SEED + 10, 90, 100, 110, 120, 130 and 1020, each + the profile's channels. At SEED + 10 that is 2026121031 in s16x1 and 2026121033 in s24x3, two of E3W's carries, which are numpy's.
    - **It is not moved** (the lead's ruling of 2026-12-11 05:22), for three reasons. A move changes every case the bench draws. Its line 131 records a seed the model refuses under s24x3: at SEED + 20 + the channels, the model refuses the law of order 2 on that run's one window, WHITEN_LAW, so that stream draws at SEED + 1020 + the channels. A new seed would therefore be a new bench to read, not a rename. And the guard does not scan `rtl/`, while the bench trains nothing and selects nothing from E3W's stretch: its streams are its own noise on `learn_small`, held against `model.learner.Learner`.
    - The merge of E3W's part 1 into r10 found the same number in `tests/test_rtlw_solve.py`, under the guard's tops: there the lead moved it to 2026121090 (`78c4599`).

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| W1 | the committed table: MPP 2, 0.0125; CDM 1, 0.7017; HDH 1, 0.1355, SHORT of the matched filter; SRN 1, 0.1369 | ESTIMATE | `python vectors/e3w/predict.py --data <recordings> --check`; `vectors/e3w/prediction.json` | the full run's readings, which the page prints beside it |
| W2 | v1.0's set from the last 32 training blocks, in integers, equals E3S's committed part at all four stations | COMPUTED | `prediction.json`, `v1_named_equals_e3s_part` | a station whose integer remake differs from `docs/studies/e3/run/e3-<S>.json` |
| W3 | E3S's held-out figures: matched 0.01303, 0.66406, 0.41327, 0.15373; v1.0 0.01303, 0.72877, 0.11216, 0.15412 (MPP, CDM, HDH, SRN) | READ | [judge-output.txt](../studies/e3/run/judge-output.txt) | another figure in that file |
| W4 | the forecast method fails at CDM: 0.546 and 0.649 forecast where E3S measured 0.023 and 0.042; close at HDH (within 0.021) and at SRN from 8 blocks (within 0.004) | COMPUTED | `prediction.json`, `method_check_v1`, held to E3S's judge output by `tests/test_e3w_prediction.py` | a forecast within 0.1 of each at CDM |
| W5 | the learner's piece is 7,864,320 frames, 30,603 under one segment's 7,894,923 beside its replay | COMPUTED | `tests/test_e3w_cut.py` | a run of the cut that gives another size |
| W6 | the card day's /data need, 8,016,032,920 bytes: the 5 GB floor and 5/4 of the kept records, the largest removed, the traces (48 at E0C's 15 MB, the ESTIMATE) and the recordings; the arithmetic held to the byte | ESTIMATE | `hw/e3w/cut.py`, `sizes`; `tests/test_e3w_cut.py` | the box's own `df` before and after the day |
| W7 | the order rule's candidates 1 and 2, the gap block 15, 32 named blocks, 48 card runs, the seeds | DECISION | the lead's ruling of 2026-12-10 06:14; `vectors/e3w/rule.json` | another ruling |
| W8 | the order step's counts are the prediction's `found_64_95` at every station, and both choose MPP 2, CDM 1, HDH 1, SRN 1 | COMPUTED | `test_e3w_prediction_the_order_step_counted_what_the_prediction_had` | a station whose counts differ |
| W9 | the order was made by the model's code that r10 holds: from LRN-W's `b8a4f2c` to its READY `a309ad2`, `model/` changes in a docstring only | READ | `git diff b8a4f2c a309ad2 -- model`; the lead's ledger, 12:03 (`b8a4f2c..c4b1057`) | a code line of `model/` in that diff |
| W10 | E3W draws 21 seeds; each one two parts share draws other blocks, and the one shared inside a part (2026121040) draws another generator | COMPUTED | `test_e3w_experiment_every_seed_a_part_draws_is_e3ws_and_a_shared_one_draws_other_blocks_or_another_generator` | a share inside one part by one generator |
| W11 | `predict.py` ran on 2026-12-10 from 06:20:30 to 06:20:37 | MEASURED | the ledger's entry headed 06:29 (its time 06:28) | another time in the run's output |
| W12 | the prediction was committed as `98e4609` at 06:29:08, before any run of the experiment | READ | `git log -- vectors/e3w/prediction.json` | another commit time |
| W13 | `rtl/tb/bench_rtlw_rtle.py` holds `SEED = 2026121020` and draws Python's `random.Random` at SEED + 10 + the channels, 2026121031 in s16x1 and 2026121033 in s24x3; the seed guard's tops leave out `rtl/` | READ | `rtl/tb/bench_rtlw_rtle.py`, lines 51, 112 and 131 to 133; `tests/test_e3w_prediction.py`, `SEED_TOPS` | another seed in that bench, or `rtl` among the tops |
| W14 | the bench's seed is not moved | DECISION | the lead's ruling of 2026-12-11 05:22 | another ruling |
| W15 | *The lead's, round 10's close.* E3W's full form on the card, 2026-12-15, D11, on `img-v11a` (d12f8e5, s16x1, DATA_CLK 100 MHz), 09:32:14 to 09:49:58: 48 runs IDENTICAL, 8 probes the model's named set at all 64 taps, each station's part the software part's key for key, the judge's 115 lines the software's byte for byte, `== E3W VERDICT full: PASS`. No fault was planted on the card's records | READ | [CARD-v11.md](../studies/CARD-v11.md), D11 and RV14; the round's ledger, `lead.md`, 2026-12-15 09:52 and 11:18 | the record with another line |
