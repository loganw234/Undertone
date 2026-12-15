# The new host and the round's image on the card

*Made again by the lead on 2026-12-08, round 9, on one image, round 8's, under the tree's definition, every run the model's ([CARD-r9-records.md](CARD-r9-records.md), D2). This page and its record, [r6-card/](r6-card/), are the first day's and are kept as they were. The record judged by the tree is round 9's.*

*Made again by the lead on 2026-12-15, round 10, on v1.1's image img-v11a under the tree's definition, every run the model's ([CARD-v11.md](CARD-v11.md), D2). This page's record, [r6-card/](r6-card/), and round 9's, [r9-records/r6/](r9-records/r6/), are kept as they were. The record judged by the tree is round 10's.*

Round 6's card day, the lead's, on 2026-11-30, 07:50:16 to 07:56:37. It ran on the U50, moved to the morning at Logan's request through cft-fp256's lead. The host was r6's at `e0177a9`: parcel HOSTP's host, which reads a run's records by `packed` with the C++ parse built into the shim ([hostp.md](../host/hostp.md)). It met three images:
- **F1:** E0's ten timed generations on round 5's learner image (e67967d), twice: with the device opened each generation, as round 4's were, and with it kept open.
- **F2:** LRN-C's four runs, then the ten timed generations both ways, on the round's 100 MHz image (2ceb1ff0, the split's full link; [build.md](../rtl/build.md), [krnl.md](../rtl/krnl.md) K40).
- **The same on the from-step image** (e9493a6c), whose System Clocks section v++ left blank.

Every record was held to the reference model's run of the same case: by `e0c.py timed-judge` for the timed generations ([e0c.md](../host/e0c.md)), and by `lrnc.py compare` for LRN-C ([lrn-c.md](../host/lrn-c.md)). **Every run passed:**
- `== E0C TIMED VERDICT: PASS` six times;
- `== LRN-C CARD VERDICT: PASS` twice.

**What it rests on: bit identity, and its authority is the model** (D0, section 2):
- every score record of every run is the model's, by its SHA-256;
- every learner operation's outcome is the model's, and so are the learner's 19 registers at the end of each LRN-C run.

It is not evidence about sensitivity. The timed generations' found and noise counts are the model's counts of the same records; how well a set finds faint signals is the E-stages' question, in software.

**The host:** kept open, a generation took 428 ms on the round's image. That is **8,414 generations an hour, against round 4's 1,273** (COMPUTED from the measured parts, as the judge computes it; CR7).

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

## The result

**The timed generations** (CR2 to CR4). For each image and way, ten generations, one set of weights each, 1,280,128 frames each:

| image | way | records against the model's | found and noise | mean generation | an hour |
|---|---|---|---|---|---|
| e67967d, 93.9 MHz | opened each generation | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 968.7 ms | 3,716 |
| e67967d | kept open | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 454.6 ms | 7,918 |
| 2ceb1ff0, 100 MHz | opened each generation | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 599.8 ms | 6,002 |
| 2ceb1ff0 | kept open | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 427.9 ms | 8,414 |
| e9493a6c, from-step | opened each generation | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 920.2 ms | 3,912 |
| e9493a6c | kept open | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 426.6 ms | 8,439 |

- Each generation's records were read by the shim's C++ parse ("parse": "shim").
- Kept open, the first generation allocated the buffer and the nine after it kept it. Opened each generation, each allocated its own.
- The ten sets' found counts run from 0 to 5,061 and their noise crossings from 81 to 104, each the model's.

**LRN-C's four runs** (CR5, CR6), on 2ceb1ff0 and again on e9493a6c:

| run | case | frames | learner operations | refused by name | records against the model's | registers at the end |
|---|---|---|---|---|---|---|
| flow | flow | 4,194,304 | 2 | 0 | IDENTICAL | 19 of 19 the model's |
| rich | rich | 7,340,032 | 13 | 7 | IDENTICAL | 19 of 19 the model's |
| moved | moved | 4,194,304 | 2 | 0 | IDENTICAL | 19 of 19 the model's |
| flow again | flow | 4,194,304 | 2 | 0 | IDENTICAL | 19 of 19 the model's |

- On each image, every operation's outcome was the model's, inside its window. The least printed margin was 1,042,162 frames on 2ceb1ff0 and 1,041,957 on e9493a6c, each in rich.
- On each image, the control was "SEEN: ... different from flow's first at record 2097152, score, 2238591475 where flow's is 2239318260, as predicted", as round 5's card day had it ([CARD-learn.md](CARD-learn.md)).
- **The records are round 5's, byte for byte.** Each run's records hash is its case's expectation's, so the same as round 5's card day on e67967d. The new image with RTL-T's registers ([rtlt.md](../rtl/rtlt.md)), and the from-step image, each give the model's learner word for word.
- **The host kept up:** 1,024 truth records before each start, and 31,744 (39,938 in rich) fed while each ran. The least slack was 128,510 frames, in rich on e9493a6c, and the queue's peak was 1 in every run (CR6).

## Where a generation's time goes

The means over ten generations of each part `hw/e0c/timed.py` times, in ms (CR8):

| image, way | open | start | the card's run (finish) | records (fetch) | score | close | sum |
|---|---|---|---|---|---|---|---|
| e67967d, kept open | 10.5 | 82.1 | 284.5 | 68.2 (50.4) | 6.2 | 2.2 | 454.6 |
| 2ceb1ff0, kept open | 10.8 | 81.6 | 256.0 | 69.8 (52.0) | 6.3 | 2.3 | 427.9 |
| e9493a6c, kept open | 10.6 | 81.8 | 256.0 | 68.4 (50.8) | 6.1 | 2.7 | 426.6 |
| 2ceb1ff0, opened each | 144.5 | 95.0 | 256.0 | 70.4 (52.3) | 6.4 | 26.1 | 599.8 |

The sum also holds ready, identity, reset and load, under 2 ms together.

- **Kept open, the card's own run is 60% of a generation** on the round's image: 256 of 428 ms.
- The host's parse, the records less their fetch, is about 18 ms. Round 4's records took 2,232 ms, of which 53 were the fetch, so its Python parse was about 2,179 ms (the plan's L20, L24). *Restated after the closing verifier,* which saw the first figure set against a total that held the fetch.
- The fetch, about 52 ms, is now the largest host part after the start. It holds the buffer's sync from the card and the XRT backend's Python copy, which the trace does not part ([hostp.md](../host/hostp.md), limit 4).
- **Opening the device each generation costs the image's load when the image changes.** The first generation on a newly loaded image took 3,747 ms on e67967d and 3,721 on e9493a6c. On 2ceb1ff0, already loaded by LRN-C's runs, it took 579 ms. The open alone was 3,254 ms on a newly loaded image, and every later open took 98 to 270 ms (CR8).
- **The plan's T9 ESTIMATE was 370 to 440 ms a generation kept open, about 8,000 to 10,000 an hour.** The measured 426.6 and 427.9 ms on the 100 MHz images are at its top. The 454.6 on e67967d's image, at 93.9 MHz, is above it. *Restated after the closing verifier.*
- **The card's run took 284.5 ms on e67967d's image and 256.0 on the 100 MHz images.** The kernel clocks alone, 93.9 against 100 MHz, give 272.6. So the run on e67967d took 4.4% longer than its kernel clock explains.
  - That image's HBM clock was also lowered, to 382 MHz from 450 (CARD-learn.md, CL8).
  - So the plan's T8, BELIEVED, that a lowered HBM clock does not slow the run, is put in doubt by this pair; it is not shown either way.
  - Whether the HBM clock, the image's placement, or the polling's grain makes the 12 ms is not measured (limit 5).

## The images

| image | commit | how made | DATA_CLK | bytes | SHA-256 |
|---|---|---|---|---|---|
| e67967d's | e67967d | round 5's full link, the learner pinned in SLR1, the pool in UltraRAM | 93.9 MHz achieved, HBM 382 | 45,788,071 | 0af21036... |
| the split's full link | f437835 | round 6's: RTL-T's registers, `--floorplan split`, a full link | 100 asked and achieved, HBM 450 | 45,302,314 | 2ceb1ff0... |
| the split's from-step | f437835 | the same placement, routed by `--from-step vpl.impl.route_design` | 100 by Scalable Clocks; System Clocks blank | 44,849,631 | e9493a6c... |

(CR9.) **This is the round's 100 MHz image's first card day,** and the from-step image's. The card loaded each by XRT, and the dynamic region listed `undertone_krnl_1` after each: 5048622F..., 37F14C31... and 72D8C447..., in turn.

**That the from-step image ran at 100 MHz** is BELIEVED. XRT sets the kernel's clock from Scalable Clocks, which say 100 (build.md, limit 13). The card day read no clock, and the image's card run took 256.0 ms, as the full link's did (CR8).

## How it was run

- **Bookings** (CR10):
  - B0495, u50, exclusive, 07:50 to 09:30;
  - B0496, box, sensitive, 07:50 to 09:00, so that the timed runs' host work ran on a quiet box.
  - Both were taken after cft-fp256's "card free" message. B0496 was released at 07:54:42, after the last timed run, and B0495 at 07:57:32.
  - The afternoon's B0482 and B0483 were cancelled.
- **The inputs,** fixed before the card ran (CR11):
  - E0's timed cases and the model's run of them, `e0c.py cases` and `expect --timed` on `e0177a9`, 06:43 to 06:46;
  - LRN-C's cases, round 5's `cases-17a0d93`: nothing in `model/`, `learn/`, `hw/lrnc/` or `spec/` changed since 39c2061, so its expectations stand.
- **The host tree,** `e0177a9`, unpacked on the box. Its shim was built against XRT 2.19 with `host/slot_parse.cpp`, and the backend found the parse in it. It imported under Python 3.12.3 with the definition 85e63d4def6d... (CR11). The gate's second size had passed on that commit at 06:41.
- **The scripts,** the lead's, in the round's folder and not committed, since they name the box:
  - `box_ft.sh`, `hw/e0c/box_e0.sh`'s timed part alone;
  - `hw/lrnc/box_lrnc.sh`, as committed;
  - a start script that refused a run outside its booking or beside another.
  - Each ran detached, one at a time, and each was read, copied back and judged before the next.
- **The copy back:** every file of each run's SHA256SUMS was the same on the desktop. That was 537.7 MB for each timed run's folder and 418.4 MB for each LRN-C run's. The copy left out every `trace.json`: the lead's copy-back script tars with `--exclude=trace.json`. Each LRN-C run writes one. The two LRN-C folders were 887 MiB on the box (`du -sh`, 07:57) against 798 MiB copied back (836,805,997 bytes). The timed runs write none. The day's folders were then removed from the box, traces with them. *Restated after the narrow pass,* which found no source for "without the traces".
- **The judges,** on the desktop at `e0177a9`: each exited 0, its last line its verdict.
- **The card's health:** HEALTHY before and after every run. Power was 22.08 W before the first run, with cft-fp256's image loaded (16658FE4...), and 14.3 to 14.4 W after. The FPGA was at 33 to 37 C, and HBM at 30 to 32 (CR12).

**The committed record,** under [r6-card/](r6-card/):
- for each LRN-C image: the judge's printed output with LF line ends, its JSON, the box's SHA256SUMS, each run's report.json and log, and the box's log of the run;
- for each timed image and way: timed.json, the run's log, and the judge's printed output;
- for each timed image: the box's SHA256SUMS and the day's log;
- the model's timed expectation.
LRN-C's expectations are round 5's, committed under [learn-card/expect/](learn-card/expect/).

`tests/test_r6_card_record.py` holds four things:
1. each file's hash;
2. the tree's judges, re-reading the committed files: the timed judge prints each of the six outputs byte for byte, and LRN-C's prints each run's lines of each output word for word. Both skip by name, R6-CARD-STALE, under another definition;
3. that the record and the printed outputs agree;
4. that skip's control.

## Limits

1. **One card, one sample format, s16x1,** at each image's own clock. Nothing here is shown of s24x3, or of a faster clock.
2. **The records are held by their hashes.** About 2.45 GB of card records as copied back, the LRN-C runs' traces left out, and the model's own are not committed. The test holds each records hash against the model's, and the judges' block-by-block comparisons are the day's.
3. **Ten generations a way.** The rates are means of ten, COMPUTED by the judge from the measured parts. A day's run of thousands is not made. The kept way holds one buffer, and what ten thousand runs in one open do to XRT or the card is not seen (hostp.md, limit 7).
4. **The from-step image's clock is not read on the card.** It is BELIEVED to run at DATA_CLK 100 from Scalable Clocks. Its run took the full link's 256.0 ms, which a lower clock would have lengthened.
5. **The 12 ms between e67967d's run and the 100 MHz images' is not explained.** It is beyond the kernel clocks' ratio. The HBM clock, the placement and the polling's grain are each untested.
6. **The quiet box was held for the timed runs alone.** cft-fp256's gate started at 07:55:26, during the from-step image's LRN-C runs, which are not timed.
7. **Not a sensitivity result.** No efficiency is measured here.
8. **The test holds the record, not this study.** `tests/test_r6_card_record.py` reads no line of this file. The reports' truth records, slack and queue peak (CR6), each part's time (CR8), the day's times (CR1) and the bookings (CR10) are held only by their files' hashes. The closing verifier changed each with its hashes in step, and the test passed. *Added after the closing verifier.*

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| CR1 | The card day ran on the box from 07:50:16 to 07:56:37 on 2026-11-30, detached, five runs one after another, each ending with its script's "end" line: F1 07:50:16 to 07:50:37; F2's LRN-C 07:51:27 to 07:52:34; F2's timed 07:53:06 to 07:53:23; the from-step image's timed 07:54:17 to 07:54:36 and its LRN-C 07:55:28 to 07:56:37 | MEASURED | the box's logs, `r6-card/*/*/day.log`, their time lines | the logs |
| CR2 | Each of the six timed runs ran ten generations of 1,280,128 frames, each ending done, read by the shim's parse; the kept-open runs allocated in generation 0 and kept after it, the others allocated each generation | READ | each `r6-card/timed/<image>/<way>/timed.json` | those files |
| CR3 | Every generation's records SHA-256 is the model's of its set: the box's SHA256SUMS, timed.json and the model's `timed/expected.json` agree for all 60; the timed judge printed each IDENTICAL and EQUAL and `== E0C TIMED VERDICT: PASS` six times | MEASURED | the box's SHA256SUMS (`r6-card/timed/*/records-sha256.txt`, the same on the desktop after the copy back); `python hw/e0c/e0c.py timed-judge <cases> <run>/<way>` at e0177a9, its outputs `r6-card/timed/*/<way>-judge-output.txt` | those files; the test |
| CR4 | The ten sets' found counts are 0, 0, 0, 1, 278, 3,529, 4,739, 4,954, 5,041, 5,061 and their noise crossings 104, 98, 94, 97, 81, 83, 83, 87, 88, 86, each the model's on every image and way | READ | `r6-card/timed/expected.json`; each timed.json | those files |
| CR5 | On 2ceb1ff0 and on e9493a6c, each LRN-C run's records.bin has the SHA-256 of its case's expectation (flow and flow again 2dda611f..., rich 635fdd90..., moved b0808f29...); every operation's outcome the model's inside its window, the least margin 1,042,162 and 1,041,957; registers 19 of 19 in each run; the control SEEN at record 2,097,152; `== LRN-C CARD VERDICT: PASS` on each | MEASURED | the box's SHA256SUMS (`r6-card/lrnc/*/records-sha256.txt`) against `learn-card/expect/*/expected.json`; `python hw/lrnc/lrnc.py compare <cases-17a0d93> <run>` at e0177a9, its outputs `r6-card/lrnc/*/compare-output.txt` | those files; the test |
| CR6 | Truth records: 1,024 before each start; 31,744 while flow, moved and flow again ran and 39,938 while rich ran; the least slack 128,728 (2ceb1ff0) and 128,510 (e9493a6c), both rich; the queue's peak 1 in each run | READ | each run's report.json, `run` | those files |
| CR7 | The mean generation and its rate an hour, as the judge computes them from the measured parts: 968.7 ms and 3,716, 454.6 and 7,918 (e67967d); 599.8 and 6,002, 427.9 and 8,414 (2ceb1ff0); 920.2 and 3,912, 426.6 and 8,439 (e9493a6c); round 4's 2,828 ms and 1,273 | COMPUTED | the judge's "mean generation" lines in `r6-card/timed/*/*-judge-output.txt`; round 4's from [CARD-e0.md](CARD-e0.md) | those files |
| CR8 | The means of each part over ten generations, as the table "Where a generation's time goes" gives them; the first generation after an image's change 3,747.2 ms (e67967d) and 3,721.0 (e9493a6c), and 579.1 on 2ceb1ff0, already loaded; the open alone 3,253.9 and 3,254.0 ms there, and 98 to 270 ms in every later generation that opened | MEASURED | `time.perf_counter_ns` around each call in `hw/e0c/timed.py`, its `parts_ns` and `trace_ns` in each timed.json, averaged by the lead | those files |
| CR9 | The three images by size and SHA-256: 45,788,071 bytes 0af21036... (e67967d); 45,302,314 bytes 2ceb1ff0... (f437835, the full link); 44,849,631 bytes e9493a6c... (f437835, from-step). Their manifests: DATA_CLK 93, 100 and 100; the full link's requested and achieved 100 and 100, the from-step's unread (System Clocks blank) | READ | `sha256sum` in each day's log and the prep's output; the manifests on the box; the round's ledger, 2026-11-28 00:04 and 04:09 | the images |
| CR10 | B0495 (u50, exclusive) and B0496 (box, sensitive) were booked at 07:27 for 07:50 to 09:30 and 07:50 to 09:00, taken after cft-fp256's "card free"; B0496 released 07:54:42 and B0495 07:57:32; B0482 and B0483 cancelled at 07:57 | READ | `timesheet.py`, the round's ledger, 2026-11-30 07:28 and 07:58 | the TimeSheet's log |
| CR11 | E0's timed cases and the model's run of them were made on e0177a9 from 06:43:01 to 06:46:16, their `expected.json` 96368e1f...; LRN-C's cases are round 5's, their tar a264fdbc...; `git diff --stat 39c2061 e0177a9 -- model learn hw/lrnc spec` is empty; the box's tree built its shim with exit 0, the parse found, under Python 3.12.3 and the definition 85e63d4def6d9b0b | READ | the round's ledger, 2026-11-30 06:48 and 07:58 | those commands again |
| CR12 | Health: HEALTHY before and after every run; before the first, 22.08 W, FPGA 33, cft-fp256's image 16658FE4...; after each, 14.3 to 14.4 W, FPGA 35 to 37, HBM 30 to 32, the dynamic region listing `undertone_krnl_1` with its image's UUID | READ | `xbutil examine -r dynamic-regions, electrical, thermal`, in each day's log | the logs |
