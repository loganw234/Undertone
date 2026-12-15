# Recorded noise and the fabric's learner on the card

*Made again by the lead on 2026-12-15, round 10, on v1.1's image img-v11a under the tree's definition, every run the model's and E3's judge's output byte for byte ([CARD-v11.md](CARD-v11.md), D6). This page and its record, [r8-card/](r8-card/), are the first day's and are kept as they were. The record judged by the tree is round 10's.*

Round 8's card day, the lead's, on 2026-12-03, 08:15:05 to 08:31:08 (CR1). The image was round 8's, l-r8a: a full link of 174246a, which holds the replay of recorded noise from the card's memory ([rtlr.md](../rtl/rtlr.md)) beside round 7's learner, built with the split floorplan, the build's default, no `--floorplan` given, at DATA_CLK 100 MHz (CR9). The host was r8's, exported at f209bd0, whose host, model and definition are d15c007's (CR13). Four steps ran on the U50, one at a time:
- **C1:** stage E3's short form, 3 runs on recorded noise ([e3c.md](../host/e3c.md));
- **C2:** E3's full form, 32 runs: four stations, four pieces each, each piece under the station's learned set and under E0's matched filter;
- **C3:** stage E1 with the fabric's learner, E1F's short form, 3 runs ([e1f.md](../model/e1f.md));
- **C4:** E1F's full form, 8 runs.

Each step was copied back to the desktop and judged there, every record held to the reference model's run of the same case: by `e3c.py compare` for E3 and by `e1f.py compare` for E1F. C3 and C4 began on the box while C2's judge still ran (CR18). **Every run passed** (CR2 to CR5):
- `== E3 CARD VERDICT short: PASS` and `== E3 CARD VERDICT full: PASS`;
- `== E1F CARD VERDICT short: PASS` and `== E1F CARD VERDICT full: PASS`.

**What it rests on: bit identity, and its authority is the model** (D0, section 2):
- every score record of every run is the model's, by its SHA-256: E3's 35 runs and E1F's 11;
- in E3's runs, every read the judge reads and the first 64 records of each run are the model's, and each run's replay buffer, read back from the card's memory after the run, held the recordings the cases name;
- in E1F's runs, every learner operation's outcome is the model's, inside its window, and so are the learner's 20 registers at the end of each learner run; in each form, the set a probe solves from the card's own score words is the model's named set at every tap.

Two premises rest on the second authority, the statistics. In E3, every read of the model's runs is the statistics' read of the same samples, and at every station the card's baseline reads were the statistics' at every read. In E1F, every read of every piece equals the statistics' read of the continuous stream there.

**It is not evidence about sensitivity.** E3's four card parts are E3's committed parts byte for byte, and E3's own judge, run on them, prints its committed output byte for byte (CR7). So E3's readings, MPP REACHES, CDM REACHES, HDH SHORT and SRN REACHES, are E3's software result ([E3-software.md](E3-software.md)), read back from the card's records. E1F's judge on the card's reads gives every field it holds of E1F's software part, and E1F's verdict PASS (CR6). The full form's 50,010 of 100,000 found is E1F's software result ([E1F-software.md](E1F-software.md)), read back. Neither adds anything to what software said.

**What is new on the card** (each a bit-identity result):
- **recorded noise replayed from the card's memory:** l-r8a is the first image to hold the replay (CR9), and E3's 35 runs are the replay's first runs on the card;
- **E1 with the fabric's learner:** in each E1F form the learner ran from the blank set, made its set at the update and committed it, and the set it committed, solved from the card's score words, is the model's named set (CR6). The full form's is the set E1F's software run named.

E3's learned sets were trained on the desktop and loaded by the host, as E3's software run trains them: E3 on the card did not learn in the fabric.

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

## The result

**E3's short form** (C1; CR2). The runs are on the short station's held-out blocks, SRN's:

| run | case | blob, epoch | records | records against the model's | reads and head kept |
|---|---|---|---|---|---|
| s-matched | its first held-out block | the matched filter, 0 | 65,536 | IDENTICAL | 1,024 reads and 64 records, the model's |
| s-learned | the same block | SRN's learned set, 1 | 65,536 | IDENTICAL | 1,024 reads and 64 records, the model's |
| s-swapped | its blocks 1 then 0 | the matched filter, 0 | 131,072 | IDENTICAL | 2,048 reads and 64 records, the model's |

- Each replay buffer read back held its 1, 1 and 2 recordings, each by its SHA-256 as the cases name it, the guard intact.
- **The control was SEEN.** s-swapped's records are its own model run's. Against the model's run of the same two blocks in order, s-ordered, never run on the card, they differ first at record 1, in the score: -132,030 where the ordered run's is -238,680, as predicted.

**E3's full form** (C2; CR3). At each station, eight runs of 6,553,600 records: pieces p0 to p3, each under the station's learned set at epoch 1 and under the matched filter at epoch 0.

| station | premise | runs | records against the model's | the card's part |
|---|---|---|---|---|
| MPP | EQUAL | 8 | IDENTICAL each | EQUAL to E3's committed part, key for key |
| CDM | EQUAL | 8 | IDENTICAL each | EQUAL to E3's committed part, key for key |
| HDH | EQUAL | 8 | IDENTICAL each | EQUAL to E3's committed part, key for key |
| SRN | EQUAL | 8 | IDENTICAL each | EQUAL to E3's committed part, key for key |

- Each run kept 102,400 reads and 64 head records, the model's. Each replay buffer read back held its 100 recordings as the cases name them, the guard intact.
- At every station the card's baseline reads were the statistics' at every read, and the card's core was the baseline's on the first 256 trials.
- **E3's own judge on the four card parts** printed `docs/studies/e3/run/judge-output.txt` byte for byte and returned 0: "E3 SOFTWARE: the experiment held at every station".
- The four card parts, as E3's judge read them, are `docs/studies/e3/run/e3-<S>.json` byte for byte (CR7).

**E1F's short form** (C3; CR4):

| run | case | frames | blob, epoch | learner operations | records against the model's | registers at the end |
|---|---|---|---|---|---|---|
| s-learner | the learner's piece | 1,171,456 | blank, 0 | 2, 0 refused | IDENTICAL | 20 of 20 the model's |
| s-matched | held piece 0 | 1,024,000 | the matched filter, 0 | | IDENTICAL | |
| s-moved | the learner's piece | 1,171,456 | blank, 0 | 2, 0 refused | IDENTICAL | 20 of 20 the model's |

- s-learner's update at 131,072 and its commit at 139,264 were each taken, as the model's, inside its window. The commit's margin left was 6,466 frames, and s-moved's 6,467.
- Records 0 to 139,263 of s-learner were the blank set's: epoch 0, flags 0, score 0.
- The probe solved the model's named set at all 64 taps from the card's score words over records 139,264 to 147,455. That set gives the card's score at all 8,192 of them.
- Each model's 16,000 reads were the continuous stream's.
- **The control was SEEN.** s-moved, the learner's run with its update a trial early, at 130,944, is its own model run's. It differs from s-learner's model run first at record 139,264, in the score: -640,048,393 where s-learner's is -640,137,826, as predicted.
- E1F's judge on the card's reads: every field of the part the software part's, E1F's verdict PASS, the software's.

**E1F's full form** (C4; CR5):

| run | case | frames | blob, epoch | records against the model's | registers at the end |
|---|---|---|---|---|---|
| f-learner-p0 | the learner's piece | 8,257,536 | blank, 0; 2 operations, 0 refused | IDENTICAL | 20 of 20 the model's |
| f-learner-p1 | held piece 1 | 6,656,000 | the named set, 1 | IDENTICAL | |
| f-learner-p2 and p3 | held pieces 2 and 3 | 6,400,000 each | the named set, 1 | IDENTICAL each | |
| f-matched-p0 | held piece 0 | 6,144,000 | the matched filter, 0 | IDENTICAL | |
| f-matched-p1 | held piece 1 | 6,656,000 | the matched filter, 0 | IDENTICAL | |
| f-matched-p2 and p3 | held pieces 2 and 3 | 6,400,000 each | the matched filter, 0 | IDENTICAL each | |

- The update at 2,097,152 and the commit at 2,105,344 were each taken, as the model's, inside its window. The commit's margin left was 6,496 frames.
- Records 0 to 2,105,343 of f-learner-p0 were the blank set's.
- The probe solved the model's named set at all 64 taps over records 2,105,344 to 2,113,535, and it gives the card's score at all 8,192.
- Each model's 400,000 reads were the continuous stream's.
- E1F's judge on the card's reads: every field of the part the software part's, E1F's verdict PASS, the software's.

**The learner on the card** (CR6). The named set the probe solved is the model's in each form, the short form's 2c32cd29... and the full form's 6ce44626..., each by the blob's own hash. The full form's is the set of E1F's committed part: the cases' `software-full.json`, which E1F's judge held the card's part to, is `docs/studies/e1f/e1f-part.json` byte for byte. Among the fields that judge holds is the count found: 50,010 of 100,000 in the full form and 2,023 of 4,000 in the short.

**The host kept up** in every run of the day. The record queue's peak was 1, and the least slack was 129,700 frames, in f-learner-p2 (CR8). Six runs wrote no truth record while running and report no slack: E3's short form's three, f-learner-p1, f-matched-p0 and f-matched-p1.

## The image

| image | commit | how made | DATA_CLK | bytes | SHA-256 |
|---|---|---|---|---|---|
| l-r8a | 174246a | round 8's full link: the split floorplan by default, no `--floorplan` given | 100 MHz asked and achieved; HBM 450 | 40,120,646 | cd0a6078...0f04 |

(CR9.)
- Routed, the kernel clock's worst slack was +0.267 ns, with 0 of 295,828 endpoints failing. The design's, +0.055 ns, is on a platform transceiver clock, as round 7's was ([krnl.md](../rtl/krnl.md), K45). The placer's estimate was +0.035 ns. The link took 2 h 03 min 36 s, from 13:52:09 to 15:55:45 on 2026-12-02.
- `git diff 174246a d15c007 -- rtl spec hw ':!rtl/tb'` is empty, so the image's RTL is the tree's (CR13).
- **Before each step,** `hw/manifest.py` held the image to its manifest, the commit named 174246a8..., and its control refused both planted manifests by name, MANIFEST-HASH and MANIFEST-CLOCK: CONTROL-DETECTED ([prov.md](../rtl/prov.md); CR10).
- The card loaded it during C1. Before C1 the card held another image, 16658FE4-... After every step the dynamic region listed `undertone_krnl_1` under l-r8a's UUID, A267C36F-... (CR16).

**That the card ran it at 100 MHz** is BELIEVED (CR10). Before each step, on the box, the image's Scalable Clocks read DATA_CLK 100 MHz (trap 20), and the manifest's check held the image's kernel clock to the manifest's 100. No clock was read on the card, and no run of the day was timed.

## How it was run

- **Bookings** (CR11): B0626, u50, exclusive, and B0627, box, sensitive, each 2026-12-03 08:15 to 10:45, booked on 2026-12-02 at 13:42:38 after cft-fp256's lead said yes to the window. B0626 was released at 08:33:35 and B0627 at 08:36:09, and cft-fp256's lead was told.
- **The inputs,** fixed before the card ran (CR12, CR13):
  - E3's and E1F's cases and the model's expectations of each, made on the desktop from an export of f209bd0, 2026-12-02 14:12:22 to 14:33:16. Every premise was EQUAL. They were hashed then: the lists 680dead7... and d77f0c9f...
  - `git diff f209bd0 d15c007 -- model spec learn stats host hw` is empty. f209bd0 to d15c007 changes four files: `docs/rtl/rtlr.md`, `rtl/tb/bench_rtlr_host.py`, `rtl/tb/benches.toml` and `tests/test_rtl_r_manifest.py`.
- **The host on the box,** f209bd0's `host`, `model`, `spec` and `hw`, a tar of 1,013,760 bytes. The prep, 14:35:37 to 14:36:02 on 2026-12-02, found each tar the same on the box and every recording E3's cases name by its SHA-256. It built the shim with exit 0, found the C++ parse in it, imported under the definition 7f0620d66862ff97, and found the replay in the library. Each step's log names the shim and five files of the host tree by their SHA-256. The seven files the four logs name between them are d15c007's byte for byte (CR13).
- **The gate's second size** passed on f209bd0 and on d15c007, each with nine inner checks skipped by name, the card records alone (CR12).
- **The scripts:**
  - the lead's, in the round's folder and not committed, since they name the box: `start_c8.sh`, which refused a card run outside its bookings, `box_prep_c8.sh`, `copy_back_c8.sh` and the run sheet;
  - the committed `hw/e3c/box_e3.sh` and `hw/e1f/box_e1f.sh`.
  - Each step ran detached on the box, one at a time.
- **The order** (CR18): C1 was judged PASS before C2 began. C3 began at 08:27:37, as C2's judge began; C3's judge passed at 08:28:11, and C4 began at 08:28:17. C2's verdict, PASS, came at 08:30:27, while C4 ran. Round 7 judged each step before the next.
- **The copy back** (CR14): every file of each step's SHA256SUMS was the same on the desktop. Each run folder on the box, before the desktop's judges wrote their JSON into the copies, was 6,788,782 bytes for C1, 69,645,261 for C2, 77,872,331 for C3 and 1,152,288,442 for C4. Each copy is larger by exactly what its judge wrote. The box's folder for the round, 3.1G, was removed whole at 08:36:05 to 08:36:07, after the link's folder was copied back and checked.
- **The judges,** the lead's, on the desktop in the export of f209bd0: each exited 0, its last line its verdict (CR15). The full forms' printed outputs were kept. The short forms' were not, and they were run again for this record on 2026-12-03, 18:48:54 to 18:49:23, on the same folders. Each verdict and control line was the ledger's, and each JSON written again was the day's, byte for byte.
- **The card's health** (CR16): HEALTHY before and after every step.
  - Before C1, 22.0 W, the FPGA at 32 C, with the other image loaded.
  - After C1, and before and after C2 to C4, 14.31 to 14.40 W, the FPGA at 34 to 35 C and HBM at 29 to 30, with l-r8a's UUID loaded.
  - No process held the card's device files at the end of any step.

**The committed record,** under [r8-card/](r8-card/), 210 files of 1,365,094 bytes (CR17):
- `cases/`, the model's side, 63 files:
  - each cases folder's list of SHA-256, as made before the card;
  - E3's two run orders and each run's expectation, with s-ordered's, which the short form's control is held against;
  - E1F's two run orders, each run's expectation and each form's premise, its `cases.json`, its three scripts, its two named sets, and its two software parts.
- `e3-short/` and `e3-full/`: the judge's printed output with LF line ends, its JSON, the box's SHA256SUMS, each run's report.json, log and the box's `records.sha256`, the manifest's check and its control as the box wrote them, and the box's log of the step.
- `e1f-short/` and `e1f-full/`: the same, with no `records.sha256` (E1F's records came back) and no manifest files (the box wrote those lines to the log alone).

**It is larger than round 7's,** 290,261 bytes ([CARD-r7.md](CARD-r7.md)). E3's full form's folder is 743,530 bytes, and the 32 expectations of its runs under `cases/` 464,992. Each of those runs names its 100 recordings' SHA-256 in its report, in its expectation and in the judge's JSON, and the judge's JSON, 433,340 bytes, holds the four card parts too.

**Left out** (CR17):
- every records.bin that came back, 14 files of 1,195,794,432 bytes. E3's full form's 32 were hashed on the box, their hashes kept in `records.sha256`, and removed there, as C2's log says;
- E3's kept reads and heads, 70 files of 68,945,856 bytes, held here by the box's sums against the expectations' hashes;
- the box's `hashes.json` of each E3 run, 35 files of 475,789 bytes, holding each run's block hashes and flags;
- the six `trace.json` the desktop holds, 40,935,061 bytes, of E3's short form and E1F's learner runs. The box removed the other runs' traces before its sums, as the logs of C2 to C4 say;
- each step's six xbutil reports, 24 files of 30,875 bytes, named in the box's sums, whose lines that matter the step's log holds;
- the manifest control's planted manifests, 8 files of 105,552 bytes: the image's manifest with one line changed, their refusals in each step's log;
- the four card parts E3's judge read, 185,214 bytes: they are E3's committed parts byte for byte, and the test writes them again from the judge's JSON;
- the cases' other files: E3's 181 files of 415,374,417 bytes and E1F's 39 files of 79,716,620. Of them, 77 of E3's (35,088,209 bytes) and 19 of E1F's (11,177,228 bytes) are in the lists hashed before the card: each case's piece, schedule and replay list, the noise tables, E3's `cases.json`, its stations' files, its list of recordings, its training and premise files, E1F's stream files, and the other blobs. The rest are binary: the model's samples, kept records, reads and heads, and the statistics' reads.

No file of the record holds a personal path, an address or a user's name, so no line was changed but the printed outputs' line ends.

`tests/test_r8_card_record.py` holds eight things:
1. each file's hash, and that the folder holds nothing else;
2. the tree's E3C judge on the committed reports and JSON: each run's end by `e3c.run_end`, its read-back list the expectation's, and `e3c.run_line` of each run the committed output's line; the short control's line from the committed prediction;
3. E3's own judge, `e3c.judge_output`, on the four card parts in the judge's JSON: E3's committed output byte for byte, each part E3's committed part byte for byte;
4. the tree's E1F judge: E2C's `ops_lines` and `registers_lines`, which E1F's judge calls, print each learner run's lines word for word; the probe's model column is the committed named set's coefficients; each software part's verdict PASS; the full one E1F's committed part byte for byte. Tests 2 to 4 each skip by name, R8-CARD-STALE, under another definition;
5. that the committed cases are the bytes their lists hashed before the card;
6. that E3's record and printed outputs agree, reading no definition and no judge;
7. the same for E1F's;
8. that skip's control.

## Limits

1. **One card, one sample format, s16x1,** at the image's own clock. Nothing here is shown of s24x3, or of a faster clock.
2. **The records are held by their hashes.** The card's records are not committed, nor E3's kept reads, nor the model's samples and reads, nor the statistics' reads. The test holds each records hash, and E3's kept reads' and heads', against the model's expectation. The judges' block-by-block and field-by-field comparisons, the card parts' making from the card's reads, E1F's probe, reads, blank stretch and judge, and both controls are the judges' work on the desktop, and their lines are held as printed.
3. **The short forms' printed outputs are the judges' second run.** That they are the day's text rests on the judges being deterministic on the same files (BELIEVED), on each verdict and control line the ledger quotes, and on each JSON written again being the day's, byte for byte. The full forms' are the day's own, their line ends made LF.
4. **The traces are left out.** What a trace holds, the host's calls and their times on the box, is read by no judge.
5. **The card's clock was not read on the card.** It is BELIEVED to be 100 MHz, from the image's Scalable Clocks and the manifest's check. Round 7 also had its timed runs' card time; this day timed no run.
6. **Not a sensitivity result.** No efficiency is measured here. E3's readings and E1F's counts are their software results, read back.
7. **E3's sets were not learned on the card.** They were trained on the desktop and loaded by the host. Only E1F's runs learned in the fabric.
8. **C3 and C4 did not wait for C2's verdict.** Had C2 failed, its failure would have been seen after C3 and C4 had run; neither depends on C2's records.
9. **The test holds the record, not this study.** `tests/test_r8_card_record.py` reads no line of this file. Some figures are held only by their files' hashes: the reports' slack and queue peak (CR8), the steps' times (CR1), and the card's power and temperatures (CR16). The bookings (CR11) and the image's figures (CR9) are not held by the test at all.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| CR1 | The card day ran on the box on 2026-12-03, its first step started by the lead's `start_c8.sh` at 08:15:05, the last step's log ending at 08:31:08; four steps one after another, C1 of 3 runs, C2 of 32, C3 of 3 and C4 of 8, E3's 35 runs and E1F's 11, each log ending with its "end" line: C1 08:15:06 to 08:15:15; C2 08:15:58 to 08:27:13; C3 08:27:38 to 08:27:53; C4 08:28:18 to 08:31:08 | MEASURED | the box's logs, `r8-card/*/day.log`, their time lines; the round's ledger, `lead.md`, 2026-12-03 08:16 and 08:36 | the logs |
| CR2 | C1, E3's short form, on SRN's held-out blocks: s-matched (the first block, the matched filter at epoch 0) and s-learned (the same block, SRN's learned set at epoch 1) 65,536 records each, s-swapped (blocks 1 then 0, the matched filter at epoch 0) 131,072; each records hash its expectation's; reads kept 1,024, 1,024 and 2,048, and 64 head records each, their hashes the expectation's; each replay buffer read back holding 1, 1 and 2 recordings as the cases name them, the guard intact; the control SEEN: predicted at record 1, score, -132,030 swapped where -238,680 ordered, and the card's first difference from s-ordered's model run record 1, score, card -132,030, model -238,680; `== E3 CARD VERDICT short: PASS` | MEASURED | the box's SHA256SUMS and `records.sha256` (`r8-card/e3-short/`) against `r8-card/cases/e3c/expect/s-*.json`; each run's report.json; `python hw/e3c/e3c.py compare ../e3c ../runs/run-short-081506 --form short` in the export of f209bd0, its output `r8-card/e3-short/compare-output.txt`; the step's day.log | those files; the test |
| CR3 | C2, E3's full form: 32 runs, at stations MPP, CDM, HDH and SRN, pieces p0 to p3, each under the station's learned set at epoch 1 and the matched filter at epoch 0, 6,553,600 records each; each records hash its expectation's; 102,400 reads and 64 head records kept a run, their hashes the expectation's; each replay buffer read back holding its 100 recordings as the cases name them, the guard intact; each station's premise EQUAL; each card part EQUAL to E3's committed part key for key; the card's baseline reads the statistics' at every read, its core equal to the baseline on the first 256 trials, at every station; E3's judge's output `docs/studies/e3/run/judge-output.txt` byte for byte, returning 0, its last line "== E3 SOFTWARE: the experiment held at every station"; `== E3 CARD VERDICT full: PASS` | MEASURED | `r8-card/e3-full/records-sha256.txt` and each `records.sha256` against `r8-card/cases/e3c/expect/<S>-p<q>-*.json`; each report.json; `python hw/e3c/e3c.py compare ../e3c ../runs/run-full-081558 --form full` in the export, its output as the day kept it (`card/logs/compare-e3c-full.log` in the round's folder), `r8-card/e3-full/compare-output.txt`; `r8-card/e3-full/card-e3.json` | those files; the test |
| CR4 | C3, E1F's short form: s-learner and s-moved 1,171,456 frames each from the blank set at epoch 0, 2 learner operations each, 0 refused; s-matched 1,024,000 under the matched filter at epoch 0; each records.bin its expectation's SHA-256; s-learner's update at 131,072 and commit at 139,264, s-moved's update at 130,944, each outcome taken as the model's, inside its window, the commit's margin left 6,466 (s-learner) and 6,467 (s-moved); registers 20 of 20 in each learner run; records 0 to 139,263 the blank set's; the probe over records 139,264 to 147,455 the model's named set at all 64 taps, giving the card's score at all 8,192; 16,000 reads of each model the continuous stream's; the control SEEN at record 139,264, score, -640,048,393 where s-learner's is -640,137,826; E1F's judge the software's, its verdict PASS; `== E1F CARD VERDICT short: PASS` | MEASURED | `r8-card/e1f-short/records-sha256.txt` against `r8-card/cases/e1f/expect/s-*.json`; each report.json; `python hw/e1f/e1f.py compare ../e1f ../runs/run-short-082738 --form short` in the export, its output `r8-card/e1f-short/compare-output.txt` | those files; the test |
| CR5 | C4, E1F's full form: f-learner-p0 8,257,536 frames from the blank set at epoch 0, 2 operations, 0 refused; f-learner-p1 6,656,000, p2 and p3 6,400,000 each, under the named set at epoch 1; f-matched-p0 6,144,000, p1 6,656,000, p2 and p3 6,400,000 each, under the matched filter at epoch 0; each records.bin its expectation's SHA-256; the update at 2,097,152 and the commit at 2,105,344 taken as the model's inside their windows, the commit's margin left 6,496; registers 20 of 20; records 0 to 2,105,343 the blank set's; the probe over records 2,105,344 to 2,113,535 the model's named set at all 64 taps, giving the card's score at all 8,192; 400,000 reads of each model the continuous stream's; E1F's judge the software's; `== E1F CARD VERDICT full: PASS` | MEASURED | `r8-card/e1f-full/records-sha256.txt` against `r8-card/cases/e1f/expect/f-*.json`; each report.json; `python hw/e1f/e1f.py compare ../e1f ../runs/run-full-082818 --form full` in the export, its output as the day kept it (`card/logs/compare-e1f-full.log`), `r8-card/e1f-full/compare-output.txt` | those files; the test |
| CR6 | The named sets: the short form's 2c32cd29..., the full form's 6ce44626..., each by the blob's own hash, each the cases' `named_sha256` and its software part's `blob_sha256`; the cases' `software-full.json` is `docs/studies/e1f/e1f-part.json` byte for byte, 69ac9d6f...; E1F's judge holds the card's part to the software part in the fields `PART_KEYS` names, `found` among them; the software parts' found 50,010 of 100,000 (full) and 2,023 of 4,000 (short); `e1f_verdict` of each software part PASS | READ | `r8-card/cases/e1f/cases.json`, `named-*.blob`, `software-*.json`; `docs/studies/e1f/e1f-part.json`; `PART_KEYS` in `hw/e1f/e1f.py`; the JUDGE lines of CR4 and CR5; the test | those files |
| CR7 | E3's four card parts, as E3's judge read them on the day (`judge/e3-<S>.json` in C2's copied-back folder), have the SHA-256 of `docs/studies/e3/run/e3-<S>.json`: MPP f243f28f..., CDM 973745a4..., HDH 374f709c..., SRN 13769924...; E3's judge on them returned 0 and printed the committed output, its reported readings MPP REACHES, CDM REACHES, HDH SHORT, SRN REACHES | MEASURED | `sha256sum` of both, 2026-12-03, by the record's maker; `docs/studies/e3/run/judge-output.txt`, its line "THE REPORTED READINGS"; `e3c.judge_output` on `card-e3.json`'s parts, the test | those files |
| CR8 | In every run of the four steps the record queue's peak was 1; the least slack of the 40 runs that report one was 129,700 frames, f-learner-p2's; six runs, E3's short form's three, f-learner-p1, f-matched-p0 and f-matched-p1, wrote no truth record while running and report none | READ | each run's report.json, `run` | those files |
| CR9 | l-r8a, the full link of 174246a, the split floorplan by default, no `--floorplan` given (the link log's build line, `hw/build.sh hw 100 ... --watch --mem-floor-mib 8192 --end-after-min 10 --synth-jobs 8`; the manifest's `floorplan: split`; v++'s command line names `floorplan_split.tcl`): 40,120,646 bytes, SHA-256 cd0a60785ec4...0f04, UUID A267C36F-9BB0-A846-B781-F0F43010B48C; DATA_CLK (`ulp_ucs/aclk_kernel_00`) requested 100 MHz and achieved 100, HBM 450; routed, the kernel clock's (`clk_kernel_00_unbuffered_net`) WNS +0.267 ns, 0 of 295,828 endpoints failing, and the design's +0.055 ns, on `GTYE4_CHANNEL_TXOUTCLK[3]_7`, a platform transceiver clock, by `hw_bb_locked_timing_summary_routed.rpt`; the placer's estimate +0.035; the link 13:52:09 to 15:55:45 on 2026-12-02, 2 h 03 min 36 s; l-r8a is the first image to hold the replay, `krnl_replay`, which the kernel had not before round 8 | READ | the manifest `l-r8a/out/undertone_hw.manifest.txt`, the routed timing summary, `undertone_hw.xclbin.info` and the link's log `l-r8a.log`, copied back to the round's folder (`box/box-back-r8/`); the round's ledger, `lead.md`, 2026-12-02 13:56 and the two entries of 17:56; [rtlr.md](../rtl/rtlr.md), its opening; each step's day.log | the image; those files |
| CR10 | The card ran l-r8a at 100 MHz: BELIEVED, from the image's Scalable Clocks, DATA_CLK 100 MHz, read on the box before each step, and `hw/manifest.py`'s check before each step of the image's SHA-256 and kernel clock against the manifest's, 100, the manifest naming the commit 174246a8...; its control refusing a planted hash, MANIFEST-HASH, and a planted clock of 101, MANIFEST-CLOCK: CONTROL-DETECTED; no clock read on the card, no run timed | BELIEVED | each step's day.log: "the image's clocks" and "OK manifest" | a clock read on the card |
| CR11 | B0626 (u50, exclusive) and B0627 (box, sensitive), each 2026-12-03 08:15 to 10:45, booked 2026-12-02 at 13:42:38 after cft-fp256's lead's yes to the window; B0626 released at 08:33:35, B0627 at 08:36:09; cft-fp256's lead told at about 08:36 | READ | the round's ledger, `lead.md`, 2026-12-02 13:43 and 2026-12-03 08:36 | the TimeSheet's log |
| CR12 | The cases and expectations made by the lead's `card_prep8.sh` on an export of f209bd0, 2026-12-02 14:12:22 to 14:33:16, exit 0, every premise EQUAL; the tars: the host tree 1,013,760 bytes (c0597098...), E3's cases 35,655,680 (0c4e582b...), E1F's 11,304,960 (74540a1d...), E3's recordings, all 2,176, 287,447,040 (1b1d18d4...); the prep on the box 14:35:37 to 14:36:02: each tar the same, every recording E3's cases name as its SHA-256, shim build exit 0, the C++ parse found, `spec 7f0620d66862ff97`, the replay in the library; the second size PASS on f209bd0 (run `20261202-134620-f209bd0`) and on d15c007 (run `20261202-143846-f209bd0`), each with 9 inner checks skipped by name, the card records alone | READ | the round's ledger, `lead.md`, 2026-12-02 14:12, 14:34, 14:36 and 15:05 | those commands again |
| CR13 | `git diff 174246a d15c007 -- rtl spec hw ':!rtl/tb'` and `git diff f209bd0 d15c007 -- model spec learn stats host hw` are each empty; `git diff --stat f209bd0 d15c007` names four files, `docs/rtl/rtlr.md`, `rtl/tb/bench_rtlr_host.py`, `rtl/tb/benches.toml`, `tests/test_rtl_r_manifest.py`; the two cases lists have the SHA-256 680dead7... and d77f0c9f... the ledger gave them before the card, and each committed cases file is the bytes its list names; each step's log names the shim and five host files, and the seven the four logs name between them, `hw/e0c/run_piece.py`, `host/run_case.py`, `host/library.py`, `hw/e3c/keep.py`, `hw/e3c/box_e3.sh`, `hw/e1f/box_e1f.sh` and `hw/manifest.py`, have their d15c007 blobs' SHA-256; the definition's hash at d15c007 is 7f0620d6... | MEASURED | those commands, `sha256sum` of the lists and of `git show d15c007:<path>`, 2026-12-03, by the record's maker; `spec/constants.py`, `SPEC_SHA256`; the ledger, 2026-12-02 14:36; the test | those commands |
| CR14 | Every file of each step's SHA256SUMS the same on the desktop (the lead's copy back, and `sha256sum -c` again by the record's maker, 2026-12-03); the SHA256SUMS d76a1476..., 93033fb0..., 9b611eb6..., b9bf1b7e...; the run folders on the box 6,788,782, 69,645,261, 77,872,331 and 1,152,288,442 bytes; the desktop's copies larger by 1,624, 618,554, 632 and 1,457 bytes, each exactly its judge's JSON (and for C2 the four parts, 185,214); `/data/undertone-r8` (3.1G) removed whole at 08:36:05 to 08:36:07 | MEASURED | each step's day.log ("the run folder"); the copied-back folders summed on the desktop by the record's maker; the round's ledger, 2026-12-03 08:16, 08:30 and 08:36 | those folders |
| CR15 | The lead's judges on the desktop in the export of f209bd0, each exit 0, its verdict PASS: C1 08:15:49 to 08:15:51, C2 08:27:37 to 08:30:27, C3 08:28:04 to 08:28:11, C4 08:31:55 to 08:33:20; the full forms' outputs kept, 1bbf6a56... and 41dde8cc... with CRLF line ends; the short forms' run again by the record's maker 2026-12-03 18:48:54 to 18:49:23, each exit 0, each verdict and control line the ledger's, each JSON written again the day's: 2abde292... (E3) and dff276e5... (E1F) | MEASURED | the round's ledger; `card/logs/compare-*-full.log`; the commands of CR2 and CR4 again, and `sha256sum` of each JSON before and after them | those commands |
| CR16 | HEALTHY before and after every step; before C1 21.997728 W (22.0 to one decimal, as the ledger gives it), FPGA 32 C, the image 16658FE4-F5E9-1E70-F20C-041145575AC8 loaded; after C1, and before and after C2 to C4, 14.308020 to 14.400510 W (14.31 to 14.40 to two decimals), FPGA 34 to 35, HBM 29 to 30, the UUID A267C36F-9BB0-A846-B781-F0F43010B48C with `undertone_krnl_1` listed; no process holding the card's device files at each step's end | READ | `xbutil examine -r dynamic-regions`, `electrical` and `thermal`, in each step's day.log | the logs |
| CR17 | The committed record is 210 files of 1,365,094 bytes: `cases/` 63 files of 565,971, `e3-short/` 15 of 14,619, `e3-full/` 102 of 743,530, `e1f-short/` 10 of 16,819, `e1f-full/` 20 of 24,155; `card-e3.json` 433,340 bytes; the 32 expectations of E3's full form's runs, `cases/e3c/expect/<S>-p<q>-*.json`, 464,992 bytes; left out: 14 records.bin of 1,195,794,432 bytes, E3's full form's 32 having been hashed and removed on the box ("records.bin and trace.json removed" in C2's day.log); 70 kept reads and heads of 68,945,856; 35 hashes.json of 475,789; 6 trace.json of 40,935,061; 24 xbutil reports of 30,875; 8 planted manifests of 105,552; 4 card parts of 185,214; of the cases, E3's 181 files of 415,374,417 (77 listed, 35,088,209) and E1F's 39 of 79,716,620 (19 listed, 11,177,228); round 7's record 290,261 bytes | MEASURED | the files under `docs/studies/r8-card/`, the copied-back folders and the cases folders, and their sizes, 2026-12-03, by the record's maker; [CARD-r7.md](CARD-r7.md), CR18 | the folders |
| CR18 | C1's judge passed at 08:15:51, before C2 began at 08:15:57; C3 began at 08:27:37, as C2's judge began; C3's judge passed at 08:28:11 and C4 began at 08:28:17; C2's judge ended PASS at 08:30:27 | READ | the round's ledger, `lead.md`, 2026-12-03 08:16 and 08:30 | the ledger |
