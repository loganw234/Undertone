"""E1F: the fabric's learner's script for stage E1, each operation's window, and the faults of a script
(tests/test_e1f_learn.py, docs/model/e1f.md).

THE WINDOWS. The update at E and the commit at c each have a window [lo, hi] of next indexes inside which every
placement gives the canonical run: the same records, outcomes and set (docs/host/lrn-c.md section 3). They are what the
card's host places and its judge holds each bracket inside. Held here:
  - on the experiment's own [0, H) (the short form's), both operations at their lo at once and at their hi at once;
  - on SMALL, each operation alone at its lo and its hi (the same run), and one index outside on each side: its
    outcome the refusal the window names, and the run another, first at the commit's record.

THE SCRIPT'S FAULTS, each against the canonical run on the short form's [0, H): E1's own hand-over at A (update time
0, the commit at E); the update a trial early; a learner that makes its update before the windows judged at its own
index. On SMALL: an update after the training's end (rule 2); the learner's counts at a run's end; the split run against
one `model.run.learning` call, under both profiles, and that equality's control.

SMALL: 8 trials (1,024 frames of training), the commit 384 frames after the update, the guard 32, update time 256, a
probe of 128 records; 96 calibration reads and 8 test trials: H = 1,536, B = 7,680, L = 8,704.
"""
import numpy as np
import pytest

from spec import constants as C
from model import learner as ML
from model import run as model_run
from model import source, weights
from learn import handover

import test_e1f_learn as T
from hw.lrnc import windows as W

SMALL = T.make_plan("small", 8, 96, 8, T.SHORT_SEED, delay=384, guard=32, probe=128)

_frames = {}


def frames_of(profile, p=SMALL):
    """The noise of a small plan, made once a profile: a list of frames."""
    key = (profile, p["name"])
    if key not in _frames:
        _frames[key] = list(source.Noise(profile, p["seed"], T.SIGMA[0], T.SIGMA[1], p["length"]))
    return _frames[key]


def experiment_frames():
    """The short form's noise, frames 0 .. H - 1, as the experiment drew it."""
    if "experiment" not in _frames:
        got, _part = T.short()
        _frames["experiment"] = [(int(v),) for v in got["noise"][:got["plan"]["A"]]]
    return _frames["experiment"]


def head_run(p, ops, placed, profile="s16x1", update_frames=None, frames=None):
    """`model.run.learning` over frames 0 .. H - 1 with the training schedule, from the blank set, operation k made at
    next index placed[k]. Returns (records, outcomes, learner)."""
    h = p["A"]
    head = [r for r in T.schedule_for(p) if r["index"] + T.TAPS <= h]
    noise = frames_of(profile, p)[:h] if frames is None else frames[:h]
    recs, _truth, outcomes, learner = model_run.learning(
        noise, head, h, T.blank_blob(profile), T.F.placed_script(ops, placed),
        p["update_frames"] if update_frames is None else update_frames, T.COUNT_BITS)
    return recs, outcomes, learner


def sets_of(learner):
    return [(u["u"], tuple(u["counts"]), u["blob"]) for u in learner.updates]


def same_run(a, b):
    """Two head runs are one run: every record, every outcome's name, every set."""
    (ra, oa, la), (rb, ob, lb) = a, b
    return ra == rb and [o[3] for o in oa] == [o[3] for o in ob] and sets_of(la) == sets_of(lb)


def same_as_experiment(run, got):
    """A head run over the short form's [0, H) is the experiment's own: its records' four fields, its outcomes' names
    and its set."""
    recs, outcomes, learner = run
    h = T.head_of(recs)
    return all(np.array_equal(h[f], got["head"][f]) for f in h) and \
        [o[3] for o in outcomes] == [o[3] for o in got["outcomes"]] and sets_of(learner) == sets_of(got["learner"])


def first_difference(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)


# ------------------------------------------------------------ the windows

def test_e1f_script_every_operation_at_its_lo_at_once_and_at_its_hi_at_once_gives_the_canonical_run():
    """On the experiment's own [0, H): lrn-c.md's EDGES test, both operations at their lo (kept in the host's order)
    and both at their hi, each against the experiment's own run."""
    got, _part = T.short()
    p = got["plan"]
    ops, wins, placed = T.the_script(p)
    low, high = W.edge_placements([dict(o, after=a) for o, a in zip(ops, placed)], wins, p["A"])
    assert (low, high) == ([0, p["update"] + p["update_frames"]], [p["update"], p["commit"]])
    for name, edge in (("lo", low), ("hi", high)):
        run = head_run(p, ops, edge, frames=experiment_frames())
        assert same_as_experiment(run, got), name
        assert [o[0] for o in run[1]] == edge and [o[3] for o in run[1]] == [None, None]
    print("E1F windows: both operations at their lo, %r, and at their hi, %r: the canonical run" % (low, high))


def test_e1f_script_on_small_each_operation_alone_inside_its_window_gives_the_canonical_run():
    ops, wins, placed = T.the_script(SMALL)
    assert [tuple(w) for w in wins] == [(0, 1024), (1280, 1408)] and placed == [0, 1312]
    canonical = head_run(SMALL, ops, placed)
    assert [o[3] for o in canonical[1]] == [None, None] and len(canonical[2].updates) == 1
    moved = 0
    for k in range(len(ops)):
        for at in sorted(set(wins[k]) - {placed[k]}):
            run = head_run(SMALL, ops, placed[:k] + [at] + placed[k + 1:])
            assert same_run(run, canonical), (k, ops[k], at)
            moved += 1
    print("E1F windows on SMALL: %d placements at an operation's lo or hi, each the canonical run" % moved)
    assert moved == 3, "every edge but the update's lo, which is its placement"


OUTSIDE = {("update", "high"): "SWAP_INDEX", ("commit", "low"): "UPDATE_UNFINISHED", ("commit", "high"): "SWAP_INDEX"}


def test_e1f_script_control_on_small_each_operation_one_index_outside_its_window_is_refused_and_another_run():
    """Each operation alone at lo - 1 and at hi + 1: refused by the name its window names, and the run another, first at
    the commit's record. The update's lo is 0: it has no below."""
    ops, wins, placed = T.the_script(SMALL)
    canonical = head_run(SMALL, ops, placed)
    c = SMALL["commit"]
    tried = []
    for k, (o, (lo, hi)) in enumerate(zip(ops, wins)):
        for side, at in (("low", lo - 1), ("high", hi + 1)):
            if at < 0:
                continue
            run = head_run(SMALL, ops, placed[:k] + [at] + placed[k + 1:])
            mine = [x for x in run[1] if (x[0], x[1], x[2]) == (at, o["op"], o["arg"])]
            assert len(mine) == 1, (k, o, side)
            name = mine[0][3]
            assert name == OUTSIDE[(o["op"], side)], (k, o, side, name)
            first = first_difference(run[0], canonical[0])
            field = [f for f in ("index", "epoch", "flags", "score") if run[0][first][f] != canonical[0][first][f]]
            assert first == c, (k, o, side, first)
            tried.append((k, o["op"], side, at, name, first, field))
    for k, op, side, at, name, first, field in tried:
        print("CONTROL E1F windows on SMALL: operation %d (%s) at %d, %s its window: %s; the run differs first at %d, "
              "in %s" % (k, op, at, "below" if side == "low" else "above", name, first, field))
    assert len(tried) == 3


# ------------------------------------------------------------ the script's faults, on the experiment's stretch

def test_e1f_script_control_e1s_hand_over_at_a_differs_exactly_between_the_update_and_the_commit():
    """E1's own flow: update time 0 and the commit at E itself. The set is the same; the records differ in exactly the
    8,192 records [E, c), each in its epoch, and nowhere else."""
    got, _part = T.short()
    p = got["plan"]
    ops = [{"op": "update", "arg": p["update"]}, {"op": "commit", "arg": p["update"]}]
    recs, outcomes, learner = head_run(p, ops, [0, p["update"]], update_frames=0, frames=experiment_frames())
    assert [o[3] for o in outcomes] == [None, None]
    assert sets_of(learner) == sets_of(got["learner"]), "the same set: the commit's delay changes no set"
    h = T.head_of(recs)
    differ = np.flatnonzero((h["epoch"] != got["head"]["epoch"]) | (h["score"] != got["head"]["score"])
                            | (h["index"] != got["head"]["index"]) | (h["flags"] != got["head"]["flags"])).tolist()
    assert differ == list(range(p["update"], p["commit"])) and len(differ) == T.DELAY
    assert all(recs[i]["epoch"] == got["head"]["epoch"][i] + 1 for i in differ)
    print("CONTROL E1F E1's hand-over at A: the records differ at %d records, exactly [%d, %d) (epoch %d where the "
          "fabric's run has %d); the set and every record from %d on the same"
          % (len(differ), differ[0], differ[-1] + 1, recs[differ[0]]["epoch"], got["head"]["epoch"][differ[0]],
             p["commit"]))


def test_e1f_script_control_the_update_a_trial_early_makes_another_set_seen_first_at_the_commit():
    """The update at E - 128, the card's control s-moved: the last record's two windows are judged after it, so its set
    is of N - 1 records a label, another blob; the records first differ at the commit, in the score."""
    got, part = T.short()
    p = got["plan"]
    ops = T.operations(p, u=p["update"] - T.SPACING)
    wins = T.windows(p, ops)
    _o, _w, placed = T.the_script(p)
    assert wins[1][0] <= placed[1] <= wins[1][1], "the canonical placements are inside the moved script's windows"
    recs, outcomes, learner = head_run(p, ops, placed, frames=experiment_frames())
    assert [o[3] for o in outcomes] == [None, None] and learner.updates[0]["counts"] == (1023, 1023)
    sha = weights.unpack(learner.updates[0]["blob"])["sha256"]
    h = T.head_of(recs)
    first = int(np.flatnonzero(h["score"] != got["head"]["score"])[0])
    assert sha != part["blob_sha256"] and first == p["commit"]
    assert np.array_equal(h["epoch"], got["head"]["epoch"]), "the epochs are the same: only the set differs"
    print("CONTROL E1F the update a trial early, at %d: counts %s, blob %s... where the named set's is %s...; the "
          "records first differ at %d, in the score (%d where the experiment's is %d)"
          % (p["update"] - T.SPACING, learner.updates[0]["counts"], sha[:12], part["blob_sha256"][:12], first,
             recs[first]["score"], got["head"]["score"][first]))


class UpdateFirst(ML.Learner):
    """A learner that makes its update before the windows judged at its own index (LRN-B's control 2): at u, the last
    record's label-1 window is not yet in the sums."""

    def _at(self, n):
        if self._reset is not None and self._reset_due(n):
            self._clear()
        if self._update is not None and not self._update["made"] and self._update["u"] == n:
            self._make()
        for j, p, q, label in self._due.pop(n, ()):
            self._judge(n, j, p, q, label)
        if self._update is not None and self._update["made"] and self._update["finish"] == n:
            self._finish()


def test_e1f_script_control_an_update_made_before_its_indexs_windows_makes_another_set():
    got, part = T.short()
    p = got["plan"]
    ops, _wins, placed = T.the_script(p)
    head = [r for r in T.schedule_for(p) if r["index"] < p["A"]]
    run = W.run_script(T.PROFILE, p["seed"], T.SIGMA, p["A"], head, T.blank_blob(),
                       [dict(o, after=a) for o, a in zip(ops, placed)], placed, p["update_frames"], T.COUNT_BITS,
                       learner_class=UpdateFirst)
    u = run["learner"].updates[0]
    sha = weights.unpack(u["blob"])["sha256"]
    print("CONTROL E1F an update made before the windows of its index: counts %s, blob %s... where the named set's is "
          "%s... (counts %s)" % (u["counts"], sha[:12], part["blob_sha256"][:12], tuple(got["learner"].updates[0]["counts"])))
    assert run["outcomes"] == [None, None] and u["counts"] == (1024, 1023) and sha != part["blob_sha256"]
    assert sha != part["trainer_sha256"], "and not E1's trainer's either: the trainer's equality would fail"


# ------------------------------------------------------------ rule 2's control, the end counts, and the split, on SMALL

def whole_run(profile, p, script, schedule=None):
    """One `model.run.learning` call over the whole small stream, with every truth record, as the card's learner has."""
    schedule = T.schedule_for(p) if schedule is None else schedule
    return model_run.learning(frames_of(profile, p), schedule, p["length"], T.blank_blob(profile), script,
                              p["update_frames"], T.COUNT_BITS)


def test_control_comparison_rules__e1f_rule_2_an_update_after_the_trainings_end_is_not_as_stated():
    """On SMALL, one `learning` call over the whole stream, its learner given every truth record as the card's is: a
    second update at B + 192 takes the training's windows, the first test trial's two and the second trial's label 0,
    judged at B + 192 itself. The judge's run reasons name it."""
    ops, _wins, placed = T.the_script(SMALL)
    at = SMALL["B"] + 192
    script = T.F.placed_script(ops + [{"op": "update", "arg": at}], placed + [SMALL["B"]])
    recs, _truth, outcomes, learner = whole_run("s16x1", SMALL, script)
    assert outcomes[-1] == (SMALL["B"], "update", at, None)
    last = learner.updates[-1]
    n = SMALL["trained_on"]
    assert (last["u"], last["counts"]) == (at, (n + 2, n + 1)), "the training's windows, and held-out ones"
    got = {"head": T.head_of(recs[:SMALL["A"]]), "outcomes": outcomes, "learner": learner,
           "held_out_epochs": [T.LEARNED_EPOCH]}
    reasons = T.run_reasons(SMALL, T.run_facts(SMALL, got))
    print("CONTROL E1F rule 2: an update at %d, after the training's end at %d, takes %s; the judge: %s"
          % (at, SMALL["training_end"], last["counts"], [x[:90] for x in reasons]))
    assert any(x.startswith("the run: updates is") for x in reasons)
    assert any(x.startswith("the run: outcomes is") for x in reasons)
    assert any(x.startswith("the run: learner_counts is") for x in reasons)


def test_e1f_script_the_learners_registers_at_a_runs_end_are_the_window_rules():
    """For the card's expectations: a learner given every truth record, as the card's is, ends with each count the
    training's N and every test trial's n, nothing skipped, one set made. Given the training's truth alone, as the
    software run's and the full form's first card piece are, N."""
    ops, _wins, placed = T.the_script(SMALL)
    _recs, _truth, _outcomes, learner = whole_run("s16x1", SMALL, T.F.placed_script(ops, placed))
    each = SMALL["trained_on"] + SMALL["n"]
    assert learner.counters() == {"lrn_count0": each, "lrn_count1": each, "lrn_skip_start": 0, "lrn_skip_busy": 0,
                                  "lrn_skip_full": 0, "lrn_made": 1, "lrn_unmade": 0, "lrn_early": 0}
    assert learner.status() == {"named": 0, "running": 0, "made": 1, "unmade": 0}
    got, part = T.short()
    assert got["learner"].counters()["lrn_count0"] == got["learner"].counters()["lrn_count1"] == 1024
    assert part["learner_counts"] == [1024, 1024]
    print("E1F the learner's end: on SMALL with every truth record, counts %d and %d, made 1; the short form's learner "
          "given the training's truth, counts 1024" % (each, each))


def start_blob_of(profile):
    return T.blank_blob(profile)


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_e1f_script_the_split_run_is_one_learning_call(profile):
    """`test_e2f_drift.split_run`, which E1F's `measure` calls: `learning` over frames 0 .. H - 1 and then the same core
    alone, against one `learning` call over the whole stream: every record, every outcome, the set."""
    ops, _wins, placed = T.the_script(SMALL)
    script = T.F.placed_script(ops, placed)
    recs, truth, outcomes, learner = whole_run(profile, SMALL, script)
    held = []
    run = T.F.split_run(profile, SMALL, T.schedule_for(SMALL), start_blob_of(profile), script, SMALL["update_frames"],
                        lambda f: None, lambda f, r: held.append(r))
    assert len(run["records"]) == SMALL["A"] and len(held) == SMALL["length"] - SMALL["A"]
    assert tuple(run["records"]) + tuple(held) == recs and run["outcomes"] == outcomes
    assert sets_of(run["learner"]) == sets_of(learner) and len(run["learner"].updates) == 1
    assert run["truth"] == list(truth)
    assert {r["epoch"] for r in held} == {T.LEARNED_EPOCH} and len({r["score"] for r in held}) > 0.9 * len(held)
    assert {r["score"] for r in run["records"][:SMALL["commit"]]} == {0}, "blank to the commit"


def test_e1f_script_control_a_split_whose_first_test_trial_is_a_frame_late_differs_where_its_set_says():
    """The split's equality can fail: the first held-out trial handed a frame late moves e0's samples by one from B + 64
    on. The first record that differs is the first at or after B whose window puts a nonzero coefficient of the named
    set on a differing frame, worked here from the set."""
    ops, _wins, placed = T.the_script(SMALL)
    script = T.F.placed_script(ops, placed)
    recs, _truth, _outcomes, learner = whole_run("s16x1", SMALL, script)
    late = [dict(r, index=r["index"] + 1) if r["index"] == SMALL["B"] + 64 else r for r in T.schedule_for(SMALL)]
    held = []
    T.F.split_run("s16x1", SMALL, late, T.blank_blob(), script, SMALL["update_frames"], lambda f: None,
                  lambda f, r: held.append(r))
    first = first_difference(held, recs[SMALL["A"]:]) + SMALL["A"]
    coeffs = handover.coefficients(learner.updates[-1]["blob"])[0]
    e0 = C.PULSES["e0"]
    b = SMALL["B"]
    delta = {b + 64 + k: e0[k] - (e0[k - 1] if k else 0) for k in range(64)}
    delta[b + 128] = -e0[63]
    want = next(n for n in range(b, b + 200) if sum(coeffs[k] * delta.get(n - 63 + k, 0) for k in range(64)) != 0)
    print("CONTROL E1F the split: the first test trial a frame late differs first at record %d, where the named set and "
          "the moved samples predict %d (B = %d)" % (first, want, b))
    assert first == want
