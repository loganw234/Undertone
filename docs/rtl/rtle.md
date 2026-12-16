# The injector holding `e1`, and the learner's reset, in RTL

Written by parcel RTL-E in round 7, 2026-11-30, on the round's plan ([R7-drift-in-the-fabric.md](../plans/R7-drift-in-the-fabric.md), track D), which Logan approved that day with every recommendation ("Approved"). The work has two parts. **Part 1, sections 1 to 7, is the injector holding `e1`.** It was designed first and ruled by the lead on 2026-11-30 (the round's ledger, `lead.md`, the entry headed 09:48 and written at 09:46). **Part 2, sections 8 to 13, is the learner's reset.** It was built on the definition's register (`lrn_reset_at` at 0xD50, RESET_PENDING 56, `lrn_status`'s bit `reset_named`) and on parcel LRN-D's reset in the model ([lrn-d.md](../model/lrn-d.md)). Its design was ruled by the lead on 2026-11-30 (`lead.md`, the entry of 10:35). **Part 3, section 14,** asked by the lead before the round's link, runs `e1` through the kernel's register path. **Part 4, section 15,** holds two cases of the reset that part 2's verifier, VRTLE2, found no bench tried, each with its fault as a mutant. **Part 5, section 16,** moves the reset's clear of the sums a clock later, from registers, for the clock: the link of part 2's RTL missed 100 MHz on that path. **Part 6, section 17,** answers part 5's verifier, VRTLE4, in benches and words, with no line of `learn.sv`. Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure has a row in the register at the end.

**What a pass here is evidence of:**
- that the injector's frames and refusals are the model's, word for word, on streams of `e0`, of `e1` and of both interleaved, under both profiles, in simulation;
- that every comparison of `e0`'s streams the injector's bench makes is what it was before the change;
- that the learner's records, refusals, counts and registers are the model's learner's with resets, word for word, under both profiles, in simulation, with every earlier learner record unchanged.

**It is not evidence about sensitivity, and nothing here is synthesised:** the costs of sections 5 and 12 are BELIEVED until the lead's out-of-context runs.

*Restated by the lead at round 7's close (2026-12-01):* the lead's out-of-context runs measured both costs (E43, E44; sections 5 and 12), and two links of the kernel were made with this work in it. The first, of part 2's RTL (`176018a`), missed 100 MHz on the reset's clear and gave no image (E37; [krnl.md](krnl.md), K44). The second, of part 5's (`9bd2915`), closed at 100 MHz (E50; krnl.md, K45). A pass here is still not evidence about sensitivity.

## 1. The injector holding `e1`

Until round 7, `rtl/inject/inject.sv` held `e0` alone, as a table of 64 samples. Its pulse length was fixed to `PULSE_E0_LENGTH`, and any other id was refused PULSE_UNKNOWN. Its store of pending records kept index, numerator and denominator, and no pulse ([source.md](source.md), limit 7; the plan, L8). The definition has declared `e1` since round 4, and the model injects it: stage E2 ran in software on it ([../model/e2l.md](../model/e2l.md)). Now:

- **A table of the two pulses,** `pulse_sample(is_e1, j)`. Line j of its case names `PULSE_E1_SAMPLE_j` and `PULSE_E0_SAMPLE_j`, the generated package's integers, and nothing else; no sample is retyped (E3).
- **Each pulse's length by the pulse,** `pulse_length(is_e1)`, choosing between `PULSE_E1_LENGTH` and `PULSE_E0_LENGTH`. It is read in three places: while a sample is active, when a record leaves the store, and where the next record may start (INJECT_OVERLAP's bound).
- **The store keeps each record's pulse,** one bit a slot (`st_e1`), set when the record is taken from `t_pulse == PULSE_E1_ID`. The head's pulse (`head_e1`) chooses the table and the length. So a record's pulse is the one added at each of its samples, whatever was written after it.
- **PULSE_UNKNOWN for a pulse the definition does not declare:** the offer's check is `t_pulse != PULSE_E0_ID && t_pulse != PULSE_E1_ID`. It stays where it was in the order the model checks: RECORD_FIELD, PULSE_UNKNOWN, INJECT_OVERLAP, then INJECT_PENDING. (The plan says "or the build does not hold". The build holds every declared pulse, so the two readings are one today.)

**Nothing else changes.** No register is added to the stream's path and no stage, so the latency stays 52 clocks. The store's other fields, its pointers, the registers and `inj_pending` are as they were. The read-only views (`view_push`, `view_index`) carry the record's index and nothing more: the pulse reaches nothing but the table.

**Why `e0`'s streams are unchanged.** A record of `e0` is stored with `st_e1` 0. `pulse_sample(0, j)` is `PULSE_E0_SAMPLE_j` and `pulse_length(0)` is `PULSE_E0_LENGTH`: the same constants, of the same type, in the same comparisons as before. The PULSE_UNKNOWN check is the old one for every id but `PULSE_E1_ID`. With the store empty, `active` is 0 before the head's pulse is read, as the head's numerator was. **The one outcome that changes is `pulse_id` 1**, refused PULSE_UNKNOWN before and taken now, as the model takes it. That is shown, not only argued (section 4).

**One line of the file is held by number.** `rtl/tb/build_lines.toml` passes Icarus Verilog's "sorry: constant selects in always_*" line at `inject.sv` line 279, the sum's `always_comb begin`, and `tests/test_p0_rtl_gate.py` pins that number. So every change above line 279 replaces one line by one: the table is rewritten in place, and the four new declarations take four lines that were blank (201, 216, 221, 227). No new `always_comb` is written and no bit select is added to one, so no build prints a new line (E5). The header's lines on the store, on PULSE_UNKNOWN and on what the module does not do are changed in place too.

## 2. The benches

**`rtl/tb/bench_inject.py`** (round 2's, parcel RTL-A's) still holds `e0` on every case it held. Two cases changed, each ruled by the lead:
- **`refusal_pulse_unknown`'s `e1` case is held against the model:** `e1` at index 5, 4/1, on 100 quiet frames, taken. Until round 7 its expectation was this design's own, refused at the write. **It is the one expectation of an earlier bench that changes.**
- **`refusal_record_field`'s case "an unknown pulse and a denominator of 0"** used id 1, which is now held, so it no longer showed the field judged before the pulse. It now uses the first id no pulse is declared for. Its outcome, RECORD_FIELD, is unchanged, and so is its digest (section 4).

**`rtl/tb/bench_rtle_inject.py`**, new, has two rows, `rtle-inject-s16x1` and `rtle-inject-s24x3`, with the injector as the top. Every comparison is through `harness.exchange` and `harness.hold` against `model.inject.inject`, ending with the refusal register as one word, as `bench_inject.py`'s do. The input is the model's seeded noise, a different value in every channel.

| test | streams | why a fault cannot hide |
|---|---|---|
| `e1_stream_is_the_models` | `e1`'s first record alone (index 5, 3/2, 100 frames); `bench_inject`'s six amplitudes (3/2, -7/4, 1/1, 5/3, -2/1, 33/10) at its six indexes, all `e1`, 800 frames, with gaps and a frame every clock; `e1` at 1/2 on a quiet stream | at every amplitude of magnitude 1 or more, every non-zero sample of `e1` gives a delta that differs from `e0`'s at that sample and moves when the sample moves by one (E2). The test asserts 55 frames changed a record, and the latency 52 and nothing else. At 1/2 fifteen of `e1`'s samples are ties whose floor is even (E4) |
| `e0_and_e1_interleaved` | the six amplitudes with the pulses alternating, `e0` first and then `e1` first, written before the stream, six records held at once; four records that touch (`e0 e1 e0 e1` from index 10, a frame every clock), so the head's pulse changes between two consecutive frames; three records written while a stream runs, each of the other pulse from the one in flight | in each order the last record written is of the other pulse from the first, so a pulse that took another record's shows at the first sample where the two differ |
| `the_change_at_a_record_boundary` | E2's layout, cut to twelve trials: a trial every 128 frames, its pulse at frame 64 of the 128, amplitude 1/1, `e0` for trials 0 to 5 and `e1` from 6. The last `e0` is at 704, the change at frame 768, the first `e1` at 832; a frame every clock and with gaps | twelve records pass through the store, so its slots 0 to 11 are read with both pulses |
| `same_index_either_pulse` | one record at index 5, 7/3, as `e0` and again as `e1`, each the model's | the bench's own arithmetic (the pulses and its own rounding, not the model) says the two streams differ at exactly 55 frames, of the 62 from 6 to 67: the record's samples 1 to 62. The other 7 are where both pulses are 0 inside that span; of the nine shared zeros, samples 0 and 63 fall at frames 5 and 68, outside it. *Restated after the verifier VRTLE, which found "6 to 67 less the nine": 62 less 7 is the 55.* The two streams differ there and only there, and the two digests differ |
| `refusals_with_e1` | INJECT_OVERLAP by `e1`'s own length: `e1` at 100 and `e0` at 163, `e0` and `e1` at one index, `e1` twice at one index; `e1` then `e0` and `e0` then `e1`, touching, taken. PULSE_UNKNOWN for an undeclared id after an `e1` record, and for the largest id. RECORD_FIELD for `e1` with a denominator of 0, and before PULSE_UNKNOWN for an undeclared id. INJECT_RANGE at `e1`'s largest sample (index 34) and its smallest (30): the widest whole amplitude that fits and one more, each sign, on a quiet stream and on noise; a sum equal to each end of the range, taken, and one past, refused at that sample's frame. INJECT_PENDING on a full store of alternating pulses, one more than it holds refused; and, *added after the verifier VRTLE, which found it designed and not built,* exactly as many as it holds taken, 200 frames held against the model with `e1` at 8 and `e0` at 100 added, and two records left the store. An `e1` record offered after the run has ended, REGISTER_ACCESS | each name at its write or its frame, as `bench_inject` holds `e0`'s |
| `control_model_wrong_pulse` | the model side: the first alternating stream on the RTL, then the comparison handed three wrong models made by the bench's own arithmetic: every record as `e1`, every record as `e0`, `e1`'s sample 45 one more | each must be a WORD mismatch at the frame worked out in the test: 6, 101 and 145. The test first holds the bench's own arithmetic equal to the model's on that stream |

**Every test stops by name, PULSES-NOT-E0-E1, before it drives anything,** if the definition declares other pulses than `e0` and `e1`.

**What only text can show** is held by `tests/test_rtl_e_pulse_table.py`, in the gate's first size, as `tests/test_rtl_t_learn_reads.py` holds `learn.sv`'s. A simulation cannot tell a sample written as the package's name from one written as its number, nor a length read from the other pulse while both are 64 (limit 2). So the test reads the file:
- `pulse_sample` has exactly one case line `8'dJ: pulse_sample = is_e1 ? PULSE_E1_SAMPLE_J : PULSE_E0_SAMPLE_J;` for each sample j, a default of 0, and no other line;
- `pulse_length` is its one line, and no other line names a pulse's length;
- its three uses, the table's one reader, the store's write and PULSE_UNKNOWN's check are each written once as section 1 says;
- the definition declares `e0` and `e1` alone, each as long as the table and at most 255.

Its controls plant eighteen faults in copies of the text, and three definitions the table does not fit. Each must be reported by what it names. Taking out each of the check's twelve findings in turn, in a copy of the tree, fails at least one control (E10).

## 3. The mutants

Each runs under one profile, in the row that carries it. "Frame" is the word's place in the comparison, each run beginning at frame 0. A pulse is added to every channel, so the field is every channel's sample at that frame: the RTL's frame less the model's is the fault's delta less the model's, the same in every channel. **Each was predicted before it ran, by arithmetic that imports nothing of `model/`, and its evidence was read against the prediction, not its verdict alone** (E7).

| mutant | row | what it plants | must fail | its first mismatch in each test, as predicted and as measured |
|---|---|---|---|---|
| `e0-table-read-for-e1` | `rtle-inject-s16x1` | e0's table read for every record: the injector before round 7 with `e1` let in | the five identity tests | `e1_stream_is_the_models` frame 6 (the model adds 3, the fault 2); `e0_and_e1_interleaved` 101 (-4 and -2); `the_change_at_a_record_boundary` 833 (2 and 1); `same_index_either_pulse`, its `e1` run, 6 (5 and 2); `refusals_with_e1`, `e1` then `e0` touching, 101 (2 and 1) |
| `pulse-id-not-stored` | `rtle-inject-s16x1` | the head takes the pulse of the record written last, not its own: the store's pulse dropped, so a pulse in flight takes the next record's | `e0_and_e1_interleaved`, `the_change_at_a_record_boundary`, `refusals_with_e1` | frame 6 (2 and 3: `e0` at 5 read as the `e1` written last); 65 (1 and 2); 101 (2 and 1: `e1` at 100 read as the `e0` written after it) |
| `an-e1-sample-changed` | `rtle-inject-s16x1` | `e1`'s sample 45, -657, made -656 (`e0`'s is -565) | the five identity tests | frame 50 (-986 and -984, at 3/2); 145 (1150 and 1148, at -7/4); 877 (-657 and -656); 50 (-1533 and -1531, at 7/3); 145 (-657 and -656) |
| `e1-table-read-for-e0` | `rtle-inject-s24x3` | e1's table read for every record | `e0_and_e1_interleaved`, `the_change_at_a_record_boundary`, `same_index_either_pulse`, `refusals_with_e1` | frame 6 (2 and 3); 65 (1 and 2); the `e0` run's 6 (2 and 5); `e1` then `e0` touching, 165 (2 and 4) |
| `e1-refused-unknown` | `rtle-inject-s24x3` | the check as it was before round 7: `e1` refused PULSE_UNKNOWN | the five identity tests | frame 0 in each: every record is written before frame 0, the run ends at the first `e1`, and the register's word (31, PULSE_UNKNOWN) stands where the model's first frame is; in `refusals_with_e1` the register reads 31 where the model's is INJECT_OVERLAP's, 32 |
| `pulse-unknown-check-removed` | `rtle-inject-s24x3` | PULSE_UNKNOWN's check alone removed, every other refusal kept: an undeclared id is taken, as `e0` | `refusals_with_e1` | frame 0 of "an undeclared id after an `e1` record": frames come out where the model refuses PULSE_UNKNOWN |

**A pulse in flight taking the next record's is seen in flight too.** `pulse-id-not-stored` fails `e0_and_e1_interleaved` at its first stream, where every record is written before frame 0. So the test's case of records written while a stream runs was also run alone under that mutant, in a copy. It failed at frame 62: `e0` at 20, 3/2, was in flight at its sample 42 when `e1`'s record was written, and from there it took `e1`'s samples. The model adds -795 there and the fault 576 (E15).

`e1-table-read-for-e0` and `e0-table-read-for-e1` together are the two pulses' tables swapped. `pulse-unknown-check-removed` removes one name's check and leaves the others, which [source.md](source.md)'s limit 10 says no mutant of round 2 does; it does so for this one name.

**One earlier mutant was re-expressed.** `refuses-nothing` (`inject-s24x3`) edited the old PULSE_UNKNOWN line. It now edits the new line to the same `1'b0`, and its other six edits stand. Its tests and kind are unchanged. **Its evidence moved within one test, and so did that of `every-refusal-misnamed` (`inject-s16x1`), which applies unchanged.** `refusal_pulse_unknown`'s first case is now `e1`, which is taken, and neither mutant touches a run with no refusal. So each fails at the next case, "a pulse_id no pulse is declared for", WORD at 0: under `refuses-nothing` frames come out where the model refuses; under `every-refusal-misnamed` the register reads 30 where the model's code is 31 (E8). Every other mutant of the manifest applies as written: 222 at `18a7b13`, 228 now, and no edit of one moves `inject.sv`'s line 279 (E9).

**Not a mutant, and why.** A length read from the other pulse cannot fail a bench while both lengths are 64 (limit 2); the text test holds it. A record that leaves one sample early cannot fail a bench with either pulse (limit 1).

## 4. Every comparison of `e0`'s streams is what it was

The evidence each comparison leaves names its test and label, its verdict, its count of words and the two digests. The injector's two rows were run on a copy of `18a7b13` before any change, and on a copy of this work. Every line of the two runs' evidence was compared, by (test, label). **Under each profile, 98 of the 99 lines are equal, digest for digest.** The one that differs is `refusal_pulse_unknown`'s `e1` case: "e1, declared and not held by the fabric", one word, before; "e1, declared and held", 101 words, now. The RECORD_FIELD case whose id changed has the same digest, since it is the same refusal at the same write (E6). Every other bench is held against the model, which did not change, and none offers `e1`.

**And every bench, against round 6's second size** (E16). Part 1's own second size, run `20261130-100152-0746368`, was compared the same way, every run's evidence by (test, label, place), with round 6's run `20261130-062702-e0177a9`. That run's `rtl/`, `tools/`, `verify/`, `spec/` and `docker/` are those of `18a7b13`. 260 runs are in both. **2,588 evidence lines are equal and 10 differ, each one predicted:**
- `refusal_pulse_unknown`'s `e1` case in both injector rows;
- in the mutants `every-refusal-misnamed` and `refuses-nothing`, the first mismatch moved to the undeclared-id case, with the `e1` case IDENTICAL before it.

Eight runs are new: this parcel's two rows and their six mutants. Every record of every other bench is round 6's, digest for digest: the seam's, the kernels', the learner's and the host's among them.

## 5. The cost

No record in the tree measures the injector alone (READ: no utilisation row names it; one placement's congestion report gave it 10% of the cells in four regions, `docs/studies/BUILD-r5-links.md`, BL10). By arithmetic:
- **the store:** 1,024 x (64 + 32 + 32) = 131,072 bits before, read without a clock, so distributed RAM. The pulse adds 1,024 bits, 0.78% more (E11). A 16-bit id would have added 16,384, 12.5%. As LUT memory the bit is about 16 LUTs and a small read mux (BELIEVED).
- **the table:** 64 x 16 = 1,024 bits of constants before, 2,048 now (E11). Each of the 16 output bits becomes a function of seven inputs, two LUT6 and a MUXF7 where one LUT6 did: about 16 LUTs more, fewer where a bit is constant (BELIEVED).
- **the check:** one more comparison of a 32-bit word with a constant at the offer, a few LUTs. The lengths' choice is between two equal constants and should fold away (BELIEVED).
- **In all about 40 LUTs, BELIEVED,** beside a store of about 2,000 to 2,700 LUTs of distributed RAM (BELIEVED: 131,072 bits at 48 to 64 bits a LUT). The new choice reaches `s2_p` from the store's read beside the 64-bit subtract and compare that `active` already takes, and is not expected to lengthen that path (BELIEVED).

The lead measures it, on the box: `nice -n 19 bash hw/ooc.sh inject 100 s16x1 <out> --file spec/undertone_pkg.sv --file rtl/inject/inject.sv`, and the same under `s24x3`, on `18a7b13` and on this work, as the round's plan, track F, says.

*Restated by the lead on 2026-11-30 (E44):* **on this work, under `s16x1` at 100 MHz, the injector is 5,469 LUTs** (1,972 as memory), 3,916 registers, 1 block RAM tile and 2 DSP slices, with WNS +6.511 ns and 0 failing endpoints. It is the injector's first out-of-context figure. The run on `18a7b13`, and the runs under `s24x3`, are not yet made, so the part's difference is still not measured, and the 40 LUTs above stay BELIEVED.

## 6. Run time

On a copy of the tree whose manifest holds only this parcel's two rows, the bench stage took 11.1 s of wall time. Its two runs took 9 s and 10 s, its six mutant runs 3 to 5 s each, 42 s of runs summed (E12). The injector's own two rows took 16.2 s on `18a7b13` alone, and the four together 20.4 s with these changes (E12). In the gate's second size the stage runs six at a time over about 280 runs, so these rows' 42 s of runs add about 7 s to its wall time (ESTIMATE, E13).

## 7. Limits

Each is stated by the behaviour it concedes.

1. **The fault of [source.md](source.md)'s limit 7 stays unseen** (the plan, L19). `e0`'s last sample and `e1`'s are both 0, so a record that leaves the store one sample early adds the same samples with either pulse, and every bench passes it. It is not shown, and no pulse is added to the definition to show it.
2. **Both pulses are 64 samples long,** so a length read from the other pulse, while a sample is active, when a record leaves, or at INJECT_OVERLAP's bound, cannot change any frame or refusal. No simulation holds the length by pulse. `tests/test_rtl_e_pulse_table.py` holds the text: every length is read through `pulse_length`, by the head's pulse or the offered record's.
3. **Nine samples are 0 in both pulses** (j = 0, 8, 16, 24, 32, 40, 48, 56, 63). There a fault that reads the other pulse's sample, or 0 in place of either, adds the same 0 and is unseen. *Restated after the verifier VRTLE:* this said "a fault of the table confined to them is unseen", which overstated it. A changed value at one of them is seen: VRTLE planted `e1`'s samples 8 and 63 each one more, and each failed the benches.
4. **The store's pulse is read at slots 0 to 11 with both pulses** (the twelve records of `the_change_at_a_record_boundary`). A fault in its read at an address bit above the fourth is unseen by these benches. `refusals_with_e1` fills all 1,024 slots with alternating pulses but refuses the next record and reads none; `bench_inject`'s full store is all `e0`.
5. **The pulse is one bit, for the two pulses the definition declares** (the lead's ruling, Q1). A third declared pulse would be refused PULSE_UNKNOWN by this build. But before that, every test of `bench_rtle_inject.py` stops by name, PULSES-NOT-E0-E1, `bench_inject.py`'s `refusal_pulse_unknown` fails its assertion, and the text test reports PULSES.
6. **`e1` is held at the injector alone,** not through the seam, the kernel or the learner's tops: every bench of those runs `e0`. The pulse reaches nothing but the table, and the views carry the index alone. So the chain adds no path of its own for `e1` (BELIEVED, by reading `rtl/seam/seam.sv`, `rtl/krnl/undertone_krnl.sv` and `rtl/learn/learn_chain.sv`). A learner that read the pulse id is not seen ([learn.md](learn.md), limit 9). *Restated in round 7's part 3 (section 14):* **the kernel's register path is now held with `e1`.** `bench_rtle_krnl.py`'s `e1_through_the_kernel` writes `e0` and `e1` records, interleaved, through the kernel's AXI4-Lite port, and every record is the model's. A kernel that did not forward the pulse-id row fails it at the first `e1` record's first sample where the pulses differ (the mutant `pulse-id-not-forwarded`). What stays unseen is the seam's top and the learner's simulation tops with `e1`: they run `e0` alone, and the kernel is the top the card runs.
7. **Every mutant runs under one profile,** in the row that carries it. A fault that showed under the other profile only is held by the bench's own tests under both and by no mutant.
8. **The text test reads lines as written.** A sample, a length or an id reached in a form its patterns do not name, outside the lines it reads, is not seen by it.
9. **One simulator, Icarus Verilog, and nothing synthesised.** The cost of section 5 is BELIEVED until the lead's out-of-context run. *Restated by the lead at round 7's close (2026-12-01):* the injector was synthesised out of context under `s16x1` on part 2's tree, `7a9b445`: 5,469 LUTs and WNS +6.511 ns (E44). Its runs on `18a7b13` and under `s24x3` were not made, so the part's own cost is still not measured, and section 5's 40 LUTs stay BELIEVED. `inject.sv` is the same at `7a9b445` and at `9bd2915` (`git diff 7a9b445 9bd2915 -- rtl/inject` is empty), and the link of `9bd2915` closed at 100 MHz with it (E50).
10. **Nothing here is evidence about sensitivity.**

# Part 2: the learner's reset

## 8. The reset in the learner

**What the model says** ([lrn-d.md](../model/lrn-d.md), LRN-D's design as the lead ruled it): `reset(r)`, a host operation, is made in the step that takes frame r. Every window judged at a next index of r or less is in the sums it clears; every window judged at r + 1 or later goes into the new sums and is judged FULL against the new counts. An update at r takes the sums first, whichever of the two was named first. It is refused RESET_PENDING while another is named and not made, then SWAP_INDEX for an index already passed. It is taken while an update is named or running, under any shape, and while a commit is scheduled.

**Only `rtl/learn/learn.sv` changes.** The row `lrn_reset_at` is the learner's own, inside its block, so:
- `learn_port.sv` never holds it back;
- the kernel already routes every write inside 0xD00 to 0xDFF to the learner and ORs its word into the read path;
- the two simulation tops pass the whole bus.

No line of `undertone_krnl.sv`, `learn_port.sv`, `learn_small.sv` or `learn_chain.sv` changes (E25).

**Named.** `lrn_reset_at`'s lower word is kept, as `lrn_update_at`'s is. The write of its upper word names `reset(r)`. Refused in this order, after REGISTER_ACCESS:
1. **CORE_STOPPED**, the fabric's own, as an update's is (the lead's ruling);
2. **RESET_PENDING**, judged as the frame at the write's edge leaves the next index, so a write at the very edge where the pending reset is made is taken;
3. **SWAP_INDEX**, r below the next index as that frame leaves it.

A reset is never held back or refused for an update, a shape or a commit.

**Made at E_r, the edge that takes frame r.** `rs_eq` is a register that says the next index is r with a reset named. So E_r is `rs_eq` and a frame taken, and the 64-bit comparison is off the path that clears.

**What is cleared, and when.** The sums are flip-flops, so a clear of any taps at one edge costs no clock.
- **At E_r, at once:** both counts (the windows judged at E_r are judged against 0 and counted from 0, so FULL is lifted), and every tap of both sums that no copy will still read.
- **If a copy of an update at u ≤ r is running or begins at E_r** (an update at r made a frame late), the taps it has still to read are cleared as it reads them: the copy reads a tap's value before the edge, and the clear writes 0 at that edge.
- **A new window's add that meets that clear at one edge adds to 0.** This is the meeting LRN-D's section 7 names: the clear of a tap, the copy's read of it and a new window's add to it in one clock.
- **The add in progress at E_r** is kept if its window is the update's (judged at u or before), since the copy trails it; any other is cancelled, and the clear at E_r covers the tap it was writing.
- So the clear is complete at E_r, or by the copy's end, at most T + 1 clocks after E_r.
- **Every tap is cleared, T and above too** (the lead's ruling, Q4).
- *Restated in round 7's part 5 (section 16):* the sums' clear "at once" is now at the edge after E_r, from registers, before anything reads them. The follow is set there too, and the cancel of an add is made there. The counts are still cleared at E_r. What every reader sees is unchanged (section 16, the six cases).

**Untouched:** the copy, the counts an update has taken, the engine and its passes, the truth store and its cursors, BUSY's memory of the record before, every counter, the delay buffer and the update's own registers.

**Read:** `lrn_reset_at` reads r while a reset is named and not made, else 0; `lrn_status`'s bit `reset_named` says the same. A read sees the state before its edge, as every read of the learner's does.

**Why each tap is right at every rate up to a frame a clock.** An add writes tap k at E + 1 + k for a window judged at E, and adds never overlap (learn.md, 2.3). The copy of an update at u reads tap k after the add of tap k of every window judged at u or before, and at or before that of every window judged after u.
- **A window judged at r or before** writes each of its taps before that tap is cleared: either the clear at E_r supersedes its add, cancelled, or it is kept and cleared as the copy reads it.
- **A window judged at r + 1 or after** is judged at E_r or later, so it writes tap k at E_r + 1 + k or later, at or after the tap's clear.
- **The copy of an update at u ≤ r** reads each tap at or before its clear; that of an update at u > r begins after E_r.
- **A second reset made while a copy runs** is the same rule again: there is one copy at a time, so one following clear serves any number of resets inside it.
- **A record at r or below** cannot arrive after E_r, because the injector took frame r before the core did (learn.md, 2.5).

## 9. The benches of part 2

Three new modules, a row a profile each.

**`rtl/tb/bench_rtle_learn.py` on `learn_small`** (6 taps, F 16, count_bits 3). Every run is held whole by `learn_host.small_case`, then `lrn_reset_at` and `reset_named` against the model's `reset_at` and `reset_status()`. **After each commit a probe puts each tap of each channel alone into a score**, as RTL-L's benches do.

| test | what it holds |
|---|---|
| `the_moment_from_both_sides` | E2's layout at T = 3 (a trial every 2T frames, six a block); an update at the first seam with a reset at the seam, a frame before it and a frame after it; a second update shows the sums. The update counts are, in order, (6, 6) then (6, 6); (0, 1) then (6, 7); and (6, 6) then (6, 6) |
| `a_frame_a_clock` | at a frame a clock, T = 6, three cases. (i) The update's last window still being added at E_r: kept. (ii) The update at r made a frame late, with a window judged at r + 1: the clear, the copy and the add meet at every tap. (iii) A window judged after u and at or before r, its add trailing the copy: cancelled. Each commit is 600 frames after its update, since at a frame a clock an update finishes in clocks, not in F frames (learn.md, limit 2); in the bench's first run, with commits 20 frames after their updates, the design made no swap at the commit where the model made one (WORD at the commit's record, epoch 0 for 1), which is that limit |
| `no_update_beside_it` | at a frame a clock, a reset with no update running and an add in progress: cleared at once, the add cancelled |
| `e2s_pattern_at_three_taps` | four updates at four seams, resets with the first and third, a commit and a probe after each. At count_bits 3 the third update's two blocks reach the most, so FULL is in it too |
| `full_lifted` | both labels at their most and FULL; then a reset whose edge judges a label-0 window, taken |
| `taken_while_running` | a reset named while an update runs, one while a commit is scheduled, and one under a shape that is not the matched filter: each taken |
| `refusals_of_a_reset` | RESET_PENDING, and before SWAP_INDEX; none at the edge where the pending one is made ("with"); SWAP_INDEX below, exactly one below, and at the edge that takes frame r; a reset at the next index on its last clock, taken; this design's CORE_STOPPED, and before RESET_PENDING from a state written into the design alone; REGISTER_ACCESS for a byte offset inside the row |
| `rows_of_a_reset` | `lrn_reset_at`'s two words for a reset at 2^32 + 5, and `reset_named`, while named and at the stream's end; one read at its index and after it is made; one named at the stream's length, never made |

**`rtl/tb/bench_rtle_chain.py` on `learn_chain`** (128 taps, the injector's truth, the chain's rate), held by `learn_host.Chain.run` against `model.run.learning`:
- **`reset_at_128_taps_both_sides`:** E2's layout at T = 128, the reset at the seam and a frame before it. At the chain's rate the copy is running at E_r, so the clear is part at once and part following.
- **`two_resets_in_one_copy`:** resets at the seam and the seam plus one, both inside one copy. A window judged at the seam plus one goes into the first reset's new sums, and the second clears it.

Each logs a line `LEARN-RESET` a reset: the edge it was made at and the edge its clear ended at, asserted at most T + 1 clocks apart.

**`rtl/tb/bench_rtle_krnl.py` on `undertone_krnl`**, through its AXI4-Lite port alone (`reset_through_the_kernel`): an update and a reset at one index, each written inside a window of next indexes where the model's outcome is the same; two commits; held whole by `krnl_learn_host.learning_run`, then `lrn_reset_at` and `reset_named`.

**Earlier benches taught the new row** (both given by the brief "where the design names them"):
- `bench_krnl_learn.py`'s `learner_rows_through_the_port` reads the learner's 64 words and refused a row it did not know, which failed the definition's own second size (the lead's run `20261130-101715-18a7b13`). It now knows `lrn_reset_at` (the model's `reset_at`, or 0) and `reset_named`, and ends with a reset named with the core stopped: CORE_STOPPED, latched in the learner and not the kernel.
- **An existing bench's input changed:** `bench_learn.py` wrote and read the learner's block at +0x50 as an offset with no row, which is now `lrn_reset_at`.
  - The hole is now the word after the block's last row, worked from the definition (0xD58 today), never written as a number, so the next definition change moves it too. A line asserts that it is no row of the definition (the lead's ruling, 2026-11-30 after 10:55).
  - The outcomes are unchanged: REGISTER_ACCESS for the write, 0 for the read. Those two cases are register checks inside `refuses_what_the_model_cannot` and `rows_read_back`, and both tests passed. The evidence of every earlier learner run is equal, line for line, to part 1's (E24).
- `rtl/tb/learn_host.py` knows the operation "reset": its two writes, and its names latched in `lrn_refusal` as an update's are (the lead's ruling, Q1). No existing line of it changed.

## 10. The mutants of part 2

Each runs under one profile, in the row that carries it.

**A WORD mutant was predicted before it ran, from the model:** a subclass of the model's learner, made wrong in the mutant's place, run on the bench's own streams (the bench's code for its frames, copied, with the model's own loop). The prediction gives the case, the first record that differs, and that record's score under the fault. **Every WORD mutant's evidence was that record and that score, in both runs that held it** (E21). A record's place is its index in its case's stream. A probe's records after a commit are each one coefficient, so a set that differs shows there.

| mutant | row | what it plants | must fail | predicted and measured: the case, the first record, the score (the model's, the fault's) |
|---|---|---|---|---|
| `reset-a-frame-late` | `rtle-learn-s16x1` | made at the edge that takes frame r + 1 | `the_moment_from_both_sides`, `a_frame_a_clock` | "a frame before the seam", record 54: 0 and 5,820,489,778 (the seam's window counted in the first update, which is then made); "(ii)", record 1254: 2,138,110,197 and 0 (the window judged at r + 1 lost) |
| `clears-before-the-copy` | `rtle-learn-s16x1` | cleared at once under a running copy | `a_frame_a_clock` | "(i)", record 624: -12,767,891,275 and 0 (the update at r reads zeros and makes no set). *Restated by the lead at round 10's close:* the 0 is part 2's value, and is stale. In round 9's last three gate runs and in RTL-W's run of 2026-12-10 the fault's score at record 624 is -2,191,769,262, against the model's -12,767,891,275: the record is still 624, the score is not 0. Section 17 found this line equal to the gate's, not to this table. Which part moved it is not traced here (E51) |
| `kept-add-cancelled` | `rtle-learn-s16x1` | the update's own window, being added at E_r, cancelled | `a_frame_a_clock` | "(i)", record 624: -12,767,891,275 and -7,452,717,695 (taps 1 to 5 of that window missing from the update) |
| `copied-taps-not-cleared` | `rtle-learn-s16x1` | the taps the copy has read left uncleared | `a_frame_a_clock` | "(iii)", record 1254: 953,014,510 and 3,533,155,151 |
| `full-not-lifted` | `rtle-learn-s16x1` | FULL at E_r against the counts before the clear | `full_lifted` | record 78: -1,187,484,906 and 0 (label 0 of 51 FULL, so the update makes no set) |
| `reset-leaves-a-count` | `rtle-learn-s24x3` | label 1's count not cleared | `the_moment_from_both_sides`, `e2s_pattern_at_three_taps` | "the reset at the seam", record 90: 266,051,478,694 and 1,616,715,284,448; E2's pattern, record 90: 317,062,760,088 and -49,315,042,267 |
| `window-into-the-old-sums` | `rtle-learn-s24x3` | the merge's base not zeroed | `a_frame_a_clock` | "(ii)", record 1254: 859,962,032,330 and 921,094,391,684 |
| `trailing-add-kept` | `rtle-learn-s24x3` | an add the reset clears never cancelled | `no_update_beside_it`, `a_frame_a_clock` | record 640: 1,591,875,306,247 and 1,628,387,413,581; "(iii)", record 1254: -345,708,229,667 and -460,892,231,065 |
| `follow-misses-the-last-tap` | `rtle-learn-s24x3` | the following clear misses tap T - 1 | `a_frame_a_clock` | "(i)", record 1260, the probe's first impulse, which is tap 5 alone: -29,802 and 13,554 |
| `follow-misses-the-last-tap` | `rtle-chain-s24x3` | the same at 128 taps | `reset_at_128_taps_both_sides` | "the reset at the seam", record 1284, the second commit's first: -1,676,921 and -1,767,740 |

**Nine more name no kind: each fault shows in a register, held by an assertion** (E22). Each first word, predicted and measured:

| mutant | row | what it plants | must fail | first register that differs (the design's, the model's) |
|---|---|---|---|---|
| `pending-at-the-making-edge` | `rtle-learn-s16x1` | RESET_PENDING judged without the frame at the edge | `refusals_of_a_reset` | `lrn_refusal` after reset(25) "with" at 21: 56 and 0 |
| `index-removed` | `rtle-learn-s16x1` | SWAP_INDEX's condition removed | `refusals_of_a_reset` | after reset(10) at 27: 0 and 20 |
| `refused-while-an-update-runs` | `rtle-learn-s16x1` | refused RESET_PENDING while an update runs | `taken_while_running` | after reset(25) at 22: 56 and 0 |
| `stopped-after-pending` | `rtle-learn-s16x1` | the chain's two lines swapped | `refusals_of_a_reset` | stopped with a reset written as named: 56 and 41 |
| `pending-removed` | `rtle-learn-s24x3` | RESET_PENDING's condition removed | `refusals_of_a_reset` | after reset(30) at 3: 0 and 56 |
| `index-one-below-taken` | `rtle-learn-s24x3` | a reset exactly one below the next index taken | `refusals_of_a_reset` | after reset(27) at 28: 0 and 20 |
| `stopped-removed` | `rtle-learn-s24x3` | CORE_STOPPED's condition removed | `refusals_of_a_reset` | stopped: 0 and 41 |
| `index-after-pending` | `rtle-learn-s24x3` | the chain's two lines swapped | `refusals_of_a_reset` | after reset(1) at 5: 20 and 56 |
| `named-bit-stuck` | `rtle-learn-s24x3` | `rs_named` never falls | `rows_of_a_reset` | at next index 21, after the reset at 20 is made: `lrn_reset_at` 20 and `reset_named` 1, where both are 0 |

*Found and mended at the first run of the mutants:* `refusals_of_a_reset`'s case "below the next index" was reset(26) at 27, which is exactly one below, the same as the next case. `index-one-below-taken` then first showed there and not at its own case. It is now reset(10) at 27, and the mutant first shows at reset(27) at 28, as its row says (E22).

**`bench_krnl_learn.py`'s three mutants that failed the definition's gate for the wrong reason** now fail for their own:
- `learner-word-not-read`: WORD at word 18, `lrn_cap_count_bits`, 0 for 32;
- `learner-refusal-in-krn-status`: WORD at word 68, `krn_status`, 4 for 0;
- `learner-not-reset-by-krn-reset`: WORD at word 73, `lrn_refusal` after `krn_reset`, 42 for 0.

Each is the same word and the same values as in part 1's second size (E23). The six words added to that test come after them, so no earlier word moved.

## 11. Every earlier bench unchanged

No earlier bench names a reset. So every earlier record, refusal and count is unchanged, unless the learner's ordinary path changed. That is held by the evidence: every earlier learner and kernel run's evidence against part 1's second size (E24). **Four earlier mutants edit lines this changes, and are re-expressed on the new lines with their tests and kinds unchanged:**
- `full0-removed` and `full1-removed`, on the FULL lines, which now read the counts as the reset leaves them;
- `channels-swapped`, on the add's two lines, which gained a zero base;
- `access`, on `x_access`, which knows `lrn_reset_at`.

Their evidence is equal, line for line, to part 1's (E24).

## 12. The cost, and the reset's time

**The cost, BELIEVED until the lead's out-of-context run** (`nice -n 19 bash hw/ooc.sh learn 100 <profile> <out> --file spec/undertone_pkg.sv --file rtl/learn/learn.sv`, against `docs/studies/SYN-learn.md`, SL1 and SL10):
- **The clear's write enables:** a synchronous-reset net a tap a label on the sums' flip-flops, now driven by `rst` or that tap's clear, with the thermometer of the taps the copy has read. About 600 to 1,100 LUTs for 2 x 128 taps (E26).
- **163 flip-flops** (COMPUTED, E27): `rs_lo` 32, `rs_r` 64, `acc_n` 64, and three bits (`rs_named`, `rs_eq`, `rs_follow`). *Restated in part 6 (VRTLE4):* **182** with part 5's: `rc_on`, `rc_was` and `rc_keep` (3), and `rc_next` and `rc_t` at TB = `$clog2(B_TAPS + 1)` = 8 bits each at 128 taps (E27).
- **About 60 LUTs** for two 64-bit comparisons, `rs_eq`'s and `acc_n`'s against u (E26).
- **About 3 to 6% of the learner under `s16x1` (SL1's 19,070 LUTs), and 1 to 1.5% under `s24x3` (74,618)** (E26).
- **No path is added in series:** `rs_now` is a register and the frame's take, and the clear's fanout has the shape `rst`'s already has. That it closes at 100 MHz is BELIEVED (E26).

*Restated by the lead on 2026-11-30, from the out-of-context run on the box (E43):* **the cost is about nine times the reading above.**
- **`learn` under `s16x1` at 100 MHz:** 29,390 LUTs against SL10's 19,668, **+9,722**; 26,798 registers, +241; WNS +5.417 ns, 0 failing endpoints.
- **Under `s24x3`:** 112,571 LUTs against SL1's 74,618, **+37,953**; 88,091 registers, +195; WNS +5.423 ns, 0 failing.
- **That is about 0.8 and 0.9 LUT a bit of the sums** (12,288 and 43,008 bits), where the reading above took the clear for one reset net a tap. That the clear is made as logic on each bit is BELIEVED, from that rate. No netlist was read.
- **`learn.sv` at `r7`'s base, `18a7b13`, is SL1's file byte for byte** (SL7, 797954c1...). So the difference is this work's, but for the definition's package, which has moved since.
- **Out of context it closes at 100 MHz with over 5 ns to spare.** In the kernel, the link's placement and timing say.

**The reset's time.**
- **It adds no clock to an update:** the copy and its passes are unchanged, and `update_finishes_within_f` passes as before.
- **Its clear takes no clock of its own:** it is at E_r, or at the copy's reads of each tap.
- **On the chain at 128 taps and the chain's rate, the `LEARN-RESET` lines** (E20):
  - **a reset at the update's own index** ended its clear 109 clocks after E_r under `s16x1` and 69 under `s24x3`. The copy reads its last tap 129 clocks after the update's make (its first two clocks after, then a tap a clock), and E_r is one frame, 20 or 60 clocks, after the make: 129 - 20 and 129 - 60 (COMPUTED from learn.md 2.3; measured as said);
  - **with no copy running** (the reset a frame before the seam), 0 clocks. *Restated in part 5:* 1 clock, since the sums are cleared at the edge after E_r (E39). The other three are as they were;
  - **a second reset inside the same copy** ended with it: 89 and 9 clocks after its own edge.
- **Each is within T + 1 = 129, which the bench asserts.** Windows are judged meanwhile, and each adds into taps already cleared, or into one cleared at that very edge.

**Run time** (E19). On a copy whose manifest held part 2's six rows alone, with their 19 mutants, the bench stage took 2 min 10 s of wall time. That is 25 runs, 348 s summed. The longest run, `rtle-chain-s24x3`, took 120 s, under the stage's longest, `learn-chain-s24x3`. In the gate's second size, six at a time, that is about 1 minute more (ESTIMATE, E19).

## 13. Limits of part 2

Each is stated by the behaviour it concedes.

11. **Nothing is synthesised.** The cost (section 12) and whether the clear's per-tap resets close at 100 MHz are BELIEVED until the lead's out-of-context run. *Restated by the lead at round 7's close (2026-12-01):* both are measured now. Out of context, the cost is about nine times section 12's reading (E43). In the kernel, part 2's clear did not close: the link of `176018a` routed at WNS -8.833 ns on it and gave no image (E37; [krnl.md](krnl.md), K44). Part 5's clear, a clock late and decided from registers, closed at 100 MHz in the link of `9bd2915` (E50; krnl.md, K45).
12. **The update made a frame late at the chain's rate** needs the truth at u not final, which the chain's injector makes rare (learn.md, limit 10). It is held on `learn_small` at every rate, and at a frame a clock.
13. **Taps at or above T are cleared and never written while T is constant,** so a fault in their clear is unseen.
14. **A reset at the index field's most** (frame 2^64 - 1) is reached by no bench.
15. **Two resets inside one copy** are held on the chain at the chain's rate, under each profile, and nowhere at a frame a clock.
16. **The kernel's bench holds one placement window an operation** (krnl-learn.md's limit): the clock a write lands at inside it is not chosen.
17. **Every mutant runs under one profile,** in the row that carries it.
18. **The equality is with the model's learner with resets.** That learner's own equality with E2's `Resetting` is LRN-D's to hold.
19. **A reset made at the same edge as a new one is named** keeps the row named. The register watch of the chain bench would not log such a pair; no bench names one there.
20. **Nothing here is evidence about sensitivity.**

## 14. Part 3: `e1` through the kernel's register path

Asked by the lead before the round's link: every kernel bench and every card day so far ran `e0`, whose id, 0, is also the pulse-id row's reset value. So a kernel that never routed that row to the injector would have passed them all, and E2's card day sends id 1 through the kernel for the first time.

**What the kernel does with the injector's rows** (READ, `rtl/krnl/undertone_krnl.sv`):
- `hit_inject` is the injector's whole block (line 222);
- `inject_valid = bus_valid && (!bus_we || hit_inject)` (line 228);
- the injector takes `bus_we`, `bus_addr` and `bus_wdata` as they are (lines 292 to 295);
- a host write outside the kernel's own block is forwarded with its address and word as written (line 645).

So the kernel passes the injector's whole range untouched, and no line of it treats the pulse-id row (0xF90) apart from the others. A fault that drops that row alone needs an address test the kernel does not have.

**The test, `e1_through_the_kernel`** (`rtl/tb/bench_rtle_krnl.py`, both profiles, through the AXI4-Lite port and the memory alone, every wait bounded in clocks):
- **Truth:** `e0` at 64 (3/1), `e1` at 192 (3/1), `e0` at 320 (-5/2), `e1` at 448 (7/3); 560 frames.
- **Held:** whole, by `krnl_learn_host.learning_run` with no learner operation, against `model.run.learning`: every slot of memory and every beat as written, the kernel quiet, the learner's counts at the end.
- **The start blob puts a coefficient on each channel's newest tap alone** (c + 2 for channel c), with one filter, a head weight of 1, no rectification, a pool of 1 and no shift. So each score record is its own frame's weighted sum, Σ (c + 2) x_c, and a sample added otherwise shows at that frame's own record.
- **The test asserts, of the model,** that the same truth with every `e1` record taken as `e0` first differs at record 193, the first `e1` record's sample 1. There `e0`'s 1 and `e1`'s 2, at 3/1, add 3 and 6, so the scores differ by 3 x Σ (c + 2).

**The mutant, `pulse-id-not-forwarded`** (the lead's ruling: the kernel's line 228). `inject_valid` gains `&& (bus_addr != REG_INJ_TRUTH_PULSE_ID_OFFSET)` for a write, so the row's word reaches no block. The injector keeps `t_pulse` at its reset value 0, and every record is taken as `e0`.
- **Predicted from the model** (the model's run against its run with every `e1` as `e0`): record 193, the model's score 14 and the fault's 8 under `s16x1`; 60 and 33 under `s24x3`.
- **Measured:** WORD at record 193, the design's score 8 where the model's is 14 (E29).
- **Its row is `rtle-krnl-s16x1` alone,** as every mutant runs under one profile. Under `s24x3` the fault is held by the test's own run and by no mutant.

## 15. Part 4: two cases of the reset no bench tried

VRTLE2, verifying part 2 (`7a9b445`), found no wrong answer in it. It named two cases no bench tried, each with a fault that every bench of part 2 would pass. Each is now a test of `rtl/tb/bench_rtle_learn.py`, on `learn_small` under both profiles, held to the model as that bench's other tests are, with VRTLE2's fault as its mutant. No RTL changed. The lead ruled the design on 2026-11-30, after 12:01.

**A WORD mutant was predicted before it ran, as in section 10:** a subclass of the model's learner, made wrong in the fault's place, run on the test's own streams (the bench's code for its frames, copied, with the model's own loop).

### Case 1: `a_second_reset_at_the_pending_index`

A reset at r is pending while the next index is r and frame r is not yet taken: the clocks where `rs_eq && !take`. A second reset named there is refused, RESET_PENDING. The design's condition is `x_rpending = w_rhi && rs_named && !rs_now`, with `rs_now = rs_eq && take`, which is 0 there.

Part 2's benches named a second reset only where `rs_eq` is 0 (an index below r) or where `rs_now` is 1 (the edge that takes frame r). So a design that judged RESET_PENDING by `!rs_eq` in place of `!rs_now` passed them all.

- **The case** (default spacing, T = 3):
  - records 3 to 51, six frames apart;
  - a reset at 30, named at 2;
  - an update at 56, named at 3;
  - a commit at 74, and a probe there.
- **The second reset,** at 40, is named at next index 30, in two runs:
  - early in that index's slot;
  - at its last clock, the edge just before the one that takes frame 30 (the placement "last").
- **The model** refuses it both times, RESET_PENDING. Its reset is made at 31, and the update's counts are (4, 4).
- **The mutant `pending-judged-by-rs-eq`** (on `rtle-learn-s16x1`) is VRTLE2's fault as written: `x_rpending = w_rhi && rs_named && !rs_eq`. The second reset is taken, and it moves the first to 40.
- **Predicted:** the learner subclass lets RESET_PENDING pass while the next index is the pending reset's r. Its counts are (2, 3) and its reset is made at 41. The first record that differs is 74, epoch 1:
  - under `s16x1`, the fault's score 4081206641 where the model's is 3169797652;
  - under `s24x3`, 62849627703 against 1010105020639.
  - It is a WORD, because the bench holds the records before any refusal register (`learn_host`'s Checks). Both runs predict the same.
- **Measured** (E32): WORD at record 74, the design's score 4081206641 where the model's is 3169797652.
  - The mutant fails at the first run, so the gate sees the early placement alone.
  - On a scratch copy whose test ran the last-clock run first, that run alone failed with the same record and the same scores.

### Case 2: `reset_at_the_copys_last_tap`

A reset made while an update's copy runs sets `rs_follow`, the clear that follows the copy, and the copy's last tap ends it. These are the two lines after `rs_eq`'s in `learn.sv`:

    if (rs_now && copy_old) rs_follow <= 1'b1;
    if (copying && (cp_k == T - 1)) rs_follow <= 1'b0;  // the copy's last tap: nothing left to follow

When the reset is made at the very edge where the copy reads its last tap, both lines act at that edge, and the end must win. At that edge `copy_next` is T, so the reset's immediate clear already takes every tap below T, and nothing is left to follow.

**The alignment,** worked from learn.md section 2.3 and the RTL, at a frame a clock:
- an update at 24, named before 24, is made at the edge after which the next index is 24;
- `cp_wait` holds one clock;
- the copy reads tap k at the edge that takes frame 25 + k;
- so with T = 6 it reads its last tap, 5, at the edge that takes frame 30, which is where a reset at 30 is made.

**The bench measures the alignment itself** (E34). A monitor samples `eng`, `cp_wait` and `cp_k` at every falling edge. After the records are held, the test asserts that at the falling edge before `rs_named` falls they were the copy's state, no wait, and T − 1, and it names what it saw if not. No add is running at that edge: the last window judged before it, label 1 of 18 at 24, writes its last tap at the edge that takes frame 29, and no record is at 30. That is worked from the clocks, not measured.

**The case** (a frame a clock, T = 6):
- records 6, 18, 42, 54, 666 and 678;
- an update at 24 and a reset at 30;
- updates at 654 and 1260;
- commits at 624, 1254 and 1860, each 600 frames after its update, since at a frame a clock an update finishes in clocks (learn.md, limit 2);
- after each commit a probe puts each tap of each channel alone into a score.

The model's counts are (2, 2), (2, 2) and (4, 4), and its reset is made at 31.

**Where the fault shows: the third update's set, not the second's.**
- Left set, `rs_follow` does nothing while no copy runs. At the second update's copy, it clears each tap at the edge where the copy reads it.
- The copy reads the value from before that edge. So **the second update's own set is whole.** What is lost is the live sums behind that copy: the windows 42 to 60, which the third update's set holds.
- That is why the case has a third update, and why its set is the evidence (the lead's ruling, Q2, after 12:01).
- No window is judged during the second update's copy, so the loss is every sum, with the counts kept.

**The mutant `follow-left-set-at-the-last-tap`** (on `rtle-learn-s24x3`) is VRTLE2's fault, written in one line: `if (copying && (cp_k == T - 1)) rs_follow <= 1'b0;` gains `&& !rs_now`.
- **It is the same fault as reversing the two lines.** Reversed, the set is written last and wins wherever both lines act.
- Both act only at an edge where a reset is made (`rs_now`) while the copy reads its last tap. `copy_old` holds whenever the engine is in its copy, so `rs_now && copying` implies the set's condition.
- At that edge the one-line form skips the end, and the set stands, so it gives what the reversed lines give. At every other edge one line acts or neither does, and the design and both forms agree.
- The one-line form was the lead's ruling (Q1, after 12:01).
- *Restated in part 5 (section 16):* the follow is now set a clock after the reset, only while the copy still runs. The same fault is that condition dropped, and the mutant is re-expressed so.

**Predicted:** the learner subclass clears every sum, keeping the counts, right after the second update is made. The counts are unchanged. The first record that differs is 1860, the third commit's, epoch 3:
- under `s24x3`, the fault's score 1082714801970 where the model's is 1004175091782;
- under `s16x1`, -4406234178 against -2457311192.

**Measured** (E33): WORD at record 1860, the design's score 1082714801970 where the model's is 1004175091782.

`a_frame_a_clock`'s third run, (iii), already meets case 2's alignment: its update is at 24 and its reset at 30. It has no update after the second, so this fault cannot show there.

**Run time** (E36). The two `rtle-learn` rows, now ten tests each, took 10 s and 17 s on a copy holding them alone with their 20 mutants. The two new mutant runs took 2 s and 3 s.

**Limits of part 4,** added to section 13's:

21. **Case 1's mutant fails at its first run,** so the gate's evidence is the early placement's. The last clock's was measured once, on a scratch copy with the runs the other way round (E32). *Restated by the lead at round 7's close (2026-12-01), from the verifier VRTLE3 (the round's ledger, 2026-11-30 12:41):* **no assertion of case 1 reads the condition the case is for.** That the second reset is named at a clock with `rs_eq && !take` follows from the case's script and the model alone; nothing in the test asserts that clock. What shows that the case reaches it is the mutant: `pending-judged-by-rs-eq` differs from the design only at such a clock, and it fails (E32). So a change of timing that moved the naming off those clocks would show in the gate as that mutant passing, not as the test failing.
22. **Case 2's alignment is held on `learn_small` alone,** at T = 6 and a frame a clock. No bench meets it on the chain or the kernel.
23. **That no add runs at case 2's reset edge is worked, not measured.** The monitor reads the copy's side only.

## 16. Part 5: the reset's clear a clock late, for the clock

**Why.** The lead's incremental link of 176018a (part 2's RTL) missed timing at 100 MHz: routed WNS -8.833 ns and 18,014 failing endpoints, with no image. The routed data is READ from the round's folder (`box/l-incr-timing-routed.rpt`, `failing_ends.txt`, `failing_starts.txt`), and the analysis is the parcel's ledger, 2026-11-30 14:13 and 15:36.
- **The worst path** runs from the kernel's `lv_next` to a sum's synchronous reset: 24 levels, 88.7% routing.
  - It goes through idx_n's add, a 64-bit compare into `wcode`, `named`'s mux, make's 64-bit compare, `copy_old` and the tap's clear enable. That is part 2's clear at E_r, at the end of the update's naming path.
  - **It crosses the SLR boundary 11 times.** Cells of the learner's logic are named under `u_inject` and `u_core` (for example `u_inject/acc_n_reg[15]_i_1`, `u_core/db_p00_i_97`), and the split floorplan places a cell by its hierarchy's name.
- **Every sum's reset pin fails** (12,288 under s16x1). So do 3,386 of their data pins, whose paths start at `acc_k`.
- **Part 2's other ends fail too:** `acc_on`, `rs_follow` and `rs_eq`.
- **The engine fails at about -7.8:** `peak`, `eng`, `cp_k`, `is_*`, `wr_n`, `got_n` and two DSPs' enables. These are make's fan-out, round 5's logic, which round 6's image closed.

**What changed: `rtl/learn/learn.sv` alone, ruled by the lead after 15:36. Each part answers one kind of failing path, and each answer is BELIEVED until the lead's next link shows it:**

| change | in learn.sv | answers |
|---|---|---|
| **R1, the sums' clear at E_r + 1** | `rc_on <= rs_now`, `rc_was <= (eng == E_COPY)`, `rc_next <= copy_next`, `rc_t <= T`. At E_r + 1, `rc_old = rc_was \|\| (eng == E_COPY && !cp_wait && cp_k == 0)` is `copy_old` as E_r had it, and tap k is cleared if `rc_on && (!rc_old \|\| k < rc_next \|\| k >= rc_t)`. The clear at the end of the block from `rs_now` is gone | the sums' 12,288 reset pins: the clear is now driven from registers |
| **R1b, the follow and the cancel at E_r + 1** | `fol_on = rs_follow \|\| (rc_on && rc_old)`. `rs_follow` is set at E_r + 1 if the copy still runs (`eng == E_COPY`). `acc_cut = rc_on && acc_on && acc_k != 0 && !(rc_old && rc_keep)`, with `rc_keep <= (acc_n <= upd_u)`, stops the add in progress at E_r if it is not the update's. `copy_old` and `keep_add` are gone | `acc_on` and `rs_follow` |
| **`rs_eq`'s line** | `rs_eq <= rnamed ? (idx_n == r_new) : (rs_named && !rs_now && (idx_n == rs_r))`: both equalities beside `wcode`, not after its mux. The same function | `rs_eq` |
| **`(* keep_hierarchy = "yes" *)` on `module learn`** | one attribute line. It changes synthesis, not function, and simulation reads it as nothing (Icarus 12.0 accepts it and prints no line) | the 11 crossings: no learner cell can be named under another block and placed by that block's pblock. That covers the engine's group, the label judgements, `cpy*`, `rs_r` and `rs_named`, and the core's own delay line, whose `take` was BELIEVED shared across the boundary |

**The data pins: a correction to the parcel's first reading.**
- The 3,386 data pins are the shared add, round 5's structure: `acc_k`, its 128-way read of the sums, one adder a channel a label, and the result to every tap. Part 2's `zb` is one select at that adder's input, about 96 loads under s16x1, not a net to every bit.
- Writing the add a tap at a time would make 256 adders under s16x1 and 768 under s24x3, an area ruling of its own that nothing in the data asks for. So the add stays indexed, with its base select `fol_at || rc_at`, and **the data pins are answered by `keep_hierarchy`** (placement), BELIEVED until the link.

**Not changed, the lead's ruling:**
- make's compares, which are round 5's logic;
- the floorplan (RTL-T's view registers into SLR1), the lead's fallback if the next link still fails across the boundary.

### The six cases: each reader sees what it saw

The sums are read in two places only, the add's base and the copy (`learn.sv`'s `sum0`/`sum1` reads, READ). So if those two read the same values at every edge, every copy, set, coefficient, record, count, register and refusal stays as it was.

**Two facts carry all six cases:**
- **`fol_at` and `rc_at`, the add's two zero-base terms, are made from registers alone:**
  - `fol_on` reads `rs_follow`, `rc_on` and `rc_old`;
  - `copying` reads `eng` and `cp_wait`;
  - `rc_old` reads `rc_was`, `eng`, `cp_wait` and `cp_k`;
  - the comparisons read `cp_k`, `acc_k`, `rc_next` and `rc_t`.
  - None reads an input of the module, `take` or `make`.
- **The add at its own tap wins over both clears at one edge.** The follow clear and the late clear are written in the block before the add, so for the tap the add writes, the add's nonblocking write is the last and stands. Its base is 0 exactly when either clear holds that tap at that edge (`fol_at` is the follow's tap, `rc_at` the late clear's mask, each read at `acc_k`). So a tap cleared and added to at one edge holds the window's sample alone, as before.

**The six cases:**
1. **At E_r the copy and the add read what they read before.** Every read is of the value before the edge, and part 2's clear at E_r was the last write there.
2. **At E_r + 1 the copy reads no tap the late clear holds:**
   - a copy running at E_r reads `cp_k + 1`, outside the mask (the taps below `cp_k + 1`);
   - a copy that read its last tap at E_r reads nothing more;
   - a make at E_r a frame late leaves no tap below T in the mask. Its copy reads tap 0 at E_r + 1, and the follow (`fol_on`) clears it there, as before;
   - a make at E_r at its own index waits a clock, so its first read is at E_r + 2;
   - no other copy reads before E_r + 2.
3. **At E_r + 1 an add's base on a tap the mask holds is 0,** the value part 2's clear at E_r left. The adds there are:
   - a window judged at E_r, at tap 0;
   - the update's kept add, at a tap at or past `copy_next`, so outside the mask;
   - never the cancelled one (`acc_cut` stops it).
4. **A cancelled add's write at E_r lands on a tap the mask holds,** and the clear at E_r + 1 takes it:
   - a window judged after the make trails or ties the copy, so its tap is at most `cp_k`;
   - with `copy_old` 0, the mask is every tap;
   - when `copy_old` holds but the copy did not read at E_r (a wait, or a late make), every add in progress is the update's, so none is cancelled.
5. **From E_r + 2 every tap holds what it held before.**
6. **A second reset made at E_r + 1** (named at E_r, "with") has its own registers at E_r + 2, with the mask of its own edge.
   - The add at E_r + 2 reads that mask by case 3.
   - At E_r + 1, the first reset's clear and the second's making do not meet: the follow and the cancel are decided from E_r's registers.

**The sums differ from part 2's only between E_r and E_r + 1, in taps the mask holds, which nothing reads then.**

**The follow's set needs the copy still running.** When the reset met the copy's last tap at E_r (part 4's case 2), the engine has left E_COPY by E_r + 1, so nothing is set. Without that term the follow stays set past the copy's end: VRTLE2's fault again, and its mutant (below).

### The benches and the mutants

**Two new tests in `bench_rtle_learn.py`,** at a frame a clock under both profiles:
- **`a_window_at_the_resets_edge`:** no update running. An add writes its last tap at E_r, and a window judged at E_r has its tap 0 added at E_r + 1, onto the late clear.
- **`two_resets_back_to_back`:** resets at 30 and 31, the second named at the edge that makes the first. *Restated in part 6 (VRTLE4):* this said both were inside one copy, and neither was. As re-timed (section 17), the first is mid-copy at tap 3 and the second comes after the copy has ended. Two resets inside one copy are held on the chain alone.

The third case the analysis named, a late make beside a reset under `s24x3`, is `a_frame_a_clock`'s (ii), which runs under both profiles.

**`bench_rtle_chain.py`'s `ResetClock`** reads `rs_follow` a clock after `rs_named` falls, since the follow is set there now. **Its `LEARN-RESET` clocks, measured again** (E39):
- 109, 1, 109 and 89 under `s16x1`;
- 69, 1, 69 and 9 under `s24x3`.

Every follow ends where it did. The reset with no copy running ends a clock after its edge, where it ended at its edge before: the sums are cleared there now.

**Every earlier bench is held unchanged** (E38). On a copy holding the 19 rows that build `learn.sv`, with their 133 mutants:
- every evidence line of the 137 runs it shares with 4e3b5bb's gate is equal, 501 lines, the nine re-expressed mutants' among them;
- the 4 lines that differ are the two new tests' under each profile, new;
- the 3 runs that are new are the new mutants.

**Nine mutants re-expressed:** the same faults, in the lines they now live in.

| mutant | its edit now |
|---|---|
| `reset-a-frame-late` | `rs_eq`'s new line, each equality against `r + 1` |
| `clears-before-the-copy` | `rc_old = 1'b0` |
| `kept-add-cancelled` | `acc_cut` without `!(rc_old && rc_keep)` |
| `copied-taps-not-cleared` | the mask and `rc_at` without `< rc_next`: two edits, where part 2's was one (below) |
| `window-into-the-old-sums` | `fol_at = 1'b0` |
| `trailing-add-kept` | `acc_cut = 1'b0` |
| `follow-misses-the-last-tap` (both rows) | `fol_on` in place of `rs_follow` |
| `follow-left-set-at-the-last-tap` (part 4) | R1b's set without `eng == E_COPY` |

**`copied-taps-not-cleared` is the one whose edits grew** (VRTLE4's point, part 6). Part 5 reads the clear's mask in two places: the late clear, and the add's zero base (`rc_at`), at the tap an add writes at E_r + 1. Part 2's fault left the copied taps uncleared at E_r, so an add at E_r + 1 onto one of them added onto the old value. In part 5's lines that is both terms without `< rc_next`: the clear's mask, and `rc_at`. Editing the clear alone would leave `rc_at` zeroing that tap, half the fault. So it is the same fault as part 2's, in two edits, and its evidence is equal to part 2's (E38).

**Three new mutants,** each predicted from a learner subclass before it ran (a script of the parcel's own, `predict6.py`):

| mutant (row) | its fault | predicted | measured |
|---|---|---|---|
| `late-clear-adds-onto-the-old-sum` (s16x1) | `rc_at = 1'b0`: a window judged at E_r adds its tap 0 onto the old sum | `full_lifted`: WORD at 78, the fault -1230289011, the model -1187484906; `a_window_at_the_resets_edge`: WORD at 660, -381622976 against 183331843 | both as predicted, record and scores (E40) |
| `late-make-not-followed` (s16x1) | `rc_old = rc_was`: the late make's copy reads cleared taps | `a_frame_a_clock` (ii): WORD at 624, 1141235197 against 1058929422; (i) and (iii) the same as the model | (i) IDENTICAL; (ii) WORD at 624 with those scores (E40) |
| `mask-from-the-copy-now` (s24x3) | the mask and `rc_at` read the current `copy_next`: a reset on the copy's last tap clears nothing | `reset_at_the_copys_last_tap`: WORD at 1254, the second update's set, -3047820527616 against -2929544027932 | as predicted (E40) |

**Run time** (E41). On that copy, the 19 rows and 133 mutants took 4 min 43 s of wall time: 155 runs, 1,405 s summed. The two `rtle-learn` rows took 10 s and 20 s.

### Limits of part 5

24. **Whether the paths close is the link's to say,** not a simulation's or an out-of-context run's: the inputs of `learn` are unconstrained there. Every answer in the table above is BELIEVED until then. *Restated by the lead at round 7's close (2026-12-01):* the link has said it. The full link of `9bd2915`, part 5's RTL with the split floorplan, closed at 100 MHz: DATA_CLK 100 asked and achieved, and no failing endpoint (E50; [krnl.md](krnl.md), K45). That each change answers the group the table gives it stays BELIEVED: the link shows that the whole closes, and left no failing path to name. Limits 25 and 26 stand.
25. **`keep_hierarchy` also stops synthesis sharing `take` with the kernel's `l_take`, and `l_next`'s add with idx_n's.** Two adds now run in a row where one merged add stood. That this costs less than the crossings it removes is BELIEVED.
26. **Make's naming path is round 5's, unchanged.** If the next link fails there with every cell in SLR1, that path is the next remedy's, not part 2's.

## 17. Part 6: VRTLE4's points on part 5

VRTLE4 verified part 5 (37c6054). It read the six cases of section 16 against `learn.sv` and held all six, and found the RTL right. Its points on the benches and the words, each answered here. **No line of `learn.sv` changed.** The lead ruled the design on 2026-11-30 after 16:30, and the timing of point 1 after 16:33.

**A monitor of the design's own registers, `ResetEdges`** (`bench_rtle_learn.py`, beside `LastTap`):
- At every falling edge where `rc_on` is up, a clock after a reset's edge E_r, it keeps two samples of `eng`, `cp_wait`, `cp_k`, `acc_on`, `acc_k` and `acc_n`: the one before E_r, which is what E_r read, and the one after.
- Resets made back to back are each seen, though `rs_named` stays up between them.
- It counts falling edges, so the clocks between two resets' edges are measured.

**1. `two_resets_back_to_back` did not do what its words said** (VRTLE4's monitor). Neither reset was inside the copy: the first was made on the copy's last tap, and the second with no copy.
- **The cause** was clocks with no frame, which the copy reads through and my timing did not count. At a frame a clock, the "with" reset's lower word is written in index 30's slot. The host's check of its refusals (`learn_host.check_op`: two reads and a clear) follows the frame that carries its upper word.
- **Re-timed, and stated as the design runs it** (the lead's DECISION):
  - the update at 28, made at its own index;
  - records 6, 18, 54 and 66, so no window is judged between 24 and 54;
  - the resets at 30 and 31, the second "with".
- **The design's samples, asserted** (E45):
  - at the first reset's edge, `(E_COPY, no wait, cp_k 3)`: mid-copy;
  - at the second's, `(E_PEAK, no wait, cp_k 6)`: the copy has ended.
- **The clocks with no frame:**
  - from the edge that takes frame 30 to the one that takes frame 31, **8 clocks under both profiles** (`RESET-GAP`, MEASURED, E46): the check's 7 clocks with no frame, and the frame;
  - before frame 30, the lower word's write costs 2 clocks. That is COMPUTED from tap 3 at frame 30 and the copy's start two clocks after the make (learn.md 2.3), not counted by the monitor.
- **The limit: learn_small, with its copy of 6 taps, cannot hold a "with" reset mid-copy right after another.** The host's check between their frames is longer than what is left of the copy. **Two resets inside one copy are held on the chain alone,** by `bench_rtle_chain.py`'s `two_resets_in_one_copy` at 128 taps (section 9; LEARN-RESET 109 and 89 under `s16x1`).
- **The faults it now catches,** each predicted before it ran (the parcel's ledger, 2026-11-30 16:35, against learn.sv) and measured (E47):
  - `clears-before-the-copy` (`rc_old = 1'b0`, now also `must_fail` this test);
  - the new `rc-was-dropped` (`rc_old` without `rc_was`, `s24x3`). At the first reset's next edge the copy is at tap 4 with no wait, so that term is 0 and `rc_old` is 0, as under the first.
  - Under either, that edge clears every tap, and the copy reads tap 5 as 0 a clock later. **WORD at record 634,** the first impulse after the commit at 628: the RTL 0 where the model has 59246 (`s16x1`), and 0 where it has -62846 (`s24x3`).

**2. An add of a window judged at `upd_u + 1`, in progress at a reset mid-copy:** the new `an_add_judged_after_the_make`.
- **The setup:** the update at 24 is made at its own index, and label 0 of 25 is judged at next index 25. Its add writes tap k at the edge where the copy reads tap k. The reset at 27 meets both at tap 2.
- **The design's sample at that edge, asserted** (E45): `(E_COPY, no wait, cp_k 2, acc_on 1, acc_k 2, acc_n 25)`.
- **The model:** counts (1, 1) then (2, 3). The window is in the sums the reset clears, so the add is cancelled.
- **The new mutant `keep-one-past-the-update`** (`rc_keep <= (acc_n <= upd_u + 1)`, `s16x1`) keeps the add. Its taps 3 to 5 meet the follow, add onto 0, and land in the new sums.
- **Predicted and measured: WORD at record 1254,** the second commit's first probe record: the RTL 926732883 where the model has 937885194 (E47).

**3. learn_small now resets mid-copy:** `two_resets_back_to_back`'s first reset, at tap 3, and `an_add_judged_after_the_make`'s reset at 27, at tap 2, each asserted from the design. Before part 6 only the chain bench did, and `rc-was-dropped` is caught on learn_small now (E47).

**4. `a_window_at_the_resets_edge`** now asserts from the design that just after the reset's edge an add has begun, at tap 0, of a window judged at next index 30: `(acc_on 1, acc_k 0, acc_n 30)` (E45). That is beside the model's log entry, which said the same of the model.

**5. Words:**
- E27 is restated to 182 flip-flops (section 12);
- section 16 says why `copied-taps-not-cleared` edits `rc_at` as well;
- E38 gives the arithmetic of its 137 runs.

**Every earlier bench unchanged** (E48). On a copy holding the two `rtle-learn` rows with their 25 mutants, against 37c6054's gate (`20261130-155242-4e3b5bb`): 23 runs are in both, and 69 evidence lines are equal. 7 differ, each named:
- `an_add_judged_after_the_make` under each profile: new;
- `two_resets_back_to_back` under each profile, its case re-timed and relabelled: the old label's line is gone, and the new one is IDENTICAL, 1,271 and 1,285 records;
- `clears-before-the-copy`'s line for its new `must_fail`: WORD at 634, as predicted. Its `a_frame_a_clock` line is equal to the gate's.

The 2 new runs are the new mutants.

### Limits of part 6

27. **A "with" reset mid-copy right after another is not reachable on learn_small** (point 1). It is held on the chain at 128 taps, at the chain's rate, and at no frame a clock.
28. **The clocks with no frame are the bench's host, not the design's.** A host that wrote faster would put the second reset inside the copy, and no bench does.

## 18. Register

"The stage on a copy" is `python tools/check_rtl.py rtl-benches --root <a copy> --state <a folder>`, run from this tree, on a copy of the tree's files whose `rtl/tb/benches.toml` keeps only the rows named. Each run was made on 2026-11-30 with the TimeSheet's answer FREE, on a desktop that also held cft-debris's notice B0511 (at most four processes, no timings), with the lead's own gate running in the lead's checkout at times.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| E1 | `e0` and `e1` each have 64 samples; both are 0 at nine samples, j = 0, 8, 16, 24, 32, 40, 48, 56 and 63, and they differ at the other 55; each ends in 0 | READ | `spec/undertone_pkg.sv`, `PULSE_E0_SAMPLE_*` and `PULSE_E1_SAMPLE_*` | the package |
| E2 | At each amplitude the benches use of magnitude 1 or more, every non-zero sample of `e1` gives a delta other than `e0`'s at that sample, and a change of one in any of them changes its delta; at 1/2 only 26 of `e1`'s 55 changes show | COMPUTED | `model/inject.py`'s rounding, lines 41 to 46, applied to `spec/constants.py`'s pulses by a script of the parcel's own that imports nothing of `model/`; `bench_rtle_inject.py` asserts 55 changed frames a record | a bench's count of changed frames |
| E3 | `inject.sv` names every sample by the package's name, `PULSE_E1_SAMPLE_j` and `PULSE_E0_SAMPLE_j` on case line j, and every length through `pulse_length` | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_rtl_e_pulse_table.py`: 22 passed | that test |
| E4 | `e1` has 29 odd samples, 15 of them with an even floor at 1/2; `e0` has 26 and 15 | COMPUTED | `spec/constants.py`'s pulses; `bench_rtle_inject.py` asserts `e1`'s 15 | a recount |
| E5 | Lines 1 to 278 of `inject.sv` keep their count, line 279 is `always_comb begin`, and every build of the stage on a copy printed the listed line and no other: 8 build logs read, 8 lines, for this parcel's two rows; 20 and 20 for the four injector rows | MEASURED | `tests/test_p0_rtl_gate.py`'s test of the committed list; the stage on a copy, the two runs of E12: their OK lines | a build line not on the list |
| E6 | The injector's two rows on a copy of `18a7b13` and on a copy of this work: under each profile 99 evidence lines in each, 98 equal by (test, label) in verdict, count of words and both digests; the one that differs is `refusal_pulse_unknown`'s `e1` case (1 word before, 101 now) | MEASURED | the stage on a copy holding `inject-s16x1` and `inject-s24x3`, 09:38:08 to 09:38:24 on `18a7b13`, and on a copy holding those and this parcel's rows, 09:51:29 to 09:51:50; the two `out/inject-s*.evidence.jsonl` compared line by line | a rerun of either |
| E7 | Each of the six new mutants failed each test it names with a WORD mismatch at the frame, and with the difference, of section 3's table, in both runs that held them | MEASURED | the stage on a copy holding the four injector rows (09:51:29) and on one holding this parcel's two (09:57:03): "16 mutant run(s) each failed as named" and "6 mutant run(s) each failed as named"; each run's `out/*.mutant.*.evidence.jsonl`, first MISMATCH a test, read against the table | a rerun |
| E8 | `refuses-nothing` and `every-refusal-misnamed` fail `refusal_pulse_unknown` at "a pulse_id no pulse is declared for", WORD at 0: frames where the model refuses, and the register 30 where the model's code is 31 | MEASURED | the stage on a copy holding the four injector rows, 09:51:29: those runs' evidence | a rerun |
| E9 | The manifest had 222 mutants at `18a7b13` and has 228; each `old` is in its file once when its turn comes; 11 and then 17 edit `inject.sv`, and none moves its line 279 | MEASURED | a script of the parcel's own that applies every mutant's edits in order, 2026-11-30 09:55 | a mutant that does not apply in the gate |
| E10 | Each of the text test's twelve findings, taken out alone in a copy of the tree, fails at least one of its controls | MEASURED | a script of the parcel's own that disables each `found.append` in turn and runs the test file in the copy, 2026-11-30, 09:54 to 09:55: none survived | a finding taken out with every control passing |
| E11 | The store held 131,072 bits and holds 132,096, 0.78% more; a 16-bit id would add 16,384, 12.5%; the table held 1,024 bits of constants and holds 2,048 | COMPUTED | 1,024 x (64 + 32 + 32); 1,024 x 1; 1,024 x 16; 64 x 16 and 128 x 16, from `MAX_INJECT_PENDING` and the truth record's widths in `spec/undertone_pkg.sv` | the arithmetic |
| E12 | This parcel's two rows alone: 12 tests in 2 runs, 17,902 records, 6 mutant runs, 11.1 s of wall time, the runs 9 s and 10 s and the mutant runs 3 to 5 s, 42 s summed; the injector's two rows alone on `18a7b13`: 30 tests, 20,768 records, 10 mutant runs, 16.2 s; the four rows with this work: 42 tests, 38,870 records, 16 mutant runs, 20.4 s | MEASURED | the stage on a copy, 09:57:03 to 09:57:15, 09:38:08 to 09:38:24 and 09:51:29 to 09:51:50: each OK line, `time`, and the runner's lines "ran <run> in <n> s" | a rerun under another load |
| E13 | These rows add about 7 s to the second size's bench stage | ESTIMATE | E12's 42 s of runs over the stage's six at a time | the gate's stage time against round 6's |
| E14 | About 40 LUTs for the table, the stored bit and the check, against a store of about 2,000 to 2,700 LUTs of distributed RAM; no path lengthened | BELIEVED | section 5's reading | the lead's out-of-context run |
| E15 | Run alone under `pulse-id-not-stored`, the case of records written while a stream runs fails at frame 62, the RTL's sample 1,371 above the model's: `e0`'s sample 42 at 3/2, -795, read as `e1`'s, 576 | MEASURED | the stage on a copy whose manifest holds `rtle-inject-s16x1` with that mutant alone, and whose `e0_and_e1_interleaved` runs that case alone, 2026-11-30 10:00: "1 mutant run(s) each failed as named", and its evidence | a rerun |
| E16 | Part 1's second size against round 6's: 260 runs in both, 2,588 evidence lines equal by (test, label, place) in verdict, kind, place, words and both digests, 10 different, each `refusal_pulse_unknown`'s `e1` case in the injector's two rows or that test's first mismatch in `every-refusal-misnamed` and `refuses-nothing`; 8 runs new | MEASURED | the `out/*.evidence.jsonl` of `verify/state/20261130-100152-0746368/rtl-benches` (this parcel's worktree) and of `verify/state/20261130-062702-e0177a9/rtl-benches` (the lead's checkout), compared line by line by a script of the parcel's own, 2026-11-30 10:17 | a rerun of either |
| E17 | Part 2's benches pass under both profiles against the model with resets: `rtle-learn` 8 tests a profile, `rtle-chain` 2, `rtle-krnl` 1; with `krnl-learn`, 28 tests, 28,972 records identical, 31 mutant runs each failed as named | MEASURED | the stage on a copy holding `rtle-learn-*`, `rtle-chain-*`, `rtle-krnl-*` and `krnl-learn-*`, 2026-11-30 11:10:36 to 11:13:06: its OK line | the gate's second size |
| E18 | Every bench of part 2 holds what its docstring's table says of the model: the update counts and the resets made that each test asserts of the model | MEASURED | the same runs: each test's assertions on the model's learner (`updates_counts`, `resets`), which passed | a rerun |
| E19 | Part 2's six rows alone with their 19 mutants: 22 tests, 23,452 records, 2 min 10 s of wall time, 25 runs summed 348 s, the longest `rtle-chain-s24x3` at 120 s; in the second size about 1 minute more | MEASURED | the stage on a copy holding those six rows, 2026-11-30 11:14:29 to 11:16:40: its OK line, `time`, the runner's "ran" lines; the minute is an ESTIMATE, 348 s over six at a time | the gate's stage time |
| E20 | The LEARN-RESET clocks at 128 taps: a reset at the update's index ended its clear 109 clocks after its edge under `s16x1` and 69 under `s24x3`; with no copy running, 0; a second reset in one copy, 89 and 9; each at most T + 1 = 129 | MEASURED | the run of E19: the lines `LEARN-RESET` in `out/rtle-chain-*.log`, the same in the run of E17 | a rerun |
| E21 | Each part 2 WORD mutant failed each named test at the record, and with the score, a subclass of the model's learner made wrong in its place predicted | MEASURED | the model's predictions by a script of the parcel's own (the bench's streams copied, `model.run`'s loop, a subclass a fault), 2026-11-30 11:09 to 11:10; the evidence of the runs of E17 and of the stage on a copy holding `rtle-learn-*` alone (11:13:50 to 11:14:08), first MISMATCH a test | a rerun |
| E22 | Each part 2 register mutant failed its test at the register and values section 10 names; `index-one-below-taken` showed first at reset(26) at 27, itself exactly one below, until that case was made reset(10), well below; then at reset(27) at 28 | MEASURED | the results files of the same runs, each test's failure message | a rerun |
| E23 | `learner-word-not-read`, `learner-refusal-in-krn-status` and `learner-not-reset-by-krn-reset` fail at words 18, 68 and 73 with the values of part 1's second size | MEASURED | the run of E17 against `verify/state/20261130-100152-0746368`, each mutant's first MISMATCH | a rerun |
| E24 | Every earlier bench that builds `learn.sv`, run before the gate on copies, against part 1's second size: 111 runs in both, 421 evidence lines equal, 2 different, each `learner_rows_through_the_port`'s line (81 words then, 87 now, its six added at the end) | MEASURED | the stage on copies, 2026-11-30: 10:43:36 (`learn-s16x1`, `learn-s24x3`, `learn-chain-s16x1`, `rtlt-krnl-s16x1`, 69 mutants: 72 runs in both, 270 equal), 11:10:36 (`krnl-learn-*`: 13, 33 equal, 2 different), 11:17:09 (`krnl-first`, `krnl-max`, `krnl-small-*`, `host-first`, `learn-chain-s24x3`, `rtlt-krnl-s24x3`, 27 mutants: 26, 118 equal); each compared line by line with `verify/state/20261130-100152-0746368` | the gate's second size, compared the same way |
| E25 | No line of `rtl/krnl/undertone_krnl.sv`, `rtl/learn/learn_port.sv`, `rtl/learn/learn_small.sv` or `rtl/learn/learn_chain.sv` changed | MEASURED | `git diff --quiet 18a7b13 -- <the four>` at this commit | that command |
| E26 | The reset adds about 600 to 1,100 LUTs for the clear's per-tap resets and the thermometer, about 60 for two 64-bit comparisons, 3 to 6% of the learner under `s16x1` and 1 to 1.5% under `s24x3`, and closes at 100 MHz. *Restated by the lead: wrong by about nine times in its LUTs; E43 measures them* | BELIEVED | section 12's reading: 2 to 4 LUTs a tap a label, 2 x 128 taps; SL1's totals in `docs/studies/SYN-learn.md` | the lead's out-of-context run of `learn` under each profile |
| E27 | The reset's registers are 163 flip-flops in part 2, and 182 with part 5's (restated in part 6) | COMPUTED | 32 + 64 + 64 + 3, from `rtl/learn/learn.sv`'s declarations of `rs_lo`, `rs_r`, `acc_n`, `rs_named`, `rs_eq`, `rs_follow`; part 5 adds `rc_on`, `rc_was`, `rc_keep` (3) and `rc_next`, `rc_t` (2 x 8, TB = `$clog2(129)` at 128 taps): 163 + 19 = 182 | a recount |
| E28 | `e1_through_the_kernel` passes under both profiles, every record the model's; with `reset_through_the_kernel`, `rtle-krnl`'s two rows hold 4 tests and 7,680 records, in 25 s and 67 s | MEASURED | the stage on a copy holding `rtle-krnl-s16x1` and `rtle-krnl-s24x3` without mutants, 2026-11-30 11:48:15 to 11:49:23: its OK line and the runner's lines | the gate's second size |
| E29 | `pulse-id-not-forwarded` failed `e1_through_the_kernel` with a WORD at record 193, the design's score 8 where the model's is 14, which the model's run with every `e1` as `e0` predicted (record 193, 8 against 14 under `s16x1`; 33 against 60 under `s24x3`) | MEASURED | the prediction, a script of the parcel's own that runs `model.run.learning` on the test's case twice, 2026-11-30 11:49; the stage on a copy holding both `rtle-krnl` rows with that mutant, 11:49:46 to 11:51:02: "1 mutant run(s) each failed as named", and its evidence | a rerun |
| E30 | The kernel passes the injector's whole register range untouched: no line treats the pulse-id row apart | READ | `rtl/krnl/undertone_krnl.sv` lines 222, 228, 292 to 295 and 645 | that file |
| E31 | `a_second_reset_at_the_pending_index` and `reset_at_the_copys_last_tap` pass under both profiles, every record the model's; the two `rtle-learn` rows hold 20 tests and 14,616 records | MEASURED | the stage on a copy holding `rtle-learn-s16x1` and `rtle-learn-s24x3` without mutants, 2026-11-30 12:11:03 to 12:11:20: its OK line and each run's evidence | the gate's second size |
| E32 | `pending-judged-by-rs-eq` failed `a_second_reset_at_the_pending_index` with a WORD at record 74, the design's score 4081206641 where the model's is 3169797652, which the learner subclass predicted (record 74 under both profiles; 62849627703 against 1010105020639 under `s24x3`); with the last-clock run first, that run alone failed at the same record with the same scores | MEASURED | the prediction, a script of the parcel's own, 2026-11-30 12:01; the stage on a copy holding both `rtle-learn` rows with their mutants, 12:11:39 to 12:12:01; and on a scratch copy of `rtle-learn-s16x1` whose test's two runs were in the other order, 12:12:29 to 12:12:40 | a rerun |
| E33 | `follow-left-set-at-the-last-tap` failed `reset_at_the_copys_last_tap` with a WORD at record 1860, the third commit's, the design's score 1082714801970 where the model's is 1004175091782, which the learner subclass predicted (record 1860 under both profiles; -4406234178 against -2457311192 under `s16x1`) | MEASURED | the prediction, 2026-11-30 12:01; the stage on a copy holding both `rtle-learn` rows with their mutants, 12:11:39 to 12:12:01 | a rerun |
| E34 | In `reset_at_the_copys_last_tap`, at the edge where the reset at 30 is made, the design's copy reads its last tap: `eng` E_COPY, `cp_wait` 0, `cp_k` 5, under both profiles | MEASURED | the test's monitor and its assertion, which passed in E31's runs | a run in which the assertion fails |
| E35 | `follow-left-set-at-the-last-tap` is the same fault as the two `rs_follow` lines in reverse order: the two differ from the design only at an edge with `rs_now`, `copying` and `cp_k == T - 1`, and there both leave `rs_follow` set | READ | `rtl/learn/learn.sv`, the two lines after `rs_eq`'s, and `copy_old`'s and `copying`'s definitions | a run of the reversed form that differs |
| E36 | The two `rtle-learn` rows with their 20 mutants: 22 runs, 82 s summed, the rows 10 s and 17 s, the two new mutant runs 2 s and 3 s, 22 s of wall time | MEASURED | the stage on a copy, 12:11:39 to 12:12:01, and its runner's lines | the gate's second size |
| E37 | The incremental link of 176018a routed at WNS -8.833 ns with 18,014 failing endpoints. Its worst path runs from `lv_next_reg[1]` to `u_learn/sum0_reg[11][29]/R`, 24 levels and 11 SLR crossings, through learner cells named under `u_inject` and `u_core`. Every sum's reset pin fails, and 3,386 sum data pins fail from `acc_k` | READ | the lead's `box/l-incr-timing-routed.rpt` (its kernel clock's paths from line 2300), `failing_ends.txt`, `failing_starts.txt` and `failing_ends.tcl`, in the round's folder | the routed checkpoint |
| E38 | With part 5, every row that builds `learn.sv` passes: 148 tests, 62,466 records identical, 133 mutant runs each failed as named. Every evidence line shared with 4e3b5bb's gate (`20261130-121444-176018a`) is equal, 501 in 137 runs; the 4 that differ are the two new tests', new. *The arithmetic (part 6):* the copy made 155 runs, 22 of rows and 133 of mutants. 15 mutant runs fail before any record is held and write no evidence file, so 140 runs have one. 3 of those are the new mutants, which leaves 137 in both | MEASURED | the stage on a copy holding those 19 rows, 2026-11-30 15:45:46 to 15:50:29; the parcel's evidence diff; the arithmetic from that copy's runner log (155 runs) and out folder (140 evidence files) | the gate's second size |
| E39 | LEARN-RESET under part 5: 109, 1, 109 and 89 clocks (`s16x1`); 69, 1, 69 and 9 (`s24x3`); the second, with no copy running, was 0 before | MEASURED | the `rtle-chain` rows' logs in E38's run | the gate's second size |
| E40 | `late-clear-adds-onto-the-old-sum`, `late-make-not-followed` and `mask-from-the-copy-now` each failed at the record and with the scores section 16's table predicts from the model | MEASURED | the prediction, `predict6.py` (the parcel's), 2026-11-30 15:43 to 15:44; E38's run | a rerun |
| E41 | The 19 rows that build `learn.sv`, with 133 mutants: 4 min 43 s of wall time, 155 runs, 1,405 s summed | MEASURED | E38's run and its runner's lines | the gate's second size |
| E42 | `keep_hierarchy`, R1 and R1b answer the groups of E37 as section 16's table says, and the next link closes nearer round 6's margins. *Restated by the lead at round 7's close (2026-12-01):* the next link, of `9bd2915`, closed at 100 MHz with no failing endpoint (E50). That half is measured there; which change answers which group of E37 stays BELIEVED | BELIEVED | E37's reading; rtlt.md section 5 | the lead's next link |
| E43 | *The lead's, 2026-11-30:* `learn` at 100 MHz out of context on `7a9b445`. Under `s16x1`: 29,390 LUTs (3,814 as memory), 26,798 registers, 12 DSP, WNS +5.417 ns, 0 failing of 92,338 endpoints, against SL10's 19,668 LUTs and 26,557 registers. Under `s24x3`: 112,571 LUTs (3,942 as memory), 88,091 registers, 12 DSP, WNS +5.423 ns, 0 failing of 246,446, against SL1's 74,618 and 87,896 | MEASURED | `nice -n 19 bash hw/ooc.sh learn 100 <profile> <out> --file spec/undertone_pkg.sv --file rtl/learn/learn.sv` on the box, 11:56:06 to 12:18:54, by the lead's `box_ooc7.sh`; its log kept in the round's folder and not committed; SL1 and SL10 in `docs/studies/SYN-learn.md` | another run of the same command |
| E44 | *The lead's, 2026-11-30:* `inject` at 100 MHz out of context on `7a9b445` under `s16x1`: 5,469 LUTs (1,972 as memory), 3,916 registers, 1 block RAM tile, 2 DSP, WNS +6.511 ns, 0 failing of 18,556 endpoints. *Restated by the lead at round 7's close (2026-12-01):* the runs section 5 names on `18a7b13`, and under `s24x3`, were not made in round 7. So the injector's difference from before part 1 is not measured, and E14 stays BELIEVED | MEASURED | `nice -n 19 bash hw/ooc.sh inject 100 s16x1 <out> --file spec/undertone_pkg.sv --file rtl/inject/inject.sv` on the box, 12:18:54 to 12:20:56, the same script | another run of the same command |
| E45 | The design's samples at the resets' edges are as section 17 states: `two_resets_back_to_back` `(1, 0, 3)` then `(2, 0, 6)`; `an_add_judged_after_the_make` `(1, 0, 2, 1, 2, 25)`; `a_window_at_the_resets_edge` after its edge `(1, 0, 30)`; under both profiles | MEASURED | `ResetEdges` and the tests' assertions, which passed on a copy of the two `rtle-learn` rows, 2026-11-30 16:36:02 to 16:36:26; the first sample pair also seen as the failing message of 16:32:57 to 16:33:14 | the gate's second size |
| E46 | From the edge that takes frame 30 to the one that takes frame 31 in `two_resets_back_to_back`: 8 clocks, under both profiles | MEASURED | the `RESET-GAP` lines of E45's run | a rerun |
| E47 | `clears-before-the-copy` and `rc-was-dropped` failed `two_resets_back_to_back` with a WORD at 634, the RTL 0 where the model has 59246 (`s16x1`) and -62846 (`s24x3`); `keep-one-past-the-update` failed `an_add_judged_after_the_make` with a WORD at 1254, 926732883 against 937885194; each as predicted before it ran | MEASURED | the predictions, `predict7.py` and the ledger's entry of 2026-11-30 16:35; E45's run | a rerun |
| E48 | Part 6 leaves every other evidence line of the two `rtle-learn` rows equal to 37c6054's gate: 69 lines in 23 runs; the 7 that differ are named in section 17 | MEASURED | E45's run; the parcel's evidence diff against `20261130-155242-4e3b5bb` | the gate's second size |
| E49 | The two `rtle-learn` rows with their 25 mutants: 27 runs, 94 s summed, the rows 12 s and 17 s, 24 s of wall time | MEASURED | E45's run and its runner's lines | the gate's second size |
| E50 | *The lead's, round 7's close (2026-12-01):* a full link of `9bd2915` (part 5's RTL), at 100 MHz with no `--floorplan`, so the split. The placement judged PASS, its WNS estimate +0.035 ns. Routed: DATA_CLK 100 asked and achieved; the design's WNS +0.055 ns, 0 failing of 711,011 endpoints, that slack a clock of the platform's (`GTYE4_CHANNEL_TXOUTCLK[3]_7`); the kernel's clock, `clk_kernel_00_unbuffered_net`, WNS +0.169 ns, 0 failing of 285,968. The image bff24405...0ff0ff | READ | the link's folder copied back to the round's folder, `box/box-back-r1/l-r1/out/`, matched by SHA-256: the manifest, `undertone_hw.xclbin.info` and `impl_1/hw_bb_locked_timing_summary_routed.rpt`; the round's ledger, 2026-12-01 09:52 and 14:32; [krnl.md](krnl.md), K45 | those files |
| E51 | *The lead's, round 10's close (2026-12-15):* `clears-before-the-copy`, in `rtle-learn-s16x1`, fails `a_frame_a_clock` at record 624 with the score -2,191,769,262 against the model's -12,767,891,275, not the 0 of section 10's table; the same value is in round 9's last three gate runs, `20261207-144216-afcbbd5`, `20261208-112704-afcbbd5` and `20261208-173306-8236baa` | MEASURED | parcel RTL-W's step 2b-i, 2026-12-10 10:05:02 to 10:09:40, each mutant's first mismatch read against its prediction; RTL-W's ledger, entry 10:13 of 2026-12-10; the lead's ledger, `Data/runs/2026-12-10-r10/ledger/lead.md`, entry 11:26 of 2026-12-10 | that mutant's evidence line in the gate's second size |
