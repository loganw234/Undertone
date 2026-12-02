"""The host library's replay call over the simulated kernel: parcel E3C's register writes held against the replay's RTL.

Parcel RTL-R, round 8 (E3C's ask Q10, the lead's sequencing); docs/rtl/rtlr.md, section 7. The kernel is the packaged
top, rtl/krnl/undertone_krnl.sv at its defaults (its replay queue of 64 beats), under both profiles. The library
(host/) runs as it will on the card day: its procedures through the coroutine driver (`host.drive.AsyncHost`, and
`run_by_coroutines` for `replay` and `replay_report`, which are not in PROCEDURES), in the card's own order (host/
run_case.py): open, reset, load, replay, start, finish, replay_report, records. Nothing here writes a register itself
but through the library, except the reads that look at what the library wrote.

THE BACKEND (`ReplaySim`) is host_sim.Sim, HOST's, with the replay's memory beside the records': the Allocate a test
marks as the replay's (`replay_next`) is a krnl_mem.ReadMemory buffer at RBASE, above 2^32, and its Fill and Fetch
go there; every other operation is host_sim.Sim's own, the records at host_sim.BASE.

THE EXPECTATION IS THE MODEL'S: each recording read by model.source.parse_recording (Replay's reader), their frames in
order, model.inject.inject over them with the schedule, model.detector.Core's step for each. The library is handed
the recordings' bytes made by model.source.recording; its own reader of a recording is E3C's, written apart.

WHAT EACH TEST HOLDS
  replay_through_the_library          three recordings of distinct samples, their payloads together not whole beats,
                                      replayed through the library's call, the truth written before the start: every
                                      record the model's. The library's writes as the kernel took them: rpl_buffer
                                      the payload's first byte, past the 4 KB guard; rpl_size the payloads rounded up
                                      to a beat; rpl_first 0; rpl_mode written last; each read back from the kernel.
                                      The replay read nothing of the guard, nothing outside the buffer; the library's
                                      read-back is each recording's SHA-256 and its guard intact
  control_library_reads_the_guard     a library whose call writes rpl_buffer as the buffer's own address, the guard's
                                      first byte: the records part from the model's at the record the model says, its
                                      score
  control_library_size_not_rounded    a library whose call declares rpl_size as the payloads' bytes, not rounded up to
                                      a beat: the kernel refuses the start, REPLAY_SIZE, and the library raises it by
                                      that name with no record written

WHAT THIS BENCH DOES NOT SEE, each a stated limit of docs/rtl/rtlr.md: XRT (host_sim.Sim stands for it, as in
bench_host); two buffers placed by a real allocator; a replay longer than a few hundred frames; the C++ shim.
"""
import os

import cocotb

from spec import constants as C
from model import inject, source as msource, weights
from model.detector import Core

import harness
import seam_host as seam
import krnl_host
import krnl_mem
import host_sim
import rtlr_plan as plan

from host import library as L
from host.drive import AsyncHost, run_by_coroutines
from host.ops import Allocate, Fill, Fetch, Buffer, WriteMany

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
PULSE = C.PULSES["e0"]
LP = len(PULSE)
E0 = C.PULSE_IDS["e0"]
PERIOD = seam.period(PROFILE)
PAUSE = 16
SEED = 2026120214
SIGMA = (5, 1)
GAINS = {"s16x1": (1,), "s24x3": (3, -2, 1)}[PROFILE]
EPOCH = 1
RBASE = 0x1_0040_0000          # the replay buffer's own address (the guard's first byte): above 2^32, on a 4 KB page
# Three recordings a replay, as E3C's pieces are blocks in order; their payloads together are not whole beats, so the
# rounding of rpl_size to a beat is met: under s16x1 2 x 161 = 322 bytes, under s24x3 9 x 70 = 630.
BLOCKS = {"s16x1": (40, 64, 57), "s24x3": (25, 20, 25)}[PROFILE]
SCHEDULE = {"s16x1": [{"index": 5, "pulse_id": E0, "amplitude_num": 3, "amplitude_den": 2},
                      {"index": 5 + LP, "pulse_id": E0, "amplitude_num": -7, "amplitude_den": 4}],
            "s24x3": [{"index": 3, "pulse_id": E0, "amplitude_num": 3, "amplitude_den": 2}]}[PROFILE]


class ReplaySim(host_sim.Sim):
    """host_sim.Sim, with the replay's buffer in a krnl_mem.ReadMemory beside the records' krnl_mem.Memory."""

    def __init__(self, dut, host, memory, read_memory, **kw):
        super().__init__(dut, host, memory, **kw)
        self.read_memory = read_memory
        self.replay_next = False
        self.replay_buffer = None

    def _is_replay(self, buffer):
        return self.replay_buffer is not None and buffer.handle == self.replay_buffer.handle

    async def do(self, op):
        kind = type(op)
        if kind is Allocate and self.replay_next:
            self.replay_next = False
            self.read_memory.renew(RBASE, op.size, b"", latency=(0, 30), stall=0.05, stall_len=10)
            self.allocated += 1
            self.replay_buffer = Buffer(self.allocated, RBASE, op.size)
            return self.replay_buffer
        if kind is Fill and self._is_replay(op.buffer):
            self.read_memory.mem[op.offset:op.offset + len(op.data)] = op.data
            return None
        if kind is Fetch and self._is_replay(op.buffer):
            return bytes(self.read_memory.mem[op.offset:op.offset + op.size])
        return await super().do(op)


async def begin(dut):
    host, memory = await krnl_host.begin(dut, base=host_sim.BASE, size=4096, margin=host_sim.MARGIN)
    rmem = krnl_mem.ReadMemory(dut, RBASE, plan.BEAT, b"", seed=SEED)
    sim = ReplaySim(dut, host, memory, rmem, pause=PAUSE)
    return sim, memory, rmem


def recordings(salt=0):
    """The replay's recordings (whole bytes, header and payload, model.source.recording's) and the model's frames of
    them, read back by model.source.parse_recording, in order."""
    frames = plan.distinct_frames(PROFILE, sum(BLOCKS), bits=14, salt=salt)
    out, at = [], 0
    for n in BLOCKS:
        out.append(msource.recording(PROFILE, frames[at:at + n]))
        at += n
    model_frames = []
    for rec in out:
        model_frames += list(msource.parse_recording(PROFILE, rec))
    return out, tuple(model_frames)


def model_records(frames):
    blob = weights.matched_filter(PROFILE, PULSE, GAINS)
    core = Core(blob, EPOCH)
    injected, _truth = inject.inject(PROFILE, frames, SCHEDULE, len(frames))
    return [core.step(f) for f in injected], blob


def polls(frames):
    return (frames * PERIOD + 128 + 200 + 4000) // PAUSE + 50


async def replay_run(dut, lib, sim, recs, blob, frames):
    """The card's order: reset, load, replay, start, finish, replay_report, records. Returns (records, report,
    replay's answer, replay_report's answer)."""
    await lib.reset()
    await lib.load(blob, epoch=EPOCH)
    sim.replay_next = True
    armed = await run_by_coroutines(lib.library.replay(recs, None), lib.backend, lib.trace, "replay")
    table = msource.gaussian_table(*SIGMA)          # the source's table and seed, which a replay run does not use
    await lib.start(SEED, table, frames, SCHEDULE)
    report = await lib.finish(polls(frames))
    back = await run_by_coroutines(lib.library.replay_report(), lib.backend, lib.trace, "replay_report")
    return await lib.records(), report, armed, back


def words(records):
    return [harness.record_word(r) for r in records]


@cocotb.test()
async def replay_through_the_library(dut):
    test = "replay_through_the_library"
    sim, memory, rmem = await begin(dut)
    trace = []
    lib = AsyncHost(sim, trace=trace)
    identity = await lib.open()
    assert identity["profile"] == PROFILE, identity
    recs, frames = recordings()
    n = len(frames)
    expected, blob = model_records(frames)
    payload_bytes = n * plan.frame_bytes(PROFILE)
    assert payload_bytes % plan.BEAT != 0, "the payloads are whole beats: the rounding of rpl_size is not met"
    got, report, armed, back = await replay_run(dut, lib, sim, recs, blob, n)
    seam.hold_records(test, "three recordings through the library's replay call", words(got), words(expected), None)
    assert report["records"] == n, report
    # The library's writes, as its call made them, and as the kernel holds them.
    declared = -(-payload_bytes // plan.BEAT) * plan.BEAT
    assert armed == {"recordings": len(BLOCKS), "frames": n, "bytes": payload_bytes, "declared": declared,
                     "address": RBASE + L.REPLAY_GUARD}, armed
    writes = [e.op for e in trace if e.call == "replay" and type(e.op) is WriteMany]
    assert len(writes) == 1, writes
    names = [name for where, _w in writes[0].pairs for name, (o, _a, w) in C.REGISTERS.items()
             if o <= where < o + 4 * w]
    assert names[-1] == "rpl_mode" and set(names) == {"rpl_buffer", "rpl_size", "rpl_first", "rpl_mode"}, names
    rows = {}
    for name in ("rpl_mode", "rpl_buffer", "rpl_size", "rpl_first"):
        value = 0
        for word in range(C.REGISTERS[name][2]):
            value |= (await lib.raw_read(L.offset(name, word))) << (32 * word)
        rows[name] = value
    assert rows == {"rpl_mode": 1, "rpl_buffer": RBASE + L.REPLAY_GUARD, "rpl_size": declared, "rpl_first": 0}, rows
    # What the replay read: nothing of the guard, nothing outside the buffer, every read answered OKAY.
    assert not rmem.faults, rmem.faults[:3]
    assert rmem.bursts and all(a >= RBASE + L.REPLAY_GUARD for _c, a, _k in rmem.bursts), "the replay read the guard"
    want = plan.bursts(RBASE + L.REPLAY_GUARD, 0, n, PROFILE, 64)
    assert [(a, k) for _c, a, k in rmem.bursts] == want, (rmem.bursts[:4], want[:4])
    # The library's read-back of the buffer: each recording's SHA-256 as written, and the guard the pattern.
    assert back["guard_intact"] is True and back["read_back_sha256"] == [
        L.check_recording(r, PROFILE)[2] for r in recs], back
    assert memory.faults == [], memory.faults
    said = await lib.refusals()
    assert said == {"source": None, "injector": None, "core": None, "kernel": None}, said


class ReadsTheGuard(L.Library):
    """A library whose replay call writes rpl_buffer as the buffer's own address, the guard's first byte."""

    def replay(self, recordings, expected=None):
        armed = yield from super().replay(recordings, expected)
        buffer = self.replay_state.buffer
        yield WriteMany(tuple(L.words_of("rpl_buffer", buffer.address)))
        return armed


@cocotb.test()
async def control_library_reads_the_guard(dut):
    """The replay reads the guard's pattern for the run's frames. Predicted by the model: the records part from the
    true run's at the first record whose score the guard's frames change, its score."""
    test = "control_library_reads_the_guard"
    sim, memory, rmem = await begin(dut)
    lib = AsyncHost(sim, library=ReadsTheGuard())
    await lib.open()
    recs, frames = recordings(salt=1)
    n = len(frames)
    expected, blob = model_records(frames)
    size = (PROF["sample_bits"] + 7) // 8
    guard_sample = int.from_bytes(bytes([L.PATTERN]) * size, "little", signed=True)
    assert n * plan.frame_bytes(PROFILE) <= L.REPLAY_GUARD, "the run is longer than the guard"
    guarded, _blob = model_records(tuple((guard_sample,) * PROF["channels"] for _ in range(n)))
    at = seam.first_difference(expected, guarded)
    assert at is not None, "the guard's frames give the true run's records"
    got, report, _armed, _back = await replay_run(dut, lib, sim, recs, blob, n)
    seam.hold_records(test, "the model of the guard's frames", words(got), words(guarded), None)
    try:
        seam.hold_records(test, "the true model, against a library that reads the guard", words(got), words(expected),
                          None)
    except harness.Mismatch as e:
        assert e.kind == "WORD" and e.at == at, "reported %s at %d, not WORD at %d" % (e.kind, e.at, at)
        assert "score" in e.detail, e.detail
    else:
        raise AssertionError("a library whose replay reads the guard passed the true model")


class SizeNotRounded(L.Library):
    """A library whose replay call declares rpl_size as the payloads' bytes, not rounded up to a beat."""

    def replay(self, recordings, expected=None):
        armed = yield from super().replay(recordings, expected)
        yield WriteMany(tuple(L.words_of("rpl_size", self.replay_state.checked["bytes"])))
        return armed


@cocotb.test()
async def control_library_size_not_rounded(dut):
    """The kernel refuses the start, REPLAY_SIZE (the run's last beat lies past rpl_size), and the library raises it
    by that name, from krn_refusal, with no record written and no read asked for."""
    sim, memory, rmem = await begin(dut)
    lib = AsyncHost(sim, library=SizeNotRounded())
    await lib.open()
    recs, frames = recordings(salt=2)
    n = len(frames)
    _expected, blob = model_records(frames)
    assert plan.check(RBASE + L.REPLAY_GUARD, n * plan.frame_bytes(PROFILE), 0, n, host_sim.BASE + L.GUARD,
                      n * L.SLOT, PROFILE) == "REPLAY_SIZE"
    try:
        await replay_run(dut, lib, sim, recs, blob, n)
    except L.Refusal as e:
        assert e.name == "REPLAY_SIZE" and "kernel REPLAY_SIZE" in e.detail, e
    else:
        raise AssertionError("a replay whose rpl_size is short of its last beat was not refused")
    assert not rmem.bursts, "a refused start asked for a read"
    assert not memory.beats, "a refused start wrote a record"
