"""The learner that whitens through the kernel (rtl/krnl/undertone_krnl.sv, the packaged top at its defaults, with
rtl/learn/learn.sv inside it at the definition's order_max 2), driven only as a host drives it: its AXI4-Lite port
and its memory (parcel RTL-W, round 10; docs/rtl/rtlw.md). The kernel's one change is the learner's parameter,
`.B_ORDER_MAX(LEARN_ORDER_MAX)`; this holds that its routing takes the order's two rows to the learner and back,
that krn_reset clears lrn_order, and that a whitened update runs in it word for word.

  order_rows_through_the_kernel  lrn_cap_order 2; lrn_order written 2 and read back; a write of 3 refused
                                 LEARN_ORDER, latched in lrn_refusal and not in krn_refusal, lrn_order left 2; a
                                 write to lrn_cap_order REGISTER_ACCESS; krn_reset clearing lrn_order to 0 (its
                                 value at reset is bench_krnl_learn's reset_words')
  whitened_through_the_kernel    bench_rtle_krnl.py's reset_through_the_kernel at orders 1 and 2: at the build's
                                 128 taps, records 256 apart, order 1 written, an update at the first block's end
                                 and a reset at the same index, the commit, order 2 written, a second update and
                                 its commit; each operation inside a window of next indexes where the model's
                                 outcome is the same (krnl_learn_host.Op). Held whole by
                                 krnl_learn_host.learning_run against `model.run.learning`: every slot and beat as
                                 written, each operation's refusals, the kernel quiet, the eight counts and
                                 lrn_status at the end; then lrn_order and lrn_reset_at against the model's. The
                                 model asserted to make both laws

Every wait is bounded in clocks (krnl_learn_host.until, krnl_host.run_case).

WHAT IT CANNOT SEE: the clock at which an operation lands inside its window (krnl-learn.md's limit); the update's
clocks inside F, which bench_rtlw_chain.py holds.
"""
import os

import cocotb

from spec import constants as C

import core_host
import seam_host as seam
import learn_host as lh
import krnl_host as kh
import krnl_learn_host as kl

PROFILE = os.environ["UNDERTONE_PROFILE"]
SLOT = C.MEMORY_SLOT_BYTES
PERIOD = seam.period(PROFILE)
SIGMA = kh.SIGMA_SMALL[PROFILE]
SEED = 2026121040
F = C.LEARN_UPDATE_FRAMES
T = C.MAX_TAPS                       # the packaged top's B_TAPS, read back through cap_taps below

RECORDS = [kh.rec(192, 3, 1), kh.rec(448, 3, 1), kh.rec(704, 3, 1), kh.rec(960, 3, 1)]
U1 = 576
# Each commit 24 frames past its update's finish, as bench_krnl_learn.py's COMMIT_AT is: a window of 4 was too
# narrow for the host's writes under s16x1 (step 3a, 2026-12-10: order(2) landed at 837, past [832, 836]).
C1 = U1 + F + 24                     # 856
U2 = 1088
C2 = U2 + F + 24                     # 1368
FRAMES, BASE = C2 + 12, 0x40000


def ops():
    return [kl.Op(5, "order", 1, 0, 9),
            kl.Op(10, "update", U1, 10, U1 - 1),
            kl.Op(11, "reset", U1, 11, U1 - 1),
            kl.Op(U1 + F, "commit", C1, U1 + F, C1 - 2),
            kl.Op(C1, "order", 2, U1 + F, C1),
            kl.Op(C1 + 1, "update", U2, C1 + 1, U2 - 1),
            kl.Op(U2 + F, "commit", C2, U2 + F, C2 - 2)]


@cocotb.test()
async def order_rows_through_the_kernel(dut):
    test = "order_rows_through_the_kernel"
    host, _mem = await kh.begin(dut, base=0x10000, size=SLOT)
    learn_order, access = C.REFUSAL_CODES["LEARN_ORDER"], C.REFUSAL_CODES["REGISTER_ACCESS"]
    seen, expected = [], []

    async def look(*names):
        for name in names:
            seen.append(await host.get(name))

    # lrn_order's value at reset is held by bench_krnl_learn's reset_words (rows krnl-learn-*); here it is read
    # only after a write, so that M13's fault (the order not on the chain's reset) shows at krn_reset below and
    # not as an unknown at a first read
    await look("lrn_cap_order")
    expected += [C.LEARN_ORDER_MAX]
    await host.write(kh.off("lrn_order"), 2)
    await look("lrn_order", "lrn_refusal", "krn_refusal")
    expected += [2, 0, 0]
    await host.write(kh.off("lrn_order"), C.LEARN_ORDER_MAX + 1)
    await look("lrn_order", "lrn_refusal", "krn_refusal")
    expected += [2, learn_order, 0]
    await host.write(kh.off("lrn_refusal"), 0)
    await host.write(kh.off("lrn_cap_order"), 1)
    await look("lrn_cap_order", "lrn_refusal", "krn_refusal")
    expected += [C.LEARN_ORDER_MAX, access, 0]
    await host.write(kh.off("lrn_refusal"), 0)
    await host.write(kh.off("krn_reset"), 1)
    await look("lrn_order", "lrn_cap_order", "lrn_refusal")
    expected += [0, C.LEARN_ORDER_MAX, 0]
    core_host.hold_words(test, "the order's two rows through the kernel's port, and krn_reset", seen, expected)


@cocotb.test()
async def whitened_through_the_kernel(dut):
    test = "whitened_through_the_kernel"
    start = lh.start_blob(PROFILE, T)
    case = seam.Case(PROFILE, SEED, SIGMA, FRAMES, RECORDS, start, 2)
    o = ops()
    # The model first: both laws made, the reset clearing the first block's windows and lag sums
    records, _truth, outcomes, learner = kl.model(case, o)
    assert kl.outcomes_named(outcomes, o) == [None] * len(o), outcomes
    assert [(u["order"], u["name"]) for u in learner.updates] == [(1, None), (2, None)], \
        [(u["order"], u["name"]) for u in learner.updates]
    assert [u["counts"] for u in learner.updates] == [(2, 2), (2, 2)], [u["counts"] for u in learner.updates]
    assert [r["made"] for r in learner.resets] == [U1 + 1], learner.resets

    host, mem = await kh.begin(dut, base=BASE, size=FRAMES * SLOT, seed=SEED, stall=0.02, stall_len=20, answer_delay=8)
    taps = await host.get("cap_taps")
    assert taps == T, "the packaged top advertises %d taps, not the %d this test is worked at" % (taps, T)
    model_learner, _r, _out, held = await kl.learning_run(test, "orders 1 and 2, an update and a reset at 576, two "
                                                          "commits", host, mem, case, BASE, o, PERIOD, close=False)
    held.same("lrn_order at the end", await host.get("lrn_order"), model_learner.order_in_force)
    lo, hi = await host.get("lrn_reset_at", 0), await host.get("lrn_reset_at", 1)
    want_r = 0 if model_learner.reset_at is None else model_learner.reset_at
    held.same("lrn_reset_at at the end", lo | (hi << lh.WORD_BITS), want_r)
    held.close()
