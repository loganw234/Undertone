"""Stage E1 cast for the fabric's learner (E1F), in software: the learner of the model, run as the fabric will run it,
starting blank and making its own set; the authority the card's records of E1 with the fabric's learner are held to.

Stage E1 in software (tests/test_lrn_a_e1.py, docs/model/lrn-a.md) is round 2's: the host's trainer makes the set from
the training stretch, and the hand-over commits it at A, the training's end. The fabric's learner (model/learner.py)
makes its set at an update the host names and commits it no earlier than F = 256 frames later, and the card's host
places each operation inside a window of next indexes. So the fabric's E1 is a new run, and this file is it.

THE EXPERIMENT, fixed before any run (the round's ledger, 2026-12-02: E1F's design of 08:09 with its corrections of
08:12, the lead's ruling of 08:13; the injection sets hashed after the seed check, before any run):

  profile     s16x1; noise sigma 1477/1; e0 at amplitude 1/1; 64 taps; a false-alarm probability of 0.01: E1's own
  a part      one stream under one seed, in five stretches:
                training   frames 0 .. E-1, E = 128 N: N trials, e0 every 128 frames from frame 64 (E1's); the core
                           runs the blank set, epoch 0
                the wait   E .. c-1, c = E + 8,192: no injection; records under the blank set, epoch 0
                the probe  c .. H-1, H = E + 16,384: no injection; 8,192 records under the named set, epoch 1
                held out   from H, which is A in the code: m1 calibration reads with no injection, then n test trials of
                           e0, laid out as E1's held-out stretch
  the learner model.learner.Learner, run by model.run.learning, from the blank blob at epoch 0; update_frames 256 and
              count_bits 32, the definition's. Its script, in the host's order, two operations:
                update(E)     placed at 0
                commit(c)     placed at its window's lo + 1,024, the window by docs/host/lrn-c.md section 3's rule
                              (`hw.lrnc.windows.rule`): [E + 256, c]
              In E1's layout it takes every training record's two windows, N a label, and skips none (START, BUSY and
              FULL 0): exactly the windows E1's trainer takes, so its set is the trainer's hand-over of them, word for
              word (docs/model/lrn-b.md, L2). The named set is held to the trainer's on the same frames.
  the models  the learner's set made at E from the N training records, committed at c, epoch 1: NAMED BEFORE THE
              RUN, its figures the core's own reads in the stream; and E0's matched filter on the same held-out
              frames, the baseline, at its own measured threshold. No curve: E1's six parts stand as E1's curve.
  the checks  E1's own, by E1's functions (test_lrn_a_e1: split, entry, threshold_record, hits, compare_at_equal_rate,
              stat_scores_at_reads, core_agrees, peak_offset, records_from, rate_label, result, holds)
  the verdict PASS when the part is the stated experiment; E1's verdict holds for it (flags 0, every read the
              statistics' own, the core equal to the baseline on its first 256 test trials, the named model INSIDE its
              own D8 figure, the baseline INSIDE, and the named model INSIDE E0's efficiency, check 3); the records
              before H are the blank set's to c and the named set's from c, as the statistics' filter of their
              frames; the probe's 64 windows have full rank and solve to the named set, exact on all 8,192; and the
              named set is E1's trainer's hand-over of the same windows
  full run    N = 16,384, m1 = 200,000, n = 100,000, seed 2026120200: 27,713,536 frames, 116,384 truth records
  short form  N = 1,024, m1 = 8,000, n = 4,000, seed 2026120201: 1,171,456 frames, 5,024 truth records

THE RUN (`measure`): E2F's split (tests/test_e2f_drift.split_run, imported): model.run.learning takes frames 0 .. H-1,
the training stretch, the two operations, the wait and the probe; then the same learner's core takes H .. L-1, through
a second model.inject.inject call with the held-out schedule moved to H, its frames the same source's. No pulse crosses
H. The records before H are kept as arrays, not as the tuple `learning` returns.

THE COMPARISON RULES of D0's section 8, held here as the gate `comparison-rules`:
  1 each form's injection set is committed with its hash in vectors/e1f/injection_sets.json; a run on any other set
    is refused before a frame is drawn
  2 the one update is at E and takes windows of training records alone; every figure is read from records at or after
    H + 63, after the commit and the probe. E1's functions, called with A = H, refuse any other
  3 a threshold belongs to one weight epoch; two models are compared only at each one's own threshold
  4 a false-alarm rate below ten expected crossings is labelled an extrapolation
  5 the reported model is the named one; a report of any other is refused

THE FULL RUN is the lead's, booked, once the round's definition is in r8: an ESTIMATE of 8 to 12 minutes of one core.

    python tests/test_e1f_learn.py --full --out e1f-part.json
    python tests/test_e1f_learn.py --judge e1f-part.json

WHAT THIS DOES NOT SHOW: anything about the fabric's clocks, or on the card; sensitivity at another count, amplitude,
noise level or profile. It is evidence about sensitivity, by D8's authority, in software, for the learner the fabric
holds. Its limits are docs/model/e1f.md's.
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
for _path in (ROOT, HERE):              # run as a script: the tree, and E1's and E2F's scripts beside this one
    if _path not in sys.path:
        sys.path.insert(0, _path)

from spec import constants as C  # noqa: E402
from model import inject, records, source, weights  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from stats import theory, tolerance  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn import handover, trainer  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402
from hw.lrnc import windows as W  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402
import test_e2f_drift as F  # noqa: E402

PROFILE, SIGMA, PFA, AMPLITUDE = E1.PROFILE, E1.SIGMA, E1.PFA, E1.AMPLITUDE
SPACING, FIRST, TAPS, STRIDE = E1.SPACING, E1.FIRST, E1.TAPS, E1.STRIDE
CORE_CHECK = E1.CORE_CHECK
BLANK_EPOCH, LEARNED_EPOCH = E1.BLANK_EPOCH, E1.LEARNED_EPOCH
UPDATE_FRAMES, COUNT_BITS = C.LEARN_UPDATE_FRAMES, C.LEARN_COUNT_BITS
DELAY = 8192                            # the commit's index after the update's: E2F's ruled D, ruled again (08:13)
GUARD = 1024                            # an operation's canonical placement after its window's lo: E2F's G
PROBE = 8192                            # the probe's records, from the commit to H
MODEL = "learner"                       # the named model's name in a part
FULL_TRAIN, FULL_M_CAL, FULL_N, FULL_SEED = 16384, 200000, 100000, 2026120200
SHORT_TRAIN, SHORT_M_CAL, SHORT_N, SHORT_SEED = 1024, 8000, 4000, 2026120201
FULL_LEARNER_READS = 96000              # the full form's calibration reads in the card's learner run (hw/e1f/e1f.py)
FORMS = ("short", "full")
# The first-order prediction, as the design wrote it at 08:09 before any run: (cosine, D8 at Pfa 0.01, short of E0's)
PREDICTED = {"short": (0.98865, 0.4897, 0.0105), "full": (0.99928, 0.4995, 0.0007)}


# ------------------------------------------------------------ the experiment's parts

def make_plan(name, trained_on, m_cal, n, seed, delay=DELAY, guard=GUARD, probe=PROBE, update_frames=UPDATE_FRAMES,
              learner_reads=None):
    """Everything about a part that is known before a sample is drawn. `learner_reads` is the card's cut only: the
    calibration reads its learner run holds (hw/e1f/e1f.py), m_cal / 2 unless given."""
    e = SPACING * trained_on
    c = e + delay
    h = c + probe
    b = h + STRIDE * m_cal
    return {"name": name, "trained_on": trained_on, "labelled_windows": 2 * trained_on, "training_end": e,
            "update": e, "commit": c, "probe": [c, h], "delay": delay, "guard": guard, "update_frames": update_frames,
            "A": h, "B": b, "m_cal": m_cal, "n": n, "m": m_cal + n, "length": b + SPACING * n, "seed": seed,
            "learner_reads": m_cal // 2 if learner_reads is None else learner_reads}


def plan(form):
    """`form` is "short" or "full"."""
    if form == "short":
        return make_plan("short", SHORT_TRAIN, SHORT_M_CAL, SHORT_N, SHORT_SEED)
    if form == "full":
        return make_plan("full", FULL_TRAIN, FULL_M_CAL, FULL_N, FULL_SEED, learner_reads=FULL_LEARNER_READS)
    raise ValueError("there is no form %r: a form is \"short\" or \"full\"" % (form,))


def card_bounds(p):
    """The card's cut of the held-out stretch, for a part cut in pieces (the full form; docs/model/e1f.md): first frames
    H, H + 64 x learner_reads, B and B + 128 x n / 2, on the grid of 64 from H. The card's learner run holds frames 0
    to the second bound, the later pieces are loaded with the named set, and the matched filter runs every piece."""
    return [p["A"], p["A"] + STRIDE * p["learner_reads"], p["B"], p["B"] + SPACING * (p["n"] // 2)]


def named_of(p):
    """Rule 5: the model named before the run, as a part records it."""
    return {"model": MODEL, "u": p["update"], "epoch": LEARNED_EPOCH, "trained_on": p["trained_on"]}


def schedule_for(p):
    """The part's injection set: E1's layout (`test_lrn_a_e1.schedule_for`), its test trials from this plan's B."""
    return E1.schedule_for(p)


def blank_blob(profile=PROFILE):
    """The start set: every coefficient zero (`learn.handover.blank_blob`), E1's own."""
    return handover.blank_blob(profile, TAPS)


# ------------------------------------------------------------ the script and its windows

def operations(p, u=None):
    """The operations in the host's order, each {"op", "arg"}: the update at E (or `u`), then the commit at c."""
    return [{"op": "update", "arg": p["update"] if u is None else u}, {"op": "commit", "arg": p["commit"]}]


def windows(p, ops=None):
    """Each operation's window [lo, hi] of next indexes, every operation taken and the update made: docs/host/lrn-c.md
    section 3's rule, by `hw.lrnc.windows.rule`. `measure` holds the run to these outcomes."""
    ops = operations(p) if ops is None else ops
    made = [{"u": o["arg"], "finish": o["arg"] + p["update_frames"], "outcome": "made"} for o in ops if o["op"] == "update"]
    return [tuple(w) for w in W.rule(ops, [None] * len(ops), made, p["length"], p["update_frames"])]


def afters(p, ops=None, wins=None):
    """Each operation's canonical placement: the first at 0, each other at its window's lo + guard."""
    ops = operations(p) if ops is None else ops
    wins = windows(p, ops) if wins is None else wins
    return [0 if k == 0 else lo + p["guard"] for k, (lo, _hi) in enumerate(wins)]


def the_script(p, ops=None):
    """(operations, windows, canonical placements), each placement held inside its window
    (`hw.lrnc.windows.check_canonical`)."""
    ops = operations(p) if ops is None else ops
    wins = windows(p, ops)
    placed = afters(p, ops, wins)
    W.check_canonical([dict(o, after=a) for o, a in zip(ops, placed)], wins, p["A"])
    return ops, wins, placed


# ------------------------------------------------------------ rule 1: the injection set

_committed = {}


def committed_sets():
    if not _committed:
        with open(os.path.join(ROOT, "vectors", "e1f", "injection_sets.json"), encoding="utf-8") as fh:
            _committed.update(json.load(fh)["sets"])
    return _committed


def check_injection_set(p, schedule, committed=None):
    """E1's check (`test_lrn_a_e1.check_injection_set`), against this experiment's committed sets."""
    return E1.check_injection_set(p, schedule, committed_sets() if committed is None else committed)


def own_digest(p, schedule=None):
    """A committed-set table for a plan this file does not state (a small plan's, in the tests): its own schedule's."""
    schedule = schedule_for(p) if schedule is None else schedule
    return {p["name"]: dict(zip(("sha256", "records"), E1.independent_digest(schedule)))}


# ------------------------------------------------------------ one run

def head_of(recs):
    """The records before H as four arrays, index, epoch, flags and score: what the checks read of them."""
    n = len(recs)
    return dict((field, np.fromiter((r[field] for r in recs), dtype=np.int64, count=n))
                for field in ("index", "epoch", "flags", "score"))


def measure(p, schedule=None, committed=None, ops=None, placed=None, update_frames=None, progress=None):
    """Run one part through the model: the noise, the injector, the learner with its script over [0, H), then the
    core alone on H. `schedule`, `committed`, `ops`, `placed` and `update_frames` are for the controls; the experiment
    passes none."""
    schedule = schedule_for(p) if schedule is None else schedule
    digest = check_injection_set(p, schedule, committed)          # rule 1: before a frame is drawn
    if ops is None:
        ops, _wins, canonical = the_script(p)
        placed = canonical if placed is None else placed
    script = F.placed_script(ops, placed)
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

    run = F.split_run(PROFILE, p, schedule, blank_blob(), script,
                      p["update_frames"] if update_frames is None else update_frames, kept, on_held)
    truth = run["truth"]
    assert len(noise_kept) == length and len(held) == length - a and len(truth) == len(schedule)
    assert records.digest("truth", truth)[0] == digest, "the injector returned the schedule it was handed"
    head = head_of(run.pop("records"))
    state["flags"] |= int(np.bitwise_or.reduce(head["flags"])) if len(head["flags"]) else 0
    before = [r for r in schedule if r["index"] < a]
    stream, _truth = inject.inject(PROFILE, ((int(v),) for v in noise_kept[:a]), before, a)
    train = np.fromiter((frame[0] for frame in stream), dtype=np.int16, count=a)
    return {"plan": p, "head": head, "outcomes": run["outcomes"], "learner": run["learner"], "train": train,
            "held": np.frombuffer(held, dtype=np.int16), "noise": np.frombuffer(noise_kept, dtype=np.int16),
            "reads": reads, "truth": truth, "flags": state["flags"], "held_out_epochs": sorted(state["epochs"]),
            "injection_sha256": digest, "ops": ops, "placed": list(placed)}


# ------------------------------------------------------------ what the run did, against the plan

def named_blob(got):
    """The set the learner made at its last update, or None."""
    updates = got["learner"].updates
    return updates[-1]["blob"] if updates else None


def coefficients_of(blob):
    return list(handover.coefficients(blob)[0]) if blob is not None else [0] * TAPS


def run_facts(p, got):
    """What the run's script, learner and records did, as the part records it."""
    learner, head = got["learner"], got["head"]
    started = np.flatnonzero(head["epoch"] == LEARNED_EPOCH)
    counters = learner.counters()
    return {"outcomes": [[i, op, arg, name] for i, op, arg, name in got["outcomes"]],
            "updates": [[u["u"], u["counts"][0], u["counts"][1], u["outcome"]] for u in learner.updates],
            "epoch_starts": [int(started[0]) if len(started) else None],
            "last_window_judged_at": max([n for n, _j, _label, outcome in learner.log if outcome == "taken"] or [None]),
            "learner_counts": [counters["lrn_count0"], counters["lrn_count1"]],
            "skips": {"start": counters["lrn_skip_start"], "busy": counters["lrn_skip_busy"],
                      "full": counters["lrn_skip_full"]},
            "held_out_epochs": list(got["held_out_epochs"])}


def run_reasons(p, facts):
    """Why a run's script, learner and epochs are not the plan's: a list, empty when they are."""
    ops, _wins, placed = the_script(p)
    n = p["trained_on"]
    want = {"outcomes": [[at, o["op"], o["arg"], None] for o, at in zip(ops, placed)],
            "updates": [[p["update"], n, n, "made"]], "epoch_starts": [p["commit"]],
            "last_window_judged_at": p["training_end"], "learner_counts": [n, n],
            "skips": {"start": 0, "busy": 0, "full": 0}, "held_out_epochs": [LEARNED_EPOCH]}
    return ["the run: %s is %r, the plan's is %r" % (k, facts.get(k, "missing"), v)
            for k, v in want.items() if facts.get(k, "missing") != v]


def training_replay(p, got):
    """How many of the records 0 .. H - 1 are not the statistics' exact filter of the training frames under their
    epoch's set, each record carrying its own index and flags 0: the blank set's (every score 0, epoch 0) from 0 to
    c - 1, the named set's (epoch 1) from c. 0 when the stretch is as stated; a record missing or one too many is
    counted too."""
    head, x = got["head"], got["train"].astype(np.int64)
    sets = [[0] * TAPS, coefficients_of(named_blob(got))]
    bounds = [0, p["commit"], p["A"]]
    n = min(len(head["index"]), p["A"])
    differ = 0
    for e, coeffs in enumerate(sets):
        lo, hi = bounds[e], min(bounds[e + 1], n)
        if hi <= lo:
            continue
        if any(coeffs):
            low = max(0, lo - (TAPS - 1))
            assert stat_matched.scores_are_exact(PROFILE, coeffs)
            want = stat_matched.matched_scores(x[low:hi].reshape(-1, 1), PROFILE, coeffs)[lo - low:].astype(np.int64)
        else:
            want = np.zeros(hi - lo, dtype=np.int64)        # the blank set's filter: every product 0
        bad = ((head["index"][lo:hi] != np.arange(lo, hi)) | (head["epoch"][lo:hi] != e) | (head["flags"][lo:hi] != 0)
               | (head["score"][lo:hi] != want))
        differ += int(bad.sum())
    return differ + abs(len(head["index"]) - p["A"])


def probe_records(p, head):
    """The probe's records, c .. H - 1, each at its place, with the score it carries."""
    lo, hi = p["probe"]
    return [{"index": j, "score": int(head["score"][j])} for j in range(lo, min(hi, len(head["score"])))]


def probe_of(p, got):
    """The probe (`test_e2f_drift.probe`): the first TAPS records under the named set, solved for the set and checked
    on all 8,192, against the learner's named set."""
    found = F.probe(got["train"], probe_records(p, got["head"]), TAPS)
    return {"records": found["records"], "rank": found["rank"], "exact": found["exact"],
            "equals_named": found["coefficients"] == [coefficients_of(named_blob(got))]}


def epoch_ranks(p, got):
    """The rank of 64 records' windows of each epoch: the blank epoch's records 63 .. 126 (their windows wholly in the
    stream) and the named epoch's first 64, from c: TAPS where those records fix the epoch's set."""
    starts = [TAPS - 1, p["commit"]]
    rows = F.window_rows(got["train"], [i for s in starts for i in range(s, s + TAPS)], TAPS).tolist()
    return [F.rank_and_solution(rows[k * TAPS:(k + 1) * TAPS], [0] * TAPS)[0] for k in range(len(starts))]


def trainer_of(p, got):
    """E1's learner on the same windows: `learn.trainer.train` over the training frames 0 .. E - 1 and the training
    records, handed over by `learn.handover.candidate_blob`. (its blob's SHA-256, its counts)."""
    e = p["training_end"]
    x = got["train"][:e].astype(np.int64).reshape(-1, 1)
    labels = [r["index"] for r in got["truth"] if r["index"] + TAPS <= e]
    learner = trainer.train(x, labels, TAPS)
    return weights.unpack(handover.candidate_blob(PROFILE, learner.weights()))["sha256"], list(learner.counts)


# ------------------------------------------------------------ the part

def evaluate(p, got, matched_reads=None, blob=None):
    """One part's record: everything the judge reads, from the run. E1's fields, under E1's names, so that E1's own
    `result` and `holds` read it; and E1F's. `matched_reads` are the baseline's read records (the card's, in
    hw/e1f/e1f.py), else the statistics' exact filter of the held-out samples, as E1's. `blob` is for the controls:
    another set's figures on the same samples, its reads the statistics'."""
    f = E1.facts()
    a, n, m = p["A"], p["n"], p["m"]
    learned_blob = named_blob(got) if blob is None else blob
    coeffs = coefficients_of(learned_blob)
    stat_named = E1.stat_scores_at_reads(got["held"], coeffs)
    reads = got["reads"] if blob is None else E1.records_from(p, stat_named, LEARNED_EPOCH)
    free, at = E1.split(p, reads)
    named = E1.entry(MODEL, free, at, a)
    t = named["threshold"]
    identical = bool(stat_matched.scores_are_exact(PROFILE, coeffs)) and \
        [int(v) for v in stat_named.tolist()] == [r["score"] for r in reads]
    if matched_reads is None:
        assert stat_matched.scores_are_exact(PROFILE, f["coeffs"])
        matched_reads = E1.records_from(p, E1.stat_scores_at_reads(got["held"], f["coeffs"]), BLANK_EPOCH)
    base_free, base_at = E1.split(p, matched_reads)
    base = E1.entry("matched", base_free, base_at, a)
    base_scores = np.array([r["score"] for r in matched_reads], dtype=np.int64)
    d_learned = theory.deflection(coeffs, f["injected"], f["sigma"]) if any(coeffs) else None
    trainer_sha, trainer_counts = trainer_of(p, got)
    stream = hashlib.sha256(got["train"].tobytes() + got["held"].tobytes()).hexdigest()
    part = {"name": p["name"], "trained_on": p["trained_on"], "labelled_windows": p["labelled_windows"],
            "seed": p["seed"], "profile": PROFILE, "sigma": list(SIGMA), "pfa": PFA, "amplitude": list(AMPLITUDE),
            "taps": TAPS, "spacing": SPACING, "training_end": p["training_end"], "update": p["update"],
            "commit": p["commit"], "probe_stretch": list(p["probe"]), "delay": p["delay"], "guard": p["guard"],
            "update_frames": p["update_frames"], "count_bits": COUNT_BITS, "A": a, "B": p["B"], "length": p["length"],
            "n": n, "m": m, "k": t["k"], "above": t["above"], "threshold": t["threshold"], "threshold_epoch": t["epoch"],
            "rate_floor": E1.rate_floor(m), "rate_label": E1.rate_label(PFA, m), "coefficients": coeffs,
            "blob_sha256": weights.unpack(learned_blob)["sha256"] if learned_blob is not None else None,
            "d_learned": d_learned, "d_matched": f["d"], "found": int(named["hits"].sum()),
            "base_threshold": base["threshold"]["threshold"], "base_above": base["threshold"]["above"],
            "base_found": int(base["hits"].sum()),
            "base_found_known_threshold": int(sum(1 for r in base_at if r["score"] > f["threshold_known"])),
            "scores_identical_to_stats": bool(identical),
            "core_equals_baseline_on_first_trials": bool(E1.core_agrees(p, got["held"], f["blob"], base_scores)),
            "peak_offset": E1.peak_offset(learned_blob) if learned_blob is not None else None,
            "reported": True, "named": named_of(p), "spec_sha256": C.SPEC_SHA256,
            "injection_sha256": got["injection_sha256"], "stream_sha256": stream, "flags": got["flags"],
            "training_replay_differ": training_replay(p, got),
            "scores_not_zero_while_blank": int((got["head"]["score"][:p["commit"]] != 0).sum()),
            "probe": probe_of(p, got), "epoch_ranks": epoch_ranks(p, got), "trainer_sha256": trainer_sha,
            "trainer_counts": trainer_counts,
            "named_equals_trainer": learned_blob is not None and weights.unpack(learned_blob)["sha256"] == trainer_sha}
    try:
        slope_named = tolerance.roc_slope(t["pfa_effective"], d_learned if d_learned is not None else 0.0)
        pair = E1.compare_at_equal_rate(base, named, tolerance.roc_slope(t["pfa_effective"], f["d"]), slope_named)
        part.update(base_only=pair["a_only"], learned_only=pair["b_only"], noise_base_only=pair["noise_a_only"],
                    noise_learned_only=pair["noise_b_only"], noise_both=pair["noise_both"], comparison_refused=None)
    except LearnRefusal as e:           # ties at a threshold: the two are not at an equal rate, and are not compared
        part.update(base_only=None, learned_only=None, noise_base_only=None, noise_learned_only=None, noise_both=None,
                    comparison_refused=e.name)
    part.update(run_facts(p, got))
    return part


# ------------------------------------------------------------ the result, and the verdict

def result(part):
    """E1's `result`, unchanged: check 2 (its own D8), check 3 (E0's efficiency), the baseline, the paired cost."""
    return E1.result(part)


def holds(part, r=None):
    """The verdict's conditions for one part: everything but 'the part is the stated experiment'. E1's verdict, and the
    instrument on the records before H, the probe and the trainer's equality."""
    r = result(part) if r is None else r
    ok = E1.holds(part, r)
    ok = ok and part["training_replay_differ"] == 0
    ok = ok and part["probe"] == {"records": part["probe_stretch"][1] - part["probe_stretch"][0], "rank": TAPS,
                                  "exact": True, "equals_named": True}
    ok = ok and part["named_equals_trainer"] is True
    return bool(ok)


def report(part, model=MODEL, u=None, epoch=None):
    """The reported model's part and result. Rule 5: only the model named before the run, the learner's set made at
    the plan's E and committed as epoch 1; asking for any other is refused."""
    p = plan(part["name"]) if part.get("name") in FORMS else None
    want = named_of(p) if p is not None else part.get("named")
    u = want["u"] if u is None else u
    epoch = want["epoch"] if epoch is None else epoch
    if model != MODEL or type(u) is not int or u != want["u"] or type(epoch) is not int or epoch != want["epoch"]:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "%r made at %r, epoch %r, was asked for; the model named before the run "
                           "is %r" % (model, u, epoch, want))
    if part.get("named") != want:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "the part names %r; the model named before the run is %r"
                           % (part.get("named"), want))
    return part, result(part)


def not_as_stated(parts, parts_wanted=("full",)):
    """Why these parts are not the experiment this file states: a list of reasons, empty when they are.

    Each part is held to what `plan` and E1's `facts` give for it now, and to itself, as E1's judge holds its parts:
    its blob's hash and deflection worked again from the coefficients it carries, its counts adding up, its injection
    set's digest the committed one, and the run's operations, update, epoch start, last window and counts the plan's.
    What it takes on trust: the counts themselves, as E1's judge does (docs/model/e1f.md)."""
    f = E1.facts()
    reasons = []
    if sorted(str(p.get("name")) for p in parts) != sorted(parts_wanted):
        reasons.append("the parts are %s, not exactly %s" % (sorted(str(p.get("name")) for p in parts), sorted(parts_wanted)))
    for part in parts:
        name = part.get("name")
        if name not in parts_wanted or name not in FORMS:
            continue
        p = plan(name)
        k = int(Fraction(PFA) * p["m"])
        for field, want in (("seed", p["seed"]), ("profile", PROFILE), ("sigma", list(SIGMA)), ("pfa", PFA),
                            ("amplitude", list(AMPLITUDE)), ("taps", TAPS), ("spacing", SPACING),
                            ("trained_on", p["trained_on"]), ("labelled_windows", p["labelled_windows"]),
                            ("training_end", p["training_end"]), ("update", p["update"]), ("commit", p["commit"]),
                            ("probe_stretch", list(p["probe"])), ("delay", p["delay"]), ("guard", p["guard"]),
                            ("update_frames", p["update_frames"]), ("count_bits", COUNT_BITS), ("A", p["A"]),
                            ("B", p["B"]), ("length", p["length"]), ("n", p["n"]), ("m", p["m"]), ("k", k),
                            ("above", k), ("base_above", k), ("threshold_epoch", LEARNED_EPOCH),
                            ("comparison_refused", None), ("reported", True), ("named", named_of(p)),
                            ("scores_not_zero_while_blank", 0), ("epoch_ranks", [TAPS, TAPS]),
                            ("spec_sha256", C.SPEC_SHA256), ("injection_sha256", committed_sets()[name]["sha256"]),
                            ("rate_label", E1.rate_label(part.get("pfa", PFA), p["m"]))):
            if part.get(field, "missing") != want:
                reasons.append("part %s: %s is %r, the experiment's is %r" % (name, field, part.get(field, "missing"), want))
        if part.get("rate_label") == "COUNTED" and part.get("pfa", PFA) * p["m"] < E1.FLOOR_CROSSINGS:
            reasons.append("part %s: a false-alarm probability of %r is below the floor of %d crossings in %d scores, and "
                           "is called counted" % (name, part.get("pfa"), E1.FLOOR_CROSSINGS, p["m"]))
        if abs(part.get("d_matched", 0.0) - f["d"]) > 1e-12:
            reasons.append("part %s: d_matched is %r, the experiment's is %r" % (name, part.get("d_matched"), f["d"]))
        coeffs = part.get("coefficients")
        try:
            blob = weights.pack(PROFILE, [{0: tuple(coeffs)}], (1,), C.RECTIFIERS["pass"], 1, 0)
            sha, d = weights.unpack(blob)["sha256"], theory.deflection(coeffs, f["injected"], f["sigma"])
        except (Refusal, StatRefusal, TypeError):
            sha, d = None, None
        if sha is None or len(coeffs) != TAPS or part.get("blob_sha256") != sha:
            reasons.append("part %s: its blob hash is not the hash of the coefficients it carries" % name)
        if d is None or part.get("d_learned") is None or abs(part["d_learned"] - d) > 1e-12:
            reasons.append("part %s: d_learned is %r; its coefficients give %r" % (name, part.get("d_learned"), d))
        counts = [part.get(x) for x in ("found", "base_found", "base_only", "learned_only", "noise_base_only",
                                         "noise_learned_only", "noise_both")]
        if not all(type(c) is int and c >= 0 for c in counts) or counts[0] != counts[1] - counts[2] + counts[3] \
                or counts[4] != counts[5] or counts[4] + counts[6] != k:
            reasons.append("part %s: its counts do not add up: found %r, the matched filter %r, by the matched filter "
                           "only %r, by the learner's set only %r; signal-free crossings by one only %r and %r, by both %r"
                           % ((name,) + tuple(counts)))
        reasons += ["part %s: %s" % (name, x) for x in run_reasons(p, part)]
    return reasons


NEEDED = ("name", "n", "m", "k", "found", "d_learned", "base_found", "base_found_known_threshold", "flags",
          "scores_identical_to_stats", "core_equals_baseline_on_first_trials", "reported", "training_replay_differ",
          "probe", "probe_stretch", "named_equals_trainer", "seed", "trained_on", "labelled_windows")


def judge_parts(paths, parts_wanted=("full",)):
    parts = []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            parts.append(json.load(fh))
    reasons = not_as_stated(parts, parts_wanted)
    ok = not reasons
    f = E1.facts()
    print("E1F in software, E1 with the fabric's learner: profile %s, sigma %d/%d, Pfa %.2f, amplitude %d/%d; the "
          "matched filter's d is %.4f" % (PROFILE, SIGMA[0], SIGMA[1], PFA, AMPLITUDE[0], AMPLITUDE[1], f["d"]))

    def side(v):
        return "REFUSED by the statistics" if v is None else \
            "%.4f %+.2f se %s" % (v["expected"], v["z_score"], "INSIDE" if v["inside"] else "OUTSIDE")
    for part in parts:
        missing = [key for key in NEEDED if key not in part]
        if missing:
            ok = False
            print("  part %s: it has no %s; nothing of it is read" % (part.get("name"), ", ".join(missing)))
            continue
        r = result(part)
        ok = ok and holds(part, r)
        print("  part %s, seed %d: the learner's set made at %s from %d truth records (%d labelled windows), committed "
              "at %s; %d held-out injections from %s, %d signal-free reads, k %s"
              % (part["name"], part["seed"], part.get("update"), part["trained_on"], part["labelled_windows"],
                 part.get("commit"), part["n"], part.get("A"), part["m"], part["k"]))
        print("  the learner's set: found %d of %d (%.5f); its d %s; against its own D8 %s; against E0's D8 %s; "
              "tolerance %s" % (part["found"], part["n"], r["measured"],
                                "none" if part["d_learned"] is None else "%.4f" % part["d_learned"], side(r["own"]),
                                side(r["e0"]), "none" if r["e0"] is None else "%.5f" % r["e0"]["tolerance"]))
        print("  the baseline, E0's matched filter on the same held-out stream: measured threshold %d of %d, %s; D8's "
              "own threshold %d, %s" % (part["base_found"], part["n"], side(r["baseline"]),
                                        part["base_found_known_threshold"], side(r["baseline_known"])))
        pr = r["paired"]
        print("  the paired cost against the baseline, each at its own threshold (reported; not in the verdict): %s"
              % ("not compared: %s" % part.get("comparison_refused") if pr is None else
                 "%+.5f, se %.5f (pairs %.5f, thresholds %.5f); its coefficients predict %+.5f: %+.2f se"
                 % (pr["cost"], pr["se"], pr["se_pairs"], pr["se_thresholds"], pr["predicted"], pr["z_score"])))
        print("  the instrument: flags %s; records before H not the blank set's and then the named set's filter: %d; "
              "scores not 0 while blank: %s; the probe %s; the set E1's trainer's on the same windows: %s (counts %s); "
              "every read the statistics': %s; the core equal to the baseline on the first %d trials: %s; peak at truth "
              "+ %s; a rate of %.2f in %d reads is %s"
              % (part["flags"], part["training_replay_differ"], part.get("scores_not_zero_while_blank"), part["probe"],
                 "yes" if part["named_equals_trainer"] else "NO", part.get("trainer_counts"),
                 "yes" if part["scores_identical_to_stats"] else "NO", CORE_CHECK,
                 "yes" if part["core_equals_baseline_on_first_trials"] else "NO", part.get("peak_offset"),
                 part.get("pfa", PFA), part["m"], part.get("rate_label")))
        print("  the operations: %s; the learner's update %s; epoch 1 from %s; its last window taken at %s"
              % (part.get("outcomes"), part.get("updates"), part.get("epoch_starts"), part.get("last_window_judged_at")))
        try:
            _named, x = report(part)
            print("  THE REPORTED MODEL, named before the run: the learner's set made at %d from %d truth records, "
                  "committed at %d, epoch %d: %d of %d, efficiency %.5f; E0's figure %.5f; %s"
                  % (part["named"]["u"], part["trained_on"], part["commit"], part["named"]["epoch"], part["found"],
                     part["n"], x["measured"], x["e0"]["expected"] if x["e0"] else float("nan"),
                     "REFUSED by the statistics" if x["e0"] is None else "%+.2f se, tolerance %.5f, %s" % (
                         x["e0"]["z_score"], x["e0"]["tolerance"], "INSIDE" if x["e0"]["inside"] else "OUTSIDE")))
        except LearnRefusal as err:
            ok = False
            print("  THE REPORTED MODEL: refused, %s" % err)
    print("  beside it, E1's own named model, part 5 of E1's run under another seed (docs/studies/E1-software.md): "
          "49,492 of 100,000, 0.49492, -1.70 se; another draw, not a paired comparison")
    print("  the parts against the experiment as this file states it: %s" % ("as stated" if not reasons else "NOT AS STATED"))
    for reason in reasons:
        print("    " + reason)
    print("== E1F SOFTWARE VERDICT: %s" % ("PASS, the fabric's learner's named set is inside the tolerance of E0's "
                                           "efficiency" if ok else "FAIL"))
    return 0 if ok else 1


def full_part(out):
    p = plan("full")
    print("E1F full run: %d frames, seed %d, %d training records, the update at %d, the commit at %d, held out from %d"
          % (p["length"], p["seed"], p["trained_on"], p["update"], p["commit"], p["A"]), flush=True)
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
        full_part(argv[argv.index("--out") + 1] if "--out" in argv else "e1f-part.json")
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


def prediction(trained_on):
    """E1's first-order prediction (docs/model/lrn-a.md, L2), from e0's integers and sigma: the learner's set over N
    records is the injected samples plus the difference of two means of N noise windows, so cos^2 = d^2 / (d^2 + 2 T / N).
    Returns (cosine, D8 at it at Pfa 0.01, short of the matched filter's)."""
    d = E1.facts()["d"]
    cos = math.sqrt(d * d / (d * d + 2 * TAPS / trained_on))
    return cos, theory.pd_matched(PFA, d * cos), theory.pd_matched(PFA, d) - theory.pd_matched(PFA, d * cos)


def test_e1f_learn_the_setup_is_the_one_stated():
    want = {"short": (1024, 131072, 139264, 147456, 659456, 1171456, 5024, 12000, 2026120201),
            "full": (16384, 2097152, 2105344, 2113536, 14913536, 27713536, 116384, 300000, 2026120200)}
    for form in FORMS:
        p = plan(form)
        assert (p["trained_on"], p["training_end"], p["commit"], p["A"], p["B"], p["length"], len(schedule_for(p)),
                p["m"], p["seed"]) == want[form], form
        assert p["update"] == p["training_end"] and p["probe"] == [p["commit"], p["A"]] and p["A"] % SPACING == 0
        assert p["A"] - p["commit"] == PROBE and p["commit"] - p["update"] == DELAY
        sched = schedule_for(p)
        assert max(r["index"] for r in sched if r["index"] < p["A"]) + TAPS == p["training_end"], \
            "no injection from the training's end to H: the wait and the probe are noise alone"
        assert sched[-1]["index"] == p["length"] - TAPS
    # E1's own parts' lengths, and E1F's 16,384 frames more
    assert plan("short")["length"] == E1.plan("short")["length"] + 16384 == 1155072 + 16384
    assert plan("full")["length"] == E1.plan(E1.NAMED)["length"] + 16384 == 27697152 + 16384
    assert (DELAY, GUARD, PROBE, UPDATE_FRAMES, COUNT_BITS) == (8192, 1024, 8192, 256, 32)
    assert (PROFILE, SIGMA, PFA, SPACING, FIRST, TAPS, STRIDE) == ("s16x1", (1477, 1), 0.01, 128, 64, 64, 64), "E1's own"
    # the windows of the design's table, both forms
    for form, rows in (("short", [("update", 131072, 0, 0, 131072), ("commit", 139264, 132352, 131328, 139264)]),
                       ("full", [("update", 2097152, 0, 0, 2097152), ("commit", 2105344, 2098432, 2097408, 2105344)])):
        ops, wins, placed = the_script(plan(form))
        assert [(o["op"], o["arg"], at, lo, hi) for o, at, (lo, hi) in zip(ops, placed, wins)] == rows, form
        assert W.margins([dict(o, after=a) for o, a in zip(ops, placed)], wins)[1] == 6912
    # no two streams of the tree share a word of the generator's cycle: E2F's check, with every seed in the tree
    seeds = F.tree_seeds()
    assert FULL_SEED in seeds and SHORT_SEED in seeds
    inverse = pow(source.GAMMA, -1, 1 << 64)
    apart = min(min((x - y) * inverse % (1 << 64), (y - x) * inverse % (1 << 64)) for x in seeds for y in seeds if x != y)
    mine = min(min((x - y) * inverse % (1 << 64), (y - x) * inverse % (1 << 64))
               for x in (FULL_SEED, SHORT_SEED) for y in seeds if x != y)
    print("E1F seeds: %d seeds in the tree, the closest two %d words apart (2^%.2f); E1F's two at least %d (2^%.2f)"
          % (len(seeds), apart, math.log2(apart), mine, math.log2(mine)))
    assert apart > 1 << 40 and mine > 1 << 40 and plan("full")["length"] < 1 << 25
    # the tolerances, from the statistics' own function: E1's
    d = E1.facts()["d"]
    assert 0.0627 < tolerance.tolerance(121 / 12001, d, 4000, 12000)["tolerance"] < 0.0629
    assert 0.01257 < tolerance.tolerance(3001 / 300001, d, 100000, 300000)["tolerance"] < 0.01259
    # the first-order prediction, as the design wrote it at 08:09, before any run
    for form in FORMS:
        cos, pd, short_by = prediction(plan(form)["trained_on"])
        assert (round(cos, 5), round(pd, 4), round(short_by, 4)) == PREDICTED[form], (form, cos, pd, short_by)
    full_t = tolerance.tolerance(3001 / 300001, d, 100000, 300000)
    assert prediction(FULL_TRAIN)[2] < full_t["tolerance"], "the named model is predicted INSIDE E0's figure"


# ------------------------------------------------------------ rule 1

def test_gate_comparison_rules__e1f_rule_1_every_injection_set_is_the_committed_one_by_two_implementations():
    sets = committed_sets()
    assert sorted(sets) == ["full", "short"]
    for form in FORMS:
        p = plan(form)
        schedule = schedule_for(p)
        want = sets[form]
        assert (want["trained_on"], want["training_end"], want["A"], want["B"], want["length"], want["calibration_scores"],
                want["test_trials"]) == (p["trained_on"], p["training_end"], p["A"], p["B"], p["length"], p["m_cal"],
                                         p["n"])
        assert E1.independent_digest(schedule) == (want["sha256"], want["records"]) == records.digest("truth", schedule)
        assert schedule[-1]["index"] == want["last_index"] and want["records"] == p["trained_on"] + p["n"]
        assert check_injection_set(p, schedule) == want["sha256"]
    assert sets["short"]["sha256"] != sets["full"]["sha256"]


def test_control_comparison_rules__e1f_rule_1_another_injection_set_is_refused_before_a_frame_is_drawn(monkeypatch):
    p = plan("short")
    good = schedule_for(p)
    others = {
        "E1's own short set, its test trials 16,384 frames earlier": E1.schedule_for(E1.plan("short")),
        "one amplitude changed": [dict(r, amplitude_num=2) if i == 3000 else r for i, r in enumerate(good)],
        "one index a sample later": [dict(r, index=r["index"] + 1) if i == 5 else r for i, r in enumerate(good)],
        "one injection dropped": good[:-1],
        "one injection added": good + [dict(good[-1], index=good[-1]["index"] + SPACING)],
        "the other form's set": schedule_for(plan("full")),
        "the test trials a trial late": good[:p["trained_on"]] + [dict(r, index=r["index"] + SPACING)
                                                                 for r in good[p["trained_on"]:]],
        "no injection at all": [],
    }

    class NoFrame:
        def __init__(self, *args):
            raise AssertionError("a frame source was made: the run was not refused before a frame was drawn")

    monkeypatch.setattr(source, "Noise", NoFrame)
    for what, schedule in others.items():
        with pytest.raises(LearnRefusal) as e:
            measure(p, schedule=schedule)
        print("CONTROL E1F rule 1, %s: refused, %s" % (what, str(e.value)[:140]))
        assert e.value.name == "INJECTION_SET", what
    assert len(others["E1's own short set, its test trials 16,384 frames earlier"]) == len(good), \
        "the check is of the set, not of its count"
    with pytest.raises(AssertionError, match="a frame source was made"):
        measure(p)
    with pytest.raises(LearnRefusal) as e:
        measure(make_plan("unknown", 4, 16, 8, 1, delay=384, guard=32, probe=128))
    assert e.value.name == "INJECTION_SET"


# ------------------------------------------------------------ rule 2

def test_gate_comparison_rules__e1f_rule_2_every_figure_is_read_after_the_commit_and_the_probe():
    got, part = short()
    p = got["plan"]
    a, e = p["A"], p["training_end"]
    assert len(got["train"]) == a and len(got["held"]) == p["length"] - a and len(got["noise"]) == p["length"]
    learner = got["learner"]
    assert [u["u"] for u in learner.updates] == [e], "one update, at the training's end"
    assert max(n for n, _j, _label, outcome in learner.log if outcome == "taken") == e, "no window taken after E"
    assert all(j < e for _n, j, _label, _outcome in learner.log), "every window judged is a training record's"
    assert p["commit"] < p["A"] and p["probe"] == [p["commit"], a], "the held-out stretch starts after the probe"
    indexes = [r["index"] for r in got["reads"]]
    assert min(indexes) == a + TAPS - 1 and len(indexes) == p["m_cal"] + 2 * p["n"]
    assert all(y - x == STRIDE for x, y in zip(indexes, indexes[1:])), "no two read windows share a frame"
    assert {r["epoch"] for r in got["reads"]} == {LEARNED_EPOCH}, "every read under the named set"
    assert run_reasons(p, part) == []


def test_control_comparison_rules__e1f_rule_2_a_figure_from_before_the_held_out_stretch_is_refused():
    got, _part = short()
    p = got["plan"]
    a, e = p["A"], p["training_end"]
    free, at = E1.split(p, got["reads"])
    t = E1.threshold_record(free, a)
    lows = (a + TAPS - 2, a - 1, p["commit"], e + TAPS - 1, e - 1)
    for low in lows:
        reached = dict(at[0], index=low)
        for call in (lambda: E1.hits([reached] + at[1:], t, a), lambda: E1.threshold_record([reached] + free[1:], a)):
            with pytest.raises(LearnRefusal) as err:
                call()
            assert err.value.name == "TRAINED_ON", low
    print("CONTROL E1F rule 2: records at %d (H + 62), %d (H - 1), %d (the commit, the probe's first), %d (E + 63, E1's "
          "first read) and %d (E - 1), each refused TRAINED_ON" % lows)
    assert len(E1.hits([dict(at[0], index=p["commit"])], t, e)) == 1, "with A = E it is not refused"
    print("CONTROL E1F rule 2: the same record at %d handed to E1's hits with E1's A = %d is not refused: the start is H"
          % (p["commit"], e))


# ------------------------------------------------------------ rule 3

def test_gate_comparison_rules__e1f_rule_3_each_model_its_own_threshold_at_the_same_false_alarm_rate():
    _got, part = short()
    assert (part["k"], part["above"], part["base_above"], part["m"]) == (120, 120, 120, 12000)
    assert part["threshold"] != part["base_threshold"], "two models, two thresholds"
    assert part["threshold_epoch"] == LEARNED_EPOCH and part["comparison_refused"] is None
    assert part["noise_base_only"] == part["noise_learned_only"] and part["noise_base_only"] + part["noise_both"] == 120
    assert part["found"] == part["base_found"] - part["base_only"] + part["learned_only"]
    print("E1F short form, rule 3: thresholds %.0f (the learner's set) and %.0f (the matched filter), each with 120 of "
          "12,000 signal-free reads above; %d positions above for both" % (part["threshold"], part["base_threshold"],
                                                                          part["noise_both"]))


def test_control_comparison_rules__e1f_rule_3_a_comparison_at_an_equal_threshold_is_refused():
    got, _part = short()
    p = got["plan"]
    a = p["A"]
    f = E1.facts()

    def model(name, coeffs, epoch):
        free, at = E1.split(p, E1.records_from(p, E1.stat_scores_at_reads(got["held"], coeffs), epoch))
        return dict(E1.entry(name, free, at, a), at=at)

    slope = tolerance.roc_slope(121 / 12001, f["d"])
    matched = model("the matched filter", f["coeffs"], BLANK_EPOCH)
    half = model("the matched filter's first half", f["coeffs"][:TAPS // 2] + [0] * (TAPS // 2), BLANK_EPOCH)
    named = model("the named model", coefficients_of(named_blob(got)), BLANK_EPOCH)
    shown = 0
    for mine, theirs in ((half, matched), (matched, half), (named, matched), (matched, named)):
        assert E1.compare_at_equal_rate(theirs, mine, slope, slope)["m"] == 12000, "each at its own threshold, compared"
        shared = dict(mine, threshold=dict(theirs["threshold"]), hits=E1.hits(mine["at"], theirs["threshold"], a))
        above = sum(1 for r in mine["free"] if r["score"] > theirs["threshold"]["threshold"])
        print("CONTROL E1F rule 3: %s counted at the threshold of %s: %d of 12,000 of its signal-free reads above it, "
              "where an equal rate is 120; it would have found %d of 4,000 there, and %d at its own"
              % (mine["name"], theirs["name"], above, int(shared["hits"].sum()), int(mine["hits"].sum())))
        if above == 120:
            assert "first half" not in mine["name"] + theirs["name"]
            print("CONTROL E1F rule 3: that pair's shared threshold happens to give the same rate: it shows nothing")
            continue
        for x, y in ((theirs, shared), (shared, theirs)):
            with pytest.raises(LearnRefusal) as e:
                E1.compare_at_equal_rate(x, y, slope, slope)
            assert e.value.name == "UNEQUAL_FALSE_ALARM_RATE"
        shown += 1
    assert shown >= 2
    assert sum(1 for r in half["free"] if r["score"] > matched["threshold"]["threshold"]) < 60
    # a threshold of another epoch: the matched filter's (epoch 0) on the named model's own reads (epoch 1)
    free, at = E1.split(p, got["reads"])
    with pytest.raises(LearnRefusal) as e:
        E1.hits(at, matched["threshold"], a)
    assert e.value.name == "THRESHOLD_STALE" and {r["epoch"] for r in at} == {LEARNED_EPOCH}
    with pytest.raises(LearnRefusal) as e:
        E1.threshold_record(free[:-1] + [dict(free[-1], epoch=BLANK_EPOCH)], a)
    assert e.value.name == "THRESHOLD_MIXED"


# ------------------------------------------------------------ rule 4

def test_gate_comparison_rules__e1f_rule_4_the_rate_is_counted_in_both_forms():
    assert E1.rate_label(PFA, plan("short")["m"]) == E1.rate_label(PFA, plan("full")["m"]) == "COUNTED"
    assert PFA / E1.rate_floor(plan("short")["m"]) == pytest.approx(12.0)
    assert PFA / E1.rate_floor(plan("full")["m"]) == pytest.approx(300.0)
    _got, part = short()
    assert part["rate_label"] == "COUNTED" and part["rate_floor"] == 10 / 12000 and part["pfa"] == PFA


def test_control_comparison_rules__e1f_rule_4_a_rate_below_its_floor_called_counted_is_not_as_stated():
    _got, part = short()
    assert not_as_stated([part], ("short",)) == []
    low = json.loads(json.dumps(part))
    low["pfa"] = 5e-4                       # 6 expected crossings in 12,000 reads
    reasons = not_as_stated([low], ("short",))
    print("CONTROL E1F rule 4: %s" % [x for x in reasons if "floor" in x])
    assert any("below the floor" in x for x in reasons)
    low["rate_label"] = "EXTRAPOLATION"
    assert not any("below the floor" in x for x in not_as_stated([low], ("short",)))


# ------------------------------------------------------------ rule 5, and the judge

def test_gate_comparison_rules__e1f_rule_5_the_reported_model_is_the_named_one(tmp_path, capsys):
    _got, part = short()
    named, _r = report(part)
    assert named["named"] == {"model": MODEL, "u": 131072, "epoch": 1, "trained_on": 1024} and named["reported"]
    assert not_as_stated([part], ("short",)) == []
    path = tmp_path / "short.json"
    path.write_text(json.dumps(part), encoding="utf-8")
    code = judge_parts([str(path)], ("short",))
    out = capsys.readouterr().out
    assert code == 0 and "== E1F SOFTWARE VERDICT: PASS" in out and "NOT AS STATED" not in out, out[-600:]
    assert "THE REPORTED MODEL, named before the run: the learner's set made at 131072 from 1024 truth records, " \
           "committed at 139264, epoch 1" in out


def test_control_comparison_rules__e1f_rule_5_another_model_is_refused():
    _got, part = short()
    e = plan("short")["update"]
    for model, u, epoch in (("matched", None, None), (MODEL, e - SPACING, None), (MODEL, str(e), None), (MODEL, None, 0),
                            ("trainer", None, None)):
        with pytest.raises(LearnRefusal) as err:
            report(part, model, u, epoch)
        assert err.value.name == "NOT_THE_NAMED_MODEL", (model, u, epoch)
    print("CONTROL E1F rule 5: the matched filter, a set made a trial early, the update's index as a string, epoch 0 "
          "and E1's trainer, each asked for: NOT_THE_NAMED_MODEL")
    marked = json.loads(json.dumps(part))
    marked["named"] = dict(marked["named"], u=e - SPACING)
    assert any("named is" in x for x in not_as_stated([marked], ("short",)))
    with pytest.raises(LearnRefusal) as err:
        report(marked)
    assert err.value.name == "NOT_THE_NAMED_MODEL"


def stated_changes(p):
    """Changes to a part, each leaving every found count as it was: a judge that read only those would pass each."""
    return {
        "another seed": lambda ps: ps.__setitem__("seed", FULL_SEED),
        "another injection set": lambda ps: ps.__setitem__("injection_sha256", committed_sets()["full"]["sha256"]),
        "another definition": lambda ps: ps.__setitem__("spec_sha256", "0" * 64),
        "an operation refused": lambda ps: ps["outcomes"][1].__setitem__(3, "UPDATE_UNFINISHED"),
        "an operation placed elsewhere": lambda ps: ps["outcomes"][1].__setitem__(0, ps["outcomes"][1][0] + 1),
        "the commit one index late": lambda ps: ps["epoch_starts"].__setitem__(0, ps["epoch_starts"][0] + 1),
        "the update a trial early": lambda ps: ps["updates"][0].__setitem__(0, p["update"] - SPACING),
        "the update's counts": lambda ps: ps["updates"][0].__setitem__(2, p["trained_on"] - 1),
        "a second update": lambda ps: ps["updates"].append([p["B"] + 192, 1025, 1025, "made"]),
        "a window taken after E": lambda ps: ps.__setitem__("last_window_judged_at", p["B"] + 128),
        "a window skipped busy": lambda ps: ps["skips"].__setitem__("busy", 1),
        "the counts at the end": lambda ps: ps.__setitem__("learner_counts", [p["trained_on"], p["trained_on"] + 1]),
        "never committed over H": lambda ps: ps.__setitem__("held_out_epochs", [BLANK_EPOCH]),
        "a score while blank": lambda ps: ps.__setitem__("scores_not_zero_while_blank", 3),
        "an epoch's windows not of full rank": lambda ps: ps["epoch_ranks"].__setitem__(1, TAPS - 1),
        "other coefficients": lambda ps: ps.__setitem__("coefficients", list(reversed(ps["coefficients"]))),
        "another deflection": lambda ps: ps.__setitem__("d_learned", ps["d_learned"] + 1e-6),
        "a tie at a threshold": lambda ps: ps.__setitem__("above", 119),
        "the baseline at another rate": lambda ps: ps.__setitem__("base_above", 121),
        "a threshold of another epoch": lambda ps: ps.__setitem__("threshold_epoch", 0),
        "counts that do not add up": lambda ps: ps.__setitem__("base_only", ps["base_only"] + 1),
        "crossings that do not add up": lambda ps: ps.__setitem__("noise_both", ps["noise_both"] - 1),
        "a comparison refused": lambda ps: ps.__setitem__("comparison_refused", "UNEQUAL_FALSE_ALARM_RATE"),
        "a rate below the floor called counted": lambda ps: ps.__setitem__("pfa", 5e-4),
        "another named model": lambda ps: ps.__setitem__("named", dict(ps["named"], epoch=0)),
        "not reported": lambda ps: ps.__setitem__("reported", False),
        "another delay": lambda ps: ps.__setitem__("delay", DELAY + 64),
        "another probe stretch": lambda ps: ps.__setitem__("probe_stretch", [p["probe"][0], p["probe"][1] - 64]),
        "fewer injections": lambda ps: ps.__setitem__("n", 2000),
        "a key missing": lambda ps: ps.pop("training_end"),
    }


def test_control_comparison_rules__e1f_the_judge_fails_parts_that_are_not_the_stated_experiment(tmp_path, capsys):
    """Each change leaves the found count as it was: a judge that read only that would pass each."""
    _got, part = short()
    p = plan("short")
    changes = stated_changes(p)
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        assert not_as_stated([ps], ("short",)), what
        path = tmp_path / ("%d.json" % len(os.listdir(tmp_path)))
        path.write_text(json.dumps(ps), encoding="utf-8")
        code = judge_parts([str(path)], ("short",))
        out = capsys.readouterr().out
        assert code == 1 and "NOT AS STATED" in out and "== E1F SOFTWARE VERDICT: FAIL" in out, what
    print("CONTROL E1F the judge: %d changes to the short form's part, each NOT AS STATED and FAIL" % len(changes))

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

    def not_the_trainers(ps):
        ps["named_equals_trainer"] = False

    def not_identical(ps):
        ps["scores_identical_to_stats"] = False

    def core_differs(ps):
        ps["core_equals_baseline_on_first_trials"] = False

    def named_outside_e0(ps):                 # E1's "low": 2,000 found fewer, the baseline's count unchanged
        ps["found"] -= 2000
        ps["base_only"] += 2000

    def baseline_low(ps):
        ps["base_found"] -= 2000
        ps["learned_only"] += 2000

    conditions = (flagged, training_replay_differs, probe_not_exact, probe_another_set, probe_short_of_rank,
                  not_the_trainers, not_identical, core_differs, named_outside_e0, baseline_low)
    for change in conditions:
        ps = json.loads(json.dumps(part))
        change(ps)
        assert not_as_stated([ps], ("short",)) == [], change.__name__
        assert not holds(ps), change.__name__
    assert holds(part)
    print("CONTROL E1F the verdict: %d of its conditions each broken alone, the part otherwise as stated: each FAIL"
          % len(conditions))


# ------------------------------------------------------------ the short form's result

def test_gate_statistics__e1f_the_short_form():
    got, part = short()
    p = got["plan"]
    assert not_as_stated([part], ("short",)) == []
    assert part["flags"] == 0 and part["held_out_epochs"] == [LEARNED_EPOCH] and part["training_replay_differ"] == 0
    assert part["scores_not_zero_while_blank"] == 0 and part["learner_counts"] == [1024, 1024]
    r = result(part)
    own, e0, base = r["own"], r["e0"], r["baseline"]
    cos = part["d_learned"] / part["d_matched"]
    print("E1F short form: seed %d, %d truth records, the update at %d, the commit at %d, held out from %d: %d injections, "
          "%d signal-free reads" % (p["seed"], p["trained_on"], p["update"], p["commit"], p["A"], p["n"], p["m"]))
    print("E1F short form: the learner's set found %d of %d (%.4f); its deflection %.4f, cosine %.5f (predicted %.5f), "
          "D8 %.4f, %+.2f se, %s" % (part["found"], p["n"], r["measured"], part["d_learned"], cos, PREDICTED["short"][0],
                                     own["expected"], own["z_score"], "INSIDE" if own["inside"] else "OUTSIDE"))
    print("E1F short form: against E0's efficiency, %.4f: %+.2f se, tolerance %.4f, %s (predicted %.4f, short by %.4f)"
          % (e0["expected"], e0["z_score"], e0["tolerance"], "INSIDE" if e0["inside"] else "OUTSIDE",
             PREDICTED["short"][1], PREDICTED["short"][2]))
    print("E1F short form: the matched filter %d of %d at its measured threshold (%+.2f se, %s), %d at D8's own"
          % (part["base_found"], p["n"], base["z_score"], "INSIDE" if base["inside"] else "OUTSIDE",
             part["base_found_known_threshold"]))
    pr = r["paired"]
    print("E1F short form: paired cost %+.5f, se %.5f; its coefficients predict %+.5f, %+.2f se"
          % (pr["cost"], pr["se"], pr["predicted"], pr["z_score"]))
    print("E1F short form, the instrument: flags %d; the training replay %d; the probe %s; the set E1's trainer's: %s, "
          "counts %s; peak at truth + %s" % (part["flags"], part["training_replay_differ"], part["probe"],
                                             part["named_equals_trainer"], part["trainer_counts"], part["peak_offset"]))
    assert own["inside"], "check 2: the instrument counts the learner's set as D8 says for its own integers"
    assert e0["inside"], "check 3: the fabric's learner reaches E0's efficiency, inside this short form's wide tolerance"
    assert base["inside"] and r["baseline_known"]["inside"], "the baseline is E0's, on this stream"
    assert 0.0627 < e0["tolerance"] < 0.0629
    assert part["peak_offset"] == TAPS - 1
    assert holds(part, r)


def test_gate_comparison_rules__e1f_the_named_set_is_e1s_learner_on_the_same_windows():
    """The fabric's learner took exactly the windows E1's trainer takes, N a label and none skipped, so its set is the
    trainer's hand-over of them, word for word (lrn-b.md, L2). Two other trainers' sets are other blobs: on N - 1
    records, and on all N records' windows one frame late (the frames to E, the last label-1 window's last frame
    among them, handed over; mended after the verifier VE1F, whose finding 5 was that this control dropped a record
    too)."""
    got, part = short()
    p = got["plan"]
    learner = got["learner"]
    assert learner.updates[0]["counts"] == (1024, 1024) and part["skips"] == {"start": 0, "busy": 0, "full": 0}
    assert part["named_equals_trainer"] and part["trainer_counts"] == [1024, 1024]
    assert part["blob_sha256"] == part["trainer_sha256"] == weights.unpack(named_blob(got))["sha256"]
    e = p["training_end"]
    x = got["train"][:e].astype(np.int64).reshape(-1, 1)
    labels = [r["index"] for r in got["truth"] if r["index"] < e]
    late = trainer.train(got["train"][:e + 1].astype(np.int64).reshape(-1, 1), [j + 1 for j in labels], TAPS)
    assert late.counts == [1024, 1024], "every record's two windows, each a frame late: the shift alone"
    others = {"N - 1 records": trainer.train(x, labels[:-1], TAPS), "N records' windows a frame late": late}
    for what, other in others.items():
        sha = weights.unpack(handover.candidate_blob(PROFILE, other.weights()))["sha256"]
        print("CONTROL E1F the trainer's equality, %s: blob %s..., the learner's %s..." % (what, sha[:12],
                                                                                            part["blob_sha256"][:12]))
        assert sha != part["blob_sha256"], what


class ShiftedLabels(W.ML.Learner):
    """A learner that learned the wrong thing: each truth index read 64 frames late, so the pulse falls in the windows
    it labels 0 and noise in those it labels 1."""

    @staticmethod
    def _read_indexes(truth):
        return tuple(j + TAPS for j in W.ML.Learner._read_indexes(truth))


def test_control_statistics__e1f_a_learner_that_learned_the_wrong_thing_or_nothing_fails_check_3():
    """The verdict's check 3 can fail: a learner whose labels are a pulse length late, run over the short form's own
    [0, H) as the fabric runs it, and E1's one-tap filter, each scored on the short form's held-out samples."""
    got, part = short()
    p = got["plan"]
    ops, _wins, placed = the_script(p)
    head = [r for r in schedule_for(p) if r["index"] < p["A"]]
    run = W.run_script(PROFILE, p["seed"], SIGMA, p["A"], head, blank_blob(), [dict(o, after=a) for o, a in zip(ops, placed)],
                       placed, p["update_frames"], COUNT_BITS, learner_class=ShiftedLabels)
    shifted = run["learner"].updates[-1]
    assert run["outcomes"] == [None, None] and shifted["counts"] == (1024, 1023), "the last label 1 is judged past E"
    for what, blob in (("labels a pulse length late", shifted["blob"]), ("E1's one-tap filter", E1.one_tap_blob())):
        wrong = evaluate(p, got, blob=blob)
        r = result(wrong)
        print("CONTROL E1F %s: found %d of %d; d %s; against E0's efficiency %s" % (
            what, wrong["found"], wrong["n"], wrong["d_learned"],
            "REFUSED by the statistics" if r["e0"] is None else "%+.1f se, %s" % (
                r["e0"]["z_score"], "INSIDE" if r["e0"]["inside"] else "OUTSIDE")))
        assert r["e0"] is None or (not r["e0"]["inside"] and r["e0"]["z_score"] < -8.0), what
        assert not E1.holds(wrong, r) and not holds(wrong, r), what
    assert holds(part)


def test_control_statistics__e1f_the_training_replay_sees_a_record_out_of_place():
    """The instrument on the records before H: one record's score, epoch or flag changed, a blank record's score not 0,
    each counted; and the named set taken from the update's index in place of the commit's, 8,192 counted."""
    got, _part = short()
    p = got["plan"]
    assert training_replay(p, got) == 0
    for what, j, field, delta in (("a score", p["commit"] + 100, "score", 1), ("an epoch", p["commit"] + 100, "epoch", -1),
                                  ("a flag", 5000, "flags", 1), ("a blank record's score", 5000, "score", 7)):
        head = dict((k, v.copy()) for k, v in got["head"].items())
        head[field][j] += delta
        n = training_replay(p, dict(got, head=head))
        print("CONTROL E1F the training replay, %s changed at %d: %d record(s) counted" % (what, j, n))
        assert n == 1, what
    early = dict(p, commit=p["update"])
    n = training_replay(early, got)
    print("CONTROL E1F the training replay, the named set from the update's index: %d records counted" % n)
    assert n == DELAY
    short_head = dict((k, v[:-1]) for k, v in got["head"].items())
    assert training_replay(p, dict(got, head=short_head)) == 1, "a record missing is counted"


def test_control_statistics__e1f_the_epochs_ranks_are_of_each_epochs_own_records():
    """Each epoch's rank is of its own records' windows: frames c - 63 .. c + 63 made zero leave the named epoch's first
    64 windows with no rank, and the blank epoch's, records 63 .. 126, as they were; frames 0 .. 126 made zero, the
    other way round."""
    got, part = short()
    p = got["plan"]
    c = p["commit"]
    assert part["epoch_ranks"] == [TAPS, TAPS]
    for lo, hi, want in ((c - (TAPS - 1), c + TAPS, [TAPS, 0]), (0, 2 * TAPS - 1, [0, TAPS])):
        train = got["train"].copy()
        train[lo:hi] = 0
        ranks = epoch_ranks(p, dict(got, train=train))
        print("CONTROL E1F the epochs' ranks, frames %d to %d made zero: %r" % (lo, hi - 1, ranks))
        assert ranks == want, (lo, hi, ranks)


def test_e1f_learn_a_part_survives_being_written_and_read(tmp_path, capsys):
    _got, part = short()
    back = json.loads(json.dumps(part))
    assert back == part and not_as_stated([back], ("short",)) == [] and holds(back)
    path = tmp_path / "short.json"
    path.write_text(json.dumps(part), encoding="utf-8")
    assert main(["--judge", str(path)]) == 1
    out = capsys.readouterr().out
    assert "the parts are ['short'], not exactly ['full']" in out and "== E1F SOFTWARE VERDICT: FAIL" in out
    assert main([]) == 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
