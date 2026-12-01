"""The learner's reset beside a small core (rtl/learn/learn_small.sv), held to the model's learner with resets
word for word (parcel RTL-E, round 7, parts 2, 4, 5 and 6; docs/rtl/rtle.md).

Every test runs under both profiles, and each run is held whole through `learn_host.small_case`, as
bench_learn.py's are: every score record against the model's (`harness.hold`), each host operation's two
refusal registers against the model's outcome, and the eight counts and `lrn_status` at the end. After each run
this bench also reads `lrn_reset_at` and `lrn_status.reset_named` against the model's `reset_at` and
`reset_status()`. AFTER EACH COMMIT A PROBE puts each tap of each channel alone into a score (T zeros, then an
impulse a channel, each followed by T zeros), as RTL-L's benches do (docs/model/lrn-b.md, "How the fabric will be
held to this"). The model is `model.learner.Learner` with its reset, run by `model.run`'s own loop, at this
build's bounds: 6 taps at most, count_bits 3, an update time of 16 frames.

  the_moment_from_both_sides  E2's layout at T = 3 (a trial every 2T frames, its record at T of the trial,
                              blocks of six trials): an update at the first block's end, its seam, and a reset
                              there, at the seam less one (the seam's window goes into the new sums), and at
                              the seam plus one; a second update at the next seam shows the sums
  a_frame_a_clock             at a frame a clock, T = 6, the three meetings of the clear (rtle.md, section 9):
                              (i) the update at r made at r, its last window still being added at the reset's
                              edge: kept, and each tap cleared as the copy reads it; (ii) the update at r made a
                              frame late with a window judged at r + 1 at the reset's edge: the clear, the
                              copy's read and the add meet at every tap; (iii) a window judged after the update
                              and at or before r, its add trailing the copy: cancelled. Each commit is 600
                              frames after its update, since at a frame a clock an update finishes in clocks
                              and not in F frames (docs/rtl/learn.md, limit 2)
  no_update_beside_it         at a frame a clock, a reset with no update running and a window being added:
                              cleared at once, the add cancelled
  e2s_pattern_at_three_taps   four updates at four seams and resets with the first and third, commits and
                              probes after each, as stage E2's reset model in small
  full_lifted                 count_bits 3: both labels at their most and FULL, then a reset whose edge judges a
                              label-0 window, taken
  taken_while_running         a reset named while an update runs, while a commit is scheduled, and under a shape
                              that is not the matched filter: each taken
  refusals_of_a_reset         RESET_PENDING, and before SWAP_INDEX; none at the edge where the pending one is made
                              ("with"); SWAP_INDEX below, exactly one below, and at the edge that takes frame r;
                              a reset at the next index itself on its last clock, taken. And the design's own:
                              CORE_STOPPED, before RESET_PENDING from a written state; REGISTER_ACCESS for a
                              byte offset inside the row
  rows_of_a_reset             lrn_reset_at's two words and reset_named while a reset at 2^32 + 5 is named, and
                              at the stream's end, never made; a reset read while named and after it is made
  a_second_reset_at_the_pending_index
                              (part 4, VRTLE2's case) a second reset named while the next index is the pending
                              one's r and no frame is taken: RESET_PENDING, early in that index's slot and at its
                              last clock
  reset_at_the_copys_last_tap (part 4, VRTLE2's case) at a frame a clock, T = 6, a reset made at the edge where an
                              update's copy reads its last tap, which a monitor asserts from the design: the clear
                              that follows the copy ends there, and a third update's set shows the sums behind the
                              second's copy whole
  a_window_at_the_resets_edge (part 5) at a frame a clock, T = 6, no update running: an add writing its last tap at
                              the reset's edge, and a window judged there whose tap 0 is added at the next edge,
                              where the sums are cleared (rtle.md, section 16); the judgement at that edge asserted
                              from the design (part 6)
  two_resets_back_to_back     (part 5, re-timed in part 6) at a frame a clock, T = 6: resets at r and r + 1, the
                              second named at the edge that makes the first. The first is mid-copy, at tap 3; the
                              second comes after the copy has ended (E_PEAK, cp_k 6), the host's check of the
                              "with" write costing clocks with no frame. Both asserted from the design's registers;
                              two resets inside one copy are the chain bench's
  an_add_judged_after_the_make
                              (part 6) at a frame a clock, T = 6: a reset mid-copy while the add of a window judged
                              at upd_u + 1 is in progress, asserted from the design: that add cancelled

WHOSE EXPECTATION. The model's, but CORE_STOPPED and REGISTER_ACCESS, which are this design's (the model has
no stopped core and no bus), and the stopped-and-pending pair, held from a state written into the design alone.

WHAT IT CANNOT SEE (rtle.md, part 2's limits): the truth port is the bench's; the sizes and streams are the
ones named; a register check is an assertion, so a mutant whose fault shows only there names no kind.
"""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C
from model import weights

import core_host as host
import learn_host as lh

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
CH = PROF["channels"]
SMAX = PROF["sample_max"]
TAPS = 6            # learn_small's most taps
F = 16              # its update time
NB = 3              # its count_bits
LATE = 600          # frames from an update to its commit at a frame a clock, as frames_every_clock's
SEED = 2026113020
E_COPY = 1          # rtl/learn/learn.sv's engine state E_COPY (localparam, 3'd1), read by the copy's monitor
E_PEAK = 2          # and E_PEAK (3'd2), the state after the copy's last tap


def noise(rng, n):
    return [tuple(rng.randint(-SMAX, SMAX) for _ in range(CH)) for _ in range(n)]


def blob_of(taps):
    return lh.start_blob(PROFILE, taps)


def probe(t):
    """T frames of zeros, then an impulse a channel each followed by T zeros: each score after an impulse is one
    coefficient of that channel times the impulse."""
    return lh.zeros(PROFILE, t) + lh.impulses(PROFILE, t)


def with_probes(frames, at, t):
    """The frames with a probe put in from each index of `at` on (a commit's index): the frames are replaced."""
    out = list(frames)
    for c in at:
        p = probe(t)
        need = c + len(p)
        if len(out) < need:
            out += lh.zeros(PROFILE, need - len(out))
        out[c:c + len(p)] = p
    return out


def e2_records(t, blocks, trials):
    """E2's layout at T = t: a trial every 2t frames, its record at t of the trial; `trials` trials a block."""
    return [2 * t * i + t for i in range(blocks * trials)]


def seams(t, blocks, trials):
    return [2 * t * trials * (b + 1) for b in range(blocks)]


async def reset_rows(dut, learner, label):
    """lrn_reset_at and lrn_status.reset_named, read now, against the model's reset_at and reset_status()."""
    lo, hi = await lh.read(dut, "lrn_reset_at", 0), await lh.read(dut, "lrn_reset_at", 1)
    st = await lh.status(dut)
    want_r = 0 if learner.reset_at is None else learner.reset_at
    want_named = learner.reset_status()["reset_named"]
    have = (lo | (hi << lh.WORD_BITS), st["reset_named"])
    assert have == (want_r, want_named), "%s: lrn_reset_at and reset_named %r, the model's %r" % (
        label, have, (want_r, want_named))


async def case(bench, test, label, blob, records, frames, script, **kw):
    """One whole run held to the model (learn_host.small_case), then the reset's rows held at its end."""
    learner = await lh.small_case(bench, test, label, blob, records, frames, script, update_frames=F, count_bits=NB,
                                  **kw)
    await reset_rows(bench.dut, learner, label + ", at the end")
    return learner


def updates_counts(learner):
    return [u["counts"] for u in learner.updates]


# ------------------------------------------------------------------ the moment

@cocotb.test()
async def the_moment_from_both_sides(dut):
    test = "the_moment_from_both_sides"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + CH)
    t, trials = 3, 6
    records = e2_records(t, 2, trials)                  # 3, 9, ..., 69
    s1, s2 = seams(t, 2, trials)                        # 36, 72
    c1, c2 = s1 + F + 2, s2 + F + 2                     # 54, 90
    frames = with_probes(noise(rng, c2), [c1, c2], t)
    got = {}
    for label, r in (("the reset at the seam", s1), ("the reset a frame before the seam", s1 - 1),
                     ("the reset a frame after the seam", s1 + 1)):
        script = {1: [("update", s1)], 2: [("reset", r)], s1 + F: [("commit", c1)], c1 + 1: [("update", s2)],
                  s2 + F: [("commit", c2)]}
        learner = await case(bench, test, label, blob_of(t), records, frames, script)
        got[r] = updates_counts(learner)
    # the model says which side each falls on: at the seam the seam's window (label 1 of 33) is the first
    # update's and not the second's; a frame before, it is the second's, beside block 1's twelve; a frame after,
    # nothing is judged at the seam plus one, so it is the reset at the seam's run
    assert got[s1] == [(6, 6), (6, 6)] and got[s1 - 1] == [(0, 1), (6, 7)] and got[s1 + 1] == got[s1], got


# ------------------------------------------------------------------ a frame a clock

@cocotb.test()
async def a_frame_a_clock(dut):
    test = "a_frame_a_clock"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 10 + CH)
    t = TAPS
    # At a frame a clock an update finishes in clocks, not in F frames (docs/rtl/learn.md, limit 2): each commit
    # is scripted LATE frames after its update, as frames_every_clock's is, so the learner is done by then
    c1, u2 = 24 + LATE, 24 + LATE + 30
    c2 = u2 + LATE
    frames = with_probes(noise(rng, c2), [c1, c2], t)
    # (i) records 2T apart; the update at 24, made at 24 (the record at 30 is known), its last window (label 1
    # of 18, judged at 24) being added when frame 24 is taken; the reset at 24
    script = {1: [("update", 24)], 2: [("reset", 24)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
              c2 - 2: [("commit", c2)]}
    learner = await case(bench, test, "(i) the update's last window kept", blob_of(t), [6, 18, 30, 42], frames, script,
                         spacing=1)
    assert updates_counts(learner) == [(2, 2), (2, 2)], updates_counts(learner)
    # (ii) the update at 30 made a frame late: no record at 30 or later is known until the edge that takes frame
    # 30, which hands over the record at 31; its label 0 (frames 25 to 30) is judged at that edge, into the new
    # sums, while the copy reads the old ones and the clear follows it
    script = {1: [("update", 30)], 2: [("reset", 30)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
              c2 - 2: [("commit", c2)]}
    frames2 = with_probes(noise(rng, c2), [c1, c2], t)
    learner = await case(bench, test, "(ii) the clear, the copy and an add meet", blob_of(t), [6, 18, 31], frames2,
                         script, spacing=1, with_push={31: 31})
    assert updates_counts(learner) == [(2, 2), (1, 1)], updates_counts(learner)
    assert learner.resets[0]["made"] == 31, learner.resets
    # (iii) the update at 24 made at 24; label 0 of 30 is judged at 30, after the update, and is being added when
    # frame 30 is taken, where the reset at 30 is made: that add is cancelled
    script = {1: [("update", 24)], 2: [("reset", 30)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
              c2 - 2: [("commit", c2)]}
    learner = await case(bench, test, "(iii) a trailing add cancelled", blob_of(t), [6, 18, 30, 42], frames, script,
                         spacing=1)
    assert updates_counts(learner) == [(2, 2), (1, 2)], updates_counts(learner)


@cocotb.test()
async def no_update_beside_it(dut):
    test = "no_update_beside_it"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 20 + CH)
    t = TAPS
    c = 40 + LATE
    frames = with_probes(noise(rng, c), [c], t)
    # label 1 of 18, judged at 24, is being added when frame 25 is taken and the reset at 25 is made; the commit
    # LATE frames on, as a_frame_a_clock's
    script = {2: [("reset", 25)], 3: [("update", 40)], c - 2: [("commit", c)]}
    learner = await case(bench, test, "a reset with no update, an add cancelled", blob_of(t), [6, 18, 30], frames,
                         script, spacing=1)
    assert updates_counts(learner) == [(1, 1)], updates_counts(learner)


# ------------------------------------------------------------------ E2's pattern

@cocotb.test()
async def e2s_pattern_at_three_taps(dut):
    test = "e2s_pattern_at_three_taps"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 30 + CH)
    t, trials, blocks = 3, 6, 4
    records = e2_records(t, blocks, trials)
    ss = seams(t, blocks, trials)                       # 36, 72, 108, 144
    commits = [s + F + 2 for s in ss]
    frames = with_probes(noise(rng, commits[-1]), commits, t)
    script = {1: [("update", ss[0])], 2: [("reset", ss[0])]}
    for k, s in enumerate(ss):
        script.setdefault(s + F, []).append(("commit", commits[k]))
        if k + 1 < len(ss):
            script.setdefault(commits[k] + 1, []).append(("update", ss[k + 1]))
    script.setdefault(commits[1] + 2, []).append(("reset", ss[2]))     # the reset with the third update
    learner = await case(bench, test, "four updates, resets with the first and third", blob_of(t), records, frames,
                         script)
    # blocks [0], [1], [1, 2] and [3]: six windows a label a block, and at count_bits 3 the third update's two
    # blocks reach the most, 7, and the rest of block 2 is FULL
    assert updates_counts(learner) == [(6, 6), (6, 6), (7, 7), (6, 6)], updates_counts(learner)
    assert [r["made"] for r in learner.resets] == [ss[0] + 1, ss[2] + 1], learner.resets


# ------------------------------------------------------------------ FULL

@cocotb.test()
async def full_lifted(dut):
    test = "full_lifted"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 40 + CH)
    t = 3
    records = [3 + 6 * i for i in range(9)]             # 3 .. 51: each label's eighth window FULL at count_bits 3
    u, c = 60, 60 + F + 2
    frames = with_probes(noise(rng, c), [c], t)
    # the reset at 50: its edge takes frame 50 and judges label 0 of 51 against the cleared count
    script = {2: [("reset", 50)], 3: [("update", u)], u + F: [("commit", c)]}
    learner = await case(bench, test, "FULL, then lifted at the reset's edge", blob_of(t), records, frames, script)
    got = learner.counters()
    assert got["lrn_skip_full"] == 2 and updates_counts(learner) == [(1, 1)], (got, updates_counts(learner))
    assert (51, 51, 0, "taken") in learner.log, "label 0 of 51 is not judged taken at 51"


# ------------------------------------------------------------------ taken, whatever runs

def pooled_blob(t):
    """The matched filter but for a pool of 2: a shape an update refuses (SWAP_SHAPE) and a reset does not."""
    rows = [dict((c, [1] * t) for c in range(CH))]
    return weights.pack(PROFILE, rows, (1,), lh.PASS, 2, 0)


@cocotb.test()
async def taken_while_running(dut):
    test = "taken_while_running"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 50 + CH)
    t = 3
    c1, c2 = 40, 70
    frames = with_probes(noise(rng, c2), [c1, c2], t)
    # named while the update at 20 runs (22, it finishes at 36), and while the commit at 40 is scheduled (39)
    script = {1: [("update", 20)], 22: [("reset", 25)], 20 + F: [("commit", c1)], 39: [("reset", 45)],
              c1 + 1: [("update", 60)], 60 + F: [("commit", c2)]}
    learner = await case(bench, test, "while an update runs, and while a commit is scheduled", blob_of(t),
                         [3, 9, 15, 27, 33, 51], frames, script)
    assert [r["r"] for r in learner.resets] == [25, 45], learner.resets
    frames = noise(rng, 30)
    learner = await case(bench, test, "under a shape that is not the matched filter", pooled_blob(t), [6, 12],
                         frames, {2: [("reset", 10)], 3: [("update", 20)]})
    assert len(learner.resets) == 1, learner.resets


# ------------------------------------------------------------------ the refusals

@cocotb.test()
async def refusals_of_a_reset(dut):
    test = "refusals_of_a_reset"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 60 + CH)
    t = 3
    # The design's own first: CORE_STOPPED, a reset named before the core runs; then CORE_STOPPED before
    # RESET_PENDING, from a reset written into the design as named (the model has no stopped core)
    await bench.reset()
    for label, written in (("stopped", False), ("stopped, and a reset named", True)):
        if written:
            dut.u_learn.rs_named.value, dut.u_learn.rs_r.value = 1, 7
        await host.write_many(dut, lh.op_writes("reset", 5))
        lrn, core = await lh.read(dut, "lrn_refusal"), await lh.read(dut, "refusal")
        assert (lrn, core) == (lh.code("CORE_STOPPED"), 0), "%s: lrn_refusal %d, refusal %d" % (label, lrn, core)
        await host.write_many(dut, [(lh.offset("lrn_refusal"), 0)])
    frames = noise(rng, 60)
    script = {
        2: [("reset", 20)],
        3: [("reset", 30)],          # RESET_PENDING
        5: [("reset", 1)],           # RESET_PENDING before SWAP_INDEX
        21: [("reset", 25)],         # "with": at the edge that takes frame 20, where 20 is made: taken
        27: [("reset", 10)],         # SWAP_INDEX: well below the next index
        28: [("reset", 27)],         # SWAP_INDEX: exactly one below
        30: [("reset", 29)],         # "with": at the edge that takes frame 29: SWAP_INDEX
        31: [("reset", 31)],         # "last": the last clock at which the next index is 31: taken
        40: [("reset", 40)],         # taken
    }
    placement = {(21, 0): "with", (30, 0): "with", (31, 0): "last"}
    raws = {45: [([(lh.offset("lrn_reset_at") + 1, 3)], "REGISTER_ACCESS", 1, None)]}
    learner = await case(bench, test, "pending, index, and their edges", blob_of(t), [6, 18], frames, script,
                         placement=placement, raws=raws)
    assert [r["r"] for r in learner.resets] == [20, 25, 31, 40], learner.resets


@cocotb.test()
async def rows_of_a_reset(dut):
    test = "rows_of_a_reset"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 70 + CH)
    far = (1 << 32) + 5

    async def named_far(d):
        lo, hi = await lh.read(d, "lrn_reset_at", 0), await lh.read(d, "lrn_reset_at", 1)
        st = await lh.status(d)
        assert (lo, hi, st["reset_named"]) == (far & lh.WORD_MASK, far >> lh.WORD_BITS, 1), (lo, hi, st)

    # named at 1 and never made: the stream ends first, and the end's check holds the row and the bit named
    await case(bench, test, "a far reset, never made", blob_of(3), [6], noise(rng, 10), {1: [("reset", far)]},
               probes={5: named_far})

    async def named_20(d):
        lo, st = await lh.read(d, "lrn_reset_at", 0), await lh.status(d)
        assert (lo, st["reset_named"]) == (20, 1), (lo, st)

    async def made(d):
        lo, hi, st = await lh.read(d, "lrn_reset_at", 0), await lh.read(d, "lrn_reset_at", 1), await lh.status(d)
        assert (lo, hi, st["reset_named"]) == (0, 0, 0), (lo, hi, st)

    frames = noise(rng, 30)
    # read at next index 20 (named: frame 20 not yet taken) and at 21 (made in the step that took it); and a
    # reset named at the stream's length, after its last frame, never made
    await case(bench, test, "read while named, after made, and one named at the end", blob_of(3), [6, 18], frames,
               {2: [("reset", 20)], 30: [("reset", 30)]}, probes={20: named_20, 21: made})


# ------------------------------------------------------------------ VRTLE2's two cases (part 4)

@cocotb.test()
async def a_second_reset_at_the_pending_index(dut):
    test = "a_second_reset_at_the_pending_index"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 80 + CH)
    t = 3
    records = [3 + 6 * i for i in range(9)]             # 3 .. 51
    u, c = 56, 56 + F + 2
    frames = with_probes(noise(rng, c), [c], t)
    # the reset at 30 is pending while the next index is 30 and frame 30 is not yet taken (rs_eq && !take): a
    # second reset named there is refused, RESET_PENDING, early in that index's slot and at its last clock
    script = {2: [("reset", 30)], 3: [("update", u)], 30: [("reset", 40)], u + F: [("commit", c)]}
    for label, placement in (("the second reset early at the pending index", None),
                             ("the second reset at the pending index's last clock", {(30, 0): "last"})):
        learner = await case(bench, test, label, blob_of(t), records, frames, script, placement=placement)
        assert [(r["r"], r["made"]) for r in learner.resets] == [(30, 31)], learner.resets
        assert updates_counts(learner) == [(4, 4)], updates_counts(learner)


class LastTap:
    """Watches the learner by name at each falling edge, and keeps, at the one before each edge where rs_named
    falls (a reset made), what the copy was doing there: eng, cp_wait and cp_k."""

    def __init__(self, dut):
        self.dut, self.on, self.seen = dut, True, []
        self.task = cocotb.start_soon(self._watch())

    async def _watch(self):
        lrn = self.dut.u_learn
        before = None
        while self.on:
            await FallingEdge(self.dut.clk)
            named = str(lrn.rs_named.value) == "1"
            eng, k = lrn.eng.value, lrn.cp_k.value
            now = (named, eng.to_unsigned() if eng.is_resolvable else str(eng), str(lrn.cp_wait.value) == "1",
                   k.to_unsigned() if k.is_resolvable else str(k))
            if before is not None and before[0] and not named:
                self.seen.append(before[1:])
            before = now

    def stop(self):
        self.on = False


class ResetEdges:
    """Watches the learner by name at each falling edge (part 6). For each reset made, it keeps two samples of the
    copy's and the add's registers: the one before the reset's edge E_r, which is what E_r read, and the one after.
    A reset is seen by rc_on, up the clock after its edge, so resets made back to back are seen each, where rs_named
    stays up between them. `clocks` holds, for each, the count of falling edges at its after-sample, so the clocks
    between two resets' edges are a difference of two of them."""

    FIELDS = ("eng", "cp_wait", "cp_k", "acc_on", "acc_k", "acc_n")

    def __init__(self, dut):
        self.dut, self.on, self.seen, self.clocks, self.count = dut, True, [], [], 0
        self.task = cocotb.start_soon(self._watch())

    def _sample(self):
        lrn, out = self.dut.u_learn, {}
        for name in self.FIELDS:
            s = str(getattr(lrn, name).value)
            out[name] = int(s, 2) if set(s) <= {"0", "1"} else s
        return out

    async def _watch(self):
        before = None
        while self.on:
            await FallingEdge(self.dut.clk)
            self.count += 1
            now = self._sample()
            if str(self.dut.u_learn.rc_on.value) == "1" and before is not None:
                self.seen.append((before, now))
                self.clocks.append(self.count)
            before = now

    def stop(self):
        self.on = False

    def at(self, which, *names):
        """The named fields of each reset's sample before ("before") or after ("after") its edge, as tuples."""
        k = 0 if which == "before" else 1
        return [tuple(pair[k][n] for n in names) for pair in self.seen]


@cocotb.test()
async def reset_at_the_copys_last_tap(dut):
    test = "reset_at_the_copys_last_tap"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 90 + CH)
    t = TAPS
    # At a frame a clock (docs/rtl/learn.md, section 2.3): the update at 24 is made at the edge after which the
    # next index is 24, cp_wait holds one clock, and the copy reads tap k at the edge that takes frame 25 + k, so
    # its last tap, T - 1, at the edge that takes frame 30, where the reset at 30 is made. The clear that follows
    # the copy must end there. The second update's copy then reads the sums, and the third update's set shows
    # whether that copy cleared the live sums behind it. Each commit LATE frames after its update.
    c1 = 24 + LATE
    u2 = c1 + 30
    c2 = u2 + LATE
    u3 = c2 + 6
    c3 = u3 + LATE
    frames = with_probes(noise(rng, c3), [c1, c2, c3], t)
    script = {1: [("update", 24)], 2: [("reset", 30)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
              c2 - 2: [("commit", c2)], c2 + 1: [("update", u3)], c3 - 2: [("commit", c3)]}
    watch = LastTap(dut)
    learner = await case(bench, test, "the reset at the copy's last tap", blob_of(t), [6, 18, 42, 54, 666, 678],
                         frames, script, spacing=1)
    watch.stop()
    # windows 42 to 60 are the second update's and, with no reset after the first, the third's
    assert updates_counts(learner) == [(2, 2), (2, 2), (4, 4)], updates_counts(learner)
    assert [(r["r"], r["made"]) for r in learner.resets] == [(30, 31)], learner.resets
    # the alignment, read from the design, after the records are held: at the edge where the reset is made, the
    # copy reads its last tap
    want = [(E_COPY, False, t - 1)]
    assert watch.seen == want, "at the edge where the reset is made, the design's (eng, cp_wait, cp_k) were %r, " \
                               "not %r: the copy was not reading its last tap there" % (watch.seen, want)


# ------------------------------------------------------------------ the clear a clock late (part 5)

@cocotb.test()
async def a_window_at_the_resets_edge(dut):
    test = "a_window_at_the_resets_edge"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 100 + CH)
    t = TAPS
    u = 60
    c = u + LATE
    frames = with_probes(noise(rng, c), [c], t)
    # At a frame a clock and with no update running, the reset at 29 is made at the edge that takes frame 29, E_r.
    # Label 1 of 18, judged at 24, writes its last tap at E_r; label 0 of 30 is judged at E_r, and its tap 0 is
    # added at E_r + 1, the edge the sums are cleared at, onto 0. The commit LATE frames after the update.
    script = {2: [("reset", 29)], 3: [("update", u)], c - 2: [("commit", c)]}
    edges = ResetEdges(dut)
    learner = await case(bench, test, "a window judged at the reset's edge", blob_of(t), [6, 18, 30, 42], frames,
                         script, spacing=1)
    edges.stop()
    assert updates_counts(learner) == [(2, 2)], updates_counts(learner)
    assert [(r["r"], r["made"]) for r in learner.resets] == [(29, 30)], learner.resets
    assert (30, 30, 0, "taken") in learner.log, "label 0 of 30 is not judged taken at the reset's step"
    # and in the design (part 6): just after E_r an add has begun, at tap 0, of a window judged at next index 30
    want = [(1, 0, 30)]
    have = edges.at("after", "acc_on", "acc_k", "acc_n")
    assert have == want, "just after the reset's edge the design's (acc_on, acc_k, acc_n) were %r, not %r: no " \
                         "window judged at that edge" % (have, want)


@cocotb.test()
async def two_resets_back_to_back(dut):
    test = "two_resets_back_to_back"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 110 + CH)
    t = TAPS
    c1 = 28 + LATE
    u2 = c1 + 30
    c2 = u2 + LATE
    frames = with_probes(noise(rng, c2), [c1, c2], t)
    # Re-timed in part 6 (VRTLE4), and as the design runs it (the lead's ruling, 2026-11-30 after 16:33). The update at
    # 28 is made at the edge after which the next index is 28, and its copy reads a tap a clock from two clocks after.
    # At a frame a clock the "with" reset's lower word is written in index 30's slot, clocks with no frame, and the
    # copy reads on through them: so at the edge that takes frame 30, where the reset at 30 is made, it reads tap 3,
    # mid-copy. The "with" write lands at that edge, and the host's check of its refusals follows it, more clocks with
    # no frame, in which the copy reads its last taps and ends: so the reset at 31 is made after the copy, the engine
    # in E_PEAK. learn_small's copy of 6 taps cannot hold a "with" reset mid-copy right after another (rtle.md,
    # section 17); two resets inside one copy are held on the chain (bench_rtle_chain.py, two_resets_in_one_copy).
    # No window is judged between 24 and 54. The clocks between the two resets' edges are logged, RESET-GAP.
    script = {1: [("update", 28)], 2: [("reset", 30)], 31: [("reset", 31)], c1 - 2: [("commit", c1)],
              c1 + 1: [("update", u2)], c2 - 2: [("commit", c2)]}
    edges = ResetEdges(dut)
    learner = await case(bench, test, "resets at r and r + 1, the first mid-copy, the second after it", blob_of(t),
                         [6, 18, 54, 66], frames, script, spacing=1, placement={(31, 0): "with"})
    edges.stop()
    assert updates_counts(learner) == [(2, 2), (2, 2)], updates_counts(learner)
    assert [(r["r"], r["made"]) for r in learner.resets] == [(30, 31), (31, 32)], learner.resets
    want = [(E_COPY, 0, 3), (E_PEAK, 0, 6)]
    have = edges.at("before", "eng", "cp_wait", "cp_k")
    assert have == want, "at the two resets' edges the design's (eng, cp_wait, cp_k) were %r, not %r: the first not " \
                         "mid-copy at tap 3, or the second not after the copy" % (have, want)
    assert len(edges.clocks) == 2, edges.clocks
    cocotb.log.info("RESET-GAP %s: %d clocks from the edge that takes frame 30 to the edge that takes frame 31" % (
        PROFILE, edges.clocks[1] - edges.clocks[0]))


@cocotb.test()
async def an_add_judged_after_the_make(dut):
    test = "an_add_judged_after_the_make"
    bench = lh.Small(dut, PROFILE)
    rng = random.Random(SEED + 120 + CH)
    t = TAPS
    c1 = 24 + LATE
    u2 = c1 + 30
    c2 = u2 + LATE
    frames = with_probes(noise(rng, c2), [c1, c2], t)
    # Part 6 (VRTLE4). The update at 24 is made at its own index, and its copy reads tap k at the edge that takes
    # frame 25 + k. Label 0 of 25 is judged at next index 25, which is upd_u + 1: not the update's. Its add writes
    # tap k at the edge that takes frame 25 + k, the edge the copy reads that tap. The reset at 27 is made where
    # both are at tap 2, the add in progress: it is cancelled, and none of its taps reaches the new sums.
    script = {1: [("update", 24)], 2: [("reset", 27)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
              c2 - 2: [("commit", c2)]}
    edges = ResetEdges(dut)
    learner = await case(bench, test, "an add of a window judged at u + 1, at the reset", blob_of(t),
                         [6, 25, 54, 66], frames, script, spacing=1)
    edges.stop()
    assert updates_counts(learner) == [(1, 1), (2, 3)], updates_counts(learner)
    assert [(r["r"], r["made"]) for r in learner.resets] == [(27, 28)], learner.resets
    want = [(E_COPY, 0, 2, 1, 2, 25)]
    have = edges.at("before", "eng", "cp_wait", "cp_k", "acc_on", "acc_k", "acc_n")
    assert have == want, "at the reset's edge the design's (eng, cp_wait, cp_k, acc_on, acc_k, acc_n) were %r, " \
                         "not %r" % (have, want)
