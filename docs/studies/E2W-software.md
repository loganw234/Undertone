# Stage E2 in the colour try's stream, for the learner that whitens, in software: the full run of E2W

The design D0, section 8, stage E2: "Mid-run, the pulse shape or the noise colour changes ... *Shows:* whether adaptation recovers events the frozen model misses, at an equal false-alarm rate." Round 9's [E2K-software.md](E2K-software.md) is that stage with the noise colour's change, for v1.0's reset learner: it gained nothing over the frozen model beyond chance (-0.00548, z -2.09), and both fell short of the whitened filter. **This page is the same stream for round 10's learner that whitens** ([lrn-w.md](../model/lrn-w.md)), at order 2: white noise to frame 131,072, then E2K's ruled two-pole law (a1 367/200, a2 -361/400, sigma_w 167,943/1,000). The learner's sums are reset with the updates before blocks 4 and 12 (65,536 and 196,608), as in E2K, and after the second reset it learns from 32 coloured blocks, 4,096 windows a label, where E2K's named set held 4 (blocks 12 to 15). **What it asks** ([ew.md](../model/ew.md)): does the learner that whitens reach the whitened filter where v1.0's did not? **No fabric is in it, and nothing here is evidence about fabric or about the card.**

The experiment, its stream, its sizes, its prediction and its judge are parcel EW's: `tests/test_ew_e2w.py`, `tests/test_ew_judge.py` and [ew.md](../model/ew.md). Each was fixed before the run:
- the law, E2K's, ruled on 2026-12-07 at 07:48, and the layout, as the lead ruled EW's design on 2026-12-10 at 06:04;
- the seed, the injection sets and the first-order prediction, committed in `a626da1` at 06:10:36 that day;
- the recordings' payload hashes, committed in `10bd0b8` at 06:13:20;
- the reported model named: the learner's set at t = 43, order 2, made at 720,896 and committed at 729,088.

The run is the lead's, on 2026-12-14, by the round's plan (wave 3). This page is the record of the run, written on Logan's word that day, "Yes record them".

## The result

**PASS: each of V1 to V5 HELD.** The judge's verdict line: `== E2W SOFTWARE VERDICT: PASS`.

The run used 50,000 held-out injections of `e0` at amplitude 1, from frame 737,280. Each model is at its own threshold, measured at a false-alarm rate of 0.01 from 150,000 signal-free reads (1,500 above it), in s16x1.

| model | d in the colour | found | efficiency | against its own D8 figure |
|---|---|---|---|---|
| the frozen model, `e0`'s matched filter | 1.304838 | 7,616 | 0.15232 | 0.1536, -0.45 se, inside |
| the whitened filter (STW's figure) | 2.007275 | 18,920 | 0.37840 | 0.3749, +0.82 se, inside |
| **the learner that whitens, its set at t = 43, order 2, named** | 1.999834 | 18,767 | 0.37534 | 0.3721, +0.76 se, inside |
| v1.0's reset learner, its set at t = 43, order 0 | 1.328758 | 7,829 | 0.15658 | 0.1593, -0.95 se, inside |

**The five verdicts:**
- **V1 HELD: the instruments hold,** the law at the named set among them: (1.83206, -0.89948), within five predicted standard deviations of the ruled law.
- **V2 HELD: the whitened filter reaches its own figure,** 0.3749, +0.82 se.
- **V3 HELD: the named set GAINS over the frozen model,** +0.22302, paired se 0.00446, z +50.03.
- **V4 HELD: the named set REACHES the whitened filter's figure,** 0.37534 against 0.37493, +0.10 se, inside the tolerance of 0.01699, the frozen model its rival.
- **V5 HELD: POWER.** v1.0's set at the same t, on the same records, is not inside V4's check: 0.15658 against 0.37493, -51.41 se, OUTSIDE. So the check tells the two learners apart.

**On the same injections** (V6, reported): the named set finds 153 fewer than the whitened filter, -0.00306, paired se 0.00172, z -1.78. It finds more than v1.0's set at the same t by +0.21876, paired se 0.00446, z +49.07.

**Against the prediction made before the run** (ew.md, "The prediction"):
- **The named set:** predicted 0.371905, the mean of 400 training draws 0.3718, P10 to P90 0.3711 to 0.3725. Its own D8 figure in the colour, from its deflection, is 0.37211, inside that range; its count, 0.37534, is +0.76 se above it. **REACHES, as predicted.** The plan's T2 put a learner that whitened perfectly at about 0.3719 at 4,096 windows a label.
- **The law at the named set:** predicted a1 1.8348 +- 0.0069 and a2 -0.9023 +- 0.0066 over the draws. It is (1.83206, -0.89948): -0.40 and +0.43 of those spreads.
- **v1.0's set at t = 43:** predicted to fail REACHES with probability 1.0000. It failed it, -51.41 se. **V5 has its power, as predicted.**
- **No update was unmade:** 0 of the curve's 9 points. EW26's ESTIMATE was a WHITEN_LAW at t = 12, 128 windows a label, with probability about 0.006.

**So the plan's W3 holds in software:** in the colour try's stream the named set of the learner that whitens gains over the frozen model and reaches the whitened filter, within the tolerance its training size allows. **And this is where it differs from round 9:** in E2K, v1.0's reset learner gained -0.00548 over the frozen model in this colour. Here the learner that whitens gains +0.22302, and on the same records v1.0's set is 51.41 se outside the whitened filter's figure. E2K's run and this one are two seeds, two injection sets and two training lengths, so their figures are not a paired comparison; the paired comparison is inside this run, +0.21876 over v1.0's set, z +49.07.

**The curve,** each set made at u_t = 16,384 (t + 1), replayed on the same held-out stretch. The learner that whitens, order 2:

| t | made at | blocks held | law (a1, a2) | d | found | its own figure | predicted | over the frozen model, z |
|---|---|---|---|---|---|---|---|---|
| 7 | 131,072 | 4 white | (0.00802, 0.00479) | 1.240635 | 6,848 | 0.1389 | 0.151298 | -10.40 |
| 11 | 196,608 | 4 white, 4 coloured | (0.36613, 0.26464) | 1.520384 | 10,469 | 0.2102 | 0.201206 | +26.36 |
| 12 | 212,992 | 1 coloured | (1.86828, -0.93319) | 1.850824 | 15,934 | 0.3173 | 0.298165 | +38.03 |
| 13 | 229,376 | 2 coloured | (1.84825, -0.91424) | 1.912436 | 17,157 | 0.3396 | 0.332468 | +43.20 |
| 15 | 262,144 | 4 coloured | (1.82907, -0.89565) | 1.959680 | 17,986 | 0.3570 | 0.352496 | +46.51 |
| 19 | 327,680 | 8 coloured | (1.82467, -0.89189) | 1.980380 | 18,296 | 0.3648 | 0.363356 | +47.95 |
| 27 | 458,752 | 16 coloured | (1.82679, -0.89443) | 1.993298 | 18,581 | 0.3696 | 0.369015 | +49.38 |
| 35 | 589,824 | 24 coloured | (1.82862, -0.89618) | 1.998732 | 18,779 | 0.3717 | 0.370937 | +50.19 |
| **43, named** | 720,896 | 32 coloured | (1.83206, -0.89948) | 1.999834 | 18,767 | 0.3721 | 0.371905 | +50.03 |

v1.0's reset learner, order 0, a second learning pass over the same recordings:

| t | d | found | its own figure | predicted | over the frozen model, z |
|---|---|---|---|---|---|
| 7 | 1.239241 | 6,829 | 0.1385 | 0.151298 | -10.65 |
| 11 | 1.310283 | 7,641 | 0.1549 | 0.147772 | +0.32 |
| 12 | 0.910808 | 3,771 | 0.0785 | 0.099933 | -32.02 |
| 13 | 0.958007 | 4,067 | 0.0856 | 0.120354 | -29.64 |
| 15 | 1.365109 | 8,310 | 0.1683 | 0.134716 | +8.58 |
| 19 | 1.283722 | 7,275 | 0.1486 | 0.143443 | -4.07 |
| 27 | 1.313117 | 7,720 | 0.1555 | 0.148290 | +1.49 |
| 35 | 1.301765 | 7,498 | 0.1528 | 0.149986 | -2.13 |
| 43 | 1.328758 | 7,829 | 0.1593 | 0.150850 | +4.53 |

**What the curve says.**
- **From one coloured block on, the learner that whitens is far above the frozen model,** and each set's own figure rises with the windows it holds: 0.3173 at t = 12 (128 windows a label) to 0.3721 at t = 43. From t = 13 on, each set's own figure is within 0.0071 of the first-order prediction and at or above it. At t = 12 it is 0.0191 above, at t = 11 0.0090 above, and at t = 7, before the change, 0.0124 below. The prediction gave a spread over draws for the named point alone; each other point is one draw against a mean.
- **At t = 7 the two learners' sets are nearly one set:** the law from white blocks is near zero, (0.00802, 0.00479), and the two find 6,848 and 6,829. Both are below the frozen model in the colour, by 10.40 and 10.65 paired se: sets made in white noise, judged in the colour.
- **v1.0's sets move about the frozen model,** from -0.07690 (t = 12) to +0.01388 (t = 15), and their own figures differ from the prediction by -0.0347 to +0.0336. Two of them are above the frozen model by more than 4 paired se: t = 15 (+8.58) and t = 43 (+4.53, predicted 0.150850 against the frozen model's 0.153507). **That is not a gain claimed for v1.0's learner:** each is one training draw, and each of its sets' d, 0.91 to 1.37, is far from the whitened filter's 2.007275. They do not whiten, as E2K found.

The judge's whole output is [e2w/judge-output.txt](e2w/judge-output.txt), and the part it read is beside it.

## Beside it, from the same run

- **The instruments** (V1): no flag raised; the probe's 8,192 records under the named set have rank 64, and the set solved from their scores is exact on all of them and equals the named set; the training stretch replayed with 0 records differing; `epoch_ranks` 64 at each of the 45 epochs; the frozen model's and the whitened filter's peaks at the truth index + 63; 55,632 trials added, every one `e0`, none outside a trial; the two resets named at 65,536 and 196,608, each made a frame later, as the plan states.
- **v1.0's sets** were made by a second learning pass at order 0, and each equals v1.0's two calls on the whitening run's own D at the same update (EW21), at every update.
- **The experiment** as the files state it: one part, its committed injection set, its 245 committed recordings, the reported model named before the run.

## How it was run

- **The commands,** each the stage's own, from the lead's script `run_full.sh` in the round's folder:
  - `python tests/test_ew_e2w.py --record full e2w-recordings`;
  - `python tests/test_ew_e2w.py --full e2w-recordings --out ew-e2w-part.json`;
  - `python tests/test_ew_judge.py --judge e2w ew-e2w-part.json`.
- **The tree:** a detached worktree at r10's `4f2a80f9623e78bcae7bb00326050add5d15af1c`, its status empty when the run began (`status.txt`) and after it (the lead's ledger, 12:58), under round 10's definition, 2f704b5f.... Python 3.12.15, with `PYTHONDONTWRITEBYTECODE=1`.
- **The run:** 12:36:44 to 12:41:19 on 2026-12-14. Each step exited 0, and the judge printed PASS.
  - The 245 recordings were written by 12:37:37: 13,537,280 frames, 27,088,280 bytes. The writer printed that each is the committed one. Each file's header hash and the SHA-256 of its payload were read again for this page, and all 245 are `vectors/ew/recordings.json`'s full listing; so is the listing the run's log printed. The recordings are not in the tree.
  - The part was written by 12:41:18, 3 minutes 41 seconds after the recordings, and the judge took 1 second.
  - It ran beside E1W's and E3W's full runs, one process a stage, on a desktop another project's compiles shared, under the lead's booking B1572. No timing is claimed beyond that load.
- **The seed,** 2026121002, the injection set's digest and the recordings' hashes were fixed before any run. The judge refuses a part on another set, and the model's replay refuses a recording whose payload is not its header's.
- **The part and the judge's output under `docs/studies/e2w/`** are the run's: the part byte for byte, its SHA-256 the one the run's `parts.sha256` lists; the output the judge's 32 lines of the run's log with each line end made a line feed (each ended CR LF there). The judge of this tree, run again on the committed part, prints those lines byte for byte.

## What stands behind it

EW's tests hold the short form in the gate, every verdict's clause alone and taken out, and the controls the design places on the short part: C1 (v1.0's set named) and C7 (the law's sums not cleared at the reset) each fail V4, C8 (the band without its corners) is reported, and C14's unmade update is printed and V1 to V5 read t = 43 alone ([ew.md](../model/ew.md), "Where it sits" and "The comparison rules, and the controls"; `tests/test_ew_judge.py`). Two verifier passes, VEW and VEW2, were answered on the tree the run ran at (ew.md, EW30 to EW32). EW was merged into r10 at `a59d222`, whose second size passed (run `20261211-052154-a59d222`). The first size passed at `4f2a80f`, the commit the run ran at, with the round's 15 skips by name, each a card record's (run `20261211-091332-4f2a80f`; the lead's ledger, 2026-12-11 09:32). The run came after all of it.

## Which authority this rests on

The statistics package: D8; STW's `stats/coloured.py` for each set's deflection in the colour and for `check_whitened`, worked from a textbook's formula and never by the model; the tolerance for a count out of 50,000 at a threshold measured from 150,000 signal-free scores. The gains are paired comparisons on the same injections, by the derivation LRN-A wrote for stage E1. The scores are the model's. **It is a sensitivity result in software for the learner the fabric is to hold. It is not evidence that any fabric is correct,** and nothing of it has run on the card. v1.1's card day will be held to this part's records, word for word, and its sensitivity will add nothing to this page.

## Limits

1. **Software only.** No card day of E2W has run. Its cases and judge are parcel EW's ([host/ew.md](../host/ew.md), section 6).
   *Restated by the lead at round 10's close:* E2W's card day has run, as D10 of v1.1's card day on 2026-12-15, on `img-v11a` (s16x1, 100 MHz). Both forms' runs were IDENTICAL. The full form's part from the card's reads was this page's part entry by entry, and its judge's output this page's byte for byte: `== E2W VERDICT short: PASS` and `full: PASS` ([CARD-v11.md](CARD-v11.md); WB14). That is bit identity on one card. The gain of +0.22302 stays this page's software result: the card gave it again and added nothing to it.
2. **One part, one seed.** V3 to V5 rest on one training draw of each learner's set.
3. **One colour, one pulse, one noise level, one profile (s16x1).** The colour's law is of order 2, the learner's own order, so the law it fits can be the truth. Real noise need not be so: that is E3W's ([E3W-software.md](E3W-software.md)).
4. **The drift's direction and its frame are known in advance,** and the resets' frames are the layout's. Nothing here is real data.
5. **Every set is judged on one held-out stretch,** and the curve's points share it, so their errors are correlated.
6. **No control was planted on this run's part.** C1, C7 and C8 fail V4 on the short form in the gate, and none was made on the full part. V5 is C1's check, made on this run's own v1.0 set. C14's case, an unmade update, did not arise: 0 of 9 points.
7. **What holds this page's figures:** `tests/test_e2w_full_run.py`. It holds the two committed files to their SHA-256 and runs the tree's judge on the committed part, requiring the committed output byte for byte. It does not run the part again.
8. **The result is of one definition.** When `spec/undertone.toml` next changes, the judge will refuse the part for its hash, and the test then skips, by name, `E2W-RECORD-STALE`, once it has held that the hash is the judge's only reason. A control in the same file changes one comment line of the definition and requires that skip.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| WB1 | The part and the judge's output under `docs/studies/e2w/` are the run's: the part byte for byte (e07dd496...), the run's `parts.sha256`; the output (33cc5dbe...) the judge's 32 lines of `e2w.log`, each of which ended CR LF there, with LF line ends | MEASURED | `sha256sum` of the run's files and the committed files, 2026-12-14; the round's scratch `SWREC/check_run.py`; `tests/test_e2w_full_run.py` holds both | that test |
| WB2 | Every count, efficiency, d, law, standard error, gain, z and verdict of "The result" and the two curve tables | READ | [e2w/judge-output.txt](e2w/judge-output.txt), line for line | that file |
| WB3 | The instruments' values, the resets, the probe and v1.0's sets equal to v1.0's two calls at every update | READ | [e2w/ew-e2w-part.json](e2w/ew-e2w-part.json): `flags`, `probe`, `training_replay_differ`, `epoch_ranks`, `peak_offsets`, `resets_made`, `order0` | that file |
| WB4 | The named set's own figure 0.37211; each set's own figure against its prediction, from t = 13 on within 0.0071 and at or above it, +0.0191 at t = 12, +0.0090 at t = 11, -0.0124 at t = 7; v1.0's -0.0347 to +0.0336 | COMPUTED | `test_ew_judge.result` on the committed part, its `own` figures less ew.md's table (the round's scratch `SWREC/figures.py`, 2026-12-14) | that function on that part |
| WB5 | The law at the named set, -0.40 and +0.43 of the predicted spreads | COMPUTED | (1.83206 - 1.8348) / 0.0069 and (-0.89948 + 0.9023) / 0.0066 | arithmetic |
| WB6 | The committed output is what the tree's judge prints for the committed part | MEASURED | `tests/test_e2w_full_run.py`, in the gate | that test |
| WB7 | The run: 12:36:44 to 12:41:19 on 2026-12-14, the recordings to 12:37:37, the part to 12:41:18; at 4f2a80f under the definition 2f704b5f...; each step exit 0; the worktree's status empty | MEASURED | the run's `e2w.log`, `commit.txt` and `status.txt`, kept in the round's folder and not committed; the lead's ledger, 12:37 and 12:58 | that log |
| WB8 | The 245 recordings, 13,537,280 frames and 27,088,280 bytes, are the committed listing: each header's hash and each payload's SHA-256 the listing's, and the log's printed listing equal to it | MEASURED | the round's scratch `SWREC/check_run.py`, 2026-12-14, on the run's `e2w-recordings/` against `vectors/ew/recordings.json`; `du -b` | the files read again |
| WB9 | The prediction: the named set 0.371905, its draws' mean 0.3718, P10 to P90 0.3711 to 0.3725; the law a1 1.8348 +- 0.0069, a2 -0.9023 +- 0.0066; v1.0's set fails REACHES with probability 1.0000; the curve's figures at both orders | ESTIMATE | [ew.md](../model/ew.md), "The prediction", EW7, EW9 and EW10 | this run, which measured WB2 and WB4 |
| WB10 | The seed, the injection sets and the prediction were committed in `a626da1` at 2026-12-10 06:10:36, the recordings' hashes in `10bd0b8` at 06:13:20, before the run | READ | `git log` of `vectors/ew/` and `tests/test_ew_e2w.py` | another commit time |
| WB11 | E2K's reset learner in this colour: -0.00548 over the frozen model, z -2.09 | READ | [E2K-software.md](E2K-software.md), T3 and EK2 | that page |
| WB12 | T2: a learner that whitened perfectly finds about 0.3719 at 4,096 windows a label | ESTIMATE | [R10's plan](../plans/R10-v1.1-the-learner-that-whitens.md), T2 | this run's named set, 0.37211 by its d |
| WB13 | EW's gate and verifiers before the run: the second size at `a59d222`, the first size at `4f2a80f` with 15 skips by name | READ | [ew.md](../model/ew.md), EW28 to EW32; the lead's ledger, 2026-12-11 05:59 and 09:32 | those records |
| WB14 | *The lead's, round 10's close.* E2W on the card, 2026-12-15, D10, on `img-v11a` (d12f8e5, s16x1, DATA_CLK 100 MHz): short and full forms, 4 and 7 runs IDENTICAL, the probe solving `named-short.blob`, `named-full.blob` and `named0-full.blob` at all 64 taps, s-changed SEEN at record 100,016, the full form's card part this page's part entry by entry and the judge's output on it this page's byte for byte, PASS both | READ | [CARD-v11.md](CARD-v11.md), D10 and RV14; [r10-records/e2w/](r10-records/e2w/) | the record with another line |
