"""EW: the card's side of E1W and E2W, its first part (hw/ew/ew.py; docs/host/ew.md): the layouts, the scripts with
the learner's order, the cut, the runs, and the learner's run loop.

THE STATED LAYOUTS, from each plan and, for E2W, its committed listing (vectors/ew/recordings.json), no recording read:
  e2w short  s-learner, frames 0 to L = 1,761,280, 61 recordings, its 9,632 truth records; s-frozen, s-whitened and the
             control s-changed, each H = 737,280 to L, 1,024,000 frames, 16 recordings, 4,000 truth records:
             4,833,280 frames in all;
  e2w full   f-learner-p0, frames 0 to B = 7,137,280, 145 recordings, 5,632 truth records; f-named-p1 at epoch 44, and
             f-frozen and f-whitened at p0 (H to B, 100 recordings, no truth record) and p1 (B to L, 100 recordings,
             50,000 truth records), 6,400,000 frames each; and f-learner0-p0, v1.0's learner on the learner's piece
             with the order 0 (R6): 46,274,560 frames in all;
  e1w        E1F's layout of each form (hw/e1f/e1f.py), E1W's seed in its plan, every learner script with the order 2
             first, and nothing else changed.
Every learner script begins with ("order", p) at next index 0; E2W's two scripts are one script but for that order.

CONTROL C5 OF THE DESIGN (the ledger, 05:59): the full form's second bound moved to H + 112 x 64,000 = 7,905,280, a
recording's first frame on the grid, makes the learner's piece longer than one segment holds beside its replay,
7,894,923 frames: PIECE_LENGTH; moved off the grid by 32, or onto the grid but inside a recording, PIECE_CUT.

THE LOOP. EW's `learner_run` is E2K's with the order: on v1.0's learner, a script without the order is E2K's loop's
run record for record, outcome for outcome; and the model's own `run.learning` gives the same records. A script with the
order on a learner that does not make it is refused, CASE_SET, before a frame. The whitening learner's own runs are the
next part's (LRN-W's learner is not in this tree yet).

WHAT IT CANNOT SEE: anything the card does, and any learner but v1.0's.
"""
import pytest

from model import inject, source
from model import records as MR
from model import run as MRun

import test_ew_e1w as W1
import test_ew_e2w as W2

from hw.e1f import e1f
from hw.e2c import e2c
from hw.e2k import e2k
from hw.e2k.errors import E2KRefusal
from hw.e3c import cut as E3CUT
from hw.ew import ew

SMALL = W2.make_plan("small", 4, 96, 8, W2.SHORT_SEED, held_block=512, delay=384, guard=32)


def stated(stage, form):
    if stage == "e1w":
        return ew.layout_e1w(W1.plan(form), form)
    return ew.layout_e2w(W2.plan(form), form, W2.committed_recordings(form))


def small(form="short"):
    """A small E2W layout: 44 blocks of 4 trials, 96 calibration scores and 8 test trials, recordings of 512 frames
    past H (`test_e2k_drift.recording_blocks`'s cut); no file is read."""
    rows = [{"file": "ew-small-%03d.rec" % k, "first": a, "frames": b - a, "payload_sha256": "%064x" % k}
            for k, (a, b) in enumerate(W2.recording_blocks(SMALL))]
    return ew.layout_e2w(SMALL, form, rows)


def refused(name, fn, *args, **kw):
    with pytest.raises(E2KRefusal) as e:
        fn(*args, **kw)
    assert e.value.name == name, e.value
    return e.value.detail


def frames_of(lay):
    return sum(e2k.case_piece(lay, r["case"]).frames for r in ew.runs_e2w(lay))


# ------------------------------------------------------------------ E2W's stated layouts

def test_ew_card_e2w_the_short_form_is_one_learner_piece_and_three_held_runs_of_1024000_frames():
    lay = ew.check_layout_e2w(stated("e2w", "short"))
    assert (lay["H"], lay["B"], lay["L"], lay["probe"], lay["named_epoch"]) == (737280, 1249280, 1761280,
                                                                                [729088, 8192], 44)
    learner, held = ew.pieces_e2w(lay)
    assert learner == [e2k.Piece("learner", 0, 1761280)] and held == [e2k.Piece("p0", 737280, 1024000)]
    assert [len(e2k.schedule_of(lay, pc)) for pc in learner + held] == [9632, 4000]
    assert [len(e2k.replay_of(lay, pc)["recordings"]) for pc in learner + held] == [61, 16]
    runs = ew.runs_e2w(lay)
    assert [(r["name"], r["case"], r["blob"], r["epoch"], r["kind"], r["script"], r["order"]) for r in runs] == [
        ("s-learner", "short/learner", "frozen.blob", 0, "learn", "script-short.json", 2),
        ("s-frozen", "short/p0", "frozen.blob", 0, "load", "-", None),
        ("s-whitened", "short/p0", "whitened.blob", 0, "load", "-", None),
        ("s-changed", "short/changed", "whitened.blob", 0, "load", "-", None)]
    assert frames_of(lay) == 4833280


def test_ew_card_e2w_the_full_form_is_the_learner_to_b_five_held_runs_and_v10s_learner_to_b():
    lay = ew.check_layout_e2w(stated("e2w", "full"))
    assert (lay["H"], lay["B"], lay["L"], lay["bounds"]) == (737280, 7137280, 13537280, [737280, 7137280])
    learner, held = ew.pieces_e2w(lay)
    assert learner == [e2k.Piece("learner", 0, 7137280), e2k.Piece("p1", 7137280, 6400000)]
    assert held == [e2k.Piece("p0", 737280, 6400000), e2k.Piece("p1", 7137280, 6400000)]
    assert [len(e2k.schedule_of(lay, pc)) for pc in learner[:1] + held] == [5632, 0, 50000]
    assert [len(e2k.replay_of(lay, pc)["recordings"]) for pc in learner[:1] + held] == [145, 100, 100]
    runs = ew.runs_e2w(lay)
    assert [(r["name"], r["case"], r["blob"], r["epoch"], r["kind"], r["script"], r["order"], r["model"])
            for r in runs] == [
        ("f-learner-p0", "full/learner", "frozen.blob", 0, "learn", "script-full.json", 2, "named"),
        ("f-named-p1", "full/p1", "named-full.blob", 44, "load", "-", None, "named"),
        ("f-frozen-p0", "full/p0", "frozen.blob", 0, "load", "-", None, "frozen"),
        ("f-frozen-p1", "full/p1", "frozen.blob", 0, "load", "-", None, "frozen"),
        ("f-whitened-p0", "full/p0", "whitened.blob", 0, "load", "-", None, "whitened"),
        ("f-whitened-p1", "full/p1", "whitened.blob", 0, "load", "-", None, "whitened"),
        ("f-learner0-p0", "full/learner", "frozen.blob", 0, "learn", "script0-full.json", 0, "reset")]
    assert frames_of(lay) == 46274560


@pytest.mark.parametrize("form", ew.FORMS)
def test_ew_card_e2w_both_scripts_are_e2fs_at_its_placements_with_the_order_first(form):
    lay = stated("e2w", form)
    ops, wins, placed = W2.E2F.the_script(W2.plan(form))
    assert len(ops) == 90
    for script, windows, order in ((lay["script"], lay["windows"], 2), (lay["script0"], lay["windows0"], 0)):
        assert script[0] == {"op": "order", "arg": order, "after": 0}
        assert windows[0] == [0, wins[0][1]] and ops[0]["op"] == "update" and placed[0] == 0 < wins[0][1]
        assert script[1:] == [dict(o, after=a) for o, a in zip(ops, placed)]
        assert windows[1:] == [list(w) for w in wins]
    assert [op["op"] for op in lay["script"]].count("reset") == 2


# ------------------------------------------------------------------ E1W's stated layouts: E1F's, with the order

@pytest.mark.parametrize("form", ew.FORMS)
def test_ew_card_e1w_each_form_is_e1fs_layout_with_e1ws_seed_and_the_order_2_first(form):
    lay = ew.check_layout_e1w(stated("e1w", form))
    theirs = e1f.layout(W1.E1F.plan(form), form)
    assert lay["seed"] == W1.plan(form)["seed"] != theirs["seed"]
    assert lay["script"][0] == {"op": "order", "arg": 2, "after": 0} and lay["intended"][0] is None
    mine = dict(lay, script=lay["script"][1:], windows=lay["windows"][1:], intended=lay["intended"][1:])
    if "moved" in lay:
        m = lay["moved"]
        assert m["script"][0] == {"op": "order", "arg": 2, "after": 0}
        mine["moved"] = dict(m, script=m["script"][1:], windows=m["windows"][1:], intended=m["intended"][1:])
    for k in ("seed", "plan", "stage"):
        mine.pop(k), theirs.pop(k, None)
    assert mine == theirs
    learner, held = ew.pieces_e1w(lay)
    assert [(r["name"], r["order"]) for r in ew.runs_e1w(lay)][0] == (("s-learner" if form == "short"
                                                                       else "f-learner-p0"), 2)
    assert learner.frames <= e2c.P0.MOST_FRAMES and all(pc.frames <= e2c.P0.MOST_FRAMES for pc in held)


# ------------------------------------------------------------------ control C5: the cut's bound moved

def test_ew_card_every_stated_e2w_piece_is_under_one_segments_bound_beside_its_replay():
    """E2W's pieces are the ones cut beside a replay; E1W's are E1F's, from the fabric's source, cut by E1F's code. The
    bound is E3C's for `s16x1`, and it binds: the largest piece of each form is refused under a bound one frame less."""
    assert ew.MOST == E3CUT.most_frames("s16x1") == 7894923
    for form in ew.FORMS:
        lay = stated("e2w", form)
        learner, held = ew.pieces_e2w(lay)
        largest = max(pc.frames for pc in learner + held)
        assert largest <= ew.MOST, form
        assert "holds %d frames" % largest in refused("PIECE_LENGTH", ew.pieces_e2w, lay, most=largest - 1), form


def test_ew_card_control_c5_a_bound_moved_past_the_segment_or_off_the_cut_is_refused():
    lay = stated("e2w", "full")
    far = lay["H"] + 112 * 64000
    assert far == 7905280 > ew.MOST and far in {e["first"] for e in lay["listing"]}
    assert "piece learner holds 7905280 frames" in refused("PIECE_LENGTH", ew.pieces_e2w, dict(lay, bounds=[lay["H"],
                                                                                                         far]))
    b = lay["B"]
    assert "off the grid" in refused("PIECE_CUT", ew.pieces_e2w, dict(lay, bounds=[lay["H"], b + 32]))
    assert "not a recording's first frame" in refused("PIECE_CUT", ew.pieces_e2w, dict(lay, bounds=[lay["H"], b + 64]))
    ew.pieces_e2w(lay)


# ------------------------------------------------------------------ the scripts' checks

def test_ew_card_a_script_without_the_order_first_or_with_an_order_elsewhere_is_refused():
    lay = small()
    s, w = lay["script"], lay["windows"]
    assert "not the learner's order at 0" in refused("CASE_SET", ew.check_script, "s", s[1:], w[1:])
    assert "not the learner's order at 0" in refused("CASE_SET", ew.check_script, "s", [dict(s[0], arg=1)] + s[1:], w)
    late = [s[0], dict(s[0], after=s[1]["after"])] + s[1:]
    assert "operation 1" in refused("CASE_SET", ew.check_script, "s", late, [w[0], w[0]] + w[1:])
    lo, hi = w[1]
    outside = [dict(s[0])] + [dict(s[1], after=hi + 1 if hi is not None else lo - 1)] + s[2:]
    assert "outside its window" in refused("SCRIPT_WINDOW", ew.check_script, "s", outside, w)
    assert "are not the order 2's and the order 0's" in refused("CASE_SET", ew.check_layout_e2w,
                                                                 dict(lay, script0=lay["script"]))
    assert "an order of 1" in refused("CASE_SET", ew.with_order, s[1:], w[1:], 1)
    assert "an order of False" in refused("CASE_SET", ew.with_order, s[1:], w[1:], False)


# ------------------------------------------------------------------ the order's code, bound to no experiment

def test_ew_card_the_orders_code_imports_no_experiment():
    """hw/ew/order.py, which another stage's card code imports (E3W's, the coordinator's word of 2026-12-10), binds no
    experiment at import: in a fresh interpreter, importing it loads no module of tests/ and no experiment's card
    module (hw/e2k/e2k.py binds E2K's experiment at import, hw/ew/ew.py EW's). The control: importing hw/ew/ew.py
    loads both of EW's experiments."""
    import os
    import subprocess
    import sys
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    program = ("import sys; sys.path.insert(0, sys.argv[1]); import importlib; importlib.import_module(sys.argv[2]); "
               "print(' '.join(sorted(m for m in sys.modules if m.startswith('test_') or m in "
               "('hw.e2k.e2k', 'hw.ew.ew', 'hw.e1f.e1f', 'hw.e2c.e2c'))))")
    loaded = {}
    for name in ("hw.ew.order", "hw.ew.ew"):
        done = subprocess.run([sys.executable, "-c", program, root, name], capture_output=True, text=True, cwd=root,
                              timeout=300)
        assert done.returncode == 0, done.stderr[-2000:]
        loaded[name] = done.stdout.split()
    print("EW card: importing hw.ew.order loads %s; hw.ew.ew loads %s" % (loaded["hw.ew.order"] or "none of them",
                                                                           loaded["hw.ew.ew"]))
    assert loaded["hw.ew.order"] == []
    assert {"test_ew_e1w", "test_ew_e2w", "hw.e2k.e2k", "hw.ew.ew"} <= set(loaded["hw.ew.ew"])


def test_ew_card_the_orders_script_takes_any_order_of_the_definition_and_refuses_the_rest():
    from hw.ew import order
    from spec import constants as C
    lay = small()
    s, w = lay["script"][1:], lay["windows"][1:]
    first = next(k for k, op in enumerate(s) if op["op"] == "update")
    for p in range(C.LEARN_ORDER_MAX + 1):
        got, wins = order.with_order(s, w, p)
        assert got[0] == {"op": "order", "arg": p, "after": 0} and got[1:] == s and wins == [[0, w[first][1]]] + w
    for p in (-1, C.LEARN_ORDER_MAX + 1, True, 1.0, "2"):
        assert "an order of %r" % (p,) in refused("CASE_SET", order.with_order, s, w, p)
    assert "an order of 1" in refused("CASE_SET", order.with_order, s, w, 1, (0, 2))
    assert "no update" in refused("CASE_SET", order.with_order, [op for op in s if op["op"] != "update"], w, 0)


# Where an operation placed at next index 0 lands: (next_index_before, next_index_after) of the first operation.
# READ: round 9's E2K card day, docs/studies/e2k-card/full/compare-output.txt and short/compare-output.txt line 2
# ([441, 867] and [471, 891]), and LRN-C's, docs/studies/learn-card/compare-output.txt ([296, 706]). MEASURED: the
# stand-in through host.run_case on LRN-C's flow case at strides 37 (its default), 64 and 1, [37, 37], [64, 64] and
# [1, 1] (EW's scratch first_bracket.py, 2026-12-10 07:18:54).
LANDED_AT_0 = ((441, 867), (471, 891), (296, 706), (37, 37), (64, 64), (1, 1))


def scripts_of(lay):
    """Every learner script of a layout with its windows: the named one, v1.0's, and E1W's moved control."""
    out = [("script", lay["script"], lay["windows"])]
    if "script0" in lay:
        out.append(("script0", lay["script0"], lay["windows0"]))
    if "moved" in lay:
        out.append(("moved", lay["moved"]["script"], lay["moved"]["windows"]))
    return out


def landed(script, before, after):
    """The report's first two operations, the order and the first update, both placed at 0, as host.run_case writes
    them, landing as a card's first operation did: the order's write over [before, before + 7], the update's after it
    to `after`."""
    assert script[0]["op"] == "order" and script[1]["op"] == "update" and script[1]["after"] == 0
    mid = min(before + 7, after)
    return [dict(script[0], outcome=None, next_index_before=before, next_index_after=mid),
            dict(script[1], outcome=None, next_index_before=mid, next_index_after=after)]


def test_ew_card_the_orders_window_holds_where_a_card_and_the_stand_in_land_an_operation_placed_at_0():
    """The order is placed at 0 with the first update, and host.run_case makes both after krn_start, so the order
    lands where a card's first operation lands, never at 0. In every stated layout and script, E2C's own judge of an
    operation's bracket (`hw.e2c.e2c.ops_lines`) finds the order and the update inside their windows at each place
    a card or the stand-in landed one, and EW's `order_line` finds the order before the update's naming. Before the
    fix (E3W's reading, 2026-12-10), the order's window was [0, 0] and every one of these read OUTSIDE.
    The controls: the order's write landing after the update's began fails `order_line`; the update landing past its
    window's end fails `ops_lines`, the order's window ending with it."""
    from hw.ew import order
    seen = 0
    for (stage, form), lay in sorted(ew.stated_layouts().items()):
        for label, script, windows in scripts_of(lay):
            exp = {"script": script[:2], "outcomes": [None, None], "windows": windows[:2]}
            for before, after in LANDED_AT_0:
                ops = landed(script, before, after)
                lines, bad = e2c.ops_lines("%s %s %s" % (stage, form, label), exp, {"learner": {"ops": ops}})
                assert bad is None and all("inside" in x for x in lines), lines
                line, bad = order.order_line(label, ops)
                assert bad is None and "the order in force at its naming" in line, line
                seen += 1
            ops = landed(script, LANDED_AT_0[0][0], LANDED_AT_0[0][1])
            late = [dict(ops[0], next_index_after=ops[1]["next_index_before"] + 1), ops[1]]
            assert "NOT before its naming" in order.order_line(label, late)[1]
            refused_order = [dict(ops[0], outcome="LEARN_ORDER"), ops[1]]
            assert "NOT before its naming" in order.order_line(label, refused_order)[1]
            assert "not the order" in order.order_line(label, ops[1:])[1]
            hi = windows[1][1]
            past = [dict(ops[0], next_index_before=hi - 5, next_index_after=hi - 2),
                    dict(ops[1], next_index_before=hi - 2, next_index_after=hi + 1)]
            _lines, bad = e2c.ops_lines(label, exp, {"learner": {"ops": past}})
            assert bad is not None and "OUTSIDE its window" in bad and " update(" in bad, bad
            assert windows[0] == [0, hi]
    print("EW card: %d landings of the order and the first update, a card's and the stand-in's, each inside its "
          "window by E2C's ops_lines and the order before the update's naming, over %d scripts" % (
              seen, seen // len(LANDED_AT_0)))
    assert seen == len(LANDED_AT_0) * 7


# ------------------------------------------------------------------ the learner's run loop

def run_both(lay, frames, script):
    sched = [r for r in lay["schedule"] if r["index"] + 64 <= frames]
    blob = e2k.pack_set(e2k.coefficients(W2.K.facts()["frozen_blob"]))
    out = []
    for loop in (ew.learner_run, e2k.learner_run):
        noise = source.Noise(W2.PROFILE, lay["plan"]["seed"], W2.WHITE[0], W2.WHITE[1], frames)
        injected, truth = inject.inject(W2.PROFILE, noise, sched, frames)
        sunk = []
        got = loop(injected, truth, blob, script, lay["plan"]["update_frames"], W2.K.COUNT_BITS,
                   lambda rec: sunk.append(MR.pack("score", rec)))
        out.append((got, sunk))
    return sched, blob, out


def test_ew_card_the_loop_on_v10s_learner_is_e2ks_loop_and_the_models_run():
    lay = small()
    frames = lay["H"]
    script = lay["script"][1:]
    sched, blob, ((mine, sunk), (theirs, sunk2)) = run_both(lay, frames, script)
    assert sunk == sunk2 and len(sunk) == frames
    assert mine["outcomes"] == theirs["outcomes"] == [None] * 90 and mine["latch"] == theirs["latch"] == []
    a, b = mine["learner"], theirs["learner"]
    assert [(u["u"], u["outcome"], u["blob"]) for u in a.updates] == [(u["u"], u["outcome"], u["blob"])
                                                                       for u in b.updates]
    assert len(a.updates) == 44 and len(a.resets) == 2
    noise = source.Noise(W2.PROFILE, lay["plan"]["seed"], W2.WHITE[0], W2.WHITE[1], frames)
    recs, _truth, outcomes, learner = MRun.learning(noise, sched, frames, blob, ew.model_script(script),
                                                    lay["plan"]["update_frames"], W2.K.COUNT_BITS)
    assert [MR.pack("score", r) for r in recs] == sunk
    assert [o[3] for o in outcomes] == mine["outcomes"]
    assert learner.updates[-1]["blob"] == a.updates[-1]["blob"]


class Unordered:
    """A learner as v1.0's is to the loop, with no order: its next index, its updates and three operations."""

    def __init__(self, blob, truth, update_frames, count_bits, epoch):
        self.next_index, self.updates, self.made = 0, [], []

    def update(self, arg):
        self.made.append(("update", arg))

    commit = reset = update

    def step(self, frame):
        raise AssertionError("a frame was read")


def test_ew_card_the_order_on_a_learner_that_does_not_make_it_is_refused_before_a_frame():
    lay = small()
    read = []

    def stream():
        read.append(1)
        yield (0,)
    detail = refused("CASE_SET", ew.learner_run, stream(), (), b"", lay["script"], lay["plan"]["update_frames"],
                     W2.K.COUNT_BITS, lambda rec: None, learner_class=Unordered)
    assert "operation 0 is 'order'" in detail and read == []
