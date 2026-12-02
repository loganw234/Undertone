"""The replay's bench through the kernel: krnl_small (rtl/krnl/krnl_small.sv), its replay queue of 8 beats.

Parcel RTL-R, round 8; docs/rtl/rtlr.md. krnl_small is rtl/krnl/undertone_krnl.sv at the seam's small maxima, a
record queue of 8 and a replay queue of 8 beats, so that a run of a few hundred frames wraps the replay's queue.
Two rows of the manifest, one a profile, so that each mutant runs under one. The kernel is driven only through its
AXI4-Lite port and its memories: krnl_mem.Memory takes the records, krnl_mem.ReadMemory holds the payload
(rtl/tb/krnl_host.py's replay helpers). Every score word is held against the model's run of the replayed frames
(krnl_host.replay_records: model.source.parse_recording, then the injector and the core), from memory, slot by
slot, and as the memory took them, beat by beat.

WHAT EACH TEST HOLDS
  identity_replay            stage E0's shape at the small maxima, truth records, a run from a first frame inside a
                             beat, random holds of all five channels: every record the model's; done only after
                             every write and every read is answered; the bursts rtlr_plan's. On that run's words, the
                             comparison handed the model's records of the stream with one frame skipped must report a
                             WORD mismatch at the record the model says (control_model_frame_skipped)
  replay_wraps_the_queue     a run longer than the queue of 8 beats, across a 4 KB page, the answers held to empty it:
                             every record the model's and rpl_late at least 1; then, with both memories always ready,
                             a noise run and a replay run whose records are written exactly a period apart, rpl_late 0
  noise_is_todays            runs of noise after ap_rst_n with no replay row written, with the replay's rows written
                             to values a replay refuses, with them written to a replay's values and rpl_mode 0, and
                             after rpl_mode 1 and krn_reset: each the model's noise run, no read address ever offered,
                             and after krn_reset every replay row reads 0
  replay_is_not_the_noise    the source handed a table and a seed, the replay armed: the records are the replay's, and
                             the model's noise run differs from them at a record the test names
  refused_at_the_replays_edge  the kernel's own checks first, then REPLAY_ALIGN, REPLAY_SIZE and REPLAY_OVERLAP, each
                             start reading nothing and writing nothing; rpl_mode's values and rpl_late's words refused
                             REGISTER_ACCESS; every word of the replay's rows refused KERNEL_BUSY while a run goes, not
                             taken, and that run the model's
  read_error_refused         a beat answered SLVERR: MEMORY_READ alone, krn_records the frames before the bad beat,
                             memory those records and the pattern after them, no read asked for after it, done only
                             after every read is answered; an answer no one asked for: MEMORY_READ, every record right

WHAT THIS BENCH DOES NOT SEE, each a stated limit of docs/rtl/rtlr.md: the queue at the packaged depth of 64 beats
(bench_rtlr_replay holds it, and bench_rtlr_first runs the packaged top); real memory; a run longer than 200
frames.
"""
import os

import cocotb
from cocotb.triggers import RisingEdge

from spec import constants as C
from model import weights

import harness
import seam_host as seam
import krnl_host as k
import rtlr_plan as plan

PROFILE = os.environ["UNDERTONE_PROFILE"]
SEED = 2026120290
SLOT = C.MEMORY_SLOT_BYTES
QUEUE = 8                                   # krnl_small's REPLAY_QUEUE
PERIOD = plan.period(PROFILE)
SIGMA = k.SIGMA_SMALL[PROFILE]
GAINS = k.GAINS[PROFILE]
L = k.L
RBASE = 0x1_0020_0000                       # the replay buffer: above 2^32, on a 4 KB page
BITS = 14                                   # the payload's samples within 14 bits, so an injection stays in range

IDENTITY = {"s16x1": (300, 13, 129, [k.rec(0, 3, 2), k.rec(L + 1, -5, 2)]),
            "s24x3": (150, 5, 69, [k.rec(0, 3, 2)])}[PROFILE]
WRAPS = {"s16x1": (2200, 1980, 160), "s24x3": (520, 440, 40)}[PROFILE]
RATE_FRAMES = 40
NOISE_FRAMES = 70                           # a pulse at 3 ends at frame 66, inside the run
ERROR = {"s16x1": (300, 13, 129), "s24x3": (150, 5, 69)}[PROFILE]
UNASKED = {"s16x1": (120, 0, 100), "s24x3": (40, 0, 28)}[PROFILE]


def e0_blob():
    return weights.matched_filter(PROFILE, k.PULSE, GAINS)


def replay_case(nbuf, first, n, schedule, salt=0, epoch=0):
    return k.ReplayCase(PROFILE, plan.distinct_frames(PROFILE, nbuf, bits=BITS, salt=salt), first, n, schedule,
                        e0_blob(), epoch)


def noise_case(n, schedule, seed):
    return seam.Case(PROFILE, seed, SIGMA, n, schedule, e0_blob(), 0)


async def clocks(host, n):
    for _ in range(n):
        await RisingEdge(host.dut.ap_clk)


async def until_beats_read(host, rmem, n, most):
    waited = 0
    while len(rmem.beats) < n:
        assert waited < most, "after %d clocks the replay has taken %d beat(s), not %d" % (waited, len(rmem.beats), n)
        await RisingEdge(host.dut.ap_clk)
        waited += 1


async def replay_rows(host, names=("rpl_mode", "rpl_buffer", "rpl_size", "rpl_first", "rpl_late")):
    rows = {}
    for name in names:
        rows[name] = await host.wide(name)
    return rows


# ------------------------------------------------------------------ bit identity of a replay through the kernel

@cocotb.test()
async def identity_replay(dut):
    test = "identity_replay"
    nbuf, first, n, schedule = IDENTITY
    case = replay_case(nbuf, first, n, schedule)
    assert (first * plan.frame_bytes(PROFILE)) % plan.BEAT != 0, "the run's first byte is not inside a beat"
    base = 0x30000 - 20 * SLOT
    rsize = k.buffer_size(case)
    host, mem, rmem = await k.begin_replay(dut, base, n * SLOT, RBASE, rsize, case.payload(), seed=SEED, stall=0.03,
                                           stall_len=20, answer_delay=20,
                                           read={"latency": (0, 30), "stall": 0.05, "stall_len": 10})
    mem.late_beat, mem.late_clocks = n - 1, 200
    expected, _ = k.replay_records(case)
    await k.hold_replay_run(test, "E0's shape replayed, every channel held at random", host, mem, rmem, case, base,
                            RBASE, rsize, QUEUE, expected=expected)
    # The control on the model side: the records of the same buffer with the run's frame 5 skipped.
    skipped = case.but(buffer_frames=case.buffer_frames[:first + 5] + case.buffer_frames[first + 6:] + case.buffer_frames[-1:])
    wrong, _ = k.replay_records(skipped)
    at = seam.first_difference(expected, wrong)
    assert at is not None and 5 <= at < n, "the model's records of the stream with frame 5 skipped differ at %r" % at
    try:
        k.hold_memory("control_model_frame_skipped", "against the model of a stream with frame 5 skipped", mem, base,
                      wrong)
    except harness.Mismatch as e:
        assert e.kind == "WORD" and e.at == at, "the comparison reported %s at %d, not WORD at %d" % (e.kind, e.at, at)
    else:
        raise AssertionError("the comparison passed a model of a stream with a frame skipped")


# ------------------------------------------------------------------ the queue wrapped, a page crossed, the rate

@cocotb.test()
async def replay_wraps_the_queue(dut):
    test = "replay_wraps_the_queue"
    nbuf, first, n = WRAPS
    case = replay_case(nbuf, first, n, [], salt=1)
    start, beats, _skip = plan.run_beats(RBASE, first, n, PROFILE)
    assert beats > QUEUE and plan.crosses_page(start, beats), "the run does not wrap the queue across a page"
    base = 0x50000
    rsize = k.buffer_size(case)
    host, mem, rmem = await k.begin_replay(dut, base, n * SLOT, RBASE, rsize, case.payload(), seed=SEED + 1,
                                           read={"latency": (1, 4)})

    async def hold_the_answers(host_, mem_):
        await until_beats_read(host_, rmem, 2, PERIOD * 10 + 4000)
        rmem.hold_r = True
        await clocks(host_, 60 * PERIOD)
        rmem.hold_r = False

    out = await k.hold_replay_run(test, "a run longer than the queue, across a page, its answers held", host, mem,
                                  rmem, case, base, RBASE, rsize, QUEUE, during=hold_the_answers, extra=60 * PERIOD)
    assert out["late"] >= 1, "rpl_late reads %d after the answers were held for 60 periods" % out["late"]

    # The rate: a noise run and a replay run, both memories always ready. Each record is written alone, as it is
    # made, so the beats' clocks are the frames' clocks moved by the chain's latency.
    spacing = {}
    noise = noise_case(RATE_FRAMES, [], SEED + 2)
    await k.again(host, mem, base, RATE_FRAMES * SLOT)
    rmem.renew(RBASE, rsize, case.payload(), latency=(0, 0))
    seen = rmem.ar_seen
    await k.hold_run(test, "a noise run, memory always ready", host, mem, noise, base)
    assert rmem.ar_seen == seen, "a noise run offered a read address"
    spacing["noise"] = sorted(set(b[0] - a[0] for a, b in zip(mem.beats, mem.beats[1:])))
    fast = case.but(first=0, frames=RATE_FRAMES)
    await k.again(host, mem, base, RATE_FRAMES * SLOT)
    rmem.renew(RBASE, rsize, case.payload(), latency=(0, 0))
    out = await k.hold_replay_run(test, "a replay run, memory always ready", host, mem, rmem, fast, base, RBASE, rsize,
                                  QUEUE)
    spacing["replay"] = sorted(set(b[0] - a[0] for a, b in zip(mem.beats, mem.beats[1:])))
    assert spacing == {"noise": [PERIOD], "replay": [PERIOD]}, "records written at gaps %r, not the period %d" % (
        spacing, PERIOD)
    assert out["late"] == 0, "rpl_late reads %d with a memory always ready" % out["late"]


# ------------------------------------------------------------------ a run of noise is today's

@cocotb.test()
async def noise_is_todays(dut):
    test = "noise_is_todays"
    base = 0x60000
    armed = replay_case(80, 3, NOISE_FRAMES, [k.rec(3, 3, 2)], salt=2)
    rsize = k.buffer_size(armed)
    host, mem, rmem = await k.begin_replay(dut, base, NOISE_FRAMES * SLOT, RBASE, rsize, armed.payload(),
                                           seed=SEED + 3, read={"latency": (1, 4)})
    noise = noise_case(NOISE_FRAMES, [k.rec(3, 3, 2)], SEED + 4)
    rows = await replay_rows(host)
    assert rows == dict.fromkeys(rows, 0), "after ap_rst_n the replay's rows read %r" % rows
    await k.hold_run(test, "after ap_rst_n, no replay row written", host, mem, noise, base)

    async def again_then(writes):
        await k.again(host, mem, base, NOISE_FRAMES * SLOT)
        for name, value in writes:
            await host.put(name, value)

    await again_then([("rpl_buffer", RBASE + 1), ("rpl_size", 0), ("rpl_first", (1 << 64) - 1), ("rpl_mode", 0)])
    await k.hold_run(test, "the replay's rows written to values a replay refuses, rpl_mode 0", host, mem, noise, base)
    await again_then([("rpl_buffer", RBASE), ("rpl_size", rsize), ("rpl_first", armed.first), ("rpl_mode", 0)])
    await k.hold_run(test, "the replay's rows written to a replay's values, rpl_mode 0", host, mem, noise, base)
    # Armed, then krn_reset: every replay row reads 0, and the run is noise. Were the replay still armed, its
    # records would part from the noise run's at record `parts`.
    await again_then([("rpl_buffer", RBASE), ("rpl_size", rsize), ("rpl_first", armed.first), ("rpl_mode", 1)])
    assert (await host.wide("rpl_mode")) == 1
    await host.write(k.off("krn_reset"), 1)
    expected, _ = seam.model_records(noise)
    replayed, _ = k.replay_records(armed)
    parts = seam.first_difference(expected, replayed)
    assert parts is not None and parts < NOISE_FRAMES, "the armed replay's records do not part from the noise run's"
    mem.renew(base, NOISE_FRAMES * SLOT)
    await k.hold_run(test, "after rpl_mode 1 and krn_reset", host, mem, noise, base, expected=expected)
    rows = await replay_rows(host)
    assert rows == dict.fromkeys(rows, 0), "after krn_reset and a run of noise the replay's rows read %r" % rows
    assert rmem.ar_seen == 0, "a run of noise offered a read address at %d clock(s)" % rmem.ar_seen
    assert not rmem.bursts


# ------------------------------------------------------------------ the replay, not the noise

@cocotb.test()
async def replay_is_not_the_noise(dut):
    test = "replay_is_not_the_noise"
    n = 70                                                      # the pulse at 2 ends at frame 65, inside the run
    case = replay_case(90, 7, n, [k.rec(2, 3, 2)], salt=3)
    noise = noise_case(n, case.schedule, SEED + 5)
    base = 0x70000
    rsize = k.buffer_size(case)
    host, mem, rmem = await k.begin_replay(dut, base, n * SLOT, RBASE, rsize, case.payload(), seed=SEED + 6)
    expected, _ = k.replay_records(case)
    noisy, _ = seam.model_records(noise)
    parts = seam.first_difference(expected, noisy)
    assert parts is not None and parts < 8, "the model's noise run and replay run do not part early: %r" % parts
    out = await k.hold_replay_run(test, "a replay run with a noise table and seed in the source", host, mem, rmem,
                                  case, base, RBASE, rsize, QUEUE, expected=expected,
                                  noise=(noise.noise().table, noise.seed))
    assert out["source"] == 0 and rmem.ar_seen > 0


# ------------------------------------------------------------------ the replay's edge, through the kernel

@cocotb.test()
async def refused_at_the_replays_edge(dut):
    test = "refused_at_the_replays_edge"
    n = 17                                                      # 17 frames: under s16x1 34 bytes, whose beats need 64
    case = replay_case(40, 0, n, [], salt=4)
    base = 0x80000
    rsize = k.buffer_size(case)
    host, mem, rmem = await k.begin_replay(dut, base, n * SLOT, RBASE, rsize, case.payload(), seed=SEED + 7)
    fb = plan.frame_bytes(PROFILE)
    need = -(-n * fb // plan.BEAT) * plan.BEAT
    seen, want = [], []

    async def start(rbase, rsize_, first, kbase, ksize, frames, expect, detail):
        await k.replay_arguments(host, rbase, rsize_, first)
        await k.arguments(host, kbase, ksize, frames)
        await host.write(k.off("krn_start"), 1)
        got = await host.take("krn_refusal")
        assert got == k.code(expect), "%s: refused %s, not %s" % (detail, k.NAME_OF.get(got, got), expect)
        state = await host.status()
        assert state["running"] == 0 and state["done"] == 0, (detail, state)
        assert rmem.ar_seen == 0 and not mem.beats, "%s: a refused start read or wrote" % detail
        assert await host.get("src_refusal") == 0, "%s: the source was started" % detail
        seen.append(got)
        want.append(k.code(expect))

    # The kernel's own checks come first, each with the replay's arguments wrong too.
    await start(RBASE + 1, 0, 0, base, n * SLOT, 0, "STREAM_LENGTH", "no frames, the replay misaligned")
    await start(RBASE + 1, 0, 0, base + 8, n * SLOT, n, "BUFFER_ALIGN", "both buffers misaligned")
    await start(RBASE + 1, 0, 0, base, n * SLOT - 1, n, "BUFFER_SIZE", "both buffers short")
    # Then the replay's, in its order.
    for b in range(plan.BEAT.bit_length() - 1):
        await start(RBASE + (1 << b), rsize, 0, base, n * SLOT, n, "REPLAY_ALIGN", "the replay %d byte(s) off" % (1 << b))
    await start(RBASE + 1, 1, 0, base, n * SLOT, n, "REPLAY_ALIGN", "the replay misaligned and short")
    for s in sorted({n * fb, need - 1}):
        await start(RBASE, s, 0, base, n * SLOT, n, "REPLAY_SIZE", "a replay of %d bytes, its beats needing %d" % (s, need))
    await start((1 << 64) - plan.BEAT, (1 << 64) - 1, 16, base, n * SLOT, n, "REPLAY_SIZE", "the replay's beats past 2^64")
    await start(RBASE, rsize, 0, RBASE + 2 * SLOT, n * SLOT, n, "REPLAY_OVERLAP", "the records inside the replay buffer")
    await start(RBASE, rsize, 0, RBASE - SLOT, n * SLOT, n, "REPLAY_OVERLAP", "the records over the replay's start")
    harness.hold(test, "every refused start, in order", seen, want, width_bytes=1, prefix=b"undertone-rtl-r/krnl-codes/",
                 describe=lambda h, w: "refused %s where %s is due" % (k.NAME_OF.get(h, h), k.NAME_OF.get(w, w)))

    # The rows: read back as written; rpl_mode takes 0 and 1 and refuses anything else; rpl_late is read-only.
    for name, value in (("rpl_buffer", 0x0123456789ABCDE0), ("rpl_size", 0xFEDCBA9876543210),
                        ("rpl_first", 0x00000001_FFFFFFFF), ("rpl_mode", 1)):
        await host.put(name, value)
        assert await host.wide(name) == value, "%s reads %#x where %#x was written" % (name, await host.wide(name), value)
    for value in (2, 0xFFFFFFFF):
        await host.write(k.off("rpl_mode"), value)
        got = await host.take("krn_refusal")
        assert got == k.code("REGISTER_ACCESS") and await host.wide("rpl_mode") == 1, "rpl_mode written %d: %s" % (
            value, k.NAME_OF.get(got, got))
    for word in range(2):
        await host.write(k.off("rpl_late", word), 1)
        got = await host.take("krn_refusal")
        assert got == k.code("REGISTER_ACCESS"), "rpl_late's word %d written: %s" % (word, k.NAME_OF.get(got, got))

    # While a replay run goes, every word of the replay's rows is KERNEL_BUSY and not taken; the run the model's.
    await host.write(k.off("krn_reset"), 1)
    mem.renew(base, n * SLOT)
    rmem.renew(RBASE, rsize, case.payload())
    writes = [("rpl_mode", 0, 0)] + [(name, w, 0x5A5A5A40) for name in ("rpl_buffer", "rpl_size", "rpl_first")
                                     for w in range(2)]

    async def busy(host_, mem_):
        for name, w, value in writes:
            await host_.write(k.off(name, w), value)
            got = await host_.take("krn_refusal")
            assert got == k.code("KERNEL_BUSY"), "%s word %d while running: %s" % (name, w, k.NAME_OF.get(got, got))
        assert (await host_.status())["running"] == 1, "the run did not go on through the refused writes"
        have = await replay_rows(host_, ("rpl_mode", "rpl_buffer", "rpl_size", "rpl_first"))
        assert have == {"rpl_mode": 1, "rpl_buffer": RBASE, "rpl_size": rsize, "rpl_first": 0}, \
            "a replay row changed while running: %r" % have

    await k.hold_replay_run(test, "a replay run with every replay row written in it", host, mem, rmem, case, base,
                            RBASE, rsize, QUEUE, during=busy)


# ------------------------------------------------------------------ the answers refused

@cocotb.test()
async def read_error_refused(dut):
    test = "read_error_refused"
    nbuf, first, n = ERROR
    case = replay_case(nbuf, first, n, [k.rec(1, 3, 2)], salt=5)
    base = 0x90000
    rsize = k.buffer_size(case)
    bad = 4
    want = plan.frames_before(first, n, PROFILE, bad)
    assert 0 < want < n
    host, mem, rmem = await k.begin_replay(dut, base, n * SLOT, RBASE, rsize, case.payload(), seed=SEED + 8,
                                           read={"latency": (1, 2)})
    rmem.error_beat = bad
    rmem.late_last = 3000               # every burst's last beat this late: done must wait for it
    expected, _ = k.replay_records(case)
    out = await k.run_replay(host, mem, rmem, case, base, RBASE, rsize, extra=4000)
    assert out["kernel"] == k.code("MEMORY_READ"), "krn_refusal reads %s, not MEMORY_READ" % k.NAME_OF.get(
        out["kernel"], out["kernel"])
    assert out["core"] == out["source"] == out["inject"] == 0, k.refusal_names(out)
    assert out["status"]["done"] == 1 and out["answered_at_done"]
    assert out["reads_answered_at_done"], "done was read at clock %d with a read unanswered" % out["done_at"]
    assert out["records"] == want, "krn_records reads %d; the frames before beat %d are %d" % (out["records"], bad, want)
    k.hold_memory(test, "the records of the frames before the bad beat", mem, base, expected[:want])
    k.check_memory(mem, base, want)
    error_at = rmem.beats[bad][0]
    later = [b for b in rmem.bursts if b[0] > error_at + 1]
    assert not later, "read bursts taken after the error's beat at clock %d: %r" % (error_at, later)
    assert not rmem.faults, rmem.faults[:3]

    # An answer no one asked for, during a run whose every beat is answered: MEMORY_READ, and every record right.
    nbuf, first, n = UNASKED
    short = replay_case(nbuf, first, n, [], salt=6)
    assert plan.run_beats(RBASE, first, n, PROFILE)[1] <= QUEUE
    rsize = k.buffer_size(short)
    await k.again(host, mem, base, n * SLOT)
    rmem.renew(RBASE, rsize, short.payload(), latency=(1, 2))
    rmem.unasked_after = 40
    expected, _ = k.replay_records(short)
    out = await k.run_replay(host, mem, rmem, short, base, RBASE, rsize)
    assert out["kernel"] == k.code("MEMORY_READ"), "an answer no one asked for: %s" % k.NAME_OF.get(
        out["kernel"], out["kernel"])
    assert out["records"] == n and out["reads_answered_at_done"]
    k.hold_memory(test, "an answer no one asked for: every record still right", mem, base, expected)
    k.check_memory(mem, base, n)

    # MEMORY_READ cleared by the host while the run goes: the run's end adds no RUN_LENGTH, as after MEMORY_WRITE.
    nbuf, first, n = ERROR
    stopped = replay_case(nbuf, first, n, [], salt=7)
    rsize = k.buffer_size(stopped)
    want = plan.frames_before(first, n, PROFILE, bad)
    await k.again(host, mem, base, n * SLOT)
    rmem.renew(RBASE, rsize, stopped.payload(), latency=(1, 2))
    rmem.error_beat = bad
    seen = []

    async def clear_it(host_, mem_):
        for _ in range(4000):
            got = await host_.get("krn_refusal")
            if got:
                seen.append(got)
                await host_.write(k.off("krn_refusal"), 0)
                return
        raise AssertionError("MEMORY_READ never appeared in krn_refusal while the run went")

    out = await k.run_replay(host, mem, rmem, stopped, base, RBASE, rsize, during=clear_it)
    assert seen == [k.code("MEMORY_READ")], "while the run went krn_refusal read %r" % seen
    assert out["kernel"] == 0, "cleared during the run, krn_refusal reads %s at done, not none" % k.NAME_OF.get(
        out["kernel"], out["kernel"])
    assert out["records"] == want
    replayed, _ = k.replay_records(stopped)
    k.hold_memory(test, "MEMORY_READ cleared while the run went", mem, base, replayed[:want])

    # Then, with no krn_reset, a run of noise: the injector takes the source's frames again, and the stopped replay
    # does not end it. The core goes on from the replay run's last frame, so the model's core is stepped over the
    # replayed frames before the bad beat, then over the noise.
    m = 40
    noise = noise_case(m, [], SEED + 9)
    await host.write_many(seam.table_writes(noise.noise().table) + k.source_bus.words_of("src_seed", noise.seed))
    await host.put("rpl_mode", 0)
    mem.renew(base, m * SLOT)
    seen_ar = rmem.ar_seen
    await k.arguments(host, base, m * SLOT, m)
    await host.write(k.off("krn_start"), 1)
    state, _at, _answered, _reads = await k.wait_done_replay(host, mem, rmem, k.bound(noise))
    core = k.Core(stopped.blob, stopped.epoch)
    for frame in stopped.run_frames()[:want]:
        core.step(frame)
    expected = [core.step(frame) for frame in noise.noise()]
    assert state["done"] == 1 and await host.get("krn_refusal") == 0 and await host.wide("krn_records") == m, \
        "the noise run after a stopped replay: %r, refusal %s" % (state, k.NAME_OF.get(await host.get("krn_refusal")))
    k.hold_memory(test, "a run of noise after a stopped replay run, no krn_reset", mem, base, expected)
    k.check_memory(mem, base, m)
    assert rmem.ar_seen == seen_ar, "the run of noise offered a read address"
