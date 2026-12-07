"""The replay row's expectation refuses what it cannot hold, one clause at a time, on the desktop. Parcel S24C, round 9.

`replay_expectation` in rtl/tb/s24c_host.py refuses a case unless every operation is taken AND the update made: one
line, two clauses. Before this file only the replay row's bench reached it, inside the simulation image. The cases
here follow the lead's lesson of 09:37 (each refusal in shipped code read clause by clause, with the input that makes
that one clause decide) and his ruling ledgered at 10:36: the shipped script cannot show the second clause alone,
since its commit, after an unmade update, is refused and the first clause decides. Each case is the replay row's own,
`replay_info`'s frames, schedule and blob, with its script changed:

  an operation not taken   the shipped script with its commit named at 980, at 1,000. The update at 900 is
                           unfinished until 1,156, so the commit is refused UPDATE_UNFINISHED; the update is made, so
                           the second clause does not decide.
  the update not made      an update at 100, named at 50, and no other operation. No truth record is before 100, so
                           the label-1 count is zero, every difference is zero, and the quantiser refuses
                           (QUANTISE_INPUT): the update is unmade at its finish, 356. Its one operation is taken, so
                           the first clause does not decide.

Before each refusal is asked for, the model's own run of the case shows the other clause satisfied.

THE CONTROL, in the form of STW's cba8628: a copy of rtl/tb/s24c_host.py written into tmp_path with the second clause
taken out, loaded under a name of its own. It returns the second case's expectation unrefused, the update unmade and
its label-1 count zero, and still refuses the first case. A clause not found exactly once is PLANT-DOES-NOT-APPLY.

The helper is loaded by its path, as tests/test_rtl_r_plan.py loads rtlr_plan, so that rtl/tb is put on no import
path. rtlr_plan, which `replay_info` imports, is loaded the same way and lent to sys.modules only while the case is
made. Each call runs the model's learner over the case's 1,400 frames; the case is the bench's, not a smaller one,
because each test took 0.05 to 0.13 s here (docs/host/s24c.md, S40).

WHAT IT CANNOT SEE: replay_expectation's other refusals (a canonical place outside its window, a run at a window's
edge that is not the canonical run), which windows.check_canonical and the edge runs make; that the bench calls it,
which the replay row does in the simulation image; the RTL.
"""
import importlib.util
import os
import sys
from unittest import mock

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TB = os.path.join(ROOT, "rtl", "tb")
REFUSAL_LINE = ('    if outcomes != [None] * len(info["script"]) or [u["outcome"] for u in learner.updates] != '
                '["made"]:')
MADE_CLAUSE = ' or [u["outcome"] for u in learner.updates] != ["made"]'
REFUSED = "are not all taken and made"

NOT_TAKEN = ({"op": "reset", "arg": 400, "after": 200},
             {"op": "update", "arg": 900, "after": 820},
             {"op": "commit", "arg": 1000, "after": 980})
NOT_MADE = ({"op": "update", "arg": 100, "after": 50},)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


H = load("s24c_host", os.path.join(TB, "s24c_host.py"))


@pytest.fixture(scope="module")
def case():
    """The replay row's case: its info and the frames parse_recording reads back."""
    plan = load("rtlr_plan", os.path.join(TB, "rtlr_plan.py"))
    with mock.patch.dict(sys.modules, {"rtlr_plan": plan}):
        info, _recordings, frames = H.replay_info("s16x1")
    return info, frames


def with_script(info, script):
    return dict(info, script=[dict(op) for op in script])


def model_run(info, frames):
    """The model's run of a case with every operation at its "after": its outcomes and its updates' outcomes."""
    _words, outcomes, learner, _end = H._replay_run(info, frames, [op["after"] for op in info["script"]])
    return outcomes, [u["outcome"] for u in learner.updates], learner


def test_s24c_replay_the_shipped_case_is_held(case):
    """The shipped script: every operation taken, the update made, so neither clause refuses."""
    info, frames = case
    outcomes, made, _learner = model_run(info, frames)
    assert outcomes == [None, None, None] and made == ["made"], (outcomes, made)
    assert H.replay_expectation(info, frames)["outcomes"] == [None, None, None]


def test_s24c_replay_expectation_refuses_an_operation_not_taken(case):
    """The first clause alone: the commit is refused UPDATE_UNFINISHED, and the update is made."""
    info, frames = case
    info = with_script(info, NOT_TAKEN)
    outcomes, made, _learner = model_run(info, frames)
    assert outcomes == [None, None, "UPDATE_UNFINISHED"] and made == ["made"], (outcomes, made)
    with pytest.raises(AssertionError, match=REFUSED):
        H.replay_expectation(info, frames)


def test_s24c_replay_expectation_refuses_an_update_not_made(case):
    """The second clause alone: the one operation is taken, and the update is unmade, its label-1 count zero."""
    info, frames = case
    info = with_script(info, NOT_MADE)
    outcomes, made, learner = model_run(info, frames)
    assert outcomes == [None] and made == ["unmade"], (outcomes, made)
    assert learner.updates[0]["counts"][1] == 0 and learner.updates[0]["name"] == "QUANTISE_INPUT"
    with pytest.raises(AssertionError, match=REFUSED):
        H.replay_expectation(info, frames)


def copy_without_made(where):
    """rtl/tb/s24c_host.py's text with the second clause taken out of replay_expectation's refusal, loaded under a
    name of its own. A line or clause not found exactly once is refused, PLANT-DOES-NOT-APPLY."""
    with open(os.path.join(TB, "s24c_host.py"), encoding="utf-8") as f:
        text = f.read()
    if text.count(REFUSAL_LINE) != 1 or REFUSAL_LINE.count(MADE_CLAUSE) != 1:
        pytest.fail("PLANT-DOES-NOT-APPLY: the refusal's line is in s24c_host.py %d time(s), and its second clause in "
                    "it %d" % (text.count(REFUSAL_LINE), REFUSAL_LINE.count(MADE_CLAUSE)))
    text = text.replace(REFUSAL_LINE, REFUSAL_LINE.replace(MADE_CLAUSE, ""))
    name = "s24c_host_without_the_update_made"
    path = os.path.join(str(where), name + ".py")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return load(name, path)


def test_s24c_control__replay_expectation_without_the_update_made_passes_an_unmade_update(tmp_path, case):
    """With the second clause taken out of a copy, the second case passes unrefused: an expectation whose update is
    unmade, which the bench would hold the fabric to. The first case is still refused, by the clause kept."""
    info, frames = case
    copy = copy_without_made(tmp_path)
    got = copy.replay_expectation(with_script(info, NOT_MADE), frames)
    assert got["outcomes"] == [None], got["outcomes"]
    assert [(u, n1, outcome) for u, _n0, n1, outcome in got["updates"]] == [(100, 0, "unmade")], got["updates"]
    with pytest.raises(AssertionError, match=REFUSED):
        copy.replay_expectation(with_script(info, NOT_TAKEN), frames)
