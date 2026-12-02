"""The replay's bench on the replay alone: krnl_replay (rtl/krnl/undertone_krnl.sv) against model.source's Replay.

Parcel RTL-R, round 8; docs/rtl/rtlr.md. The top is the module krnl_replay, at its own default queue of 64 beats,
built once under each profile (two rows of the manifest, so that each mutant runs under one). Its start is driven
here as the kernel drives it, its read channels answered by krnl_mem.ReadMemory (or, in one test, by
cocotbext-axi's AxiRamRead), and its frames watched at every clock.

THE MODEL'S SIDE. A payload is model.source.recording of frames whose every sample is distinct
(rtlr_plan.distinct_frames), less its header; the frames expected are model.source.parse_recording's (Replay's
own reader, its header and hash checked) of that recording, from the run's first frame. Every comparison ends
with one word more, the replay's state after the run (`account`): the faults it raised, whether it stopped,
whether it is still busy, under a bit no frame has. So a comparison of n frames carries n + 1 words.

WHAT EACH TEST HOLDS
  frames_are_replays        three runs: r1 from frame 0; r2 from a first frame whose first byte is inside a beat,
                            under random latency and holds; r3 longer than the queue, across a 4 KB page, from a
                            start inside a beat, with a fast memory so the queue's room decides every burst. Every
                            frame the model's; every gap between two frames at least the source's period; the bursts
                            rtlr_plan's; no fault of protocol
  hand_worked_bytes         a payload of bytes worked by hand, a frame across a beat's edge under s24x3: the model
                            reads those bytes as the hand says, and so does the replay
  the_rate_is_the_sources   a memory always ready: frame 0 exactly a period after the start's answer, every gap
                            after it exactly a period, and `late` 0
  late_frames_are_counted   the answers held twice, long enough to empty the queue: the frames the model's, and
                            `late` the bench's own count of the gaps longer than a period after frame 0
  refused_at_its_edge       each refusal of the start, by name and in its order, a start while a run goes among
                            them; each refused start asks for nothing and offers nothing; the starts at each edge
                            taken, and their frames the model's
  read_error_stops_it       SLVERR on one beat, RLAST a beat early, an answer under ID 1, an answer no one asked
                            for: the fault once, exactly the frames before the bad beat, then stopped, no address
                            offered after the fault, and busy until every beat asked for is answered
  identity_on_axi_ram_read  a third party's read slave, cocotbext-axi's AxiRamRead, under its own pauses
  control_model_frame_skipped  the comparison handed the model's frames with one skipped reports WORD there

WHAT THIS BENCH DOES NOT SEE, each a stated limit of docs/rtl/rtlr.md: the kernel around the replay (that is
bench_rtlr_krnl's and bench_rtlr_first's); a queue other than 64 beats (krnl_small builds 8, held by
bench_rtlr_krnl); a run longer than 1,500 frames; real memory.
"""
import logging
import os
import random

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge
from cocotbext.axi import AxiRamRead, AxiReadBus

from spec import constants as C
from model import source as msource

import harness
import krnl_mem
import rtlr_plan as plan

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
CH = PROF["channels"]
SAMPLE_BITS = PROF["sample_bits"]
FB = plan.frame_bytes(PROFILE)
FW = 8 * FB
PERIOD = plan.period(PROFILE)
QUEUE = 64                                   # krnl_replay's default
BEAT = plan.BEAT
SEED = 2026120280
FRAME_PREFIX = b"undertone-rtl-r/replay-frames/"
CODE_PREFIX = b"undertone-rtl-r/replay-codes/"
BASE = 0x1_0003_4000                         # above 2^32, on a 4 KB page
NAME_OF = dict((v, k) for k, v in C.REFUSAL_CODES.items())

# The runs of frames_are_replays: (label, first frame, frames). r2's first byte is inside a beat; r3 is longer than
# the queue and crosses a 4 KB page (docs/rtl/rtlr.md, its register).
RUNS = {"s16x1": [("r1", 0, 40), ("r2", 5, 300), ("r3", 1003, 1500)],
        "s24x3": [("r1", 0, 40), ("r2", 7, 100), ("r3", 200, 300)]}[PROFILE]
BUFFER_FRAMES = {"s16x1": 2600, "s24x3": 600}[PROFILE]


def account(faults, stopped, busy):
    """The word that ends a comparison: the replay's state after the run, under a bit no frame has."""
    return (1 << FW) | (faults << 2) | (int(stopped) << 1) | int(busy)


def describe_frames(have, want):
    if have >> FW or want >> FW:
        return "the RTL has 0x%X, the model 0x%X (a frame, or the state word that ends the run)" % (have, want)
    out = []
    for c in range(CH):
        a = (have >> (c * SAMPLE_BITS)) & ((1 << SAMPLE_BITS) - 1)
        b = (want >> (c * SAMPLE_BITS)) & ((1 << SAMPLE_BITS) - 1)
        if a != b:
            out.append("channel %d: the RTL has 0x%X, the model 0x%X" % (c, a, b))
    return "; ".join(out) or "equal"


def frame_words(frames):
    return [harness.frame_word(PROFILE, f) for f in frames]


class Bench:
    """krnl_replay's ports, and a watch on its outputs at every clock."""

    def __init__(self, dut):
        self.dut = dut
        Clock(dut.clk, 10, unit="ns").start()
        dut.rst.value = 1
        dut.start.value = 0
        for name in ("base", "size", "first", "frames", "rec_base", "rec_size"):
            getattr(dut, name).value = 0
        for name in ("arready", "rvalid", "rdata", "rresp", "rlast", "rid"):
            getattr(dut, "m_axi_gmem_" + name).value = 0
        self.clock = 0
        self.offers = []            # (clock, the frame word, resolvable)
        self.faults = []            # clocks of `fault`
        self.answers = []           # (clock, code)
        self.ar_rises = []          # clocks at which ARVALID was seen rising
        self._ar = 0
        cocotb.start_soon(self._watch())

    async def _watch(self):
        d = self.dut
        while True:
            await RisingEdge(d.clk)
            self.clock += 1
            if str(d.out_valid.value) == "1":
                v = d.out_frame.value
                self.offers.append((self.clock, v.to_unsigned() if v.is_resolvable else 0, v.is_resolvable))
            if str(d.fault.value) == "1":
                self.faults.append(self.clock)
            if str(d.answer.value) == "1":
                self.answers.append((self.clock, d.code.value.to_unsigned()))
            ar = 1 if str(d.m_axi_gmem_arvalid.value) == "1" else 0
            if ar and not self._ar:
                self.ar_rises.append(self.clock)
            self._ar = ar

    async def reset(self):
        await FallingEdge(self.dut.clk)
        self.dut.rst.value = 1
        for _ in range(3):
            await FallingEdge(self.dut.clk)
        self.dut.rst.value = 0

    async def start(self, base, size, first, frames, rec_base=0, rec_size=0):
        """The kernel's move: the arguments, a start of one clock, the arguments held until the answer. Returns
        (the code, the clock the answer was seen at)."""
        d = self.dut
        await FallingEdge(d.clk)
        d.base.value, d.size.value, d.first.value, d.frames.value = base, size, first, frames
        d.rec_base.value, d.rec_size.value = rec_base, rec_size
        d.start.value = 1
        n = len(self.answers)
        await FallingEdge(d.clk)
        d.start.value = 0
        for _ in range(20):
            if len(self.answers) > n:
                return self.answers[n][1], self.answers[n][0]
            await FallingEdge(d.clk)
        raise AssertionError("no answer to a start within 20 clocks")

    async def until_idle(self, clocks):
        waited = 0
        while str(self.dut.busy.value) == "1":
            assert waited < clocks, "after %d clocks the replay is still busy: %d frames offered" % (waited, len(self.offers))
            await FallingEdge(self.dut.clk)
            waited += 1

    def state(self, faults_from):
        return account(sum(1 for c in self.faults if c >= faults_from), str(self.dut.stopped.value) == "1",
                       str(self.dut.busy.value) == "1")


def buffer_of(frames):
    """The payload of a recording of `frames`, and the model's frames read back from the recording."""
    rec = msource.recording(PROFILE, frames)
    return rec[msource.HEADER_BYTES:], msource.parse_recording(PROFILE, rec)


def size_of(payload):
    return -(-len(payload) // BEAT) * BEAT


async def one_run(b, test, label, model_frames, first, frames, base=BASE, size=None,
                  bound_extra=4000, expect_faults=0, expect_stopped=False, during=None):
    """Start a run, wait until the replay is idle, and hold its frames and its state. Returns the offers' clocks."""
    size = size_of(b.payload) if size is None else size
    clock0, n0 = b.clock, len(b.offers)
    code, answered_at = await b.start(base, size, first, frames)
    assert code == 0, "%s: the start was refused %s" % (label, NAME_OF.get(code, code))
    task = cocotb.start_soon(during()) if during is not None else None
    await b.until_idle(PERIOD * (frames + 4) + bound_extra)
    if task is not None:
        await task
    offers = b.offers[n0:]
    unknown = next(((i, "out_frame unresolved") for i, o in enumerate(offers) if not o[2]), None)
    seen = [w for _c, w, _r in offers] + [b.state(clock0)]
    expected = frame_words(model_frames) + [account(expect_faults, expect_stopped, False)]
    harness.hold(test, label, seen, expected, width_bytes=FB + 1, prefix=FRAME_PREFIX, describe=describe_frames,
                 unknown=unknown)
    return [c for c, _w, _r in offers], answered_at


def gaps_at_least_a_period(clocks):
    short = [(i, b - a) for i, (a, b) in enumerate(zip(clocks, clocks[1:])) if b - a < PERIOD]
    assert not short, "frames offered sooner than the source's period of %d: %r" % (PERIOD, short[:4])


# ---------------------------------------------------------------- the frames, against Replay's

@cocotb.test()
async def frames_are_replays(dut):
    test = "frames_are_replays"
    frames = plan.distinct_frames(PROFILE, BUFFER_FRAMES)
    payload, model = buffer_of(frames)
    b = Bench(dut)
    b.payload = payload
    mem = krnl_mem.ReadMemory(dut, BASE, size_of(payload), payload, clk=dut.clk, seed=SEED)
    await b.reset()
    for label, first, n in RUNS:
        if label == "r2":
            mem.renew(BASE, size_of(payload), payload, latency=(0, 40), stall=0.1, stall_len=8)
        else:
            mem.renew(BASE, size_of(payload), payload, latency=(1, 1))
        clocks, _ = await one_run(b, test, label, model[first:first + n], first, n)
        gaps_at_least_a_period(clocks)
        assert not mem.faults, "%s: the read memory saw faults of protocol: %s" % (label, mem.faults[:3])
        want = plan.bursts(BASE, first, n, PROFILE, QUEUE)
        have = [(a, k) for _c, a, k in mem.bursts]
        assert have == want, "%s: the replay asked for %r, not %r" % (label, have[:5], want[:5])
        if label == "r3":
            start, beats, skip = plan.run_beats(BASE, first, n, PROFILE)
            assert beats > QUEUE and plan.crosses_page(start, beats) and skip != 0, \
                "r3 is not longer than the queue, across a page, from inside a beat: %d beats from 0x%X" % (beats, start)


# ---------------------------------------------------------------- a known answer, by hand

# Bytes worked by hand, little-endian two's complement in each sample's bytes. The model must read them so (its
# own layout, held here independently), and so must the replay.
HAND = {"s16x1": (bytes([0x01, 0x80, 0xFF, 0x7F, 0x00, 0x00, 0x34, 0x12, 0xFE, 0xFF]),
                  [(-32767,), (32767,), (0,), (4660,), (-2,)], 15),
        "s24x3": (bytes([0x01, 0x02, 0x83, 0xFF, 0xFF, 0x7F, 0x00, 0x00, 0x80,
                         0x10, 0x20, 0x30, 0xFE, 0xFF, 0xFF, 0x00, 0x00, 0x00]),
                  [(-8191487, 8388607, -8388608), (3153936, -2, 0)], 3)}[PROFILE]


@cocotb.test()
async def hand_worked_bytes(dut):
    test = "hand_worked_bytes"
    raw, hand, first = HAND
    lead = plan.distinct_frames(PROFILE, first, salt=7)                  # frames before the hand's, so the first
    frames = tuple(lead) + tuple(tuple(f) for f in hand)                  # hand frame starts inside a beat
    assert msource.stream_bytes(PROFILE, hand) == raw, "the model does not lay the hand's frames out as the hand"
    payload, model = buffer_of(frames)
    assert payload[first * FB:] == raw and list(model[first:]) == [tuple(f) for f in hand]
    if CH == 3:
        assert (first * FB) // BEAT != (first * FB + FB - 1) // BEAT, "the first hand frame does not cross a beat"
    b = Bench(dut)
    b.payload = payload
    krnl_mem.ReadMemory(dut, BASE, size_of(payload), payload, clk=dut.clk, seed=SEED + 1)
    await b.reset()
    await one_run(b, test, "the hand's frames", [tuple(f) for f in hand], first, len(hand))


# ---------------------------------------------------------------- the rate

@cocotb.test()
async def the_rate_is_the_sources(dut):
    test = "the_rate_is_the_sources"
    n = {"s16x1": 64, "s24x3": 32}[PROFILE]
    frames = plan.distinct_frames(PROFILE, n, salt=3)
    payload, model = buffer_of(frames)
    b = Bench(dut)
    b.payload = payload
    krnl_mem.ReadMemory(dut, BASE, size_of(payload), payload, clk=dut.clk, seed=SEED + 2, latency=(0, 0))
    await b.reset()
    clocks, answered_at = await one_run(b, test, "a memory always ready", model, 0, n)
    assert clocks[0] - answered_at == PERIOD, "frame 0 came %d clocks after the answer, not %d" % (
        clocks[0] - answered_at, PERIOD)
    gaps = sorted(set(y - x for x, y in zip(clocks, clocks[1:])))
    assert gaps == [PERIOD], "the gaps between frames are %r, not the source's %d alone" % (gaps, PERIOD)
    assert dut.late.value.to_unsigned() == 0, "late counts %d with a memory always ready" % dut.late.value.to_unsigned()


# ---------------------------------------------------------------- late frames

@cocotb.test()
async def late_frames_are_counted(dut):
    test = "late_frames_are_counted"
    n = {"s16x1": 400, "s24x3": 150}[PROFILE]
    frames = plan.distinct_frames(PROFILE, n, salt=5)
    payload, model = buffer_of(frames)
    b = Bench(dut)
    b.payload = payload
    mem = krnl_mem.ReadMemory(dut, BASE, size_of(payload), payload, clk=dut.clk, seed=SEED + 3)
    await b.reset()

    async def holds():
        # The answers held from the start for 6 periods, then, once two beats are taken, for 60 periods: the queue
        # holds at most two beats' frames (32 under s16x1, 7 under s24x3) when the second hold begins, fewer than
        # the hold's 60 slots, so frames after the first wait.
        mem.hold_r = True
        for _ in range(6 * PERIOD):
            await RisingEdge(dut.clk)
        mem.hold_r = False
        waited = 0
        while len(mem.beats) < 2:
            assert waited < 4000, "the memory has not answered two beats"
            await RisingEdge(dut.clk)
            waited += 1
        mem.hold_r = True
        for _ in range(60 * PERIOD):
            await RisingEdge(dut.clk)
        mem.hold_r = False

    clocks, _ = await one_run(b, test, "two holds of the answers", model, 0, n, during=holds,
                              bound_extra=70 * PERIOD + 4000)
    gaps_at_least_a_period(clocks)
    counted = plan.late_frames(clocks, PROFILE)
    late = dut.late.value.to_unsigned()
    assert counted >= 1, "no frame after the first waited: the holds did not reach the frames"
    assert late == counted, "late counts %d; %d frames after the first came later than a period" % (late, counted)


# ---------------------------------------------------------------- the start's refusals

@cocotb.test()
async def refused_at_its_edge(dut):
    test = "refused_at_its_edge"
    frames = plan.distinct_frames(PROFILE, 64, salt=9)
    payload, model = buffer_of(frames)
    b = Bench(dut)
    b.payload = payload
    size = size_of(payload)
    mem = krnl_mem.ReadMemory(dut, BASE, size, payload, clk=dut.clk, seed=SEED + 4)
    await b.reset()
    n = 10
    need = -(-n * FB // BEAT) * BEAT                     # under s24x3 90 bytes, whose beats need 96
    top = (1 << 64) - BEAT
    cases = [("a base %d byte(s) off" % (1 << k), (BASE + (1 << k), size, 0, n, 0, 0), "REPLAY_ALIGN")
             for k in range(BEAT.bit_length() - 1)]
    cases += [("misaligned and short", (BASE + 1, 1, 0, n, 0, 0), "REPLAY_ALIGN")]
    cases += [("a size of %d bytes, the beats needing %d" % (s, need), (BASE, s, 0, n, 0, 0), "REPLAY_SIZE")
              for s in sorted({n * FB, need - 1})]
    cases += [("the buffer's beats past 2^64, its size not short", (top, (1 << 64) - 1, 16, n, 0, 0), "REPLAY_SIZE"),
              ("the first frame and the frames past 2^64", (BASE, size, (1 << 64) - 1, 5, 0, 0), "REPLAY_SIZE"),
              ("records ending inside the buffer", (BASE, size, 0, n, BASE - 64, 65), "REPLAY_OVERLAP"),
              ("records beginning inside the buffer", (BASE, size, 0, n, BASE + size - 1, 64), "REPLAY_OVERLAP"),
              ("records around the buffer", (BASE, size, 0, n, BASE - 32, size + 64), "REPLAY_OVERLAP")]
    seen, want = [], []
    for label, args, name in cases:
        assert plan.check(*args, PROFILE) == name, "%s: the plan says %s" % (label, plan.check(*args, PROFILE))
        offers, rises = len(b.offers), len(b.ar_rises)
        code, _ = await b.start(*args)
        assert code == C.REFUSAL_CODES[name], "%s: the start was answered %s, not %s" % (label, NAME_OF.get(code, code), name)
        for _ in range(3 * PERIOD):
            await FallingEdge(dut.clk)
        assert len(b.offers) == offers and len(b.ar_rises) == rises, "%s: a refused start read or offered" % label
        assert str(dut.busy.value) == "0", "%s: a refused start left the replay busy" % label
        seen.append(code)
        want.append(C.REFUSAL_CODES[name])
    harness.hold(test, "every refused start, in order", seen, want, width_bytes=1, prefix=CODE_PREFIX,
                 describe=lambda h, w: "the RTL refused %s, the model's rule %s" % (NAME_OF.get(h, h), NAME_OF.get(w, w)))
    # The edges taken: the beats' exact size; records that touch the buffer on either side; and, in the last, a
    # start while a run goes, refused KERNEL_BUSY, the run going on untouched.
    busy = C.REFUSAL_CODES["KERNEL_BUSY"]
    for label, args, again in (("the beats' exact size", (BASE, need, 0, n, 0, 0), False),
                               ("records of no bytes inside the buffer", (BASE, size, 0, n, BASE + 32, 0), False),
                               ("records just before", (BASE, size, 0, n, BASE - 64, 64), False),
                               ("records just after, and a start while it runs", (BASE, size, 0, n, BASE + size, 64), True)):
        assert plan.check(*args, PROFILE) is None
        clock0, n0 = b.clock, len(b.offers)
        code, _ = await b.start(*args)
        assert code == 0, "%s: refused %s" % (label, NAME_OF.get(code, code))
        if again:
            for _ in range(2 * PERIOD):
                await FallingEdge(dut.clk)
            code, _ = await b.start(*args)
            assert code == busy, "a start while a run goes was answered %s, not KERNEL_BUSY" % NAME_OF.get(code, code)
        await b.until_idle(PERIOD * (n + 4) + 4000)
        got = [w for _c, w, _r in b.offers[n0:]] + [b.state(clock0)]
        harness.hold(test, label, got, frame_words(model[:n]) + [account(0, False, False)], width_bytes=FB + 1,
                     prefix=FRAME_PREFIX, describe=describe_frames)
    assert not mem.faults, mem.faults[:3]
    # A run of no frames begins nothing and answers 0; so does one in a buffer of no bytes, whatever records lie
    # around its base: an empty buffer shares no byte.
    for args in ((BASE, size, 3, 0, 0, 0), (BASE, 0, 0, 0, BASE - 32, 64)):
        assert plan.check(*args, PROFILE) is None
        rises = len(b.ar_rises)
        code, _ = await b.start(*args)
        assert code == 0 and str(dut.busy.value) == "0" and len(b.ar_rises) == rises, \
            "a run of no frames began, or was refused %s" % NAME_OF.get(code, code)


# ---------------------------------------------------------------- the answers refused

# (label, first frame, frames, the plant on the memory, the run's beat number that is bad, or None for the one no
# one asked for, and whether the run stops short). Each run is longer than the queue where the plant is early, so
# that no burst after the fault would be needed for the frames before it.
def error_cases():
    if PROFILE == "s16x1":
        return [("SLVERR on the run's fourth beat", 5, 1300, ("error_beat", 3), 3),
                ("RLAST a beat early in the first burst", 5, 1300, ("rlast_early_burst", 0), 14),
                ("an answer under ID 1", 5, 1300, ("wrong_id_beat", 6), 6),
                ("an answer no one asked for", 0, 200, ("unasked_after", 50), None)]
    return [("SLVERR on the run's fourth beat", 7, 300, ("error_beat", 3), 3),
            ("RLAST a beat early in the first burst", 7, 300, ("rlast_early_burst", 0), 13),
            ("an answer under ID 1", 7, 300, ("wrong_id_beat", 6), 6),
            ("an answer no one asked for", 0, 60, ("unasked_after", 50), None)]


@cocotb.test()
async def read_error_stops_it(dut):
    test = "read_error_stops_it"
    frames = plan.distinct_frames(PROFILE, {"s16x1": 1400, "s24x3": 320}[PROFILE], salt=11)
    payload, model = buffer_of(frames)
    b = Bench(dut)
    b.payload = payload
    size = size_of(payload)
    mem = krnl_mem.ReadMemory(dut, BASE, size, payload, clk=dut.clk, seed=SEED + 5)
    await b.reset()
    for label, first, n, (plant, value), bad in error_cases():
        mem.renew(BASE, size, payload, latency=(1, 3))
        setattr(mem, plant, value)
        if plant == "rlast_early_burst":
            burst0 = plan.bursts(BASE, first, n, PROFILE, QUEUE)[0][1]
            assert bad == burst0 - 2, "%s: the first burst is %d beats" % (label, burst0)
        k = n if bad is None else plan.frames_before(first, n, PROFILE, bad)
        assert k < n or bad is None
        clock0 = b.clock
        await one_run(b, test, label, model[first:first + k], first, n, expect_faults=1,
                      expect_stopped=bad is not None)
        fault_at = [c for c in b.faults if c >= clock0]
        assert len(fault_at) == 1, "%s: the fault rose %d times" % (label, len(fault_at))
        later = [c for c in b.ar_rises if c > fault_at[0]]
        assert not later, "%s: an address offered after the fault at clock %d: %r" % (label, fault_at[0], later)
        assert mem.outstanding() == 0, "%s: the replay went idle with %d beats unanswered" % (label, mem.outstanding())


# ---------------------------------------------------------------- a third party's read slave

@cocotb.test()
async def identity_on_axi_ram_read(dut):
    test = "identity_on_axi_ram_read"
    first, n = {"s16x1": (11, 150), "s24x3": (11, 60)}[PROFILE]
    frames = plan.distinct_frames(PROFILE, first + n + 40, salt=13)
    payload, model = buffer_of(frames)
    base = 0x2000
    b = Bench(dut)
    b.payload = payload
    ram = AxiRamRead(AxiReadBus.from_prefix(dut, "m_axi_gmem"), dut.clk, dut.rst, reset_active_level=True,
                     size=1 << 16)
    ram.log.setLevel(logging.WARNING)
    ram.write(base, payload)

    def pauses(p, seed):
        r = random.Random(seed)
        while True:
            yield r.random() < p

    ram.ar_channel.set_pause_generator(pauses(0.3, SEED + 6))
    ram.r_channel.set_pause_generator(pauses(0.3, SEED + 7))
    await b.reset()
    await one_run(b, test, "AxiRamRead under its own pauses", model[first:first + n], first, n, base=base)


# ---------------------------------------------------------------- the control on the model side

@cocotb.test()
async def control_model_frame_skipped(dut):
    """The comparison handed the model's frames with frame 5 skipped must report a WORD mismatch at frame 5."""
    test = "control_model_frame_skipped"
    n = 24
    frames = plan.distinct_frames(PROFILE, n + 1, salt=15)
    payload, model = buffer_of(frames)
    b = Bench(dut)
    b.payload = payload
    krnl_mem.ReadMemory(dut, BASE, size_of(payload), payload, clk=dut.clk, seed=SEED + 8)
    await b.reset()
    await one_run(b, test, "the right model", model[:n], 0, n)
    seen = [w for _c, w, _r in b.offers[-n:]] + [account(0, False, False)]
    skipped = list(model[:5]) + list(model[6:n + 1])
    try:
        harness.hold(test, "a model with frame 5 skipped", seen, frame_words(skipped) + [account(0, False, False)],
                     width_bytes=FB + 1, prefix=FRAME_PREFIX, describe=describe_frames)
    except harness.Mismatch as e:
        assert e.kind == "WORD" and e.at == 5, str(e)
    else:
        raise AssertionError("the comparison was handed a model with a frame skipped and reported nothing")
