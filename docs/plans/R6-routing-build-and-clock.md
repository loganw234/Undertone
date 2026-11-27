# Round 6: routing, the build and the clock - the draft plan

Drafted by the lead on 2026-11-27, after round 5's push, on Logan's word: "Lets draft a plan for round 6 based on improving routing more, ideally making building new bitstreams faster and less likely to cause issue on new additions, as well as trying to up the clock speed if we can". This is the third draft. It answers two verifier passes on Sonnet, VR6P and the narrow VR6N, listed at the end. The third draft's own changes were not read by a verifier.

Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. An ESTIMATE or SURVEY figure drives no decision here until it is measured.

## What binds it

- **The design:** `docs/studies/D0-rough-design.md`, approved by Logan on 2026-11-21. Section 2 names the two authorities: the model for the fabric, and `stats/` for sensitivity.
- **His words**, in the ROADMAP's "Logan's words, as given":
  - the word that opens this draft;
  - and round 5's opening word, "the faster host and 200mhz goal can wait till later" (2026-11-25). This draft takes up the clock from that word. It does not take up the host.
- **Each card result is bit identity on one card, in s16x1, at its image's own clock** (CLAUDE.md). An image at a new clock proves nothing on the card until a card day at that clock is the model's word for word.
- **Any change to the RTL is held to the model word for word** in the simulation image. Every bench and mutant passes, and any that must change is named and ruled first (track C).
- **Only the lead touches the box and the card.** Every run of ten minutes or more is booked. The traps bind as written: 19 (a long run is detached), 20 (read the achieved clock from the image), 22 (a booking ends whether or not its run does), 24 (stop a run by its own session) and 25 (/data is tight).
- **The lead's reading of his word, in four parts:**
  - "improving routing more": a link that places with no congestion estimate above 16x16 and routes, without a floorplan that pins one block and leaves the rest free (trap 23);
  - "faster": less wall time from a change to an image, and less time lost on a link that was going to fail;
  - "less likely to cause issue on new additions": a check every new block passes before a link, a rule for any block that sits across the boundary between the two SLRs, and room left for the next block;
  - "up the clock speed": an image whose achieved DATA_CLK is above 100 MHz, and a card day at that clock.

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
| L20 | On the card, a generation is bound by the host. Of a generation, the records' read and parse in Python is 2,232 ms (79%) and the card's run 256 ms (9%). Open, start, close and score make up the rest, 338 ms. A generation runs 1,280,128 frames | READ | `docs/studies/CARD-e0.md`, CE12 and "The timed runs" | a timed generation |
| L21 | The box is shared this weekend. DEBRIS-M's B0321 runs from Friday 15:00 to Monday 07:30: its weekend run, 24 hours a day, one of its tracks on 18 workers, then its audit. cft-fp256's S004 runs from Friday 18:00 to Monday 07:45. Both are shared bookings. The card is held by cft-fp256's S002, sensitive, from Friday 18:00 to Monday 07:45, and S001 from Monday 18:00 to Tuesday 07:45 | READ | `timesheet.py list --days 4` for box and u50, 2026-11-27 09:18; B0321's whole line read again before 09:45 | the TimeSheet |
| L22 | The core's latency is eleven clocks, from a frame taken to its record out. The bench `latency_is_eleven_clocks` asserts exactly that, and the mutant `one-stage-longer` fails it. The chain's last record comes 63 clocks after the source's last frame, against the kernel's drain of 128 | READ | `docs/rtl/core.md`, C3 and its mutants table; `docs/rtl/krnl.md`, K13 | those rows |
| L23 | Round 3's first two links failed in placement, before the third closed with one attribute on the core's delay line | READ | `docs/ROADMAP.md`, round 3 under "Where the project stands" | round 3's ledger |

## What the evidence says

The lead's reading, BELIEVED, of L1 to L11:
- **The congestion is local, not the SLR's total.** Round 3's image routed with SLR0 at 87.75% (L1). 5db05d9 failed with SLR0 at 56.46% (L6). The difference is what sits in the dense region: the learner's muxes (L13), every DSP slice and URAM, and the core beside them. Neither failed placement is on the box any more (L19). So track A places 5db05d9 again to see which cells fill its windows.
- **A link that will not route may say so at placement** (L7), 1.5 to 3 h in, against the 7 to 9 h it took to fail or to be stopped. The placer's estimate of global congestion is the signal in round 5's four links. Its warning Place 46-14 is not enough alone (L1). Four links is a small sample. Track A reads the logs of every older link still on the box before any rule is fixed. Nothing in the build reads the estimate today.
- **One worst path crosses between the SLRs in the middle of a clock** (L11), through the core's checks on register writes and cells of the learner. Round 3's 200 MHz path (L2), in a design with no learner, is BELIEVED to pass through the same checks. Round 5 read the doubling of crossings, from 4,516 to 8,449 (L5), as the cost of the clock, BELIEVED and not traced. Track A counts how many failing paths cross before track C is ruled.
- **Routing ran longer where congestion was higher:** 9bf71d7's `route_design` ran 2 h 56 min at level 5, and e67967d's 1 h 10 min with no level reported (L4, L5). But 9bf71d7 also held SLR1 at 92.72%, so congestion and fill are not separated in these two links.

## What round 6 could be

**A. Measure first.** The lead's, on the box at nice 19, booked:
- **The two routed checkpoints of L19, opened read-only in Vivado, in batch:**
  - the congestion and complexity reports of `report_design_analysis`;
  - the utilisation by hierarchy and by SLR;
  - every path with less than 2.000 ns of slack at 10 ns, and every path with less than 3.333, grouped by the cells they pass (T1), and how many of them cross between the SLRs.
- **Every older link's placement record:** the Place 30-612 table, Place 46-14 and the router's level from each implementation log still on the box (L19, L23). Round 3's five links (three at 100 MHz and the sweep's two) would make nine links with round 5's four.
- **5db05d9 placed again and stopped there,** by v++'s own `--to_step` (L15), its placed checkpoint kept and opened, for the cells in its congested windows. This is about 1.5 h (L7), and it is the first test of a placement-only run. Two things are BELIEVED and not yet shown: that `--to_step` leaves the placed checkpoint on disk, and that the same tree, tools and options place as before. The new placement's estimate is set against L6's before its cells are read as the old one's.

The result is a study, `docs/studies/BUILD-r5-links.md`, holding L1 to L11, the older links' records and the path lists. *Shows:* which cells fill the congested windows, which paths 125 and 150 MHz would fail, and whether a congestion rule holds across every link there is. *Does not show:* how any change of C's or D's will place.

**B. A build that reports and refuses early.** A parcel, BLD, in `hw/`, `tests/` and `docs/rtl/README.md`:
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

**C. The RTL for the clock.** A parcel, RTL-T, in `rtl/`. It is held to the model word for word:
- **The boundary between the learner and the core is registered both ways** (L12), so that a crossing between SLRs runs from a register to a register: L11's path;
- **The core's checks on register writes are pipelined,** from `ctl.wcode` to the coefficient enables. L11's 20 levels run through them, and L2's 26 are BELIEVED to;
- **anything else A's list names** under 8 ns.

**The rule.** No record, refusal, count, or index of a refusal may change:
- **A register off the score path** (the learner's boundary, the checks on writes) leaves the core's latency at eleven clocks (L22), and every bench and mutant passes unchanged. Its design states, for each register added, what it could move: when a write lands, when the learner's set lands, when a commit at `commit_at` lands. A bench holds each of those.
- **A register on the score path** changes the latency. The bench `latency_is_eleven_clocks` and the mutant `one-stage-longer` then change with it. The parcel's design names the new latency and the lead rules on it before it is built. The latency must stay inside the kernel's drain of 128 clocks, which the chain's 63 leave 65 clocks of room in (L22).
- **A change that would alter a record or a refusal is a change to the definition.** The lead rules on it before it is built, and the records of E1, E2 and E0C's premise then go stale (trap 18).

New mutants plant the faults a register could bring: an enable one clock late, a write dropped in the clock of a commit, a register that holds its stale value.

**D. The floorplan, chosen by measurement.** After C, three placement-only trials (B's mode) of C's netlist, one at a time:
- the pin of L17, which on the old netlist gave e67967d's placement;
- the split of `lead/krnl-l-split` (70e3956: the compute unit in SLR0, the learner in SLR1), which, with C's registers, crosses only at registers;
- no floorplan, with Congestion_SSI_SpreadLogic_high or Performance_BalanceSLRs (L16).

**The choice** is the trial whose global estimate is lowest, with no direction above 16x16. Its estimated WNS is recorded and breaks a tie, but chooses nothing alone. In round 5's links, the estimate at placement was +0.035 ns for 9bf71d7, which routed, and for 5db05d9, which did not (`links-r5-evidence.txt`).

Then one full link of the choice at 100 MHz. That image is the round's new baseline, and its routed checkpoint the reference for an incremental trial: a small change linked from it, timed against e67967d's 3 h 13 min.

**E. The clock.** D's choice is linked at 125 MHz, and at 150 MHz if 125 closes with room. **An image closes when v++ lowers no clock it was asked for:** DATA_CLK achieved at the asked figure, read from the image (trap 20). The HBM clock is recorded as achieved. Its lowering is reported, and is not a target here, since the kernel's traffic is small (T7, T8). That the HBM clock does not bind is BELIEVED: no capacity of the card's memory is read here. 200 MHz is not in this round: L2 and L11 show how much logic would have to be cut.

**F. A card day on the fastest image that closes.** LRN-C's four runs on the card, each the model's word for word at that image's clock. *Shows:* bit identity at that clock, and nothing about sensitivity.

**Not in this round:**
- the host's parse, which bounds a card day (L20, T4);
- an image of s24x3 (L14). Its learner is about four times the LUTs of s16x1's (L13), and the build has no profile switch (BELIEVED: `hw/build.sh` names no profile). It is the largest known next addition. B's placement-only mode is the way to try it when its round comes;
- stage E2 on the card;
- the provenance gate.

**Recommended: A, B and C in parallel, then D, E and F in turn.**
- A is the lead's, on the box.
- B's files are `hw/`, `tests/` and `docs/rtl/README.md`; C's are `rtl/`, `rtl/tb/benches.toml`, `docs/rtl/` and `tests/`. They meet in `tests/gates.toml`, merged by trap 15's rule, and in `docs/rtl/`, where B writes only `README.md`'s rule and C writes only its own pages.
- C's design takes its first two items now. It takes A's path list into its design before the lead rules on it.
- B's judge is ruled only after A's reading of the older links has fixed its threshold.
- D needs B's placement mode and C's merge; E needs D's choice; F needs an image of E's.

## The waves

| wave | what | whose | waits for |
|---|---|---|---|
| 0 | the round's branch `r6`, cut from `main`; the record of round 5's last two links onto it: K35 to K38 from the two lead branches, with K36 and K38 marked as decisions their links overtook, and a new row for 5db05d9's failure | the lead | approval |
| 1 | A on the box: the two checkpoints, the older links' logs, 5db05d9 placed again; BLD's design; RTL-T's design | the lead; parcels | wave 0; for the box, question 5 |
| 2 | BLD's build, its threshold fixed from A; RTL-T's build, A's path list in its ruled design | parcels | A; each design ruled |
| 3 | D: three placement trials, then one link at 100 MHz; the incremental trial | the lead | BLD and RTL-T merged |
| 4 | E: links at 125 MHz, and at 150 if 125 closes with room | the lead | D's image |
| 5 | F: the card day; the round's close: its verifier, the narrow passes, VALIDATION.md, the ROADMAP | the lead | wave 4; a card booking |

## What the round is for

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| W1 | The build's judge refuses, by name, the saved placements of f9477c5 and 5db05d9. It passes those of 9bf71d7, e67967d and every older link A finds that routed, and catches each of its planted controls, in the first size of the gate | DECISION | track B | BLD's tests |
| W2 | A link the judge refuses stops at the end of its placement, 1.5 to 3 h after its start, not 7 to 9 h | BELIEVED | L7, on the links the threshold is fitted to | the round's links |
| W3 | An image of the learner's kernel closes at 100 MHz or above, as E defines closing, with no global estimate above 16x16 at its placement | BELIEVED | L5 and L11: e67967d's congestion was low and its worst path crosses SLRs, which C and D remove | D's link |
| W4 | An image whose achieved DATA_CLK is 125 MHz or more, or a measured reason why not, its paths named | DECISION | track E | E's links |
| W5 | On the card, LRN-C's four runs at that image's clock are each the model's word for word | BELIEVED | each card day so far | F |
| W6 | The time of an incremental link of a small change is measured against e67967d's 3 h 13 min. The plan sets no figure for it before that | DECISION | tracks B and D | that link |
| W7 | Every new block passes the out-of-context check before a link, with its row in its doc, and a block that crosses an SLR has registered ports there. `docs/rtl/README.md` says so | DECISION | track B | the next addition |
| W8 | Nothing earlier breaks. Both sizes of the gate pass. No definition change is made, so no record goes stale. The RTL changes are held word for word, and any bench or mutant that changed was ruled first | BELIEVED | each round so far; track C's rule | the gate |
| W9 | The study `docs/studies/BUILD-r5-links.md` records every link whose log the box still holds, with its placement estimate and outcome, the cells in 5db05d9's congested windows, and the failing paths at 125 and 150 MHz | DECISION | track A | that study |

## Other figures

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| T1 | A path with slack s at a requirement of 10 ns needs about 10 - s ns. So at 125 MHz (8 ns) every path with less than about 2 ns of slack fails, and at 150 MHz (6.667 ns) every path with less than about 3.33 ns, before any change in clock uncertainty and placement | COMPUTED | arithmetic on the requirement | A's path lists against E's links |
| T2 | Refused at its placement, a failing link would have saved 6:21:33 (f9477c5) and 4:53:30 of running (5db05d9) | COMPUTED | L7 | the next failing link |
| T3 | Suppose each link takes what the box's available memory fell by in L10. Then two synthesis phases together take 44 to 48 GB of the box's 46. One link in synthesis beside one in implementation takes 33 to 45 GB, before any other user. Two implementation runs of one synthesis take about 22 to 42 GB | COMPUTED | L10: 2 x 21.9 to 24.1; 21.9 to 24.1 + 11.2 to 20.8; 2 x 11.2 to 20.8 | the next run's memory log |
| T4 | A faster clock shortens only the card's part of a generation: 256 ms of 2,826 ms at 100 MHz. That part is the kernel's own clocks: 1,280,128 frames at 20 clocks a frame is 256.0 ms at 100 MHz, as measured. At 125 MHz a generation would be about 51 ms (1.8%) shorter, at 150 MHz about 85 ms (3.0%), if the run stays bound by its clocks (T8). **The clock buys headroom in the fabric, for s24x3's 60 clocks a frame and for larger heads, not shorter card days** | COMPUTED | L20: 1,280,128 x 20 / 1e8 = 0.256 s; 256 x (1 - 100/125) = 51.2; 256 x (1 - 100/150) = 85.3; 2,232 + 256 + 338 = 2,826 | a timed generation on the new image |
| T5 | The round's box time is about 14 to 30 h of runs, one at a time. That is A's reads and its placement of 5db05d9, about 2 to 3 h; three placement trials of 1.5 to 3 h; a link at 100 MHz of about 3 to 3.5 h; one or two at higher clocks of 3 to 6 h; and an incremental trial of 1 to 3 h. At nice 19 beside other work, each is longer: round 3's sweep took 5 h 36 min and 6 h 06 min at nice 19, against its third link's 4 h 24 min at nice 10 | ESTIMATE | L7 and L8; round 5's links of 3 h 13 min to 9 h 21 min; CLAUDE.md, trap 19. The sum: 2 to 3, + 3 x 1.5 to 3, + 3 to 3.5, + 1 to 2 x 3 to 6, + 1 to 3 | the round |
| T6 | The round takes four to six days by the clock, bounded by the box and its bookings. No card day is possible before Monday 2026-11-30 07:45 | ESTIMATE | T5; L21 | the round |
| T7 | A generation's records are 1,280,128 slots of 32 bytes, 41 MB, written in 256 ms: about 160 MB a second at 100 MHz, and 240 MB a second at 150 | COMPUTED | L20; `docs/rtl/krnl.md`, K1 (a slot of 32 bytes); 1,280,128 x 32 / 0.256 and / 0.1707 | a card run's timing |
| T8 | At 125 and 150 MHz the card's run stays bound by the kernel's clocks, not by the card's memory or PCIe, and the lowered HBM clock does not slow it. At 100 MHz the measured 256 ms equals the clocks' 256.0 ms (T4). No capacity of the card's memory or PCIe is read here to set against T7's figures | BELIEVED | T4, T7 | a timed generation on the new image |

## How the round is held

As round 5, with what it taught:
- **Parcels and verifiers named in every dispatch.** Round 5's were parcels on Opus and verifiers on Sonnet; question 6 asks again.
- **Each parcel designs first, and the lead rules before it builds.**
- **Every verifier works on a sealed clone with faults the lead planted,** in files the tip commit changes, and each fix goes back to the verifier that found it.
- **A link is started detached, and watched by its log and by its booking's end** (traps 19 and 22). It is booked to a pessimistic end, and extended before that end with the holder of the window around it told.
- **One run at a time on the box** unless question 5's answer says otherwise (T3). Each run folder is copied back, checked by SHA-256 and removed from the box within the day (trap 25).
- **The TimeSheet before every run,** bookings for runs of ten minutes or more, and cft-fp256's lead told before heavy desktop runs and any use of the box. In a window another project holds, its lead is asked first, with our memory figures (L10).

## What this plan does not settle

- **Whether any congestion rule holds for links unlike those it was fitted on.** The judge's flag lets the lead run a refused link to its end, once, if a refusal looks wrong.
- **Whether `--from_step` carries a trial into routing, and whether v++ lets a reference checkpoint through for incremental implementation,** and what each saves. BLD's design finds out; W6 measures the second.
- **Whether 125 MHz closes,** and whether 150 does. E measures both.
- **What s24x3's learner does to the floorplan.** No such image exists (L14).
- **Anything about sensitivity.** A card day at a new clock is bit identity at that clock and nothing more.

## The verifiers' passes, answered

**VR6P,** on Sonnet, read the first draft on a sealed clone in about four minutes by its own clock. It found four of the five faults the lead planted, and missed one in the waves table. Its other findings, each checked against its source and taken:
- **Round 3's third link met Place 46-14 and routed** (K32). The first draft's rule refused on that warning alone and would have refused an image that closed. L1 and L7 now say so. The judge refuses on the estimate alone, its threshold fitted in A on every link the box still has logs for.
- **The estimated WNS at placement separated nothing:** +0.035 ns for one link that routed and for one that failed. It now only breaks ties in D.
- **Track A could not name the cells in the congested windows,** since both congested placements are gone. A now places 5db05d9 again.
- **The clock's reading rested on one path,** and round 5 had labelled the crossings' cost BELIEVED, not traced. A now counts the failing paths that cross. L2's path is now named as K30 names it, not as the head's.
- **"Every bench and mutant passing unchanged" could not hold for a register on the score path:** `latency_is_eleven_clocks` asserts eleven. Track C's rule now parts registers off the score path from those on it (L22).
- **"Closes" ignored the HBM clock,** which v++ also lowered (L5). E now defines closing, and T7 says why the HBM clock is not a target.
- **Smaller points:**
  - "5 to 6 h" is now the measured 4 h 54 min and 6 h 22 min;
  - f9477c5 is "stopped unrouted", not failed;
  - L6 gives why the link was held;
  - T4 shows why the card's run scales with the clock;
  - routing time and congestion are no longer called cause and effect;
  - question 1's second option no longer leaves D without what it needs;
  - track A has a W row, W9;
  - the README rule is now B's;
  - DEBRIS-M's weekend run is named in L21 and question 5;
  - nice 19's longer links are in T5;
  - v++'s own `--to_step` replaces a placement mode built from scratch.

**VR6N,** the narrow pass on Sonnet, read the second draft's changes in about three minutes. It found both of the two faults the lead planted in them. It judged each of VR6P's findings answered, and HBM's partly. Its other findings, each checked and taken:
- **L10's second figure was wrong.** Worked again from the two memory logs, the fall from the link step's end to routing's end is 11.2 to 15.7 GB and 12.0 to 20.8 GB, not "about 13 to 21". T3 follows.
- **The reason the HBM clock is not a target had no source.** It is now T8, labelled BELIEVED, out of T4's COMPUTED row.
- **The saving for 5db05d9 is 6 h 00 min by the clock and 4 h 54 min running.** Track B's sentence now says both.
- **The re-placement of 5db05d9 rests on two BELIEVED points,** now stated in track A.
- **L19 now cites f9477c5's removal,** and question 1's third option says what wave 3 waits for.

The total over the two passes: six of seven planted faults found.

## Questions for Logan

1. **Which tracks?** *(Recommended)* A, B and C in parallel, then D, E and F. That is: measure; a build that refuses a congested placement and tries placements cheaply; registers at the SLR boundary and pipelined checks on writes; then the floorplan, the clock and a card day. Or B alone, the build with no RTL change and no new image. Or A, B and D, the build and the floorplan with no RTL change: wave 3 then waits for BLD alone, D's split crosses without registers, and the clock is not attempted.
2. **AMD's guides.** *(Recommended)* Read, for study and not to be copied into the tree, on the terms of his UG901 ruling: UG904 (implementation, incremental runs and strategies), UG906 (design analysis), UG949 (methodology, crossings between SLRs) and UG1393 (Vitis, v++'s link options and hooks). Or UG901 alone, as now.
3. **The clock's target.** *(Recommended)* 125 MHz, with 150 tried only if 125 closes with room, and 200 left out. T4 says plainly what a faster clock buys: headroom in the fabric, and 1.8 to 3.0% of a card generation. Card days get no shorter while the host's parse bounds them. Or 150 as the target.
4. **RTL that adds registers.** *(Recommended)* Yes. Off the score path, nothing observable may change. On it, the core's latency of eleven clocks may grow, with its bench and mutant changed only on the lead's ruling, and no record, refusal or count may change. Or registers off the score path only, the latency left at eleven. Or no RTL change this round.
5. **The box this weekend.** *(Recommended)* Ask DEBRIS-M's lead and cft-fp256's lead first, with our memory figures (L10). Then run one thing at a time at nice 19, on our own bookings, only on their word, with B's memory guard once it exists. Or no box work until Monday 07:30.
6. **Models.** *(Recommended)* Parcels on Opus and verifiers on Sonnet, as round 5. Or verifiers on Opus.
7. **Round 5's last two links in the record.** *(Recommended)* In wave 0, rows K35 to K38 come onto `r6` from the two lead branches, with a new row for 5db05d9's failure. The hook stays in `hw/build.sh` until D's choice, and the branches' code is not merged. Or leave the branches as they are, and keep the record in round 5's ledger alone.

The push at the round's close is asked as every round's is: the lead asks him before `main` moves.
