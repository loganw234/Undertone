# Stage E3 cast for the whitening learner, on the card: the host's side

Round 10, parcel E3W. The card form of [E3W](../model/e3w.md), ruled self-contained, 48 runs (A5, the lead's ruling of 2026-12-10 06:14). **State:** RTL-W's learner is merged into r10; there is **no image yet**. The cut ([`hw/e3w/cut.py`](../../hw/e3w/cut.py), `tests/test_e3w_cut.py`), the cases, the model's expectations, the box's script and the judge ([`hw/e3w/e3w.py`](../../hw/e3w/e3w.py), [`hw/e3w/box_e3w.sh`](../../hw/e3w/box_e3w.sh), `tests/test_e3w_card.py`) are built, and run on the stand-in. They import EW's order code, `hw/ew/order.py`, and edit none of it: its run loop, `learner_run`, which knows the operation "order", and its stand-in card `OrderReplayCard` (the lead's ruling of 2026-12-10, recorded in the round's ledger, E3W.md, 07:21).

The card's result, when there is one, is **bit identity on one card, in s16x1, at its image's own clock**: every record of every run the model's. Its readings are the software's read again from the card's records, and add nothing to what software said about sensitivity.

*Restated by the lead at round 10's close:* **there is an image, and the full form has run on the card.** `img-v11a` is the s16x1 link of d12f8e5, at 100 MHz. On it, v1.1's card day of 2026-12-15 ran E3W's full form as D11, by `hw/e3w/box_e3w.sh`'s first live run, 09:32:14 to 09:49:58: 48 runs IDENTICAL, 8 probes the model's named set at all 64 taps, and each station's part the software part's, key for key. The judge, run on the desktop from 11:02:12 to 11:17:27, printed the experiment's output on the software parts byte for byte, 115 lines, and `== E3W VERDICT full: PASS` ([CARD-v11.md](../studies/CARD-v11.md), D11; the record [r10-records/e3w/](../studies/r10-records/e3w/); H8). That is bit identity on one card, in s16x1, at 100 MHz. Its readings, MPP REACHES, CDM AHEAD, HDH SHORT and SRN SHORT, are E3W's software result given again ([E3W-software.md](../studies/E3W-software.md)). The short form did not run on the card.

## 1. Where things are

| file | what it does | state |
|---|---|---|
| `vectors/e3w/rule.json` | the learner run's E, c and H, the gap, the pieces, the 48 runs | committed |
| `hw/e3w/cut.py`, `hw/e3w/errors.py` | each station's stream, schedule, pieces, replay lists, read places, runs and sizes; the refusals by name | built |
| `tests/test_e3w_cut.py` | the cut held to the rule and to E3S's committed injection sets; the sizes to the byte; 25 refusals planted, each check alone, each held to its name and its reason | built |
| `hw/e3w/e3w.py` | `cases`, `expect` (with the premise), `compare` and `short`, on E2K's pattern (`hw/e2k/e2k.py`, whose `Kept`, `check_run` and `card_records` it calls); a learn run's model through EW's `learner_run` (`hw/e2k`'s and `hw/lrnc`'s loops do not know "order") | built |
| `hw/e3w/box_e3w.sh` | the box's day, E2K's script with `--order-max` for a learn run | built; its first live run is the lead's |
| `tests/test_e3w_card.py` | a small plan of the short form's colour through every step on the stand-in; the judge's controls; the full form's 48 runs read from the cut; the box's script read, never run | built |

## 2. The cut

Each station's stream is E3S's kept blocks in this order: training blocks 96 to 127, calibration block 15 (the gap), held-out blocks 0 to 399, 433 recordings of 65,536 frames. E = 2,097,152, c = 2,105,344, H = 2,162,688. Every bound is a recording's first frame, and every piece is at most `most_frames`, 7,894,923 frames under s16x1 (`hw/e3c/cut.py`, READ).

| run | frames | recordings | set, epoch | truth records | records, 21 bytes each |
|---|---|---|---|---|---|
| w-learner, the named order | 7,864,320 | 120: training 96 to 127, calibration 15, held-out 0 to 86 | blank, 0; the order, the update at E, the commit at c; the named set from c, 1 | 38,656 | 165,150,720, kept |
| v-learner, order 0 | 7,864,320 | the same | the same at order 0 | 38,656 | 165,150,720, kept |
| w-p1, w-p2, w-p3 | 6,815,744; 6,815,744; 6,881,280 | held-out 87 to 190, 191 to 294, 295 to 399 | the named set, host-loaded, 1 | 26,624; 26,624; 26,880 | 143,130,624; 143,130,624; 144,506,880, removed once IDENTICAL |
| v-p1, v-p2, v-p3 | the same | the same | v1.0's set, host-loaded, 1 | the same | the same, removed |
| m-p0 to m-p3 | 5,701,632; then as p1 to p3 | held-out 0 to 86; then as above | the matched filter, 0 | 22,272; then as above | 119,734,272; then as above, removed |

- **12 runs a station, 48 in all.** The learner's piece fits with 30,603 frames to spare.
- **The w-learner's order is `vectors/e3w/order.json`'s, committed before any full run:** MPP 2, CDM 1, HDH 1, SRN 1 (the order step, `docs/model/e3w.md`). `layout` refuses any other, ORDER_SET. The v-learner's is 0 at every station.
- **The fabric's own committed set scores 89,088 of each learner's 409,600 held-out reads** in its own run; the rest are under host-loaded sets that the probe shows are the fabric's (E1F's arrangement, `docs/model/e1f.md`).
- Each piece's schedule is the stream's truth records in it, moved to its first frame; put back, the learner's piece and p1 to p3 give the stream's records, and p0 to p3 its held-out ones (PIECE_SET otherwise). Its replay list is the recordings that tile it, in order.
- **The stop line does not apply.** It would only if the named training were 128 blocks: 8,388,608 frames against a segment's 7,894,923.

## 3. The steps, and whose each is

All the lead's, as E2K's were:
1. **On the desktop:** the software parts (`--full`, the parts the card is judged against); `hw/e3w/e3w.py cases`; then `expect`, the model over every frame of every run. `expect` is an ESTIMATE of about 330 M frames, 1.5 to 3 hours of one core.
2. **On the box:** `hw/e3w/box_e3w.sh`, started detached; its own booking read by each line's first field (trap 36); /data checked before any run; the runs in order, with keep after each; the first run that is not IDENTICAL stops the day; the run folder's name read from the box (trap 37).
3. **On the desktop, after the copy back and its CHECKED line:** `compare`.

## 4. What the box keeps

| what | size | basis |
|---|---|---|
| the learner runs' records, 8 runs | 1,321,205,760 bytes | COMPUTED |
| the largest host-loaded run's, held until keep finds it IDENTICAL | 144,506,880 bytes | COMPUTED |
| traces, 48 runs at E3C's 15 MB a run | 720,000,000 bytes | ESTIMATE |
| the recordings, 4 x 433 | 227,113,696 bytes | COMPUTED |
| **the script's /data floor:** 5 GB + 5/4 of the above, the arithmetic held to the byte (`tests/test_e3w_cut.py`) | **8,016,032,920 bytes** | ESTIMATE |

Everything is copied back, checked by SHA-256 and removed from the box within the day (trap 25). The box's time is an ESTIMATE of about 20 minutes: E3C's 21 s a run, READ, times 48, plus keep.

## 5. The judge's lines

E2K's, renamed, in `compare`:
- `== E3W RUN <run>`: IDENTICAL, or the first differing record, with its field and values. This is E2K's `check_run`, called with E3W's `remake`, which makes a learn run again by EW's loop.
- For each learn run:
  - each learner operation's outcome and its bracket inside its window (E2C's `ops_lines`);
  - every register at the end (E2C's `registers_lines`);
  - **the order** (`order_lines`, E3W's own): the order's write made before the update's naming, and lrn_order and lrn_cap_order at the end the model's.
- **The order's window is [0, E], not EW's `with_order` window [0, the update's placement].** The update is placed at 0, and the host makes every operation after krn_start. What the model needs is that the order lands before the naming, and `order_lines` checks that (the lead's ruling, 2026-12-10).
- `== E3W PROBE <learner run>`: the set solved from the card's own score words over the probe's records, c to H - 1 (57,344 at a station), by E2F's `probe`, against the set the software part names for that run: the named set, or v1.0's, which the part holds to E3S's coefficients.
- `== E3W READS <station> <model>`: every read of each model, over its runs, is the statistics' read of the continuous held-out stretch (THE PREMISE): index, epoch, flags and score.
- `== E3W CONTROL s-changed` (the short form): one held-out sample in s-matched's piece moved by one, its hash made again. The first differing record is predicted by the statistics' filter on a unit impulse, before any run; the model's two runs are held to that prediction in `expect`, and the card's must show it, SEEN.
- `== E3W PART <station>`: the experiment's `evaluate`, its three models' entries handed the card's reads and each learner run's records 0 to H - 1 and first held-out trials the card's, against the software part key for key. The curve is software's alone.
- `== E3W JUDGE`: the experiment's judge on the card's parts, its output the software parts' byte for byte.
- `== E3W VERDICT <form>: PASS`, or FAIL. Anything above that fails leaves the part not run.

**On the stand-in** (`tests/test_e3w_card.py`, a small plan of the short form's colour: 32 training recordings of 2,048 frames, 8 in the gap, 80 held-out, L = 245,760; the statistics' floor of crossings lowered to 1 for that module, as E2K's and E2C's card tests do), every line is the model's, `== E3W VERDICT short: PASS`. Each control printed, in E3W's scratch copy with EW's and LRN-W's files laid over (MEASURED, 2026-12-10 07:33:03 to 07:34:52, one process; pytest's 8 tests in 107.6 s, the full form's layout test not run then, since `vectors/e3w/order.json` was not yet committed). On the merged tree, r10's `a59d222` with part 2, all 9 passed in 70.28 s, one process, and each control printed the same line (MEASURED, 2026-12-11 08:11:45 to 08:12:57):

| control | what is planted | what the judge printed |
|---|---|---|
| C10 | record 4,000 of s-matched's records.bin, its score + 1 | `== E3W RUN s-matched: NOT AS IT MUST BE: DIFFERENT: {"record": 4000, "field": "score", "card": 231789123, "model": 231789122}`; the part NOT RUN; `== E3W VERDICT short: FAIL` |
| C3 (c) | s-changed's records.bin replaced by s-matched's | `== E3W CONTROL s-changed: NOT SEEN: the card's two runs differ first at None, not at record 100018, score` |
| the order late | report.json's order op's `next_index_after` set past the update's `next_index_before` | `s-w-learner the order: NOT the model's: the order's write is not made before the update's naming: [...]` |
| lrn_order wrong | report.json's lrn_order at the end set to 1 | `s-w-learner the order: NOT the model's: lrn_order 1 where the model has 2` |
| a fabric that does not whiten | s-w-learner run again on a stand-in whose learner takes the order's write and keeps order 0 | run_case 0, keep 1; `== E3W RUN s-w-learner: NOT AS IT MUST BE: DIFFERENT: {"record": 73728, "field": "score", "card": 480561530, "model": 245399112}`; `lrn_order 0 where the model has 2`; `== E3W PROBE s-w-learner: records 73728 to 81919: NOT the model's set: taps [0, ..., 63] differ; exact True` |
| a named read moved | the card's top free named read moved down by 10^12 in the part | `== E3W PART small: NOT the software's: it differs at /comparisons/named_vs_matched/judge/catch_margin, .../cost, ...` |

The small plan's part, which nothing judges beyond being the card's: found of 640, and its curve and the orders beyond the bound printed in the test's log. Its judge says NOT AS STATED by name, `CASE_SET: there is no station 'small'`, the same on both sides.

The whole short form on the stand-in (`python hw/e3w/e3w.py short <folder>`, 2,637,824 frames a learn run) is not in the gate. In E3W's scratch copy, with EW's files of 42e63b9 laid over before they were merged, it printed `== E3W VERDICT short: PASS` and took 13 min 31 s, one process (MEASURED, 2026-12-10 07:18:15 to 07:31:46, beside two gate runs of ours). On the merged tree, `0bb3c09` (a59d222 with part 2, EW's code merged), it printed the same lines and took 7 min 43 s, beside one gate run of ours (MEASURED, 2026-12-11 08:19:45 to 08:27:28). Its lines, the same on both:
- every run IDENTICAL; each learner's three operations taken, the model's, each inside its window, the order's and the update's brackets [37, 37] in [0, 524288] and the commit's [525585, 525585] in [524544, 532480];
- registers 20 of 20 the model's; the order 2 and 0, lrn_cap_order 2;
- each probe rank 64 and exact over records 532,480 to 540,671, the set the software part names;
- 32,768 reads of each model, each the continuous stream's;
- s-changed SEEN at record 100,018 as predicted;
- the part on the card's reads the software part's key for key, found of 8,192: the matched filter 4,229, v1.0 4,297, the named model 7,387;
- the judge's 28 lines byte for byte. Its own verdict on the short form alone is NOT HELD, by name: the reported readings need every station.

## 6. What waits, and for what

- **W3, the update's length in the fabric: settled by the definition** (the lead, 06:40). An update named at u is finished at u + `update_frames`, 256 frames (`spec/undertone.toml`, [learn]; `docs/rtl/learn.md`, section 2.4), at every order; until then a commit is refused UPDATE_UNFINISHED. c = E + 8,192 is far past it. Meeting that inside T1's spare is RTL-W's requirement, and RTL-W's measured clocks are its evidence when they come.
- **W7, the stand-in that whitens, and EW's host call for the order: settled.** These are EW's `OrderReplayCard` and `run_with` (`hw/ew/order.py`) and EW's host lines: `lrn_set_order`, `lrn_open`'s `order_max`, and run_case's "order" and `--order-max` (`docs/host/ew.md`). They are imported, not edited, and merged through r10.
- **W8, the image:** v1.1's s16x1, and its clock, read from the image. RTL-W is merged into r10, and its s16x1 image, `img-v11a` of d12f8e5, was built on 2026-12-10. It has not been on the card.
  *Restated by the lead at round 10's close:* it has: `img-v11a` ran v1.1's card day on 2026-12-15, E3W's full form among it as D11, at DATA_CLK 100 MHz (H8).

## 7. Limits

1. **What the cut cannot see:** whether a record is the model's (that is the comparison's); the samples the card reads, which never come back; whether the fabric meets the definition's 256 frames for an update (W3: RTL-W's measurement, and the card's own operation lines).
2. **The sizes of traces are an ESTIMATE,** E3C's figure for its pieces.
3. **On the card, bit identity only:** the readings are the software's, read again.
4. **The full form's own lines have not run anywhere.** Its layouts and its 48 runs are read from the cut in the gate, but nothing has made its cases, its expectations or its judge on the stand-in. That covers the load runs of a case made in one pass, their records removed once IDENTICAL, and its part's curve on E3S's 128 training blocks with each station's spans. Those lines read held-out recordings, and the stand-in's form of them would need a station of its own. The short form runs the rest of the code: the learn runs, the probe, the reads, the part and the judge. The first full-form run of `expect` is the lead's desktop step, before the card day. Its `compare` runs after the copy back, and the box keeps every file it reads, reads.bin, head.bin and the learn runs' records.bin, so a fault found there can be fixed and the judge run again without the card.
   *Restated by the lead at round 10's close:* **the full form's own lines have run.** Its cases and expectations were made on the desktop at 4f2a80f on 2026-12-14, in the lead's `make_cases_v11.sh`, 13:57:23 to 16:13:48, 102 of 102 jobs passed for the whole day. Its 48 runs went on the card on 2026-12-15, and its `compare` judged the copy back PASS, its judge's output the software's byte for byte (H8). No fault had to be fixed. The full form's lines are still not run on the stand-in.

## 8. Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| H1 | the learner's piece is 7,864,320 frames and every piece fits one segment beside its replay | COMPUTED | `tests/test_e3w_cut.py` | a run of the cut that refuses PIECE_LENGTH |
| H2 | one segment holds 7,894,923 frames beside a replay under s16x1 | READ | `hw/e3c/cut.py`, `most_frames` | another figure from that function |
| H3 | the box needs 8,016,032,920 bytes free on /data for the day: the traces an ESTIMATE, the arithmetic held to the byte | ESTIMATE | `hw/e3w/cut.py`, `sizes`; `tests/test_e3w_cut.py` | the box's own `df` across the day |
| H4 | the box's time is about 20 minutes for 48 runs | ESTIMATE | E3C's 21 s a run (`docs/host/e3c.md`) | the day's own log |
| H5 | 48 runs, self-contained, the order-0 learner run among them | DECISION | the lead's ruling of 2026-12-10 06:14 (A5) | another ruling |
| H6 | the short form on the stand-in is every line the model's; it took 13 min 31 s beside two gates, and 7 min 43 s beside one | MEASURED | `python hw/e3w/e3w.py short <folder>`: 2026-12-10 07:18:15 to 07:31:46, before EW's code was merged; 2026-12-11 08:19:45 to 08:27:28, on `0bb3c09`, the merged tree | a run of it on a later tree that does not PASS |
| H7 | `tests/test_e3w_card.py` takes 1 to 2 minutes, one process | MEASURED | 107.6 s for 8 of its 9 tests, 2026-12-10 07:33; all 9 in 70.28 s on `a59d222` with part 2, 2026-12-11 08:11:45 to 08:12:57 | the gate's own log |
| H8 | *The lead's, round 10's close.* The full form on the card, 2026-12-15, on `img-v11a` (d12f8e5, s16x1, DATA_CLK 100 MHz): the box's day 09:32:14 to 09:49:58, 17 min 44 s, against H4's ESTIMATE of about 20 minutes; 48 runs IDENTICAL, 0 DIFFERENT; 8 probes rank 64, the set the software part names at all 64 taps; each station's part the software part's, key for key; the judge 11:02:12 to 11:17:27, its output the software's byte for byte, 115 lines, `== E3W VERDICT full: PASS`. The cases and expectations were made at 4f2a80f by `make_cases_v11.sh`, 2026-12-14 13:57:23 to 16:13:48, 102 of 102 passed | READ | the round's ledger, `lead.md`, 2026-12-14 16:15, 2026-12-15 09:52 and 11:18; [CARD-v11.md](../studies/CARD-v11.md), D11 and RV14; [r10-records/e3w/](../studies/r10-records/e3w/) | the record with another line |
