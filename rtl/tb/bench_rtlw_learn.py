"""The learner that whitens beside a small core (rtl/learn/learn_rtlw.sv, learn_small_w), held to model/learner.py
with its order word for word (parcel RTL-W, round 10; docs/rtl/rtlw.md).

learn_small_w is learn_small with the learner at 6 taps, count_bits 32, an update time of 3 frames and order_max 2:
the bounds LRN-W's vectors were made at (vectors/lrn-w/cases.json), so their frames, truth and scripts are driven
as written under their own profile, and the whitening's registers are their real widths at N = 32. Each run is
held whole through `learn_host.small_case`: every score record against the model's (`harness.hold`), each host
operation's two refusal registers against the model's outcome, and the eight counts and `lrn_status` at the end.
The model is `model.learner.Learner(..., order_max=2)` run by `model.run`'s own loop. Each test's stream is made
by a plain function (`stream_*`), so that the model's side of every test can be run without a simulator.

THE FRAME RATE. A whitened update is not made inside 3 frames at the chain's rate on 6 taps. So a frame comes
every FAST = 20 clocks a channel, the chain's rate, except from u - 1 to u + F + 1 of each update the script
names, where it comes every SLOW = 1500 clocks (`spacing_for`): a stated limit of rtlw.md. The update inside F at
the chain's rate is bench_rtlw_chain.py's, at 128 taps. Each stretch the engine is out of E_IDLE is logged,
LEARN-CLOCKS, read from the design, for the record only.

  the_order_rows           lrn_order written 3 and 0xFFFFFFFF (LEARN_ORDER, left as it was), 2, 1, 0 and 2;
                           read before and after, against the model's order_in_force; lrn_cap_order the build's
                           2; a write of the cap and one at a byte inside the row REGISTER_ACCESS (the design's);
                           a write while an update is named and one while it runs, each taken and the update
                           keeping the order of its naming; the learner's reset leaving the order
  w1_order_1_by_hand       LRN-W's W1 as written under s16x1 (its set by hand, a tie to the even);
                           under s24x3 its frames on three channels (x, 3x, -2x): one law, three weights
  w2_order_2_and_a_tie     LRN-W's W2 as written under s24x3 (three laws, three weights, a_2's tie);
                           under s16x1 its channel 0 alone (the tie, no weight)
  w3_the_refusals          LRN-W's W3 as written under s16x1, its order True dropped from both sides (the bus has
                           no form of it): LEARN_ORDER for 3 and 0xFFFFFFFF, WHITEN_LAW for no label-0 window,
                           singular and not positive definite at orders 1 and 2, QUANTISE_INPUT with a law
                           made, a reset between each; under s24x3 on (x, 3x, -2x)
  an_unmade_update_then_a_commit   EW's finding: after a made update committed, an update that makes no set
                           (WHITEN_LAW at orders 1 and 2, QUANTISE_INPUT at orders 1 and 0) leaves the shadow
                           holding the set before the last swap, and the commit after it makes that set active
                           again, not the last one made: the records after it held word for word, and the model
                           asserted to say so (`model_unmade`)
  the_triangles_edges      three laws 2^-25 inside an edge of the triangle, each rounding onto it, a tie to the even:
                           WHITEN_LAW by the triangle alone, one run for each of its three inequalities; the lag
                           sums worked by hand in `stream_triangle_edge` and asserted there; a commit after each
  w3b_three_taps           LRN-W's W3b: an update at order 2 on 3 taps LEARN_ORDER at its naming; at order 1 made
  w4_the_reset_and_the_latch   LRN-W's W4: the reset clears the lag sums; an order written between an update's
                           naming and its making is the next update's
  zero_divisors            the two zero divisors at order 2, each WHITEN_LAW: r'_0 = 0 (a label-0 window of
                           zeros) and Delta = 0 (a label-0 window (a, a, a, a)); under s24x3 also one channel's
                           frames all zero at orders 1 and 2; then a made update. The step the design refused at
                           is logged from the design, and what its divider would give at the zero divisor, held
                           against the triangle (model.whiten.stationary), is logged beside it
  order_0_after_order_2    an update at order 2 made and committed, then order 0 and an update with the lag sums
                           full: the model's set at order 0 is v1.0's (a Learner at order_max 0 on the stream)
  widths_are_the_models    learn_whiten's widths read back against model.whiten.law_widths at 128 taps, and
                           the RQ7 DECISION's closed forms under one channel

WHAT IT CANNOT SEE, each a stated limit of rtlw.md: the truth port is the bench's; the streams are the ones
named; the frame rate is the bench's (above); a register check is an assertion, and a mutant whose fault shows
only there names no kind of mismatch.
"""
import json
import os
import random

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C
from model import weights, whiten

import harness
import core_host as host
import learn_host as lh

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
CH = PROF["channels"]
SMAX = PROF["sample_max"]
TAPS = 6                    # learn_small_w's most taps
F = 3                       # its update time
NB = 32                     # its count_bits
ORDER_MAX = 2               # its order_max
FRAC = C.LEARN_LAW_FRAC_BITS
FAST = 20 * CH              # the chain's rate, clocks a frame
SLOW = 1500                 # clocks a frame around an update (the module's docstring)
S_CHK, S_TRI = 7, 10        # learn_whiten's solve steps (localparams S_CHK = 5'd7, S_TRI = 5'd10), for the log
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def vector(name):
    with open(os.path.join(ROOT, "vectors", "lrn-w", "cases.json"), encoding="utf-8") as f:
        return [c for c in json.load(f)["cases"] if c["name"] == name][0]


def script_of(case):
    """(the script as learn_host takes it, the outcomes the model must give, the operations dropped). An order
    that is not an int (the vector's True) has no register form, and is dropped from both sides."""
    script, dropped = {}, []
    for index, op, argument in case["script"]:
        if op == "order" and type(argument) is not int:
            dropped.append((index, op, argument))
            continue
        script.setdefault(index, []).append((op, argument))
    outcomes = [tuple(o) for o in case["outcomes"] if not (o[1] == "order" and type(o[2]) is not int)]
    return script, outcomes, dropped


def spacing_for(script):
    """FAST clocks a frame, but SLOW from u - 1 to u + F + 1 of each update the script names."""
    slow = set()
    for ops in script.values():
        for op, argument in ops:
            if op == "update" and type(argument) is int:
                slow.update(range(max(0, argument - 1), argument + F + 2))
    return lambda index: SLOW if index in slow else FAST


def zero_blob(taps):
    """The vectors' start set: every coefficient 0, head weight 1."""
    return lh.matched_blob(PROFILE, dict((c, [0] * taps) for c in range(CH)))


def counterpart(frames):
    """A vector's frames under the other profile: one channel's on three as (x, 3x, -2x), or channel 0 alone."""
    if CH == 3:
        return [(f[0], 3 * f[0], -2 * f[0]) for f in frames]
    return [(f[0],) for f in frames]


def noise(rng, n, scale=None):
    top = SMAX if scale is None else scale
    return [tuple(rng.randint(-top, top) for _ in range(CH)) for _ in range(n)]


def as_words(records):
    return [[r["index"], r["epoch"], r["flags"], r["score"]] for r in records]


def names(learner):
    return [(u["order"], u["name"]) for u in learner.updates]


def set_of(update):
    """An update's coefficients as [channel][tap], or None for an unmade one."""
    if update["blob"] is None:
        return None
    config = weights.unpack(update["blob"])
    return [list(config["filters"][0][c]) for c in range(CH)]


def model_of(s, order_max=ORDER_MAX, script=None):
    """The model's (learner, records, outcomes) for a stream."""
    return lh.model_run(s["blob"], s["records"], s["frames"], s["script"] if script is None else script, F, NB,
                        order_max=order_max)


# ------------------------------------------------------------------ the streams, each a plain function

def stream_vector(name):
    """A vector of LRN-W's: as written under its own profile, its frames' counterpart under the other. Its frames
    are followed by an impulse a channel, so every coefficient of a set committed is seen in a score. One more
    record, far past the end, is handed over so that an update is made at u itself (bench_learn.py's reason): no
    window is judged at it, and no figure of the vector moves."""
    case = vector(name)
    script, outcomes, dropped = script_of(case)
    taps = case["taps"]
    frames = [tuple(f) for f in case["frames"]]
    as_written = case["profile"] == PROFILE
    if not as_written:
        frames = counterpart(frames)
    end = frames + lh.impulses(PROFILE, taps)
    return {"taps": taps, "records": case["truth_indexes"] + [len(end) + 100], "frames": end, "script": script,
            "blob": zero_blob(taps), "case": case, "outcomes": outcomes, "dropped": dropped, "as_written": as_written}


def check_vector(s, model):
    """Where a vector is driven as written, the model run here is the vector's: its outcomes, its records, and
    each update's order, name and coefficients."""
    if not s["as_written"]:
        return
    case = s["case"]
    learner, records, outcomes = model
    assert [tuple(o) for o in outcomes] == s["outcomes"], "the model's outcomes %r, the vector's %r" % (outcomes, s["outcomes"])
    assert as_words(records[:len(case["scores"])]) == case["scores"], "the model's records are not the vector's"
    assert len(learner.updates) == len(case["updates"])
    for u, want in zip(learner.updates, case["updates"]):
        assert (u["order"], u["name"], set_of(u)) == (want["order"], want["name"], want["coefficients"]), \
            "an update of the model's is not the vector's: %r" % ((u["order"], u["name"], set_of(u)),)


def stream_order_rows():
    rng = random.Random(2026121001 + CH)
    taps = 4
    frames = noise(rng, 48, 50) + lh.zeros(PROFILE, taps) + lh.impulses(PROFILE, taps)
    script = {
        0: [("order", 3), ("order", -1), ("order", 2), ("order", 1), ("order", 0), ("order", 2)],
        2: [("update", 20)],            # named at order 2
        5: [("order", 1)],              # written while the update is named: the next update's
        21: [("order", 0)],             # written while it runs
        24: [("commit", 24)],
        26: [("reset", 27)],            # the learner's reset: the order is left
        30: [("order", 1)],
        32: [("update", 40)],           # named at order 1
        44: [("commit", 44)],
    }
    return {"taps": taps, "records": [6, 18, 30, 42], "frames": frames, "script": script,
            "blob": lh.start_blob(PROFILE, taps), "probes_at": (0, 1, 3, 6, 22, 25, 28, 31, 33, len(frames))}


def order_at(s, k):
    """The model's order in force before the operations of next index k."""
    part = dict((s_k, s_v) for s_k, s_v in s.items())
    part["frames"] = s["frames"][:k]
    return model_of(part, script=dict((i, ops) for i, ops in s["script"].items() if i < k))[0].order_in_force


A_CONST = 5


def stream_zero_divisors():
    rng = random.Random(2026121002 + CH)
    taps = 4
    z = lh.zeros(PROFILE, 1)[0]
    const = tuple([A_CONST] * CH)
    frames = []
    # A: r'_0 = 0 at order 2: record 8's label-0 window (frames 4..7) all zero, its label-1 window not
    frames += [z] * 8 + noise(rng, 4, 9) + [z] * 4                                  # 0..15
    # B: Delta = 0 at order 2: after a reset, record 24's label-0 window (20..23) is (a, a, a, a)
    frames += [z] * 4 + [const] * 4 + noise(rng, 4, 9) + [z] * 4                    # 16..31
    # C: a made update at order 2, after a reset, on noise
    frames += noise(rng, 32, 40)                                                    # 32..63
    records = [8, 24, 40, 52]
    script = {0: [("order", 2)], 2: [("update", 14)], 15: [("reset", 16)], 18: [("update", 30)],
              31: [("reset", 32)], 34: [("update", 58)], 62: [("commit", 62)]}
    want = [(2, "WHITEN_LAW"), (2, "WHITEN_LAW"), (2, None)]
    if CH == 3:
        # D: under three channels, channel 2's frames all zero, at order 1 and at order 2
        frames += [(f[0], f[1], 0) for f in noise(rng, 32, 40)]                     # 64..95
        records += [72, 84]
        script.update({63: [("reset", 64)], 66: [("order", 1), ("update", 78)], 82: [("order", 2), ("update", 90)]})
        want += [(1, "WHITEN_LAW"), (2, "WHITEN_LAW")]
    frames += lh.zeros(PROFILE, taps) + lh.impulses(PROFILE, taps)
    return {"taps": taps, "records": records, "frames": frames, "script": script,
            "blob": lh.start_blob(PROFILE, taps), "want": want}


def stream_order_0_after_order_2():
    """Small noise (|x| <= 3), so that the order-0 set's D is small and a change of one in it moves the set: at
    full scale M1's fault (each D one more at order 0) was lost in the quantisation, by the mutants' emulation in
    the model."""
    rng = random.Random(2026121003 + CH)
    taps = TAPS
    imp = lh.impulses(PROFILE, taps)
    u1, c1 = 56, 60
    frames = noise(rng, c1, 3) + lh.zeros(PROFILE, taps) + imp
    s = len(frames)
    u2 = s + 44
    c2 = u2 + F + 1
    frames = frames + noise(rng, c2 - s, 3) + lh.zeros(PROFILE, taps) + imp
    script = {0: [("order", 2)], 2: [("update", u1)], c1: [("commit", c1)], s + 1: [("order", 0)],
              s + 2: [("update", u2)], c2: [("commit", c2)]}
    return {"taps": taps, "records": [8, 22, 36, 50] + [s + 8, s + 22, s + 36], "frames": frames, "script": script,
            "blob": lh.start_blob(PROFILE, taps)}


def without_orders(script):
    return dict((i, [op for op in ops if op[0] != "order"]) for i, ops in script.items())


UNMADE = ((1, 1, "law"), (1, 2, "law"), (1, 1, "zero"), (0, 0, "zero"))


def stream_unmade_then_commit(p1, p2, kind):
    """An update at order p1 made on noise and committed (the start set S0 to the shadow, S1 active); a reset; an
    update at order p2 that makes no set; a commit. The shadow still holds S0, so the commit makes S0 active again,
    not S1 (EW's finding, 2026-12-10). kind "law": record j2's label-0 window is (1, -1, 1, -1), each channel's
    multiple of it, so WHITEN_LAW (r'_1 = -r'_0 at order 1, Delta = 0 at order 2). kind "zero": its label-0 and
    label-1 windows are one impulse, the same, so every D is 0: the law (0 at every lag) is made, and the set is
    QUANTISE_INPUT. Impulses after each commit show each set taken, coefficient by coefficient."""
    rng = random.Random(2026121005 + 10 * p1 + p2 + (0 if kind == "law" else 50) + CH)
    taps = 4
    mult = (1,) if CH == 1 else (1, 3, -2)
    imp = lh.impulses(PROFILE, taps)
    u1 = 16
    c1 = u1 + F + 3
    frames = noise(rng, 20, 50)
    frames += lh.zeros(PROFILE, c1 - len(frames)) + imp
    r = len(frames) + 1
    j2 = r + 8
    if kind == "law":
        label0 = [tuple(sign * m for m in mult) for sign in (1, -1, 1, -1)]
        label1 = noise(rng, taps, 50)
    else:
        label0 = [tuple(5 * m for m in mult)] + lh.zeros(PROFILE, taps - 1)
        label1 = list(label0)
    frames += noise(rng, j2 - taps - len(frames), 50) + label0 + label1
    u2 = j2 + taps + 4
    c2 = u2 + F + 2
    frames += lh.zeros(PROFILE, c2 - len(frames)) + imp
    script = {0: [("order", p1)], 5: [("update", u1)], c1: [("commit", c1)], c1 + 2: [("reset", r)],
              r + 2: [("order", p2), ("update", u2)], c2: [("commit", c2)]}
    want = [(p1, None), (p2, "WHITEN_LAW" if kind == "law" else "QUANTISE_INPUT")]
    return {"taps": taps, "records": [4, 12, j2, len(frames) + 100], "frames": frames, "script": script,
            "blob": lh.start_blob(PROFILE, taps), "want": want, "c2": c2,
            "label": "order %d made and committed, order %d %s, then a commit" % (p1, p2, want[1][1])}


EDGE_ODD = (8191, 8193, 8009, 8371)     # four odd squares summing to 2^28 - 4 (worked by hand, held in the stream)
EDGES = ((1, +1), (1, -1), (2, -1))


def stream_triangle_edge(p, sign):
    """A law whose exact value is 2^-25 inside the triangle's edge, so that its one rounding is a tie onto the edge
    and the rounded law is refused WHITEN_LAW by the triangle alone (the positive-definite check passes). Four
    label-0 windows from a_i = (o_i - 1) / 2, o_i = EDGE_ODD, with sum (2 a_i + 1)^2 = 2^28 - 4:
      p = 1, T = 2, windows (a, sign (a + 1)): R_0 = sum (2a^2 + 2a + 1) = 2^27, R_1 = sign sum a (a + 1) = sign (2^26 - 2),
             a_1 = 2 R_1 / R_0 = sign (1 - 2^-25), A_1 = sign 2^24 (the tie to the even): A_1 + A_2 < 2^F fails at
             sign +1, A_2 - A_1 < 2^F at sign -1
      p = 2, T = 4, windows (a, 0, -(a + 1), 0): R_0 = 2^27, R_1 = 0, R_2 = -(2^26 - 2), a_1 = 0,
             a_2 = 2 R_2 / R_0 = -(1 - 2^-25), A_2 = -2^24: |A_2| < 2^F fails
    Under three channels each window is (x, 3x, -2x), the same law on every channel. The label-1 windows are noise,
    so a set would be made if the law were. Then a commit, and an impulse a channel."""
    rng = random.Random(2026121006 + 10 * p + sign + CH)
    taps = 2 * p
    mult = (1,) if CH == 1 else (1, 3, -2)
    a = [(o - 1) // 2 for o in EDGE_ODD]
    assert sum(o * o for o in EDGE_ODD) == (1 << 28) - 4 and all(o % 2 for o in EDGE_ODD)
    if p == 1:
        windows = [[x, sign * (x + 1)] for x in a]
    else:
        windows = [[x, 0, -(x + 1), 0] for x in a]
    lags = [sum(w[k] * w[k - l] for w in windows for k in range(l, taps)) for l in range(p + 1)]
    assert lags[0] == 1 << 27 and lags[p] == (sign if p == 1 else -1) * ((1 << 26) - 2) and (p == 1 or lags[1] == 0)
    frames, records = [], []
    for w in windows:
        j = len(frames) + taps
        frames += [tuple(v * m for m in mult) for v in w] + noise(rng, taps, 50) + lh.zeros(PROFILE, 2 * taps)
        records.append(j)
    u = len(frames) + 2
    c = u + F + 3
    frames += lh.zeros(PROFILE, c - len(frames)) + lh.impulses(PROFILE, taps)
    script = {0: [("order", p)], 1: [("update", u)], c: [("commit", c)]}
    return {"taps": taps, "records": records + [len(frames) + 100], "frames": frames, "script": script,
            "blob": lh.start_blob(PROFILE, taps), "lags": lags,
            "label": "the triangle's edge at order %d, sign %+d" % (p, sign)}


def model_unmade(s):
    """The model's run of stream_unmade_then_commit's stream, and its checks: the two updates named as `want`, the
    second commit taken, the first update's set not the start's, and the start's set active at the end."""
    seen = {}

    def grab(learner):
        seen["start"] = learner.core.store.active

    model = lh.model_run(s["blob"], s["records"], s["frames"], s["script"], F, NB, before=grab, order_max=ORDER_MAX)
    learner, _records, outcomes = model
    assert names(learner) == s["want"], "%s: the model's updates are %r" % (s["label"], names(learner))
    last = [o for o in outcomes if o[0] == s["c2"] and o[1] == "commit"]
    assert len(last) == 1 and last[0][3] is None, "%s: the second commit's outcome is %r" % (s["label"], last)
    assert learner.updates[0]["blob"] != s["blob"], "%s: the first set is the start's" % s["label"]
    assert learner.core.store.active == seen["start"], "%s: the start's set is not active at the end" % s["label"]
    return model


# ------------------------------------------------------------------ the runs

class Busy:
    """Each stretch of clocks the learner's engine is out of E_IDLE, read from the design: for the log only."""

    def __init__(self, dut):
        self.dut, self.spans, self.on, self.clock, self.start = dut, [], True, 0, None
        self.task = cocotb.start_soon(self._watch())

    async def _watch(self):
        while self.on:
            await FallingEdge(self.dut.clk)
            self.clock += 1
            eng = self.dut.u_learn.eng.value
            busy = eng.is_resolvable and eng.to_unsigned() != 0
            if busy and self.start is None:
                self.start = self.clock
            elif not busy and self.start is not None:
                self.spans.append(self.clock - self.start)
                self.start = None

    async def stop(self, label):
        self.on = False
        await self.task
        self.dut._log.info("LEARN-CLOCKS %s %s: the engine out of E_IDLE for %s clocks" % (PROFILE, label, self.spans))


async def run(dut, test, label, s, model, **kw):
    """One whole run of a stream on learn_small_w held to the model; the engine's stretches logged."""
    bench = lh.Small(dut, PROFILE)
    busy = Busy(dut)
    learner = await lh.small_case(bench, test, label, s["blob"], s["records"], s["frames"], s["script"],
                                  update_frames=F, count_bits=NB, spacing=spacing_for(s["script"]),
                                  order_max=ORDER_MAX, model=model, **kw)
    await busy.stop(label)
    return learner


async def vector_run(dut, test, name):
    s = stream_vector(name)
    model = model_of(s)
    check_vector(s, model)
    label = "%s (%s%s)" % (name, "as written" if s["as_written"] else "its counterpart",
                           ", dropped from both sides: %r" % (s["dropped"],) if s["dropped"] else "")
    return await run(dut, test, label, s, model)


# ------------------------------------------------------------------ the rows

@cocotb.test()
async def the_order_rows(dut):
    s = stream_order_rows()

    def probe(k):
        want = order_at(s, k)

        async def read_rows(d):
            have = (await lh.read(d, "lrn_order"), await lh.read(d, "lrn_cap_order"))
            assert have == (want, ORDER_MAX), "at next index %d lrn_order and lrn_cap_order %r, the model's %r" % (
                k, have, (want, ORDER_MAX))
        return read_rows

    probes = dict((k, probe(k)) for k in s["probes_at"])
    raws = {4: [([(lh.offset("lrn_cap_order"), 1)], "REGISTER_ACCESS", 1, None),
                ([(lh.offset("lrn_order") + 1, 1)], "REGISTER_ACCESS", 1, None)]}
    model = model_of(s)
    assert names(model[0]) == [(2, None), (1, None)], "the model's updates are %r" % (names(model[0]),)
    await run(dut, "the_order_rows", "the order's writes, reads and keeping", s, model, probes=probes, raws=raws)


# ------------------------------------------------------------------ LRN-W's vectors

@cocotb.test()
async def w1_order_1_by_hand(dut):
    learner = await vector_run(dut, "w1_order_1_by_hand", "s16x1-order-1-by-hand")
    assert names(learner) == [(1, None)]


@cocotb.test()
async def w2_order_2_and_a_tie(dut):
    learner = await vector_run(dut, "w2_order_2_and_a_tie", "s24x3-order-2-three-laws-and-a-tie")
    assert names(learner) == [(2, None)]


@cocotb.test()
async def w3_the_refusals(dut):
    learner = await vector_run(dut, "w3_the_refusals", "s16x1-the-refusals")
    assert [n for _o, n in names(learner)] == ["WHITEN_LAW"] * 4 + ["QUANTISE_INPUT"], names(learner)


@cocotb.test()
async def an_unmade_update_then_a_commit(dut):
    for p1, p2, kind in UNMADE:
        s = stream_unmade_then_commit(p1, p2, kind)
        await run(dut, "an_unmade_update_then_a_commit", s["label"], s, model_unmade(s))


@cocotb.test()
async def the_triangles_edges(dut):
    for p, sign in EDGES:
        s = stream_triangle_edge(p, sign)
        model = model_of(s)
        assert names(model[0]) == [(p, "WHITEN_LAW")], "%s: the model's updates are %r" % (s["label"], names(model[0]))
        await run(dut, "the_triangles_edges", s["label"], s, model)


@cocotb.test()
async def w3b_three_taps(dut):
    learner = await vector_run(dut, "w3b_three_taps", "s16x1-three-taps-order-2-refused")
    assert names(learner) == [(1, None)]


@cocotb.test()
async def w4_the_reset_and_the_latch(dut):
    learner = await vector_run(dut, "w4_the_reset_and_the_latch", "s16x1-the-reset-and-the-latch")
    assert names(learner) == [(1, None), (2, None)]


# ------------------------------------------------------------------ the zero divisors

class Refusals:
    """Each clock learn_whiten refuses, with the solve's step there and its law registers: for the log only."""

    def __init__(self, dut):
        self.dut, self.seen, self.on = dut, [], True
        self.task = cocotb.start_soon(self._watch())

    async def _watch(self):
        while self.on:
            await FallingEdge(self.dut.clk)
            if str(self.dut.u_learn.wh_refuse.value) == "1":
                try:
                    w = self.dut.u_learn.whitening.u_whiten
                    self.seen.append((w.ss.value.to_unsigned(), w.a1.value.to_signed(), w.a2.value.to_signed()))
                except Exception as e:                     # the log says what it could not read
                    self.seen.append(("unread", type(e).__name__))

    async def stop(self):
        self.on = False
        await self.task


def zero_answer(num):
    """What learn_whiten's divider gives for num 2^F / 0: every quotient bit 1, then the rounding's one more,
    2^(F + 2) with num's sign (tests/test_rtlw_solve.py, `divide`)."""
    mag = 1 << (FRAC + 2)
    return mag if num >= 0 else -mag


def delta_zero_law(learner):
    """B's update: its r', N_1 and N_2, and the law the divider would give with the check removed."""
    lags = learner.updates[1]["lags"]
    rp = [lags[l][0] * whiten.scale(4, 2, l) for l in range(3)]
    n1, n2 = rp[1] * (rp[0] - rp[2]), rp[0] * rp[2] - rp[1] * rp[1]
    return rp, n1, n2, (zero_answer(n1), zero_answer(n2))


@cocotb.test()
async def zero_divisors(dut):
    s = stream_zero_divisors()
    model = model_of(s)
    learner = model[0]
    assert names(learner) == s["want"], "the model's updates are %r, the stream's design %r" % (names(learner), s["want"])
    assert list(learner.updates[0]["lags"][0]) == [0] * CH, "A's R_0 is %r" % (learner.updates[0]["lags"][0],)
    rp, n1, n2, law = delta_zero_law(learner)
    assert rp[0] * rp[0] - rp[1] * rp[1] == 0 and rp[0] > 0, "B's Delta is not 0: r' = %r" % (rp,)
    seen = Refusals(dut)
    await run(dut, "zero_divisors", "r'_0 = 0 and Delta = 0", s, model)
    await seen.stop()
    dut._log.info("ZERO-DIVISORS %s: the design refused at (step, a1, a2) %r (S_CHK is %d, S_TRI %d). At B, "
                  "r' = %r, Delta = 0, N_1 = %d, N_2 = %d: with the check removed the divider gives %r, which the "
                  "triangle refuses (model.whiten.stationary: %s)" % (PROFILE, seen.seen, S_CHK, S_TRI, rp, n1, n2,
                                                                     law, whiten.stationary(law, FRAC)))
    assert not whiten.stationary(law, FRAC)


# ------------------------------------------------------------------ order 0 after order 2

@cocotb.test()
async def order_0_after_order_2(dut):
    s = stream_order_0_after_order_2()
    model = model_of(s)
    learner = model[0]
    assert names(learner) == [(2, None), (0, None)], names(learner)
    # the model's set at order 0 is v1.0's: a learner at order_max 0 on the stream, without the order's writes
    v1 = model_of(s, order_max=0, script=without_orders(s["script"]))[0]
    assert v1.updates[1]["blob"] == learner.updates[1]["blob"], "the set at order 0 is not v1.0's"
    assert v1.updates[0]["blob"] != learner.updates[0]["blob"], "the set at order 2 is v1.0's: the stream says nothing"
    await run(dut, "order_0_after_order_2", "order 2, then order 0 with the lag sums full", s, model)


# ------------------------------------------------------------------ the widths

def as_int(value):
    return value if isinstance(value, int) else value.to_unsigned()


@cocotb.test()
async def widths_are_the_models(dut):
    """learn_whiten's widths, read back, against model.whiten.law_widths at the definition's 128 taps and order
    2: the lag sums, r'_l, the band and the energy the model's; the law's quotient one bit more, to hold the
    divider's 2^(F+2) (rtlw.md); |Delta| the model's delta less its sign. Y and its peak are the model's set and
    peak under three channels; under one channel no weight is made, and they are the model's whitened and that
    less one bit (the RQ7 DECISION, rtlw.md)."""
    harness.start_clock(dut)
    m = whiten.law_widths(PROFILE, NB, C.MAX_TAPS, ORDER_MAX, FRAC)
    w = dut.u_learn.whitening.u_whiten
    lags = dut.u_learn.whitening.u_lags
    seen = [as_int(lags.W_RL.value), as_int(w.W_RL.value), as_int(w.W_RP.value), as_int(w.W_G.value),
            as_int(w.W_E.value), as_int(w.W_A.value), 2 * as_int(w.W_RP.value) - 2, as_int(w.W_Y.value),
            as_int(w.W_PK.value)]
    y, pk = (m["set"], m["peak"]) if CH > 1 else (m["whitened"], m["whitened"] - 1)
    want = [m["lag"], m["lag"], m["scaled_lag"], m["band"], m["energy"], m["quotient"] + 1, m["delta"] - 1, y, pk]
    host.hold_words("widths_are_the_models", "lag sums (learn_lags, learn_whiten), r', band, energy, quotient + 1, "
                    "|Delta|, Y, peak", seen, want)
