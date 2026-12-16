# Stage E1 for the learner that whitens, in software: the full run of E1W

The design D0, section 8, stage E1: "The coefficients start blank. Labels come from the injector. *Shows:* whether the learner reaches E0's efficiency, and how many labelled windows it takes." [E1F-software.md](E1F-software.md) is that stage for v1.0's learner, the one the fabric holds. **This page is the same stage for round 10's learner that whitens** ([lrn-w.md](../model/lrn-w.md)), at order 2, on E1F's layout under new seeds: it starts blank, makes its set at an update the host names at the training's end, whitened by the law it estimates from its own label-0 windows, and commits it 8,192 frames later. The noise is white, so the law it estimates should be near zero. **What it asks** ([ew.md](../model/ew.md)): does whitening cost anything where there is no colour? **No fabric is in it, and nothing here is evidence about fabric or about the card.**

The experiment, its layout, its prediction and its judge are parcel EW's: `tests/test_ew_e1w.py`, `tests/test_ew_judge.py` and [ew.md](../model/ew.md). Each was fixed before the run:
- the design, as the lead ruled it on 2026-12-10 at 06:04;
- the seed and the injection set, E1F's set byte for byte, committed with E1W's plan and its prediction in `a626da1` at 06:10:36 that day;
- the prediction, in ew.md from `ab1089e` at 06:22:16;
- the reported model named: the learner's set at order 2 made at E and committed at E + 8,192.

The run is the lead's, on 2026-12-14, by the round's plan (wave 3). This page is the record of the run, written on Logan's word that day, "Yes record them".

## The result

**PASS: the learner that whitens reaches E0's efficiency in white noise.** The judge's verdict line: `== E1W SOFTWARE VERDICT: PASS`. V1, the instruments, HELD; V2, REACHES, HELD.

The model named before the run: the learner's set at order 2, made at 2,097,152 from 16,384 truth records a label (32,768 labelled windows) and committed at 2,105,344, epoch 1. On 100,000 held-out injections of `e0` from frame 2,113,536, each model at its own threshold, measured from 300,000 signal-free reads at a false-alarm rate of 0.01 (3,000 above it):

| | found | efficiency | against its own D8 figure | against E0's figure |
|---|---|---|---|---|
| **the learner's set at order 2, named** | 50,241 | 0.50241 | 0.4996, +0.89 se, inside | **0.5003, +0.69 se, inside** the tolerance of 0.01258 |
| v1.0's set: the same learner at order 0, a second pass over the same frames | 50,246 | 0.50246 | | |
| E0's matched filter, at its own measured threshold | 50,257 | 0.50257 | | 0.5003, +0.74 se, inside |
| E0's matched filter, at D8's own threshold | 50,165 | 0.50165 | | 0.5002 at a false-alarm rate of exactly 0.01, +0.91 se, inside |

E0's figure is D8's for the matched filter at the false-alarm rate a measured threshold gives, 3,001 / 300,001 (0.500255; the judge prints 0.5003), as in E1F's record. At exactly 0.01 it is 0.500206, the figure ew.md states.

**Against the prediction made before the run** (ew.md, "The prediction"; `tests/test_ew_e1w.py`, its docstring):
- **The named set:** predicted 0.4995 by E1F's first order. Its own D8 figure, from its deflection, is 0.4996 (d 2.3252, against the matched filter's 2.3269: a cosine of 0.99929). Its count, 0.50241, is +0.89 se above that figure. **REACHES, as predicted.**
- **The law at the commit:** (21,383, -1,004) / 2^24 = (0.001275, -0.000060). V1's bound is five predicted standard deviations of 0, |a1| < 0.0045 and |a2| < 0.0049: a1 is 1.42 of one, a2 -0.06 of one. **Near zero, as predicted.**
- **What whitening costs against order 0 on the same windows** (V3, reported and not in the verdict): the named set finds 5 fewer than v1.0's set, -0.00005, paired se 0.00007, z -0.68. **Nothing measurable, as predicted.**
  - The prediction's figure for that cost was under 1e-7 (on average -7e-8, a gain).
  - The two sets' deflections, 2.3252182 and 2.3252266, put it at 3.4e-6, about a third of one detection in 100,000. That is above the prediction's figure, and still under one detection.
  - The prediction's floats do not model the learner's integers (ew.md, limit 2). Both sets are quantised, and no figure here says which of the two moved the deflection.

Beside it, from the same run:
- **The instruments** (V1): no flag raised; every read the statistics' filter of its frames; the core equal to the matched filter on the first trials; no score other than 0 while the set was blank; the records before H the statistics' filter of their frames, 0 differing; the peak at the truth index + 63; a rate of 0.01 in 300,000 reads COUNTED.
- **The script:** ("order", 2) and the update at 2,097,152 each placed at 0, the commit at 2,105,344 placed at 2,098,432, each taken; one update, made from 16,384 windows a label, none skipped.
- **The probe:** the 8,192 records from 2,105,344 under the named set have rank 64; the set solved from their scores is exact on all of them and equals the named set.
- **v1.0's set** is E1's trainer's on the same windows (its blob 9d4e6678..., the trainer's). The second pass at order 0 equals v1.0's two calls on the run's own D. The named set at order 2 is another set (its blob fff0011b...), as a set whitened by a law that is not exactly zero is.
- **The paired cost against the matched filter,** each at its own threshold: +0.00016, se 0.00080 (pairs 0.00035, thresholds 0.00072); the two sets' deflections predict +0.00066, -0.62 se. Worked by E1's `result` as the judge calls it; the judge does not print it.
- **The thresholds:** 1,585,453,630 for the named set, 1,585,276,711 for v1.0's and 1,593,889,777 for the matched filter, each with 3,000 of 300,000 signal-free reads above it. 2,895 positions are above for both the named set and the matched filter.
- **The experiment** as the files state it: one part, its committed injection set (59043120..., E1F's), the reported model named before the run.

The judge's whole output is [e1w/judge-output.txt](e1w/judge-output.txt), and the part it read is beside it.

## How it was run

- **The commands,** each the stage's own, from the lead's script `run_full.sh` in the round's folder:
  - `python tests/test_ew_e1w.py --full --out ew-e1w-part.json`;
  - `python tests/test_ew_judge.py --judge e1w ew-e1w-part.json`.
- **The tree:** a detached worktree at r10's `4f2a80f9623e78bcae7bb00326050add5d15af1c`, its status empty when the run began (`status.txt`) and after it (the lead's ledger, 12:58), under round 10's definition, 2f704b5f.... Python 3.12.15, with `PYTHONDONTWRITEBYTECODE=1`.
- **The run:** 12:36:44 to 12:43:41 on 2026-12-14. The part took 6 minutes 56 seconds and exited 0; the judge took 1 second, exited 0 and printed PASS.
  - It ran beside E2W's and E3W's full runs, one process a stage, on a desktop another project's compiles shared, under the lead's booking B1572. No timing is claimed beyond that load.
- **The seed,** 2026121000, and the injection set's digest were fixed before any run. The judge refuses a part on another set.
- **The part and the judge's output under `docs/studies/e1w/`** are the run's: the part byte for byte, its SHA-256 the one the run's `parts.sha256` lists; the output the judge's eight lines of the run's log with each line end made a line feed (each ended CR LF there). The judge of this tree, run again on the committed part, prints those lines byte for byte.

## What stands behind it

EW's tests hold the short form in the gate, each of E1's terms of E1W's V1 a clause of its own, each clause alone and taken out, and control C6 on the short form ([ew.md](../model/ew.md), "Where it sits" and "The comparison rules, and the controls"). Two verifier passes, VEW and VEW2, were answered on the tree the run ran at (ew.md, EW30 to EW32). EW was merged into r10 at `a59d222`, whose second size passed (run `20261211-052154-a59d222`). The first size passed at `4f2a80f`, the commit the run ran at, with the round's 15 skips by name, each a card record's (run `20261211-091332-4f2a80f`; the lead's ledger, 2026-12-11 09:32). The run came after all of it.

## Which authority this rests on

The statistics package: D8, and E1's tolerance for a count out of 100,000 at a threshold measured from 300,000 signal-free scores. The paired comparisons are E2's, by the derivation LRN-A wrote for stage E1. The scores are the model's. **It is a sensitivity result in software for the learner the fabric is to hold. It is not evidence that any fabric is correct,** and nothing of it has run on the card. v1.1's card day will be held to this part's records, word for word, and its sensitivity will add nothing to this page.

## Limits

1. **Software only.** No card day of E1W has run. Its cases and judge are parcel EW's ([host/ew.md](../host/ew.md), section 7).
   *Restated by the lead at round 10's close:* E1W's card day has run, as D9 of v1.1's card day on 2026-12-15, on `img-v11a` (s16x1, 100 MHz). Both forms' runs were IDENTICAL. The full form's part from the card's reads was this page's part, and its judge's output this page's byte for byte: `== E1W CARD VERDICT short: PASS` and `full: PASS` ([CARD-v11.md](CARD-v11.md); WA11). That is bit identity on one card. This page's result stays a software result: the card gave it again and added nothing to it.
2. **One part, one seed.** The verdict rests on one training draw of the named set. V3's sign against v1.0's set is a draw too.
3. **A learner short of the matched filter by less than the tolerance passes,** 0.01258 at this size (E1's limit 2). The paired cost against the matched filter is the sharper figure, and is reported, not judged.
4. **White noise only.** E1W cannot see a fault that matters only where the law is not zero (ew.md, limit 4). That is E2W's ([E2W-software.md](E2W-software.md)).
5. **Control C6 was not planted on this run.** C6, the colour's law held in white noise, fails REACHES with probability above 0.999999 (ew.md, EW13); it runs on the short form in the gate, and was not made on the full run's part.
6. **What holds this page's figures:** `tests/test_e1w_full_run.py`. It holds the two committed files to their SHA-256 and runs the tree's judge on the committed part, requiring the committed output byte for byte. It does not run the part again.
7. **The result is of one definition.** When `spec/undertone.toml` next changes, the judge will refuse the part for its hash, and the test then skips, by name, `E1W-RECORD-STALE`, once it has held that the hash is the judge's only reason. A control in the same file changes one comment line of the definition and requires that skip.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| WA1 | The part and the judge's output under `docs/studies/e1w/` are the run's: the part byte for byte (51ce0421...), the run's `parts.sha256`; the output (bf2f2b1d...) the judge's eight lines of `e1w.log`, each of which ended CR LF there, with LF line ends | MEASURED | `sha256sum` of the run's files and the committed files, 2026-12-14; the round's scratch `SWREC/check_run.py`; `tests/test_e1w_full_run.py` holds both | that test |
| WA2 | Every count, efficiency, d, standard error, law and verdict of "The result" that the judge prints | READ | [e1w/judge-output.txt](e1w/judge-output.txt), line for line | that file |
| WA3 | The matched filter's counts, the thresholds, the positions above for both, the probe, the script's outcomes, the blobs' hashes and the instruments' values | READ | [e1w/ew-e1w-part.json](e1w/ew-e1w-part.json) | that file |
| WA4 | E0's figure at the measured rate, 0.500255; the matched filter against it, +0.74 se, and, at D8's threshold, +0.91 se against 0.500206; the paired cost against it, +0.00016, se 0.00080, the sets' d predicting +0.00066; V3's cost by the sets' d, -3.4e-6 | COMPUTED | E1's `result` and `paired`, as `test_ew_judge.e1w_result` calls them, on the committed part (the round's scratch `SWREC/more_figures.py` and `figures.py`, 2026-12-14) | those functions on that part |
| WA5 | The cosine with the pulse 0.99929, and v1.0's 0.99930; the law as (0.0012745, -0.0000598), 1.42 and -0.06 predicted standard deviations | COMPUTED | `d_learned` / `d_matched` and `order0.d` / `d_matched` of the part; `law` / 2^24, over 0.0045 / 5 and 0.0049 / 5 | arithmetic |
| WA6 | The committed output is what the tree's judge prints for the committed part | MEASURED | `tests/test_e1w_full_run.py`, in the gate | that test |
| WA7 | The run: 12:36:44 to 12:43:41 on 2026-12-14, the part 6 min 56 s, at 4f2a80f under the definition 2f704b5f...; the part exit 0, the judge exit 0; the worktree's status empty | MEASURED | the run's `e1w.log`, `commit.txt` and `status.txt`, kept in the round's folder and not committed; the lead's ledger, 12:37 and 12:58 | that log |
| WA8 | The prediction: the named set 0.4995; the law's bound five predicted standard deviations, 0.0045 and 0.0049; order 2's cost against order 0 under 1e-7, -7e-8 on average; REACHES failed by a correct learner 8.7e-5 of the time | ESTIMATE | [ew.md](../model/ew.md), "The prediction" and EW11; `tests/test_ew_e1w.py`, its docstring | this run, which measured WA2 and WA4 |
| WA9 | The seed, the injection set and the prediction were committed before the run: `a626da1` at 2026-12-10 06:10:36, `ab1089e` at 06:22:16 | READ | `git log` of `vectors/ew/injection_sets.json`, `tests/test_ew_e1w.py` and `docs/model/ew.md` | another commit time |
| WA10 | EW's gate and verifiers before the run: the second size at `a59d222`, the first size at `4f2a80f` with 15 skips by name | READ | [ew.md](../model/ew.md), EW28 to EW32; the lead's ledger, 2026-12-11 05:59 and 09:32 | those records |
| WA11 | *The lead's, round 10's close.* E1W on the card, 2026-12-15, D9, on `img-v11a` (d12f8e5, s16x1, DATA_CLK 100 MHz): short and full forms, 3 and 8 runs IDENTICAL, the set solved from the card's score words the model's named set at all 64 taps, the full form's card part this page's part and the judge's output on it this page's byte for byte, PASS both | READ | [CARD-v11.md](CARD-v11.md), D9 and RV11; [r10-records/e1w/](r10-records/e1w/) | the record with another line |
