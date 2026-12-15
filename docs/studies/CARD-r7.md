# The learner's reset and round 7's image on the card

*Made again by the lead on 2026-12-08, round 9, on round 8's image under the tree's definition, every run the model's ([CARD-r9-records.md](CARD-r9-records.md), D3). This page and its record, [r7-card/](r7-card/), are the first day's and are kept as they were. The record judged by the tree is round 9's.*

*Made again by the lead on 2026-12-15, round 10, on v1.1's image img-v11a under the tree's definition, every run the model's ([CARD-v11.md](CARD-v11.md), D3). This page's record, [r7-card/](r7-card/), and round 9's, [r9-records/r7/](r9-records/r7/), are kept as they were. The record judged by the tree is round 10's.*

Round 7's card day, the lead's, on 2026-12-01, 14:55:07 to 15:07:36 (CR1). It ran on the U50 the afternoon before the window then booked for it, on Logan's word (CR11). The image was round 7's, l-r1: a full link of 9bd2915, which holds the learner's reset with the sums' clear a clock late (R1, [rtle.md](../rtl/rtle.md), section 16), built with the split floorplan, the build's default since round 7, no `--floorplan` given, at DATA_CLK 100 MHz (CR10). The host was r7's at 7e14a59. Four steps ran, one at a time:
- **C1:** stage E2's short form, 4 runs ([e2c.md](../host/e2c.md));
- **C2:** E2's full form, 12 runs;
- **C3:** LRN-C's four runs ([lrn-c.md](../host/lrn-c.md));
- **C4:** E0's ten timed generations, with the device opened each generation, then kept open ([e0c.md](../host/e0c.md)).

Each step was copied back to the desktop and judged there before the next. Every record was held to the reference model's run of the same case: by `e2c.py compare` for E2, by `lrnc.py compare` for LRN-C, and by `e0c.py timed-judge` for the timed generations. **Every run passed** (CR2, CR3, CR5, CR7):
- `== E2C CARD VERDICT short: PASS` and `== E2C CARD VERDICT full: PASS`;
- `== LRN-C CARD VERDICT: PASS`;
- `== E0C TIMED VERDICT: PASS` twice.

**What it rests on: bit identity, and its authority is the model** (D0, section 2):
- every score record of every run is the model's, by its SHA-256: E2's 16 runs, LRN-C's 4 and the 20 timed generations;
- every learner operation's outcome is the model's, inside its window, and so are the learner's 20 registers at the end of each learner run, E2's three and LRN-C's four;
- in each E2 form, the set a probe solves from the card's own score words is the model's named set at every tap.

E2's reads also rest on a second authority, the statistics. Every read of every piece equals the statistics' read of the continuous stream there. That is the premise that cutting E2's stream into pieces changes no read ([e2c.md](../host/e2c.md), section 6).

**It is not evidence about sensitivity.** E2F's judge, run on the card's reads, gives every entry's counts and E2F's verdict as the software part gives them. That follows from bit identity. E2's sensitivity figures are E2F's software result ([E2F-software.md](E2F-software.md)), read back from the card's records, and they add nothing to what software said. The timed generations' found and noise counts are, in the same way, the model's counts of the same records.

**This is the learner's reset's first day on the card:** l-r1 is the first image of the round's to hold it (CR10). Each of E2's learner runs made two resets among its 34 operations, each taken inside its window, as the model's (CR4).

**The host:** kept open, a generation took 422.2 ms, 8,526 generations an hour (COMPUTED by the judge from the measured parts; CR8). Round 6's card day had 427.9 ms and 8,414 on its 100 MHz image ([CARD-r6.md](CARD-r6.md)).

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

## The result

**E2's short form** (C1; CR2). The runs are E2F's short layout: the learner's run from frame 0 with its 34 operations; the frozen model and the e1 filter on the held piece; and the control, s-moved, the learner's run with its second reset a block late.

| run | frames | learner operations | records against the model's | registers at the end |
|---|---|---|---|---|
| s-learner | 1,302,528 | 34, 0 refused | IDENTICAL | 20 of 20 the model's |
| s-frozen | 1,024,000 | | IDENTICAL | |
| s-e1 | 1,024,000 | | IDENTICAL | |
| s-moved | 1,302,528 | 34, 0 refused | IDENTICAL | 20 of 20 the model's |

- Every operation's outcome was the model's, inside its window. The least printed margin was 6,333 frames in s-learner and 6,249 in s-moved.
- **The control was SEEN.** s-moved's records are its own model run's. They differ from s-learner's model run first at record 221,184, in the score: 1,338,451,257 where s-learner's is 825,553,517, as E2F predicted.
- The probe solved the model's named set at all 64 taps from the card's score words over records 270,336 to 278,527. That set gives the card's score at all 8,192 of them.
- Each model's 16,000 reads were the continuous stream's.

**E2's full form** (C2; CR3):

| run | frames | blob, epoch | records against the model's | registers at the end |
|---|---|---|---|---|
| f-learner-p0 | 6,678,528 | frozen, 0; 34 operations, 0 refused | IDENTICAL | 20 of 20 the model's |
| f-learner-p1 to p3 | 6,400,000 each | the named set, 16 | IDENTICAL each | |
| f-frozen-p0 to p3 | 6,400,000 each | frozen, 0 | IDENTICAL each | |
| f-e1-p0 to p3 | 6,400,000 each | e1, 0 | IDENTICAL each | |

- Every operation's outcome was the model's, inside its window. The least printed margin was 6,289 frames.
- The probe solved the model's named set at all 64 taps, over the same records as the short form's.
- Each model's 400,000 reads were the continuous stream's.
- **E2F's judge on the card's reads,** in each form: every entry's counts and the part's checks were the software part's, and E2F's verdict was PASS, the software's.

**The reset on the card** (CR4). Each learner run's 34 operations are 16 updates, 16 commits and 2 resets. s-learner and f-learner-p0 name their resets at 65,536 and 196,608; s-moved names its second at 212,992. Each reset was taken inside its window, as the model's. The registers at the end held `lrn_reset_at` and the bit `reset_named` as the model's, among the 20.

**LRN-C's four runs** (C3; CR5):

| run | case | frames | learner operations | refused by name | records against the model's | registers at the end |
|---|---|---|---|---|---|---|
| flow | flow | 4,194,304 | 2 | 0 | IDENTICAL | 20 of 20 the model's |
| rich | rich | 7,340,032 | 13 | 7 | IDENTICAL | 20 of 20 the model's |
| moved | moved | 4,194,304 | 2 | 0 | IDENTICAL | 20 of 20 the model's |
| flow again | flow | 4,194,304 | 2 | 0 | IDENTICAL | 20 of 20 the model's |

- Every operation's outcome was the model's, inside its window. The least printed margin was 1,042,411 frames, in rich.
- The control was "SEEN: ... different from flow's first at record 2097152, score, 2238591475 where flow's is 2239318260, as predicted", as on rounds 5 and 6.
- **20 registers, where round 6 had 19.** The seventh bit of `lrn_status`, `reset_named`, is round 7's. LRN-C's cases and expectations were made again under round 7's definition.
- **The records are round 5's and round 6's, byte for byte** (CR17). So on this image, with the reset in the RTL, LRN-C's runs, which make no reset, gave the same words as before.

**The host kept up** in every run of the day. The record queue's peak was 1, and the least slack of any run was 128,856 frames, in rich (CR6).

**The timed generations** (C4; CR7, CR8). Ten generations each way, one set of weights each, 1,280,128 frames each:

| way | records against the model's | found and noise | mean generation | an hour, the open included | an hour, open and close taken out |
|---|---|---|---|---|---|
| opened each generation | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 597.7 ms | 6,023 | 8,360 |
| kept open | 10 of 10 IDENTICAL | 10 of 10 EQUAL | 422.2 ms | 8,526 | 8,774 |

- Each generation's records were read by the shim's C++ parse ([hostp.md](../host/hostp.md)).
- Kept open, the first generation allocated the buffer and the nine after it kept it. Opened each generation, each allocated its own.
- The ten sets' found counts run from 0 to 5,061, and their noise crossings from 81 to 104, each the model's. The records are round 6's card day's, set by set (CR17).
- The rates are the judge's, COMPUTED from the measured parts. The last column takes out the open and the close, and is COMPUTED, not measured.

## Where a generation's time goes

The means over ten generations of each part `hw/e0c/timed.py` times, in ms (CR9):

| way | open | start | the card's run (finish) | records (fetch) | score | close | sum |
|---|---|---|---|---|---|---|---|
| kept open | 9.3 | 81.1 | 256.0 | 66.1 (49.2) | 6.1 | 2.6 | 422.2 |
| opened each generation | 144.4 | 96.5 | 256.0 | 70.4 (52.1) | 6.4 | 22.7 | 597.7 |

The sum also holds ready, identity, reset and load, under 2 ms together.

- **The card's run took 256.0 ms both ways,** as it did on round 6's two 100 MHz images ([CARD-r6.md](CARD-r6.md)).
- Kept open, the first generation took 528.7 ms, its open 93.0 of it. The nine after it took 405.7 to 431.7 ms.
- Opened each generation, each open took 88.5 to 248.2 ms. The card had loaded the image during C1, so no open here paid an image's load, as round 6's first opens did.

## The image

| image | commit | how made | DATA_CLK | bytes | SHA-256 |
|---|---|---|---|---|---|
| l-r1 | 9bd2915 | round 7's full link: R1 and `keep_hierarchy` on the learner, the split floorplan by default, no `--floorplan` given | 100 MHz asked and achieved; HBM 450 | 40,102,202 | bff24405... |

(CR10.)
- Routed, the kernel clock's worst slack was +0.169 ns. The design's, +0.055 ns, is on a platform transceiver clock ([krnl.md](../rtl/krnl.md), K45). The placer's estimate was +0.035 ns. The link took 2 h 02 min 05 s.
- `git diff 9bd2915 7e14a59 -- rtl spec hw ':!rtl/tb'` is empty, so the image's RTL is the day's tree's (CR13).
- **It is the learner's kernel with the reset at 100 MHz.** The incremental link of 176018a, before R1, reached 53.0 MHz on the reset's clear and gave no image (CR10).
- The card loaded it during C1. Before C1 the card held an earlier image, 8A81674C-... After every step the dynamic region listed `undertone_krnl_1` under l-r1's UUID, A77E85B7-... (CR16).

**That the card ran it at 100 MHz** is BELIEVED. On the box, before each E2 step, the image's Scalable Clocks read DATA_CLK 100 MHz (trap 20; CR10). No clock was read on the card. The card's run took 256.0 ms, as on round 6's 100 MHz images (CR9).

## How it was run

- **Bookings** (CR11):
  - B0567, u50, exclusive;
  - B0568, box, sensitive;
  - B0569, desktop, shared;
  - each 2026-12-01 14:55 to 16:45, a pessimistic end. They were booked at 14:42 on Logan's word to run the card's trials that afternoon. cft-fp256's lead was told, and did not object.
  - All three were released at 15:09. The window booked for the card day until then, B0552 and B0553 on 2026-12-02 08:15 to 10:15, was released at 15:16 on Logan's word.
- **The inputs,** fixed before the card ran (CR12, CR13):
  - E2's cases in both forms, LRN-C's and E0's timed ones, and the model's expectations of each. They were made on the desktop at e900748 on 2026-11-30, 13:44:43 to 13:57:06, and hashed then: the three lists 65685819..., a1d5a0c3... and b0a3e049...
  - `git diff e900748 7e14a59 -- model spec learn stats host hw/e0c hw/e2c hw/lrnc` is empty, so they are 7e14a59's.
- **The host tree,** 7e14a59's, a tar of 614,400 bytes, unpacked on the box (CR12). The prep, 14:41:50 to 14:41:52, built its shim with exit 0, found the C++ parse in it, and imported under the definition 486f2101d6bae2b2 with `lrn_reset` among the learner's procedures. The gate's second size had passed on that commit at 06:33.
- **The scripts:**
  - the lead's, in the round's folder and not committed, since they name the box: `start_c7.sh`, which refused a card run outside its bookings, and `box_prep_c7.sh`, `box_ft7.sh` and `copy_back_c7.sh`;
  - the committed `hw/e2c/box_e2.sh` and `hw/lrnc/box_lrnc.sh`.
  - Each step ran detached, one at a time. The first DIFFERENT, FAIL or unhealthy card would have stopped the day.
- **The copy back** (CR14): every file of each step's SHA256SUMS was the same on the desktop. Each run folder on the box, traces included, before the desktop's judges wrote their JSON into the copies, was 105,713,340 bytes for C1, 1,649,943,742 for C2, 466,888,340 for C3 and 537,684,106 for C4. The four folders were then removed from the box.
- **The judges,** the lead's, on the desktop at 7e14a59: each exited 0, its last line its verdict (CR15). Their printed outputs were not kept. They were run again for this record on 2026-12-01, 15:21:56 to 15:24:27, on the same folders. Each verdict line was the ledger's, and each JSON a judge wrote again was the day's, byte for byte.
- **The card's health** (CR16): HEALTHY before and after every step.
  - Before C1, 16.06 W, with the earlier image loaded.
  - After every step, 14.40 to 14.42 W, the FPGA at 36 to 37 C and HBM at 31 to 32, with l-r1's UUID loaded.
  - No process held the card's device files at the end of any step, and at 15:08:57 none of ours was on the box.

**The committed record,** under [r7-card/](r7-card/), 88 files of 290,261 bytes (CR18):
- `cases/`, the model's side:
  - each cases folder's list of SHA-256, as made before the card;
  - E2's two run orders, each form's premise, and the expectation of each of its 16 runs;
  - LRN-C's order and its three cases' expectations. They are round 7's own: they differ from round 5's, under [learn-card/expect/](learn-card/expect/), in their definition's hash and in their 20 registers;
  - the ten timed sets' expectation.
- `e2-short/`, `e2-full/` and `lrnc/`: the judge's printed output with LF line ends, its JSON, the box's SHA256SUMS, each run's report.json and log, and the box's log of the step.
- `timed/`: for each way, timed.json, the run's log and the judge's printed output; the box's SHA256SUMS and the step's log.

**Left out** (CR14):
- every records.bin, 2,672,398,848 bytes;
- the seven `trace.json` the desktop holds, 87,716,203 bytes. E2's three, of s-learner, s-moved and f-learner-p0, are named in the box's sums; LRN-C's four are not. The box removed the 13 traces of E2's other runs before its sums, as each step's log says;
- each step's six xbutil reports, named in the box's sums, whose lines that matter the step's log holds;
- every `.bin` of the cases: the model's kept records, its reads, the statistics' reads and the frames before H.

`tests/test_r7_card_record.py` holds four things:
1. each file's hash, and that the folder holds nothing else;
2. the tree's judges, re-reading the committed files. The timed judge prints each way's output byte for byte. LRN-C's own checks, and E2's own `ops_lines` and `registers_lines`, print each run's lines of each output word for word. Each skips by name, R7-CARD-STALE, under another definition;
3. that the record and the printed outputs agree, and that the committed cases are the bytes their lists hashed before the card;
4. that skip's control.

## Limits

1. **One card, one sample format, s16x1,** at the image's own clock. Nothing here is shown of s24x3, or of a faster clock.
2. **The records are held by their hashes.** The card's records are not committed, nor the model's kept records, nor the statistics' reads. The test holds each records hash against the model's expectation. The judges' block-by-block comparisons, E2's probe and reads, E2F's judge and both controls are the judges' work on the desktop, and their lines are held as printed.
3. **The printed outputs are the judges' second run.** The lead's printed outputs of the day were not kept. That the committed ones are the day's text rests on three things: the judges being deterministic on the same files (BELIEVED); each verdict line and each line the round's ledger quotes; and each JSON written again being the day's, byte for byte.
4. **The traces are left out.** What a trace holds, the host's calls and their times on the box, is read by no judge.
5. **Ten generations a way.** The rates are means of ten, COMPUTED by the judge from the measured parts.
6. **The card's clock was not read on the card.** It is BELIEVED to be 100 MHz, from the image's Scalable Clocks and the run's 256.0 ms.
7. **Not a sensitivity result.** No efficiency is measured here. E2's figures are E2F's, in software.
8. **The test holds the record, not this study.** `tests/test_r7_card_record.py` reads no line of this file. Some figures are held only by their files' hashes: the reports' slack and queue peak (CR6), each part's time (CR9), the steps' times (CR1), and the card's power and temperatures (CR16). The bookings (CR11) are not held by the test at all.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| CR1 | The card day ran on the box on 2026-12-01 from 14:55:07 to 15:07:36, detached, four steps one after another, each log ending with its "end" line: C1 14:55:07 to 14:55:28; C2 14:56:18 to 15:00:22; C3 15:05:02 to 15:06:05; C4 15:07:20 to 15:07:36 | MEASURED | the box's logs, `r7-card/*/day.log`, their time lines | the logs |
| CR2 | C1, E2's short form: s-learner and s-moved 1,302,528 frames with 34 learner operations, 0 refused; s-frozen and s-e1 1,024,000; each records.bin the SHA-256 of its expectation; every operation the model's inside its window, the least margin 6,333 (s-learner) and 6,249 (s-moved); registers 20 of 20 in each learner run; the probe over records 270,336 to 278,527 the model's named set at all 64 taps, giving the card's score at all 8,192; 16,000 reads of each model the continuous stream's; the control SEEN at record 221,184, score 1,338,451,257 where s-learner's is 825,553,517; E2F's judge the software's, its verdict PASS; `== E2C CARD VERDICT short: PASS` | MEASURED | the box's SHA256SUMS (`r7-card/e2-short/records-sha256.txt`) against `r7-card/cases/e2/expect/s-*.json`; `python hw/e2c/e2c.py compare <cases-e2-e900748> <run-short-145507> --form short` at 7e14a59, its output `r7-card/e2-short/compare-output.txt` | those files; the test |
| CR3 | C2, E2's full form: f-learner-p0 6,678,528 frames with 34 operations, 0 refused; the eleven other runs 6,400,000 each, the learner's later pieces under the named set at epoch 16, the frozen model and the e1 filter on each held piece at epoch 0; each records.bin its expectation's SHA-256; the least margin 6,289; registers 20 of 20; the probe as in CR2, over the same records; 400,000 reads of each model the continuous stream's; E2F's judge the software's; `== E2C CARD VERDICT full: PASS` | MEASURED | `r7-card/e2-full/records-sha256.txt` against `r7-card/cases/e2/expect/f-*.json`; `python hw/e2c/e2c.py compare <cases-e2-e900748> <run-full-145618> --form full` at 7e14a59, its output `r7-card/e2-full/compare-output.txt`; `r7-card/cases/e2/order-full.txt` | those files; the test |
| CR4 | Each E2 learner run's 34 operations are 16 updates, 16 commits and 2 resets; s-learner's and f-learner-p0's resets are named at 65,536 and 196,608, s-moved's at 65,536 and 212,992; each was taken inside its window, as the model's | READ | each expectation's script, `r7-card/cases/e2/expect/s-learner.json`, `s-moved.json` and `f-learner-p0.json`; the reset lines of each E2 compare-output.txt | those files |
| CR5 | C3, LRN-C: the four runs as the table gives them, each records.bin its case's expectation's SHA-256 (flow and flow again 2dda611f..., rich 635fdd90..., moved b0808f29...); every outcome the model's inside its window, the least margin 1,042,411 (rich); registers 20 of 20 in each run, where round 6's card day had 19 of 19; the control SEEN at record 2,097,152, score 2,238,591,475 where flow's is 2,239,318,260; `== LRN-C CARD VERDICT: PASS` | MEASURED | the box's SHA256SUMS (`r7-card/lrnc/records-sha256.txt`) against `r7-card/cases/lrnc/expect/*/expected.json`; `python hw/lrnc/lrnc.py compare <cases-lrnc-e900748> <run-150502>` at 7e14a59, its output `r7-card/lrnc/compare-output.txt`; round 6's from [CARD-r6.md](CARD-r6.md), CR5 | those files; the test |
| CR6 | In every run of the four steps the record queue's peak was 1; the least slack of any run was 128,856 frames, LRN-C's rich | READ | each run's report.json, `run` | those files |
| CR7 | C4: each way ran ten generations of 1,280,128 frames, each ending done, read by the shim's parse, the kept way allocating in generation 0 and keeping after; every generation's records the model's set's by SHA-256; found 0, 0, 0, 1, 278, 3,529, 4,739, 4,954, 5,041, 5,061 and noise 104, 98, 94, 97, 81, 83, 83, 87, 88, 86, each the model's both ways; `== E0C TIMED VERDICT: PASS` twice | MEASURED | the box's SHA256SUMS (`r7-card/timed/records-sha256.txt`), each `r7-card/timed/<way>/timed.json` and `r7-card/cases/e0t/timed/expected.json`; `python hw/e0c/e0c.py timed-judge <cases-e0t-e900748>/ <run-r7-150720>/<way>` at 7e14a59, its outputs `r7-card/timed/<way>-judge-output.txt` | those files; the test |
| CR8 | The mean generation and its rates an hour, as the judge computes them from the measured parts: opened each generation 597.722 ms, 6,023, and 8,360 with open and close taken out; kept open 422.215 ms, 8,526 and 8,774. Round 6's kept open on its 100 MHz full link: 427.9 ms and 8,414 | COMPUTED | the judge's "mean generation" lines in `r7-card/timed/*-judge-output.txt`; round 6's from [CARD-r6.md](CARD-r6.md), CR7 | those files |
| CR9 | The means of each part over ten generations, as the table "Where a generation's time goes" gives them, ready, identity, reset and load under 2 ms together; the card's run 256.0 ms both ways; kept open, the first generation 528.7 ms with its open 93.0, the nine after 405.7 to 431.7 ms; opened each generation, each open 88.5 to 248.2 ms | MEASURED | `time.perf_counter_ns` around each call in `hw/e0c/timed.py`: `parts_ns`, `trace_ns` (the fetch) and `sum_ns` in each `r7-card/timed/<way>/timed.json`, averaged by the record's maker | those files |
| CR10 | l-r1, the full link of 9bd2915 (R1 and `keep_hierarchy` on the learner), the split floorplan by default, no `--floorplan` given (its log's hook line names `floorplan_split.tcl`): 40,102,202 bytes, SHA-256 bff244050b06...0ff0ff, UUID a77e85b7-9b5c-36c6-f6ae-1a8c4ed3eff1; DATA_CLK (`ulp_ucs_aclk_kernel_00`) requested 100 MHz and achieved 100, HBM 450; routed, the design's WNS +0.055 ns, on a platform transceiver clock (`GTYE4_CHANNEL_TXOUTCLK[3]_7`), and the kernel clock's (`clk_kernel_00_unbuffered_net`) +0.169 ns, 0 of 285,968 endpoints failing, by `hw_bb_locked_timing_summary_routed.rpt`; the placer's estimate +0.035; the link 08:45:21 to 10:47:26, 2 h 02 min 05 s; 176018a's incremental link 53.0 MHz on the reset's clear, no image; on the box before each E2 step, the image's Scalable Clocks DATA_CLK 100 MHz | READ | `xclbinutil --info`, the manifest and the routed timing summary, read on the box (the round's ledger, `lead.md`, 2026-12-01 14:32, and 2026-11-30 15:11); 9bd2915's commit message; `r7-card/e2-short/day.log` and `r7-card/e2-full/day.log` | the image; those files |
| CR11 | B0567 (u50, exclusive), B0568 (box, sensitive) and B0569 (desktop, shared), each 2026-12-01 14:55 to 16:45, booked at 14:42 on Logan's word to run the card's quick trials that afternoon; cft-fp256's lead told at 14:42, no objection; all three released at 15:09; B0552 and B0553, 2026-12-02 08:15 to 10:15, released at 15:16 on his word | READ | the round's ledger, `lead.md`, 2026-12-01 14:43, 15:09 and 15:16 | the TimeSheet's log |
| CR12 | The cases and expectations made by the lead's `make_cases_c7.sh` on the main checkout at e900748, 2026-11-30 13:44:43 to 13:57:06; the host tree's tar of 7e14a59, 614,400 bytes; the prep on the box 14:41:50 to 14:41:52: shim build exit 0, the C++ parse found, `spec 486f2101d6bae2b2`, `lrn_reset in LEARNER_PROCEDURES: True`; r7's second size PASS on 7e14a59 at 06:33 | READ | the round's ledger, `lead.md`, 2026-11-30 13:57, and 2026-12-01 06:33 and 14:43 | those commands again |
| CR13 | `git diff e900748 7e14a59 -- model spec learn stats host hw/e0c hw/e2c hw/lrnc` and `git diff 9bd2915 7e14a59 -- rtl spec hw ':!rtl/tb'` are each empty; the three cases lists have the SHA-256 65685819..., a1d5a0c3... and b0a3e049... that the ledger gave them before the card, and each committed cases file is the bytes its list names | MEASURED | those commands and `sha256sum` of the lists, 2026-12-01, by the record's maker; the ledger, 2026-11-30 13:57; the test | those commands |
| CR14 | Every file of each step's SHA256SUMS the same on the desktop; the run folders, traces included, 105,713,340, 1,649,943,742, 466,888,340 and 537,684,106 bytes; records.bin 2,672,398,848 bytes in all; seven trace.json of 87,716,203 bytes, E2's three in its sums and LRN-C's four not; 13 traces of E2's held runs removed on the box before its sums; six xbutil reports in each step's folder, named in its sums | MEASURED | the lead's copy-back checks (the round's ledger, 2026-12-01 14:56, 15:05, 15:07 and 15:09); the copied-back folders' files summed on the desktop by the record's maker; each step's SHA256SUMS; the "trace.json removed" lines of the E2 steps' day.log | those folders |
| CR15 | The lead's judges on the desktop at 7e14a59, 14:55:55 to 14:56:11, 15:02:46 to 15:04:53, 15:07:03 to 15:07:06 and 15:08:42 to 15:08:46, each its verdict PASS; run again by the record's maker 15:21:56 to 15:24:27, each exit 0, each verdict line the ledger's, and each JSON written again the day's: 7dc87998... (short), f880bc46... (full), bee304f9... (LRN-C) | MEASURED | the round's ledger; the commands of CR2, CR3, CR5 and CR7 again, and `sha256sum` of each JSON before and after them | those commands |
| CR16 | HEALTHY before and after every step; before C1 16.06 W, FPGA 37 C, HBM 32, the image 8A81674C-F684-D614-C2EF-1C039CE94511 loaded; after C1, and before and after C2 to C4, 14.40 to 14.42 W, FPGA 36 to 37, HBM 31 to 32, the UUID A77E85B7-9B5C-36C6-F6AE-1A8C4ED3EFF1 with `undertone_krnl_1` listed; no process holding the card's device files at each step's end; at 15:08:57 none of ours on the box, `fuser` naming nothing | READ | `xbutil examine -r dynamic-regions`, `electrical` and `thermal`, in each step's day.log; the round's ledger, 2026-12-01 15:09 | the logs |
| CR17 | LRN-C's four records hashes are round 6's card day's, so round 5's; the ten timed sets' records hashes are round 6's | READ | `r7-card/lrnc/records-sha256.txt` against `r6-card/lrnc/split-full/records-sha256.txt`; `r7-card/cases/e0t/timed/expected.json` against `r6-card/timed/expected.json`, set by set | those files |
| CR18 | The committed record is 88 files of 290,261 bytes | MEASURED | the files under `docs/studies/r7-card/` and their sizes, 2026-12-01, by the record's maker | the folder |
