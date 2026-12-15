# The five older card records made again on round 8's image

*Made again by the lead on 2026-12-15, round 10, on v1.1's image img-v11a under the tree's definition, with every other card record and v1.1's three forms ([CARD-v11.md](CARD-v11.md), D1 to D5). This page and its records are kept as they were. The records judged by the tree are round 10's.*

Round 9's records' card day, the lead's, on 2026-12-08, 09:30:18 to 10:16:09 on the box's U50 (RD1). It made again, one after another, the five card days whose records had been stale by name since the definition moved past theirs:
- **D1:** LRN-C's (round 5's learner on the card, [CARD-learn.md](CARD-learn.md));
- **D2:** round 6's ([CARD-r6.md](CARD-r6.md));
- **D3:** round 7's ([CARD-r7.md](CARD-r7.md));
- **D4:** E0's ([CARD-e0.md](CARD-e0.md));
- **D5:** E1's ([CARD-e1.md](CARD-e1.md)).

The order, and the rule that each is copied back, checked by SHA-256 and removed from the box before the next, are the round's plan, its answer 2 ([R9-the-two-tries-and-the-records.md](../plans/R9-the-two-tries-and-the-records.md)). Every day ran on one image, l-r8a: round 8's, the build of `174246a`, its kernel clock 100 MHz, the split floorplan (RD2). The host tree was at `8c074f6`, and every case and the model's every expectation were made there on the desktop, under the tree's definition `7f0620d6...`, before the card ran (RD3).

**Every run's records were the model's, and every judge said PASS** (RD4 to RD9):
- `== LRN-C CARD VERDICT: PASS` three times;
- `== E0C TIMED VERDICT: PASS` six times, three days each way;
- `== E2C CARD VERDICT short: PASS` and `== E2C CARD VERDICT full: PASS`;
- `== E0 CARD VERDICT: PASS, every record of every piece the model's, every count round 1's where given, every amplitude inside D8's tolerance`;
- `== E1 CARD VERDICT: PASS, every record of every run the model's, every part E1's key for key, E1's judge's output byte for byte`.

The nine record tests that skipped by name (E0C-CARD-STALE twice, E1C-CARD-STALE, LRN-C-CARD-STALE, R6-CARD-STALE twice and R7-CARD-STALE three times) now read these records and pass (RD12).

**What it rests on: bit identity, and its authority is the model** (D0, section 2). Every score record of every run is the model's, by its SHA-256 on the box and by the judges' block hashes on the desktop; every learner operation and register is the model's where a day holds them; in E2's two forms, the set solved from the card's own score words is the model's named set at every tap.

**It is not evidence about sensitivity.** E0's efficiencies, E1's parts and E2F's verdict, read from the card's records, are those software gave ([E1-software.md](E1-software.md), [E2F-software.md](E2F-software.md)). That follows from bit identity, and adds nothing to what software said.

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

## The days

| day | steps, each its own start | on the card | the box's lines | the judges | record |
|---|---|---|---|---|---|
| D1 LRN-C | `lrnc` | 09:30:18 to 09:31:25 | flow, rich, moved, flow-again IDENTICAL | LRN-C PASS; registers 20 of 20 the model's each run; control moved SEEN at record 2097152 | [r9-records/lrnc/](r9-records/lrnc/) |
| D2 round 6 | `lrnc`, then `ft r6` | 09:32:33 to 09:34:42 | the four IDENTICAL; ten and ten generations | LRN-C PASS; timed PASS both ways | [r9-records/r6/](r9-records/r6/) |
| D3 round 7 | `e2 short`, `e2 full`, `lrnc`, `ft r7` | 09:35:35 to 09:46:56 | 4 and 12 E2 runs IDENTICAL; the four; ten and ten | E2C short and full PASS, E2F's judge PASS; LRN-C PASS; timed PASS both ways | [r9-records/r7/](r9-records/r7/) |
| D4 E0 | `e0` | 09:47:47 to 09:54:59 | 20 pieces and the flip IDENTICAL; ten and ten | E0 PASS; flip SEEN; timed PASS both ways | [r9-records/e0/](r9-records/e0/) |
| D5 E1 | `e1` | 09:59:19 to 10:16:09 | 51 runs IDENTICAL, none DIFFERENT | E1 PASS; swaps SEEN; flip SEEN | [r9-records/e1/](r9-records/e1/) |

- **The card was HEALTHY** before and after every start, by `xbutil examine -r dynamic-regions`. The image's UUID was cft-fp256's before D1's first run, and `A267C36F-9BB0-A846-B781-F0F43010B48C`, l-r8a's, from then on (RD10). So D1's first run loaded the image through XRT, and every later start found it loaded.
- **E1's two swap runs** (`--swap-blob`) ran on an image with the learner for the first time. Each was IDENTICAL, its new epoch's first record at the named index 2,097,152, and the swap bracketed by next_index [1,049,536, 1,050,055] for the blank set and [1,049,479, 1,049,983] for the matched (RD8). Round 5's day, on round 3's image with no learner, had [1,049,468, 1,050,033] and [1,049,776, 1,050,357]. The bracket is the host's timing, not the model's.
- **E0's flip** differed from e0's first at record 35, in the score field, 198,242,912 on the card against 189,330,016, in 98 blocks, as on round 4's day (RD7).

## The host

The timed generations ran three times, on D2, D3 and D4. Each ran ten generations with the device opened each generation, then ten with it kept open (RD11):

| day | opened each generation | kept open |
|---|---|---|
| D2 | 595.195 ms, 6,048 an hour | 422.711 ms, 8,516 an hour |
| D3 | 596.991 ms, 6,030 an hour | 422.708 ms, 8,517 an hour |
| D4 | 609.746 ms, 5,904 an hour | 441.161 ms, 8,160 an hour |

Each figure is COMPUTED by the timed judge from the measured parts. D4's ran on the box beside E0's own folder work. Round 7's card day had 422.2 ms and 8,526 an hour kept open ([CARD-r7.md](CARD-r7.md)).

## How it was run

- **Each start** was `start_c9.sh` on the desktop, one ssh holding one `nohup setsid` command (traps 19 and 26). It refused:
  - outside the booking's window, 09:30 to 12:30;
  - unless the U50 was held by the day's booking alone and the box by nothing sensitive or exclusive;
  - with a run of ours on the box;
  - unless the image on the box had l-r8a's SHA-256;
  - with /data under its mode's floor.
- **After each start:**
  1. its day log was read on the box;
  2. its run folder was copied back by tar over ssh and checked on the desktop against the box's SHA256SUMS;
  3. it was judged from a clean worktree at `8c074f6`;
  4. then it was removed from the box.

  15,900,251,113 bytes came back in all, the nine run folders' sizes summed (RD13).
- **The judges' printed outputs are committed as printed on the day,** Windows redirects, with each CR LF made LF and nothing else changed.
- **One slip of the lead's, at D3's full form, changed no record.** The first copy-back was given the folder's name from the day log's time, a second early. The copy failed, and the judge, run on nothing, printed FAIL for every run as NOT RUN. The folder was copied again under its own name, `run-full-093634`, checked, and judged PASS. The committed record is that second copy's.

The bookings were B0732 (the U50, exclusive) and B0733 (the box, shared), 09:30 to 12:30, after cft-fp256's "card free" of 08:30. Both were released at 10:24:56.

## What is committed

Each record is under `docs/studies/r9-records/<day>/`, in the layout of the record it makes again, and is held by its test:

| folder | the first record's | its test | what differs from the first's layout |
|---|---|---|---|
| [lrnc/](r9-records/lrnc/) | [learn-card/](learn-card/) | [test_lrn_c_card_record.py](../../tests/test_lrn_c_card_record.py) | the day log is named for its image, `day-l-r8a.log` |
| [r6/](r9-records/r6/) | [r6-card/](r6-card/) | [test_r6_card_record.py](../../tests/test_r6_card_record.py) | one image, `l-r8a`, where round 6 ran three |
| [r7/](r9-records/r7/) | [r7-card/](r7-card/) | [test_r7_card_record.py](../../tests/test_r7_card_record.py) | E0's cases named `e0` (the whole cases folder's list) where round 7 had `e0t`; E2's two `stream-*.json` expectations, which round 7's `expect` wrote too (its `cases/e2.sha256` names them) but its record did not commit |
| [e0/](r9-records/e0/) | [e0-card/](e0-card/) | [test_e0c_card_record.py](../../tests/test_e0c_card_record.py) | the kept way's `timed-kept.json` and its judge's output, since `box_e0.sh` now runs both ways |
| [e1/](r9-records/e1/) | [e1-card/](e1-card/) | [test_e1c_card_record.py](../../tests/test_e1c_card_record.py) | none |

**The first records stay as they were,** each held by its files' SHA-256 and, where its test has one, by the agreement of its record and its printed output. The tree's judges do not judge them under the tree's definition: those tests read round 9's records. The records themselves, about 15.9 GB, and the model's expected records are not committed; they stay on the lead's desktop (RD13).

## Limits

1. **Bit identity on one card, in s16x1, at l-r8a's 100 MHz.** Nothing here is about another card, profile or clock. The s24x3 image does not exist (round 9's two links gave none), so no s24x3 record is made.
2. **The records are not committed:** the tests hold what the judges wrote and printed, and the box's sums, not the records. A record changed in step with its hash passes them. The day's ledger, the box's logs and the box's sums are the evidence.
3. **The judges are held to say what they said,** not to be right: their own gates are each stage's.
4. **The timed figures are the host's on one morning,** with other projects' work on the desktop and the box. They are not a property of the image.
5. **A record goes stale again** when the definition moves. Its test then skips by name, and the day is made again.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| RD1 | The day ran 09:30:18 to 10:16:09 on 2026-12-08: from D1's start to D5's last line on the box | MEASURED | the box's day logs, first and last lines; the round's ledger, 09:48 and 10:25 | a day log with another time |
| RD2 | Every start ran l-r8a's image, SHA-256 `cd0a6078...0f04`; its manifest names the commit `174246a8...`, kernel clock 100 MHz, the split floorplan | MEASURED | `start_c9.sh`'s check at each start; each day log's image line; `hw/manifest.py check --commit` on 2026-12-07 | an image line with another hash |
| RD3 | The cases and expectations were made at `8c074f6` under the definition `7f0620d6...`, before the card ran | READ | the round's ledger, 2026-12-07 07:32; each expectation's `spec_sha256` | an expectation of another definition |
| RD4 | D1: the four LRN-C runs IDENTICAL; registers 20 of 20 the model's; LRN-C PASS | MEASURED | [r9-records/lrnc/compare-output.txt](r9-records/lrnc/compare-output.txt) | a line other than IDENTICAL or PASS |
| RD5 | D2: LRN-C PASS, the timed PASS both ways | MEASURED | [r9-records/r6/](r9-records/r6/) | as RD4 |
| RD6 | D3: E2 short 4 and full 12 runs IDENTICAL, E2C PASS both, E2F's judge PASS; LRN-C PASS; the timed PASS both ways | MEASURED | [r9-records/r7/](r9-records/r7/) | as RD4 |
| RD7 | D4: 20 pieces IDENTICAL, every count round 1's, every amplitude inside D8's tolerance; the flip differs at record 35, score, 198,242,912 against 189,330,016, 98 blocks | MEASURED | [r9-records/e0/compare-output.txt](r9-records/e0/compare-output.txt) | as RD4 |
| RD8 | D5: 51 runs IDENTICAL; swaps at 2,097,152, bracketed [1,049,536, 1,050,055] and [1,049,479, 1,049,983]; the flip SEEN; E1 PASS | MEASURED | [r9-records/e1/compare-output.txt](r9-records/e1/compare-output.txt) | as RD4 |
| RD9 | Every judge was run from a clean worktree at `8c074f6`, whose judges are the tree's: since then those folders gained one file, `model/colour.py` (E2K's generator), which none of the five judges imports | READ | the round's ledger; `git diff --stat 8c074f6 afcbbd5 -- hw/e0c hw/e1c hw/lrnc hw/e2c host model spec learn` | a judge that imports it, or another file changed |
| RD10 | The card HEALTHY before and after every start; the image's UUID l-r8a's from D1's first run on | MEASURED | each day log's health lines | a day log without them |
| RD11 | The timed means and rates of the table under "The host" | COMPUTED | each `*-judge-output.txt` of r6/, r7/ and e0/ | a judge's output with other figures |
| RD12 | The nine record tests read round 9's records and pass, none skipped | MEASURED | `pytest` of the five test files, and the gate's verdict line at the commit | a SKIPPED line naming one of the nine |
| RD13 | 15,900,251,113 bytes of run folders came back: 466,790,481, 466,073,444, 537,684,125, 105,560,425, 1,650,944,548, 466,447,723, 537,684,112, 3,708,412,070 and 7,960,654,185, each CHECKED against the box's sums | MEASURED | `copy_back_c9.sh copy`'s lines; the round's ledger, 09:48 and 10:25 | a copy not CHECKED |
