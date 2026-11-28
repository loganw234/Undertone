# The build: options, a judge after placement, a watcher, a placement-only mode, and the check for a new block

Written by parcel BLD in round 6, 2026-11-27, on Logan's word of that morning: "Lets draft a plan for round 6 based on improving routing more, ideally making building new bitstreams faster and less likely to cause issue on new additions". It is track B of [the round's plan](../plans/R6-routing-build-and-clock.md), rows L1 to L19 there. Labels are those of [the design](../studies/D0-rough-design.md). The lead ruled its design in the round's ledger (lead.md, 12:05).

**What a pass here is evidence of:** that the judge gives the verdicts worked by hand on nine links of ours, that the watcher signals only the session it is given, that the guard pauses and never resumes, that `hw/build.sh` with no option hands each tool exactly what it did before, and that each option reaches the tool it is for. All of that is held on this desktop, on text and under stubs. The judge's rule rests on nine links and is the lead's DECISION; the watcher's real sessions and signals are held only by its `selftest`. **The lead then ran the build on the box, on 2026-11-27 and 28** (the round's ledger, lead.md 19:08 to 08:24; section 9): the selftest passed, and track D's placement-only trials, a route by `--from-step` and a full link each ran under the watcher and the guard. Those runs found four faults, mended here with a test each (B24 to B27).

## 1. Why

- Round 5 made four links of the kernel. Two did not finish routing: one was stopped after 9 h 21 min and one failed after 7 h 27 min (the plan, L3 and L6).
- At the end of placement, 1.5 to 3 h in, the placer's own estimate of global congestion already separated them from the two that routed (the plan, L7). Of the nine links whose implementation logs are kept, the two that did not route are the two with a global estimate of 64x64 (B1).
- Nothing in the build read that estimate, nothing stopped a link that was going to fail, and nothing watched the box's memory beside the lead's own scripts.

## 2. Where things are

| what | where |
|---|---|
| the judge after placement | `hw/judge_place.py` |
| the watcher of a link, with the guard and the stop | `hw/watch_link.py` |
| the build, with its options | `hw/build.sh` |
| the manifest, with its new fields, and the out-of-context check's reader | `hw/manifest.py` |
| the split floorplan, 70e3956's | `hw/floorplan_split.tcl` |
| the out-of-context check | `hw/ooc.sh`, `hw/ooc.tcl` |
| the fixtures, with where each was cut | `vectors/bld/`: `links.json`, `sources.json` |
| the tests, in the gate's first size | `tests/test_bld_judge.py`, `tests/test_bld_watch.py`, `tests/test_bld_build.py`, `tests/test_bld_ooc.py`; extended: `tests/test_build_manifest.py`, `tests/test_krnl_floorplan.py` |
| the rule for a new block | [README.md](README.md), "Adding a block" |

## 3. The options of `hw/build.sh`

    bash hw/build.sh hw <MHz> <out> [option ...]

**With no option the build does exactly what it did before them** (the lead's ruling, question 2): the same package, v++ and emconfigutil command lines, the same hook, the same files. The manifest's call gains arguments at its end, and the manifest gains fields after today's, today's unchanged in order and value. `tests/test_bld_build.py` runs both scripts, today's and 2ea88d1's (`vectors/bld/build-2ea88d1.sh`, B21), under the same stub tools and holds their records equal but for those added arguments.

| option | what it does | to v++ |
|---|---|---|
| `--floorplan learn` | the default: `hw/floorplan_learn.tcl`, the learner alone in SLR1, as before | `--linkhook.do_first vpl.impl.place_design,<abs>/hw/floorplan_learn.tcl` |
| `--floorplan split` | `hw/floorplan_split.tcl`: the compute unit in SLR0, its learner in SLR1 (70e3956, never linked) | the same, with `floorplan_split.tcl` |
| `--floorplan none` | no hook | nothing |
| `--strategy NAME` | one implementation strategy, of letters, digits and `_`; in a full link only, since v++ refuses a strategy with `--to_step` or `--from_step` on its implementation steps (B27) | `--vivado.impl.strategies NAME` |
| `--reference DCP` | a reference checkpoint for incremental implementation (B10, B11) | `--vivado.prop run.impl_1.INCREMENTAL_CHECKPOINT=<abs>` |
| `--synth-jobs N` | how many synthesis runs v++ runs at once (the box's terms ask 8 or fewer, B17) | `--vivado.synth.jobs N` |
| `--place-only` | the link stops after placement; no image; a manifest of its own (section 6) | `--to_step vpl.impl.place_design` |
| `--from-step STEP` | carries a placement-only run of the same out folder on (section 6) | `--from_step STEP` |
| `--watch` | v++ runs under the watcher (section 5); needs `--mem-floor-mib F` | the same v++ line, run by `hw/watch_link.py` |
| `--mem-floor-mib F` | the guard's floor, MiB of MemAvailable; required with `--watch`, no default | - |
| `--threshold N` | the judge's threshold, NxN; its default is the ruled one (section 4) | - |
| `--end-after-min M` | with `--watch`: a build the guard paused that stays under the floor M minutes is ended | - |
| `--past-refusal` | with `--watch`: a refusal is written and the link goes on, for the record; with `--from-step`: a refused placement may be carried on | - |

The options are for `-t hw` alone. Each is refused by name if malformed, before any tool runs: `OPTION-UNKNOWN`, `OPTION-VALUE`, `OPTION-HW-ONLY`, `STRATEGY-ONE` (a list, not one name), `STRATEGY-WITH-STEP` (a strategy with `--place-only` or `--from-step`, which v++ would refuse, B27), `REFERENCE-WITH-STRATEGY` (under a strategy the run may not be `impl_1`, which is not read), `WATCH-NO-FLOOR`. A watched link that the watcher stopped ends `REFUSED: PLACE-CONGESTED: ...` (or `PLACE-UNREAD`, `GUARD-ENDED`, `WATCH-STOPPED`), exit 1, with a manifest and no image. A watcher killed outright ends the script with `WATCH-DIED` and the session the build may still be running in, and no manifest.

## 4. The judge after placement, and its rule

    python3 hw/judge_place.py <runme.log> [--ended] [--threshold N]

It reads an implementation run's `runme.log`, or its text so far, and says one of four things. **NOT-YET**: placement has not ended and the caller has not said the build is over. **PASS**: placement has ended and the placer's table is read, with no global region at or above the threshold. **PLACE-CONGESTED**: a global region is at or above it, in the directions named. **PLACE-UNREAD**: placement has ended, or the build is over, and no table can be read. The two refusals are the build's own names, as `MANIFEST-HASH` is, not the definition's (the lead's ruling).

**The rule, the lead's DECISION** (lead.md, 11:48, B2): refuse on a global estimate of 64x64 or more in any direction. Every one of the five links that routed had at most 32x32 global in every direction, and each of the two that did not route had 64x64 in two directions or more (B1). The long and short estimates are reported and refuse nothing. Place 46-14, the placer's warning that the design is highly congested, is counted and refuses nothing: it came in three of the five that routed (B4). Place 30-746's estimated WNS is reported, for track D's tie-break.

**The threshold enters as a parameter:** `threshold` of the function, `--threshold N` of the judge, of the watcher and of `hw/build.sh`. Its default is `RULED_THRESHOLD = 64` in `hw/judge_place.py`, with the ruling in its comment. Every verdict, the watcher's record and the manifest name the threshold used. A run under another needs no change of code.

**What it reads** (B5): the text after the log's last `Command: place_design`, or the whole text if there is none (an excerpt). Placement has ended at `place_design completed successfully`, `place_design failed`, a line beginning `place_design: Time`, `ERROR: [Common 17-69] Command failed`, `ERROR: [Common 17-39]`, a later `Command: ` line, or `Exiting Vivado`. A last line without its newline is not read as an end. The table is the `[Place 30-612]` line and the lines after it that begin with `|` or ` _`. Its columns are found by the header's names, Global, Long and Short, so another order is read by name. Its rows are found by their first cell, North, South, East or West, in any case and any order. Each cell must be NxN with the two numbers equal, each direction there once with all three cells, and the table there once. Anything else is unread, never passed.

**The nine links,** worked by hand from their tables (`vectors/bld/links.json`) and held by the test (B3): f9477c5 and 5db05d9 PLACE-CONGESTED; 31aaec1, its sweep's f150 and f200, 9bf71d7 and e67967d PASS. 3fa9b2b, stopped by the lead inside placement's initialisation, is NOT-YET on its log alone and PLACE-UNREAD once the build is over. 955284c, whose placer could not place every instance, is PLACE-UNREAD from its log alone.

## 5. The watcher, the stop and the guard

    python3 hw/watch_link.py run --out DIR --temp-dir DIR --vpp-log FILE --floor-mib F [--threshold N]
                                 [--end-after-min M] [--past-refusal] [--judge-only] -- v++ ...
    python3 hw/watch_link.py selftest

**The session.** The watcher starts v++ itself, with `start_new_session`, so v++ calls setsid before it runs. Its session's id is its own pid, known without a search, and the session holds v++ and every process it starts, and nothing else: not `hw/build.sh`, not the watcher, not the shell that started the build. That was the lead's ruling, question 1; the brief had it beside v++. `hw/build.sh` waits on the watcher and survives a stop to write its manifest. **Each signal goes to one pid,** and only after that pid's `/proc/<pid>/stat` is read again and shows that session and a live state (a zombie has ended), its `/proc/<pid>/status` shows the watcher's own uid, and it is not the watcher's own pid.

**Its loop,** every 30 s: MemAvailable from `/proc/meminfo`; the guard; the judge, on `<temp-dir>/link/vivado/vpl/prj/prj.runs/impl_*/runme.log`. The first verdict that is not NOT-YET is written to `<out>/judge.txt`. When v++ exits, the log is judged once more as ended, if nothing was written.

**The stop, on a refusal,** unless `--past-refusal` (written, and the link goes on) or `--judge-only` (a placement-only run, which ends at placement of itself). To each pid of the session, SIGTERM and then SIGCONT to any still there (a paused process takes the TERM only once it runs). The session is listed again every 5 s for 120 s, and any new pid gets the same. Then SIGKILL to any left, and each pid checked gone: `ALL-GONE`, or `STOP-INCOMPLETE` with the pids left. The watcher exits 10.

**The guard.** Below the floor every pid of the session is sent SIGSTOP and checked in state T. The pids and the command that resumes them are written: `GUARD-PAUSED ... to resume: kill -CONT <pids>`. **The guard never sends SIGCONT:** the lead resumes, reads MemAvailable first, and checks each pid with `ps -o pid,stat -p <pids>`. At or above the floor it does nothing. A resume it sees is written, `GUARD-RESUMED-SEEN`, and the next sample under the floor pauses again. A process that joins the session while the guard holds it paused is paused too, at the next sample under the floor (`GUARD-PAUSED-MORE`). With `--end-after-min M`, a build paused by the guard that has stayed under the floor for M minutes since its pause is ended, by the stop above, and the watcher exits 11: DEBRIS-M's term of 2026-11-27 is ten minutes (B17). Memory back at the floor restarts the minutes. Without the option a paused build is never ended. The floor the lead runs is 8,192 MiB (B16); it is given on every command line and has no default.

**Its records:** `<out>/watch.log`, appended, whose first line is `WATCH-SESSION <sid> ...` (the session to pause or stop by hand, trap 24: `ps -s <sid>`), then a line a sample and each action with its pids and time; `<out>/judge.txt`; v++'s own output in `--vpp-log`. **If it dies:** an error in a sample is written and the loop goes on, and ten in a row stop the build (exit 12). A watcher that ends in Python any other way than v++'s exit, a SIGTERM to it among them, stops the build in its `finally` first. A watcher killed outright leaves v++ running unwatched in its session (limit 3).

## 6. The placement-only mode, and what `--from_step` can do

`hw/build.sh hw <MHz> <out> --place-only` adds `--to_step vpl.impl.place_design` to v++, keeps everything else, expects no image, and writes `undertone_hw.place.manifest.txt`. That manifest holds the judge's verdict on the placement as ended, the table, Place 46-14's count, the WNS estimate, and the placement's files in the run's folder: each `*_placed.dcp` and `*_placed.rpt` by name, bytes and SHA-256, or `placed_dcp: none found`. Under `--watch` the watcher is given `--judge-only`.

**What UG1393 2022.2 says, READ, in our words** ("v++ General Options", and "Using -to_step and Launching Vivado Interactively"; B6): `--to_step` runs the link through a named step and stops. `--from_step` starts it again at a named step and skips what intermediate results already cover. Both are sequential options that need the same project directory as the run that stopped, and `--to_step` needs `--save-temps`, which the build passes. An optional step must be enabled before either names it. `--reuse_impl` makes the image from an implemented checkpoint without implementing. **What the guide does not say** (B7): whether `--from_step` at a step after placement opens the placed design or runs the implementation run again from its start. A full link writes no placed checkpoint (B8), but `--to_step vpl.impl.place_design` does: the lead's track A3 placed 5db05d9 again so, and found `impl_1/level0_wrapper_placed.dcp` (B9). So no hook of ours writes one, and the place manifest's `*_placed.dcp` listing finds v++'s own. The same run placed exactly as round 5's link of that tree had, cell for cell of the table, and the judge refuses it (B22).

**So the mode is built to tell:** `hw/build.sh hw <MHz> <out> --from-step STEP`, STEP `vpl.impl.phys_opt_design` or `vpl.impl.route_design`, on an out folder with a placement-only manifest. It refuses unless that manifest's verdict is PASS (or `--past-refusal`), its `impl_options` line is this call's, and the folder's `.xo` has its `xo_sha256`: `FROM-STEP-NOT-PLACED`, `FROM-STEP-OPTIONS`. It skips packaging and runs v++ with the same arguments and `--from_step STEP`. **The check:** the implementation's `runme.log` keeps the placement-only run's Vivado session and adds the resumed run's after it. So the manifest reads the log's last session, after the last `Exiting Vivado` that more text follows. `from_step_replaced` is `yes` if that session holds a `Command: place_design`, `no` if not, `unread` if there is no log. `from_step_reused` is that session's `Command: open_checkpoint` of a `_placed.dcp`, the evidence that the placement was reused, or `none`. If yes, the placement was paid twice and the mode saves nothing. **On the box it was reused** (B24): the round's split, carried on by `--from-step vpl.impl.route_design`, opened `level0_wrapper_placed.dcp` and placed nothing, and closed at 100 MHz. That run's manifest said `yes`, which counted the first session's `Command: place_design`; the fault is mended.

## 7. The manifest's fields

After today's fields, unchanged, in this order: `mode`, `impl_options`, `floorplan`, `floorplan_sha256` (or none), `strategy`, `reference_dcp`, `reference_sha256`, `synth_jobs`, `watch` (off, or its floor, minutes and flag), `from_step`, `vpp_exit`, `xo_sha256`, `impl_run` (the run's folder: `impl_1`, or the one `impl_*` with a log). Then the clocks: `kernel_clock_requested_mhz` and `kernel_clock_achieved_mhz` (xclbinutil's "System Clocks", `ulp_ucs_aclk_kernel_00`), and `system_clocks`, what that section holds: `filled` (every entry named, as a full link's), `blank` (every entry nameless), `mixed`, `empty` or `absent`. **The image of the round's `--from-step` link has a blank System Clocks** (B25): two nameless entries of type `CT_UNKNOWN`, Default Freq 0 MHz, where the full link of the same tree fills it (requested 100, achieved 100). On such an image the requested and achieved fields stay `unread`, and nothing fills them from elsewhere. `system_clocks: blank` marks the image as one whose System Clocks v++ did not write. It says nothing of the clock the image runs at: `kernel_clock_mhz` (Scalable Clocks, DATA_CLK) gives 100 on both, and whether XRT and the shell run a from-step image at that clock is the card's to show. Then `hbm_clock_mhz` ("Scalable Clocks", `hbm_aclk`), `hbm_clock_asked: the platform's, not read`, and `clocks_selected` (v++'s `[v++ 60-1230]` line, as printed). Then the judge's lines as `hw/judge_place.py` prints them, read again from the run's log with the link over: `judge_verdict`, `judge_detail`, `judge_threshold`, `place_estimate` (four lines), `place_46_14`, `place_wns_estimate_ns`, and `judge_source`. Last come the watcher's `watch_event` lines from `watch.log`, `from_step_replaced`, `from_step_reused`, `placed_dcp`, `placed_report` and `incremental_lines` (how many lines of the log name incremental implementation, the placer's own phase "PBP: Discrete Incremental" aside, which every log of ours prints twice with no reference, B23: evidence for `--reference`, read, not judged). Today's `kernel_clock_mhz` (DATA_CLK, whole MHz) stays as it is. On e67967d's text the new readers give 100, 93.9 and 382, and on 9bf71d7's 100, 100 and 450 (B13). `--no-image` (a placement-only run, or a link the watcher stopped) writes `none` for the artifact, its hash, its size and its clocks. `hw/manifest.py` refuses some of the build's options without the rest. **Today's `tree_sha256` now leaves Python's bytecode out** (any `__pycache__` folder and `.pyc` file), and `hw/build.sh` and `hw/ooc.sh` set `PYTHONDONTWRITEBYTECODE=1` for every Python they start. On the box the watcher's import of `hw/judge_place.py` had written `hw/__pycache__/judge_place.cpython-312.pyc` into the tree, and the manifests of the round's two images took it in (B26). A clean tree hashes as it did.

## 8. The out-of-context check for a new block

    nice -n 19 bash hw/ooc.sh <module> <MHz> <s16x1|s24x3|none> <out> [--clock-port NAME] [--file F ...]

It synthesises one module alone for the U50's part, as the lead's runs of [SYN-learn](../studies/SYN-learn.md) did by hand, and prints its utilisation and its WNS. **The profile's** `SAMPLE_BITS` and `CHANNELS` are read from `spec/constants.py`'s `PROFILES`, never retyped; `none` passes no generic. **The sources** are the `--file`s given, or else the kernel's list read from `hw/package_kernel.tcl`. **The clock** is one port, `clk` unless named, at 1000/MHz ns; inputs and outputs are unconstrained, so only paths from a register to a register are timed. `hw/ooc.tcl` synthesises at most 4 threads and stops by name unless the port and the clock are each one: `OOC-NO-CLOCK-PORT`, `OOC-NO-CLOCK`. Then `hw/manifest.py ooc` prints the utilisation's rows (LUTs, LUTs as memory, registers, CARRY8, F7 and F8 muxes, block RAM tiles, URAM, DSP slices) and the design's WNS, TNS, failing and total endpoints and WHS, as printed, and one line `OOC-RESULT` with the module, the profile, the clock, the port, the commit and the sources' hash. On the lead's own reports of `learn` under s16x1 at 10 ns its readers give SL10's figures (B18). Its refusals: `OOC-MODULE`, `OOC-CLOCK`, `OOC-PROFILE`, `OOC-NO-FILE`, `OOC-NO-TREE`, `OPTION-UNKNOWN`, `OPTION-VALUE`, `OOC-FAILED`.

## 9. What the lead runs on the box, in order

Each run is booked, at nice 19, one job at a time, from an export of BLD's merged commit.

1. `python3 hw/watch_link.py selftest`. It starts its own sleeping processes in two new sessions and holds the pause, the stop and the never-resume with real setsid and signals. It prints `SELFTEST-PASS`, or what failed. It uses no Vivado, and is run before the first live link.
2. `python3 hw/judge_place.py --ended <runme.log>` on each implementation log still on the box. It reads only. Track A3's placement of 5db05d9, copied back, has had it on this desktop: PLACE-CONGESTED (B22).
3. `nice -n 19 bash hw/ooc.sh learn 100 s16x1 <out>` against SL10. The run SL10 reports took 10 min 51 s (B19). Its memory was not recorded.
4. **A placement-only run of the round's tree, with the judge and the guard live:** `setsid nohup nice -n 19 bash hw/build.sh hw 100 <out> --place-only --watch --mem-floor-mib 8192 --end-after-min 10 --synth-jobs 8 > <log> 2>&1 < /dev/null &`. Its time is ESTIMATE, from the plan's L7 (B20). MemAvailable fell 21.9 to 24.1 GB in the first 17 min of each of round 5's links (the plan, L10). It is not before 19:00 on 2026-11-27 (the lead's ruling).
5. `--from-step vpl.impl.route_design --watch ...` on that folder if it passed, for `from_step_replaced`.
6. Track D's `--reference <routed dcp>` trial, W6, in wave 3.

**What the lead ran, 2026-11-27 and 28** (lead.md 19:08 to 08:22): item 1, `SELFTEST-PASS`; item 2, every log's verdict as its fixture; then track D's three placement-only trials of the merged tree (split, pin, none). Under the split the trial passed, its `--from-step vpl.impl.route_design` closed at 100 MHz, and a full link of the same tree closed at 100 MHz too. No guard line came in any run. A fourth trial, no floorplan with `--strategy`, was refused by v++ at its start (B27). Item 3 is not yet run.

**Item 6, W6, the lead's, 2026-11-28 09:10:14 to 12:23:42** (lead.md 09:11, 11:22 and 12:30; B28). It was a full link of a small change with `--reference` the routed checkpoint of the split's full link, and the rest of its options as that link's.
- **The change:** `lead/w6-incr` at `d41d15b`, never merged, never loaded on the card. A free-running count of clocks is read at the kernel block's unmapped addresses, where r6 reads zero.
- **The reference reached Vivado** (limit 6). v++ was handed `run.impl_1.INCREMENTAL_CHECKPOINT=<dcp>`, and the implementation ran `read_checkpoint -incremental` on it, at reuse mode High. 99.92% of the cells and 99.76% of the nets were reused, and the manifest counted 34 lines that name incremental implementation, where the full link had 0.
- **The image closed at 100 MHz,** asked for and achieved, with `system_clocks: filled`. Its kernel clock's WNS was +0.028 ns, with 0 failing endpoints of 284,909; the HBM clock was 450. These are the reference's own figures. The judge passed it.
- **3 h 13 min 28 s, against the full link's 4 h 00 min 29 s,** under a load average of 27 to 36 here and 27 to 30 there. One run each, so what the load accounts for is not shown:
  - Routing saved 53 minutes: 25 min 35 s against 1 h 18 min 31 s.
  - Optimisation and placement saved nothing: 1 h 03 min 55 s against 1 h 01 min 30 s. `place_design` alone halved, but reading the reference took 28 minutes.
  - Synthesis and linking, and the bitstream, were as before.
- **The manifest's `tree_sha256`** is a clean export's hash of `d41d15b`, 9bbd7edf..., by `hw/manifest.py` run on the desktop: the bytecode fix held (B26).

## 10. The tests and their controls

- **The judge** (`tests/test_bld_judge.py`): the nine links. The controls, each a fault planted in a copy made inside the test:
  - one direction at 64x64 and the rest low (refused, naming it alone), and two (both named);
  - the rows in another order, the columns in another order (the global column found by its header);
  - Place 46-14 alone (PASS, counted);
  - placement ended with no table (unread);
  - the table cut half way: NOT-YET while not ended, unread when ended;
  - long or short at 128x128 with global low (PASS);
  - a direction twice or missing, a cell not square or missing, two tables, no header (each unread);
  - only the last placement read;
  - every prefix of six logs, cut every seventh character and at the end line's last character: NOT-YET until the end of placement's line, then the verdict worked by hand;
  - each of the seven lines read as the end of placement, alone after a table, gives the verdict, and without it NOT-YET;
  - the threshold moved to 32, 65 and 128 moves the verdicts;
  - the command line's exit codes.
- **The watcher** (`tests/test_bld_watch.py`), over a `/proc` the test writes for real processes it starts:
  - the stop ends the session's two and signals neither the other session's process, the other uid's, nor the watcher;
  - a process that joins during the stop is stopped;
  - one that ignores TERM is killed after the bound: 120 s and a listing every 5 s by default, which is how the watcher's own stops call it, pinned both called alone and through a refusal; one that cannot be killed is written `STOP-INCOMPLETE`;
  - the guard pauses below the floor and the session alone, does nothing at or above it, never sends CONT over a fall and a rise, sees the lead's resume and pauses again, ends after M minutes only when asked, and restarts the minutes when memory comes back;
  - a refusal is written and stopped, and passed with `--past-refusal`;
  - a placement-only run is judged and nothing stopped for it;
  - the loop starts v++ in a new session and exits 0, 10, 11 or 12 as it should;
  - a watcher that cannot go on, or is ended from outside, stops the build first.
- **The build** (`tests/test_bld_build.py`), under stub tools in a copy of `hw/`:
  - with no option, 2ea88d1's records and files, for hw and hw_emu;
  - each option's effect on v++'s arguments and the manifest's call;
  - `--watch` runs the same v++ line under the watcher, and each watch option reaches it;
  - a refusal by the watcher ends refused with a manifest and no image, for each of its three exits, which the stub watcher takes from `hw/watch_link.py`'s constants, and a test ties those constants to the literals `hw/build.sh` branches on;
  - a watcher's exit of 128 or 129 is one that died, `WATCH-DIED` and no manifest, and 127 is read as v++'s, `LINK-FAILED`;
  - `--from-step`'s refusals and its packaging skipped;
  - every malformed option refused by name before any tool runs, `--strategy` with `--place-only` or `--from-step` among them (B27);
  - every Python the build starts is asked to write no bytecode, where 2ea88d1's script asked nothing.
  - **The controls:** each option's own line taken out of a copy of the script, alone, fails its check; and a manifest argument put before today's last is caught.
- **The manifest** (`tests/test_build_manifest.py`): the new readers on two links' text; every new field after today's with its value; each field taken out alone reported (the control); the options recorded; no image and the placement's own manifest; `from_step_replaced` yes, no and unread; the box's from-step log read as a placement reused, and a control in which its resumed session places again (B24); `system_clocks` blank, filled, mixed, empty and absent, the asked and achieved fields `unread` on the blank image (B25); a tree with bytecode in it hashing as the clean tree (B26); a refused placement and the incremental count; a run folder that is not `impl_1`; the out-of-context readers.
- **The floorplan** (`tests/test_krnl_floorplan.py`): `hw/floorplan_split.tcl` held as 70e3956's test held it, its code to that file's hash (B21). Also `--floorplan split`'s hook inside the branch for -t hw, `none` with no hook, and the choice by `--floorplan`, with nineteen plants. The learn hook's three build plants are restated for the script's new text, the same faults.
- **The check for a new block** (`tests/test_bld_ooc.py`), under a stub Vivado: the generics read from the definition (a control changes the copy's s16x1 and sees it reach Vivado), the period, the sources given or read from `hw/package_kernel.tcl` (a control drops one there), the figures printed, each refusal, and `hw/ooc.tcl`'s order and its two stops, as text.

## 11. Limits

1. **The rule is fitted on nine links of one design's family,** all Vivado 2022.2, all one platform, on two strategies' worth of placers at most. A link unlike them may route at 64x64 or fail at 32x32. A layout of the table that differs, or a placer that prints no 30-612, is unread, which refuses the link. `--past-refusal` exists for a refusal that looks wrong.
2. **The judge reads text.** A table laid out as this one is but meaning something else would be read. It sees nothing after placement.
3. **A watcher killed outright** (SIGKILL, the out-of-memory killer) leaves v++ running unwatched in its session. `hw/build.sh` then says `WATCH-DIED` with the session and writes no manifest. The lead stops or pauses the build by hand (trap 24), by the session at the head of `watch.log`.
4. **The watcher's tests here have no real session.** The sessions are a `/proc` the tests write, over real processes. STOP and CONT are recorded, not sent, and TERM and KILL end the real processes through Windows. Real setsid and signals are held only by `selftest` on the box. Nothing sees a process that leaves the session by calling setsid itself; none of Vitis's did in round 5 (BELIEVED, from the lead's stops by session).
5. **The guard samples every 30 s,** and memory can fall faster between samples. A pause keeps the memory already taken (trap 24). MemAvailable is the whole box's, other users' included.
6. **The reference checkpoint's passage through v++ is shown once** (B28, W6): on one small change, at one tool version, it reached the implementation and was reused at reuse mode High. What it saves on a larger change, or on one away from the reference's placement, is not shown. **A strategy's run name** stays BELIEVED (B11), and `--reference` with `--strategy` is refused for that reason. `--from_step`'s continuation is shown once (B24): at `vpl.impl.route_design`, on one placement, it opened the placed checkpoint. Another step or another tool version is not shown, and `from_step_replaced` reads each run as it comes.
7. **The HBM clock asked for is not read anywhere.** No option asks for it, and the platform's figure is not in the image's info. The manifest says so.
8. **The packaging step is not watched,** nor guarded: the watcher starts with v++. `-t hw_emu` takes no option.
9. **`hw/build.sh`'s tests run the shell under stubs:** they hold what the script hands each tool, not what v++ or Vivado do with it. The box's shell is not this desktop's. Each run they read is declared once and run once, eight side by side, in a tree of its own; the paths of that tree are compared as `<tree>`, so a fault that shows only in a tree's own path is not seen.
10. **The out-of-context check measures a module alone,** its inputs free, synthesis's delays, as SYN-learn's limits say; it decides nothing. A module that takes no `SAMPLE_BITS` or `CHANNELS` must be run with `none`.
11. **The fixtures of round 3's five links are lines `reports/a1b.txt` printed on the box** with `grep` and `cut`, not the logs themselves; their sources' SHA-256 are as that report gives them.
12. **Under `--from-step` the watcher judges the placement already in the log, at once.** The resumed run's `runme.log` begins with the placement-only session's text, so the live judge reads that placement within seconds of its start (d-split's `watch.log`, line 257: started and judged at 21:14:54, PASS). A resumed run that placed again would be judged on the earlier placement, live. `from_step_replaced` says afterwards whether it did.
13. **`system_clocks` reads text, not the image's metadata itself.** `blank` is what xclbinutil printed for the one from-step image there is. Whether every from-step image's System Clocks is blank, and whether XRT runs such an image at its DATA_CLK, are not shown (BELIEVED, lead.md 00:04: XRT sets the clocks from Scalable Clocks).
14. **Four readings of the mended manifest are held by no test** (VBLD's narrow pass on BLD-2: each planted alone, every test passed). Each could be undone unseen:
    - `last_session` taking the last of three or more Vivado sessions, where no fixture has more than two;
    - `from_step_reused` counting only an `open_checkpoint` of a `_placed.dcp`, where no fixture opens another checkpoint;
    - `from_step_reused` read in the last session only, where the one fixture gives the same line read whole;
    - `system_clocks: none` in a manifest with no image, which no test reads.
    *Added by the lead at the merge.*

## 12. Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| B1 | The global estimates at placement, north, south, east, west: f9477c5 16, 32, 64, 64; 5db05d9 64 in all four; 31aaec1 32, 16, 32, 16; f150 32, 16, 32, 32; f200 16, 32, 16, 32; 9bf71d7 16, 16, 8, 16; e67967d 16, 8, 8, 16 (each NxN). 3fa9b2b and 955284c printed none. f9477c5 and 5db05d9 did not route; the five others did | READ | each link's implementation `runme.log`, Place 30-612: round 5's four from their `logs.tar` in round 5's folder, round 3's five from this round's `reports/a1b.txt`; `vectors/bld/links.json`; outcomes from the plan, L1 to L6 | those logs |
| B2 | Refuse on a global estimate of 64x64 or more in any direction | DECISION | the round's ledger, lead.md, 2026-11-27 11:48 | the lead's ruling |
| B3 | The judge gives f9477c5 and 5db05d9 PLACE-CONGESTED; 31aaec1, f150, f200, 9bf71d7 and e67967d PASS; 3fa9b2b NOT-YET alone and PLACE-UNREAD ended; 955284c PLACE-UNREAD | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_bld_judge.py` | that command |
| B4 | Place 46-14 came once in each of f9477c5, 5db05d9, 31aaec1, f150 and f200, and not in 9bf71d7 or e67967d | READ | the same logs, by `grep -c 'Place 46-14'` (round 5's) and `reports/a1b.txt` (round 3's) | those logs |
| B5 | In each of the seven logs with a table, the Place 30-612 line comes after `Command: place_design` and before `place_design completed successfully` | READ | the line numbers in `vectors/bld/links.json` | those logs |
| B6 | UG1393 2022.2: `--to_step` stops after a named step and `--from_step` starts at one, in the same project directory, with `--save-temps`; an optional step must be enabled first; `--reuse_impl` packages an implemented checkpoint | READ | UG1393 2022.2, "v++ General Options" and "Using -to_step and Launching Vivado Interactively", read on 2026-11-27 (BLD's ledger, 12:03) | the guide |
| B7 | UG1393 does not say whether `--from_step` after placement keeps the placement | READ | the same pages | the guide |
| B8 | A full link writes no placed checkpoint: the only checkpoint e67967d's implementation wrote is the routed one | READ | e67967d's impl `runme.log`, lines 2402 and 2403, the only lines naming a checkpoint written | that log |
| B9 | `--to_step vpl.impl.place_design` with `--save-temps` leaves a placed checkpoint on disk: v++ exited 0 and left `impl_1/level0_wrapper_placed.dcp`, 228,593,121 bytes | MEASURED | the lead's track A3, `box/box_a3.sh` and `a3_steps.sh` in the round's folder, on the box, 2026-11-27 12:35:04 to 13:53:05; its `ls -la` of `*placed*.dcp`; the round's ledger, lead.md 13:54 | the next placement-only run |
| B10 | In project mode the run property INCREMENTAL_CHECKPOINT names the reference checkpoint for incremental implementation | READ | UG904 2022.2, "Using Incremental Implementation in Project Mode", read on 2026-11-27 | the guide |
| B11 | v++ passes `run.impl_1.INCREMENTAL_CHECKPOINT=<dcp>` through `--vivado.prop` to the implementation run | BELIEVED | v++ passes a run property this way: `hw/link.cfg`'s `prop=run.ulp_undertone_krnl_1_0_synth_1...`, which e67967d's command line shows as `--vivado.prop` (its `undertone_hw.xclbin.info`, Command Line) | W6's trial |
| B12 | The floorplan's `--linkhook.do_first` runs inside the implementation's own Vivado, just after `_full_place_pre.tcl` | READ | 9bf71d7's impl `runme.log`, lines 925 and 927 | that log |
| B13 | e67967d's image: kernel clock requested 100 MHz, achieved 93.9, HBM 382; 9bf71d7's: 100, 100 and 450 | READ | each image's `undertone_hw.xclbin.info`, lines 37 to 70 (`vectors/bld/info-*.txt`); `python -m pytest -q -p no:cacheprovider tests/test_build_manifest.py` reads them so | those files |
| B14 | The watcher signals only the given session's live processes of its own uid, never itself; the guard never sends SIGCONT | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_bld_watch.py`, on this desktop, over a `/proc` the test writes | that command; `python3 hw/watch_link.py selftest` on the box |
| B15 | With no option `hw/build.sh` hands package, v++ and emconfigutil what 2ea88d1's did, and the manifest's call only gains arguments at its end | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_bld_build.py`, under stub tools | that command; the first link under round 6 |
| B16 | The floor the lead runs is 8,192 MiB | DECISION | the round's ledger, lead.md, 2026-11-27 12:05 (cft-fp256's floor, entry 11:57) | the lead's ruling |
| B17 | DEBRIS-M's terms: a job the guard paused that stays under the floor for 10 minutes is ended; each job at -jobs 8 or fewer | READ | the round's ledger, lead.md, 2026-11-27 11:48 | DEBRIS-M's lead |
| B18 | The lead's out-of-context synthesis of `learn` under s16x1 at 10.000 ns: 19,668 LUTs, 3,814 as memory, 26,557 registers, 12 DSP slices, WNS +5.747 ns, 0 of 79,706 endpoints failing | READ | `docs/studies/SYN-learn.md`, SL10; its reports in round 5's `syn-t/out` (`vectors/bld/ooc-*`) | those reports |
| B19 | SL10's run took 10 min 51 s: 03:36:51 to 03:47:42 on 2026-11-26 | COMPUTED | `docs/studies/SYN-learn.md`, SL10's times; 03:47:42 less 03:36:51 | arithmetic |
| B20 | A placement-only run of the learner's kernel takes about 1.5 to 3 h | ESTIMATE | the plan, L7: round 5's placements ended 1:26:18 to 2:59:30 after each link's start | that run |
| B21 | `vectors/bld/build-2ea88d1.sh` is `hw/build.sh` at 2ea88d1, SHA-256 3e239b0a...; `hw/floorplan_split.tcl` without BLD's paragraph is 70e3956's `hw/floorplan_learn.tcl`, SHA-256 7cb315df... | MEASURED | `git show 2ea88d1:hw/build.sh` and `git show 70e3956:hw/floorplan_learn.tcl`, each through `sha256sum`; tests/test_bld_build.py and tests/test_krnl_floorplan.py hold both | those commands |
| B22 | Track A3's placement of 5db05d9's tree: Place 30-746 WNS 0.035, Place 46-14 once, global 64x64 in all four directions, long 64, 64, 32, 32 and short 64, 32, 64, 64, as round 5's link of it; the judge gives it PLACE-CONGESTED, with and without `--ended` | MEASURED | `python hw/judge_place.py --ended <runme.log>` on the log copied back to the round's folder, `reports/a3/` (SHA-256 6d0e7d5a...), on this desktop, 2026-11-27 13:55; round 5's from B1 | that command |
| B23 | Every implementation log of ours prints "Phase 2.1.1.3 PBP: Discrete Incremental" twice, with no reference checkpoint: round 5's four and track A3's | READ | each impl `runme.log`, by `grep -n -i incremental`: lines 999 and 1000 (f9477c5), 996 and 997 (9bf71d7), 994 and 995 (e67967d), 993 and 994 (5db05d9), 1000 and 1001 (A3) | a log with a reference checkpoint |
| B24 | The round's split, carried on by `--from-step vpl.impl.route_design` on the box, reused its placement: its `runme.log` holds two Vivado sessions, the first exiting at line 1321 and the second beginning `Command: open_checkpoint level0_wrapper_placed.dcp` at line 1334, with no `Command: place_design` after it; the manifest written then said `from_step_replaced: yes`, and `hw/manifest.py` now reads it as `no`, with that line as `from_step_reused` | READ | d-split's runme.log in `reports/d-split/d-split-logs.tar` (77a346a6...), its SHA-256 90e3910e...; `vectors/bld/d-split-from-step.txt`; `python -m pytest -q -p no:cacheprovider tests/test_build_manifest.py`; the round's ledger, lead.md 00:04 | that log |
| B25 | The from-step image's "System Clocks" is two nameless entries, `CT_UNKNOWN`, Default Freq 0 MHz; the full link's of the same tree names `ulp_ucs_aclk_kernel_00`, requested 100, achieved 100; DATA_CLK is 100 MHz in both | READ | each image's `undertone_hw.xclbin.info`, lines 37 to 62 and 37 to 70 (`vectors/bld/info-d-split.txt`, `info-d-split-full.txt`), in `reports/d-split/` and `reports/d-split-full/` | those files |
| B26 | `hw/manifest.py`'s `tree_hash` of a clean extract of f437835 is 1c2e183a...; with a file planted in `hw/__pycache__` the old code's hash moves (aee692cc...) and the new code's does not (1c2e183a...) | MEASURED | `git archive f437835` extracted into BLD's scratch folder; `python -B -c` of `manifest.tree_hash('.')` with each code; on this desktop, 2026-11-28 08:32 | that command |
| B27 | v++ 2022.2 refuses `--vivado.impl.strategies` with `--to_step` or `--from_step` on `vpl.impl.*` steps: `ERROR: [v++ 82-3861]`, at the start of the no-floorplan trial asked with a strategy, which went no further (its exit code is in no file copied back; *restated by the lead at the merge, from VBLD's narrow pass*) | READ | `reports/d-none-strategy-link_hw.log` (2e0606cb...), line 2 (`vectors/bld/vpp-82-3861.txt`); the round's ledger, lead.md 06:21 | v++'s own help |
| B28 | W6: `hw/build.sh hw 100 <out> --watch --mem-floor-mib 8192 --end-after-min 10 --synth-jobs 8 --floorplan split --reference <the split's full link's level0_wrapper_routed.dcp, 2b3be730...>` on `d41d15b`.<br>- **What ran:** 09:10:14 to 12:23:42, 3 h 13 min 28 s, exit 0, no guard line, MemAvailable at least 21,157 MiB. `read_checkpoint -incremental` of the reference, at reuse mode High, with cells 99.92% and nets 99.76% reused, and `incremental_lines` 34.<br>- **v++'s tasks:** linking 1 h 04 min 35 s; optimisation and placement 1 h 03 min 55 s; routing 25 min 35 s; bitstream 36 min 51 s. Vivado's own: `read_checkpoint` 27 min 57 s, `place_design` 26 min 27 s, `route_design` 27 min 11 s.<br>- **The full link of the split** (no reference), for the same tasks: 1 h 03 min 11 s; 6 min 38 s and 54 min 52 s; 1 h 18 min 31 s; 34 min 56 s; 4 h 00 min 29 s in all.<br>- **The image:** f40d65bf..., 45,302,555 bytes; kernel clock 100 asked and achieved; WNS +0.028 ns with 0 failing of 284,909; HBM 450 | READ | `reports/d-w6/` in the round's folder: `d-w6-logs.tar` (0220f2e1...) with `link_hw.log`, the manifest, `watch.log`, the implementation's `runme.log` and the routed timing summary; `d-w6.log` (4dd7d8f6...). The full link's from `reports/d-split-full/` | another incremental link |
