"""E2F: the reset learner's script, each operation's window, and the faults of a script, for stage E2 cast for the
fabric's learner (tests/test_e2f_drift.py, docs/model/e2f.md).

THE WINDOWS. Each of the 34 operations has a window [lo, hi] of next indexes inside which every placement gives the
canonical run: the same records, outcomes, sets and resets (docs/host/lrn-c.md section 3, with the reset's rule of
test_e2f_drift.windows). They are what the card's host places and its judge holds each bracket inside. Held here:
  - the table of the design (the round's ledger, E2F.md 10:55), worked by a script that imports nothing of the tree,
    cell by cell against `windows` and `afters`;
  - on the experiment's own training stretch, every operation at its lo at once and at its hi at once;
  - on SMALL, the same script at four trials a block, each operation alone at its lo and its hi (the same run), and
    one index outside, on each side (its outcome the refusal its window names, and the run another, first at the
    record the design predicts).

THE SCRIPT'S FAULTS, each against the canonical run on the experiment's training stretch: E2's commits at the block's
end (update time 0); each reset left out; each a block late. And on SMALL: the reset's argument at u - 1, u + 63 and
u + 64; an update after the training's end (rule 2); the split run against one `model.run.learning` call, under
both profiles, and that equality's control.

SMALL: 16 blocks of 4 trials (512 frames), the resets before blocks 4 and 12, the commit 384 frames after its update,
the guard 32, update time 256; one block after training; 16 calibration reads and 8 test trials: 10,752 frames.
"""
import numpy as np
import pytest

from spec import constants as C
from model import inject, source, weights
from model import run as model_run
from model.detector import Core
from learn import handover

import test_e2l_drift as E2
import test_e2f_drift as T
from hw.lrnc import windows as W

SMALL = T.make_plan("small", 4, 16, 8, T.SHORT_SEED, delay=384, guard=32)

# The design's table (the round's ledger, E2F.md 10:55), worked by design_numbers.py, which imports nothing of the tree:
# (operation, argument, after, lo, hi).
TABLE = (
    ("update", 16384, 0, 0, 16384), ("commit", 24576, 17664, 16640, 24576),
    ("update", 32768, 25601, 24577, 32768), ("commit", 40960, 34048, 33024, 40960),
    ("update", 49152, 41985, 40961, 49152), ("commit", 57344, 50432, 49408, 57344),
    ("update", 65536, 58369, 57345, 65536), ("reset", 65536, 58369, 0, 65536), ("commit", 73728, 66816, 65792, 73728),
    ("update", 81920, 74753, 73729, 81920), ("commit", 90112, 83200, 82176, 90112),
    ("update", 98304, 91137, 90113, 98304), ("commit", 106496, 99584, 98560, 106496),
    ("update", 114688, 107521, 106497, 114688), ("commit", 122880, 115968, 114944, 122880),
    ("update", 131072, 123905, 122881, 131072), ("commit", 139264, 132352, 131328, 139264),
    ("update", 147456, 140289, 139265, 147456), ("commit", 155648, 148736, 147712, 155648),
    ("update", 163840, 156673, 155649, 163840), ("commit", 172032, 165120, 164096, 172032),
    ("update", 180224, 173057, 172033, 180224), ("commit", 188416, 181504, 180480, 188416),
    ("update", 196608, 189441, 188417, 196608), ("reset", 196608, 189441, 65537, 196608),
    ("commit", 204800, 197888, 196864, 204800),
    ("update", 212992, 205825, 204801, 212992), ("commit", 221184, 214272, 213248, 221184),
    ("update", 229376, 222209, 221185, 229376), ("commit", 237568, 230656, 229632, 237568),
    ("update", 245760, 238593, 237569, 245760), ("commit", 253952, 247040, 246016, 253952),
    ("update", 262144, 254977, 253953, 262144), ("commit", 270336, 263424, 262400, 270336),
)

OUTSIDE = {("update", "low"): "SWAP_PENDING", ("update", "high"): "SWAP_INDEX", ("commit", "low"): "UPDATE_UNFINISHED",
           ("commit", "high"): "SWAP_INDEX", ("reset", "low"): "RESET_PENDING", ("reset", "high"): "SWAP_INDEX"}


def start_blob(profile):
    channels = C.PROFILES[profile]["channels"]
    return weights.matched_filter(profile, C.PULSES["e0"], tuple(range(1, channels + 1)))


_frames = {}


def frames_of(profile, p=SMALL):
    """The noise of a small plan, made once a profile: a list of frames."""
    key = (profile, p["name"])
    if key not in _frames:
        _frames[key] = list(source.Noise(profile, p["seed"], T.SIGMA[0], T.SIGMA[1], p["length"]))
    return _frames[key]


def head_run(p, ops, placed, profile="s16x1", update_frames=None, frames=None, blob=None, end=None):
    """`model.run.learning` over frames 0 .. H - 1 with the training schedule: what every window, set and outcome is
    decided in. With `end`, frames 0 .. end - 1 only: a record depends on no later frame, so its records are the full
    run's first `end`. Returns (records, outcomes, learner)."""
    h = p["A"] if end is None else end
    head = [r for r in E2.schedule_for(p) if r["index"] + T.TAPS <= h]
    noise = frames_of(profile, p)[:h] if frames is None else frames
    kept = [(o, at) for o, at in zip(ops, placed) if at <= h]
    recs, _truth, outcomes, learner = model_run.learning(
        noise, head, h, start_blob(profile) if blob is None else blob,
        T.placed_script([o for o, _at in kept], [at for _o, at in kept]),
        p["update_frames"] if update_frames is None else update_frames, T.COUNT_BITS)
    return recs, outcomes, learner


def experiment_frames():
    """The short form's noise, frames 0 .. H - 1, as the experiment drew it."""
    if "experiment" not in _frames:
        got, _part = T.short()
        _frames["experiment"] = [(int(v),) for v in got["noise"][:got["plan"]["A"]]]
    return _frames["experiment"]


def sets_of(learner):
    return [(u["u"], tuple(u["counts"]), u["blob"]) for u in learner.updates]


def resets_of(learner):
    return [(x["r"], x["made"], x["counts"]) for x in learner.resets]


def same_run(a, b, resets=True):
    """Two head runs are one run: every record, every outcome's name, every set, and every reset's index, the index it
    was made at and the counts it cleared. With `resets` False, only what each reset cleared: two arguments of one run
    are made at two indexes."""
    (ra, oa, la), (rb, ob, lb) = a, b
    cleared = resets_of if resets else (lambda learner: [(x["counts"], x["sums"]) for x in learner.resets])
    return ra == rb and [o[3] for o in oa] == [o[3] for o in ob] and sets_of(la) == sets_of(lb) and cleared(la) == cleared(lb)


def first_difference(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None)


# ------------------------------------------------------------ the windows

def test_e2f_script_the_windows_and_placements_are_the_designs_table():
    p = T.plan("short")
    ops, wins, placed = T.the_script(p)
    got = tuple((o["op"], o["arg"], at, lo, hi) for o, at, (lo, hi) in zip(ops, placed, wins))
    assert got == TABLE, [x for x in zip(got, TABLE) if x[0] != x[1]][:3]
    assert len(ops) == 34 and [o["op"] for o in ops].count("reset") == 2
    margins = W.margins([dict(o, after=a) for o, a in zip(ops, placed)], wins)
    assert min(margins) == 6912 and sorted(set(margins)) == [6912, 7167, 16384]
    assert T.plan("full")["updates"] == p["updates"] and T.windows(T.plan("full")) == wins, "both forms, one script"
    print("E2F windows: 34 operations; margins %s; the least %d frames" % (sorted(set(margins)), min(margins)))


def test_e2f_script_every_operation_at_its_lo_at_once_and_at_its_hi_at_once_gives_the_canonical_run():
    """On the experiment's own training stretch: lrn-c.md's EDGES test, every operation at its lo (kept in the host's
    order) and every one at its hi, each against the canonical run."""
    got, _part = T.short()
    p = got["plan"]
    ops, wins, placed = T.the_script(p)
    canonical = (got["records"], got["outcomes"], got["learner"])
    low, high = W.edge_placements([dict(o, after=a) for o, a in zip(ops, placed)], wins, p["A"])
    frames = experiment_frames()
    for name, edge in (("lo", low), ("hi", high)):
        run = head_run(p, ops, edge, frames=frames, blob=E2.facts()["frozen_blob"])
        assert same_run(run, canonical), name
        assert [o[0] for o in run[1]] == edge and [o[3] for o in run[1]] == [None] * len(ops)
    print("E2F windows: every operation at its lo at once, %d to %d, and at its hi at once, %d to %d: the canonical run"
          % (low[0], low[-1], high[0], high[-1]))


ALONE = (0, 1, 6, 7, 8, 23, 24, 25, 32, 33)    # the first block's, the two reset blocks' and the last block's operations


def test_e2f_script_on_small_each_operation_alone_inside_its_window_gives_the_canonical_run():
    """The operations of the first block, of the two blocks with a reset and of the last block, each alone at its lo
    and at its hi, out of the host's order where its window allows (a reset at its own lo, 0 and the first reset's index
    + 1): the canonical run. Every operation at once at its lo, and at once at its hi, is the edge test's."""
    ops, wins, placed = T.the_script(SMALL)
    canonical = head_run(SMALL, ops, placed)
    assert [o[3] for o in canonical[1]] == [None] * len(ops) and len(canonical[2].updates) == 16
    moved = 0
    for k in ALONE:
        for at in sorted(set(wins[k]) - {placed[k]}):
            run = head_run(SMALL, ops, placed[:k] + [at] + placed[k + 1:])
            assert same_run(run, canonical), (k, ops[k], at)
            moved += 1
    print("E2F windows on SMALL: %d placements at an operation's lo or hi, each the canonical run" % moved)
    assert moved == 2 * len(ALONE) - 1, "every one moved but the first update, whose lo is its placement"


def test_e2f_script_control_on_small_each_operation_one_index_outside_its_window_is_refused_and_another_run():
    """Each operation alone at lo - 1 and at hi + 1: refused by the name its window names, and the run another, first at
    the record the design predicts: an update or a commit refused, at its commit's index; a reset refused, at the next
    commit's."""
    ops, wins, placed = T.the_script(SMALL)
    canonical = head_run(SMALL, ops, placed)
    commits = SMALL["commits"]
    tried = []
    for k, (o, (lo, hi)) in enumerate(zip(ops, wins)):
        t = SMALL["updates"].index(o["arg"]) if o["op"] in ("update", "reset") else commits.index(o["arg"])
        for side, at in (("low", lo - 1), ("high", hi + 1)):
            if at < 0:
                continue                    # the first update and the first reset: lo is 0, the host's order bounds them
            want = commits[t + 1] if o["op"] == "reset" else commits[t]
            run = head_run(SMALL, ops, placed[:k] + [at] + placed[k + 1:], end=want + 1)
            mine = [x for x in run[1] if (x[0], x[1], x[2]) == (at, o["op"], o["arg"])]   # outcomes are in the order made
            assert len(mine) == 1, (k, o, side)
            name = mine[0][3]
            assert name == OUTSIDE[(o["op"], side)], (k, o, side, name)
            first = first_difference(run[0], canonical[0])
            field = None if first is None else [f for f in ("index", "epoch", "flags", "score")
                                                if run[0][first][f] != canonical[0][first][f]]
            assert first == want, (k, o, side, first, want)
            tried.append((k, o["op"], side, at, name, first, field))
    for k, op, side, at, name, first, field in tried:
        print("CONTROL E2F windows on SMALL: operation %d (%s) at %d, %s its window: %s; the run differs first at %d, in %s"
              % (k, op, at, "below" if side == "low" else "above", name, first, field))
    assert len(tried) == 2 * len(ops) - 2


def test_e2f_script_on_small_the_resets_argument_from_u_to_u_plus_63_is_one_run():
    """The reset with the update at u = u_t: the first window judged after the seam is at u + 64, so every argument
    from u to u + 63 gives one run. At u - 1 the window judged at u is the new sums' first, and update(u) takes (0, 1),
    unmade; at u + 64 the window judged at u + 64 is cleared, and the next update takes one label-0 window fewer."""
    ops, wins, placed = T.the_script(SMALL)
    canonical = head_run(SMALL, ops, placed)
    resets = [k for k, o in enumerate(ops) if o["op"] == "reset"]

    def with_argument(k, r):
        return head_run(SMALL, ops[:k] + [dict(ops[k], arg=r)] + ops[k + 1:], placed)
    per_block = SMALL["block_trials"]
    for k in resets:
        u = ops[k]["arg"]
        t = SMALL["updates"].index(u)
        assert same_run(with_argument(k, u + 63), canonical, resets=False), (k, u + 63)
        assert not same_run(with_argument(k, u + 64), canonical, resets=False), (k, u + 64)
        early, late = with_argument(k, u - 1), with_argument(k, u + 64)
        assert (early[2].updates[t]["counts"], early[2].updates[t]["outcome"]) == ((0, 1), "unmade"), k
        assert late[2].updates[t]["counts"] == canonical[2].updates[t]["counts"]
        assert late[2].updates[t + 1]["counts"] == (per_block - 1, per_block), k
        print("CONTROL E2F the reset's argument, the reset at %d: at %d update(%d) takes %s, %s; at %d the canonical run; "
              "at %d update(%d) takes %s" % (u, u - 1, u, early[2].updates[t]["counts"], early[2].updates[t]["outcome"],
                                              u + 63, u + 64, SMALL["updates"][t + 1], late[2].updates[t + 1]["counts"]))


# ------------------------------------------------------------ the script's faults, on the experiment's stretch

def test_e2f_script_control_e2s_commits_at_the_blocks_end_differ_exactly_between_each_update_and_its_commit():
    """E2's own form: update time 0 and each commit at its update's index. Every set is the same; the records differ in
    exactly the 16 stretches [u_t, c_t), 131,072 records, each in its epoch, and nowhere else."""
    got, _part = T.short()
    p = got["plan"]
    ops = [dict(o, arg=o["arg"] - p["delay"]) if o["op"] == "commit" else o for o in T.operations(p)]
    placed = [o["arg"] for o in ops]
    recs, outcomes, learner = head_run(p, ops, placed, update_frames=0, frames=experiment_frames(), blob=E2.facts()["frozen_blob"])
    assert [o[3] for o in outcomes] == [None] * len(ops)
    assert sets_of(learner) == sets_of(got["learner"]), "the sets are the same: the commits' delay changes no set"
    differ = [i for i, (x, y) in enumerate(zip(recs, got["records"])) if x != y]
    want = [i for u, c in zip(p["updates"], p["commits"]) for i in range(u, c)]
    assert differ == want and len(differ) == 16 * 8192
    assert all(recs[i]["epoch"] == got["records"][i]["epoch"] + 1 for i in differ)
    assert recs[p["commits"][-1]:] == got["records"][p["commits"][-1]:], "from the last commit on, the probe included, equal"
    print("CONTROL E2F E2's commits at the block's end: the records differ at %d records, exactly [u_t, c_t) for the 16 "
          "updates, the first at %d (epoch %d where the fabric's run has %d); every set and every record from %d on the same"
          % (len(differ), differ[0], recs[differ[0]]["epoch"], got["records"][differ[0]]["epoch"], p["commits"][-1]))


@pytest.mark.parametrize("fault", ["the second reset left out", "the second reset a block late", "the first reset left out",
                                   "the first reset a block late"])
def test_e2f_script_control_a_reset_left_out_or_a_block_late(fault):
    """The second reset's faults change the named set; the first's do not (the second reset clears every block before
    block 12), and show in the records from c_4 to c_12 - 1 and in the curve's g = 0 to 4."""
    got, part = T.short()
    p = got["plan"]
    ops = T.operations(p)
    first, second = [k for k, o in enumerate(ops) if o["op"] == "reset"]
    k = second if "second" in fault else first
    _ops, _wins, placed = T.the_script(p)
    if "left out" in fault:
        ops2, placed2 = ops[:k] + ops[k + 1:], placed[:k] + placed[k + 1:]
    else:
        late = p["updates"][p["updates"].index(ops[k]["arg"]) + 1]
        ops2, placed2 = ops[:k] + [dict(ops[k], arg=late)] + ops[k + 1:], placed
    recs, outcomes, learner = head_run(p, ops2, placed2, frames=experiment_frames(), blob=E2.facts()["frozen_blob"])
    assert [o[3] for o in outcomes] == [None] * len(ops2)
    named = weights.unpack(learner.updates[-1]["blob"])["sha256"]
    curve = [weights.unpack(learner.updates[t]["blob"])["sha256"] == T.find(part, T.MODEL, t - 7)["blob_sha256"]
             for t in T.JUDGED]
    differ = first_difference(recs, got["records"])
    c4, c12 = p["commits"][4], p["commits"][12]
    if "second" in fault:
        assert named != T.find(part, T.MODEL, 8)["blob_sha256"] and differ == c12
        assert recs[:c12] == got["records"][:c12] and recs[c12]["score"] != got["records"][c12]["score"]
    else:
        assert named == T.find(part, T.MODEL, 8)["blob_sha256"], "the named set is the same blob"
        assert differ == c4 and recs[c12:] == got["records"][c12:], "the records differ from c_4 and agree again from c_12"
        assert curve == [False] * 5 + [True] * 4, "the curve's g = 0 to 4 are other sets"
    print("CONTROL E2F %s: the named set %s; the records first differ at %s%s; the curve's sets equal at g = %s"
          % (fault, "the same blob" if named == T.find(part, T.MODEL, 8)["blob_sha256"] else "another blob (%s...)" % named[:12],
             differ, "" if "second" in fault else ", and agree again from %d" % c12, [g for g, same in enumerate(curve) if same]))


# ------------------------------------------------------------ rule 2's control, and the split, on SMALL

def whole_run(profile, p, script, schedule=None):
    """One `model.run.learning` call over the whole small stream, with every truth record."""
    schedule = E2.schedule_for(p) if schedule is None else schedule
    return model_run.learning(frames_of(profile, p), schedule, p["length"], start_blob(profile), script,
                              p["update_frames"], T.COUNT_BITS)


def test_control_comparison_rules__e2f_rule_2_an_update_after_the_trainings_end_is_not_as_stated():
    """On SMALL, one `learning` call over the whole stream, its learner given every truth record as the card's is: a
    17th update at B + 192 takes blocks 12 to 15's windows, the first test trial's two, and the second trial's label 0,
    judged at B + 192 itself. The judge's run reasons name it."""
    ops, _wins, placed = T.the_script(SMALL)
    at = SMALL["B"] + 192
    script = T.placed_script(ops + [{"op": "update", "arg": at}], placed + [SMALL["B"]])
    recs, truth, outcomes, learner = whole_run("s16x1", SMALL, script)
    assert outcomes[-1] == (SMALL["B"], "update", at, None)
    last = learner.updates[-1]
    per = SMALL["block_trials"]
    assert (last["u"], last["counts"]) == (at, (4 * per + 2, 4 * per + 1)), "blocks 12 to 15's windows, and held-out ones"
    got = {"records": recs[:SMALL["A"]], "outcomes": outcomes, "learner": learner, "held_out_epochs": [16]}
    reasons = T.run_reasons(SMALL, T.run_facts(SMALL, got))
    print("CONTROL E2F rule 2: an update at %d, after the training's end at %d, takes %s; the judge: %s"
          % (at, SMALL["training_end"], last["counts"], [x[:90] for x in reasons]))
    assert any(x.startswith("the run: updates is") for x in reasons)
    assert any(x.startswith("the run: outcomes is") for x in reasons)


def test_e2f_script_the_learners_registers_at_a_runs_end_are_the_window_rules():
    """For parcel E2C's expectations: a learner given every truth record, as the card's is, ends with each count the
    windows of blocks 12 to 15 and of every test trial (4 b + n, b trials a block), nothing skipped, 16 sets made, no
    reset named. At the short form's size 4 x 128 + 4,000 = 4,512; given the training's truth alone, as the full run's
    first piece is, 4 b = 512."""
    ops, _wins, placed = T.the_script(SMALL)
    _recs, _truth, _outcomes, learner = whole_run("s16x1", SMALL, T.placed_script(ops, placed))
    each = 4 * SMALL["block_trials"] + SMALL["n"]
    assert learner.counters() == {"lrn_count0": each, "lrn_count1": each, "lrn_skip_start": 0, "lrn_skip_busy": 0,
                                  "lrn_skip_full": 0, "lrn_made": 16, "lrn_unmade": 0, "lrn_early": 0}
    assert learner.reset_status() == {"reset_named": 0} and learner.reset_at is None and len(learner.resets) == 2
    got, _part = T.short()
    assert got["learner"].counters()["lrn_count0"] == got["learner"].counters()["lrn_count1"] == 4 * T.BLOCK_TRIALS
    print("E2F the learner's end: on SMALL with every truth record, counts %d and %d, made %d; the short form's learner "
          "given the training's truth, counts %d" % (each, each, 16, 4 * T.BLOCK_TRIALS))


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_e2f_script_the_split_run_is_one_learning_call(profile):
    """`test_e2f_drift.split_run`, `learning` over frames 0 .. H - 1 and then the same core alone, against one
    `learning` call over the whole stream: every record, every outcome, every set and reset."""
    ops, _wins, placed = T.the_script(SMALL)
    script = T.placed_script(ops, placed)
    recs, _truth, outcomes, learner = whole_run(profile, SMALL, script)
    held = []
    run = T.split_run(profile, SMALL, E2.schedule_for(SMALL), start_blob(profile), script, SMALL["update_frames"],
                      lambda f: None, lambda f, r: held.append(r))
    assert len(run["records"]) == SMALL["A"] and len(held) == SMALL["length"] - SMALL["A"]
    assert tuple(run["records"]) + tuple(held) == recs and run["outcomes"] == outcomes
    assert sets_of(run["learner"]) == sets_of(learner)[:len(run["learner"].updates)] and len(run["learner"].updates) == 16
    assert resets_of(run["learner"]) == resets_of(learner) and run["truth"] == list(_truth)
    assert {r["epoch"] for r in held} == {16} and len({r["score"] for r in held}) > 0.9 * len(held)


def test_e2f_script_control_a_split_whose_first_test_trial_is_a_frame_late_differs_where_its_set_says():
    """The split's equality can fail: the first held-out trial handed a frame late moves e1's samples by one from B + 64
    on. e1's sample 0 is 0, so the first frame that differs is B + 65; the first record that differs is the first at or
    after it whose window puts a nonzero coefficient of the final set on a differing frame, worked here from the set."""
    ops, _wins, placed = T.the_script(SMALL)
    script = T.placed_script(ops, placed)
    recs, _truth, _outcomes, learner = whole_run("s16x1", SMALL, script)
    late = [dict(r, index=r["index"] + 1) if r["index"] == SMALL["B"] + 64 else r for r in E2.schedule_for(SMALL)]
    held = []
    T.split_run("s16x1", SMALL, late, start_blob("s16x1"), script, SMALL["update_frames"], lambda f: None,
                lambda f, r: held.append(r))
    first = first_difference(held, recs[SMALL["A"]:]) + SMALL["A"]
    coeffs = handover.coefficients(learner.updates[-1]["blob"])[0]
    e1 = C.PULSES["e1"]
    b = SMALL["B"]
    delta = {b + 64 + k: e1[k] - (e1[k - 1] if k else 0) for k in range(64)}
    delta[b + 128] = -e1[63]
    want = next(n for n in range(b, b + 200) if sum(coeffs[k] * delta.get(n - 63 + k, 0) for k in range(64)) != 0)
    assert e1[0] == 0 and min(i for i, d in delta.items() if d) == b + 65
    print("CONTROL E2F the split: the first test trial a frame late differs first at record %d, where the final set and "
          "the moved samples predict %d (B = %d)" % (first, want, b))
    assert first == want
