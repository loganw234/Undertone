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
              BEFORE THE RUN; v1.0's reset learner, the same learner at order 0 on the same recordings and script:
              in the full run a second learning pass (`second_pass`), each of its sets held equal to v1.0's two calls
              on the whitening run's own D at u_t (`order0_blob`; the sums, counts and D do not depend on the
              order); in the short form the sets from D, held to a second pass on the small plan (the lead's
              ruling, received by 06:38);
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

WHAT IS BUILT: the plan, the injection sets (rule 1), the prediction, the recordings, and the run, its part, its
instruments, its plan's check and the named model (`measure`, `evaluate`, `instruments`, `not_as_stated`, `report`;
the judge is tests/test_ew_judge.py). The run takes ("order", p), which only LRN-W's learner makes; it is in this
branch since its merge (05d4293).

AN UPDATE THAT MAKES NO SET (UNMADE, ruled (a)): LRN-W's learner refuses a law whose estimate is not positive
definite, WHITEN_LAW, and that update makes no set. The part keeps its point as an entry "unmade" with no figure, read
or pair, and lists it in "curve_unmade"; the judge prints it "no set, WHITEN_LAW"; V1 to V5 read t = 43 alone, and an
unmade t = 43 fails V3 and V4 by that name. Its commit exchanges back (`epoch_sets`).

WHAT THIS DOES NOT SHOW: anything about the fabric's clocks, or on the card; anything at another colour, amplitude,
noise level or profile. It is evidence about sensitivity, by the statistics' authority (stats/coloured.py), in
software, for the learner the fabric holds, and bit identity of nothing. Its limits are docs/model/ew.md's.
"""
import ast
import hashlib
import json
import math
import os
import sys
import tempfile
import types
from fractions import Fraction

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _path in (ROOT, HERE):              # run as a script: the tree, and E1's, E2's, E2F's and E2K's scripts beside it
    if _path not in sys.path:
        sys.path.insert(0, _path)

from spec import constants as C  # noqa: E402
from model import records, source, weights  # noqa: E402
from model import run as MRun  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import theory  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from learn import handover  # noqa: E402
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
COUNT_BITS, CORE_CHECK = K.COUNT_BITS, K.CORE_CHECK
NAMED = {"whitening": NAMED_T}          # rule 5: the reported model, named before the run
LAW_FRAC_BITS = C.LEARN_LAW_FRAC_BITS      # the definition's law_frac_bits: a law's A_m is a_m in 2^-24
LAW_SD = (0.00686, 0.00661)             # the named set's a1 and a2 over 400 training draws, their sd (ew.md, EW9)
LAW_Z = 5                               # V1: the named set's law within this many of those sd of the ruled law
# The one name an update of the stated run may end unmade by: the model's own outcome where the lag sums' estimate is
# not positive definite (LRN-W's design, its limits), about 0.006 at the 128 pairs of t = 12 (ew.md, EW26). Ruled (a),
# the coordinator's word received at 07:55: an unmade update on the curve is an entry "no set, WHITEN_LAW" that the
# judge prints, V1 to V5 read t = 43 alone, and an unmade t = 43 fails V4 by name.
UNMADE = "WHITEN_LAW"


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


# ------------------------------------------------------------ the run: the learner that whitens, and v1.0's sets beside it

def ordered(p, order, ops=None, placed=None):
    """E2F's script over the plan's blocks at its canonical placements (or `ops` at `placed`), with ("order", `order`)
    first at next index 0: (ops, placed). The first update is also placed at 0, after it in the host's order, so the
    order is in force when every update is named."""
    if ops is None:
        ops, _wins, placed = E2F.the_script(p)
    return [{"op": "order", "arg": order}] + [dict(o) for o in ops], [0] + list(placed)


def law_of(u):
    """An update's law on its one channel, [A_1, .., A_p] in units of 2^-LAW_FRAC_BITS, or None (order 0, or none
    made)."""
    law = u.get("law")
    return None if law is None else [int(v) for v in law[0]]


def pack_set(coeffs):
    """A set's blob as v1.0's learner and the experiment pack one channel's set: the matched filter's configuration
    (hw/e2k/e2k.py's `pack_set`, `model.learner`'s `_pack`)."""
    return weights.pack(PROFILE, [{0: tuple(coeffs)}], (1,), C.RECTIFIERS["pass"], 1, 0)


def order0_blob(u):
    """v1.0's set from an update's own difference of means D: `model.weights.quantise`, then the matched filter's
    packing (`pack_set`), the two calls v1.0's learner makes on the values it holds. LRN-W's learner at order 0
    is these calls on these values (its design, item 4), and its sums, counts and D do not depend on the order, so this
    is the set v1.0's reset learner makes at the same update on the same frames: held so against a second learning
    pass at order 0 on the small plan (`test_ew_e2w_on_small_v10s_sets_are_a_second_pass_at_order_0`). None when D
    is all zero."""
    if u.get("difference") is None:
        return None
    try:
        return pack_set(weights.quantise(list(u["difference"])))
    except Refusal:
        return None


def measure(p, folder, listing, schedule=None, committed=None, ops=None, placed=None, update_frames=None,
            progress=None):
    """Run one part through the model (E2K's `measure`, `test_e2k_drift.measure`): the recordings replayed, the
    injector, the learner with the script at ORDER, then the core alone on H. Rule 1 is checked before a frame is
    read. `schedule`, `committed`, `ops`, `placed` and `update_frames` are for the controls; the experiment passes
    none."""
    if ops is None:
        ops, placed = ordered(p, ORDER)
    return K.measure(p, folder, listing, schedule=schedule_for(p) if schedule is None else schedule,
                     committed=committed_sets() if committed is None else committed, ops=ops, placed=placed,
                     update_frames=update_frames, progress=progress)


def learn_again(p, got, order, ops=None, placed=None):
    """The same frames [0, H) learned again from the frozen set at `order` (`model.run.learning`): the learner."""
    a = p["A"]
    head = [r for r in schedule_for(p) if r["index"] < a]
    ops, placed = ordered(p, order, ops, placed)
    _recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in got["noise"][:a]), head, a,
                                                     E2.facts()["frozen_blob"], E2F.placed_script(ops, placed),
                                                     p["update_frames"], COUNT_BITS)
    return learner, outcomes


# The lead's ruling, received by 06:38: the full run's v1.0 sets are a second learning pass at order 0, held equal to
# the sets from D; the short form's are the sets from D.
ORDER0_HOW = {"full": "second pass", "short": "from D"}


def second_pass(p, got):
    """The literal second learning pass at order 0 (`learn_again`): v1.0's reset learner itself on the same frames
    and script. {"learner", "outcomes"}."""
    learner, outcomes = learn_again(p, got, 0)
    return {"learner": learner, "outcomes": outcomes}


def order0_facts(p, got, second=None):
    """How the part's v1.0 sets were made, and what the second pass did when there was one: its outcomes and updates
    as the part records them, and the updates whose set is not v1.0's two calls on the whitening run's own D."""
    if second is None:
        return {"how": "from D", "outcomes": None, "updates": None, "sets_differ_from_d": None}
    ups, theirs = second["learner"].updates, got["learner"].updates
    differ = [t for t in range(max(len(ups), len(theirs)))
              if t >= len(ups) or t >= len(theirs) or ups[t]["blob"] != order0_blob(theirs[t])]
    return {"how": "second pass",
            "outcomes": [[i, op, arg, name] for i, op, arg, name in second["outcomes"]],
            "updates": [[u["u"], u["counts"][0], u["counts"][1], u["outcome"], u.get("order"), u.get("name")]
                        for u in ups],
            "sets_differ_from_d": differ}


def order0_reasons(p, z):
    """Why a part's second pass at order 0 is not the plan's: its operations the script's with ("order", 0) first,
    each update made at order 0 from the plan's blocks. Empty for a part without one."""
    if (z or {}).get("how") != "second pass":
        return []
    ops, placed = ordered(p, 0)
    counts = [p["block_trials"] * len(held_blocks(t, p["blocks"])) for t in range(p["blocks"])]
    want = {"outcomes": [[at, o["op"], o["arg"], None] for o, at in zip(ops, placed)],
            "updates": [[u, n, n, "made", 0, None] for u, n in zip(p["updates"], counts)]}
    return ["the second pass at order 0: %s is %r, the plan's is %r" % (k, z.get(k, "missing"), v)
            for k, v in want.items() if z.get(k, "missing") != v]


def epoch_sets(p, got):
    """Each epoch's coefficients in the training stretch, as the core's store holds them (`model.weights.Store`): the
    frozen blob's, then at each commit the shadow's. A made update writes its set to the shadow; an unmade one writes
    nothing (UNMADE, ruled (a)), and the store's shadow after a swap holds the set that was active, so its commit
    exchanges back: that epoch runs the set active before the last swap. With every update made, E2F's
    `epoch_sets`."""
    frozen =list(E2.facts()["frozen_coeffs"])
    active, shadow, sets = frozen, frozen, [frozen]
    for u in got["learner"].updates:
        if u["blob"] is not None:
            shadow = list(handover.coefficients(u["blob"])[0])
        active, shadow = shadow, active
        sets.append(active)
    return sets


def training_replay(p, got):
    """E2F's `training_replay` over this file's `epoch_sets`: how many of the records 0 .. H - 1 are not the
    statistics' exact filter of the training frames under their epoch's set, each epoch from the commit that began it,
    with every flag 0. 0 when the stretch is as stated."""
    recs, x =got["records"], got["train"].astype(np.int64)
    bounds = [0] + list(p["commits"]) + [p["A"]]
    differ = 0
    for e, coeffs in enumerate(epoch_sets(p, got)):
        lo, hi = bounds[e], bounds[e + 1]
        low = max(0, lo - (TAPS - 1))
        assert stat_matched.scores_are_exact(PROFILE, coeffs)
        want = stat_matched.matched_scores(x[low:hi].reshape(-1, 1), PROFILE, coeffs)[lo - low:].astype(np.int64)
        for k, r in enumerate(recs[lo:hi]):
            differ += (r["index"], r["epoch"], r["flags"], r["score"]) != (lo + k, e, 0, int(want[k]))
    return differ + abs(len(recs) - p["A"])


def added_counts(p, got):
    """E2K's `added_counts` on this plan's trials: at each trial, the samples the stream holds less its noise, and
    elsewhere whether anything was added."""
    js = np.array(trial_indexes(p), dtype=np.int64)
    delta = np.concatenate([got["train"], got["held"]]).astype(np.int64) - got["noise"].astype(np.int64)
    windows = js[:, None] + np.arange(TAPS)
    pulse = np.array(K.facts()["injected"], dtype=np.int64)
    e0 = int(np.all(delta[windows] == pulse, axis=1).sum())
    outside = np.ones(delta.size, dtype=bool)
    outside[windows.ravel()] = False
    return {"trials": int(js.size), "e0": e0, "not_e0": int(js.size) - e0,
            "added_outside_trials": int(np.count_nonzero(delta[outside]))}


def run_facts(p, got):
    """What the run's script, learner and records did, as the part records it (E2F's `run_facts`, over the plan's
    blocks, with each update's order, name and law)."""
    learner = got["learner"]
    starts = {}
    for r in got["records"]:
        starts.setdefault(r["epoch"], r["index"])
    return {"outcomes": [[i, op, arg, name] for i, op, arg, name in got["outcomes"]],
            "updates": [[u["u"], u["counts"][0], u["counts"][1], u["outcome"], u.get("order"), u.get("name")]
                        for u in learner.updates],
            "laws": [law_of(u) for u in learner.updates],
            "resets_made": [[x["r"], x["made"]] for x in learner.resets],
            "epoch_starts": [starts.get(e) for e in range(1, p["blocks"] + 1)],
            "last_window_judged_at": max([n for n, _j, _label, outcome in learner.log if outcome == "taken"] or [None]),
            "held_out_epochs": got["held_out_epochs"]}


def unmade_at(facts):
    """The updates (by t) the run's own record says ended unmade, and by which name: {t: name}."""
    ups = facts.get("updates")
    if not isinstance(ups, list):
        return {}
    return dict((t, u[5]) for t, u in enumerate(ups) if isinstance(u, list) and len(u) == 6 and u[3] == "unmade")


def run_reasons(p, facts):
    """Why a run's script, learner and epochs are not the plan's: a list, empty when they are. Each update is made at
    ORDER, or ends unmade by UNMADE, the model's own outcome (ruled (a)); an unmade update carries no law."""
    ops, placed = ordered(p, ORDER)
    counts = [p["block_trials"] * len(held_blocks(t, p["blocks"])) for t in range(p["blocks"])]
    want = {"outcomes": [[at, o["op"], o["arg"], None] for o, at in zip(ops, placed)],
            "resets_made": [[r, r + 1] for r in p["resets"]],
            "epoch_starts": list(p["commits"]),
            "last_window_judged_at": p["training_end"],
            "held_out_epochs": [p["blocks"]]}
    reasons = ["the run: %s is %r, the plan's is %r" % (k, facts.get(k, "missing"), v)
               for k, v in want.items() if facts.get(k, "missing") != v]
    made = [[u, n, n, "made", ORDER, None] for u, n in zip(p["updates"], counts)]
    ups = facts.get("updates", "missing")
    if not isinstance(ups, list) or len(ups) != len(made) or \
            any(u != m and u != m[:3] + ["unmade", ORDER, UNMADE] for u, m in zip(ups, made)):
        reasons.append("the run: updates is %r, the plan's is %r, each made or unmade by %s" % (ups, made, UNMADE))
    unmade = unmade_at(facts)
    laws = facts.get("laws")
    if not isinstance(laws, list) or len(laws) != p["blocks"] or \
            any(x is not None if t in unmade else
                (not isinstance(x, list) or len(x) != ORDER or any(type(v) is not int for v in x))
                for t, x in enumerate(laws)):
        reasons.append("the run: its laws are %r, not one of %d integers for each of %d updates, or none for an "
                       "unmade one" % (laws, ORDER, p["blocks"]))
    return reasons


# ------------------------------------------------------------ the part

def evaluate(p, got, extra=None, second=None):
    """One part's record: everything the judge reads, from the run (E2K's `evaluate`, both orders). For each t of the
    curve and the named t: the whitening learner's set at u_t (the core's own reads at the named t, else a replay of
    H) and v1.0's (a replay of H); each compared with the frozen model and the whitened filter, and the whitening
    learner's with v1.0's at the same t, each at an equal false-alarm rate. v1.0's set is the second pass's at u_t when
    `second` is given (`second_pass`, the full run's), else the same update's D through v1.0's two calls
    (`order0_blob`, the short form's); "order0" in the part says which, and holds the one to the other. An update that
    ended unmade (UNMADE, ruled (a)) is an entry with its name under "unmade", where and how it was to be made, and no
    figure, read or pair; "curve_unmade" lists their t."""
    f = K.facts()
    zeros = [u["blob"] for u in second["learner"].updates] if second is not None else \
        [order0_blob(u) for u in got["learner"].updates]
    frozen = K.entry_of(p, got, "frozen", None, f["frozen_blob"], 0)
    whitened = K.entry_of(p, got, "whitened", None, f["whitened_blob"], 0)
    frozen["pairs"], whitened["pairs"] = {}, {"frozen": K.pair_counts(frozen, whitened)}
    curve = []
    for t in CURVE + (NAMED_T,):           # one t at a time: a full part's records are many
        u = got["learner"].updates[t]
        blocks = held_blocks(t, p["blocks"])
        common = {"t": t, "u": u["u"], "counts": list(u["counts"]), "held_blocks": blocks,
                  "records": p["block_trials"] * len(blocks)}
        reset = K.entry_of(p, got, "reset", t, zeros[t], t + 1)
        reset.update(common, order=0, law=None)
        reset["pairs"] = {"frozen": K.pair_counts(frozen, reset), "whitened": K.pair_counts(whitened, reset)}
        live = t == NAMED_T
        if u["blob"] is None:               # ruled (a): no set, its name; no figure, no reads, no pair
            whit = {"model": "whitening", "g": t, "epoch": t + 1, "in_stream": False, "unmade": u.get("name")}
            whit.update(common, order=u.get("order"), law=law_of(u), pairs={})
        else:
            whit = K.entry_of(p, got, "whitening", t, u["blob"], t + 1, got["reads"] if live else None)
            whit.update(common, order=u.get("order"), law=law_of(u))
            whit["pairs"] = {"frozen": K.pair_counts(frozen, whit), "whitened": K.pair_counts(whitened, whit),
                             "reset": K.pair_counts(reset, whit)}
            del whit["_entry"]
        del reset["_entry"]
        curve += [whit, reset]
    del frozen["_entry"], whitened["_entry"]
    last = got["learner"].updates[-1]
    probe = E2F.probe_of(p, got) if last["blob"] is not None else \
        {"records": p["probe"][1] - p["probe"][0], "rank": None, "exact": None, "equals_named": None}
    stream = hashlib.sha256(got["train"].tobytes() + got["held"].tobytes()).hexdigest()
    part = {"stage": "e2w", "name": p["name"], "seed": p["seed"], "profile": PROFILE, "white": list(WHITE),
            "law": list(LAW), "start": list(START), "pfa": PFA, "amplitude": list(AMPLITUDE), "taps": TAPS,
            "spacing": SPACING, "blocks": p["blocks"], "block_trials": p["block_trials"], "change": p["change"],
            "training_end": p["training_end"], "A": p["A"], "B": p["B"], "length": p["length"], "m_cal": p["m_cal"],
            "n": p["n"], "m": p["m"], "delay": p["delay"], "guard": p["guard"], "update_frames": p["update_frames"],
            "count_bits": COUNT_BITS, "order": ORDER, "law_frac_bits": LAW_FRAC_BITS, "resets": list(p["resets"]),
            "probe_stretch": list(p["probe"]), "held_block": p["held_block"], "spec_sha256": C.SPEC_SHA256,
            "injection_sha256": got["injection_sha256"], "stream_sha256": stream,
            "noise_sha256": hashlib.sha256(got["noise"].tobytes()).hexdigest(), "recordings": got["recordings"],
            "flags": got["flags"], "training_replay_differ": training_replay(p, got),
            "probe": probe, "epoch_ranks": E2F.epoch_ranks(p, got), "added": added_counts(p, got),
            "rate_floor": E1.rate_floor(p["m"]), "rate_label": E1.rate_label(PFA, p["m"]), "named": dict(NAMED),
            "peak_offsets": {"frozen on e0": E2.peak_offset(f["frozen_blob"], "e0"),
                             "whitened on e0": E2.peak_offset(f["whitened_blob"], "e0")},
            "entries": [frozen, whitened] + curve, "order0": order0_facts(p, got, second),
            "curve_unmade": [e["g"] for e in curve if e.get("unmade")]}
    part.update(run_facts(p, got))
    part.update(extra or {})
    return part


# ------------------------------------------------------------ the instruments, the plan, and the named model

def find(part, model, g=None):
    return E2.find(part, model, g)


def unmade_entry(e, name=UNMADE):
    """A made entry turned, in place, into the one `evaluate` makes for an update that made no set: its name, where
    and how it was to be made, and no figure, read or pair. For the controls."""
    keep = ("model", "g", "epoch", "t", "u", "counts", "held_blocks", "records", "order")
    for key in [k for k in e if k not in keep]:
        del e[key]
    e.update(in_stream=False, unmade=name, law=None, pairs={})
    return e


def unmade_at_t(part, t, name=UNMADE):
    """A part changed, in place, as if the whitening learner's update at t had ended unmade by `name`: the run's
    record of it, its law, its entry (`unmade_entry`), "curve_unmade" and, at the named t, the probe, each as
    `evaluate` would make them. What it cannot change is the records: the epoch after t runs another set
    (`epoch_sets`), which only a run shows (the learner that refuses, tests/test_ew_e2w_card.py). For the controls."""
    part["updates"][t][3:6] = ["unmade", ORDER, name]
    part["laws"][t] = None
    unmade_entry(find(part, "whitening", t), name)
    part["curve_unmade"] = sorted(part["curve_unmade"] + [t])
    if t == NAMED_T:
        part["probe"].update(rank=None, exact=None, equals_named=None)
    return part


def law_limits():
    """V1's band on the named set's law: the ruled law, and LAW_Z of its standard deviations over training draws."""
    return [(Fraction(LAW[0], LAW[2]), LAW_Z * LAW_SD[0]), (Fraction(LAW[1], LAW[2]), LAW_Z * LAW_SD[1])]


def instruments(part):
    """Why the part's instruments do not hold: a list, empty when they do (E2K's `instruments`, over the plan's
    blocks, and the named set's law). None of it is a figure of the statistics'."""
    reasons = []
    if part.get("flags") != 0:
        reasons.append("a record carries flags %r" % (part.get("flags"),))
    if part.get("training_replay_differ") != 0:
        reasons.append("%r of the training stretch's records are not the statistics' filter of its frames"
                       % (part.get("training_replay_differ"),))
    named = find(part, "whitening", NAMED_T)
    want_probe = {"records": part["probe_stretch"][1] - part["probe_stretch"][0], "rank": TAPS, "exact": True,
                  "equals_named": True}
    if named is not None and named.get("unmade"):   # no named set to probe for: the probe is not taken (`evaluate`)
        want_probe.update(rank=None, exact=None, equals_named=None)
    if part.get("probe") != want_probe:
        reasons.append("the probe is %r, not %r" % (part.get("probe"), want_probe))
    # An unmade named set is the model's own outcome, not an instrument's fault: V3 and V4 fail by its name (ruled (a)).
    live =[e for e in part.get("entries", []) if e.get("in_stream")]
    if (named is None or not named.get("unmade")) and \
            (len(live) != 1 or live[0].get("scores_identical_to_stats") is not True):
        reasons.append("the core's own reads are not one entry's, each the statistics' filter of its frames")
    for e in part.get("entries", []):
        if e.get("unmade"):                 # no set: nothing for the core to replay (ruled (a))
            continue
        if e.get("core_agrees") is not True:
            reasons.append("%s g=%s: the core is not its replay on the first %d test trials" % (e.get("model"), e.get("g"),
                                                                                               CORE_CHECK))
    trials = part["blocks"] * part["block_trials"] + part["n"]
    want_added = {"trials": trials, "e0": trials, "not_e0": 0, "added_outside_trials": 0}
    if part.get("added") != want_added:
        reasons.append("what was added is %r, not e0 at every trial and nothing elsewhere: %r" % (part.get("added"),
                                                                                                  want_added))
    for e in part.get("recordings", []):
        if e.get("replayed_sha256") != e.get("payload_sha256"):
            reasons.append("%s: replayed %r, listed %r" % (e.get("file"), e.get("replayed_sha256"), e.get("payload_sha256")))
    z = part.get("order0") or {}
    if z.get("how") == "second pass" and z.get("sets_differ_from_d") != []:
        reasons.append("the second pass at order 0 made sets that are not v1.0's two calls on the run's own D, at "
                       "updates %r" % (z.get("sets_differ_from_d"),))
    law = None if named is None else named.get("law")
    if named is not None and named.get("unmade"):
        pass                                # no law to bound: V3 and V4 fail by its name
    elif not isinstance(law, list) or len(law) != ORDER:
        reasons.append("the named set's law is %r, not %d coefficients" % (law, ORDER))
    else:
        for k, ((want, band), got) in enumerate(zip(law_limits(), law)):
            if abs(Fraction(got, 2 ** part.get("law_frac_bits", LAW_FRAC_BITS)) - want) > band:
                reasons.append("the named set's a%d is %.6f, more than %d sd (%.4f) from the ruled %.6f" % (
                    k + 1, got / 2 ** LAW_FRAC_BITS, LAW_Z, band, float(want)))
    return reasons


def wanted_entries():
    return [("frozen", None, 0), ("whitened", None, 0)] + [(m, t, t + 1) for t in CURVE + (NAMED_T,) for m in MODELS]


PAIRS = {"frozen": [], "whitened": ["frozen"], "reset": ["frozen", "whitened"],
         "whitening": ["frozen", "reset", "whitened"]}


def not_as_stated(parts, parts_wanted=("full",)):
    """Why these parts are not the experiment this file states: a list of reasons, empty when they are (E2K's
    `not_as_stated`, both orders). Each part is held to what `plan` and E2K's `facts` give for it now, and to itself:
    every entry's blob hash worked again from its coefficients, every set's blocks, counts and order against the
    plan's, every pair's counts adding up, the injection set's digest the committed one, each recording the committed
    one, and the run's operations, updates, laws, resets and epochs the plan's. What it takes on trust: the counts
    themselves, as E1's, E2's, E2F's and E2K's judges do."""
    f = K.facts()
    reasons = []
    if sorted(str(p.get("name")) for p in parts) != sorted(parts_wanted):
        reasons.append("the parts are %s, not exactly %s" % (sorted(str(p.get("name")) for p in parts),
                                                             sorted(parts_wanted)))
    for part in parts:
        name = part.get("name")
        if name not in parts_wanted or name not in ("short", "full"):
            continue
        p = plan(name)
        k = int(Fraction(PFA) * p["m"])
        for field, want in (("stage", "e2w"), ("seed", p["seed"]), ("profile", PROFILE), ("white", list(WHITE)),
                            ("law", list(LAW)), ("start", list(START)), ("pfa", PFA), ("amplitude", list(AMPLITUDE)),
                            ("taps", TAPS), ("spacing", SPACING), ("blocks", p["blocks"]),
                            ("block_trials", p["block_trials"]), ("change", p["change"]),
                            ("training_end", p["training_end"]), ("A", p["A"]), ("B", p["B"]),
                            ("length", p["length"]), ("m_cal", p["m_cal"]), ("n", p["n"]), ("m", p["m"]),
                            ("delay", p["delay"]), ("guard", p["guard"]), ("update_frames", p["update_frames"]),
                            ("count_bits", COUNT_BITS), ("order", ORDER), ("law_frac_bits", LAW_FRAC_BITS),
                            ("resets", p["resets"]), ("probe_stretch", p["probe"]), ("held_block", p["held_block"]),
                            ("spec_sha256", C.SPEC_SHA256), ("injection_sha256", committed_sets()[name]["sha256"]),
                            ("named", NAMED), ("rate_label", E1.rate_label(part.get("pfa", PFA), p["m"]))):
            if part.get(field, "missing") != want:
                reasons.append("part %s: %s is %r, the experiment's is %r" % (name, field, part.get(field, "missing"),
                                                                             want))
        z = part.get("order0") or {}
        if z.get("how") != ORDER0_HOW[name]:
            reasons.append("part %s: its v1.0 sets are made %r, the experiment's are made %r" % (name, z.get("how"),
                                                                                                ORDER0_HOW[name]))
        reasons += ["part %s: %s" % (name, x) for x in order0_reasons(p, z)]
        if part.get("rate_label") == "COUNTED" and part.get("pfa", PFA) * p["m"] < E1.FLOOR_CROSSINGS:
            reasons.append("part %s: a false-alarm probability of %r is below the floor of %d crossings in %d scores, "
                           "and is called counted" % (name, part.get("pfa"), E1.FLOOR_CROSSINGS, p["m"]))
        listed = [{x: e.get(x) for x in ("file", "first", "frames", "payload_sha256")} for e in part.get("recordings", [])]
        if listed != committed_recordings(name):
            reasons.append("part %s: its recordings are not the %d committed ones" % (name, len(committed_recordings(name))))
        reasons += ["part %s: %s" % (name, x) for x in run_reasons(p, part)]
        if part.get("epoch_ranks") != [TAPS] * (p["blocks"] + 1):
            reasons.append("part %s: the epochs' first windows have ranks %r, not all %d" % (name, part.get("epoch_ranks"),
                                                                                           TAPS))
        if part.get("peak_offsets", {}).get("frozen on e0") != TAPS - 1:
            reasons.append("part %s: the frozen model peaks at %r, not at the truth index + 63"
                           % (name, part.get("peak_offsets")))
        got = [(e.get("model"), e.get("g"), e.get("epoch")) for e in part.get("entries", [])]
        if got != wanted_entries():
            reasons.append("part %s: its entries are %r, the experiment's are %r" % (name, got, wanted_entries()))
            continue
        unmade = unmade_at(part)            # the run's own record of its unmade updates, {t: name}
        mine = [(e["g"], e.get("unmade")) for e in part["entries"] if e["model"] == "whitening" and e.get("unmade")]
        want_unmade = [(t, unmade[t]) for t in CURVE + (NAMED_T,) if t in unmade]
        if mine != want_unmade or part.get("curve_unmade") != [t for t, _n in want_unmade]:
            reasons.append("part %s: its unmade entries are %r and its curve_unmade %r; the run's unmade updates on the "
                           "curve are %r" % (name, mine, part.get("curve_unmade"), want_unmade))
        live = [(e["model"], e["g"]) for e in part["entries"] if e.get("in_stream")]
        if live != ([] if NAMED_T in unmade else [("whitening", NAMED_T)]):
            reasons.append("part %s: the entries from the core's own records are %r, not the named model's" % (name, live))
        for e in part["entries"]:
            label = "part %s, %s g=%s" % (name, e["model"], e["g"])
            if e.get("unmade"):             # no set (ruled (a)): only where and how it was to be made, and no pair
                t = e["g"]
                blocks = held_blocks(t, p["blocks"])
                n = p["block_trials"] * len(blocks)
                if (e.get("t"), e.get("u"), e.get("held_blocks"), e.get("records"), e.get("counts"), e.get("order"),
                        e.get("pairs")) != (t, p["updates"][t], blocks, n, [n, n], ORDER, {}):
                    reasons.append("%s: unmade at %r from blocks %r (%r records, counts %r) at order %r, pairs %r; the "
                                   "plan's are %d, %r, order %d and no pair" % (
                                       label, e.get("u"), e.get("held_blocks"), e.get("records"), e.get("counts"),
                                       e.get("order"), e.get("pairs"), p["updates"][t], blocks, ORDER))
                continue
            for field, want in (("k", k), ("above", k), ("m", p["m"]), ("threshold_epoch", e["epoch"])):
                if e.get(field) != want:
                    reasons.append("%s: %s is %r, the experiment's is %r" % (label, field, e.get(field), want))
            coeffs = e.get("coefficients")
            try:
                sha = weights.unpack(pack_set(coeffs))["sha256"]
            except (Refusal, TypeError):
                sha = None
            if sha is None or len(coeffs) != TAPS or e.get("blob_sha256") != sha:
                reasons.append("%s: its blob hash is not the hash of the coefficients it carries" % label)
            for model, blob in (("frozen", f["frozen_blob"]), ("whitened", f["whitened_blob"])):
                if e["model"] == model and e.get("blob_sha256") != weights.unpack(blob)["sha256"]:
                    reasons.append("%s: it is not the %s blob" % (label, model))
            if e["model"] in MODELS:
                t = e["g"]
                blocks = held_blocks(t, p["blocks"])
                n = p["block_trials"] * len(blocks)
                order = ORDER if e["model"] == "whitening" else 0
                if (e.get("t"), e.get("u"), e.get("held_blocks"), e.get("records"), e.get("counts"), e.get("order")) != \
                        (t, p["updates"][t], blocks, n, [n, n], order):
                    reasons.append("%s: made at %r from blocks %r (%r records, counts %r) at order %r; the plan's are "
                                   "%d, %r, order %d" % (label, e.get("u"), e.get("held_blocks"), e.get("records"),
                                                         e.get("counts"), e.get("order"), p["updates"][t], blocks, order))
            if sorted(e.get("pairs", {})) != PAIRS.get(e["model"]):
                reasons.append("%s: compared against %r, the experiment's are %r" % (label, sorted(e.get("pairs", {})),
                                                                                    PAIRS.get(e["model"])))
                continue
            for ref, counts in sorted(e["pairs"].items()):
                other = find(part, ref, e["g"] if ref == "reset" else None)
                c = [counts.get(x) for x in ("ref_only", "other_only", "noise_ref_only", "noise_other_only", "noise_both")]
                if counts.get("refused") is not None or other is None or type(other.get("found")) is not int or \
                        not all(type(v) is int and v >= 0 for v in c) \
                        or e.get("found") != other["found"] - c[0] + c[1] or c[2] != c[3] or c[2] + c[4] != k:
                    reasons.append("%s: against %s, its counts are not an equal-rate comparison that adds up: %r"
                                   % (label, ref, counts))
    return reasons


def report(part, model="whitening", g=None):
    """The reported model's entry. Rule 5: only the model named before the run; any other, v1.0's set at the same t
    among them, is refused by name."""
    g = NAMED.get(model) if g is None else g
    if NAMED.get(model) != g or g is None:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "%s at t = %r was asked for; the model named before the run is %r"
                           % (model, g, NAMED))
    e = find(part, model, g)
    if e is None:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "the part has no single entry for %s at t = %d" % (model, g))
    return e


# ------------------------------------------------------------ the commands

def full_part(folder, out, form="full"):
    """A form's part from its recordings in `folder`, written to `out`: the full run, or with form "short" the short
    form's part, which the card's cases are made from."""
    p = plan(form)
    print("E2W %s run: %d frames, seed %d, the colour from %d, order %d, the last commit at %d, held out from %d; "
          "recordings in %s" % (form, p["length"], p["seed"], p["change"], ORDER, p["commits"][-1], p["A"], folder),
          flush=True)
    got = measure(p, folder, committed_recordings(form), progress=SPACING * 20000)
    second = second_pass(p, got) if ORDER0_HOW[form] == "second pass" else None
    part = evaluate(p, got, second=second)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(part, fh, indent=1)
        fh.write("\n")
    print("wrote %s; the instruments: %s" % (out, instruments(part) or "they hold"))
    return part


_short = {}


def short():
    """The short form, run once a session: its recordings written in a folder of the system's temporary space, the
    committed listing replayed from it, the folder removed."""
    if not _short:
        p = plan("short")
        with tempfile.TemporaryDirectory(prefix="ew-e2w-short-") as folder:
            written = write_recordings(p, folder)
            got = measure(p, folder, committed_recordings("short"))
        _short.update(got=got, part=evaluate(p, got), written=written)
    return _short["got"], _short["part"]


def main(argv):
    if len(argv) == 3 and argv[0] == "--record" and argv[1] in ("short", "full"):
        return record_form(argv[1], argv[2])
    for form in ("full", "short"):
        if len(argv) >= 2 and argv[0] == "--" + form:
            out = argv[argv.index("--out") + 1] if "--out" in argv else "ew-e2w-%spart.json" % (
                "" if form == "full" else "short-")
            full_part(argv[1], out, form)
            return 0
    print("usage: python tests/test_ew_e2w.py --record short|full <folder>\n"
          "       python tests/test_ew_e2w.py --full|--short <recordings folder> [--out <part.json>]", file=sys.stderr)
    return 2


# ------------------------------------------------------------ the tests

def tree_seeds():
    return E2F.tree_seeds()


def test_ew_e2w_the_setup_is_the_one_stated():
    assert (ORDER, LAW_FRAC_BITS) == (C.LEARN_ORDER_MAX, C.LEARN_LAW_FRAC_BITS) == (2, 24), \
        "the order is the definition's order_max and the law's grid its law_frac_bits (ruled 06:04)"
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


# ------------------------------------------------------------ the learner's runs: the small plan (LRN-W's learner)

SMALL = make_plan("small", 4, 96, 8, SHORT_SEED, held_block=512, delay=384, guard=32)
_small = {}


@pytest.fixture(scope="module")
def small_folder(tmp_path_factory):
    """The small plan's recordings: 44 blocks of 4 trials, written once for this file's tests in a temporary folder."""
    folder = str(tmp_path_factory.mktemp("ew-e2w-small"))
    _small.update(folder=folder, listing=write_recordings(SMALL, folder))
    _small.pop("got", None)
    return folder


def small_run(ops=None, placed=None):
    """The small plan's run (`measure`) against its own committed set (`test_e2l_drift.own_digest`): with no `ops`,
    the stated script at ORDER, kept for the session; else `ops` at `placed`, a control's."""
    if ops is None and "got" in _small:
        return _small["got"]
    got = measure(SMALL, _small["folder"], _small["listing"], committed=E2.own_digest(SMALL, schedule_for(SMALL)),
                  ops=ops, placed=placed)
    if ops is None:
        _small["got"] = got
    return got


def sets_of(learner):
    """Each update's blob, hashed; None for an update that made none."""
    return [None if u["blob"] is None else hashlib.sha256(u["blob"]).hexdigest() for u in learner.updates]


def test_gate_comparison_rules__ew_e2w_on_small_the_script_runs_as_stated_at_order_2(small_folder):
    got = small_run()
    facts = run_facts(SMALL, got)
    reasons = run_reasons(SMALL, facts)
    print("E2W small: %d frames, the colour from %d, %d operations; the run as stated: %s; the laws at t = 0, 11, 12 "
          "and 43, in 2^-%d: %r" % (SMALL["length"], SMALL["change"], len(got["outcomes"]), reasons or "yes",
                                    LAW_FRAC_BITS, [facts["laws"][t] for t in (0, 11, 12, NAMED_T)]))
    assert reasons == [] and got["flags"] == 0


def test_ew_e2w_on_small_v10s_sets_are_a_second_pass_at_order_0(small_folder):
    """The short form makes v1.0's sets from each update's own D by v1.0's two calls (`order0_blob`). Here they are
    held equal, set for set, to a real second learning pass at order 0 over the same frames and script (the lead's
    ruling, received by 06:38). The counts and D are the pass's at every update; only the set is the order's."""
    got = small_run()
    second = second_pass(SMALL, got)
    mine, theirs = got["learner"].updates, second["learner"].updates
    z = order0_facts(SMALL, got, second)
    own = sum(1 for u in mine if u["blob"] != order0_blob(u))
    print("E2W small, the second pass at order 0: %d updates, %d sets from D not equal to the pass's; the plan's "
          "check: %s; %d of the order 2's sets are not v1.0's" % (len(theirs), len(z["sets_differ_from_d"]),
                                                                  order0_reasons(SMALL, z) or "as stated", own))
    assert len(mine) == len(theirs) == SMALL["blocks"]
    assert [u["order"] for u in mine] == [ORDER] * SMALL["blocks"] and [u["order"] for u in theirs] == [0] * SMALL["blocks"]
    assert [(u["counts"], u["difference"]) for u in mine] == [(u["counts"], u["difference"]) for u in theirs]
    assert [order0_blob(u) for u in mine] == [u["blob"] for u in theirs]
    assert z["sets_differ_from_d"] == [] and order0_reasons(SMALL, z) == []
    assert own > 0, "the order 2's sets are its own"


@pytest.mark.parametrize("fault", ["r + 1", "a block late"])
def test_control_comparison_rules__ew_e2w_c4_on_small_a_reset_misplaced_is_seen(small_folder, fault):
    """Control C4: the second reset, the one after the change, a frame late (its argument r + 1) and a block late.
    The run's own record of what it did is not the plan's in each (`run_reasons`). A block late, the sets and the
    laws differ from that reset's block on. A frame late they are the same: a reset at r is made in the step that
    takes frame r, and no window ends between r and r + 1 on this grid (LRN-D's rule, E2K's "u + 1"), so the sums it
    clears, the law's among them, are the same."""
    base = small_run()
    ops, placed = ordered(SMALL, ORDER)
    r = SMALL["resets"][1]
    if fault == "r + 1":
        ops2, placed2 = K.reset_moved(ops, placed, 1, r + 1)
    else:
        ops2, placed2 = K.reset_late(ops, placed, 1, SMALL)
    got = small_run(ops2, placed2)
    reasons = run_reasons(SMALL, run_facts(SMALL, got))
    differ = [t for t, (x, y) in enumerate(zip(sets_of(got["learner"]), sets_of(base["learner"]))) if x != y]
    laws = [t for t, (x, y) in enumerate(zip(got["learner"].updates, base["learner"].updates))
            if law_of(x) != law_of(y)]
    print("CONTROL E2W C4 small, the second reset %s: the sets differ at %d updates (the first %s), the laws at %d "
          "(the first %s); not as stated: %s" % (fault, len(differ), differ[:1], len(laws), laws[:1], reasons[:2]))
    assert reasons, fault
    if fault == "r + 1":
        assert differ == [] and laws == []
    else:
        assert differ[0] == laws[0] == RESET_BLOCKS[1]


# ------------------------------------------------------------ the short form (the learner's run, in the gate)

def test_gate_comparison_rules__ew_e2w_the_short_form_is_the_stated_experiment_and_its_instruments_hold():
    got, part = short()
    p = got["plan"]
    reasons = not_as_stated([part], ("short",))
    broken = instruments(part)
    named = find(part, "whitening", NAMED_T)
    print("E2W short form: seed %d, the colour from %d, the last commit at %d, held out from %d: %d injections of e0, "
          "%d signal-free reads; %d recordings replayed; the plan: %s; the instruments: %s"
          % (p["seed"], p["change"], p["commits"][-1], p["A"], p["n"], p["m"], len(part["recordings"]),
             reasons or "as stated", broken or "they hold"))
    print("E2W short form: the named set's law a1 %.6f, a2 %.6f (in 2^-%d: %r); v1.0's sets %s" % (
        named["law"][0] / 2 ** LAW_FRAC_BITS, named["law"][1] / 2 ** LAW_FRAC_BITS, LAW_FRAC_BITS, named["law"],
        part["order0"]["how"]))
    for e in part["entries"]:
        print("E2W short form: %-9s t=%-4s order %-4s found %4d of %d, threshold %d" % (
            e["model"], e["g"], e.get("order"), e["found"], p["n"], e["threshold"]))
    assert reasons == [] and broken == []
    assert part["held_out_epochs"] == [BLOCKS] and part["added"]["e0"] == BLOCKS * BLOCK_TRIALS + p["n"]
    assert [e["payload_sha256"] for e in _short["written"]] == [e["payload_sha256"] for e in part["recordings"]]


def yule_walker(lags, taps):
    """The exact law of order 2 from lag sums R_0..R_2 over windows of `taps` frames, each lag over its own count of
    products (r_l = R_l / (taps - l)): (a1, a2), Fractions, by the textbook's closed form for order 2."""
    r0, r1, r2 = (Fraction(lags[l], taps - l) for l in range(3))
    det = r0 * r0 - r1 * r1
    return r1 * (r0 - r2) / det, (r0 * r2 - r1 * r1) / det


def test_gate_comparison_rules__ew_e2w_each_set_is_the_learner_on_its_named_blocks():
    """At every u_t of the short form, from the kept training frames of exactly the plan's blocks (those since the last
    reset), by code that is not the model's: v1.0's set, made from the update's own D, is E1's trainer's
    (`learn.trainer.MeanDifference`); and the update's law at order 2 is the exact Yule-Walker law of those blocks'
    label-0 windows (each window's in-window lag products, numpy's), within half a step of 2^-24. A reset a block
    late or a block early, and no second reset, give other sets and other laws."""
    from learn import handover, trainer
    assert ORDER == 2, "the closed form is order 2's"
    got, _part = short()
    p = got["plan"]
    bf = p["block_frames"]
    x = got["train"][:p["training_end"]].astype(np.int64)
    local = [FIRST + SPACING * i for i in range(p["block_trials"])]
    quiet = [first for first, label in trainer.labelled_windows(local, TAPS, bf) if label == 0]

    def walk(resets):
        learner, lags, out = None, None, []
        for t in range(p["blocks"]):
            if learner is None or t in resets:
                learner, lags = trainer.MeanDifference(1, TAPS), [0] * (ORDER + 1)
            block = x[t * bf:(t + 1) * bf]
            trainer.train(block.reshape(-1, 1), local, TAPS, learner)
            for first in quiet:
                w = block[first:first + TAPS]
                for lag in range(ORDER + 1):
                    lags[lag] += int(np.dot(w[lag:], w[:TAPS - lag]))
            out.append((weights.unpack(handover.candidate_blob(PROFILE, learner.weights()))["sha256"],
                        yule_walker(lags, TAPS)))
        return out

    half = Fraction(1, 2 ** (LAW_FRAC_BITS + 1))
    worst = Fraction(0)
    for t, ((sha, law), u) in enumerate(zip(walk(RESET_BLOCKS), got["learner"].updates)):
        assert weights.unpack(order0_blob(u))["sha256"] == sha, t
        for want, a in zip(law, law_of(u)):
            worst = max(worst, abs(Fraction(a, 2 ** LAW_FRAC_BITS) - want))
        assert worst <= half, (t, law_of(u), [float(v) for v in law])
    print("E2W short form: every u_t's v1.0 set is the trainer's on its named blocks, and its law the exact "
          "Yule-Walker law of their label-0 windows within %.3g (half a step is %.3g)" % (worst, half))
    named = walk(RESET_BLOCKS)
    for what, resets, t in (("a reset a block late", (RESET_BLOCKS[0], RESET_BLOCKS[1] + 1), RESET_BLOCKS[1]),
                            ("a reset a block early", (RESET_BLOCKS[0], RESET_BLOCKS[1] - 1), RESET_BLOCKS[1] - 1),
                            ("no second reset", RESET_BLOCKS[:1], NAMED_T)):
        sha, law = walk(resets)[t]
        print("CONTROL E2W sets, %s, at t = %d: blob %s..., the run's %s...; law (%.6f, %.6f), the run's (%.6f, %.6f)"
              % (what, t, sha[:12], named[t][0][:12], law[0], law[1], named[t][1][0], named[t][1][1]))
        assert sha != named[t][0] and law != named[t][1], what


def test_control_comparison_rules__ew_e2w_the_instruments_see_each_fault_alone():
    """Each of the instruments' conditions broken alone, the part otherwise as stated: each is seen (E2K's, with the
    named set's law and the second pass)."""
    _got, part = short()

    def entry(ps, model, g=None):
        return find(ps, model, g)
    step = 2 ** LAW_FRAC_BITS
    changes = {
        "a flag": lambda ps: ps.__setitem__("flags", 2),
        "a training record out of place": lambda ps: ps.__setitem__("training_replay_differ", 1),
        "the probe inexact": lambda ps: ps["probe"].__setitem__("exact", False),
        "the probe another set": lambda ps: ps["probe"].__setitem__("equals_named", False),
        "the probe short of rank": lambda ps: ps["probe"].__setitem__("rank", TAPS - 1),
        "the core's reads not the statistics'": lambda ps: entry(ps, "whitening", NAMED_T).__setitem__(
            "scores_identical_to_stats", False),
        "the core not a replay": lambda ps: entry(ps, "whitened").__setitem__("core_agrees", False),
        "an e1 added": lambda ps: ps["added"].update(e0=ps["added"]["e0"] - 1, not_e0=1),
        "a sample added between trials": lambda ps: ps["added"].__setitem__("added_outside_trials", 1),
        "a recording replayed that is not the listed one": lambda ps: ps["recordings"][20].__setitem__(
            "replayed_sha256", "0" * 64),
        "the named set's a1 off the ruled law": lambda ps: entry(ps, "whitening", NAMED_T)["law"].__setitem__(
            0, entry(ps, "whitening", NAMED_T)["law"][0] + int((LAW_Z + 1) * LAW_SD[0] * step)),
        "the named set's a2 off the ruled law": lambda ps: entry(ps, "whitening", NAMED_T)["law"].__setitem__(
            1, entry(ps, "whitening", NAMED_T)["law"][1] - int((LAW_Z + 1) * LAW_SD[1] * step)),
        "the named set with no law": lambda ps: entry(ps, "whitening", NAMED_T).__setitem__("law", None),
        "a second pass whose set is not from D": lambda ps: ps["order0"].update(how="second pass",
                                                                                sets_differ_from_d=[NAMED_T]),
        "the named set unmade, the probe taken": lambda ps: (unmade_at_t(ps, NAMED_T), ps["probe"].update(
            rank=TAPS, exact=True, equals_named=True)),
    }
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        assert instruments(ps), what
    assert instruments(part) == []
    # Ruled (a): an unmade update, on the curve or at the named t, is the model's own outcome and no instrument's fault.
    for t in (CURVE[2], NAMED_T):
        assert instruments(unmade_at_t(json.loads(json.dumps(part)), t)) == [], t
    print("CONTROL E2W instruments: %d faults, each alone, each seen; an update unmade at t = %d and at t = %d, as "
          "evaluate records it, no fault" % (len(changes), CURVE[2], NAMED_T))


def test_control_comparison_rules__ew_e2w_the_plan_sees_parts_that_are_not_the_stated_experiment():
    """C9's plan: each change to the short form's part, alone, is not as stated (E2K's list, and the order's)."""
    _got, part = short()
    p = plan("short")

    def entry(ps, model, g=None):
        return find(ps, model, g)
    changes = {
        "another seed": lambda ps: ps.__setitem__("seed", FULL_SEED),
        "another law": lambda ps: ps.__setitem__("law", [735, -361, 400, 167943, 1000]),
        "another start": lambda ps: ps.__setitem__("start", [1477, 1]),
        "another white sigma": lambda ps: ps.__setitem__("white", [1478, 1]),
        "another injection set": lambda ps: ps.__setitem__("injection_sha256", committed_sets()["full"]["sha256"]),
        "another definition": lambda ps: ps.__setitem__("spec_sha256", "0" * 64),
        "another order": lambda ps: ps.__setitem__("order", 1),
        "another law grid": lambda ps: ps.__setitem__("law_frac_bits", 16),
        "a recording of another listing": lambda ps: ps["recordings"][3].__setitem__("payload_sha256", "1" * 64),
        "a recording missing": lambda ps: ps["recordings"].pop(),
        "an operation refused": lambda ps: ps["outcomes"][5].__setitem__(3, "SWAP_PENDING"),
        "the order's operation refused": lambda ps: ps["outcomes"][0].__setitem__(3, "LEARN_ORDER"),
        "the order's operation another order": lambda ps: ps["outcomes"][0].__setitem__(2, 1),
        "an update at order 0": lambda ps: ps["updates"][5].__setitem__(4, 0),
        "an update unmade, WHITEN_LAW, with a law": lambda ps: ps["updates"][5].__setitem__(
            slice(3, 6), ["unmade", ORDER, "WHITEN_LAW"]),
        "an update unmade by another name": lambda ps: (ps["updates"][5].__setitem__(
            slice(3, 6), ["unmade", ORDER, "QUANTISE_INPUT"]), ps["laws"].__setitem__(5, None)),
        "a curve's update unmade, its entry made": lambda ps: (ps["updates"][CURVE[1]].__setitem__(
            slice(3, 6), ["unmade", ORDER, "WHITEN_LAW"]), ps["laws"].__setitem__(CURVE[1], None)),
        "a curve's entry unmade, its update made": lambda ps: unmade_entry(entry(ps, "whitening", CURVE[1])),
        "an unmade point left off curve_unmade": lambda ps: (unmade_at_t(ps, CURVE[1]), ps.__setitem__(
            "curve_unmade", [])),
        "an unmade entry with a pair": lambda ps: (unmade_at_t(ps, CURVE[1]), entry(ps, "whitening", CURVE[1])[
            "pairs"].update(frozen={})),
        "an unmade entry at order 0": lambda ps: (unmade_at_t(ps, CURVE[1]), entry(ps, "whitening", CURVE[1]).update(
            order=0)),
        "v1.0's set unmade": lambda ps: unmade_entry(entry(ps, "reset", CURVE[1])),
        "the named set unmade, called the core's own": lambda ps: (unmade_at_t(ps, NAMED_T), entry(
            ps, "whitening", NAMED_T).update(in_stream=True)),
        "a law of one coefficient": lambda ps: ps["laws"].__setitem__(5, ps["laws"][5][:1]),
        "a commit one index late": lambda ps: ps["epoch_starts"].__setitem__(0, ps["epoch_starts"][0] + 1),
        "a reset made a frame late": lambda ps: ps["resets_made"][0].__setitem__(1, ps["resets_made"][0][1] + 1),
        "a reset missing": lambda ps: ps["resets_made"].pop(),
        "never committed over H": lambda ps: ps.__setitem__("held_out_epochs", [BLOCKS - 1]),
        "an epoch's first windows not of full rank": lambda ps: ps["epoch_ranks"].__setitem__(3, TAPS - 1),
        "a set of other blocks": lambda ps: entry(ps, "whitening", CURVE[0]).update(held_blocks=[5, 6]),
        "v1.0's set at order 2": lambda ps: entry(ps, "reset", CURVE[2]).update(order=ORDER),
        "the named set at order 0": lambda ps: entry(ps, "whitening", NAMED_T).update(order=0),
        "other coefficients": lambda ps: entry(ps, "whitening", NAMED_T).update(
            coefficients=list(reversed(entry(ps, "whitening", NAMED_T)["coefficients"]))),
        "the whitened model another blob": lambda ps: entry(ps, "whitened").update(
            blob_sha256=entry(ps, "frozen")["blob_sha256"], coefficients=entry(ps, "frozen")["coefficients"]),
        "a tie at a threshold": lambda ps: entry(ps, "reset", CURVE[1]).update(above=entry(ps, "reset", CURVE[1])["k"] - 1),
        "counts that do not add up": lambda ps: entry(ps, "whitening", CURVE[3])["pairs"]["frozen"].update(other_only=1),
        "a pair left out": lambda ps: entry(ps, "whitening", CURVE[3])["pairs"].pop("reset"),
        "an entry missing": lambda ps: ps["entries"].pop(),
        "a replay called the core's own": lambda ps: entry(ps, "whitening", CURVE[4]).update(in_stream=True),
        "another named model": lambda ps: ps.__setitem__("named", {"reset": NAMED_T}),
        "rule 4: a rate below the floor called counted": lambda ps: ps.__setitem__("pfa", 0.0005),
        "another probe stretch": lambda ps: ps.__setitem__("probe_stretch", [p["probe"][0], p["probe"][1] - 64]),
        "v1.0's sets by a second pass in the short form": lambda ps: ps["order0"].update(how="second pass"),
    }
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        assert not_as_stated([ps], ("short",)), what
    assert not_as_stated([part], ("short",)) == [] and not_as_stated([part]) != []
    # Ruled (a): an update that ended unmade by WHITEN_LAW, each record of it as `evaluate` makes them, is as stated,
    # on the curve and at the named t.
    for t in (CURVE[1], NAMED_T):
        ps = unmade_at_t(json.loads(json.dumps(part)), t)
        assert not_as_stated([ps], ("short",)) == [], (t, not_as_stated([ps], ("short",)))
    print("CONTROL E2W the plan: %d changes to the short form's part, each not as stated; an update unmade by %s at "
          "t = %d and at t = %d, each as evaluate records it, as stated" % (len(changes), UNMADE, CURVE[1], NAMED_T))


def without_clause(function, fragment, folder):
    """This file copied into `folder` with one clause of `function` taken out: the condition of the `if` whose own body
    appends a reason holding `fragment`, made False (E2K's `drift_without`, for this file). The copy runs as a module
    of its own, its `__file__` this file's and its caches this module's, so that it works nothing again.
    Returns (the module, the one line by which the copy differs from this file)."""
    with open(__file__, encoding="utf-8") as fh:
        text = fh.read()
    tree = ast.parse(text)
    fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == function][0]
    hits = [node for node in ast.walk(fn) if isinstance(node, ast.If) and any(
        not isinstance(st, (ast.If, ast.For)) and any(isinstance(c, ast.Constant) and isinstance(c.value, str) and
                                                     fragment in c.value for c in ast.walk(st)) for st in node.body)]
    assert len(hits) == 1, (function, fragment, len(hits))
    hits[0].test = ast.Constant(False)
    ast.fix_missing_locations(tree)
    new, old = ast.unparse(tree).split("\n"), ast.unparse(ast.parse(text)).split("\n")
    differ = [(a, b) for a, b in zip(old, new) if a != b]
    assert len(new) == len(old) and len(differ) == 1, differ
    path = os.path.join(folder, "test_ew_e2w_without.py")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(new) + "\n")
    mod = types.ModuleType("test_ew_e2w_without")
    mod.__file__ = __file__
    with open(path, encoding="utf-8") as fh:
        exec(compile(fh.read(), path, "exec"), mod.__dict__)
    for name in ("_committed", "_recordings", "_short", "_small"):
        setattr(mod, name, globals()[name])
    return mod, differ[0]


def test_ew_e2w_control_the_instruments_with_one_clause_taken_out_miss_its_fault_and_see_the_others(tmp_path):
    """The instruments' law clause taken out of a copy of this file: the copy does not see the named set's a1 off
    the ruled law, and sees a flag as this file does."""
    _got, part = short()
    off, flag = json.loads(json.dumps(part)), json.loads(json.dumps(part))
    find(off, "whitening", NAMED_T)["law"][0] += int((LAW_Z + 1) * LAW_SD[0] * 2 ** LAW_FRAC_BITS)
    flag["flags"] = 2
    mod, (old, new) = without_clause("instruments", "more than %d sd", str(tmp_path))
    print("CONTROL E2W instruments, the law's clause taken out (%s -> %s): a1 off %r, a flag %r"
          % (old.strip(), new.strip(), mod.instruments(off), mod.instruments(flag)))
    assert len(instruments(off)) == 1 and mod.instruments(off) == []
    assert mod.instruments(flag) == instruments(flag) != [] and mod.instruments(part) == []


def test_ew_e2w_control_the_plan_with_one_clause_taken_out_misses_its_fault_and_sees_the_others(tmp_path):
    """The plan's clause on the way v1.0's sets were made taken out of a copy of this file: the copy does not see a
    short part whose sets claim a second pass, and sees another seed as this file does."""
    _got, part = short()
    how, seed = json.loads(json.dumps(part)), json.loads(json.dumps(part))
    how["order0"]["how"] = "second pass"
    seed["seed"] = FULL_SEED
    mod, (old, new) = without_clause("not_as_stated", "its v1.0 sets are made", str(tmp_path))
    got = mod.not_as_stated([how], ("short",))
    print("CONTROL E2W the plan, the clause on v1.0's sets taken out (%s -> %s): sets by a second pass %r"
          % (old.strip(), new.strip(), got))
    assert any("its v1.0 sets are made" in x for x in not_as_stated([how], ("short",)))
    assert not any("its v1.0 sets are made" in x for x in got)
    assert mod.not_as_stated([seed], ("short",)) == not_as_stated([seed], ("short",)) != []
    assert mod.not_as_stated([part], ("short",)) == []


# ------------------------------------------------------------ rules 2, 3 and 5 on the short form (C9)

def test_gate_comparison_rules__ew_e2w_rule_2_every_figure_is_read_after_the_last_commit_and_the_probe():
    got, part = short()
    p = got["plan"]
    a, e = p["A"], p["training_end"]
    assert len(got["train"]) == a and len(got["held"]) == p["length"] - a and len(got["noise"]) == p["length"]
    learner = got["learner"]
    assert [u["u"] for u in learner.updates] == p["updates"] and p["updates"][-1] == e, "every update at or before E"
    assert max(n for n, _j, _label, outcome in learner.log if outcome == "taken") == e, "no window taken after E"
    assert all(j < e for _n, j, _label, _outcome in learner.log), "every window judged is a training record's"
    indexes = [r["index"] for r in got["reads"]]
    assert min(indexes) == a + TAPS - 1 and len(indexes) == p["m_cal"] + 2 * p["n"]
    assert all(y - x == STRIDE for x, y in zip(indexes, indexes[1:])), "no two read windows share a frame"
    assert {r["epoch"] for r in got["reads"]} == {BLOCKS}, "every read under the named set"
    assert run_reasons(p, part) == []


def test_control_comparison_rules__ew_e2w_rule_2_a_figure_from_before_the_held_out_stretch_is_refused():
    got, _part = short()
    p = got["plan"]
    a, e = p["A"], p["training_end"]
    free, at = E1.split(p, got["reads"])
    t = E1.threshold_record(free, a)
    lows = (a + TAPS - 2, a - 1, p["commits"][-1], e + TAPS - 1, p["change"] + TAPS - 1)
    for low in lows:
        reached = dict(at[0], index=low)
        for call in (lambda: E1.hits([reached] + at[1:], t, a), lambda: E1.threshold_record([reached] + free[1:], a)):
            with pytest.raises(LearnRefusal) as err:
                call()
            assert err.value.name == "TRAINED_ON", low
    print("CONTROL E2W rule 2: records at %d (H + 62), %d (H - 1), %d (the last commit), %d (E + 63) and %d (the change "
          "+ 63), each refused TRAINED_ON" % lows)


def test_gate_comparison_rules__ew_e2w_rule_3_each_model_its_own_threshold_at_the_same_false_alarm_rate():
    _got, part = short()
    k = int(Fraction(PFA) * part["m"])
    assert all((e["k"], e["above"], e["m"]) == (k, k, part["m"]) for e in part["entries"])
    assert all(e["threshold_epoch"] == e["epoch"] for e in part["entries"])
    assert all(c.get("refused") is None for e in part["entries"] for c in e["pairs"].values())
    assert part["rate_label"] == "COUNTED" and part["rate_floor"] == 10 / part["m"]
    by = dict(((e["model"], e["g"]), e["threshold"]) for e in part["entries"])
    print("E2W short form, rule 3: thresholds frozen %.0f, whitened %.0f, the named set's %.0f, v1.0's at t = %d %.0f, "
          "each with %d of %d above" % (by[("frozen", None)], by[("whitened", None)], by[("whitening", NAMED_T)],
                                        NAMED_T, by[("reset", NAMED_T)], k, part["m"]))
    assert len({by[("frozen", None)], by[("whitened", None)], by[("whitening", NAMED_T)], by[("reset", NAMED_T)]}) == 4


def test_control_comparison_rules__ew_e2w_rule_3_a_comparison_at_an_equal_threshold_is_refused():
    got, _part = short()
    p = got["plan"]
    a = p["A"]
    f = K.facts()

    def model(name, coeffs, epoch):
        free, at = E1.split(p, E1.records_from(p, E1.stat_scores_at_reads(got["held"], coeffs), epoch))
        return dict(E1.entry(name, free, at, a), at=at)

    frozen, whitened = model("frozen", f["frozen_coeffs"], 0), model("the whitened filter", f["whitened_coeffs"], 0)
    k = int(Fraction(PFA) * p["m"])
    shown = 0
    for mine, theirs in ((frozen, whitened), (whitened, frozen)):
        assert E1.compare_at_equal_rate(theirs, mine, 1.0, 1.0)["m"] == p["m"], "each at its own threshold, compared"
        shared = dict(mine, threshold=dict(theirs["threshold"]), hits=E1.hits(mine["at"], theirs["threshold"], a))
        above = sum(1 for r in mine["free"] if r["score"] > theirs["threshold"]["threshold"])
        print("CONTROL E2W rule 3: %s counted at the threshold of %s: %d of %d of its signal-free scores above it, "
              "where an equal rate is %d" % (mine["name"], theirs["name"], above, p["m"], k))
        if above == k:
            continue
        for x, y in ((theirs, shared), (shared, theirs)):
            with pytest.raises(LearnRefusal) as e:
                E1.compare_at_equal_rate(x, y, 1.0, 1.0)
            assert e.value.name == "UNEQUAL_FALSE_ALARM_RATE"
        shown += 1
    assert shown >= 1
    free, at = E1.split(p, got["reads"])
    with pytest.raises(LearnRefusal) as e:
        E1.hits(at, frozen["threshold"], a)
    assert e.value.name == "THRESHOLD_STALE" and {r["epoch"] for r in at} == {BLOCKS}


def test_gate_comparison_rules__ew_e2w_rule_5_the_reported_model_is_the_named_one():
    _got, part = short()
    e = report(part)
    assert (e["model"], e["g"], e["t"], e["u"], e["epoch"], e["order"]) == ("whitening", NAMED_T, NAMED_T, 720896,
                                                                            BLOCKS, ORDER) and e["in_stream"]
    assert part["named"] == NAMED == {"whitening": NAMED_T}


def test_control_comparison_rules__ew_e2w_rule_5_any_other_model_is_refused():
    _got, part = short()
    best = max(part["entries"], key=lambda e: e["found"])
    others = [("reset", NAMED_T), ("whitening", CURVE[-1]), ("frozen", None), ("whitened", None),
              ("whitening", str(NAMED_T)), ("adaptive", NAMED_T)]
    if (best["model"], best["g"]) != ("whitening", NAMED_T):
        others.append((best["model"], best["g"]))
    for model, g in others:
        with pytest.raises(LearnRefusal) as e:
            report(part, model, g)
        assert e.value.name == "NOT_THE_NAMED_MODEL", (model, g)
    print("CONTROL E2W rule 5: the entry that found most is %s t=%s (%d); v1.0's set at the named t, and each other "
          "model, asked for, is refused" % (best["model"], best["g"], best["found"]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
