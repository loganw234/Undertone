# Stage E3 for the learner that whitens, in software: the full run of E3W on real seismic noise

The design D0, section 8, stage E3: "a recorded stream. Real noise from HBM, with injections. Seismic archives are the candidate." [E3-software.md](E3-software.md) is that stage for v1.0's learner, on recorded noise of four SCSN stations: it reached the matched filter at MPP, CDM and SRN, and fell far short at HDH, where its set carries the long-period noise `e0` rejects. **This page is the same stage for round 10's learner that whitens** ([lrn-w.md](../model/lrn-w.md)), against two models: `e0`'s matched filter, and v1.0's learner, which is the same learner at order 0. Everything but the learner and its run is E3's ([e3w.md](../model/e3w.md), "What E3W keeps of E3S, unchanged"): the stations, the recordings, the amplitudes, the injection sets, the layout, the held-out stretch and the judge, `stats/empirical.py`, which resamples under E3W's own seeds. Each station's order was chosen from its training stretch alone, before any full run: **MPP 2, CDM 1, HDH 1, SRN 1** (`vectors/e3w/order.json`). It is a try, recorded whatever it finds (the round's plan, question 5 and W4). **No fabric is in it, and nothing here is evidence about fabric or about the card.**

The experiment, its order rule, its prediction and its judge are parcel E3W's: [e3w.md](../model/e3w.md) and `tests/test_e3w_experiment.py`. Each was fixed before the run:
- the design, ruled by the lead on 2026-12-10 at 06:14, A1 to A10;
- the prediction, its script and its rule, committed in `98e4609` at 06:29:08 that day;
- the order, made by the order step from training blocks 64 to 127 alone and committed in `05a27f4` at 10:51:05;
- the reported model named: at each station, the learner at the committed order, made at E and committed at E + 8,192.

The run is the lead's, on 2026-12-14, by the round's plan (wave 3). This page is the record of the run, written on Logan's word that day, "Yes record them".

## The result

**The experiment held at every station.** The judge's verdict line: `== E3W SOFTWARE: the experiment held at every station`. Its readings for the model named before the run, against the matched filter: **MPP REACHES, CDM AHEAD, HDH SHORT, SRN SHORT.**

On 102,400 held-out injections of `e0` at each station, each model at its own threshold, which gives it exactly 3,072 of the same 307,200 held-out signal-free scores (a false-alarm rate of 0.01):

| station | order | amplitude, of 65,536 | matched filter: found, efficiency | v1.0: found, efficiency | **named: found, efficiency** | named against matched: cost, se, z | reading at 4 se | predicted: forecast, cost, se, reading |
|---|---|---|---|---|---|---|---|---|
| CI.MPP | 2 | 3,569 | 1,334, 0.01303 | 1,334, 0.01303 | 1,342, 0.01311 | -0.00008, 0.00026, -0.30 | REACHES | 0.0125, +0.0005, 0.0057, REACHES (blind) |
| CI.CDM | 1 | 3,101 | 68,000, 0.66406 | 74,626, 0.72877 | 82,845, 0.80903 | -0.14497, 0.02110, -6.87 | **AHEAD** | 0.7017, -0.0377, 0.0508, REACHES |
| CI.HDH | 1 | 932 | 42,319, 0.41327 | 11,485, 0.11216 | 8,933, 0.08724 | +0.32604, 0.02254, +14.47 | **SHORT** | 0.1355, +0.2778, 0.0284, SHORT |
| CI.SRN | 1 | 7,465 | 15,742, 0.15373 | 15,782, 0.15412 | 10,031, 0.09796 | +0.05577, 0.00705, +7.91 | **SHORT** | 0.1369, +0.0169, 0.0069, REACHES |

The cost is the matched filter's efficiency less the named model's, on the same injections; its standard error is by resampling whole blocks, and z is the cost over it, from the part's own values. The amplitudes are E3's (`vectors/e3s/injection_sets.json`). The forecasts are the prediction's committed table, ESTIMATEs (e3w.md, "The prediction").

**Against v1.0's learner,** on the same injections:

| station | named against v1.0: cost, se | reading | predicted: cost, se, reading |
|---|---|---|---|
| MPP | -0.00008, 0.00026 | REACHES | +0.0001, 0.0061, REACHES |
| CDM | -0.08026, 0.03769 | REACHES | -0.0517, 0.0508, REACHES |
| HDH | +0.02492, 0.01293 | REACHES | -0.0161, 0.0054, REACHES |
| SRN | +0.05616, 0.00711 | **SHORT** | +0.0168, 0.0068, REACHES |

**Two stations are as predicted, one is better and one is worse:**
- **MPP: blind, as predicted.** All three models find 1,334 to 1,342 of 102,400, about the false-alarm rate. At MPP's amplitude the pulse is not seen by any of them (E3's limit 2), so **a REACHES here is a reading of three blind detectors.**
- **CDM: AHEAD, where REACHES was predicted.** The named model finds 0.809 where the matched filter finds 0.664, 6.87 standard errors ahead, and 4.45 of the larger standard error on joins of four blocks. The forecast was 0.7017, so the run is 0.107 above it. The prediction's method was wrong at CDM before the run, by 0.5 or more on two of E3's figures for v1.0 (e3w.md, W4), so its CDM forecast was weak. Against v1.0 the named model is 0.080 ahead, 2.13 se, which reads REACHES. **What it does not say:** the threshold by halves does not carry at CDM, for the matched filter and for the named model, so the level moves across the held-out stretch (below). The reading is of these 400 blocks.
- **HDH: SHORT, as predicted.** The named model finds 0.087 where the matched filter finds 0.413, 14.47 standard errors short, and 10.12 on joins of four blocks. The forecast was 0.1355, so the reading is the predicted one and the figure is 0.048 below it. Against v1.0, the prediction put the named model 0.0161 ahead. It is 0.025 behind (8,933 against 11,485), 1.93 se, which reads REACHES. So whitening at order 1 does not close HDH, and on this run it finds fewer than v1.0's learner, by less than 4 se. That is the direction [lrn-w.md](../model/lrn-w.md)'s limit 9 names, where the learner's own error, carried through the law, can cost more than the whitening gains; this run does not measure that cause.
- **SRN: SHORT, where REACHES was predicted, the page's least sure reading.** The named model finds 0.098 where the matched filter finds 0.154, 7.91 standard errors short, and 5.27 on joins of four blocks. The forecast was 0.1369 and a cost of +0.0169. The prediction's other basis, training blocks 64 to 95, gave +0.042, SHORT at 6 se (e3w.md); the run's +0.05577 is nearer that. **It is SHORT against v1.0 too,** +0.05616, z +7.89, where v1.0 reaches the matched filter (-0.00039).

**So, on this noise, at these four stations:** the learner that whitens, at the order chosen from the training stretch, finds more than the matched filter at one station (CDM), falls short at two (HDH, SRN), and is blind with both other models at the fourth (MPP). Against v1.0's learner it falls short at SRN and is within 4 se at the other three. **At the ruled bound, `order_max` = 2, this learner does not reach the matched filter on real noise in general: at HDH and SRN it does not.**

## What else the judge printed

**Beyond the bound,** reported and judged by nothing: sets at orders 3, 4, 6 and 8, made by `model.whiten` on the named blocks' sums and read as the named model is. The definition's `order_max` is 2, so the fabric holds none of them. Found of 102,400, with the reading against the matched filter and the prediction's forecast:

| station | order 3 | order 4 | order 6 | order 8 |
|---|---|---|---|---|
| MPP | 1,360 REACHES (0.0128) | 1,346 REACHES (0.0128) | 1,352 REACHES (0.0129) | 1,331 REACHES (0.0126) |
| CDM | 80,893 AHEAD (0.7012) | 81,320 AHEAD (0.7026) | 82,008 AHEAD (0.7081) | 78,410 AHEAD (0.7029) |
| HDH | 25,535 SHORT (0.3877) | 45,063 REACHES (0.4790) | 54,728 AHEAD (0.5264) | 59,494 AHEAD (0.5500) |
| SRN | 11,041 SHORT (0.1414) | 11,496 SHORT (0.1427) | 11,926 SHORT (0.1439) | 14,374 SHORT (0.1493) |

- **At HDH a law of order 4 reaches the matched filter, and orders 6 and 8 pass it:** 0.44007, 0.53445 and 0.58100 against 0.41327; order 3 finds 0.24937. The prediction forecast 0.3877, 0.4790, 0.5264 and 0.5500 at orders 3, 4, 6 and 8: order 3 is 0.138 below its forecast, and orders 4 to 8 are within 0.039 of theirs. That is software, at orders the definition does not hold. It says nothing of the fabric.
- **At SRN every order tried is SHORT,** order 8 the nearest at 0.14037 against 0.15373. The prediction had each above 0.14.

**The curve,** reported and not judged: the learner at orders 0, 1 and 2, trained on the last 2, 8, 32 and 128 training blocks. Found of 102,400, with the reading against the matched filter:

| station | order | 2 blocks | 8 blocks | 32 blocks | 128 blocks |
|---|---|---|---|---|---|
| MPP | 0 (v1.0) | 1,342 REACHES | 1,344 REACHES | 1,334, v1.0's | 1,348 REACHES |
| | 1 | 1,333 REACHES | 1,328 REACHES | 1,331 REACHES | 1,331 REACHES |
| | 2 | 1,336 REACHES | 1,342 REACHES | 1,342, named | 1,326 REACHES |
| CDM | 0 (v1.0) | 47,370 REACHES | 2,364 SHORT | 74,626, v1.0's | 4,253 SHORT |
| | 1 | 82,950 AHEAD | 82,870 AHEAD | 82,845, named | 83,022 AHEAD |
| | 2 | 82,905 AHEAD | 83,551 AHEAD | 83,646 AHEAD | 83,998 AHEAD |
| HDH | 0 (v1.0) | 1,421 SHORT | 2,651 SHORT | 11,485, v1.0's | 19,270 SHORT |
| | 1 | 1,682 SHORT | 4,703 SHORT | 8,933, named | 12,192 SHORT |
| | 2 | 1,376 SHORT | 2,453 SHORT | 3,237 SHORT | 13,148 SHORT |
| SRN | 0 (v1.0) | 8,154 SHORT | 15,415 REACHES | 15,782, v1.0's | 15,876 REACHES |
| | 1 | 7,208 SHORT | 8,804 SHORT | 10,031, named | 10,256 SHORT |
| | 2 | 4,887 SHORT | 6,869 SHORT | 9,394 SHORT | 8,343 SHORT |

- **At CDM the whitening learner's figure hardly moves with the stretch it was trained on:** 82,845 to 83,998 at every size and both orders, where v1.0's moves from 2,364 to 74,626, E3's factor of 31.6 ([E3-software.md](E3-software.md), H12). That is what is measured; nothing here says why.
- **At HDH a longer training stretch does not close the gap at order 1 or 2,** as the prediction said: at 128 blocks, 12,192 and 13,148 (0.11906 and 0.12840), against the forecasts 0.205 and 0.212 and v1.0's 19,270. In software, at the ruled bound, four times the named training stretch does not reach the matched filter at HDH. lrn-w.md's limit 9 forecast orders 1 and 2 at 0.136 and 0.068 against v1.0's 0.112; the run gives 0.08724 (order 1, the named model) and 0.03161 (order 2, 32 blocks) against 0.11216.
- **At SRN orders 1 and 2 are SHORT at every size,** where v1.0's reaches the matched filter from 8 blocks on.

**The threshold's carry,** each model's threshold taken from one set of held-out blocks and counted on another:
- interleaved blocks (alternate): CARRIES at every station for every model, which `holds` requires;
- the two halves of the held-out stretch, in time: DOES NOT CARRY at MPP for all three models, at CDM for the matched filter and the named model, and at HDH for v1.0; it carries for the rest, and at SRN for all three. For the matched filter and v1.0 those are E3's readings again. The carry in the verdict is between interleaved blocks; the carry by halves in time is reported beside it and not in the verdict (e3s.md, limit 17). Where it does not carry, a threshold's level moves across the stretch.

**The threshold's own error, two ways.** The named model against the matched filter, on joins of four blocks against single blocks: MPP 0.00028 against 0.00026, CDM 0.03256 against 0.02110, HDH 0.03222 against 0.02254, SRN 0.01058 against 0.00705. Each reading stands under the larger error: CDM -4.45, HDH +10.12, SRN +5.27.

**The named runs' laws:** MPP at order 2, (9,412,980, 7,351,796) / 2^24 = (0.56106, 0.43820); at order 1, CDM 0.99822, HDH 0.99855 and SRN 0.99380. Each is the learner's from its 16,384 truth records a label, and each weight is 1.

**The instruments at every station:** no flag; every read of every model exact against the statistics' own filter; the model's core equal to the statistics' on the first trials; the comparisons made, none refused. In each learner run, v1.0's and the named, the probe's 57,344 records have rank 64, and the set solved from their scores is exact and is the run's set. v1.0's set is E3S's committed set, and v1.0's and the matched filter's counts are E3's own, at every station.

**v1.0 against the matched filter** gives E3's costs again, +0.00000, -0.06471, +0.30111 and -0.00039, and E3's readings, REACHES, REACHES, SHORT and REACHES. Its standard errors, 0.00010, 0.05265, 0.02719 and 0.00164, are not E3's (0.00010, 0.05079, 0.02718 and 0.00172): E3W resamples with its own seeds (`vectors/e3w/rule.json`), not E3S's.

The judge's whole output is [e3w/judge-output.txt](e3w/judge-output.txt), and the four parts it read are beside it.

## How it was run

- **The commands,** from E3W's page and the lead's script `run_full.sh` in the round's folder: `python tests/test_e3w_experiment.py --full S --data <E3's recordings> --out e3w-S-part.json` for S each of MPP, CDM, HDH and SRN, a process a station, one after another; then `python tests/test_e3w_experiment.py --judge e3w-MPP-part.json e3w-CDM-part.json e3w-HDH-part.json e3w-SRN-part.json`.
- **The tree:** a detached worktree at r10's `4f2a80f9623e78bcae7bb00326050add5d15af1c`, its status empty when the run began (`status.txt`) and after it (the lead's ledger, 12:58), under round 10's definition, 2f704b5f.... Python 3.12.15, with `PYTHONDONTWRITEBYTECODE=1`. Each `--full` read the station's order from `order.json` and held the file to be the order step's before it opened a recording (rule 7).
- **The run:** 12:36:44 to 12:57:23 on 2026-12-14, 20 minutes 39 seconds.
  - MPP took 5 min 26 s, CDM 5 min 14 s, HDH 4 min 57 s and SRN 5 min 01 s, against e3w.md's EXTRAPOLATION of 5 to 6 minutes a station. The judge took 1 second.
  - Each part exited 0, and the judge exited 0.
  - It ran beside E1W's and E2W's full runs, one process a stage, on a desktop another project's compiles shared, under the lead's booking B1572. No timing is claimed beyond that load.
- **The recordings** were E3's, read only from the round folder that keeps them (the lead's ledger, 12:37). The experiment's reader refuses any whose payload's SHA-256 is not `vectors/e3s/blocks.json`'s before a frame of it is handed on (rule 6), and no part was refused. They are not in the tree.
- **The parts and the judge's output under `docs/studies/e3w/`** are the run's: each part byte for byte, its SHA-256 the one the run's `parts.sha256` lists; the output the judge's 115 lines of the run's log with each line end made a line feed (each ended CR LF there). The judge of this tree, run again on the committed parts, prints those lines byte for byte.
- **The parts hold the seeds their judge drew,** which are E3W's. E3W's seed guard (`tests/test_e3w_prediction.py`) found them there as holders. Its list of E3W's own files now holds `docs/studies/e3w/`, with a comment saying why.

## What stands behind it

E3W's tests hold every rule and its control on the short form, the order file and the prediction (e3w.md, "The comparison rules, as a gate" and "The controls"). Its verifier, VE3W, found 3 of 3 planted faults; E3W answered its report at `8358266`, and the lead ran its mutants again (the lead's ledger, 2026-12-10 12:03, 12:33 and 13:07). E3W's part 1 was merged into r10 at `24bf106`, its first size passing at `78c4599`. Its merge with EW, `a59d222`, passed the second size (run `20261211-052154-a59d222`). E3W's part 2 was merged at `36a9b3d`. The first size passed at `4f2a80f`, the commit the run ran at, with the round's 15 skips by name, each a card record's (run `20261211-091332-4f2a80f`; the lead's ledger, 2026-12-11 09:32). The run came after all of it.

## Which authority this rests on

**`stats/` alone** (D0, section 2): the resampled paired cost, the measured thresholds and the carry check are `stats/empirical.py`'s, which imports nothing of `model/` or `learn/`. The reference model is the detector here, so bit identity is not in question. **This is a result about sensitivity in software on recorded noise.** It is not a result about the fabric, nor about the card, nor about finding a real event: the injections are counts added to counts, with no instrument response. E3W's card form ([host/e3w.md](../host/e3w.md)) is bit identity against these parts; it has not run.

*Restated by the lead at round 10's close:* the card form has run, as D11 of v1.1's card day on 2026-12-15, on `img-v11a` (s16x1, 100 MHz): 48 runs IDENTICAL, each station's part from the card's reads these parts key for key, and the experiment's judge on the card's parts printed, byte for byte, its 115 lines on these parts, `== E3W VERDICT full: PASS` ([CARD-v11.md](CARD-v11.md); WC13). That is bit identity on one card. The readings MPP REACHES, CDM AHEAD, HDH SHORT and SRN SHORT stay this page's software result: the card gave them again and added nothing to them.

## Limits

Each of E3's limits ([E3-software.md](E3-software.md)) and of [e3w.md](../model/e3w.md)'s holds for this record. Among them:
1. **One amplitude a station, set on three hours of one Sunday afternoon.** At MPP it leaves every detector blind.
2. **The days are not exchangeable,** and a threshold's level moves across the held-out stretch: the halves do not carry at MPP and CDM. Resampling whole blocks treats the blocks as if they were exchangeable. On joins of four blocks the named model's standard error against the matched filter is 1.43 to 1.54 times the single blocks' at CDM, HDH and SRN, so neighbouring blocks are not independent there.
3. **The order was chosen from training blocks 64 to 127 alone** (each candidate's set made on 96 to 127 and judged on 64 to 95), and the rule cannot see the held-out stretch. At SRN the order it chose, 1, is SHORT; so are order 2 and every order beyond the bound.
4. **One learner run a station.** Each named set is one training draw on one stretch of 32 blocks.
5. **The orders beyond the bound are software only.** The definition's `order_max` is 2; orders 3 to 8 are made by `model.whiten` for the record, and the fabric holds none of them.
6. **The prediction is first-order and Gaussian, anchored on E3's held-out result,** and was already wrong at CDM on E3's own figures (e3w.md, limits 1 to 4). Where the run differs from it, the run is the measurement.
7. **Four stations, five days, one pulse, one false-alarm rate, one profile, one learning rule at the orders the rule chose.** Another of any is another experiment.
8. **What holds this page's figures:** `tests/test_e3w_full_run.py`. It holds the five committed files to their SHA-256 and runs the tree's judge on the committed parts, requiring the committed output byte for byte. It does not run the parts again; the recordings are not in the tree.
9. **The result is of one definition.** When `spec/undertone.toml` next changes, the judge will refuse the parts for their hash, and the test then skips, by name, `E3W-RECORD-STALE`, once it has held that the hash is the judge's only reason. A control in the same file changes one comment line of the definition and requires that skip.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| WC1 | The four parts and the judge's output under `docs/studies/e3w/` are the run's: each part byte for byte, the run's `parts.sha256`; the output (0f886124...) the judge's 115 lines of `e3w.log`, each of which ended CR LF there, with LF line ends | MEASURED | `sha256sum` of the run's files and the committed files, 2026-12-14; the round's scratch `SWREC/check_run.py`; `tests/test_e3w_full_run.py` holds all five | that test |
| WC2 | Every count, cost, standard error, reading, carry, curve and beyond-the-bound figure and law of "The result" and "What else the judge printed" | READ | [e3w/judge-output.txt](e3w/judge-output.txt), line for line | that file |
| WC3 | The efficiencies, each found over 102,400; the run against the forecasts, CDM +0.107 and HDH -0.048; the joins' standard errors 1.43 to 1.54 times the single blocks' | COMPUTED | 1,342 / 102,400 = 0.01311; 82,845 / 102,400 = 0.80903; 8,933 / 102,400 = 0.08724; 10,031 / 102,400 = 0.09796; 3,237 / 102,400 = 0.03161; 0.80903 - 0.7017; 0.08724 - 0.1355; 0.03222 / 0.02254, 0.01058 / 0.00705, 0.03256 / 0.02110 | arithmetic |
| WC3a | Each z: the cost over its se, from each part's `comparisons.<name>.judge` and `judge_four_block_joins`, unrounded: MPP -0.30; CDM -6.87 (joins -4.45), against v1.0 -2.13; HDH +14.47 (joins +10.12), against v1.0 +1.93; SRN +7.91 (joins +5.27), against v1.0 +7.89 | COMPUTED | the round's scratch `SWREC/e3w_z.py`, 2026-12-14, on the committed parts | that script on those parts |
| WC3b | The amplitudes, 3,569, 3,101, 932 and 7,465 over 65,536 | READ | `vectors/e3s/injection_sets.json`; [E3-software.md](E3-software.md), H7 | that file |
| WC4 | The laws as fractions: (0.56106, 0.43820), 0.99822, 0.99855, 0.99380 | COMPUTED | the judge's laws / 2^24 | arithmetic |
| WC5 | The committed output is what the tree's judge prints for the committed parts | MEASURED | `tests/test_e3w_full_run.py`, in the gate | that test |
| WC6 | The run: 12:36:44 to 12:57:23 on 2026-12-14; MPP to 12:42:10, CDM to 12:47:24, HDH to 12:52:21, SRN to 12:57:22; at 4f2a80f under the definition 2f704b5f...; each part exit 0, the judge exit 0; the worktree's status empty | MEASURED | the run's `e3w.log`, `commit.txt` and `status.txt`, kept in the round's folder and not committed; the lead's ledger, 12:37 and 12:58 | that log |
| WC7 | The committed prediction: the table's forecasts, costs, se and readings; the forecasts beyond the bound; the curve at HDH; SRN on blocks 64 to 95, +0.042, SHORT at 6 se | ESTIMATE | [e3w.md](../model/e3w.md), "The prediction", W1; `vectors/e3w/prediction.json` | this run, which measured WC2 |
| WC8 | The prediction committed in `98e4609` at 2026-12-10 06:29:08, the order in `05a27f4` at 10:51:05, both before the run | READ | `git log` of `vectors/e3w/prediction.json` and `vectors/e3w/order.json` | another commit time |
| WC9 | E3's figures for v1.0 and the matched filter: the costs, the se and the readings | READ | [e3/run/judge-output.txt](e3/run/judge-output.txt) | that file |
| WC10 | E3W's resampling seeds are its own, not E3's: at HDH, E3W's judge drew another seed than E3's | READ | `comparisons.*.judge.seed` of [e3w/e3w-HDH-part.json](e3w/e3w-HDH-part.json) and `judge.seed` of [e3/run/e3-HDH.json](e3/run/e3-HDH.json); `vectors/e3w/rule.json` | those files |
| WC11 | The seed guard found the four parts as holders of E3W's seeds until `docs/studies/e3w/` was added to its own files | MEASURED | `tests/test_e3w_prediction.py`, `test_e3w_seeds_are_the_rulings_and_no_other_file_under_the_seed_tops_holds_them`, run 2026-12-14 with the parts in place, before and after | that test |
| WC12 | E3W's gate and merges before the run, to the first size at `4f2a80f` with 15 skips by name | READ | [e3w.md](../model/e3w.md); the lead's ledger, 2026-12-10 13:08 to 13:50 and 2026-12-11 05:59 to 09:32 | those records |
| WC13 | *The lead's, round 10's close.* E3W on the card, 2026-12-15, D11, on `img-v11a` (d12f8e5, s16x1, DATA_CLK 100 MHz), 09:32:14 to 09:49:58: 48 runs IDENTICAL, 8 probes the model's named set at all 64 taps, each station's card part the software part key for key, the experiment's judge on the card's parts printing, byte for byte, its 115 lines on the software parts, `== E3W VERDICT full: PASS` | READ | [CARD-v11.md](CARD-v11.md), D11 and RV14; [r10-records/e3w/](r10-records/e3w/) | the record with another line |
