"""The learner's reset in the seam's chain (rtl/learn/learn_chain.sv) at the definition's 128 taps and the chain's
rate, held to `model.run.learning` with resets word for word (parcel RTL-E, round 7, part 2; docs/rtl/rtle.md).

The chain is the source, the injector and the core with the learner beside the core, at the definition's
bounds: 128 taps, count_bits 32, an update time of 256 frames; its truth is the injector's. Every run is held
whole by `learn_host.Chain.run`: every score record against the model's, each operation's two refusal registers
against the model's outcome, the eight counts and `lrn_status` at the end, and the injector's refusal 0. After
each run this bench also reads `lrn_reset_at` and `lrn_status.reset_named` against the model's.

  reset_at_128_taps_both_sides   E2's layout at T = 128: records 256 apart, an update at the first block's end
                                 and a reset there (the seam), then at the seam less one (the seam's window goes
                                 into the new sums); a second update shows the sums. At the chain's rate the
                                 update's copy, 130 clocks, is running when frame r is taken, so the clear is
                                 partly at once and partly behind the copy. THE RESET'S TIME is logged as a line
                                 LEARN-RESET: the edge it was made at and the edge its clear ended at, at most
                                 T + 1 clocks apart
  two_resets_in_one_copy         resets at the seam and one after it, both inside one copy: a window judged at
                                 the seam plus one goes into the first reset's new sums, and the second clears it

WHAT IT CANNOT SEE: a coefficient is seen through the noise, not alone (bench_rtle_learn.py reads each alone);
the streams are the ones named; the clocks are this design's and the model has none.
"""
import os

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C

import learn_host as lh
import seam_host

PROFILE = os.environ["UNDERTONE_PROFILE"]
CH = C.PROFILES[PROFILE]["channels"]
SIGMA = (50, 1) if CH == 1 else (97, 2)
F = C.LEARN_UPDATE_FRAMES
T = C.MAX_TAPS
SEED = 2026113040


def record(index, num=3, den=1):
    return {"index": index, "pulse_id": C.PULSE_IDS["e0"], "amplitude_num": num, "amplitude_den": den}


def case(schedule, frames, seed=SEED):
    return seam_host.Case(PROFILE, seed, SIGMA, frames, schedule, lh.start_blob(PROFILE, T))


class ResetClock:
    """Watches the learner's reset registers by name: the bus edge after which a named reset is made (rs_named
    falls) and the edge after which its clear has ended. Since part 5 the sums are cleared at the edge after the
    reset's, and the follow, if any, is set there: so a clock after the reset is made, rs_follow up means the clear
    ends when it falls, and down means it ended at that edge."""

    def __init__(self, dut, chain):
        self.dut, self.chain, self.made, self.ended, self.on = dut, chain, [], {}, True
        self.task = cocotb.start_soon(self._watch())

    async def _watch(self):
        lrn = self.dut.u_learn
        named = follow = False
        waiting = []                                    # resets made whose clear follows a copy still running
        check = None                                    # a reset made a clock ago, its follow read now
        while self.on:
            await FallingEdge(self.dut.clk)
            n, f = str(lrn.rs_named.value) == "1", str(lrn.rs_follow.value) == "1"
            edge = self.chain.bus.edges
            if check is not None:
                if f:
                    waiting.append(check)
                else:
                    self.ended[check] = edge
                check = None
            if named and not n:
                self.made.append((edge, self.chain.index()))
                check = len(self.made) - 1
            if follow and not f:
                for k in waiting:
                    self.ended[k] = edge
                waiting = []
            named, follow = n, f

    def stop(self):
        self.on = False


async def hold_reset_rows(dut, chain, learner, label):
    lo = await chain.bus.read(lh.offset("lrn_reset_at", 0))
    hi = await chain.bus.read(lh.offset("lrn_reset_at", 1))
    st = await chain.bus.read(lh.offset("lrn_status"))
    named = (st >> C.REGISTER_BITS["lrn_status"]["reset_named"]) & 1
    want_r = 0 if learner.reset_at is None else learner.reset_at
    have, want = (lo | (hi << lh.WORD_BITS), named), (want_r, learner.reset_status()["reset_named"])
    assert have == want, "%s: lrn_reset_at and reset_named %r, the model's %r" % (label, have, want)


def log_clock(label, clock):
    """One LEARN-RESET line a reset made, and the bound: its clear ended at most T + 1 clocks after it."""
    assert clock.made and sorted(clock.ended) == list(range(len(clock.made))), (clock.made, clock.ended)
    for k, (edge, index) in enumerate(clock.made):
        end = clock.ended[k]
        cocotb.log.info("LEARN-RESET %s %s: made at bus edge %d (next index %d); its clear ended at edge %d: "
                        "%d clocks, against T + 1 = %d" % (PROFILE, label, edge, index, end, end - edge, T + 1))
        assert 0 <= end - edge <= T + 1, "%s: the clear took %d clocks" % (label, end - edge)


@cocotb.test()
async def reset_at_128_taps_both_sides(dut):
    test = "reset_at_128_taps_both_sides"
    chain = lh.Chain(dut)
    records = [record(128 + 256 * k) for k in range(4)]  # windows judged at 128, 256, ..., 1024
    u1, c1, u2 = 512, 512 + F + 4, 1024
    c2 = u2 + F + 4
    got = {}
    for label, r in (("the reset at the seam", u1), ("the reset a frame before the seam", u1 - 1)):
        script = {10: [("update", u1)], 11: [("reset", r)], u1 + F: [("commit", c1)], c1 + 1: [("update", u2)],
                  u2 + F: [("commit", c2)]}
        clock = ResetClock(dut, chain)
        learner, _records = await chain.run(test, label, case(records, c2 + 40), script)
        clock.stop()
        await hold_reset_rows(dut, chain, learner, label + ", at the end")
        log_clock(label, clock)
        got[r] = [u["counts"] for u in learner.updates]
    assert got[u1] == [(2, 2), (2, 2)] and got[u1 - 1] == [(0, 1), (2, 3)], got


@cocotb.test()
async def two_resets_in_one_copy(dut):
    test = "two_resets_in_one_copy"
    chain = lh.Chain(dut)
    # windows judged at 129, 257, 385, 513 (label 1 of 385), 641, 769
    records = [record(129), record(385), record(641)]
    u1, c1, u2 = 512, 512 + F + 4, 800
    c2 = u2 + F + 4
    # the first reset at the seam; the second, named once the first is made, at the seam plus one: its frame is
    # taken one frame later, inside the update's copy of 130 clocks under either profile
    script = {10: [("update", u1)], 11: [("reset", u1)], u1 + 1: [("reset", u1 + 1)], u1 + F: [("commit", c1)],
              c1 + 1: [("update", u2)], u2 + F: [("commit", c2)]}
    clock = ResetClock(dut, chain)
    learner, _records = await chain.run(test, "two resets in one copy", case(records, c2 + 40), script)
    clock.stop()
    await hold_reset_rows(dut, chain, learner, "two resets, at the end")
    log_clock("two resets in one copy", clock)
    assert [u["counts"] for u in learner.updates] == [(2, 1), (1, 1)], [u["counts"] for u in learner.updates]
    assert [r["made"] for r in learner.resets] == [u1 + 1, u1 + 2], learner.resets
    assert len(clock.made) == 2 and clock.made[1][0] - clock.made[0][0] <= T + 1, clock.made
