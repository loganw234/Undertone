# Stage E2 cast for the fabric's learner, in software: the full run

The design D0, section 8, stage E2: "Mid-run, the pulse shape or the noise colour changes ... *Shows:* whether adaptation recovers events the frozen model misses, at an equal false-alarm rate." [E2-software.md](E2-software.md) is that stage with round 4's software learners. **This page is the same stage cast for the learner the fabric will hold:** the model's learner with the reset of round 7 ([lrn-d.md](../model/lrn-d.md)), its commits 8,192 frames after each update as the fabric's F allows, its 34 host operations placed inside windows of next indexes, and its held-out stretch after the last commit and an 8,192-record probe. It is the authority the card's records of E2 will be held to word for word. **No fabric is in it, and nothing here is evidence about fabric.**

The experiment, its comparison rules, its windows, its probe and its judge are parcel E2F's, in `tests/test_e2f_drift.py` and [e2f.md](../model/e2f.md). They were fixed before any run: E2F's design and the lead's ruling on it (the round's ledger, 10:55 to 10:59), the injection sets hashed and written in E2F's ledger at 11:00, and the reported model named. The run is the lead's. This page is the record of the run.

## The result

**PASS: the named model recovers events the frozen model misses.** The judge's verdict line: `== E2F SOFTWARE VERDICT: PASS, the named model recovers events the frozen model misses`.

On 100,000 held-out injections of `e1` from frame 278,528, each model at its own threshold measured at an equal false-alarm rate of 0.01 from 300,000 signal-free reads:

| model | found | efficiency | against its own D8 figure | against the e1 filter's figure, 0.5002 | gain over the frozen model |
|---|---|---|---|---|---|
| frozen (E0's filter for `e0`) | 12,338 | 0.12338 | 0.1224, +0.55 se, inside | -119.82 se, outside | |
| the e1 filter | 49,797 | 0.49797 | 0.5002, -0.72 se, inside | -0.72 se, inside | |
| **the reset learner's set at g = 8, named** | 47,465 | 0.47465 | 0.4771, -0.76 se, inside | **-8.13 se, outside** | **+0.35127, se 0.00337, z +104.3** |

**The named model recovers what the frozen model misses,** by about 0.35 of the injections, against a first-order prediction of +0.35463 made from the pulses' integers before the run (-1.00 se). It does not reach the e1 filter's figure within the tolerance, 0.0126 ([e2f.md](../model/e2f.md), row F6): **that was E2F's prediction before the run,** as it was E2's for its reset model.

The curve, g = labelled windows after the change / 256, each set made at its block's end and replayed on the same held-out stretch:

| g | blocks | found | gain over the frozen model | predicted gain |
|---|---|---|---|---|
| 0 | 4-7 | 10,745 | -0.01593 | -0.01456 (-1.22 se) |
| 1 | 4-8 | 19,494 | +0.07156 | +0.07484 (-1.97 se) |
| 2 | 4-9 | 26,171 | +0.13833 | +0.14362 (-2.46 se) |
| 3 | 4-10 | 32,039 | +0.19701 | +0.19957 (-1.03 se) |
| 4 | 4-11 | 36,433 | +0.24095 | +0.24299 (-0.75 se) |
| 5 | 12 | 43,258 | +0.30920 | +0.31005 (-0.26 se) |
| 6 | 12-13 | 46,175 | +0.33837 | +0.34221 (-1.15 se) |
| 7 | 12-14 | 46,919 | +0.34581 | +0.34738 (-0.47 se) |
| **8, named** | 12-15 | 47,465 | +0.35127 | +0.35463 (-1.00 se) |

Every set is inside the tolerance of its own D8 figure. **Every measured gain is within 2.46 standard errors of its first-order prediction.** The reset before block 12 shows: g = 5, one block of `e1` alone, finds more than g = 4, eight blocks half `e0`.

Beside it, from the same run:
- **The instrument:** no flag raised; every record of the training stretch is the statistics' filter of its frames under its epoch's set; the named model's reads identical to the statistics package's own filter; the core equal to each replay on the first 256 trials.
- **The probe:** the 8,192 records from 270,336 under the final set have full rank, 64; the set solved from their scores is exact on all of them and equals the named set. So the final set is fixed by score words alone, as the card's judge will need.
- **The drift,** as the frozen model sees it: 1,024 `e0` trials to index 131,008, and 101,024 `e1` trials from 131,136.
- **The experiment** as the file states it: one part, its committed injection set, the reported model named before the run.

The judge's whole output is [e2f/judge-output.txt](e2f/judge-output.txt), and the part it read is beside it.

## How it was run

- **The commands:** `python tests/test_e2f_drift.py --full --out e2f-part.json`, then `python tests/test_e2f_drift.py --judge e2f-part.json`, from the lead's script `e2f_full.sh` in the round's folder.
- **The record's run:** 12:21:13 to 12:30:10 on 2026-11-30, 8 minutes 57 seconds for the part, against E2F's ESTIMATE of 8 to 13. The part exited 0, and the judge printed PASS. It ran on the desktop beside other runs, under the lead's booking.
- **The tree:** a `git archive` export of E2F's verified commit `5183ee093bd9abdd2140a68d13800f72a8dfe6c9`, under round 7's definition, 486f2101....
- **A first run,** from 11:58:33 to 12:05:24 the same day on an export of `c069741`, E2F's commit before its verifier's fix to the probe's check, **gave the same two files byte for byte.** The fix changed no figure of this run. The record is the second.
- **The seed,** 2026113000, and the injection set's digest, e75f3de8..., were fixed in E2F's design and its ledger before any run. The judge refuses a part on another set.

*Restated by the lead on 2026-12-02, in round 8:* **the part was made a second time, and the part under `docs/studies/e2f/` is now that run's.** Round 8's change to the definition, the kernel's replay (`2aba270`), made the judge refuse the first part for its hash, and the gate skipped by name, `E2F-RECORD-STALE` (limit 9). The run was from 11:02:21 to 11:14:34 on 2026-12-02, on a `git archive` export of the lead branch `lead/r8-spec` at `2aba270bf30024ab922bc04439520122d9e571bf`, under the definition 7f0620d6..., beside the other software records' reruns. The part exited 0, and the judge printed PASS. **The result is the same:** the part equals the first in every field but `spec_sha256`, and the judge's output is the committed one byte for byte, so each figure of "The result" stands, now under round 8's definition. No file under `model/`, `learn/` or E2F's tests changed.

*Restated by the lead on 2026-12-10, in round 10:* **the part was made a third time, and the part under `docs/studies/e2f/` is now that run's.** Round 10 added the learner's order to the definition: `lrn_order` at 0xD58, `lrn_cap_order` at 0xD5C, and the refusals LEARN_ORDER and WHITEN_LAW (`4c21eeb`). The judge refused the second part for its hash, and the gate skipped by name, `E2F-RECORD-STALE`. The third run was from 09:29:43 to 09:41:28 on 2026-12-10, on a `git archive` export of `b8a4f2cb3c754962512e024aca57004ae135a870` (`parcel/LRN-W`, which carries round 10's definition from `lead/r10-spec`, `4c21eeb`), under the definition 2f704b5f..., booked (B1038); the part exited 0 and the judge printed PASS. The part equals the second in every field but `spec_sha256`, and the judge's output is the committed one, byte for byte. Each figure stands, now under round 10's definition. Files under `model/` changed with it (LRN-W's order: `model/learner.py`, `model/whiten.py`, `model/run.py`); nothing under `learn/` or `stats/` changed. These runs use order 0, which LRN-W holds to be v1.0's learner word for word, and the equality of every field but the definition's hash measures that for these runs.

## What stands behind it

The parcel went past one verifier pass, VE2F on Sonnet, before the record's run, and a narrow pass on its one fix.
- **VE2F found two of the lead's three planted faults.** It missed a removed assertion in the rule 2 gate test, found it when told, and listed every assertion of the changed tests in its narrow pass.
- **It re-derived, by its own code importing nothing of the tree:**
  - every figure of the layout and the card's cut;
  - all 34 operations' windows;
  - the first-order prediction for g = 8;
  - the two injection-set digests.
- **Its one finding on the parcel's work** was the probe's exactness check, an int64 product that could wrap. E2F fixed it (`5183ee0`), and the narrow pass held the fix.

The run came after both passes.

## Which authority this rests on

The statistics package: D8, and the tolerance for a count out of 100,000 at a threshold measured from 300,000 signal-free scores. The gains are paired comparisons on the same injections, by the derivation LRN-A wrote for stage E1, which is not `stats/`'s and assumes Gaussian scores. The scores are the model's. **It is a sensitivity result for the learner the fabric will hold. It is not evidence that any fabric is correct.** The card's run of E2 is held to this part's records; its sensitivity adds nothing to this page.

## Limits

1. **Software only.** The fabric holds this learner in RTL, held to the model in simulation ([rtle.md](../rtl/rtle.md)); the card's run of E2 is a later card day. *Restated by the lead at round 7's close (2026-12-01):* the card's run was made on 2026-12-01, on the image of `9bd2915` at 100 MHz ([rtl/krnl.md](../rtl/krnl.md), K45), with this run's committed part as the full form's software part. Both forms PASS: the short form's four runs and the full form's twelve were each the model's record for record; in the learner's first piece the probe's set, solved from the card's own score words, was the named set at all 64 taps; and E2F's judge on the card's reads gave E2F's verdict PASS, the software's (the round's ledger, 14:56 and 15:05; [CARD-r7.md](CARD-r7.md)). That is bit identity. This page stays software only: the card's run adds nothing to its sensitivity.
2. **One part, one seed.** The verdict rests on one draw of the named model. Its figures and E2's reset model's (0.48054, +0.35715) are two draws under two seeds, not a paired comparison: the gap between them is not a measured effect of the commits' delay, which changes no set.
3. **The named gain's error is uncalibrated here,** as in E2 (e2l.md, limit 6): at z above 100 it cannot move the verdict.
4. **The named model outside the e1 filter's figure is not a failure.** The verdict asks whether the model recovers what the frozen model misses.
5. **The drift's direction is known in advance,** and nothing here is real data (E2's limit 5).
6. **Every set is judged on one held-out stretch,** and the curve's points share it: their errors are correlated.
7. **The probe's rank is the model's frames'.** On the card the frames never come back; the card's judge solves the set from the card's own score words on the model's frames.
8. **What holds this page's figures:** `tests/test_e2f_full_run.py`. It holds the two committed files to their SHA-256 and runs the tree's judge on the committed part, requiring the committed output byte for byte. It does not run the part again.
9. **The result is of one definition.** When `spec/undertone.toml` next changes, the judge will refuse the part for its hash, and the test then skips, by name, `E2F-RECORD-STALE`, once it has held that the hash is the judge's only reason. A control in the same file changes one comment line of the definition and requires that skip.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| EF1 | The part and the judge's output under `docs/studies/e2f/` are the record's run's: the part byte for byte, the output with each line end made a line feed | MEASURED | `sha256sum` on the committed files, 2026-11-30; `tests/test_e2f_full_run.py` holds both | that test |
| EF2 | Every count, efficiency, standard error, gain and prediction of "The result" | READ | [e2f/judge-output.txt](e2f/judge-output.txt), line for line | that file |
| EF3 | The committed output is what the tree's judge prints for the committed part | MEASURED | `tests/test_e2f_full_run.py`, in the gate | that test |
| EF4 | The record's run: 12:21:13 to 12:30:10 on 2026-11-30, on an export of 5183ee0 under the definition 486f2101...; the part exit 0, the judge exit 0 | MEASURED | the run's log (`e2f_full_5183ee0.out`), kept in the round's folder and not committed; the round's ledger | that log |
| EF5 | The run on c069741, 11:58:33 to 12:05:24, gave the same part and output byte for byte | MEASURED | `cmp` of the two parts and `diff` of the two outputs with line ends made LF, by the lead at 12:30; both runs' folders kept in the round's folder | a rerun |
| EF6 | Every measured gain of the curve is within 2.46 standard errors of its first-order prediction | READ | the judge's output, each set's "predicted" figure | that file |
| EF7 | E2F predicted the named model OUTSIDE the e1 filter's figure before the run | READ | [e2f.md](../model/e2f.md), row F6, and E2F's design in the round's ledger, 10:55 | that page's history |
| EF8 | The seed and the injection set's digest were fixed before any run | READ | E2F's ledger, its entry of 11:00; `vectors/e2f/injection_sets.json` | that ledger |
| EF9 | A second run on 2026-12-02, 11:02:21 to 11:14:34, on an export of 2aba270 under round 8's definition, 7f0620d6...; the part exit 0; the judge PASS. Its part equals the first in every field but `spec_sha256`, and the judge's output is the committed one byte for byte once its line ends are | MEASURED | the run's log (`reruns_r8.out`) and the lead's `put_records_r8.py`, which refuses to write unless both hold, kept in the round's folder and not committed; the lead's ledger, round 8; `tests/test_e2f_full_run.py` holds both files | that log; that test |
| EF10 | A third run on 2026-12-10, 09:29:43 to 09:41:28, on an export of b8a4f2c under round 10's definition, 2f704b5f...; the part exit 0; the judge PASS. Its part equals the second in every field but `spec_sha256`, and the judge's output is the committed one byte for byte once its line ends are LF | MEASURED | the run's log (`reruns_r10.out`) and the lead's `reruns_r10.sh` and `put_records_r10.py`, whose log is kept in the round's folder and not committed; the lead's ledger, round 10; `tests/test_e2f_full_run.py` holds both files | that log; that test |
