# Stage E2's noise-colour form on the card: the fabric's learner on replayed coloured noise

*Made again by the lead on 2026-12-15, round 10, on v1.1's image img-v11a under the tree's definition, every run the model's and E2K's judge's output byte for byte ([CARD-v11.md](CARD-v11.md), D7). This page and its record, [e2k-card/](e2k-card/), are the first day's and are kept as they were. The record judged by the tree is round 10's.*

Round 9's colour try on the card, the lead's, on 2026-12-08, 14:00:21 to 14:03:40 (CK1). The image was round 8's, l-r8a, at DATA_CLK 100 MHz ([CARD-r8.md](CARD-r8.md), "The image"; CK8). The host was the tree's, exported at b43d5ea (CK9). The experiment is parcel E2K's ([e2k.md](../model/e2k.md)), whose full run in software is [E2K-software.md](E2K-software.md).

Two steps ran on the U50, one after the other:
- **C1:** E2K's short form, 4 runs;
- **C2:** E2K's full form, 6 runs.

The card replayed each form's coloured recordings from HBM through `krnl_replay`, in the source's place ([rtlr.md](../rtl/rtlr.md)). The colour is in the files: the fabric never makes it. Each step was copied back to the desktop and judged there by `hw/e2k/e2k.py compare`, every record held to the reference model's run of the same case. **Every run passed** (CK2, CK3):
- `== E2K VERDICT short: PASS`;
- `== E2K VERDICT full: PASS`.

**What it rests on: bit identity, and its authority is the model** (D0, section 2):
- every score record of the 10 runs is the model's, by its SHA-256 and by blocks of 65,536 records;
- each run's kept reads and its first 64 records are the model's, and each replay buffer, read back after its run, held the recordings its list names;
- in each learner run, all 34 operations are taken as the model's, inside their windows, and the learner's 20 registers at the end are the model's. Those operations are 16 updates, 16 commits and two resets, at 65,536 and 196,608;
- the set a probe solves from the card's own score words, over records 270,336 to 278,527, is the model's named set at all 64 taps.

One premise rests on the second authority, the statistics: in each form, every read of each model's pieces is the statistics' read of the continuous stream there (`expect`'s PREMISE EQUAL, CK9), and the card's reads are those reads (CK2, CK3).

**It is not evidence about sensitivity.** The experiment's part on the card's reads is the software part, entry by entry and check by check. The experiment's own judge, run on it, printed its output on the software part byte for byte, 22 lines, and returned 0 (CK4). So the full form's figures are E2K's software result, read back from the card's records:
- the frozen model found 7,871 of 50,000 (0.15742);
- the whitened filter found 18,808 (0.37616);
- the reset learner's named set found 7,597 (0.15194);
- T1 to T4 HELD.

**What is new on the card** (each a bit-identity result):
- **The fabric's learner on replayed noise.** Round 8's E3 runs replayed recordings under sets trained on the desktop, and E1F's learner learned on the source's noise. Here the learner's runs take the replay's frames: 34 operations with two resets, a set made and committed in the fabric from replayed coloured noise, and that set solved from the card's score words. That no card day had done this before is READ: of the committed box scripts, only `hw/e2k/box_e2k.sh` passes both `--replay` and `--learn`. S24C's replay row held the combination in simulation first (CK10).
- **W5 of round 9's plan,** "On the card, the colour form's runs are the model's word for word, replayed by round 8's image", BELIEVED until today, is MEASURED for both forms.

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

## The result

**The short form** (C1; CK2):

| run | case | frames | blob, epoch | learner operations | records against the model's | reads kept |
|---|---|---|---|---|---|---|
| s-learner | the learner's piece, 0 to L | 1,302,528 | frozen, 0 | 34, each taken as the model's | IDENTICAL | 20,352 and 64 head records |
| s-frozen | H to L | 1,024,000 | frozen, 0 | | IDENTICAL | 16,000 and 64 |
| s-whitened | H to L | 1,024,000 | whitened, 0 | | IDENTICAL | 16,000 and 64 |
| s-changed | H to L, one sample changed | 1,024,000 | whitened, 0 | | IDENTICAL | 16,000 and 64 |

- s-learner's registers at the end: 20 of 20 the model's. The probe solved the model's named set at all 64 taps; it gives the card's score at all 8,192 records.
- Each model's 16,000 reads were the continuous stream's: the named set at epoch 16, the frozen model and the whitened filter at epoch 0, flags 0.
- **The control was SEEN.** s-changed has one sample of `e2k-short-018.rec` changed, at stream index 378,545. Its records are its own model run's, the same as s-whitened's to record 100,016 and different at record 100,017: score -191,358,038 where s-whitened's is -191,312,776, as the model predicted before the card ran.
- The experiment's part on the card's reads is the short software part. Found of 4,000: frozen 574, whitened 1,617, the named set 408. The software verdict is PASS, with T4 NOT HELD in the short form, as in software.

**The full form** (C2; CK3):

| run | case | frames | blob, epoch | records against the model's | reads kept |
|---|---|---|---|---|---|
| f-learner-p0 | the learner's piece, 0 to B | 6,678,528 | frozen, 0; 34 operations, each taken as the model's | IDENTICAL | 104,352 and 64 |
| f-named-p1 | B to L | 6,400,000 | the named set, 16 | IDENTICAL | 100,000 and 64 |
| f-frozen-p0 and p1 | H to B, B to L | 6,400,000 each | frozen, 0 | IDENTICAL each | 100,000 and 64 each |
| f-whitened-p0 and p1 | H to B, B to L | 6,400,000 each | whitened, 0 | IDENTICAL each | 100,000 and 64 each |

- f-learner-p0's registers at the end: 20 of 20 the model's. Its first operation, update(16,384), left a margin of 15,517 frames, and its last, commit(270,336), 6,612. The probe solved the model's named set at all 64 taps over records 270,336 to 278,527, and it gives the card's score at all 8,192.
- Each model's 200,000 reads were the continuous stream's, at the epochs above, flags 0.
- **The experiment's part on the card's reads is E2K's committed part.** The cases' `software-full.json` is `docs/studies/e2k/e2k-part.json` byte for byte (CK5). Found of 50,000 (CK4):
  - frozen 7,871;
  - whitened 18,808;
  - the reset learner's sets at g = 0 to 8: 7,559, 7,178, 7,880, 7,979, 8,490, 5,240, 7,632, 8,272 and 7,597, the last the named model.
  - The software verdict is PASS, T1 to T4 HELD.

## How it was run

- **The decision** (CK6): the try was planned for Thursday or Friday. On Logan's word, "Yes, today", it ran on 2026-12-08, the card being free until cft-fp256's nightly window at 18:00.
- **Bookings** (CK6):
  - B0845 (u50, exclusive) and B0846 (box, shared), each 14:00 to 14:15, booked at 13:58:52 and released at about 14:05. The card time fell inside them.
  - B0843 and B0844, 14:15 to 17:45, booked at 13:47:56 and cancelled at 14:05, unused.
  - The desktop's prep and judges ran under B0842 and B0847, each shared.
  - The Overseer was told before and after.
- **The inputs, fixed before the card ran** (CK9):
  - both forms' recordings, the short form's software part, the cases and the model's expectations, made on the desktop in a detached worktree at b43d5ea, 13:48:01 to 13:58:10;
  - every recording is the committed one: 33 and 217, of 1,302,528 and 13,078,528 frames;
  - every premise EQUAL;
  - each cases folder hashed then, the lists 57398f74... (short) and 5f95b334... (full).
- **The host on the box,** b43d5ea's `host`, `model`, `spec` and `hw`, a tar of 1,198,080 bytes (88ae7261...). The prep, 13:58:38 to 13:58:40:
  - found every file of the cases and recordings the desktop's;
  - built the shim, exit 0, and found the C++ parse in it;
  - imported the library, `run_piece`, `keep` and the manifest's reader under the definition 7f0620d66862ff97, and found the replay in the library.
- **The scripts:**
  - the committed `hw/e2k/box_e2k.sh`, whose first live run C1 was;
  - the lead's, not committed since they name the box: `make_cases_k9.sh`, `box_prep_k9.sh`, `start_k9.sh` and `after_k9.sh`.

  `start_k9.sh`'s first try at 14:00:01 refused itself, HELD, because its check took a booking number from the text of the lead's own booking. It was corrected to read each line's own ID, and C1 started at 14:00:21. Nothing had reached the box.
- **The copy back** (CK7): every file of each step's SHA256SUMS was the same on the desktop, 40 and 46 files. The run folders on the box were 107,438,931 and 185,034,230 bytes. In C2 the box removed each host-loaded run's records and trace once keep found it IDENTICAL, as `box_e2k.sh` does. Each run folder was removed from the box after its check, and the cases, recordings and host tree at 14:05:04.
- **The judges,** on the desktop in the worktree: C1's from 14:01:05 to 14:01:16 and C2's from 14:03:58 to 14:04:37, each exit 0 with its verdict PASS (CK2, CK3). C2 began after C1's verdict.
- **The card's health** (CK8): HEALTHY before and after each step, 14.34 to 14.38 W, the FPGA at 34 to 35 C, HBM at 29 to 30 C. l-r8a's UUID, A267C36F-..., was loaded before and after each step; the card had held it since the morning's records day ([CARD-r9-records.md](CARD-r9-records.md)). No process held the card's device files at the end of either step.
- **The image:** before each step, `hw/manifest.py` held it to its manifest and to the commit 174246a8..., and its control refused both planted manifests by name: CONTROL-DETECTED (CK8).

**The committed record,** under [e2k-card/](e2k-card/), 72 files of 460,707 bytes (CK11):
- `cases/`, the model's side, 30 files of 308,624 bytes:
  - each cases folder's list of SHA-256, as made before the card;
  - each form's `cases.json`, run order, list of recordings, learner's script, software part, three blobs, premise, and each run's expectation.
- `short/` (18 files, 54,715 bytes) and `full/` (24 files, 97,368 bytes):
  - the judge's printed output with LF line ends, and the JSON it wrote;
  - the box's SHA256SUMS and the box's log of the step;
  - the manifest's check and its control as the box wrote them;
  - each run's report.json, log and the box's `records.sha256`.

**Left out** (CK11):
- the five records.bin that came back, 232,114,176 bytes: C1's four and f-learner-p0's. C2's other five were hashed on the box and removed there, as its log says;
- every run's kept reads and head, and the box's `hashes.json` with its block hashes and flags;
- the traces;
- the six xbutil reports of each step, whose lines that matter the step's log holds;
- the planted manifests;
- the recordings;
- the cases' binary files, pieces, schedules, replay lists and noise table, which the lists hashed before the card name.

No file of the record holds a personal path, an address or a user's name. No line was changed but the printed outputs' line ends.

`tests/test_e2k_card_record.py` holds the record: the files' hashes, the model's side against the lists made before the card, the tree's judges where they can run on the committed files (each skipping by name, E2K-CARD-STALE, under another definition, with a control), and the agreement of the record and the printed outputs.

## Limits

1. **One card, one sample format, s16x1,** at the image's own clock. Nothing is shown of s24x3, whose image does not exist (round 9's two links gave none).
2. **The records are held by their hashes.** The card's records, kept reads and heads are not committed. The judges' block-by-block comparison, the probe's solve, the reads against the continuous stream and the control's first difference were the judges' work on the desktop. Their lines are held as printed.
3. **The card's clock was not read on the card.** That it ran at 100 MHz is BELIEVED, from the image's Scalable Clocks and the manifest's check. No run was timed.
4. **Not a sensitivity result.** No efficiency is measured here. Every count is E2K's software result, read back. The finding that the fabric's learner gains nothing over the frozen model in the colour, and that both fall short of the whitened filter, is software's ([E2K-software.md](E2K-software.md)).
5. **The short form's software part was made on the day** from the committed recordings, not committed beforehand. It is held as the cases' `software-short.json`, hashed before the card ran.
6. **The test holds the record, not this study.** `tests/test_e2k_card_record.py` reads no line of this file. The steps' times, the card's power and temperatures and the bookings are held by no test, or only by their files' hashes.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| CK1 | The card ran on 2026-12-08 in two steps, one after the other: C1, the short form, its log 14:00:21 to 14:00:40; C2, the full form, 14:01:31 to 14:03:40; each started by the lead's `start_k9.sh` and run by `hw/e2k/box_e2k.sh`, detached | MEASURED | `e2k-card/short/day.log`, `e2k-card/full/day.log`, their time lines; the round's ledger, `lead.md`, 2026-12-08 14:01 and 14:05 | the logs |
| CK2 | C1: s-learner 1,302,528 records, s-frozen, s-whitened and s-changed 1,024,000 each, every one IDENTICAL to the model's run; s-learner's 34 operations each taken as the model's, its registers 20 of 20; the probe the model's named set at all 64 taps; 16,000 reads a model, each the continuous stream's; the control SEEN at record 100,017, score -191,358,038 against -191,312,776; `== E2K VERDICT short: PASS`, the judge 14:01:05 to 14:01:16, exit 0 | MEASURED | `e2k-card/short/compare-output.txt`, `day.log` | a judge's line |
| CK3 | C2: f-learner-p0 6,678,528 records, the five host-loaded runs 6,400,000 each, every one IDENTICAL; f-learner-p0's 34 operations each taken as the model's, its registers 20 of 20; the probe the model's named set at all 64 taps; 200,000 reads a model, each the continuous stream's; `== E2K VERDICT full: PASS`, the judge 14:03:58 to 14:04:37, exit 0 | MEASURED | `e2k-card/full/compare-output.txt`, `day.log` | a judge's line |
| CK4 | On the full form's card part: found of 50,000 frozen 7,871 (0.15742), whitened 18,808 (0.37616), the named set 7,597 (0.15194), T1 to T4 HELD; the experiment's judge printed its software output byte for byte, 22 lines, exit 0. These are E2K-software's figures | READ | `e2k-card/full/compare-output.txt`, the PART and JUDGE lines; [E2K-software.md](E2K-software.md) | the outputs |
| CK5 | `e2k-card/cases/full/software-full.json` is `docs/studies/e2k/e2k-part.json` byte for byte | MEASURED | `cmp`, by the lead, 2026-12-08 14:16; held by the test | `cmp` |
| CK6 | Logan's "Yes, today", 2026-12-08, before 13:45:21; B0843 and B0844 (14:15 to 17:45) booked 13:47:56 and cancelled 14:05; B0845 (u50, exclusive) and B0846 (box, shared), 14:00 to 14:15, booked 13:58:52 and released about 14:05; B0842 and B0847 on the desktop | READ | the session; the TimeSheet; the round's ledger, 13:48, 14:01 and 14:05 | the TimeSheet's log |
| CK7 | Every file of each step's SHA256SUMS the same on the desktop, 40 and 46 files; the box's run folders 107,438,931 and 185,034,230 bytes; each removed from the box after its check | MEASURED | `after_k9.sh`'s output in the round's folder; the ledger, 14:01 and 14:05 | `sha256sum -c` again on the copies |
| CK8 | HEALTHY before and after each step; 14.344821, 14.355183, 14.353685 and 14.375445 W; FPGA 34 to 35 C, HBM 29 to 30 C; the UUID A267C36F-9BB0-A846-B781-F0F43010B48C before and after each; DATA_CLK 100 MHz in the image's Scalable Clocks, KERNEL_CLK 500; the manifest's check OK at 174246a8... and its control CONTROL-DETECTED before each step; that the card ran at 100 MHz is BELIEVED | READ | `e2k-card/*/day.log`, `manifest-check.txt`, `manifest-control.txt` | the logs |
| CK9 | The inputs made by the lead's `make_cases_k9.sh` in a worktree at b43d5ea, 2026-12-08 13:48:01 to 13:58:10, exit 0; 33 and 217 recordings, each the committed one; the premise EQUAL, 16,000 and 200,000 reads a model; the cases' lists 57398f74... and 5f95b334...; the host tree's tar 1,198,080 bytes, 88ae7261...; the box's prep 13:58:38 to 13:58:40, every file the desktop's, the shim built and the C++ parse found | MEASURED | `make_cases_k9.out` and `prep_k9.out` in the round's folder; the ledger, 14:01 | the outputs |
| CK10 | Before this day no card run had fed the learner from the replay: of the committed box scripts, `hw/e3c/box_e3.sh` replays without `--learn`, `hw/e1f/box_e1f.sh`, `hw/e2c/box_e2.sh` and `hw/lrnc/box_lrnc.sh` learn without `--replay`, and only `hw/e2k/box_e2k.sh` passes both; S24C's finding of 2026-12-07, that `host/run_case.py` refuses `--learn` only with `--swap-blob`, and its replay row (`bench_s24c_replay.py`, s16x1), which held the combination in simulation | READ | `grep -- --replay hw/*/box_*.sh` and `grep -- --learn hw/*/box_*.sh`, by the lead, 2026-12-08; the round's ledger, 2026-12-07 07:55 | a card record of an earlier day with `--replay` and `--learn` |
| CK11 | The record: 72 files of 460,707 bytes, `cases/` 30 of 308,624, `short/` 18 of 54,715, `full/` 24 of 97,368; left out the five records.bin that came back, 232,114,176 bytes (27,353,088 + 3 x 21,504,000 + 140,249,088) | COMPUTED | `find` and `wc -c` over `e2k-card/`; the logs' keep lines | the files |
