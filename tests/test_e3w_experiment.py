"""Stage E3 cast for the whitening learner (E3W), in software: does LRN-W's learner, which whitens by a short law it
learns, reach the matched filter's efficiency on E3S's real seismic noise, and v1.0's learner's?

THE EXPERIMENT, fixed before any run (the round's ledger: E3W's design of 2026-12-10 06:13, ruled by the lead at
06:14, A1 to A10 as recommended; vectors/e3w/rule.json): E3S's stations, blocks, amplitudes, layout, counts, judge,
carry and joins, unchanged (docs/model/e3s.md), with three models (e0's matched filter; v1.0's learner, the learner at
order 0; THE NAMED MODEL, the learner at the station's order from vectors/e3w/order.json, 1 or 2) and the learner's
run of hw/e3w/cut.py: training blocks 96 to 127, calibration block 15 as the gap (the order written before the
naming, the update at E, the commit at c = E + 8,192, the probe to H), then the held-out stretch from H.

THE COMPARISON RULES, as the gate `comparison-rules` (docs/model/e3w.md): E3S's five under E3W's name, and
  6 every recording read is the committed one, its payload's SHA-256 blocks.json's
  7 the order is fixed before the run from the training stretch alone, order.json committed with its sum; the full
    run reads the station's order and holds the file to be the step's before it opens a recording
  8 the prediction is committed before the run, its script importing nothing it predicts
    (tests/test_e3w_prediction.py)

THE SHORT FORM, in the gate (A7; rule.json's "short"): E3S's short plan, blocks of 16,384 frames (64 calibration, 32
training, 128 held-out), its noise the model's colour (model/colour.py) at E2K's law and start, the change at frame 1,
seed 2026121040; the amplitude by E3S's rule on its own calibration blocks, 118,120 / 65,536; the named model at the
law's own order, 2. ITS KNOWN ANSWER is the statistics' (stats/coloured.py, worked before any run, the ledger's 06:35
entry): at that amplitude the matched filter's d is 2.35147541 (P_D 0.510) and the whitened filter's 3.61748687 (P_D
0.902). A learner that whitens by the law's own order should reach the whitened filter, and v1.0's the matched filter.

STATE OF THIS FILE: every rule is built and held on the short form, with LRN-W's model merged (parcel/LRN-W at b8a4f2c,
on the lead's word). The order step ran once, `--order`, from this tree at bcb390e (2026-12-10 10:43:23 to 10:47:09),
and its output is vectors/e3w/order.json, committed with its sum before any full run. `--full` and `--judge` are the
lead's, on his word; neither has run.

WHAT THIS DOES NOT SHOW: anything in fabric; another pulse, rate, profile or season; a reading at MPP that is not
blind. A reading is evidence about sensitivity, on these records, by the statistics' authority; not evidence that
any fabric is correct.
"""
import hashlib
import json
import os
import sys
from fractions import Fraction

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
E3DIR = os.path.join(ROOT, "docs", "studies", "e3")
for _p in (ROOT, HERE, E3DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from spec import constants as C  # noqa: E402
from model import colour, inject, records, source, weights  # noqa: E402
from model import run as model_run  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import coloured as SC  # noqa: E402
from stats import empirical  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from learn import handover  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402
from viz.svg import worked  # noqa: E402
import e3prep  # noqa: E402
import e3sets  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402  E1's rule functions and its independent digest
import test_e3s_experiment as E3S  # noqa: E402  E3S's experiment, whose layout, split and judge E3W keeps
import test_e1f_learn as E1F  # noqa: E402  E1F's learner's run: its training replay and its probe

from hw.e3w import cut as W  # noqa: E402
from hw.e3w.errors import E3WRefusal  # noqa: E402
from hw.lrnc import windows as LW  # noqa: E402

RULE = W.rule()
SHORT_RULE = RULE["short"]
PROFILE = W.PROFILE
LAYOUT = W.e3s_rule()["layout"]
TAPS = E3S.TAPS
BLANK_EPOCH, LEARNED_EPOCH = E3S.BLANK_EPOCH, E3S.LEARNED_EPOCH
PFA, Z, FOUR = E3S.PFA, E3S.Z, E3S.FOUR
RESAMPLES = W.e3s_rule()["resamples"]
UPDATE_FRAMES, COUNT_BITS, ORDER_MAX = C.LEARN_UPDATE_FRAMES, C.LEARN_COUNT_BITS, C.LEARN_ORDER_MAX
FRAC = C.LEARN_LAW_FRAC_BITS
GUARD = RULE["learner_run"]["commit_guard"]
CORE_FRAMES = E3S.CORE_CHECK * LAYOUT["held_trial"]      # the core held to the statistics on the first 256 trials
CURVE_ORDERS = tuple(RULE["curve"]["orders"])
BEYOND = tuple(RULE["curve"]["beyond_the_bound_for_the_record"])
MODELS = ("matched", "v1", "named")
# Each model's carry seed: the part's carry base + this, + 4 by halves. The bases rise by one a station, so a derived
# seed can be another part's too (2026121034 is MPP's matched-by-halves seed, HDH's named-alternate, SRN's v1-alternate
# and the short form's matched-alternate); the short form's named-by-halves, 2026121040, is its noise's seed. Held by
# `test_e3w_experiment_every_seed_a_part_draws_is_e3ws_and_a_shared_one_draws_other_blocks_or_another_generator`.
CARRY_OFFSET = {"matched": 0, "v1": 1, "named": 2}
E3S_RUN = os.path.join(ROOT, "docs", "studies", "e3", "run")
ORDER_PATH = os.path.join(ROOT, "vectors", "e3w", "order.json")
SETS_PATH = os.path.join(ROOT, "vectors", "e3w", "injection_sets.json")
SHORT_AMPLITUDE = (118120, 65536)
# The short form's known answer, the statistics' (stats.coloured.figure at the short form's injected samples and E2K's
# law), worked at 06:35 before any run, held at viz.svg.worked's nine digits (CLAUDE.md, trap 32).
SHORT_FIGURES = {"d_matched": 2.35147541, "pd_matched": 0.510023381, "d_whitened": 3.61748687,
                 "pd_whitened": 0.901672258}
# Every seed of the model's generator named by a stage before E3W's (E0, E1, E3S's short form and its loud stream,
# E2F, E1F, E2K, and EW's of round 10): the short form's noise must sit far from each on the generator's cycle.
KNOWN_SEEDS = [2026112500 + c for c in range(6)] + [2026112600] + [2026112300 + c for c in range(5)] + \
    [2026112400 + c for c in range(5)] + [2026112695, 2026112700, 2026112692, 2026113000, 2026113001, 2026120200,
                                          2026120201, 2026120700, 2026120701, 2026120703, 2026121000, 2026121001,
                                          2026121002, 2026121003]


def committed_sets():
    return W.read_json(SETS_PATH)


def committed_set(name):
    sets = committed_sets()
    return sets["short"] if name == "short" else sets["stations"].get(name)


def check_injection_set(name, schedule, committed=None):
    """Rule 1: refuse a schedule that is not the committed injection set of the part `name` (a station, or "short"),
    by the model's digest. Returns the digest."""
    want = committed_set(name) if committed is None else committed
    if not want or "sha256" not in want:
        raise LearnRefusal("INJECTION_SET", "no injection set is committed for the part %r" % (name,))
    got = records.digest("truth", schedule)
    if got != (want["sha256"], want["records"]):
        raise LearnRefusal("INJECTION_SET", "part %s: the schedule is %d records with digest %s; the committed set is "
                           "%d with %s" % (name, got[1], got[0], want["records"], want["sha256"]))
    return got[0]


def apart(seed, others):
    """The fewest words of the model's generator between `seed`'s stream and any of `others`'."""
    inverse = pow(source.GAMMA, -1, 1 << 64)
    return min(min((seed - y) * inverse % (1 << 64), (y - seed) * inverse % (1 << 64)) for y in others)


# ------------------------------------------------------------------ the short form's stream

_short = {}


def short_noise():
    """The short form's samples, every block's, in order: the model's colour, made once."""
    if "x" not in _short:
        n = SHORT_RULE["noise"]
        bf = SHORT_RULE["block_frames"]
        frames = bf * sum(SHORT_RULE["use"].values())
        drift = colour.Drift(PROFILE, n["seed"], n["white"][0], n["white"][1], tuple(n["law"]), tuple(n["start"]),
                             n["change"], frames)
        _short["x"] = np.fromiter((f[0] for f in drift), dtype=np.int64, count=frames)
    return _short["x"]


def short_blocks():
    """(used, figures): E3S's rule (e3prep.assign) on the short form's blocks: its roles and its amplitude."""
    if "used" not in _short:
        x = short_noise()
        bf = SHORT_RULE["block_frames"]
        entries = [{"day": "short", "block": i, "start": i * bf * e3prep.SAMPLE_US, "status": "kept",
                    "x": x[i * bf:(i + 1) * bf].astype(np.int32)} for i in range(len(x) // bf)]
        rule = dict(e3prep.load_rule(), block_frames=bf, use=dict(SHORT_RULE["use"]))
        _short["used"], _short["figures"] = e3prep.assign(entries, rule)
    return _short["used"], _short["figures"]


def short_schedule(num, den):
    return W.schedule(W.short_layout(), num, den)


# ------------------------------------------------------------------ rule 6: every recording read is the committed one

def replayed_checked(rows, data, hashes=None):
    """The frames of the listing's rows, in order, each recording replayed by the model's source and refused before
    any of its frames is handed on unless its payload, as e3prep.py's `payload` writes it, has the row's SHA-256 and
    the row's frames. The model's own parse refuses first a file whose payload is not its header's (REPLAY_HASH).
    `hashes`, when handed, gains each payload's SHA-256 as it is checked."""
    for row in rows:
        path = os.path.join(data, row["file"])
        block = source.Replay(PROFILE, path)
        got = hashlib.sha256(e3prep.payload([f[0] for f in block])).hexdigest()
        if got != row["payload_sha256"] or ("frames" in row and block.frames != row["frames"]):
            raise E3WRefusal("RECORDING_SET", "%s: payload SHA-256 %s and %d frames; blocks.json holds %s%s"
                             % (row["file"], got, block.frames, row["payload_sha256"],
                                " and %d frames" % row["frames"] if "frames" in row else ""))
        if hashes is not None:
            hashes.append(got)
        yield from block


# ------------------------------------------------------------------ the order step's rule (A2), on any sets

def order_plan(blocks, block_frames):
    """The stretch the order rule judges on, laid out as the held-out stretch is: its own indexes from 0."""
    trials = block_frames // LAYOUT["held_trial"]
    return {"name": "order", "station": None, "A": 0, "length": blocks * block_frames, "held_out": blocks,
            "block_frames": block_frames, "trials_per_block": trials, "reads_per_block": block_frames // TAPS,
            "n": blocks * trials, "m": 3 * blocks * trials}


def check_order_rows(rows):
    """Rule 2 for the order step: it reads training blocks 64 to 127 and nothing else. TRAINED_ON otherwise."""
    lo, hi = RULE["order"]["reads_training_blocks"]
    for r in rows:
        if r.get("role") != "training" or not lo <= r.get("n", -1) <= hi:
            raise LearnRefusal("TRAINED_ON", "the order step was handed %s block %r; it reads training blocks %d to %d "
                               "only" % (r.get("role"), r.get("n"), lo, hi))
    return len(rows)


def add_pulses(x, sched, first=0):
    """The stretch `x`, whose first frame is the stream's frame `first`, with each truth record's pulse added as the
    model's injector adds it (`model.inject.scaled_pulse`, sample j at index + j): an int16 array, in numpy. A record
    outside the stretch is not added. Refused by the injector's own names: a pulse that would run past the stretch's
    end, INJECT_PAST_END; a sum outside 16 bits, INJECT_RANGE. Held to `model.inject.inject` in the gate."""
    y = np.array(x, dtype=np.int64)
    groups = {}
    for t in sched:
        j = t["index"] - first
        if 0 <= j < len(y):
            groups.setdefault((t["pulse_id"], t["amplitude_num"], t["amplitude_den"]), []).append(j)
    for (pid, num, den), at in groups.items():
        deltas = inject.scaled_pulse(pid, num, den)
        at = np.array(at, dtype=np.int64)
        if at.max() + len(deltas) > len(y):
            raise Refusal("INJECT_PAST_END", "a pulse at %d runs past a stretch of %d frames" % (int(at.max()) + first,
                                                                                               len(y)))
        for k, v in enumerate(deltas):
            if v:
                y[at + k] += v                 # the records of one stream never overlap: each index once
    if y.size and (int(y.min()) < -32768 or int(y.max()) > 32767):
        raise Refusal("INJECT_RANGE", "an injected sample outside 16 bits in a stretch from frame %d" % first)
    return y.astype(np.int16)


def held_layout(frames, num, den):
    """Truth records of e0 at `num`/`den` in the held-out layout over `frames` frames: at held_first of every trial."""
    return [{"index": j, "pulse_id": C.PULSE_IDS["e0"], "amplitude_num": num, "amplitude_den": den}
            for j in range(LAYOUT["held_first"], frames, LAYOUT["held_trial"])]


def found_on(p, y, coeffs):
    """(found, its threshold record): a set's injections found on the stretch `y` at its own threshold, by E1's
    functions on the statistics' exact scores, as the judge counts them."""
    scores = E1.stat_scores_at_reads(y, coeffs)
    free, at = E3S.split(p, E1.records_from(p, scores, LEARNED_EPOCH))
    e = E1.entry("candidate", free, at, p["A"])
    return int(e["hits"].sum()), e["threshold"]


def choose_order(found):
    """The rule's choice: the order whose set finds the most; a tie goes to the smaller order."""
    if not found or any(o not in RULE["order"]["candidates"] for o in found):
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "orders %s are not the rule's candidates %s"
                           % (sorted(found), RULE["order"]["candidates"]))
    return max(sorted(found), key=lambda o: (found[o], -o))


# ------------------------------------------------------------------ the parts

def plan_of(st, seeds, name, curve_blocks):
    """Everything about a part known before a sample is read: E3S's held-out stretch from H (A in E1's functions),
    the learner's run before it (`hw.e3w.cut.stream`), the seeds."""
    bf = st["block"]
    trials = bf // LAYOUT["held_trial"]
    return {"name": name, "station": st["station"], "block_frames": bf, "training": st["training"],
            "e3s_training": st["e3s_training"], "held_out": st["held_out"], "named_blocks": st["training"],
            "named_records": st["training"] * bf // LAYOUT["training_trial"], "curve_blocks": list(curve_blocks),
            "update": st["E"], "commit": st["c"], "probe": [st["c"], st["H"]], "H": st["H"], "A": st["H"],
            "length": st["L"], "trials_per_block": trials, "reads_per_block": bf // TAPS,
            "n": st["held_out"] * trials, "m": 3 * st["held_out"] * trials, "guard": GUARD,
            "update_frames": UPDATE_FRAMES, "seed": seeds["against_matched"], "seed_v1": seeds["against_v1"],
            "carry_seed": seeds["carry"], "resamples": RESAMPLES}


def station_plan(station):
    st = W.stream(station)
    k = RULE["stations"].index(station)
    seeds = {key: RULE["seeds"][key] + k for key in ("against_matched", "against_v1", "carry")}
    return plan_of(st, seeds, "e3w-" + station, RULE["curve"]["training_blocks"])


def short_plan():
    return plan_of(W.short_layout(), SHORT_RULE["seeds"], "e3w-short",
                   [b for b in RULE["curve"]["training_blocks"] if b <= SHORT_RULE["use"]["training"]])


def plan_for(station):
    return short_plan() if station == "short" else station_plan(station)


def stream_of(station):
    return W.short_layout() if station == "short" else W.stream(station)


def schedule_of(station):
    """The part's truth records on E3W's stream, at its committed amplitude (rule 1 holds them to the committed set)."""
    want = committed_set(station)
    return W.schedule(stream_of(station), want["amplitude_num"], want["amplitude_den"])


def committed_order(station, path=ORDER_PATH):
    """Rule 7: the named model's order, from `vectors/e3w/order.json`, written before any run from the training stretch
    alone; the short form's is its law's own, the rule's. ORDER_SET when none is committed or it is not a candidate."""
    if station == "short":
        order = SHORT_RULE["order"]
    else:
        try:
            with open(path, encoding="utf-8") as f:
                order = json.load(f)["stations"][station]["order"]
        except (OSError, KeyError, ValueError) as e:
            raise E3WRefusal("ORDER_SET", "%s: no order is committed in %s (%s)" % (station, path, e))
    if type(order) is not int or order not in RULE["order"]["candidates"]:
        raise E3WRefusal("ORDER_SET", "%s: order %r is not one of the rule's candidates %s"
                         % (station, order, RULE["order"]["candidates"]))
    return order


def named_of(p, order):
    """Rule 5: the model named before the run, as a part records it."""
    return {"model": "named", "order": order, "u": p["update"], "c": p["commit"], "epoch": LEARNED_EPOCH,
            "trained_on": p["named_records"]}


def read_stretch(rows, data, hashes=None):
    """The frames of the listing's rows, in order, as an int16 array: each recording checked by rule 6 first."""
    count = sum(r["frames"] for r in rows)
    return np.fromiter((f[0] for f in replayed_checked(rows, data, hashes)), dtype=np.int16, count=count)


# ------------------------------------------------------------------ the learner's run

def blank_blob():
    return handover.blank_blob(PROFILE, TAPS)


def coefficients_of(blob):
    return list(handover.coefficients(blob)[0]) if blob is not None else None


def blob_of(coeffs):
    return weights.pack(PROFILE, [{0: tuple(coeffs)}], (1,), C.RECTIFIERS["pass"], 1, 0)


def blob_sha(coeffs):
    try:
        return weights.unpack(blob_of(coeffs))["sha256"]
    except (Refusal, TypeError):
        return None


def script_of(p, order, placed=None, commit=True):
    """(script, windows, placements): the order written at 0, before the naming; the update at E placed at its window's
    lo; the commit at c at its window's lo + GUARD (docs/host/lrn-c.md section 3's rule, `hw.lrnc.windows.rule`, which
    does not know the order: it is written at 0, before any operation it could move). Each placement held inside its
    window (`check_canonical`). Without the commit, the update alone: the order step's."""
    ops = [{"op": "update", "arg": p["update"]}] + ([{"op": "commit", "arg": p["commit"]}] if commit else [])
    made = [{"u": p["update"], "finish": p["update"] + p["update_frames"], "outcome": "made"}]
    wins = [tuple(w) for w in LW.rule(ops, [None] * len(ops), made, p["length"], p["update_frames"])]
    canonical = [wins[0][0]] + ([wins[1][0] + p["guard"]] if commit else [])
    placed = canonical if placed is None else list(placed)
    LW.check_canonical([dict(o, after=a) for o, a in zip(ops, placed)], wins, p["A"])
    script = {0: [("order", order)]}
    for o, at in zip(ops, placed):
        script.setdefault(at, []).append((o["op"], o["arg"]))
    return script, wins, placed


def learner_run(p, order, head, schedule, committed=None, placed=None, to=None, update_frames=None):
    """One run of the model's learner as the fabric runs it, from the blank set: `model.run.learning` over frames
    0 .. H - 1 at `order` by the script, then the same learner's core over the first CORE_FRAMES held-out frames.
    `head` is the stream's frames from 0, before injection, an int16 array. With `to`, the learner alone over
    0 .. to - 1, the update named and no commit: the order step's. Rule 1 before a frame is drawn. `committed`,
    `placed` and `update_frames` are for the controls."""
    digest = check_injection_set(p["station"], schedule, committed)
    script, wins, placed = script_of(p, order, placed, commit=to is None)
    h = p["H"] if to is None else to
    before = [r for r in schedule if r["index"] < h]
    recs, truth, outcomes, learner = model_run.learning(
        ((int(v),) for v in head[:h]), before, h, blank_blob(), script,
        p["update_frames"] if update_frames is None else update_frames, COUNT_BITS, BLANK_EPOCH, ORDER_MAX)
    got = {"plan": p, "order": order, "head": E1F.head_of(recs), "outcomes": outcomes, "learner": learner,
           "train": add_pulses(head[:h], before), "truth": list(truth), "injection_sha256": digest,
           "script": script, "windows": wins, "placed": placed, "core_reads": [], "core_flags": 0}
    del recs
    if to is not None:
        return got
    tail = [dict(r, index=r["index"] - h) for r in schedule if h <= r["index"] < h + CORE_FRAMES]
    injected, _truth = inject.inject(PROFILE, ((int(v),) for v in head[h:h + CORE_FRAMES]), tail, CORE_FRAMES)
    for frame in injected:
        out = learner.core.step(frame)
        got["core_flags"] |= out["flags"]
        if (out["index"] - h) % TAPS == TAPS - 1:
            got["core_reads"].append(out)
    return got


def the_update(got):
    """The run's one update, or None."""
    ups = got["learner"].updates
    return ups[0] if ups else None


def run_coefficients(got):
    u = the_update(got)
    return coefficients_of(u["blob"]) if u is not None else None


def run_facts(p, got):
    """What the run's script, learner and records did, as the part records it."""
    learner, head = got["learner"], got["head"]
    started = np.flatnonzero(head["epoch"] == LEARNED_EPOCH)
    counters = learner.counters()
    return {"outcomes": [[i, op, arg, name] for i, op, arg, name in got["outcomes"]],
            "updates": [[u["u"], u["counts"][0], u["counts"][1], u["order"], u["outcome"], u["name"]]
                        for u in learner.updates],
            "epoch_starts": int(started[0]) if len(started) else None,
            "last_window_judged_at": max([n for n, _j, _label, outcome in learner.log if outcome == "taken"] or [None]),
            "learner_counts": [counters["lrn_count0"], counters["lrn_count1"]],
            "skips": {"start": counters["lrn_skip_start"], "busy": counters["lrn_skip_busy"],
                      "full": counters["lrn_skip_full"]},
            "flags": int(np.bitwise_or.reduce(head["flags"])) | got["core_flags"] if len(head["flags"]) else None,
            "core_epochs": sorted({r["epoch"] for r in got["core_reads"]})}


def run_reasons(p, order, facts):
    """Why a run is not the plan's at `order`: a list, empty when it is."""
    _script, _wins, placed = script_of(p, order)
    n = p["named_records"]
    want = {"outcomes": [[0, "order", order, None], [placed[0], "update", p["update"], None],
                         [placed[1], "commit", p["commit"], None]],
            "updates": [[p["update"], n, n, order, "made", None]], "epoch_starts": p["commit"],
            "last_window_judged_at": p["update"], "learner_counts": [n, n],
            "skips": {"start": 0, "busy": 0, "full": 0}, "flags": 0, "core_epochs": [LEARNED_EPOCH]}
    return ["the run at order %d: %s is %r, the plan's is %r" % (order, k, facts.get(k, "missing"), v)
            for k, v in want.items() if facts.get(k, "missing") != v]


def run_record(p, got):
    """A run as its part keeps it: its facts, the reasons they are not the plan's, the training replay, the probe, and
    the update's sums, law and weights."""
    facts = run_facts(p, got)
    u = the_update(got)
    probe = E1F.probe_of(p, got) if u is not None and u["blob"] is not None else None
    return {"order": got["order"], "facts": facts, "reasons": run_reasons(p, got["order"], facts),
            "training_replay_differs": E1F.training_replay(p, got) if u is not None else None,
            "probe": probe, "injection_sha256": got["injection_sha256"],
            "update": None if u is None else {
                "counts": list(u["counts"]), "difference": list(u["difference"]),
                "lags": [list(r) for r in u["lags"]], "law": None if u["law"] is None else [list(a) for a in u["law"]],
                "weights": None if u["weights"] is None else list(u["weights"]), "name": u["name"],
                "coefficients": coefficients_of(u["blob"]),
                "blob_sha256": weights.unpack(u["blob"])["sha256"] if u["blob"] is not None else None}}


# ------------------------------------------------------------------ the sets from sums, for the curve and beyond

def label_windows(x, idx):
    """(label 0's windows, label 1's) of the truth records at `idx` in the injected stretch `x`, each an (n, T) int64
    array: frames j - T .. j - 1 and j .. j + T - 1 (model/learner.py), every window taken in E3's training layout."""
    idx = np.asarray(idx, dtype=np.int64)
    k = np.arange(TAPS)
    xx = np.asarray(x, dtype=np.int64)
    return xx[idx[:, None] - TAPS + k], xx[idx[:, None] + k]


def sums_of(x, idx, lag_max):
    """What the model's learner holds after taking every window of these records: D[k] = S1[k] n0 - S0[k] n1 and the
    lag sums R_l of the label-0 windows, l = 0 .. lag_max, each the in-window products (model/whiten.py), in ints.
    Held to the learner's own `updates[i]` at the named blocks before any is used."""
    w0, w1 = label_windows(x, idx)
    n0, n1 = len(w0), len(w1)
    s0, s1 = w0.sum(axis=0), w1.sum(axis=0)
    d = [int(s1[k]) * n0 - int(s0[k]) * n1 for k in range(TAPS)]
    lags = [[int((w0[:, l:] * w0[:, :TAPS - l]).sum())] for l in range(lag_max + 1)]
    return {"counts": [n0, n1], "difference": d, "lags": lags}


def set_at(sums, order):
    """The set the model's learner makes from these sums at `order`, by its own calls: D at order 0, `whiten.whitened`
    at 1 or more (general in p), each quantised by `weights.quantise`. A refusal is reported by name, not refused
    around."""
    from model import whiten                    # LRN-W's (round 10): imported where it is called
    try:
        if order == 0:
            return {"coefficients": list(weights.quantise(sums["difference"])), "law": None, "weights": None,
                    "refused": None}
        out = whiten.whitened(sums["difference"], sums["lags"], TAPS, 1, order, FRAC)
        return {"coefficients": list(weights.quantise(out["set"])), "law": [list(a) for a in out["law"]],
                "weights": list(out["weights"]), "refused": None}
    except Refusal as e:
        return {"coefficients": None, "law": None, "weights": None, "refused": e.name}


# ------------------------------------------------------------------ the models, read on the held-out stretch

def model_entry(p, name, coeffs, held, epoch=LEARNED_EPOCH, scores=None):
    """A model as the judge takes it: its set's scores at the reads, the statistics' exact filter of the held-out
    frames; its records, its own threshold and hits by E1's functions (rules 2 and 3); its judged form. `scores`, the
    reads in stream order, is the card's (hw/e3w/e3w.py's part on the card's reads); without it, the statistics'."""
    scores = E1.stat_scores_at_reads(held, coeffs) if scores is None else np.asarray(scores, dtype=np.int64)
    free, at = E3S.split(p, E1.records_from(p, scores, epoch))
    e = E1.entry(name, free, at, p["A"])
    return {"name": name, "coefficients": list(coeffs), "scores": scores, "entry": e,
            "judged": E3S.judged_model(p, free, at, e["threshold"]["threshold"])}


def compare_pair(p, base, other, seed):
    """`other` against `base` on the same injections, each at its own threshold: rule 3 by E1's recount, then the
    judge, and the judge on joins of four blocks."""
    out = {"base": base["name"], "other": other["name"], "seed": seed, "comparison_refused": None}
    try:
        E1.compare_at_equal_rate(base["entry"], other["entry"], 1.0, 1.0)
    except LearnRefusal as e:
        out["comparison_refused"] = e.name
    try:
        out["judge"] = E3S.strip(empirical.compare(base["judged"], other["judged"], PFA, p["resamples"], seed, Z))
    except empirical.EmpiricalRefusal as e:
        out["judge"] = None
        out["comparison_refused"] = out["comparison_refused"] or e.name
    out["judge_four_block_joins"] = None
    if p["held_out"] // FOUR >= empirical.MIN_BLOCKS and out["judge"] is not None:
        jb, jo = ({k: (v.reshape(p["held_out"] // FOUR, -1) if k != "threshold" else v) for k, v in m["judged"].items()}
                  for m in (base, other))
        out["judge_four_block_joins"] = E3S.strip(empirical.compare(jb, jo, PFA, p["resamples"], seed, Z))
    return out


def model_record(p, m):
    t = m["entry"]["threshold"]
    return {"coefficients": m["coefficients"], "blob_sha256": blob_sha(m["coefficients"]),
            "found": int(m["entry"]["hits"].sum()), "threshold": t["threshold"], "k": t["k"], "above": t["above"],
            "threshold_epoch": t["epoch"], "scores_exact": bool(stat_matched.scores_are_exact(PROFILE, m["coefficients"])),
            "peak_offset": E1.peak_offset(blob_of(m["coefficients"])),
            "density": empirical.slope_by_ranks(m["judged"]["free"], m["judged"]["at"], PFA)}


def carry_of(p, name, m):
    return {split: E3S.carried(empirical.carry_both_ways(m["judged"]["free"], PFA, p["resamples"],
                                                         p["carry_seed"] + CARRY_OFFSET[name] + off, split, Z))
            for split, off in (("alternate", 0), ("halves", 4))}


def spans_of(station):
    """(training, held-out) spans for rule 2's disjointness: every training block the part reads (E3S's 128, the curve's),
    the gap's calibration block with them, and the 400 held-out blocks. None for the short form, whose blocks are
    the model's colour."""
    if station == "short":
        return None
    spans = E3S.utc_spans(station)
    blocks = W.read_json(W.BLOCKS_PATH)
    gap = [u for s in blocks["stations"] if s["station"] == station for u in s["blocks_used"]
           if u["role"] == "calibration" and u["n"] == RULE["learner_run"]["gap"]["calibration_block"]][0]
    start = e3prep.us(e3prep.datetime.strptime(gap["start_utc"], "%Y-%m-%dT%H:%M:%S.%fZ").replace(
        tzinfo=e3prep.timezone.utc))
    span = W.e3s_rule()["block_frames"] * e3prep.SAMPLE_US
    return {"training": spans["training"] + [(start, start + span, gap["payload_sha256"])],
            "held_out": spans["held_out"]}


def curve_rows(p, base, held, x_train, train_sched, runs, order):
    """The curve and the orders beyond the bound, reported and not judged: the sets of the last b training blocks at
    each order of the curve, and at the named blocks the orders beyond the bound, each from the sums the learner would
    hold (`sums_of`, `set_at`), read on the held-out stretch at its own threshold against the matched filter. At the
    named blocks the sums are held to the learner's own update first, and the sets at orders 0 and the named order
    are the runs'."""
    rows, held_to = [], {}
    bf, total = p["block_frames"], p["e3s_training"]
    for blocks in p["curve_blocks"]:
        first = (total - blocks) * bf
        idx = [r["index"] - first for r in train_sched if first <= r["index"] < total * bf]
        named = blocks == p["named_blocks"]
        sums = sums_of(x_train[first:total * bf], idx, max(BEYOND) if named else ORDER_MAX)
        orders = CURVE_ORDERS + (BEYOND if named else ())
        if named:
            u = the_update(runs["v1"])
            held_to = {"counts": sums["counts"] == list(u["counts"]),
                       "difference": sums["difference"] == list(u["difference"]),
                       "lags_0_to_order_max": sums["lags"][:ORDER_MAX + 1] == [list(r) for r in u["lags"]]}
        for o in orders:
            s = set_at(sums, o)
            row = {"training_blocks": blocks, "order": o, "records": len(idx), "beyond_the_bound": o > ORDER_MAX,
                   "refused": s["refused"], "law": s["law"], "weights": s["weights"], "coefficients": s["coefficients"],
                   "found": None, "efficiency": None, "cost": None, "se": None, "reading": None, "as": None}
            if named and o in (0, order):
                which = "v1" if o == 0 else "named"
                row["as"] = which
                held_to["set_order_%d" % o] = s["coefficients"] == run_coefficients(runs[which])
            if s["coefficients"] is not None and any(s["coefficients"]) and row["as"] is None:
                m = model_entry(p, "curve", s["coefficients"], held)
                res = compare_pair(p, base, m, p["seed"])
                j = res["judge"] or {}
                row.update(found=int(m["entry"]["hits"].sum()), efficiency=int(m["entry"]["hits"].sum()) / p["n"],
                           cost=j.get("cost"), se=j.get("se"), reading=j.get("reading"))
            rows.append(row)
    return rows, held_to


def evaluate(p, order, runs, held, x_train, train_sched, blocks_sha256, spans=None, scores_of=None):
    """One part: everything the judge reads. `runs`: {"v1": the run at order 0, "named": the run at `order`}; `held`:
    the held-out stretch, injected; `x_train`: E3S's training blocks, injected, for the curve. `scores_of`, by model,
    is the card's reads in stream order (hw/e3w/e3w.py); the curve is software's alone."""
    sets = {"matched": E3S.matched_coefficients(), "v1": run_coefficients(runs["v1"]),
            "named": run_coefficients(runs["named"])}
    ent = {k: model_entry(p, k, c, held, scores=(scores_of or {}).get(k)) for k, c in sets.items()}
    part = {"name": p["name"], "station": p["station"], "plan": p, "order": order, "named": named_of(p, order),
            "profile": PROFILE, "pfa": PFA, "z": Z, "taps": TAPS, "spec_sha256": C.SPEC_SHA256, "n": p["n"],
            "m": p["m"], "rate_floor": E1.rate_floor(p["m"]), "rate_label": E1.rate_label(PFA, p["m"]),
            "reported": True, "blocks_sha256": list(blocks_sha256),
            "injection_sha256": runs["named"]["injection_sha256"], "models": {}, "runs": {}}
    for k in MODELS:
        part["models"][k] = dict(model_record(p, ent[k]), carry=carry_of(p, k, ent[k]))
    part["models"]["matched"]["core_equals_stats_on_first_trials"] = bool(
        E3S.core_agrees(p, held, E3S.matched_blob(), ent["matched"]["scores"]))
    for k in ("v1", "named"):
        want = [int(v) for v in ent[k]["scores"][:E3S.CORE_CHECK * E3S.READS_PER_TRIAL].tolist()]
        part["models"][k]["core_equals_stats_on_first_trials"] = [r["score"] for r in runs[k]["core_reads"]] == want
        part["runs"][k] = run_record(p, runs[k])
    part["comparisons"] = {"named_vs_matched": compare_pair(p, ent["matched"], ent["named"], p["seed"]),
                           "named_vs_v1": compare_pair(p, ent["v1"], ent["named"], p["seed_v1"]),
                           "v1_vs_matched": compare_pair(p, ent["matched"], ent["v1"], p["seed"])}
    part["curve"], part["sums_held_to_the_learner"] = curve_rows(p, ent["matched"], held, x_train, train_sched, runs,
                                                                 order)
    part["blocks_disjoint"] = E3S.disjoint(spans) if spans is not None else None
    return part


# ------------------------------------------------------------------ the verdict

def holds(part):
    """The experiment's conditions at one station, but 'the part is the stated one' (`not_as_stated`)."""
    ms, runs = part["models"], part["runs"]
    ok = all(ms[k]["scores_exact"] and ms[k]["core_equals_stats_on_first_trials"] for k in MODELS)
    ok = ok and all(runs[k]["facts"]["flags"] == 0 for k in runs)
    ok = ok and all(c["comparison_refused"] is None and c["judge"] is not None for c in part["comparisons"].values())
    ok = ok and all(ms[k]["carry"]["alternate"]["carries"] for k in MODELS)
    return bool(ok)


def reading(part, which="named_vs_matched"):
    j = part["comparisons"][which]["judge"] if part.get("comparisons") else None
    return j["reading"] if j else None


def e3s_part(station):
    with open(os.path.join(E3S_RUN, "e3-%s.json" % station), encoding="utf-8") as f:
        return json.load(f)


def listing_hashes(station):
    return [e["payload_sha256"] for e in stream_of(station)["listing"]] if station != "short" else None


def not_as_stated(part, plan_for_=None, order_of=None, sets_of=None, hashes_of=None, e3s_of=None):
    """Why this part is not the experiment this file states: a list of reasons, empty when it is. What it takes on
    trust, stated: the counts and the judge's results; running the part again is the check for those."""
    reasons = []
    station = part.get("station")
    try:
        p = (plan_for_ or plan_for)(station)
        order = (order_of or committed_order)(station)
    except (ValueError, KeyError, E3WRefusal) as e:
        return ["part %s: %s" % (station, e)]
    want_k = int(Fraction(PFA) * p["m"])
    want_set = (sets_of or committed_set)(station)
    for name, want in (("plan", p), ("order", order), ("named", named_of(p, order)), ("profile", PROFILE),
                       ("pfa", PFA), ("z", Z), ("taps", TAPS), ("spec_sha256", C.SPEC_SHA256), ("n", p["n"]),
                       ("m", p["m"]), ("rate_label", E1.rate_label(PFA, p["m"])), ("reported", True),
                       ("injection_sha256", want_set.get("sha256") if want_set else "none committed"),
                       ("blocks_disjoint", None if station == "short" else p["e3s_training"] + 1 + p["held_out"])):
        if part.get(name, "missing") != want:
            reasons.append("part %s: %s is %r, the experiment's is %r" % (station, name, part.get(name, "missing"), want))
    want_hashes = (hashes_of or listing_hashes)(station)
    if want_hashes is not None and part.get("blocks_sha256") != want_hashes:
        reasons.append("part %s: its recordings are not the cut's listing of vectors/e3s/blocks.json" % station)
    for k in MODELS:
        m = (part.get("models") or {}).get(k) or {}
        for name, want in (("k", want_k), ("above", want_k), ("threshold_epoch", LEARNED_EPOCH)):
            if m.get(name) != want:
                reasons.append("part %s: the %s model's %s is %r, the experiment's is %r" % (station, k, name,
                                                                                         m.get(name), want))
        if m.get("blob_sha256") is None or m.get("blob_sha256") != blob_sha(m.get("coefficients")):
            reasons.append("part %s: the %s model's blob hash is not the hash of the coefficients it carries"
                           % (station, k))
    for k, o in (("v1", 0), ("named", order)):
        r = (part.get("runs") or {}).get(k) or {}
        u = r.get("update") or {}
        reasons += ["part %s: %s" % (station, x) for x in r.get("reasons", ["the run %s is missing" % k])]
        if r.get("order") != o or r.get("training_replay_differs") != 0:
            reasons.append("part %s: the %s run is at order %r with %r records not the statistics' before H"
                           % (station, k, r.get("order"), r.get("training_replay_differs")))
        probe = r.get("probe") or {}
        if not (probe.get("rank") == TAPS and probe.get("exact") and probe.get("equals_named")):
            reasons.append("part %s: the %s run's probe does not solve to its set: %r" % (station, k, probe))
        if u.get("coefficients") != ((part.get("models") or {}).get(k) or {}).get("coefficients"):
            reasons.append("part %s: the %s model read is not its run's set" % (station, k))
    if station != "short":
        e3s = (e3s_of or e3s_part)(station)
        ms = part.get("models") or {}
        if (ms.get("v1") or {}).get("coefficients") != e3s.get("coefficients"):
            reasons.append("part %s: v1.0's set is not E3S's named set" % station)
        if ((ms.get("v1") or {}).get("found"), (ms.get("matched") or {}).get("found")) != (e3s.get("found"),
                                                                                         e3s.get("base_found")):
            reasons.append("part %s: v1.0 and the matched filter do not count E3S's own found" % station)
    held_to = part.get("sums_held_to_the_learner") or {}
    if not held_to or not all(held_to.values()):
        reasons.append("part %s: the curve's sums are not the learner's own: %r" % (station, held_to))
    for which, c in (part.get("comparisons") or {}).items():
        j = c.get("judge") or {}
        seed = p["seed_v1"] if which == "named_vs_v1" else p["seed"]
        for name, want in (("m", p["m"]), ("k", want_k), ("n", p["n"]), ("blocks", p["held_out"]),
                           ("resamples", p["resamples"]), ("seed", seed), ("z", Z)):
            if j.get(name) != want:
                reasons.append("part %s, %s: the judge's %s is %r, the experiment's is %r" % (station, which, name,
                                                                                          j.get(name), want))
        base, other = which.split("_vs_")[1], which.split("_vs_")[0]
        counts = [j.get(x) for x in ("reference_found", "other_found", "reference_only", "other_only")]
        ms = part.get("models") or {}
        if not all(type(x) is int and x >= 0 for x in counts) or counts[1] != counts[0] - counts[2] + counts[3] \
                or counts[0] != (ms.get(base) or {}).get("found") or counts[1] != (ms.get(other) or {}).get("found"):
            reasons.append("part %s, %s: its counts do not add up: %r" % (station, which, counts))
        elif abs(j.get("cost", 0.0) - (counts[2] - counts[3]) / p["n"]) > 1e-12:
            reasons.append("part %s, %s: the judge's cost is not its counts'" % (station, which))
        if j and j.get("reading") != E3S.judge_reading(j):
            reasons.append("part %s, %s: the reading %r is not what its cost and se give" % (station, which,
                                                                                            j.get("reading")))
    return reasons


def report(parts, which=None):
    """Rule 5: the reported model is the named one at every station, made by a run that is the plan's at the part's
    order (no reason against it), and every station is reported. NOT_THE_NAMED_MODEL otherwise."""
    if which is not None:
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "%r was asked for; the model named before the run is the learner at "
                           "the station's committed order, at every station" % (which,))
    for pt in parts:
        r = (pt.get("runs") or {}).get("named") or {}
        if r.get("order") != pt.get("order") or r.get("reasons", ["no named run"]):
            raise LearnRefusal("NOT_THE_NAMED_MODEL", "part %s: its named run, at order %r, is not the plan's at order "
                               "%r: %s" % (pt.get("station"), r.get("order"), pt.get("order"),
                                           "; ".join(r.get("reasons", ["no named run"]))))
    stations = [pt["station"] for pt in parts]
    if sorted(stations) != sorted(RULE["stations"]):
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "the parts are of %s; every station of the rule, %s, is reported"
                           % (sorted(stations), RULE["stations"]))
    return [(pt["station"], reading(pt)) for pt in sorted(parts, key=lambda q: RULE["stations"].index(q["station"]))]


# ------------------------------------------------------------------ the commands: the order step, a part, the judge

def training_rows(station, lo, hi):
    """blocks.json's training blocks lo .. hi of a station, in order, each with its frames, as the cut lists them."""
    bf = W.e3s_rule()["block_frames"]
    blocks = W.read_json(W.BLOCKS_PATH)
    used = [u for s in blocks["stations"] if s["station"] == station for u in s["blocks_used"]]
    rows = [dict(u, frames=bf) for n in range(lo, hi + 1) for u in used if u["role"] == "training" and u["n"] == n]
    if len(rows) != hi - lo + 1:
        raise E3WRefusal("CASE_SET", "%s: blocks.json holds %d training blocks %d to %d" % (station, len(rows), lo, hi))
    return rows


def order_step(station, data):
    """Rule 7's step (A1, A2): the named blocks' set at each candidate order by the model's learner, each judged on
    training blocks 64 to 95 laid out as the held-out stretch, e0 at the station's amplitude, at its own threshold;
    the most found wins, a tie to the smaller order. Reads training blocks 64 to 127 and nothing else (rule 2)."""
    p = station_plan(station)
    sched = schedule_of(station)
    want = committed_set(station)
    j0, j1 = RULE["order"]["judged_on_training_blocks"]
    named_rows = [e for e in stream_of(station)["listing"] if e["role"] == "training"]
    judged_rows = training_rows(station, j0, j1)
    check_order_rows(named_rows + judged_rows)
    hashes = []
    x_named = read_stretch(named_rows, data, hashes)
    y = add_pulses(read_stretch(judged_rows, data, hashes), held_layout((j1 - j0 + 1) * p["block_frames"],
                                                                        want["amplitude_num"], want["amplitude_den"]))
    q = order_plan(j1 - j0 + 1, p["block_frames"])
    out = {"station": station, "n": q["n"], "m": q["m"], "spec_sha256": C.SPEC_SHA256, "blocks_sha256": hashes,
           "candidates": {}}
    found = {}
    for order in RULE["order"]["candidates"]:
        got = learner_run(p, order, x_named, sched, to=p["update"])
        u = the_update(got)
        coeffs = coefficients_of(u["blob"]) if u is not None else None
        row = {"counts": list(u["counts"]) if u else None, "refused": u["name"] if u else "NO_UPDATE",
               "law": None if not u or u["law"] is None else [list(a) for a in u["law"]],
               "weights": None if not u or u["weights"] is None else list(u["weights"]), "coefficients": coeffs,
               "blob_sha256": blob_sha(coeffs) if coeffs else None, "found": None, "threshold": None}
        if coeffs is not None:
            f, thr = found_on(q, y, coeffs)
            row.update(found=f, threshold=thr["threshold"], above=thr["above"], k=thr["k"])
            found[order] = f
        out["candidates"][str(order)] = row
        print("E3W order step, %s: order %d, %s" % (station, order, "found %d of %d at threshold %s"
                                                    % (row["found"], q["n"], row["threshold"])
                                                    if coeffs is not None else "no set, %s" % row["refused"]),
              flush=True)
    out["order"] = choose_order(found) if found else None
    print("E3W order step, %s: THE ORDER %s" % (station, out["order"]), flush=True)
    return out


def full_part(station, data, out=None, order_path=ORDER_PATH):
    """One station's part, as the full run makes it. Rule 7 first, before any recording is opened: the station's order
    is the committed one, an int of the candidates (`committed_order`), and the order file is the order step's under
    this definition (`order_file_reasons`); ORDER_SET otherwise. What it cannot see: the file's sum, which
    vectors/e3w/SHA256SUMS and the gate hold."""
    order = committed_order(station, order_path)
    with open(order_path, encoding="utf-8") as f:
        reasons = order_file_reasons(json.load(f))
    if reasons:
        raise E3WRefusal("ORDER_SET", "%s is not the order step's: %s" % (order_path, "; ".join(reasons)))
    p = station_plan(station)
    st = stream_of(station)
    sched = schedule_of(station)
    check_injection_set(station, sched)
    e3p = E3S.full_plan(station)
    want = committed_set(station)
    e3s_sched = E3S.schedule_for(e3p, want["amplitude_num"], want["amplitude_den"])
    E3S.check_injection_set(e3p, e3s_sched)                     # the curve's training records are E3S's committed
    hashes = []
    print("E3W full run, %s: order %d, %d frames" % (station, order, p["length"]), flush=True)
    x = read_stretch(st["listing"], data, hashes)
    head = x[:p["H"] + CORE_FRAMES]
    runs = {"v1": learner_run(p, 0, head, sched), "named": learner_run(p, order, head, sched)}
    held = add_pulses(x[p["H"]:], sched, p["H"])
    del x
    train_rows = training_rows(station, 0, p["e3s_training"] - 1)
    train_sched = [r for r in e3s_sched if r["index"] < e3p["A"]]
    x_train = add_pulses(read_stretch(train_rows, data), train_sched)
    part = evaluate(p, order, runs, held, x_train, train_sched, hashes, spans_of(station))
    part["e3s_training_blocks_sha256"] = [r["payload_sha256"] for r in train_rows]
    if out:
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            json.dump(part, f, indent=1)
            f.write("\n")
        print("wrote %s: %s" % (out, reading(part)))
    return part


def judge_parts(paths, out=print):
    parts = []
    for path in paths:
        with open(path, encoding="utf-8") as f:
            parts.append(json.load(f))
    return judge(parts, out)


def judge(parts, out=print):
    """The judge on parts as JSON reads them back: one line a fact, and 0 when the experiment held at every station."""
    out("E3W in software: profile %s, Pfa %.2f, z %.1f; the matched filter of e0, v1.0's learner and the whitening "
        "learner at each station's committed order" % (PROFILE, PFA, Z))
    ok = True
    for part in sorted(parts, key=lambda q: RULE["stations"].index(q["station"]) if q["station"] in RULE["stations"]
                       else 9):
        reasons = not_as_stated(part)
        held_ = holds(part) and not reasons
        ok = ok and held_
        ms = part["models"]
        out("  %s, order %s: found of %d, the matched filter %d, v1.0 %d, the named model %d; held: %s"
            % (part["station"], part["order"], part["n"], ms["matched"]["found"], ms["v1"]["found"],
               ms["named"]["found"], "yes" if held_ else "NO"))
        for which, c in part["comparisons"].items():
            j = c["judge"] or {}
            out("    %-16s cost %s, se %s, %s; on joins of four blocks se %s"
                % (which, "%+.5f" % j["cost"] if j else "none", "%.5f" % j["se"] if j else "none",
                   j.get("reading", "no reading"),
                   "%.5f" % c["judge_four_block_joins"]["se"] if c.get("judge_four_block_joins") else "none"))
        for k in MODELS:
            for s in ("alternate", "halves"):
                cc = ms[k]["carry"][s]
                out("    carry %-7s %-9s there %.5f of %.5f (%+.2f se), back %.5f (%+.2f se): %s"
                    % (k, s, cc["there"]["rate"], cc["there"]["stated"], cc["there"]["z_score"], cc["back"]["rate"],
                       cc["back"]["z_score"], "CARRIES" if cc["carries"] else "DOES NOT CARRY"))
        for row in part["curve"]:
            out("    %s %3d blocks, order %d: %s" % ("beyond the bound," if row["beyond_the_bound"] else "curve,",
                                                     row["training_blocks"], row["order"],
                                                     "refused %s" % row["refused"] if row["refused"] else
                                                     "the %s model's" % row["as"] if row["as"] else
                                                     "found %d, cost %+.5f, se %.5f, %s" % (row["found"], row["cost"],
                                                                                            row["se"], row["reading"])))
        for k in ("v1", "named"):
            u = part["runs"][k]["update"] or {}
            out("    the %s run: law %s, weights %s, probe %s" % (k, u.get("law"), u.get("weights"),
                                                                  part["runs"][k]["probe"]))
        for r in reasons:
            out("    NOT AS STATED: " + r)
    try:
        named = report(parts)
        out("  THE REPORTED READINGS, the named model against the matched filter at every station: %s"
            % ", ".join("%s %s" % (s, r) for s, r in named))
    except LearnRefusal as e:
        ok = False
        out("  THE REPORTED READINGS: refused, %s" % e)
    out("== E3W SOFTWARE: %s" % ("the experiment held at every station" if ok else "NOT HELD at every station"))
    return 0 if ok else 1


def main(argv):
    def value(flag):
        return argv[argv.index(flag) + 1] if flag in argv else None

    if "--judge" in argv:
        return judge_parts(argv[argv.index("--judge") + 1:])
    if "--order" in argv:
        stations = []
        for s in argv[argv.index("--order") + 1:]:
            if s.startswith("--"):
                break
            stations.append(s)
        if not stations or any(s not in RULE["stations"] for s in stations) or not value("--data"):
            print("REFUSED: --order takes stations of %s and --data <recordings>; it was given %s and %r"
                  % (RULE["stations"], stations, value("--data")))
            return 2
        got = {"what": "Each station's order for E3W's named model, chosen by vectors/e3w/rule.json's order rule from "
                       "training blocks 64 to 127 alone, by tests/test_e3w_experiment.py --order, before any full run",
               "spec_sha256": C.SPEC_SHA256, "stations": {}}
        for s in stations:
            got["stations"][s] = order_step(s, value("--data"))
        if value("--out"):
            with open(value("--out"), "w", encoding="utf-8", newline="\n") as f:
                json.dump(got, f, indent=1)
                f.write("\n")
        return 0 if all(v["order"] is not None for v in got["stations"].values()) else 1
    if "--full" in argv:
        full_part(value("--full"), value("--data"), value("--out"))
        return 0
    print(__doc__)
    return 2


# ------------------------------------------------------------------ the short form's part, made once

def short_recordings(folder):
    """The short form's stream written as recordings, in the stream's order (training 0 to 31, calibration 63 as the
    gap, held-out 0 to 127), each by e3prep.py's numpy writer of the model's format, and their rows as the cut lists a
    station's."""
    used, _figures = short_blocks()
    bf = SHORT_RULE["block_frames"]
    gap = SHORT_RULE["gap_calibration_block"]
    order = [("training", n, e) for n, e in enumerate(used["training"])] + \
        [("calibration", gap, used["calibration"][gap])] + [("held_out", n, e) for n, e in enumerate(used["held_out"])]
    os.makedirs(os.path.join(folder, "short"), exist_ok=True)
    rows = []
    for k, (role, n, e) in enumerate(order):
        name = "short/%s-%03d.und" % (role, n)
        with open(os.path.join(folder, name), "wb") as f:
            f.write(e3prep.recording_bytes(e["x"]))
        rows.append({"file": name, "payload_sha256": hashlib.sha256(e3prep.payload(e["x"])).hexdigest(), "role": role,
                     "n": n, "first": k * bf, "frames": bf})
    return rows


_made = {}


def short_made(folder):
    """The short form's part and what made it, once a session: its recordings, its two runs, its held-out stretch."""
    if "part" not in _made:
        p = short_plan()
        order = committed_order("short")
        rows = short_recordings(folder)
        sched = schedule_of("short")
        hashes = []
        x = read_stretch(rows, folder, hashes)
        head = x[:p["H"] + CORE_FRAMES]
        runs = {"v1": learner_run(p, 0, head, sched), "named": learner_run(p, order, head, sched)}
        held = add_pulses(x[p["H"]:], sched, p["H"])
        train_sched = [r for r in sched if r["index"] < p["update"]]
        x_train = add_pulses(x[:p["update"]], train_sched)
        part = evaluate(p, order, runs, held, x_train, train_sched, hashes)
        _made.update(part=part, runs=runs, rows=rows, folder=folder, x=x, held=held, sched=sched, plan=p,
                     x_train=x_train, train_sched=train_sched)
    return _made


@pytest.fixture(scope="module")
def short(tmp_path_factory):
    return short_made(str(tmp_path_factory.mktemp("e3w-short")))


# ------------------------------------------------------------------ the setup

def test_e3w_experiment_the_short_forms_noise_is_its_own_stream_far_from_every_known_seed():
    seed = SHORT_RULE["noise"]["seed"]
    assert len(set(KNOWN_SEEDS)) == len(KNOWN_SEEDS) == 31 and seed not in KNOWN_SEEDS
    print("E3W short form's noise seed %d: %d words of the generator from the nearest known seed's stream (2^57 = %d)"
          % (seed, apart(seed, KNOWN_SEEDS), 1 << 57))
    assert apart(seed, KNOWN_SEEDS) > 1 << 57
    lay = W.short_layout()
    assert (lay["E"], lay["c"], lay["H"], lay["L"]) == (524288, 532480, 540672, 2637824)
    assert SHORT_RULE["order"] == 2 and tuple(SHORT_RULE["noise"]["law"]) == (734, -361, 400, 167943, 1000)


def test_e3w_experiment_every_seed_a_part_draws_is_e3ws_and_a_shared_one_draws_other_blocks_or_another_generator():
    """Every seed a part's plan hands a draw: its comparisons' (one against the matched filter, which every comparison
    against it takes, the curve's among them; one against v1.0) and its six carries'; and the short form's noise. Each
    is one of E3W's (tests/test_e3w_prediction.py's ALL_SEEDS, which no other file under its SEED_TOPS holds). A seed
    two draws share is either two parts' (numpy's generator on two stations' own blocks: the same block positions
    drawn in each, and no figure joins stations) or, once, the short form's noise (the model's generator) and its
    named model's carry by halves (numpy's): the generators differ."""
    import test_e3w_prediction as P
    noise = SHORT_RULE["noise"]["seed"]
    uses = {noise: [("short", "noise, the model's generator")]}
    for name in RULE["stations"] + ["short"]:
        p = plan_for(name)
        uses.setdefault(p["seed"], []).append((name, "against the matched filter"))
        uses.setdefault(p["seed_v1"], []).append((name, "against v1.0"))
        for m in MODELS:
            for split, off in (("alternate", 0), ("halves", 4)):
                uses.setdefault(p["carry_seed"] + CARRY_OFFSET[m] + off, []).append((name, "carry %s %s" % (m, split)))
    shared = {s: u for s, u in sorted(uses.items()) if len(u) > 1}
    for s, u in shared.items():
        print("E3W seed %d is drawn by %s" % (s, u))
    assert set(uses) <= P.ALL_SEEDS and len(uses) == 21
    for s, u in shared.items():
        if s == noise:
            assert sorted(u) == [("short", "carry named halves"), ("short", "noise, the model's generator")]
        else:
            assert len({n for n, _w in u}) == len(u), "seed %d drawn twice inside one part: %s" % (s, u)
    assert uses[2026121034] == [("MPP", "carry matched halves"), ("HDH", "carry named alternate"),
                                ("SRN", "carry v1 alternate"), ("short", "carry matched alternate")]


# ------------------------------------------------------------------ rule 1

def test_gate_comparison_rules__e3w_rule_1_every_injection_set_is_the_committed_one_by_three_implementations():
    sets = committed_sets()
    for station in RULE["stations"]:
        st = W.stream(station)
        want = sets["stations"][station]
        sched = W.schedule(st, want["amplitude_num"], want["amplitude_den"])
        rows = [(t["index"], t["amplitude_num"], t["amplitude_den"]) for t in sched]
        three = (W.digest(sched), e3sets.digest(rows), E1.independent_digest(sched), records.digest("truth", sched))
        assert len(set(three)) == 1 and three[0] == (want["sha256"], want["records"]), station
        assert check_injection_set(station, sched) == want["sha256"]
    used, figures = short_blocks()
    print("E3W short form: E3S's rule on its own calibration blocks gives %d/%d, H %d; committed %d/%d"
          % (figures["amplitude_num"], figures["amplitude_den"], figures["H"], sets["short"]["amplitude_num"],
             sets["short"]["amplitude_den"]))
    assert figures["refused"] is None and {r: len(v) for r, v in used.items()} == SHORT_RULE["use"]
    assert (figures["amplitude_num"], figures["amplitude_den"]) == SHORT_AMPLITUDE == \
        (sets["short"]["amplitude_num"], sets["short"]["amplitude_den"])
    sched = short_schedule(*SHORT_AMPLITUDE)
    rows = [(t["index"], t["amplitude_num"], t["amplitude_den"]) for t in sched]
    assert W.digest(sched) == e3sets.digest(rows) == E1.independent_digest(sched) == records.digest("truth", sched) \
        == (sets["short"]["sha256"], sets["short"]["records"])
    assert check_injection_set("short", sched) == sets["short"]["sha256"]


def test_control_comparison_rules__e3w_rule_1_a_schedule_not_the_committed_set_is_refused():
    st = W.stream("HDH")
    want = committed_set("HDH")
    sched = W.schedule(st, want["amplitude_num"], want["amplitude_den"])
    planted = {
        "one amplitude moved by one": [dict(t, amplitude_num=t["amplitude_num"] + (1 if i == 5000 else 0))
                                       for i, t in enumerate(sched)],
        "one index moved by a frame": [dict(t, index=t["index"] + (1 if i == 20000 else 0)) for i, t in enumerate(sched)],
        "the last record dropped": sched[:-1],
        "E3S's own schedule on these blocks, at E3S's indexes": [dict(t, index=W.in_e3s(st, t["index"])) for t in sched],
        "another station's amplitude": W.schedule(st, committed_set("SRN")["amplitude_num"], want["amplitude_den"]),
    }
    seen = {}
    for name, s in planted.items():
        with pytest.raises(LearnRefusal) as e:
            check_injection_set("HDH", s)
        seen[name] = e.value.name
    with pytest.raises(LearnRefusal) as e:
        check_injection_set("PAS", sched)
    seen["a part with no committed set"] = e.value.name
    print("E3W rule 1's control: %s" % seen)
    assert set(seen.values()) == {"INJECTION_SET"} and len(seen) == 6


# ------------------------------------------------------------------ the short form's known answer

def test_e3w_experiment_the_short_forms_known_answer_is_the_statistics_figure():
    _used, figures = short_blocks()
    injected = [int(v) for v in figures["injected"]]
    fig = SC.figure(0.01, injected, [SC.NAMED.colour])
    got = {k: worked(fig[k]) for k in SHORT_FIGURES}
    print("E3W short form, the statistics at %d/%d in E2K's colour: %s" % (figures["amplitude_num"],
                                                                         figures["amplitude_den"], got))
    assert got == SHORT_FIGURES
    assert got["pd_whitened"] - got["pd_matched"] > 0.39, "the whitening has something to do in this colour"
    x = short_noise()
    print("E3W short form's samples: %d frames, min %d, max %d, sd %.1f" % (len(x), x.min(), x.max(), x.std()))
    assert abs(float(x.std()) - float(SC.marginal_variance(SC.NAMED.colour)) ** 0.5) < 15


# ------------------------------------------------------------------ the order step's rule

def test_e3w_experiment_the_order_rule_counts_as_the_judge_does_and_takes_the_set_that_finds_more():
    """The rule's machinery on the short form's 64 calibration blocks of colour, standing for blocks 64 to 95 (m 12,288,
    so that the threshold has its 100 crossings), with two sets whose order is known: the whitened filter (the
    colour's best) against the matched filter."""
    used, figures = short_blocks()
    bf = SHORT_RULE["block_frames"]
    p = order_plan(len(used["calibration"]), bf)
    injected = [int(v) for v in figures["injected"]]
    assert injected == list(inject.scaled_pulse(C.PULSE_IDS["e0"], *SHORT_AMPLITUDE)), "E3S's rule's pulse, the model's"
    y = add_pulses(np.concatenate([e["x"] for e in used["calibration"]]), held_layout(p["length"], *SHORT_AMPLITUDE))
    sets = {"matched": e3prep.matched_coefficients(),
            "whitened": weights.quantise(SC.whitened_coefficients(injected, [SC.NAMED.colour], exact=True))}
    found = {}
    for name, h in sets.items():
        f, thr = found_on(p, y, h)
        w = y.astype(np.int64)
        ends = np.arange(TAPS - 1, len(w), TAPS)
        scores = np.stack([w[ends - (TAPS - 1) + k] for k in range(TAPS)], axis=1) @ np.array(h, dtype=np.int64)
        free, at = scores.reshape(-1, 4)[:, :3].ravel(), scores.reshape(-1, 4)[:, 3]
        assert int((free > thr["threshold"]).sum()) == thr["k"] == p["m"] // 100, "k of the m free reads above it"
        assert int((at > thr["threshold"]).sum()) == f, "the judge's count, in integers by other code"
        found[name] = f
    print("E3W order rule on %d coloured blocks (n %d, m %d): found %s" % (p["held_out"], p["n"], p["m"], found))
    assert found["whitened"] > found["matched"]
    assert choose_order({1: found["whitened"], 2: found["matched"]}) == 1
    assert choose_order({1: found["matched"], 2: found["whitened"]}) == 2
    assert choose_order({1: 300, 2: 300}) == 1, "a tie goes to the smaller order"


def test_control_comparison_rules__e3w_rule_2_the_order_step_handed_a_block_it_does_not_read_is_refused():
    blocks = W.read_json(W.BLOCKS_PATH)
    rows = [u for s in blocks["stations"] if s["station"] == "HDH" for u in s["blocks_used"]]
    allowed = [u for u in rows if u["role"] == "training" and 64 <= u["n"] <= 127]
    assert check_order_rows(allowed) == 64
    planted = {
        "a held-out block": [u for u in rows if u["role"] == "held_out" and u["n"] == 0],
        "held-out block 100, numbered inside 64 to 127": [u for u in rows if u["role"] == "held_out" and u["n"] == 100],
        "training block 63": [u for u in rows if u["role"] == "training" and u["n"] == 63],
        "the gap's calibration block": [u for u in rows if u["role"] == "calibration" and u["n"] == 15],
        # E3S has no training block above 127; this row is made for the plant, so that only the bound refuses it
        "training block 128, above the bound": [dict(u, n=128) for u in allowed if u["n"] == 127],
    }
    seen = {}
    for name, extra in planted.items():
        assert len(extra) == 1
        with pytest.raises(LearnRefusal) as e:
            check_order_rows(allowed + extra)
        seen[name] = e.value.name
        assert "was handed %s block %d" % (extra[0]["role"], extra[0]["n"]) in str(e.value), "the block is named"
    for name, found in (("order 0, v1.0's learner", {0: 9, 1: 5}), ("order 3, above the bound", {1: 5, 3: 9})):
        with pytest.raises(LearnRefusal) as e:
            choose_order(found)
        seen[name] = e.value.name
    print("E3W order step's refusals: %s" % seen)
    assert seen == {"a held-out block": "TRAINED_ON", "held-out block 100, numbered inside 64 to 127": "TRAINED_ON",
                    "training block 63": "TRAINED_ON", "the gap's calibration block": "TRAINED_ON",
                    "training block 128, above the bound": "TRAINED_ON",
                    "order 0, v1.0's learner": "NOT_THE_NAMED_MODEL", "order 3, above the bound": "NOT_THE_NAMED_MODEL"}


# ------------------------------------------------------------------ rule 6, on recordings made here

RECORDING_FRAMES = 2048


def made_recordings(folder, count=3):
    """`count` recordings of the short form's colour, RECORDING_FRAMES frames each, written under `folder` as E3's
    recordings are (station/role-nnn.und), and their rows as blocks.json and the cut's listing hold them."""
    x = short_noise()
    rows = []
    os.makedirs(os.path.join(folder, "TST"), exist_ok=True)
    for i in range(count):
        samples = [int(v) for v in x[i * RECORDING_FRAMES:(i + 1) * RECORDING_FRAMES]]
        name = "TST/held_out-%03d.und" % i
        with open(os.path.join(folder, name), "wb") as f:
            f.write(source.recording(PROFILE, [(v,) for v in samples]))
        rows.append({"file": name, "payload_sha256": hashlib.sha256(e3prep.payload(samples)).hexdigest(),
                     "frames": RECORDING_FRAMES, "samples": samples})
    return rows


def rewrite(folder, row, samples, keep_header=False):
    """Write `samples` into `row`'s file: made again whole, or with the old header kept over the new payload."""
    path = os.path.join(folder, row["file"])
    data = source.recording(PROFILE, [(v,) for v in samples])
    if keep_header:
        with open(path, "rb") as f:
            data = f.read()[:source.HEADER_BYTES] + data[source.HEADER_BYTES:]
    with open(path, "wb") as f:
        f.write(data)


def test_gate_comparison_rules__e3w_rule_6_every_recording_read_is_blocks_jsons(tmp_path):
    rows = made_recordings(str(tmp_path))
    for r in rows:
        with open(os.path.join(str(tmp_path), r["file"]), "rb") as f:
            assert hashlib.sha256(f.read()[source.HEADER_BYTES:]).hexdigest() == r["payload_sha256"], \
                "the payload's hash, as blocks.json holds it, is the hash of the file's bytes after its header"
    hashes = []
    frames = list(replayed_checked(rows, str(tmp_path), hashes))
    assert [f[0] for f in frames] == [v for r in rows for v in r["samples"]]
    assert hashes == [r["payload_sha256"] for r in rows]
    for station in RULE["stations"]:
        listing = W.stream(station)["listing"]
        assert all(set(e) >= {"file", "payload_sha256", "frames"} and e["file"].startswith(station + "/")
                   for e in listing), "the reader takes the cut's listing as it is"
    print("E3W rule 6: %d recordings of %d frames read, each payload blocks.json's" % (len(rows), RECORDING_FRAMES))


def test_control_comparison_rules__e3w_rule_6_a_recording_not_blocks_jsons_is_refused_before_a_frame(tmp_path):
    seen, handed = {}, {}

    def plant(name, change):
        folder = str(tmp_path / ("p%d" % len(seen)))
        rows = made_recordings(folder)
        target = change(folder, rows)
        got = []
        with pytest.raises((E3WRefusal, Refusal)) as e:
            for f in replayed_checked(rows, folder):
                got.append(f)
        seen[name] = e.value.name
        handed[name] = len(got)
        assert target in str(e.value) or e.value.name == "REPLAY_HASH", "the refusal names the file"
        assert len(got) == RECORDING_FRAMES * rows.index([r for r in rows if r["file"] == target][0]), \
            "no frame of the refused recording, nor of any after it, is handed on"

    # C1: a training block's file carrying another committed block's payload.
    plant("C1, the file carries the next block's payload",
          lambda d, rows: rewrite(d, rows[1], rows[2]["samples"]) or rows[1]["file"])
    # C3 (a): one sample changed, the header's hash as it was.
    plant("C3 (a), one sample changed, the header as it was",
          lambda d, rows: rewrite(d, rows[0], rows[0]["samples"][:9] + [rows[0]["samples"][9] + 1] +
                                  rows[0]["samples"][10:], keep_header=True) or rows[0]["file"])
    # C3 (b): one sample changed, the recording made again.
    plant("C3 (b), one sample changed, made again",
          lambda d, rows: rewrite(d, rows[2], rows[2]["samples"][:1000] + [rows[2]["samples"][1000] - 1] +
                                  rows[2]["samples"][1001:]) or rows[2]["file"])
    plant("the recording one frame short, made again",
          lambda d, rows: rewrite(d, rows[1], rows[1]["samples"][:-1]) or rows[1]["file"])
    print("E3W rule 6's control: %s; frames handed on before each refusal %s" % (seen, handed))
    assert seen == {"C1, the file carries the next block's payload": "RECORDING_SET",
                    "C3 (a), one sample changed, the header as it was": "REPLAY_HASH",
                    "C3 (b), one sample changed, made again": "RECORDING_SET",
                    "the recording one frame short, made again": "RECORDING_SET"}


# ------------------------------------------------------------------ the short form: the instruments

def test_e3w_experiment_the_numpy_injection_is_the_models_injector():
    x = short_noise()[:CORE_FRAMES + 4096].astype(np.int16)
    sched = held_layout(len(x) - 64, *SHORT_AMPLITUDE)
    stream, _truth = inject.inject(PROFILE, ((int(v),) for v in x), sched, len(x))
    want = [f[0] for f in stream]
    assert add_pulses(x, sched).tolist() == want
    assert add_pulses(x[100:], sched, 100).tolist() == want[100:], "a stretch from the stream's frame 100"
    with pytest.raises(Refusal) as e:
        add_pulses(x[:200], held_layout(200, *SHORT_AMPLITUDE))
    assert e.value.name == "INJECT_PAST_END"
    with pytest.raises(Refusal) as e:
        add_pulses(np.full(256, 32000, dtype=np.int16), held_layout(256, 4, 1))
    assert e.value.name == "INJECT_RANGE"


def test_e3w_experiment_the_short_forms_runs_are_the_plans_and_their_sums_the_learners(short):
    part, runs, p = short["part"], short["runs"], short["plan"]
    for k, o in (("v1", 0), ("named", SHORT_RULE["order"])):
        r = part["runs"][k]
        print("E3W short form, the %s run: %s; training replay differs %d; probe %s; law %s, weights %s"
              % (k, r["facts"]["updates"], r["training_replay_differs"], r["probe"], r["update"]["law"],
                 r["update"]["weights"]))
        assert r["reasons"] == [] and r["order"] == o and r["training_replay_differs"] == 0
        assert r["probe"]["rank"] == TAPS and r["probe"]["exact"] and r["probe"]["equals_named"]
    print("E3W short form, the sums held to the learner: %s" % part["sums_held_to_the_learner"])
    assert part["sums_held_to_the_learner"] == {"counts": True, "difference": True, "lags_0_to_order_max": True,
                                                "set_order_0": True, "set_order_2": True}
    u0, u2 = the_update(runs["v1"]), the_update(runs["named"])
    assert u0["lags"] == u2["lags"] and u0["difference"] == u2["difference"], "the order changes the set, not the sums"
    named_blocks = [r for r in part["curve"] if r["training_blocks"] == p["named_blocks"]]
    assert [r["order"] for r in named_blocks] == list(CURVE_ORDERS + BEYOND)
    trainer_set = coefficients_of(handover.candidate_blob(PROFILE, E3S.learner_of(short["x_train"], dict(
        p, A=p["update"], training=p["named_blocks"]), p["named_blocks"], short["train_sched"]).weights()))
    assert run_coefficients(runs["v1"]) == trainer_set, "v1.0's set: the trainer's hand-over of the same windows"


def test_gate_statistics__e3w_the_short_form_whitens_in_e2ks_colour_and_v1_reaches_the_matched_filter(short):
    part, p = short["part"], short["plan"]
    reasons = not_as_stated(part)
    for r in reasons:
        print("  NOT AS STATED: " + r)
    assert reasons == [] and holds(part)
    ms = part["models"]
    figures = {k: (ms[k]["found"], ms[k]["found"] / p["n"]) for k in MODELS}
    cmp_ = {w: (c["judge"]["cost"], c["judge"]["se"], c["judge"]["reading"]) for w, c in part["comparisons"].items()}
    print("E3W short form: found %s; %s; the named model's law %s" % (figures, cmp_,
                                                                      part["runs"]["named"]["update"]["law"]))
    assert cmp_["named_vs_matched"][2] == "AHEAD" and cmp_["named_vs_v1"][2] == "AHEAD"
    assert cmp_["v1_vs_matched"][2] == "REACHES"
    for k, claim, rival in (("named", "d_whitened", "d_matched"), ("v1", "d_matched", "d_whitened"),
                            ("matched", "d_matched", "d_whitened")):
        pfa_effective = (ms[k]["k"] + 1) / (p["m"] + 1)        # stats.recovery's, as check_whitened asks with m
        check = SC.check_whitened(ms[k]["found"], p["n"], pfa_effective, SHORT_FIGURES[claim], SHORT_FIGURES[rival],
                                  p["m"])
        print("E3W short form, %s against the statistics' %s: %s" % (k, claim, check))
        assert check["inside"], "%s is not inside the statistics' figure for %s" % (k, claim)


def test_e3w_experiment_the_orders_beyond_the_bound_are_made_by_the_models_own_law_or_refused_by_name(short):
    rows = [r for r in short["part"]["curve"] if r["beyond_the_bound"]]
    for r in rows:
        print("E3W short form beyond the bound, order %d: %s" % (r["order"], "refused %s" % r["refused"]
                                                                if r["refused"] else "found %d, cost %+.5f, %s, law %s"
                                                                % (r["found"], r["cost"], r["reading"], r["law"])))
    assert [r["order"] for r in rows] == list(BEYOND)
    assert all((r["refused"] is None) == (r["coefficients"] is not None) for r in rows)
    assert all(r["refused"] in (None, "WHITEN_LAW") for r in rows)
    assert all(len(r["law"][0]) == r["order"] for r in rows if r["law"])


# ------------------------------------------------------------------ the short form: rules 2 to 5 and 7

def test_gate_comparison_rules__e3w_rule_2_every_figure_is_read_from_the_held_out_stretch(short):
    part, p = short["part"], short["plan"]
    for k in ("v1", "named"):
        f = part["runs"][k]["facts"]
        assert f["last_window_judged_at"] == p["update"] < p["H"] and f["epoch_starts"] == p["commit"]
    m = model_entry(p, "named", part["models"]["named"]["coefficients"], short["held"])
    assert min(r["index"] for r in m["entry"]["free"]) == p["H"] + TAPS - 1


def test_control_comparison_rules__e3w_rule_2_a_figure_before_h_or_an_update_after_e_is_refused(short):
    part, p, runs = short["part"], short["plan"], short["runs"]
    m = model_entry(p, "named", part["models"]["named"]["coefficients"], short["held"])
    free, at = E3S.split(p, E1.records_from(p, m["scores"], LEARNED_EPOCH))
    free[0] = dict(free[0], index=p["H"] - 1)                       # a read of the gap, the frame before H
    with pytest.raises(LearnRefusal) as e:
        E1.entry("named", free, at, p["A"])
    seen = {"records before H": e.value.name}
    facts = dict(run_facts(p, runs["named"]), updates=[[p["H"] + TAPS, 4096, 4096, 2, "made", None]],
                 last_window_judged_at=p["H"] + TAPS)
    seen["an update after the training's end"] = run_reasons(p, 2, facts)
    print("E3W rule 2's control: %s" % seen)
    assert seen["records before H"] == "TRAINED_ON" and len(seen["an update after the training's end"]) == 2


def test_gate_comparison_rules__e3w_rule_3_each_model_has_its_own_threshold_and_the_same_rate(short):
    part, p = short["part"], short["plan"]
    k = int(Fraction(PFA) * p["m"])
    assert all(part["models"][m]["k"] == part["models"][m]["above"] == k for m in MODELS)
    assert len({part["models"][m]["threshold"] for m in MODELS}) == 3
    assert all(c["comparison_refused"] is None for c in part["comparisons"].values())


def test_control_comparison_rules__e3w_rule_3_a_comparison_at_an_equal_threshold_is_refused(short):
    part, p = short["part"], short["plan"]
    base = model_entry(p, "matched", part["models"]["matched"]["coefficients"], short["held"])
    other = model_entry(p, "named", part["models"]["named"]["coefficients"], short["held"])
    other["entry"] = dict(other["entry"], threshold=dict(base["entry"]["threshold"]))
    other["entry"]["hits"] = np.array([r["score"] > base["entry"]["threshold"]["threshold"]
                                       for r in E3S.split(p, E1.records_from(p, other["scores"], LEARNED_EPOCH))[1]])
    got = compare_pair(p, base, other, p["seed"])
    print("E3W rule 3's control: the named model at the matched filter's threshold: %s" % got["comparison_refused"])
    assert got["comparison_refused"] == "UNEQUAL_FALSE_ALARM_RATE"


def test_control_comparison_rules__e3w_rules_4_5_and_7_a_part_changed_after_its_run_is_not_as_stated(short):
    """Each field `not_as_stated` holds, moved alone in the short form's part after its run: the count of reasons it
    gives; a flag raised in the named run, which `holds` refuses; v1.0 reported, and a station left out."""
    part = json.loads(json.dumps(short["part"]))
    hashes = short["part"]["blocks_sha256"]
    gap = [r["role"] for r in short["rows"]].index("calibration")
    assert not_as_stated(part) == [] and not_as_stated(part, hashes_of=lambda s: hashes) == [] and holds(part)
    assert part["comparisons"]["named_vs_matched"]["judge"]["reading"] == "AHEAD"

    def judge_of(q, which):
        return q["comparisons"][which]["judge"]
    planted = {
        "a counted rate labelled an extrapolation": lambda q: q.update(rate_label="EXTRAPOLATION"),
        "a coefficient of the named set moved after its hash": lambda q: q["models"]["named"]["coefficients"].__setitem__(
            5, q["models"]["named"]["coefficients"][5] + 1),
        "another order reported": lambda q: q.update(order=1),
        "the gap's block not the listing's: training block 0's read in its place": lambda q: q["blocks_sha256"].__setitem__(
            gap, q["blocks_sha256"][0]),
        "the last held-out recording not read": lambda q: q.update(blocks_sha256=q["blocks_sha256"][:-1]),
        "a judge's count moved": lambda q: judge_of(q, "named_vs_matched").__setitem__(
            "other_found", judge_of(q, "named_vs_matched")["other_found"] + 1),
        "the probe on 63 records": lambda q: q["runs"]["named"]["probe"].__setitem__("rank", TAPS - 1),
        "the training replay one record differing": lambda q: q["runs"]["named"].__setitem__("training_replay_differs", 1),
        "a reading not its cost and se's": lambda q: judge_of(q, "named_vs_matched").__setitem__("reading", "REACHES"),
        "another injection set": lambda q: q.update(injection_sha256="0" * 64),
        "another definition": lambda q: q.update(spec_sha256="0" * 64),
        "the judge's seed moved": lambda q: judge_of(q, "named_vs_v1").__setitem__(
            "seed", judge_of(q, "named_vs_v1")["seed"] + 1),
    }
    seen, said = {}, {}
    for name, plant in planted.items():
        q = json.loads(json.dumps(part))
        plant(q)
        said[name] = not_as_stated(q, hashes_of=lambda s: hashes)
        seen[name] = len(said[name])
    flagged = json.loads(json.dumps(part))
    flagged["runs"]["named"]["facts"]["flags"] = 1
    seen["a flag raised in the named run, by holds"] = (len(not_as_stated(flagged)), holds(flagged))
    with pytest.raises(LearnRefusal) as e:
        report([part], "v1")
    seen["v1.0 reported"] = e.value.name
    with pytest.raises(LearnRefusal) as e:
        report([dict(part, station=s) for s in RULE["stations"][:3]])
    seen["a station left out"] = e.value.name
    for name, r in said.items():
        print("E3W rules 4, 5 and 7's control, %s: %s" % (name, r))
    print("E3W rules 4, 5 and 7's control: reasons %s" % seen)
    assert seen == {
        "a counted rate labelled an extrapolation": 1,
        "a coefficient of the named set moved after its hash": 2,
        "another order reported": 1,
        "the gap's block not the listing's: training block 0's read in its place": 1,
        "the last held-out recording not read": 1,
        "a judge's count moved": 1,
        "the probe on 63 records": 1,
        "the training replay one record differing": 1,
        "a reading not its cost and se's": 1,
        "another injection set": 1,
        "another definition": 1,
        "the judge's seed moved": 1,
        "a flag raised in the named run, by holds": (0, False),
        "v1.0 reported": "NOT_THE_NAMED_MODEL",
        "a station left out": "NOT_THE_NAMED_MODEL",
    }


def test_control_comparison_rules__e3w_rule_7_a_full_run_refuses_an_order_not_committed(tmp_path, monkeypatch):
    """`committed_order` refuses each order not committed, an int of the candidates; and `full_part` refuses an order
    file not the step's, and each of those, before it opens a recording: its reader is replaced by one that fails the
    test if called. With the committed file it reaches the reader (the replacement is on its path)."""
    path = str(tmp_path / "order.json")
    seen = {}
    for name, body in (("no file", None), ("the station missing", {"stations": {}}),
                       ("order 0", {"stations": {"HDH": {"order": 0}}}), ("order 3", {"stations": {"HDH": {"order": 3}}}),
                       ("order 2 as text", {"stations": {"HDH": {"order": "2"}}}),
                       ("order true, which equals 1", {"stations": {"HDH": {"order": True}}}),
                       ("order 1.0, which equals 1", {"stations": {"HDH": {"order": 1.0}}})):
        if body is not None:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(body, f)
        with pytest.raises(E3WRefusal) as e:
            committed_order("HDH", path if body is not None else str(tmp_path / "none.json"))
        seen[name] = e.value.name
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"stations": {"HDH": {"order": 1}}}, f)
    print("E3W rule 7's control: %s; a committed order 1 reads %d" % (seen, committed_order("HDH", path)))
    assert seen == {k: "ORDER_SET" for k in seen} and len(seen) == 7 and committed_order("HDH", path) == 1

    class Opened(Exception):
        pass
    opened = []

    def reader(rows, data, hashes=None):
        opened.append(data)
        raise Opened("a recording was opened")
    monkeypatch.setitem(globals(), "read_stretch", reader)
    data = str(tmp_path / "no-recordings")
    with open(ORDER_PATH, encoding="utf-8") as f:
        committed = json.load(f)
    other = json.loads(json.dumps(committed))
    other["stations"]["HDH"]["order"] = [o for o in RULE["order"]["candidates"] if o != committed["stations"]["HDH"]
                                         ["order"]][0]
    full = {}
    for name, body in (("no order file", None), ("HDH's order the other candidate", other),
                       ("HDH at order 3", {"stations": {"HDH": {"order": 3}}}),
                       ("the file another definition's", dict(committed, spec_sha256="0" * 64))):
        if body is not None:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(body, f)
        with pytest.raises(E3WRefusal) as e:
            full_part("HDH", data, order_path=path if body is not None else str(tmp_path / "none.json"))
        full[name] = e.value.name
    print("E3W rule 7's control, the full run: %s; recordings opened %s" % (full, opened))
    assert full == {k: "ORDER_SET" for k in full} and len(full) == 4 and opened == []
    with pytest.raises(Opened):
        full_part("HDH", data)
    assert opened == [data], "with the committed order file the full run reaches its reader"


def test_control_comparison_rules__e3w_v1s_set_not_e3s_named_set_and_counts_not_e3s_are_not_as_stated(short):
    part = json.loads(json.dumps(short["part"]))
    part["station"] = "HDH"
    v1 = part["models"]["v1"]
    same = {"coefficients": v1["coefficients"], "found": v1["found"], "base_found": part["models"]["matched"]["found"]}
    moved = dict(same, coefficients=[c + (1 if i == 7 else 0) for i, c in enumerate(v1["coefficients"])])
    recount = dict(same, found=same["found"] + 1)

    def says(e3s):
        return [r for r in not_as_stated(part, plan_for_=lambda s: short["plan"], order_of=lambda s: 2,
                                         sets_of=lambda s: committed_set("short"), hashes_of=lambda s: None,
                                         e3s_of=lambda s: e3s) if "E3S" in r]
    seen = {"as E3S's": says(same), "one tap moved (C12)": says(moved), "a count moved": says(recount)}
    print("E3W v1.0 against E3S's committed part: %s" % seen)
    assert seen["as E3S's"] == [] and len(seen["one tap moved (C12)"]) == 1 and len(seen["a count moved"]) == 1


def test_e3w_experiment_the_order_steps_runs_over_the_training_alone_make_the_full_runs_sets(short):
    """The order step's learner, run over frames 0 .. E - 1 and nothing after, makes at each candidate order the set the
    learner's whole run makes at that order: the named run's at the short form's order, and the curve's (the sums the
    learner holds, through model.whiten) at the other."""
    p, part = short["plan"], short["part"]
    curve = {r["order"]: r["coefficients"] for r in part["curve"] if r["training_blocks"] == p["named_blocks"]}
    seen = {}
    for order in RULE["order"]["candidates"]:
        got = learner_run(p, order, short["x"][:p["update"]], short["sched"], to=p["update"])
        u = the_update(got)
        seen[order] = (list(u["counts"]), u["order"], u["name"], len(got["head"]["index"]))
        assert coefficients_of(u["blob"]) == (run_coefficients(short["runs"]["named"])
                                              if order == SHORT_RULE["order"] else curve[order])
    print("E3W the order step's runs on the short form: %s" % seen)
    assert seen == {o: ([p["named_records"]] * 2, o, None, p["update"]) for o in RULE["order"]["candidates"]}


def test_control_comparison_rules__e3w_rule_5_a_run_whose_training_is_a_block_short_is_not_the_named_model(short):
    """C2: the update named a block early, so its set is of the training stretch less its last block. The run's
    reasons against the plan, each carried into the part's NOT AS STATED; and `report` refuses the part,
    NOT_THE_NAMED_MODEL, naming its station and the reasons."""
    p, bf = short["plan"], short["plan"]["block_frames"]
    early = dict(p, update=p["update"] - bf)
    got = learner_run(early, SHORT_RULE["order"], short["x"][:p["H"] + CORE_FRAMES], short["sched"])
    reasons = run_reasons(p, SHORT_RULE["order"], run_facts(p, got))
    u = the_update(got)
    print("E3W C2: the update a block early holds %s pairs; %s" % (list(u["counts"]), reasons))
    assert list(u["counts"]) == [p["named_records"] - bf // LAYOUT["training_trial"]] * 2
    assert sorted(r.split(": ", 1)[1].split(" is ", 1)[0] for r in reasons) == ["outcomes", "updates"]
    q = json.loads(json.dumps(short["part"]))
    q["runs"]["named"]["reasons"] = reasons
    assert not_as_stated(q) == ["part short: " + r for r in reasons]
    parts = [dict(json.loads(json.dumps(short["part"])), station=s) for s in RULE["stations"]]
    assert [s for s, _r in report(parts)] == RULE["stations"]
    parts[2]["runs"]["named"]["reasons"] = reasons
    with pytest.raises(LearnRefusal) as e:
        report(parts)
    print("E3W C2, reported: %s" % e.value)
    assert e.value.name == "NOT_THE_NAMED_MODEL" and str(e.value).count("the run at order 2: ") == 2 and \
        "part %s: its named run" % RULE["stations"][2] in str(e.value)


def test_control_comparison_rules__e3w_the_probe_sees_too_few_records_a_moved_score_and_a_moved_set(short):
    """C9, on the named run's own records from the commit: the probe on 63 records has rank 63 and no solution; a score
    moved by one is not exact; another set's records solve to that set, not the named one."""
    p, got = short["plan"], short["runs"]["named"]
    recs = E1F.probe_records(p, got["head"])
    named = run_coefficients(got)
    seen = {}
    few = E1F.F.probe(got["train"], recs[:TAPS - 1], TAPS)
    seen["63 records"] = (few["rank"], few["coefficients"])
    moved = [dict(r, score=r["score"] + (1 if i == 100 else 0)) for i, r in enumerate(recs)]
    seen["a score moved by one"] = E1F.F.probe(got["train"], moved, TAPS)["exact"]
    other = run_coefficients(short["runs"]["v1"])
    x = got["train"].astype(np.int64)
    lo, hi = p["probe"]
    their = stat_matched.matched_scores(x[lo - (TAPS - 1):hi].reshape(-1, 1), PROFILE, other)[TAPS - 1:]
    solved = E1F.F.probe(got["train"], [dict(r, score=int(s)) for r, s in zip(recs, their)], TAPS)
    seen["v1.0's set's records"] = (solved["exact"], solved["coefficients"] == [named], solved["coefficients"] == [other])
    print("E3W C9: %s" % seen)
    assert seen == {"63 records": (TAPS - 1, None), "a score moved by one": False,
                    "v1.0's set's records": (True, False, True)}


def test_e3w_experiment_a_part_survives_being_written_and_read(short, tmp_path):
    path = tmp_path / "e3w-short.json"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(short["part"], f, indent=1)
    with open(path, encoding="utf-8") as f:
        again = json.load(f)
    assert again == json.loads(json.dumps(short["part"])) and not_as_stated(again) == []


# ------------------------------------------------------------------ rule 7: the committed order is the rule's own choice

def order_file_reasons(got):
    """Why an order file, as JSON reads it, is not the order step's under this definition: a list, empty when it is.
    Each station of the rule; its candidates the rule's; its order the rule's choice on the counts it holds (the most
    found, a tie to the smaller order); its recordings the training blocks the step may read, and no other. What it
    cannot see: whether the counts are the recordings' (the step made again is the check for that)."""
    reasons = []
    if got.get("spec_sha256") != C.SPEC_SHA256:
        reasons.append("its definition is %r, the tree's %s" % (got.get("spec_sha256"), C.SPEC_SHA256))
    if sorted(got.get("stations", {})) != sorted(RULE["stations"]):
        reasons.append("its stations are %s, the rule's %s" % (sorted(got.get("stations", {})), RULE["stations"]))
    j0, j1 = RULE["order"]["judged_on_training_blocks"]
    for s, v in sorted(got.get("stations", {}).items()):
        if s not in RULE["stations"]:
            continue
        found = {int(o): c.get("found") for o, c in v.get("candidates", {}).items()}
        if sorted(found) != sorted(RULE["order"]["candidates"]) or not all(type(n) is int for n in found.values()):
            reasons.append("%s: its counts %r are not one integer for each of the rule's candidates" % (s, found))
            continue
        if v.get("order") != choose_order(found):
            reasons.append("%s: its order %r is not the rule's choice on its counts %r, %d" % (s, v.get("order"), found,
                                                                                            choose_order(found)))
        named = [e["payload_sha256"] for e in stream_of(s)["listing"] if e["role"] == "training"]
        judged = [e["payload_sha256"] for e in training_rows(s, j0, j1)]
        if v.get("blocks_sha256") != named + judged:
            reasons.append("%s: the recordings it read are not training blocks 96 to 127 and %d to %d" % (s, j0, j1))
    return reasons


def test_gate_comparison_rules__e3w_rule_7_the_committed_order_is_the_rules_choice_on_its_own_counts():
    with open(ORDER_PATH, encoding="utf-8") as f:
        got = json.load(f)
    for s in RULE["stations"]:
        v = got["stations"][s]
        print("E3W order.json, %s: %s; THE ORDER %s" % (s, ", ".join(
            "order %s found %s of %d" % (o, c["found"], v["n"]) for o, c in sorted(v["candidates"].items())),
            v["order"]))
        assert committed_order(s) == v["order"]
    assert order_file_reasons(got) == []


def test_control_comparison_rules__e3w_rule_7_an_order_file_not_the_steps_is_refused():
    with open(ORDER_PATH, encoding="utf-8") as f:
        text = f.read()
    s = RULE["stations"][0]
    plants = {}
    got = json.loads(text)
    got["stations"][s]["order"] = [o for o in RULE["order"]["candidates"] if o != got["stations"][s]["order"]][0]
    plants["the other candidate"] = got
    got = json.loads(text)
    got["stations"][s]["blocks_sha256"] = got["stations"][s]["blocks_sha256"][:-1]
    plants["a block short"] = got
    got = json.loads(text)
    del got["stations"][RULE["stations"][-1]]
    plants["a station left out"] = got
    got = json.loads(text)
    got["spec_sha256"] = "0" * 64
    plants["another definition"] = got
    got = json.loads(text)
    got["stations"][s]["candidates"]["1"]["found"] = float(got["stations"][s]["candidates"]["1"]["found"])
    plants["a count written as a float"] = got
    got = json.loads(text)
    got["stations"][s]["candidates"]["2"]["found"] = None
    plants["a count missing"] = got
    said = {k: order_file_reasons(v) for k, v in plants.items()}
    print("E3W rule 7's order file control: %s" % said)
    assert len(said) == 6 and all(len(v) == 1 for v in said.values()), said
    assert all("not one integer for each of the rule's candidates" in said[k][0]
               for k in ("a count written as a float", "a count missing"))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
