"""The learner's reset against the hand-worked vector, vectors/lrn-d/cases.json.

Every case is run through `model.learner.Learner` as `model.run.learning` runs it, with the frames as given:
the judgements, each update's counts, sums, D and set, each reset made with what it cleared, the outcome of
every host operation, the counters, the status, the reset's state at the end and every score record are the
vector's. Then the brief's named controls, each a learner built wrong in one place inside this file, each
giving the set, count or outcome the vector's `controls` says its fault predicts, where the learner gives
the vector's own:

  a reset that leaves a count; one made a frame early, and one made a frame late; one that clears before
  the update at the same index has taken the sums; one that puts a window judged at the named index into
  the new sums; a learner never reset; a reset refused while an update runs; and the plan's literal moment,
  a reset named at the next index itself made at once, under which an update named there after it takes
  the cleared sums.

The expected answers are the vector's, worked by hand; nothing here produces one.
"""
import pytest

from model.learner import Learner

import test_lrn_b_support as B
import test_lrn_d_support as S

NAMES = [c["name"] for c in S.cases()]
SEAM, EDGES = "s16x1-the-seam", "s24x3-the-reset-at-the-edges"


def held_to_the_case(case, records, outcomes, learner):
    assert [list(t) for t in learner.log] == case["judged"]
    assert [[i, op, a, n] for i, op, a, n in outcomes] == case["outcomes"]
    assert len(learner.updates) == len(case["updates"])
    for got, want in zip(learner.updates, case["updates"]):
        assert (got["u"], got["finish"], list(got["counts"]), got["outcome"]) == \
               (want["u"], want["finish"], want["counts"], want["outcome"])
        assert [list(map(list, s)) for s in got["sums"]] == [want["sum_label_0"], want["sum_label_1"]]
        assert list(got["difference"]) == want["difference"]
        assert max(abs(x) for x in got["difference"]) == want["peak"]
        assert S.rows_or_none(got) == want["coefficients"]
        assert got["name"] == want.get("name")
    assert [{"r": r["r"], "named": r["named"], "made": r["made"], "counts": list(r["counts"]),
             "sums": [list(map(list, s)) for s in r["sums"]]} for r in learner.resets] == case["resets"]
    assert learner.counters() == case["counters"]
    assert learner.status() == case["status"]
    assert learner.reset_at == case["reset_at"]
    assert learner.reset_status() == case["reset_status"]
    assert B.as_words(records) == case["scores"]


@pytest.mark.parametrize("name", NAMES)
def test_lrn_d_vector_each_case_is_the_learners_word_for_word(name):
    case = S.case_named(name)
    held_to_the_case(case, *S.run_case(case))


# ------------------------------------------------------------ the controls, each built wrong in one place

class LeavesACount(Learner):
    """A reset that clears the sums and label 0's count, and leaves label 1's."""

    def _clear_counts(self):
        self.counts = [0, self.counts[1]]


def moved(by):
    class MadeElsewhere(Learner):
        """A reset made `by` frames from its moment: -1 a frame early, before the windows judged at r."""

        def _reset_due(self, n):
            return n == self._reset["r"] + 1 + by
    return MadeElsewhere


class ClearsBeforeTheUpdate(Learner):
    """A reset made when the next index is r, after the windows judged there and before an update at r."""

    def _at(self, n):
        if self._reset is not None and self._reset["r"] == n:
            for j, p, q, label in self._due.pop(n, ()):
                self._judge(n, j, p, q, label)
            self._clear()
        super()._at(n)


class IntoTheNewSums(Learner):
    """A window judged at the reset's own index put into the sums after the clear, not before it."""

    _held = ()

    def _at(self, n):
        if self._reset is not None and self._reset["r"] == n:
            self._held = [(j, p, q, label, tuple(self._line)) for j, p, q, label in self._due.pop(n, ())]
        super()._at(n)

    def _clear(self):
        super()._clear()
        for j, p, q, label, window in self._held:
            outcome = self._outcome(j, p, q, label)
            if outcome == "taken":
                self._take(label, window)
            self.log.append((self.next_index - 1, j, label, outcome))
        self._held = ()


class NeverResets(Learner):
    """A reset named and made, that clears nothing."""

    def _clear_sums(self):
        pass

    def _clear_counts(self):
        pass


class RefusedWhileAnUpdateRuns(Learner):
    """A reset refused UPDATE_UNFINISHED while an update is named and not finished."""

    def reset(self, at):
        self._unfinished("a reset")
        super().reset(at)


class LiteralMoment(Learner):
    """The plan's literal moment: a reset named at the next index itself is made at once."""

    def reset(self, at):
        super().reset(at)
        if at == self.next_index:
            self._clear()


def seam_named_early(case):
    """The seam's script with the reset named at 0, before its index, and the second reset left out: the
    learner's run is the vector's, and a fault in the reset's moment has its moment to act in."""
    script = {0: [("update", 8), ("reset", 8)]}
    for i, op, argument in case["script"]:
        if i not in (0, 8):
            script.setdefault(i, []).append((op, argument))
    return script


def update_figures(learner, u):
    x = S.update_at(learner, u)
    return {"counts": list(x["counts"]), "coefficients": S.rows_or_none(x)}


def test_lrn_d_vector_the_seams_script_named_early_is_the_vectors_run():
    case = S.case_named(SEAM)
    _r, outcomes, learner = S.run_case(case, script=seam_named_early(case))
    for want in case["updates"]:
        assert update_figures(learner, want["u"]) == {"counts": want["counts"], "coefficients": want["coefficients"]}
    assert [r["r"] for r in learner.resets] == [8] and learner.resets[0]["made"] == 9
    assert [o[3] for o in outcomes] == [None, None, "SWAP_INDEX", None, None, None, None]


@pytest.mark.parametrize("what, make, differs", [
    ("a reset that leaves label 1's count", LeavesACount, ["update 16"]),
    ("made a frame early, the reset named at 0", moved(-1), ["update 8", "update 16"]),
    ("cleared before the update at 8, the reset named at 0", ClearsBeforeTheUpdate, ["update 8"]),
    ("the window judged at 8 into the new sums, the reset named at 0", IntoTheNewSums, ["update 8", "update 16"]),
    ("never reset", NeverResets, ["update 16"]),
])
def test_lrn_d_vector_control_on_the_seam_each_fault_gives_the_figures_it_predicts(what, make, differs):
    """Each on the seam's script with the reset named at 0 (the vector's run, held above), so that no
    fault depends on the second reset's refusal. `differs`: where the prediction is not the learner's own."""
    case = S.case_named(SEAM)
    script = seam_named_early(case)
    _r, _o, right = S.run_case(case, script=script)
    _r, _o, broken = S.run_case(case, make=make, script=script)
    predicted = case["controls"][what]
    got = {key: update_figures(broken, int(key.split()[1])) for key in predicted}
    print("CONTROL %s: %s" % (what, got))
    assert got == predicted
    assert [key for key in predicted if update_figures(right, int(key.split()[1])) != predicted[key]] == differs


def test_lrn_d_vector_control_a_reset_refused_while_an_update_runs():
    """The reset at 8 is named while the update at 8 runs (it finishes at 11): the learner takes it."""
    case = S.case_named(SEAM)
    _r, outcomes, broken = S.run_case(case, make=RefusedWhileAnUpdateRuns)
    predicted = case["controls"]["refused while an update runs"]
    named = {"reset %d" % a: n for i, op, a, n in outcomes if op == "reset" and i == 8}
    got = {"reset 8": named["reset 8"], "reset 12": named["reset 12"], "update 16": update_figures(broken, 16)}
    print("CONTROL refused while an update runs: %s" % got)
    assert got == predicted
    _r, outcomes, right = S.run_case(case)
    assert [n for i, op, a, n in outcomes if op == "reset" and i == 8] == [None, "RESET_PENDING"]
    assert right.status()["running"] == 0 and S.update_at(right, 8)["finish"] == 11


def test_lrn_d_vector_control_a_reset_made_a_frame_late_on_the_edges():
    """Case 2's reset at 6 is the last index of its window: a window is judged at 7."""
    case = S.case_named(EDGES)
    _r, _o, broken = S.run_case(case, make=moved(1))
    predicted = case["controls"]["made a frame late"]
    got = {"update 9": update_figures(broken, 9), "lrn_skip_full": broken.counters()["lrn_skip_full"],
           "update 16": update_figures(broken, 16)}
    print("CONTROL made a frame late: %s" % got)
    assert got == predicted
    assert case["counters"]["lrn_skip_full"] == 0


def test_lrn_d_vector_control_never_reset_on_the_edges_keeps_full():
    case = S.case_named(EDGES)
    _r, _o, broken = S.run_case(case, make=NeverResets)
    predicted = case["controls"]["never reset"]
    got = {"update 9": update_figures(broken, 9), "lrn_skip_full": broken.counters()["lrn_skip_full"]}
    print("CONTROL never reset, FULL kept: %s" % got)
    assert got == predicted


def test_lrn_d_vector_control_the_literal_moment_takes_the_cleared_sums_at_the_same_index():
    """At 9, with the next index 9, the reset is named and then the update: the learner's update takes the
    sums first; under the literal moment it takes them cleared, and makes no set."""
    case = S.case_named(EDGES)
    _r, _o, right = S.run_case(case)
    _r, _o, broken = S.run_case(case, make=LiteralMoment)
    got = update_figures(broken, 9)
    print("CONTROL the literal moment: update 9 %s" % got)
    assert got == {"counts": [0, 0], "coefficients": None}
    assert update_figures(right, 9) == {"counts": [1, 1], "coefficients": case["updates"][0]["coefficients"]}
