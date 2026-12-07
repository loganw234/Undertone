"""Stage E2's noise-colour form for the fabric's learner (E2K), in software: the reset learner of the model, run as the
fabric runs it, on noise that is white and then, from the change, coloured; the authority the card's records of
round 9 are held to.

Stage E2 cast for the fabric (tests/test_e2f_drift.py, docs/model/e2f.md) drifts the PULSE from e0 to e1 in white
noise. E2K holds the pulse at e0 and drifts the NOISE: white at sigma 1477 before the change, the ruled colour from it
(model/colour.py). The frozen model, e0's matched filter, is the white noise's best and the colour's poor one; the
colour's best is the whitened filter, C^-1 e0 over the core's 64-tap window. So E2K asks: what does the fabric's
learner make of the colour? Its set is a mean difference of windows, so it learns the pulse and not the noise's
colour: it is not predicted to whiten (docs/model/e2k.md, its prediction, committed before the full run).

THE EXPERIMENT, fixed before any run (the round's ledger, 2026-12-07: E2K's design of 07:44 with its corrections of
07:46, the lead's rulings of 07:48 and 07:59; the injection sets hashed at 08:07 before any run):

  the noise   white, sigma 1477/1, frames 0 .. K - 1; from K = 131,072 (E2's change) the ruled law
              v[n] = (367/200) v[n-1] - (361/400) v[n-2] + w[n], sigma_w = 167,943/1,000, its start at K from the last
              white frame alone, v[K] = (734/761) v[K-1] + w', sigma' = 19,497/50 (model/colour.py). The marginal
              sigma is COMPUTED from the law, 1476.9964; from K on the frames are the law's to 1e-5
              (tests/test_e2k_colour.py). One seed a part.
  the layout  E2F's, whole: s16x1; amplitude 1/1; 64 taps; a false-alarm probability of 0.01; E2's 16 blocks of 128
              trials, a trial every 128 frames with its pulse at frame 64; E = 262,144; the wait and the probe to
              H = 278,528 (A in the code), with no injection; then m1 calibration reads and n test trials. Every
              trial e0, before the change and after it
  the learner model.learner.Learner, from the frozen blob at epoch 0, run by model.run.learning with E2F's script of
              34 operations: update at 16,384 (t + 1); reset with the updates before blocks 4 and 12; commit 8,192
              after its update; each placed at its window's lo + 1,024 (test_e2f_drift.the_script)
  the models  the reset learner's set made at u_15, committed at c_15, epoch 16: NAMED BEFORE THE RUN, its figures
              the core's own reads in the stream; the frozen model, weights.matched_filter(profile, e0); the whitened
              model, the window's exact C^-1 e0 for the ruled law, packed by weights.matched_filter (`facts`); and the
              curve, the learner's sets made at u_7 .. u_14 (g = 0 .. 7), each a REPLAY of H, in software only
  the noise   on file: every part's frames are written as recordings (`model.source.record`), the training stretch in
              blocks of 16,384 frames and the held-out stretch in blocks of 64,000, and the run reads them back
              (`model.source.Replay`): the files the card replays are the frames the model was run on.
              vectors/e2k/recordings.json holds each file's payload SHA-256, and a run of another file is refused
  full run    m1 = 100,000, n = 50,000, seed 2026120700: 13,078,528 frames, 52,048 truth records, 217 recordings
  short form  m1 = 8,000, n = 4,000, seed 2026120701: 1,302,528 frames, 6,048 truth records, 33 recordings

WHAT THIS FILE HOLDS, and nothing of the statistics' coloured figures, which are parcel STW's (stats/coloured.py):
the experiment's plan, its injection sets (rule 1), its stretches (rule 2), each model at its own threshold (rule 3),
the reported model the named one (rule 5), and the instruments: no record carries a flag; the training stretch's
records are the statistics' filter of its frames under each set from its commit; the probe's 64 windows have full
rank and solve to the named set; the named model's reads equal the statistics' filter; the core equals each replay
on its first 256 test trials; every sample added is e0 at a trial; every recording replayed is the committed one. A
part holds counts, thresholds, pair counts and coefficients; the figures the judge reads them against, each model's
deflection in the colour, are worked by the judge from the coefficients (tests/test_e2k_judge.py).

THE PREDICTION, committed before the full run (docs/model/e2k.md; the short form ran at 08:21 and 08:27, before the
page's commit at 08:38): `prediction` and PREDICTED, the first order from the
law's integers. The named set near 0.135 against the frozen 0.1535 and the whitened 0.375: one training draw decides
its sign against the frozen model.

THE FULL RUN is the lead's, booked:

    python tests/test_e2k_drift.py --record full <folder>              the 217 recordings, checked against the vector
    python tests/test_e2k_drift.py --full <folder> --out e2k-part.json
    python tests/test_e2k_judge.py --judge e2k-part.json

`--short <folder> --out <file>` writes the short form's part the same way, from `--record short <folder>`'s recordings:
the part the card's short form is judged against (hw/e2k/e2k.py cases, docs/model/e2k.md, "The card's side").

WHAT THIS DOES NOT SHOW: anything about the fabric's clocks, or on the card; anything at another colour, amplitude,
noise level or profile. It is evidence about sensitivity, by the statistics' authority, in software, for the learner
the fabric holds, and bit identity of nothing. Its limits are docs/model/e2k.md's.
"""
import ast
import hashlib
import json
import math
import os
import sys
import tempfile
import types
from array import array
from fractions import Fraction

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _path in (ROOT, HERE):              # run as a script: the tree, and E1's, E2's and E2F's scripts beside this one
    if _path not in sys.path:
        sys.path.insert(0, _path)

from spec import constants as C  # noqa: E402
from model import colour, inject, records, source, weights  # noqa: E402
from model import run as model_run  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from stats import theory, tolerance  # noqa: E402
from learn import handover  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402
import test_e2l_drift as E2  # noqa: E402
import test_e2f_drift as E2F  # noqa: E402

PROFILE, WHITE, PFA, AMPLITUDE = E2.PROFILE, E2.SIGMA, E2.PFA, E2.AMPLITUDE
SPACING, FIRST, TAPS, STRIDE = E2.SPACING, E2.FIRST, E2.TAPS, E2.STRIDE
BLOCKS, CHANGE_BLOCK, BLOCK_TRIALS = E2.BLOCKS, E2.CHANGE_BLOCK, E2.BLOCK_TRIALS
JUDGED, CORE_CHECK, COUNT_BITS = E2F.JUDGED, E2F.CORE_CHECK, E2F.COUNT_BITS
LAW = (734, -361, 400, 167943, 1000)    # the ruled colour, 07:48: a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000
START = (19497, 50)                     # the ruled start, 07:59: sigma' of the frame at the change
MODEL = E2F.MODEL                       # "reset": E2's reset model's name, so that E2's and E2F's functions read it
NAMED = {MODEL: 8}                      # rule 5: the reported model, named before the run
FULL_M_CAL, FULL_N, FULL_SEED = 100000, 50000, 2026120700
SHORT_M_CAL, SHORT_N, SHORT_SEED = 8000, 4000, 2026120701
HELD_BLOCK = 64000                      # a held-out recording's frames; a training recording is one block's
VECTORS = os.path.join(ROOT, "vectors", "e2k")


# ------------------------------------------------------------ the experiment's parts

def make_plan(name, block_trials, m_cal, n, seed, held_block=HELD_BLOCK, delay=E2F.DELAY, guard=E2F.GUARD):
    """E2F's plan, whole, with the colour and the recordings' cut."""
    p = E2F.make_plan(name, block_trials, m_cal, n, seed, delay=delay, guard=guard)
    p.update(white=list(WHITE), law=list(LAW), start=list(START), held_block=held_block)
    return p


def plan(form):
    """`form` is "short" or "full"."""
    if form == "short":
        return make_plan("short", BLOCK_TRIALS, SHORT_M_CAL, SHORT_N, SHORT_SEED)
    if form == "full":
        return make_plan("full", BLOCK_TRIALS, FULL_M_CAL, FULL_N, FULL_SEED)
    raise ValueError("there is no form %r: a form is \"short\" or \"full\"" % (form,))


def schedule_for(p):
    """The part's injection set: e0 at every trial, E2's trials (`test_e2l_drift.trial_indexes`)."""
    return [E2.record(j, "e0") for j in E2.trial_indexes(p)]


_committed = {}


def committed_sets():
    if not _committed:
        with open(os.path.join(VECTORS, "injection_sets.json"), encoding="utf-8") as fh:
            _committed.update(json.load(fh)["sets"])
    return _committed


def check_injection_set(p, schedule, committed=None):
    """E2's check (`test_e2l_drift.check_injection_set`), against this experiment's committed sets."""
    return E2.check_injection_set(p, schedule, committed_sets() if committed is None else committed)


# ------------------------------------------------------------ the whitened model and the facts

def window_precision(law, taps):
    """sigma_w^2 times the precision matrix of `taps` consecutive frames of the law's stationary process, exactly.

    The window's density is p(x0, x1) times p(x_t | x_t-1, x_t-2) for t = 2 .. taps - 1, so its precision is the
    stationary pair's, on frames 0 and 1, plus v_t v_t^T / sigma_w^2 for each later t, v_t holding 1 at t, -a1 at t - 1
    and -a2 at t - 2. With the law's gamma0 and gamma1, sigma_w^2 times the pair's inverse covariance is
    [[1 - a2^2, -a1 (1 + a2)], [-a1 (1 + a2), 1 - a2^2]]. Returns a list of rows of Fractions."""
    a1, a2 = Fraction(law[0], law[2]), Fraction(law[1], law[2])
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


def whitened_ints(law, pulse):
    """The window's whitened filter for `pulse`, q^2 sigma_w^2 C^-1 s, in integers (oldest sample first, the
    correlation form, as the core's rows are). Every entry of q^2 times `window_precision` is an integer."""
    q2 = law[2] * law[2]
    out = []
    for row in window_precision(law, len(pulse)):
        v = q2 * sum(a * s for a, s in zip(row, pulse))
        assert v.denominator == 1
        out.append(int(v))
    return out


def whitened_d_squared(law, pulse):
    """The whitened filter's deflection squared in the law's stationary noise, exactly: s^T C^-1 s."""
    sw2 = Fraction(law[3], law[4]) ** 2
    m = window_precision(law, len(pulse))
    return sum(s * sum(a * t for a, t in zip(row, pulse)) for s, row in zip(pulse, m)) / sw2


def autocovariance(law, lags):
    """The law's gamma_0 .. gamma_(lags - 1), exactly, by Yule-Walker (as tests/test_e2k_colour.py works them)."""
    a1, a2 = Fraction(law[0], law[2]), Fraction(law[1], law[2])
    g0 = Fraction(law[3], law[4]) ** 2 * (1 - a2) / ((1 + a2) * ((1 - a2) ** 2 - a1 ** 2))
    out = [g0, a1 * g0 / (1 - a2)]
    while len(out) < lags:
        out.append(a1 * out[-1] + a2 * out[-2])
    return out[:lags]


def covariance(law, taps):
    """The law's stationary window covariance, in floats."""
    g = [float(v) for v in autocovariance(law, taps)]
    return np.array([[g[abs(i - j)] for j in range(taps)] for i in range(taps)])


_facts = {}


def facts():
    """What is known of the three models and the pulse before any run."""
    if not _facts:
        f = E2.facts()
        injected = list(f["injected"]["e0"])
        ints = whitened_ints(LAW, injected)
        blob = weights.matched_filter(PROFILE, ints, (1,))
        _facts.update(frozen_blob=f["frozen_blob"], frozen_coeffs=list(f["frozen_coeffs"]), whitened_ints=ints,
                      whitened_blob=blob, whitened_coeffs=list(weights.unpack(blob)["filters"][0][0]),
                      injected=injected)
    return _facts


# ------------------------------------------------------------ the prediction, before any run

def prediction(g):
    """The first-order prediction of the set at g (docs/model/e2k.md): the learner's set is the pulse plus the mean
    difference of its noise windows, N = 128 x blocks of each label, so its noise has covariance 2/N times the mean of
    its blocks' (sigma^2 I for a white block, C for a coloured one); its deflection in the colour is then, to first
    order, <s, s> / sqrt(s C s + tr(C Cov)). Returns (white blocks, coloured blocks, d, P_D)."""
    blocks = E2.held_blocks(MODEL, JUDGED[g])
    bw = sum(1 for b in blocks if b < CHANGE_BLOCK)
    bc = len(blocks) - bw
    n = BLOCK_TRIALS * len(blocks)
    cm = covariance(LAW, TAPS)
    s = np.array(facts()["injected"], dtype=float)
    white = (WHITE[0] / WHITE[1]) ** 2
    extra = 2.0 * BLOCK_TRIALS * (bw * white * np.trace(cm) + bc * np.trace(cm @ cm)) / (n * n)
    d = float(s @ s) / math.sqrt(float(s @ cm @ s) + extra)
    return bw, bc, d, theory.pd_matched(PFA, d)


def predicted_frozen_and_whitened():
    """(d, P_D) of the frozen model and of the whitened filter in the colour, from the law."""
    cm = covariance(LAW, TAPS)
    s = np.array(facts()["injected"], dtype=float)
    d_f = float(s @ s) / math.sqrt(float(s @ cm @ s))
    d_w = math.sqrt(float(whitened_d_squared(LAW, facts()["injected"])))
    return (d_f, theory.pd_matched(PFA, d_f)), (d_w, theory.pd_matched(PFA, d_w))


# The first order at g = 0 .. 8, as the ledger wrote it at 07:44 (two_colours.py), before any run; the frozen and the
# whitened figures, the lead's check at 07:48 and STW's at 07:56.
PREDICTED = (0.1513, 0.1488, 0.1479, 0.1477, 0.1478, 0.0999, 0.1204, 0.1295, 0.1347)
PREDICTED_FROZEN, PREDICTED_WHITENED = 0.153507, 0.374836


# ------------------------------------------------------------ the noise on file

def drift(p):
    """The part's noise: white, then the ruled colour from the change, under the part's seed."""
    return colour.Drift(PROFILE, p["seed"], WHITE[0], WHITE[1], LAW, START, p["change"], p["length"])


def recording_blocks(p):
    """Each recording's [first, end): the training stretch in blocks of the plan's block, the held-out stretch in
    blocks of `held_block`, so that H and B, where the card's pieces meet, are each a recording's first frame."""
    bf, a, b, length, hb = p["block_frames"], p["A"], p["B"], p["length"], p["held_block"]
    assert a % bf == 0 and (b - a) % hb == 0 and (length - b) % hb == 0
    return [(lo, lo + bf) for lo in range(0, a, bf)] + [(lo, lo + hb) for lo in range(a, length, hb)]


def recording_name(p, k):
    return "e2k-%s-%03d.rec" % (p["name"], k)


def header_sha256(path):
    """The payload SHA-256 a recording's header names (bytes 24 .. 55)."""
    with open(path, "rb") as fh:
        return fh.read(source.HEADER_BYTES)[24:56].hex()


def write_recordings(p, folder):
    """Write the part's noise as recordings in `folder`. Returns the listing: each file's name, first frame, frames
    and payload SHA-256."""
    frames = iter(drift(p))
    out = []
    for k, (lo, hi) in enumerate(recording_blocks(p)):
        block = [next(frames) for _ in range(hi - lo)]
        path = os.path.join(folder, recording_name(p, k))
        assert source.record(PROFILE, block, path) == hi - lo
        out.append({"file": recording_name(p, k), "first": lo, "frames": hi - lo, "payload_sha256": header_sha256(path)})
    return out


_recordings = {}


def committed_recordings(form):
    if not _recordings:
        with open(os.path.join(VECTORS, "recordings.json"), encoding="utf-8") as fh:
            _recordings.update(json.load(fh)["forms"])
    return _recordings[form]


def replayed(folder, listing, seen):
    """The part's frames: each recording of the listing replayed by the model's source, one at a time, in order.

    `model.source.Replay` refuses a file whose payload is not its own header's (REPLAY_HASH); here a file whose
    payload is not the listing's is refused by the same name, and one of another length REPLAY_SIZE. `seen` gains each
    file's payload SHA-256 as it is replayed."""
    for e in listing:
        path = os.path.join(folder, e["file"])
        block = source.Replay(PROFILE, path)
        sha = header_sha256(path)
        if sha != e["payload_sha256"]:
            raise Refusal("REPLAY_HASH", "%s: its payload's SHA-256 is %s, the listing's %s" % (e["file"], sha,
                                                                                               e["payload_sha256"]))
        if block.frames != e["frames"]:
            raise Refusal("REPLAY_SIZE", "%s: %d frames, the listing's %d" % (e["file"], block.frames, e["frames"]))
        seen.append(sha)
        yield from block


# ------------------------------------------------------------ one run

def split_run(profile, p, noise, schedule, blob, script, update_frames, kept, on_held):
    """E2F's split run (`test_e2f_drift.split_run`), its frames handed in: `model.run.learning` over frames 0 .. H - 1,
    then the same learner's core over H .. L - 1, the held-out schedule moved to H in a second injector call."""
    h, length = p["A"], p["length"]

    def take(count):
        for _ in range(count):
            frame = next(noise)
            kept(frame)
            yield frame
    head = [r for r in schedule if r["index"] < h]
    tail = [dict(r, index=r["index"] - h) for r in schedule if r["index"] >= h]
    recs, truth, outcomes, learner = model_run.learning(take(h), head, h, blob, script, update_frames, COUNT_BITS)
    injected, truth2 = inject.inject(profile, take(length - h), tail, length - h)
    core = learner.core
    for frame in injected:
        on_held(frame, core.step(frame))
    return {"records": recs, "outcomes": outcomes, "learner": learner,
            "truth": list(truth) + [dict(r, index=r["index"] + h) for r in truth2]}


def measure(p, folder, listing, schedule=None, committed=None, ops=None, placed=None, update_frames=None,
            progress=None):
    """Run one part through the model: its recordings replayed, the injector, the learner with its script, then the
    core alone on H. Rule 1 is checked before a frame is read; the listing must cut the part as `recording_blocks` does.

    `schedule`, `committed`, `ops`, `placed` and `update_frames` are for the controls; the experiment passes none."""
    schedule = schedule_for(p) if schedule is None else schedule
    digest = check_injection_set(p, schedule, committed)          # rule 1: before a frame is read
    cut = [(e["first"], e["first"] + e["frames"]) for e in listing]
    if cut != recording_blocks(p):
        raise Refusal("REPLAY_SIZE", "the listing cuts the part at %r, not at %r" % (cut[:3], recording_blocks(p)[:3]))
    if ops is None:
        ops, _wins, canonical = E2F.the_script(p)
        placed = canonical if placed is None else placed
    script = E2F.placed_script(ops, placed)
    a, length = p["A"], p["length"]
    noise_kept, held, reads, seen = array("h"), array("h"), [], []
    state = {"flags": 0, "epochs": set(), "count": 0}

    def kept(frame):
        noise_kept.append(frame[0])
        state["count"] += 1
        if progress and state["count"] % progress == 0:
            print("  %d of %d frames" % (state["count"], length), flush=True)

    def on_held(frame, out):
        held.append(frame[0])
        state["flags"] |= out["flags"]
        if (out["index"] - a) % STRIDE == STRIDE - 1:
            reads.append(out)
            state["epochs"].add(out["epoch"])

    run = split_run(PROFILE, p, iter(replayed(folder, listing, seen)), schedule, E2.facts()["frozen_blob"], script,
                    p["update_frames"] if update_frames is None else update_frames, kept, on_held)
    truth = run["truth"]
    assert len(noise_kept) == length and len(held) == length - a and len(truth) == len(schedule)
    assert records.digest("truth", truth)[0] == digest, "the injector returned the schedule it was handed"
    head = [r for r in schedule if r["index"] < a]
    stream, _truth = inject.inject(PROFILE, ((int(v),) for v in noise_kept[:a]), head, a)
    train = np.fromiter((frame[0] for frame in stream), dtype=np.int16, count=a)
    for r in run["records"]:
        state["flags"] |= r["flags"]
    return {"plan": p, "records": run["records"], "outcomes": run["outcomes"], "learner": run["learner"],
            "train": train, "held": np.frombuffer(held, dtype=np.int16), "noise": np.frombuffer(noise_kept, dtype=np.int16),
            "reads": reads, "truth": truth, "flags": state["flags"], "held_out_epochs": sorted(state["epochs"]),
            "injection_sha256": digest, "ops": ops, "placed": list(placed),
            "recordings": [dict(e, replayed_sha256=s) for e, s in zip(listing, seen)]}


# ------------------------------------------------------------ what the run did

def added_counts(p, got):
    """What was added to the noise, against the plan: at each trial, the samples the stream holds less its noise, and
    elsewhere whether anything was added. Exact: the run keeps the noise as it was read."""
    js = np.array(E2.trial_indexes(p), dtype=np.int64)
    delta = np.concatenate([got["train"], got["held"]]).astype(np.int64) - got["noise"].astype(np.int64)
    windows = js[:, None] + np.arange(TAPS)
    pulse = np.array(facts()["injected"], dtype=np.int64)
    e0 = int(np.all(delta[windows] == pulse, axis=1).sum())
    outside = np.ones(delta.size, dtype=bool)
    outside[windows.ravel()] = False
    return {"trials": int(js.size), "e0": e0, "not_e0": int(js.size) - e0,
            "added_outside_trials": int(np.count_nonzero(delta[outside]))}


def entry_of(p, got, model, g, blob, epoch, reads=None):
    """One model on H: its records (the core's own when `reads` is given, else a replay), its own threshold and its hits
    (E1's functions). No deflection: the judge works each from the coefficients, in the colour."""
    coeffs = list(handover.coefficients(blob)[0])
    scores = E1.stat_scores_at_reads(got["held"], coeffs)
    recs = E1.records_from(p, scores, epoch) if reads is None else reads
    free, at = E1.split(p, recs)
    e = E1.entry("%s g=%s" % (model, g), free, at, p["A"])
    identical = None if reads is None else bool(stat_matched.scores_are_exact(PROFILE, coeffs) and
                                                [int(v) for v in scores.tolist()] == [r["score"] for r in reads])
    t = e["threshold"]
    return {"model": model, "g": g, "epoch": epoch, "in_stream": reads is not None, "coefficients": coeffs,
            "blob_sha256": weights.unpack(blob)["sha256"], "found": int(e["hits"].sum()), "threshold": t["threshold"],
            "k": t["k"], "above": t["above"], "m": t["m"], "threshold_epoch": t["epoch"],
            "scores_identical_to_stats": identical, "core_agrees": bool(E1.core_agrees(p, got["held"], blob, scores)),
            "_entry": e}


def pair_counts(ref, other):
    """Two entries compared at an equal false-alarm rate (E1's function): the counts the judge needs. The slopes the
    function takes weigh its standard error, not its counts, and the judge works the error from the counts."""
    try:
        pr = E1.compare_at_equal_rate(ref["_entry"], other["_entry"], 1.0, 1.0)
    except LearnRefusal as e:
        return {"refused": e.name}
    return {"ref_only": pr["a_only"], "other_only": pr["b_only"], "noise_ref_only": pr["noise_a_only"],
            "noise_other_only": pr["noise_b_only"], "noise_both": pr["noise_both"], "refused": None}


def evaluate(p, got, extra=None):
    """One part's record: everything the judge reads, from the run."""
    f = facts()
    frozen = entry_of(p, got, "frozen", None, f["frozen_blob"], 0)
    whitened = entry_of(p, got, "whitened", None, f["whitened_blob"], 0)
    frozen["pairs"], whitened["pairs"] = {}, {"frozen": pair_counts(frozen, whitened)}
    curve = []
    for t in JUDGED:                # one set at a time: a full part's records are many
        u = got["learner"].updates[t]
        live = t == BLOCKS - 1
        e = entry_of(p, got, MODEL, t - JUDGED[0], u["blob"], t + 1, got["reads"] if live else None)
        e.update(t=t, u=u["u"], counts=list(u["counts"]), held_blocks=E2.held_blocks(MODEL, t),
                 records=p["block_trials"] * len(E2.held_blocks(MODEL, t)))
        e["pairs"] = {"frozen": pair_counts(frozen, e), "whitened": pair_counts(whitened, e)}
        del e["_entry"]
        curve.append(e)
    del frozen["_entry"], whitened["_entry"]
    stream = hashlib.sha256(got["train"].tobytes() + got["held"].tobytes()).hexdigest()
    part = {"name": p["name"], "seed": p["seed"], "profile": PROFILE, "white": list(WHITE), "law": list(LAW),
            "start": list(START), "pfa": PFA, "amplitude": list(AMPLITUDE), "taps": TAPS, "spacing": SPACING,
            "block_trials": p["block_trials"], "change": p["change"], "training_end": p["training_end"], "A": p["A"],
            "B": p["B"], "length": p["length"], "m_cal": p["m_cal"], "n": p["n"], "m": p["m"], "delay": p["delay"],
            "guard": p["guard"], "update_frames": p["update_frames"], "count_bits": COUNT_BITS,
            "resets": list(p["resets"]), "probe_stretch": list(p["probe"]), "held_block": p["held_block"],
            "spec_sha256": C.SPEC_SHA256, "injection_sha256": got["injection_sha256"], "stream_sha256": stream,
            "noise_sha256": hashlib.sha256(got["noise"].tobytes()).hexdigest(), "recordings": got["recordings"],
            "flags": got["flags"], "training_replay_differ": E2F.training_replay(p, got), "probe": E2F.probe_of(p, got),
            "epoch_ranks": E2F.epoch_ranks(p, got), "added": added_counts(p, got),
            "rate_floor": E1.rate_floor(p["m"]), "rate_label": E1.rate_label(PFA, p["m"]), "named": dict(NAMED),
            "peak_offsets": {"frozen on e0": E2.peak_offset(f["frozen_blob"], "e0"),
                             "whitened on e0": E2.peak_offset(f["whitened_blob"], "e0")},
            "entries": [frozen, whitened] + curve}
    part.update(E2F.run_facts(p, got))
    part.update(extra or {})
    return part


# ------------------------------------------------------------ the instruments, the plan, and the named model

def find(part, model, g=None):
    return E2.find(part, model, g)


def instruments(part):
    """Why the part's instruments do not hold: a list, empty when they do. None of it is a figure of the statistics'."""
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
    added = part.get("added", {})
    want_added = {"trials": BLOCKS * part["block_trials"] + part["n"], "e0": BLOCKS * part["block_trials"] + part["n"],
                  "not_e0": 0, "added_outside_trials": 0}
    if added != want_added:
        reasons.append("what was added is %r, not e0 at every trial and nothing elsewhere: %r" % (added, want_added))
    for e in part.get("recordings", []):
        if e.get("replayed_sha256") != e.get("payload_sha256"):
            reasons.append("%s: replayed %r, listed %r" % (e.get("file"), e.get("replayed_sha256"), e.get("payload_sha256")))
    return reasons


def not_as_stated(parts, parts_wanted=("full",)):
    """Why these parts are not the experiment this file states: a list of reasons, empty when they are.

    Each part is held to what `plan` and `facts` give for it now, and to itself, as E2F's judge holds its parts: every
    entry's blob hash worked again from its coefficients, every set's blocks and counts against the plan's, every
    pair's counts adding up, the injection set's digest the committed one, each recording the committed one, and the
    run's operations, updates, resets and epochs the plan's. What it takes on trust: the counts themselves, as E1's,
    E2's and E2F's judges do (docs/model/e2k.md)."""
    f = facts()
    reasons = []
    if sorted(str(p.get("name")) for p in parts) != sorted(parts_wanted):
        reasons.append("the parts are %s, not exactly %s" % (sorted(str(p.get("name")) for p in parts), sorted(parts_wanted)))
    for part in parts:
        name = part.get("name")
        if name not in parts_wanted:
            continue
        p = plan(name)
        k = int(Fraction(PFA) * p["m"])
        for field, want in (("seed", p["seed"]), ("profile", PROFILE), ("white", list(WHITE)), ("law", list(LAW)),
                            ("start", list(START)), ("pfa", PFA), ("amplitude", list(AMPLITUDE)), ("taps", TAPS),
                            ("spacing", SPACING), ("block_trials", p["block_trials"]), ("change", p["change"]),
                            ("training_end", p["training_end"]), ("A", p["A"]), ("B", p["B"]), ("length", p["length"]),
                            ("m_cal", p["m_cal"]), ("n", p["n"]), ("m", p["m"]), ("delay", p["delay"]),
                            ("guard", p["guard"]), ("update_frames", p["update_frames"]), ("count_bits", COUNT_BITS),
                            ("resets", p["resets"]), ("probe_stretch", p["probe"]), ("held_block", p["held_block"]),
                            ("spec_sha256", C.SPEC_SHA256), ("injection_sha256", committed_sets()[name]["sha256"]),
                            ("named", NAMED), ("rate_label", E1.rate_label(part.get("pfa", PFA), p["m"]))):
            if part.get(field, "missing") != want:
                reasons.append("part %s: %s is %r, the experiment's is %r" % (name, field, part.get(field, "missing"), want))
        if part.get("rate_label") == "COUNTED" and part.get("pfa", PFA) * p["m"] < E1.FLOOR_CROSSINGS:
            reasons.append("part %s: a false-alarm probability of %r is below the floor of %d crossings in %d scores, and "
                           "is called counted" % (name, part.get("pfa"), E1.FLOOR_CROSSINGS, p["m"]))
        listed = [{k2: e.get(k2) for k2 in ("file", "first", "frames", "payload_sha256")} for e in part.get("recordings", [])]
        if listed != committed_recordings(name):
            reasons.append("part %s: its recordings are not the %d committed ones" % (name, len(committed_recordings(name))))
        reasons += ["part %s: %s" % (name, x) for x in E2F.run_reasons(p, part)]
        if part.get("epoch_ranks") != [TAPS] * (BLOCKS + 1):
            reasons.append("part %s: the epochs' first windows have ranks %r, not all %d" % (name, part.get("epoch_ranks"), TAPS))
        if part.get("peak_offsets", {}).get("frozen on e0") != TAPS - 1:
            reasons.append("part %s: the frozen model peaks at %r, not at the truth index + 63"
                           % (name, part.get("peak_offsets")))
        wanted = [("frozen", None, 0), ("whitened", None, 0)] + [(MODEL, t - JUDGED[0], t + 1) for t in JUDGED]
        got = [(e.get("model"), e.get("g"), e.get("epoch")) for e in part.get("entries", [])]
        if got != wanted:
            reasons.append("part %s: its entries are %r, the experiment's are %r" % (name, got, wanted))
            continue
        live = [(e["model"], e["g"]) for e in part["entries"] if e.get("in_stream")]
        if live != [(MODEL, NAMED[MODEL])]:
            reasons.append("part %s: the entries from the core's own records are %r, not the named model's" % (name, live))
        for e in part["entries"]:
            label = "part %s, %s g=%s" % (name, e["model"], e["g"])
            for field, want in (("k", k), ("above", k), ("m", p["m"]), ("threshold_epoch", e["epoch"])):
                if e.get(field) != want:
                    reasons.append("%s: %s is %r, the experiment's is %r" % (label, field, e.get(field), want))
            coeffs = e.get("coefficients")
            try:
                sha = weights.unpack(weights.pack(PROFILE, [{0: tuple(coeffs)}], (1,), C.RECTIFIERS["pass"], 1, 0))["sha256"]
            except (Refusal, TypeError):
                sha = None
            if sha is None or len(coeffs) != TAPS or e.get("blob_sha256") != sha:
                reasons.append("%s: its blob hash is not the hash of the coefficients it carries" % label)
            for model, blob in (("frozen", f["frozen_blob"]), ("whitened", f["whitened_blob"])):
                if e["model"] == model and e.get("blob_sha256") != weights.unpack(blob)["sha256"]:
                    reasons.append("%s: it is not the %s blob" % (label, model))
            if e["model"] == MODEL:
                t = e["g"] + JUDGED[0]
                blocks = E2.held_blocks(MODEL, t)
                if (e.get("t"), e.get("u"), e.get("held_blocks"), e.get("records"), e.get("counts")) != \
                        (t, p["updates"][t], blocks, p["block_trials"] * len(blocks), [p["block_trials"] * len(blocks)] * 2):
                    reasons.append("%s: made at %r from blocks %r (%r records, counts %r); the plan's are %d, %r" % (
                        label, e.get("u"), e.get("held_blocks"), e.get("records"), e.get("counts"), p["updates"][t], blocks))
            want_pairs = {"frozen": [], "whitened": ["frozen"]}.get(e["model"], ["frozen", "whitened"])
            if sorted(e.get("pairs", {})) != want_pairs:
                reasons.append("%s: compared against %r, the experiment's are %r" % (label, sorted(e.get("pairs", {})),
                                                                                    want_pairs))
            for ref, counts in sorted(e.get("pairs", {}).items()):
                other = find(part, ref)
                c = [counts.get(x) for x in ("ref_only", "other_only", "noise_ref_only", "noise_other_only", "noise_both")]
                if counts.get("refused") is not None or other is None or not all(type(v) is int and v >= 0 for v in c) \
                        or e["found"] != other["found"] - c[0] + c[1] or c[2] != c[3] or c[2] + c[4] != k:
                    reasons.append("%s: against %s, its counts are not an equal-rate comparison that adds up: %r"
                                   % (label, ref, counts))
    return reasons


def report(part, model=MODEL, g=None):
    """The reported model's entry. Rule 5: only the model named before the run; any other is refused by name."""
    g = NAMED.get(model) if g is None else g
    if NAMED.get(model) != g or g is None:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "%s at g = %r was asked for; the model named before the run is %r"
                           % (model, g, NAMED))
    e = find(part, model, g)
    if e is None:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "the part has no single entry for %s at g = %d" % (model, g))
    return e


# ------------------------------------------------------------ the commands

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
    print("E2K %s: %d recordings written in %s, %d frames; %s" % (
        form, len(written), folder, sum(e["frames"] for e in written),
        "each the committed one" if same else "NOT the committed listing"))
    return 0 if same else 1


def full_part(folder, out, form="full"):
    """A form's part from its recordings in `folder`, written to `out`: the full run, or with form "short" the short
    form's part, which the card's cases are made from (hw/e2k/e2k.py cases)."""
    p = plan(form)
    print("E2K %s run: %d frames, seed %d, the colour from %d, the last commit at %d, held out from %d; recordings in %s"
          % (form, p["length"], p["seed"], p["change"], p["commits"][-1], p["A"], folder), flush=True)
    part = evaluate(p, measure(p, folder, committed_recordings(form), progress=SPACING * 20000))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(part, fh, indent=1)
        fh.write("\n")
    print("wrote %s; the instruments: %s" % (out, instruments(part) or "they hold"))
    return part


def main(argv):
    if "--record" in argv:
        at = argv.index("--record")
        return record_form(argv[at + 1], argv[at + 2])
    for form in ("full", "short"):
        if "--" + form in argv:
            at = argv.index("--" + form)
            full_part(argv[at + 1], argv[argv.index("--out") + 1] if "--out" in argv else "e2k-%spart.json" % (
                "" if form == "full" else "short-"), form)
            return 0
    if "--predict" in argv:
        (d_f, pd_f), (d_w, pd_w) = predicted_frozen_and_whitened()
        print("E2K prediction, first order: frozen d %.6f P_D %.6f; whitened d %.6f P_D %.6f" % (d_f, pd_f, d_w, pd_w))
        for g in range(len(JUDGED)):
            bw, bc, d, pd = prediction(g)
            print("  g %d (%d white, %d coloured blocks): d %.6f, P_D %.4f" % (g, bw, bc, d, pd))
        return 0
    print(__doc__)
    return 2


# ------------------------------------------------------------ the gate's short form

_short = {}


def short():
    """The short form, run once a session: its recordings written in a folder of the system's temporary space, the
    committed listing replayed from it, the folder removed."""
    if not _short:
        p = plan("short")
        with tempfile.TemporaryDirectory(prefix="e2k-short-") as folder:
            written = write_recordings(p, folder)
            got = measure(p, folder, committed_recordings("short"))
        _short.update(got=got, part=evaluate(p, got), written=written)
    return _short["got"], _short["part"]


SMALL = make_plan("small", 4, 16, 8, SHORT_SEED, held_block=512, delay=384, guard=32)


def small_listing(folder, p=SMALL):
    written = write_recordings(p, folder)
    return written


def tree_seeds():
    return E2F.tree_seeds()


def test_e2k_drift_the_setup_is_the_one_stated():
    for form, want in (("short", (790528, 1302528, 12000, 2026120701, 33)), ("full", (6678528, 13078528, 150000,
                                                                                       2026120700, 217))):
        p = plan(form)
        assert (p["B"], p["length"], p["m"], p["seed"], len(recording_blocks(p))) == want, form
        assert (p["training_end"], p["change"], p["block_frames"], p["A"]) == (262144, 131072, 16384, 278528)
        assert p["updates"] == [16384 * (t + 1) for t in range(16)] and p["commits"] == [16384 * (t + 1) + 8192 for t in range(16)]
        assert p["resets"] == [65536, 196608] and p["probe"] == [270336, 278528] and p["A"] % 64 == 0
        s = schedule_for(p)
        assert len(s) == 2048 + p["n"] and s[-1]["index"] == p["length"] - TAPS and {r["pulse_id"] for r in s} == {0}
        assert max(r["index"] for r in s if r["index"] < p["A"]) + TAPS == p["training_end"], \
            "no injection from the training's end to H: the wait and the probe are noise alone"
        blocks = recording_blocks(p)
        assert blocks[0] == (0, 16384) and blocks[16] == (262144, p["A"]) and blocks[17] == (p["A"], p["A"] + 64000)
        assert blocks[-1][1] == p["length"] and all(x[1] == y[0] for x, y in zip(blocks, blocks[1:]))
        assert p["B"] in [lo for lo, _hi in blocks], "B, where the card's pieces meet, is a recording's first frame"
        assert max(hi - lo for lo, hi in blocks[:17]) * 2 <= 7894923, "each training piece's file fits beside its replay"
    assert sum(hi - lo for lo, hi in recording_blocks(plan("full"))) * 2 == 26157056
    assert (PROFILE, WHITE, PFA, SPACING, FIRST, TAPS, STRIDE) == ("s16x1", (1477, 1), 0.01, 128, 64, 64, 64), "E2's own"
    assert LAW == (734, -361, 400, 167943, 1000) and START == (19497, 50) and NAMED == {"reset": 8}
    assert [E2.held_blocks(MODEL, t) for t in JUDGED] == [[4, 5, 6, 7]] + [list(range(4, t + 1)) for t in range(8, 12)] + \
        [list(range(12, t + 1)) for t in range(12, 16)]
    # no two streams of the tree share a word: E2F's check, with this file's seeds and the generator tests' among them,
    # theirs made at run time from 2026120703 (tests/test_e2k_colour.py)
    seeds = sorted(set(tree_seeds()) | {SHORT_SEED, FULL_SEED, SMALL["seed"] + 1} |
                   {2026120703 + k for k in (0, 1, 2, 10, 11, 12)})
    assert FULL_SEED in seeds and SHORT_SEED in seeds and len(seeds) >= 40
    inverse = pow(source.GAMMA, -1, 1 << 64)
    apart = min(min((x - y) * inverse % (1 << 64), (y - x) * inverse % (1 << 64)) for x in seeds for y in seeds if x != y)
    print("E2K seeds: %d seeds in the tree, the closest two %d words apart" % (len(seeds), apart))
    assert apart > 1 << 40 and plan("full")["length"] < 1 << 25


def test_e2k_drift_the_whitened_model_is_the_windows_inverse_worked_two_ways():
    """The whitened filter from the law's rationals, against STW's closed form and taps (READ from the round's ledger,
    STW.md 07:56, worked by STW's own code) and against numpy's solve of the window's covariance."""
    f = facts()
    s = f["injected"]
    ints = f["whitened_ints"]
    d2 = whitened_d_squared(LAW, s)
    q2sw2 = LAW[2] ** 2 * Fraction(LAW[3], LAW[4]) ** 2
    print("E2K whitened: 160,000 sigma_w^2 d^2 = %s; d^2 = %s, d = %.10f; peak %d at tap %d; taps 0-3 %s, 60-63 %s"
          % (d2 * q2sw2, d2, math.sqrt(float(d2)), max(ints), ints.index(max(ints)), ints[:4], ints[60:]))
    assert d2 * q2sw2 == 18182669317 and d2 == Fraction(454566732925, 112819404996)
    assert abs(math.sqrt(float(d2)) - 2.0072752146) < 1e-10
    assert (max(ints), ints.index(max(ints))) == (2062988, 35)
    assert ints[:4] == [717200, -178862, -853489, -52987] and ints[60:] == [398136, 745683, 452854, -712400]
    m = window_precision(LAW, TAPS)
    assert (m[0][0] * 160000, m[1][1] * 160000, m[0][1] * 160000) == (160000, 698756, -293600)
    assert m[10][10] * 160000 == 829077 and m[10][11] * 160000 == -558574 and m[10][12] * 160000 == 144400
    solved = np.linalg.solve(covariance(LAW, TAPS), np.array(s, dtype=float))
    ratio = np.array(ints, dtype=float) / solved
    assert np.allclose(ratio, ratio[0], rtol=1e-8)
    coeffs = f["whitened_coeffs"]
    assert max(coeffs) == C.COEFF_MAX and coeffs.index(max(coeffs)) == 35
    (d_f, pd_f), (d_w, pd_w) = predicted_frozen_and_whitened()
    print("E2K figures from the law: frozen d %.6f P_D %.6f; whitened d %.6f P_D %.6f" % (d_f, pd_f, d_w, pd_w))
    assert round(pd_f, 6) == PREDICTED_FROZEN and round(pd_w, 6) == PREDICTED_WHITENED


def test_control_comparison_rules__e2k_the_whitened_model_of_another_law_is_not_it():
    s = facts()["injected"]
    for label, law in (("one pole 12/13", (12, 0, 13, 7385, 13)), ("p1 one more", (735, -361, 400, 167943, 1000)),
                       ("the conjugate", (-734, -361, 400, 167943, 1000))):
        other = whitened_ints(law, s)
        blob = weights.matched_filter(PROFILE, other, (1,))
        print("CONTROL E2K whitened: %s gives a set whose blob is %s the ruled one's" % (
            label, "THE SAME AS" if blob == facts()["whitened_blob"] else "not"))
        assert blob != facts()["whitened_blob"], label


def test_e2k_drift_the_prediction_is_the_ledgers():
    """The first order from the law's integers, as the ledger wrote it at 07:44, before any run."""
    got = []
    for g, want in enumerate(PREDICTED):
        bw, bc, d, pd = prediction(g)
        got.append(round(pd, 4))
        assert (bw, bc) == ((4, g) if g <= 4 else (0, g - 4)), g
    print("E2K prediction, first order, g = 0 .. 8: %s; the ledger's %s" % (got, list(PREDICTED)))
    assert tuple(got) == PREDICTED
    assert prediction(8)[3] < PREDICTED_FROZEN < PREDICTED_WHITENED, "the named set is predicted below the frozen model"


# ------------------------------------------------------------ rule 1

def test_gate_comparison_rules__e2k_rule_1_every_injection_set_is_the_committed_one_by_two_implementations():
    sets = committed_sets()
    assert sorted(sets) == ["full", "short"]
    for form in ("short", "full"):
        p = plan(form)
        schedule = schedule_for(p)
        want = sets[form]
        assert (want["training_end"], want["A"], want["B"], want["length"], want["change_index"], want["calibration_scores"],
                want["test_trials"]) == (p["training_end"], p["A"], p["B"], p["length"], p["change"], p["m_cal"], p["n"])
        assert E1.independent_digest(schedule) == (want["sha256"], want["records"]) == records.digest("truth", schedule)
        assert (want["pulse_id"], want["first_test_index"], want["last_index"]) == (0, p["B"] + FIRST, schedule[-1]["index"])
        assert check_injection_set(p, schedule) == want["sha256"]
    assert sets["short"]["sha256"] == "0add18950707a06a9d28414938be89833963cdf1dca48a7f7f10db1a6461f967", "the ledger's, 08:07"
    assert sets["full"]["sha256"] == "19975e1ddf9f797fa30a0a4ef02d8da81086b06a6c875330b2b659f2a85bfb9e", "the ledger's, 08:07"


def test_control_comparison_rules__e2k_rule_1_another_injection_set_is_refused_before_a_frame_is_read(monkeypatch):
    p = plan("short")
    good = schedule_for(p)
    others = {
        "E2F's own short set, e1 from the change": E2F.schedule_for(E2F.plan("short")),
        "one trial e1": E2.moved(good, p["B"] + FIRST, "e1"),
        "one amplitude changed": [dict(r, amplitude_num=2) if i == 3000 else r for i, r in enumerate(good)],
        "one index a sample later": [dict(r, index=r["index"] + 1) if i == 5 else r for i, r in enumerate(good)],
        "one injection dropped": good[:-1],
        "one injection added": good + [dict(good[-1], index=good[-1]["index"] + SPACING)],
        "the other form's set": schedule_for(plan("full")),
        "no injection at all": [],
    }

    class NoFrame:
        def __init__(self, *args):
            raise AssertionError("a frame source was made: the run was not refused before a frame was read")

    monkeypatch.setattr(source, "Replay", NoFrame)
    monkeypatch.setattr(colour, "Drift", NoFrame)
    listing = committed_recordings("short")
    for what, schedule in others.items():
        with pytest.raises(LearnRefusal) as e:
            measure(p, "no-such-folder", listing, schedule=schedule)
        print("CONTROL E2K rule 1, %s: refused, %s" % (what, str(e.value)[:140]))
        assert e.value.name == "INJECTION_SET", what
    assert len(others["one trial e1"]) == len(good), "the check is of the set, not of its count"
    with pytest.raises(AssertionError, match="a frame source was made"):
        measure(p, "no-such-folder", listing)


# ------------------------------------------------------------ the noise on file

def test_e2k_drift_the_recordings_are_the_committed_ones_and_another_file_is_refused(tmp_path):
    p = SMALL
    listing = small_listing(str(tmp_path))
    assert [(e["first"], e["first"] + e["frames"]) for e in listing] == recording_blocks(p) and len(listing) == 17 + 4
    frames = list(replayed(str(tmp_path), listing, []))
    assert frames == list(drift(p)), "the files replayed are the stream"
    other = make_plan("small", 4, 16, 8, SHORT_SEED + 1, held_block=512, delay=384, guard=32)
    k = 9                                        # a training block after the change, written again from another seed
    block = list(drift(other))[listing[k]["first"]:listing[k]["first"] + listing[k]["frames"]]
    source.record(PROFILE, block, str(tmp_path / listing[k]["file"]))
    with pytest.raises(Refusal) as e:
        list(replayed(str(tmp_path), listing, []))
    assert e.value.name == "REPLAY_HASH"
    with pytest.raises(Refusal) as e:
        measure(p, str(tmp_path), listing[:-1], committed=E2.own_digest(p, schedule_for(p)))
    assert e.value.name == "REPLAY_SIZE"
    print("CONTROL E2K recordings: block %d of another seed refused, %s; a listing a file short refused, REPLAY_SIZE"
          % (k, "REPLAY_HASH"))


# ------------------------------------------------------------ the short form

def test_gate_comparison_rules__e2k_the_short_form_is_the_stated_experiment_and_its_instruments_hold():
    got, part = short()
    p = got["plan"]
    reasons = not_as_stated([part], ("short",))
    broken = instruments(part)
    print("E2K short form: seed %d, the colour from %d, the last commit at %d, held out from %d: %d injections of e0, %d "
          "signal-free reads; %d recordings replayed; the plan: %s; the instruments: %s"
          % (p["seed"], p["change"], p["commits"][-1], p["A"], p["n"], p["m"], len(part["recordings"]),
             reasons or "as stated", broken or "they hold"))
    for e in part["entries"]:
        print("E2K short form: %-9s g=%-4s found %4d of %d, threshold %d" % (e["model"], e["g"], e["found"], p["n"],
                                                                              e["threshold"]))
    assert reasons == [] and broken == []
    assert part["held_out_epochs"] == [BLOCKS] and part["added"]["e0"] == 2048 + p["n"]
    assert [e["payload_sha256"] for e in _short["written"]] == [e["payload_sha256"] for e in part["recordings"]]


# The page's table "Each count against its own figure" (docs/model/e2k.md): each entry of the short form's part, its
# count, its d in the colour, its figure at pfa_effective 121/12,001 and its deviation in se_total.
OWN_FIGURES = (
    ("frozen", None, 574, 1.304838, 0.15424, -1.09),
    ("whitened", None, 1617, 2.007275, 0.37601, 1.88),
    (MODEL, 0, 568, 1.283078, 0.14913, -0.74),
    (MODEL, 1, 546, 1.218635, 0.13466, 0.20),
    (MODEL, 2, 526, 1.205210, 0.13177, -0.03),
    (MODEL, 3, 570, 1.229099, 0.13694, 0.60),
    (MODEL, 4, 555, 1.224517, 0.13594, 0.31),
    (MODEL, 5, 312, 0.869031, 0.07294, 0.81),
    (MODEL, 6, 388, 1.007480, 0.09412, 0.39),
    (MODEL, 7, 385, 1.029170, 0.09782, -0.21),
    (MODEL, 8, 408, 1.045067, 0.10059, 0.18),
)


def own_figure(e, n, m, cm=None):
    """An entry against its own figure in the colour: (d, the statistics' check). d is this parcel's h.s / sqrt(h' C h),
    C the law's window covariance and s the pulse as added; the check is `stats.tolerance.check_efficiency` at the
    entry's pfa_effective, (k + 1) / (m + 1), with m given. The verdict's figures are the judge's, from STW's module."""
    cm = covariance(LAW, TAPS) if cm is None else cm
    s = np.array(facts()["injected"], dtype=float)
    h = np.array(e["coefficients"], dtype=float)
    d = float(h @ s) / math.sqrt(float(h @ cm @ h))
    return d, tolerance.check_efficiency(e["found"], n, (e["k"] + 1) / (e["m"] + 1), d, m)


def near(x, want, places):
    return abs(x - want) <= 0.5 * 10 ** -places + 1e-12


def test_e2k_drift_each_short_count_against_its_own_figure_is_the_pages_table():
    _got, part = short()
    cm = covariance(LAW, TAPS)
    for model, g, found, d, pd, z in OWN_FIGURES:
        e = find(part, model, g)
        got_d, c = own_figure(e, part["n"], part["m"], cm)
        print("E2K short form against its own figure: %-9s g=%-4s found %4d (%.5f), d %.6f, P_D %.5f at %d/%d, "
              "deviation %+.5f, se_total %.5f, %+.2f se, %s" % (
                  model, g, e["found"], c["measured"], got_d, c["expected"], e["k"] + 1, e["m"] + 1, c["deviation"],
                  c["se_total"], c["z_score"], "INSIDE" if c["inside"] else "OUTSIDE"))
        assert (e["k"], e["m"], part["n"], part["m"]) == (120, 12000, 4000, 12000)
        assert e["found"] == found and near(got_d, d, 6) and near(c["expected"], pd, 5) and near(c["z_score"], z, 2)


def test_control_comparison_rules__e2k_the_instruments_see_each_fault_alone():
    """Each of the instruments' conditions broken alone, the part otherwise as stated: each is seen."""
    _got, part = short()

    def entry(ps, model, g=None):
        return find(ps, model, g)
    changes = {
        "a flag": lambda ps: ps.__setitem__("flags", 2),
        "a training record out of place": lambda ps: ps.__setitem__("training_replay_differ", 1),
        "the probe inexact": lambda ps: ps["probe"].__setitem__("exact", False),
        "the probe another set": lambda ps: ps["probe"].__setitem__("equals_named", False),
        "the probe short of rank": lambda ps: ps["probe"].__setitem__("rank", TAPS - 1),
        "the core's reads not the statistics'": lambda ps: entry(ps, MODEL, 8).__setitem__("scores_identical_to_stats", False),
        "the core not a replay": lambda ps: entry(ps, "whitened").__setitem__("core_agrees", False),
        "an e1 added": lambda ps: ps["added"].update(e0=ps["added"]["e0"] - 1, not_e0=1),
        "a sample added between trials": lambda ps: ps["added"].__setitem__("added_outside_trials", 1),
        "a recording replayed that is not the listed one": lambda ps: ps["recordings"][20].__setitem__("replayed_sha256", "0" * 64),
    }
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        assert instruments(ps), what
    assert instruments(part) == []
    print("CONTROL E2K instruments: %d faults, each alone, each seen" % len(changes))


def drift_without(function, fragment, folder):
    """This file copied into `folder` with one clause of `function` taken out: the condition of the `if` whose own body
    appends a reason holding `fragment`, made False. The copy is run as a module of its own, its `__file__` this file's
    and its caches this module's, so that it works nothing again (STW's cba8628 the pattern; the lead's message after
    10:36, ledgered at 10:38).
    Returns (the module, the one line by which the copy differs from this file, both as `ast.unparse` writes them)."""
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
    path = os.path.join(folder, "test_e2k_drift_without.py")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(new) + "\n")
    mod = types.ModuleType("test_e2k_drift_without")
    mod.__file__ = __file__
    with open(path, encoding="utf-8") as fh:
        exec(compile(fh.read(), path, "exec"), mod.__dict__)
    for name in ("_committed", "_facts", "_recordings", "_short", "_small"):
        setattr(mod, name, globals()[name])
    return mod, differ[0]


def test_e2k_drift_control_the_instruments_with_one_clause_taken_out_miss_its_fault_and_see_the_others(tmp_path):
    """The instruments' flags clause taken out of a copy of this file: the copy does not see a flag, and sees the
    probe made inexact as this file does."""
    _got, part = short()
    flag, probe = json.loads(json.dumps(part)), json.loads(json.dumps(part))
    flag["flags"] = 2
    probe["probe"]["exact"] = False
    mod, (old, new) = drift_without("instruments", "a record carries flags", str(tmp_path))
    print("CONTROL E2K instruments, the flags clause taken out (%s -> %s): a flag %r, the probe inexact %r"
          % (old.strip(), new.strip(), mod.instruments(flag), mod.instruments(probe)))
    assert instruments(flag) == ["a record carries flags 2"] and mod.instruments(flag) == []
    assert mod.instruments(probe) == instruments(probe) != [] and mod.instruments(part) == []


def test_control_comparison_rules__e2k_the_plan_sees_parts_that_are_not_the_stated_experiment():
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
        "a recording of another listing": lambda ps: ps["recordings"][3].__setitem__("payload_sha256", "1" * 64),
        "a recording missing": lambda ps: ps["recordings"].pop(),
        "an operation refused": lambda ps: ps["outcomes"][5].__setitem__(3, "SWAP_PENDING"),
        "a commit one index late": lambda ps: ps["epoch_starts"].__setitem__(0, ps["epoch_starts"][0] + 1),
        "a reset made a frame late": lambda ps: ps["resets_made"][0].__setitem__(1, ps["resets_made"][0][1] + 1),
        "a reset missing": lambda ps: ps["resets_made"].pop(),
        "never committed over H": lambda ps: ps.__setitem__("held_out_epochs", [BLOCKS - 1]),
        "an epoch's first windows not of full rank": lambda ps: ps["epoch_ranks"].__setitem__(3, TAPS - 1),
        "a set of other blocks": lambda ps: entry(ps, MODEL, 5).update(held_blocks=[11, 12]),
        "other coefficients": lambda ps: entry(ps, MODEL, 8).update(coefficients=list(reversed(entry(ps, MODEL, 8)["coefficients"]))),
        "the whitened model another blob": lambda ps: entry(ps, "whitened").update(
            blob_sha256=entry(ps, "frozen")["blob_sha256"], coefficients=entry(ps, "frozen")["coefficients"]),
        "a tie at a threshold": lambda ps: entry(ps, MODEL, 1).update(above=119),
        "counts that do not add up": lambda ps: entry(ps, MODEL, 6)["pairs"]["frozen"].update(other_only=1),
        "a pair left out": lambda ps: entry(ps, MODEL, 6)["pairs"].pop("whitened"),
        "an entry missing": lambda ps: ps["entries"].pop(),
        "a replay called the core's own": lambda ps: entry(ps, MODEL, 7).update(in_stream=True),
        "another named model": lambda ps: ps.__setitem__("named", {"reset": 7}),
        "rule 4: a rate below the floor called counted": lambda ps: ps.__setitem__("pfa", 0.0005),
        "another probe stretch": lambda ps: ps.__setitem__("probe_stretch", [p["probe"][0], p["probe"][1] - 64]),
    }
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        assert not_as_stated([ps], ("short",)), what
    assert not_as_stated([part], ("short",)) == [] and not_as_stated([part]) != []
    print("CONTROL E2K the plan: %d changes to the short form's part, each not as stated" % len(changes))


def test_e2k_drift_control_the_plan_with_one_clause_taken_out_misses_its_fault_and_sees_the_others(tmp_path):
    """The plan's recordings clause taken out of a copy of this file: the copy does not see a recording of another
    listing, and sees another seed as this file does."""
    _got, part = short()
    other, seed = json.loads(json.dumps(part)), json.loads(json.dumps(part))
    other["recordings"][3]["payload_sha256"] = "1" * 64
    seed["seed"] = FULL_SEED
    mod, (old, new) = drift_without("not_as_stated", "its recordings are not the", str(tmp_path))
    got = mod.not_as_stated([other], ("short",))
    print("CONTROL E2K the plan, the recordings clause taken out (%s -> %s): a recording of another listing %r"
          % (old.strip(), new.strip(), got))
    assert not_as_stated([other], ("short",)) == ["part short: its recordings are not the %d committed ones"
                                                  % len(committed_recordings("short"))] and got == []
    assert mod.not_as_stated([seed], ("short",)) == not_as_stated([seed], ("short",)) != []
    assert mod.not_as_stated([part], ("short",)) == []


# ------------------------------------------------------------ rule 2

def test_gate_comparison_rules__e2k_rule_2_every_figure_is_read_after_the_last_commit_and_the_probe():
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
    assert {r["epoch"] for r in got["reads"]} == {BLOCKS}, "every read under the final set"
    assert E2F.run_reasons(p, part) == []


def test_control_comparison_rules__e2k_rule_2_a_figure_from_before_the_held_out_stretch_is_refused():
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
    print("CONTROL E2K rule 2: records at %d (H + 62), %d (H - 1), %d (the last commit), %d (E + 63) and %d (the change "
          "+ 63), each refused TRAINED_ON" % lows)


# ------------------------------------------------------------ rule 3

def test_gate_comparison_rules__e2k_rule_3_each_model_its_own_threshold_at_the_same_false_alarm_rate():
    _got, part = short()
    assert all((e["k"], e["above"], e["m"]) == (120, 120, 12000) for e in part["entries"])
    assert all(e["threshold_epoch"] == e["epoch"] for e in part["entries"])
    assert len({e["threshold"] for e in part["entries"]}) == len(part["entries"]), "each model its own threshold"
    assert all(c.get("refused") is None for e in part["entries"] for c in e["pairs"].values())
    assert part["rate_label"] == "COUNTED" and part["rate_floor"] == 10 / 12000
    print("E2K short form, rule 3: thresholds frozen %.0f, whitened %.0f, the named model's %.0f, each with 120 of 12,000 "
          "above" % (find(part, "frozen")["threshold"], find(part, "whitened")["threshold"], find(part, MODEL, 8)["threshold"]))


def test_control_comparison_rules__e2k_rule_3_a_comparison_at_an_equal_threshold_is_refused():
    got, _part = short()
    p = got["plan"]
    a = p["A"]
    f = facts()

    def model(name, coeffs, epoch):
        free, at = E1.split(p, E1.records_from(p, E1.stat_scores_at_reads(got["held"], coeffs), epoch))
        return dict(E1.entry(name, free, at, a), at=at)

    frozen, whitened = model("frozen", f["frozen_coeffs"], 0), model("the whitened filter", f["whitened_coeffs"], 0)
    shown = 0
    for mine, theirs in ((frozen, whitened), (whitened, frozen)):
        assert E1.compare_at_equal_rate(theirs, mine, 1.0, 1.0)["m"] == 12000, "each at its own threshold, compared"
        shared = dict(mine, threshold=dict(theirs["threshold"]), hits=E1.hits(mine["at"], theirs["threshold"], a))
        above = sum(1 for r in mine["free"] if r["score"] > theirs["threshold"]["threshold"])
        print("CONTROL E2K rule 3: %s counted at the threshold of %s: %d of 12,000 of its signal-free scores above it, "
              "where an equal rate is 120" % (mine["name"], theirs["name"], above))
        if above == 120:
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


# ------------------------------------------------------------ rule 5

def test_gate_comparison_rules__e2k_rule_5_the_reported_model_is_the_named_one():
    _got, part = short()
    e = report(part)
    assert (e["model"], e["g"], e["t"], e["u"], e["epoch"]) == (MODEL, 8, 15, 262144, 16) and e["in_stream"]
    assert part["named"] == NAMED == {"reset": 8}


def test_control_comparison_rules__e2k_rule_5_any_other_model_is_refused():
    _got, part = short()
    best = max(part["entries"], key=lambda e: e["found"])
    for model, g in ((MODEL, 0), (MODEL, 7), ("frozen", None), ("whitened", None), (MODEL, "8"), ("adaptive", 8),
                     (best["model"], best["g"]) if (best["model"], best["g"]) != (MODEL, 8) else (MODEL, 6)):
        with pytest.raises(LearnRefusal) as e:
            report(part, model, g)
        assert e.value.name == "NOT_THE_NAMED_MODEL", (model, g)
    print("CONTROL E2K rule 5: the entry that found most is %s g=%s (%d); asked for, it is refused, as each other model is"
          % (best["model"], best["g"], best["found"]))


# ------------------------------------------------------------ the sets and the script

def test_gate_comparison_rules__e2k_each_set_is_the_learner_on_its_named_blocks():
    """Each of the sixteen sets made again from the kept training frames by a MeanDifference on exactly the plan's
    blocks. A reset a block late and a block early give other sets."""
    from learn import trainer
    got, part = short()
    p = got["plan"]
    bf = p["block_frames"]
    x = got["train"][:p["training_end"]].astype(np.int64).reshape(-1, 1)
    local = [FIRST + SPACING * i for i in range(p["block_trials"])]

    def blob_of(blocks):
        learner = trainer.MeanDifference(1, TAPS)
        for b in blocks:
            trainer.train(x[b * bf:(b + 1) * bf], local, TAPS, learner)
        return weights.unpack(handover.candidate_blob(PROFILE, learner.weights()))["sha256"]

    for t, u in enumerate(got["learner"].updates):
        assert weights.unpack(u["blob"])["sha256"] == blob_of(E2.held_blocks(MODEL, t)), t
    wrong = {"a reset a block late at g = 5": (blob_of(range(4, 13)), find(part, MODEL, 5)),
             "a reset a block early at g = 8": (blob_of(range(11, 16)), find(part, MODEL, 8)),
             "no second reset at g = 8": (blob_of(range(4, 16)), find(part, MODEL, 8))}
    for what, (sha, e) in wrong.items():
        print("CONTROL E2K sets, %s: blob %s..., the part's %s..." % (what, sha[:12], e["blob_sha256"][:12]))
        assert sha != e["blob_sha256"], what


_small = {}


def small_run(folder, ops=None, placed=None):
    p = SMALL
    if "listing" not in _small:
        _small["listing"] = small_listing(folder)
        _small["folder"] = folder
    return measure(p, _small["folder"], _small["listing"], committed=E2.own_digest(p, schedule_for(p)), ops=ops,
                   placed=placed)


def reset_moved(ops, placed, k, to):
    """The script with reset k's argument at `to`, placed where it was."""
    resets = [i for i, o in enumerate(ops) if o["op"] == "reset"]
    i = resets[k]
    return [dict(o, arg=to) if j == i else o for j, o in enumerate(ops)], list(placed)


def reset_dropped(ops, placed, k):
    resets = [i for i, o in enumerate(ops) if o["op"] == "reset"]
    i = resets[k]
    return [o for j, o in enumerate(ops) if j != i], [a for j, a in enumerate(placed) if j != i]


def reset_late(ops, placed, k, p):
    """Reset k's argument the next block's update's index, placed where it was (E2F's fault of the same name)."""
    resets = [i for i, o in enumerate(ops) if o["op"] == "reset"]
    i = resets[k]
    return [dict(o, arg=o["arg"] + p["block_frames"]) if j == i else o for j, o in enumerate(ops)], list(placed)


def sets_of(got):
    """Each update's blob, hashed; None for an update that made none."""
    return [hashlib.sha256(u["blob"]).hexdigest() if u.get("blob") else None for u in got["learner"].updates]


@pytest.fixture(scope="module")
def small_folder(tmp_path_factory):
    return str(tmp_path_factory.mktemp("e2k-small"))


def test_gate_comparison_rules__e2k_on_small_the_coloured_stream_runs_the_script_as_stated(small_folder):
    p = SMALL
    got = small_run(small_folder)
    facts_ = E2F.run_facts(p, got)
    print("E2K small: %d frames, the colour from %d; the script's run as stated: %s" % (
        p["length"], p["change"], E2F.run_reasons(p, facts_) or "yes"))
    assert E2F.run_reasons(p, facts_) == [] and got["flags"] == 0


@pytest.mark.parametrize("fault", ["u + 1", "u + 64", "u - 1", "left out", "a block late"])
def test_control_comparison_rules__e2k_on_small_a_reset_misplaced_is_seen(small_folder, fault):
    """The second reset, the one after the change, moved: its argument a frame later (the same clear, LRN-D's rule, so
    the same sets, but not the script stated), 64 frames later and a frame earlier, left out, and a block late. Each is
    not as stated, by the run's own record of what it did."""
    p = SMALL
    ops, _wins, placed = E2F.the_script(p)
    base = small_run(small_folder)
    u = p["resets"][1]
    if fault == "u + 1":
        ops2, placed2 = reset_moved(ops, placed, 1, u + 1)
    elif fault == "u + 64":
        ops2, placed2 = reset_moved(ops, placed, 1, u + 64)
    elif fault == "u - 1":
        ops2, placed2 = reset_moved(ops, placed, 1, u - 1)
    elif fault == "left out":
        ops2, placed2 = reset_dropped(ops, placed, 1)
    else:
        ops2, placed2 = reset_late(ops, placed, 1, p)
    got = small_run(small_folder, ops=ops2, placed=placed2)
    reasons = E2F.run_reasons(p, E2F.run_facts(p, got))
    same_sets = sets_of(got) == sets_of(base)
    differ = [t for t, (x, y) in enumerate(zip(sets_of(got), sets_of(base))) if x != y]
    print("CONTROL E2K small, the second reset %s: the sets %s (first differing after block %s); not as stated: %s"
          % (fault, "the same" if same_sets else "differ", differ[0] if differ else None, reasons[:2]))
    assert reasons, fault
    if fault == "u + 1":
        assert same_sets, "a reset's argument inside its block's first 64 frames clears the same sums"
    else:
        assert not same_sets and differ[0] >= 11, fault


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
