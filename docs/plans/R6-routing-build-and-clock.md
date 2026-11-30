# Round 6: routing, the build, and the host - the draft plan

Drafted by the lead on 2026-11-27, after round 5's push, on Logan's word: "Lets draft a plan for round 6 based on improving routing more, ideally making building new bitstreams faster and less likely to cause issue on new additions, as well as trying to up the clock speed if we can". **This is the fifth draft.** The fourth was made on his word after reading the third: "Leave 100MHz as the goal clock for now, along with also including a plan to either optimize the python host side or move the work to the arc gpu present on the same machine as the U50 if it might be faster". Three verifier passes on Sonnet read the drafts, each listed near the end: VR6P the first, the narrow VR6N the second's changes, and the narrow VR6H the fourth's. The third draft's changes, which answered VR6N, and the fifth's, which answer VR6H, were read by no verifier. **Approved by Logan on 2026-11-27, at about 11:36, with every recommendation. His word, and the lead's reading of it, are at the end; where they differ from the text above, his word governs.**

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. An ESTIMATE or SURVEY figure drives no decision here until it is measured.

## What binds it

- **The design:** `docs/studies/D0-rough-design.md`, approved by Logan on 2026-11-21. Section 2 names the two authorities: the model for the fabric, and `stats/` for sensitivity.
- **His words**, in the ROADMAP's "Logan's words, as given":
  - the two words that open this draft;
  - and round 5's opening word, "the faster host and 200mhz goal can wait till later" (2026-11-25). His second word of today takes up the host from it, and keeps the clock at 100 MHz.
- **Each card result is bit identity on one card, in s16x1, at its image's own clock** (CLAUDE.md). A new image proves nothing on the card until a card day on it is the model's word for word. So does a new host.
- **Any change to the RTL or to the host is held to the model word for word.** Every bench, test and mutant passes, and any that must change is named and ruled first (tracks C and E).
- **Only the lead touches the box, the card and the box's GPU.** Every run of ten minutes or more is booked. The traps bind as written: 19 (a long run is detached), 20 (read the achieved clock from the image), 22 (a booking ends whether or not its run does), 24 (stop a run by its own session) and 25 (/data is tight).
- **The lead's reading of his words, in four parts:**
  - "improving routing more": a link that places with no congestion estimate above 16x16 and routes, without a floorplan that pins one block and leaves the rest free (trap 23);
  - "faster": less wall time from a change to an image, and less time lost on a link that was going to fail;
  - "less likely to cause issue on new additions": a check every new block passes before a link, a rule for any block that sits across the boundary between the two SLRs, and room left for the next block;
  - "the clock" and "the python host side": an image of the learner's kernel that closes at 100 MHz, the clock its card day was meant to have; and a host whose generations an hour are measured against round 4's 1,273, by the faster of a better parse on the box's CPU or the box's Arc GPU.
  - **"The work" is read as the host's work in each generation:** reading the records back, parsing and checking them, and scoring, 2.2 s of a generation's 2.8, with the device's open, start and close about 0.3 s more (L20). Two other readings are not taken. The detector's own work is the card's, and is what the round's image is for. The model's long runs on the desktop, which judge each card day (L28), are the authority, and a copy of them on a GPU could not judge anything (D0, section 2). Question 4 asks whether he meant either.

## What rounds 3 to 5 leave

The four links of round 5 are read from their saved logs. The lines this plan cites are gathered in the plan's round folder, `reports/links-r5-evidence.txt` (not in the tree). A script made it from the four log archives kept in round 5's folder.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| L1 | Round 3's third link (31aaec1: no learner, the pool in the LUTs) at 100 MHz. Placed, SLR0 held 48,230 CLBs (87.75%) and 733 DSP slices. **Its placer warned Place 46-14, and it routed anyway:** its router's first global iteration went from 253,006 nodes overlapping to 0. It met timing, WNS 0.122 ns; its worst path was the pool's write address, 99% of it route. v++ reported "Total elapsed time: 4h 23m 50s". Its post-placement estimate of congestion is not in this record | READ | `docs/rtl/krnl.md`, rows K26, K28, K31 and K32 | those rows |
| L2 | Round 3's sweep of the same commit. Asked for 150 MHz, it ran at 127.4 MHz, its worst path from the kernel's reset to the LUT pool's write enables, 96% route. Asked for 200, it ran at 108.2. That worst path ran from `u_core/shp_filters_reg[7]` to `u_core/hid_b_reg[688]`, from the shape's registers to the weight registers: 9.218 ns over 26 logic levels, 79% route. The lead BELIEVES it is the core's checks on register writes; "What lies behind each worst path is not known" | READ | `docs/rtl/krnl.md`, row K30 and the paragraph "Higher clocks did not close" | that row |
| L3 | Round 5's first link (f9477c5: the learner in, the pool in the LUTs, no floorplan). SLR0 held 93.27% of its CLBs. The placer warned Place 46-14. Its post-placement estimate of global congestion was 16x16 north, 32x32 south, and 64x64 east and west. The router reported level 6. The lead stopped it unrouted at 14:24:58 on 2026-11-26, 9 h 21 min after its start at 05:03:55 | READ | `docs/rtl/krnl.md`, rows K31 and K32; its impl `runme.log`, Place 30-612 | that log |
| L4 | The first fallback (9bf71d7: the learner pinned to SLR1). The placer moved the whole kernel there: SLR1 held 92.72% of its CLBs, SLR0 55.87%. No Place 46-14. Estimated global congestion was 16x16, 16x16, 8x8 and 16x16; the router reported level 5. It met 100 MHz with WNS 0.003 ns. The link took 6 h 03 min, 14:25:41 to 20:28:49 on 2026-11-26; Vivado's `place_design` took 1 h 23 min and `route_design` 2 h 56 min | READ | `docs/rtl/krnl.md` on branch `lead/krnl-l-split`, row K35; its build log, `runme.log` and routed timing summary | those files |
| L5 | e67967d (the pool in URAM, the same pin), the image the learner's card day used. Its kernel's synthesis: 70,607 LUTs, 48 URAM, 741 DSP slices. Routed: SLR0 44.66% of its CLBs, SLR1 36.13%, and 8,449 SLR crossings, against 9bf71d7's 4,516. No Place 46-14. Estimated global congestion was 16x16, 8x8, 8x8 and 16x16; the router gave no congestion level. Its clock was "Achieved Freq: 93.9 MHz", with WNS -0.649 ns at 10 ns and 10,494 of 283,488 endpoints failing. v++ also lowered the HBM clock to 382 MHz from 450, where it had WNS -0.394 ns and 2,793 endpoints failing. The link took 3 h 13 min, 22:04:36 on 2026-11-26 to 01:18:04; `place_design` took 37 min and `route_design` 1 h 10 min | READ | `docs/rtl/krnl.md` on branch `lead/krnl-l-nohook`, row K37; `docs/studies/CARD-learn.md`, CL8; round 5's ledger, `lead.md`, entry 01:26 of 2026-11-27; its build log and `runme.log` | those files |
| L6 | 5db05d9 (the pool in URAM, no floorplan). Placed: SLR0 held 56.46% of its CLBs, all 745 of the design's DSP slices and all 52 of its URAM; SLR1 held 19.74% of its CLBs and none of either. Place 46-14. Estimated global congestion was 64x64 in all four directions. The router reported level 6, its first window `INT_X9Y77` to `INT_X72Y140`. It failed: 31,380 signals unrouted and 44,414 node overlaps. The link ran 7 h 27 min, 01:32:32 to 08:59:05 on 2026-11-27. For 1 h 06 min 45 s of that the lead held it stopped, through the learner's card session and cft-fp256's weekend preflight, and resumed it on cft-fp256's word | READ | round 5's ledger, `lead.md`, entries 07:44, 08:51 and 09:00 of 2026-11-27; its `runme.log` | that log |
| L7 | **Of round 5's four links, the placer's own estimate of global congestion separated the two that did not finish routing from the two that did.** f9477c5 was stopped unrouted and 5db05d9 failed; each had 64x64 in at least two directions. Each link that routed had at most 16x16 in any direction. **Place 46-14 does not separate them on its own:** round 3's third link had it and routed (L1). f9477c5's placement ended at 08:03:25, 2:59:30 after its start, and the lead stopped it 6:21:33 later. 5db05d9's ended at 02:58:50, 1:26:18 after its start, and it failed 6:00:15 later. That includes the 1:06:45 it was held stopped, so it ran 4:53:30 | COMPUTED | L1, L3 to L6. The end of placement is v++'s line "Finished 4th of 6 tasks (FPGA logic placement)" in each `link_hw.log`. The start and end are each build log's first and last lines | the logs |
| L8 | Where a clean link's time goes. e67967d: linking the synthesised kernel to the platform took 44 min, optimisation 4, placement 46, routing 1 h 08, the bitstream 29. 9bf71d7: 49, 5, 1 h 28, 2 h 55 and 46 | MEASURED | v++'s "Finished ... of 6 tasks" lines in each `link_hw.log` | another link |
| L9 | In placement and routing, Vivado kept about two of the box's threads busy on average. CPU time over elapsed time was 2.0 and 2.4 for e67967d's placement and routing, and 1.8 and 2.0 for 9bf71d7's | COMPUTED | `place_design: Time` and `route_design: Time` in each impl `runme.log`: e67967d 1:13:13 over 0:36:43 and 2:50:47 over 1:10:13; 9bf71d7 2:31:42 over 1:23:18 and 5:49:44 over 2:56:16 | arithmetic |
| L10 | In each of the four links, the box's available memory fell by 21.9 to 24.1 GB within its first 17 minutes. In the two that routed, from the end of the link step to the end of routing, it stayed 11.2 to 15.7 GB below where it started (e67967d) and 12.0 to 20.8 GB below (9bf71d7). The box has 36 threads and 46 GB | MEASURED | the lead's memory log of each link, a sample a minute. It reads the whole box's available memory, other users' included. The falls are worked from those logs by a script, in the plan's round folder, `reports/links-r5-evidence.txt`. `nproc` and the total memory on the box, 2026-11-27 09:16, are in `reports/box-listing-2026-11-27.txt` | the next link's log |
| L11 | **e67967d's worst path crosses between the SLRs three times in one clock.** It starts at the core's DSP `u_core/ctl.wcode10`, in SLR1, and goes to the core's configuration-word decode in SLR0. From there it runs to cells under `u_learn` (`coef_a[70][17]_i_*`) in SLR1. It ends back in SLR0, at the enable of `u_core/coef_b_reg[367][10]`. It is 10.157 ns over 20 logic levels, 71.8% of it route. The report lists one worst path a clock; how many of the 10,494 failing endpoints cross is not read | READ | its `hw_bb_locked_timing_summary_routed.rpt`, the first path, its "SLR Crossing" lines and cell names | that report |
| L12 | The learner's ports to the rest of the kernel under s16x1 are 505 bits besides its clock: 425 in, 79 out and its reset | READ | `docs/rtl/krnl.md`, row K33 | the port list |
| L13 | The learner out of context, under s16x1: 19,070 LUTs, 26,571 registers, 12 DSP slices, 5,192 F7 and 2,498 F8 muxes, WNS +5.747 ns at 10 ns. Under s24x3: 74,618 LUTs and 87,896 registers | READ | `docs/studies/SYN-learn.md`, SL1 and SL10 | those rows |
| L14 | No image of s24x3 has been linked. Every card result so far is s16x1 | READ | CLAUDE.md, the authority section | the build's records |
| L15 | v++ 2022.2 on the box offers these options. `--to_step` reads "The link will terminate after completing the named step". `--linkhook.do_first` and `--linkhook.do_last` each take a step and a Tcl script. `--vivado.impl.strategies` takes a comma-separated list, or ALL. It also has `--vivado.impl.jobs` and `--vivado.synth.jobs`. `--reuse_impl` reads "Import an external implemented DCP and only run the XCLBIN packaging". The steps listing also names `--from_step` | READ | `v++ --help` and `v++ --linkhook.list_steps` on the box, 2026-11-26 12:22 and 2026-11-27 09:17, kept in the plan's round folder, `reports/vpp-help-2026-11-27.txt` and `reports/linkhook-2026-11-27.txt` | v++'s help |
| L16 | Vivado 2022.2's implementation strategies include Congestion_SSI_SpreadLogic_high and _low, Performance_BalanceSLRs, Performance_BalanceSLLs, Performance_SpreadSLLs, Performance_HighUtilSLRs, Performance_ExtraTimingOpt, Performance_NetDelay_high, Performance_Explore, Flow_RuntimeOptimized and Flow_Quick | READ | the box's `strategies/VDI2022.psg` under Vivado 2022.2, 2026-11-27, kept in the plan's round folder | that file |
| L17 | The build today passes one hook, `--linkhook.do_first` on the placement step. It sources `hw/floorplan_learn.tcl`, which puts the learner in SLR1 and names nothing else | READ | `hw/build.sh`, line 46; `hw/floorplan_learn.tcl` | those files |
| L18 | A floorplan pins what it names and nothing else, and a parent cell reports no pblock once its child has one | READ | CLAUDE.md, trap 23 | that trap |
| L19 | The routed checkpoints of 9bf71d7 (394,586,327 bytes) and e67967d (243,176,704 bytes) are on the box, under `/data/undertone-r5`. The build folders of 5db05d9 and f9477c5 were removed after their logs were copied back, so neither failed placement is on the box. /data had 15 GB free at 09:00. Round 3's build folders, named for 31aaec1, 3fa9b2b and 955284c, and its sweep's folder are on the box too. Whether each still holds its implementation log is not read | MEASURED | the lead's listing on the box, 2026-11-27 09:16, kept in the plan's round folder; round 5's ledger, `lead.md`, entries 14:29 of 2026-11-26 (f9477c5's folder removed) and 09:00 of 2026-11-27 (5db05d9's) | `ls` and `df` on the box |
| L20 | On the card, a generation is bound by the host. Of a generation, the records' read and parse in Python is 2,232 ms (79%) and the card's run 256 ms (9%). The rest, 338 ms, is the device's open (208 ms, with the image's load), start (94: the buffer allocated and filled, and the run started), close (23) and score (13). A generation runs 1,280,128 frames. The mean of round 4's ten timed generations was 2,828 ms, 1,273 an hour, each opening the device | READ | `docs/studies/CARD-e0.md`, CE12 and "The timed runs" | a timed generation |
| L21 | The box is shared this weekend. DEBRIS-M's B0321 runs from Friday 15:00 to Monday 07:30: its weekend run, 24 hours a day, one of its tracks on 18 workers, then its audit. cft-fp256's S004 runs from Friday 18:00 to Monday 07:45. Both are shared bookings. The card is held by cft-fp256's S002, sensitive, from Friday 18:00 to Monday 07:45, and S001 from Monday 18:00 to Tuesday 07:45 | READ | `timesheet.py list --days 4` for box and u50, 2026-11-27 09:18; B0321's whole line read again before 09:45 | the TimeSheet |
| L22 | The core's latency is eleven clocks, from a frame taken to its record out. The bench `latency_is_eleven_clocks` asserts exactly that, and the mutant `one-stage-longer` fails it. The chain's last record comes 63 clocks after the source's last frame, against the kernel's drain of 128 | READ | `docs/rtl/core.md`, C3 and its mutants table; `docs/rtl/krnl.md`, K13 | those rows |
| L23 | Round 3's first two links failed in placement, before the third closed with one attribute on the core's delay line | READ | `docs/ROADMAP.md`, round 3 under "Where the project stands" | round 3's ledger |
| L24 | **Of the records' 2,232 ms, the fetch from the card is 53 ms; the rest is the parse.** `records` yields a `Fetch` to the backend, then parses in Python, so one code serves the simulated backend and XRT, and hands back a list of dicts. Its `parse_slot` unpacks one 32-byte slot at a time with `struct`. It checks first that the slot's 11 bytes past the record are zero (RECORD_SLOT), then that no reserved flag is set (RESERVED_BITS), and builds a dict a record. Slots are taken in order, so the first bad slot is the one refused. On the desktop it took 1.70 to 2.10 us a slot and held 252 bytes a record | READ | `docs/studies/CARD-e0.md`, "The timed runs"; `host/library.py`, `parse_slot` and `records`; `docs/host/e0c.md`, X13 | a timed parse |
| L25 | **The box runs the host under Python 3.12.3 with the standard library alone.** The tests of E0C, E1C and LRN-C hold that nothing the box runs imports numpy or needs more than the standard library. **The library itself is held tighter:** `tests/test_host_independence.py` forbids numpy in `host/`, allows `ctypes` only in `host/backend_xrt.py`, holds every file to Python 3.10's grammar, and allows only nine standard modules (argparse, collections, ctypes, hashlib, json, os, struct, sys, time). The host's C++ shim, `host/xrt_shim.cpp`, is compiled on the box by whoever runs it, and reached through `ctypes` in the XRT backend | READ | `docs/host/e0c.md`, "The box" and its test list; `docs/host/e1c.md`; `docs/host/lrn-c.md`; `tests/test_host_independence.py`, its docstring, `STANDARD_310`, `ONLY_IN` and `NEVER`; `docs/host/host.md`, section 7 | those tests |
| L26 | **The box holds an Intel Arc A750,** booked on the TimeSheet as `arc-a750`, with `box` booked beside it because its runs load the box's CPUs. On 2026-11-11 cft-fp256 ran OpenCL 3.0 on it through Intel's NEO runtime 23.43. Its fp256 kernel ran at 5.18e7 a second alone and 2.69e7 end to end | READ | `timesheet.py resources`; `<repos>/cft-fp256/docs/studies/GPU-D-opencl.md`, the note of 2026-11-11 | that study; a run of ours |
| L27 | A run's saved `records.bin` holds each record's first 21 bytes, the slot without its padding, so a slot is that and 11 zero bytes. The learner's card day's four runs are on the desktop in round 5's folder: `records.bin` of 88,080,384 bytes for each of flow, flow-again and moved, which is 4,194,304 records, and 154,140,672 for rich, 7,340,032 records | MEASURED | `host/run_case.py`, line 354; the files' sizes under round 5's `card-l/runs/run-080028`, 2026-11-27 10:30, over 21 bytes a record | those files |
| L28 | The E-stages' card days are judged on the desktop against the model's own run, which went at 19 to 21 us a frame | READ | `docs/host/e0c.md`, X16 | a rerun |

## What the evidence says

The lead's reading, BELIEVED, of L1 to L11 and L20 to L28:
- **The congestion is local, not the SLR's total.** Round 3's image routed with SLR0 at 87.75% (L1). 5db05d9 failed with SLR0 at 56.46% (L6). The difference is what sits in the dense region: the learner's muxes (L13), every DSP slice and URAM, and the core beside them. Neither failed placement is on the box any more (L19). So track A places 5db05d9 again to see which cells fill its windows.
- **A link that will not route may say so at placement** (L7), 1.5 to 3 h in, against the 7 to 9 h it took to fail or to be stopped. The placer's estimate of global congestion is the signal in round 5's four links. Its warning Place 46-14 is not enough alone (L1). Four links is a small sample. Track A reads the logs of every older link still on the box before any rule is fixed. Nothing in the build reads the estimate today.
- **One worst path crosses between the SLRs in the middle of a clock** (L11), through the core's checks on register writes and cells of the learner. Round 3's 200 MHz path (L2), in a design with no learner, is BELIEVED to pass through the same checks. Round 5 read the doubling of crossings, from 4,516 to 8,449 (L5), as the cost of the clock, BELIEVED and not traced. To close at 100 MHz, 0.649 ns must come off (T1). Track A counts how many failing paths cross before track C is ruled.
- **Routing ran longer where congestion was higher:** 9bf71d7's `route_design` ran 2 h 56 min at level 5, and e67967d's 1 h 10 min with no level reported (L4, L5). But 9bf71d7 also held SLR1 at 92.72%, so congestion and fill are not separated in these two links.
- **The host's time is the parse, and the parse is Python's objects, not the bytes** (L20, L24). 41 MB is a small amount to read at a CPU's speed. What costs 1.7 us a slot is a struct call, a dict and two checks made one slot at a time. A GPU can only speed up what is left after the records have been copied to it and back (T10). So the CPU's own routes come first, and the Arc is tried only if they leave enough for it to win.

## What round 6 could be

**A. Measure first.** The lead's, on the box at nice 19, booked:
- **The two routed checkpoints of L19, opened read-only in Vivado, in batch:**
  - the congestion and complexity reports of `report_design_analysis`;
  - the utilisation by hierarchy and by SLR;
  - every path failing at 10 ns and every path with less than 0.5 ns of slack, grouped by the cells they pass, and how many of them cross between the SLRs.
- **Every older link's placement record:** the Place 30-612 table, Place 46-14 and the router's level from each implementation log still on the box (L19, L23). Round 3's five links (three at 100 MHz and the sweep's two) would make nine links with round 5's four.
- **5db05d9 placed again and stopped there,** by v++'s own `--to_step` (L15), its placed checkpoint kept and opened, for the cells in its congested windows. This is about 1.5 h (L7), and it is the first test of a placement-only run. Two things are BELIEVED and not yet shown: that `--to_step` leaves the placed checkpoint on disk, and that the same tree, tools and options place as before. The new placement's estimate is set against L6's before its cells are read as the old one's.

The result is a study, `docs/studies/BUILD-r5-links.md`, holding L1 to L11, the older links' records and the path lists. *Shows:* which cells fill the congested windows, which paths keep the kernel from 100 MHz, and whether a congestion rule holds across every link there is. *Does not show:* how any change of C's or D's will place.

**B. A build that reports and refuses early.** A parcel, BLD, in `hw/` (not `hw/e0c/`), `tests/` and `docs/rtl/README.md`:
- **A judge after placement.** It reads the placer's lines from the impl log, the moment placement ends.
  - It refuses the link by name, `PLACE-CONGESTED`, on a global estimate at or above a threshold fitted in A on every link read. Round 5's four links put the threshold at 64x64 in at least two directions.
  - Place 46-14 is written in the manifest. It is not a refusal on its own (L1).
  - It refuses `PLACE-UNREAD` when it finds no estimate to read, rather than letting the link go on.
  - A refusal stops the build's own session (trap 24) and is written into the manifest. A flag lets the lead run a link past it, for the record.
- **A placement-only mode** through v++'s `--to_step` (L15), keeping the placed checkpoint. A trial then costs about 1.5 to 3 h, not a link (L7). BLD's design finds out whether `--from_step` can carry a trial that passes on into routing without starting again. If it can, the trial's synthesis and placement are not paid twice.
- **A guard on the box's memory.** The watcher pauses our own link, by `kill -STOP` of its own session, if the box's available memory falls below a floor the lead rules, and tells the lead (L10, L21).
- **The manifest records more:** the floorplan script's SHA-256, the strategy, every clock asked for and achieved (DATA_CLK and the HBM clock, trap 20), the judge's verdict, and a reference checkpoint if one was used.
- **Options:** a strategy, passed as `--vivado.impl.strategies` (L15, L16); two strategies of one synthesis as two implementation runs; a reference checkpoint for incremental implementation, if v++ lets one through (BELIEVED, not tried here).
- **An out-of-context check for a new block:** one command that synthesises a named module alone at a named clock and profile, and prints its utilisation and WNS, as SYN-learn did by hand (L13).
- **The rule for additions, in `docs/rtl/README.md`:**
  - a new block passes the out-of-context check before a link;
  - a block that sits across the boundary between the SLRs has registers on its ports there;
  - a new floorplan names every block it moves (trap 23).
- **Tests in the first size of the gate,** with no box. The judge is pure Python, held against excerpts of the links' own logs, committed as fixtures.
  - It must refuse f9477c5 and 5db05d9, and pass 9bf71d7 and e67967d.
  - It must pass every older link A finds that routed, 31aaec1 among them if its log is there.
  - Its controls plant two directions at 64x64, a Place 46-14 line alone (which must pass), and a log with no estimate.
  - The fixtures are lines of our own runs' logs and carry no text of any guide.

*Shows:* the two failing links of round 5 would have stopped sooner (T2): f9477c5 by 6 h 22 min, and 5db05d9 by 6 h 00 min by the clock, 4 h 54 min of it running. And an addition can be tried for the price of a placement. *Does not show:* that the rule holds for links unlike those it was fitted on.

**C. The RTL that closes 100 MHz.** A parcel, RTL-T, in `rtl/`. It is held to the model word for word:
- **The boundary between the learner and the core is registered both ways** (L12), so that a crossing between SLRs runs from a register to a register: L11's path;
- **The core's checks on register writes are pipelined,** from `ctl.wcode` to the coefficient enables. L11's 20 levels run through them, and L2's 26 are BELIEVED to;
- **anything else A's list names** as failing at 10 ns.

**The rule.** No record, refusal, count, or index of a refusal may change:
- **A register off the score path** (the learner's boundary, the checks on writes) leaves the core's latency at eleven clocks (L22), and every bench and mutant passes unchanged. Its design states, for each register added, what it could move: when a write lands, when the learner's set lands, when a commit at `commit_at` lands. A bench holds each of those.
- **A register on the score path** changes the latency. The bench `latency_is_eleven_clocks` and the mutant `one-stage-longer` then change with it. The parcel's design names the new latency and the lead rules on it before it is built. The latency must stay inside the kernel's drain of 128 clocks, which the chain's 63 leave 65 clocks of room in (L22). At 100 MHz none is expected to be needed (question 3).
- **A change that would alter a record or a refusal is a change to the definition.** The lead rules on it before it is built, and the records of E1, E2 and E0C's premise then go stale (trap 18).

New mutants plant the faults a register could bring: an enable one clock late, a write dropped in the clock of a commit, a register that holds its stale value.

**D. The floorplan, chosen by measurement, and the round's image.** After C, three placement-only trials (B's mode) of C's netlist, one at a time:
- the pin of L17, which on the old netlist gave e67967d's placement;
- the split of `lead/krnl-l-split` (70e3956: the compute unit in SLR0, the learner in SLR1), which, with C's registers, crosses only at registers;
- no floorplan, with Congestion_SSI_SpreadLogic_high or Performance_BalanceSLRs (L16).

**The choice** is the trial whose global estimate is lowest, with no direction above 16x16. Its estimated WNS is recorded and breaks a tie, but chooses nothing alone. In round 5's links, the estimate at placement was +0.035 ns for 9bf71d7, which routed, and for 5db05d9, which did not (`links-r5-evidence.txt`).

Then one full link of the choice at 100 MHz. **The image closes when v++ lowers no clock it was asked for:** DATA_CLK achieved at 100 MHz, read from the image (trap 20). The HBM clock is recorded as achieved, and its lowering reported; it is not a target here (T8). That image is the round's, and its routed checkpoint the reference for an incremental trial: a small change linked from it, timed against e67967d's 3 h 13 min. No link above 100 MHz is made in this round, on his word.

**E. The host.** A parcel, HOSTP, in `host/`, `hw/e0c/`, `docs/host/` and `tests/`. It is held to the library's own parse word for word, and on the card to the model:
- **Measure first, on the desktop, with no card.** The learner's card day's saved records, made back into slots (L27), are parsed by each route, all 1,280,128 slots of a generation's size, timed. Every route's records must equal `parse_slot`'s, field for field.
- **Each route must refuse as `parse_slot` does:** the first bad slot in order, and within a slot RECORD_SLOT before RESERVED_BITS (L24). A route that checks in bulk must still name that slot. Its controls plant:
  - an unwritten slot;
  - a reserved flag;
  - both in one slot;
  - a reserved flag in an earlier slot and an unwritten slot in a later one.
- **The routes:**
  - the library's own `parse_slot`, as today (L24);
  - the standard library in bulk: `struct.iter_unpack` over the whole buffer, with the padding and flag checks made over the buffer, not slot by slot;
  - the same over chunks in several processes, through `multiprocessing`. The box has 36 threads; the library's list of modules would gain one (L25);
  - a parse in C++ beside the shim, compiled where it runs and reached through `ctypes` in the XRT backend, the one file allowed it (L25). It hands back the fields as packed arrays;
  - numpy, only if question 5 allows it. The library's rule forbids it today (L25).
- **Where a faster parse sits.** `records` keeps its present answer, a list of dicts, and its refusals. The faster routes answer a new call, which hands back the fields packed, and which E0C's timed run and its score use. A route in the XRT backend needs a path in Python beside it that gives the same answer on the fake backend, so that the library stays one code and its tests run in the first size (`docs/host/host.md`, sections 2 and 8). The design says how `records` is built on the new call, or beside it.
- **The rest of a generation.** Each is measured the same way, and kept only where the library's refusals stay as `docs/host/host.md` sections 3 and 5 and `tests/test_host_library.py` hold them:
  - the device kept open from one generation to the next, against 208 ms of open and 23 of close each time (L20);
  - the buffer allocated once and filled again, against 94 ms of start;
  - the score's reads of each trial made from the packed fields.
- **Which CPU decides.** The desktop's timings choose the routes worth taking to the box. The box's own timing of the best of them decides the next step: a short run in `hw/e0c/`'s way, booked if ten minutes or more, with cft-fp256's lead told.
- **The Arc A750, only if it might be faster** (question 4). The bar is the lead's DECISION, put to him: if the box's best CPU route still takes more than 50 ms of a generation, the Arc gets one trial.
  - The trial copies the slots to the GPU, parses and checks them there through OpenCL, and copies the fields back. It is timed end to end on the box, its records equal to `parse_slot`'s word for word, with the same refusals.
  - The program is built once, outside the timing: cft-fp256 measured 2.2 s cold and 1.3 ms cached (L26).
  - The trial is in C through `libOpenCL`, as cft-fp256's harness was (L26), so that the box's Python gains nothing. Whether the box still has Intel's OpenCL runtime is read first; that it does is BELIEVED, from cft-fp256's run of 2026-11-11.
  - It is booked `arc-a750` and `box`.
  - That the Arc will not beat the CPU's best is BELIEVED, on T10's estimate: a parse reads each byte once, and the copies to the GPU and back cost about as much as a good CPU parse.
- **The chosen route goes into the library,** and E0C's timed run takes it. Its tests run in the first size, on the fake backend, as the library's do (`docs/host/host.md`, section 8).

*Shows:* how fast a generation's host work can go on each route, by measurement. On the card in F1, it shows generations an hour against round 4's 1,273, both with the device opened each generation as round 4's were, and with it kept open. *Does not show:* anything about the model's own runs on the desktop, which judge each card day (L28).

**F. Two card days.** E's host does not wait for D's image:
- **F1, the host, on the image the card already has:** e67967d's, at 93.9 MHz. It runs as soon as E is merged and the card is booked, Monday at the earliest (L21). E0's ten timed generations through E's host, each the model's word for word, timed both ways (E's *Shows*).
- **F2, the round's image, at 100 MHz, with E's host:** LRN-C's four runs and E0's ten timed generations, each the model's word for word. It waits for D's image. If D's link does not close, F2 is not made, and F1 stands alone.

*Shows:* bit identity through the new host, and on the new image; and the host's speed on the card. Nothing about sensitivity.

**Not in this round:**
- a clock above 100 MHz, on his word ("Leave 100MHz as the goal clock for now");
- an image of s24x3 (L14). Its learner is about four times the LUTs of s16x1's (L13), and the build has no profile switch (BELIEVED: `hw/build.sh` names no profile). It is the largest known next addition. B's placement-only mode is the way to try it when its round comes;
- the model's own runs (L28), and the detector's work, on the Arc or anywhere but the card (the reading of "the work" above);
- stage E2 on the card;
- the provenance gate.

**Recommended: A, B, C and E in parallel, then D and F1, then F2.**
- A is the lead's, on the box. E measures on the desktop first. It needs the box in wave 2 for a short timing of its best CPU route, and for the Arc's trial if one is made; it needs the card in F1.
- B's files are `hw/` outside `hw/e0c/`, `tests/` and `docs/rtl/README.md`. C's are `rtl/`, `rtl/tb/benches.toml`, `docs/rtl/` and `tests/`. E's are `host/`, `hw/e0c/`, `docs/host/` and `tests/`. They meet in `tests/gates.toml`, merged by trap 15's rule; in `docs/rtl/`, where B writes only `README.md`'s rule and C only its own pages; and in `tests/`, where each writes only its own files.
- C's design takes its first two items now. It takes A's path list into its design before the lead rules on it.
- B's judge is ruled only after A's reading of the older links has fixed its threshold.
- D needs B's placement mode and C's merge. F1 needs E's merge alone. F2 needs D's image and E's merge.

## The waves

| wave | what | whose | waits for |
|---|---|---|---|
| 0 | the round's branch `r6`, cut from `main`; the record of round 5's last two links onto it: K35 to K38 from the two lead branches, with K36 and K38 marked as decisions their links overtook, and a new row for 5db05d9's failure | the lead | approval |
| 1 | A on the box: the two checkpoints, the older links' logs, 5db05d9 placed again; BLD's, RTL-T's and HOSTP's designs, HOSTP's with its measurements on the desktop | the lead; parcels | wave 0; for the box, question 6 |
| 2 | BLD's build, its threshold fixed from A; RTL-T's build, A's path list in its ruled design; HOSTP's build, its route chosen from its measurements; the box's timing of the best CPU route, and the Arc's trial if question 4's bar calls for it | parcels; the lead on the box | A; each design ruled |
| 3 | D: three placement trials, then one link at 100 MHz; the incremental trial. F1: the host's card day on e67967d's image | the lead | D: BLD and RTL-T merged. F1: HOSTP merged; a card booking |
| 4 | F2: the round's image's card day | the lead | D's image; HOSTP merged; a card booking |
| 5 | the round's close: its verifier, the narrow passes, VALIDATION.md, the ROADMAP | the lead | wave 4, or wave 3 if D's link does not close |

## What the round is for

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| W1 | The build's judge refuses, by name, the saved placements of f9477c5 and 5db05d9. It passes those of 9bf71d7, e67967d and every older link A finds that routed, and catches each of its planted controls, in the first size of the gate | DECISION | track B | BLD's tests |
| W2 | A link the judge refuses stops at the end of its placement, 1.5 to 3 h after its start, not 7 to 9 h | BELIEVED | L7, on the links the threshold is fitted to | the round's links |
| W3 | An image of the learner's kernel closes at 100 MHz, as D defines closing, with no global estimate above 16x16 at its placement | BELIEVED | L5 and L11: e67967d's congestion was low, it missed 100 MHz by 0.649 ns, and its worst path crosses SLRs, which C and D remove | D's link |
| W4 | Each host route E measures gives `parse_slot`'s records field for field and its refusals at the same slots, with its time for a generation's 1,280,128 slots, in a study committed with its commands | DECISION | track E | HOSTP's measurements |
| W5 | On the card through E's host, E0's ten timed generations are each the model's word for word on e67967d's image (F1); and on D's image at 100 MHz, if it closes, so are LRN-C's four runs and E0's ten (F2) | BELIEVED | each card day so far | F1 and F2 |
| W6 | The time of an incremental link of a small change is measured against e67967d's 3 h 13 min. The plan sets no figure for it before that | DECISION | tracks B and D | that link |
| W7 | Every new block passes the out-of-context check before a link, with its row in its doc, and a block that crosses an SLR has registered ports there. `docs/rtl/README.md` says so | DECISION | track B | the next addition |
| W8 | Nothing earlier breaks. Both sizes of the gate pass. No definition change is made, so no record goes stale. The RTL and host changes are held word for word, and any bench, test or mutant that changed was ruled first | BELIEVED | each round so far; tracks C and E's rules | the gate |
| W9 | The study `docs/studies/BUILD-r5-links.md` records every link whose log the box still holds, with its placement estimate and outcome, the cells in 5db05d9's congested windows, and the paths that keep the kernel from 100 MHz | DECISION | track A | that study |
| W10 | The generations an hour through E's host on the card are measured in F1, by E0C's timed run, against round 4's 1,273: once with the device opened each generation, as round 4's were, and once with it kept open | DECISION | tracks E and F | F1's timed generations |

## Other figures

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| T1 | To close at 100 MHz, e67967d's worst path must lose at least 0.649 ns of its 10.157, about 6%; every other failing path less | COMPUTED | L5 and L11: WNS -0.649 ns at 10 ns; 0.649 / 10.157 | D's link |
| T2 | Refused at its placement, a failing link would have saved 6:21:33 (f9477c5) and 4:53:30 of running (5db05d9) | COMPUTED | L7 | the next failing link |
| T3 | Suppose each link takes what the box's available memory fell by in L10. Then two synthesis phases together take 44 to 48 GB of the box's 46. One link in synthesis beside one in implementation takes 33 to 45 GB, before any other user. Two implementation runs of one synthesis take about 22 to 42 GB | COMPUTED | L10: 2 x 21.9 to 24.1; 21.9 to 24.1 + 11.2 to 20.8; 2 x 11.2 to 20.8 | the next run's memory log |
| T4 | With today's host, a faster clock would shorten only the card's part of a generation: 256 ms of 2,826 ms at 100 MHz. That part is the kernel's own clocks: 1,280,128 frames at 20 clocks a frame is 256.0 ms at 100 MHz, as measured. At 125 MHz a generation would be about 51 ms (1.8%) shorter | COMPUTED | L20: 1,280,128 x 20 / 1e8 = 0.256 s; 256 x (1 - 100/125) = 51.2; 2,232 + 256 + 338 = 2,826 | a timed generation |
| T5 | The round's box time is about 10 to 19 h of runs, one at a time: A's reads and its placement of 5db05d9, about 2 to 3 h; three placement trials of 1.5 to 3 h; a link at 100 MHz of about 3 to 3.5 h; and an incremental trial of 1 to 3 h. The Arc's trial, if made, adds about an hour. At nice 19 beside other work each is longer: round 3's sweep took 5 h 36 min and 6 h 06 min at nice 19, against its third link's 4 h 24 min at nice 10 | ESTIMATE | L7 and L8; round 5's links of 3 h 13 min to 9 h 21 min; CLAUDE.md, trap 19. The sum: 2 to 3, + 3 x 1.5 to 3, + 3 to 3.5, + 1 to 3 | the round |
| T6 | The round takes three to five days by the clock, bounded by the box and its bookings. No card day is possible before Monday 2026-11-30 07:45 | ESTIMATE | T5; L21 | the round |
| T7 | A generation's records are 1,280,128 slots of 32 bytes, 41 MB, written in 256 ms: about 160 MB a second at 100 MHz | COMPUTED | L20; `docs/rtl/krnl.md`, K1 (a slot of 32 bytes); 1,280,128 x 32 / 0.256 | a card run's timing |
| T8 | A lowered HBM clock does not slow the card's run at 100 MHz, which stays bound by the kernel's clocks: e67967d's learner card day ran with the HBM clock at 382 MHz, every record the model's. Its runs' times against their clocks are not read here, and no capacity of the card's memory is read to set against T7 | BELIEVED | T4, T7; L5; `docs/studies/CARD-learn.md` | a timed generation on the new image |
| T9 | If E's host parses in tens of ms and keeps the device open and the buffer reused, a generation is about 370 to 440 ms: the card's run 256, the fetch 53, the parse and checks 20 to 50, start and score 40 to 80. That is about 8,000 to 10,000 generations an hour, against 1,273, and the card's run becomes 58 to 69% of a generation. Only then would a faster clock pay: 51 ms at 125 MHz is 12 to 14% of such a generation | ESTIMATE | L20, L24; the parts after E are not measured; 3,600,000 / 440 and / 370; 256 / 440 and / 370; 51.2 / 440 and / 370 | F1's timed generations |
| T10 | The Arc's trial must copy a generation's 41 MB of slots to the GPU, and its 27 MB of fields back, at most 21 bytes a record. Over PCIe 3.0 x16 at about 12 GB a second, that is about 3.4 ms in and 2.2 ms out, before OpenCL's own costs. So the Arc can win only if the CPU's best parse is well above about 6 ms | ESTIMATE | 1,280,128 x 32 and x 21 bytes, over 12 GB a second; the slot's link width and speed are not read on the box | the Arc's trial, if made |

## How the round is held

As round 5, with what it taught:
- **Parcels and verifiers named in every dispatch.** Round 5's were parcels on Opus and verifiers on Sonnet; question 7 asks again.
- **Each parcel designs first, and the lead rules before it builds.**
- **Every verifier works on a sealed clone with faults the lead planted,** in files the tip commit changes, and each fix goes back to the verifier that found it.
- **A link is started detached, and watched by its log and by its booking's end** (traps 19 and 22). It is booked to a pessimistic end, and extended before that end with the holder of the window around it told.
- **One run at a time on the box** unless question 6's answer says otherwise (T3). Each run folder is copied back, checked by SHA-256 and removed from the box within the day (trap 25).
- **The TimeSheet before every run,** bookings for runs of ten minutes or more, and cft-fp256's lead told before heavy desktop runs and any use of the box or its Arc. In a window another project holds, its lead is asked first, with our memory figures (L10).

## What this plan does not settle

- **Whether any congestion rule holds for links unlike those it was fitted on.** The judge's flag lets the lead run a refused link to its end, once, if a refusal looks wrong.
- **Whether `--from_step` carries a trial into routing, and whether v++ lets a reference checkpoint through for incremental implementation,** and what each saves. BLD's design finds out; W6 measures the second.
- **Whether 100 MHz closes.** D's link measures it.
- **How fast each host route is.** E measures it; T9 and T10 are estimates until then.
- **What s24x3's learner does to the floorplan.** No such image exists (L14).
- **Anything about sensitivity.** A card day on a new image or through a new host is bit identity and nothing more.

## The verifiers' passes, answered

**VR6P,** on Sonnet, read the first draft on a sealed clone in about four minutes by its own clock. It found four of the five faults the lead planted, and missed one in the waves table. Its other findings, each checked against its source and taken:
- **Round 3's third link met Place 46-14 and routed** (K32). The first draft's rule refused on that warning alone and would have refused an image that closed. L1 and L7 now say so. The judge refuses on the estimate alone, its threshold fitted in A on every link the box still has logs for.
- **The estimated WNS at placement separated nothing:** +0.035 ns for one link that routed and for one that failed. It now only breaks ties in D.
- **Track A could not name the cells in the congested windows,** since both congested placements are gone. A now places 5db05d9 again.
- **The clock's reading rested on one path,** and round 5 had labelled the crossings' cost BELIEVED, not traced. A now counts the failing paths that cross. L2's path is now named as K30 names it, not as the head's.
- **"Every bench and mutant passing unchanged" could not hold for a register on the score path:** `latency_is_eleven_clocks` asserts eleven. Track C's rule now parts registers off the score path from those on it (L22).
- **"Closes" ignored the HBM clock,** which v++ also lowered (L5). D now defines closing.
- **Smaller points:**
  - "5 to 6 h" is now the measured 4 h 54 min and 6 h 22 min;
  - f9477c5 is "stopped unrouted", not failed;
  - L6 gives why the link was held;
  - T4 shows why the card's run scales with the clock;
  - routing time and congestion are no longer called cause and effect;
  - question 1's option without RTL changes now says D's split then crosses without registers;
  - track A has a W row, W9;
  - the README rule is now B's;
  - DEBRIS-M's weekend run is named in L21 and question 6;
  - nice 19's longer links are in T5;
  - v++'s own `--to_step` replaces a placement mode built from scratch.

**VR6N,** the narrow pass on Sonnet, read the second draft's changes in about three minutes. It found both of the two faults the lead planted in them. It judged each of VR6P's findings answered, and HBM's partly. Its other findings, each checked and taken:
- **L10's second figure was wrong.** Worked again from the two memory logs, the fall from the link step's end to routing's end is 11.2 to 15.7 GB and 12.0 to 20.8 GB, not "about 13 to 21". T3 follows.
- **The reason the HBM clock is not a target had no source.** It is now T8, labelled BELIEVED.
- **The saving for 5db05d9 is 6 h 00 min by the clock and 4 h 54 min running.** Track B's sentence now says both.
- **The re-placement of 5db05d9 rests on two BELIEVED points,** now stated in track A.
- **L19 now cites f9477c5's removal,** and a question's option says what wave 3 waits for.

The total over the two passes: six of seven planted faults found.

## His word on the third draft, and what changed

**2026-11-27, about 10:20:** "Leave 100MHz as the goal clock for now, along with also including a plan to either optimize the python host side or move the work to the arc gpu present on the same machine as the U50 if it might be faster".

- **The clock:** track E of the third draft, links at 125 and 150 MHz, is gone. D's link at 100 MHz is the round's image, and W3 its target. Track A's path lists are those that keep the kernel from 100 MHz. T1 is now the 0.649 ns to come off. The third draft's question 3, on the target, is answered and dropped.
- **The host:** a new track E. It measures the host's routes on the desktop first, tries the Arc only where the numbers leave it room to win, and puts the faster route into the library, held word for word. New rows L24 to L28, W4, W10, T9 and T10, and questions 4 and 5. The card days now time E0's generations through the new host (F1 and F2, after VR6H).
- **These changes went past a narrow pass,** VR6H, below.

**VR6H,** the narrow pass on Sonnet, read the fourth draft's changes in about three minutes. It found both of the two faults the lead planted in them. Over the three passes, eight of nine planted faults were found. Its other findings, each checked and taken:
- **The library's own rule forbids numpy in `host/`, and allows `ctypes` in the XRT backend alone** (`tests/test_host_independence.py`). L25 now says so. Track E puts the C++ route in the XRT backend with a Python path beside it, and question 5 says what numpy would cost.
- **`records` hands back dicts, and other code uses them,** so it keeps its answer; the faster routes answer a new call.
- **A bulk check could name a different slot from `parse_slot`'s.** E's controls now plant both faults in one slot, and in two slots in each order.
- **`multiprocessing`** is now a route.
- **The 50 ms bar was set on the desktop's timings for a decision on the box's.** The box's own timing now decides. The bar is the lead's DECISION, not a figure drawn from T10's estimate.
- **The fields come back in 27 MB, not 41.** T10 now says so, and no longer compares the parse with cft-fp256's fp256 kernel, which is bound by its arithmetic, not by its memory.
- **E was said to need no box until F, but its Arc trial is on the box.** It now says when it needs the box.
- **E's host could not reach the card if D's link did not close.** F1 now carries it on e67967d's image as soon as E is merged; F2 is D's image.
- **Round 4's 1,273 opened the device each generation.** W10 now times both ways.
- **The header had lost the line saying the third draft's changes were read by no verifier.** It is back, with the fifth's.
- **Smaller points:**
  - L20 now gives open, start and close, which E cites;
  - the refusals E keeps are cited to host.md's sections 3 and 5 and to `tests/test_host_library.py`;
  - E's Arc line says BELIEVED on T10's ESTIMATE;
  - the OpenCL program's build time is outside the trial's timing, and the runtime is read on the box first;
  - the reading of "the work" is stated, with what it leaves out;
  - a stale reference to question 1's options is mended.

## Questions for Logan

1. **Which tracks?** *(Recommended)* A, B, C and E in parallel, then D and F1, then F2. That is: measure; a build that refuses a congested placement and tries placements cheaply; the registers that close 100 MHz; the host; then the floorplan and the round's image at 100 MHz. Two card days: the new host on the present image, then the new image. Or B and E alone: the build's tools and the host, with no RTL change and no new image, and F1 alone on the card. Or A, B, D and E, with no RTL change: wave 3 then waits for BLD alone, and D's split crosses without registers.
2. **AMD's guides.** *(Recommended)* Read, for study and not to be copied into the tree, on the terms of his UG901 ruling: UG904 (implementation, incremental runs and strategies), UG906 (design analysis), UG949 (methodology, crossings between SLRs) and UG1393 (Vitis, v++'s link options and hooks). Or UG901 alone, as now.
3. **Registers in the RTL.** *(Recommended)* Off the score path only, the core's latency left at eleven clocks, since 100 MHz needs 0.649 ns (T1). Or also on the score path, with its latency bench and mutant changed only on the lead's ruling, if A's list says it is needed. Or no RTL change this round.
4. **The host's route, and "the work".** *(Recommended)* The CPU first: the standard library in bulk, in one process or several, or a parse in C++ beside the shim, whichever is fastest on the box while equal word for word. The Arc gets one trial only if the box's best leaves more than 50 ms of a generation (T10). "The work" is the host's work in each generation. Or try the Arc in any case, for the record. Or, if he meant more by "the work": the model's long runs, or the detector's own work, on the Arc, which the plan leaves out for the reasons given under "What binds it".
5. **What the box's Python may need.** *(Recommended)* Nothing new: the box keeps the standard library alone, and the library gains at most `multiprocessing` on its list of standard modules (L25). The C++ parse is compiled with the shim and reached through the XRT backend's `ctypes`, and an Arc trial is in C through `libOpenCL`. Or numpy on the box, in our own environment with `--no-cache-dir`, if the desktop's measurements show it is the fastest route. The library's rule against numpy (L25) and the box's tests would then change, on his word.
6. **The box this weekend.** *(Recommended)* Ask DEBRIS-M's lead and cft-fp256's lead first, with our memory figures (L10). Then run one thing at a time at nice 19, on our own bookings, only on their word, with B's memory guard once it exists. Or no box work until Monday 07:30.
7. **Models.** *(Recommended)* Parcels on Opus and verifiers on Sonnet, as round 5. Or verifiers on Opus.
8. **Round 5's last two links in the record.** *(Recommended)* In wave 0, rows K35 to K38 come onto `r6` from the two lead branches, with a new row for 5db05d9's failure. The hook stays in `hw/build.sh` until D's choice, and the branches' code is not merged. Or leave the branches as they are, and keep the record in round 5's ledger alone.

The push at the round's close is asked as every round's is: the lead asks him before `main` moves.

## Logan's word (2026-11-27, verbatim)

The lead had put the eight questions to him, each with its recommendation, as one question: "Approve round 6's plan with every recommendation?"

> Approve as recommended

*The lead's reading.* Round 6 runs as this plan has it, each question answered as recommended:

1. Tracks A, B, C and E in parallel, then D and F1, then F2.
2. AMD's UG904, UG906, UG949 and UG1393 may be read for study, on the terms of his UG901 ruling: cited in our own words by section, labelled READ, and no passage copied into a committed file.
3. Registers in the RTL off the score path only; the core's latency stays at eleven clocks.
4. The host's route on the CPU first, the box's own timing deciding; the Arc gets one trial only if the box's best CPU route leaves more than 50 ms of a generation. "The work" is the host's work in each generation.
5. Nothing new in the box's Python: the standard library alone, `multiprocessing` added to the library's list if that route is taken; a C++ parse through the XRT backend's `ctypes`; an Arc trial in C through `libOpenCL`.
6. The box this weekend: DEBRIS-M's lead and cft-fp256's lead are asked first, with our memory figures, and one thing runs at a time at nice 19, on our own bookings, only on their word.
7. **Parcels on Opus and verifiers on Sonnet,** named in every dispatch.
8. In wave 0, rows K35 to K38 come onto `r6` from the two lead branches, with a new row for 5db05d9's failure; the hook stays in `hw/build.sh` until D's choice; the branches' code is not merged.

The waves run as written above. His word is not leave to push.

## The round's close (2026-11-30), restated by the lead

His later words in the round, each verbatim with the lead's reading, are in the ROADMAP's "Logan's words, as given". The round's record is VALIDATION.md's round 6 entry; its ledger is `Data/runs/2026-11-27-r6/ledger/lead.md`, not committed.

- **Track A, measure first: done** (W9). [BUILD-r5-links.md](../studies/BUILD-r5-links.md) (`c3218b5`) holds nine links, e67967d's paths and 5db05d9 placed again:
  - every link that routed had at most 32x32 of global congestion in every direction, and each that failed had 64x64 in two directions or more;
  - all 17,437 of e67967d's paths with under 0.5 ns of slack cross between the SLRs, and every one is the host's register-write decode;
  - 5db05d9 placed again exactly as before.
- **Track B, the build: done** (BLD `587c42e`, BLD-2 `43a4250`; [build.md](../rtl/build.md)).
  - **W1 holds in the gate's first size:** the judge refuses f9477c5's and 5db05d9's placements and passes every other.
  - **On the box:** the watcher, the guard, the placement-only mode, `--from-step` and the manifest ran live on 2026-11-27 and 28. The selftest passed, and no guard line came in any run.
  - The box found four faults in them, each mended with a test in BLD-2.
  - **W2 is not shown live:** no link was refused this round. Each placement-only run ended 2 h 01 min to 2 h 06 min after its start. A refused link would stop about then: COMPUTED from those runs, BELIEVED for a refusal itself.
  - **W7:** the out-of-context rule is written in [docs/rtl/README.md](../rtl/README.md), and `hw/ooc.sh` is built and held under a stub. Its first run on the box (build.md section 9, item 3) is not made.
- **Track C, the RTL: done** (RTL-T `e62da56`; [rtlt.md](../rtl/rtlt.md)). The registers are off the score path, the latency is eleven, and everything is held word for word in both sizes.
- **Track D, the floorplan and the image: done** ([krnl.md](../rtl/krnl.md), K40 to K42).
  - **The trials:** the split and the pin tied at 16x16 at most, with a WNS estimate of +0.035. The trial with no floorplan gave 32x32. Asked with a congestion strategy, v++ refused it (82-3861), so it ran with the default strategy.
  - **The split was chosen.** It closed at 100 MHz twice: by `--from-step` (+0.015 ns) and by a full link (2ceb1ff0, +0.028 ns, DATA_CLK 100 asked and achieved, HBM 450). **W3 holds.**
  - **W6 is measured** (build.md, B28). An incremental link of a small change took 3 h 13 min 28 s, against the full link's 4 h 00 min 29 s. All of the saving was in routing: 25 min 35 s against 1 h 18 min 31 s. That it equals e67967d's 3 h 13 min is chance.
- **Track E, the host: done** (HOSTP `f437835`, HOSTP-2 `e07dda0`; [hostp.md](../host/hostp.md)).
  - **W4 holds:** each route gives `parse_slot`'s records and refusals, timed, with its commands.
  - **The box's best route the library takes,** the C++ parse, took 27.3 ms and then 27.4. That is under the bar of 50, so **the Arc got no trial**, by question 4's rule.
  - `routes.py`'s cleanup failed on the box once, was mended, and ended whole on its second run (HP25).
- **Track F, the card: done, both days in one morning, 2026-11-30** ([CARD-r6.md](../studies/CARD-r6.md)).
  - **F1 and F2 each PASS.** Every record of every run was the model's: E0's ten timed generations, both ways, on e67967d's image and on the round's; and LRN-C's four runs on the round's. **W5 holds.**
  - **W10 is measured:** kept open, 7,918 generations an hour on e67967d's image and 8,414 on the round's, against round 4's 1,273.
  - The from-step image ran too, every record the model's.
- **W8 holds.**
  - Both sizes of the gate pass at `e0177a9`, the second at 06:41 on 2026-11-30, with the baseline's three skips by name: E0C-CARD-STALE twice and E1C-CARD-STALE once.
  - No definition change was made: `spec/` is as round 5 left it.
  - The RTL and host changes are held word for word, and the benches and tests that changed were ruled in RTL-T's and HOSTP's designs.

**The T rows against what was measured:**
- **T1:** 0.649 ns had to come off e67967d's worst path. The split closed with +0.028 ns to spare.
- **T2:** no link failed this round.
- **T4 and T7:** the card's run of a generation was 256.0 ms at 100 MHz, as computed.
- **T8 is put in doubt.** On e67967d's image, 93.9 MHz with HBM at 382, the run took 284.5 ms, where its kernel clock alone gives 272.6. The 12 ms is not explained (CARD-r6.md, limit 5).
- **T9:** kept open, 426.6 and 427.9 ms a generation on the 100 MHz images, at the top of its 370 to 440, and 454.6 on e67967d's, above it (*restated after the closing verifier*). The card's run is 60% of one on the round's image.
- **T5:** D's and W6's runs on the box took 15 h 34 min:
  - three placement trials, 6 h 09 min;
  - the split's route, 2 h 12 min;
  - the full link, 4 h 00 min;
  - W6, 3 h 13 min.
  Track A's runs, about 2 h, came before them.
- **T6:** the round took four days by the clock, 2026-11-27 to 30.
- **T10:** no Arc trial.

**Left, for later rounds or his word:**
- the tree's default floorplan is still `learn`, and the round's image needs `--floorplan split` (K42);
- `hw/ooc.sh`'s first run on the box;
- the Fetch's 52 ms, now the largest host part after the start;
- what an incremental link saves on a larger change;
- `lead/w6-incr`, W6's change, is left unmerged by design.
