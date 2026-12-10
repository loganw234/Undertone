"""Stage E2's colour try for the learner that whitens (E2W), in software: the colour try's stream, a training stretch
long enough for the claim, and the learner of round 10 at its order 2 and at order 0; the authority the card's
records of round 10 are held to. Parcel EW, round 10 (docs/model/ew.md).

E2K (round 9; tests/test_e2k_drift.py, docs/model/e2k.md) found that v1.0's reset learner gains nothing over the
frozen model in the colour, and that both fall short of the whitened filter: its set is a difference of means, which
estimates the pulse and not the noise's colour. The learner that whitens (parcel LRN-W, round 10) estimates a short
autoregressive law from its own label-0 windows and whitens D through the window's banded inverse; at order 0 it is
v1.0's learner word for word. E2W asks whether it gains over the frozen model and reaches the whitened filter.

THE EXPERIMENT, fixed before any run (the round's ledger, 2026-12-10: EW's design of 05:59, ruled by the lead at
06:04 with R1 to R10 as recommended; the injection sets hashed at 06:06 before any run):

  the noise   E2K's, whole: white, sigma 1477/1, frames 0 .. K - 1; from K = 131,072 the ruled law
              v[n] = (367/200) v[n-1] - (361/400) v[n-2] + w[n], sigma_w = 167,943/1,000, and its start at K
              (model/colour.py). One seed a part, by the seed's rule.
  the layout  E2K's, with a longer training stretch (R1, by Logan's word "along with longer training windows if
              needed"): 44 blocks of 128 trials, a trial every 128 frames with its pulse at frame 64; the change at
              block 8; a reset with the updates before blocks 4 and 12, as E2K's; E = 720,896; the wait and the probe
              to H = 737,280 (A in the code), with no injection; then E2K's m1 calibration reads and n test trials.
              Every trial e0. After the second reset the learner has 32 blocks: N = 4,096 labelled windows a label.
  the script  E2F's form over 44 blocks: update at 16,384 (t + 1), t = 0 .. 43; a reset with the updates before
              blocks 4 and 12; commit 8,192 after its update; each placed at its window's lo + 1,024. 90 operations.
              The learner that whitens runs the same script with ("order", 2) first, at next index 0.
  the models  the whitening learner's set made at u_43 = 720,896, committed at c_43 = 729,088, epoch 44: NAMED
              BEFORE THE RUN; v1.0's reset learner, the same learner at order 0 on the same recordings and script;
              the frozen model, weights.matched_filter(profile, e0); the whitened filter, the window's exact
              C^-1 e0 (E2K's `facts`); and the curve, both orders' sets made at u_t for t in CURVE, each a REPLAY
              of H, in software only
  the noise   on file, as E2K's: the training stretch in recordings of 16,384 frames, the held-out stretch in
  on file     recordings of 64,000; vectors/ew/recordings.json holds each file's payload SHA-256
  full run    m1 = 100,000, n = 50,000, seed 2026121002: 13,537,280 frames, 55,632 truth records, 245 recordings
  short form  m1 = 8,000, n = 4,000, seed 2026121003: 1,761,280 frames, 9,632 truth records, 61 recordings

THE PREDICTION, committed before the full run (docs/model/ew.md): `prediction` and PREDICTED, the first order from
the law's integers. The whitening learner's named set near 0.3719 against the whitened filter's 0.374836 and the
frozen model's 0.153507; v1.0's learner near 0.1530.

WHAT IS BUILT SO FAR: the plan, the injection sets (rule 1), the prediction and the recordings' cut. The run, its
part and its judge need LRN-W's learner, and follow it.

WHAT THIS DOES NOT SHOW: anything about the fabric's clocks, or on the card; anything at another colour, amplitude,
noise level or profile. It is evidence about sensitivity, by the statistics' authority (stats/coloured.py), in
software, for the learner the fabric holds, and bit identity of nothing. Its limits are docs/model/ew.md's.
"""
import json
import math
import os
import sys
from fractions import Fraction

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _path in (ROOT, HERE):              # run as a script: the tree, and E1's, E2's, E2F's and E2K's scripts beside it
    if _path not in sys.path:
        sys.path.insert(0, _path)

from model import records, source  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import theory  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402
from hw.e3c import cut as E3CUT  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402
import test_e2l_drift as E2  # noqa: E402
import test_e2f_drift as E2F  # noqa: E402
import test_e2k_drift as K  # noqa: E402

PROFILE, WHITE, PFA, AMPLITUDE = K.PROFILE, K.WHITE, K.PFA, K.AMPLITUDE
SPACING, FIRST, TAPS, STRIDE = K.SPACING, K.FIRST, K.TAPS, K.STRIDE
LAW, START = K.LAW, K.START             # E2K's ruled colour and its start
BLOCKS, CHANGE_BLOCK, BLOCK_TRIALS = 44, K.CHANGE_BLOCK, K.BLOCK_TRIALS
RESET_BLOCKS = (4, 12)                  # E2K's: a reset with the updates before blocks 4 and 12
ORDER = 2                               # the whitening learner's order, LRN-W's order_max (ruled 06:04)
NAMED_T = BLOCKS - 1                    # rule 5: the named set is made at u_43, committed at c_43, epoch 44
CURVE = (7, 11, 12, 13, 15, 19, 27, 35)  # the curve's sets, made at u_t, both orders
MODELS = ("whitening", "reset")         # the learner at ORDER, and at order 0 (v1.0's reset learner)
FULL_M_CAL, FULL_N, FULL_SEED = K.FULL_M_CAL, K.FULL_N, 2026121002
SHORT_M_CAL, SHORT_N, SHORT_SEED = K.SHORT_M_CAL, K.SHORT_N, 2026121003
HELD_BLOCK = K.HELD_BLOCK               # a held-out recording's frames; a training recording is one block's
VECTORS = os.path.join(ROOT, "vectors", "ew")


# ------------------------------------------------------------ the experiment's parts

def make_plan(name, block_trials, m_cal, n, seed, blocks=BLOCKS, held_block=HELD_BLOCK, delay=E2F.DELAY,
              guard=E2F.GUARD, update_frames=E2F.UPDATE_FRAMES):
    """Everything about a part that is known before a sample is drawn: E2F's plan (`test_e2f_drift.make_plan`) over
    `blocks` training blocks, with the colour and the recordings' cut as E2K's (`test_e2k_drift.make_plan`)."""
    bf = SPACING * block_trials
    e = blocks * bf
    h = e + bf
    b = h + STRIDE * m_cal
    updates = [bf * (t + 1) for t in range(blocks)]
    return {"name": name, "blocks": blocks, "block_trials": block_trials, "block_frames": bf,
            "change": CHANGE_BLOCK * bf, "training_end": e, "updates": updates,
            "commits": [u + delay for u in updates], "resets": [updates[k - 1] for k in RESET_BLOCKS],
            "delay": delay, "guard": guard, "update_frames": update_frames, "probe": [updates[-1] + delay, h],
            "A": h, "B": b, "m_cal": m_cal, "n": n, "m": m_cal + n, "length": b + SPACING * n, "seed": seed,
            "white": list(WHITE), "law": list(LAW), "start": list(START), "held_block": held_block}


def plan(form):
    """`form` is "short" or "full"."""
    if form == "short":
        return make_plan("short", BLOCK_TRIALS, SHORT_M_CAL, SHORT_N, SHORT_SEED)
    if form == "full":
        return make_plan("full", BLOCK_TRIALS, FULL_M_CAL, FULL_N, FULL_SEED)
    raise ValueError("there is no form %r: a form is \"short\" or \"full\"" % (form,))


def trial_indexes(p):
    """Every trial's truth index, as the plan states it: the training trials, then the test trials."""
    return [FIRST + SPACING * i for i in range(p["blocks"] * p["block_trials"])] + \
           [p["B"] + FIRST + SPACING * i for i in range(p["n"])]


def schedule_for(p):
    """The part's injection set: e0 at every trial."""
    return [E2.record(j, "e0") for j in trial_indexes(p)]


def held_blocks(t, blocks=BLOCKS):
    """The training blocks the learner's set made at u_t is made from, as the plan states them: those since the last
    reset at or before block t."""
    if not 0 <= t < blocks:
        raise ValueError("there is no block %r of %d" % (t, blocks))
    last = max([0] + [r for r in RESET_BLOCKS if r <= t])
    return list(range(last, t + 1))


# ------------------------------------------------------------ rule 1: the injection set

_committed = {}


def committed_sets(stage="e2w"):
    """vectors/ew/injection_sets.json's sets of one stage, "e2w" or "e1w", by form."""
    if not _committed:
        with open(os.path.join(VECTORS, "injection_sets.json"), encoding="utf-8") as fh:
            _committed.update(json.load(fh)["sets"])
    return _committed[stage]


def check_injection_set(p, schedule, committed=None):
    """E2's check (`test_e2l_drift.check_injection_set`), against this experiment's committed sets."""
    return E2.check_injection_set(p, schedule, committed_sets() if committed is None else committed)


# ------------------------------------------------------------ the prediction, before any run

def window_band(a1, a2, taps=TAPS):
    """sigma_w^2 times the precision matrix of `taps` consecutive frames of the stationary law of order 2 (a1, a2),
    exactly, for Fractions a1 and a2 (E2K's `window_precision`, for a law that is not of integers over one
    denominator). Returns a list of rows of Fractions."""
    a1, a2 = Fraction(a1), Fraction(a2)
    m = [[Fraction(0)] * taps for _ in range(taps)]
    m[0][0] += 1 - a2 * a2
    m[1][1] += 1 - a2 * a2
    m[0][1] += -a1 * (1 + a2)
    m[1][0] += -a1 * (1 + a2)
    for t in range(2, taps):
        v = {t: Fraction(1), t - 1: -a1, t - 2: -a2}
        for i, x in v.items():
            for j, y in v.items():
                m[i][j] += x * y
    return m


def limit_law(t, order=ORDER):
    """The law the learner's set at u_t estimates, in the limit of many windows, exactly: Yule-Walker of `order` from
    the lag sums of its held blocks, each block's lag-k products over their own count (LRN-W's estimate, ruled), so
    each lag is the mean of the blocks' autocovariances: sigma^2 at lag 0 for a white block, the law's gamma_k for a
    coloured one. (0, 0) at order 0, and for blocks all white."""
    if order == 0:
        return (Fraction(0), Fraction(0))
    blocks = held_blocks(t)
    gam = K.autocovariance(LAW, order + 1)
    white = Fraction(WHITE[0], WHITE[1]) ** 2
    r = [sum((white if k == 0 else Fraction(0)) if b < CHANGE_BLOCK else gam[k] for b in blocks) for k in range(order + 1)]
    if order == 1:
        return (r[1] / r[0], Fraction(0))
    if order != 2:
        raise ValueError("the prediction is worked for orders 0 to 2, not %r" % (order,))
    det = r[0] * r[0] - r[1] * r[1]
    return ((r[1] * r[0] - r[1] * r[2]) / det, (r[0] * r[2] - r[1] * r[1]) / det)


def prediction(t, order=ORDER):
    """The first-order prediction of the learner's set at u_t, at `order` (docs/model/ew.md): the set is B (s + e),
    B the window's band for the limit law (`limit_law`; the identity at order 0), s the pulse and e the mean
    difference of its noise windows, N = 128 x blocks of each label, so e has covariance 2/N times the mean of its
    blocks' (sigma^2 I for a white block, C for a coloured one). Its deflection in the colour is then, to first
    order, <s, B s> / sqrt(s B C B s + tr(B C B Cov(e))). At order 0 this is E2K's `prediction`. Returns
    (white blocks, coloured blocks, (a1, a2) as floats, d, P_D)."""
    blocks = held_blocks(t)
    bw = sum(1 for b in blocks if b < CHANGE_BLOCK)
    bc = len(blocks) - bw
    n = BLOCK_TRIALS * len(blocks)
    a1, a2 = limit_law(t, order)
    band = np.array([[float(v) for v in row] for row in window_band(a1, a2)])
    cm = K.covariance(LAW, TAPS)
    s = np.array(K.facts()["injected"], dtype=float)
    white = (WHITE[0] / WHITE[1]) ** 2
    cov_e = 2.0 * BLOCK_TRIALS * (bw * white * np.eye(TAPS) + bc * cm) / (n * n)
    bcb = band @ cm @ band
    d = float(s @ band @ s) / math.sqrt(float(s @ bcb @ s) + float(np.trace(bcb @ cov_e)))
    return bw, bc, (float(a1), float(a2)), d, theory.pd_matched(PFA, d)


# The first order at the curve's t and the named t, both orders, as the ledger wrote it at 06:09 (EW.md), before any
# run of the experiment. The draws behind the design (05:59) put the whitening learner's mean within 0.0003 of the
# first order at N = 2,048 to 4,096 a label: the law's own noise costs nothing visible there.
PREDICTED = {
    ORDER: {7: 0.151298, 11: 0.201206, 12: 0.298165, 13: 0.332468, 15: 0.352496, 19: 0.363356, 27: 0.369015,
            35: 0.370937, 43: 0.371905},
    0: {7: 0.151298, 11: 0.147772, 12: 0.099933, 13: 0.120354, 15: 0.134716, 19: 0.143443, 27: 0.148290,
        35: 0.149986, 43: 0.150850},
}
PREDICTED_FROZEN, PREDICTED_WHITENED = K.PREDICTED_FROZEN, K.PREDICTED_WHITENED


# ------------------------------------------------------------ the noise on file

def drift(p):
    """The part's noise: white, then the ruled colour from the change, under the part's seed (E2K's)."""
    return K.drift(p)


def recording_blocks(p):
    """Each recording's [first, end), E2K's cut: the training stretch in blocks of the plan's block, the held-out
    stretch in blocks of `held_block`, so that H and B, where the card's pieces meet, are each a recording's first
    frame."""
    return K.recording_blocks(p)


def recording_name(p, k):
    return "ew-e2w-%s-%03d.rec" % (p["name"], k)


def write_recordings(p, folder):
    """Write the part's noise as recordings in `folder` (E2K's `write_recordings`, under this experiment's names).
    Returns the listing: each file's name, first frame, frames and payload SHA-256."""
    frames = iter(drift(p))
    out = []
    for k, (lo, hi) in enumerate(recording_blocks(p)):
        block = [next(frames) for _ in range(hi - lo)]
        path = os.path.join(folder, recording_name(p, k))
        assert source.record(PROFILE, block, path) == hi - lo
        out.append({"file": recording_name(p, k), "first": lo, "frames": hi - lo,
                    "payload_sha256": K.header_sha256(path)})
    return out


_recordings = {}


def committed_recordings(form):
    """vectors/ew/recordings.json's listing of a form."""
    if not _recordings:
        with open(os.path.join(VECTORS, "recordings.json"), encoding="utf-8") as fh:
            _recordings.update(json.load(fh)["forms"])
    return _recordings[form]


def record_form(form, folder):
    """Write a form's recordings in `folder` and hold them to the committed listing. Returns 0 when they are it."""
    p = plan(form)
    os.makedirs(folder, exist_ok=True)
    written = write_recordings(p, folder)
    try:
        want = committed_recordings(form)
    except (OSError, KeyError):
        want = None
    print(json.dumps(written, indent=1))
    same = written == want
    print("E2W %s: %d recordings written in %s, %d frames; %s" % (
        form, len(written), folder, sum(e["frames"] for e in written),
        "each the committed one" if same else "NOT the committed listing"))
    return 0 if same else 1


def main(argv):
    if len(argv) == 3 and argv[0] == "--record" and argv[1] in ("short", "full"):
        return record_form(argv[1], argv[2])
    print("usage: python tests/test_ew_e2w.py --record short|full <folder>", file=sys.stderr)
    return 2


# ------------------------------------------------------------ the tests

def tree_seeds():
    return E2F.tree_seeds()


def test_ew_e2w_the_setup_is_the_one_stated():
    for form, want in (("short", (1249280, 1761280, 12000, 2026121003, 61)),
                       ("full", (7137280, 13537280, 150000, 2026121002, 245))):
        p = plan(form)
        assert (p["B"], p["length"], p["m"], p["seed"], len(recording_blocks(p))) == want, form
        assert (p["training_end"], p["change"], p["block_frames"], p["A"]) == (720896, 131072, 16384, 737280)
        assert p["updates"] == [16384 * (t + 1) for t in range(44)]
        assert p["commits"] == [16384 * (t + 1) + 8192 for t in range(44)]
        assert p["resets"] == [65536, 196608] and p["probe"] == [729088, 737280] and p["A"] % 64 == 0
        assert (p["updates"][NAMED_T], p["commits"][NAMED_T]) == (720896, 729088)
        s = schedule_for(p)
        assert len(s) == 5632 + p["n"] and s[-1]["index"] == p["length"] - TAPS and {r["pulse_id"] for r in s} == {0}
        assert max(r["index"] for r in s if r["index"] < p["A"]) + TAPS == p["training_end"], \
            "no injection from the training's end to H: the wait and the probe are noise alone"
        blocks = recording_blocks(p)
        assert blocks[0] == (0, 16384) and blocks[44] == (720896, p["A"]) and blocks[45] == (p["A"], p["A"] + 64000)
        assert blocks[-1][1] == p["length"] and all(x[1] == y[0] for x, y in zip(blocks, blocks[1:]))
        assert p["B"] in [lo for lo, _hi in blocks], "B, where the card's pieces meet, is a recording's first frame"
        # the card's learner piece of the full form, 0 to B, fits one segment beside its replay (hw/e3c/cut.py)
        assert p["B"] <= E3CUT.most_frames(PROFILE) == 7894923
        # E2F's script over 44 blocks: 90 operations, each at its canonical placement inside its window
        ops, wins, placed = E2F.the_script(p)
        assert len(ops) == 90 and [o["op"] for o in ops].count("reset") == 2
        assert [o["arg"] for o in ops if o["op"] == "reset"] == [65536, 196608]
        assert placed[0] == 0 and all(at == lo + 1024 for o, at, (lo, _hi) in zip(ops[1:], placed[1:], wins[1:])
                                      if o["op"] != "reset")
    assert (PROFILE, WHITE, PFA, SPACING, FIRST, TAPS, STRIDE) == ("s16x1", (1477, 1), 0.01, 128, 64, 64, 64), "E2's own"
    assert LAW == (734, -361, 400, 167943, 1000) and START == (19497, 50)
    assert (BLOCKS, CHANGE_BLOCK, BLOCK_TRIALS, RESET_BLOCKS, ORDER, NAMED_T) == (44, 8, 128, (4, 12), 2, 43)
    assert held_blocks(NAMED_T) == list(range(12, 44)) and BLOCK_TRIALS * len(held_blocks(NAMED_T)) == 4096
    assert [len(held_blocks(t)) * BLOCK_TRIALS for t in CURVE] == [512, 1024, 128, 256, 512, 1024, 2048, 3072]
    # no two streams of the tree share a word: E2F's check, with this file's seeds among them
    seeds = sorted(set(tree_seeds()) | {SHORT_SEED, FULL_SEED})
    assert FULL_SEED in seeds and SHORT_SEED in seeds and len(seeds) >= 40
    inverse = pow(source.GAMMA, -1, 1 << 64)
    apart = min(min((x - y) * inverse % (1 << 64), (y - x) * inverse % (1 << 64)) for x in seeds for y in seeds if x != y)
    print("E2W seeds: %d seeds in the tree, the closest two %d words apart (2^%.2f)" % (len(seeds), apart,
                                                                                        math.log2(apart)))
    assert apart > 1 << 40 and plan("full")["length"] < 1 << 25


def test_gate_comparison_rules__ew_e2w_rule_1_every_injection_set_is_the_committed_one_by_two_implementations():
    for form in ("short", "full"):
        p = plan(form)
        s = schedule_for(p)
        want = committed_sets()[form]
        assert records.digest("truth", s) == (want["sha256"], want["records"]), form
        assert E1.independent_digest(s) == (want["sha256"], want["records"]), form
        assert check_injection_set(p, s) == want["sha256"]
        stated = {"training_blocks": p["blocks"], "trials_a_block": p["block_trials"], "calibration_scores": p["m_cal"],
                  "test_trials": p["n"], "training_end": p["training_end"], "A": p["A"], "B": p["B"],
                  "length": p["length"], "change_index": p["change"], "pulse_id": 0, "records": len(s),
                  "first_test_index": p["B"] + FIRST, "last_index": s[-1]["index"],
                  "first_test_record_hex": records.pack("truth", s[p["blocks"] * p["block_trials"]]).hex()}
        assert {k: want[k] for k in stated} == stated, form


def test_ew_e2w_the_prediction_is_the_ledgers():
    got = {order: {t: round(prediction(t, order)[4], 6) for t in CURVE + (NAMED_T,)} for order in (ORDER, 0)}
    print("E2W prediction, first order: %s" % (got,))
    assert got == PREDICTED
    # at order 0 it is E2K's first order (`test_e2k_drift.prediction`), the same blocks
    for t in K.JUDGED:
        assert abs(prediction(t, 0)[4] - K.prediction(t - K.JUDGED[0])[3]) < 1e-12, t
    # from the second reset on, at order 2, it is the plan's T2: the whitened filter's d times the cosine of
    # d^2 / (d^2 + 2T / N), N = 128 x the coloured blocks
    (_df, frozen), (dw, whitened) = K.predicted_frozen_and_whitened()
    assert (round(frozen, 6), round(whitened, 6)) == (PREDICTED_FROZEN, PREDICTED_WHITENED)
    for t in CURVE[2:] + (NAMED_T,):
        n = BLOCK_TRIALS * len(held_blocks(t))
        t2 = theory.pd_matched(PFA, dw * math.sqrt(dw * dw / (dw * dw + 2.0 * TAPS / n)))
        assert abs(prediction(t, ORDER)[4] - t2) < 1e-9, t
    # the law's limit at order 2 from coloured blocks is the ruled law, exactly
    assert limit_law(NAMED_T) == (Fraction(367, 200), Fraction(-361, 400))
    assert limit_law(7) == (0, 0) and limit_law(NAMED_T, 0) == (0, 0)


def one_window_short(p):
    """The control's layout: the plan with its last training trial dropped, 5,631 training trials."""
    return [r for r in schedule_for(p) if r["index"] != p["training_end"] - TAPS]


def test_control_comparison_rules__ew_e2w_rule_1_a_layout_one_window_short_is_refused():
    for form in ("short", "full"):
        p = plan(form)
        s = one_window_short(p)
        assert len(s) == len(schedule_for(p)) - 1
        with pytest.raises(LearnRefusal) as e:
            check_injection_set(p, s)
        assert e.value.name == "INJECTION_SET"
        with pytest.raises(LearnRefusal) as e:          # and a plan whose name no set is committed for
            check_injection_set(dict(p, name="other"), schedule_for(p))
        assert e.value.name == "INJECTION_SET"


# ------------------------------------------------------------ the recordings

@pytest.fixture(scope="module")
def short_folder(tmp_path_factory):
    """The short form's recordings, written once for this file's tests in a temporary folder."""
    folder = tmp_path_factory.mktemp("ew-e2w-short")
    written = write_recordings(plan("short"), str(folder))
    return str(folder), written


def test_ew_e2w_the_recordings_are_the_committed_ones(short_folder):
    folder, written = short_folder
    assert written == committed_recordings("short"), "the short form's files are the committed ones"
    for form in ("short", "full"):
        listing = committed_recordings(form)
        assert [(e["first"], e["first"] + e["frames"]) for e in listing] == recording_blocks(plan(form)), form
        assert [e["file"] for e in listing] == [recording_name(plan(form), k) for k in range(len(listing))], form
        assert len({e["payload_sha256"] for e in listing}) == len(listing), "no two files the same noise"
    assert (len(committed_recordings("short")), len(committed_recordings("full"))) == (61, 245)
    # the first two files replayed are the stream's first frames
    head = list(K.replayed(folder, committed_recordings("short")[:2], []))
    frames = iter(drift(plan("short")))
    assert head == [next(frames) for _ in range(2 * 16384)]


def test_control_comparison_rules__ew_e2w_a_recording_with_one_sample_changed_is_refused(short_folder, tmp_path):
    """Control C3: one sample of one recording after the change, changed by one, written again with its own header
    (so the file is a good recording of other noise), is refused against the listing, REPLAY_HASH; the same change
    made in the payload alone, the header left, is refused by the model's replay itself."""
    folder, written = short_folder
    k = 9                                          # frames 147,456 .. 163,839: after the change, before the reset at 12
    e = written[k]
    frames = list(K.replayed(folder, [e], []))
    changed = list(frames)
    changed[100] = tuple(v + 1 for v in changed[100])
    path = str(tmp_path / e["file"])
    source.record(PROFILE, changed, path)
    with pytest.raises(Refusal) as got:
        list(K.replayed(str(tmp_path), [e], []))
    assert got.value.name == "REPLAY_HASH"
    with open(os.path.join(folder, e["file"]), "rb") as fh:
        data = bytearray(fh.read())
    data[source.HEADER_BYTES + 200] ^= 1           # one bit of one sample, the header's hash left as it was
    with open(path, "wb") as fh:
        fh.write(bytes(data))
    with pytest.raises(Refusal) as got:
        list(K.replayed(str(tmp_path), [e], []))
    assert got.value.name == "REPLAY_HASH"
    print("CONTROL E2W recordings: file %d with one sample changed refused, REPLAY_HASH, written again whole and "
          "changed in its payload alone" % k)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
