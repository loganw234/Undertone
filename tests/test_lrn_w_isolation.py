"""D0's gate "truth isolation", restated as rounds 5 and 7 restated it, with the order in the script (LRN-W, round 10).

The restatement (docs/model/lrn-b.md, "Truth isolation, restated"): no path from a truth record to any output record
except through a set the learner makes and a commit the host names. The order is one more host operation on that
path: it changes the next update's set and touches nothing of the core. Held here on `model.run.learning`, under
both profiles, with LRN-B's samples and truths, a script of an order of 1, an update, a reset, an order of 2
written while that update runs, a second update and two commits:

  - the same samples under different truth records give identical score records up to the first named commit, and
    every operation's outcome is the same under every truth;
  - after it, the score records are those of a core with no learner, the learner's sets written to its shadow at
    their updates and committed at the same indexes;
  - with no commit, every record is the same under every truth.

Not of nothing: the truths give at least three different second sets; both updates whiten (a law made); the second
set at order 2 is not the set the same run makes at order 0.

The controls plant what the restatement forbids, with orders in the script: truth reaching a score with no commit
(LRN-B's learner that hands the core a changed frame), and an order write that commits the shadow itself.

What this cannot see, stated: LRN-B's limits, and an order whose fault changes neither a record nor an outcome under
these schedules.
"""
import pytest

from model import run
from model.learner import Learner

import test_lrn_b_isolation as BI
import test_lrn_b_support as B

LENGTH, FRAMES = BI.LENGTH, BI.FRAMES
U1, U2, C1, C2 = 800, 1600, 800 + FRAMES, 1600 + FRAMES
R1, O2 = 800, 820             # the order of 2 written while the update at U1 runs (it finishes at U1 + FRAMES)


def script(commit=True, second=2):
    s = {0: [("order", 1)], 50: [("update", U1)], U1: [("reset", R1)], O2: [("order", second)], 1000: [("update", U2)]}
    if commit:
        s[C1] = [("commit", C1)]
        s[C2] = [("commit", C2)]
    return s


def learn_run(frames, schedule, profile, commit=True, runner=run.learning, second=2):
    return runner(iter(frames), schedule, LENGTH, BI.start(profile), script(commit, second), FRAMES)


def frozen_expectation(profile, frames, learner, commit=True):
    writes = [(u["u"], u["blob"]) for u in learner.updates if u["blob"] is not None]
    return B.frozen(BI.start(profile), frames, writes, [(C1, C1), (C2, C2)] if commit else [])


def second_set(learner):
    return [u["blob"] for u in learner.updates if u["u"] == U2][0]


def isolation_findings(profile, runner=run.learning, commit=True):
    real, _truth, outcomes, learner = learn_run(BI.noise_of(profile), BI.REAL, profile, commit, runner)
    if len(real) != LENGTH or [o[3] for o in outcomes] != [None] * len(outcomes) or \
            [u["law"] is not None for u in learner.updates] != [True, True]:
        return ["NOTHING-COMPARED: the real run gave %d records, outcomes %s and laws %s"
                % (len(real), outcomes, [u["law"] for u in learner.updates])]
    frames = BI.samples(profile)
    findings = []
    edge = C1 if commit else LENGTH
    first = B.first_difference(B.as_words(real), B.as_words(frozen_expectation(profile, frames, learner, commit)))
    if first is not None:
        findings.append("the real run is not the frozen model with its sets, first at index %d" % first)
    sets = {second_set(learner)}
    runs = [("the amplitudes written another way", BI.rewritten(BI.REAL), BI.noise_of(profile))] + \
           [(what, sched, frames) for what, sched in BI.other_truths()]
    for what, sched, stream in runs:
        got, _t, outs, other = learn_run(stream, sched, profile, commit, runner)
        if [o[3] for o in outs] != [o[3] for o in outcomes]:
            findings.append("%s: the operations' outcomes differ: %s" % (what, outs))
            continue
        first = B.first_difference(B.as_words(real[:edge]), B.as_words(got[:edge]))
        if first is not None:
            findings.append("%s: the score records differ before the first commit, first at index %d" % (what, first))
        later = B.first_difference(B.as_words(got), B.as_words(frozen_expectation(profile, frames, other, commit)))
        if later is not None:
            findings.append("%s: the records are not the frozen model's with this learner's sets, first at index %d"
                            % (what, later))
        sets.add(second_set(other))
    if len(sets) < 3:
        findings.append("NOTHING-COMPARED: the truths gave %d different second sets" % len(sets))
    return findings


@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__with_orders_the_same_samples_under_other_truth_give_the_same_records_until_the_named_commit(profile):
    assert isolation_findings(profile) == []


@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__with_orders_and_no_commit_every_record_is_the_same_under_every_truth(profile):
    assert isolation_findings(profile, commit=False) == []
    real, _t, _o, learner = learn_run(BI.noise_of(profile), BI.REAL, profile, commit=False)
    assert B.as_words(real) == B.as_words(B.frozen(BI.start(profile), BI.samples(profile)))


@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__the_order_is_on_the_path_its_set_reaches_the_records_only_after_the_commit(profile):
    real, _t, _o, learner = learn_run(BI.noise_of(profile), BI.REAL, profile)
    plain, _t, _o, flat = learn_run(BI.noise_of(profile), BI.REAL, profile, second=0)
    assert [u["order"] for u in learner.updates] == [1, 2] and [u["order"] for u in flat.updates] == [1, 0]
    assert second_set(learner) != second_set(flat)
    assert B.first_difference(B.as_words(real), B.as_words(plain)) == C2


class CommitsAtItsOrder(Learner):
    """An order write that also commits the shadow, at the next index: the first, at 0, moves the epoch there."""

    def order(self, p):
        super().order(p)
        self.core.commit(self.next_index)


@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__with_orders_the_runner_the_controls_use_is_clean_with_the_real_learner_in_it(profile):
    assert isolation_findings(profile, BI.runner_with(Learner)) == []


@pytest.mark.parametrize("profile", B.PROFILES)
def test_control_truth_isolation__with_orders_truth_reaching_a_score_with_no_commit_is_reported(profile):
    findings = isolation_findings(profile, BI.runner_with(BI.HandsTheCoreAChangedFrame), commit=False)
    print("CONTROL truth reaching a score, with orders:", findings)
    assert "the real run is not the frozen model with its sets, first at index %d" % (BI.REAL[0]["index"] + 1) in findings


@pytest.mark.parametrize("profile", B.PROFILES)
def test_control_truth_isolation__an_order_that_reaches_the_core_is_reported_at_the_record_it_acts_on(profile):
    findings = isolation_findings(profile, BI.runner_with(CommitsAtItsOrder))
    print("CONTROL an order that commits:", findings)
    assert "the real run is not the frozen model with its sets, first at index 0" in findings
