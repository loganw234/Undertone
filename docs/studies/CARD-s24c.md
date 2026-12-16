# s24x3 on the card: the first card day of the three-channel, 24-bit profile

*Made again by the lead on 2026-12-15, round 10, on v1.1's s24x3 image img-v11b under the tree's definition, every run the model's ([CARD-v11.md](CARD-v11.md), D8). This page and its record, [s24c-card/](s24c-card/), made on img-s24a under v1.0's definition, are kept as they were. The record judged by the tree is round 10's.*

Round 10's S24C card day, the lead's, on 2026-12-11, 08:01:13 to 08:02:50 by the box's clock (CS1).

- **The image:** the first s24x3 image, `img-s24a`, round 10's plain full link `l-s24a` of cb17547, at DATA_CLK 100 MHz (CS2).
- **The host:** the tree's, exported at cb17547 (CS3).
- **The experiment:** parcel S24C's of round 9, its cases, expectations and judge ([s24c.md](../host/s24c.md)), made at cb17547 under v1.0's definition, `7f0620d6...`.
- **The 12 runs:** first light's six (e0_1477, e0, e0_flip, e0_swap, hidden and hidden_swap), the replay's two (replay and replay_order), and LRN-C's four (flow, rich, moved and flow-again), in the order file's order. They ran on the U50 by `hw/s24c/box_s24c.sh`.
- **The judge:** the run folder was copied back to the desktop and checked there against the box's SHA256SUMS. It was judged there by `python -B hw/s24c/s24c.py judge <cases> <runs>`, in the worktree at cb17547, every record held to the reference model's run of the same case.

**Every run passed** (CS4): `== S24C CARD VERDICT: PASS`, with `== LRN-C CARD VERDICT: PASS` inside it.

**What it rests on: bit identity, and its authority is the model** (D0, section 2):
- **The image's identity and its 17 capability registers** are s24x3's build's: 24-bit samples and three channels. Every shape at a capability was taken, and every one past it refused by its name (`== S24C SHAPES: PASS`).
- **Every score record of the 12 runs is the model's,** by its SHA-256 and by blocks of 65,536 records: 22,691,968 records in all.
- **Both swaps were begun and taken where their cases ask:** e0_swap's shadow at next_index 8,558, its commit by 8,890; hidden_swap's at 8,942 and 9,707.
- **Both replays read back their 64 recordings,** each its own payload, the guard intact.
- **The two S24C controls were SEEN at the records the model predicts:**
  - e0_flip, a blob with one bit flipped, differs from e0's run first at record 35;
  - replay_order, the recordings in another order, differs from replay's first at record 1.
- **LRN-C's four runs:** each learner operation was taken as the model's, inside its window, and the learner's 20 registers at the end are the model's. flow again is flow, byte for byte. moved's control was SEEN at its commit, record 2,097,152.

**It is not evidence about sensitivity.** No sensitivity figure is read from these runs.

**What is new on the card** (each a bit-identity result):
- **The s24x3 profile itself:** three channels of 24-bit samples through the source, the injector, the core and the learner, at 100 MHz. Every earlier card day ran s16x1. Round 9's s24x3 try gave no image ([s24b.md](../rtl/s24b.md); [krnl.md](../rtl/krnl.md), K47 to K50). Its cases waited in the tree for one ([s24c.md](../host/s24c.md), S41).
- **W2 of round 9's plan,** "On the card under s24x3, every record of S24C's cases is the model's word for word", was BELIEVED. It was **not tested** in round 9, for want of an image ([R9 plan](../plans/R9-the-two-tries-and-the-records.md), W2 and the close). It is now MEASURED for this image and these 12 runs.

## What it is not

1. **Judged under v1.0's definition, not round 10's.** The cases and the judge were run in a worktree at cb17547, v1.0's definition `7f0620d6...`. r10's tree carries round 10's, `2f704b5f...`. So the tree's test of this record skips its judges' part by name, `S24C-CARD-STALE` (see "The record"), as the 14 earlier card records do.
2. **Not v1.1's images.** `img-v11a` and `img-v11b`, the learner that whitens, have not been on the card.
3. **Not the learner on replayed frames under s24x3.** The two replay runs' arguments have no `--learn`. The learner ran here on the source's noise only (LRN-C's cases). Under s16x1, the colour try did it on 2026-12-08 ([CARD-e2k.md](CARD-e2k.md), CK10).
4. **One card, one image, one clock.** That the card ran at the image's DATA_CLK, 100 MHz, is BELIEVED: the clock was read from the image, not on the card (CS2).
5. **The records are not committed.** 681 MB of records and traces came back. The gate holds them by their SHA-256 alone (CS6).

## How it was run

- **The word:** Logan's, "Yes, Friday 08:00", on 2026-12-10, to "Run S24C's card day on the s24x3 image Friday at 08:00?" (CS5).
- **The cases** were made on the desktop by the lead's `make_cases_s24c.sh`, in a worktree detached at cb17547, 05:59:51 to 06:14:11, every exit 0.
  - The order has 12 runs, as [s24c.md](../host/s24c.md)'s table says.
  - Its list, `box.sha256`, names 130 files. The box's prep read every file as that list says.
- **The box was prepared** at 06:28:13 to 06:28:24, inside another project's sensitive window on the desktop, by its holder's leave given through the Overseer desk:
  - the two tars' SHA-256 were the desktop's;
  - the host's C++ shim was built, and the C++ parse found;
  - the image and manifest were checked.
- **The start:** one ssh at 08:01:11 by the desktop's clock, after the TimeSheet read the U50's exclusive booking as ours. It was one `nohup setsid` line with nothing else in it (CLAUDE.md, traps 26 and 29).
  - The day ran 08:01:13 to 08:02:50 by the box's.
  - In order: the manifest's check and its control; the card's health; the 17 capabilities' shapes; the 12 runs; the card's health again.
- **The copy back:** 08:06:28 to 08:07:18, 681,406,122 bytes in 74 files and the day's log. Every file was the box's, 75 of 75, and the run folder's own SHA256SUMS passed, 69 of 69 (CS6).
- **The judge:** 08:07:39 to 08:07:42, exit 0. Its 45 lines are [the record](s24c-card/)'s `judge-output.txt`.
- **Afterwards:** the run folder and the working copies were removed from the box at 08:08:13, keeping the images. The bookings were released at 08:08:17.

## The record

The record is [s24c-card/](s24c-card/): 87 files, 129,522 bytes.
- **`cases/`:** the model's side. cases.json, the order, the cases' list, and each case's arguments, case and expectation, with the replay's list and LRN-C's scripts.
- **The judge's output and JSON.**
- **The box's SHA256SUMS of the run folder.**
- **The day's log, the shapes' log, and the manifest's check and control.**
- **Each run's** report, records hash and log.
- **`committed.sha256`:** every other file's hash.

**Left out,** held by hash only:
- every records.bin and trace.json;
- the six xbutil reports;
- the four planted manifests;
- the cases' blobs, schedules, tables and recordings;
- the model's expected records.

**`tests/test_s24c_card_record.py` holds it:**
- the files by their hashes;
- the cases by the list made before the card ran;
- the record against the printed output, reading no definition and no judge;
- the tree's judges' lines, skipped by name, `S24C-CARD-STALE`, while the tree's definition is not v1.0's;
- **two controls:**
  - one comment line of the definition changed makes that part skip by name;
  - under the record's own definition hash, that part runs and passes.

The lead planted 12 faults in scratch copies, with the record's hashes remade in step, and the test found all 12 (CS7).

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| CS1 | The card day ran 08:01:13 to 08:02:50 by the box's clock on 2026-12-11. In order: the manifest's check and control, the card's health, the shapes, the 12 runs in the order's order, and the health again; each run `PASS host.run_case` with every record | MEASURED | `s24c-card/day-l-s24a.log` | the log |
| CS2 | The image `img-s24a`: `l-s24a`, the full link of cb17547 under `--profile s24x3`, split floorplan, no strategy, 2026-12-10 05:32:50 to 09:00:34. 0 failed nets, WNS +0.023 ns, SHA-256 c7e4c9a9...86f0, DATA_CLK 100 MHz in its Scalable Clocks, KERNEL_CLK 500. On the day its manifest's check was OK and its control CONTROL-DETECTED. That the card ran at 100 MHz is BELIEVED | READ | the day's log; the round's ledger, `lead.md`, 2026-12-10 08:45 and 09:04 | `xclbinutil --info` of the image |
| CS3 | The host tree was exported at cb17547 (tar 18d26234...). On the box, Python 3.12.3, g++ 13.3.0, the shim `libundertone_xrt.so` 2217aa41...; the box's prep 06:28:13 to 06:28:24 | MEASURED | the day's log, its hash lines (the shim); the round's ledger, 2026-12-11 07:43 (the tar, Python, g++ and the prep's times) | the logs |
| CS4 | Every run IDENTICAL: e0_1477 16,384 records, e0, e0_flip, e0_swap, hidden and hidden_swap 131,072 each, replay and replay_order 1,048,640 each, flow 4,194,304, rich 7,340,032, moved 4,194,304, flow-again 4,194,304. The controls SEEN: e0_flip at record 35, replay_order at record 1, moved at 2,097,152. Both swaps as asked, both replays every check as the case's, the shapes PASS. `== LRN-C CARD VERDICT: PASS` and `== S24C CARD VERDICT: PASS`, the judge 08:07:39 to 08:07:42, exit 0 | MEASURED | `s24c-card/judge-output.txt`, `card-s24c.json`, `card-lrnc.json` | a judge's line |
| CS5 | Logan's "Yes, Friday 08:00", 2026-12-10. B1034 (u50, exclusive) and B1035 (box, shared), 08:00 to 10:00, released 08:08:17. The box's prep on another project's leave, given through the Overseer desk | READ | the session; the TimeSheet; the round's ledger, 2026-12-10 15:36 and 2026-12-11 07:43, 08:01 and 08:09 | the TimeSheet's log |
| CS6 | The run folder came back whole: 681,406,122 bytes, 74 files, each the box's (75 of 75 with the day's log), its own SHA256SUMS 69 of 69. Removed from the box at 08:08:13 | MEASURED | `sha256sum -c` on the desktop, 2026-12-11 08:07; the round's ledger, 08:09 | `sha256sum -c` again on the copies |
| CS7 | `tests/test_s24c_card_record.py`: 5 passed and 1 skipped by name, `S24C-CARD-STALE`. Of 12 faults planted in scratch copies with the hashes remade in step, 12 found. Nine are found by its record tests: a swap past its index, flow again's records made moved's, a control line dropped, the judge's JSON not identical, an order's hash changed, a report's profile s16x1, the card not HEALTHY after, a replay's guard broken, and LRN-C's control at another record. Three are found by its judges' test under the record's own hash: an operation's margin, a registers count, and the shapes' line. *Restated by the lead at round 10's close:* that was the test at `4f2a80f`. Since `14542ce` it has 7 tests: it judges round 10's record, [r10-records/s24c/](r10-records/s24c/), under the tree's definition and holds this page's record by its files' hashes, with nothing skipped ([CARD-v11.md](CARD-v11.md), D8) | MEASURED | the lead's `plant_s24c_record.py` and `plant_s24c_judges.py`, in the session's scratch, 2026-12-11; the close's first size, run `20261215-193501-14542ce`, 0 skipped | the test |
