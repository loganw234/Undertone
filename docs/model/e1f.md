# Stage E1 cast for the fabric's learner, in software and for the card: `tests/test_e1f_*.py`, `hw/e1f/`

Written by parcel E1F in round 8, 2026-12-02, from its design as the lead ruled it (the round's ledger: E1F.md, the design of 08:09 and its corrections of 08:12; the lead's ruling of 08:13 in `lead.md`, with every ask as recommended, and the ruling X2 on PROV's design, the same minute; the ledger is not in the tree). Labels are those of [the design D0](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure on this page is in the register at the end, with the command or test that prints or holds it, or the file it is read from.

## What this is, and what it is not

[Stage E1 in software](lrn-a.md) is round 2's: the host's trainer makes the set from the training stretch, and the hand-over commits it at A, the training's end. [Stage E1 on the card](../studies/CARD-e1.md) ran that run's sets, loaded by the host. **The fabric's own learner has made sets on the card** ([CARD-learn.md](../studies/CARD-learn.md), [CARD-r7.md](../studies/CARD-r7.md)), **but E1 with it has not run.** Two things make the fabric's E1 another run than round 2's:
- the fabric's learner makes its set at an update the host names and commits it no earlier than F = 256 frames after ([lrn-b.md](lrn-b.md));
- the card's host places each operation inside a window of next indexes, not at an index ([lrn-c.md](../host/lrn-c.md), section 3).

*Restated by the lead at round 8's close (2026-12-03):* E1 with the fabric's learner has now run on the card, both forms PASS (the restatement after "Only the short form has been run", below; G23).

**This page is that run:** E1's experiment cast for the fabric's learner, in software, and the card's side of it. Its records are the authority the card's records are held to, word for word. Round 2's result ([E1-software.md](../studies/E1-software.md)) is not.

Four things are here.
1. **The experiment** (`tests/test_e1f_learn.py`), with a short form the gate runs, a full form the lead runs, and a judge. Its checks are E1's, imported from `tests/test_lrn_a_e1.py` and called unchanged, and its split run and probe are E2F's, imported from `tests/test_e2f_drift.py`.
2. **The script and its windows, and its faults** (`tests/test_e1f_script.py`).
3. **The card's cut and the probe** (`tests/test_e1f_cut.py`).
4. **The card's side** (`hw/e1f/e1f.py`, `hw/e1f/box_e1f.sh`, `tests/test_e1f_card.py`, `tests/test_e1f_box.py`): the cases, the model's expectations, the judge, the box's script. E2C's code is imported where it fits, and E2C's stand-in runs the first size's card.

**What a pass here is evidence of.** Sensitivity, by D8's authority, in software, for the learner the fabric holds: one pulse (`e0`), one noise level, `s16x1`. **It is not evidence that the fabric is correct**, and nothing of it has run on the card. The card's result will be bit identity against this run, and adds nothing about sensitivity to it.

**Only the short form has been run,** in software and through every step of the card day with E2C's stand-in for the card: there `== E1F CARD VERDICT short: PASS`, and E1F's verdict on the stand-in's reads PASS, the software's (G19). The full run is the lead's, under the round's definition. Every figure here about the full run is COMPUTED or an ESTIMATE, and says so. Nothing of E1F has run on the box or the card.

*Restated after the lead's full run (2026-12-02):* **the full run was made, and it passed:** on an export of E1F's READY commit `4897f7c`, under round 8's definition (7f0620d6...), 12:37:21 to 12:45:20. The named set found 50,010 of 100,000, against E0's figure -0.05 se, INSIDE; the probe solved it exactly from its scores. Its record is [E1F-software.md](../studies/E1F-software.md), with `docs/studies/e1f/` and `tests/test_e1f_full_run.py`, where its figures are (G21). The figures here stand as what was worked before it. Nothing of E1F has run on the box or the card.

*Restated by the lead at round 8's close (2026-12-03):* **the card ran both forms on 2026-12-03,** on the image `l-r8a`, a full link of `174246a` at DATA_CLK 100 MHz ([krnl.md](../rtl/krnl.md), K46), through `hw/e1f/box_e1f.sh` and this page's cases, expectations and judge; the full form's software part was this run's committed part (the round's ledger, `lead.md`, 2026-12-03 08:30 and 08:36; [CARD-r8.md](../studies/CARD-r8.md); G23).
- **The short form:** s-learner, s-matched and s-moved, each IDENTICAL by its records' SHA-256. s-moved first differed from s-learner's model run at record 139,264, in the score, as predicted. Every tap of the learned set was the model's. E1F's verdict on the card's reads was PASS, the software's: `== E1F CARD VERDICT short: PASS`.
- **The full form:** its eight runs, each IDENTICAL. In f-learner-p0 the update and the commit were each taken, as the model's were, inside their windows, and the learner's registers at the end were 20 of 20 the model's. The blank stretch was the blank set's. The probe's set, solved from the card's own score words, was the model's named set at all 64 taps, and gave the card's score at all 8,192 records. The named and matched reads, 400,000 each, were each the continuous stream's. E1F's verdict PASS, the software's: `== E1F CARD VERDICT full: PASS`.
- So the set the fabric's learner made on the card is the model's. That is bit identity, on one card, in `s16x1`, at 100 MHz. **This page's sensitivity result is still software's** (limit 4): the card's records give it again and add nothing to it. The first size still holds the card's side through E2C's stand-in (limit 17): the card day is no test of the gate's.

## Where it sits

| file | what | imports |
|---|---|---|
| `tests/test_e1f_learn.py` | the plan, the script and its windows, the run, the probe and the trainer's equality, the part, the judge, `--full` and `--judge`; rules 1 to 5; the short form | the model (`model.run.learning`), the statistics, `learn/`, `hw/lrnc/windows.py`, E1's and E2F's scripts |
| `tests/test_e1f_script.py` | the windows at their edges; each operation outside its window; the script's faults; the end counts; the split against one `learning` call | the model, this parcel's experiment |
| `tests/test_e1f_cut.py` | the card's cut (`card_pieces`); the pieces' reads; the probe's tests | the model, `hw/e1c/cut.py`, `hw/e0c/pieces.py`, this parcel's experiment |
| `hw/e1f/e1f.py` | the cases, the expectations, the judge, a day through the stand-in (desktop) | the model, the statistics, E1's and this parcel's experiment, `hw/e2c/e2c.py`, `hw/e1c/cut.py`, `hw/e0c/pieces.py`, `hw/lrnc/windows.py` |
| `hw/e1f/box_e1f.sh` | the card day's script on the box | nothing of Python's but `hw/e0c/run_piece.py`, `hw/manifest.py` and `python3 -c` with `json` and `sys` |
| `tests/test_e1f_card.py`, `tests/test_e1f_box.py` | the card's side at a small plan through E2C's stand-in; the box script's text | `hw/e1f/e1f.py`, `hw/e2c/standin.py`, E2C's statistics floor |
| `vectors/e1f/injection_sets.json` | each form's injection set, hashed before any run | written by code that imports nothing of the project |
| `tests/test_e1f_full_run.py`, `docs/studies/e1f/` | the lead's full run's part and judge output, held by their SHA-256 and the tree's judge; E1F-RECORD-STALE (added after the run) | this parcel's experiment |

Nothing of `model/`, `learn/`, `stats/`, `host/`, `spec/`, `rtl/`, `hw/e2c/` or `hw/lrnc/` changed. The tests claim the gates `comparison-rules`, `statistics` and `replay`, which have rows already, so `tests/gates.toml` gains none (the lead's ruling, ask 6). The card's side uses E2C's refusal class and names; no name is new.

## The experiment

Profile `s16x1`, sigma 1477/1, `e0` at amplitude 1/1, 64 taps, a false-alarm probability of 0.01, a trial every 128 frames with its pulse at frame 64 of the 128: all E1's, imported.

| stretch of a part's one stream | frames | what is in it |
|---|---|---|
| training | 0 to E - 1, E = 128 N | N trials of `e0`, truth at 64 + 128 i; the core runs the blank set, epoch 0 (E1's) |
| the commit's wait | E to c - 1, c = E + 8,192 | no injection; records under the blank set, epoch 0, score 0 |
| the probe | c to H - 1, H = E + 16,384 | no injection; 8,192 records under the named set, epoch 1 |
| H, calibration | H to B - 1, B = H + 64 m1 | no injection; m1 reads |
| H, test | B to L - 1, L = B + 128 n | n trials of `e0` at B + 64 + 128 i |

In the code `p["A"]` is H, so that E1's functions hold rule 2 at H + 63, as E2F's do.

| form | N | E | c | H | m1 | n | B | L | truth records | reads in H | m | seed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| the short form, in the gate | 1,024 | 131,072 | 139,264 | 147,456 | 8,000 | 4,000 | 659,456 | 1,171,456 | 5,024 | 16,000 | 12,000 | 2026120201 |
| the full run, the lead's | 16,384 | 2,097,152 | 2,105,344 | 2,113,536 | 200,000 | 100,000 | 14,913,536 | 27,713,536 | 116,384 | 400,000 | 300,000 | 2026120200 |

Each L is E1's own part's L and 16,384 more: E1's short form is 1,155,072 frames, its part 5 27,697,152.

**The learner** is `model.learner.Learner`, run by `model.run.learning` from the blank set (`learn.handover.blank_blob`) at epoch 0, with update time 256 and count width 32, the definition's. The fabric takes the blank set: LRN-C's flow ran from it on three card days.

**Its two operations,** in the host's order:
- `update(E)`, placed at 0, the first operation, as LRN-C's flow and E2F's first update;
- `commit(c)`, placed at its window's lo + 1,024, E2F's guard.

**Why the update is at E.** The last training record is at E - 64, and its label-1 window, frames E - 64 to E - 1, is judged when the next index is E. The model makes an update at u after every window judged at u (`Learner._at`). So the update at E is of all 2N windows. An earlier u loses the last record's windows (the control "the update a trial early"). A later u, named in time, makes the same set: no window is judged from E + 1 until a test trial's label 0 at B + 64 (limit 2).

**Why c = E + 8,192, the guard 1,024 and a probe of 8,192.** E2F's figures, unchanged (e2f.md, F15): the commit's window [E + 256, c] leaves a margin of 6,912 frames after its placement, E2F's least margin, which E2C's card day met with 6,249 to 6,333 left. Nothing follows the commit, so a longer wait would cost only frames. The probe's first 64 records fix the set; the rest check it exactly. H is a multiple of 128.

**The truth the learner is handed.** In the software run, the training's alone, by E2F's split: `model.run.learning` over [0, H), then the same learner's core alone over [H, L), through a second `model.inject.inject` call with the held-out schedule moved to H, its frames the same source's. On the card the learner is handed every truth record; its windows of held-out trials go into sums no update reads (limit 8).

**The named model,** before any run: the learner's set made at E from the N training records' 2N windows, committed at c, epoch 1, its figures the core's own reads in the stream from H + 63. For the full run that is 16,384 truth records, E1's named count; for the short form 1,024. **Reported beside it,** E1's own: check 2 against D8 for its own integers; the baseline, E0's matched filter on the same held-out frames at its own measured threshold (INSIDE required, as E1's), and at D8's own threshold; the paired cost against it, reported and not in the verdict. **No curve:** E1's six parts stand as E1's curve (ask 3).

**The verdict:** PASS when every one of these holds:
- the part is the stated experiment;
- E1's verdict holds for it: no flag, every read the statistics' own, the core equal to the baseline on its first 256 test trials, the named model INSIDE its own D8 figure, the baseline INSIDE, and **the named model INSIDE E0's efficiency (check 3)**;
- the records before H are the blank set's to c and the named set's from c, the statistics' filter of their frames, each with its index and flags 0;
- the probe's 64 windows have full rank and solve to the named set, exact on all 8,192;
- the named set is E1's trainer's hand-over of the same windows.

## The counts, against E1's software learner's

E1's trainer (`learn.trainer.train`) takes 2N windows in E1's layout and refuses none. The fabric's learner, by lrn-b.md's table:
- label 0 of the record at j: START needs j < 64, and the first j is 64; BUSY needs j - p < 128, and records are 128 apart; FULL needs a count of 2^32 - 1;
- label 1: BUSY needs j - p < 64 or q - j < 64.

None holds, so it takes N windows a label and skips none: **exactly the windows E1's trainer takes. By lrn-b.md's equality (L2) its set is the trainer's hand-over of them, word for word.** `evaluate` works the trainer's set from the kept training frames and the part records both hashes; the verdict requires them equal. A layout where they would differ (records closer than 128, a first record below 64) is caught by `run_reasons`, which requires START, BUSY and FULL 0 and the counts N and N at the update.

## The script and each operation's window

The windows are lrn-c.md section 3's rule, by `hw.lrnc.windows.rule`, handed every operation taken and the update made.

| form | operation | placed at | window | margin |
|---|---|---|---|---|
| short | update(131,072) | 0 | [0, 131,072] | 131,072 |
| short | commit(139,264) | 132,352 | [131,328, 139,264] | 6,912 |
| full | update(2,097,152) | 0 | [0, 2,097,152] | 2,097,152 |
| full | commit(2,105,344) | 2,098,432 | [2,097,408, 2,105,344] | 6,912 |

**Every placement inside its window gives the same run,** by lrn-c.md's argument. Held:
- on the short form's own [0, H), both operations at their lo at once and at their hi at once: the experiment's own records, outcomes and set;
- on a small plan (8 trials, the commit 384 frames after the update, the guard 32, a probe of 128): each operation alone at its lo and its hi; and one index outside, on each side, refused as the window names it, the run another first at the commit's record.

**The learner's registers at a run's end,** for the card's expectations, by the window rules and held on the small plan: a learner given every truth record ends with each count the training's N and every test trial's n, nothing skipped, one set made; given the training's truth alone, N.

## The comparison rules, as a gate

| rule of the design's section 8 | what holds it | its control, and what it showed |
|---|---|---|
| 1. the injection set is fixed and committed, with its hash, before the run | `vectors/e1f/injection_sets.json`, two digests worked by code that imports nothing of the project and written in the round's ledger at 10:50, before any run of the experiment; held against `model.records.digest` and E1's `independent_digest`; a run digests its schedule (E1's `check_injection_set`, handed E1F's file) before a frame source is made | eight other sets, each refused INJECTION_SET before a frame source was made: E1's own short set (the same 5,024 records, its test trials 16,384 frames earlier: the check is of the set, not its count); one amplitude changed; one index a sample later; one injection dropped; one added; the full form's set; the test trials a trial late; none. And a plan with no committed set, refused the same |
| 2. the stream is split by time | the one update at E; the learner's last taken window judged at E; every window judged a training record's; the commit at c, before H; every figure from records at or after H + 63, every read of epoch 1 | records at 147,518 (H + 62), 147,455 (H - 1), 139,264 (the commit, the probe's first), 131,135 (E + 63, E1's own first read) and 131,071 (E - 1), each refused TRAINED_ON; the record at 139,264 handed to E1's `hits` with E1's A = 131,072 is not refused, so the start tested is H. On the small plan, a second update at B + 192, the learner given every truth record, takes (10, 9) windows, held-out ones among them, and the judge names its outcomes, its updates, its last window (8,704) and its counts ([16, 16]) |
| 3. a threshold for each weight epoch; models compared at an equal false-alarm rate | each entry's threshold from H's m signal-free reads under its own weights, naming its epoch (E1's `threshold_record`); E1's `compare_at_equal_rate` | four pairings at one shared threshold refused UNEQUAL_FALSE_ALARM_RATE, with 11, 533, 131 and 112 of 12,000 above where an equal rate is 120 (the matched filter's first half at the matched filter's threshold and the reverse; the named model at the matched filter's and the reverse); the matched filter's epoch-0 threshold on the named model's reads, THRESHOLD_STALE; reads of two epochs, THRESHOLD_MIXED |
| 4. a rate below D10's floor is labelled | E1's `rate_label`: 0.01 in 12,000 reads is twelve times the floor, in 300,000 three hundred | a part calling a rate of 5e-4 counted is not as stated: "a false-alarm probability of 0.0005 is below the floor of 10 crossings in 12000 scores, and is called counted" |
| 5. the reported model is named before the run | the learner's set made at E, epoch 1; `report` refuses any other, and a part naming another is not as stated | the matched filter, a set made a trial early, the update's index as a string, epoch 0 and E1's trainer, each NOT_THE_NAMED_MODEL; a part naming the set a trial early is not as stated, and its report is refused |

## The first-order prediction, and what the short form found

**The prediction** is first order, from `e0`'s integers and sigma, and was made before any run (the design, the round's ledger, 08:09); it judges nothing. It is E1's own formula ([lrn-a.md](lrn-a.md), L2), cos^2 = d^2 / (d^2 + 2 T / N), since the fabric's set is E1's trainer's on the same windows. `test_e1f_learn_the_setup_is_the_one_stated` works it again from the integers and holds it to the design's figures.

| | the short form, predicted | the short form, measured | the full run, predicted | the full run, measured (the lead's, after this table's first three columns) |
|---|---|---|---|---|
| truth records | 1,024 | | 16,384 | |
| the set's cosine with the pulse | 0.98865 | 0.98631 | 0.99928 | 0.99931 |
| D8 for the set, at a false-alarm probability of 0.01 | 0.4897 | | 0.4995 | |
| short of E0's 0.5002 by | 0.0105 | | 0.0007 | |
| found | | 2,023 of 4,000, 0.5058 | | 50,010 of 100,000, 0.50010 |
| check 2, against D8 for its own integers at the measured threshold's rate | | 0.4887, +1.09 se, INSIDE | | 0.4996, +0.15 se, INSIDE |
| check 3, against E0's efficiency at that rate (0.5014 short, 0.5003 full) | INSIDE | +0.27 se, tolerance 0.0628, INSIDE | INSIDE, about 0.22 se low | -0.05 se, tolerance 0.01258, INSIDE |
| the matched filter on the same frames | | 2,046 of 4,000 at its measured threshold, +0.64 se, INSIDE; 2,042 at D8's own | | 50,191 of 100,000 at its measured threshold, +0.53 se, INSIDE; 49,981 at D8's own |
| the paired cost against it | +0.0105 | +0.00575, se 0.00875; its integers predict +0.01271, -0.80 se | +0.0007 | +0.00181, se 0.00088; its integers predict +0.00064, +1.34 se |

*Restated after the lead's full run (2026-12-02, 12:37:21 to 12:45:20, on an export of `4897f7c` under round 8's definition): **PASS**, `== E1F SOFTWARE VERDICT: PASS, the fabric's learner's named set is inside the tolerance of E0's efficiency`, as predicted. Its record is [E1F-software.md](../studies/E1F-software.md), where its figures are (G21); the figures above it in this table stand as what was worked before it.*

- **The thresholds:** 1,614,412,632 for the learner's set and 1,593,817,752 for the matched filter, each with 120 of 12,000 signal-free reads above it; 99 positions are above for both.
- **The instrument:** every record's flags 0; the records before H the blank set's to 139,263 and the named set's from 139,264, the statistics' filter of their frames, none differing; no score other than 0 while blank; the named set E1's trainer's hand-over of the same windows (one blob, counts [1,024, 1,024]); every read the statistics' own; the core equal to the matched filter on its first 256 test trials; the set's peak at the truth index + 63.

**Read with its limits.** One draw under one seed. The set came out a little further from the pulse than the first-order figure: 1 - cos^2 is 0.0272 against the predicted 0.0226. **At this tolerance the short form cannot tell a learner at 0.4897 from one at 0.5002;** what it can tell is a learner that learned nothing or the wrong thing (the controls below). For the full run the first-order prediction puts the named model 0.0007 short of E0's figure, against a tolerance of 0.0126: **predicted INSIDE**, where E2F predicted its named model OUTSIDE its best filter's figure. A correct build fails the full run's check 3 about 8 times in 100,000 (ESTIMATE, first order: Q(4 - 0.0007 / 0.00315)).

## The probe

The fabric's set cannot be read, and the card's frames are the source's seeded noise and the injector's pulses. Under the matched-filter configuration a score is exactly its window times the coefficients (conventions CV2, CV4), so records whose windows have full rank fix the set. E2F's `probe` (`tests/test_e2f_drift.py`) works the rank and the solution modulo 2^61 - 1, and calls the solution exact only when every coefficient is in COEFF_MIN to COEFF_MAX and every record's score is its row times them in Python's integers (as restated after E2F's verifier). E1F's probe stretch is the 8,192 records from c to H - 1, under the named set, with no injection.
- **On the short form:** records 139,264 to 139,327 have rank 64; the set solved from them is exact on all 8,192 probe records and is the named set, coefficient by coefficient (its first four 2,096, 10,104, 145 and 17,034).
- **Each epoch's first windows:** the blank epoch's records 63 to 126 (their windows wholly in the stream) and the named epoch's first 64 each have rank 64. So bit identity before H shows both sets the fabric holds: the blank set loaded, and the set it made.
- **On the card,** the desktop hands `probe` the model's frames and the card's own records (judge line 6).

## The card's side

**No host change and no RTL change.** The learner's update and commit, a blob loaded at an epoch, and a learner's script are LRN-C's ([lrn-c.md](../host/lrn-c.md), section 2). E1F's runs name no reset. They use the source's noise table, as every card day so far: the lead holds RTL-R's design to that, a run with no replay register written taking the noise table exactly as today (the ruling of 08:13, ask 10).

**The runs, short form** (seed 2026120201):

| run | frames | first | blob, epoch | operations | truth fed | records, bytes |
|---|---|---|---|---|---|---|
| s-learner | 1,171,456 | 0 | blank, 0 | update(131,072) at 0; commit(139,264) at 132,352 | 5,024 | 24,600,576 |
| s-matched | 1,024,000 | 147,456 | the matched filter, 0 | | 4,000 | 21,504,000 |
| s-moved | 1,171,456 | 0 | blank, 0 | update(130,944) at 0; commit(139,264) at 132,352 | 5,024 | 24,600,576 |

3 runs, 3,366,912 frames, 70,705,152 bytes of records at 21 a record. **s-moved is the card's control** (ask 5): the update a trial early, its window [0, 130,944], made from 1,023 windows a label; the commit's window [131,200, 139,264]. Its records equal s-learner's model run's to record 139,263 and differ first at 139,264, the commit, in the score.

**The runs, full form** (seed 2026120200). One buffer holds 8,388,484 frames (`hw.e0c.pieces.MOST_FRAMES`). E1C's stated cut, with the learner's piece reaching its second bound as E2F's does, would make that piece 8,513,536 frames: refused, PIECE_LENGTH. So the held-out stretch is cut on the grid of 64 from H at **H, H + 64 x 96,000, B and B + 128 x 50,000** (`card_bounds`; ask 4):

| run | frames | first | blob, epoch | what it holds | truth fed |
|---|---|---|---|---|---|
| f-learner-p0 | 8,257,536 | 0 | blank, 0; the two operations | training, the wait, the probe, calibration reads 0 to 95,999 | 16,384 |
| f-learner-p1 | 6,656,000 | 8,257,536 | named, 1 | calibration reads 96,000 to 199,999 | 0 |
| f-learner-p2 | 6,400,000 | 14,913,536 | named, 1 | test trials 0 to 49,999 | 50,000 |
| f-learner-p3 | 6,400,000 | 21,313,536 | named, 1 | test trials 50,000 to 99,999 | 50,000 |
| f-matched-p0 | 6,144,000 | 2,113,536 | matched, 0 | calibration reads 0 to 95,999 | 0 |
| f-matched-p1 to p3 | as f-learner-p1 to p3 | | matched, 0 | | as above |

- 8 runs, 53,313,536 frames, **1,119,584,256 bytes of records.** The longest buffer, f-learner-p0's, is 8,257,536 x 32 + 3,968 = 264,245,120 bytes, inside a segment of 2^28.
- On the card, about 3 minutes for the full form and under 30 s for the short (ESTIMATE, G9).
- So the fabric's own committed set scores 96,000 of the 400,000 held-out reads in its own run, and the other 304,000 are under the named set loaded by the host, which the probe shows is the fabric's (E2F's arrangement, whose later pieces were all host-loaded).
- Each later piece's seed is `hw.e0c.pieces.seed_at` of its first frame, its schedule its records less that frame. The gate `replay` holds every piece's reads to the continuous stream's on a small plan under both profiles, with E1C's two controls and an off-grid cut.

**The counts at the end of a learner run, by hand** (COUNTS_BY_HAND otherwise): s-learner and s-moved 5,024 each (the nearest pair of records, the last training record at 131,008 and the first test record at 659,520, are 528,512 apart); f-learner-p0 16,384 each, its calibration holding no truth. START, BUSY and FULL 0; `lrn_made` 1, `lrn_unmade` 0, `lrn_early` 0; `lrn_update_at` 0; `lrn_refusal` none; `lrn_reset_at` 0; `lrn_status` made.

**The expectations** (`python hw/e1f/e1f.py expect`): E2C's method, block hashes and not records, in parts `learner`, `held-p<q>`, `stream`, then `join`. The learner part runs each learner run through `hw.lrnc.windows.run_script` from the blank set, then the form's own script over [0, H) with every operation at its lo and at its hi, each required to be the canonical run (EDGES_DIFFER). It refuses SCRIPT_LATCH, SCRIPT_WINDOW, COUNTS_BY_HAND and NAMED_SET as E2C's does. The join is the premise: every piece's samples, and every model read, the continuous stream's (PIECE_SAMPLES, PIECE_READS). The full form's are about 19 core-minutes, about 5 minutes as six processes, and about 62 MB on disk, most of it f-learner-p0's records before H, 44,384,256 bytes (ESTIMATE, G17); the model's records are not kept.

**The judge** (`python hw/e1f/e1f.py compare <cases> <runs> --form short|full`), on the desktop. Each line, and the verdict only when all hold:
1. **the premise,** `expect/<form>.json` EQUAL;
2. **each run's bit identity:** IDENTICAL by block hashes, or the first differing record and field; flags; every record and the PASS line;
3. **each operation of a learner run:** its outcome the model's, its bracket inside its window, the margin left (E2C's `ops_lines`);
4. **the learner's registers at the end,** 20 of 20 the model's (E2C's `registers_lines`);
5. **the blank stretch:** records 0 to c - 1 each its index, epoch 0, flags 0, score 0;
6. **the probe** on the learner's records [c, H): E2F's `probe` on the model's frames and the card's own score words, the named set at every tap, exact on every record;
7. **the reads of each model,** named and matched, every read of every piece the statistics' read of the continuous stream, with its epoch and flags 0;
8. **the short form's control,** s-moved IDENTICAL to its own model run, and different from s-learner's model run first at record c, in the score;
9. **E1F's judge on the card's reads:** E1F's own `evaluate`, handed the card's records before H, the card's named reads, the card's matched reads as the baseline's records, and the card's operations' outcomes; every field of the part the software part's, and E1F's verdict the software's;
10. `== E1F CARD VERDICT <form>: PASS`, exit 0; else FAIL and the first line that failed.

**The box's script,** `hw/e1f/box_e1f.sh`, is E2C's `box_e2.sh` with this round's folder, `/data/undertone-r8/e1f`, and the image's manifest checked first (the lead's ruling X2): before any run it runs `hw/manifest.py check` on the image and its build's manifest with the build's commit (`--commit`, parcel PROV's change, the lead's X1), then `hw/manifest.py control`, and refuses the day if either does not pass. The two are its sixth and seventh arguments. Since the check and the control run from the host tree, **a relative path for the image (its build folder) or the manifest is refused first**, before any other refusal and any run (after the verifier VE1F, its finding 4). `tests/test_e1f_box.py` holds the script to E2C's line for line but for these, and every refusal before any run. *Restated by the lead at round 8's close (2026-12-03), from the verifier VE1F2:* a relative host tree or cases folder is not refused; limit 19 states it.

**What crosses:**
- **desktop to box:** a `git archive` of `host/`, `model/`, `spec/`, `hw/e0c/`, `hw/e1f/` and `hw/manifest.py`, and the cases folder with `expect/`'s JSON;
- **on /data at most:** the full form's records, 1,119,584,256 bytes, beside the reports, logs and the learner runs' traces. **The box refuses to start the full form with fewer than 6,399,480,320 bytes free** (5 x 10^9 and the records with a quarter more, E2C's rule), the short form with fewer than 5,088,381,440;
- **box to desktop:** the run folder whole, checked by SHA-256 and removed from the box the same day (trap 25).

**The day, as the lead would run it** (E2C's): on the READY commit, `e1f.py cases` and `expect`, short then full, the full form's `--software` the lead's committed part; their hashes in the ledger; the host tree and the cases to the box; the short form detached, copied back and judged; on PASS, the full form, f-learner-p0 first; a run whose bracket falls outside its window made again once, alone.

## The controls, with what each printed

Besides the rules' controls above. Each is a subclass, a wrapper or a patched copy made inside the test, never a change to the shipped code.

| control | the broken thing | what the check showed |
|---|---|---|
| E1's hand-over at A | update time 0 and the commit at E, E1's own flow | the same set; the records differ at exactly the 8,192 records [131,072, 139,264), each epoch 1 where the fabric's run has 0; every record from 139,264 on the same |
| the update a trial early | u = E - 128 | counts (1,023, 1,023), another blob (904b95c7... where the named set's is 2c32cd29...); the records first differ at 139,264, in the score, -640,048,393 where the experiment's is -640,137,826; the epochs the same |
| an update made before its index's windows | a learner whose update is made before the windows judged at u (lrn-b.md's control 2) | counts (1,024, 1,023), another blob (82b49f2d...), and not the trainer's either |
| each operation one index outside its window, on the small plan | the update above its hi; the commit below its lo and above its hi | the update at 1,025: SWAP_INDEX; the commit at 1,279: UPDATE_UNFINISHED; at 1,409: SWAP_INDEX; each run first different at 1,408, the commit's record, in the score, the epoch and score, and the epoch and score |
| a learner that learned the wrong thing, and one that learned nothing | the learner reading each truth index 64 frames late, run over the short form's [0, H); E1's one-tap filter | labels late: counts (1,024, 1,023); 0 of 4,000, d -2.2949, -32.0 se against E0's efficiency, OUTSIDE. One tap: 33 of 4,000, d 0.0, -31.4 se, OUTSIDE. Each fails E1's verdict and E1F's |
| the trainer's equality | the trainer's set on N - 1 records, and on all N records' windows a frame late | 904b95c7... (the same blob as the set a trial early's) and 3df3ae05..., each where the learner's is 2c32cd29... *Restated after the verifier VE1F (its finding 5):* the second control first took N - 1 records' windows a frame late (2e8d2d3c...), and so did not isolate the shift; it now takes all N, counts [1,024, 1,024] |
| the training replay | one record's score, epoch or flag changed; a blank record's score not 0; the named set from the update's index; a record missing | 1, 1, 1 and 1 records counted; 8,192; 1 |
| the epochs' ranks | the frames under the named epoch's first windows (139,201 to 139,327), and under the blank epoch's (0 to 126), made zero | [64, 0] and [0, 64] |
| the probe | 63 records; 64 copies of one window; the named set with tap 0, 31 or 63 moved by one; one probe score moved by one | rank 63 and rank 1, nothing solved; each moved set returned as moved; not exact |
| the judge | thirty changes to the short form's part, each leaving the found count as it was; ten of the verdict's conditions each broken alone | each NOT AS STATED and FAIL; each FAIL |
| the split | the first held-out trial handed a frame late, on the small plan | the first difference at record 7,745, where the named set and the moved samples predict 7,745 (B = 7,680) |
| the cut | bounds off the grid; a piece starting inside a pulse; E1C's stated cut for the learner's path | PIECE_CUT; PIECE_CUT; PIECE_LENGTH, "the learner's first piece holds 8513536 frames; one buffer holds 8388484" |
| a later piece, on the small plan, both profiles | 32 frames off its bound; seeded without its offset; its schedule a block late | the read at 4,671 its local 31, score -304,148,457 where the stream's is -775,194,292 (s16x1), -437,587,459 where 265,834,959 (s24x3); the first difference at local 63; at local 127, both profiles |
| **the card's side,** at the small plan through E2C's stand-in | one record changed in each field; a bracket outside its window; the stand-in's fabric updating before its index's windows; the probe's set moved; a blank record's score; a later piece unseeded; an end register; a matched read raised; a named read of another epoch; a read's epoch or flags; the moved run the learner's, or its prediction moved; each field of E1F's judge; each key the judge reads deleted; the premise, the software part, a run's files or PASS line missing | each FAIL by the line its test names. The fabric updating early printed `== E1F RUN s-learner: DIFFERENT: {'record': 1408, 'field': 'score', 'card': -174592512, 'model': -260345690}` and `== E1F PROBE s-learner: records 1408 to 1535: tap 0: 32826 where the model's set has 18450 (64 tap(s) differ)` |
| **after the verifier VE1F** (its finding 3: D, E and F; its finding 4), on the card's side at the small plan | the edge runs through `e1f.edge_runs` with the update's hi past its u, and with the commit's lo before the update's finish; an update named at 0 for index 0, made unmade, the commit landing on its latch; a blank record's index, epoch or flags changed, the expectation's hashes made to match; a relative image's or manifest's path in the box script | EDGES_DIFFER "every operation at its hi ([1088, 1408]) gives another run over [0, H)", and "at its lo ([0, 1279])"; SCRIPT_LATCH "s-learner: operation 1 lands on an unmade update's QUANTISE_INPUT"; the blank line naming record 700 with index 701, with epoch 1, with flags 1; each path refused first, before any run, by the script's text |
| **one-place faults** of this parcel's own, each planted alone in a copy of the tree (G18) | the guard a frame short; the probe's stretch a frame short; the training replay blind to the epoch, to the flags, and with the named set from the update; the run's reasons blind to the skips, to the counts; the verdict without the trainer's equality, the probe, the training replay; the named model not held; a report of a part naming another; the set checked after the frame source is made; the probe's records a frame early; the epochs' ranks of one epoch; the card's cut at E1C's stated bounds; the matched reads ignored; the blank line blind to the score; the reads blind to the epoch; the counts by hand not checked, and one more; the moved control's prediction not checked; the judge's part one key short; the moved update a trial late; the manifest's check not refusing; the manifest's control moved; the box's folder round 7's | 27 of 27, each failing the test named for it. **These 27 did not include the three paths the verifier VE1F found every test let through** (D, `edge_runs`' EDGES_DIFFER; E, `_expect_learner`'s SCRIPT_LATCH; F, the blank line's epoch). After its report those three, a relative manifest's and image's path not refused, and the trainer's late control on N - 1 records were planted alone the same way: 6 of 6, each failing the test added for it (G22) |

## The full run, which is the lead's

    python tests/test_e1f_learn.py --full --out e1f-part.json
    python tests/test_e1f_learn.py --judge e1f-part.json

One part, 27,713,536 frames, seed 2026120200, after the round's definition is in `r8`. An ESTIMATE of 8 to 12 minutes of one core, and about 0.5 GB more memory than E2F's run: `model.run.learning` holds the 2,113,536 records of [0, H) in one tuple before they are reduced to arrays. Its record is the lead's run, written up by this parcel on the lead's word (ask 8): `docs/studies/E1F-software.md`, `docs/studies/e1f/`, and `tests/test_e1f_full_run.py`, which skips by name, E1F-RECORD-STALE, when the definition next changes.

*Restated after the run (2026-12-02):* the part took 7 minutes 59 seconds, a second under the ESTIMATE's lower end, on a desktop the round's other work shared; its memory was not measured. Its verdict PASS; the record is [E1F-software.md](../studies/E1F-software.md) (G21).

## Limits

Each is stated by the behaviour it concedes. A fault inside one of these passes the gate.

1. **Frames and no clocks.** Whether the fabric makes the update within F at 64 taps is RTL's benches' and the card's.
2. **An update whose sums are taken late, before the first window after E, makes the same set.** No window is judged from E + 1 until a test trial's label 0 at B + 64, so a fabric that takes its sums late, anywhere inside its update time, is not seen on E1F's case, the card's included (E2C's limit 7 is of the same kind). A snapshot taken early is seen: the controls "an update made before its index's windows" and s-moved.
3. **The blank stretch tests no arithmetic.** Under the blank set every score is 0, so records 0 to c - 1 check the index, epoch and flags alone. The core's arithmetic shows from c on: the probe's 8,192 records and every held-out read.
4. **Sensitivity is software's.** The card adds bit identity only.
5. **One draw a form.** E1F's named model and E1's part 5 are two draws under two seeds, not a paired comparison.
6. **One count.** How many windows the fabric's learner needs is E1's curve, by the equality of the counts' section, not measured for the fabric.
7. **The split run is held equal to one `learning` call on a small plan only,** under both profiles, as E2F's limit 5.
8. **The software run's learner is given the training's truth alone.** The card's is given every truth record; that changes no record but the learner's counts at a run's end, which are the card's expectation.
9. **The probe's rank is worked on the model's frames.** The card's frames never come back.
10. **304,000 of the full run's 400,000 held-out reads are under the host-loaded named set.** That they equal the fabric's own continuation rests on the probe and on bit identity.
11. **The windows are the model's.** A landing past the margin is OUTSIDE its window and the run is made again.
12. **The judge takes counts on trust** (E1's limit 6). **E1's limits 1 to 5, 7 to 10, 13 and 15 to 19 hold here as there** ([lrn-a.md](lrn-a.md)): its limit 11 is limit 13 here, and its 12 and 14 are of `learn/`'s boundaries and trainer, which are not E1F's learner. Its limit 8 holds of `measure`'s `committed` argument as of E1's.
13. **One profile.** E1F is `s16x1`; its pieces' reads are held under both profiles on a small plan.
14. **The prediction is first order** (lrn-a.md).
15. **The seeds' check reads the tree's literal seeds** (E2F's limit 13).
16. **The full run's time and memory are ESTIMATEs** until the lead's run. *Restated after it:* its time was measured, 7 minutes 59 seconds under the round's other load; its memory was not.
17. **The card's side is held at a small plan through E2C's stand-in,** which models no block, no clock and no XRT (e2c.md, limit 5). At that plan E1F's verdict is FAIL for the card's part and the software's alike (the plan is no stated form, and its 8 test trials are fewer than the core check's 256), and the judge holds the two equal. The stated short form's PASS through the stand-in is the `short` command's, run by hand.
18. **The box script is held by reading its text, not by running it.** `--commit` is PROV's change to `hw/manifest.py`; until it is in the tree the box's check refuses by argparse's exit, which refuses the day. *Restated by the lead at round 8's close (2026-12-03):* PROV's change is in `r8` (`e947020`). On the card day the script ran, both forms: before each, the check with `--commit 174246a8...` printed `OK manifest` and the control `CONTROL-DETECTED` (G23). The gate still holds the script by its text alone.
19. **A relative host tree or cases folder is not refused.** *Added by the lead at round 8's close (2026-12-03), from the verifier VE1F2 (its finding 2), a stated limit:* the script refuses a relative image or manifest path first, but not a relative host tree (`$H`, its first argument) or cases folder (`$CASES`, its third). Both are used after its `cd` into the run folder, so a relative one would resolve against that folder. The script still refuses before any run, by "cannot cd" in the manifest's check or by a file that is not the one meant, but after the run folder is made. `tests/test_e1f_box.py` holds the two refusals the script has, and would not notice the others missing. The lead hands the script absolute paths, as every card day so far has (the round's ledger, 2026-12-02 13:19): on 2026-12-03 every path was under `/data/undertone-r8` (the lead's start script, in the round's folder and not committed).

## Register

"The parcel's tests" is `python -m pytest -q -p no:cacheprovider -s tests/test_e1f_learn.py tests/test_e1f_script.py tests/test_e1f_cut.py tests/test_e1f_card.py tests/test_e1f_box.py`. Scratch scripts are in the round's scratch folder, not in the tree.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| G1 | E, c, H, B and L of both forms, 131,072, 139,264, 147,456, 659,456, 1,171,456 and 2,097,152, 2,105,344, 2,113,536, 14,913,536, 27,713,536; 5,024 and 116,384 truth records; m 12,000 and 300,000; each L E1's and 16,384 more | COMPUTED | `test_e1f_learn_the_setup_is_the_one_stated` asserts each from `plan` | that test |
| G2 | The two operations' placements, windows and margins of the script's table; the commit's margin 6,912 | COMPUTED | the same test, through `hw.lrnc.windows.rule` and `margins` | that test |
| G3 | E2C's card day met E2F's margin with 6,249 to 6,333 frames left | READ | [CARD-r7.md](../studies/CARD-r7.md), rows CR2 and CR3 | that record |
| G4 | The card's cut of both forms: the runs, first frames, frames, truth fed and blobs of the two run tables; 3,366,912 and 53,313,536 frames; 70,705,152 and 1,119,584,256 bytes of records; the longest buffers 37,490,560 and 264,245,120 bytes; the box's need 5,088,381,440 and 6,399,480,320 bytes; E1C's stated cut's learner piece 8,513,536 frames | COMPUTED | `test_e1f_cut_the_card_runs_of_both_forms`, `test_e1f_cut_control_a_bound_off_the_grid_a_split_pulse_or_e1cs_stated_cut_is_refused` and `test_e1f_card_the_stated_cases_are_the_designs_figures` | those tests |
| G5 | The counts at a learner run's end: 5,024 a label in s-learner and s-moved, 16,384 in f-learner-p0; the nearest pair of records 528,512 apart | COMPUTED | `layout`'s `end_counts`, held by `test_e1f_card_the_stated_cases_are_the_designs_figures`; at the small plan by `expect` (COUNTS_BY_HAND) and `test_e1f_script_the_learners_registers_at_a_runs_end_are_the_window_rules` | those tests |
| G6 | The fabric takes the blank set: LRN-C's flow ran from it on round 5's, 6's and 7's card days | READ | [CARD-r7.md](../studies/CARD-r7.md), CR5 and CR17; the day logs under `docs/studies/learn-card/` and `docs/studies/r6-card/lrnc/` | those records |
| G7 | The cast's choices: one update at E placed at 0; the commit at E + 8,192 placed at lo + 1,024; the probe 8,192; the blank set at epoch 0; the named model; no curve; the full form's cut at H + 64 x 96,000; s-moved; no new name and no gates row; one doc; the seeds 2026120200 and 2026120201; the full run's memory accepted; the record written by this parcel on the lead's word; the manifest checked on the box | DECISION | E1F's design (the round's ledger, 08:09 and 08:12), ruled by the lead at 08:13 with every ask as recommended, and the ruling X2 | the lead or the owner deciding otherwise |
| G8 | A full part takes 8 to 12 minutes of one core and about 0.5 GB of memory more than E2F's | ESTIMATE | E2F's full part took 8 min 57 s for 25,878,528 frames ([E2F-software.md](../studies/E2F-software.md), READ); E1F's learner runs 1,835,008 frames more, about 19 s at K1's 96,696 frames a second ([lrn-c.md](../host/lrn-c.md), READ); 2,113,536 records at about 250 bytes each as Python dicts | the lead's run |
| G9 | The card's full form takes about 3 minutes and the short form under 30 s. *Restated by the lead at round 8's close (2026-12-03):* on the card day the short form's run folder was written from 08:27:38 to 08:27:53, about 15 s, and the full form's from 08:28:18 to 08:31:08, 2 min 50 s, the box's work between runs included; the card's own part is not timed apart (G23) | ESTIMATE | E2C's full form, 77,078,528 frames in 4 min 04 s, and its short form, 4,653,056 in 21 s ([CARD-r7.md](../studies/CARD-r7.md), CR1, READ) | the card day |
| G10 | The seeds: 48 in the tree with E1F's two, the closest two 2^54.20 words apart; E1F's two at least 2^57.54 from any other; every stream under 2^25 frames | MEASURED | the setup test's line "E1F seeds", in the parcel's tests; first by the scratch script seeds.py, which imports nothing of the tree, the round's ledger 10:49, before any run of the experiment | a seed added nearer |
| G11 | The injection sets' digests, 9f6e1f9f... (short, 5,024 records) and 59043120... (full, 116,384), written in the round's ledger at 10:50 before any run of the experiment | READ | the round's ledger, E1F.md, 10:50; `vectors/e1f/injection_sets.json`; `test_gate_comparison_rules__e1f_rule_1_...` holds both against two implementations | a digest that differs |
| G12 | The prediction's figures of the prediction's table: 0.98865, 0.4897 and 0.0105 for 1,024 records; 0.99928, 0.4995 and 0.0007 for 16,384; E0's 0.5002; the tolerances 0.0628 and 0.0126 | COMPUTED | `prediction` and the setup test, from `e0`'s integers and the statistics' functions; [lrn-a.md](lrn-a.md), L1 to L3, READ | that test |
| G13 | A correct build fails the full run's check 3 about 8 times in 100,000 | ESTIMATE | Q(4 - 0.0007 / 0.00315), first order; 0.00315 is a full part's total standard error ([lrn-a.md](lrn-a.md), L3, READ) | a count over many seeds |
| G14 | The short form: the learner's set found 2,023 of 4,000 (0.5058), cosine 0.98631, check 2 0.4887 at +1.09 se INSIDE, check 3 0.5014 at +0.27 se INSIDE with a tolerance of 0.0628; the matched filter 2,046 at its measured threshold (+0.64 se, INSIDE) and 2,042 at D8's own; the paired cost +0.00575, se 0.00875, its integers' +0.01271, -0.80 se; the thresholds 1,614,412,632 and 1,593,817,752, each 120 of 12,000 above, 99 shared; and the instrument as the prediction's section states it | MEASURED | the parcel's tests, the lines "E1F short form", 2026-12-02 10:50:24 to 10:50:53 and again 10:52:28 to 10:52:59, the same lines both times | a rerun, which gives the same counts: the stream is the model's and the rule exact |
| G15 | The probe on the short form: records 139,264 to 139,327 rank 64, the set solved exact on 8,192 and the named set, its first four 2,096, 10,104, 145, 17,034; each epoch's first windows rank 64 | MEASURED | `test_gate_replay__e1f_the_probe_fixes_the_named_set_from_its_scores`, its line "E1F the probe", 10:51:00 to 10:52:20; `test_control_statistics__e1f_the_epochs_ranks_are_of_each_epochs_own_records` | a rerun |
| G16 | Every control's output in the tables above | MEASURED | the parcel's tests, the lines "CONTROL E1F", 2026-12-02 10:50:24 to 10:52:59, in two runs of the five files | a rerun |
| G17 | The full form's expectations take about 19 core-minutes, about 5 minutes as six processes, and about 62 MB of disk, f-learner-p0's records before H 44,384,256 bytes of it | ESTIMATE | E2C's rates, 19.58 us a frame for a learner run with its records packed and hashed and 49.70 for three cores ([e2c.md](../host/e2c.md), C8, READ), over f-learner-p0's 8,257,536 frames, three runs of [0, H) for the edges, and the held pieces' two cores; 2,113,536 x 21 = 44,384,256; the frames before H at 2 bytes, the reads at 8 | the lead's expect run |
| G18 | Twenty-seven faults of this parcel's own, the ones the controls table lists, each planted alone in a copy of the tree, each failed the test named for it | MEASURED | `mutate.py`, a script in the round's scratch folder, **not in the tree**, 2026-12-02 10:53:12 to 10:59:36; each change is a one-place edit a reader can make by hand and run the named test against. *Restated after the verifier VE1F:* they did not include its D, E and F, which every test then let through (G22) | a fault of another shape that passes: each limit names one |
| G19 | The stated short form through every step with E2C's stand-in: s-learner, s-matched and s-moved IDENTICAL; every operation the model's, inside its window; registers 20 of 20; the blank stretch 0 to 139,263 the blank set's; the probe the named set at all 64 taps, exact on 8,192; 16,000 reads a model, the continuous stream's; s-moved SEEN at 139,264 in the score; E1F's verdict PASS, the software's; `== E1F CARD VERDICT short: PASS`. Its steps 21.8 s (the software part), 3.3 s (cases), 93.0 s (expect), 158.3 s (the three runs through the stand-in) and 11.4 s (compare), on a desktop our own work shared. Its cases folder without `expect/` 1,080,395 bytes, `expect/` 7,136,715, `runs/` 84,839,640 | MEASURED | `python hw/e1f/e1f.py short <folder>`, 2026-12-02 10:59:51 to 11:04:43, on this parcel's tree before its commit, under `cdae31b`'s definition; `du -sb` of the folder's parts | a rerun |
| G20 | The parcel's five files are 154 tests, every one passing: alone in two runs, 18 in 27.50 s and 136 in 78.89 s (10:50 to 10:52); all five at once under the round's definition, `2aba270`, 154 in 240.12 s, the short form's lines the same. The desktop was shared with the lead's first size and three parcels' work throughout, so these are no timing beyond that load | MEASURED | the parcel's tests, 2026-12-02 10:50:24 to 10:52:20, and 11:05:17 to 11:09:25 after the merge of `lead/r8-spec` | a rerun; the times move with the desktop's load |
| G21 | The full run's figures: PASS; the named set 50,010 of 100,000 (0.50010), cosine 0.99931, its own D8 0.4996 at +0.15 se, E0's figure at -0.05 se with a tolerance of 0.01258, INSIDE; the matched filter 50,191 at its measured threshold (+0.53 se) and 49,981 at D8's own (-0.25 se); the paired cost +0.00181, se 0.00088, its integers' +0.00064, +1.34 se; the probe rank 64, exact, the named set; the part 7 minutes 59 seconds, 12:37:21 to 12:45:20 | READ | [E1F-software.md](../studies/E1F-software.md), its register EH1 to EH5, and its committed files under `docs/studies/e1f/` | those files |
| G22 | After the verifier VE1F: six more faults, each planted alone in a copy of the tree, each failed the test added for it: D, `edge_runs`' EDGES_DIFFER never raised; E, `_expect_learner`'s SCRIPT_LATCH never raised; F, the blank line blind to the epoch; a relative manifest's path not refused; a relative image's path not refused; the trainer's late windows of N - 1 records. Each new control printed what the controls table quotes. The four test files changed or added then, `test_e1f_learn.py`, `test_e1f_card.py`, `test_e1f_box.py` and `test_e1f_full_run.py`, 145 passed in 124.00 s | MEASURED | `mutate.py` (scratch, **not in the tree**), its faults 27 to 32, 2026-12-02 12:54:29 to 12:56:20; those four files, 12:52:15 to 12:54:23, the lines "CONTROL E1F" | a fault of another shape that passes |
| G23 | *The lead's, round 8's close (2026-12-03).* The card day, on `l-r8a`'s image of 174246a, DATA_CLK 100 MHz, through `box_e1f.sh`, each form after `OK manifest` (`--commit 174246a8...`), `CONTROL-DETECTED` and the card HEALTHY. The short form, 08:27:38 to 08:27:53: s-learner 1,171,456 frames, s-matched 1,024,000, s-moved 1,171,456, each IDENTICAL by its records' SHA-256; s-learner's and s-moved's 2 learner operations each, 0 refused; s-moved first different from s-learner's model at record 139,264, the score, -640,048,393 against -640,137,826; every tap of the learned set the model's; 16,000 reads a model; `== E1F CARD VERDICT short: PASS`. The full form, 08:28:18 to 08:31:08: 8 runs IDENTICAL; f-learner-p0's update at 2,097,152 taken, its bracket [369, 782] inside [0, 2,097,152]; its commit at 2,105,344 taken, its bracket [2,098,539, 2,098,848] inside [2,097,408, 2,105,344], 6,496 to spare; registers 20 of 20; records 0 to 2,105,343 the blank set's; the probe, records 2,105,344 to 2,113,535, rank 64, the set solved from the card's score words the named set at all 64 taps and giving the card's score at all 8,192; 400,000 reads a model; E1F's verdict PASS, the software's; `== E1F CARD VERDICT full: PASS` | READ | the round's ledger, `lead.md`, 2026-12-03 08:30 and 08:36, from the day logs and the desktop's compares; [CARD-r8.md](../studies/CARD-r8.md) | that record |
