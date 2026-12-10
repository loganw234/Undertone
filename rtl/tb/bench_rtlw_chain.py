"""The learner that whitens in the seam's chain (rtl/learn/learn_chain.sv), at the definition's bounds: 128 taps,
count_bits 32, an update time of 256 frames, order_max 2 (parcel RTL-W, round 10; docs/rtl/rtlw.md, section 8).

The chain is the source, the injector and the core with the learner beside it, as bench_learn_chain.py drives it;
each run is held whole by `learn_host.Chain.run` against `model.run.learning` (order_max 2): every score record,
each host operation's two refusal registers, the eight counts and `lrn_status` at the end, the injector's refusal 0.
This row holds the clocks of a whitened update at 128 taps, the worst case of rtlw.md's section 8 (each unit runs
a fixed count of clocks), at the chain's rate:

  inside_f_at_order_1      as bench_learn_chain.py's update_finishes_within_f, at order 1: a commit at the last
  inside_f_at_order_2      clock of u + F - 1 refused UPDATE_UNFINISHED, one at the first of u + F taken; the
                           update asserted made by the model (a law made, not WHITEN_LAW), so the whole whitening
                           ran; the clocks from the make to the finish logged, LEARN-MARGIN-W, and asserted under
                           F - 1 frames of the chain and at least FLOOR, v1.0's update at 128 taps (learn.md, L2),
                           so a reading of no update fails by name

WHAT IT CANNOT SEE, each a stated limit of rtlw.md: the stream is the one named; a coefficient is seen through the
noise, not alone (bench_rtlw_learn.py reads each alone); the clocks are this bench's, at the chain's rate.
"""
import os

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C
from model import run as R

import learn_host as lh
import seam_host

PROFILE = os.environ["UNDERTONE_PROFILE"]
CH = C.PROFILES[PROFILE]["channels"]
SIGMA = (50, 1) if CH == 1 else (97, 2)
F = C.LEARN_UPDATE_FRAMES
NB = C.LEARN_COUNT_BITS
# The margin's floor: v1.0's update at 128 taps, docs/rtl/learn.md row L2 (MEASURED, 2026-11-25). A whitened
# update runs v1.0's units whole, then the lag sums' solve and the band, so a reading under this timed no update.
FLOOR = {"s16x1": 2699, "s24x3": 7819}


def record(index, num=3, den=1):
    return {"index": index, "pulse_id": 0, "amplitude_num": num, "amplitude_den": den}


def stream_inside_f(p):
    """bench_learn_chain.py's update_finishes_within_f at order p: records 128 and 384 at 128 taps, the order
    written at 5, the update at 520 named at 10, the two commits at u + F - 1 and u + F, each for 790."""
    t = C.MAX_TAPS
    u = 520
    case = seam_host.Case(PROFILE, 20261125, SIGMA, 830, [record(128), record(384)], lh.start_blob(PROFILE, t))
    script = {5: [("order", p)], 10: [("update", u)], u + F - 1: [("commit", 790)], u + F: [("commit", 790)]}
    placement = {(u + F - 1, 0): "last", (u + F, 0): "with"}
    return case, script, placement


def model_names(case, script):
    """The model's updates, (order, name), from model.run.learning's own run."""
    _records, _truth, _outcomes, learner = R.learning(case.noise(), case.schedule, case.frames, case.blob, script,
                                                      F, NB, case.epoch)
    return [(u["order"], u["name"]) for u in learner.updates]


async def inside_f(dut, test, p):
    case, script, placement = stream_inside_f(p)
    names = model_names(case, script)
    assert names == [(p, None)], "at order %d the model's updates are %r: no law made, nothing timed" % (p, names)
    chain = lh.Chain(dut)
    margin = {}

    async def watch_done():
        # Armed only once upd_made is seen low: the second test starts on the first's last state, made and done
        # both 1, and an unarmed watcher read that as a make and a finish at its first edge (step 3a, 2026-12-10:
        # "0 clocks" at order 2 under both profiles).
        lrn = dut.u_learn
        armed = False
        while "done" not in margin:
            await FallingEdge(dut.clk)
            made, done = str(lrn.upd_made.value) == "1", str(lrn.upd_done.value) == "1"
            if not made:
                armed = True
            if not armed:
                continue
            if made and "made" not in margin:
                margin["made"] = (chain.bus.edges, chain.index())
            if made and done:
                margin["done"] = (chain.bus.edges, chain.index())

    cocotb.start_soon(watch_done())
    learner, _records = await chain.run(test, "F at 128 taps, order %d" % p, case, script, placement=placement)
    assert learner.counters()["lrn_early"] == 1 and learner.counters()["lrn_made"] == 1, learner.counters()
    (e0, i0), (e1, i1) = margin["made"], margin["done"]
    budget = (F - 1) * seam_host.period(PROFILE)
    cocotb.log.info("LEARN-MARGIN-W %s order %d: made at next index %d, edge %d; done at next index %d, edge %d: %d "
                    "clocks, against %d in F - 1 frames" % (PROFILE, p, i0, e0, i1, e1, e1 - e0, budget))
    assert e1 - e0 >= FLOOR[PROFILE], "the update at order %d read %d clocks, under the floor %d: no real update " \
                                      "was timed (made at %d, edge %d; done at %d, edge %d)" % (
                                          p, e1 - e0, FLOOR[PROFILE], i0, e0, i1, e1)
    assert e1 - e0 < budget, "the update at order %d took %d clocks, past %d" % (p, e1 - e0, budget)


@cocotb.test()
async def inside_f_at_order_1(dut):
    await inside_f(dut, "inside_f_at_order_1", 1)


@cocotb.test()
async def inside_f_at_order_2(dut):
    await inside_f(dut, "inside_f_at_order_2", 2)
