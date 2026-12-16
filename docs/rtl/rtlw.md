# The learner that whitens, in RTL

Written by parcel RTL-W in round 10, 2026-12-10, on the round's plan ([R10-v1.1-the-learner-that-whitens.md](../plans/R10-v1.1-the-learner-that-whitens.md)), which Logan approved that day ("Approved, along with longer training windows if needed"). It puts LRN-W's learner that whitens ([lrn-w.md](../model/lrn-w.md)) in the fabric, beside v1.0's learner ([learn.md](learn.md)) and its reset ([rtle.md](rtle.md), parts 2 and 5). Its design was ruled by the lead on 2026-12-10 at 07:20 (the round's ledger, `RTL-W.md`, the entries headed 07:17 and 07:20), with nine questions, RQ1 to RQ9, each answered as recommended except where this file says otherwise. Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure has a row in the register at the end (section 13).

**What a pass here is evidence of:**
- that the learner's records, refusals, counts and registers are the model's learner's with an order, word for word, under both profiles, in simulation, at orders 0, 1 and 2, on the streams the benches drive;
- that at order 0 the learner is v1.0's on those streams, with the whitening built beside it (order_max 2) and with it absent (order_max 0);
- that a whitened update at the definition's 128 taps finishes inside F at the chain's rate, on the stream that bench drives.

**It is not evidence about sensitivity.** The costs of section 9 are the lead's out-of-context runs of the kernel, and whether the kernel closes with this in it is a link's to say (CLAUDE.md, trap 31).

## 1. What it does

v1.0's learner makes the difference set D[c][k] = S1[k][c] n0 - S0[k][c] n1 and quantises it. In coloured noise that set is not the best one: round 9's colour try put the whitened filter 0.37616 above the frozen model, and the reset learner nowhere near it ([E2K-software.md](../studies/E2K-software.md)). LRN-W's learner estimates each channel's autoregressive law of order p from the label-0 windows it takes, and quantises the set whitened by that law. The fabric's learner now does the same, word for word:

- **The order is the host's,** written in `lrn_order`, 0 to the build's order_max (2 by the definition), at any time. An update takes the order in force when it is named.
- **The lag sums.** Every label-0 window taken adds its in-window lag products, lags 0 to order_max, to a sum a lag and a channel, whatever the order. The reset clears them with the sums.
- **At order 1 or 2 the update solves each channel's law** from a snapshot of the lag sums, in exact integers, and refuses WHITEN_LAW where the estimate is not positive definite or the rounded law not stationary. Otherwise it makes the whitened set Y, quantises it, and writes it to the core's shadow as v1.0 writes D.
- **At order 0 the update is v1.0's,** line for line (section 7).

## 2. Where things are

| file | what changed |
|---|---|
| `rtl/learn/learn.sv`, module `learn` | the parameter `B_ORDER_MAX`; the order's row (`ord`), its write and both reads; LEARN_ORDER at a write and at a naming; `upd_p`, the order at the naming; stage A of the lag products, beside the add; the engine's one new state, E_W; `upd_law` and WHITEN_LAW's latch at the finish. Four existing lines change: `x_access`, E_COPY's and E_BEGIN's next states, and `qlatch` |
| `rtl/learn/learn.sv`, module `learn_lags` (new, after `learn`) | the lag sums, their snapshot and their clear |
| `rtl/learn/learn.sv`, module `learn_whiten` (new) | the solve, the weights, pass A's peak and pass B's division |
| `rtl/learn/learn_rtlw.sv` (new) | two tops for the benches: `learn_small_w` and `learn_small_o0` (section 10) |
| `rtl/krnl/undertone_krnl.sv` | one line: `.B_ORDER_MAX(LEARN_ORDER_MAX)` on `u_learn` (RQ9). The default gives the same; the line says it |
| `rtl/tb/learn_host.py` | the latch takes every unmade update's name, WHITEN_LAW as well as QUANTISE_INPUT; `op_writes` and `expected_codes` know the order; `model_run` and `small_case` pass `order_max` through, and `small_case` a frame spacing |
| `rtl/tb/bench_krnl_learn.py` | `reset_words` knows `lrn_order` and `lrn_cap_order` |
| `rtl/tb/bench_rtlw_*.py` (new) | the benches of section 10 |
| `rtl/tb/benches.toml` | the `access` mutant re-expressed (section 11), and the new rows appended |
| `tests/test_rtlw_solve.py` (new) | the solve's finding of section 5, held in plain Python |
| `tests/test_rtl_r_manifest.py` | the count of rows on the kernel's sources, 14 to 16 with `rtlw-krnl-s16x1` and `-s24x3`, on the lead's ruling of 2026-12-10 11:05. The count is kept exact so that a new row is noticed, and the second size on e92fc32 noticed these (W20). The count of mutants on the kernel's two files is unchanged, since M13 edits `learn.sv` |

**The two new modules are in `learn.sv` (RQ1),** so that no existing row's `sources`, `hw/package_kernel.tcl` or `tests/test_krnl_packaging.py` changes. `learn` instances them under `generate if (B_ORDER_MAX > 0)`; with order_max 0 neither is built.

## 3. The rows

| row | what the fabric does |
|---|---|
| `lrn_order`, 0xD58, write | A word of 0 to `B_ORDER_MAX`, compared as 32 bits unsigned, is taken into `ord` at its edge. Any other is refused LEARN_ORDER (61), latched in `lrn_refusal`, and `ord` keeps its value: 3 and 0xFFFFFFFF (the model's -1) among them. Taken at any time, an update unfinished and the core stopped included: no other check applies to it, as the model's `order` has none |
| `lrn_order`, read | `ord`: the order the next update named takes, the model's `order_in_force` |
| its value at reset | 0 at `rst`. In the kernel `rst` is the chain's reset, so `krn_reset` clears it. The learner's own reset (`lrn_reset_at`) does not |
| the order at the naming | `upd_p` takes `ord` at the edge `lrn_update_at`'s upper word is taken. An update named at order p with 2p > T, T the running taps there, is refused LEARN_ORDER. It is checked after CORE_STOPPED, UPDATE_UNFINISHED, SWAP_SHAPE, SWAP_PENDING and SWAP_INDEX, as the model's `update` checks it last, and before v1.0's WEIGHT_COUNT (the `wcode` chain, read upward) |
| `lrn_cap_order`, 0xD5C | reads `B_ORDER_MAX`; a write is REGISTER_ACCESS |
| WHITEN_LAW (62) at the finish | latched in `lrn_refusal` at the finish, u + F with no write outstanding, as QUANTISE_INPUT is; `lrn_unmade` and `last_unmade` count it through v1.0's own lines |

## 4. The lag sums and the reset

**What.** For each taken label-0 window and each channel c, R_l[c] += sum_{k=l..T-1} x[k][c] x[k-l][c], for l = 0 to the build's order_max: the in-window products only, `model.whiten.lag_products`. The per-lag counts are not registers: lag l's is n0 (T - l), carried by u_l in r'_l = R_l u_l (section 5).

**How they are made, in the add's own clocks.** v1.0's add reads one tap of a taken window a clock, every channel at once. Stage A, in `learn`, latches the label-0 tap the add reads at an edge as x[k], with x[k-1] and x[k-2] behind it, zeroed at tap 0, so that no product crosses windows. `learn_lags` multiplies each lag and channel, holds the product a clock, and adds it to R at the next edge: three edges from stage A to R. The sums are registers, 3 x 3 x 86 bits under s24x3, with as many again for the snapshot (section 13, W6), so a clear is one synchronous reset on every bit.

**Each product carries two flags,** so that the scalar sums meet the rules v1.0's per-tap sums meet:
- **live,** the product may reach R. The reset's clear, `rc_on` (a register of `learn`, set from `rs_now` at E_r, the edge that takes frame r), makes every product in flight not live, and the window being added there not live past its tap 0. R is 0 after that edge whatever lands at it. So no product of a window begun before the clear reaches the cleared sums, a window v1.0 keeps for its copy among them.
- **q,** the product belongs to the update's snapshot.

**The snapshot Q is taken at the copy's first read, X**: `snap_w = (eng == E_COPY) && !cp_wait && (cp_k == 0)`. At X, Q is R as it stood before that edge, with the live product landing there. Every product in flight at X, and every later product of the window then being added, takes `q` from its live flag as it stood before that edge, and lands in Q after it. So Q holds the label-0 windows whose add began before the copy's first read, which is exactly what v1.0's copy holds of the sums; and a reset before that read clears them as it clears v1.0's sums. The solve waits until no product with `q` is in flight (`busy`).

**A DECISION against the design's item 2: q is decided at X, from the learner's own registers.** The design (ledger 07:17, item 2) set `q` a clock after the make, from the make, the on-time flag, `rs_now` and `rc_on` as they stood at the make's edge, applied one stage on. As built, `q` is decided at X, from `eng`, `cp_wait` and `cp_k` alone. The lead accepted the departure on 2026-12-10, between 07:56 and 08:32 (the ledger's entry of 08:32).
- **Why:** it is v1.0's own rule for the copy (the windows whose add began before the first read are the update's), so the lag sums and the sums cannot disagree about which windows an update holds; and it reads nothing of the core's next index, so no path runs from SLR0's views into the lag sums at all (rtle.md, section 16; CLAUDE.md, trap 31).
- **What holds it:** RTL-E's same-edge placements of the make, the reset and the add (rtle.md, sections 15 and 16), run again at orders 1 and 2 in `bench_rtlw_rtle.py`, and one placement of round 10's own, `a_label_0_window_at_the_make`: label 0 of u, the update's own window, being added at X, with and without a reset at u made while it is added. Each run is held whole against the model, so the law each update makes, and with it the snapshot, is the model's.
- **M17 restated on it:** the snapshot drops the window being added at X (`sa_q` and `sa_wq` given 0 at `snap_w`, where they take its live flag). M18: that window kept live after the clear (`rc_on`'s clear of `sa_wl` removed). Both must fail `a_label_0_window_at_the_make` (section 11).
- **What is not proved:** that rule against every placement. It is held on the placements the benches drive (section 12, limit 4).

**The clear crosses no SLR boundary.** `rc_on` and the stage-A flags are registers of `learn`, and `learn_lags` is under `u_learn`, in SLR1 by `hw/floorplan_split.tcl`. Stage A reads the same `dbuf` word the add reads at the same edge, so it adds no crossing either.

## 5. The solve

For each channel in turn, with T and p latched at the make (`learn_whiten`, in exact integers):

1. **r'_l = R_l u_l,** u_l = prod_{m=0..p, m != l} (T - m) (`model.whiten.scale`).
2. **The positive-definite check.** At p = 1, |r'_1| < r'_0. At p = 2, Delta = r'_0^2 - r'_1^2 > 0 and |N_2| < Delta, with N_1 = r'_1 (r'_0 - r'_2) and N_2 = r'_0 r'_2 - r'_1^2. Each is Levinson's E > 0 and |k_i| < 1 at its step, the common factor cancelling.
3. **One rounding:** A_1 = rhe(r'_1 2^F, r'_0) at p = 1, A_m = rhe(N_m 2^F, Delta) at p = 2, F = 24, half to even, made on the magnitude and then the sign.
4. **The triangle:** |A_2| < 2^F, A_1 + A_2 < 2^F, A_2 - A_1 < 2^F (A_2 = 0 at p = 1).
5. **The band's entries** G(l, M) = sum_{m=0..M} Alpha_m Alpha_{m+l}, l + M <= p, Alpha = (2^F, -A_1, -A_2).
6. **Under more than one channel,** E_c = r'_0 G(0,p) + 2 sum_{l>=1} r'_l G(l, p-l); w_c = rhe(E_min 2^F, E_c); and each entry is folded into w_c G, so that Y = w_c D_w with no multiplication more a value.

A failure at step 2 or 4, at any channel, is WHITEN_LAW: the engine stops, nothing is written, and the name is latched at the finish. An r'_0 of 0 (no label-0 window, or a channel's frames all zero) fails step 2 at once, so at p >= 1 with n0 = 0 the name is WHITEN_LAW and not QUANTISE_INPUT, as the model has it.

**The arithmetic units** are one iterative multiplier (an operand of at most 101 bits times a 17-bit limb of the other a clock) and one restoring divider (a quotient bit a clock), each used in turn, and shared by the law, the weights and pass B (RQ4). v1.0's 81/89-bit divider and its `peak` are left as they are, for order 0: widening them would have changed the search texts of existing mutants (`dividend-narrower`, `peak-narrower`).

**A finding, held by code: at p <= 2 the triangle on the rounded law refuses every estimate the positive-definite check refuses.** So in the fabric the check removed alone changes no output; the design keeps it, to stop before the divisions.
- **The argument** (the design's item 3, COMPUTED): where Delta > 0 and |N_2| >= Delta, |a_2| >= 1; where |r'_1| >= r'_0 at p = 1, |a_1| >= 1; where Delta < 0, the exact law is the step-up of a |k_1| > 1, outside the triangle by more than two roundings of a half can make up; and a zero divisor is answered by the restoring divider as all ones and one more, 2^26 in magnitude, which the triangle refuses.
- **The test,** `tests/test_rtlw_solve.py` (the lead's ruling on RQ6): every triple of lag sums in a small range at several T, and a seeded sample at the real widths (count_bits 32, T up to 128, both profiles) drawn uniformly, at the check's edges, near the triangle's edges and around a zero divisor. **What it calls the fabric is a Python restatement of this section's arithmetic, not `learn.sv`:** it reads nothing of the RTL, and its triangle is written from the model's inequality, so no fault in `learn.sv`'s text can reach it. It holds a property of the arithmetic the design chose. On each case, that restated outcome equals `model.whiten.law`'s, and wherever the check refuses, the same divisions without it fail the triangle. Four controls each plant one fault in the same search and find counterexamples: the triangle without its sum, without its difference, without |A_2| < 2^F, and a zero divisor answered 0. **8 passed** (W4). The cases reached are W5. That `learn.sv` makes this arithmetic is held by the benches and their mutants (sections 10 and 11), not by this test.
- **The model's side of the same finding is LRN-W's:** [lrn-w.md](../model/lrn-w.md), limit 12, as restated there: at p <= 2 the positive-definite test refuses nothing the rounded law's triangle would let through, except where a divisor is zero. Its control 4, `test_control_learner_whitens__the_positive_definite_test_removed_is_seen_only_where_a_divisor_is_zero`, sees the check removed only where a divisor is zero, as a ZeroDivisionError in the model. In the fabric there is no exception: the divider answers, and the triangle refuses. `bench_rtlw_learn.py`'s `zero_divisors` drives both zero divisors at order 2, r'_0 = 0 and Delta = 0, each WHITEN_LAW by the model.
- **So the fault "the singular estimate not refused" is planted as M5,** the check's failure taken as the zero law (white) instead of WHITEN_LAW (RQ6, section 11).

## 6. The pass

**Pass A** (E_W, from the copy): `learn_whiten` asks the engine for each value of D as v1.0's issue counters make it, and makes each value of the whitened set, D_w[i] = sum_{j} B[i][j] D[j] with B[i][j] = G(|i-j|, M), M = min(i, j, T-1-i, T-1-j, p-|i-j|), one product a clock (RQ3), so 2p + 1 clocks a value. Under more than one channel the entry is w_c G, and the value is Y = w_c D_w. It keeps the peak of |Y|. A peak of 0 is QUANTISE_INPUT, as v1.0's; otherwise the engine goes on to E_BEGIN, v1.0's `shadow_begin`.

**Pass B** (E_W again, from E_BEGIN): each value of Y is made again (RQ5: no memory for Y), and divided, |Y| COEFF_MAX by the peak, rounded half to even, then the sign. Each word is written through v1.0's write registers, on v1.0's waits. Then E_HEAD and E_END are v1.0's.

**A DECISION (RQ7): under one channel no weight is made, and D_w itself is quantised.** The model makes w = 2^F for a lone channel (E_min = E_c), so its set is 2^F D_w; the fabric quantises D_w. The sets are the same word for word: `quantise` compares twice the remainder with the peak, and the dividend and the peak both scale by 2^F (COMPUTED from `model.weights.round_half_even`). So the fabric's registers under one channel are narrower than the model's set and peak by F bits:
- **The model's widths** (`model.whiten.law_widths`, s16x1, count_bits 32, 128 taps, order 2): the set 157 bits signed, its peak 156, D_w ("whitened") 133.
- **The fabric's,** `learn_whiten`'s closed forms: Y = D_w in W_Y = 2F + 2L + 2N + S + 1 = 133 bits signed, the peak W_Y - 1 = 132, the quotient's dividend W_PK + 17 = 149. Under three channels W_Y gains F, and is the model's set, 165 under s24x3.
- `bench_rtlw_learn.py`'s `widths_are_the_models` reads both cases back from the design: under one channel against the model's `whitened` and `whitened - 1`, under three against its `set` and `peak`.
- No bench compares the fabric's Y with the model's 2^F D_w; only the sets, which are compared word for word (section 12, limit 10).

## 7. Order 0

**At order 0 every line of v1.0's engine runs as it is.** E_COPY, E_PEAK, E_BEGIN, E_DIVIDE, E_HEAD and E_END keep their text; only the next state out of E_COPY and out of E_BEGIN reads `upd_p`. What runs beside it at order 0 is stage A and `learn_lags`, whose sums no output reads at order 0, and which the reset clears. `learn_whiten` is idle: it starts only from E_W.

**The only differences a bench can see at order 0** are the two rows, and that a write of 0xD58 is taken where v1.0 refused it REGISTER_ACCESS. That is the definition's change. `bench_learn.py`'s HOLE moves from 0xD58 to 0xD60 by its own arithmetic, with no edit.

**How it is held, under both profiles:**
- **Every existing learner row, its expectations untouched.** They already are v1.0's cases on an order_max 2 build at order 0: `learn_small`, `learn_chain` and the kernel take the default order_max 2, and `lrn_order` is 0 from `rst`. **A failure of any of them at order 0 is a stop and a report, never a change to its expectation** (the lead's ruling). The only change to an existing bench file is `bench_krnl_learn.py`'s `reset_words`, taught the two rows.
- **`rtlw-o0-*`,** on `learn_small_o0`, a build at order_max 0: no lag sums, no whitening. LRN-B's four cases and LRN-D's two, by `bench_learn.py`'s and `bench_rtle_learn.py`'s own case lists, each held word for word against `Learner(..., order_max=0)`; and the rows at order_max 0, `lrn_cap_order` 0 and a write of 1 refused LEARN_ORDER.
- **`order_0_after_order_2`** in `rtlw-learn-*`: an update at order 2 made and committed, then order 0 and an update with the lag sums full, whose set is v1.0's (a learner at order_max 0 on the stream, asserted of the model).

## 8. Time

**The whitened update's clocks over v1.0's, at 128 taps** (the design's item 6, ESTIMATE): 320 to 450 under s16x1 at order 1, 650 to 780 at order 2; 1,085 to 1,470 under s24x3 at order 1, 2,130 to 2,520 at order 2. With v1.0's 2,699 and 7,819 ([learn.md](learn.md), row L2), the totals are 3,020 to 3,480 against 5,100 clocks in F - 1 frames under s16x1, and 8,900 to 10,340 against 15,300 under s24x3 (W12).

**Measured by `bench_rtlw_chain.py`** at the definition's bounds, the learner in the seam's chain at the chain's rate: `inside_f_at_order_1` and `inside_f_at_order_2`, each v1.0's `update_finishes_within_f` at that order, a commit at the last clock of u + F - 1 refused UPDATE_UNFINISHED and one at the first of u + F taken, the update asserted made by the model, and its clocks logged, LEARN-MARGIN-W, and asserted under F - 1 frames. **MEASURED** (step 3c, 2026-12-10 10:36:24 to 10:37:18; W12, W13):

| profile | order 1 | order 2 | F - 1 frames | the design's ESTIMATE |
|---|---|---|---|---|
| s16x1 | 3,140 clocks | 3,462 | 5,100 | 3,020 to 3,480 |
| s24x3 | 9,277 | 10,291 | 15,300 | 8,900 to 10,340 |

Each is counted from the edge the update was made at to the edge its last write was taken, as v1.0's L2 was. The order-2 runs leave 1,638 clocks (s16x1) and 5,009 (s24x3) of F - 1 frames.

**The margin's first reading at order 2 was void, and the assert now has a floor** (W19).
- In step 3a both order-2 lines read "made at next index 830, edge 1; done at next index 830, edge 1: 0 clocks", and the test passed.
- `inside_f_at_order_2` runs second in its simulation. Its watcher started on the first test's last state, with `upd_made` and `upd_done` both 1. Index 830 is that test's last frame, so the watcher took them for a make and a finish at its first edge.
- What still held then: the update inside F at order 2. The commit at u + F - 1 was refused UPDATE_UNFINISHED and the one at u + F was taken, with every record IDENTICAL. Only the count was void.
- The fix, two parts (the lead's ruling, 10:35):
  - The watcher is armed only once `upd_made` is seen low. `Chain.start` resets the design, so it falls there.
  - The assert also fails by name any count under a floor.
- **The floor's basis:** v1.0's update at 128 taps, 2,699 clocks under s16x1 and 7,819 under s24x3 ([learn.md](learn.md), row L2, MEASURED). A whitened update runs v1.0's units whole and then the solve and the band (section 6), so a count under that timed no update (BELIEVED, from the design). Every count measured since is above it.

Every unit is fixed-iteration, so the clocks do not depend on the data but for a refusal, which stops early, and the host's own accesses to the core's port, which delay the writes exactly as in v1.0. A bench's measure at 128 taps is therefore the worst case for its order and profile (BELIEVED).

## 9. Area

**MEASURED by the lead's out-of-context runs on 5013df8** (`hw/ooc.sh undertone_krnl 100 <profile>`, the whole kernel at 100 MHz, on amd-arc-box, 2026-12-10 09:55:44 to 10:27:31; W14). Each is set against round 9's run of the same tool on 3fb2ff5, v1.0's learner. Between those two commits the kernel's sources changed only in `learn.sv`, the kernel's one parameter line and the definition's package (READ, `git diff --stat 3fb2ff5 5013df8`). So the difference is the whitening's, with round 10's rows.

| | s16x1 | round 9 | s24x3 | round 9 |
|---|---|---|---|---|
| LUTs | 86,347 | 76,885 (+9,462, +12.3%) | 195,583 | 177,303 (+18,280, +10.3%) |
| registers | 69,322 | 64,142 (+5,180) | 143,056 | 133,852 (+9,204) |
| CARRY8 | 4,077 | 3,342 | 4,890 | 3,754 |
| DSP slices | 764 | 738 (+26) | 833 | 786 (+47) |
| BRAM tiles, URAM | 58, 48 | unchanged | 58, 48 | unchanged |
| WNS at 100 MHz | +4.012 ns | +4.002 ns | +3.991 ns | +3.991 ns |
| failing endpoints | 0 of 302,099 | | 0 of 527,755 | |

**The design's ESTIMATE was low on LUTs by about half.** It was about 5,500 LUTs, 4,700 registers and 19 DSP slices under s16x1, and 8,400, 8,400 and 42 under s24x3. Registers and DSP slices came out close to it; LUTs came out at about twice it.

**The concern is s24x3:** about 18,000 LUTs more on a kernel whose plain link of round 10 routed with +0.023 ns (the lead, 2026-12-10). Its placement in round 9 already had SLR1 at 80.94% of its CLBs ([krnl.md](krnl.md), K48). Whether the v1.1 s24x3 image routes is for a link to judge.

*Restated by the lead at round 10's close:* **the links have judged it, and both profiles closed at 100 MHz with this learner in the kernel.** `l-v11a`, s16x1 of d12f8e5, routed with 0 failed nets, WNS +0.055 ns, 0 failing endpoints of 740,636. `l-v11b`, s24x3 of d12f8e5, routed with 0 failed nets after a pause of 45 min 23 s in routing, WNS +0.045 ns, 0 failing endpoints of 964,080. Each image reads DATA_CLK 100 MHz: `img-v11a` and `img-v11b` ([krnl.md](krnl.md), round 10's rows K53 and K54; W24). These are build results. That the fabric computes the model's words is the card's to say, and v1.1's card day said it for the cases each image ran ([CARD-v11.md](../studies/CARD-v11.md)): v1.1's forms, the learner that whitens among them, on `img-v11a` alone; on `img-v11b`, S24C's day alone. Of v1.1's forms only s16x1's ran (CARD-v11.md, limit 1).

**Read the out-of-context pass as "no register-to-register path fails", and nothing more** (CLAUDE.md, trap 31). Under s24x3 the worst path's slack is round 9's to the picosecond, so it is not in the whitening's new logic. The widest single-clock steps are the divider's compare and subtract, 199 bits under s24x3 and 167 under s16x1, and the multiplier's accumulate, 202 and 169 bits. Out of context each has more than 3.99 ns of slack at 100 MHz (W15). In the kernel, across its SLRs, only a link can say.

## 10. The benches

**Every expectation is the model's:** LRN-W's `Learner` with the order in the script, run by `model.run`'s own loop on the stream the bench drives, and where a row drives LRN-W's vectors as written, the vector's own figures as well. Never this RTL. Each test's stream is made by a plain function, so the model's side of every test can be run without a simulator.

**Two new tops,** in `rtl/learn/learn_rtlw.sv` (RQ8), each `learn_small` line for line with the learner at other bounds:
- **`learn_small_w`:** 6 taps, count_bits 32, an update time of 3 frames, order_max 2: the bounds LRN-W's vectors were made at (`vectors/lrn-w/cases.json`), so their scripts and outcomes drive as written, and the registers are their real widths at N = 32.
- **`learn_small_o0`:** `learn_small`'s learner at order_max 0.

**The frame spacing, a stated limit.** A whitened update is not made inside 3 frames at the chain's rate on 6 taps. So `bench_rtlw_learn.py` drives a frame every FAST = 20 x C clocks, the chain's rate, except from u - 1 to u + F + 1 of each update its script names, where a frame comes every SLOW = 1,500 clocks (`spacing_for`; the design had 600 throughout, ESTIMATE). The update inside F at the chain's rate is `bench_rtlw_chain.py`'s alone, at 128 taps. `bench_rtlw_rtle.py` drives a frame a clock, as RTL-E's placements were written, with each commit LATE = 2,000 frames after its update.

| row | top | tests |
|---|---|---|
| `rtlw-o0-s16x1`, `-s24x3` | `learn_small_o0` | `lrn_b_cases`, `lrn_d_case`, `the_order_rows_at_0` (section 7) |
| `rtlw-learn-s16x1`, `-s24x3` | `learn_small_w` | `the_order_rows`; LRN-W's vectors W1 to W4 (`w1_order_1_by_hand`, `w2_order_2_and_a_tie`, `w3_the_refusals`, `w3b_three_taps`, `w4_the_reset_and_the_latch`), each as written under its own profile and with a counterpart under the other; `an_unmade_update_then_a_commit`; `the_triangles_edges`; `zero_divisors`; `order_0_after_order_2`; `widths_are_the_models` |
| `rtlw-rtle-s16x1`, `-s24x3` | `learn_small` (order_max 2) | RTL-E's six same-edge placements at orders 1 and 2, and `a_label_0_window_at_the_make` (section 4) |
| `rtlw-chain-s16x1`, `-s24x3` | `learn_chain` (order_max 2) | `inside_f_at_order_1`, `inside_f_at_order_2` (section 8) |
| `rtlw-krnl-s16x1`, `-s24x3` | `undertone_krnl` | `order_rows_through_the_kernel`: the two rows through the kernel's port, and `krn_reset` clearing `lrn_order`; `whitened_through_the_kernel`: `bench_rtle_krnl.py`'s reset flow at orders 1 and 2, held whole |

**The kernel bench's commit spacing, found too narrow in the container** (step 3a, 2026-12-10; W17).
- **Why it was 4 frames.** `bench_rtlw_krnl.py`'s first form put each commit 4 frames past its update's finish, C1 = U1 + F + 4 = 836. That spacing was copied from `bench_rtle_krnl.py`'s `reset_through_the_kernel`, the flow it extends. There the commit is the only operation in those frames, and the window it leaves the commit, [U1 + F, C1 - 2], is the commit's own.
- **What failed.** This bench adds `order(2)` after the first commit, in the same frames, with the window [832, 836]. Under s16x1 the host's commit, its refusal reads and clears, and the order's write took longer than that. The order landed at next index 837, five frames past the update's finish at 832. The test stopped by name before any record was compared. Under s24x3 the frames come more slowly, and it fit.
- **The fix.** Each commit now comes 24 frames past its update's finish, as `bench_krnl_learn.py`'s COMMIT_AT does: C1 = 856 and C2 = 1,368. The commit's window becomes [832, 854] and the order's [832, 856].
- **Why the model's outcome is unchanged.** The model takes an order at any time, an unfinished update included (`model/learner.py`, `order`), and the next update is written after the order. The model's side of the test reads 0 differences under both profiles.
- **What did not change:** the window check itself. It found the fault, as it is meant to (`krnl_learn_host.py`).

**An unmade update, then a commit** (EW's finding, passed on by the lead at about 08:20). After an update that makes no set, the store's shadow holds the set that was active before the last swap, so a commit then makes that set active again, not the last one made. On the card the host refuses that commit by name, but a bench drives the fabric directly. `an_unmade_update_then_a_commit` makes an update at order 1 (order 0 in the last run) and commits it, resets, names an update that makes no set, then commits again. The unmade update is WHITEN_LAW at order 1, WHITEN_LAW at order 2, QUANTISE_INPUT at order 1, and QUANTISE_INPUT at order 0. The records after the second commit are held word for word, and the model is asserted to make the start's set active at the end. v1.0's `quantise_input` (rows `learn-*`) commits after an unmade update too, but with no swap before it.

**The triangle's edges,** by streams worked by hand (`stream_triangle_edge`), not by a search: four odd squares, 8191, 8193, 8009 and 8371, sum to 2^28 - 4. From a_i = (o_i - 1) / 2, four label-0 windows give lag sums whose law lies 2^-25 inside an edge, and its one rounding is a tie onto the edge, to the even. One run each for A_1 + A_2 < 2^F (order 1, windows (a, a + 1)), A_2 - A_1 < 2^F (order 1, (a, -(a + 1))) and |A_2| < 2^F (order 2, (a, 0, -(a + 1), 0)). Each is WHITEN_LAW by the triangle alone, the positive-definite check passing; the stream asserts its lag sums.

## 11. The mutants

Each is planted in `rtl/learn/learn.sv` only, each search text in its file once. Each is read against the record or register its fault predicts, never its verdict alone (CLAUDE.md, trap 16). WORD is the first score record after the commit that follows the update the fault reaches.

**The `access` mutant of `learn-s16x1`, re-expressed** (RQ2, the lead's word). `x_access` must now name the order's row, so its line changed, and that line is the mutant's search text. As RTL-E's part 2 did, the search text moves to the new line and the replacement, `x_access     = 1'b0;`, and `must_fail` are unchanged:
- old: `x_access     = w_blk && (!(w_ulo || w_uhi || w_rlo || w_rhi || w_rfs) || (w_rfs && (reg_wdata != 0)));`
- new: `x_access     = w_blk && (!(w_ulo || w_uhi || w_rlo || w_rhi || w_rfs || w_ord) || (w_rfs && (reg_wdata != 0)));`

**The new mutants,** 49 runs over the ten rows: M1 on each `rtlw-o0` row and on each `rtlw-learn` row; M2a to M16 on the `rtlw-learn` rows (M16 under s24x3 alone); M19 and M20 on `rtlw-learn-s24x3` alone (VRTL-W's item 3, 2026-12-10); M17 and M18 on the `rtlw-rtle` rows; M13 on the `rtlw-krnl` rows. Under one channel no energy and no weight is made, so M16, M19 and M20 have nothing to change under s16x1.

| # | fault | must fail | predicted |
|---|---|---|---|
| M1 | order 0 not v1.0's: each D one more at order 0 | `lrn_b_cases`; `order_0_after_order_2` | WORD after the order-0 update's commit |
| M2a | lag 1's products taken two back | `w1_order_1_by_hand` | WORD: another law |
| M2b | stage A's zero before tap 0 removed: lag products across windows | `w1_order_1_by_hand` | WORD: another law |
| M3a | the band's near corner dropped | `w1_order_1_by_hand` | WORD: W1's first coefficient, -73727 where -65536 (LRN-W's control 3) |
| M3b | the band's far corner dropped | `w1_order_1_by_hand` | WORD: W1's last coefficient, 53248 where 49152 |
| M4a | the solve's ties toward zero | `the_triangles_edges` | a law made (A = 2^24 - 1) where WHITEN_LAW: WORD after the commit |
| M4b | pass B's ties toward zero | `w1_order_1_by_hand` | WORD: a coefficient one nearer zero, W1's tie (under s24x3 its counterpart on three channels keeps it; W2's set has none in its pass) |
| M5 | the check's failure taken as the zero law, not WHITEN_LAW | `an_unmade_update_then_a_commit` | a set made where none: WORD after the second commit |
| M6a, M6b, M6c | one inequality of the triangle removed each: M6a `(a2 > -ONE_A)` alone, the lower half of the bound on A_2's magnitude; M6b the sum; M6c the difference. The upper half, `(a2 < ONE_A)`, has no mutant (limit 12) | `the_triangles_edges` | a set made where WHITEN_LAW, in that inequality's run: WORD |
| M7 | the reset not clearing the lag sums | `w4_the_reset_and_the_latch` | WORD: a law of the windows before the reset too |
| M8 | the order taken at the make, not the naming | `w4_the_reset_and_the_latch` | WORD: the update named at order 1 made at order 2 |
| M9 | a write of 3 taken | `the_order_rows` | a register: `lrn_refusal` 0 where 61, `lrn_order` 3 where 2 |
| M10 | `lrn_cap_order` reads 1 | `the_order_rows` | a register: 1 where 2 |
| M11 | LEARN_ORDER at the naming removed | `w3b_three_taps` | a register: the update named, `lrn_refusal` 0 where 61 |
| M12 | the learner's reset clearing `lrn_order` | `w4_the_reset_and_the_latch` | WORD: the update after the reset made at order 0 where 1 |
| M13 | `lrn_order` not on the chain's reset | `order_rows_through_the_kernel` | a register: 2 where 0 after `krn_reset` |
| M14 | WHITEN_LAW latched as QUANTISE_INPUT | `w3_the_refusals` | a register: 26 where 62 at the first finish |
| M15 | with no label-0 window, the peak's zero answered before the law | `w3_the_refusals` | a register: QUANTISE_INPUT (26) where WHITEN_LAW (62) |
| M16 | under s24x3, every weight 2^F | `w2_order_2_and_a_tie` | WORD: three laws, one weight |
| M19 | E_c's lag-1 term, r'_1 G(1, p-1), taken once, not twice (`S_E1`) | `the_order_rows`, `w2_order_2_and_a_tie`, `an_unmade_update_then_a_commit`, `order_0_after_order_2` | WORD: another energy, so other weights; records 24, 51, 22 and 60 (W21) |
| M20 | E_c's lag-2 term, r'_2 G(2, 0), taken once, not twice (`S_E2`, order 2 alone) | `the_order_rows`, `w2_order_2_and_a_tie`, `order_0_after_order_2` | WORD: as M19, records 24, 51 and 60 (W21) |
| M17 | the snapshot drops the window being added at the copy's first read (section 4) | `a_label_0_window_at_the_make` | WORD: the update's law without part of its own window |
| M18 | that window kept live after the reset's clear | `a_label_0_window_at_the_make` | WORD: the next update's law with part of a cleared window |

**Each WORD prediction was first tried in the model** (W16): a script of the parcel's own puts each fault into the model's learner, by a subclass or by replacing one function of `model.whiten`, runs the streams of the tests it must fail, and finds the first score record that differs from the plain model's. That run found two mutants planted where their fault could not show, and each was moved before any container ran: M1's `order_0_after_order_2` drove full-scale noise, whose D was too large for one more to move the set (now noise of at most 3, and the set moves at record 121 under s16x1 and 135 under s24x3); and M4b under s24x3 named W2, whose pass has no tie (now W1's counterpart, record 19). M17 and M18 are tried there only roughly, the whole window where the RTL's fault takes the part of it after the copy's first read.

**Kinds:** WORD for those seen in score records. None (`kind = ""`) for those seen only in a register, M9, M10, M11, M13, M14 and M15, which `learn_host`'s checks raise after the records are held. M13's evidence came as a WORD mismatch from `core_host.hold_words` all the same. Its kind is left empty, which asks less of it.

**Where each one's evidence fell** (step 3b, 2026-12-10 10:31:09 to 10:34:03, on ef83dd6; W18). All 47 fell where W16 and the table predicted. M19 and M20 came after VRTL-W's reading, and fell where W21 predicted (11:36:51 to 11:38:59; W23):

| mutant | where its evidence fell |
|---|---|
| M1 | `lrn_b_cases` at record 32 (s16x1) and 29 (s24x3), 1 where 0, the tie; `order_0_after_order_2` at 121 (s16x1) and 135 (s24x3) |
| M2a, M2b, M3a, M4b | W1 (as written under s16x1, its counterpart under s24x3), record 19; M4b's score 3 off, -1073142 where -1073145 |
| M3b | W1, record 20 |
| M4a, M6b | the order-1 edge of sign +1, record 40: a set made where the model has none |
| M6c | the order-1 edge of sign -1, record 40 |
| M6a | the order-2 edge, record 72 |
| M5 | `an_unmade_update_then_a_commit`'s first WHITEN_LAW run, record 49 (s16x1) and 59 (s24x3) |
| M7, M8, M12 | W4, record 23 |
| M16 | W2 as written, record 51 |
| M19 | `the_order_rows` at record 24, W2 as written at 51, `an_unmade_update_then_a_commit` at 22 (its first run, order 1 then WHITEN_LAW), `order_0_after_order_2` at 60: each a score, -8570299 where -9377898, -50663138 where -60485096, -6492792 where -4461915, 214843 where 219505 (W23) |
| M20 | `the_order_rows` at 24, W2 at 51, `order_0_after_order_2` at 60: -9501755 where -9377898, -61459226 where -60485096, 215503 where 219505 (W23) |
| M17 | `a_label_0_window_at_the_make` at order 1, record 2024, under both profiles |
| M18 | its run with the reset beside it, record 4054, under both profiles |
| M9 | `lrn_refusal` 0 where 61 after `order(3)` |
| M10 | `lrn_cap_order` 1 where 2 |
| M11 | `lrn_refusal` 0 where 61 after `update(6)` at three taps |
| M14 | `lrn_refusal` 26 where 62 at each of W3's four WHITEN_LAW finishes |
| M15 | 26 where 62 at W3's one finish with no label-0 window |
| M13 | through the kernel, word 10: `lrn_order` 2 where 0 after `krn_reset` |

## 12. Limits

1. **The clocks are one stream's, at the chain's rate** (W12), **and the area is the kernel's out of context** (W14). A bench measures one stream's update. The units are fixed-iteration, so that is the worst case for its taps and order (BELIEVED), at the chain's rate only.
2. **Out of context nothing is seen across the SLR boundary** (trap 31). Whether s24x3 routes with this added is a link's to say.
   *Restated by the lead at round 10's close:* a link said it: `l-v11b`, s24x3 with this learner, routed with 0 failed nets at 100 MHz, WNS +0.045 ns (W24). This limit's first sentence stands: out of context still sees nothing across the boundary.
3. **The positive-definite check cannot be told from the triangle by any output** (section 5). Only M5's form of the fault is held. Term by term at p = 2, `chk = (dl > 0) && (mg2 < dl)` (VRTL-W's item 2, 2026-12-10), neither has a mutant:
   - **`(dl > 0)`, Delta > 0, removed alone is the same design.** `mg2` is a magnitude, never negative (its W_MP + 1 bits hold |t2 - t1| < 2^W_MP), so `mg2 < dl` already gives `dl > 0`. No stream can tell them apart.
   - **`(mg2 < dl)`, |N_2| < Delta, removed alone gives the same WHITEN_LAW on every driven stream, later.** One stream reaches it with Delta > 0: W3's order-2 update, under both profiles (r' = 36, 32, 12; Delta 272, N_1 768, N_2 -592; W22). Its divisions without the term give A_1 = 47,370,963 and A_2 = -36,515,117, each inside the divider's F + 2 quotient bits, and the triangle's `(a2 > -ONE_A)` refuses it, as M6a's run shows that term does. The refusal then comes two divisions after the check's, at the triangle. That no record or register of W3 reads that clock is BELIEVED; no probe of a surviving mutant was run. Where |N_2| / Delta reached 4 or more, the quotient would not fit its F + 2 bits and the divider's answer would not be A_2; no driven stream comes near (the most is 2.18, W22), so what the design would do there is not held.
4. **The same-edge rules of `live` and `q` are held only on the placements the benches drive:** RTL-E's at orders 1 and 2, `a_label_0_window_at_the_make`, and W4. They were case-checked by hand against the model's order, which is BELIEVED, not proved.
5. **A triangle's edge is held only where a stream reaches it:** one stream an inequality.
6. **The sums at count_bits 32 are not driven near their bound** (2^32 - 1 windows). The widths are the closed forms, read back from the design against `whiten.law_widths`.
7. **Each single-clock wide step meets 100 MHz out of context only** (W15). In the kernel, across its SLRs, a link judges it.
   *Restated by the lead at round 10's close:* two links judged it. In `l-v11a` (s16x1) and `l-v11b` (s24x3), both of d12f8e5, no path failed at 100 MHz: WNS +0.055 ns and +0.045 ns, 0 failing endpoints (W24). Which paths were the worst in the kernel is not read here.
8. **Order 0 identical to v1.0's** is held on the streams the existing rows and `rtlw-o0-*` drive, not proved for every stream.
9. **`learn_small_w` runs at a slow frame rate around each update,** a frame every 1,500 clocks (section 10). The update inside F at the chain's rate is held only by `bench_rtlw_chain` at 128 taps.
10. **Under one channel the fabric quantises D_w, not 2^F D_w** (the RQ7 DECISION). Equal sets by the rounding's scaling (COMPUTED); no bench compares the two Y's, only the sets.
11. **The truth port is the bench's,** as in v1.0's learner benches; a register check is an assertion, and a mutant seen only there names no kind of mismatch.
12. **The triangle's upper half, `(a2 < ONE_A)`, A_2 < 2^F, has no mutant: no output can tell it removed** (VRTL-W's item 1, 2026-12-10). The sum and the difference add to 2 A_2 < 2^(F+1), so they already give it; with the check in place |A_1| <= 2^(F+1) and |A_2| <= 2^F, so `s12` and `d12` do not wrap in their W_A bits. Its removal, put into the model, changed no record of any `bench_rtlw_learn` test under either profile (W21). The lower half, `(a2 > -ONE_A)`, is M6a's fault alone: M6a's edit removes that term and keeps `(a2 < ONE_A)`, and its evidence fell at the order-2 edge, record 72.
13. **The weight's rounding, w_c = rhe(E_min 2^F, E_c) at `S_W`, is not held by any stream** (VRTL-W's item 4, 2026-12-10). Floored, a weight differed from half to even in 39 of the 63 weightings the rtlw streams make under s24x3, by one in a weight of at least 1,571,130 (W22). That moves a coefficient's quotient |Y| COEFF_MAX / peak (COEFF_MAX 131,071) by under a tenth of a step, and no coefficient of any of those sets changed: put into the model, the floor changed no record of any `bench_rtlw_learn` test, nor of the chain's, the kernel's or the reset bench's streams (W21). Half up differs from half to even only at a tie, and no weighting of those streams has one. So no mutant is planted on it: one would fail as not named. A stream searched to put a coefficient of a weighted channel within that tenth of a step above a half would hold it; none is driven. The weight's own presence is held by M16, and its energy's terms by M19 and M20.

## 13. Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| W1 | `lrn_order` is at 0xD58 and `lrn_cap_order` at 0xD5C; LEARN_ORDER is 61, WHITEN_LAW 62 and QUANTISE_INPUT 26; order_max is 2 and law_frac_bits 24 | READ | `spec/undertone_pkg.sv`: `REG_LRN_ORDER_OFFSET` 3416, `REG_LRN_CAP_ORDER_OFFSET` 3420, `REFUSAL_LEARN_ORDER`, `REFUSAL_WHITEN_LAW`, `LEARN_ORDER_MAX`, `LEARN_LAW_FRAC_BITS`; `spec/undertone.toml`, QUANTISE_INPUT | the package |
| W2 | The lag sums' snapshot is decided at the copy's first read, from `eng`, `cp_wait` and `cp_k`, against the design's item 2 | DECISION | the lead's acceptance, 2026-12-10, between 07:56 and 08:32 (the round's ledger, `RTL-W.md`, 08:32); `rtl/learn/learn.sv`, `snap_w` and stage A | a run of `rtlw-rtle-*` or `rtlw-learn-*` where a law differs from the model's |
| W3 | Under one channel no weight is made and D_w is quantised: Y 133 bits signed, its peak 132, the quotient's dividend 149 under s16x1, where the model's set and peak are 157 and 156 | DECISION | RQ7, the lead's ruling, 2026-12-10 07:20; the closed forms in `learn_whiten`, W_Y = 2F + 2L + 2N + S + 1; the model's from `model.whiten.law_ranges` at count_bits 32, 128 taps, order 2, COMPUTED | `widths_are_the_models` |
| W4 | `tests/test_rtlw_solve.py`: 8 passed, its four controls among them, run with `tests/test_rtl_r_manifest.py`'s 4: 12 passed in 21.08 s. Before the control without the difference (VRTL-W's item 5): 7 passed in 17.02 s, in the tree after LRN-W's merge | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_rtlw_solve.py tests/test_rtl_r_manifest.py`, 2026-12-10 11:39:29 to 11:39:52; the 7 by `python -m pytest -q -p no:cacheprovider tests/test_rtlw_solve.py`, 07:55:54 to 07:56:13; the TimeSheet's answer FREE each time | a rerun |
| W5 | The test's cases: 242,011 in the small range and 74,400 drawn at the real widths; the check refusing and the triangle passing 0 times in each; the triangle refusing a law the check passed 14,993 times in the draws and never in the small range | MEASURED | a script of the parcel's own over the test's own generators, against LRN-W's `6a28e64`, 2026-12-10 07:23:17 (the ledger, 07:23) | a rerun |
| W6 | Each lag sum is N + 2S + 6 bits signed: 70 under s16x1 and 86 under s24x3 at count_bits 32; with three lags, the sums and their snapshot are 2 x 210 and 2 x 774 bits | COMPUTED | `learn_lags`' `W_RL`; 3 x 70 x 1 and 3 x 86 x 3 | `widths_are_the_models` |
| W7 | The four odd squares 8191, 8193, 8009 and 8371 sum to 2^28 - 4, so the edge streams' R_0 is 2^27 and R_1 (or R_2) is 2^26 - 2 in magnitude, and the law is 1 - 2^-25 in magnitude | COMPUTED | by hand; asserted in `stream_triangle_edge` | that assertion |
| W8 | The `access` mutant's old search text was in `learn.sv` once at `4c21eeb`, and none of the design's three other changed lines is any mutant's search text | MEASURED | a script of the parcel's own over the uncut manifest, 2026-12-10 07:00 and 07:52 (the ledger, 07:17 and 07:56): 86 mutants of 12 rows edit `learn.sv`, by 97 search texts | `MUTANT-DOES-NOT-APPLY` in the gate |
| W9 | The new rows hold 49 mutant runs over ten rows (47 until M19 and M20, 2026-12-10) | READ | `rtl/tb/benches.toml`, the rows from `rtlw-o0-s16x1` on | the stage's count |
| W10 | `learn_small_w` drives a frame every 1,500 clocks around each update, and every 20 x C elsewhere; `bench_rtlw_rtle` commits 2,000 frames after each update at a frame a clock | DECISION | `rtl/tb/bench_rtlw_learn.py`, FAST and SLOW; `rtl/tb/bench_rtlw_rtle.py`, LATE | a run whose update is unfinished at its commit |
| W11 | At 6 taps the learner's engine was out of E_IDLE for at most 1,020 clocks an update under s24x3 (W2 at order 2; 868 at order 2 in W4's counterpart, 598 at order 1) and at most 291 under s16x1, inside the 2 x 1,500 clocks of `learn_small_w`'s slow frames. The design's ESTIMATE had been about 500 under s24x3 at order 2 | MEASURED | the LEARN-CLOCKS lines of `rtlw-learn-s16x1` and `-s24x3`, step 3a, 2026-12-10 10:23:36 to 10:25:43, on 5013df8 | a LEARN-CLOCKS line past 3,000 |
| W12 | At 128 taps in the chain the whitened update took 3,140 clocks at order 1 and 3,462 at order 2 under s16x1, and 9,277 and 10,291 under s24x3, against 5,100 and 15,300 in F - 1 frames (the design's ESTIMATE was 3,020 to 3,480 and 8,900 to 10,340) | MEASURED | the LEARN-MARGIN-W lines of `rtlw-chain-s16x1` and `-s24x3`, step 3c, 2026-12-10 10:36:24 to 10:37:18, on the worktree at ef83dd6 with the watcher's fix | that line in the gate's run |
| W13 | The update finishes inside F at orders 1 and 2 at 128 taps, under both profiles, on the stream `inside_f` drives | MEASURED | `inside_f_at_order_1` and `inside_f_at_order_2` passing under both profiles in step 3c: a commit at the last clock of u + F - 1 refused UPDATE_UNFINISHED and one at the first of u + F taken, every record IDENTICAL | those tests in the gate's run |
| W19 | The first order-2 margin, in step 3a, read 0 clocks under both profiles: the second test's watcher started on the first's last state. The watcher is now armed once `upd_made` is low, and a count under v1.0's L2 (2,699 under s16x1, 7,819 under s24x3) fails by name | MEASURED | the LEARN-MARGIN-W lines of step 3a (10:23:36 to 10:25:43) and step 3c; the floor READ from [learn.md](learn.md), row L2 | a LEARN-MARGIN-W line under the floor in a passing run |
| W14 | The kernel out of context on 5013df8: s16x1 86,347 LUTs, 69,322 registers, 764 DSP slices; s24x3 195,583, 143,056 and 833; BRAM 58 and URAM 48 under both. Against round 9's on 3fb2ff5 that is +9,462 LUTs, +5,180 registers and +26 DSP slices under s16x1, and +18,280, +9,204 and +47 under s24x3 (the design's ESTIMATE was 5,500, 4,700 and 19, and 8,400, 8,400 and 42) | MEASURED | `hw/ooc.sh undertone_krnl 100 <profile>` run by the lead on amd-arc-box (`box_ooc10.sh`, B1046), 2026-12-10 09:55:44 to 10:27:31, sources_sha256 a075498a3b16...df13b1; the run's folder `Data/runs/2026-12-10-r10/box/ooc10-back-5013df8/` (1,225 files, each SHA-256 matched), round 9's `Data/runs/2026-12-07-r9/box/ooc9-back-3fb2ff5/` | a run of the same tool on the same commit that gives other figures |
| W15 | Out of context at 100 MHz no register-to-register path of the kernel fails: WNS +4.012 ns under s16x1 (round 9 +4.002) and +3.991 ns under s24x3 (round 9 +3.991), 0 failing of 302,099 and 527,755 endpoints, WHS +0.014 ns. The divider's step (199 and 167 bits) and the multiplier's accumulate (202 and 169 bits) are among those paths. Whether the kernel closes with them is a link's to say (trap 31) | MEASURED | the same runs as W14 | a link's timing, which judges what this cannot see |
| W18 | Each of the 47 new mutant runs failed its tests with its evidence on the record or register this document predicts (section 11's second table); and the 154 mutant runs of the 28 existing rows that build `learn.sv`, run against 5013df8, gave evidence identical to round 9's last gate, digests included | MEASURED | `check_rtl.py rtl-benches` on cut copies: steps 2b-i (10:05:02 to 10:09:40) and 2b-ii (10:12:49 to 10:23:35) on 5013df8, step 3b (10:31:09 to 10:34:03) on ef83dd6, 2026-12-10; each mutant's first evidence read by `<scratch>/read_mutants.py`, and each run set against `verify/state/20261208-173306-8236baa` by `<scratch>/compare_runs.py`, the TimeSheet's answer FREE each time | a mutant whose evidence falls elsewhere in the gate |
| W20 | The second size on e92fc32 (run 20261210-103920-e92fc32): every stage passed but `model-tests`, whose one finding was `test_rtl_r_every_mutant_on_the_two_files_applies` counting 16 rows on the kernel's sources where it held 14 (3,510 passed, 26 skipped, the 26 the round's stale records by name). Its `rtl-benches`: 465 tests passed in 67 runs of 61 benches, 354,422 records identical to the model's, 340 mutant runs each failed as named. With the count set to 16 the file's 4 tests pass, and `registry` and `ctl-registry` pass | MEASURED | `PYTHON=python bash verify/run.sh --with rtl`, 2026-12-10 10:39:17 to 11:16:44, B1062; `python -m pytest tests/test_rtl_r_manifest.py` at 11:17:19 and `verify/run.sh --only registry,ctl-registry` (run 20261210-111723-e92fc32), 11:17:21 to 11:17:50, the TimeSheet's answer FREE each time | the second size on r10's merge |
| W17 | `bench_rtlw_krnl.py` with each commit 4 frames past its update's finish, as `bench_rtle_krnl.py` has: under s16x1 `order(2)` landed at next index 837, past its window [832, 836], five frames past the update's finish; under s24x3 it passed. Since then each commit comes 24 frames past, as `bench_krnl_learn.py`'s does, and the model's side reads 0 differences under both profiles | MEASURED | step 3a, `check_rtl.py rtl-benches` on a cut copy of 5013df8, 2026-12-10 10:23:36 to 10:25:43, its one finding; the model's side by `<scratch>/model_side.py`, 10:28:02, the TimeSheet's answer FREE each time | a run of `rtlw-krnl-s16x1` with the fix that lands an operation outside its window |
| W16 | Each WORD mutant's fault, put into the model, changes a score record of a test it must fail, under both profiles: M1 at records 32 and 27 (s16x1) and 29 and 28 (s24x3) of `lrn_b_cases`, and at 121 (s16x1) and 135 (s24x3) of `order_0_after_order_2`; M2a, M2b, M3a and M4b at 19 and M3b at 20 of W1; M4a and M6a to M6c at 40 (order 1) and 72 (order 2) of the triangle's edges, each inequality's mutant in its own run alone; M5 at 49 (s16x1) and 59 (s24x3) in both WHITEN_LAW runs of `an_unmade_update_then_a_commit`; M7, M8 and M12 at 23 of W4; M16 at 51 of W2; M17 at 2024 in all four runs of `a_label_0_window_at_the_make` and M18 at 4054 in the two with the reset (both roughly) | MEASURED | a script of the parcel's own (`<scratch>/mutant_model.py`), 2026-12-10 09:25:46 to 09:26:35, the TimeSheet's answer FREE | the mutant's evidence in the container |
| W21 | VRTL-W's faults put into the model, on every `bench_rtlw_learn` test's streams under both profiles: E_c's lag-1 term once (M19) changes `the_order_rows` at record 24, W2 at 51, `an_unmade_update_then_a_commit`'s three runs whose first set is made at order 1 at 22, and `order_0_after_order_2` at 60, under s24x3, and nothing under s16x1; its lag-2 term once (M20) changes the same but the unmade runs; on the chain's, the kernel's and the reset bench's streams under s24x3 both change records too, which their rows do not plant (M19 at 790, 856 and 2024; M20 at 790 and 2024 at order 2, and 1368). The triangle's lower half removed alone changes the order-2 edge at 72 (M6a's own); its upper half removed alone, the weight floored, and the weight rounded half up change no record of any of those streams | MEASURED | scripts of the parcel's own (`<scratch>/mutant_model2.py` and `<scratch>/mutant_model3.py`), 2026-12-10 11:32:59 to 11:33:45, the TimeSheet's answer FREE | the mutants' evidence in the container; a stream on which a fault named here as unseen changes a record |
| W22 | Every law and every weighting the model makes on the rtlw benches' streams: 74 laws under s16x1 and 206 under s24x3. At order 2 one stream has Delta > 0 and N_2's magnitude at least Delta, under both profiles: W3's (r' = 36, 32, 12; Delta 272, N_1 768, N_2 -592; N_2's magnitude over Delta 2.18, the most of any stream), whose divisions give A_1 = 47,370,963 and A_2 = -36,515,117, refused by A_2 > -2^F alone of the triangle's terms. Under s24x3, 63 weightings, 39 of them floored to another weight, the least such weight 1,571,130; none is a tie; and no coefficient of any of the 63 sets changes with the floored weights | MEASURED | scripts of the parcel's own (`<scratch>/vrtlw_scan.py`, `<scratch>/vrtlw_which.py`, `<scratch>/vrtlw_floor.py`), 2026-12-10 11:31:35 to 11:38, the TimeSheet's answer FREE each time | a rerun |
| W23 | M19 and M20 each failed as named, each of the tests it names (four and three) failing with its first evidence on the record W21 predicts (section 11's second table); the plain row beside them passed, 1,077 records identical to the model's | MEASURED | `check_rtl.py rtl-benches` on a copy cut to `rtlw-learn-s24x3` and the two mutants (`<scratch>/cut_copy.py`), 2026-12-10 11:36:51 to 11:38:59: "OK rtl-benches: 11 test(s) passed in 1 run(s) of 1 bench(es); 1077 record(s) identical to the model's, word for word; 2 mutant run(s) each failed as named"; each evidence read by `<scratch>/read_mutants.py`; `docker ps` empty after; the TimeSheet's answer FREE for desktop and docker-desktop | a mutant whose evidence falls elsewhere in the gate |
| W24 | *The lead's, round 10's close.* The kernel with this learner, linked at 100 MHz, both of d12f8e5, the split floorplan, no strategy: `l-v11a`, s16x1, 2026-12-10 13:18:09 to 15:24:14, 0 failed nets, WNS +0.055 ns, 0 failing endpoints of 740,636, WHS +0.009 ns, DATA_CLK 100 MHz, kept as `img-v11a`; `l-v11b`, s24x3, 15:30:51 to 20:30:53 with 45 min 23 s paused (17:55:20 to 18:40:43, in routing), 0 failed nets, WNS +0.045 ns, 0 failing endpoints of 964,080, WHS +0.009 ns, DATA_CLK 100 MHz, kept as `img-v11b` | READ | the round's ledger, `lead.md`, 2026-12-10 15:31 and 20:33; the copied-back logs, `Data/runs/2026-12-10-r10/box/v11a-back/` and `v11b-back/`; [krnl.md](krnl.md), round 10's rows K53 and K54 | those logs |
