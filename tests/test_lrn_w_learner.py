"""The learner that whitens, beyond its vector (LRN-W, round 10): order 0 is v1.0's word for word, the refusals by name,
the bounds, the host's operation in `model.run.learning`, and the law on the colour try's own stream.

  - V0: LRN-B's four cases and LRN-D's two, run by a learner of order_max 2 with ("order", 0) written first and by
    one of order_max 0, each give every figure of those vectors: v1.0's learner word for word at order 0. Its
    control changes one value of D at order 0 and is seen in the vectors' figures.
  - Under s24x3, an update whose least energy is in channel 1 or in channel 2, at orders 1 and 2, held to the rule
    written a third time (`S.worked`): every other case's least is in channel 0, or all are equal.
  - The refusals the vector does not hold: a channel all zero under s24x3; a window singular at step 1 at order 2;
    the rounded law outside the triangle at each of its three edges, from lag sums written here. The controls: the
    positive-definite test removed (seen only where a divisor is zero, r_0 = 0 or Delta = 0; elsewhere at p <= 2
    the triangle refuses all the same, RTL-W's finding, which a test here holds on a box of lag sums), and the
    step-down removed (a law made at each edge).
  - The bounds: order_max outside 0..LEARN_ORDER_MAX is LEARN_BOUND when a learner is made.
  - `model.run.learning` takes ("order", p) and gives what the driver gives.
  - On the model's own coloured stream (`model.colour.Drift`, E2K's law), 512 label-0 windows of 64 frames give a
    law within 0.1 of a = (367/200, -361/400); one count for every lag would give one more than 0.2 off.

What these cannot see: a fault in `quantise` or `pack`, which order 0 shares with v1.0 (LRN-B's vectors judge them);
the law's error at other sizes and colours (EW's and E3W's).
"""
from fractions import Fraction

import pytest

from spec import constants as C
from model import colour, run, whiten
from model.learner import Learner
from model.refusal import Refusal

import test_lrn_b_support as B
import test_lrn_d_support as D
import test_lrn_d_vector as DV
import test_lrn_w_support as S

ONE = S.ONE


def refused(call):
    try:
        call()
    except Refusal as e:
        return e.name
    return None


# ------------------------------------------------------------ V0: order 0 is v1.0's

def held_to_lrn_b(case, records, outcomes, learner):
    assert [list(t) for t in learner.log] == case["judged"]
    assert [[i, op, a, n] for i, op, a, n in outcomes if op != "order"] == case["outcomes"]
    assert len(learner.updates) == len(case["updates"])
    for got, want in zip(learner.updates, case["updates"]):
        assert (got["u"], got["finish"], list(got["counts"]), got["outcome"], got["order"]) == \
               (want["u"], want["finish"], want["counts"], want["outcome"], 0)
        assert [list(map(list, s)) for s in got["sums"]] == [want["sum_label_0"], want["sum_label_1"]]
        assert list(got["difference"]) == want["difference"]
        assert (B.rows_of(got["blob"]) if got["blob"] is not None else None) == want["coefficients"]
        assert got["name"] == want.get("name") and got["law"] is None and got["whitened"] is None
    assert learner.counters() == case["counters"]
    assert learner.status() == case["status"]
    assert B.as_words(records) == case["scores"]


def held_to_lrn_d(case, records, outcomes, learner):
    DV.held_to_the_case(case, records, [o for o in outcomes if o[1] != "order"], learner)


V0 = [("lrn-b", c["name"]) for c in B.cases()] + [("lrn-d", c["name"]) for c in D.cases()]


def v0_case(which, name):
    return [c for c in (B.cases() if which == "lrn-b" else D.cases()) if c["name"] == name][0]


def v0_run(case, order_max, make=Learner):
    before = [[0, "order", 0]] if order_max else []
    return S.run_case(case, make, S.script_of(case, before), order_max)


@pytest.mark.parametrize("which, name", V0)
@pytest.mark.parametrize("order_max", [2, 0])
def test_gate_learner_whitens__order_0_is_v1s_learner_word_for_word_on_lrn_b_and_lrn_d(which, name, order_max):
    case = v0_case(which, name)
    (held_to_lrn_b if which == "lrn-b" else held_to_lrn_d)(case, *v0_run(case, order_max))


class DChangedAtOrder0(Learner):
    """At order 0, the set made from D with its last value one more."""

    def _set(self, u, d):
        if u["order"] == 0:
            return list(d[:-1]) + [d[-1] + 1]
        return super()._set(u, d)


def test_control_learner_whitens__order_0_not_v1s_one_value_of_d_changed_is_seen_in_the_vectors():
    seen = []
    for which, name in V0:
        case = v0_case(which, name)
        try:
            (held_to_lrn_b if which == "lrn-b" else held_to_lrn_d)(case, *v0_run(case, 2, DChangedAtOrder0))
        except AssertionError:
            seen.append(name)
    print("CONTROL one value of D changed at order 0, seen in:", seen)
    assert seen, "no vector of LRN-B's or LRN-D's sees D changed at order 0"


# ------------------------------------------------------------ the refusals the vector does not hold

def stream_case(profile, taps, label0, label1, order, channels=1):
    """One record at `taps`: its label-0 window `label0`, its label-1 window `label1` (each a list of frames), an
    update at 2 taps at `order`. Returns the update."""
    frames = [tuple(f) for f in label0 + label1] + [(0,) * channels] * 4
    script = {0: [("order", order), ("update", 2 * taps)]}
    _recs, outcomes, learner = S.drive(B.start_blob(profile, taps), frames, [B.rec(taps)], script, 3)
    assert [o[3] for o in outcomes] == [None, None]
    return learner.updates[0]


def test_lrn_w_learner_a_channel_all_zero_under_s24x3_is_whiten_law():
    label0 = [(3, 0, -1), (1, 0, 2), (-2, 0, 1), (0, 0, 1)]
    label1 = [(1, 2, 0), (0, 1, 1), (2, 0, 1), (1, 1, 0)]
    u = stream_case("s24x3", 4, label0, label1, 1, 3)
    assert u["name"] == "WHITEN_LAW" and u["blob"] is None and u["lags"][0] == (14, 0, 7)
    with pytest.raises(Refusal) as e:
        whiten.whitened(list(u["difference"]), u["lags"], 4, 3, 1, 24)
    assert e.value.detail.startswith("channel 1 at order 1: r_0 is 0")


LEAST_ELSEWHERE = {     # label-0 windows at T = 4 under s24x3 whose channel 0 is the loudest
    1: [(15, 1, 2), (-5, 2, -1), (10, -1, 3), (5, 1, 1)],       # the least E in channel 1, at orders 1 and 2
    2: [(12, 1, -2), (-4, -1, 4), (8, 2, -2), (4, 1, 2)],       # and in channel 2
}
LABEL1_3 = [(1, 2, 0), (0, 1, 1), (2, 0, 1), (1, 1, 0)]


@pytest.mark.parametrize("least", [1, 2])
@pytest.mark.parametrize("order", [1, 2])
def test_gate_learner_whitens__a_least_energy_outside_channel_0_takes_the_whole_weight(least, order):
    """Every other case's least E is in channel 0, or all are equal (the vector's W2 among them). Here channel 0 is the
    loudest, and the learner's update is held to `S.worked`, the rule written a third time, figure for figure: a weight
    taken from channel 0's E, or from any but the least, gives other weights and another set."""
    label0 = LEAST_ELSEWHERE[least]
    view = S.update_view(stream_case("s24x3", 4, label0, LABEL1_3, order, 3))
    want = S.worked(label0 + LABEL1_3 + [(0, 0, 0)] * 4, [4], 4, 8, order)
    assert want["name"] is None
    for key in S.VIEW_KEYS:
        if key in want:
            assert view[key] == want[key], key
    es = [S.linear_energy([want["lags"][l][c] for l in range(order + 1)], want["law"][c], 4) for c in range(3)]
    assert es.index(min(es)) == least and es[0] == max(es)
    assert view["weights"][least] == ONE and view["weights"][0] < min(view["weights"][1:])


def test_lrn_w_learner_a_window_singular_at_step_1_is_whiten_law_at_order_2():
    u = stream_case("s16x1", 4, [(1,), (1,), (1,), (1,)], [(1,), (0,), (2,), (0,)], 2)
    assert u["lags"] == ((4,), (3,), (2,)) and u["name"] == "WHITEN_LAW"      # r = (1, 1, 1): k_1 = 1


EDGES = {   # lag sums at T = 4 whose law rounds onto an edge of the triangle: each a tie, rounded to the even one
    "A_1 + A_2 = 2^F": ([1 << 27, 3 * ((1 << 25) - 1)], 1, (1 << 24,)),
    "A_2 - A_1 = 2^F": ([1 << 27, -3 * ((1 << 25) - 1)], 1, (-(1 << 24),)),
    "|A_2| = 2^F": ([1 << 26, 0, -((1 << 25) - 1)], 2, (0, -(1 << 24))),
}


@pytest.mark.parametrize("edge", sorted(EDGES))
def test_lrn_w_learner_a_law_rounded_onto_the_triangles_edge_is_whiten_law(edge):
    lags, p, _rounded = EDGES[edge]
    a, why = whiten.levinson([Fraction(lags[l], 4 - l) for l in range(p + 1)], p)
    assert why is None                                     # the exact estimate is positive definite
    assert refused(lambda: whiten.law(lags, 4, p, 24)) == "WHITEN_LAW"


@pytest.mark.parametrize("edge", sorted(EDGES))
def test_control_learner_whitens__the_step_down_removed_makes_a_law_on_the_edge(monkeypatch, edge):
    lags, p, rounded = EDGES[edge]
    monkeypatch.setattr(whiten, "stationary", lambda coefficients, frac_bits: True)
    assert whiten.law(lags, 4, p, 24) == rounded


def unchecked_levinson(r, order):
    """`whiten.levinson` with both of its checks removed: neither r_0 > 0 nor |k| < 1 is tested."""
    a, e = [], Fraction(r[0])
    for i in range(1, order + 1):
        k = (r[i] - sum(a[j - 1] * r[i - j] for j in range(1, i))) / e
        a = [a[j - 1] - k * a[i - 1 - j] for j in range(1, i)] + [k]
        e = e * (1 - k * k)
    return a, None


ZERO_DIVISORS = {           # label-0 windows at T = 4 whose estimate has a zero divisor
    "r_0 = 0 at order 1, (0,0,0,0)": ([(0,), (0,), (0,), (0,)], 1),
    "Delta = 0 at order 2, (1,1,1,1)": ([(1,), (1,), (1,), (1,)], 2),
}
NOT_POSITIVE_DEFINITE = {   # and whose estimate is not positive definite, with no zero divisor
    "|r_1| = r_0 at order 1, (1,-1,1,-1)": ([(1,), (-1,), (1,), (-1,)], 1),
    "|r_1| > r_0 at order 1, (1,2,2,1)": ([(1,), (2,), (2,), (1,)], 1),
    "step 1 at order 2, (1,2,2,1)": ([(1,), (2,), (2,), (1,)], 2),
    "step 2 at order 2, (1,2,1,0)": ([(1,), (2,), (1,), (0,)], 2),
}
LABEL1 = [(2,), (1,), (0,), (-1,)]


def test_control_learner_whitens__the_positive_definite_test_removed_is_seen_only_where_a_divisor_is_zero(monkeypatch):
    """What the fault shows at p <= 2: a division by zero at each zero divisor, and nothing elsewhere, since there
    the rounded law's triangle refuses every estimate that is not positive definite (RTL-W's finding; the next test
    holds it on a box of lag sums). With the test in place, every case below is WHITEN_LAW."""
    for label0, p in list(ZERO_DIVISORS.values()) + list(NOT_POSITIVE_DEFINITE.values()):
        assert stream_case("s16x1", 4, label0, LABEL1, p)["name"] == "WHITEN_LAW"
    monkeypatch.setattr(whiten, "levinson", unchecked_levinson)
    seen = {}
    for what, (label0, p) in ZERO_DIVISORS.items():
        with pytest.raises(ZeroDivisionError):
            stream_case("s16x1", 4, label0, LABEL1, p)
        seen[what] = "ZeroDivisionError"
    for what, (label0, p) in NOT_POSITIVE_DEFINITE.items():
        seen[what] = stream_case("s16x1", 4, label0, LABEL1, p)["name"]
        assert seen[what] == "WHITEN_LAW", what
    print("CONTROL the positive-definite test removed:", seen)


def law_outcome(lags, taps, p):
    try:
        return whiten.law(lags, taps, p, 24)
    except Refusal as e:
        return e.name
    except ZeroDivisionError:
        return "ZeroDivisionError"


def test_lrn_w_learner_at_order_2_and_below_the_positive_definite_test_matters_only_where_a_divisor_is_zero(monkeypatch):
    """RTL-W's finding (its design, 2026-12-10, COMPUTED there), held on every lag sum of a box. At T = 4 and 6, with
    R_0 from 0 to 12 and R_1, R_2 from -12 to 12, the law with the test and the law without it give the same
    coefficients, or are both WHITEN_LAW. The exception is where a divisor is zero, R_0 = 0 or at p = 2 |r_1| = r_0:
    there the law without the test divides by zero."""
    cases = [(taps, lags) for taps in (4, 6) for r0 in range(13) for r1 in range(-12, 13)
             for lags in [[r0, r1]] + [[r0, r1, r2] for r2 in range(-12, 13)]]
    want = [law_outcome(lags, taps, len(lags) - 1) for taps, lags in cases]
    monkeypatch.setattr(whiten, "levinson", unchecked_levinson)
    counts = {"the same, made": 0, "the same, refused": 0, "a zero divisor": 0}
    for (taps, lags), w in zip(cases, want):
        got = law_outcome(lags, taps, len(lags) - 1)
        if lags[0] == 0 or (len(lags) == 3 and Fraction(abs(lags[1]), taps - 1) == Fraction(lags[0], taps)):
            assert (w, got) == ("WHITEN_LAW", "ZeroDivisionError"), (taps, lags)
            counts["a zero divisor"] += 1
        else:
            assert got == w, (taps, lags, w, got)
            counts["the same, refused" if w == "WHITEN_LAW" else "the same, made"] += 1
    print("the positive-definite test on the box:", counts)
    assert min(counts.values()) > 100


# ------------------------------------------------------------ the bounds, and model.run.learning

@pytest.mark.parametrize("bad", [-1, C.LEARN_ORDER_MAX + 1, True, 1.0])
def test_lrn_w_learner_order_max_outside_its_range_is_learn_bound(bad):
    assert refused(lambda: Learner(B.start_blob("s16x1", 4), [], 3, 32, 0, bad)) == "LEARN_BOUND"


def test_lrn_w_learner_the_order_reads_what_was_taken_and_starts_at_0():
    learner = Learner(B.start_blob("s16x1", 4), [], 3)
    assert learner.order_in_force == 0 and learner.order_max == C.LEARN_ORDER_MAX
    learner.order(2)
    assert refused(lambda: learner.order(3)) == "LEARN_ORDER" and learner.order_in_force == 2
    small = Learner(B.start_blob("s16x1", 4), [], 3, 32, 0, 0)
    assert refused(lambda: small.order(1)) == "LEARN_ORDER" and small.lags == [[0]]


def test_lrn_w_learner_learn_order_at_the_naming_is_the_last_of_updates_refusals():
    """At an order with 2p > T an update is refused LEARN_ORDER only where v1.0's refusals do not come first: one
    named while another is unfinished is UPDATE_UNFINISHED, one named below the next index SWAP_INDEX."""
    learner = Learner(B.start_blob("s16x1", 3), [], 3)
    learner.order(2)
    assert refused(lambda: learner.update(5)) == "LEARN_ORDER"
    for f in [(1,), (2,), (0,), (1,)]:
        learner.step(f)
    assert refused(lambda: learner.update(2)) == "SWAP_INDEX"
    learner.order(1)
    learner.update(6)
    learner.order(2)
    assert refused(lambda: learner.update(20)) == "UPDATE_UNFINISHED"
    assert [u["order"] for u in learner.updates] == []          # the one at 6 is named, not yet made


def test_lrn_w_learner_run_learning_hands_the_learner_its_order_max():
    frames = [(((i * 7919) % 23) - 11,) for i in range(40)]
    _recs, _t, outcomes, learner = run.learning(iter(frames), [], len(frames), B.start_blob("s16x1", 4),
                                                {0: [("order", 1)]}, 3, C.LEARN_COUNT_BITS, 0, 0)
    assert learner.order_max == 0 and outcomes == [(0, "order", 1, "LEARN_ORDER")]


def test_lrn_w_learner_run_learning_takes_the_order_as_the_driver_does():
    """Records of amplitude 0, 90 frames apart (e0 is 64 long): the injector hands the frames on unchanged."""
    frames = [(((i * 7919) % 23) - 11,) for i in range(200)]
    truth = [B.rec(10), B.rec(100)]
    script = {0: [("order", 1)], 1: [("update", 120)], 124: [("commit", 124)], 130: [("order", 2), ("order", 5)]}
    recs, _truth, outcomes, learner = run.learning(iter(frames), truth, len(frames), B.start_blob("s16x1", 4), script, 3)
    assert [o[3] for o in outcomes] == [None, None, None, None, "LEARN_ORDER"]
    want_recs, want_outcomes, want = S.drive(B.start_blob("s16x1", 4), frames, truth, script, 3)
    assert outcomes == want_outcomes and B.as_words(recs) == B.as_words(want_recs)
    assert S.update_view(learner.updates[0]) == S.update_view(want.updates[0])
    assert learner.updates[0]["law"] is not None and learner.updates[0]["blob"] is not None
    assert learner.order_in_force == 2


# ------------------------------------------------------------ the law on the colour try's stream

def test_lrn_w_learner_on_the_model_coloured_stream_the_law_is_the_named_law_within_0_1():
    """The estimate's own spread: over 12 seeds from this one, 512 windows gave each coefficient at most 0.044 off
    the named law, on both sides of it; one count for every lag gave a_1 0.27 to 0.31 short (LRN-W's ledger,
    `colour_spread.py`, 2026-12-10)."""
    law, taps, n = (734, -361, 400, 167943, 1000), 64, 512
    frames = list(colour.Drift("s16x1", 2026121004, 1477, 1, law, (19497, 50), 128, 256 + 128 * n))
    lags = [0, 0, 0]
    for m in range(n):
        j = 256 + 128 * m
        for l, row in enumerate(whiten.lag_products(frames[j - taps:j], 2)):
            lags[l] += row[0]
    a1, a2 = (v / ONE for v in whiten.law(lags, taps, 2, 24))
    print("the law from 512 windows: a = (%.5f, %.5f)" % (a1, a2))
    assert abs(a1 - 1.835) < 0.1 and abs(a2 + 0.9025) < 0.1
    biased, _why = whiten.levinson([Fraction(v, taps) for v in lags], 2)
    assert abs(float(biased[0]) - 1.835) > 0.2, "one count for every lag is as near: the test cannot tell them apart"
