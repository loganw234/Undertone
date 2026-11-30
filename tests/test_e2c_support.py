"""E2C: the small layouts the tests run the card's side at, made from E2F's own plan, and the statistics' floor they need.

A SMALL LAYOUT is `hw.e2c.e2c.layout` of `test_e2f_drift.make_plan("small", 4, 96, 8, seed, delay=384, guard=32)`: E2F's
SMALL (tests/test_e2f_script.py) with 96 calibration blocks of 64 frames where SMALL has 16. Four trials a block of 512
frames, 16 blocks, e0 below frame 4,096 and e1 from it, an update at each block's end, its commit 384 frames later, a
reset with the updates before blocks 4 and 12, the guard 32; one block after training (H = 8,704); 96 calibration reads
and 8 test trials (B = 14,848, L = 15,872). Its seed is E2F's for the form, 2026113001 short and 2026113000 full.

WHY 96 AND NOT 16: E2F's evaluation, which the judge runs on the card's reads, sets each entry's threshold from its
signal-free reads at a false-alarm probability of 0.01. That needs a crossing, k = floor(0.01 m) of at least 1, so m of
at least 100: 96 + 8 = 104. The statistics' floor of 100 crossings (stats.recovery's MIN_CROSSINGS, which
stats.empirical and stats.tolerance import by value) is lowered to 1 inside the tests that evaluate (`floor`), as
E1C's tiny plan did. The stated forms are judged at the floor of 100.

E2F states no injection set for a small plan: `software` hands E2F's `measure` E2's `own_digest` of the plan's schedule,
as E2F's own tests do for theirs.
"""
import contextlib

from model import records

from stats import empirical, recovery, tolerance

import test_e2l_drift as E2
import test_e2f_drift as F

from hw.e2c import e2c

M1, N = 96, 8
H, B, L = 8704, 8704 + 64 * M1, 8704 + 64 * M1 + 128 * N
SEEDS = {"short": F.SHORT_SEED, "full": F.FULL_SEED}


def plan(form):
    return F.make_plan("small", 4, M1, N, SEEDS[form], delay=384, guard=32)


def small(form, moved=None, offset=0):
    """The small layout of a form. `offset` moves each reset's argument that many frames past its update's, its window
    by E2F's rule and its placement as it was (E2F holds 0 to 63 one run); the moved control is then left out."""
    p = plan(form)
    lay = e2c.layout(p, form, moved=False if offset else moved)
    if offset:
        ops = [{"op": o["op"], "arg": o["arg"] + (offset if o["op"] == "reset" else 0)} for o in lay["script"]]
        lay["script"] = [dict(o, after=s["after"]) for o, s in zip(ops, lay["script"])]
        lay["windows"] = [list(w) for w in F.windows(p, ops)]
    return lay


@contextlib.contextmanager
def floor():
    """The statistics' floor of crossings lowered to 1, in every module that holds it, and put back."""
    kept = [(m, m.MIN_CROSSINGS) for m in (recovery, empirical, tolerance)]
    try:
        for m, _v in kept:
            m.MIN_CROSSINGS = 1
        yield
    finally:
        for m, v in kept:
            m.MIN_CROSSINGS = v


def software(lay):
    """E2F's software part of a small layout's plan, by E2F's own measure and evaluate, at the lowered floor."""
    p = lay["plan"]
    with floor():
        return e2c.software_part(p, committed=E2.own_digest(p, F.schedule_for(p)))


def cases(folder, layouts):
    """The cases of small layouts, each held to its own software part."""
    return e2c.cases(folder, layouts, dict((form, software(lay)) for form, lay in layouts.items()))


def test_e2c_support_the_small_layout_is_e2fs_small_with_96_calibration_blocks():
    small_e2f = F.make_plan("small", 4, 16, 8, F.SHORT_SEED, delay=384, guard=32)
    p = plan("short")
    assert dict(p, m_cal=16, m=24, B=small_e2f["B"], length=small_e2f["length"]) == small_e2f
    assert (p["A"], p["B"], p["length"]) == (H, B, L) == (8704, 14848, 15872)
    lay = small("short")
    assert len(lay["script"]) == 34 and [o["arg"] for o in lay["script"] if o["op"] == "reset"] == [2048, 6144]
    assert lay["script"][0] == {"op": "update", "arg": 512, "after": 0} and lay["windows"][0] == [0, 512]
    assert lay["script"][1] == {"op": "commit", "arg": 896, "after": 800} and lay["windows"][1] == [768, 896]
    assert lay["moved"]["predicted"] == {"record": 7040, "field": "score"}
    assert [o["arg"] for o in lay["moved"]["script"] if o["op"] == "reset"] == [2048, 6656]
    assert small("full")["bounds"] == [8704, 8704 + 64 * 48, 14848, 14848 + 128 * 4]
    assert lay["end_counts"]["lrn_count0"] == 16 + 8 and small("full")["end_counts"]["lrn_count1"] == 16
    late = small("short", offset=63)
    assert [o["arg"] for o in late["script"] if o["op"] == "reset"] == [2111, 6207] and "moved" not in late
    assert records.digest("truth", lay["schedule"])[1] == 64 + 8
