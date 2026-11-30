"""The learner with resets is stage E2's reset model: held to `learn.adaptive.Resetting` word for word.

`Resetting` keeps every training block since its last reset, a reset before each block b > 0 with
b % period == phase, and its weights are one `learn.trainer.MeanDifference` over the blocks it holds. The
learner is run in the stream by `model.run.learning`, with an update at each block's end and a reset with
that update before each block `Resetting` resets. Held, under both profiles:

1. at every update, the learner's counts and sums at u are `Resetting.learner()`'s after that block (its
   own numpy sums, not the model's: this is not by construction), and its set is
   `learn.handover.candidate_blob(profile, Resetting.weights())` (by construction for quantise and pack,
   docs/model/lrn-b.md limit 1), on layouts of 2, 16, 40 and 64 taps, several periods and phases, update
   times of 0 to 256, and the reset named before the update at the same index and after it;
2. E2's own stream, its training stretch: 16 blocks of 16,384 frames, 64 taps, `e0` then `e1` from block 8,
   amplitude 1, sigma 1477, the short form's seed (tests/test_e2l_drift.py), resets before blocks 4 and 12,
   an update time of 256 and each commit 256 frames after its update:
   - the learner's windows, block by block, are `labelled_windows` of the block's own indexes moved to the
     block's start, every one taken: none skipped START, BUSY or FULL, frame 0's and every seam's included;
   - the window judged at each seam is that block's last label 1, in that seam's update; each reset is made
     at the seam + 1 with what it cleared, and the next window is judged at the seam + 64 into new sums;
   - the counts, sums and sets at every update, as in 1;
   - every score record is that of a core with no learner, `Resetting`'s hand-over written at each update's
     index and committed 256 frames later;
3. the controls, on E2's layout cut to blocks of 16 trials (2,048 frames, the same boundaries): a learner
   never reset; a reset a frame early at a seam; a reset at the last index of its window made a frame late;
   one that leaves a count; one that clears before the update at the same index; one that puts the window
   judged at the seam into the new sums; one refused while an update runs; and START and label 0's BUSY each
   one frame off, which E2's layout sits exactly on at frame 0 and at every seam. Each reported by the same
   check at the update its fault predicts, with the counts it predicts.

What this cannot see: a layout where a window crosses a block's seam or the learner skips a record, where
`Resetting` and the learner are different learners (docs/model/lrn-d.md, limits).
"""
import numpy as np
import pytest

from spec import constants as C
from model import inject, run, source, weights
from model.detector import Core
from model.learner import Learner
from learn import adaptive, handover, trainer

import test_lrn_b_support as B
import test_lrn_d_vector as V

SIGMA = (1477, 1)
AMPS = [(5, 2), (3, 1), (-2, 1), (7, 4), (1, 1), (-9, 4)]


# ------------------------------------------------------------ a layout and its run

def layout(taps, spacing, first, trials, blocks, period, phase, update_frames, change=None, amps=True, order="update"):
    bf = spacing * trials
    a = bf * blocks
    return {"taps": taps, "spacing": spacing, "first": first, "trials": trials, "blocks": blocks, "bf": bf, "A": a,
            "period": period, "phase": phase, "F": update_frames, "change": change, "amps": amps, "order": order,
            "length": a + max(update_frames, 1) + 63}


def resets_before(lay):
    """The blocks before which `Resetting` drops what it holds."""
    return [b for b in range(1, lay["blocks"]) if b % lay["period"] == lay["phase"]]


def schedule_of(lay):
    out = []
    for n in range(lay["blocks"] * lay["trials"]):
        j = lay["first"] + lay["spacing"] * n
        num, den = AMPS[n % len(AMPS)] if lay["amps"] else (1, 1)
        pulse = "e0" if lay["change"] is None or j < lay["change"] else "e1"
        out.append(B.rec(j, num, den, pulse))
    return out


def script_of(lay, reset_shift=0, named_before=0):
    """An update at each block's end u, named at u and so made at once; a reset at u + `reset_shift` before
    each block `Resetting` resets, named at u with the update (in the layout's order) or `named_before` frames
    before u; each commit F frames after its update."""
    script, bf, f = {}, lay["bf"], lay["F"]
    for t in range(lay["blocks"]):
        u = bf * (t + 1)
        ops = [("update", u)]
        if t + 1 in resets_before(lay):
            r = ("reset", u + reset_shift)
            if named_before:
                script.setdefault(u - named_before, []).append(r)
            else:
                ops = [r] + ops if lay["order"] == "reset" else ops + [r]
        script.setdefault(u, []).extend(ops)
        script.setdefault(u + f, []).append(("commit", u + f))
    return script


def blob_of(profile, taps):
    return weights.matched_filter(profile, C.PULSES["e0"][:taps], (1,) * C.PROFILES[profile]["channels"]) if taps == 64 \
        else B.start_blob(profile, taps)


def run_layout(profile, lay, seed, make=Learner, reset_shift=0, named_before=0):
    """`model.run.learning`'s run over the layout, the learner made by `make`, and the injected frames as
    the core took them. Returns (records, outcomes, learner, frames)."""
    length, script, blob = lay["length"], script_of(lay, reset_shift, named_before), blob_of(profile, lay["taps"])
    injected, truth = inject.inject(profile, source.Noise(profile, seed, SIGMA[0], SIGMA[1], length), schedule_of(lay), length)
    frames = np.array([f for f in injected], dtype=np.int64).reshape(length, -1)
    if make is Learner:             # learning itself
        records, _truth, outcomes, learner = run.learning(source.Noise(profile, seed, SIGMA[0], SIGMA[1], length),
                                                          schedule_of(lay), length, blob, script, lay["F"])
    else:                           # learning's own loop, with the learner built wrong
        learner = make(blob, truth, lay["F"])
        records, outcomes = run._learning_run(learner, iter([tuple(f) for f in frames.tolist()]), script)
    return records, outcomes, learner, frames


def resettings(profile, lay, frames):
    """`Resetting` handed each block's frames and its own indexes: after each block, (held, counts, sums, blob)."""
    channels, bf = C.PROFILES[profile]["channels"], lay["bf"]
    r = adaptive.Resetting(channels, lay["taps"], lay["period"], lay["phase"])
    out = []
    for t in range(lay["blocks"]):
        lo = bf * t
        local = [lay["first"] + lay["spacing"] * i for i in range(lay["trials"])]
        r.add(frames[lo:lo + bf], local)
        mean = r.learner()
        out.append({"held": r.held(), "counts": tuple(mean.counts), "sums": mean.sums.tolist(),
                    "blob": handover.candidate_blob(profile, mean.weights())})
    return out


def update_at(learner, u):
    got = [x for x in learner.updates if x["u"] == u]
    assert len(got) == 1, (u, [x["u"] for x in learner.updates])
    return got[0]


def differences(profile, lay, learner, frames):
    """Where the learner's updates are not `Resetting`'s: a list of (block, what), empty when every one is."""
    out = []
    for t, want in enumerate(resettings(profile, lay, frames)):
        got = update_at(learner, lay["bf"] * (t + 1))
        if tuple(got["counts"]) != want["counts"]:
            out.append((t, "counts %s, Resetting's %s" % (tuple(got["counts"]), want["counts"])))
        elif [[list(row) for row in s] for s in got["sums"]] != want["sums"]:
            out.append((t, "sums"))
        elif got["blob"] != want["blob"]:
            out.append((t, "set"))
    return out


# ------------------------------------------------------------ 1. at every update

LAYOUTS = {  # name: (taps, spacing, first, trials, blocks, period, phase, update time)
    "64 taps, E2's spacing, a period of 4": (64, 128, 64, 4, 6, 4, 1, 256),
    "40 taps, a period of 2 at phase 0": (40, 96, 40, 3, 5, 2, 0, 64),
    "16 taps, a period of 3, no update time": (16, 64, 16, 3, 7, 3, 2, 0),
    "2 taps, a reset before every block": (2, 64, 2, 3, 5, 1, 0, 3),
}


@pytest.mark.parametrize("profile", B.PROFILES)
@pytest.mark.parametrize("name", sorted(LAYOUTS))
@pytest.mark.parametrize("order", ["update", "reset"])
def test_lrn_d_resetting_at_every_update_the_counts_sums_and_set_are_resettings(profile, name, order):
    lay = layout(*LAYOUTS[name], order=order)
    _records, outcomes, learner, frames = run_layout(profile, lay, 2026113001 + lay["taps"])
    assert [o for o in outcomes if o[3] is not None] == []
    assert len(learner.updates) == lay["blocks"] and len(learner.resets) == len(resets_before(lay)) > 0
    assert [r["made"] for r in learner.resets] == [lay["bf"] * b + 1 for b in resets_before(lay)]
    assert differences(profile, lay, learner, frames) == []
    # the equality is not of nothing: Resetting reset before its first reset block, and holds that block alone
    first = resets_before(lay)[0]
    assert resettings(profile, lay, frames)[first]["held"] == (first,)
    assert update_at(learner, lay["bf"] * (first + 1))["counts"] == (lay["trials"], lay["trials"])


# ------------------------------------------------------------ 2. E2's own stream

E2 = layout(64, 128, 64, 128, 16, 8, 4, 256, change=8 * 16384, amps=False)
E2_SEED = 2026112701                 # tests/test_e2l_drift.py's short form
SEAMS = [16384 * (t + 1) for t in range(16)]
_e2 = {}


def e2_run(profile):
    if profile not in _e2:
        records, outcomes, learner, frames = run_layout(profile, E2, E2_SEED)
        _e2[profile] = {"records": records, "outcomes": outcomes, "learner": learner, "frames": frames,
                        "resetting": resettings(profile, E2, frames)}
    return _e2[profile]


def test_lrn_d_resetting_e2s_layout_is_the_one_stated():
    """The plan's numbers, from test_e2l_drift's own: 16 blocks of 128 trials, 16,384 frames each, the change at
    131,072, resets before blocks 4 and 12, a trial every 128 frames with its pulse at frame 64."""
    import test_e2l_drift as D
    assert (E2["blocks"], E2["trials"], E2["bf"], E2["A"]) == (D.BLOCKS, D.BLOCK_TRIALS, 16384, 262144)
    assert (E2["spacing"], E2["first"], E2["taps"]) == (D.SPACING, D.FIRST, D.TAPS) == (128, 64, 64)
    assert E2["change"] == D.plan("short")["change"] == 131072 and E2_SEED == D.SHORT_SEED
    assert resets_before(E2) == D.resets() == [4, 12] and (E2["period"], E2["phase"]) == (D.RESET_PERIOD, D.RESET_PHASE)
    assert [r["index"] for r in schedule_of(E2)] == D.trial_indexes(D.plan("short"))[:16 * 128]
    assert [r["pulse_id"] for r in schedule_of(E2)] == [s["pulse_id"] for s in D.schedule_for(D.plan("short"))][:16 * 128]
    assert {(r["amplitude_num"], r["amplitude_den"]) for r in schedule_of(E2)} == {D.AMPLITUDE} and SIGMA == D.SIGMA
    # under s16x1 the stream is E2's short form's own: the same noise frame by frame, whatever the length asked
    import itertools
    ours = source.Noise("s16x1", E2_SEED, SIGMA[0], SIGMA[1], E2["length"])
    theirs = source.Noise(D.PROFILE, D.SHORT_SEED, D.SIGMA[0], D.SIGMA[1], D.plan("short")["length"])
    assert list(itertools.islice(ours, 4096)) == list(itertools.islice(theirs, 4096)) and D.PROFILE == "s16x1"


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_resetting_e2s_stream_every_update_is_resettings(profile):
    got = e2_run(profile)
    learner = got["learner"]
    assert [o for o in got["outcomes"] if o[3] is not None] == []
    assert differences(profile, E2, learner, got["frames"]) == []
    held = [w["held"] for w in got["resetting"]]
    assert held[3] == (0, 1, 2, 3) and held[4] == (4,) and held[11] == tuple(range(4, 12)) and held[12] == (12,)
    assert [tuple(update_at(learner, u)["counts"]) for u in SEAMS] == [(128 * len(h), 128 * len(h)) for h in held]


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_resetting_e2s_stream_the_windows_block_by_block_are_resettings_at_frame_0_and_every_seam(profile):
    learner = e2_run(profile)["learner"]
    taps, bf = E2["taps"], E2["bf"]
    assert {k: v for k, v in learner.counters().items() if k.startswith("lrn_skip")} == \
        {"lrn_skip_start": 0, "lrn_skip_busy": 0, "lrn_skip_full": 0}
    assert all(o == "taken" for _n, _j, _l, o in learner.log)
    blocks = {}
    for n, j, label, _o in learner.log:
        start = j - taps if label == 0 else j
        assert n == (j if label == 0 else j + taps)
        blocks.setdefault(start // bf, []).append((start - (start // bf) * bf, label))
    local = [E2["first"] + E2["spacing"] * i for i in range(E2["trials"])]
    want = sorted(trainer.labelled_windows(local, taps, bf))
    assert sorted(blocks) == list(range(16))
    for t in range(16):
        assert sorted(blocks[t]) == want, t
    # frame 0: nothing is judged when the learner is made; the first judgement is label 0 of 64, frames 0..63
    assert learner.log[0] == (64, 64, 0, "taken")
    # every seam: the window judged there is that block's last label 1, frames seam - 64 .. seam - 1
    at = {n: (j, label) for n, j, label, _o in learner.log}
    for u in SEAMS:
        assert at[u] == (u - 64, 1) and u - 1 not in at and u + 1 not in at
        if u < E2["A"]:
            assert at[u + 64] == (u + 64, 0)


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_resetting_e2s_stream_each_reset_is_made_at_the_seam_plus_one_after_its_update(profile):
    got = e2_run(profile)
    learner = got["learner"]
    assert [(r["r"], r["named"], r["made"], tuple(r["counts"])) for r in learner.resets] == \
        [(65536, 65536, 65537, (512, 512)), (196608, 196608, 196609, (1024, 1024))]
    for r, t in zip(learner.resets, (3, 11)):
        # what it cleared is exactly what the update at the same index took, and Resetting's after block t
        same = update_at(learner, r["r"])
        assert r["sums"] == same["sums"] and tuple(r["counts"]) == tuple(same["counts"])
        assert [[list(row) for row in s] for s in r["sums"]] == got["resetting"][t]["sums"]
    # the next window after each reset: label 0 of the next block's first record, at the seam + 64
    nexts = [min(n for n, _j, _l, _o in learner.log if n > r["made"]) for r in learner.resets]
    assert nexts == [65600, 196672]


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_resetting_e2s_stream_every_record_is_a_core_with_resettings_hand_overs(profile):
    got = e2_run(profile)
    blobs = {u: w["blob"] for u, w in zip(SEAMS, got["resetting"])}
    core = Core(blob_of(profile, 64))
    first_new, n = None, 0
    for i, (frame, record) in enumerate(zip(got["frames"].tolist(), got["records"])):
        if i in blobs:
            core.write_shadow(blobs[i])
        if i - E2["F"] in blobs:
            core.commit(i)
        want = core.step(tuple(frame))
        assert want == record, i
        if first_new is None and record["epoch"]:
            first_new = i
        n += 1
    assert n == E2["length"] and first_new == SEAMS[0] + E2["F"] and got["records"][-1]["epoch"] == 16


# ------------------------------------------------------------ 3. the controls, on E2's layout cut short

E2_SHORT = layout(64, 128, 64, 16, 16, 8, 4, 256, change=8 * 2048, amps=False)


class NeverResets(Learner):
    def _clear_sums(self):
        pass

    def _clear_counts(self):
        pass


def moved(by):
    class MadeElsewhere(Learner):
        def _reset_due(self, n):
            return n == self._reset["r"] + 1 + by
    return MadeElsewhere


class StartOneLate(Learner):
    """START at j <= T: one frame off its boundary."""

    def _start(self, j):
        return j <= self.taps


class Busy0OneLate(Learner):
    """Label 0's BUSY at j - p <= 2T: one frame off its boundary."""

    def _busy0(self, j, p):
        return p is not None and j - p <= 2 * self.taps


@pytest.mark.parametrize("profile", B.PROFILES)
@pytest.mark.parametrize("shift, named_before", [(0, 0), (63, 0), (0, 64), (63, 64)])
def test_lrn_d_resetting_the_short_layout_is_resettings_for_a_reset_anywhere_in_its_window(profile, shift, named_before):
    """A reset at any index from the seam to the seam + 63, named at the seam or 64 frames before it: the same run."""
    _r, outcomes, learner, frames = run_layout(profile, E2_SHORT, E2_SEED, reset_shift=shift, named_before=named_before)
    assert [o for o in outcomes if o[3] is not None] == []
    assert [r["made"] for r in learner.resets] == [2048 * 4 + shift + 1, 2048 * 12 + shift + 1]
    assert differences(profile, E2_SHORT, learner, frames) == []


@pytest.mark.parametrize("profile", B.PROFILES)
@pytest.mark.parametrize("what, make, shift, named_before, predicted", [
    ("never reset", NeverResets, 0, 0, [(4, "counts (80, 80), Resetting's (16, 16)")]),
    ("a reset at the seam made a frame early", moved(-1), 0, 64, [(3, "counts (0, 1), Resetting's (64, 64)")]),
    ("a reset at the seam + 63 made a frame late", moved(1), 63, 0, [(4, "counts (15, 16), Resetting's (16, 16)")]),
    ("START one frame late", StartOneLate, 0, 0, [(0, "counts (15, 16), Resetting's (16, 16)")]),
    ("label 0's BUSY one frame late", Busy0OneLate, 0, 0, [(0, "counts (1, 16), Resetting's (16, 16)")]),
    ("a reset that leaves label 1's count", V.LeavesACount, 0, 0, [(4, "counts (16, 80), Resetting's (16, 16)")]),
    ("cleared before the update at the seam", V.ClearsBeforeTheUpdate, 0, 64, [(3, "counts (0, 0), Resetting's (64, 64)")]),
    ("the window judged at the seam into the new sums", V.IntoTheNewSums, 0, 64,
     [(3, "counts (64, 63), Resetting's (64, 64)")]),
    ("a reset refused while an update runs", V.RefusedWhileAnUpdateRuns, 0, 0, [(4, "counts (80, 80), Resetting's (16, 16)")]),
])
def test_lrn_d_resetting_control_each_fault_is_seen_at_the_update_it_predicts(profile, what, make, shift, named_before,
                                                                              predicted):
    _r, _o, learner, frames = run_layout(profile, E2_SHORT, E2_SEED, make=make, reset_shift=shift,
                                         named_before=named_before)
    got = differences(profile, E2_SHORT, learner, frames)
    print("CONTROL %s: %s" % (what, got[:3]))
    assert got[:1] == predicted
