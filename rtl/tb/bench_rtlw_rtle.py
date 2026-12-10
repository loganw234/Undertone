"""RTL-E's same-edge placements of the make, the reset and the add, run again at orders 1 and 2 on learn_small (parcel
RTL-W, round 10; docs/rtl/rtlw.md, section 4).

learn_small builds the learner at the definition's order_max, 2, so the lag sums and the whitening sit beside v1.0's
sums there. The lag sums' snapshot is taken at the copy's first read, from the learner's own registers, and the
reset's clear of them is `rc_on`'s (rtlw.md, section 4, a DECISION against the design's item 2): these runs are what
hold that rule. Each is one of bench_rtle_learn.py's at a frame a clock, its stream, its records and its asserted
alignment read from the design as RTL-E wrote them, with the order written at next index 0, and each commit LATE
frames after its update: at a frame a clock a whitened update finishes in clocks, not in F frames, and it takes
more clocks than v1.0's (rtlw.md, section 8). After the copy the engine is in E_W or E_BEGIN, not E_PEAK, at
order 1 or 2.

Every run is held whole through `learn_host.small_case` against `model.learner.Learner` (order_max 2) at this
build's bounds, 6 taps at most, count_bits 3 and an update time of 16 frames, and the reset's rows at its end, as
bench_rtle_learn.py's are. Each update named is made at the order of its run: a law the model refuses would hide the
lag sums behind WHITEN_LAW, so each stream is one the model makes the law on (`made_at`).

  a_frame_a_clock             RTL-E's (i), (ii) and (iii): the update's last window kept; the clear, the copy's read
                              and an add meeting at every tap; a trailing add cancelled
  no_update_beside_it         a reset with no update running and a window being added: the add cancelled
  reset_at_the_copys_last_tap the reset made at the edge where the copy reads its last tap, asserted from the design
  a_window_at_the_resets_edge an add writing its last tap at the reset's edge, and a window judged there
  two_resets_back_to_back     resets at r and r + 1, the first mid-copy at tap 3, the second after the copy
  an_add_judged_after_the_make  a reset mid-copy while the add of a window judged at u + 1 is in progress
  a_label_0_window_at_the_make  round 10's own: label 0 of u, the update's, being added at the copy's first read,
                              where the lag sums' snapshot is taken (asserted from the design, AT-SNAP logged); and
                              with the reset at u made while that add runs, the window kept for the copy and
                              none of it in the lag sums after the clear

WHAT IT CANNOT SEE: the placements are RTL-E's, and the same-edge rules of the lag sums are held on them alone
(rtlw.md's limits); the truth port is the bench's; a register check is an assertion.
"""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C

import learn_host as lh

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
CH = PROF["channels"]
SMAX = PROF["sample_max"]
TAPS = 6            # learn_small's most taps
F = 16              # its update time
NB = 3              # its count_bits
LATE = 2000         # frames from an update to its commit at a frame a clock (the module's docstring)
SEED = 2026121020
ORDERS = (1, 2)
E_COPY = 1          # rtl/learn/learn.sv's engine states: E_COPY (3'd1), E_BEGIN (3'd3) and E_W (3'd7)
E_BEGIN = 3
E_W = 7


def noise(rng, n):
    return [tuple(rng.randint(-SMAX, SMAX) for _ in range(CH)) for _ in range(n)]


def blob_of(taps):
    return lh.start_blob(PROFILE, taps)


def probe(t):
    """T frames of zeros, then an impulse a channel each followed by T zeros (bench_rtle_learn.py's)."""
    return lh.zeros(PROFILE, t) + lh.impulses(PROFILE, t)


def with_probes(frames, at, t):
    """The frames with a probe put in from each index of `at` on (bench_rtle_learn.py's)."""
    out = list(frames)
    for c in at:
        p = probe(t)
        need = c + len(p)
        if len(out) < need:
            out += lh.zeros(PROFILE, need - len(out))
        out[c:c + len(p)] = p
    return out


def ordered(script, p):
    """The script with the order p written at next index 0, before anything else."""
    out = dict((i, list(ops)) for i, ops in script.items())
    out[0] = [("order", p)] + out.get(0, [])
    return out


def updates_counts(learner):
    return [u["counts"] for u in learner.updates]


def made_at(learner, p):
    return [(u["order"], u["name"]) for u in learner.updates] == [(p, None)] * len(learner.updates)


async def reset_rows(dut, learner, label):
    """lrn_reset_at and lrn_status.reset_named, read now, against the model's (bench_rtle_learn.py's)."""
    lo, hi = await lh.read(dut, "lrn_reset_at", 0), await lh.read(dut, "lrn_reset_at", 1)
    st = await lh.status(dut)
    want_r = 0 if learner.reset_at is None else learner.reset_at
    want_named = learner.reset_status()["reset_named"]
    have = (lo | (hi << lh.WORD_BITS), st["reset_named"])
    assert have == (want_r, want_named), "%s: lrn_reset_at and reset_named %r, the model's %r" % (
        label, have, (want_r, want_named))


# ------------------------------------------------------------------ the streams, each a plain function

def streams_a_frame_a_clock():
    rng = random.Random(SEED + 10 + CH)
    t = TAPS
    c1, u2 = 24 + LATE, 24 + LATE + 30
    c2 = u2 + LATE
    frames = with_probes(noise(rng, c2), [c1, c2], t)
    frames2 = with_probes(noise(rng, c2), [c1, c2], t)
    def with_tail(u, r):
        return {1: [("update", u)], 2: [("reset", r)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
                c2 - 2: [("commit", c2)]}

    return [
        ("(i) the update's last window kept", [6, 18, 30, 42], frames, with_tail(24, 24), {}, [(2, 2), (2, 2)]),
        ("(ii) the clear, the copy and an add meet", [6, 18, 31], frames2, with_tail(30, 30), {"with_push": {31: 31}},
         [(2, 2), (1, 1)]),
        ("(iii) a trailing add cancelled", [6, 18, 30, 42], frames, with_tail(24, 30), {}, [(2, 2), (1, 2)]),
    ]


def stream_no_update_beside_it():
    # the seed is 1,000 past the pattern of the others: at SEED + 20 + CH, under s24x3, the model refuses the law of
    # order 2 on this run's one window, WHITEN_LAW (the module's docstring, `made_at`)
    rng = random.Random(SEED + 1020 + CH)
    c = 40 + LATE
    frames = with_probes(noise(rng, c), [c], TAPS)
    return [6, 18, 30], frames, {2: [("reset", 25)], 3: [("update", 40)], c - 2: [("commit", c)]}


def stream_reset_at_the_copys_last_tap():
    rng = random.Random(SEED + 90 + CH)
    c1 = 24 + LATE
    u2 = c1 + 30
    c2 = u2 + LATE
    u3 = c2 + 6
    c3 = u3 + LATE
    frames = with_probes(noise(rng, c3), [c1, c2, c3], TAPS)
    script = {1: [("update", 24)], 2: [("reset", 30)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
              c2 - 2: [("commit", c2)], c2 + 1: [("update", u3)], c3 - 2: [("commit", c3)]}
    return [6, 18, 42, 54, u2 + 12, u2 + 24], frames, script


def stream_a_window_at_the_resets_edge():
    rng = random.Random(SEED + 100 + CH)
    u = 60
    c = u + LATE
    frames = with_probes(noise(rng, c), [c], TAPS)
    return [6, 18, 30, 42], frames, {2: [("reset", 29)], 3: [("update", u)], c - 2: [("commit", c)]}


def stream_two_resets_back_to_back():
    rng = random.Random(SEED + 110 + CH)
    c1 = 28 + LATE
    u2 = c1 + 30
    c2 = u2 + LATE
    frames = with_probes(noise(rng, c2), [c1, c2], TAPS)
    script = {1: [("update", 28)], 2: [("reset", 30)], 31: [("reset", 31)], c1 - 2: [("commit", c1)],
              c1 + 1: [("update", u2)], c2 - 2: [("commit", c2)]}
    return [6, 18, 54, 66], frames, script


def stream_an_add_judged_after_the_make():
    rng = random.Random(SEED + 120 + CH)
    c1 = 24 + LATE
    u2 = c1 + 30
    c2 = u2 + LATE
    frames = with_probes(noise(rng, c2), [c1, c2], TAPS)
    script = {1: [("update", 24)], 2: [("reset", 27)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)],
              c2 - 2: [("commit", c2)]}
    return [6, 25, 54, 66], frames, script


def stream_a_label_0_window_at_the_make(reset):
    """Round 10's own placement (rtlw.md, section 4). Records 6 and 24: label 0 of 24 (frames 18 to 23) is judged at
    next index 24 = u, and the update at 24 is made there, so that window is the update's, and its add is in
    progress at the copy's first read, where the lag sums' snapshot is taken: it must be in the snapshot whole, as
    it is in v1.0's copy. With `reset`, the reset at 24 is made at the edge that takes frame 24, while that add
    runs: the window is the update's and is kept for its copy, and none of its products may reach the lag sums
    after the clear. The second update, at u2, is then of labels 0 of 42 and 54 alone (counts (2, 3)); without the
    reset, of all four records' windows (counts (4, 4))."""
    rng = random.Random(SEED + 130 + CH)
    c1 = 24 + LATE
    u2 = c1 + 30
    c2 = u2 + LATE
    frames = with_probes(noise(rng, c2), [c1, c2], TAPS)
    script = {1: [("update", 24)], c1 - 2: [("commit", c1)], c1 + 1: [("update", u2)], c2 - 2: [("commit", c2)]}
    if reset:
        script[2] = [("reset", 24)]
    return [6, 24, 42, 54], frames, script


def model_of(records, frames, script):
    return lh.model_run(blob_of(TAPS), records, frames, script, F, NB)


# ------------------------------------------------------------------ the monitors (bench_rtle_learn.py's)

class LastTap:
    """At the falling edge before each edge where rs_named falls (a reset made): the design's eng, cp_wait, cp_k."""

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
    """For each reset made, the copy's and the add's registers just before its edge and just after."""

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
        k = 0 if which == "before" else 1
        return [tuple(pair[k][n] for n in names) for pair in self.seen]


class AtSnap:
    """At each of the copy's first reads (learn's snap_w), the add's registers just before that edge: acc_on,
    acc_lab, acc_k and acc_n."""

    FIELDS = ("acc_on", "acc_lab", "acc_k", "acc_n")

    def __init__(self, dut):
        self.dut, self.on, self.seen = dut, True, []
        self.task = cocotb.start_soon(self._watch())

    async def _watch(self):
        lrn = self.dut.u_learn
        while self.on:
            await FallingEdge(self.dut.clk)
            if str(lrn.snap_w.value) == "1":
                out = []
                for name in self.FIELDS:
                    s = str(getattr(lrn, name).value)
                    out.append(int(s, 2) if set(s) <= {"0", "1"} else s)
                self.seen.append(tuple(out))

    def stop(self):
        self.on = False


async def case(dut, test, label, records, frames, script, p, **kw):
    """One whole run at order p held to the model, then the reset's rows at its end. The model's updates are each
    made at order p, or the run says nothing of the lag sums."""
    s = ordered(script, p)
    model = model_of(records, frames, s)
    assert made_at(model[0], p), "%s at order %d: the model's updates are %r" % (
        label, p, [(u["order"], u["name"]) for u in model[0].updates])
    bench = lh.Small(dut, PROFILE)
    label = "%s, at order %d" % (label, p)
    learner = await lh.small_case(bench, test, label, blob_of(TAPS), records, frames, s, update_frames=F,
                                  count_bits=NB, spacing=1, model=model, **kw)
    await reset_rows(dut, learner, label + ", at the end")
    return learner


# ------------------------------------------------------------------ the placements, at orders 1 and 2

@cocotb.test()
async def a_frame_a_clock(dut):
    for p in ORDERS:
        for label, records, frames, script, kw, counts in streams_a_frame_a_clock():
            learner = await case(dut, "a_frame_a_clock", label, records, frames, script, p, **kw)
            assert updates_counts(learner) == counts, (label, updates_counts(learner))


@cocotb.test()
async def no_update_beside_it(dut):
    records, frames, script = stream_no_update_beside_it()
    for p in ORDERS:
        learner = await case(dut, "no_update_beside_it", "a reset with no update, an add cancelled", records, frames,
                             script, p)
        assert updates_counts(learner) == [(1, 1)], updates_counts(learner)


@cocotb.test()
async def reset_at_the_copys_last_tap(dut):
    records, frames, script = stream_reset_at_the_copys_last_tap()
    for p in ORDERS:
        watch = LastTap(dut)
        learner = await case(dut, "reset_at_the_copys_last_tap", "the reset at the copy's last tap", records, frames,
                             script, p)
        watch.stop()
        assert updates_counts(learner) == [(2, 2), (2, 2), (4, 4)], updates_counts(learner)
        assert [(r["r"], r["made"]) for r in learner.resets] == [(30, 31)], learner.resets
        want = [(E_COPY, False, TAPS - 1)]
        assert watch.seen == want, "at order %d, at the edge where the reset is made, the design's (eng, cp_wait, " \
                                   "cp_k) were %r, not %r" % (p, watch.seen, want)


@cocotb.test()
async def a_window_at_the_resets_edge(dut):
    records, frames, script = stream_a_window_at_the_resets_edge()
    for p in ORDERS:
        edges = ResetEdges(dut)
        learner = await case(dut, "a_window_at_the_resets_edge", "a window judged at the reset's edge", records,
                             frames, script, p)
        edges.stop()
        assert updates_counts(learner) == [(2, 2)], updates_counts(learner)
        assert [(r["r"], r["made"]) for r in learner.resets] == [(29, 30)], learner.resets
        assert (30, 30, 0, "taken") in learner.log, "label 0 of 30 is not judged taken at the reset's step"
        have = edges.at("after", "acc_on", "acc_k", "acc_n")
        assert have == [(1, 0, 30)], "at order %d, just after the reset's edge (acc_on, acc_k, acc_n) were %r" % (p, have)


@cocotb.test()
async def two_resets_back_to_back(dut):
    records, frames, script = stream_two_resets_back_to_back()
    for p in ORDERS:
        edges = ResetEdges(dut)
        learner = await case(dut, "two_resets_back_to_back", "resets at r and r + 1, the first mid-copy", records,
                             frames, script, p, placement={(31, 0): "with"})
        edges.stop()
        assert updates_counts(learner) == [(2, 2), (2, 2)], updates_counts(learner)
        assert [(r["r"], r["made"]) for r in learner.resets] == [(30, 31), (31, 32)], learner.resets
        # after the copy, at order 1 or 2, the engine is in E_W (the solve or pass A) or E_BEGIN where v1.0's is in
        # E_PEAK: which of the two is the pass's length in clocks, logged, not asserted
        have = edges.at("before", "eng", "cp_wait", "cp_k")
        assert len(have) == 2 and have[0] == (E_COPY, 0, 3) and have[1][0] in (E_W, E_BEGIN) and \
            have[1][1:] == (0, TAPS), "at order %d, at the two resets' edges (eng, cp_wait, cp_k) were %r: the first " \
                                      "not mid-copy at tap 3, or the second not after the copy" % (p, have)
        cocotb.log.info("RESET-GAP %s order %d: %d clocks between the two resets' edges, the engine %d at the second" % (
            PROFILE, p, edges.clocks[1] - edges.clocks[0], have[1][0]))


@cocotb.test()
async def an_add_judged_after_the_make(dut):
    records, frames, script = stream_an_add_judged_after_the_make()
    for p in ORDERS:
        edges = ResetEdges(dut)
        learner = await case(dut, "an_add_judged_after_the_make", "an add of a window judged at u + 1, at the reset",
                             records, frames, script, p)
        edges.stop()
        assert updates_counts(learner) == [(1, 1), (2, 3)], updates_counts(learner)
        assert [(r["r"], r["made"]) for r in learner.resets] == [(27, 28)], learner.resets
        want = [(E_COPY, 0, 2, 1, 2, 25)]
        have = edges.at("before", "eng", "cp_wait", "cp_k", "acc_on", "acc_k", "acc_n")
        assert have == want, "at order %d, at the reset's edge (eng, cp_wait, cp_k, acc_on, acc_k, acc_n) were %r" % (
            p, have)


@cocotb.test()
async def a_label_0_window_at_the_make(dut):
    for reset in (False, True):
        records, frames, script = stream_a_label_0_window_at_the_make(reset)
        label = "label 0 of 24 being added at the copy's first read" + (", the reset at 24 beside it" if reset else "")
        for p in ORDERS:
            snaps = AtSnap(dut)
            learner = await case(dut, "a_label_0_window_at_the_make", label, records, frames, script, p)
            snaps.stop()
            assert (24, 24, 0, "taken") in learner.log, "label 0 of 24 is not judged taken at 24"
            assert updates_counts(learner) == [(2, 1), (2, 3) if reset else (4, 4)], updates_counts(learner)
            assert [(r["r"], r["made"]) for r in learner.resets] == ([(24, 25)] if reset else []), learner.resets
            # in the design: at the first update's snapshot the add of the window judged at 24 is in progress,
            # past its tap 0 and before its last
            first = snaps.seen[0] if snaps.seen else None
            assert first is not None and first[:2] == (1, 0) and first[3] == 24 and 0 < first[2] < TAPS, \
                "at order %d, at the copy's first read (acc_on, acc_lab, acc_k, acc_n) were %r: label 0 of 24 not " \
                "being added there" % (p, first)
            cocotb.log.info("AT-SNAP %s order %d%s: %r" % (PROFILE, p, " with the reset" if reset else "", snaps.seen))
