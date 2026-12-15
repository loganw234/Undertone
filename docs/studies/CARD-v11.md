# v1.1's card day: every older card record made again, and the learner that whitens on the card

Round 10's card day, the lead's, on 2026-12-15, 08:00:09 to 09:49:58 on the box's U50 (RV1). In eleven days, one start at a time, it made two things:
- **D1 to D8:** every older card record again, on v1.1's images. Since the definition moved to `2f704b5f...`, those records had skipped by name.
- **D9 to D11:** the first card records of v1.1's three forms, the learner that whitens:
  - E1W, [docs/model/ew.md](../model/ew.md);
  - E2W, the same note;
  - E3W, [docs/model/e3w.md](../model/e3w.md).

The order, and the rule that each run is copied back, checked by SHA-256, judged and removed from the box before the next, are the day's run sheet. It was written for round 10's plan, [R10-v1.1-the-learner-that-whitens.md](../plans/R10-v1.1-the-learner-that-whitens.md).

**The images:**
- **img-v11a**, s16x1, ran every day but D8.
- **img-v11b**, s24x3, ran D8, S24C, alone.

Both are builds of `d12f8e5`, at a kernel clock of 100 MHz (RV2). The host tree was at `4f2a80f`. Every case and every model expectation was made there on the desktop, under the tree's definition `2f704b5f...`, before the card ran (RV3).

**Every run's records were the model's, and every judge said PASS** (RV4 to RV14):
- `== LRN-C CARD VERDICT: PASS` three times, and once more inside S24C;
- `== E0C TIMED VERDICT: PASS` six times, two ways on each of three days;
- `== E2C CARD VERDICT short: PASS` and `full: PASS`;
- `== E0 CARD VERDICT: PASS` and `== E1 CARD VERDICT: PASS`;
- `== E3 CARD VERDICT short: PASS` and `full: PASS`;
- `== E1F CARD VERDICT short: PASS` and `full: PASS`;
- `== E2K VERDICT short: PASS` and `full: PASS`;
- `== S24C CARD VERDICT: PASS`;
- `== E1W CARD VERDICT short: PASS` and `full: PASS`;
- `== E2W VERDICT short: PASS` and `full: PASS`;
- `== E3W VERDICT full: PASS`.

No run was DIFFERENT, and the card was HEALTHY before and after every start.

**The record tests:**
- The fifteen that skipped by name now read these records and pass:
  - E0C-CARD-STALE twice;
  - E1C-CARD-STALE;
  - E2K-CARD-STALE twice;
  - LRN-C-CARD-STALE;
  - R6-CARD-STALE twice;
  - R7-CARD-STALE three times;
  - R8-CARD-STALE three times;
  - S24C-CARD-STALE.
- Three new tests hold v1.1's forms' records (RV15).

**What it rests on: bit identity, and its authority is the model** (D0, section 2).
- Every score record of every run is the model's, by its SHA-256 on the box and by the judges' block hashes on the desktop.
- Every learner operation and register is the model's, where a day holds them.
- In every form with a learner, the set solved from the card's own score words is the model's named set at every tap: E2's, E1F's, E2K's, E1W's, E2W's and E3W's.

**It is not evidence about sensitivity.** These readings are software's results, given again word for word by the card's records:
- E0's efficiencies, E1's parts, E2F's verdict, E3's stations and E2K's counts;
- v1.1's E1W PASS, E2W's gain over the frozen model, and E3W's stations (MPP REACHES, CDM AHEAD, HDH SHORT, SRN SHORT).

Their studies are:
- [E1-software.md](E1-software.md), [E2F-software.md](E2F-software.md), [E3-software.md](E3-software.md) and [E2K-software.md](E2K-software.md);
- [E1W-software.md](E1W-software.md), [E2W-software.md](E2W-software.md) and [E3W-software.md](E3W-software.md).

They follow from bit identity, and add nothing to what software said.

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

## The days

| day | steps, each its own start | on the box, by its day logs | the judges | record |
|---|---|---|---|---|
| D1 LRN-C | `lrnc` | 08:00:09 to 08:01:15 | flow, rich, moved and flow-again IDENTICAL; LRN-C PASS; registers 20 of 20 the model's each run; the control moved SEEN at record 2097152 | [r10-records/lrnc/](r10-records/lrnc/) |
| D2 round 6 | `lrnc`, `ft r6` | 08:01:58 to 08:04:07 | the four IDENTICAL, LRN-C PASS; ten and ten generations, the timed PASS both ways | [r10-records/r6/](r10-records/r6/) |
| D3 round 7 | `e2 short`, `e2 full`, `lrnc`, `ft r7` | 08:04:57 to 08:15:00 | E2's 4 and 12 runs IDENTICAL, E2C PASS both, s-moved SEEN at record 221184, E2F's judge PASS; LRN-C PASS; the timed PASS both ways | [r10-records/r7/](r10-records/r7/) |
| D4 E0 | `e0` | 08:15:44 to 08:22:55 | 20 pieces and the flip IDENTICAL; E0 PASS; the flip SEEN; the timed PASS both ways | [r10-records/e0/](r10-records/e0/) |
| D5 E1 | `e1` | 08:26:44 to 08:43:31 | 51 runs IDENTICAL; both swaps SEEN; the flip SEEN; E1 PASS, E1's judge's output byte for byte | [r10-records/e1/](r10-records/e1/) |
| D6 round 8 | `e3c short`, `e3c full`, `e1f short`, `e1f full` | 08:51:58 to 09:10:07 | E3's 3 and 32 runs IDENTICAL, s-swapped SEEN, E3 PASS both, E3's judge's output byte for byte; E1F's 3 and 8 runs IDENTICAL, s-moved SEEN, E1F PASS both | [r10-records/r8/](r10-records/r8/) |
| D7 E2K | `e2k short`, `e2k full` | 09:13:06 to 09:16:02 | 4 and 6 runs IDENTICAL; s-changed SEEN; E2K PASS both, E2K's judge's output byte for byte | [r10-records/e2k/](r10-records/e2k/) |
| D8 S24C | `s24c`, on img-v11b | 09:17:15 to 09:18:54 | the shapes PASS; 12 runs IDENTICAL; e0_flip, replay_order and moved SEEN; LRN-C PASS; S24C PASS | [r10-records/s24c/](r10-records/s24c/) |
| D9 E1W | `e1w short`, `e1w full` | 09:19:53 to 09:23:26 | 3 and 8 runs IDENTICAL; s-moved SEEN; the set solved from the card the model's; E1W PASS both, its judge's output byte for byte | [r10-records/e1w/](r10-records/e1w/) |
| D10 E2W | `e2w short`, `e2w full` | 09:26:34 to 09:30:23 | 4 and 7 runs IDENTICAL; s-changed SEEN; the sets solved from the card the model's; E2W PASS both, its judge's output byte for byte | [r10-records/e2w/](r10-records/e2w/) |
| D11 E3W | `e3w full` | 09:32:14 to 09:49:58 | 48 runs IDENTICAL; 8 probes the model's named set at all 64 taps; E3W PASS, its judge's output byte for byte | [r10-records/e3w/](r10-records/e3w/) |

**Which image was loaded.** The card was HEALTHY before and after every start, by `xbutil examine -r dynamic-regions` (RV10).
- D1's first run loaded img-v11a through XRT, its UUID `2A187041-3298-81E0-ADAE-2FF84F532955`. Another image's had been loaded before it.
- D8 loaded img-v11b, `2EE9478E-38B3-99D3-E48C-94BA9080AFA9`.
- D9's first run loaded img-v11a again.
- Every other start found its image loaded.

**The first records of v1.1's forms (RV11 to RV14):**
- **E1W**, in both forms:
  - the learner's first 2,105,344 records, full form, were the blank set's;
  - from the next record, the set solved from the card's score words was the model's named set at all 64 taps;
  - the control s-moved was SEEN at record 139,264 of the short form.
- **E2W**, in both forms:
  - PROBE solved `named-short.blob` from the short form, and `named-full.blob` and `named0-full.blob` from the full form, each at all 64 taps;
  - the control s-changed, one sample of one recording changed, was SEEN at record 100,016;
  - the part from the card's reads was the software part's, entry by entry.
- **E3W**, the full form at four stations (MPP, CDM, HDH and SRN):
  - 48 runs, each IDENTICAL, its kept reads and head the model's, its replay reading back its list's;
  - 8 probes, each the model's named set at all 64 taps;
  - each station's part was the software part's, key for key.
  - The experiment's judge printed, byte for byte, its 115 lines on the software parts. Its readings are E3W's software result: MPP REACHES, CDM AHEAD, HDH SHORT, SRN SHORT. HDH SHORT was predicted; SRN SHORT was not ([E3W-software.md](E3W-software.md)).

## The host

The timed generations ran three times, on D2, D3 and D4. Each ran ten generations with the device opened each generation, then ten with it kept open (RV12):

| day | opened each generation | kept open |
|---|---|---|
| D2 | 599.951 ms, 6,000 an hour | 425.549 ms, 8,460 an hour |
| D3 | 596.869 ms, 6,031 an hour | 422.778 ms, 8,515 an hour |
| D4 | 601.805 ms, 5,982 an hour | 439.184 ms, 8,197 an hour |

Each figure is COMPUTED by the timed judge from the measured parts. Round 9's days had 422.7 ms and 8,516 an hour kept open on D2 ([CARD-r9-records.md](CARD-r9-records.md)).

## How it was run

- **Each start** was `start_v11.sh` on the desktop: one ssh holding one `nohup setsid` command (traps 19 and 26). It refused to start:
  - unless the U50 was held by the day's booking alone, and the box by nothing sensitive or exclusive;
  - with a run of ours on the box;
  - unless the image on the box had its day's SHA-256;
  - with /data under its mode's floor.
- **After each start, `after_v11.sh`:**
  1. waited for the box's log to end;
  2. read its run folder from the log's first line (trap 37);
  3. copied it back by tar over ssh;
  4. checked it on the desktop against the box's SHA256SUMS;
  5. judged it from a clean worktree at `4f2a80f`, `Data/worktrees/card10-4f2a80f`, once the desktop read FREE.

  The run was then removed from the box. 21,486,531,278 bytes came back in all, in 21 run folders (RV13).
- **The judges' printed outputs are committed as printed on the day,** Windows redirects, with each CR LF made LF and nothing else changed.
- **cft-debris's hour, 10:00 to 11:00, held E3W's judge.** The card's part had ended at 09:49:58 and its copy was CHECKED at 09:51:52. At 09:51 the desktop read TAKEN, so `after_v11.sh` held the judge. It was run from 11:02:12 to 11:17:27. That judge ran 15 min 15 s, past the 10 minutes of short unbooked work, and was not booked. The lead's ledger records this, and the Overseer desk was told.

The bookings were B1580 (the U50, exclusive) and B1581 (the box, shared), 08:00 to 13:00. B1580 was released at 09:52:08, and B1581 at 11:18:00, after the box's round 10 folder was removed.

## What is committed

Each record is under `docs/studies/r10-records/<name>/`, in the layout of the record it makes again, and is held by its test:

| folder | the record it makes again | its test |
|---|---|---|
| [lrnc/](r10-records/lrnc/) | [r9-records/lrnc/](r9-records/lrnc/), first [learn-card/](learn-card/) | [test_lrn_c_card_record.py](../../tests/test_lrn_c_card_record.py) |
| [r6/](r10-records/r6/) | [r9-records/r6/](r9-records/r6/), first [r6-card/](r6-card/) | [test_r6_card_record.py](../../tests/test_r6_card_record.py) |
| [r7/](r10-records/r7/) | [r9-records/r7/](r9-records/r7/), first [r7-card/](r7-card/) | [test_r7_card_record.py](../../tests/test_r7_card_record.py) |
| [e0/](r10-records/e0/) | [r9-records/e0/](r9-records/e0/), first [e0-card/](e0-card/) | [test_e0c_card_record.py](../../tests/test_e0c_card_record.py) |
| [e1/](r10-records/e1/) | [r9-records/e1/](r9-records/e1/), first [e1-card/](e1-card/) | [test_e1c_card_record.py](../../tests/test_e1c_card_record.py) |
| [r8/](r10-records/r8/) | [r8-card/](r8-card/) | [test_r8_card_record.py](../../tests/test_r8_card_record.py) |
| [e2k/](r10-records/e2k/) | [e2k-card/](e2k-card/) | [test_e2k_card_record.py](../../tests/test_e2k_card_record.py) |
| [s24c/](r10-records/s24c/) | [s24c-card/](s24c-card/) | [test_s24c_card_record.py](../../tests/test_s24c_card_record.py) |
| [e1w/](r10-records/e1w/) | none: E1W's first | [test_e1w_card_record.py](../../tests/test_e1w_card_record.py) |
| [e2w/](r10-records/e2w/) | none: E2W's first | [test_e2w_card_record.py](../../tests/test_e2w_card_record.py) |
| [e3w/](r10-records/e3w/) | none: E3W's first | [test_e3w_card_record.py](../../tests/test_e3w_card_record.py) |

**How the layouts differ from the records they make again:**
- **lrnc/, r6/, r7/, e0/ and e1/:** round 9's, file for file. The LRN-C day log is named for its image, `day-img-v11a.log`, and r6's image folder is `img-v11a`.
- **r8/:** `r8-card`'s, its 210 names. Its `cases/e3c.sha256` names 76 more files than the first's: each run's `.reads` and `.head` under `expect/`, and the `s-*.records` files.
- **e2k/:** `e2k-card`'s, path for path.
- **s24c/:** `s24c-card`'s, but the day log is `day-l-v11b.log`.
- **In r8/, e2k/ and s24c/, the manifest's control** plants four manifests where the first days planted two, since the check names the profile.
- **e1w/, e2w/ and e3w/ are first records.** Each is in the layout of its nearest kind:
  - E1W of `r8-card`'s E1F part;
  - E2W of `e2k-card`'s, with two cases folders and v1.0's learner at order 0 in the full form;
  - E3W of `r8-card`'s E3 part. E3W also commits its `cases.json`, which E3's record left out. Its compare writes no card parts, so its test runs the experiment's judge on the committed software parts, [e3w/](e3w/), and holds the cases' software part by the list's hash.

**The earlier records stay as they were.** Each is held by its files' SHA-256 and, where its test has one, by the agreement of its record and its printed output. The tree's judges do not judge them under the tree's definition: the tests read round 10's records. The records themselves, about 21.5 GB, and the model's expected records are not committed. They stay on the lead's desktop (RV13).

## Limits

1. **Bit identity on one card, at 100 MHz.** That is s16x1 on img-v11a and s24x3 on img-v11b for S24C alone. Nothing here is about another card or another clock. Of v1.1's forms, only s16x1's ran.
2. **The records are not committed.** The tests hold what the judges wrote and printed, and the box's sums, not the records. A record changed in step with its hash passes them. The evidence is the day's ledger, the box's logs and the box's sums.
3. **The judges are held to say what they said,** not to be right. Their own gates are each stage's.
4. **The timed figures are the host's on one morning,** with other projects' work on the desktop and the box. They are not a property of the image.
5. **E3W's stations are its software readings, given again,** and SRN SHORT is not what was predicted. The card's records add nothing to that reading ([E3W-software.md](E3W-software.md)).
6. **A record goes stale again** when the definition moves. Its test then skips by name, and the day is made again.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| RV1 | The card's part of the day ran 08:00:09 to 09:49:58 on 2026-12-15, from the first line of D1's day log to the last of D11's | MEASURED | the box's day logs, the first's start and the last's end; the round's ledger, 08:03 and 09:52 | a day log with another time |
| RV2 | img-v11a, SHA-256 `4d33a6c9...f4f8`, and img-v11b, `71cdecbf...25bd`, are builds of `d12f8e58...`, each at a kernel clock of 100 MHz; each start ran its day's image | MEASURED | each manifest (`undertone_hw.manifest.txt`), checked by `hw/manifest.py` on 2026-12-14; `start_v11.sh`'s check at each start; each day log's image line | an image line with another hash |
| RV3 | The cases and expectations were made at `4f2a80f` under the definition `2f704b5f...`, before the card ran; `git diff 4f2a80f` to the tree touches no judge's folder | READ | the round's ledger, 2026-12-14; each expectation's definition hash; `git diff --name-only 4f2a80f 1ae3248` | an expectation of another definition |
| RV4 | D1: the four LRN-C runs IDENTICAL; registers 20 of 20 the model's; the control SEEN at record 2097152; LRN-C PASS | MEASURED | [r10-records/lrnc/](r10-records/lrnc/) | a line other than IDENTICAL or PASS |
| RV5 | D2: LRN-C PASS; the timed PASS both ways | MEASURED | [r10-records/r6/](r10-records/r6/) | as RV4 |
| RV6 | D3: E2's short 4 and full 12 runs IDENTICAL, E2C PASS both, E2F's judge PASS; LRN-C PASS; the timed PASS both ways | MEASURED | [r10-records/r7/](r10-records/r7/) | as RV4 |
| RV7 | D4: 20 pieces IDENTICAL, every count round 1's, every amplitude inside D8's tolerance; the flip SEEN; D5: 51 runs IDENTICAL, swaps at 2,097,152 bracketed [1,049,614, 1,050,156] and [1,049,433, 1,049,942], the flip SEEN, E1 PASS | MEASURED | [r10-records/e0/](r10-records/e0/), [r10-records/e1/](r10-records/e1/) | as RV4 |
| RV8 | D6: E3C's 3 and 32 runs, E1F's 3 and 8, IDENTICAL; E3 PASS both, E3's judge's output byte for byte; E1F PASS both | MEASURED | [r10-records/r8/](r10-records/r8/) | as RV4 |
| RV9 | D7: E2K's 4 and 6 runs IDENTICAL, PASS both; D8: on img-v11b, the shapes PASS, 12 runs IDENTICAL, LRN-C and S24C PASS | MEASURED | [r10-records/e2k/](r10-records/e2k/), [r10-records/s24c/](r10-records/s24c/) | as RV4 |
| RV10 | The card HEALTHY before and after every start; the UUIDs loaded as under "Which image was loaded" | MEASURED | each day log's health lines | a day log without them |
| RV11 | D9: E1W's 3 and 8 runs IDENTICAL; the set solved from the card the model's at all 64 taps; PASS both | MEASURED | [r10-records/e1w/](r10-records/e1w/) | as RV4 |
| RV12 | The timed means and rates of the table under "The host" | COMPUTED | each timed judge's output in r6/, r7/ and e0/ | a judge's output with other figures |
| RV13 | 21,486,531,278 bytes in the 21 run folders on the desktop, each CHECKED against the box's sums | MEASURED | `copy_back_v11.sh`'s CHECKED lines; the sizes summed by a walk of `Data/runs/2026-12-10-r10/card/runs/` on 2026-12-15 | a copy not CHECKED |
| RV14 | D10: E2W's 4 and 7 runs IDENTICAL, PROBE the model's sets, PASS both; D11: E3W's 48 runs IDENTICAL, 8 probes the model's named set, each part the software's, E3W PASS, its judge's 115 lines byte for byte | MEASURED | [r10-records/e2w/](r10-records/e2w/), [r10-records/e3w/](r10-records/e3w/) | as RV4 |
| RV15 | The fifteen record tests that skipped by name read round 10's records and pass, none skipped; the three new tests pass | MEASURED | `pytest` of the eleven test files, and the gate's verdict line at the commit | a SKIPPED line naming one of them |
