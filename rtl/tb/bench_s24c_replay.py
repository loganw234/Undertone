"""The learner on replayed frames, through the host library: an update, a reset and a commit inside one replay run.

Parcel S24C, round 9 (the lead's ruling of 2026-12-07 07:55, the replay row); docs/host/s24c.md, section 8. The
kernel is the packaged top, rtl/krnl/undertone_krnl.sv at its defaults, the learner and the replay inside it, under
s16x1 alone. The library runs as on the card: its procedures through the coroutine driver, and its learner and replay
calls in host/run_case.py's order and loop (`s24c_host.drive`): lrn_open, reset, load, replay, start; each operation
of the script once a read of next_index reaches its "after"; finish, lrn_registers, replay_report, records. Nothing
writes a register but the library.

THE CASE (`s24c_host.replay_info`): four recordings of 350 frames, model.source.recording's, whose every sample
differs from every other (rtlr_plan.distinct_frames, 14 bits), replayed as one run of 1,400 frames. e0's matched filter
at 64 taps to start; five truth records of e0 (150, 300, 450, 600, 750), the first two before the reset; the reset
named at 400, the update at 900, made at its finish, 1,156, and its commit at 1,250. The update's sums are the three
windows of each label after the reset, and the records after 1,250 are the learned set's.

THE MEMORY is always ready, but for one beat. The replay's read slave is krnl_mem.ReadMemory, with latency 0 and no
holds, so frame 0 comes at its slot and every frame after it a period after the one before (RTL-R's
the_rate_is_the_sources, on the replay alone). Beat 32, which holds frames 512 to 527, is held back until 528 periods
after beat 31 was taken: so frame 512, between the reset and the update, is not made by its slot, and the replay
offers it when it is made, late, and counts it in rpl_late. It is the run's one late frame.

THE BACKEND (`ReplaySim`) is copied from rtl/tb/bench_rtlr_host.py, parcel RTL-R, as committed at d15c007
(2026-12-02), and not imported: the lead's ruling of 07:55, item 3. One change: the read memory's renewal takes its
latency and holds from `memory_args`, RTL-R's own (0 to 30 clocks, holds begun with chance 0.05, up to 10 clocks)
unless given, so that this bench can ask for a memory always ready.

THE EXPECTATION IS THE MODEL'S: `s24c_host.replay_expectation`, model.run.learning on the frames
model.source.parse_recording reads from the recordings, with the schedule and the script; its windows by
windows.rule for the update and the commit and [by order, r] for the reset, and the runs at every window's edges the
same run (the lead's ruling of 07:55, item 4).

WHAT THE TEST HOLDS (`learned_on_a_replay_through_the_library`), first through `s24c_host.hold` and the harness:
every record, each operation's outcome, the 20 end registers, each operation's bracket inside its window; then the
learner's caps, every frame reported, the library's replay arguments, each recording read back as its SHA-256 and
the guard intact, the held beat taken at least its hold after the one before, rpl_late 1, no fault of either memory,
and no refusal latched in any block.

THE MUTANTS (rtl/tb/benches.toml), each predicted by the model on the desktop before its run:
  learner-line-is-the-sources   the learner's frame is the source's (`src_frame`), not the injector's. In a replay
                                run the source is never started, and krn_reset left its frame 0, so the learner's line
                                is all zero: the update is unmade, its finish latches QUANTISE_INPUT, and the library
                                refuses the commit with nothing written. The records are the model's to record 1,249;
                                record 1,250 differs, epoch 0 where the model's is 1
  replay-slot-without-its-frame the replay offers a frame at each slot whether it has made one or not. At frame 512's
                                slot it has none, and offers again the frame it holds, 511's, at that slot and at each
                                slot after until 512 is made. The records are the model's to record 512; record 513
                                differs in its score, the same for any count of repeats

WHAT THIS BENCH DOES NOT SEE, each a stated limit of docs/host/s24c.md: E2K's colour (the frames here are
distinct samples, not coloured noise); the card's ReadMemory timing (HBM's latency and holds are not simulated, and
the memory here is always ready but for the one beat); any wire that is the learner's alone (the learner takes the
core's frames and valid, the same in a replay run as in a noise run); s24x3, and a stall that empties the queue more
than once; XRT and the shim.
"""
import os

import cocotb

from spec import constants as C

import krnl_host
import krnl_mem
import host_sim
import rtlr_plan as plan
import s24c_host as H
import seam_host as seam

from host import library as L
from host.drive import AsyncHost
from host.ops import Allocate, Fill, Fetch, Buffer

PROFILE = os.environ["UNDERTONE_PROFILE"]
PERIOD = seam.period(PROFILE)
PAUSE = 4 * PERIOD
SEED = 2026120715
RBASE = 0x1_0040_0000          # the replay buffer's own address (the guard's first byte): above 2^32, on a 4 KB page
FB = plan.frame_bytes(PROFILE)
HELD_BEAT = H.REPLAY_LATE_FRAME * FB // plan.BEAT          # beat 32 under s16x1: frames 512 to 527
HELD_FOR = (H.REPLAY_LATE_FRAME + 16) * PERIOD             # clocks after beat 31 is taken: past frame 512's slot
ALWAYS_READY = {"latency": (0, 0), "stall": 0.0, "stall_len": 1}


class ReplaySim(host_sim.Sim):
    """host_sim.Sim, with the replay's buffer in a krnl_mem.ReadMemory beside the records' krnl_mem.Memory.

    Copied from rtl/tb/bench_rtlr_host.py at d15c007 (parcel RTL-R); the one change is `memory_args`."""

    def __init__(self, dut, host, memory, read_memory, memory_args=None, **kw):
        super().__init__(dut, host, memory, **kw)
        self.read_memory = read_memory
        self.replay_next = False
        self.replay_buffer = None
        self.memory_args = memory_args or {"latency": (0, 30), "stall": 0.05, "stall_len": 10}

    def _is_replay(self, buffer):
        return self.replay_buffer is not None and buffer.handle == self.replay_buffer.handle

    async def do(self, op):
        kind = type(op)
        if kind is Allocate and self.replay_next:
            self.replay_next = False
            self.read_memory.renew(RBASE, op.size, b"", **self.memory_args)
            self.allocated += 1
            self.replay_buffer = Buffer(self.allocated, RBASE, op.size)
            return self.replay_buffer
        if kind is Fill and self._is_replay(op.buffer):
            self.read_memory.mem[op.offset:op.offset + len(op.data)] = op.data
            return None
        if kind is Fetch and self._is_replay(op.buffer):
            return bytes(self.read_memory.mem[op.offset:op.offset + op.size])
        return await super().do(op)


class HeldMemory(krnl_mem.ReadMemory):
    """krnl_mem.ReadMemory with one beat held back: the beat numbered `held_beat` since the last renewal is not made
    until `held_for` clocks after the beat before it was taken. Every other beat is as krnl_mem's."""

    held_beat = None
    held_for = 0

    def _next(self):
        if self.held_beat is not None and self._made == self.held_beat and self._pending:
            if len(self.beats) < self.held_beat or self.clock < self.beats[self.held_beat - 1][0] + self.held_for:
                return None
        return super()._next()


async def begin(dut):
    host, memory = await krnl_host.begin(dut, base=host_sim.BASE, size=4096, margin=host_sim.MARGIN)
    rmem = HeldMemory(dut, RBASE, plan.BEAT, b"", seed=SEED)
    rmem.held_beat, rmem.held_for = HELD_BEAT, HELD_FOR
    sim = ReplaySim(dut, host, memory, rmem, memory_args=ALWAYS_READY, pause=PAUSE)
    return sim, memory, rmem


@cocotb.test()
async def learned_on_a_replay_through_the_library(dut):
    test = "learned_on_a_replay_through_the_library"
    assert PROFILE == "s16x1" and HELD_BEAT == 32, (PROFILE, HELD_BEAT)
    info, recs, frames = H.replay_info(PROFILE)
    expect = H.replay_expectation(info, frames)
    n = info["frames"]
    assert len(frames) == n == 1400
    sim, memory, rmem = await begin(dut)
    lib = AsyncHost(sim, trace=[])
    identity = await lib.open()
    assert identity["profile"] == PROFILE, identity

    async def arm(_lib):
        sim.replay_next = True

    out = await H.drive(lib, sim, info, PERIOD, replay=recs, before_replay=arm)
    H.hold(test, "the replay row's case through the library", out, expect, info["script"])
    assert out["caps"] == {"count_bits": info["count_bits"], "update_frames": info["update_frames"]}, out["caps"]
    assert out["report"]["records"] == n, out["report"]
    payload_bytes = n * FB
    declared = -(-payload_bytes // plan.BEAT) * plan.BEAT
    assert out["armed"] == {"recordings": len(recs), "frames": n, "bytes": payload_bytes, "declared": declared,
                            "address": RBASE + L.REPLAY_GUARD}, out["armed"]
    assert out["back"]["guard_intact"] is True and out["back"]["read_back_sha256"] == [
        L.check_recording(r, PROFILE)[2] for r in recs], out["back"]
    taken = [c for c, _a, _d, _r in rmem.beats]
    assert len(taken) == declared // plan.BEAT and taken[HELD_BEAT] - taken[HELD_BEAT - 1] >= HELD_FOR, \
        (len(taken), taken[HELD_BEAT - 1:HELD_BEAT + 1])
    assert out["back"]["late"] == 1, "rpl_late %r: frame %d alone is late" % (out["back"]["late"], H.REPLAY_LATE_FRAME)
    assert not rmem.faults, rmem.faults[:3]
    assert memory.faults == [], memory.faults[:3]
    said = await lib.refusals()
    assert said == {"source": None, "injector": None, "core": None, "kernel": None}, said
