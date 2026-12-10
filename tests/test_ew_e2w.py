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

WHAT IS BUILT SO FAR: the plan, the injection sets (rule 1), the prediction, the recordings, and the run, its part,
its instruments, its plan's check and the named model (`measure`, `evaluate`, `instruments`, `not_as_stated`,
`report`; the judge is tests/test_ew_judge.py). The run takes ("order", p), which only LRN-W's learner makes: the
tests that run it follow that learner into this branch.

WHAT THIS DOES NOT SHOW: anything about the fabric's clocks, or on the card; anything at another colour, amplitude,
noise level or profile. It is evidence about sensitivity, by the statistics' authority (stats/coloured.py), in
software, for the learner the fabric holds, and bit identity of nothing. Its limits are docs/model/ew.md's.
"""
import hashlib
import json
import math
import os
import sys
import tempfile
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


def run_reasons(p, facts):
    """Why a run's script, learner and epochs are not the plan's: a list, empty when they are."""
    ops, placed = ordered(p, ORDER)
    counts = [p["block_trials"] * len(held_blocks(t, p["blocks"])) for t in range(p["blocks"])]
    want = {"outcomes": [[at, o["op"], o["arg"], None] for o, at in zip(ops, placed)],
            "updates": [[u, n, n, "made", ORDER, None] for u, n in zip(p["updates"], counts)],
            "resets_made": [[r, r + 1] for r in p["resets"]],
            "epoch_starts": list(p["commits"]),
            "last_window_judged_at": p["training_end"],
            "held_out_epochs": [p["blocks"]]}
    reasons = ["the run: %s is %r, the plan's is %r" % (k, facts.get(k, "missing"), v)
               for k, v in want.items() if facts.get(k, "missing") != v]
    laws = facts.get("laws")
    if not isinstance(laws, list) or len(laws) != p["blocks"] or \
            any(not isinstance(x, list) or len(x) != ORDER or any(type(v) is not int for v in x) for x in laws):
        reasons.append("the run: its laws are %r, not one of %d integers for each of %d updates" % (laws, ORDER,
                                                                                                p["blocks"]))
    return reasons


# ------------------------------------------------------------ the part

def evaluate(p, got, extra=None, second=None):
    """One part's record: everything the judge reads, from the run (E2K's `evaluate`, both orders). For each t of the
    curve and the named t: the whitening learner's set at u_t (the core's own reads at the named t, else a replay of
    H) and v1.0's (a replay of H); each compared with the frozen model and the whitened filter, and the whitening
    learner's with v1.0's at the same t, each at an equal false-alarm rate. v1.0's set is the second pass's at u_t when
    `second` is given (`second_pass`, the full run's), else the same update's D through v1.0's two calls
    (`order0_blob`, the short form's); "order0" in the part says which, and holds the one to the other."""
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
        live = t == NAMED_T
        whit = K.entry_of(p, got, "whitening", t, u["blob"], t + 1, got["reads"] if live else None)
        whit.update(common, order=u.get("order"), law=law_of(u))
        reset["pairs"] = {"frozen": K.pair_counts(frozen, reset), "whitened": K.pair_counts(whitened, reset)}
        whit["pairs"] = {"frozen": K.pair_counts(frozen, whit), "whitened": K.pair_counts(whitened, whit),
                         "reset": K.pair_counts(reset, whit)}
        del reset["_entry"], whit["_entry"]
        curve += [whit, reset]
    del frozen["_entry"], whitened["_entry"]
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
            "flags": got["flags"], "training_replay_differ": E2F.training_replay(p, got),
            "probe": E2F.probe_of(p, got), "epoch_ranks": E2F.epoch_ranks(p, got), "added": added_counts(p, got),
            "rate_floor": E1.rate_floor(p["m"]), "rate_label": E1.rate_label(PFA, p["m"]), "named": dict(NAMED),
            "peak_offsets": {"frozen on e0": E2.peak_offset(f["frozen_blob"], "e0"),
                             "whitened on e0": E2.peak_offset(f["whitened_blob"], "e0")},
            "entries": [frozen, whitened] + curve, "order0": order0_facts(p, got, second)}
    part.update(run_facts(p, got))
    part.update(extra or {})
    return part


# ------------------------------------------------------------ the instruments, the plan, and the named model

def find(part, model, g=None):
    return E2.find(part, model, g)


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
    want_probe = {"records": part["probe_stretch"][1] - part["probe_stretch"][0], "rank": TAPS, "exact": True,
                  "equals_named": True}
    if part.get("probe") != want_probe:
        reasons.append("the probe is %r, not %r" % (part.get("probe"), want_probe))
    live = [e for e in part.get("entries", []) if e.get("in_stream")]
    if len(live) != 1 or live[0].get("scores_identical_to_stats") is not True:
        reasons.append("the core's own reads are not one entry's, each the statistics' filter of its frames")
    for e in part.get("entries", []):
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
    named = find(part, "whitening", NAMED_T)
    law = None if named is None else named.get("law")
    if not isinstance(law, list) or len(law) != ORDER:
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
        live = [(e["model"], e["g"]) for e in part["entries"] if e.get("in_stream")]
        if live != [("whitening", NAMED_T)]:
            reasons.append("part %s: the entries from the core's own records are %r, not the named model's" % (name, live))
        for e in part["entries"]:
            label = "part %s, %s g=%s" % (name, e["model"], e["g"])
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
                if counts.get("refused") is not None or other is None or not all(type(v) is int and v >= 0 for v in c) \
                        or e["found"] != other["found"] - c[0] + c[1] or c[2] != c[3] or c[2] + c[4] != k:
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


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
