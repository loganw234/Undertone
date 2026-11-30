"""What LRN-D's test files share. It holds no gate.

Three kinds of thing:

- the frozen vector, vectors/lrn-d/cases.json, worked by hand, and a reader for it;
- the learner's rule with resets WRITTEN OUT A SECOND TIME (`judged`, `worked`, `cleared`), using nothing of
  `model/`: which windows a truth list gives, how each is judged when FULL counts only the windows taken
  since the last reset made, and the sums, counts, D, peak and set of an update. It is the independent code
  the vectors' rule allows, and this file's own test holds it to the hand-worked cases;
- a driver, `drive`, which steps a `model.learner.Learner` over frames with a script of host operations,
  the reset among them, exactly as `model.run.learning` does, without the injector; and `run_case`.

The rule of the reset, by indexes alone (docs/model/lrn-d.md): a reset at r is made in the step that takes
frame r, before the windows judged at r + 1; an update at u takes the windows taken at next indexes n with
R < n <= u, R the largest reset index below u.
"""
import json
import os

import test_lrn_b_support as B
from spec import constants as C
from model.learner import Learner
from model.refusal import Refusal

ROOT = B.ROOT
PROFILES = B.PROFILES
VECTOR = os.path.join(ROOT, "vectors", "lrn-d", "cases.json")


def vector():
    with open(VECTOR, "r", encoding="utf-8") as f:
        return json.load(f)


def cases():
    return vector()["cases"]


def case_named(name):
    return [c for c in cases() if c["name"] == name][0]


# ------------------------------------------------------------ the rule with resets, a second time

def judged(indexes, taps, resets=(), count_max=None):
    """Every judgement a truth list gives, as the learner logs them, with the window's first frame alongside:
    (next index, record index, label, outcome, first frame). `resets` are the indexes of the resets made;
    FULL counts the windows taken since the last one made before the judgement."""
    points = [t for t in B.judged(indexes, taps)]               # LRN-B's, without FULL: o is taken or a skip
    pending = sorted(resets)
    taken, out = [0, 0], []
    for at, j, label, o, first in points:
        while pending and pending[0] < at:                       # a reset at r: before the windows judged at r + 1
            pending.pop(0)
            taken = [0, 0]
        if o == "taken":
            if count_max is not None and taken[label] >= count_max:
                o = "full"
            else:
                taken[label] += 1
        out.append((at, j, label, o, first))
    return out


def worked(frames, indexes, taps, u, resets=(), count_max=None):
    """The update at u from the frames, the indexes and the resets' indexes alone: (counts, sums, D, peak, rows or None)."""
    chans = len(frames[0])
    low = max([r for r in resets if r < u], default=-1)
    sums = [[[0] * chans for _ in range(taps)] for _ in (0, 1)]
    counts = [0, 0]
    for at, _j, label, o, first in judged(indexes, taps, resets, count_max):
        if low < at <= u and o == "taken":
            for k in range(taps):
                for c in range(chans):
                    sums[label][k][c] += frames[first + k][c] if first + k >= 0 else 0
            counts[label] += 1
    d = [sums[1][k][c] * counts[0] - sums[0][k][c] * counts[1] for c in range(chans) for k in range(taps)]
    m = max(abs(x) for x in d)
    if m == 0:
        return counts, sums, d, 0, None
    q = [B.nearest_even(x * C.COEFF_MAX, m) for x in d]
    return counts, sums, d, m, [q[c * taps:(c + 1) * taps] for c in range(chans)]


def cleared(frames, indexes, taps, r, resets=(), count_max=None):
    """What a reset at r clears: the counts and sums an update at r would take."""
    counts, sums, _d, _m, _rows = worked(frames, indexes, taps, r, resets, count_max)
    return counts, sums


# ------------------------------------------------------------ the driver

def drive(blob, frames, truth, script, update_frames, count_bits=C.LEARN_COUNT_BITS, make=Learner):
    """`model.run.learning`'s loop with the frames as given and no injector, the reset among its operations.
    Returns (records, outcomes, learner). An operation's argument "start" is the start blob."""
    learner = make(blob, truth, update_frames, count_bits)
    ops = {"update": learner.update, "commit": learner.commit, "reset": learner.reset,
           "write_shadow": lambda a: learner.write_shadow(blob if a == "start" else a)}
    out, outcomes = [], []
    for i in range(len(frames) + 1):
        assert learner.next_index == i
        for op, argument in script.get(i, ()):
            try:
                ops[op](argument)
                outcomes.append((i, op, argument, None))
            except Refusal as e:
                outcomes.append((i, op, argument, e.name))
        if i < len(frames):
            out.append(learner.step(tuple(frames[i])))
    return out, outcomes, learner


def script_of(case):
    script = {}
    for i, op, argument in case["script"]:
        script.setdefault(i, []).append((op, argument))
    return script


def run_case(case, make=Learner, script=None):
    frames = [tuple(f) for f in case["frames"]]
    truth = [B.rec(j) for j in case["truth_indexes"]]
    return drive(B.start_blob(case["profile"], case["taps"]), frames, truth, script_of(case) if script is None else script,
                 case["update_frames"], case["count_bits"], make)


def update_at(learner, u):
    got = [x for x in learner.updates if x["u"] == u]
    assert len(got) == 1, (u, [x["u"] for x in learner.updates])
    return got[0]


def rows_or_none(update):
    return B.rows_of(update["blob"]) if update["blob"] is not None else None


# ------------------------------------------------------------ this file's own test

def test_lrn_d_support_the_rule_written_again_gives_every_hand_worked_figure():
    """The independent code is held to the hand-worked cases: every judgement, each update's counts, sums,
    D, peak and rows, what each reset made cleared, and the scores after each commit."""
    seen = 0
    for case in cases():
        taps, frames = case["taps"], case["frames"]
        count_max = (1 << case["count_bits"]) - 1
        resets = [r["r"] for r in case["resets"]]
        got = [list(t[:4]) for t in judged(case["truth_indexes"], taps, resets, count_max) if t[0] <= len(frames)]
        assert got == case["judged"], case["name"]
        for u in case["updates"]:
            counts, sums, d, m, rows = worked(frames, case["truth_indexes"], taps, u["u"], resets, count_max)
            assert list(counts) == u["counts"] and sums[0] == u["sum_label_0"] and sums[1] == u["sum_label_1"]
            assert d == u["difference"] and m == u["peak"] and rows == u["coefficients"], case["name"]
            seen += 1
        for r in case["resets"]:
            counts, sums = cleared(frames, case["truth_indexes"], taps, r["r"], resets, count_max)
            assert [list(counts), sums] == [r["counts"], r["sums"]] and r["made"] == r["r"] + 1, case["name"]
            seen += 1
        # the scores: the matched filter's own sum under the set each commit took
        commits = [o[2] for o in case["outcomes"] if o[1] == "commit" and o[3] is None]
        sets = [u["coefficients"] for u in case["updates"]]
        zero = [[0] * taps for _ in frames[0]]
        for k, at in enumerate(commits):
            end = commits[k + 1] if k + 1 < len(commits) else len(frames)
            rows = sets[k] if sets[k] is not None else zero
            want = B.scores_of(frames, rows, taps)[at:end]
            assert [s[3] for s in case["scores"][at:end]] == want and {s[1] for s in case["scores"][at:end]} == {k + 1}
        assert all(s[3] == 0 and s[1] == 0 for s in case["scores"][:commits[0]]), case["name"]
    assert seen == 8
