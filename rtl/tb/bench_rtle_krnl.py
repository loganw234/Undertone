"""The learner's reset through the kernel (rtl/krnl/undertone_krnl.sv, the packaged top at its defaults, with
rtl/learn/learn.sv inside it), driven only as a host drives it: its AXI4-Lite port and its memory (parcel RTL-E,
round 7, part 2; docs/rtl/rtle.md). No line of the kernel changes for the reset: this holds that the kernel's
routing takes lrn_reset_at's writes to the learner and its words back, in a run.

  reset_through_the_kernel   at the build's 128 taps, E2's layout: records 256 apart, an update at the first
                             block's end and a reset at the same index, each written inside a window of next
                             indexes where the model's outcome is the same (krnl_learn_host.Op); the commit; a
                             second update and its commit. Held whole by krnl_learn_host.learning_run against
                             `model.run.learning`: every slot of memory and every beat as written, each
                             operation's refusals, the kernel quiet, the eight counts and lrn_status at the end;
                             then lrn_reset_at and lrn_status.reset_named against the model's

Every wait is bounded in clocks (krnl_learn_host.until, krnl_host.run_case).

WHAT IT CANNOT SEE: the clock at which an operation lands inside its window (krnl-learn.md's limit); a reset
whose outcome depends on that clock; the clear's own clocks, which bench_rtle_chain.py logs.
"""
import os

import cocotb

from spec import constants as C

import seam_host as seam
import learn_host as lh
import krnl_host as kh
import krnl_learn_host as kl

PROFILE = os.environ["UNDERTONE_PROFILE"]
SLOT = C.MEMORY_SLOT_BYTES
PERIOD = seam.period(PROFILE)
SIGMA = kh.SIGMA_SMALL[PROFILE]
SEED = 2026113050
F = C.LEARN_UPDATE_FRAMES
T = C.MAX_TAPS                       # the packaged top's B_TAPS, read back through cap_taps below

# windows judged at 192, 320, 448, 576 (the first block's end), 704, 832, 960, 1088
RECORDS = [kh.rec(192, 3, 1), kh.rec(448, 3, 1), kh.rec(704, 3, 1), kh.rec(960, 3, 1)]
U1 = 576
C1 = U1 + F + 4                      # 836
U2 = 1088
C2 = U2 + F + 4                      # 1348
FRAMES, BASE = C2 + 12, 0x40000


def ops():
    return [kl.Op(10, "update", U1, 10, U1 - 1),
            kl.Op(11, "reset", U1, 11, U1 - 1),
            kl.Op(U1 + F, "commit", C1, U1 + F, C1 - 2),
            kl.Op(C1 + 1, "update", U2, C1 + 1, U2 - 1),
            kl.Op(U2 + F, "commit", C2, U2 + F, C2 - 2)]


@cocotb.test()
async def reset_through_the_kernel(dut):
    test = "reset_through_the_kernel"
    start = lh.start_blob(PROFILE, T)
    case = seam.Case(PROFILE, SEED, SIGMA, FRAMES, RECORDS, start, 2)
    o = ops()
    # The model first: the reset clears the first block's windows, so the second update is of the second block's
    records, _truth, outcomes, learner = kl.model(case, o)
    assert kl.outcomes_named(outcomes, o) == [None] * len(o), outcomes
    assert [u["counts"] for u in learner.updates] == [(2, 2), (2, 2)], [u["counts"] for u in learner.updates]
    assert [r["made"] for r in learner.resets] == [U1 + 1], learner.resets

    host, mem = await kh.begin(dut, base=BASE, size=FRAMES * SLOT, seed=SEED, stall=0.02, stall_len=20, answer_delay=8)
    taps = await host.get("cap_taps")
    assert taps == T, "the packaged top advertises %d taps, not the %d this test is worked at" % (taps, T)
    model_learner, _r, _out, held = await kl.learning_run(test, "an update and a reset at 576, two commits", host,
                                                          mem, case, BASE, o, PERIOD, close=False)
    lo, hi = await host.get("lrn_reset_at", 0), await host.get("lrn_reset_at", 1)
    st = await kl.lrn_status(host)
    want_r = 0 if model_learner.reset_at is None else model_learner.reset_at
    held.same("lrn_reset_at at the end", lo | (hi << lh.WORD_BITS), want_r)
    held.same("lrn_status.reset_named at the end", st["reset_named"], model_learner.reset_status()["reset_named"])
    held.close()
