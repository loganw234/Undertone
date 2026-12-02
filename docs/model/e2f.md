# Stage E2 cast for the fabric's learner, in software: `tests/test_e2f_*.py`

Written by parcel E2F in round 7, 2026-11-30, from its design as the lead ruled it (the round's ledger, E2F.md, the entries of 10:55 and 10:57, and the lead's ruling of 10:59; the ledger is not in the tree). Labels are those of [the design D0](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure on this page is in the register at the end, with the command or test that prints or holds it, or the file it is read from.

## What this is, and what it is not

[Stage E2 in software](e2l.md) is round 4's: its learners are `learn/adaptive.py`'s, and each commits its set at the block's end itself. Round 7 puts E2's reset learner into the fabric. The model's learner with parcel LRN-D's reset ([lrn-d.md](lrn-d.md)) is that learner, and the fabric is held to it word for word. Two things make the fabric's E2 another run than round 4's:
- the fabric commits no earlier than F = 256 frames after an update;
- the card's host places each operation inside a window of next indexes, not at an index ([lrn-c.md](../host/lrn-c.md), section 3).

**This page is that run:** E2's experiment cast for the fabric's learner, in software. Its records are the authority the card's records are held to, word for word. Round 4's result ([E2-software.md](../studies/E2-software.md)) is not.

Three things are here.
1. **The experiment** (`tests/test_e2f_drift.py`), with a short form the gate runs, a full form the lead runs, and a judge. Its comparison functions are E2's and E1's, imported from `tests/test_e2l_drift.py` and `tests/test_lrn_a_e1.py` and called unchanged wherever they apply.
2. **The script and each operation's window** (`tests/test_e2f_script.py`): what the card's host places, and where.
3. **What the card runs, and the probe** (`tests/test_e2f_cut.py`): the card's cut under one buffer's bound, and a function that shows the learner's set from score words, since a set cannot be read. Parcel E2C builds the card's side in `hw/e2c/` and `host/` from these.

**What a pass here is evidence of.** Sensitivity, by D8's authority, in software, for the learner the fabric holds: one pair of pulses, one overlap, one noise level, `s16x1`. **It is not evidence that the fabric is correct**, and nothing of it ran on the card. The card's result will be bit identity against this run, and adds nothing about sensitivity to it.

**Only the short form has been run.** The full run is the lead's. Every figure here about the full run is COMPUTED or an ESTIMATE, and says so.

*Restated by the lead at round 7's close (2026-12-01):* **the full run was made, and it passed:** on an export of `5183ee0`, 2026-11-30 12:21:13 to 12:30:10. Its record is [E2F-software.md](../studies/E2F-software.md), where its figures are; the figures here stand as what was worked before it. **And the card ran this experiment on 2026-12-01,** both forms, on the image of `9bd2915` at 100 MHz: every record of its sixteen runs the model's, the probe's set solved from the card's score words the named set, and this page's judge on the card's reads PASS, the software's (the round's ledger, 14:56 and 15:05; [CARD-r7.md](../studies/CARD-r7.md)). That is bit identity, and it adds nothing about sensitivity to this run.

## Where it sits

| file | what | imports |
|---|---|---|
| `tests/test_e2f_drift.py` | the plan, the script and its windows, the run, the probe, the entries, the judge, `--full` and `--judge`; rules 1 to 5 | the model (`model.run.learning` with the reset), the statistics, `learn/`, `hw/lrnc/windows.py`, E1's and E2's scripts |
| `tests/test_e2f_script.py` | the windows against the design's table; the placements; the script's faults; the reset's argument; the split against one `learning` call | the model, E2's script, this parcel's experiment |
| `tests/test_e2f_cut.py` | the card's cut (`card_pieces`); the pieces' reads; the probe's tests | the model, `hw/e1c/cut.py`, `hw/e0c/pieces.py`, this parcel's experiment |
| `vectors/e2f/injection_sets.json` | each form's injection set, hashed before any run | written by code that imports nothing of the project |

Nothing of `model/`, `learn/`, `stats/`, `hw/`, `host/` or `spec/` changed. The tests claim the gates `comparison-rules`, `statistics` and `replay`, which have rows already, so `tests/gates.toml` gains none (the lead's ruling, ask 4).

## The experiment

Profile `s16x1`, sigma 1477/1, amplitude 1/1, 64 taps, a false-alarm probability of 0.01, a trial every 128 frames with its pulse at frame 64 of the 128: all E2's, imported.

| stretch of a part's one stream | frames | what is in it |
|---|---|---|
| training block t, t = 0 to 15 | 16,384 t to 16,384 (t + 1) - 1 | E2's exactly: 128 trials; `e0` for t below 8, `e1` from 8, the change at 131,072. E = 262,144 is the training's end |
| the last commit's wait | 262,144 to 270,335 | no injection; records under the set made at 245,760 |
| the probe | 270,336 to 278,527 | no injection; 8,192 records under the final set |
| H, calibration | H = 278,528 to B - 1, B = H + 64 m1 | no injection; m1 reads |
| H, test | B to L - 1, L = B + 128 n | n trials of `e1` at B + 64 + 128 i |

In the code `p["A"]` is H, so that E1's functions hold rule 2 at H + 63.

| form | m1 | n | B | L, frames and records | truth records | reads in H | m | seed |
|---|---|---|---|---|---|---|---|---|
| the short form, in the gate | 8,000 | 4,000 | 790,528 | 1,302,528 | 6,048 | 16,000 | 12,000 | 2026113001 |
| the full run, the lead's | 200,000 | 100,000 | 13,078,528 | 25,878,528 | 102,048 | 400,000 | 300,000 | 2026113000 |

**The learner** is `model.learner.Learner`, run by `model.run.learning` from the frozen blob at epoch 0, with update time 256 and count width 32, the definition's.
- **Its 34 operations,** in the host's order:
  - update(u_t) at each block's end, u_t = 16,384 (t + 1);
  - reset(u_t) after the update before blocks 4 and 12, at 65,536 and 196,608, as `Resetting` resets;
  - commit(c_t), c_t = u_t + 8,192.
- **Its sets.** The set made at u_t is of the windows judged at next indexes up to u_t since the last reset. Its blocks are `Resetting`'s: [0..t], then [4..t], then [12..t]. It is active from c_t, at epoch t + 1.
- **The named set** is made at u_15 = E from blocks 12 to 15 and committed at 270,336, epoch 16.

**The run** (`measure`). `model.run.learning` takes frames 0 to H - 1: the training stretch, the 34 operations, the wait and the probe. Then the same learner's core takes H to L - 1, through a second `model.inject.inject` call with the held-out schedule moved to H, its frames the same source's. No pulse crosses H.
- **Why the split:** one `learning` call returns every record in a tuple, and a full run's 25.9 million do not fit.
- **The split is held equal to one call,** every record, outcome, set and reset, on a small plan under both profiles (`test_e2f_script_the_split_run_is_one_learning_call`). There the whole call's learner is given every truth record, as the card's is.

**The models:**
1. **the named model:** the reset learner's set made at u_15. Its figures are the core's own reads in the stream, each held identical to the statistics' exact filter. It is named before the run, as round 7's question 1 has it.
2. **the frozen model,** `matched_filter(e0)`, and 3. **the e1 filter,** `matched_filter(e1)`. Each is replayed on H at epoch 0 and held to the core on its first 256 test trials, as in E2.
4. **the curve:** the learner's sets made at u_7 to u_14, g = 0 to 7, at epochs 8 to 15, each replayed on H as E2's snapshots are. It is in software only: the card runs the named model, the frozen model and the e1 filter.
- E2's model 2, the frozen model with its input scaling updated, is the frozen model again by E2's argument, and none of that argument changes here. E2's adaptive model has no form in the fabric.

**The verdict:** PASS when every one of these holds:
- the part is the stated experiment;
- no record carries a flag;
- the training stretch's records are the statistics' filter of its frames under each set from its commit;
- the probe's 64 windows have full rank and solve to the named set;
- the named model's reads equal the statistics' filter, and the core equals each replay on its first 256 test trials;
- every entry is INSIDE its own D8 figure, and the frozen model is OUTSIDE the e1 filter's;
- the named model's gain over the frozen model is more than four of its standard errors above zero.

INSIDE against the e1 filter's figure is reported, not required.

## The script and each operation's window

**Where the windows come from.** The updates' and commits' windows are lrn-c.md section 3's rule, by `hw.lrnc.windows.rule`, handed the expected outcomes: every operation taken, every update made. The reset's window is this parcel's, from LRN-D's semantics:
- its lo is the previous reset's index + 1, or 0 for the first; at the previous index that reset is still named, RESET_PENDING;
- its hi is its own index; at hi + 1, SWAP_INDEX.

A reset is taken while an update runs and while a commit is scheduled. Its clear is fixed by its index. It refuses no other operation, so it changes no other window.

**Where the run places them.** Each operation is placed at its window's lo + 1,024 (G), the first update at 0, and a reset at its update's placement. The run is held to every outcome taken.

| # | operation | placed at | window | margin |
|---|---|---|---|---|
| 0 | update(16,384) | 0 | [0, 16,384] | 16,384 |
| 1 | commit(24,576) | 17,664 | [16,640, 24,576] | 6,912 |
| 2 | update(32,768) | 25,601 | [24,577, 32,768] | 7,167 |
| 3 | commit(40,960) | 34,048 | [33,024, 40,960] | 6,912 |
| 4 | update(49,152) | 41,985 | [40,961, 49,152] | 7,167 |
| 5 | commit(57,344) | 50,432 | [49,408, 57,344] | 6,912 |
| 6 | update(65,536) | 58,369 | [57,345, 65,536] | 7,167 |
| 7 | reset(65,536) | 58,369 | [0, 65,536] | 7,167 |
| 8 | commit(73,728) | 66,816 | [65,792, 73,728] | 6,912 |
| 9 | update(81,920) | 74,753 | [73,729, 81,920] | 7,167 |
| 10 | commit(90,112) | 83,200 | [82,176, 90,112] | 6,912 |
| 11 | update(98,304) | 91,137 | [90,113, 98,304] | 7,167 |
| 12 | commit(106,496) | 99,584 | [98,560, 106,496] | 6,912 |
| 13 | update(114,688) | 107,521 | [106,497, 114,688] | 7,167 |
| 14 | commit(122,880) | 115,968 | [114,944, 122,880] | 6,912 |
| 15 | update(131,072) | 123,905 | [122,881, 131,072] | 7,167 |
| 16 | commit(139,264) | 132,352 | [131,328, 139,264] | 6,912 |
| 17 | update(147,456) | 140,289 | [139,265, 147,456] | 7,167 |
| 18 | commit(155,648) | 148,736 | [147,712, 155,648] | 6,912 |
| 19 | update(163,840) | 156,673 | [155,649, 163,840] | 7,167 |
| 20 | commit(172,032) | 165,120 | [164,096, 172,032] | 6,912 |
| 21 | update(180,224) | 173,057 | [172,033, 180,224] | 7,167 |
| 22 | commit(188,416) | 181,504 | [180,480, 188,416] | 6,912 |
| 23 | update(196,608) | 189,441 | [188,417, 196,608] | 7,167 |
| 24 | reset(196,608) | 189,441 | [65,537, 196,608] | 7,167 |
| 25 | commit(204,800) | 197,888 | [196,864, 204,800] | 6,912 |
| 26 | update(212,992) | 205,825 | [204,801, 212,992] | 7,167 |
| 27 | commit(221,184) | 214,272 | [213,248, 221,184] | 6,912 |
| 28 | update(229,376) | 222,209 | [221,185, 229,376] | 7,167 |
| 29 | commit(237,568) | 230,656 | [229,632, 237,568] | 6,912 |
| 30 | update(245,760) | 238,593 | [237,569, 245,760] | 7,167 |
| 31 | commit(253,952) | 247,040 | [246,016, 253,952] | 6,912 |
| 32 | update(262,144) | 254,977 | [253,953, 262,144] | 7,167 |
| 33 | commit(270,336) | 263,424 | [262,400, 270,336] | 6,912 |

**Every placement inside its window gives the same run.**
- The records change only at a commit's index, which is fixed. An update's set depends only on its u, and a reset's clear only on its index.
- Each outcome depends only on which of these holds where the operation lands: an update unfinished, a commit scheduled, a reset named, and the next index against the argument.

Held:
- **on the experiment's own training stretch,** every operation at its lo at once (kept in the host's order) and at its hi at once: the canonical run's records, outcomes, sets and resets;
- **on a small plan** (four trials a block; the commit 384 frames after its update; one block after training; 16 calibration reads and 8 test trials):
  - the ten operations of the first block, the two reset blocks and the last block, each alone at its lo and at its hi: the canonical run;
  - every operation one index outside its window, on each side: the refusal the rule names, and another run, first at the record its fault predicts.

**The commit's index.** It is c_t = u_t + 8,192: the block's 16,384 frames split nearly evenly between the commit's window (7,937 frames) and the next update's (8,192). A commit at u + F exactly would have a window of one index, which no host can hit.

**The reset's argument is u_t**, the update's own index. By LRN-D's ordering the update at u_t is made at next index u_t, and the reset in the step that takes frame u_t. So the update takes the sums first, whichever the host names first.
- Every argument from u_t to u_t + 63 gives one run: the first window judged after the seam is at u_t + 64.
- At u_t - 1 the update takes (0, 1) and makes no set. At u_t + 64 the next update takes one label-0 window fewer.
- u_t, not u_t + 63, puts on the card the fabric's hardest case: the clear meeting the update's copy at one index.

**The learner's registers at a run's end**, for E2C's expectations, by the window rules and held on the small plan:
- the short form's learner, given every truth record as the card's is: each count 4 x 128 + 4,000 = 4,512, nothing skipped, 16 sets made, no reset named;
- the full run's first piece, which holds the training's truth alone: 512 each.

## The comparison rules, as a gate

| rule of the design's section 8 | what holds it | its control, and what it showed |
|---|---|---|
| 1. the injection set is fixed and committed, with its hash, before the run | `vectors/e2f/injection_sets.json`, two digests worked by code that imports nothing of the project and written in the round's ledger at 11:00, before any run; held against `model.records.digest` and E1's `independent_digest`; a run digests its schedule before a frame source is made | nine other sets, each refused INJECTION_SET before a frame source was made: E2's own short set (its test trials 16,384 frames earlier); the drift a trial early, a trial late; one amplitude; one index; one dropped; one added; the full form's set; none |
| 2. the stream is split by time | every update at or before E; no window taken after E; every figure from records at or after H + 63, after the last commit and the probe | records at 278,590 (H + 62), 278,527 (H - 1), 270,336 (the probe's first), 262,207 (E + 63, E2's own first read) and 262,143, each refused TRAINED_ON; the same record at 270,336 handed to E1's functions with E2's A = 262,144 is not refused, so the start tested is H. On the small plan, a 17th update after the training's end takes (18, 17) windows, held-out ones among them, and the judge names it |
| 3. a threshold for each weight epoch; models compared at an equal false-alarm rate | every entry's threshold from H's 12,000 signal-free reads under its own weights, naming its epoch | six pairings at one shared threshold refused UNEQUAL_FALSE_ALARM_RATE, with 365, 24, 18, 442, 10 and 562 of 12,000 above where an equal rate is 120; the frozen model's threshold on the named model's reads, THRESHOLD_STALE; reads of two epochs, THRESHOLD_MIXED |
| 4. a rate below D10's floor is labelled | E1's `rate_label`: 0.01 in 12,000 reads is twelve times the floor | a part calling a rate of 5e-4 counted is not as stated |
| 5. the reported model is named before the run | the reset learner's set at g = 8; `report` refuses any other | g = 7 (the best set was the named one, 2,014 of 4,000), g = 0, the frozen model, the e1 filter, "8" as a string, and an adaptive model, each NOT_THE_NAMED_MODEL; a part naming g = 7 is not as stated |

## What the short form found, beside what was predicted

**The prediction** is first order, from the pulses' integers, and was made before the run (the round's ledger, 10:55); it judges nothing. It is E2's formula (e2l.md, P6). The sets are `Resetting`'s over the same blocks, so the column is E2's reset column.

| g | made at | blocks | predicted | found, of 4,000 | own D8 | gain over the frozen model, se, z |
|---|---|---|---|---|---|---|
| 0 | 131,072 | 4-7 | 0.1172 | 486, 0.1215 | INSIDE | -0.0080, 0.0058, -1.4 |
| 1 | 147,456 | 4-8 | 0.2017 | 830, 0.2075 | INSIDE | +0.0780, 0.0081, +9.6 |
| 2 | 163,840 | 4-9 | 0.2738 | 1,150, 0.2875 | INSIDE | +0.1580, 0.0111, +14.2 |
| 3 | 180,224 | 4-10 | 0.3277 | 1,417, 0.3543 | INSIDE | +0.2248, 0.0127, +17.6 |
| 4 | 196,608 | 4-11 | 0.3663 | 1,578, 0.3945 | INSIDE | +0.2650, 0.0137, +19.3 |
| 5 | 212,992 | 12 | 0.4252 | 1,820, 0.4550 | INSIDE | +0.3255, 0.0167, +19.5 |
| 6 | 229,376 | 12-13 | 0.4601 | 1,936, 0.4840 | INSIDE | +0.3545, 0.0168, +21.1 |
| 7 | 245,760 | 12-14 | 0.4729 | 2,008, 0.5020 | INSIDE | +0.3725, 0.0170, +22.0 |
| **8, named** | 262,144 | 12-15 | **0.4795** | **2,014, 0.5035** | INSIDE | **+0.3740, 0.0168, +22.2** |

- **The frozen model** found 518 of 4,000 (0.1295): INSIDE its own D8 figure, and OUTSIDE the e1 filter's at -23.70 se.
- **The e1 filter** found 2,044 (0.5110), INSIDE at +0.61 se.
- **The named model** is INSIDE the e1 filter's figure at +0.13 se, against the short form's tolerance of 0.063. Its integers predict a gain of +0.3638, from its own coefficients' deflection.
- **The instruments:** every record's flags 0. The training stretch's 278,528 records are the statistics' filter of its frames, each epoch from its commit. The probe has rank 64, is exact on all 8,192 records, and solves to the named set. Every epoch's first 64 windows have rank 64. The resets were made at 65,537 and 196,609, and every update's counts are the plan's.

**Read with its limits.** This is one draw under one seed. The curve's points share H's noise (e2l.md, limit 3), and the short form's tolerance, 0.0628, is about five times the full run's, 0.0126 (e2l.md, P4). For the full run, the first-order prediction puts the named model at 0.4795, against the e1 filter's 0.5002 less the full run's tolerance of 0.0126. So it is predicted OUTSIDE the e1 filter's figure there, as E2's reset model was at -6.26 se ([E2-software.md](../studies/E2-software.md)).

## The probe: showing a set that cannot be read

The plan's L18 named a stretch that puts each coefficient alone into a score. **On the card it cannot be made in the same run.**
- The card's frames are the source's seeded noise and the injector's pulses; no path of the kernel takes frames from the host.
- The noise table is loaded before the start, and the model refuses a sigma below 1.
- A set the fabric makes lives only in its run.

**What is made instead, and is enough.** Under the matched-filter configuration (one filter on every channel, the rectifier passing, a pool of 1, no shift, a head weight of 1), a score is exactly its window times the coefficients (conventions CV2, CV4). So records whose windows have full rank, taps x channels, fix the set: two sets that give the same scores there are one set.

`test_e2f_drift.probe(frames, records, taps, channels)`, for E2C's judge:
1. it works the rank of the records' windows, modulo the prime 2^61 - 1 (a full rank there is a full rank over the rationals);
2. it solves for the set from the scores modulo that prime, each coefficient its symmetric residue;
3. it calls the solution exact only when every coefficient is in the definition's range, COEFF_MIN to COEFF_MAX, and every record's score is its row times the coefficients, worked in Python's integers (`holds_in_integers`).

*Restated after the verifier VE2F, 2026-11-30.* Step 3 first worked the products in int64. A solution's residues reach about 2^60, and a row times them can pass 2^63 and wrap, so a set far outside the range could have matched garbled scores by wrapping alone, and "exact in integers" was not strictly true.
- **Now the range is checked first:** a set outside it is none a blob can carry. Inside it no product can wrap: 64 taps of 2^15 times 2^17 is 2^38, and 192 coefficients of 2^23 times 2^17 is under 2^48.
- **The products are Python's integers,** which do not wrap.
- **A control on frames made for it holds both.** A set with a coefficient of 2^50 + 3, whose fifth product, 2^64 + 45,802, wraps in int64 to that record's score: c069741's check called it exact, and this one does not. The same set from its four exact records alone: not exact, by the range. `holds_in_integers` on the five rows: false. And the range's four edges.

On the card the desktop hands it the model's frames and the card's own records, and compares the set it returns with the model's, coefficient by coefficient.
- **On the short form:** records 270,336 to 270,399 have rank 64, and the set solved from them is exact on all 8,192 probe records and is the named set.
- **Every epoch's stretch:** its first 64 records have rank 64. So bit identity in the training stretch shows each of the 16 sets the fabric makes, not only the last.
- **Under both profiles** the probe returns the model's own core's set: 16 taps a channel, 48 coefficients under `s24x3`.

**The plan's evidence was wrong** to say that "the first piece's records after the last commit agree with many sets": records of 64 linearly independent windows agree with one set. The lead took the finding at 10:59.

## What the card runs, and what the desktop judges

`card_pieces` in `tests/test_e2f_cut.py`. **The short form** is one run of the learner, frames 0 to 1,302,527. The frozen model and the e1 filter are each one host-loaded run of the held-out stretch, 278,528 to 1,302,527, at epoch 0.

**The full run**, cut on the grid of 64 frames counted from H, as E1C's held-out stretch was (`hw/e1c/cut.py`):

| piece | the learner's path | the frozen model and the e1 filter | what it holds |
|---|---|---|---|
| 1 | 0 to 6,678,527: the learner and its 34 operations, from the frozen set at epoch 0 | 278,528 to 6,678,527 | the training, the wait, the probe, calibration reads 0 to 99,999 |
| 2 | 6,678,528 to 13,078,527, under the final set loaded at epoch 16 | the same | calibration reads 100,000 to 199,999 |
| 3 | 13,078,528 to 19,478,527, likewise | the same | test trials 0 to 49,999 |
| 4 | 19,478,528 to 25,878,527, likewise | the same | test trials 50,000 to 99,999 |

- The frozen model's and the e1 filter's four pieces are E1C's stated cut exactly; their first starts at H (the lead's ruling, ask 2).
- Each later piece's seed is the part's advanced to its first frame, and its schedule is moved by it. No test pulse crosses a bound, and every piece is under one buffer's 8,388,484 frames.
- **On the card:** 77,078,528 frames and 1,618,649,088 bytes of records, at 21 a record.

**What the desktop judges (E2C builds it):**
1. **Every record of every run,** against the model's run of that piece. Records 0 to 62 of a later piece differ from the continuous stream's, since its delay line holds zeros, and none of them is read.
2. **In the learner's first piece:**
   - each operation's outcome, and its bracket inside its window above;
   - the learner's registers at the end;
   - the probe's set against the model's.
3. **Every read of every piece,** at local 64 q + 63, against the continuous stream's read. The gate `replay` holds the model's pieces to the continuous run on the small plan under both profiles.
4. **This page's judge on the card's reads:** each entry's found count, threshold and pair counts equal to the software part's.

## The controls, with what each printed

Besides the rules' controls above:

| control | the broken thing | what the check showed |
|---|---|---|
| E2's commits at the block's end | update time 0, each commit at its update's index | every set the same; the records differ at exactly 131,072 records, the 16 stretches [u_t, c_t), the first at 16,384, epoch 1 where the fabric's run has 0; every record from 270,336 on the same |
| the second reset left out | no reset at 196,608 | the named set another blob; the records first differ at 221,184 (c_12) |
| the second reset a block late | the reset at 212,992 | the named set another blob; first difference at 221,184 |
| the first reset left out | no reset at 65,536 | **the named set the same blob**; the records first differ at 90,112 (c_4) and agree again from 221,184; the curve's sets differ at g = 0 to 4 |
| the first reset a block late | the reset at 81,920 | as the line above |
| each operation one index outside its window, on the small plan | each of the 34, below its lo and above its hi; the first update and the first reset have lo 0 and no below | 66 cases, each refused as the rule names it: an update SWAP_PENDING below and SWAP_INDEX above, a commit UPDATE_UNFINISHED and SWAP_INDEX, the second reset RESET_PENDING below, a reset SWAP_INDEX above. Each run first differs in the score at the predicted record: c_t for an update or a commit, c_(t+1) for a reset |
| the reset's argument, on the small plan | u - 1, u + 63, u + 64 for each reset | u - 1: update(u) takes (0, 1), unmade; u + 63: the canonical run; u + 64: the next update takes (3, 4) of four trials a block |
| the split | the first held-out trial handed a frame late | the first difference at record B + 65, where the final set and the moved samples predict it |
| the cut | bounds off the grid; a piece starting inside a pulse; a first piece past one buffer | PIECE_CUT, PIECE_CUT, PIECE_LENGTH |
| a piece off the grid, on the small plan | a later piece started 32 frames past its bound | the read at the bound + 63 is its local 31, and its score differs (both profiles) |
| a piece seeded without its offset; a schedule a block late | E1C's two | the first difference at local 63; at local 127 (both profiles) |
| the probe | 63 records; 64 copies of one window; the named set with tap 0, 31 or 63 moved by one; one probe score moved by one | rank 63 and rank 1, nothing solved; each moved set returned as moved; not exact |
| the probe's range (after VE2F) | on frames made for it, 4 taps: a set with a coefficient of 2^50 + 3 and a fifth record whose product, 2^64 + 45,802, wraps in int64 to its score, 45,802; the same set from its four exact records alone; a first coefficient of -131,072, 131,071, -131,073 and 131,072 | not exact, where c069741's int64 check said exact; not exact, by the range; exact True, True, False, False |
| the training replay | one record's score, epoch or flag changed; each set applied from its update's index | 1, 1, 1 records counted; 131,072 |
| the sets | a reset a block late at g = 5; a block early at g = 8; no second reset at g = 8 | each another blob than the part's |
| the judge | thirty changes to the short form's part, each leaving every found count as it was; nine of the verdict's conditions each broken alone | each NOT AS STATED and FAIL; each FAIL |
| the named gain | the verdict's threshold raised just past the named gain, 22.2 standard errors | the verdict fails, and nothing else changed |

## The full run, which is the lead's

    python tests/test_e2f_drift.py --full --out e2f-part.json
    python tests/test_e2f_drift.py --judge e2f-part.json

One part, 25,878,528 frames, seed 2026113000. An ESTIMATE of 8 to 13 minutes of one core. It keeps the stream's noise, 2 bytes a frame, the held-out samples and the records before H. Its record is committed by the lead with the test that holds its hash, as E2's is. *Restated by the lead at round 7's close (2026-12-01):* the record's run took 8 minutes 57 seconds for the part, inside that ESTIMATE, and its verdict was PASS. Its record is [E2F-software.md](../studies/E2F-software.md), with `docs/studies/e2f/` and `tests/test_e2f_full_run.py`.

## Limits

Each is stated by the behaviour it concedes. A fault inside one of these passes the gate.

1. **Frames and no clocks.** Whether the fabric makes an update within F at 64 taps, and the reset at the update's own index as the model does, is RTL-E's benches' and the card's.
2. **The windows are the model's.** A host whose landing passes a margin of 6,912 frames is not described by them. The landings READ from earlier card days were within about 4,400 frames of their placement; that E2C's host lands so is not known until its card day. *Restated by the lead at round 7's close (2026-12-01):* on that card day, 2026-12-01, the learner's 34 operations in each form were none refused, and E2C's judge, which requires every operation's bracket inside its window ([e2c.md](../host/e2c.md), section 6), gave PASS for both forms (the round's ledger, 14:56 and 15:05). The landings' own margins are not restated here; the card day's record is [CARD-r7.md](../studies/CARD-r7.md).
3. **Sensitivity is software's.** The card adds bit identity only.
4. **One draw a form.** The curve's points share H's noise and injections, and a difference between two of them is not two independent figures (e2l.md, limit 3).
5. **The split run is held equal to one `learning` call on the small plan only,** not at the short form's or the full run's size. The argument is that the injector is pointwise, no pulse crosses H, and the core is the same object.
6. **The software run's learner is given the training's truth alone.** The card's learner is given every truth record, and its windows of the held-out trials go into sums no update reads. That changes no record (the small plan's whole call holds it) but changes the learner's counts at a run's end, which are E2C's expectation, not this run's.
7. **The probe's rank is worked on the model's frames.** The card's frames never come back, and are seen only through its records.
8. **The curve, g = 0 to 7, is software replay only,** never on the card.
9. **The reset's equivalent arguments, u to u + 63, are a property of E2's layout,** where the first window after a seam is judged 64 frames later.
10. **The prediction is first order** (e2l.md).
11. **The small plan's results hold at its sizes.** The experiment's own windows are held by the edge runs, all at once, and by the design's table, cell by cell. Each operation one index outside its window, and ten operations alone at their edges, are held on the small plan, not on the experiment's stretch.
12. **Rule 2's control of an update after the training's end runs on the small plan alone.** The experiment's run cannot make one: its learner is given no held-out truth.
13. **The seeds' check reads the tree's literal seeds and E1's six parts.** A seed made by other arithmetic is not seen.
14. **E2's limits 1, 3, 6, 7, 9, 10 and 12 hold here as there,** the judge taking counts on trust among them.

## Register

"The parcel's tests" is `python -m pytest -q -p no:cacheprovider -s tests/test_e2f_drift.py tests/test_e2f_script.py tests/test_e2f_cut.py`. Scratch scripts are in the round's scratch folder, not in the tree.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| F1 | E = 262,144; H = 278,528; the probe 270,336 to 278,527; the updates 16,384 (t + 1), the commits 8,192 later, the resets at 65,536 and 196,608; B and L of both forms, 790,528 and 1,302,528, 13,078,528 and 25,878,528; 6,048 and 102,048 truth records; m 12,000 and 300,000 | COMPUTED | `test_e2f_drift_the_setup_is_the_one_stated` asserts each from `plan` | that test |
| F2 | The injection sets' digests, c633eb89... (short, 6,048 records) and e75f3de8... (full, 102,048), written in the round's ledger at 11:00 before any run | READ | the round's ledger, E2F.md, 11:00; `vectors/e2f/injection_sets.json`; `test_gate_comparison_rules__e2f_rule_1_...` asserts both against two implementations | a digest that differs |
| F3 | The 34 operations' placements, windows and margins of the table above; the least margin 6,912 | COMPUTED | `design_numbers.py` (scratch, imports nothing of the tree), and `test_e2f_script_the_windows_and_placements_are_the_designs_table`, which holds `windows` and `afters` to it cell by cell | that test |
| F4 | On round 5's and round 6's LRN-C card days an operation's first `next_index` read was 83 to 3,137 frames after its placement, and its bracket 157 to 1,251 frames wide | READ | the committed `report.json` of each run under `docs/studies/learn-card/runs/` and `docs/studies/r6-card/lrnc/`, read by `brackets.py` (scratch) | those reports |
| F5 | The first-order prediction: 0.1172, 0.2017, 0.2738, 0.3277, 0.3663, 0.4252, 0.4601, 0.4729, 0.4795 for g = 0 to 8; the frozen model 0.1224, the e1 filter 0.5002; the named gain +0.3571 | COMPUTED | `prediction` in `tests/test_e2f_drift.py`, held by the setup test to the figures the ledger wrote at 10:55 | the formula worked again |
| F6 | In the full run the named model is predicted OUTSIDE the e1 filter's figure: 0.4795 against 0.5002 less 0.0126 | COMPUTED | the setup test | that test |
| F7 | The short form: the frozen model 518 of 4,000, the e1 filter 2,044, the curve 486, 830, 1,150, 1,417, 1,578, 1,820, 1,936, 2,008, the named model 2,014; every entry INSIDE its own D8; the frozen model -23.70 se against the e1 filter's figure, the named model +0.13 se; the named gain +0.3740, se 0.0168, z 22.2, its integers' +0.3638; the gains, standard errors and z of the table above | MEASURED | the parcel's tests, the lines "E2F short form", on this parcel's tree before its commit, 2026-11-30 11:21 and again 11:29, the same lines both times | a rerun, which gives the same counts: the stream is the model's and the rule exact |
| F8 | The short form's instruments: flags 0; the training replay 0 records differing; the probe rank 64, exact on 8,192 (every coefficient in COEFF_MIN to COEFF_MAX, and every score its row times them in Python's integers, as restated after VE2F), the named set; every epoch's first 64 windows rank 64; resets made at 65,537 and 196,609 | MEASURED | `test_gate_statistics__e2f_the_short_form`, `test_gate_replay__e2f_the_probe_fixes_the_named_set_from_its_scores` and the judge's run reasons, in the parcel's tests; the probe's line again after the restated check, 2026-11-30 12:08 | a rerun |
| F9 | Every control's output in the tables above | MEASURED | the parcel's tests, the lines "CONTROL E2F", 2026-11-30 11:21 and 11:29 | a rerun |
| F10 | The card's cut: the learner's pieces from 0, 6,678,528, 13,078,528 and 19,478,528, the first 6,678,528 frames and the rest 6,400,000; the frozen model's and the e1 filter's from 278,528; 77,078,528 frames and 1,618,649,088 bytes of records; each piece under 8,388,484 frames | COMPUTED | `test_e2f_cut_the_card_runs_of_both_forms` | that test |
| F11 | The full run's card runs take about 15.4 s of card time at 200 ns a frame | COMPUTED | 77,078,528 x 200 ns; the rate is round 6's card day's ([CARD-r6.md](../studies/CARD-r6.md)) | the card day |
| F12 | The learner's counts at a run's end: 4 b + n each, nothing skipped, 16 made; 4,512 at the short form's size, 512 given the training's truth alone | COMPUTED | the window rules; `test_e2f_script_the_learners_registers_at_a_runs_end_are_the_window_rules` holds 24 and 24 on the small plan, and 512 on the short form's learner | that test |
| F13 | The seeds: 46 in the tree, the closest two 2^54.15 words apart, every stream under 2^27 words. *Restated by the lead at round 8's merge (2026-12-02):* 2^54.20, 20,640,666,476,960,412 words (seeds 308 apart; parcel E1F's seed check), not 2^54.15; the bound of 2^40 is unaffected | MEASURED | the setup test's line "E2F seeds" | a seed added nearer |
| F14 | A full part takes 8 to 13 minutes of one core | ESTIMATE | E2's full part took 7 min 44 s and 10 min 26 s ([E2-software.md](../studies/E2-software.md), READ); this one has 11 entries to E2's 20 and one learning run of 278,528 frames more | the lead's run |
| F15 | The commit 8,192 frames after its update; the guard 1,024; the seeds 2026113000 and 2026113001; one block after training; the reset's argument u_t; the frozen model's and the e1 filter's first piece from H; the curve in software only; no new refusal name; no row in `tests/gates.toml` | DECISION | E2F's design, the round's ledger 10:55, ruled by the lead at 10:59 with its seven asks as recommended | the lead or the owner deciding otherwise |
| F16 | The parcel's three files were 41 tests in these runs, and are 42 since VE2F's control was added. Run alone the 41 took 64.99 s. In the gate's first size they took 91.31 s (`test_e2f_cut` 37.51, the short form's one run among them; `test_e2f_drift` 7.09; `test_e2f_script` 46.71) of the model-tests stage's 621.37 s for 2,481 tests, while parcel RTL-E's second size ran beside it in Docker | MEASURED | alone: the parcel's tests, 2026-11-30 11:29:14 to 11:30:21, "41 passed in 64.99s", on a desktop other work shared. In the gate: run `20261130-113107-cafce05`, 11:31:07 to 11:42:43, each test's `time` in the model-tests stage's junit file under `verify/state/<run id>/model-tests/`, summed by file; that run failed on the registry stage alone, by five test names since changed, and nothing else of the tests | a rerun; the times move with the desktop's load |
| F17 | Fourteen faults of this parcel's own, each planted alone in a copy of the tree, each failed the test named for it: the reset's window lo a frame low; the guard a frame short; the reset named before its update; the delay a frame short; the probe's rank one short; the probe's exact check always true; the card's first piece ending at H; the reads a frame early; the training replay from the updates' indexes; the resets left out of the run's reasons; the probe left out of the verdict; a report of any set; the epochs' ranks of the first epoch alone; the held-out schedule a frame late | MEASURED | `mutate.py`, a script in the round's scratch folder, **not in the tree**, 2026-11-30 11:25:52 to 11:28:57; each change is a one-place edit a reader can make by hand and run the named test against | a fault of another shape that passes: each limit above names one |
| F18 | After VE2F, five changes to the probe's check, each alone, each failed the range control at the assertion its fault predicts: c069741's own int64 check (the garbled set called exact); the range left out (the four exact records called exact); `holds_in_integers` in int64 (it called the wrapped rows true); the range one short at COEFF_MAX, and at COEFF_MIN (the edges) | MEASURED | `mutate.py` (scratch, not in the tree), 2026-11-30 12:09:35 to 12:09:47, each failing line printed | a fault of another shape that passes |
