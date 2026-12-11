"""Stage E3 cast for the whitening learner (E3W) on the card, the desktop's side: the cases, the model's expectations,
and the judging of the card's records (round 10, parcel E3W; docs/host/e3w.md).

    python hw/e3w/e3w.py cases   <cases> --form full --data <recordings> --parts <folder of e3w-<S>.json>
    python hw/e3w/e3w.py expect  <cases> --form full --data <recordings>
    python hw/e3w/e3w.py compare <cases> <runs> --form full --data <recordings>
    python hw/e3w/e3w.py short   <folder>     the short form through every step, the card the stand-in (a few minutes;
                                              not in the gate)

Run from the repository's root. DESKTOP ONLY: this file imports the model, the statistics package and the experiment
as E3W states it (tests/test_e3w_experiment.py), as hw/e2k/e2k.py imports E2K's. Nothing the box runs imports it.
`<recordings>` is the folder E3S's prep wrote (Data/runs/2026-11-30-r7/e3-recordings), one recording a block, named
as vectors/e3s/blocks.json names them; it is read, never written. The short form's recordings are the experiment's
own coloured stream, written by `short` under its folder, with the one changed recording beside them.

THE RUNS (hw/e3w/cut.py's `runs`; docs/host/e3w.md, section 2). Twelve a station, 48 in the full form, each replayed
from HBM by the image's replay in the source's place:
  <S>-w-learner   frames 0 to H + 87 blocks from the blank set at epoch 0: the learner's script, ("order", the
                  station's committed order) at 0, ("update", E), ("commit", c) at its window's lo + 1,024; the probe's
                  records c to H - 1; held-out blocks 0 to 86 under the set the fabric committed, epoch 1
  <S>-w-p1..p3    held-out blocks 87 to 399 under the named set, host-loaded at epoch 1
  <S>-v-learner, <S>-v-p1..p3     the same at order 0: v1.0's learner
  <S>-m-p0..p3    held-out blocks 0 to 399 under e0's matched filter at epoch 0
The short form, the stand-in's: s-w-learner (order 2) and s-v-learner (order 0), each frames 0 to L of the short
form's stream; s-matched, H to L under the matched filter; s-changed, s-matched's piece with one sample of one
held-out recording moved by one, its hash made again (the control).

THE EXPECTATIONS (`expect`): each run made by the model from the same files: the learn runs through EW's run loop
(hw/ew/order.py's `learner_run`, which knows the operation "order"; imported, not edited, on the lead's ruling of
2026-12-10; the stand-in's learn runs on its `OrderReplayCard`), the load runs through the model's core; their records' SHA-256 whole and by blocks, flags, reads and head
in the shape hw/e3c/keep.py reads on the box. A learn run's set must be its software part's (NAMED_SET), its outcomes
all made, its registers at the end the model's (lrn_order and lrn_cap_order among them). THE PREMISE: each model's
reads over its runs are the statistics' reads of the continuous held-out stretch, every one once (PIECE_READS).

THE JUDGING (`compare`), each line on its authority:
  - bit identity (the model's): every run's records against the model's (`== E3W RUN`); each learner operation's
    outcome and bracket inside its window, the order's write before the update's naming, and every register at the
    end (E2C's lines, and the order's); the probe's set solved from the card's own score words (`== E3W PROBE`); every
    read against the continuous stream's (`== E3W READS`); the s-changed control (`== E3W CONTROL`);
  - THE EXPERIMENT'S OWN PART ON THE CARD'S READS (`== E3W PART`, `== E3W JUDGE`): tests/test_e3w_experiment.py's
    `evaluate`, handed the card's reads for the three models' entries and the card's records 0 .. H - 1 and first
    held-out trials for each learner run; the part the software's key for key, and the experiment's judge printing
    what it printed on the software parts, byte for byte. That the counts are equal is no evidence about sensitivity:
    they are equal exactly when every read is the model's. The curve is software's alone.

WHAT IT CANNOT SEE: the card's frames, which never come back (only its records do); anything of the fabric's clocks;
a difference that keeps a block's SHA-256.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import struct
import sys
from array import array

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tests"), os.path.join(ROOT, "docs", "studies", "e3")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from spec import constants as C  # noqa: E402
from model import inject, source  # noqa: E402
from model import learner as ML  # noqa: E402
from model import records as MR  # noqa: E402
from model.detector import Core  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_e3w_experiment as X  # noqa: E402  the experiment as E3W states it

from host import library as L  # noqa: E402
from hw.e0c import pieces as P0  # noqa: E402
from hw.e2c import e2c as C2  # noqa: E402  E2C's learner lines: ops_lines, registers_lines, end_of
from hw.e2k import e2k as K2  # noqa: E402  E2K's Kept, check_run and run_end, with this file's remake
from hw.e3c import cut as E3CUT  # noqa: E402
from hw.e3w import cut as W  # noqa: E402
from hw.e3w.errors import E3WRefusal  # noqa: E402
from hw.ew import order as EWK  # noqa: E402  EW's order code, bound to no experiment: the loop and the cards

PROFILE, TAPS, GRID, HEAD = X.PROFILE, X.TAPS, 64, 64
BLOCK = K2.BLOCK                    # records a block hash covers, as E2K's
RECORD_BYTES = P0.RECORD_BYTES
MOST = E3CUT.most_frames(PROFILE)   # 7,894,923 under s16x1: a piece beside its replay in one segment
FORMS = ("short", "full")
SIGMA = (1477, 1)                   # the table run_case is handed; a replay run draws no noise from it
FREE_FLOOR = W.FREE_FLOOR
TRACE_BYTES = W.TRACE_BYTES
CHANGED_AT = 100017                 # the s-changed control's sample: local to s-matched's piece
LOADED = {"w": "named.blob", "v": "v1.blob"}
MODEL_OF = {"w": "named", "v": "v1", "m": "matched"}
ORDER_KEYS = ("lrn_order", "lrn_cap_order")

if C.PROFILES[PROFILE]["channels"] != 1:
    raise ImportError("E3W is one channel of 16 bits (%s); this file keeps a sample a frame" % PROFILE)


def sha(data):
    return hashlib.sha256(data).hexdigest()


read_json, write_json, read_bytes, write_bytes, say = K2.read_json, K2.write_json, K2.read_bytes, K2.write_bytes, K2.say


def blob_hash(blob):
    return K2.blob_hash(blob)


def payload_sha256(path):
    """A recording's payload SHA-256, by the host's own reader of the format (host/library.py, `check_recording`)."""
    _payload, _n, digest = L.check_recording(read_bytes(path), PROFILE)
    return digest


# ------------------------------------------------------------------ a station's layout, its scripts and its runs

def host_script(p, order):
    """The learner's script as run_case reads it, and each operation's window: ("order", `order`) at 0, then the
    experiment's update and commit at their placements and windows (tests/test_e3w_experiment.py, `script_of`). Held
    to the model's script the experiment runs. The order's window is [0, the update's window's end], not EW's
    `with_order`'s [0, the update's placement]: the update is placed at 0, the host makes each operation after
    krn_start, so on the card the order's write lands past index 0; what the model needs is that it lands before
    the update's naming, which the host's order of operations gives and `order_lines` checks, and that the naming is
    inside the update's window."""
    model, wins, placed = X.script_of(p, order)
    ops = [{"op": "order", "arg": order, "after": 0}, {"op": "update", "arg": p["update"], "after": placed[0]},
           {"op": "commit", "arg": p["commit"], "after": placed[1]}]
    windows = [[0, wins[0][1]], list(wins[0]), list(wins[1])]
    if EWK.model_script(ops) != {k: list(v) for k, v in model.items()}:
        raise E3WRefusal("CASE_SET", "the host's script %r is not the experiment's %r" % (ops, model))
    return ops, windows


def short_pieces(st, most=MOST):
    """The short form's two pieces: the learner's, frames 0 to L; the held stretch's, H to L. PIECE_LENGTH or
    PIECE_CUT."""
    pcs = {"learner": W.Piece("learner", 0, st["L"]), "held": W.Piece("held", st["H"], st["L"] - st["H"])}
    starts = {e["first"] for e in st["listing"]}
    for pc in pcs.values():
        if pc.first not in starts:
            raise E3WRefusal("PIECE_CUT", "piece %s starts at %d, not a recording's first frame" % (pc.name, pc.first))
        if pc.frames > most:
            raise E3WRefusal("PIECE_LENGTH", "piece %s holds %d frames; one segment holds %d beside its replay"
                             % (pc.name, pc.frames, most))
    return pcs


def layout(form, station, order, rows=None, made=None):
    """One station of a form as the card runs it: its plan, stream, schedule, pieces, the two learner scripts, and its
    runs. `rows` is the short form's listing (the recordings the experiment wrote). `made`, for the card's tests on a
    small plan only, is {"plan", "stream", "schedule", "committed"} in the short form's place; its rule 1 is its own
    digest, and the stated forms never take it."""
    if form not in FORMS:
        raise E3WRefusal("CASE_SET", "there is no form %r: %s" % (form, " or ".join(FORMS)))
    if (form == "short") != (station == "short" or made is not None):
        raise E3WRefusal("CASE_SET", "the %s form has no station %r" % (form, station))
    if made is not None:
        p, sched, committed = dict(made["plan"]), list(made["schedule"]), made["committed"]
    else:
        p, sched, committed = X.plan_for(station), X.schedule_of(station), None
    X.check_injection_set(station, sched, committed)
    if form == "short":
        if order != X.committed_order("short"):
            raise E3WRefusal("ORDER_SET", "the short form's order is %d, the rule's; not %r" % (X.SHORT_RULE["order"],
                                                                                               order))
        st = dict(made["stream"] if made is not None else W.short_layout(), listing=[dict(r) for r in rows])
        pcs = short_pieces(st)
    else:
        if order != X.committed_order(station):
            raise E3WRefusal("ORDER_SET", "%s: order %r is not the committed one" % (station, order))
        st = W.stream(station)
        pcs = W.pieces(st)
        W.check_joined(st, pcs, sched)
    scripts = {"w": host_script(p, order), "v": host_script(p, 0)}
    return {"form": form, "station": station, "plan": p, "stream": st, "schedule": sched, "pieces": pcs,
            "order": order, "scripts": scripts, "runs": runs_of(form, station, order), "committed": committed,
            "made": made}


def runs_of(form, station, order):
    """The station's runs, in the card day's order: dicts of name, case, blob, epoch, kind (learn or load), script."""
    if form == "short":
        s = station
        return [{"name": "s-w-learner", "case": "%s/learner" % s, "blob": "blank.blob", "epoch": X.BLANK_EPOCH,
                 "kind": "learn", "script": "%s/script-w.json" % s},
                {"name": "s-v-learner", "case": "%s/learner" % s, "blob": "blank.blob", "epoch": X.BLANK_EPOCH,
                 "kind": "learn", "script": "%s/script-v.json" % s},
                {"name": "s-matched", "case": "%s/held" % s, "blob": "matched.blob", "epoch": X.BLANK_EPOCH,
                 "kind": "load", "script": "-"},
                {"name": "s-changed", "case": "%s/changed" % s, "blob": "matched.blob", "epoch": X.BLANK_EPOCH,
                 "kind": "load", "script": "-"}]
    out = []
    for x in W.runs(station, order):
        case = "%s/%s" % (station, x["piece"])
        if x["kind"] == "learn":
            out.append({"name": x["name"], "case": case, "blob": "blank.blob", "epoch": X.BLANK_EPOCH, "kind": "learn",
                        "script": "%s/script-%s.json" % (station, x["model"])})
        else:
            epoch = X.LEARNED_EPOCH if x["model"] in LOADED else X.BLANK_EPOCH
            if x["epoch"] != epoch:
                raise E3WRefusal("CASE_SET", "%s: the cut loads at epoch %r; the experiment's is %d" % (x["name"],
                                                                                                     x["epoch"], epoch))
            out.append({"name": x["name"], "case": case, "kind": "load", "script": "-", "epoch": epoch,
                        "blob": "%s/%s" % (station, LOADED[x["model"]]) if x["model"] in LOADED else "matched.blob"})
    return out


def model_of(r):
    """The model a run reads for: named, v1 or matched; None for the control."""
    if r["name"] == "s-changed":
        return None
    if r["name"] == "s-matched":
        return "matched"
    return MODEL_OF[r["name"].split("-")[1]]


def station_of(r):
    return r["case"].split("/", 1)[0]


def order_line(r):
    return "%s %s %s %d %s %s" % (r["name"], r["case"], r["blob"], r["epoch"], r["kind"], r["script"])


def read_order(folder, form):
    out = []
    with open(os.path.join(folder, "order-%s.txt" % form), encoding="utf-8") as f:
        for line in f.read().split("\n"):
            if not line:
                continue
            v = line.split(" ")
            if len(v) != 6 or v[4] not in ("learn", "load"):
                raise E3WRefusal("CASE_SET", "order-%s.txt's line %r is not six fields, its fifth learn or load"
                                 % (form, line))
            out.append({"name": v[0], "case": v[1], "blob": v[2], "epoch": int(v[3]), "kind": v[4], "script": v[5]})
    return out


def case_piece(lay, case):
    tail = case.split("/", 1)[1]
    return lay["pieces"]["held" if tail == "changed" else tail]


def box_records(lays):
    """(the bytes of records.bin the box keeps to the day's end, the largest it holds and then removes): a learn run's
    records are kept (the probe and the training replay read them); in the full form a host-loaded run's are removed
    once keep finds it IDENTICAL; the short form keeps every run's."""
    sizes = [(lay["form"], r["kind"], case_piece(lay, r["case"]).frames * RECORD_BYTES)
             for lay in lays for r in lay["runs"]]
    if sizes and sizes[0][0] == "short":
        return sum(s for _f, _k, s in sizes), 0
    return sum(s for _f, k, s in sizes if k == "learn"), max([s for _f, k, s in sizes if k != "learn"] or [0])


# ------------------------------------------------------------------ the cases

def sets_of(lay, part):
    """The named set and v1.0's, packed again from the software part's coefficients and held to its blob hashes; the
    part held to the layout (its station, order and plan). NAMED_SET otherwise."""
    if part.get("station") != lay["station"] or part.get("order") != lay["order"] or \
            part.get("plan") != json.loads(json.dumps(lay["plan"])):
        raise E3WRefusal("NAMED_SET", "the software part is not this station's: its station, order or plan")
    out = {}
    for k in ("named", "v1"):
        m = part["models"][k]
        blob = X.blob_of(m["coefficients"])
        if blob_hash(blob) != m["blob_sha256"]:
            raise E3WRefusal("NAMED_SET", "the software part's %s coefficients do not pack to its blob hash" % k)
        out[k] = blob
    return out


def changed_offset(coeffs):
    """How many records after a moved sample the matched filter's score first moves: the statistics' filter on a unit
    impulse (stats/matched.py), so that the prediction is not the model's."""
    x = np.zeros(4 * TAPS, dtype=np.int64)
    x[2 * TAPS] = 1
    s = stat_matched.matched_scores(x.reshape(-1, 1), PROFILE, coeffs)
    moved = [i for i in range(len(s)) if s[i] != 0]
    return moved[0] - 2 * TAPS


def changed_recording(lay, data):
    """The s-changed control's recording: the held piece's recording holding its local frame CHANGED_AT, written again
    beside the form's own with that one sample moved by one (down at the range's top), its header's hash made again
    (`model.source.record`). Returns (the listing row it replaces, its new row, the stream index changed)."""
    held = lay["pieces"]["held"]
    at = held.first + CHANGED_AT
    row = [e for e in lay["stream"]["listing"] if e["first"] <= at < e["first"] + e["frames"]][0]
    frames = list(source.Replay(PROFILE, os.path.join(data, row["file"])))
    k = at - row["first"]
    v = frames[k][0]
    frames[k] = (v - 1 if v >= C.PROFILES[PROFILE]["sample_max"] else v + 1,)
    name = row["file"][:-len(".und")] + "-changed.und"
    path = os.path.join(data, name)
    source.record(PROFILE, frames, path)
    return row, dict(row, file=name, payload_sha256=payload_sha256(path)), at


def write_case(folder, lay, case, pc, common, rep=None):
    sched = W.schedule_of(pc, lay["schedule"])
    rep = W.replay_of(lay["stream"], pc) if rep is None else rep
    write_json(os.path.join(folder, case, "piece.json"), dict(common, case=case, first=pc.first, frames=pc.frames,
                                                              truth=len(sched)))
    write_json(os.path.join(folder, case, "schedule.json"), sched)
    write_json(os.path.join(folder, case, "replay.json"), rep)
    return rep


def cases(folder, lays, data, parts):
    """Every case of a form under `folder`: table.json, blank.blob, matched.blob; for each station its named and v1.0
    sets packed from its software part (`parts`, by station), its two scripts, its software part, and each case's
    piece.json, schedule.json and replay.json; the short form's changed recording and case; the order file,
    recordings.sha256 and cases.json."""
    form = lays[0]["form"]
    os.makedirs(folder, exist_ok=True)
    write_json(os.path.join(folder, "table.json"), C2.table())
    write_bytes(os.path.join(folder, "blank.blob"), X.blank_blob())
    write_bytes(os.path.join(folder, "matched.blob"), X.E3S.matched_blob())
    reps, info, runs, changed = {}, {}, [], None
    for lay in lays:
        s, p = lay["station"], lay["plan"]
        sets = sets_of(lay, parts[s])
        for k, blob in sets.items():
            write_bytes(os.path.join(folder, s, "%s.blob" % k), blob)
        for k, (ops, windows) in lay["scripts"].items():
            write_json(os.path.join(folder, s, "script-%s.json" % k), ops)
            write_json(os.path.join(folder, s, "windows-%s.json" % k), windows)
        write_json(os.path.join(folder, s, "software.json"), parts[s])
        common = {"station": s, "profile": PROFILE, "sigma": list(SIGMA), "seed": 0, "block": BLOCK,
                  "count_bits": X.COUNT_BITS, "update_frames": p["update_frames"], "order_max": X.ORDER_MAX,
                  "spec_sha256": C.SPEC_SHA256}
        for name, pc in lay["pieces"].items():
            reps["%s/%s" % (s, name)] = write_case(folder, lay, "%s/%s" % (s, name), pc, common)
        if form == "short":
            row, new, at = changed_recording(lay, data)
            pc = lay["pieces"]["held"]
            swapped = {"file": new["file"], "payload_sha256": new["payload_sha256"]}
            rep = {"frames": pc.frames, "recordings": [swapped if r["file"] == row["file"] else r
                                                       for r in reps["%s/held" % s]["recordings"]]}
            W.check_replay(dict(lay["stream"], listing=lay["stream"]["listing"] + [new]), pc, rep)
            reps["%s/changed" % s] = write_case(folder, lay, "%s/changed" % s, pc, common, rep)
            record = at - pc.first + changed_offset(X.E3S.matched_coefficients())
            changed = {"file": new["file"], "replaces": row["file"], "payload_sha256": new["payload_sha256"],
                       "stream_index": at, "record": record, "field": "score", "against": "s-matched"}
        runs += lay["runs"]
        info[s] = {"order": lay["order"], "plan": p, "H": p["H"], "L": p["length"], "probe": list(p["probe"]),
                   "named_sha256": blob_hash(sets["named"]), "v1_sha256": blob_hash(sets["v1"]),
                   "listing": lay["stream"]["listing"], "windows": {k: w for k, (_o, w) in lay["scripts"].items()},
                   "pieces": dict((n, [pc.first, pc.frames]) for n, pc in lay["pieces"].items()),
                   "made": lay["made"]}
    with open(os.path.join(folder, "order-%s.txt" % form), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(order_line(r) for r in runs) + "\n")
    files = sorted({r["file"] for rep in reps.values() for r in rep["recordings"]})
    with open(os.path.join(folder, "recordings.sha256"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join("%s  %s\n" % (sha(read_bytes(os.path.join(data, n))), n) for n in files))
    frames = sum(case_piece(lay, r["case"]).frames for lay in lays for r in lay["runs"])
    kept, removed = box_records(lays)
    recordings_bytes = sum(os.path.getsize(os.path.join(data, n)) for n in files)
    got = {"form": form, "stations": info, "runs": [r["name"] for r in runs], "frames": frames,
           "records_bytes": frames * RECORD_BYTES, "recordings": len(files), "recordings_bytes": recordings_bytes,
           "box_kept_records_bytes": kept, "box_largest_removed_bytes": removed,
           "box_needs_bytes": FREE_FLOOR + (kept + removed + len(runs) * TRACE_BYTES + recordings_bytes) * 5 // 4,
           "changed": changed}
    path = os.path.join(folder, "cases.json")
    forms = {}
    if os.path.exists(path):
        before = read_json(path)
        if before.get("spec_sha256") != C.SPEC_SHA256:
            raise E3WRefusal("CASE_SET", "%s holds cases of another definition" % path)
        forms = before["forms"]
    forms[form] = got
    write_json(path, {"forms": forms, "spec_sha256": C.SPEC_SHA256, "record_bytes": RECORD_BYTES})
    return runs


def layouts_of_folder(folder, form):
    """The layouts a cases folder holds, by station, and its form's entry of cases.json; each layout made again from
    the committed rule and order and held to what the folder says."""
    got = read_json(os.path.join(folder, "cases.json"))
    if got.get("spec_sha256") != C.SPEC_SHA256 or form not in got.get("forms", {}):
        raise E3WRefusal("CASE_SET", "%s holds no %s form of this definition" % (folder, form))
    info = got["forms"][form]
    lays = {}
    for s, st in info["stations"].items():
        lay = layout(form, s, st["order"], st["listing"] if form == "short" else None, st.get("made"))
        if json.loads(json.dumps({k: w for k, (_o, w) in lay["scripts"].items()})) != st["windows"]:
            raise E3WRefusal("CASE_SET", "%s: the cases' windows are not the experiment's" % s)
        lays[s] = lay
    return lays, info


# ------------------------------------------------------------------ the model's side

def replayed(data, rep, seen):
    """The frames of a replay list, each recording by `model.source.Replay` (REPLAY_HASH for a payload not its
    header's), each header's hash the list's (REPLAY_HASH otherwise). `seen` gains each in order."""
    for r in rep["recordings"]:
        path = os.path.join(data, r["file"])
        block = source.Replay(PROFILE, path)
        h = payload_sha256(path)
        if h != r["payload_sha256"]:
            raise Refusal("REPLAY_HASH", "%s: its payload's SHA-256 is %s, the list's %s" % (r["file"], h,
                                                                                            r["payload_sha256"]))
        seen.append(h)
        yield from block


def end_of(got, pc):
    """A learn run's registers at the end as the fabric reads them: E2C's, and the order's two rows."""
    learner = got["learner"]
    out = C2.end_of(learner, got["latch"], pc["update_frames"], pc["count_bits"])
    out["lrn_order"] = learner.order_in_force
    out["lrn_cap_order"] = pc["order_max"]
    return out


def summary_of(got, pc):
    learner = got["learner"]
    return {"outcomes": got["outcomes"], "end": end_of(got, pc),
            "updates": [{"u": u["u"], "counts": list(u["counts"]), "order": u["order"], "outcome": u["outcome"],
                         "name": u["name"], "blob_sha256": None if u["blob"] is None else blob_hash(u["blob"])}
                        for u in learner.updates]}


def model_run(folder, data, r, sink, learner_class=ML.Learner):
    """One run of an order file by the model alone, each record handed to `sink`: its case's recordings through the
    model's replay and injector, then EW's loop with the script (a learn run) or the core. Returns the loop's answer
    for a learn run, else None."""
    d = os.path.join(folder, r["case"])
    pc = read_json(os.path.join(d, "piece.json"))
    sched, rep = read_json(os.path.join(d, "schedule.json")), read_json(os.path.join(d, "replay.json"))
    injected, truth = inject.inject(PROFILE, replayed(data, rep, []), sched, pc["frames"])
    blob = read_bytes(os.path.join(folder, r["blob"]))
    if r["kind"] == "learn":
        return EWK.learner_run(injected, truth, blob, read_json(os.path.join(folder, r["script"])), pc["update_frames"],
                               pc["count_bits"], sink, r["epoch"], learner_class=learner_class)
    core = Core(blob, r["epoch"])
    for frame in injected:
        sink(core.step(frame))
    return None


class _Made(Exception):
    """The records asked of `remake` are made: the model's run stops there."""


def remake(folder, data, r):
    """`hw.e0c.pieces.compare_blocks`'s remake for run `r`: the model's canonical bytes of records first .. first +
    count - 1, made again by `model_run` and stopped once made; called only when a block differs."""
    def make(first, count):
        got, n = bytearray(), [0]

        def sink(rec):
            if first <= n[0] < first + count:
                got.extend(MR.pack("score", rec))
            n[0] += 1
            if n[0] >= first + count:
                raise _Made()
        try:
            model_run(folder, data, r, sink)
        except _Made:
            pass
        return bytes(got)
    return make


def case_runs(folder, data, case, runs, whole=(), train=None):
    """Every run of `runs` on one case in one pass over its frames: a learn run alone (EW's loop), else each run's core.
    Returns ({run name: Kept}, the learn run's summary or None, the replayed payloads' SHA-256). `train`, a list, gains
    a learn run's injected samples 0 .. H - 1 (H the piece's own `train_to`)."""
    d = os.path.join(folder, case)
    pc = read_json(os.path.join(d, "piece.json"))
    sched, rep = read_json(os.path.join(d, "schedule.json")), read_json(os.path.join(d, "replay.json"))
    seen = []
    injected, truth = inject.inject(PROFILE, replayed(data, rep, seen), sched, pc["frames"])
    kept = dict((r["name"], K2.Kept(pc["block"], r["name"] in whole)) for r in runs)
    summary = None
    if any(r["kind"] == "learn" for r in runs):
        if len(runs) != 1:
            raise E3WRefusal("CASE_SET", "a learn run is made alone: %r" % [r["name"] for r in runs])
        r = runs[0]

        def frames():
            for j, frame in enumerate(injected):
                if train is not None and j < train[0]:
                    train[1].append(frame[0])
                yield frame
        got = EWK.learner_run(frames(), truth, read_bytes(os.path.join(folder, r["blob"])),
                              read_json(os.path.join(folder, r["script"])), pc["update_frames"], pc["count_bits"],
                              kept[r["name"]].add, r["epoch"])
        summary = summary_of(got, pc)
    else:
        cores = [(kept[r["name"]], Core(read_bytes(os.path.join(folder, r["blob"])), r["epoch"])) for r in runs]
        for frame in injected:
            for k, core in cores:
                k.add(core.step(frame))
    if seen != [r["payload_sha256"] for r in rep["recordings"]]:
        raise E3WRefusal("PIECE_SET", "case %s: the recordings replayed are not its list's" % case)
    for k in kept.values():
        if k.records != pc["frames"]:
            raise E3WRefusal("RUN_LENGTH", "case %s: %d records of %d frames" % (case, k.records, pc["frames"]))
    return kept, summary, seen


def expect(folder, form, data, out=say):
    """Every run's expectation of a form, then the premise. Writes expect/<run>.json (keep.py's shape, and a learn
    run's summary, script and windows), <run>.reads and <run>.head (and <run>.records for the short form's s-matched
    and s-changed), train-<S>.bin, stats-<S>-<model>.bin and <S>.json."""
    lays, info = layouts_of_folder(folder, form)
    order = read_order(folder, form)
    whole = ("s-matched", "s-changed") if form == "short" else ()
    found = {}
    groups, loads = [], {}
    for r in order:                     # a learn run alone; the load runs of a case together, in one pass
        if r["kind"] == "learn":
            groups.append((r["case"], [r]))
        elif r["case"] in loads:
            loads[r["case"]].append(r)
        else:
            loads[r["case"]] = [r]
            groups.append((r["case"], loads[r["case"]]))
    for case, runs in groups:
        s = station_of(runs[0])
        lay, st = lays[s], info["stations"][s]
        train = (lay["plan"]["H"], array("h")) if runs[0]["kind"] == "learn" else None
        kept, summary, seen = case_runs(folder, data, case, runs, whole, train)
        pc = read_json(os.path.join(folder, case, "piece.json"))
        for r in runs:
            k = kept[r["name"]]
            exp = dict(k.done(), name=r["name"], case=case, blob=r["blob"], epoch=r["epoch"], kind=r["kind"],
                       model=model_of(r), first=pc["first"], frames=pc["frames"], replay_sha256=seen,
                       spec_sha256=C.SPEC_SHA256)
            if summary is not None:
                which = "w" if model_of(r) == "named" else "v"
                want = st["named_sha256"] if which == "w" else st["v1_sha256"]
                if any(o is not None for o in summary["outcomes"]) or summary["end"]["lrn_refusal"] is not None:
                    raise E3WRefusal("CASE_SET", "%s: the model's outcomes at the placements are %r"
                                     % (r["name"], summary["outcomes"]))
                if [u["blob_sha256"] for u in summary["updates"]] != [want]:
                    raise E3WRefusal("NAMED_SET", "%s: the learner's sets are %r, not the software part's %s"
                                     % (r["name"], [u["blob_sha256"] for u in summary["updates"]], want))
                exp.update(summary, script=read_json(os.path.join(folder, r["script"])), windows=st["windows"][which])
                path = os.path.join(folder, "expect", "train-%s.bin" % s)
                if os.path.exists(path) and read_bytes(path) != train[1].tobytes():
                    raise E3WRefusal("CASE_SET", "%s: the training frames are not the other learn run's" % r["name"])
                write_bytes(path, train[1].tobytes())
            write_json(os.path.join(folder, "expect", r["name"] + ".json"), exp)
            write_bytes(os.path.join(folder, "expect", r["name"] + ".reads"), bytes(k.reads))
            write_bytes(os.path.join(folder, "expect", r["name"] + ".head"), bytes(k.head))
            if k.whole is not None:
                write_bytes(os.path.join(folder, "expect", r["name"] + ".records"), bytes(k.whole))
            out("expect %s: %d records, %s, flags %d" % (r["name"], exp["records"], exp["sha256"][:16], exp["flags"]))
            found[r["name"]] = exp
    for s, lay in lays.items():
        premise(folder, lay, data, [r for r in order if station_of(r) == s], info["stations"][s], out)
    if form == "short":
        ch = info["changed"]
        got = C2.first_difference(read_bytes(os.path.join(folder, "expect", "s-changed.records")),
                                  read_bytes(os.path.join(folder, "expect", "s-matched.records")))
        if got is None or (got["record"], got["field"]) != (ch["record"], ch["field"]):
            raise E3WRefusal("CASE_SET", "the model's s-changed run differs from its s-matched run first at %r, not at "
                             "the record the statistics predict, %d" % (got, ch["record"]))
        out("expect s-changed: the model's run differs from s-matched's first at record %d, score %d where it is %d, "
            "as the statistics' filter predicts" % (got["record"], got["a"], got["b"]))
    return found


def held_stretch(lay, data):
    """The continuous held-out stretch [H, L), injected, an int16 array: the listing's held-out recordings, each by rule
    6's reader, and the schedule's pulses by the experiment's injector (held to the model's in the gate)."""
    p, st = lay["plan"], lay["stream"]
    rows = [e for e in st["listing"] if e["first"] >= p["H"]]
    return X.add_pulses(X.read_stretch(rows, data), lay["schedule"], p["H"])


def coefficients_by_model(folder, s):
    return {"named": X.coefficients_of(read_bytes(os.path.join(folder, s, "named.blob"))),
            "v1": X.coefficients_of(read_bytes(os.path.join(folder, s, "v1.blob"))),
            "matched": X.E3S.matched_coefficients()}


def premise(folder, lay, data, order, st, out=say):
    """THE PREMISE: each model's reads over its runs, in stream order, are the statistics' reads (E1's
    `stat_scores_at_reads`, exact for integer sets) of the continuous held-out stretch, every one once. PIECE_READS."""
    s, h = lay["station"], lay["plan"]["H"]
    x = held_stretch(lay, data)
    counted = {}
    for model, coeffs in coefficients_by_model(folder, s).items():
        if not stat_matched.scores_are_exact(PROFILE, coeffs):
            raise E3WRefusal("PIECE_READS", "%s: the statistics' filter is not exact for the %s set" % (s, model))
        stats = [int(v) for v in X.E1.stat_scores_at_reads(x, coeffs).tolist()]
        write_bytes(os.path.join(folder, "expect", "stats-%s-%s.bin" % (s, model)),
                    struct.pack("<%dq" % len(stats), *stats))
        mine = {}
        for r in order:
            if model_of(r) != model:
                continue
            first = read_json(os.path.join(folder, r["case"], "piece.json"))["first"]
            for rec in K2.model_reads(read_bytes(os.path.join(folder, "expect", r["name"] + ".reads")), first):
                if rec["index"] >= h + GRID - 1:
                    if rec["index"] in mine:
                        raise E3WRefusal("PIECE_READS", "%s %s: two runs read stream index %d" % (s, model,
                                                                                              rec["index"]))
                    mine[rec["index"]] = rec["score"]
        want = dict((h + GRID - 1 + GRID * k, v) for k, v in enumerate(stats))
        if mine != want:
            bad = sorted(set(mine) ^ set(want)) or [i for i in sorted(want) if mine[i] != want[i]]
            raise E3WRefusal("PIECE_READS", "%s %s: the model's pieces read %d records and the continuous stream %d; "
                             "the first at odds is stream index %d" % (s, model, len(mine), len(want), bad[0]))
        counted[model] = len(mine)
    write_json(os.path.join(folder, "expect", "%s.json" % s), {"station": s, "premise": "EQUAL", "reads": counted,
                                                               "spec_sha256": C.SPEC_SHA256})
    out("expect %s: the premise EQUAL: every run's reads the statistics' reads of the continuous held-out stretch, %r"
        % (s, counted))


# ------------------------------------------------------------------ the card's side

def check_run(folder, runs_dir, r, data):
    """E2K's `check_run`, unchanged, with this file's `remake` (EW's loop for a learn run) in place of E2K's."""
    original = K2.remake
    K2.remake = remake
    try:
        return K2.check_run(folder, runs_dir, r, data)
    finally:
        K2.remake = original


def run_line(got):
    if got["ok"]:
        return "== E3W RUN %s: IDENTICAL, every record the model's; its kept reads and head the model's; its replay " \
               "read back its list's" % got["name"]
    return "== E3W RUN %s: NOT AS IT MUST BE: %s" % (got["name"], "; ".join(got["why"]))


def order_lines(name, exp, report):
    """(lines, the first failing line or None): the order's write made before the update's naming, and lrn_order and
    lrn_cap_order at the end the model's."""
    ops = (report.get("learner") or {}).get("ops") or []
    end = (report.get("learner") or {}).get("end") or {}
    wrong = []
    if len(ops) < 2 or ops[0].get("op") != "order" or ops[1].get("op") != "update" or \
            type(ops[0].get("next_index_after")) is not int or type(ops[1].get("next_index_before")) is not int or \
            ops[0]["next_index_after"] > ops[1]["next_index_before"]:
        wrong.append("the order's write is not made before the update's naming: %r" % ops[:2])
    for key in ORDER_KEYS:
        if end.get(key, "missing") != exp["end"][key]:
            wrong.append("%s %r where the model has %r" % (key, end.get(key, "missing"), exp["end"][key]))
    if wrong:
        line = "%s the order: NOT the model's: %s" % (name, "; ".join(wrong))
        return [line], line
    return ["%s the order: %d written before the update's naming; lrn_order %d and lrn_cap_order %d at the end, the "
            "model's" % (name, exp["script"][0]["arg"], exp["end"]["lrn_order"], exp["end"]["lrn_cap_order"])], None


def records_of(data, first, count):
    return [dict(zip(("index", "epoch", "flags", "score"), P0.RECORD.unpack_from(data, j * RECORD_BYTES)))
            for j in range(first, first + count)]


def probe_line(folder, s, name, data, info):
    """The run's set solved from the card's own score words over the probe's records c .. H - 1, by E2F's `probe` (the
    rank of the records' windows, then each record checked in integers), the windows the model's frames: against the
    set the software part names for the run, tap by tap."""
    first, end = info["probe"]
    want = X.coefficients_of(read_bytes(os.path.join(folder, s, "named.blob" if "-w-" in name else "v1.blob")))
    head = "== E3W PROBE %s: records %d to %d" % (name, first, end - 1)
    if len(data) < end * RECORD_BYTES:
        line = "%s: NOT RUN: the card's records end before record %d" % (head, end - 1)
        return [line], line
    train = np.frombuffer(read_bytes(os.path.join(folder, "expect", "train-%s.bin" % s)), dtype=np.int16)
    got = X.E1F.F.probe(train, records_of(data, first, end - first), TAPS)
    if got["coefficients"] is None:
        line = "%s: the windows rank %d, below %d: no set solved" % (head, got["rank"], TAPS)
        return [line], line
    solved = list(got["coefficients"][0])
    wrong = [k for k, (c, m) in enumerate(zip(solved, want)) if c != m]
    if wrong or not got["exact"]:
        line = "%s: NOT the model's set: taps %s differ; exact %s" % (head, wrong, got["exact"])
        return [line], line
    return ["%s: rank %d, exact on every record, the set the software part names at all %d taps" % (head, got["rank"],
                                                                                                     TAPS)], None


def reads_lines(folder, lay, by_model):
    """Each model's card reads, in stream order, against the statistics' reads of the continuous held-out stretch:
    every index, epoch, flag and score."""
    lines, bad, s, h = [], None, lay["station"], lay["plan"]["H"]
    for model in ("matched", "v1", "named"):
        stats = K2.read_bytes(os.path.join(folder, "expect", "stats-%s-%s.bin" % (s, model)))
        stats = list(struct.unpack("<%dq" % (len(stats) // 8), stats))
        epoch = X.BLANK_EPOCH if model == "matched" else X.LEARNED_EPOCH
        got = sorted((x for x in by_model.get((s, model), []) if x["index"] >= h + GRID - 1), key=lambda x: x["index"])
        wrong = None
        for k, want in enumerate(stats):
            at = h + GRID - 1 + GRID * k
            if k >= len(got):
                wrong = "the card's reads end at %d of %d" % (len(got), len(stats))
                break
            x = got[k]
            if (x["index"], x["epoch"], x["flags"], x["score"]) != (at, epoch, 0, want):
                wrong = "read at %d: %r where the continuous stream's is index %d, epoch %d, flags 0, score %d" % (
                    at, x, at, epoch, want)
                break
        if wrong is None and len(got) != len(stats):
            wrong = "the card gave %d reads; the continuous stream has %d" % (len(got), len(stats))
        if wrong:
            lines.append("== E3W READS %s %s: DIFFER: %s" % (s, model, wrong))
            bad = bad or lines[-1]
        else:
            lines.append("== E3W READS %s %s: %d reads, each the continuous stream's, epoch %d, flags 0"
                         % (s, model, len(stats), epoch))
    return lines, bad


def changed_line(runs_dir, info):
    """The s-changed control: the card's s-changed records differ from its s-matched records first at the record the
    statistics' filter predicts, in the score, every earlier record the same."""
    ch = info["changed"]
    try:
        mine, theirs = (read_bytes(os.path.join(runs_dir, n, "records.bin")) for n in ("s-changed", "s-matched"))
    except OSError as e:
        return "== E3W CONTROL s-changed: NOT SEEN: its records are not there (%s)" % e
    got = C2.first_difference(mine, theirs)
    if got is None or (got["record"], got["field"]) != (ch["record"], ch["field"]):
        return "== E3W CONTROL s-changed: NOT SEEN: the card's two runs differ first at %r, not at record %d, %s" % (
            got, ch["record"], ch["field"])
    return ("== E3W CONTROL s-changed: SEEN: one sample of %s changed (stream index %d) gives records the same as "
            "s-matched's to record %d, and different there, score %d where s-matched's is %d, as predicted" % (
                ch["replaces"], ch["stream_index"], got["record"] - 1, got["a"], got["b"]))


def card_part(folder, lay, data, card):
    """The experiment's own part made from the card: `evaluate`, its entries handed the card's reads of each model in
    stream order, each learner run's records 0 .. H - 1 and its reads over the first held-out trials the card's, the
    learner's sums and registers the model's run of [0, H) (the card's are judged by the lines above), the curve
    software's alone. Returns the part, as JSON reads it back."""
    p, s, st = lay["plan"], lay["station"], lay["stream"]
    h = p["H"]
    rows = [e for e in st["listing"] if e["first"] < h + X.CORE_FRAMES]
    hashes = []
    x = X.read_stretch(rows, data, hashes)
    head = x[:h + X.CORE_FRAMES]
    runs = {"v1": X.learner_run(p, 0, head, lay["schedule"], lay["committed"]),
            "named": X.learner_run(p, lay["order"], head, lay["schedule"], lay["committed"])}
    for k, got in runs.items():
        recs = card["learn"][k]
        got["head"] = X.E1F.head_of(recs[:h])
        got["core_reads"] = [r for r in recs[h:h + X.CORE_FRAMES] if (r["index"] - h) % TAPS == TAPS - 1]
        got["core_flags"] = 0
        for r in recs[h:h + X.CORE_FRAMES]:
            got["core_flags"] |= r["flags"]
    held = held_stretch(lay, data)
    if lay["form"] == "short":
        train_sched = [r for r in lay["schedule"] if r["index"] < p["update"]]
        x_train = X.add_pulses(X.read_stretch([e for e in st["listing"] if e["first"] < p["update"]], data),
                               train_sched)
        listing_hashes = [e["payload_sha256"] for e in st["listing"]]
        spans = None
    else:
        e3p = X.E3S.full_plan(s)
        want = X.committed_set(s)
        e3s_sched = X.E3S.schedule_for(e3p, want["amplitude_num"], want["amplitude_den"])
        train_sched = [r for r in e3s_sched if r["index"] < e3p["A"]]
        train_rows = X.training_rows(s, 0, p["e3s_training"] - 1)
        x_train = X.add_pulses(X.read_stretch(train_rows, data), train_sched)
        listing_hashes = [e["payload_sha256"] for e in st["listing"]]
        spans = X.spans_of(s)
    scores = {m: [r["score"] for r in card["reads"][m]] for m in ("matched", "v1", "named")}
    part = X.evaluate(p, lay["order"], runs, held, x_train, train_sched, listing_hashes, spans, scores_of=scores)
    if lay["form"] != "short":
        part["e3s_training_blocks_sha256"] = [r["payload_sha256"] for r in train_rows]
    return json.loads(json.dumps(part))


def part_differs(card, software, path=""):
    """Where two parts differ, key by key: a list of paths, empty when they are equal."""
    if isinstance(card, dict) and isinstance(software, dict):
        out = []
        for k in sorted(set(card) | set(software), key=str):
            if k not in card or k not in software:
                out.append("%s/%s %s" % (path, k, "missing from the card's" if k not in card else "not the software's"))
            else:
                out += part_differs(card[k], software[k], "%s/%s" % (path, k))
        return out
    return [] if card == software else [path or "/"]


def judge_text(parts):
    """The experiment's own judge on `parts`: (what it printed, as text, and its exit code)."""
    printed = []
    code = X.judge(parts, out=printed.append)
    return "".join(x + "\n" for x in printed), code


def judge_lines(folder, lays, data, cards):
    """Each station's part on the card's reads against its software part, key for key; then the experiment's judge on
    the card's parts against its judge on the software parts, byte for byte."""
    lines, bad, mine, theirs = [], None, [], []
    for s, lay in lays.items():
        software = read_json(os.path.join(folder, s, "software.json"))
        try:
            part = card_part(folder, lay, data, cards[s])
        except (LearnRefusal, StatRefusal, Refusal, E3WRefusal) as e:
            line = "== E3W PART %s: NOT the software's: the evaluation refused the card's reads, %s: %s" % (s, e.name,
                                                                                                         e.detail)
            return lines + [line], line
        wrong = part_differs(part, software)
        if wrong:
            line = "== E3W PART %s: NOT the software's: it differs at %s" % (s, ", ".join(wrong[:8]))
            return lines + [line], line
        ms = part["models"]
        lines.append("== E3W PART %s: the experiment's part on the card's reads is the software part's, key for key; "
                     "found of %d: the matched filter %d, v1.0 %d, the named model %d" % (
                         s, part["n"], ms["matched"]["found"], ms["v1"]["found"], ms["named"]["found"]))
        mine.append(part)
        theirs.append(software)
    a, code = judge_text(mine)
    b, want = judge_text(theirs)
    diff = K2.against_output(a, b)
    if diff is not None or code != want:
        line = "== E3W JUDGE: NOT the software's: %s" % ("its output differs from line %d: %r against %r" % (
            diff["line"], diff["card"], diff["software"]) if diff else "it returned %d, the software %d" % (code, want))
        return lines + [line], line
    lines.append("== E3W JUDGE: the experiment's judge (tests/test_e3w_experiment.py) on the card's parts printed its "
                 "output on the software parts byte for byte, %d lines, and returned %d, as it did there:" % (
                     len(a.rstrip("\n").split("\n")), code))
    lines.extend("   " + x for x in a.rstrip("\n").split("\n"))
    return lines, None


def compare(folder, runs_dir, form, data, out=print):
    """The judge. Prints its lines and the verdict; writes <runs>/card-e3w-<form>.json; returns 0 on PASS, else 1."""
    lays, info = layouts_of_folder(folder, form)
    order = read_order(folder, form)
    lines, bad = [], []
    by_model = {}
    cards = dict((s, {"learn": {}, "reads": {}}) for s in lays)
    for r in order:
        s, model = station_of(r), model_of(r)
        got = check_run(folder, runs_dir, r, data)
        lines.append(run_line(got))
        if not got["ok"]:
            bad.append(lines[-1])
        if got["reads"] is not None and model is not None:
            by_model.setdefault((s, model), []).extend(got["reads"])
        if r["kind"] == "learn":
            exp = read_json(os.path.join(folder, "expect", r["name"] + ".json"))
            report = got["report"] or {}
            for fn in (C2.ops_lines, C2.registers_lines, order_lines):
                ls, b = fn(r["name"], exp, report)
                lines.extend("   " + x for x in ls)
                if b:
                    bad.append("   " + b)
            data_r = K2.card_records(runs_dir, r)
            if data_r is None:
                lines.append("== E3W PROBE %s: NOT RUN: the learner's records did not come back" % r["name"])
                bad.append(lines[-1])
                continue
            ls, b = probe_line(folder, s, r["name"], data_r, info["stations"][s])
            lines.extend(ls)
            if b:
                bad.append(b)
            n = min(len(data_r) // RECORD_BYTES, lays[s]["plan"]["H"] + X.CORE_FRAMES)
            cards[s]["learn"][model] = records_of(data_r, 0, n)
    for s, lay in lays.items():
        ls, b = reads_lines(folder, lay, by_model)
        lines.extend(ls)
        if b:
            bad.append(b)
        for model in ("matched", "v1", "named"):
            cards[s]["reads"][model] = sorted((x for x in by_model.get((s, model), [])
                                               if x["index"] >= lay["plan"]["H"] + GRID - 1), key=lambda x: x["index"])
    if form == "short":
        line = changed_line(runs_dir, info)
        lines.append(line)
        if "SEEN:" not in line or "NOT SEEN" in line:
            bad.append(line)
    if not bad:
        ls, b = judge_lines(folder, lays, data, cards)
        lines.extend(ls)
        if b:
            bad.append(b)
    else:
        lines.append("== E3W PART: NOT RUN: a line above failed")
    verdict = "PASS" if not bad else "FAIL"
    lines.append("== E3W VERDICT %s: %s" % (form, verdict))
    for line in lines:
        out(line)
    write_json(os.path.join(runs_dir, "card-e3w-%s.json" % form), {"form": form, "verdict": verdict, "lines": lines,
                                                                    "failed": bad, "spec_sha256": C.SPEC_SHA256})
    return 0 if verdict == "PASS" else 1


# ------------------------------------------------------------------ the short form through every step, on the stand-in

def standin_argv(cases_dir, r, out, data, polls=1000000):
    """host.run_case's arguments for one run, as hw/e3w/box_e3w.sh gives them: E2K's, and for a learn run the
    learner's order_max (EW's `--order-max`)."""
    from hw.e2k import standin as K2S
    argv = K2S.argv_for(cases_dir, r, out, data, polls)
    if r["kind"] == "learn":
        piece = read_json(os.path.join(cases_dir, r["case"], "piece.json"))
        argv += ["--order-max", str(piece["order_max"])]
    return argv


def standin_run(cases_dir, r, out, data, stride=37, learner_class=ML.Learner, polls=1000000, card_class=None):
    """One run through run_piece and host.run_case, the card EW's OrderReplayCard (hw/ew/order.py: E2K's replay card
    with the order's rows) for a learn run and E3C's ReplayCard for a host-loaded one. Writes `out` and `out`.log.
    Returns run_case's exit code. `card_class` is for a control's card wrong in one place."""
    from hw.e3c import standin as E3S
    piece = read_json(os.path.join(cases_dir, r["case"], "piece.json"))
    if r["kind"] != "learn":
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = E3S.run(cases_dir, r, out, data, tuple(piece["sigma"]), polls=polls)
        with open(out.rstrip("/\\") + ".log", "w", encoding="utf-8", newline="\n") as f:
            f.write(said.getvalue())
        return code
    schedule = read_json(os.path.join(cases_dir, r["case"], "schedule.json"))
    card = (card_class or EWK.OrderReplayCard)(piece["profile"], read_bytes(os.path.join(cases_dir, r["blob"])),
                                               piece["sigma"], schedule, stride=stride, count_bits=piece["count_bits"],
                                               update_frames=piece["update_frames"], learner_class=learner_class)
    return EWK.run_with(card, standin_argv(cases_dir, r, out, data, polls), out)


def box_run(cases_dir, data, runs_dir, r, form, **kw):
    """One run as hw/e3w/box_e3w.sh makes it: run_case into the run's folder and log, records.sha256 by hashlib,
    keep.py, and in the full form a host-loaded run's records.bin and trace.json removed once IDENTICAL. Returns
    (run_case's exit code, keep's)."""
    from hw.e3c import keep
    out = os.path.join(runs_dir, r["name"])
    code = standin_run(cases_dir, r, out, data, **kw)
    path = os.path.join(out, "records.bin")
    if os.path.exists(path):
        with open(os.path.join(out, "records.sha256"), "w", encoding="utf-8", newline="\n") as f:
            f.write("%s  records.bin\n" % sha(read_bytes(path)))
    with contextlib.redirect_stdout(io.StringIO()):
        kept = keep.main([out, out + ".log", os.path.join(cases_dir, r["case"]),
                          os.path.join(cases_dir, "expect", r["name"] + ".json")])
    if form == "full" and kept == 0 and r["kind"] != "learn":
        for name in ("records.bin", "trace.json"):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    return code, kept


def standin_day(cases_dir, form, data, out=say, **kw):
    runs_dir = os.path.join(cases_dir, "runs-%s" % form)
    os.makedirs(runs_dir, exist_ok=True)
    for r in read_order(cases_dir, form):
        code, kept = box_run(cases_dir, data, runs_dir, r, form, **kw)
        out("stand-in %s: run_case exit %d, keep exit %d" % (r["name"], code, kept))
    return runs_dir


def short(folder, out=say, **kw):
    """The short form through every step on the desktop: its recordings and software part (the experiment's), its
    cases, the model's expectations, the stand-in's runs and the judge. Returns the judge's exit code."""
    data = os.path.join(folder, "data")
    made = X.short_made(data)
    lay = layout("short", "short", X.committed_order("short"), made["rows"])
    cases_dir = os.path.join(folder, "cases")
    cases(cases_dir, [lay], data, {"short": made["part"]})
    expect(cases_dir, "short", data, out)
    runs_dir = standin_day(cases_dir, "short", data, out, **kw)
    return compare(cases_dir, runs_dir, "short", data, out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("cases")
    a1.add_argument("folder")
    a1.add_argument("--form", required=True, choices=("full",))
    a1.add_argument("--data", required=True)
    a1.add_argument("--parts", required=True, help="the folder of the software parts, e3w-<S>.json")
    a1.add_argument("--stations", nargs="*", default=None)
    for name in ("expect", "compare"):
        a = sub.add_parser(name)
        a.add_argument("folder")
        if name == "compare":
            a.add_argument("runs")
        a.add_argument("--form", required=True, choices=FORMS)
        a.add_argument("--data", required=True)
    a4 = sub.add_parser("short")
    a4.add_argument("folder")
    a = ap.parse_args(argv)
    if a.cmd == "cases":
        stations = a.stations or list(X.RULE["stations"])
        parts = dict((s, read_json(os.path.join(a.parts, "e3w-%s.json" % s))) for s in stations)
        lays = [layout("full", s, X.committed_order(s)) for s in stations]
        runs = cases(a.folder, lays, a.data, parts)
        say("cases full: %d runs in %s" % (len(runs), a.folder))
        return 0
    if a.cmd == "expect":
        expect(a.folder, a.form, a.data)
        return 0
    if a.cmd == "compare":
        return compare(a.folder, a.runs, a.form, a.data)
    return short(a.folder)


if __name__ == "__main__":
    sys.exit(main())
