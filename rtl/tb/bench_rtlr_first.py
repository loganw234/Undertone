"""The replay's bench on the packaged top: rtl/krnl/undertone_krnl.sv at the first build's maxima.

Parcel RTL-R, round 8; docs/rtl/rtlr.md. The kernel as it is packaged, its replay queue at its default of 64 beats,
under both profiles. One run in stage E0's shape, laid out as parcel E3C lays a card day's replay out (its design,
item 5): a guard of 4 KB of the pattern 0xA5 before the payload, the address written the payload's first byte, the
run from the buffer's frame 0, the buffer longer than the run, and all of it above 2^32. Random holds on all five
channels of the master. Every record is held against the model's run of the replayed frames, from memory and as
written; done only after every write and every read is answered; the bursts rtlr_plan's.

WHAT THIS BENCH DOES NOT SEE, each a stated limit of docs/rtl/rtlr.md: the replay's queue wrapped (bench_rtlr_replay
holds it at 64 beats, bench_rtlr_krnl through krnl_small at 8); its refusals (bench_rtlr_krnl's); the card.
"""
import os

import cocotb

from model import weights

import krnl_host as k
import rtlr_plan as plan

PROFILE = os.environ["UNDERTONE_PROFILE"]
SEED = 2026120300
SLOT = k.SLOT
QUEUE = 64                                  # undertone_krnl's REPLAY_QUEUE default
GUARD = 4096
GUARD_BASE = 0x1_0040_0000                  # the buffer, its guard first: above 2^32, on a 4 KB page
FIRST_BUILD = {"s16x1": (129, [k.rec(0, 3, 2), k.rec(k.L, -7, 4)]), "s24x3": (70, [k.rec(0, 3, 2)])}[PROFILE]


@cocotb.test()
async def first_build_replay(dut):
    test = "first_build_replay"
    n, schedule = FIRST_BUILD
    frames = plan.distinct_frames(PROFILE, n + 30, bits=14, salt=21)
    case = k.ReplayCase(PROFILE, frames, 0, n, schedule, weights.matched_filter(PROFILE, k.PULSE, k.GAINS[PROFILE]), 3)
    rbase = GUARD_BASE + GUARD                  # the payload's first byte, the address the host writes
    rsize = k.buffer_size(case)
    base = 0x20000 - 7 * SLOT
    host, mem, rmem = await k.begin_replay(dut, base, n * SLOT, rbase, rsize, case.payload(), seed=SEED, stall=0.05,
                                           stall_len=60, answer_delay=20,
                                           read={"latency": (0, 60), "stall": 0.05, "stall_len": 20})
    mem.late_beat, mem.late_clocks = n - 1, 200
    mem.aw_waits_for_w = True
    assert rsize > n * plan.frame_bytes(PROFILE), "the buffer is not longer than the run"
    assert rbase % 4096 == 0 and rbase > 1 << 32
    # The memory holds the buffer from the payload's first byte: a read of the guard before it, or of anything
    # outside it, is one of the memory's faults of protocol, which hold_replay_run requires to be none.
    await k.hold_replay_run(test, "E0's shape replayed at the first build's maxima, E3C's layout", host, mem, rmem,
                            case, base, rbase, rsize, QUEUE)
    assert rmem.bursts and all(a >= rbase for _c, a, _k in rmem.bursts), "the replay read below the payload"
