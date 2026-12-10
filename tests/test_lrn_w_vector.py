"""The learner that whitens against its vector, vectors/lrn-w/cases.json (LRN-W, round 10).

Every case is run through `model.learner.Learner` as `model.run.learning` runs it, with the frames as given: the
judgements, the outcome of every host operation (the order's writes and refusals among them), each update's order,
counts, sums, lag sums, D, law, weights, set before quantising, coefficients or refusal, each reset made, and every
score record are the vector's. The cases:

  W1   s16x1, T = 4, order 1, worked by hand (the design's item 4);
  W2   s24x3, T = 6, order 2, three channels of three laws, so the weights differ, and channel 0's A_2 a tie;
  W3   s16x1, T = 4: the order's writes refused (3, -1, a bool), and an update refused WHITEN_LAW for each way a law
       cannot be made (no label-0 window, singular, not positive definite at step 1, at step 2), then
       QUANTISE_INPUT with a law made and no label-1 window;
  W3b  s16x1, T = 3: an update at order 2 refused LEARN_ORDER at its naming (2p > T), and taken at order 1;
  W4   s16x1, T = 4: the reset clears the lag sums; an order written between an update's naming and its making is
       the next update's.

Then the controls, each a learner built wrong in one place inside this file, each seen at the figure or outcome
the vector or the hand working predicts: the reset leaving the lag sums; the order latched at the making; the
weights dropped and inverted; the zero check put before the law; each condition of LEARN_ORDER removed alone.

The expected answers are the vector's; nothing here produces one.
"""
import pytest

from model import whiten
from model.learner import Learner
from model.refusal import Refusal

import test_lrn_b_support as B
import test_lrn_w_support as S

NAMES = [c["name"] for c in S.cases()]
W1, W2, W3 = "s16x1-order-1-by-hand", "s24x3-order-2-three-laws-and-a-tie", "s16x1-the-refusals"
W3B, W4 = "s16x1-three-taps-order-2-refused", "s16x1-the-reset-and-the-latch"
ONE = S.ONE


def held_to_the_case(case, records, outcomes, learner):
    assert [list(t) for t in learner.log] == case["judged"]
    assert [[i, op, a, n] for i, op, a, n in outcomes] == case["outcomes"]
    assert [r["r"] for r in learner.resets] == case["resets"]
    assert len(learner.updates) == len(case["updates"])
    for got, want in zip(learner.updates, case["updates"]):
        view = S.update_view(got)
        for key in S.VIEW_KEYS:
            assert view[key] == want[key], (case["name"], want["u"], key)
    assert B.as_words(records) == case["scores"]


@pytest.mark.parametrize("name", NAMES)
def test_gate_learner_whitens__each_case_is_the_learners_word_for_word(name):
    case = S.case_named(name)
    held_to_the_case(case, *S.run_case(case))


def test_lrn_w_vector_the_cases_hold_what_they_are_for():
    """Not of nothing: W1's set is not v1.0's; W2's weights are three and its tie went to the even one; W3 names each
    refusal; W4's two updates are at two orders."""
    w1, w2, w3, w4 = (S.case_named(n) for n in (W1, W2, W3, W4))
    assert w1["updates"][0]["coefficients"] == [[-65536, 131071, -122879, 49152]]
    assert len(set(w2["updates"][0]["weights"])) == 3 and w2["updates"][0]["law"][0] == [0, 2]
    assert [u["name"] for u in w3["updates"]] == ["WHITEN_LAW"] * 4 + ["QUANTISE_INPUT"]
    assert [o[3] for o in w3["outcomes"][:3]] == ["LEARN_ORDER"] * 3
    assert [u["order"] for u in w4["updates"]] == [1, 2]


def figures(case, make=Learner):
    _recs, outcomes, learner = S.run_case(case, make)
    return outcomes, [S.update_view(u) for u in learner.updates]


# ------------------------------------------------------------ the controls, each built wrong in one place

class KeepsTheLags(Learner):
    """A reset that clears the sums and counts and leaves the lag sums."""

    def _clear_lags(self):
        pass


class LatchedAtTheMaking(Learner):
    """The order taken when the update is made, not when it is named."""

    def _set(self, u, d):
        u["order"] = self._order
        return super()._set(u, d)


class ZeroFirst(Learner):
    """D's zero checked before the law: QUANTISE_INPUT where the law cannot be made."""

    def _set(self, u, d):
        if u["order"] and not any(d):
            raise Refusal("QUANTISE_INPUT", "D is all zero")
        return super()._set(u, d)


def test_control_learner_whitens__the_reset_leaving_the_lag_sums_gives_the_law_of_both_records():
    outcomes, ups = figures(S.case_named(W4), KeepsTheLags)
    want = S.case_named(W4)["updates"][0]
    # record 4's (3,1,-2,0) is kept with record 16's (2,1,1,-1): R = (21, 3, -5), a_1 = (3/3) / (21/4) = 4/21
    assert ups[0]["lags"] == [[21], [3], [-5]] and want["lags"] == [[7], [2], [1]]
    assert ups[0]["law"] == [[B.nearest_even(4 * ONE, 21)]] and want["law"] == [[B.nearest_even(8 * ONE, 21)]]
    assert ups[0]["coefficients"] != want["coefficients"]


def test_control_learner_whitens__the_order_latched_at_the_making_takes_the_later_write():
    outcomes, ups = figures(S.case_named(W4), LatchedAtTheMaking)
    want = S.case_named(W4)["updates"]
    assert want[0]["order"] == 1 and ups[0]["order"] == 2
    assert ups[0]["law"] == want[1]["law"] and ups[0]["coefficients"] != want[0]["coefficients"]


@pytest.mark.parametrize("how", ["dropped", "inverted"])
def test_control_learner_whitens__the_weights_dropped_or_inverted_give_another_set(monkeypatch, how):
    def dropped(energies, frac_bits):
        return tuple(1 << frac_bits for _ in energies)

    def inverted(energies, frac_bits):
        top = max(energies)
        return tuple(B.nearest_even(e << frac_bits, top) for e in energies)
    monkeypatch.setattr(whiten, "channel_weights", {"dropped": dropped, "inverted": inverted}[how])
    case = S.case_named(W2)
    _o, ups = figures(case)
    want = case["updates"][0]
    assert ups[0]["law"] == want["law"] and ups[0]["weights"] != want["weights"]
    assert ups[0]["coefficients"] != want["coefficients"]
    # under one channel the weight is a common factor: W1 is unchanged by either
    _o, w1 = figures(S.case_named(W1))
    assert w1[0]["coefficients"] == S.case_named(W1)["updates"][0]["coefficients"]


def test_control_learner_whitens__the_zero_check_before_the_law_names_quantise_input_with_no_window():
    outcomes, ups = figures(S.case_named(W3), ZeroFirst)
    assert S.case_named(W3)["updates"][0]["name"] == "WHITEN_LAW" and ups[0]["name"] == "QUANTISE_INPUT"


def lax_order(which):
    class LaxOrder(Learner):
        """`order` with one of its conditions removed."""

        def order(self, p):
            if which == "type" and not 0 <= p <= self.order_max:
                raise Refusal("LEARN_ORDER", "range")
            if which == "range" and type(p) is not int:
                raise Refusal("LEARN_ORDER", "type")
            self._order = p
    return LaxOrder


class NoOrderAtTheNaming(Learner):
    def _update_order(self):
        pass


@pytest.mark.parametrize("which, seen", [("type", ["LEARN_ORDER", "LEARN_ORDER", None]),
                                         ("range", [None, None, "LEARN_ORDER"])])
def test_control_learner_whitens__each_condition_of_the_orders_write_removed_alone_is_seen(which, seen):
    """W3's writes are 3, -1 and a bool, in that order: without the type check the bool is taken (True is 1); without
    the range check 3 and -1 are."""
    case = S.case_named(W3)
    want = [o[3] for o in case["outcomes"][:3]]
    assert want == ["LEARN_ORDER"] * 3
    outcomes, _ups = figures(case, lax_order(which))
    got = [o[3] for o in outcomes[:3]]
    print("CONTROL the order's %s check removed: %r" % (which, got))
    assert got == seen


def test_control_learner_whitens__the_orders_check_at_the_naming_removed_is_seen():
    case = S.case_named(W3B)
    assert case["outcomes"][1][3] == "LEARN_ORDER"
    try:
        outcomes, _ups = figures(case, NoOrderAtTheNaming)
        got = outcomes[1][3]
    except ValueError as e:          # the band at 2p > T is refused by whiten itself, at the making
        got = "ValueError: %s" % e
    print("CONTROL the order's check at the naming removed: %r" % (got,))
    assert got == "ValueError: whitening is at an order of 1 or more with 2 * order <= taps; order 2, taps 3"
