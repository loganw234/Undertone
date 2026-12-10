# Stage E2 in a coloured noise, for the fabric's learner, in software: the full run

*Run on the card by the lead on 2026-12-08, both forms replayed by round 8's image, every run the model's word for word, and the experiment's part on the card's reads this page's part ([CARD-e2k.md](CARD-e2k.md)). That is bit identity; the figures below stay software's.*

The design D0, section 8, stage E2: "Mid-run, the pulse shape or the noise colour changes ... *Shows:* whether adaptation recovers events the frozen model misses, at an equal false-alarm rate." [E2F-software.md](E2F-software.md) is that stage with the pulse's change, for the learner the fabric holds. **This page is the noise colour's change, round 9's try:** the white noise becomes the two-pole colour the lead ruled at 07:48 on 2026-12-07 (a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000), and the same reset learner, with E2F's layout, learns through it. It is the authority that the card's records of this try will be held to word for word. **No fabric is in it, and nothing here is evidence about fabric.**

The colour, the experiment, its sizes, its prediction and its judge are parcel E2K's: `model/colour.py`, `tests/test_e2k_drift.py`, `tests/test_e2k_judge.py`, and [e2k.md](../model/e2k.md). Each was fixed before the run:
- the law and the full run's sizes in the lead's ruling of 07:48;
- the injection sets hashed and written in the round's ledger at 08:07;
- the prediction committed in e2k.md at 08:38;
- the reported model named, the reset learner's set at g = 8.

The run is the lead's. This page is the record of the run.

## The result

**PASS: each of T1 to T4 HELD.** The judge's verdict line: `== E2K SOFTWARE VERDICT: PASS`.

The run used 50,000 held-out injections of `e0` at amplitude 1, from frame 278,528. Each model is at its own threshold, measured at a false-alarm rate of 0.01 from 150,000 signal-free reads, in s16x1.

| model | d in the colour | found | efficiency | against its own D8 figure |
|---|---|---|---|---|
| the frozen model | 1.304838 | 7,871 | 0.15742 | 0.1536, +1.38 se, inside |
| the whitened filter (STW's figure) | 2.007275 | 18,808 | 0.37616 | 0.3749, +0.29 se, inside |
| **the reset learner's set at g = 8, named** | 1.284540 | 7,597 | 0.15194 | 0.1488, +1.14 se, inside |

**The four verdicts:**
- **T1 HELD: the colour is there.** The whitened filter gains +0.21874 over the frozen model, paired se 0.00443, z +49.37.
- **T2 HELD: both fall short of the whitened filter.** The named model is outside, below the whitened filter's figure: 0.15194 against 0.37493, -52.50 se.
- **T3 HELD: the learner gains nothing beyond chance** (W4's words). The named model's gain over the frozen model is -0.00548, paired se 0.00262, z -2.09.
- **T4 HELD: the named model is where it was predicted.** 0.15194 lies within the draws' P10 to P90, 0.1085 to 0.1730. The prediction's central figure was 0.135.

**So the plan's W4 holds in software:** the reset learner, as the fabric holds it, gains nothing over the frozen model in this colour beyond chance, and both fall short of the whitened filter. **So does W3:** the whitened filter's efficiency, measured by the model, is the statistics' figure within D0's tolerance. **What the try finds is a limit of this learner, recorded as the plan's answer 3 asked:** its set is a difference of the two labels' mean windows, which estimates the pulse and not the noise's covariance, so it is not predicted to whiten ([e2k.md](../model/e2k.md), "The prediction").

The curve, g = labelled windows after the change / 256, each set replayed on the same held-out stretch:

| g | made at | d | found | gain over the frozen model | z |
|---|---|---|---|---|---|
| 0 | 131,072 | 1.276718 | 7,559 | -0.00624 | -5.19 |
| 1 | 147,456 | 1.242186 | 7,178 | -0.01386 | -8.32 |
| 2 | 163,840 | 1.308189 | 7,880 | +0.00018 | +0.13 |
| 3 | 180,224 | 1.316580 | 7,979 | +0.00216 | +1.75 |
| 4 | 196,608 | 1.353384 | 8,490 | +0.01238 | +7.29 |
| 5 | 212,992 | 1.069726 | 5,240 | -0.05262 | -18.43 |
| 6 | 229,376 | 1.317388 | 7,632 | -0.00478 | -1.55 |
| 7 | 245,760 | 1.355903 | 8,272 | +0.00802 | +2.87 |
| **8, named** | 262,144 | 1.284540 | 7,597 | -0.00548 | -2.09 |

**Every set is inside the tolerance of its own D8 figure, and each is 47 to 61 standard errors below the whitened filter.** The sets move about the frozen model, from -0.05262 to +0.01238. One of them, g = 4, is above it by more than 4 paired standard errors. **That is not a gain claimed for the learner.** The model named before the run is g = 8, and the page's prediction gave a gain over +4 se in 21% of trainings at this size by the training draw alone (e2k.md, T3). Each set's d is near the frozen model's, against the whitened filter's 2.007275: the learner's sets do not whiten.

The judge's whole output is [e2k/judge-output.txt](e2k/judge-output.txt), and the part it read is beside it.

## How it was run

- **The commands** (e2k.md, "The full run, which is the lead's"), from the lead's script `full_e2k.sh` in the round's folder, one process:
  - `python -B tests/test_e2k_drift.py --record full <folder>`;
  - `python -B tests/test_e2k_drift.py --full <folder> --out e2k-part.json`;
  - `python -B tests/test_e2k_judge.py --judge e2k-part.json`.
- **The tree:** a detached worktree clean at parcel E2K's commit `d87f2c1a3b633b43633277e15a0d5743c82f4475`, before and after the run, under round 8's definition, 7f0620d6..., which round 9 holds unchanged.
- **The run:** 11:45:12 to 11:51:20 on 2026-12-07.
  - The 217 recordings were written by 11:46:33, each the committed one in `vectors/e2k/recordings.json`: 13,078,528 frames.
  - The part was written by 11:51:18, and the judge took 2 s.
  - Each step exited 0.
  - It ran beside parcel E2K's first size, under the lead's booking. No timing is claimed.
- **The seed,** 2026120700, and the injection sets' digests were fixed before any run. The judge refuses a part on another set.

## What stands behind it

The parcel went past one verifier pass, VE2K on Sonnet, before the run. VE2K found all four of the lead's planted faults (the round's ledger, 11:10). Its seven real points were answered by E2K's `fae9055`, read by the lead at 11:32.
- The box script's refusals are now held by their conditions' exact lines, with a clause control for each.
- The judge's three remaining FAIL paths were given a case and a clause control each in `d87f2c1`, read by the lead at 11:45.
- E2K's first size passed at `d87f2c1` (run `20261207-114519-d87f2c1`).

The run came after all of it.

## Which authority this rests on

The statistics package: D8, and the tolerance for a count out of 50,000 at a threshold measured from 150,000 signal-free scores. The whitened filter's figure is STW's (`stats/coloured.py`), worked from a textbook's formula and never by the model. The gains are paired comparisons on the same injections, by the derivation LRN-A wrote for stage E1. The scores are the model's. **It is a sensitivity result for the learner the fabric holds. It is not evidence that any fabric is correct.** The card's run of this try will be held to this part's records, and its sensitivity adds nothing to this page.

*Restated by the lead at round 9's close:* it has been held so. On 2026-12-08 the card replayed both forms from HBM on round 8's image, l-r8a, and every run was the model's word for word; the experiment's part on the card's reads was this page's part, and the experiment's judge printed this page's output byte for byte ([CARD-e2k.md](CARD-e2k.md); EK9). That is bit identity on one card, in s16x1, at its image's 100 MHz, and its authority is the model. This page's figures stay software's, and the card adds nothing to them about sensitivity.

*Restated by the lead on 2026-12-10, in round 10:* **the part was made a second time, and the part under `docs/studies/e2k/` is now that run's.** Round 10 added the learner's order to the definition: `lrn_order` at 0xD58, `lrn_cap_order` at 0xD5C, and the refusals LEARN_ORDER and WHITEN_LAW (`4c21eeb`). The judge refused the first part for its hash, and the gate skipped by name, `E2K-RECORD-STALE`. The recording was made again from 09:29:43 to 09:31:51 on 2026-12-10, and the part from it to 09:37:33, on a `git archive` export of `b8a4f2cb3c754962512e024aca57004ae135a870` (`parcel/LRN-W`, which carries round 10's definition from `lead/r10-spec`, `4c21eeb`), under the definition 2f704b5f..., booked (B1038); both exited 0 and the judge printed PASS. The part equals the first in every field but `spec_sha256`, and the judge's output is the committed one, byte for byte. Each figure stands, now under round 10's definition. Files under `model/` changed with it (LRN-W's order: `model/learner.py`, `model/whiten.py`, `model/run.py`); nothing under `learn/` or `stats/` changed. These runs use order 0, which LRN-W holds to be v1.0's learner word for word, and the equality of every field but the definition's hash measures that for these runs.

## Limits

1. **Software only.** The card's run of this try is a later card day. *Restated by the lead at round 9's close:* that card day was run on 2026-12-08, 14:00:21 to 14:03:40, the short form's 4 runs and the full form's 6, each IDENTICAL to the model's, `== E2K VERDICT short: PASS` and `== E2K VERDICT full: PASS` ([CARD-e2k.md](CARD-e2k.md); EK9). The plan's W5 is MEASURED by it. This page stays software only: the card's counts are this page's, given again, and are not a second measurement.
2. **One part, one seed.** T3's verdict rests on one training draw of the named model. Its sign against the frozen model is a draw: above it in 31% of trainings, by the prediction.
3. **One colour, one pulse, one noise level, one profile (s16x1).** Nothing here says what a deeper colour, or s24x3, would give.
4. **The named model outside the whitened filter's figure is not a failure.** T2 asks for it: that was the prediction before the run.
5. **The drift's direction and its frame are known in advance,** and nothing here is real data.
6. **Every set is judged on one held-out stretch,** and the curve's points share it, so their errors are correlated.
7. **A reset set's coefficients are held to their own blob hash, not to the learner,** when the judge reads a part from a file (e2k.md, limit 13). The gate rebuilds the short form's sets from the learner; this page's part is held by its own hash (limit 8).
8. **What holds this page's figures:** `tests/test_e2k_full_run.py`. It holds the two committed files to their SHA-256, and runs the tree's judge on the committed part, requiring the committed output byte for byte. It does not run the part again.
9. **The result is of one definition.** When `spec/undertone.toml` next changes, the judge will refuse the part for its hash. The test then skips, by name, `E2K-RECORD-STALE`, once it has held that the hash is the judge's only reason. A control in the same file changes one comment line of the definition and requires that skip.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| EK1 | The part and the judge's output under `docs/studies/e2k/` are the run's: the part byte for byte, the output with each line end made a line feed | MEASURED | `sha256sum` on the run's files and the committed files, 2026-12-07 12:10; `tests/test_e2k_full_run.py` holds both | that test |
| EK2 | Every count, efficiency, d, standard error, gain and verdict of "The result" | READ | [e2k/judge-output.txt](e2k/judge-output.txt), line for line | that file |
| EK3 | The committed output is what the tree's judge prints for the committed part | MEASURED | `tests/test_e2k_full_run.py`, in the gate | that test |
| EK4 | The run: 11:45:12 to 11:51:20 on 2026-12-07, from a worktree clean at d87f2c1 under the definition 7f0620d6...; each step exit 0 | MEASURED | the run's log (`full-d87f2c1.log`), kept in the round's folder and not committed; the lead's ledger, 11:51 | that log |
| EK5 | The law, the sizes and the reported model were ruled at 07:48, and the prediction committed at 08:38, before the run | READ | the lead's ledger, 07:48; e2k.md's history | that ledger |
| EK6 | The seed and the injection sets' digests were fixed before any run | READ | the lead's ledger, 08:07; `vectors/e2k/injection_sets.json` | that ledger |
| EK7 | A gain over +4 paired se is predicted in 21% of trainings at the full run's size, by the draw alone | READ | [e2k.md](../model/e2k.md), "The prediction" and row T3 | that page |
| EK8 | The named model's prediction: 0.135, with the draws' P10 to P90 0.1085 to 0.1730 | READ | e2k.md, "The prediction"; the judge's T4 line | that page |
| EK9 | *The lead's, round 9's close.* The card's run of this try, 2026-12-08: the box's logs 14:00:21 to 14:03:40, on l-r8a's image (DATA_CLK 100 MHz in its Scalable Clocks; that the card ran at it is BELIEVED, CK8); the short form's 4 runs and the full form's 6, each IDENTICAL to the model's run; `== E2K VERDICT short: PASS` and `== E2K VERDICT full: PASS`; the full form's part on the card's reads this page's part, and the experiment's judge printing this page's output byte for byte, 22 lines, exit 0; W5 of the round's plan MEASURED | READ | [CARD-e2k.md](CARD-e2k.md), CK1 to CK5 and CK8; the round's ledger, `lead.md`, 2026-12-08 14:01 and 14:05 | that page's record, `docs/studies/e2k-card/` |
| EK10 | A second run on 2026-12-10, the recording 09:29:43 to 09:31:51 and the part to 09:37:33, on an export of b8a4f2c under round 10's definition, 2f704b5f...; both exit 0; the judge PASS. Its part equals the first in every field but `spec_sha256`, and the judge's output is the committed one byte for byte once its line ends are LF | MEASURED | the run's log (`reruns_r10.out`) and the lead's `reruns_r10.sh` and `put_records_r10.py`, whose log is kept in the round's folder and not committed; the lead's ledger, round 10; `tests/test_e2k_full_run.py` holds both files | that log; that test |
