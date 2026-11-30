"""Stage E2 on the card, the desktop's side: the cases, the model's expectations, and the judging of the card's records.

    python hw/e2c/e2c.py cases   <folder> --form short             the short form's cases, held to E2F's own short run
    python hw/e2c/e2c.py cases   <folder> --form full --software P  the full form's, held to E2F's full part P (the lead's)
    python hw/e2c/e2c.py expect  <folder> --form short             the short form's expectations, in one process
    python hw/e2c/e2c.py expect  <folder> --form full --part P     one part of the full form's: learner, held-p<q> or
                                                                   stream, a process each; then the part join
    python hw/e2c/e2c.py expect  <folder> --form full --part join  the premise: every piece's reads and samples the
                                                                   continuous stream's; writes expect/full.json
    python hw/e2c/e2c.py compare <folder> <runs folder> --form F   the card's records judged; exit 0 only on PASS
    python hw/e2c/e2c.py short   <folder>                          the short form through every step, the card the first
                                                                   size's stand-in (not in the gate: a few minutes)

Run from the repository's root. DESKTOP ONLY: this file imports the model, the statistics package and, for the
statistics' reads of a stream, `tests/test_lrn_a_e1.py`, as hw/e1c/e1c.py does. Nothing the box runs imports it.

WHAT IS JUDGED, and on what authority (docs/host/e2c.md). BIT IDENTITY, the model's: every record of every run, every
outcome of the learner's 34 operations and its bracket inside its window, the learner's registers at the end, and the
set the probe solves from the card's own score words. THE PREMISE OF THE PIECES, the statistics': every read of every
piece equal to the statistics' read of the continuous stream there. Then E2F's own judge on the card's reads, whose
entries' counts and verdict must be the software part's. Nothing here is evidence about sensitivity: E2F's counts on
the card equal the software's exactly when every read is the model's.

A LAYOUT is one form of E2F's experiment as data (`check_layout` names its keys), made by `layout` from E2F's plan
(tests/test_e2f_drift.py): the stream (seed, H, B, L, the truth schedule), E2F's script with each operation's window
and canonical placement, the cut's bounds from H, the probe, the counts at the end worked by hand, the named set's
epoch, the plan itself, and for the short form the moved control. `stated_layouts` gives E2F's two forms; the tests
make small ones from E2F's `make_plan`.

THE RUNS of a form (`runs_of`): the learner's piece, frames 0 to the cut's second bound (the stream's end with one
piece), with the script, from the frozen set at epoch 0; the learner's later pieces, the held pieces 1 on, under the
named set loaded at its epoch; the frozen model and the e1 filter on every held piece, at epoch 0; and the short form's
moved control. Each piece's seed is `hw.e0c.pieces.seed_at` of its first frame and its schedule its records less that
frame (hw/e1c/cut.py, imported).
"""
import argparse
import hashlib
import json
import os
import struct
import sys
from array import array

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from spec import constants as C  # noqa: E402
from model import inject, source, weights  # noqa: E402
from model import records as MR  # noqa: E402
from model import run as MRun  # noqa: E402
from model.detector import Core  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_lrn_a_e1 as E1  # noqa: E402  the statistics' reads of a stream, at every 64th frame from its first
import test_e2l_drift as E2  # noqa: E402  E2's entries, which E2F's evaluation calls
import test_e2f_drift as F  # noqa: E402  E2F's experiment: its plans, script, windows, probe, evaluation and judge

from hw.e0c import pieces as P0  # noqa: E402
from hw.e1c import cut as K  # noqa: E402
from hw.e1c.errors import E1CRefusal  # noqa: E402
from hw.lrnc import windows as W  # noqa: E402
from hw.e2c.errors import E2CRefusal  # noqa: E402

PROFILE, TAPS, GRID = "s16x1", 64, 64
CHANNELS = C.PROFILES[PROFILE]["channels"]
BLOCK = 65536
RECORD_BYTES = P0.RECORD_BYTES
FORMS = ("short", "full")
MODELS = ("named", "frozen", "e1")
SCRIPT_OPS = ("update", "commit", "reset")
FREE_FLOOR = 5 * 10 ** 9            # bytes: another project's card driver stops under 5 GB free on /data (trap 25)
LAYOUT_KEYS = ("form", "profile", "sigma", "taps", "seed", "H", "B", "L", "update_frames", "count_bits", "schedule",
               "script", "windows", "intended", "bounds", "probe", "end_counts", "named_epoch", "plan")

if CHANNELS != 1:
    raise ImportError("stage E2 is one channel of 16 bits (%s); this file keeps a sample a frame" % PROFILE)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, value):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=1)
        f.write("\n")


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write_bytes(path, data):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def say(line):
    print(line, flush=True)


def frozen_blob():
    return weights.matched_filter(PROFILE, C.PULSES["e0"], (1,))


def e1_blob():
    return weights.matched_filter(PROFILE, C.PULSES["e1"], (1,))


def coefficients(blob):
    """Channel 0's row of filter 0: the set a probe solves for."""
    return list(weights.unpack(blob)["filters"][0][0])


def table():
    return list(source.Noise(PROFILE, 0, 1477, 1, 0).table)


def blob_hash(blob):
    """A blob's own SHA-256, the one it carries (`model.weights.unpack`'s), as E2F's parts name a set."""
    return weights.unpack(blob)["sha256"]


# ------------------------------------------------------------------ a form of E2F's experiment as a layout

def end_counts(p, learner_end):
    """The learner's counts at the end of its piece, worked from the window rules (E2F's F12), not by the model: since
    the reset before block 12, each block's trials give a pair of windows, every one taken (records 128 apart: none BUSY,
    none at START), and so does each test trial whose label-1 judge point, its index + 64, the piece reaches."""
    tests = [r for r in F.schedule_for(p) if r["index"] >= p["B"] and r["index"] + TAPS <= learner_end]
    pairs = p["block_trials"] * (F.BLOCKS - F.RESET_BLOCKS[-1]) + len(tests)
    return {"lrn_count0": pairs, "lrn_count1": pairs, "lrn_skip_start": 0, "lrn_skip_busy": 0, "lrn_skip_full": 0,
            "lrn_made": F.BLOCKS, "lrn_unmade": 0, "lrn_early": 0}


def moved_script(p):
    """The short form's control on the card, E2F's "the second reset a block late": the second reset's argument the
    next update's, its placement as it was. (script with each "after", windows by E2F's rule, its first difference
    from the canonical run, which E2F predicts at the twelfth commit, in the score.)"""
    ops, _wins, placed = F.the_script(p)
    k = [i for i, o in enumerate(ops) if o["op"] == "reset"][1]
    late = p["updates"][p["updates"].index(ops[k]["arg"]) + 1]
    ops2 = ops[:k] + [dict(ops[k], arg=late)] + ops[k + 1:]
    wins = F.windows(p, ops2)
    return ([dict(o, after=a) for o, a in zip(ops2, placed)], [list(w) for w in wins],
            {"record": p["commits"][F.RESET_BLOCKS[1]], "field": "score"})


def layout(p, form, moved=None):
    """One form of E2F's experiment as a layout, from its plan `p` (test_e2f_drift.plan, or make_plan for a small one):
    E2F's script, windows and canonical placements (`the_script`), its schedule, the cut's bounds (the short form H
    alone; the full form E1C's stated cut, as test_e2f_cut.card_pieces cuts it), the probe, the counts by hand, the
    named set's epoch (16: one a commit), and for the short form the moved control unless `moved` is False."""
    ops, wins, placed = F.the_script(p)
    bounds = [p["A"]] if form == "short" else K.stated_bounds(p["A"], p["B"], p["m_cal"], p["n"])
    learner_end = p["length"] if len(bounds) == 1 else bounds[1]
    lay = {"form": form, "profile": PROFILE, "sigma": list(F.SIGMA), "taps": TAPS, "seed": p["seed"], "H": p["A"],
           "B": p["B"], "L": p["length"], "update_frames": p["update_frames"], "count_bits": F.COUNT_BITS,
           "schedule": F.schedule_for(p), "script": [dict(o, after=a) for o, a in zip(ops, placed)],
           "windows": [list(w) for w in wins], "intended": [None] * len(ops), "bounds": bounds,
           "probe": [p["probe"][0], p["probe"][1] - p["probe"][0]], "end_counts": end_counts(p, learner_end),
           "named_epoch": F.BLOCKS, "plan": dict(p)}
    if form == "short" and moved is not False:
        script, mwins, predicted = moved_script(p)
        lay["moved"] = {"script": script, "windows": mwins, "intended": [None] * len(script), "predicted": predicted}
    return lay


def stated_layouts():
    """Both forms of E2F's experiment as it states them."""
    return {"short": layout(F.plan("short"), "short"), "full": layout(F.plan("full"), "full")}


# ------------------------------------------------------------------ the layout, its pieces and its runs

def _cut(fn, *args):
    """E1C's cut and schedules, their refusals under E2C's names of the same spelling and meaning."""
    try:
        return fn(*args)
    except E1CRefusal as e:
        raise E2CRefusal(e.name, e.detail)


def check_layout(lay):
    """CASE_SET for a layout that is not one form's: a key missing, a profile or taps not E2's, the cut not from H,
    a script whose operations are not E2's or whose afters fall; SCRIPT_WINDOW for an after outside its window."""
    missing = [k for k in LAYOUT_KEYS if k not in lay]
    if missing:
        raise E2CRefusal("CASE_SET", "the layout has no %s" % ", ".join(missing))
    if lay["form"] not in FORMS or lay["profile"] != PROFILE or lay["taps"] != TAPS:
        raise E2CRefusal("CASE_SET", "a layout of form %r, profile %r, %r taps: E2's are %s, %s, %d"
                         % (lay["form"], lay["profile"], lay["taps"], "/".join(FORMS), PROFILE, TAPS))
    if not lay["bounds"] or lay["bounds"][0] != lay["H"] or not lay["H"] < lay["B"] < lay["L"]:
        raise E2CRefusal("CASE_SET", "the cut's first bound is %r and H, B, L are %d, %d, %d: the cut starts at H"
                         % (lay["bounds"][:1], lay["H"], lay["B"], lay["L"]))
    if "moved" in lay and (lay["form"] != "short" or set(lay["moved"]) != {"script", "windows", "intended",
                                                                           "predicted"}):
        raise E2CRefusal("CASE_SET", "the moved control is the short form's, with its script, windows, intended "
                         "outcomes and predicted first difference")
    for name, script, wins, intended in [("the script", lay["script"], lay["windows"], lay["intended"])] + (
            [("the moved script", lay["moved"]["script"], lay["moved"]["windows"], lay["moved"]["intended"])]
            if "moved" in lay else []):
        if not len(script) == len(wins) == len(intended):
            raise E2CRefusal("CASE_SET", "%s has %d operations, %d windows and %d intended outcomes"
                             % (name, len(script), len(wins), len(intended)))
        last = 0
        for k, (op, (lo, hi)) in enumerate(zip(script, wins)):
            if (not isinstance(op, dict) or set(op) != {"op", "arg", "after"} or op["op"] not in SCRIPT_OPS
                    or type(op["arg"]) is not int or type(op["after"]) is not int or op["after"] < last):
                raise E2CRefusal("CASE_SET", "%s's operation %d is %r: E2's are %s with an int arg, afters rising"
                                 % (name, k, op, ", ".join(SCRIPT_OPS)))
            last = op["after"]
            if (lo is not None and op["after"] < lo) or (hi is not None and op["after"] > hi):
                raise E2CRefusal("SCRIPT_WINDOW", "%s's operation %d (%s %d) is placed at %d, outside its window "
                                 "[%s, %s]" % (name, k, op["op"], op["arg"], op["after"], lo, hi))
    return lay


def pieces_of(lay):
    """(the learner's piece, the held pieces): hw/e1c/cut.py's cut of [H, L) at the layout's bounds, and the learner's
    piece from frame 0 to the second bound, or to L when there is one held piece."""
    held = _cut(K.cut, lay["H"], lay["L"], lay["bounds"], lay["seed"], CHANNELS)
    end = held[1].first if len(held) > 1 else lay["L"]
    if end > P0.MOST_FRAMES:
        raise E2CRefusal("PIECE_LENGTH", "the learner's piece holds %d frames; one buffer in one segment holds %d"
                         % (end, P0.MOST_FRAMES))
    return K.Piece("learner", 0, end, lay["seed"]), held


def schedules_of(lay, learner, held):
    """(the learner's piece's schedule, each held piece's), each refused by name if they do not join back."""
    mine = _cut(K.schedule_of, learner, lay["schedule"])
    after = [r for r in lay["schedule"] if r["index"] >= lay["H"]]
    before = [r for r in lay["schedule"] if r["index"] < lay["H"]]
    theirs = [_cut(K.schedule_of, p, after) for p in held]
    _cut(K.check_joined, before, held, theirs, lay["schedule"])
    if mine + K.join(held[1:], theirs[1:]) != list(lay["schedule"]):
        raise E2CRefusal("PIECE_SET", "the learner's piece's records and the later pieces' are not the form's %d"
                         % len(lay["schedule"]))
    return mine, theirs


def runs_of(lay, held):
    """The form's runs, in the card day's order: dicts of name, case, blob, epoch, learn, script, model, first, frames."""
    form, f = lay["form"], lay["form"][0]
    one = len(held) == 1

    def name(what, q):
        return "%s-%s%s" % (f, what, "" if one else "-p%d" % q)

    end = held[1].first if len(held) > 1 else lay["L"]
    out = [{"name": name("learner", 0), "case": "%s/learner" % form, "blob": "frozen.blob", "epoch": 0, "learn": True,
            "script": "script-%s.json" % form, "model": "named", "first": 0, "frames": end}]
    for p in held[1:]:
        out.append({"name": name("learner", p.number), "case": "%s/held-p%d" % (form, p.number),
                    "blob": "named-%s.blob" % form, "epoch": lay["named_epoch"], "learn": False, "script": "-",
                    "model": "named", "first": p.first, "frames": p.frames})
    for model in ("frozen", "e1"):
        for p in held:
            out.append({"name": name(model, p.number), "case": "%s/held-p%d" % (form, p.number), "blob": model + ".blob",
                        "epoch": 0, "learn": False, "script": "-", "model": model, "first": p.first, "frames": p.frames})
    if "moved" in lay:
        out.append({"name": "%s-moved" % f, "case": "%s/learner" % form, "blob": "frozen.blob", "epoch": 0,
                    "learn": True, "script": "script-%s-moved.json" % form, "model": None, "first": 0, "frames": end})
    return out


def order_line(r):
    return "%s %s %s %d %s %s" % (r["name"], r["case"], r["blob"], r["epoch"], "learn" if r["learn"] else "load",
                                  r["script"])


def read_order(folder, form):
    """order-<form>.txt as a list of runs: name, case, blob, epoch, learn, script."""
    out = []
    with open(os.path.join(folder, "order-%s.txt" % form), encoding="utf-8") as f:
        for line in f.read().split("\n"):
            if not line:
                continue
            v = line.split(" ")
            if len(v) != 6 or v[4] not in ("learn", "load"):
                raise E2CRefusal("CASE_SET", "order-%s.txt's line %r is not six fields, its fifth learn or load"
                                 % (form, line))
            out.append({"name": v[0], "case": v[1], "blob": v[2], "epoch": int(v[3]), "learn": v[4] == "learn",
                        "script": v[5]})
    return out


def placed_ops(script):
    """A layout's script as hw/lrnc/windows.py's run_script takes it."""
    return [dict(op) for op in script]


def training_schedule(lay):
    """The records whose pulses end before H: the training's, which every run of [0, H) takes."""
    return [r for r in lay["schedule"] if r["index"] + K.PULSE_LENGTH[r["pulse_id"]] <= lay["H"]]


def model_run(lay, frames, schedule, script, placed, sink=None, learner_class=W.ML.Learner):
    """The model's learner run of a layout's stream, frames 0 to `frames`, with `script` at `placed`
    (hw/lrnc/windows.py's run_script, which makes the reset since round 7)."""
    return W.run_script(PROFILE, lay["seed"], tuple(lay["sigma"]), frames, schedule, frozen_blob(), placed_ops(script),
                        placed, lay["update_frames"], lay["count_bits"], 0, learner_class=learner_class, sink=sink)


def end_of(learner, latch, update_frames, count_bits):
    """What the fabric's learner registers read at the end: hw/lrnc/windows.py's, with lrn_reset_at (round 7)."""
    out = W.end_registers(learner, latch, update_frames, count_bits)
    out["lrn_reset_at"] = 0 if learner.reset_at is None else learner.reset_at
    return out


def summary_of(got, lay):
    """A learner run's outcomes, end registers, updates and resets, as the expectation keeps them."""
    learner = got["learner"]
    return {"outcomes": got["outcomes"],
            "end": end_of(learner, got["latch"], lay["update_frames"], lay["count_bits"]),
            "updates": [{"u": u["u"], "counts": list(u["counts"]), "outcome": u["outcome"],
                         "blob_sha256": None if u["blob"] is None else blob_hash(u["blob"])} for u in learner.updates],
            "resets": [{"r": r["r"], "made": r["made"], "counts": list(r["counts"])} for r in learner.resets]}
    # A reset's "named", the next index at its naming, is where the host's write landed: not part of the run.


def named_set(lay):
    """The set the model's learner makes at its last update, over [0, H) at the canonical placements, and the epoch
    the core holds at H. NAMED_SET if the last update made no set."""
    sink = Hashed(BLOCK)
    got = model_run(lay, lay["H"], training_schedule(lay), lay["script"], [op["after"] for op in lay["script"]], sink)
    updates = got["learner"].updates
    if not updates or updates[-1]["blob"] is None:
        raise E2CRefusal("NAMED_SET", "the learner's last update made no set")
    if sink.epoch != lay["named_epoch"]:
        raise E2CRefusal("CASE_SET", "the core holds epoch %r at H, not the layout's named epoch %d"
                         % (sink.epoch, lay["named_epoch"]))
    return updates[-1]["blob"]


# ------------------------------------------------------------------ the cases

def named_of(part):
    """The SHA-256 of the named set a software part carries (E2F's named entry's blob hash), or None."""
    e = F.find(part, F.MODEL, F.NAMED[F.MODEL]) if isinstance(part, dict) and part.get("entries") else None
    return None if e is None else e.get("blob_sha256")


def software_part(p, committed=None):
    """E2F's software part of a plan, made here: its own `measure` and `evaluate` (the short form's, about half a
    minute; the full run's is the lead's, and comes as a file). `committed` is for a plan E2F does not state."""
    return F.evaluate(p, F.measure(p, committed=committed))


def cases(folder, layouts, software):
    """Every case of the card day, under `folder`, for each form of `layouts` ({form: layout}). `software` maps a form to
    its E2F software part: the named set made here must be the one it carries, NAMED_SET otherwise (no part is refused
    too), and it is kept as software-<form>.json, what the judge holds E2F's judge on the card's reads to.
    Returns {form: [runs]}."""
    os.makedirs(folder, exist_ok=True)
    write_json(os.path.join(folder, "table.json"), table())
    write_bytes(os.path.join(folder, "frozen.blob"), frozen_blob())
    write_bytes(os.path.join(folder, "e1.blob"), e1_blob())
    forms, out = {}, {}
    for form, lay in layouts.items():
        check_layout(lay)
        if lay["form"] != form:
            raise E2CRefusal("CASE_SET", "the layout handed as %s is of form %s" % (form, lay["form"]))
        learner, held = pieces_of(lay)
        mine, theirs = schedules_of(lay, learner, held)
        named = named_set(lay)
        reference = named_of(software.get(form))
        if reference is None:
            raise E2CRefusal("NAMED_SET", "%s: no software part's named set to hold the set made here to" % form)
        if blob_hash(named) != reference:
            raise E2CRefusal("NAMED_SET", "%s: the named set made here is %s; the software part's is %s"
                             % (form, blob_hash(named), reference))
        write_json(os.path.join(folder, "software-%s.json" % form), software[form])
        write_bytes(os.path.join(folder, "named-%s.blob" % form), named)
        write_json(os.path.join(folder, "script-%s.json" % form), placed_ops(lay["script"]))
        if "moved" in lay:
            write_json(os.path.join(folder, "script-%s-moved.json" % form), placed_ops(lay["moved"]["script"]))
        common = {"profile": PROFILE, "sigma": list(lay["sigma"]), "count_bits": lay["count_bits"],
                  "update_frames": lay["update_frames"], "spec_sha256": C.SPEC_SHA256}
        for piece, sched, case in [(learner, mine, "%s/learner" % form)] + [
                (p, s, "%s/held-p%d" % (form, p.number)) for p, s in zip(held, theirs)]:
            d = os.path.join(folder, case)
            write_json(os.path.join(d, "piece.json"), dict(common, first=piece.first, frames=piece.frames,
                                                           seed=piece.seed, truth=len(sched)))
            write_json(os.path.join(d, "schedule.json"), sched)
        runs = runs_of(lay, held)
        with open(os.path.join(folder, "order-%s.txt" % form), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(order_line(r) for r in runs) + "\n")
        records = sum(r["frames"] for r in runs) * RECORD_BYTES
        truth = dict([("%s/learner" % form, len(mine))] + [("%s/held-p%d" % (form, p.number), len(s))
                                                            for p, s in zip(held, theirs)])
        forms[form] = {"seed": lay["seed"], "H": lay["H"], "B": lay["B"], "L": lay["L"], "bounds": list(lay["bounds"]),
                       "learner_frames": learner.frames, "named_epoch": lay["named_epoch"],
                       "named_sha256": blob_hash(named), "plan": dict(lay["plan"]),
                       "windows": [list(w) for w in lay["windows"]],
                       "intended": list(lay["intended"]), "probe": list(lay["probe"]),
                       "end_counts": dict(lay["end_counts"]), "runs": [r["name"] for r in runs],
                       "frames": sum(r["frames"] for r in runs), "records_bytes": records,
                       "truth": sum(truth[r["case"]] for r in runs),
                       "box_needs_bytes": FREE_FLOOR + records * 5 // 4,
                       "moved": None if "moved" not in lay else {
                           "windows": [list(w) for w in lay["moved"]["windows"]],
                           "intended": list(lay["moved"]["intended"]), "predicted": dict(lay["moved"]["predicted"])}}
        out[form] = runs
    path = os.path.join(folder, "cases.json")
    if os.path.exists(path):                    # one form's cases made after the other's keep the other's
        before = read_json(path)
        if before.get("spec_sha256") != C.SPEC_SHA256:
            raise E2CRefusal("CASE_SET", "%s holds cases of another definition, %s" % (path, before.get("spec_sha256")))
        forms = dict(before["forms"], **forms)
    write_json(path, {"forms": forms, "spec_sha256": C.SPEC_SHA256, "record_bytes": RECORD_BYTES})
    return out


def form_info(folder, form):
    got = read_json(os.path.join(folder, "cases.json"))
    if form not in got["forms"]:
        raise E2CRefusal("CASE_SET", "cases.json has no form %s" % form)
    return got["forms"][form]


def layout_of_folder(folder, form):
    """The layout a cases folder holds, as far as the expectations need it."""
    info = form_info(folder, form)
    lay = {"form": form, "profile": PROFILE, "taps": TAPS, "sigma": [1477, 1], "seed": info["seed"], "H": info["H"],
           "B": info["B"], "L": info["L"], "bounds": info["bounds"], "named_epoch": info["named_epoch"],
           "windows": info["windows"], "intended": info["intended"], "probe": info["probe"],
           "end_counts": info["end_counts"], "plan": info["plan"],
           "script": read_json(os.path.join(folder, "script-%s.json" % form))}
    piece = read_json(os.path.join(folder, form, "learner", "piece.json"))
    lay.update(sigma=piece["sigma"], update_frames=piece["update_frames"], count_bits=piece["count_bits"])
    # The form's whole schedule: the learner's piece's records, then the later held pieces' put back at their stream
    # indexes (cases held that they join back so, PIECE_SET).
    lay["schedule"] = read_json(os.path.join(folder, form, "learner", "schedule.json"))
    for q in range(1, len(info["bounds"])):
        piece = read_json(os.path.join(folder, form, "held-p%d" % q, "piece.json"))
        lay["schedule"] += [dict(r, index=r["index"] + piece["first"])
                            for r in read_json(os.path.join(folder, form, "held-p%d" % q, "schedule.json"))]
    if info["moved"] is not None:
        lay["moved"] = dict(info["moved"], script=read_json(os.path.join(folder, "script-%s-moved.json" % form)))
    return lay, info


# ------------------------------------------------------------------ the expectations

class Hashed:
    """A sink for a run's records: the SHA-256 whole and by blocks, the OR of the flags, the last epoch, the records
    before `keep` kept as bytes, and the reads at every 64th index from `h` (the record at h + 63 + 64 k)."""

    def __init__(self, block, first=0, h=None, keep=0):
        self.block, self.first, self.h, self.keep = block, first, h, keep
        self.whole, self.part, self.blocks, self.n, self.flags, self.epoch = hashlib.sha256(), hashlib.sha256(), [], 0, 0, None
        self.kept, self.reads = bytearray(), []

    def __call__(self, data):
        self.whole.update(data)
        self.part.update(data)
        index, epoch, flags, score = P0.RECORD.unpack(data)
        self.flags |= flags
        self.epoch = epoch
        if self.n < self.keep:
            self.kept += data
        s = self.first + self.n
        if self.h is not None and s >= self.h and (s - self.h) % GRID == GRID - 1:
            self.reads.append((s, epoch, flags, score))
        self.n += 1
        if self.n % self.block == 0:
            self.blocks.append(self.part.hexdigest())
            self.part = hashlib.sha256()

    def add(self, rec):
        self(MR.pack("score", rec))

    def done(self):
        if self.n % self.block:
            self.blocks.append(self.part.hexdigest())
            self.part = hashlib.sha256()
        return {"records": self.n, "sha256": self.whole.hexdigest(), "block": self.block, "blocks": self.blocks,
                "flags": self.flags}


def _reads_bin(reads):
    return struct.pack("<%dq" % len(reads), *[r[3] for r in reads])


def _expect_learner(folder, lay, info, r, script, wins, intended, block, out):
    """One learner run's expectation: the canonical run, and for the form's own script its edges over [0, H)."""
    sched = read_json(os.path.join(folder, r["case"], "schedule.json"))
    piece = read_json(os.path.join(folder, r["case"], "piece.json"))
    sink = Hashed(block, 0, lay["H"], keep=lay["H"])
    placed = [op["after"] for op in script]
    got = model_run(lay, piece["frames"], sched, script, placed, sink)
    hashes = sink.done()
    summary = summary_of(got, lay)
    latched = [k for k, o in enumerate(got["outcomes"]) if o == "QUANTISE_INPUT"]
    if latched:
        raise E2CRefusal("SCRIPT_LATCH", "%s: operation %d lands on an unmade update's QUANTISE_INPUT" % (r["name"],
                                                                                                         latched[0]))
    if got["outcomes"] != list(intended):
        raise E2CRefusal("SCRIPT_WINDOW", "%s: the model's outcomes at the canonical placement are %r, not the "
                         "layout's %r" % (r["name"], got["outcomes"], list(intended)))
    if r["model"] == "named" and summary["end"]["counts"] != info["end_counts"]:
        raise E2CRefusal("COUNTS_BY_HAND", "%s: the model's counts at the end %r; by hand %r"
                         % (r["name"], summary["end"]["counts"], info["end_counts"]))
    edges = {}
    if r["model"] == "named":
        if summary["updates"][-1]["blob_sha256"] != info["named_sha256"]:
            raise E2CRefusal("NAMED_SET", "%s: the learner's last set is %s, not the cases' named set %s"
                             % (r["name"], summary["updates"][-1]["blob_sha256"], info["named_sha256"]))
        edges = edge_runs(lay, script, wins)
    exp = dict(hashes, name=r["name"], case=r["case"], blob=r["blob"], epoch=r["epoch"], learn=True, first=0,
               frames=piece["frames"], model=r.get("model"), script=script, windows=[list(w) for w in wins],
               margins=[None if hi is None else hi - op["after"] for op, (_lo, hi) in zip(script, wins)],
               edges=edges, kept=len(sink.kept) // RECORD_BYTES, reads=_reads_meta(sink.reads),
               spec_sha256=C.SPEC_SHA256, **summary)
    write_bytes(os.path.join(folder, "expect", r["name"] + ".kept.bin"), bytes(sink.kept))
    write_bytes(os.path.join(folder, "expect", r["name"] + ".reads.bin"), _reads_bin(sink.reads))
    write_json(os.path.join(folder, "expect", r["name"] + ".json"), exp)
    out("expect %s: %d records, %s; %d operations as the layout intends; counts at the end %r" % (
        r["name"], exp["records"], exp["sha256"][:16], len(script), summary["end"]["counts"]))
    return exp


def _reads_meta(reads):
    return {"count": len(reads), "first_index": reads[0][0] if reads else None,
            "epochs": sorted({x[1] for x in reads}), "flags": 0 if not reads else int(np.bitwise_or.reduce(
                np.array([x[2] for x in reads]))), "sha256": sha(_reads_bin(reads))}


def edge_runs(lay, script, wins):
    """The model's runs of [0, H) with every operation at its window's lo, and at its hi (hw/lrnc/windows.py's
    edge_placements), each required to be the canonical run there: records, outcomes, end, updates, resets."""
    sched = training_schedule(lay)
    canonical = [op["after"] for op in script]
    low, high = W.edge_placements(script, [tuple(w) for w in wins], lay["H"])
    found = {}
    base = None
    for edge, placed in (("canonical", canonical), ("lo", low), ("hi", high)):
        s = Hashed(BLOCK)
        got = model_run(lay, lay["H"], sched, script, placed, s)
        h = s.done()
        mine = (h["sha256"], summary_of(got, lay))
        if base is None:
            base = mine
        found[edge] = {"placed": placed, "sha256": h["sha256"], "same": mine == base}
        if mine != base:
            raise E2CRefusal("EDGES_DIFFER", "every operation at its %s (%r) gives another run over [0, H): records %s, "
                             "outcomes %r" % (edge, placed, h["sha256"], mine[1]["outcomes"]))
    return found


def model_of(r):
    """The model a run of an order file reads for: a learner run with the form's own script, or a run that loads the
    named set, is the named model's; frozen.blob the frozen model's; e1.blob the e1 filter's; the moved run none."""
    if r["learn"]:
        return None if r["script"].endswith("-moved.json") else "named"
    if r["blob"].startswith("named-"):
        return "named"
    return {"frozen.blob": "frozen", "e1.blob": "e1"}[r["blob"]]


def _held_runs(folder, form, case):
    return [r for r in read_order(folder, form) if r["case"] == case and not r["learn"]]


def _expect_held(folder, lay, case, block, out):
    """Every host-loaded run on one held piece, in one pass over its frames: the piece's own seed and schedule."""
    piece = read_json(os.path.join(folder, case, "piece.json"))
    sched = read_json(os.path.join(folder, case, "schedule.json"))
    runs = _held_runs(folder, lay["form"], case)
    noise = source.Noise(PROFILE, piece["seed"], piece["sigma"][0], piece["sigma"][1], piece["frames"])
    frames, _truth = inject.inject(PROFILE, noise, sched, piece["frames"])
    cores = [Core(read_bytes(os.path.join(folder, r["blob"])), r["epoch"]) for r in runs]
    sinks = [Hashed(block, piece["first"], lay["H"]) for _ in runs]
    samples = array("h")
    for frame in frames:
        samples.append(frame[0])
        for core, sink in zip(cores, sinks):
            sink.add(core.step(frame))
    found = {}
    for r, sink in zip(runs, sinks):
        exp = dict(sink.done(), name=r["name"], case=case, blob=r["blob"], epoch=r["epoch"], learn=False,
                   first=piece["first"], frames=piece["frames"], model=model_of(r), reads=_reads_meta(sink.reads),
                   samples_sha256=sha(samples.tobytes()), spec_sha256=C.SPEC_SHA256)
        write_bytes(os.path.join(folder, "expect", r["name"] + ".reads.bin"), _reads_bin(sink.reads))
        write_json(os.path.join(folder, "expect", r["name"] + ".json"), exp)
        out("expect %s: %d records, %s" % (r["name"], exp["records"], exp["sha256"][:16]))
        found[r["name"]] = exp
    return found


def continuous(lay):
    """The continuous stream of a form, frames 0 to L from its seed and its whole schedule, as E2F's `measure` keeps
    it: (the noise as drawn, the injected frames 0 .. H - 1, the injected frames H .. L - 1), each an array of int16."""
    noise_kept = array("h")

    def drawn():
        for frame in source.Noise(PROFILE, lay["seed"], lay["sigma"][0], lay["sigma"][1], lay["L"]):
            noise_kept.append(frame[0])
            yield frame
    frames, _truth = inject.inject(PROFILE, drawn(), lay["schedule"], lay["L"])
    train, held = array("h"), array("h")
    for j, frame in enumerate(frames):
        (train if j < lay["H"] else held).append(frame[0])
    return noise_kept, train, held


def _expect_stream(folder, lay, block, out):
    """The continuous stream, frames 0 to L from the form's seed and whole schedule: its samples over each held
    piece hashed, its frames before H kept (the probe's windows, and E2F's training replay on the card's records), and
    the statistics' reads under each set from H (E1's stat_scores_at_reads, numpy's float filter, exact for these
    integers)."""
    form = lay["form"]
    _noise, train, held = continuous(lay)
    write_bytes(os.path.join(folder, "expect", "train-%s.bin" % form), train.tobytes())
    pieces = _cut(K.cut, lay["H"], lay["L"], lay["bounds"], lay["seed"], CHANNELS)
    hashes = dict((p.number, sha(held[p.first - lay["H"]:p.first - lay["H"] + p.frames].tobytes())) for p in pieces)
    x = np.frombuffer(held.tobytes(), dtype=np.int16)
    stats = {}
    for model in MODELS:
        blob = read_bytes(os.path.join(folder, "named-%s.blob" % form if model == "named" else model + ".blob"))
        coeffs = coefficients(blob)
        if not stat_matched.scores_are_exact(PROFILE, coeffs):
            raise E2CRefusal("PIECE_READS", "the statistics' float filter is not exact for the %s set" % model)
        scores = [int(v) for v in E1.stat_scores_at_reads(x, coeffs).tolist()]
        write_bytes(os.path.join(folder, "expect", "stats-%s-%s.bin" % (form, model)),
                    struct.pack("<%dq" % len(scores), *scores))
        stats[model] = {"count": len(scores), "sha256": P0.digest_scores(scores)}
    exp = {"form": form, "piece_samples_sha256": hashes, "stats": stats, "train_frames": len(train),
           "train_sha256": sha(train.tobytes()), "spec_sha256": C.SPEC_SHA256}
    write_json(os.path.join(folder, "expect", "stream-%s.json" % form), exp)
    out("expect stream %s: %d held-out samples; the statistics' reads %s" % (
        form, len(held), dict((m, s["count"]) for m, s in stats.items())))
    return exp


def stats_reads(folder, form, model):
    data = read_bytes(os.path.join(folder, "expect", "stats-%s-%s.bin" % (form, model)))
    return list(struct.unpack("<%dq" % (len(data) // 8), data))


def join(folder, form, out=say):
    """The premise, once every part is made: each piece's samples the continuous stream's (PIECE_SAMPLES), and each
    run's model reads the statistics' reads of the continuous stream there (PIECE_READS). Writes expect/<form>.json."""
    lay, info = layout_of_folder(folder, form)
    stream = read_json(os.path.join(folder, "expect", "stream-%s.json" % form))
    stats = dict((m, stats_reads(folder, form, m)) for m in MODELS)
    counted = dict.fromkeys(MODELS, 0)
    for r in read_order(folder, form):
        exp = read_json(os.path.join(folder, "expect", r["name"] + ".json"))
        if exp["model"] is None:
            continue
        if not exp["learn"]:
            q = str(int(r["case"].rsplit("-p", 1)[1]))
            if exp["samples_sha256"] != stream["piece_samples_sha256"][q]:
                raise E2CRefusal("PIECE_SAMPLES", "%s: the piece's samples are not the continuous stream's over frames "
                                 "%d to %d" % (r["name"], exp["first"], exp["first"] + exp["frames"] - 1))
        data = read_bytes(os.path.join(folder, "expect", r["name"] + ".reads.bin"))
        mine = list(struct.unpack("<%dq" % (len(data) // 8), data))
        k0 = 0 if exp["reads"]["first_index"] is None else (exp["reads"]["first_index"] - lay["H"] - (GRID - 1)) // GRID
        theirs = stats[exp["model"]][k0:k0 + len(mine)]
        if mine != theirs:
            k = next((i for i, (a, b) in enumerate(zip(mine, theirs)) if a != b), min(len(mine), len(theirs)))
            raise E2CRefusal("PIECE_READS", "%s: its read %d, at stream index %d, is %r in the model's piece and %r in "
                             "the statistics' read of the continuous stream" % (
                                 r["name"], k, lay["H"] + GRID - 1 + GRID * (k0 + k), mine[k] if k < len(mine) else None,
                                 theirs[k] if k < len(theirs) else None))
        counted[exp["model"]] += len(mine)
    for model in MODELS:
        if counted[model] != len(stats[model]):
            raise E2CRefusal("PIECE_READS", "the %s runs read %d records; the continuous stream has %d reads"
                             % (model, counted[model], len(stats[model])))
    exp = {"form": form, "premise": "EQUAL", "reads": counted, "spec_sha256": C.SPEC_SHA256}
    write_json(os.path.join(folder, "expect", "%s.json" % form), exp)
    out("expect %s: the premise EQUAL: every piece's samples and reads the continuous stream's, %r" % (form, counted))
    return exp


def expect(folder, form, part=None, block=BLOCK, out=say):
    """The expectations of a form, or of one part of it: "learner" (the learner's runs), "held-p<q>" (every
    host-loaded run on that piece), "stream" (the continuous stream), "join" (the premise). With no part, all of
    them, then the join."""
    lay, info = layout_of_folder(folder, form)
    os.makedirs(os.path.join(folder, "expect"), exist_ok=True)
    order = read_order(folder, form)
    held_cases = sorted({r["case"] for r in order if not r["learn"]})
    parts = ["learner"] + [c.split("/")[1] for c in held_cases] + ["stream", "join"] if part is None else [part]
    for p in parts:
        if p == "learner":
            for r in [x for x in order if x["learn"]]:
                src = lay if model_of(r) == "named" else lay["moved"]
                _expect_learner(folder, lay, info, dict(r, model=model_of(r)), src["script"], src["windows"],
                                src["intended"], block, out)
        elif p == "stream":
            _expect_stream(folder, lay, block, out)
        elif p == "join":
            join(folder, form, out)
        elif "%s/%s" % (form, p) in held_cases:
            _expect_held(folder, lay, "%s/%s" % (form, p), block, out)
        else:
            raise E2CRefusal("CASE_SET", "no part %r of the %s form: learner, %s, stream or join"
                             % (p, form, ", ".join(c.split("/")[1] for c in held_cases)))


# ------------------------------------------------------------------ the card's side

OP_KEYS = ("op", "after", "outcome", "next_index_before", "next_index_after", "arg")
END_KEYS = ("lrn_update_at", "lrn_refusal", "lrn_status_word", "lrn_status", "counts", "caps", "lrn_reset_at")


def card_reads(data, first, frames, h):
    """The records at every read place of a run's records, each with its index checked (RECORD_ORDER) and put at its
    stream index: (index, epoch, flags, score). A file that is not the run's records is RUN_LENGTH."""
    if len(data) != frames * RECORD_BYTES:
        raise E2CRefusal("RUN_LENGTH", "%d bytes of records, not %d records of %d bytes" % (len(data), frames,
                                                                                         RECORD_BYTES))
    k0 = max(0, -(-(first - h - (GRID - 1)) // GRID))      # the first read h + 63 + 64 k at or past the run's first
    s0 = h + GRID - 1 + GRID * k0
    out = []
    for s in range(s0, first + frames, GRID):
        local = s - first
        index, epoch, flags, score = P0.RECORD.unpack_from(data, local * RECORD_BYTES)
        if index != local:
            raise E2CRefusal("RECORD_ORDER", "the record at place %d carries index %d" % (local, index))
        out.append((s, epoch, flags, score))
    return out


def remake(folder, form, r, exp):
    """A function (first, count) -> the model's canonical bytes of those records of the run, made again: from the
    kept records when they hold them, else by the model's run of the piece."""
    def make(first, count):
        kept_path = os.path.join(folder, "expect", r["name"] + ".kept.bin")
        if exp.get("kept") and first + count <= exp["kept"]:
            return read_bytes(kept_path)[first * RECORD_BYTES:(first + count) * RECORD_BYTES]
        got = bytearray()

        def sink(data, state={"n": 0}):
            if first <= state["n"] < first + count:
                got.extend(data)
            state["n"] += 1
        if exp["learn"]:
            lay, _info = layout_of_folder(folder, form)
            sched = read_json(os.path.join(folder, r["case"], "schedule.json"))
            script = exp["script"]
            model_run(lay, exp["frames"], sched, script, [op["after"] for op in script], sink)
        else:
            piece = read_json(os.path.join(folder, r["case"], "piece.json"))
            sched = read_json(os.path.join(folder, r["case"], "schedule.json"))
            noise = source.Noise(PROFILE, piece["seed"], piece["sigma"][0], piece["sigma"][1], piece["frames"])
            frames, _t = inject.inject(PROFILE, noise, sched, piece["frames"])
            core = Core(read_bytes(os.path.join(folder, r["blob"])), r["epoch"])
            for j, frame in enumerate(frames):
                if j >= first + count:
                    break
                sink(MR.pack("score", core.step(frame)))
        return bytes(got)
    return make


def ops_lines(name, exp, report):
    """(lines, the first failing line or None): each operation's outcome against the model's, and its bracket inside
    its window. A key the judge reads missing from report.json FAILs by its name."""
    ops = (report.get("learner") or {}).get("ops")
    if not isinstance(ops, list) or len(ops) != len(exp["script"]):
        line = "%s: the learner's operations in report.json are %r, not %d" % (
            name, None if not isinstance(ops, list) else len(ops), len(exp["script"]))
        return [line], line
    lines, bad = [], None
    for k, (op, want, (lo, hi), got) in enumerate(zip(exp["script"], exp["outcomes"], exp["windows"], ops)):
        missing = [key for key in OP_KEYS if not isinstance(got, dict) or key not in got]
        if missing:
            lines.append("%s op %d %s: report.json has no %s for it: NOT the model's" % (name, k, op["op"],
                                                                                       ", ".join(missing)))
            bad = bad or lines[-1]
            continue
        have = got["outcome"]
        before, after = got["next_index_before"], got["next_index_after"]
        inside = (type(before) is int and type(after) is int and (lo is None or before >= lo)
                  and (hi is None or after <= hi))
        same = (have == want and got["op"] == op["op"] and got["arg"] == op["arg"] and got["after"] == op["after"])
        lines.append("%s op %d %s(%s): %s, the model's %s; bracket [%s, %s] %s [%s, %s]%s%s" % (
            name, k, op["op"], op["arg"], have or "taken", want or "taken", before, after,
            "inside" if inside else "OUTSIDE its window", lo, hi,
            "" if hi is None or type(after) is not int else "; margin left %d" % (hi - after),
            "" if same else ": NOT the model's"))
        if not (same and inside):
            bad = bad or lines[-1]
    return lines, bad


def registers_lines(name, exp, report):
    """(lines, the first failing line or None): every learner register at the end against the model's."""
    end = (report.get("learner") or {}).get("end")
    want = exp["end"]
    if not isinstance(end, dict):
        line = "%s: no learner registers at the end in report.json" % name
        return [line], line
    wrong = ["report.json has no %s" % key for key in END_KEYS if key not in end]
    for key in ("lrn_update_at", "lrn_refusal", "lrn_reset_at"):
        if key in end and end[key] != want[key]:
            wrong.append("%s %r where the model has %r" % (key, end[key], want[key]))
    for group in ("counts", "caps", "lrn_status"):
        if group not in end:
            continue
        have = end[group]
        if not isinstance(have, dict):
            wrong.append("%s is %r, not a table of registers" % (group, have))
            continue
        for key, value in want[group].items():
            if key not in have:
                wrong.append("report.json has no %s in %s" % (key, group))
            elif have[key] != value:
                wrong.append("%s %r where the model has %r" % (key, have[key], value))
    bits = C.REGISTER_BITS["lrn_status"]
    declared = sum(1 << b for b in bits.values())
    if "lrn_status_word" in end:
        word = end["lrn_status_word"]
        if type(word) is not int or word & ~declared:
            wrong.append("lrn_status's word %r holds a bit the definition does not declare" % (word,))
        elif isinstance(end.get("lrn_status"), dict) and any(end["lrn_status"].get(b) != (word >> at) & 1
                                                             for b, at in bits.items()):
            wrong.append("lrn_status's word 0x%X is not its %d bits as report.json gives them" % (word, len(bits)))
    n = len(want["counts"]) + len(want["caps"]) + len(want["lrn_status"]) + 3
    if wrong:
        line = "%s registers at the end: NOT the model's: %s" % (name, "; ".join(wrong))
        return [line], line
    return ["%s registers at the end: %d of %d the model's" % (name, n, n)], None


def train_frames(folder, form):
    """The continuous stream's injected frames 0 .. H - 1, as `expect`'s stream part kept them: an (H, 1) array."""
    data = read_bytes(os.path.join(folder, "expect", "train-%s.bin" % form))
    return np.frombuffer(data, dtype=np.int16).reshape(-1, 1)


def probe_line(folder, form, name, data, info):
    """The named set solved from the card's own score words over the probe's records, by E2F's `probe` (the rank of
    the records' windows and the set, worked modulo 2^61 - 1 by its `rank_and_solution`, then checked on every record
    in integers), the windows the model's frames: against the model's named set, tap by tap."""
    first, count = info["probe"]
    want = coefficients(read_bytes(os.path.join(folder, "named-%s.blob" % form)))
    if len(data) < (first + count) * RECORD_BYTES:
        line = "== E2C PROBE %s: NOT RUN: the card's records end before record %d" % (name, first + count - 1)
        return [line], line
    recs = [{"index": j, "score": P0.RECORD.unpack_from(data, j * RECORD_BYTES)[3]} for j in range(first, first + count)]
    got = F.probe(train_frames(folder, form), recs, TAPS)
    head = "== E2C PROBE %s: records %d to %d" % (name, first, first + count - 1)
    if got["coefficients"] is None:
        line = "%s: the windows rank %d, below %d: no set solved" % (head, got["rank"], TAPS)
        return [line], line
    solved = list(got["coefficients"][0])
    taps = ["   tap %2d: card %d, model %d%s" % (k, c, m, "" if c == m else "  <- NOT the model's")
            for k, (c, m) in enumerate(zip(solved, want))]
    wrong = [k for k, (c, m) in enumerate(zip(solved, want)) if c != m]
    if wrong:
        k = wrong[0]
        line = "%s: tap %d: %d where the model's set has %d (%d tap(s) differ)" % (head, k, solved[k], want[k],
                                                                                 len(wrong))
        return [line] + taps, line
    if not got["exact"]:
        line = "%s: the set solved does not give the card's score at every one of the %d records" % (head, count)
        return [line] + taps, line
    return ["%s: the windows rank %d; the set solved from the card's own score words is the model's named set at all "
            "%d taps; it gives the card's score at all %d records" % (head, got["rank"], TAPS, count)] + taps, None


def reads_lines(folder, form, reads, info, epochs):
    """Each model's reads from the card's bytes, in stream order, against the statistics' reads of the continuous
    stream: every index, epoch, flag and score."""
    lines, bad = [], None
    for model in MODELS:
        stats = stats_reads(folder, form, model)
        got = sorted(reads.get(model, []))
        h = info["H"]
        first_bad = None
        for k, want in enumerate(stats):
            s = h + GRID - 1 + GRID * k
            if k >= len(got):
                first_bad = "the card's reads end at %d of %d" % (len(got), len(stats))
                break
            index, epoch, flags, score = got[k]
            if index != s:
                first_bad = "read %d is at %d, not %d" % (k, index, s)
            elif epoch != epochs[model] or flags != 0 or score != want:
                first_bad = "read at %d: epoch %d, flags %d, score %d where the continuous stream's is epoch %d, " \
                            "flags 0, score %d" % (s, epoch, flags, score, epochs[model], want)
            if first_bad:
                break
        if first_bad is None and len(got) != len(stats):
            first_bad = "the card gave %d reads; the continuous stream has %d" % (len(got), len(stats))
        if first_bad:
            lines.append("== E2C READS %s: DIFFER: %s" % (model, first_bad))
            bad = bad or lines[-1]
        else:
            lines.append("== E2C READS %s: %d reads, each the continuous stream's, epoch %d, flags 0"
                         % (model, len(stats), epochs[model]))
    return lines, bad


ENTRY_KEYS = ("epoch", "found", "threshold", "k", "above", "m", "threshold_epoch", "blob_sha256", "coefficients",
              "scores_identical_to_stats", "core_agrees", "pairs")
PART_KEYS = ("flags", "training_replay_differ", "probe", "epoch_ranks", "drift", "stream_sha256", "injection_sha256",
             "outcomes", "updates", "resets_made", "epoch_starts", "last_window_judged_at", "held_out_epochs")


def e2f_verdict(part):
    """E2F's verdict on one part: PASS when its `holds` and `not_as_stated` finds nothing. A part whose plan is not one
    of E2F's stated forms (a small plan's, in the tests) is not judged by `not_as_stated`, and is said so."""
    name = part.get("name")
    if name in ("short", "full"):
        reasons = F.not_as_stated([part], (name,))
    else:
        reasons = ["the plan %r is not one of E2F's stated forms" % (name,)]
    return ("PASS" if F.holds(part) and not reasons else "FAIL"), reasons


def card_part(lay, card):
    """E2F's own part made from the card: E2F's `evaluate`, run on what the card gave and on the model where the card
    gives nothing.
      - FROM THE CARD: the learner's records before H (E2F's training replay, probe, epochs' ranks and epoch starts read
        them), the named model's reads (its live entry), the frozen model's and the e1 filter's reads (each entry made
        by E2's own `entry_of` handed them, then marked, as a replay is, not of the stream), each operation's outcome
        at its canonical placement, and the flags of the learner's path.
      - FROM THE MODEL: the continuous stream's frames and noise (`continuous`), and the learner's run of [0, H), whose
        sets are the curve's: the curve is software's alone (E2F's limit 8).
    Returns the part, as JSON reads it back."""
    p = lay["plan"]
    h = p["A"]
    noise, train, held = continuous(lay)
    head = [r for r in lay["schedule"] if r["index"] < h]
    ops = [{"op": o["op"], "arg": o["arg"]} for o in lay["script"]]
    placed = [o["after"] for o in lay["script"]]
    _recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in noise[:h]), head, h, frozen_blob(),
                                                     F.placed_script(ops, placed), p["update_frames"], F.COUNT_BITS)
    got = {"plan": p, "records": card["records"], "learner": learner, "reads": card["named"],
           "outcomes": [(at, op, arg, name) for (at, op, arg, _model), name in zip(outcomes, card["outcomes"])],
           "train": np.frombuffer(train.tobytes(), dtype=np.int16),
           "held": np.frombuffer(held.tobytes(), dtype=np.int16),
           "noise": np.frombuffer(noise.tobytes(), dtype=np.int16), "flags": card["flags"],
           "held_out_epochs": sorted({r["epoch"] for r in card["named"]}),
           "injection_sha256": MR.digest("truth", lay["schedule"])[0]}
    original = E2.entry_of

    def entry_of(p_, got_, model, g, blob, epoch, reads=None):
        if reads is None and model in ("frozen", "e1"):
            e = original(p_, got_, model, g, blob, epoch, card[model])
            e["in_stream"], e["scores_identical_to_stats"] = False, None
            return e
        return original(p_, got_, model, g, blob, epoch, reads)
    E2.entry_of = entry_of
    try:
        part = F.evaluate(p, got)
    finally:
        E2.entry_of = original
    return json.loads(json.dumps(part))


def judge_lines(folder, form, lay, card):
    """E2F's judge on the card's reads (`card_part`): each entry's counts and the part's checks the software part's
    (software-<form>.json), and E2F's verdict the software part's."""
    path = os.path.join(folder, "software-%s.json" % form)
    if not os.path.exists(path):
        line = "== E2C E2F JUDGE: NOT RUN: no software part at %s" % path
        return [line], line
    software = read_json(path)
    try:
        part = card_part(lay, card)
    except (LearnRefusal, StatRefusal, Refusal, E2CRefusal) as e:
        line = "== E2C E2F JUDGE: NOT the software's: E2F's evaluation refused the card's reads, %s: %s" % (
            e.name, e.detail)
        return [line], line
    except (KeyError, IndexError, ValueError, TypeError, AssertionError) as e:   # E1's split asserts its reads' indexes
        line = "== E2C E2F JUDGE: NOT the software's: E2F's evaluation could not read the card's part (%s: %s)" % (
            type(e).__name__, e)
        return [line], line
    wrong = []
    theirs = dict(((e.get("model"), e.get("g")), e) for e in software.get("entries", []))
    mine = dict(((e.get("model"), e.get("g")), e) for e in part.get("entries", []))
    if sorted(theirs, key=str) != sorted(mine, key=str):
        wrong.append("the entries %r where the software's are %r" % (sorted(mine, key=str), sorted(theirs, key=str)))
    for key in sorted(theirs, key=str):
        for field in ENTRY_KEYS:
            if key in mine and mine[key].get(field) != theirs[key].get(field):
                wrong.append("%s g=%s %s %r where the software's is %r" % (key[0], key[1], field, mine[key].get(field),
                                                                         theirs[key].get(field)))
    for field in PART_KEYS:
        if part.get(field) != software.get(field):
            wrong.append("%s %r where the software's is %r" % (field, part.get(field), software.get(field)))
    verdict, reasons = e2f_verdict(part)
    want, _theirs = e2f_verdict(software)
    if verdict != want:
        wrong.append("the verdict %s where the software's is %s (%s)" % (verdict, want, "; ".join(reasons[:3])))
    if wrong:
        line = "== E2C E2F JUDGE: NOT the software's: %s" % "; ".join(wrong)
        return [line], line
    return ["== E2C E2F JUDGE: every entry's counts and the part's checks the software part's; E2F's verdict %s, the "
            "software's" % verdict], None


def moved_line(folder, form, runs_dir, info, learner_name, moved_name):
    """The short form's control on the card: the moved run IDENTICAL to its own model run (checked with the others),
    and different from the learner's model run first at the record the two model runs give, which must be the
    layout's predicted record and field, with the moved model's value."""
    try:
        mine = read_bytes(os.path.join(folder, "expect", moved_name + ".kept.bin"))
        theirs = read_bytes(os.path.join(folder, "expect", learner_name + ".kept.bin"))
        card = read_bytes(os.path.join(runs_dir, moved_name, "records.bin"))
    except OSError as e:
        return "== E2C CONTROL %s: NOT SEEN: its files are not there (%s)" % (moved_name, e)
    predicted = first_difference(mine, theirs)
    want = info["moved"]["predicted"]
    if predicted is None or predicted["record"] != want["record"] or predicted["field"] != want["field"]:
        return ("== E2C CONTROL %s: NOT SEEN: the model's own runs differ first at %r, not at E2F's predicted %r"
                % (moved_name, predicted, want))
    n = len(theirs)
    got = first_difference(card[:n], theirs)
    if got != predicted:
        return "== E2C CONTROL %s: NOT SEEN: it differs from %s's model first at %r, the prediction %r" % (
            moved_name, learner_name, got, predicted)
    return ("== E2C CONTROL %s: SEEN: different from %s's model first at record %d, %s, %d where %s's is %d, as "
            "predicted" % (moved_name, learner_name, predicted["record"], predicted["field"], predicted["a"],
                           learner_name, predicted["b"]))


def first_difference(a, b):
    """The first record at which two records files differ, its field and both values; or None."""
    n = min(len(a), len(b)) // RECORD_BYTES
    for r in range(n):
        x, y = a[r * RECORD_BYTES:(r + 1) * RECORD_BYTES], b[r * RECORD_BYTES:(r + 1) * RECORD_BYTES]
        if x != y:
            p, q = P0.RECORD.unpack(x), P0.RECORD.unpack(y)
            field = next(f for f, u, v in zip(P0.SCORE_FIELDS, p, q) if u != v)
            i = P0.SCORE_FIELDS.index(field)
            return {"record": r, "field": field, "a": p[i], "b": q[i]}
    return None if len(a) == len(b) else {"record": n, "field": None, "a": None, "b": None}


def compare(folder, runs_dir, form, out=print, e2f=True):
    """The judge. Prints its lines and the verdict; writes <runs>/card-e2c-<form>.json; returns 0 on PASS, else 1.
    `e2f=False` leaves E2F's judge on the card's reads out, for a test of another check; the verdict is then FAIL,
    "NOT RUN", whatever else holds."""
    info = form_info(folder, form)
    lines, failed, found = [], [], {}
    named_flags, outcomes = 0, None
    premise_path = os.path.join(folder, "expect", "%s.json" % form)
    premise = read_json(premise_path) if os.path.exists(premise_path) else {}
    if premise.get("premise") != "EQUAL":
        lines.append("== E2C PREMISE %s: NOT EQUAL or not made (%s)" % (form, premise_path))
        failed.append(lines[-1])
    epochs = {"named": info["named_epoch"], "frozen": 0, "e1": 0}
    reads = dict((m, []) for m in MODELS)
    order = read_order(folder, form)
    learner_data = {}
    for r in order:
        exp = read_json(os.path.join(folder, "expect", r["name"] + ".json"))
        run_dir = os.path.join(runs_dir, r["name"])
        try:
            data = read_bytes(os.path.join(run_dir, "records.bin"))
            report = read_json(os.path.join(run_dir, "report.json"))
            log_path = run_dir.rstrip("/\\") + ".log"
            log = open(log_path, encoding="utf-8").read() if os.path.exists(log_path) else ""
        except (OSError, ValueError) as e:
            lines.append("== E2C RUN %s: NOT RUN or its files unreadable (%s)" % (r["name"], e))
            failed.append(lines[-1])
            found[r["name"]] = {"files": str(e)}
            continue
        ident = P0.compare_blocks(data, exp, remake(folder, form, r, exp))
        passed = any(line.startswith("PASS host.run_case") for line in log.splitlines())
        ended = isinstance(report.get("run"), dict) and report["run"].get("records") == exp["records"] and passed
        flags = P0.flags_seen(data)
        head = "== E2C RUN %s: %s" % (r["name"], "IDENTICAL, %d records" % ident["records"] if ident["identical"]
                                      else "DIFFERENT: %r" % (ident["first"],))
        if flags != exp["flags"]:
            head += "; flags 0x%X seen where the model's are 0x%X" % (flags, exp["flags"])
        if not ended:
            head += "; the run did not end with every record and its PASS line (%s)" % (
                report.get("refused") or report.get("deadline") or report.get("failed") or "no PASS line")
        lines.append(head)
        ok = ident["identical"] and ended and flags == exp["flags"]
        bad = None if ok else head
        if r["learn"]:
            more, b1 = ops_lines(r["name"], exp, report)
            regs, b2 = registers_lines(r["name"], exp, report)
            lines += ["   " + x for x in more + regs]
            bad = bad or b1 or b2
            learner_data[r["name"]] = data
        if bad:
            failed.append(bad)
        if exp["model"] == "named":
            named_flags |= flags
        if r["name"] == order[0]["name"]:
            ops = (report.get("learner") or {}).get("ops")
            outcomes = [o.get("outcome") if isinstance(o, dict) else "MISSING" for o in ops] if isinstance(ops, list) \
                else None
        if exp["model"] is not None:
            try:
                reads[exp["model"]] += card_reads(data, exp["first"], exp["frames"], info["H"])
            except E2CRefusal as e:
                lines.append("== E2C READS %s: %s %s" % (r["name"], e.name, e.detail))
                failed.append(lines[-1])
        found[r["name"]] = {"identical": ident["identical"], "first": ident["first"], "ended": ended,
                            "sha256": sha(data)}
    learner_name = order[0]["name"]
    if learner_name in learner_data:
        more, bad = probe_line(folder, form, learner_name, learner_data[learner_name], info)
    else:
        more = ["== E2C PROBE %s: NOT RUN: no records of the learner's run" % learner_name]
        bad = more[0]
    lines += more
    if bad:
        failed.append(bad)
    more, bad = reads_lines(folder, form, reads, info, epochs)
    lines += more
    if bad:
        failed.append(bad)
    moved = [r["name"] for r in order if r["learn"] and r["name"] != learner_name]
    for name in moved:
        lines.append(moved_line(folder, form, runs_dir, info, learner_name, name))
        if ": SEEN:" not in lines[-1]:
            failed.append(lines[-1])
    lay, _info = layout_of_folder(folder, form)
    script = lay["script"]
    if not e2f:
        more = ["== E2C E2F JUDGE: NOT RUN: not asked for"]
        bad = more[0]
    elif learner_name not in learner_data or outcomes is None or len(outcomes) != len(script) \
            or len(learner_data[learner_name]) < info["H"] * RECORD_BYTES:
        more = ["== E2C E2F JUDGE: NOT RUN: the learner's run has not its records before H and its %d operations"
                % len(script)]
        bad = more[0]
    else:
        data = learner_data[learner_name]
        as_dicts = lambda xs: [{"index": i, "epoch": e, "flags": f, "score": s} for i, e, f, s in sorted(xs)]
        card = {"records": [dict(zip(P0.SCORE_FIELDS, P0.RECORD.unpack_from(data, j * RECORD_BYTES)))
                            for j in range(info["H"])],
                "named": as_dicts(reads["named"]), "frozen": as_dicts(reads["frozen"]), "e1": as_dicts(reads["e1"]),
                "outcomes": outcomes, "flags": named_flags}
        more, bad = judge_lines(folder, form, lay, card)
    lines += more
    if bad:
        failed.append(bad)
    verdict = "PASS" if not failed else "FAIL"
    lines.append("== E2C CARD VERDICT %s: %s%s" % (form, verdict, "" if not failed else ": %s" % failed[0]))
    for line in lines:
        out(line)
    write_json(os.path.join(runs_dir, "card-e2c-%s.json" % form), {"form": form, "verdict": verdict, "runs": found,
                                                                  "failed": failed, "spec_sha256": C.SPEC_SHA256})
    return 0 if verdict == "PASS" else 1


# ------------------------------------------------------------------ a day through the stand-in

def standin_day(folder, form, stride=37, faults=None):
    """Every run of a form's order through the first size's stand-in (hw/e2c/standin.py), into <folder>/runs. `faults`
    maps a run's name to keyword arguments of `standin.run` (a learner class, a seed, a script): a control's.
    Returns {name: run_case's exit code}."""
    from hw.e2c import standin
    runs_dir = os.path.join(folder, "runs")
    os.makedirs(runs_dir, exist_ok=True)
    codes = {}
    for r in read_order(folder, form):
        kwargs = dict((faults or {}).get(r["name"], {}))
        codes[r["name"]] = standin.run(folder, r, os.path.join(runs_dir, r["name"]), stride=stride, **kwargs)[0]
    return codes


def short(folder, out=say):
    """E2's short form through every step of the card day, the card the first size's stand-in: its cases held to E2F's
    own short run, its expectations, its four runs through run_piece and host.run_case, and the judge. Returns the
    judge's exit code. Each step's time is printed."""
    import time
    marks = [("start", time.perf_counter())]
    part = software_part(F.plan("short"))
    marks.append(("E2F's software part", time.perf_counter()))
    cases(folder, {"short": stated_layouts()["short"]}, {"short": part})
    marks.append(("cases", time.perf_counter()))
    expect(folder, "short", out=out)
    marks.append(("expect", time.perf_counter()))
    codes = standin_day(folder, "short")
    marks.append(("the four runs through the stand-in %r" % codes, time.perf_counter()))
    code = compare(folder, os.path.join(folder, "runs"), "short", out=out)
    marks.append(("compare", time.perf_counter()))
    for (_a, t0), (what, t1) in zip(marks, marks[1:]):
        out("E2C short: %s took %.1f s" % (what, t1 - t0))
    return code


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("cases")
    p.add_argument("folder")
    p.add_argument("--form", required=True, choices=FORMS)
    p.add_argument("--software", help="E2F's software part of the form: the lead's committed record for the full run; "
                                      "for the short form, made here by E2F's own run when not given")
    p = sub.add_parser("expect")
    p.add_argument("folder")
    p.add_argument("--form", required=True, choices=FORMS)
    p.add_argument("--part")
    p = sub.add_parser("compare")
    p.add_argument("folder")
    p.add_argument("runs")
    p.add_argument("--form", required=True, choices=FORMS)
    p = sub.add_parser("short")
    p.add_argument("folder")
    a = ap.parse_args(argv)
    if a.what == "short":
        return short(a.folder)
    if a.what == "cases":
        if a.software:
            part = read_json(a.software)
        elif a.form == "short":
            part = software_part(F.plan("short"))
        else:
            ap.error("--form full needs --software, the lead's committed record of E2F's full run (NAMED_SET otherwise)")
        runs = cases(a.folder, {a.form: stated_layouts()[a.form]}, {a.form: part})
        say("cases of the %s form written to %s: %d runs" % (a.form, a.folder, len(runs[a.form])))
        return 0
    if a.what == "expect":
        expect(a.folder, a.form, a.part)
        return 0
    return compare(a.folder, a.runs, a.form)


if __name__ == "__main__":
    sys.exit(main())
