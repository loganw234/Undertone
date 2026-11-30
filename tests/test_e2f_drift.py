"""Stage E2 cast for the fabric's learner (E2F), in software: the reset learner of the model, run as the fabric will
run it, with the pulse drifting from e0 to e1; the authority the card's records of round 7 are held to.

Stage E2 in software (tests/test_e2l_drift.py, docs/model/e2l.md) is round 4's: its learners are learn/adaptive.py's,
and each commits its set at the block's end itself. The fabric's learner (model/learner.py, with parcel LRN-D's reset)
commits no earlier than F = 256 frames after an update, and the host places each operation inside a window of next
indexes, not at an index. So the fabric's E2 is a new run, and this file is it.

THE EXPERIMENT, fixed before any run (the round's ledger, 2026-11-30: E2F's design of 10:55 with its corrections of
10:57, the lead's ruling of 10:59; the injection sets hashed at 11:00 before any run):

  profile     s16x1; noise sigma 1477/1; amplitude 1/1; 64 taps; a false-alarm probability of 0.01: E2's own
  the pulses  e0, and e1 from block 8: E2's own, the change at frame 131,072
  a part      one stream under one seed:
                training   E2's 16 blocks of 128 trials, a trial every 128 frames with its pulse at frame 64 of the 128;
                           block t is frames 16384 t .. 16384 (t+1) - 1; E = 262,144 is the training's end
                the wait   E .. 270,335: no injection, under the set made at 245,760
                the probe  270,336 .. 278,527: no injection, 8,192 records under the final set
                held out   from H = 278,528, which is A in the code: m1 calibration reads with no injection, then n test
                           trials of e1, laid out as E2's (and E1's) held-out stretch
  the learner model.learner.Learner, run by model.run.learning, from the frozen blob at epoch 0; update_frames 256 and
              count_bits 32, the definition's. Its script, in the host's order, 34 operations:
                update(u_t)   u_t = 16384 (t + 1), t = 0 .. 15
                reset(u_t)    after the update, for the updates before blocks 4 and 12: 65,536 and 196,608
                commit(c_t)   c_t = u_t + 8,192
              each placed at its window's lo + 1,024 (the first update at 0, a reset at its update's), the window by
              docs/host/lrn-c.md section 3's rule (`hw.lrnc.windows.rule`) and the reset's rule here
  the models  the reset learner's set made at u_15, committed at c_15, epoch 16: NAMED BEFORE THE RUN, its figures the
              core's own reads in the stream; the frozen model, weights.matched_filter(profile, e0); the e1 filter,
              weights.matched_filter(profile, e1); and the curve, the learner's sets made at u_7 .. u_14 (g = 0 .. 7,
              epochs 8 .. 15), each a REPLAY of H as E2's snapshots are, in software only
  the checks  E2's, by E2's functions (test_e2l_drift: entry_of, pair_counts, result, held_blocks, drift_counts,
              drift_reasons, check_injection_set, schedule_for, facts) and E1's under them
  the verdict PASS when the part is the stated experiment; no record carries a flag; the training stretch's records
              are the statistics' filter of its frames under each set from its commit; the probe's 64 windows have full
              rank and solve to the named set; the named model's reads equal the statistics' filter; the core equals
              each replay on its first 256 test trials; every entry is INSIDE its own D8 figure; the frozen model is
              OUTSIDE the e1 filter's; and the named model's gain over the frozen model is more than four of its
              standard errors above zero. INSIDE against the e1 filter's figure is reported, not required
  full run    m1 = 200,000, n = 100,000, seed 2026113000: 25,878,528 frames, 102,048 truth records
  short form  m1 = 8,000, n = 4,000, seed 2026113001: 1,302,528 frames, 6,048 truth records

THE RUN (`measure`): model.run.learning takes frames 0 .. H - 1, the training stretch, the 34 operations, the wait and
the probe; then the same learner's core takes H .. L - 1, through a second model.inject.inject call with the held-out
schedule moved to H, its frames the same source's from H on. No pulse crosses H. One `learning` call over the whole
stream would hold every record in a tuple, which a full run's 25.9 million do not fit; tests/test_e2f_script.py holds
the split equal to one call, every record, on a small plan under both profiles.

THE COMPARISON RULES of D0's section 8, held here as the gate `comparison-rules`:
  1 each form's injection set is committed with its hash in vectors/e2f/injection_sets.json; a run on any other set
    is refused before a frame is drawn
  2 every update is at or before E and takes windows of training records alone; every figure is read from records at
    or after H + 63, after the last commit and the probe. E1's functions, called with A = H, refuse any other
  3 a threshold belongs to one weight epoch; two models are compared only at each one's own threshold
  4 a false-alarm rate below ten expected crossings is labelled an extrapolation
  5 the reported model is the named one; a report of any other is refused

THE FULL RUN is the lead's, booked: an ESTIMATE of 8 to 13 minutes of one core (docs/model/e2f.md).

    python tests/test_e2f_drift.py --full --out e2f-part.json
    python tests/test_e2f_drift.py --judge e2f-part.json

WHAT THIS DOES NOT SHOW: anything about the fabric's clocks, or on the card; sensitivity at another overlap,
amplitude, noise level or profile; it is evidence about sensitivity, by D8's authority, in software, for the learner
the fabric holds. Its limits are docs/model/e2f.md's.
"""
import hashlib
import json
import math
import os
import sys
from array import array
from fractions import Fraction

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _path in (ROOT, HERE):              # run as a script: the tree, and E1's and E2's scripts beside this one
    if _path not in sys.path:
        sys.path.insert(0, _path)

from spec import constants as C  # noqa: E402
from model import inject, records, source, weights  # noqa: E402
from model import run as model_run  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from stats import theory, tolerance  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn import handover  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402
from hw.lrnc import windows as W  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402
import test_e2l_drift as E2  # noqa: E402

PROFILE, SIGMA, PFA, AMPLITUDE = E2.PROFILE, E2.SIGMA, E2.PFA, E2.AMPLITUDE
SPACING, FIRST, TAPS, STRIDE = E2.SPACING, E2.FIRST, E2.TAPS, E2.STRIDE
BLOCKS, CHANGE_BLOCK, BLOCK_TRIALS = E2.BLOCKS, E2.CHANGE_BLOCK, E2.BLOCK_TRIALS
RESET_BLOCKS = tuple(E2.resets())       # a reset with the update before blocks 4 and 12, as Resetting's
JUDGED = E2.JUDGED                      # the sets made after blocks 7 .. 15: g = 0 .. 8
CORE_CHECK = E2.CORE_CHECK
UPDATE_FRAMES, COUNT_BITS = C.LEARN_UPDATE_FRAMES, C.LEARN_COUNT_BITS
DELAY = 8192                            # a commit's index after its update's: the ruled D
GUARD = 1024                            # an operation's canonical placement after its window's lo: the ruled G
MODEL = "reset"                         # the one learner: E2's reset model's name, so that E2's functions read it
NAMED = {MODEL: 8}                      # rule 5: the reported model, named before the run
FULL_M_CAL, FULL_N, FULL_SEED = 200000, 100000, 2026113000
SHORT_M_CAL, SHORT_N, SHORT_SEED = 8000, 4000, 2026113001
GAIN_Z = E2.GAIN_Z
PRIME = (1 << 61) - 1                   # the probe's rank and solve are worked modulo this prime


# ------------------------------------------------------------ the experiment's parts

def make_plan(name, block_trials, m_cal, n, seed, delay=DELAY, guard=GUARD, update_frames=UPDATE_FRAMES):
    """Everything about a part that is known before a sample is drawn: E2's training stretch, one block for the last
    commit's wait and the probe, and the held-out stretch from A = H."""
    bf = SPACING * block_trials
    e = BLOCKS * bf
    h = e + bf
    b = h + STRIDE * m_cal
    updates = [bf * (t + 1) for t in range(BLOCKS)]
    return {"name": name, "block_trials": block_trials, "block_frames": bf, "change": CHANGE_BLOCK * bf,
            "training_end": e, "updates": updates, "commits": [u + delay for u in updates],
            "resets": [updates[k - 1] for k in RESET_BLOCKS], "delay": delay, "guard": guard,
            "update_frames": update_frames, "probe": [updates[-1] + delay, h], "A": h, "B": b, "m_cal": m_cal, "n": n,
            "m": m_cal + n, "length": b + SPACING * n, "seed": seed}


def plan(form):
    """`form` is "short" or "full"."""
    if form == "short":
        return make_plan("short", BLOCK_TRIALS, SHORT_M_CAL, SHORT_N, SHORT_SEED)
    if form == "full":
        return make_plan("full", BLOCK_TRIALS, FULL_M_CAL, FULL_N, FULL_SEED)
    raise ValueError("there is no form %r: a form is \"short\" or \"full\"" % (form,))


def schedule_for(p):
    """The part's injection set: E2's, e0 before the change and e1 from it on (`test_e2l_drift.schedule_for`)."""
    return E2.schedule_for(p)


# ------------------------------------------------------------ the script and its windows

def operations(p):
    """The operations in the host's order, each {"op", "arg"}: at each block's end an update, then a reset where one
    is named, then the commit `delay` frames later."""
    out = []
    for u, c in zip(p["updates"], p["commits"]):
        out.append({"op": "update", "arg": u})
        if u in p["resets"]:
            out.append({"op": "reset", "arg": u})
        out.append({"op": "commit", "arg": c})
    return out


def windows(p, ops=None):
    """Each operation's window [lo, hi] of next indexes, every operation taken (None where the host's order bounds it).

    The updates' and commits' are docs/host/lrn-c.md section 3's, by `hw.lrnc.windows.rule` handed the expected
    outcomes (every operation taken, every update made). The reset's, from parcel LRN-D's semantics as the lead ruled
    them: lo the previous reset's index + 1, where that reset is no longer named and not made (0 for the first); hi its
    own index. A reset is taken while an update runs and while a commit is scheduled, its clear is fixed by its index,
    and it refuses no other operation, so it changes no other window. `measure` holds the run to these outcomes."""
    ops = operations(p) if ops is None else ops
    model_ops = [o for o in ops if o["op"] != "reset"]
    made = [{"u": o["arg"], "finish": o["arg"] + p["update_frames"], "outcome": "made"} for o in model_ops
            if o["op"] == "update"]
    wins = iter(W.rule(model_ops, [None] * len(model_ops), made, p["length"], p["update_frames"]))
    out, last_reset = [], None
    for o in ops:
        if o["op"] == "reset":
            out.append((0 if last_reset is None else last_reset + 1, o["arg"]))
            last_reset = o["arg"]
        else:
            out.append(next(wins))
    return out


def afters(p, ops=None, wins=None):
    """Each operation's canonical placement, LRN-C's form: its window's lo + guard; the first operation at 0; a reset
    at the placement of the update before it."""
    ops = operations(p) if ops is None else ops
    wins = windows(p, ops) if wins is None else wins
    out = []
    for k, (o, (lo, _hi)) in enumerate(zip(ops, wins)):
        if k == 0:
            out.append(0)
        elif o["op"] == "reset":
            out.append(out[-1])
        else:
            out.append(lo + p["guard"])
    return out


def placed_script(ops, placed):
    """The script `model.run.learning` takes: operation k made at next index placed[k], in the host's order there."""
    script = {}
    for o, at in zip(ops, placed):
        script.setdefault(at, []).append((o["op"], o["arg"]))
    return script


def the_script(p):
    """The experiment's script: every operation at its canonical placement, which `hw.lrnc.windows.check_canonical`
    holds inside its window."""
    ops = operations(p)
    wins = windows(p, ops)
    placed = afters(p, ops, wins)
    W.check_canonical([dict(o, after=a) for o, a in zip(ops, placed)], wins, p["A"])
    return ops, wins, placed


# ------------------------------------------------------------ rule 1: the injection set

_committed = {}


def committed_sets():
    if not _committed:
        with open(os.path.join(ROOT, "vectors", "e2f", "injection_sets.json"), encoding="utf-8") as fh:
            _committed.update(json.load(fh)["sets"])
    return _committed


def check_injection_set(p, schedule, committed=None):
    """E2's check (`test_e2l_drift.check_injection_set`), against this experiment's committed sets."""
    return E2.check_injection_set(p, schedule, committed_sets() if committed is None else committed)


# ------------------------------------------------------------ the probe

def window_rows(frames, indexes, taps):
    """Each record's window as one row of ints: channel by channel, each oldest frame first, a frame before 0 a zero
    (conventions CV2 and CV4). `frames` is an (N, channels) integer array holding every frame from 0 to the last
    index. Under the matched-filter configuration a record's score is exactly its row times the set's coefficients."""
    x = np.asarray(frames, dtype=np.int64)
    if x.ndim == 1:
        x = x.reshape(-1, 1)
    padded = np.concatenate([np.zeros((taps - 1, x.shape[1]), dtype=np.int64), x])
    out = np.empty((len(indexes), taps * x.shape[1]), dtype=np.int64)
    for i, n in enumerate(indexes):
        out[i] = padded[n:n + taps].T.reshape(-1)
    return out


def rank_and_solution(rows, scores, prime=PRIME):
    """(rank, solution) of rows . c = scores, worked modulo `prime` by Gauss-Jordan elimination, a row at a time until
    the rank is full. A rank full modulo a prime is full over the rationals. The solution, None unless the rank is
    full, is each value's symmetric residue: the integer set, if one in -prime/2 .. prime/2 gives the scores."""
    k = len(rows[0]) if len(rows) else 0
    pivots = {}
    for row, s in zip(rows, scores):
        v = [int(x) % prime for x in row]
        b = int(s) % prime
        for col, (pv, pb) in pivots.items():
            f = v[col]
            if f:
                v = [(x - f * y) % prime for x, y in zip(v, pv)]
                b = (b - f * pb) % prime
        col = next((j for j in range(k) if v[j]), None)
        if col is None:
            continue
        inv = pow(v[col], prime - 2, prime)
        v = [x * inv % prime for x in v]
        b = b * inv % prime
        for other, (pv, pb) in list(pivots.items()):
            f = pv[col]
            if f:
                pivots[other] = ([(x - f * y) % prime for x, y in zip(pv, v)], (pb - f * b) % prime)
        pivots[col] = (v, b)
        if len(pivots) == k:
            break
    if len(pivots) < k or k == 0:
        return len(pivots), None
    return k, [pivots[j][1] if pivots[j][1] <= prime // 2 else pivots[j][1] - prime for j in range(k)]


def holds_in_integers(rows, coefficients, scores):
    """Every row times the coefficients is its score, worked in Python's integers, which do not wrap."""
    return all(sum(a * b for a, b in zip(row, coefficients)) == int(s) for row, s in zip(rows, scores))


def probe(frames, score_records, taps, channels=1):
    """What a stretch of score records under one set says of that set, which cannot be read (the plan's L6, L18).

    Under the matched-filter configuration (one filter on every channel, the rectifier passing, a pool of 1, no shift,
    a head weight of 1) a score is exactly its window's row times the coefficients. So records whose windows have full
    rank, taps x channels, fix the set: two sets that give the same scores there are one set. This works the rank of
    the records' windows, solves for the set from the scores, and checks the solution on every record.

    THE CHECK (restated after the verifier VE2F, 2026-11-30). "exact" holds when both of these hold, the first checked
    first:
      - every coefficient is in the definition's range, COEFF_MIN .. COEFF_MAX: a set outside it is no set a blob can
        carry, and so none the fabric can hold;
      - every record's score is its row times the coefficients, worked in Python's integers (`holds_in_integers`).
    The solve's symmetric residues reach about 2^60, and a row times them worked in int64, as this check first was, can
    pass 2^63 and wrap: a solution far outside the range could then match garbled scores by wrapping alone. Inside the
    range no product can wrap (64 taps of 2^15 times 2^17 is 2^38; 192 coefficients of 2^23 times 2^17 is under 2^48),
    so while the range is checked first the integers' product is the plain statement of "exact", not a second guard:
    `holds_in_integers` is held on its own by a test whose int64 product wraps.

    `frames`: an (N, channels) integer array of every frame from 0 to the last record's index; `score_records`: dicts
    with `index` and `score`, consecutive or not. Returns {"records", "rank", "coefficients" (one row a channel, or
    None), "exact"}. For parcel E2C's judge: the model's frames and the card's own records."""
    indexes = [r["index"] for r in score_records]
    scores = [int(r["score"]) for r in score_records]
    rows = window_rows(frames, indexes, taps)
    rank, solution = rank_and_solution(rows.tolist(), scores)
    if solution is None:
        return {"records": len(indexes), "rank": rank, "coefficients": None, "exact": False}
    in_range = all(C.COEFF_MIN <= v <= C.COEFF_MAX for v in solution)
    exact = in_range and holds_in_integers(rows.tolist(), solution, scores)
    return {"records": len(indexes), "rank": rank, "coefficients": [solution[c * taps:(c + 1) * taps] for c in range(channels)],
            "exact": exact}


# ------------------------------------------------------------ one run

def split_run(profile, p, schedule, blob, script, update_frames, kept, on_held):
    """`model.run.learning` over frames 0 .. H - 1, then the same learner's core over H .. L - 1.

    The noise is one `model.source.Noise` of the part's seed and length; `kept(frame)` sees each noise frame as it is
    drawn. The held-out schedule goes to a second `model.inject.inject` call, its indexes moved to H; a record whose
    pulse would cross H is refused there by the injector's own name. `on_held(frame, record)` sees each held-out frame
    and its record. Returns the records before H, the outcomes, the learner and the truth at stream indexes."""
    h, length = p["A"], p["length"]
    noise = iter(source.Noise(profile, p["seed"], SIGMA[0], SIGMA[1], length))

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


def measure(p, schedule=None, committed=None, ops=None, placed=None, update_frames=None, progress=None):
    """Run one part through the model: the noise, the injector, the learner with its script, then the core alone on H.

    `schedule`, `committed`, `ops`, `placed` and `update_frames` are for the controls; the experiment passes none."""
    schedule = schedule_for(p) if schedule is None else schedule
    digest = check_injection_set(p, schedule, committed)          # rule 1: before a frame is drawn
    if ops is None:
        ops, _wins, canonical = the_script(p)
        placed = canonical if placed is None else placed
    script = placed_script(ops, placed)
    a, length = p["A"], p["length"]
    noise_kept, held, reads = array("h"), array("h"), []
    state = {"flags": 0, "epochs": set(), "seen": 0}

    def kept(frame):
        noise_kept.append(frame[0])
        state["seen"] += 1
        if progress and state["seen"] % progress == 0:
            print("  %d of %d frames" % (state["seen"], length), flush=True)

    def on_held(frame, out):
        held.append(frame[0])
        state["flags"] |= out["flags"]
        if (out["index"] - a) % STRIDE == STRIDE - 1:
            reads.append(out)
            state["epochs"].add(out["epoch"])

    run = split_run(PROFILE, p, schedule, E2.facts()["frozen_blob"], script,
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
            "injection_sha256": digest, "ops": ops, "placed": list(placed)}


# ------------------------------------------------------------ what the run did, against the plan

def run_facts(p, got):
    """What the run's script, learner and records did, as the part records it."""
    learner = got["learner"]
    starts = {}
    for r in got["records"]:
        starts.setdefault(r["epoch"], r["index"])
    return {"outcomes": [[i, op, arg, name] for i, op, arg, name in got["outcomes"]],
            "updates": [[u["u"], u["counts"][0], u["counts"][1], u["outcome"]] for u in learner.updates],
            "resets_made": [[x["r"], x["made"]] for x in learner.resets],
            "epoch_starts": [starts.get(e) for e in range(1, BLOCKS + 1)],
            "last_window_judged_at": max([n for n, _j, _label, outcome in learner.log if outcome == "taken"] or [None]),
            "held_out_epochs": got["held_out_epochs"]}


def run_reasons(p, facts):
    """Why a run's script, learner and epochs are not the plan's: a list, empty when they are."""
    ops, _wins, placed = the_script(p)
    want = {"outcomes": [[at, o["op"], o["arg"], None] for o, at in zip(ops, placed)],
            "updates": [[u, p["block_trials"] * len(E2.held_blocks(MODEL, t)), p["block_trials"] * len(E2.held_blocks(MODEL, t)),
                         "made"] for t, u in enumerate(p["updates"])],
            "resets_made": [[r, r + 1] for r in p["resets"]],
            "epoch_starts": list(p["commits"]),
            "last_window_judged_at": p["training_end"],
            "held_out_epochs": [BLOCKS]}
    return ["the run: %s is %r, the plan's is %r" % (k, facts.get(k, "missing"), v)
            for k, v in want.items() if facts.get(k, "missing") != v]


def epoch_sets(p, got):
    """Each epoch's coefficients in the training stretch: the frozen blob's, then each update's set in order."""
    return [list(E2.facts()["frozen_coeffs"])] + [list(handover.coefficients(u["blob"])[0]) for u in got["learner"].updates]


def training_replay(p, got):
    """How many of the records 0 .. H - 1 are not the statistics' exact filter of the training frames under their
    epoch's set, each epoch from the commit that began it, with every flag 0: 0 when the stretch is as stated."""
    recs, x = got["records"], got["train"].astype(np.int64)
    sets = epoch_sets(p, got)
    bounds = [0] + list(p["commits"]) + [p["A"]]
    differ = 0
    for e, coeffs in enumerate(sets):
        lo, hi = bounds[e], bounds[e + 1]
        low = max(0, lo - (TAPS - 1))
        assert stat_matched.scores_are_exact(PROFILE, coeffs)
        want = stat_matched.matched_scores(x[low:hi].reshape(-1, 1), PROFILE, coeffs)[lo - low:].astype(np.int64)
        for k, r in enumerate(recs[lo:hi]):
            differ += (r["index"], r["epoch"], r["flags"], r["score"]) != (lo + k, e, 0, int(want[k]))
    return differ + abs(len(recs) - p["A"])


def probe_of(p, got):
    """The probe: the first TAPS records under the final set, solved for the set and checked on all 8,192."""
    lo, hi = p["probe"]
    found = probe(got["train"], got["records"][lo:hi], TAPS)
    named = list(handover.coefficients(got["learner"].updates[-1]["blob"])[0])
    return {"records": found["records"], "rank": found["rank"], "exact": found["exact"],
            "equals_named": found["coefficients"] == [named]}


def epoch_ranks(p, got):
    """The rank of the first TAPS records' windows of each epoch's stretch in 0 .. H - 1: TAPS where the records fix
    that epoch's set, so that bit identity there shows every set the fabric makes, not only the last."""
    bounds = [0] + list(p["commits"])
    rows = window_rows(got["train"], [i for b in bounds for i in range(b, b + TAPS)], TAPS).tolist()
    return [rank_and_solution(rows[k * TAPS:(k + 1) * TAPS], [0] * TAPS)[0] for k in range(len(bounds))]


# ------------------------------------------------------------ the entries on H

def evaluate(p, got, extra=None):
    """One part's record: everything the judge reads, from the run."""
    f = E2.facts()
    frozen = E2.entry_of(p, got, "frozen", None, f["frozen_blob"], 0)
    e1f = E2.entry_of(p, got, "e1", None, f["e1_blob"], 0)
    frozen["pairs"], e1f["pairs"] = {}, {"frozen": E2.pair_counts(frozen, e1f)}
    curve = []
    for t in JUDGED:                # one set at a time: a full part's records are many
        u = got["learner"].updates[t]
        live = t == BLOCKS - 1
        e = E2.entry_of(p, got, MODEL, t - JUDGED[0], u["blob"], t + 1, got["reads"] if live else None)
        e.update(t=t, u=u["u"], counts=list(u["counts"]), held_blocks=E2.held_blocks(MODEL, t),
                 records=p["block_trials"] * len(E2.held_blocks(MODEL, t)))
        e["pairs"] = {"frozen": E2.pair_counts(frozen, e), "e1": E2.pair_counts(e1f, e)}
        del e["_entry"]
        curve.append(e)
    del frozen["_entry"], e1f["_entry"]
    stream = hashlib.sha256(got["train"].tobytes() + got["held"].tobytes()).hexdigest()
    part = {"name": p["name"], "seed": p["seed"], "profile": PROFILE, "sigma": list(SIGMA), "pfa": PFA,
            "amplitude": list(AMPLITUDE), "taps": TAPS, "spacing": SPACING, "block_trials": p["block_trials"],
            "change": p["change"], "training_end": p["training_end"], "A": p["A"], "B": p["B"], "length": p["length"],
            "n": p["n"], "m": p["m"], "delay": p["delay"], "guard": p["guard"], "update_frames": p["update_frames"],
            "count_bits": COUNT_BITS, "resets": list(p["resets"]), "probe_stretch": list(p["probe"]),
            "spec_sha256": C.SPEC_SHA256, "injection_sha256": got["injection_sha256"], "stream_sha256": stream,
            "flags": got["flags"], "training_replay_differ": training_replay(p, got), "probe": probe_of(p, got),
            "epoch_ranks": epoch_ranks(p, got), "drift": E2.drift_counts(p, got), "d_frozen": f["d_frozen"],
            "d1": f["d1"], "rate_floor": E1.rate_floor(p["m"]), "rate_label": E1.rate_label(PFA, p["m"]),
            "named": dict(NAMED), "peak_offsets": {"frozen on e1": E2.peak_offset(f["frozen_blob"], "e1"),
                                                   "e1 filter on e1": E2.peak_offset(f["e1_blob"], "e1")},
            "entries": [frozen, e1f] + curve}
    part.update(run_facts(p, got))
    part.update(extra or {})
    return part


# ------------------------------------------------------------ the result, and the verdict

def find(part, model, g=None):
    return E2.find(part, model, g)


def result(part):
    """E2's `result`, unchanged: each entry's own and best checks, its gain over the frozen model and its shortfall."""
    return E2.result(part)


def holds(part, r=None):
    """The verdict's conditions for one part: everything but 'the part is the stated experiment'."""
    r = result(part) if r is None else r
    ok = part["flags"] == 0 and part["training_replay_differ"] == 0
    ok = ok and part["probe"] == {"records": part["probe_stretch"][1] - part["probe_stretch"][0], "rank": TAPS,
                                  "exact": True, "equals_named": True}
    live = [e for e in part["entries"] if e["in_stream"]]
    ok = ok and len(live) == 1 and live[0]["scores_identical_to_stats"] is True
    ok = ok and all(e["core_agrees"] for e in part["entries"])
    ok = ok and all(x["own"] is not None and x["own"]["inside"] for x in r.values())
    frozen = r.get(("frozen", None))
    ok = ok and frozen is not None and frozen["best"] is not None and not frozen["best"]["inside"]
    for model, g in NAMED.items():
        x = r.get((model, g))
        ok = ok and x is not None and x["gain"] is not None and x["gain"]["z_zero"] > GAIN_Z
    return bool(ok)


def report(part, model=MODEL, g=None):
    """The reported model's entry and result. Rule 5: only the model named before the run."""
    g = NAMED.get(model) if g is None else g
    if NAMED.get(model) != g or g is None:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "%s at g = %r was asked for; the model named before the run is %r"
                           % (model, g, NAMED))
    e = find(part, model, g)
    if e is None:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "the part has no single entry for %s at g = %d" % (model, g))
    return e, result(part)[(model, g)]


def not_as_stated(parts, parts_wanted=("full",)):
    """Why these parts are not the experiment this file states: a list of reasons, empty when they are.

    Each part is held to what `plan` and `facts` give for it now, and to itself, as E2's judge holds its parts: every
    entry's blob hash and deflection worked again from its coefficients, every set's blocks and counts against the
    plan's, every pair's counts adding up, the injection set's digest the committed one, the drift where the plan
    names it, and the run's operations, updates, resets and epochs the plan's. What it takes on trust: the counts
    themselves, as E1's and E2's judges do (docs/model/e2f.md)."""
    f = E2.facts()
    reasons = []
    if sorted(str(p.get("name")) for p in parts) != sorted(parts_wanted):
        reasons.append("the parts are %s, not exactly %s" % (sorted(str(p.get("name")) for p in parts), sorted(parts_wanted)))
    for part in parts:
        name = part.get("name")
        if name not in parts_wanted:
            continue
        p = plan(name)
        k = int(Fraction(PFA) * p["m"])
        for field, want in (("seed", p["seed"]), ("profile", PROFILE), ("sigma", list(SIGMA)), ("pfa", PFA),
                            ("amplitude", list(AMPLITUDE)), ("taps", TAPS), ("spacing", SPACING),
                            ("block_trials", p["block_trials"]), ("change", p["change"]),
                            ("training_end", p["training_end"]), ("A", p["A"]), ("B", p["B"]), ("length", p["length"]),
                            ("n", p["n"]), ("m", p["m"]), ("delay", p["delay"]), ("guard", p["guard"]),
                            ("update_frames", p["update_frames"]), ("count_bits", COUNT_BITS), ("resets", p["resets"]),
                            ("probe_stretch", p["probe"]), ("spec_sha256", C.SPEC_SHA256),
                            ("injection_sha256", committed_sets()[name]["sha256"]), ("named", NAMED),
                            ("rate_label", E1.rate_label(part.get("pfa", PFA), p["m"]))):
            if part.get(field, "missing") != want:
                reasons.append("part %s: %s is %r, the experiment's is %r" % (name, field, part.get(field, "missing"), want))
        if part.get("rate_label") == "COUNTED" and part.get("pfa", PFA) * p["m"] < E1.FLOOR_CROSSINGS:
            reasons.append("part %s: a false-alarm probability of %r is below the floor of %d crossings in %d scores, and "
                           "is called counted" % (name, part.get("pfa"), E1.FLOOR_CROSSINGS, p["m"]))
        for d, want in (("d_frozen", f["d_frozen"]), ("d1", f["d1"])):
            if abs(part.get(d, 0.0) - want) > 1e-12:
                reasons.append("part %s: %s is %r, the experiment's is %r" % (name, d, part.get(d), want))
        reasons += ["part %s: %s" % (name, x) for x in run_reasons(p, part) + E2.drift_reasons(p, part.get("drift", {}))]
        if part.get("epoch_ranks") != [TAPS] * (BLOCKS + 1):
            reasons.append("part %s: the epochs' first windows have ranks %r, not all %d" % (name, part.get("epoch_ranks"), TAPS))
        wanted = [("frozen", None, 0), ("e1", None, 0)] + [(MODEL, t - JUDGED[0], t + 1) for t in JUDGED]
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
                blob = weights.pack(PROFILE, [{0: tuple(coeffs)}], (1,), C.RECTIFIERS["pass"], 1, 0)
                sha, d = weights.unpack(blob)["sha256"], theory.deflection(coeffs, f["injected"]["e1"], f["sigma"])
            except (Refusal, StatRefusal, TypeError):
                sha, d = None, None
            if sha is None or len(coeffs) != TAPS or e.get("blob_sha256") != sha:
                reasons.append("%s: its blob hash is not the hash of the coefficients it carries" % label)
            if d is None or abs(e.get("d_own", 0.0) - d) > 1e-12:
                reasons.append("%s: d_own is %r; its coefficients give %r" % (label, e.get("d_own"), d))
            if e["model"] == "frozen" and e.get("blob_sha256") != weights.unpack(f["frozen_blob"])["sha256"]:
                reasons.append("%s: it is not the frozen blob" % label)
            if e["model"] == "e1" and e.get("blob_sha256") != weights.unpack(f["e1_blob"])["sha256"]:
                reasons.append("%s: it is not the e1 filter's blob" % label)
            if e["model"] == MODEL:
                t = e["g"] + JUDGED[0]
                blocks = E2.held_blocks(MODEL, t)
                if (e.get("t"), e.get("u"), e.get("held_blocks"), e.get("records"), e.get("counts")) != \
                        (t, p["updates"][t], blocks, p["block_trials"] * len(blocks), [p["block_trials"] * len(blocks)] * 2):
                    reasons.append("%s: made at %r from blocks %r (%r records, counts %r); the plan's are %d, %r" % (
                        label, e.get("u"), e.get("held_blocks"), e.get("records"), e.get("counts"), p["updates"][t], blocks))
            for ref, counts in sorted(e.get("pairs", {}).items()):
                other = find(part, ref)
                c = [counts.get(x) for x in ("ref_only", "other_only", "noise_ref_only", "noise_other_only", "noise_both")]
                if counts.get("refused") is not None or other is None or not all(type(v) is int and v >= 0 for v in c) \
                        or e["found"] != other["found"] - c[0] + c[1] or c[2] != c[3] or c[2] + c[4] != k:
                    reasons.append("%s: against %s, its counts are not an equal-rate comparison that adds up: %r"
                                   % (label, ref, counts))
        if part.get("peak_offsets") != {"frozen on e1": TAPS - 1, "e1 filter on e1": TAPS - 1}:
            reasons.append("part %s: peaks %r, not at the truth index + 63" % (name, part.get("peak_offsets")))
    return reasons


def judge_parts(paths, parts_wanted=("full",)):
    parts = []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            parts.append(json.load(fh))
    reasons = not_as_stated(parts, parts_wanted)
    ok = not reasons
    f = E2.facts()
    print("E2F in software, the fabric's reset learner: profile %s, sigma %d/%d, Pfa %.2f, amplitude %d/%d; the frozen "
          "filter's d is %.4f on e1; the e1 filter's %.4f" % (PROFILE, SIGMA[0], SIGMA[1], PFA, AMPLITUDE[0],
                                                               AMPLITUDE[1], f["d_frozen"], f["d1"]))

    def said(v):
        return "REFUSED by the statistics" if v is None else "%.4f %+.2f se %s" % (v["expected"], v["z_score"],
                                                                                    "INSIDE" if v["inside"] else "OUTSIDE")

    def gained(v):
        return "not compared" if v is None else "%+.5f se %.5f (z %+.1f); predicted %+.5f (%+.2f se)" % (
            v["gain"], v["se"], v["z_zero"], v["predicted"], v["z_predicted"])
    for part in parts:
        wanted = [("frozen", None), ("e1", None)] + [(MODEL, g) for g in range(len(JUDGED))]
        if any(find(part, model, g) is None for model, g in wanted):
            ok = False
            print("  part %s: not every model and set has one entry; nothing of it is read" % part.get("name"))
            continue
        r = result(part)
        ok = ok and holds(part, r)
        print("  part %s, seed %d: %d held-out injections of e1 from %d, %d signal-free reads, k %d" % (
            part["name"], part["seed"], part["n"], part["A"], part["m"], find(part, "frozen")["k"]))
        for model, label in (("frozen", "the frozen model"), ("e1", "the e1 filter")):
            e, x = find(part, model), r[(model, None)]
            print("  %-16s found %d of %d (%.5f); against its own D8 %s; against the e1 filter's %s"
                  % (label, e["found"], part["n"], x["measured"], said(x["own"]), said(x["best"])))
        print("  the reset learner's sets, g = labelled windows after the change / 256:")
        for g in range(len(JUDGED)):
            e, x = find(part, MODEL, g), r[(MODEL, g)]
            print("    g %d (%4d windows) blocks %s, made at %d: found %d (%.5f), own %s; best %s; gain over frozen %s"
                  % (g, 256 * g, "%d-%d" % (e["held_blocks"][0], e["held_blocks"][-1]), e["u"], e["found"],
                     x["measured"], said(x["own"]), said(x["best"]), gained(x["gain"])))
        print("  the instrument: flags %s; the training stretch's records not the statistics' filter of its frames: %d; "
              "the probe %s; the named model's reads identical to the statistics': %s; the core equal to each replay on "
              "the first %d trials: %s; the drift as the frozen model sees it: %d e0 trials to index %s, %d e1 from %s; "
              "peaks %s; a rate of %.2f in %d reads is %s"
              % (part["flags"], part["training_replay_differ"], part["probe"],
                 [e["scores_identical_to_stats"] for e in part["entries"] if e["in_stream"]], CORE_CHECK,
                 "yes" if all(e["core_agrees"] for e in part["entries"]) else "NO", part["drift"]["frozen_sees_e0"],
                 part["drift"]["last_e0_index"], part["drift"]["frozen_sees_e1"], part["drift"]["first_e1_index"],
                 part["peak_offsets"], part["pfa"], part["m"], part["rate_label"]))
        try:
            e, x = report(part)
            print("  THE REPORTED MODEL, named before the run: the reset learner's set at g = %d, made at %d and committed "
                  "at %d: found %d of %d, %.5f; against the e1 filter's figure %s; gain over the frozen model %s"
                  % (e["g"], e["u"], part["epoch_starts"][-1], e["found"], part["n"], x["measured"], said(x["best"]),
                     gained(x["gain"])))
        except LearnRefusal as err:
            ok = False
            print("  THE REPORTED MODEL: refused, %s" % err)
    print("  the parts against the experiment as this file states it: %s" % ("as stated" if not reasons else "NOT AS STATED"))
    for reason in reasons:
        print("    " + reason)
    print("== E2F SOFTWARE VERDICT: %s" % ("PASS, the named model recovers events the frozen model misses" if ok else "FAIL"))
    return 0 if ok else 1


def full_part(out):
    p = plan("full")
    print("E2F full run: %d frames, seed %d, change at %d, the last commit at %d, held out from %d"
          % (p["length"], p["seed"], p["change"], p["commits"][-1], p["A"]), flush=True)
    part = evaluate(p, measure(p, progress=SPACING * 20000))
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(part, fh, indent=1)
        fh.write("\n")
    print("wrote %s" % out)
    return part


def main(argv):
    if "--judge" in argv:
        return judge_parts(argv[argv.index("--judge") + 1:])
    if "--full" in argv:
        full_part(argv[argv.index("--out") + 1] if "--out" in argv else "e2f-part.json")
        return 0
    print(__doc__)
    return 2


# ------------------------------------------------------------ the gate's short form

_short = {}


def short():
    if not _short:
        got = measure(plan("short"))
        _short.update(got=got, part=evaluate(plan("short"), got))
    return _short["got"], _short["part"]


def prediction(g):
    """The first-order prediction of the set at g from the pulses' integers (docs/model/e2l.md, P6): the weights over N
    records, a fraction f of them e1, are (1 - f) e0 + f e1 plus noise of variance 2 sigma^2 / N a tap; their
    deflection on e1 is <s, e1> / (sigma sqrt(|s|^2 + 2 T sigma^2 / N)). Returns (N, f, d, P_D)."""
    blocks = E2.held_blocks(MODEL, JUDGED[g])
    n = BLOCK_TRIALS * len(blocks)
    f = Fraction(sum(1 for b in blocks if b >= CHANGE_BLOCK), len(blocks))
    e0, e1 = C.PULSES["e0"], C.PULSES["e1"]
    s = [(1 - float(f)) * a + float(f) * b for a, b in zip(e0, e1)]
    sigma = SIGMA[0] / SIGMA[1]
    d = sum(a * b for a, b in zip(s, e1)) / (sigma * math.sqrt(sum(a * a for a in s) + 2 * TAPS * sigma * sigma / n))
    return n, f, d, theory.pd_matched(PFA, d)


PREDICTED = (0.1172, 0.2017, 0.2738, 0.3277, 0.3663, 0.4252, 0.4601, 0.4729, 0.4795)   # the ledger's, 10:55


def tree_seeds():
    """Every seed of a stream in the tree's Python: each literal 20261xxxxx, and E1's six parts (2026112500 + part)."""
    import re
    found = set(E1.FULL_SEED + k for k in range(len(E1.COUNTS)))
    for folder in ("tests", "hw", "host", "model", "learn", "stats", "tools"):
        for dirpath, _dirs, files in os.walk(os.path.join(ROOT, folder)):
            for name in files:
                if name.endswith(".py"):
                    with open(os.path.join(dirpath, name), encoding="utf-8") as fh:
                        found.update(int(x) for x in re.findall(r"\b20261\d{5}\b", fh.read()))
    return sorted(found)


def test_e2f_drift_the_setup_is_the_one_stated():
    for form, want in (("short", (790528, 1302528, 12000, 2026113001)), ("full", (13078528, 25878528, 300000, 2026113000))):
        p = plan(form)
        assert (p["B"], p["length"], p["m"], p["seed"]) == want, form
        assert (p["training_end"], p["change"], p["block_frames"], p["A"]) == (262144, 131072, 16384, 278528)
        assert p["updates"] == [16384 * (t + 1) for t in range(16)] and p["commits"] == [16384 * (t + 1) + 8192 for t in range(16)]
        assert p["resets"] == [65536, 196608] and p["probe"] == [270336, 278528] and p["A"] % 64 == 0
        assert len(schedule_for(p)) == 2048 + p["n"] and schedule_for(p)[-1]["index"] == p["length"] - TAPS
        assert max(r["index"] for r in schedule_for(p) if r["index"] < p["A"]) + TAPS == p["training_end"], \
            "no injection from the training's end to H: the wait and the probe are noise alone"
    assert RESET_BLOCKS == (4, 12) and (UPDATE_FRAMES, COUNT_BITS) == (256, 32) and (DELAY, GUARD) == (8192, 1024)
    assert (PROFILE, SIGMA, PFA, SPACING, FIRST, TAPS, STRIDE) == ("s16x1", (1477, 1), 0.01, 128, 64, 64, 64), "E2's own"
    assert [E2.held_blocks(MODEL, t) for t in (3, 7, 11, 12, 15)] == [[0, 1, 2, 3], [4, 5, 6, 7], list(range(4, 12)), [12],
                                                                      [12, 13, 14, 15]]
    # no two streams of the tree share a word of the generator's cycle: E2's own check, with every seed in the tree.
    # E2's bound of 2^57 held its nineteen seeds; with every seed the closest pairs are 2^54.15 apart (seeds 308
    # apart, 2026112692 and 2026113000 among them), and every stream is under 2^27 words, so the bound is 2^40.
    seeds = tree_seeds()
    assert FULL_SEED in seeds and SHORT_SEED in seeds and len(seeds) >= 40
    inverse = pow(source.GAMMA, -1, 1 << 64)
    apart = min(min((x - y) * inverse % (1 << 64), (y - x) * inverse % (1 << 64)) for x in seeds for y in seeds if x != y)
    print("E2F seeds: %d seeds in the tree, the closest two %d words apart" % (len(seeds), apart))
    assert apart > 1 << 40 and plan("full")["length"] < 1 << 25
    full_t = tolerance.tolerance(3001 / 300001, E2.facts()["d1"], 100000, 300000)
    assert 0.01257 < full_t["tolerance"] < 0.01259
    # the first-order prediction from the integers, as the ledger wrote it at 10:55, before any run
    for g, want in enumerate(PREDICTED):
        n, f, d, pd = prediction(g)
        assert round(pd, 4) == want, (g, pd)
    assert prediction(8)[:2] == (512, 1) and abs(prediction(8)[3] - theory.pd_matched(PFA, E2.facts()["d_frozen"]) - 0.3571) < 1e-4
    assert prediction(8)[3] < theory.pd_matched(PFA, E2.facts()["d1"]) - full_t["tolerance"], \
        "the named model is predicted OUTSIDE the e1 filter's figure in the full run"


# ------------------------------------------------------------ rule 1

def test_gate_comparison_rules__e2f_rule_1_every_injection_set_is_the_committed_one_by_two_implementations():
    sets = committed_sets()
    assert sorted(sets) == ["full", "short"]
    for form in ("short", "full"):
        p = plan(form)
        schedule = schedule_for(p)
        want = sets[form]
        assert (want["training_end"], want["A"], want["B"], want["length"], want["change_index"], want["calibration_scores"],
                want["test_trials"]) == (p["training_end"], p["A"], p["B"], p["length"], p["change"], p["m_cal"], p["n"])
        assert E1.independent_digest(schedule) == (want["sha256"], want["records"]) == records.digest("truth", schedule)
        assert (want["e0_records"], want["last_e0_index"], want["first_e1_index"]) == (1024, 131008, 131136)
        assert schedule[-1]["index"] == want["last_index"] and want["e1_records"] == want["records"] - 1024
        assert check_injection_set(p, schedule) == want["sha256"]
    assert sets["short"]["sha256"] == "c633eb8976c1e2dda8dd9042e18c65e0aa68eab4f4e100c69cdef2f33dee58bd", "the ledger's, 11:00"
    assert sets["full"]["sha256"] == "e75f3de8b7c33fbacde471b0e04f90d67d9f64d712a841216f6a635af35870d9", "the ledger's, 11:00"


def test_control_comparison_rules__e2f_rule_1_another_injection_set_is_refused_before_a_frame_is_drawn(monkeypatch):
    p = plan("short")
    good = schedule_for(p)
    early, late = p["change"] - SPACING + FIRST, p["change"] + FIRST
    others = {
        "E2's own short set, its test trials 16,384 frames earlier": E2.schedule_for(E2.plan("short")),
        "the drift one trial early": E2.moved(good, early, "e1"),
        "the drift one trial late": E2.moved(good, late, "e0"),
        "one amplitude changed": [dict(r, amplitude_num=2) if i == 3000 else r for i, r in enumerate(good)],
        "one index a sample later": [dict(r, index=r["index"] + 1) if i == 5 else r for i, r in enumerate(good)],
        "one injection dropped": good[:-1],
        "one injection added": good + [dict(good[-1], index=good[-1]["index"] + SPACING)],
        "the other form's set": schedule_for(plan("full")),
        "no injection at all": [],
    }

    class NoFrame:
        def __init__(self, *args):
            raise AssertionError("a frame source was made: the run was not refused before a frame was drawn")

    monkeypatch.setattr(source, "Noise", NoFrame)
    for what, schedule in others.items():
        with pytest.raises(LearnRefusal) as e:
            measure(p, schedule=schedule)
        print("CONTROL E2F rule 1, %s: refused, %s" % (what, str(e.value)[:140]))
        assert e.value.name == "INJECTION_SET", what
    assert len(others["the drift one trial early"]) == len(good), "the check is of the set, not of its count"
    assert len(others["E2's own short set, its test trials 16,384 frames earlier"]) == len(good)
    with pytest.raises(AssertionError, match="a frame source was made"):
        measure(p)
    with pytest.raises(LearnRefusal) as e:
        measure(make_plan("unknown", 4, 16, 8, 1, delay=384, guard=32))
    assert e.value.name == "INJECTION_SET"


# ------------------------------------------------------------ rule 2

def test_gate_comparison_rules__e2f_rule_2_every_figure_is_read_after_the_last_commit_and_the_probe():
    got, part = short()
    p = got["plan"]
    a, e = p["A"], p["training_end"]
    assert len(got["train"]) == a and len(got["held"]) == p["length"] - a and len(got["noise"]) == p["length"]
    learner = got["learner"]
    assert [u["u"] for u in learner.updates] == p["updates"] and p["updates"][-1] == e, "every update at or before E"
    assert max(n for n, _j, _label, outcome in learner.log if outcome == "taken") == e, "no window taken after E"
    assert all(j < e for _n, j, _label, _outcome in learner.log), "every window judged is a training record's"
    assert p["commits"][-1] < p["probe"][0] + 1 and p["probe"][1] == a, "the held-out stretch starts after the probe"
    indexes = [r["index"] for r in got["reads"]]
    assert min(indexes) == a + TAPS - 1 and len(indexes) == p["m_cal"] + 2 * p["n"]
    assert all(y - x == STRIDE for x, y in zip(indexes, indexes[1:])), "no two read windows share a frame"
    assert {r["epoch"] for r in got["reads"]} == {BLOCKS}, "every read under the final set"
    assert run_reasons(p, part) == []


def test_control_comparison_rules__e2f_rule_2_a_figure_from_before_the_held_out_stretch_is_refused():
    got, _part = short()
    p = got["plan"]
    a, e = p["A"], p["training_end"]
    free, at = E1.split(p, got["reads"])
    t = E1.threshold_record(free, a)
    lows = (a + TAPS - 2, a - 1, p["commits"][-1], e + TAPS - 1, e - 1)
    for low in lows:
        reached = dict(at[0], index=low)
        for call in (lambda: E1.hits([reached] + at[1:], t, a), lambda: E1.threshold_record([reached] + free[1:], a)):
            with pytest.raises(LearnRefusal) as err:
                call()
            assert err.value.name == "TRAINED_ON", low
    print("CONTROL E2F rule 2: records at %d (H + 62), %d (H - 1), %d (the last commit, the probe's first), %d (E + 63, "
          "E2's first read) and %d (E - 1), each refused TRAINED_ON" % lows)
    # The new start is what is tested: at E2's A, the training's end, the probe's first record would have been read.
    assert len(E1.hits([dict(at[0], index=p["commits"][-1])], t, e)) == 1, "with A = E it is not refused"
    print("CONTROL E2F rule 2: the same record at %d handed to E1's hits with E2's A = %d is not refused: the start is H" % (
        p["commits"][-1], e))


# ------------------------------------------------------------ rule 3

def test_gate_comparison_rules__e2f_rule_3_each_model_its_own_threshold_at_the_same_false_alarm_rate():
    _got, part = short()
    assert all((e["k"], e["above"], e["m"]) == (120, 120, 12000) for e in part["entries"])
    assert all(e["threshold_epoch"] == e["epoch"] for e in part["entries"])
    assert len({e["threshold"] for e in part["entries"]}) == len(part["entries"]), "each model its own threshold"
    assert all(c.get("refused") is None for e in part["entries"] for c in e["pairs"].values())
    assert part["rate_label"] == "COUNTED" and part["rate_floor"] == 10 / 12000
    print("E2F short form, rule 3: thresholds frozen %.0f, e1 filter %.0f, the named model's %.0f, each with 120 of 12,000 "
          "above" % (find(part, "frozen")["threshold"], find(part, "e1")["threshold"], find(part, MODEL, 8)["threshold"]))


def test_control_comparison_rules__e2f_rule_3_a_comparison_at_an_equal_threshold_is_refused():
    got, _part = short()
    p = got["plan"]
    a = p["A"]
    f = E2.facts()

    def model(name, coeffs, epoch):
        free, at = E1.split(p, E1.records_from(p, E1.stat_scores_at_reads(got["held"], coeffs), epoch))
        return dict(E1.entry(name, free, at, a), at=at)

    slope = tolerance.roc_slope(121 / 12001, f["d1"])
    frozen, e1f = model("frozen", f["frozen_coeffs"], 0), model("the e1 filter", f["e1_coeffs"], 0)
    half = model("the frozen filter's first half", f["frozen_coeffs"][:TAPS // 2] + [0] * (TAPS // 2), 0)
    named = model("the named model", list(handover.coefficients(got["learner"].updates[-1]["blob"])[0]), 0)
    shown = 0
    for mine, theirs in ((frozen, e1f), (e1f, frozen), (named, frozen), (frozen, named), (half, frozen), (frozen, half)):
        assert E1.compare_at_equal_rate(theirs, mine, slope, slope)["m"] == 12000, "each at its own threshold, compared"
        shared = dict(mine, threshold=dict(theirs["threshold"]), hits=E1.hits(mine["at"], theirs["threshold"], a))
        above = sum(1 for r in mine["free"] if r["score"] > theirs["threshold"]["threshold"])
        print("CONTROL E2F rule 3: %s counted at the threshold of %s: %d of 12,000 of its signal-free scores above it, "
              "where an equal rate is 120; it would have found %d of 4,000 there, and %d at its own"
              % (mine["name"], theirs["name"], above, int(shared["hits"].sum()), int(mine["hits"].sum())))
        if above == 120:
            assert "first half" not in mine["name"] + theirs["name"]
            print("CONTROL E2F rule 3: that pair's shared threshold happens to give the same rate: it shows nothing")
            continue
        for x, y in ((theirs, shared), (shared, theirs)):
            with pytest.raises(LearnRefusal) as e:
                E1.compare_at_equal_rate(x, y, slope, slope)
            assert e.value.name == "UNEQUAL_FALSE_ALARM_RATE"
        shown += 1
    assert shown >= 2
    assert sum(1 for r in half["free"] if r["score"] > frozen["threshold"]["threshold"]) < 60
    # a threshold of another epoch: the frozen model's (epoch 0) on the named model's own records (epoch 16)
    free, at = E1.split(p, got["reads"])
    with pytest.raises(LearnRefusal) as e:
        E1.hits(at, frozen["threshold"], a)
    assert e.value.name == "THRESHOLD_STALE" and {r["epoch"] for r in at} == {BLOCKS}
    with pytest.raises(LearnRefusal) as e:
        E1.threshold_record(free[:-1] + [dict(free[-1], epoch=BLOCKS - 1)], a)
    assert e.value.name == "THRESHOLD_MIXED"


# ------------------------------------------------------------ rule 5, and the judge

def test_gate_comparison_rules__e2f_rule_5_the_reported_model_is_the_named_one(tmp_path, capsys):
    _got, part = short()
    e, _r = report(part)
    assert (e["model"], e["g"], e["t"], e["u"], e["epoch"]) == (MODEL, 8, 15, 262144, 16) and e["in_stream"]
    assert part["named"] == NAMED == {"reset": 8}
    assert not_as_stated([part], ("short",)) == []
    path = tmp_path / "short.json"
    path.write_text(json.dumps(part), encoding="utf-8")
    code = judge_parts([str(path)], ("short",))
    out = capsys.readouterr().out
    assert code == 0 and "== E2F SOFTWARE VERDICT: PASS" in out and "NOT AS STATED" not in out
    assert "THE REPORTED MODEL, named before the run: the reset learner's set at g = 8, made at 262144 and committed at 270336" in out


def test_control_comparison_rules__e2f_rule_5_the_best_of_several_sets_is_refused():
    _got, part = short()
    r = result(part)
    best = max(range(len(JUDGED)), key=lambda g: r[(MODEL, g)]["measured"])
    asked = best if best != NAMED[MODEL] else NAMED[MODEL] - 1
    with pytest.raises(LearnRefusal) as e:
        report(part, MODEL, asked)
    print("CONTROL E2F rule 5: the best set is g = %d (%.4f; the named g = 8, %.4f); g = %d asked for: %s"
          % (best, r[(MODEL, best)]["measured"], r[(MODEL, 8)]["measured"], asked, str(e.value)[:80]))
    assert e.value.name == "NOT_THE_NAMED_MODEL"
    for model, g in ((MODEL, 0), (MODEL, 7), ("frozen", None), ("e1", None), (MODEL, "8"), ("adaptive", 8)):
        with pytest.raises(LearnRefusal) as e:
            report(part, model, g)
        assert e.value.name == "NOT_THE_NAMED_MODEL", (model, g)
    marked = json.loads(json.dumps(part))
    marked["named"] = {"reset": 7}
    assert any("named is" in x for x in not_as_stated([marked], ("short",)))


def test_control_comparison_rules__e2f_the_judge_fails_parts_that_are_not_the_stated_experiment(tmp_path, capsys):
    """Each change leaves every model's found count as it was: a judge that read only those would pass each."""
    _got, part = short()
    p = plan("short")

    def entry(ps, model, g=None):
        return find(ps, model, g)

    changes = {
        "another seed": lambda ps: ps.__setitem__("seed", FULL_SEED),
        "another injection set": lambda ps: ps.__setitem__("injection_sha256", committed_sets()["full"]["sha256"]),
        "another definition": lambda ps: ps.__setitem__("spec_sha256", "0" * 64),
        "an operation refused": lambda ps: ps["outcomes"][5].__setitem__(3, "SWAP_PENDING"),
        "an operation placed elsewhere": lambda ps: ps["outcomes"][1].__setitem__(0, ps["outcomes"][1][0] + 1),
        "a commit one index late": lambda ps: ps["epoch_starts"].__setitem__(0, ps["epoch_starts"][0] + 1),
        "a reset made a frame late": lambda ps: ps["resets_made"][0].__setitem__(1, ps["resets_made"][0][1] + 1),
        "a reset missing": lambda ps: ps["resets_made"].pop(),
        "an update after E": lambda ps: ps["updates"].append([p["B"] + 192, 513, 513, "made"]),
        "an update's counts": lambda ps: ps["updates"][4].__setitem__(1, 640),
        "a window taken after E": lambda ps: ps.__setitem__("last_window_judged_at", p["B"] + 128),
        "never committed over H": lambda ps: ps.__setitem__("held_out_epochs", [BLOCKS - 1]),
        "the drift a trial early": lambda ps: ps["drift"].update(e1_before_change=1),
        "an epoch's first windows not of full rank": lambda ps: ps["epoch_ranks"].__setitem__(3, TAPS - 1),
        "a set of other blocks": lambda ps: entry(ps, MODEL, 5).update(held_blocks=[11, 12]),
        "a set made at another index": lambda ps: entry(ps, MODEL, 3).update(u=entry(ps, MODEL, 3)["u"] + 1),
        "a set of other counts": lambda ps: entry(ps, MODEL, 6).update(counts=[384, 383]),
        "other coefficients": lambda ps: entry(ps, MODEL, 8).update(coefficients=list(reversed(entry(ps, MODEL, 8)["coefficients"]))),
        "another deflection": lambda ps: entry(ps, MODEL, 2).update(d_own=entry(ps, MODEL, 2)["d_own"] + 1e-6),
        "a tie at a threshold": lambda ps: entry(ps, MODEL, 1).update(above=119),
        "a threshold of another epoch": lambda ps: entry(ps, MODEL, 4).update(threshold_epoch=0),
        "counts that do not add up": lambda ps: entry(ps, MODEL, 6)["pairs"]["frozen"].update(other_only=1),
        "a comparison refused": lambda ps: entry(ps, MODEL, 0)["pairs"]["e1"].update(refused="UNEQUAL_FALSE_ALARM_RATE"),
        "an entry missing": lambda ps: ps["entries"].pop(),
        "the frozen model is another blob": lambda ps: entry(ps, "frozen").update(blob_sha256=entry(ps, "e1")["blob_sha256"],
                                                                                    coefficients=entry(ps, "e1")["coefficients"]),
        "a replay called the core's own": lambda ps: entry(ps, MODEL, 7).update(in_stream=True),
        "a rate below the floor called counted": lambda ps: ps.__setitem__("pfa", 5e-4),
        "another named model": lambda ps: ps.__setitem__("named", {"reset": 7}),
        "another delay": lambda ps: ps.__setitem__("delay", DELAY + 64),
        "another probe stretch": lambda ps: ps.__setitem__("probe_stretch", [p["probe"][0], p["probe"][1] - 64]),
    }
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        reasons = not_as_stated([ps], ("short",))
        assert reasons, what
        path = tmp_path / ("%d.json" % len(os.listdir(tmp_path)))
        path.write_text(json.dumps(ps), encoding="utf-8")
        code = judge_parts([str(path)], ("short",))
        out = capsys.readouterr().out
        assert code == 1 and "NOT AS STATED" in out and "== E2F SOFTWARE VERDICT: FAIL" in out, what
    print("CONTROL E2F the judge: %d changes to the short form's part, each NOT AS STATED and FAIL" % len(changes))

    # and each of the verdict's own conditions fails alone, the part otherwise as stated
    def flagged(ps):
        ps["flags"] = 2

    def training_replay_differs(ps):
        ps["training_replay_differ"] = 1

    def probe_not_exact(ps):
        ps["probe"]["exact"] = False

    def probe_another_set(ps):
        ps["probe"]["equals_named"] = False

    def probe_short_of_rank(ps):
        ps["probe"]["rank"] = TAPS - 1

    def not_identical(ps):
        entry(ps, MODEL, 8)["scores_identical_to_stats"] = False

    def core_differs(ps):
        entry(ps, MODEL, 3)["core_agrees"] = False

    def frozen_finds_what_the_e1_filter_finds(ps):     # fails the frozen model's own check and the drift's both
        fz = entry(ps, "frozen")
        extra = 2000 - fz["found"]
        fz["found"] += extra
        for e in ps["entries"]:
            if e["model"] != "frozen" and "frozen" in e["pairs"]:
                e["pairs"]["frozen"]["ref_only"] += extra

    def named_finds_what_frozen_finds(ps):             # fails its own check and the named gain both
        nm, fz = entry(ps, MODEL, 8), entry(ps, "frozen")
        drop = nm["found"] - fz["found"]
        nm["found"] = fz["found"]
        nm["pairs"]["frozen"]["other_only"] -= drop
        nm["pairs"]["e1"]["ref_only"] += drop

    conditions = (flagged, training_replay_differs, probe_not_exact, probe_another_set, probe_short_of_rank, not_identical,
                  core_differs, frozen_finds_what_the_e1_filter_finds, named_finds_what_frozen_finds)
    for change in conditions:
        ps = json.loads(json.dumps(part))
        change(ps)
        assert not_as_stated([ps], ("short",)) == [], change.__name__
        assert not holds(ps), change.__name__
    assert holds(part)
    print("CONTROL E2F the verdict: %d of its conditions each broken alone, the part otherwise as stated: each FAIL"
          % len(conditions))


def test_control_statistics__e2f_the_named_gain_is_in_the_verdict_on_its_own(monkeypatch):
    """The part as it is, and the verdict's one condition on the gain asked for more than the named gain has: only
    that condition changes, and the verdict fails."""
    _got, part = short()
    assert holds(part)
    z = result(part)[(MODEL, 8)]["gain"]["z_zero"]
    monkeypatch.setattr(sys.modules[__name__], "GAIN_Z", z + 0.01)
    print("CONTROL E2F the named gain: %.1f standard errors; asked for %.2f, the verdict fails" % (z, z + 0.01))
    assert not holds(part)


# ------------------------------------------------------------ the short form's result

def test_gate_statistics__e2f_the_short_form():
    got, part = short()
    p = got["plan"]
    assert not_as_stated([part], ("short",)) == []
    assert part["flags"] == 0 and part["held_out_epochs"] == [BLOCKS] and part["training_replay_differ"] == 0
    r = result(part)

    def said(v):
        return "%.4f %+.2f se %s" % (v["expected"], v["z_score"], "INSIDE" if v["inside"] else "OUTSIDE")
    print("E2F short form: seed %d, change at %d, the last commit at %d, held out from %d: %d injections of e1, %d "
          "signal-free reads" % (p["seed"], p["change"], p["commits"][-1], p["A"], p["n"], p["m"]))
    for model in ("frozen", "e1"):
        e, x = find(part, model), r[(model, None)]
        print("E2F short form: %s found %d of %d (%.4f); own %s; against the e1 filter's figure %s"
              % (model, e["found"], p["n"], x["measured"], said(x["own"]), said(x["best"])))
    for g in range(len(JUDGED)):
        e, x = find(part, MODEL, g), r[(MODEL, g)]
        gn = x["gain"]
        print("E2F short form: reset g %d (made at %d, blocks %d-%d, %d windows after the change): found %d (%.4f), "
              "first order %.4f; own %s; best %s; gain over frozen %+.4f, se %.4f, z %+.1f; its integers predict %+.4f"
              % (g, e["u"], e["held_blocks"][0], e["held_blocks"][-1], 256 * g, e["found"], x["measured"], PREDICTED[g],
                 said(x["own"]), said(x["best"]), gn["gain"], gn["se"], gn["z_zero"], gn["predicted"]))
    frozen_found = find(part, "frozen")["found"]
    for model, g in [(MODEL, g) for g in range(len(JUDGED))] + [("e1", None)]:
        gn = r[(model, g)]["gain"]
        assert gn["gain"] == (find(part, model, g)["found"] - frozen_found) / p["n"], "the gain is the two counts' difference"
        assert abs(gn["z_predicted"]) < 4.0, "each gain within four of its standard errors of what its integers predict"
    assert all(x["own"]["inside"] for x in r.values()), "the instrument counts every model as D8 says for its own integers"
    assert r[("e1", None)]["best"]["inside"] and not r[("frozen", None)]["best"]["inside"], "the drift is there, and seen"
    assert r[(MODEL, 8)]["gain"]["z_zero"] > GAIN_Z, "the named model recovers events the frozen model misses"
    assert 0.0627 < r[("e1", None)]["best"]["tolerance"] < 0.0629
    assert holds(part, r)


def test_gate_statistics__e2f_the_named_set_peaks_where_it_is_read():
    _got, part = short()
    assert part["peak_offsets"] == {"frozen on e1": TAPS - 1, "e1 filter on e1": TAPS - 1}
    named = weights.pack(PROFILE, [{0: tuple(find(part, MODEL, 8)["coefficients"])}], (1,), C.RECTIFIERS["pass"], 1, 0)
    assert E2.peak_offset(named, "e1") == TAPS - 1


def test_gate_comparison_rules__e2f_each_set_is_the_learner_on_its_named_blocks():
    """Each of the sixteen sets made again from the kept training frames: by a MeanDifference on exactly the plan's
    blocks, and by learn.adaptive.Resetting handed the blocks one at a time (parcel LRN-D's equality, on this stream).
    A reset a block late and a block early give other sets."""
    from learn import adaptive, trainer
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

    resetting = adaptive.Resetting(1, TAPS, E2.RESET_PERIOD, E2.RESET_PHASE)
    for t, u in enumerate(got["learner"].updates):
        resetting.add(x[t * bf:(t + 1) * bf], local)
        sha = weights.unpack(u["blob"])["sha256"]
        assert sha == blob_of(E2.held_blocks(MODEL, t)), t
        assert u["blob"] == handover.candidate_blob(PROFILE, resetting.weights()) and list(resetting.held()) == E2.held_blocks(MODEL, t)
    wrong = {"a reset a block late at g = 5": (blob_of(range(4, 13)), find(part, MODEL, 5)),
             "a reset a block early at g = 8": (blob_of(range(11, 16)), find(part, MODEL, 8)),
             "no second reset at g = 8": (blob_of(range(4, 16)), find(part, MODEL, 8))}
    for what, (sha, e) in wrong.items():
        print("CONTROL E2F sets, %s: blob %s..., the part's %s..." % (what, sha[:12], e["blob_sha256"][:12]))
        assert sha != e["blob_sha256"], what


def test_control_statistics__e2f_the_training_replay_sees_a_record_out_of_place():
    """The instrument on the training stretch: one record's score, one record's epoch, one flag, and each set applied
    from its update's index in place of its commit's, each counted."""
    got, _part = short()
    p = got["plan"]
    assert training_replay(p, got) == 0
    c7 = p["commits"][7]
    for what, field, value in (("a score", "score", got["records"][c7]["score"] + 1), ("an epoch", "epoch", 7),
                               ("a flag", "flags", 1)):
        changed = dict(got, records=list(got["records"]))
        changed["records"][c7] = dict(changed["records"][c7], **{field: value})
        print("CONTROL E2F the training replay, %s changed at %d: %d record(s) counted" % (what, c7, training_replay(p, changed)))
        assert training_replay(p, changed) == 1, what
    early = dict(p, commits=list(p["updates"]))
    n = training_replay(early, got)
    print("CONTROL E2F the training replay, each set taken from its update's index: %d records counted" % n)
    assert n == BLOCKS * p["delay"], "exactly the 16 stretches of 8,192 between each update and its commit"


def test_e2f_drift_a_part_survives_being_written_and_read(tmp_path, capsys):
    _got, part = short()
    back = json.loads(json.dumps(part))
    assert back == part and not_as_stated([back], ("short",)) == [] and holds(back)
    path = tmp_path / "short.json"
    path.write_text(json.dumps(part), encoding="utf-8")
    assert main(["--judge", str(path)]) == 1
    out = capsys.readouterr().out
    assert "the parts are ['short'], not exactly ['full']" in out and "== E2F SOFTWARE VERDICT: FAIL" in out
    assert main([]) == 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
