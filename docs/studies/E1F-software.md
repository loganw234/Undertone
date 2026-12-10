# Stage E1 cast for the fabric's learner, in software: the full run

The design D0, section 8, stage E1: "The coefficients start blank. Labels come from the injector. *Shows:* whether the learner reaches E0's efficiency, and how many labelled windows it takes." [E1-software.md](E1-software.md) is that stage with round 2's host-side trainer. **This page is the same stage cast for the learner the fabric holds:** the model's learner of [lrn-b.md](../model/lrn-b.md), starting blank, making its set at an update the host names at the training's end, and committing it 8,192 frames later, as the fabric's F allows; its held-out stretch after the commit and an 8,192-record probe. It is the authority the card's records of E1 with the fabric's learner will be held to word for word. **No fabric is in it, and nothing here is evidence about fabric.** *Restated by the lead at round 8's close (2026-12-03):* the card's records of that run were held to it on 2026-12-03 (limit 1, restated there).

The experiment, its comparison rules, its windows, its probe and its judge are parcel E1F's, in `tests/test_e1f_learn.py` and [e1f.md](../model/e1f.md). They were fixed before any run: E1F's design and the lead's ruling on it (the round's ledger, 08:09 to 08:13), the seeds checked and the injection sets hashed and written in E1F's ledger at 10:49 and 10:50, and the reported model named. The run is the lead's. This page is the record of the run.

## The result

**PASS: the fabric's learner reaches E0's efficiency.** The judge's verdict line: `== E1F SOFTWARE VERDICT: PASS, the fabric's learner's named set is inside the tolerance of E0's efficiency`.

The model named before the run: the learner's set made at 2,097,152 from 16,384 truth records (32,768 labelled windows) and committed at 2,105,344, epoch 1. On 100,000 held-out injections of `e0` from frame 2,113,536, at its own threshold measured from 300,000 signal-free reads at a false-alarm rate of 0.01:

| | found | efficiency | against its own D8 figure | against E0's figure |
|---|---|---|---|---|
| **the learner's set, named** | 50,010 | 0.50010 | 0.4996, +0.15 se, inside | **0.5003, -0.05 se, inside** the tolerance of 0.01258 |
| E0's matched filter, the baseline, at its own measured threshold | 50,191 | 0.50191 | | 0.5003, +0.53 se, inside |
| E0's matched filter at D8's own threshold | 49,981 | 0.49981 | | 0.5002 at a false-alarm rate of exactly 0.01, -0.25 se, inside |

E0's figure is D8's for the matched filter at the false-alarm rate a measured threshold gives, 3,001 / 300,001 (0.5003 to four places; the judge's reported-model line gives 0.50026).

- **Against the first-order prediction** made before the run ([e1f.md](../model/e1f.md)): the set's cosine with the pulse 0.99931, against the predicted 0.99928; INSIDE E0's figure, as predicted.
- **The paired cost** of the learner's set against the matched filter on the same injections, each at its own threshold: +0.00181, se 0.00088 (pairs 0.00036, thresholds 0.00080); its coefficients predict +0.00064, +1.34 se. Reported, not in the verdict.
- **The thresholds:** 1,592,991,761 for the learner's set and 1,592,223,571 for the matched filter, each with 3,000 of 300,000 signal-free reads above it; 2,872 positions are above for both.
- **E1's own named model,** part 5 of [E1-software.md](E1-software.md), found 49,492 of 100,000 (0.49492, -1.70 se) under another seed: another draw, not a paired comparison.

Beside it, from the same run:
- **The instrument:** no flag raised; the records before H are the blank set's to 2,105,343 and the named set's from 2,105,344, each the statistics' filter of its frames, none differing; no score other than 0 while blank; every read of the named set identical to the statistics package's own filter; the core equal to the matched filter on the first 256 test trials; the set's peak at the truth index + 63; a rate of 0.01 in 300,000 reads COUNTED.
- **The learner's set is E1's trainer's** on the same windows: one blob, 6ce44626..., counts 16,384 and 16,384, none skipped.
- **The probe:** the 8,192 records from 2,105,344 under the named set have rank 64, and the set solved from their scores is exact on all of them and equals the named set. So the set is fixed by score words alone, as the card's judge will need. *Restated by the lead at round 8's close (2026-12-03):* on the card day the judge solved the set from the card's own score words, records 2,105,344 to 2,113,535, and it was the named set at all 64 taps (EH9).
- **The script:** `update(2,097,152)` at 0 and `commit(2,105,344)` at 2,098,432, each taken; the update made from 16,384 windows a label; epoch 1 from 2,105,344; the last window taken at 2,097,152.
- **The experiment** as the file states it: one part, its committed injection set, the reported model named before the run.

The judge's whole output is [e1f/judge-output.txt](e1f/judge-output.txt), and the part it read is beside it.

## How it was run

- **The commands:** `python tests/test_e1f_learn.py --full --out e1f-part.json`, then `python tests/test_e1f_learn.py --judge e1f-part.json`, from the lead's script `e1f_full.sh` in the round's folder, gated on the TimeSheet (FREE at 12:37:19).
- **The run:** 12:37:21 to 12:45:20 on 2026-12-02, **7 minutes 59 seconds for the part**, against E1F's ESTIMATE of 8 to 12 minutes, a second under it. The part exited 0, and the judge exited 0 and printed PASS. It ran on the desktop beside other work of the round's, under the lead's booking B0608 (shared): the time is no timing beyond that load.
- **The tree:** a `git archive` export of E1F's READY commit `4897f7c905c58923bfe576db71d6a6b8a3436ddf`, under round 8's definition, 7f0620d6....
- **The seed,** 2026120200, and the injection set's digest, 59043120..., were fixed in E1F's design and its ledger before any run. The judge refuses a part on another set.

*Restated by the lead on 2026-12-10, in round 10:* **the part was made a second time, and the part under `docs/studies/e1f/` is now that run's.** Round 10 added the learner's order to the definition: `lrn_order` at 0xD58, `lrn_cap_order` at 0xD5C, and the refusals LEARN_ORDER and WHITEN_LAW (`4c21eeb`). The judge refused the first part for its hash, and the gate skipped by name, `E1F-RECORD-STALE`. The second run was from 09:29:43 to 09:41:26 on 2026-12-10, 11 minutes 43 seconds beside other runs, on a `git archive` export of `b8a4f2cb3c754962512e024aca57004ae135a870` (`parcel/LRN-W`, which carries round 10's definition from `lead/r10-spec`, `4c21eeb`), under the definition 2f704b5f..., booked (B1038); the part exited 0 and the judge printed PASS. The part equals the first in every field but `spec_sha256`, and the judge's output is the committed one, byte for byte. Each figure stands, now under round 10's definition. Files under `model/` changed with it (LRN-W's order: `model/learner.py`, `model/whiten.py`, `model/run.py`); nothing under `learn/` or `stats/` changed. These runs use order 0, which LRN-W holds to be v1.0's learner word for word, and the equality of every field but the definition's hash measures that for these runs.

## What stands behind it

The parcel's gate passed on its READY commit: the first size, run `20261202-121922-2aba270`, with the round's fifteen skips by name. Its tests held the short form, every comparison rule with its control, and twenty-seven one-place faults, each found ([e1f.md](../model/e1f.md)). **The run came before the parcel's verifier reported:** what the verifier finds is answered in the parcel's work, and a change that moves a figure of this page sends the run back.

## Which authority this rests on

The statistics package: D8, and the tolerance for a count out of 100,000 at a threshold measured from 300,000 signal-free scores. The scores are the model's. **It is a sensitivity result for the learner the fabric holds. It is not evidence that any fabric is correct.** The card's run of E1 with the fabric's learner will be held to this part's records; its sensitivity adds nothing to this page. *Restated by the lead at round 8's close (2026-12-03):* it was held so, and adds nothing (limit 1).

## Limits

1. **Software only.** Nothing of it has run on the card. The card's run is a later card day's, its cases and judge parcel E1F's ([e1f.md](../model/e1f.md), "The card's side"). *Restated by the lead at round 8's close (2026-12-03):* the card's run was made on 2026-12-03, on the image of `174246a` at 100 MHz ([rtl/krnl.md](../rtl/krnl.md), K46), with this run's committed part as the full form's software part. Both forms PASS: the short form's three runs and the full form's eight were each the model's record for record; in the learner's first piece the update and the commit were each taken as the model's, the learner's registers 20 of 20 the model's, and the probe's set, solved from the card's own score words, the named set at all 64 taps; and E1F's judge on the card's reads gave E1F's verdict PASS, the software's (the round's ledger, 2026-12-03 08:30 and 08:36; [CARD-r8.md](CARD-r8.md); EH9). So the fabric's learner made its set on the card, and it was the model's. That is bit identity. This page stays software only: the card's run adds nothing to its sensitivity.
2. **One part, one seed.** The verdict rests on one draw of the named model. Its figure and E1's part 5 (0.49492) are two draws under two seeds, not a paired comparison.
3. **A learner short of the matched filter by less than the tolerance passes,** 0.01258 at this size (E1's limit 2). The first-order prediction put the named model 0.0007 short; the paired cost is the sharper figure, and is reported, not judged.
4. **One count.** How many windows the fabric's learner needs is E1's curve, not measured here.
5. **What holds this page's figures:** `tests/test_e1f_full_run.py`. It holds the two committed files to their SHA-256 and runs the tree's judge on the committed part, requiring the committed output byte for byte. It does not run the part again.
6. **The result is of one definition.** When `spec/undertone.toml` next changes, the judge will refuse the part for its hash, and the test then skips, by name, E1F-RECORD-STALE, once it has held that the hash is the judge's only reason. A control in the same file changes one comment line of the definition and requires that skip.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| EH1 | The part and the judge's output under `docs/studies/e1f/` are the run's: the part byte for byte (69ac9d6f...), the output with each line end made a line feed (9983499771da..., the run's own file 737766c9... with eleven CR bytes) | MEASURED | `sha256sum` of the run's files, printed by the lead's script at 12:45:22, and of the committed files, 2026-12-02 12:45; `tests/test_e1f_full_run.py` holds both | that test |
| EH2 | Every count, efficiency, standard error, threshold and figure of "The result" | READ | [e1f/judge-output.txt](e1f/judge-output.txt), line for line, and [e1f/e1f-part.json](e1f/e1f-part.json) for the thresholds, the shared positions and the blob's hash | those files |
| EH3 | The committed output is what the tree's judge prints for the committed part | MEASURED | `tests/test_e1f_full_run.py`, in the gate | that test |
| EH4 | The run: 12:37:21 to 12:45:20 on 2026-12-02, 7 minutes 59 seconds, on an export of 4897f7c under the definition 7f0620d6...; the part exit 0, the judge exit 0 | MEASURED | the run's log (`e1f_full.out`), kept in the round's folder and not committed | that log |
| EH5 | The set's cosine with the pulse is 0.99931 | COMPUTED | `d_learned` / `d_matched` of the committed part, 2.3252658580539145 / 2.3268642067172336 | arithmetic |
| EH6 | The first-order prediction, 0.99928 and 0.4995 at 16,384 records, INSIDE E0's figure, was made before the run | READ | [e1f.md](../model/e1f.md), row G12, and E1F's design in the round's ledger, 08:09 | that page's history |
| EH7 | The seed and the injection set's digest were fixed before any run | READ | E1F's ledger, its entries of 10:49 and 10:50; `vectors/e1f/injection_sets.json` | that ledger |
| EH8 | E1F's ESTIMATE for the part was 8 to 12 minutes of one core | READ | [e1f.md](../model/e1f.md), row G8 | that page |
| EH9 | *The lead's, round 8's close (2026-12-03).* The card's run of this experiment, 2026-12-03, on the image of 174246a at DATA_CLK 100 MHz: the short form's 3 runs and the full form's 8 IDENTICAL; f-learner-p0's update at 2,097,152 and commit at 2,105,344 each taken, as the model's; registers 20 of 20; the probe, records 2,105,344 to 2,113,535, rank 64, the set solved from the card's score words the named set at all 64 taps; E1F's verdict on the card's reads PASS, the software's; `== E1F CARD VERDICT short: PASS` and `full: PASS` | READ | the round's ledger, `lead.md`, 2026-12-03 08:30 and 08:36; [e1f.md](../model/e1f.md), G23; [CARD-r8.md](CARD-r8.md) | that record |
| EH10 | A second run on 2026-12-10, 09:29:43 to 09:41:26, on an export of b8a4f2c under round 10's definition, 2f704b5f...; the part exit 0; the judge PASS. Its part equals the first in every field but `spec_sha256`, and the judge's output is the committed one byte for byte once its line ends are LF | MEASURED | the run's log (`reruns_r10.out`) and the lead's `reruns_r10.sh` and `put_records_r10.py`, whose log is kept in the round's folder and not committed; the lead's ledger, round 10; `tests/test_e1f_full_run.py` holds both files | that log; that test |
