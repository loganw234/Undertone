"""D0's gate "truth isolation", restated as round 5 restated it, with resets in the script.

The restatement (docs/model/lrn-b.md, "Truth isolation, restated"): no path from a truth record to any
output record except through a set the learner makes and a commit the host names. A reset is one more
host operation on that path: it clears the learner's sums and counts and touches nothing of the core. Held
here on `model.run.learning`, under both profiles, with a script of two updates, two resets (one named at
the first update's own index while that update runs, one between the updates) and two commits:

  - the same samples under different truth records give identical score records up to the first named
    commit, and every operation's outcome, the resets' among them, is the same under every truth;
  - after it, the score records are those of a core with no learner, the learner's sets written to its
    shadow at their updates and committed at the same indexes;
  - with the updates and resets and no commit, every record is the same under every truth.

Not of nothing: the truths give at least three different second sets, and the real run's second set is
not the one the same run makes with the reset between the updates left out.

The samples and the other truths are LRN-B's (tests/test_lrn_b_isolation.py). The controls plant what the
restatement forbids, with resets in the script: truth reaching a score with no commit (LRN-B's learner that
hands the core a changed frame); a reset that commits the shadow itself; a reset that writes the start set
into the shadow; and a reset whose moment depends on the truth (made at the first window judged after its
index), which shows as another outcome of a later reset under a truth with no record.

What this cannot see, stated: LRN-B's limits (a learner reading more of the truth than its index and changing
no output record, or only for a field none of the schedules varies), and a reset whose fault changes neither a
record nor an outcome under these schedules.
"""
import pytest

from model import inject, run, weights
from model.learner import Learner

import test_lrn_b_isolation as BI
import test_lrn_b_support as B

LENGTH, FRAMES = BI.LENGTH, BI.FRAMES
U1, U2, C1, C2 = 800, 1600, 800 + FRAMES, 1600 + FRAMES
R1, R2 = 800, 1300


def script(commit=True, between=True):
    s = {50: [("update", U1)], U1: [("reset", R1)], 900: [("update", U2)]}
    if between:
        s[1100] = [("reset", R2)]
    if commit:
        s[C1] = [("commit", C1)]
        s[C2] = [("commit", C2)]
    return s


def learn_run(frames, schedule, profile, commit=True, runner=run.learning, between=True):
    return runner(iter(frames), schedule, LENGTH, BI.start(profile), script(commit, between), FRAMES)


def frozen_expectation(profile, frames, learner, commit=True):
    """A core with no learner: each set the learner made written at its update, committed at C1 and C2."""
    writes = [(u["u"], u["blob"]) for u in learner.updates if u["blob"] is not None]
    return B.frozen(BI.start(profile), frames, writes, [(C1, C1), (C2, C2)] if commit else [])


def second_set(learner):
    return [u["blob"] for u in learner.updates if u["u"] == U2][0]


def isolation_findings(profile, runner=run.learning, commit=True):
    real, _truth, outcomes, learner = learn_run(BI.noise_of(profile), BI.REAL, profile, commit, runner)
    if len(real) != LENGTH or [o[3] for o in outcomes] != [None] * len(outcomes) or len(learner.resets) != 2:
        return ["NOTHING-COMPARED: the real run gave %d records, outcomes %s and %d resets"
                % (len(real), outcomes, len(learner.resets))]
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


# ------------------------------------------------------------ the gate, restated, with resets

@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__with_resets_the_same_samples_under_other_truth_give_the_same_records_until_the_named_commit(profile):
    assert isolation_findings(profile) == []


@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__with_resets_and_no_commit_every_record_is_the_same_under_every_truth(profile):
    assert isolation_findings(profile, commit=False) == []
    real, _t, _o, learner = learn_run(BI.noise_of(profile), BI.REAL, profile, commit=False)
    assert B.as_words(real) == B.as_words(B.frozen(BI.start(profile), BI.samples(profile)))
    assert [u["blob"] is not None for u in learner.updates] == [True, True] and len(learner.resets) == 2


@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__the_reset_is_on_the_path_its_set_reaches_the_records_only_after_the_commit(profile):
    """The reset between the updates changes the second set, and the records only from the second commit."""
    real, _t, _o, learner = learn_run(BI.noise_of(profile), BI.REAL, profile)
    without, _t, _o, plain = learn_run(BI.noise_of(profile), BI.REAL, profile, between=False)
    assert [tuple(u["counts"]) for u in learner.updates] == [(3, 3), (1, 1)]
    assert [tuple(u["counts"]) for u in plain.updates] == [(3, 3), (2, 2)]
    assert second_set(learner) != second_set(plain)
    assert B.first_difference(B.as_words(real), B.as_words(without)) == C2


# ------------------------------------------------------------ the controls

class CommitsAtItsReset(Learner):
    """A reset that also commits the shadow, at the index it is made."""

    def _clear(self):
        super()._clear()
        self.core.commit(self.next_index)


class WritesTheStartSet(Learner):
    """A reset that also writes the active set into the shadow, over the learner's."""

    def _clear(self):
        super()._clear()
        self.core.store.shadow = self.core.store.active


class MadeAtTheNextWindow(Learner):
    """A reset made at the first window judged after its index: a moment the truth decides."""

    def _reset_due(self, n):
        return n > self._reset["r"] and n in self._due


@pytest.mark.parametrize("profile", B.PROFILES)
def test_gate_truth_isolation__the_runner_the_controls_use_is_clean_with_the_real_learner_in_it(profile):
    assert isolation_findings(profile, BI.runner_with(Learner)) == []


@pytest.mark.parametrize("profile", B.PROFILES)
def test_control_truth_isolation__with_resets_truth_reaching_a_score_with_no_commit_is_reported(profile):
    findings = isolation_findings(profile, BI.runner_with(BI.HandsTheCoreAChangedFrame), commit=False)
    print("CONTROL truth reaching a score, with resets:", findings)
    assert "the real run is not the frozen model with its sets, first at index %d" % (BI.REAL[0]["index"] + 1) in findings


@pytest.mark.parametrize("profile", B.PROFILES)
@pytest.mark.parametrize("make, first", [(CommitsAtItsReset, R1 + 1), (WritesTheStartSet, C1)])
def test_control_truth_isolation__a_reset_that_reaches_the_core_is_reported_at_the_record_it_acts_on(profile, make, first):
    findings = isolation_findings(profile, BI.runner_with(make))
    print("CONTROL %s:" % make.__name__, findings)
    assert "the real run is not the frozen model with its sets, first at index %d" % first in findings


@pytest.mark.parametrize("profile", B.PROFILES)
def test_control_truth_isolation__a_reset_whose_moment_the_truth_decides_gives_another_outcome(profile):
    findings = isolation_findings(profile, BI.runner_with(MadeAtTheNextWindow))
    print("CONTROL a reset made at the next window:", findings)
    assert "no record at all: the operations' outcomes differ: %s" % [
        (50, "update", U1, None), (U1, "reset", R1, None), (C1, "commit", C1, None), (900, "update", U2, None),
        (1100, "reset", R2, "RESET_PENDING"), (C2, "commit", C2, None)] in findings
