# The registers that close the learner's kernel at 100 MHz

Written by parcel RTL-T in round 6, 2026-11-27, on the round's plan (`docs/plans/R6-routing-build-and-clock.md`, track C) and Logan's word that day, "Leave 100MHz as the goal clock for now". The design was ruled by the lead on 2026-11-27 (the round's ledger, `lead.md`, entry 12:21). Labels are those of [the design](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

**What a pass here is evidence of:** that with these registers in, every score record, refusal, count and register word of every bench is the model's, and what it was before them, under both profiles, in simulation. It is not evidence that the kernel closes at 100 MHz: nothing here has been synthesised, placed or linked, and what a link must show is section 5. Nothing here is evidence about sensitivity.

## 1. Why

Round 5's learner image, e67967d, ran at 93.9 MHz: at 10 ns its kernel clock's worst slack was -0.649 ns, with 10,494 endpoints failing (R1). The lead read every path with less than 0.5 ns of slack from its routed checkpoint, 17,437 of them; each spans both SLRs (R2). Grouped by their ends, they are four kinds:

| | from | to | failing | what it is |
|---|---|---|---|---|
| P1 | `u_core/ctl.wcode10`, a DSP | the write enables of `coef_a`, `coef_b`, `hid_*`, `out_*`, `shp_*`, `commit_at`, `commit_lo` | 6,599 | configure's word count, `n_rows * shp_taps + ...`, through the compare with the written word and `wcode`, to every register a write can set |
| P2 | the kernel's `bus_addr_reg` | the same enables | 3,476 | the write's decode, through learn_port's mux and `wcode` |
| P3 | `bus_addr_reg` | `u_learn`'s `peak`, `cp_k`, `is_*`, `wr_n`, `got_n`, `eng`, `db_p*` and others | 392 | the learner's naming of an update, through `make` |
| P4 | `u_learn/t1_reg` | `u_learn/acc_k_reg` | 27 | a label-1 window's judgement, `j1 + T == idx_n`, with the core's taps and next index in it |

The worst path (the plan's L11) crosses between the SLRs three times. It passes through cells under `u_learn`, where synthesis merged the core's compare with learn_port's mux on the learner's written word, so the floorplan that pinned `u_learn` to SLR1 pinned that part of the core's check there too (R3).

## 2. Where things are

| what | where |
|---|---|
| configure's view of the shape, one clock ahead (2a) | `rtl/core/core.sv`: `shape_faults`, the block `pre`, `pre_*` |
| a shadow word's store, one clock after it is taken (2b) | `rtl/core/core.sv`: `wb_*`, the first lines of `ctl`'s body |
| the core's port registered (1a) | `rtl/krnl/undertone_krnl.sv`: `p_*`, the block `core_port`, `c_*`; `S_RD_WAIT` |
| the learner's copy of the bus (1b) | `rtl/krnl/undertone_krnl.sv`: `lb_*`, set beside each `bus_*` assignment |
| the core's views, registered on the learner's side (1c) | `rtl/krnl/undertone_krnl.sv`: the block `learner_views`, `lv_*`, `lt_take`, `l_next`, `l_commit` |
| the benches | `rtl/tb/bench_rtlt_core.py` (on `core_small`), `rtl/tb/bench_rtlt_krnl.py` (on `undertone_krnl`) |
| their rows and 16 mutants | `rtl/tb/benches.toml`, the four rows `rtlt-*` at the end |
| learn.sv's reads that 1c leans on, held by its text | `tests/test_rtl_t_learn_reads.py`, in the gate's first size |

No line of `rtl/learn/learn.sv` or `rtl/learn/learn_port.sv` changes. The tops `learn_small` and `learn_chain` hold the learner and learn_port to the clock, and everything here is either outside them or invisible at the core's port. There is no change to the definition and none to the host's protocol.

## 3. The core: two registers in its checks

### 3.1 Configure's view of the shape, one clock ahead (2a)

What a `configure` reads of the shape, its eleven shape checks (PROFILE_UNKNOWN to SHAPE_ROWS), its row count, its row table and its word count, is made at every edge into registers (`pre_*`). Each is made from the shape **as that edge leaves it**: each shape register, or the word a shape write gives it at that edge, or zero under reset. A `configure` at the next edge reads those registers, which hold exactly what the old lines computed from the shape registers then.

- **A shape write is taken exactly when the core is STOPPED.** Of the names a write can be refused under, every one but two is gated by another offset. REGISTER_ACCESS cannot fire, since a shape offset is aligned and known. SWAP_SHAPE is `!stopped`. So `wcode == 0` for a shape write is `stopped`, and `pre` uses that condition (`go`) with the offset.
- **The word count is made at narrow widths:** the rows at `clog2(B_FILTERS x CHANNELS + 1)` bits, the taps at `clog2(B_TAPS + 1)`, the filters and units at theirs. It equals the 32-bit count of round 2 whenever WEIGHT_COUNT can be named. An operand outside its width is past its build's bound, and then SHAPE_TAPS, SHAPE_FILTERS or SHAPE_HIDDEN is named before WEIGHT_COUNT. The count is stored in `cfg_words` only when nothing is named.
- **The text of the eleven checks is kept** in the function `shape_faults`, so krnl-first's mutant `takes-one-tap-past-its-advertisement` still applies, once.
- **Under reset `pre` is made from zero,** the shape the reset leaves. A reset of several clocks would make it so anyway, from the cleared registers at its second edge. A reset of one clock does not, so `configure_after_each_shape_write` resets a configured core for one clock and configures it at the very next edge (PROFILE_UNKNOWN, the shape being zero), and the mutant `pre-not-zeroed-under-reset` fails there. Through the kernel no host can configure so soon: `krn_reset` holds the chain for five clocks, and a host's operations are at least 3 clocks apart (R6).

**What it moves:** nothing at the core's port. `core_host.write_many`, which every core bench loads with, writes the last mask and then `configure` on consecutive clocks, so every load holds 2a at its tightest edge.

### 3.2 A shadow word stored one clock after it is taken (2b)

A `shadow_data` word's checks, counters (`ld_*`) and choice of bank are made at the edge that takes it, as before. The word, its place and its banks go into `wb_*`, and are stored at the next edge.

**Why nothing can see it.** A word taken at edge E is stored at E+1, and read from E+2.
- **Before the start** it goes into both banks. No frame is taken while LOADING. `start` lands at E+1 at the earliest, its first frame at E+2, and that frame's products are made at E+3.
- **While running** it goes into the shadow. A word is taken only when no commit is pending and the shadow is not closed, so no frame in flight reads that bank, and a frame taken at E or E+1 reads the active one. The earliest swap is a commit at E+1 and its frame at E+2, which reads the bank at E+3.
- **A write in the clock of a commit** (a swap's own edge): no word can be taken there. A set begun before the commit was whole, and none can be begun while it is pending, so a word there is refused, SWAP_PENDING on an unbroken stream (core.md, limit 4) and WEIGHT_COUNT otherwise. What can be taken at a swap's edge stores nothing: `shadow_begin` on a sparse stream, or under a pool of 1 a commit.
- **A reset** at E+1 clears the banks and `wb_v`. The word is lost, and before 2b that reset cleared it too. *The clear of `wb_v` alone cannot be seen:* the reset clears `wb_a` and `wb_b` as well, so a `wb_v` that outlived it would store into no bank. What is seen is a staged word whose banks outlive the reset (the mutant `staged-write-survives-reset` keeps all of `wb_*`).

**The core's latency stays eleven clocks.** No register is on the score path. `latency_is_eleven_clocks` and `one-stage-longer` are as they were (core.md, C3).

## 4. The kernel: the boundary, registered both ways

### 4.1 The core's port, one clock after learn_port's choice (1a)

learn_port's choice at an edge (`p_*`: the host's access, or the learner's write) is registered (`c_*`). The core takes at each edge what learn_port chose at the edge before, in the same order, one an edge. learn_port still judges hold and intercept at the bus's own edge, with that edge's frame, so which host writes are held back, `lrn_refusal` and `lrn_early` are as before at every clock. The kernel's read now waits one clock more (`S_RD_WAIT`) before it takes the four blocks' words. Each block's `reg_rdata` holds until its next read, so the source's, the injector's and the learner's words are still there.

**What it moves, against what the brief named:**
- **A host write against the host's next read.** Host operations on the bus are at least 3 clocks apart, by the kernel's state machine (R6); under the benches' AXI4-Lite master they are 5 (R14). A read goes through the same register, so at the core it follows the write.
- **When the learner's set lands, against the commit that takes it.** Both pass learn_port and then the one register, in order. The hold drops two clocks after the learner's last word at the earliest, so a commit it lets through lands at least two clocks after that word.
- **A commit at `commit_at`.** The swap is at the frame `commit_at`, as before. The commit's own checks (SWAP_INDEX, SWAP_PENDING, SWAP_EPOCH, WEIGHT_COUNT) are made at the edge it lands, one clock later against the frames. That is the host's write arriving one clock later, which a host cannot choose anyway: the outcome is the model's for the index at which it lands. Every kernel bench states a window of indexes for each operation, or a margin, and none was changed (section 6).
- **The learner's counts and refusals.** The learner reads state the core's writes change (`partial`, `running`, the commit, the shape) one clock later than before. It reads it only at a host's naming, which lands at least 3 clocks after any other host operation, or at least 2 clocks after its own last word, by which time `partial` has fallen.
- **A reset:** `chain_rst` clears `c_*`. An operation caught there is lost, where before it landed and the reset cleared it.

### 4.2 The learner's copy of the bus (1b)

`lb_valid`, `lb_we`, `lb_addr` and `lb_wdata` are set beside `bus_*` at each of their assignments. They carry `keep`, so that synthesis does not take the two for one. The learner and learn_port read the copy; the source, the injector and the kernel's own decode read `bus_*`. The two are equal at every clock, so nothing moves. The copy exists so that it can sit with the learner while `bus_*` sits with the rest.

### 4.3 The core's views, on the learner's side (1c)

The core's wide views reach the learner through registers on its side (`lv_*`), each the view as it stood before the last edge, and `lt_take`, the frame the core took at that edge:
- `l_next = lv_next + lt_take` **is the core's next index at every edge.** The index rises only by a frame taken, and `start` writes 0 over a 0, since no frame is taken before the start.
- `l_commit = lv_commit && !(lt_take && lv_next == lv_commit_at)`, `lv_commit_at` and the five shape views **are the core's at every edge but the one after the core took a commit's upper word or a configure.** The learner reads the commit and its index only in `pend_n`, and `pend_n` only in `x_pending`, at a host's naming (`tests/test_rtl_t_learn_reads.py` holds that text). It reads the shape only while the core runs, or at a naming. A naming lands at least two clocks after the core took any host operation.
- `running`, `partial` and `closed` stay direct, each one bit. `running` must be exact at a frame the clock after `start`, which a host can make in principle.

## 5. What a link must show, which a simulation cannot

All of this is BELIEVED; this parcel cannot run Vivado. In the routed timing of the kernel's clock (DATA_CLK, CLAUDE.md trap 20), look for:

1. **No path into `u_core/coef_a_reg`, `coef_b_reg`, `hid_a_reg`, `hid_b_reg`, `out_a_reg` or `out_b_reg` that starts anywhere but `u_core/wb_*_reg`.** Those paths should be 4 logic levels or fewer, with the data's or the enable's one crossing, and I expect over +3 ns of slack (R8).
2. **The multiply of configure's count feeds only `u_core/pre_words_reg`.** `ctl.wcode10` should start no write enable's path. I expect over +2 ns.
3. **The core's checks start at the kernel's `c_valid_reg`, `c_we_reg`, `c_addr_reg` and `c_wdata_reg`.** They end at `wb_*`, `shp_*`, `cfg_*`, `ld_*`, `commit_*`, `refusal`, `next_index`, `epoch`, `running` and `loading`. That is 13 levels or fewer, and I expect +1 to +3 ns if `ctl` and the `c_*` registers sit in one SLR.
4. **learn_port's paths end at `c_*_reg`:** 6 levels or fewer, with up to two crossings (`v_running` and `inj_valid` into `take`). I expect over +3 ns.
5. **P3, from `lb_*_reg` into `u_learn`'s `make`,** 17 levels as learn.sv has them, with no crossing at their start if `lb_*` sits with the learner: about +0.5 ns. That is the thinnest margin here.
6. **P4, `u_learn/t1_reg` to `acc_k_reg`,** 20 levels, with the taps and the next index now local: about +1 ns. If it still fails, it is a path inside learn.sv, of another kind, and goes to the lead.

**What the floorplan should put where** (the lead's ruling, Q3: the registers stay in the kernel's top, under their prefixes):
- with `u_core`: the cells `c_valid_reg`, `c_we_reg`, `c_addr_reg[*]`, `c_wdata_reg[*]`, the pattern `c_*_reg*` in the kernel's top;
- with `u_learn`: the cells `lv_*_reg*`, `lt_take_reg` and `lb_*_reg*` in the kernel's top;
- learn_port's few LUTs (`u_port`) are best with `u_learn`, beside `lb_*` and the learner's own output registers.

As written, none of them is in any pblock. Trap 23 says to hold a floorplan by the primitives' pblocks.

## 6. The benches and the mutants

**Existing, unchanged, that hold these changes:**
- every core bench, under 2a and 2b at their tightest, since every load and stream is written back to back;
- `bit_identity_swap_on_the_edge`, `commit_orders` and `shadow_closes_and_opens` (refused at 6, taken at 7): the core's port semantics to the clock;
- `learn_small`'s and `learn_chain`'s every test: the learner and learn_port to the clock, over the core with 2a and 2b;
- every kernel row, `krnl-learn` above all, each operation inside its window: 1a, 1b and 1c on the real flow;
- `host-first`: the library's swap and its margins.

With these changes in, the whole stage on a copy gives every one of them the same verdict, and every one of their mutants' evidence files the same lines, word for word, as the baseline at 2ea88d1 (R10).

**New, `bench_rtlt_core.py` on `core_small`, rows `rtlt-core-s16x1` and `rtlt-core-s24x3`:** `configure_after_each_shape_write`, `stream_then_start_at_once`, `stream_then_commit_at_once`, `reset_with_a_word_in_flight` and `writes_at_the_swaps_edge`, as its docstring lists them.

**New, `bench_rtlt_krnl.py` on `undertone_krnl`, rows `rtlt-krnl-s16x1` and `rtlt-krnl-s24x3`:** `write_then_read_at_once` and `boundary_at_every_clock`, as its docstring lists them.

**The mutants, and where each one's evidence fell** (R11):

| mutant | the brief's | row | where its evidence fell |
|---|---|---|---|
| `precheck-one-clock-stale`: `pre` made from the shape before the edge | a register that holds its stale value one more clock | rtlt-core-s16x1 | `configure_after_each_shape_write`, case 0 (the sample bits one off, written last): 0 latched where PROFILE_UNKNOWN, 1 |
| `staged-enable-late`: the store a clock later than the word it stores | an added register's enable one clock late | rtlt-core-s16x1 | `stream_then_start_at_once`, record 5 (the build's 6 taps, less one), the score: the stream's first word, at delay-line position 5, never stored |
| `staged-write-survives-reset`: `wb_*` not cleared by reset | a reset in the middle | rtlt-core-s16x1 | `reset_with_a_word_in_flight`, record 5, the score |
| `narrow-count-taps`, `-filters`, `-rows`: that operand of the narrow count one bit narrower | (2a's widths) | rtlt-core-s16x1 | `configure_after_each_shape_write`, case 37 (every operand at its bound, the build's units, its own count): WEIGHT_COUNT, 0x10, where 0 |
| `narrow-count-hidden`: the units one bit narrower | (2a's widths) | rtlt-core-s16x1 | the same test, case 1 (the base shape, two units): WEIGHT_COUNT where 0 |
| `pre-not-zeroed-under-reset`: `pre` made from the shape before a reset, not from zero | a reset in the middle | rtlt-core-s24x3 | the same test, case 50 (a one-clock reset, `configure` at the very next edge): 0 where PROFILE_UNKNOWN, 1 |
| `staged-write-dropped-at-a-commit`: no store when a commit is at the store's edge | a write dropped in the clock of a commit | rtlt-core-s24x3 | `stream_then_commit_at_once`, record 27, the commit's own index, the score: the set's last word, the head weight, lost |
| `set-lands-after-its-commit`: the store four clocks after the word, not one | the set landing after the commit that should take it | rtlt-core-s24x3 | the same test, record 27, the score: the last coefficient read before it was stored |
| `port-enable-late`: `c_valid` a clock after `c_addr` and `c_wdata` | an added register's enable one clock late | rtlt-krnl-s16x1 | `write_then_read_at_once`, word 0 (`shape_sample_bits` read back): 0 where 0x5A00 |
| `view-next-uncompensated`: `l_next = lv_next` | (1c) | rtlt-krnl-s16x1 | `boundary_at_every_clock`, the short run, sample 1,421: `l_next` 0 where 1, the edge after the first frame |
| `view-commit-uncompensated`: `l_commit = lv_commit` | (1c) | rtlt-krnl-s16x1 | `boundary_at_every_clock`, the main run, sample 22,303 of 23,324: the commit 1 where 0, at the edge after the swap |
| `learner-bus-misses-an-assignment`: `lb_*` not cleared at a write's end | (1b) | rtlt-krnl-s16x1 | `boundary_at_every_clock`, before any run, sample 4 of 16: `lb_valid` and `lb_we` still 1 the edge after the write |
| `host-write-after-its-read`: writes to the core nine clocks after the bus, reads one | a host write landing after the read that follows it | rtlt-krnl-s24x3 | `write_then_read_at_once`, word 0: 0 where 0x5A00 |
| `read-not-waited`: no `S_RD_WAIT` | (1a's read) | rtlt-krnl-s24x3 | `write_then_read_at_once`, word 0: 0 where 0x5A00 |

Each mutant's evidence was read against the record or word it names, in the runs of R11. The last, `pre-not-zeroed-under-reset`, and its case came from the verifier VRTLT's finding (lead.md, 13:48): a mutant of its own that removed that zeroing survived the bench as first written, whose resets were all of several clocks. Two were made longer than first written, and both are recorded:
- **`host-write-after-its-read` holds a write nine clocks.** With five it survived: cocotbext-axi's master puts its next operation on the bus 5 clocks after a write (R14), so a write held fewer clocks than that still reaches the core first.
- **Two of the kernel's mutants first failed for another reason:** the load's own assertion came before the words were held. `write_then_read_at_once` now holds the stopped core's words before the load.

**No existing mutant was re-expressed.** Every `old` text in the manifest that names these files is kept, and each still applies once. The five that edit text near these lines are `coefficients-newest-first`, `takes-one-tap-past-its-advertisement`, `refuses-nothing`, `learn-port-bypassed` and `learner-word-not-read`; each one's evidence is the baseline's, word for word (R10).

## 7. Run time, and a figure elsewhere that moves

**These four rows**, on a copy holding them alone with 11 of their mutants: 14 tests in 4 runs, 5,530 records and 11 mutant runs, 166 s of runs summed and 83 s of the stage's wall time, six at a time. The longest run was `rtlt-krnl-s24x3`'s own, 77 s (R12).
- Each core mutant took 2 s on the copies of R11 and R12. Those runs went six at a time on a desktop shared, as far as I know, with cft-fp256's work (B0461, B0467) and the other parcels' gates. In the verifier VRTLT's second size, among every other row, the narrow-count mutants took 3 to 4 s (R16).
- `boundary_at_every_clock` samples 27,378 falling edges under s16x1 and 78,010 under s24x3.

**The whole stage on a copy** took 7 min 41 s at 2ea88d1, and 6 min 35 s with these changes but none of these rows (R10), on a desktop other work shares. **The gate's second size took 19 min 31 s** on cb395bc, rtl-benches 532 s of it and model-tests 489 s, and about 19 minutes in VRTLT's run on its clone (R15).

**host.md, row H4,** quotes the span of a swap in simulation in clocks, from `bench_host`'s line `HOST-SWAP-TIMING`. Every core read now takes one clock more, and the swap's span holds two reads, so the span moves: 457 to 459 clocks under s16x1 and 657 to 659 under s24x3. The next index read after it is 84 where it was 85 under s16x1, and 71 as before under s24x3 (R13). host.md is HOSTP's and the lead's; the lead updates H4 at the merge (lead.md, 12:21).

## 8. Limits

Each is stated by the behaviour it concedes.

1. **One simulator,** Icarus Verilog 12.0. Nothing here is synthesised, placed or linked, and no clock is claimed: section 5 is BELIEVED.
2. **1a moves every core operation one clock later against the frames.** A host cannot choose the clock an operation lands at, and the outcome is the model's for the index at which it lands. A bench whose operation sat at its window's edge would have failed by name, and none did. An operation that a host lands at a window's edge, on the card, may land at the next index rather than this one; the host's margins are its protocol's, not this parcel's.
3. **1c's exceptions are held at every clock on two runs**, by `boundary_at_every_clock`, and by learn.sv's text. They are not held on every stream. A second reader of the commit views by another name (an alias wire) is not seen by the text test.
4. **The order of the learner's last word and a commit at the clock is not drivable on the kernel.** At the kernel's rate the learner's last word comes about 2,400 clocks before the hold lets any commit through (R7). The core cannot tell whose word it is, so the order is held on `core_small` with the host's words (`stream_then_commit_at_once` and its two mutants), and on the kernel by construction (one register, in order) and by `boundary_at_every_clock` (`c_*` is `p_*` of the edge before).
5. **`set-lands-after-its-commit` shows a store four clocks late, not two or three.** Between the commit at the clock after the last word and its swap's first read there is room for a store up to three clocks late, so a store two or three clocks late is not a fault this bench could see: it would be right.
6. **A word at a swap's own edge is driven on an unbroken stream only**, where it is refused SWAP_PENDING. On a sparse stream it is refused WEIGHT_COUNT, and no test here drives that.
7. **Whether Vivado keeps `lb_*` apart from `bus_*`** (`keep`), and where it puts `lv_*`, `lb_*` and `c_*`, is the link's to show (section 5).
8. **The learner's own cones (P3, P4) stay as learn.sv has them.** If they fail without their crossings, the only cuts left are inside learn.sv, where `learn_small` and `learn_chain` hold every clock: a change there is the lead's to rule.
9. **Four conditions in these lines no test can remove and see.** Each is there to keep its register's meaning exact, and none can change an outcome:
   - `go`'s `!running` and `!loading` in `pre`: while the core is not STOPPED no `configure` is taken until a reset, and the reset makes `pre` anew from zero;
   - `chain_rst` clearing `c_*`: under reset learn_port chooses nothing, so `c_valid` is 0 at the next edge either way;
   - the reset's clear of `wb_v` alone: the reset clears `wb_a` and `wb_b` too, so a `wb_v` that outlived it would store into no bank (VRTLT's (a)4: a mutant of its own adding that clear back to a clone without it survived);
   - and, under the kernel's rate, the ordering of the learner's last word before a commit (limit 4).
10. **Nothing here is evidence about sensitivity.**

## 9. Register

"The stage on a copy" is `python tools/check_rtl.py rtl-benches --root <a copy> --state <a folder>`, run inside the copy, which holds this tree's `spec`, `model`, `learn`, `rtl`, `tools`, `docker`, `vectors`, `stats` and `host`. The copies are in the parcel's scratch folder, not the tree.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| R1 | e67967d's image: at 10 ns the kernel clock's worst slack was -0.649 ns, 10,494 endpoints failing, and it ran at 93.9 MHz | READ | `docs/rtl/krnl.md`, K37 and K39; the plan, L5 | that report |
| R2 | 17,437 paths with less than 0.5 ns of slack, 10,494 of them failing; each spans both SLRs; by start 6,599 at `u_core/ctl.wcode10`, 3,868 at `bus_addr_reg`, 27 in `u_learn`; by end 10,075 in `u_core` and 419 in `u_learn` | READ | the round's `reports/a2/a2-e67967d-summary.txt` and `paths.tsv`, the lead's (lead.md, 12:07) | that checkpoint's timing |
| R3 | The worst path runs from `u_core/ctl.wcode10` through `cfg_words` cells, then cells under `u_learn` named for the core's `coef_a`, to the enable of `u_core/coef_b_reg[367][10]`, crossing between the SLRs three times | READ | the plan's folder, `reports/links-r5-evidence.txt`, its last section | that report |
| R4 | Of the 10,494 failing paths, P1 is 6,599 from `u_core/ctl.wcode10` into `u_core`, P2 3,476 from `bus_addr_reg` into `u_core`, P3 392 from `bus_addr_reg` into `u_learn` and P4 27 from `u_learn/t1_reg` to `acc_k`; no failing path starts or ends anywhere else | COMPUTED | `paths.tsv` of R2, its rows with slack below 0 counted by the start's and the end's block with awk, 2026-11-27 12:54 | a recount |
| R5 | A shape write's only reachable refusal is SWAP_SHAPE, so it is taken exactly when the core is STOPPED | COMPUTED | `rtl/core/core.sv`'s `x_*` lines, read one by one; `configure_after_each_shape_write` and the mutant `precheck-one-clock-stale` | a shape write refused under another name |
| R6 | Two host operations on the kernel's bus are at least 3 clocks apart: a write taken at one edge, its answer at the next, and the next read on the bus taken at the third after | COMPUTED | `rtl/krnl/undertone_krnl.sv`'s state machine, S_IDLE, S_WR, S_B, S_RD | a bus trace |
| R7 | At the kernel's rate under s16x1 the learner's last word comes about 2,400 clocks before the hold lets a commit through | COMPUTED | learn.md L2 (2,699 clocks from the make to the last write) and L3 (5,100 clocks in F - 1 frames): 5,100 - 2,699 = 2,401, the make being at u or u + 1 | a run's log |
| R8 | Section 5's slacks | BELIEVED | this parcel's reading of the RTL; no tool run | the link's routed timing |
| R9 | No mutant text in the manifest stopped applying: 206 before these rows, 222 with them, each `old` once in its file when its turn comes | MEASURED | a script of the parcel's scratch folder, `mutants_apply.py`, run at the tree's root, 2026-11-27 12:24, on core.sv's changes alone, "206 mutant(s) read, 0 not applying"; 12:56, on every change and these rows' first 11 mutants, "217 mutant(s) read, 0 not applying"; 12:58, with the four narrow-count mutants, "221 mutant(s) read, 0 not applying"; and 13:50, with `pre-not-zeroed-under-reset`, "222 mutant(s) read, 0 not applying" | the stage's MUTANT-DOES-NOT-APPLY |
| R10 | With 2a, 2b, 1a, 1b and 1c in and the manifest as at 2ea88d1, the stage gives every bench the same verdicts and every evidence file the same lines as at 2ea88d1: 316 tests in 34 runs of 30 benches, 107,809 records and 219 mutant runs each time; 493 evidence and results files compared, 0 differences | MEASURED | the stage on a copy of `git archive 2ea88d1`, 12:27:47 to 12:35:28, and on a copy of this tree without its new benches, 12:37:27 to 12:44:02, the same OK line from each; then `evidence_diff.py` of the parcel's scratch folder over the two state folders, 12:44: "493 file(s) compared, 0 difference(s)" | the gate's second size |
| R11 | Each of the 16 mutants failed its test with a WORD mismatch where section 6's table says | MEASURED | the stage on a copy holding the four rows, 12:51:50 to 12:53:13: "11 mutant run(s) each failed as named"; on a copy holding `rtlt-core-s16x1` and the four narrow-count mutants, 12:58: "4 mutant run(s) each failed as named"; on a copy holding the two core rows and their ten mutants, 13:50:28 to 13:50:34: "10 test(s) passed in 2 run(s) of 2 bench(es); 730 record(s) identical to the model's, word for word; 10 mutant run(s) each failed as named"; each mutant run's evidence file read for its MISMATCH line | the gate's second size, its evidence under `verify/state/<run>/` |
| R12 | The four rows alone, with 11 of their 16 mutants: 14 tests in 4 runs, 5,530 records, 11 mutant runs; 166 s of runs summed, 83 s of wall time, the longest run 77 s. The four narrow-count mutants took 2 s each | MEASURED | the runs of R11: the first's OK line, its `runner.log` "ran" lines added, and `date` before and after; the second's "ran" lines; on a desktop other work shares | a rerun; another load |
| R13 | `HOST-SWAP-TIMING`: 457 clocks and next index 61 to 85 under s16x1, 657 and 60 to 71 under s24x3, at 2ea88d1; 459 and 61 to 84, 659 and 60 to 71, with these changes | MEASURED | the two runs of R10: `host-first`'s run logs, the line `HOST-SWAP-TIMING` in each | a rerun |
| R14 | Under cocotbext-axi's master, a host's next operation reached the kernel's bus 5 clocks after a write, in each of 89 and 97 operations | MEASURED | the run of R11: the line `RTLT-SPACING` of `write_then_read_at_once` in each profile's log, "a write to the next operation: 5 to 5 clocks" | a rerun |
| R15 | The gate's second size on cb395bc took 19 min 31 s, rtl-benches 532 s and model-tests 489 s of it, on a desktop shared with cft-fp256's B0461 and B0467 | MEASURED | run 20261127-125917-cb395bc, `timeout 1800 bash verify/run.sh --with rtl`, `date` 12:59:16 before and 13:18:47 after, and its stage lines | the next second size, timed |
| R16 | The verifier VRTLT's second size on its clone took about 19 minutes, rtl-benches 538 s; the narrow-count mutants took 3 to 4 s there | READ | lead.md, 13:48: run 20261127-132746-ef78b34 | that run's state |
