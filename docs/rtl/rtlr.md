# The replay: recorded noise read from memory, in RTL

Parcel RTL-R, round 8, 2026-12-02. The kernel's fabric had no replay ([source.md](source.md), limit 13): its frames came from the source's noise alone. This parcel adds `krnl_replay`, a module that reads a recording's payload from memory through the kernel's own master and offers its frames where the source's go, so that stage E3's recorded noise can run on the card ([the round's plan](../plans/R8-recorded-noise-in-the-fabric.md), track A). The design was ruled by the lead on 2026-12-02 (the round's ledger, `lead.md`, 08:28), every ask as recommended. **It is held to the reference model word for word, in simulation only**, under both sample formats. How the RTL side works at all is [README.md](README.md); the kernel is [krnl.md](krnl.md).

**The model is the authority.** Frame i of a replayed run is frame `rpl_first + i` of the payload in the buffer, as `model.source.parse_recording` reads it (the reader `Replay` is), and every record the kernel writes in a replay run is the model's run of those frames: `model.inject.inject`, then `model.detector.Core`. Nothing here is evidence about sensitivity. A bench that passes says the fabric's frames and records equal the model's on the streams it ran.

*Restated by the lead at round 8's close (2026-12-03):* it is no longer in simulation only. The out-of-context check measured its cost (section 10; RR16), the full link of `174246a` closed the kernel at 100 MHz with it ([krnl.md](krnl.md), K46), and on the card it replayed E3's recordings in 35 runs, every record the model's (RR17; [CARD-r8.md](../studies/CARD-r8.md)). That is bit identity on one card, in s16x1, at 100 MHz; a pass here is still not evidence about sensitivity.

## 1. What it is, and where

| what | where |
|---|---|
| the replay | `krnl_replay`, the second module of `rtl/krnl/undertone_krnl.sv`, instance `u_replay` |
| its rows, its start, its frames' select, its refusals in `krn_refusal` | `undertone_krnl`, the first module of the same file |
| the queue at small maxima | `rtl/krnl/krnl_small.sv`: `REPLAY_QUEUE` 8 beats |
| what the benches predict, without a simulator or the model | `rtl/tb/rtlr_plan.py`, held by `tests/test_rtl_r_plan.py` |
| the read side of the memory model | `rtl/tb/krnl_mem.py`, `ReadMemory` |
| the host's moves and the model's side | `rtl/tb/krnl_host.py`, from "the replay" on |
| the benches | `rtl/tb/bench_rtlr_replay.py`, `bench_rtlr_krnl.py`, `bench_rtlr_first.py`, and `bench_rtlr_host.py` (the host library's replay call) |
| the rows and the mutants | `rtl/tb/benches.toml`, from "RTL-R (round 8)" on; `tests/test_rtl_r_manifest.py` |

- **The read path is the read channels of `m_axi_gmem`**, the kernel's one master, which until now only wrote. No second master: under s16x1 a piece of E3's held-out stretch, 100 blocks, fits beside its records in one HBM segment (parcel E3C's figures, RR6), and a second master would cost a port, an interface, an argument and an HBM path in SLR0, where round 7's image closed by +0.169 ns. **`hw/kernel.xml`, `hw/package_kernel.tcl` and `hw/link.cfg` are unchanged.** The host allocates the replay's buffer in the bank of the argument at `krn_buffer`'s offset, as it allocates the records'.
- **The module is in the kernel's file,** not a file of its own. A new packaged file would change the fixed list of sources in `tests/test_bld_ooc.py` (not this parcel's) and the sources of the eleven bench rows that build the kernel. `hw/ooc.sh krnl_replay <MHz> <profile> <out>` finds it among the packaged sources; its clock port is `clk`.
- **The rows are the kernel's**, in its block, after the hole at 0xE38 that `bench_krnl_small` holds (section 2). The plan's text put them in the source's free words; the lead ruled the kernel's block for this parcel's reasons, recorded for the close: rows in the source block would need new ports on `source.sv`, which `seam.sv` and `learn_chain.sv` instantiate, and the replay's refusals belong beside the records buffer's in `krn_refusal`.

## 2. The registers and the refusals

| row | offset | access | words | what |
|---|---|---|---|---|
| `rpl_mode` | 0xE3C | rw | 1 | 0: the run's frames are the source's noise; 1: the replay buffer's. 0 after `ap_rst_n` and after `krn_reset` |
| `rpl_buffer` | 0xE40 | rw | 2 | the replay buffer's base, bytes: the address of its frame 0 |
| `rpl_size` | 0xE48 | rw | 2 | the buffer's size from its base, bytes |
| `rpl_first` | 0xE50 | rw | 2 | the buffer's frame that is the run's frame 0 |
| `rpl_late` | 0xE58 | ro | 2 | frames of the last replay run, after its first, not ready at their slot; a read of the lower word holds the upper |

- **No replay row starts anything. `krn_start` starts a run, of noise or of replay by `rpl_mode`.**
- `rpl_mode` written with anything but 0 or 1: REGISTER_ACCESS, not taken. Then, as every other replay row's word, while a run goes: KERNEL_BUSY, not taken. `rpl_late` written: REGISTER_ACCESS.
- **`krn_reset` clears every replay row to 0**, where it keeps `krn_buffer`, `krn_size` and `krn_frames`: after it, a host that knows nothing of the replay runs today's noise, whatever the last host left armed (the lead's ruling A8, which E1F's card side rests on). *Restated by the lead at round 8's merge (2026-12-02), VRTLR's point 5:* one register outside the rows keeps its value: `late_hold`, which holds `rpl_late`'s upper word when its lower word is read, is cleared by `ap_rst_n` alone. After `krn_reset`, a read of `rpl_late`'s upper word with no read of its lower word first gives the last run's held upper half. Read the lower word first, as `krn_records` is read; no bench reads the upper word alone, and no run can make it nonzero (limit 17).

**At `krn_start` with `rpl_mode` 1**, in this order, the first seven today's ([krnl.md](krnl.md), section 5):
1. any value but 1: REGISTER_ACCESS;
2. a run going: KERNEL_BUSY;
3. `done` falls;
4. a refusal latched: not taken, and nothing more latched;
5. `krn_frames` 0: STREAM_LENGTH;
6. `krn_buffer` not a multiple of 32: BUFFER_ALIGN;
7. `krn_size` under 32 x `krn_frames`, or past 2^64: BUFFER_SIZE;
8. `rpl_buffer` not a multiple of 32, one beat of the master: **REPLAY_ALIGN**;
9. (`rpl_first` + `krn_frames`) x the frame's bytes, rounded up to 32, more than `rpl_size`, or `rpl_buffer` plus it past 2^64: **REPLAY_SIZE**. A buffer longer than the run is taken, and every byte the replay asks for lies inside [`rpl_buffer`, `rpl_buffer` + `rpl_size`);
10. the replay buffer and the records buffer, each as its size declares, sharing a byte: **REPLAY_OVERLAP**;
11. the run goes. The replay begins; the source is not started and `src_frames` is not written, so there is no RUN_START.

Steps 8 to 10 are `krnl_replay`'s own, five registered stages after the start, one add of at most 70 bits each; the start's answer comes when they are decided.

**During a replay run**, a read answered other than OKAY, an answer with no read asked for, one under an ID other than 0, or RLAST on a beat other than its burst's last: **MEMORY_READ**, in `krn_refusal`. From that beat on no beat is queued and no read asked for. The frames whose every byte came before it are offered, and their records written: `krn_records` counts them. The run ends at `done` once every read asked for is answered and the chain has drained, and no RUN_LENGTH is latched for it, as after MEMORY_WRITE.

The four names are the fabric's alone, codes 57 to 60; the model raises none. They are not BUFFER_ALIGN and BUFFER_SIZE again because both buffers' refusals land in one register.

## 3. A run of noise is today's

`rpl_mode` is 0 after `ap_rst_n` and after `krn_reset`. With it 0, `krn_start` takes today's states (S_LO to S_ST_CHK) and starts the source, and nothing of the replay's is asked for: its read address is never offered. Four of the lines a noise run takes changed, each to today's value in a noise run (*restated by the lead at round 8's merge, VRTLR's point 6:* five, with RUN_LENGTH's line, which gains `!rd_err &&`; `rd_err` is cleared at S_ST_CHK and is 0 in a noise run):
- the injector's frames come through a select that is the source's in a noise run (`run_rp`, the run's source, latched at its start);
- the run's frame count counts the same selected frames;
- the run's end has two terms more, the replay's stop (read only in a replay run) and the replay's being busy (it is idle in a noise run);
- the latch has one term more, MEMORY_READ, which is raised only in a replay run.

The rows 0xE3C to 0xE5F were REGISTER_ACCESS on a write and 0 on a read before; no earlier bench reads or writes them. **Every earlier bench and mutant passes unchanged**, and no earlier mutant needed re-expressing (section 9).

## 4. The frames: the rate, the reader, the queue

- **The rate is the source's, never faster.** A frame is offered at most once every PERIOD clocks, PERIOD the source's own (`rtl/source/source.sv`: 5 + 15 clocks a sample, a sample a channel): 20 under s16x1, 60 under s24x3. With memory in time, frame 0 comes PERIOD clocks after the run begins and each frame after it PERIOD clocks after the one before, so the injector, the core and the learner see today's cadence. When memory is late a frame waits, and the next comes PERIOD clocks after it. Records are indexed by frame, so a wait changes no record.
- **`rpl_late`** counts the frames after the first that were not made by their slot: a card day reads from it whether the replay kept the source's rate (the plan's T1). It does not count how long a frame waited. *Restated by the lead at round 8's close (2026-12-03):* on the card day it read 0 in each of the 35 replay runs, so no frame after the first waited past its slot (RR17).
- **The reader.** Bursts of INCR, a beat a slot, ID 0, as the writer's. A burst is as many beats as are left, at most 16 (or the queue's depth, if less), **and never across a 512-byte boundary**, so never across a 4 KB page. One offered at a time, at most 8 unanswered. **A burst is asked for only while the queue has room for it**, counting the beats asked and not answered, so the queue never overflows and RREADY is always high.
- **The queue** is `REPLAY_QUEUE` beats of 256 bits: 64 in the packaged top, 2 KB, which is 1,024 frames under s16x1 and at least 227 under s24x3; 8 in `krnl_small`.
- **The frames.** The head beat is shifted out a byte a clock; the run's leading bytes in its first beat are skipped; a frame's bytes are shifted in from the top, so that its first byte ends lowest. A frame takes its own bytes' clocks and a clock for each beat begun, at most about 11 under s24x3, and waits in a one-frame hold for its slot.

## 5. Both profiles, and the payload

The payload is `model.source`'s: frame by frame, channel by channel, each sample two's complement, little-endian, in its whole bytes. Under s16x1 a frame is 2 bytes and never crosses a beat. Under s24x3 a frame is 9 bytes, channel c in bytes 3c to 3c + 2, and 8 frames of every 32 cross a beat's edge. **Both profiles' samples are whole bytes, so a frame's bytes in order are the frame word itself**: no sign to extend, and no range to check, since each profile's range is the whole of its two's complement range and every byte pattern is a sample in it. A profile whose samples are not whole bytes stops the simulation at time zero, by name (limit 6).

## 6. The model

**No change.** The model defines a payload's bytes (`stream_bytes`, `recording`) and their frames (`parse_recording`). A run's frames are a slice of them from `rpl_first`. The benches make each payload with `model.source.recording`, read the model's frames back with `parse_recording` (its header and hash checked), and put the bytes after the header in the memory model: **the fabric never sees a header.** The host checks each recording's header and hash before it writes the payload (parcel E3C).

## 7. The benches, and what each holds

**`bench_rtlr_replay`**: the replay alone, top `krnl_replay` at its default queue of 64 beats, two rows. Its frames are held directly, each against the model's, by `harness.hold`, with one word more for the replay's state after the run (faults, stopped, busy):
- `frames_are_replays`: from frame 0; from a first frame whose first byte is inside a beat, under random latency and holds; and a run longer than the queue, across a 4 KB page, from inside a beat, with a fast memory. Every gap at least a period; the bursts `rtlr_plan`'s; no fault of protocol.
- `hand_worked_bytes`: a payload worked by hand, held to the model's reading and to the replay's.
- `the_rate_is_the_sources`: a memory always ready. Frame 0 exactly a period after the start's answer, every gap after it exactly a period, and `late` 0.
- `late_frames_are_counted`: the answers held twice, long enough to empty the queue. The frames the model's; `late` the bench's own count of the gaps longer than a period.
- `refused_at_its_edge`: every refusal of the start in its order, a start while a run goes among them, each reading nothing and offering nothing; the starts at each edge taken.
- `read_error_stops_it`: SLVERR, RLAST early, an answer under ID 1, an answer no one asked for. The fault once, the frames before the bad beat exactly, stopped, no address after the fault, idle only when every beat asked for is answered.
- `identity_on_axi_ram_read`: cocotbext-axi's `AxiRamRead`, a third party's read slave, under its own pauses.
- `control_model_frame_skipped`: the comparison handed a model with a frame skipped reports WORD there.

**`bench_rtlr_krnl`**: through `krnl_small`, two rows. Records held as `bench_krnl_small` holds them, from memory and as written:
- `identity_replay`: E0's shape, truth records, a first frame inside a beat, random holds of all five channels; done only after every write and read is answered; and, on its words, the model of a stream with frame 5 skipped reported at the record the model says.
- `replay_wraps_the_queue`: longer than the queue of 8 beats, across a page, the answers held to empty it, `rpl_late` at least 1; then a noise run and a replay run with both memories always ready, whose records are written exactly a period apart.
- `noise_is_todays`: runs of noise after `ap_rst_n`, with the replay's rows written to refusable values, with them written to a replay's values and `rpl_mode` 0, and after `rpl_mode` 1 and `krn_reset`. Each the model's noise run, no read address ever offered, and every replay row 0 after `krn_reset`.
- `replay_is_not_the_noise`: the source handed a table and a seed and the replay armed. The records are the replay's, and the test names the record at which the model's noise run would part from them.
- `refused_at_the_replays_edge`: the kernel's own checks first, each with the replay's arguments wrong too; the replay's three in order; `rpl_mode`'s values and `rpl_late`'s words; every word of the replay's rows refused KERNEL_BUSY in a run, which stays the model's.
- `read_error_refused`: SLVERR on a beat. MEMORY_READ alone, `krn_records` the frames before the bad beat, memory those records and the pattern after, no read asked for after it, done only after the last read is answered (held 3,000 clocks). An answer no one asked for: MEMORY_READ, every record right. MEMORY_READ cleared by the host while the run goes: no RUN_LENGTH at its end. And then, with no `krn_reset`, a run of noise: the source's frames reach the injector again, the stopped replay does not end the run, and every record is the model's core going on from the replayed frames into the noise.

**`bench_rtlr_first`**: the packaged top at the first build's maxima, one row under both profiles. One run of E0's shape laid out as E3C lays a card day's replay out: a 4 KB guard before the payload, the address written the payload's first byte, `rpl_first` 0, the buffer longer than the run, all above 2^32; random holds; every record the model's.

**`bench_rtlr_host`**: the host library's own replay call (parcel E3C's `host/library.py`) over the packaged top, one row under both profiles, added at round 8's merge for E3C's Q10, before the card day. The library runs through its coroutine driver, in the card's order (open, reset, load, replay, start, finish, replay_report, records), over HOST's simulated backend with the replay's memory beside the records' (`ReplaySim`):
- `replay_through_the_library`: three recordings, their payloads together not whole beats, the truth written before the start. Every record the model's run of the recordings' frames. The library's writes as the kernel took them and reads back: `rpl_buffer` the payload's first byte past the 4 KB guard, `rpl_size` the payloads rounded up to a beat, `rpl_first` 0, `rpl_mode` written last. The replay read nothing of the guard; the bursts are `rtlr_plan`'s; the library's read-back gives each recording's SHA-256 and the guard intact.
- `control_library_reads_the_guard`: a library broken in a subclass to write `rpl_buffer` as the buffer's own address. The records are, word for word, the model's run of the guard's pattern, and against the true model they part at record 1, the score. *Restated by the lead at round 8's close (2026-12-03), a limit of the verifier VQ10's pass (its point 3):* "record 1" is not asserted. The test computes the record where the model's run of the guard's frames first parts from the true model's, and asserts that the run is reported WORD there, in the score; that the record is 1 under each profile is the model's, read from the run's output (RR15), not held by the test.
- `control_library_size_not_rounded`: a library that declares `rpl_size` as the payloads' bytes, not rounded to a beat. The kernel refuses the start, REPLAY_SIZE, and the library raises it by that name, no record written and no read asked for.

**The library and the RTL agree** (RR15): the library's call, as it stands in `r8`, needed no change.

**Why a fault cannot hide in these streams.** Every sample of a payload is distinct from every other in its run, and no sample's bytes are all one byte (`rtlr_plan.distinct_frames`), so a frame skipped, repeated or moved, or its bytes or channels reordered, changes the stream at that frame. Runs start inside a beat, are longer than the queue, cross a 4 KB page, and meet random latency and holds of every channel, from two read slaves. A fault of the frames is held first on the frames themselves, by the replay's own bench, since the records are a view of the frames that can hide some faults.

## 8. The mutants

All edit `rtl/krnl/undertone_krnl.sv`. Each is read against the frame or record, and the field, it predicts, never by its verdict alone (README, limit 12).

| row | mutant | the fault | must fail | predicted |
|---|---|---|---|---|
| replay s16x1 | `a-frame-skipped` | the sixth frame made is never held | frames_are_replays | WORD, r1, frame 5 |
| replay s16x1 | `a-beat-read-twice-at-a-burst-edge` | each burst after the first begins a beat early | frames_are_replays | WORD, r2, frame 251: buffer frame 240 where 256 is due |
| replay s16x1 | `samples-big-endian` | a frame's bytes shifted in from the bottom | frames_are_replays | WORD, r1, frame 0, its two bytes swapped |
| replay s16x1 | `first-frame-ignored` | the start's address leaves `rpl_first` out | frames_are_replays | WORD, r2, frame 0: buffer frame 0 where 5 is due |
| replay s16x1 | `read-error-taken` | RRESP not read | read_error_stops_it | WORD, the SLVERR case, word 43: a poisoned frame where the state word is due |
| replay s16x1 | `page-rule-dropped` | the 512-byte boundary not kept | frames_are_replays | the memory model's fault: a burst of r3 across a 4 KB page |
| replay s16x1 | `credit-ignored` | a burst asked for without room | frames_are_replays | WORD, r3, frame 5: the run's second beat overwritten by its 66th |
| replay s24x3 | `channels-0-and-1-swapped` | channels 0 and 1 trade places | frames_are_replays | WORD, r1, frame 0: channels 0 and 1 differ, channel 2 right |
| replay s24x3 | `a-frame-offered-twice` | the hold not emptied when the eighth frame is offered | frames_are_replays | WORD, r1, frame 8: frame 7 again |
| replay s24x3 | `late-not-counted` | `late` never counts | late_frames_are_counted | `late` 0 against the bench's count |
| replay s24x3 | `rlast-not-checked` | RLAST not read | read_error_stops_it | WORD, the RLAST case, word 42 |
| replay s24x3 | `stops-never` | `stopped` never rises | read_error_stops_it | the bounded wait for idle |
| replay s24x3 | `replay-alignment-checked-above-bit-0` | the base's bit 0 not checked | refused_at_its_edge | a base one byte off answered 0 |
| replay s24x3 | `size-not-rounded-to-a-beat` | the size held to the last byte, not the last beat | refused_at_its_edge | a buffer of 90 bytes for 90 answered 0 |
| krnl s16x1 | `replay-start-runs-the-noise` | a start ignores `rpl_mode`: the noise table's frames in the replay's place | replay_is_not_the_noise | WORD at the record where the noise run parts from the replay run, its score |
| krnl s16x1 | `read-fault-not-latched` | the kernel ignores the replay's fault | read_error_refused | `krn_refusal` 0 where MEMORY_READ is due |
| krnl s16x1 | `done-before-the-reads` | the run's end does not wait for the reads | read_error_refused | done read with a read unanswered |
| krnl s16x1 | `replay-buffer-taken-while-running` | `rpl_buffer`'s lower word taken in a run | refused_at_the_replays_edge | no KERNEL_BUSY |
| krnl s24x3 | `noise-start-reads-memory` | a noise start also starts the replay | noise_is_todays | a read address offered in a run of noise |
| krnl s24x3 | `stopped-ignored-by-the-kernel` | the run's end does not take the replay's stop | read_error_refused | the bounded wait for done |
| krnl s24x3 | `krn-reset-keeps-the-replay` | `krn_reset` clears no replay row | noise_is_todays | WORD at the record where the armed replay parts from the noise run, its score |

**Read against the evidence** (the stage on a cut copy, 2026-12-02 11:19 to 11:21, RR10), every one failed where the table says:
- the frames' mutants at the frame and channel predicted. `a-beat-read-twice-at-a-burst-edge` offered 0x976C at r2's frame 251, which is buffer frame 240 (the model's 0x7ADC is buffer frame 256). `a-frame-offered-twice` offered frame 7's channel 0, 0x3292, again at frame 8. `credit-ignored` offered buffer frame 2032 at r3's frame 5, the first frame of the run's 66th beat (beat 127 of the buffer), as predicted;
- `read-error-taken` gave the poison 0xDEDE at word 43, and `rlast-not-checked` a frame at word 42, each where the state word is due;
- `page-rule-dropped`: "read burst 4 at 0x100034FC0 of 16 beats ... crosses a 4 KB page", r3's;
- the two record mutants, `replay-start-runs-the-noise` and `krn-reset-keeps-the-replay`, at record 1, the score: record 0's score does not reach frame 0 under e0's matched filter, whose last coefficient is 0;
- the rest by the message of the assertion each names (`krn_refusal reads none`, `done was read ... with a read unanswered`, `a run of noise offered a read address at 3 clock(s)`, the bounded waits).

**Fifteen probes beside them, not in the manifest** (the round's ledger, RTL-R, 11:22): each a condition of the RTL removed alone, run once on a cut copy. Each failed a named test: frames a clock sooner; frame 0 counted late; the overlap unchecked; an answer with no burst asked for taken; the ID unread; a start while a run goes taken; beats queued after a fault; empty extents overlapping; bursts after a fault; RUN_LENGTH after a cleared MEMORY_READ; a noise start keeping the replay's frames; the replay's stop read in a noise run; the replay's frames never selected; `krn_reset` keeping `rpl_first`; the replay's refusal not latched. The answer no one asked for carries RLAST low in the memory model, so that the check of a burst outstanding, and not the check of RLAST, is what must see it: with RLAST high, that probe survived its first run, the RLAST check seeing the beat instead.

## 9. The rule: what of earlier work this touches

- **Two files that earlier benches build changed:** `rtl/krnl/undertone_krnl.sv`, which eleven rows build and 31 earlier mutants edit, and `rtl/krnl/krnl_small.sv` (one parameter more), which the two `krnl-small` rows build and no mutant edits. `rtl/source/source.sv` is unchanged, with its ten mutants and `build_lines.toml`'s line 187.
- **No earlier mutant was re-expressed.** Each of the 31 `old` texts still occurs once in the file and is not written again by the replay's code. `tests/test_rtl_r_manifest.py` holds it in the first size, for every mutant on the two files.
- `krnl_mem.py`'s `Memory` and every earlier function of `krnl_host.py` are unchanged; the replay's helpers are appended.

## 10. The cost, and timing

**BELIEVED, until the lead's out-of-context check measures it:** about 1,000 to 1,500 LUTs, 1,200 to 1,500 flip-flops and 0 to 4 block RAMs. The queue, 16,384 bits, is about 300 LUTs as distributed RAM or four block RAMs. Every path is from a register to a register, with one add of at most 70 bits a stage. The replay sits in the compute unit's pblock, in SLR0, with the master and the injector it feeds, so no path of its crosses the SLR boundary. The command is `nice -n 19 bash hw/ooc.sh krnl_replay 100 s16x1 <out>`, and the same under s24x3. **Out of context it says nothing of the kernel** (CLAUDE.md, trap 31): the link judges the rest.

*Restated by the lead at round 8's close (2026-12-03):* **the out-of-context check measured it,** on `174246a`, 2026-12-02 from 13:50:14 (RR16). Under s16x1: 1,592 LUTs, 300 of them as memory, 1,471 registers, no block RAM, WNS +6.561 ns, 0 failing of 4,487 endpoints. Under s24x3: 1,722 LUTs, 300 as memory, 1,654 registers, no block RAM, WNS +6.557 ns, 0 failing of 4,847. So the LUTs are above the belief's 1,000 to 1,500 under both profiles, and the registers inside its 1,200 to 1,500 under s16x1 and above it under s24x3. As this paragraph says, that is "no register-to-register path fails", never "it closes in the kernel". **The link said the rest:** the full link of `174246a`, with this module in it, closed at 100 MHz, the kernel clock with +0.267 ns to spare ([krnl.md](krnl.md), K46).

**What it costs the simulator.** The replay's process runs at every clock of every kernel bench, idle or not. Its cost in a run of noise was measured on the row `host-first` under s24x3, alone on two copies of the tree, one with the replay and one with the kernel before it (2aba270's), in the order with, without, without, with: 47, 43, 41 and 39 s, means 43.0 and 42.0 s, a ratio of 1.02, inside the spread of each side alone (RR14). That row had been stopped at its limit of 80 s in a run of the second size on a loaded desktop, six runs side by side; by that measurement the load stopped it, not the replay.

## 11. For the host

- Allocate the replay buffer in the group of the argument at offset 0xE00 (`krn_buffer`'s). Write the payload there, after checking the recording's header and hash.
- The library's call that does this, parcel E3C's `replay` in `host/library.py`, is held against this RTL by `bench_rtlr_host` (section 7).
- Write `rpl_buffer` (a multiple of 32: a 4 KB guard before the payload is taken), `rpl_size`, `rpl_first` and `rpl_mode` 1, after `krn_reset` and before `krn_start`, every run: `krn_reset` clears them.
- The run's length is `krn_frames`, as for noise. The source's table and seed are neither needed nor checked in a replay run.
- After the run: `krn_refusal` (REPLAY_ALIGN, REPLAY_SIZE, REPLAY_OVERLAP, MEMORY_READ among its names), `krn_records`, and `rpl_late`.
- The registers bound nothing short of memory; a buffer and a run's records in one segment are the host's to fit.

## 12. Limits

Each is stated by the behaviour it concedes.

1. **One simulator, nothing built.** Only Icarus Verilog 12.0 has read this RTL. Whether Vivado takes two modules from one file as written (BELIEVED: ordinary Verilog), how it maps the queue, and whether the kernel closes at 100 MHz are the out-of-context check's and the link's. *Restated by the lead at round 8's close (2026-12-03):* both have said it. Vivado synthesised `krnl_replay` from the kernel's file out of context under both profiles, with 300 LUTs as memory and no block RAM, as section 10's queue in distributed RAM would be (BELIEVED: no netlist was read), and no register-to-register path failing at 100 MHz (RR16); and the full link of `174246a` closed the kernel at 100 MHz ([krnl.md](krnl.md), K46).
2. **Real HBM is not simulated.** Its latency, its errors and its ordering of one ID's answers (BELIEVED in order, as AXI4 has it; the specification not read) are not seen. The read slave is this parcel's reading of AXI4, cross-checked against cocotbext-axi's `AxiRamRead`.
3. **Reads and writes share one port of one pseudo-channel.** The models answer them independently; that the platform does too is BELIEVED.
4. **A memory that never answers a read holds the run**, as one that never answers a write does: done waits for every answer.
5. **Read answers outside a replay run are not looked at.** One that arrives between runs is not refused.
6. **A profile whose samples are not whole bytes is refused at build time.** There a payload's sample could be out of range and would need its sign extended; the replay does neither.
7. **The payload is not checked in the fabric.** That the buffer holds the recording's bytes is the host's, which checks each header, its hash and `blocks.json` before writing.
8. **Frame 0 waits for the first read.** A replay's timing from its start differs from a noise run's by that latency; `rpl_late` counts later waits and not their length.
9. **The replay reads its buffer once,** from the run's first frame to its last. No wrap and no loop.
10. **The overlap is checked between the two declared extents only,** not against any other memory.
11. **Done waiting for the replay's last read is held on one run**: in `read_error_refused` the last beat of each burst is held 3,000 clocks, past the run's own end. A read held longer is not tried.
12. **Every mutant runs under one profile.** A fault that showed under the other profile only is held by the benches' own tests, under both, and by no mutant.
13. **The packaged top's queue of 64 beats is wrapped only in the replay's own bench**, not through the kernel, where `krnl_small`'s 8 are.
14. **The rate is held equal to the source's by a measurement, not by a shared constant.** PERIOD is written in the replay by `source.sv`'s formula; the benches hold the two equal.
15. **Under s24x3 a piece of 100 blocks does not fit beside its records in one segment** (E3C's figures). This round's card day is s16x1; a later round's s24x3 would need a second master or smaller pieces. *Restated by the lead at round 9's close:* round 9 made no s24x3 card day, since its s24x3 try gave no image (RR18). Its cases for one, parcel S24C's, took the smaller pieces, each held under the frames a run holds beside its replay under s24x3 ([s24c.md](../host/s24c.md), S7); none has run on the card. The replay on the card is still held in s16x1 alone, where round 9's colour try also replayed from HBM ([CARD-e2k.md](../studies/CARD-e2k.md)).
    *Restated by the lead at round 10's close:* **the replay has now run on the card under s24x3, in S24C's smaller pieces.** On `img-s24a` (2026-12-11), S24C's `replay` and `replay_order` each replayed its 64 recordings from HBM and read them back, 1,048,640 records a run, every record the model's, and `replay_order` was SEEN at record 1 ([CARD-s24c.md](../studies/CARD-s24c.md), CS4). On `img-v11b` (2026-12-15) the same day's 12 runs were IDENTICAL again, `replay_order` SEEN ([CARD-v11.md](../studies/CARD-v11.md), D8). Neither run has a learner, so the learner on replayed frames is still held on the card under s16x1 alone (RR19).
16. **The bound of 8 bursts unanswered is never reached** at the queues built, 64 and 8 beats: after the first, every burst is as long as the queue allows, so at most about six are ever out. No test reaches the bound, and a replay without it passes every test here.
17. **`rpl_late`'s upper word is never seen nonzero.** No run is late 2^32 times, so a read of the lower word that did not hold the upper would pass here.
18. **The replay's own end for a frame that can never be made** (the run's frames all made but not all offered) is reached only by a faulty design. It is there so that such a design stops, `stopped`, and a bench fails on its records, not on a hang; the mutant `a-frame-skipped` reaches it.
19. **The times are of a loaded desktop.** Every figure of time in section 13 was measured while the lead's own work loaded the desktop; none is a clean figure.
20. **The library's call is held over a simulated backend, not XRT.** `bench_rtlr_host` places the two buffers itself, the replay's above 2^32 and the records' at HOST's own address; where XRT puts them, and whether in one bank, is the card day's. Its runs are short, three recordings of 161 or 70 frames. *Restated by the lead at round 8's close (2026-12-03):* two things of `replay_through_the_library` are read and not asserted (the verifier VQ10, its points 3 and 4): `rpl_late`, which this page does not claim of that bench, and the guard control's record 1 (section 7, restated there). **And the card day has run the call through XRT** (RR17): 35 replay runs on `l-r8a`'s image, every record the model's, each recording read back as its SHA-256, the guard intact and `rpl_late` 0 in each. Where XRT put the two buffers is in each run's report and is not read here.

## 13. Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| RR1 | A frame comes every 20 clocks under s16x1 and every 60 under s24x3 at the source's rate | COMPUTED | `rtl/source/source.sv`: 5 + 15 clocks a sample, a sample a channel; `tests/test_rtl_r_plan.py`, `test_rtl_r_frame_bytes_and_period` | `bench_rtlr_replay`'s `the_rate_is_the_sources` |
| RR2 | A frame is 2 bytes under s16x1 and 9 under s24x3, and 8 frames of every 32 cross a beat's edge under s24x3 | COMPUTED | (sample bits + 7) // 8 a sample; frame i is bytes 9i to 9i + 8, which cross when 9i mod 32 is 24 to 31, 8 residues of 32 as 9 is invertible mod 32 | arithmetic |
| RR3 | The packaged queue of 64 beats holds 2,048 bytes: 1,024 frames under s16x1, at least 227 under s24x3 | COMPUTED | 64 x 32; 2,048 / 2; 2,048 // 9 | arithmetic |
| RR4 | The kernel's block has 15 registers in 23 words, ending at 0xE60, and 0xE38 holds no row | READ | `spec/undertone.toml` after the lead's change; `tests/test_rtl_r_manifest.py`, `test_rtl_r_the_rows_are_the_ruled_designs` | the definition |
| RR5 | REPLAY_ALIGN, REPLAY_SIZE, REPLAY_OVERLAP and MEMORY_READ are codes 57 to 60 | READ | `spec/undertone.toml`, `[refusal_codes]` | the definition |
| RR6 | Under s16x1 a piece's payload, 13,107,200 bytes (13,111,296 with a 4 KB guard), and its records buffer, 209,719,168, take 222,830,464 bytes of a segment of 2^28 | READ | parcel E3C's design, rows E8 to E10, each COMPUTED there; the plan's L7 for the segment's size | a build's memory map |
| RR7 | Eleven earlier bench rows build `rtl/krnl/undertone_krnl.sv`; 31 earlier mutants and the replay's 21 edit it, and every `old` text of each occurs exactly once in this tree | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_rtl_r_manifest.py`: `test_rtl_r_every_mutant_on_the_two_files_applies` counts the rows and the mutants and applies each | that test |
| RR8 | The run r2 under s16x1, frames 5 to 304, reads beats 0 to 19 in bursts of 16 and 4; buffer frame 256 begins the second | COMPUTED | bytes 10 to 609; `tests/test_rtl_r_plan.py`, `test_rtl_r_bursts_by_hand` | that test |
| RR9 | The replay costs about 1,000 to 1,500 LUTs, 1,200 to 1,500 flip-flops and 0 to 4 block RAMs. *Restated by the lead at round 8's close (2026-12-03):* measured out of context, 1,592 and 1,722 LUTs, 1,471 and 1,654 registers, no block RAM, under s16x1 and s24x3 (RR16) | BELIEVED | a count by hand of its registers, its queue and its adders | `hw/ooc.sh krnl_replay` on the box, the lead's |
| RR10 | On a copy whose manifest held the replay's five rows alone, the stage passed 30 tests in 6 runs of 5 benches, 7,302 words identical to the model's, and its 21 mutant runs each failed as named | MEASURED | `python tools/check_rtl.py rtl-benches --root <the copy> --state <a folder>`, 2026-12-02 11:19:34 to 11:21:06, the copy made by the parcel's scratch script from the worktree then: its OK line | that command |
| RR11 | In that run the 27 runs took 384 s in all, six side by side, the longest `rtlr-krnl-s24x3` at 64 s and the replay's own benches 14 and 21 s; the stage took 92 s from start to end. The desktop was loaded by the lead's own work | MEASURED | that run's `runner.log`, its lines "ran <run> in <n> s"; the two times read from `date` around it | a rerun |
| RR12 | Fifteen probes, each a condition of the replay's RTL removed alone and not in the manifest, each failed a test it named | MEASURED | the same command on a copy holding `rtlr-replay-s16x1` and `rtlr-krnl-s16x1` and the probes, 2026-12-02 11:17:32 to 11:18:40: "15 mutant run(s) each failed as named" | a rerun |
| RR15 | The host library's replay call, over the packaged top under both profiles, gave every record the model's: 161 under s16x1 and 70 under s24x3; its two controls each failed as predicted, the guard's at record 1, the score, and the size's by REPLAY_SIZE. *Restated by the lead at round 8's close (2026-12-03):* record 1 is read from the run's output, not asserted (section 7, restated there). This row and RR14 stand before RR13 in this register, in the order they were written: a row's number names it, and the gate's `claims` stage reads no order, so nothing is moved | MEASURED | `python tools/check_rtl.py rtl-benches --root <a copy> --state <a folder>` on a copy whose manifest held the row `rtlr-host` alone, 2026-12-02 14:36:53 to 14:37:03: its OK line ("6 test(s) passed in 2 run(s) ... 231 record(s) identical") and the runs' evidence | that command |
| RR14 | `host-first` under s24x3, alone, took 47 and 39 s with the replay and 43 and 41 s without it (the kernel at 2aba270), run in that order of with, without, without, with: means 43.0 and 42.0 s, a ratio of 1.02, each side's own spread 39 to 47 and 41 to 43 s. The desktop was loaded by the lead's own gate | MEASURED | `python tools/check_rtl.py rtl-benches --root <a copy> --state <a folder>` on two copies whose manifest held that row alone, its limit raised to 900, 2026-12-02 from 13:04:23, the four runs one after another: each run's line "ran host-first.s24x3 in <n> s" in its `runner.log` | a rerun |
| RR13 | Fourteen faults planted one at a time in a copy of `rtl/tb/rtlr_plan.py` each failed a test of `tests/test_rtl_r_plan.py`. A fifteenth as first written, a multiplier of 2 for the distinct samples, was not seen: it still gives distinct samples for the counts run. It was written again as a multiplier of 2^(bits - 4), and seen | MEASURED | the parcel's scratch script `plant_plan.py`, 2026-12-02 11:11 to 11:12, which prints the tests each plant failed | a rerun |
| RR16 | *The lead's, round 8, 2026-12-02.* `krnl_replay` at 100 MHz out of context on `174246a`, by `hw/ooc.sh krnl_replay 100 <profile>` at nice 19 on the box, from 13:50:14. Under s16x1, 107 s: 1,592 LUTs (300 as memory), 1,471 registers, 154 CARRY8, 0 block RAM tiles, 0 URAM, 0 DSP, WNS +6.561 ns, 0 failing of 4,487 endpoints, WHS +0.053. Under s24x3, 109 s: 1,722 LUTs (300 as memory), 1,654 registers, 174 CARRY8, 0 block RAM tiles, 0 URAM, 0 DSP, WNS +6.557 ns, 0 failing of 4,847, WHS +0.014. Each `OOC-RESULT` names that commit and the sources' hash 2688e7f3... | READ | each run's `krnl_replay_<profile>_100mhz.result.txt` and the check's log, `ooc-174246a.log`, copied back to the round's folder (`Data/runs/2026-12-02-r8/box/box-back-r8/`) and matched by SHA-256 on 2026-12-03; the round's ledger, `lead.md`, 2026-12-02 13:56 | those files |
| RR17 | *The lead's, round 8's close (2026-12-03).* On the card day, on the image of `174246a` at DATA_CLK 100 MHz, 35 runs replayed recordings through the host library's call and XRT: E3's short form, 3, and its full form, 32, each run's records the model's (IDENTICAL), each recording read back as `blocks.json`'s SHA-256; in each run's `report.json`, the replay's `late` 0 and `guard_intact` true | READ | the round's ledger, `lead.md`, 2026-12-03 08:16 and 08:30; the 35 `report.json` files of the copied-back run folders, read at the close's drafting; [CARD-r8.md](../studies/CARD-r8.md) | that record |
| RR18 | *The lead's, round 9's close.* Round 9's s24x3 try gave no image: the route from the placement l-s24p ended `LINK-FAILED`, one boundary net partially routed, and the one more link, l-s24l, ended with build exit 1 and no image; so no s24x3 card day was run in round 9. S24C's s24x3 replay runs are 1,048,640 frames each, under the 6,547,009 a run holds beside its replay under s24x3 | READ | the round's ledger, `lead.md`, 2026-12-07 13:16 and 15:42; [krnl.md](krnl.md), K47 to K50; [s24c.md](../host/s24c.md), line "The replay's runs" and S7 | an s24x3 image of round 9 |
| RR19 | *The lead's, round 10's close.* Under s24x3 the replay ran on the card twice: on `img-s24a` (cb17547, v1.0's definition) on 2026-12-11, `replay` and `replay_order` 1,048,640 records each, both reading back their 64 recordings, `replay_order` SEEN at record 1; and on `img-v11b` (d12f8e5) on 2026-12-15, S24C's 12 runs IDENTICAL again, `replay_order` SEEN. Each image at DATA_CLK 100 MHz. Neither run's arguments have `--learn` | READ | [CARD-s24c.md](../studies/CARD-s24c.md), CS2, CS4 and limit 3; [CARD-v11.md](../studies/CARD-v11.md), D8 and RV9 | a record of those days with another line |
