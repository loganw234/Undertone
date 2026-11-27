# What nine links and three checkpoints say about routing the kernel

Round 6's track A ([the plan](../plans/R6-routing-build-and-clock.md), W9): every link of ours whose implementation log the box still held, read for what its placer said and what became of it; the two routed checkpoints of round 5, read for the paths that keep the learner's kernel from 100 MHz; and round 5's failed placement made again and read for the cells in its congested regions. **Nothing here is about the model or about sensitivity.** It is about the build: which placements route, and which paths fail timing.

The readings are the lead's, on the box on 2026-11-27, and are kept in round 6's folder (not in the tree): `reports/a1.txt`, `a1b.txt` and `a1-sweep.txt` (the logs), `reports/a2/` (the routed checkpoints) and `reports/a3/` (the placement made again). Round 5's four links are read from their saved logs, as the plan's L3 to L11 have them.

## 1. The placer's estimate, and what became of each link

Vivado prints, at the end of placement, an estimate of congestion by direction (its message Place 30-612): the side of the square region, NxN, over which congestion is spread, for global, long and short routing. It may also warn Place 46-14, "highly congested".

| link | what it was | global estimate, N, S, E, W | Place 46-14 | what became of it |
|---|---|---|---|---|
| 31aaec1 | round 3's image, no learner, pool in the LUTs, 100 MHz | 32, 16, 32, 16 | yes | routed; met 100 MHz, WNS 0.122 ns |
| f150 | the same commit asked for 150 MHz | 32, 16, 32, 32 | yes | routed; ran at 127.4 MHz |
| f200 | the same commit asked for 200 MHz | 16, 32, 16, 32 | yes | routed; ran at 108.2 MHz |
| 9bf71d7 | round 5, the learner pinned to SLR1, pool in the LUTs | 16, 16, 8, 16 | no | routed; met 100 MHz, WNS 0.003 ns |
| e67967d | round 5, the pin, pool in URAM | 16, 8, 8, 16 | no | routed; ran at 93.9 MHz |
| f9477c5 | round 5, no pin, pool in the LUTs | 16, 32, 64, 64 | yes | stopped by the lead unrouted after 9 h 21 min |
| 5db05d9 | round 5, no pin, pool in URAM | 64, 64, 64, 64 | yes | failed in routing, 31,380 signals unrouted |
| 3fa9b2b | round 3's first link | none printed | no | stopped by the lead in placement's start |
| 955284c | round 3's second link | none printed | no | failed in placement: a DSP chain could not be shaped |

**What separates them.** Every link that routed had a global estimate of at most 32x32 in every direction. Each of the two that did not route had 64x64 in two directions or more. **Place 46-14 separates nothing:** three of the five links that routed had it. Long and short estimates separate nothing either: f150 had 128x128 short and routed.

**The rule taken from it** (the lead's DECISION, round 6's ledger, 11:48): a link is refused at the end of its placement when its global estimate is 64x64 or more in any direction. No routed link of the nine had one. It is fitted on these nine, of one design family, and holds for nothing else until it is tried (limit 1).

**What the rule saves.** f9477c5's placement ended 2 h 59 min after its start, and it was stopped 6 h 22 min later. 5db05d9's ended 1 h 26 min after its start, and it failed 6 h 00 min later, 4 h 54 min of it running.

## 2. What keeps the learner's kernel from 100 MHz

e67967d, the image of the learner's card day, ran at 93.9 MHz: at 10 ns its kernel clock had WNS -0.649 ns. Its routed checkpoint was opened and every path of the kernel clock with less than 0.5 ns of slack was listed, the worst one an endpoint.
- **17,437 paths:** 10,494 failing, 6,943 within 0.5 ns. **Every one of them has cells in both SLRs.**
- **Where they start:** the core's DSP `u_core/ctl.wcode10` 6,599; the kernel's register-bus address `bus_addr_reg` 3,868; the learner 27.
- **Where they end:** the core 10,075 (its coefficients `coef_a` and `coef_b` above all, then `commit_at`, `commit_lo`, the shape registers and `out_b`); the learner 419.
- **No path of the score's own pipeline is among them.**

So the clock is held by one thing: **the host's register write**, from the bus's address through the core's checks on it to the enables of the registers it writes, spread across both SLRs. The worst path (10.157 ns, 20 levels) crosses between the SLRs three times, through cells under the learner that carry the core's names: synthesis had merged part of the core's check with the learner's port, and the pin that moved the learner moved them too (BELIEVED, from the cells' names). Round 6's parcel RTL-T answers it in the RTL ([rtlt.md](../rtl/rtlt.md)).

9bf71d7, which met 100 MHz by 0.003 ns, has at least 20,000 paths within 0.5 ns: the listing stopped at its cap. Most of them have no logic level. By their names they are the LUT pool's write wires, which the pool's move to URAM removed. They say nothing of the URAM kernel's clock.

## 3. Where the unpinned kernel congests

5db05d9's placement was made again with v++'s `--to_step vpl.impl.place_design`. It was the same tree, tools and options as round 5's, with `--vivado.synth.jobs 8` added. **It placed exactly as before:** the same estimate in every cell of the table, the same Place 46-14, the same WNS estimate of +0.035 ns, and the same per-SLR counts of CLBs, LUTs, registers, URAM and DSP slices, number for number. The placement took 30 min 01 s, and the link's whole run 1 h 18 min. **v++ left the placed checkpoint on disk** (228,593,121 bytes).

That placed checkpoint's congestion report names the cells in each congested region, 21 regions at levels 5 and 6:
- **the core** 54 to 61% of each region's cells, its head 9 to 18%;
- **the learner** 10 to 18%;
- the injector 10% in four;
- **DSP slices 83 to 100% used** in every region, and URAM 75 to 100% where a region holds URAM.

So without a floorplan the placer packs the core's DSP and URAM columns with the core, its head and the learner together, in SLR0, though SLR0 is little more than half full. **The congestion is local: it is the learner beside the core's DSP columns, not the SLR's total** (BELIEVED, from these figures). A floorplan that puts the learner in SLR1 and holds the core in SLR0 takes the learner out of exactly these regions. Round 6's track D tries it, after RTL-T's registers make the crossing between them register to register.

## 4. Limits

1. **Nine links of one design family.** The rule is fitted on them, and a design of another shape may route at 64x64 or fail at 32x32. The build's judge has a flag to run a refused link on, for the record ([build.md](../rtl/build.md)).
2. **The readings are text from Vivado 2022.2's logs and reports.** Another version may print another layout.
3. **Section 2's paths are the worst one an endpoint** (`-nworst 1`), up to 20,000. Two paths to one endpoint count once. 9bf71d7's listing reached the cap.
4. **The cells of a congested region are a share of the region's cells,** as the report gives them. Nothing here says which nets are congested.
5. **Section 3's reading of why** is BELIEVED. No floorplan was tried here. The effect of a floorplan is track D's to measure.
6. **Every reading was made on a shared box,** at nice 19, beside other projects' work. Times are its wall times.

## 5. Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| BL1 | The global estimates at placement (N, S, E, W): 31aaec1 32, 16, 32, 16; f150 32, 16, 32, 32; f200 16, 32, 16, 32; 9bf71d7 16, 16, 8, 16; e67967d 16, 8, 8, 16; f9477c5 16, 32, 64, 64; 5db05d9 64 in all four; 3fa9b2b and 955284c none | READ | each link's implementation `runme.log`, Place 30-612: round 6's `reports/a1.txt`, `a1b.txt`, `a1-sweep.txt`; round 5's saved logs (the plan, L3 to L6) | those logs |
| BL2 | Place 46-14 came in 31aaec1, f150, f200, f9477c5 and 5db05d9, once each, and not in 9bf71d7, e67967d, 3fa9b2b or 955284c | READ | the same logs; `a1b.txt` gives its line numbers for round 3's | those logs |
| BL3 | 31aaec1, f150, f200, 9bf71d7 and e67967d routed; f9477c5 was stopped unrouted; 5db05d9 failed in routing; 3fa9b2b was stopped in placement's start; 955284c failed in placement | READ | `docs/rtl/krnl.md`, K26 to K32, K35, K37 and K39; `a1b.txt` (955284c's `Command failed: Placer could not place all instances`); round 3's ledger for 3fa9b2b | those records |
| BL4 | f150 had a short estimate of 128x128 west and routed | READ | `a1-sweep.txt` | that log |
| BL5 | Refuse at the end of placement on a global estimate of 64x64 or more in any direction | DECISION | round 6's ledger, `lead.md`, 2026-11-27 11:48 | the next link the rule misjudges |
| BL6 | e67967d's kernel clock: 17,437 paths with less than 0.5 ns of slack at 10 ns, 10,494 failing, each with cells in both SLRs; by start 6,599 at `u_core/ctl.wcode10`, 3,868 at `bus_addr_reg`, 27 in `u_learn`; by end 10,075 in `u_core` and 419 in `u_learn` | MEASURED | `a2_report.tcl` on its routed checkpoint, `get_timing_paths -max_paths 20000 -nworst 1 -slack_lesser_than 0.5`, each path's cells' SLRs counted; `reports/a2/a2-e67967d/paths.tsv`, summarised by `paths_summary.py` into `a2-e67967d-summary.txt` | the checkpoint |
| BL7 | 9bf71d7's kernel clock: the listing reached its cap of 20,000 paths, none failing, logic levels median 0 | MEASURED | the same, on 9bf71d7's routed checkpoint; `reports/a2/a2-9bf71d7-summary.txt` | the checkpoint |
| BL8 | 5db05d9's tree placed again with `--to_step vpl.impl.place_design` gave the same Place 30-612 table in every cell, the same Place 46-14, Place 30-746 WNS 0.035 ns, and the same SLR counts of CLBs, LUTs, registers, URAM and DSP slices as round 5's own placement | MEASURED | `reports/a3/` (its runme.log and `slr_util_placed.rpt`) against round 5's saved log of 5db05d9 | another placement of that tree |
| BL9 | That run's v++ exited 0 and left `impl_1/level0_wrapper_placed.dcp`, 228,593,121 bytes; `place_design` took 30 min 01 s, the run 12:35:04 to 13:53:05 | MEASURED | `reports/a3/steps.log`, its runme.log, and `ls` on the box | the run's logs |
| BL10 | The congested regions of that placement, 21 at levels 5 and 6: the core 54 to 61% of each region's cells, its head 9 to 18%, the learner 10 to 18%, the injector 10% in four; DSP slices 83 to 100% used in each, URAM 75 to 100% where present | MEASURED | `report_design_analysis -congestion` on the placed checkpoint, `reports/a3/a3b-5db05d9/congestion.rpt`, "Placer Final Level Congestion Reporting" | the checkpoint |
| BL11 | The congestion is the learner beside the core's DSP columns, not SLR0's total | BELIEVED | BL10, and SLR0 at 56.46% of its CLBs in that placement (K39) | track D's trials |
| BL12 | f9477c5's placement ended 2:59:30 after its start and it was stopped 6:21:33 later; 5db05d9's ended 1:26:18 after its start and it failed 6:00:15 later, 4:53:30 of it running | COMPUTED | the plan, L7 | the logs |
