"""E2W on the card, the desktop's side (round 10, parcel EW; docs/host/ew.md, "E2W's card day"): the cases, the model's
expectations, the stand-in's day, and the judging of the card's records.

    python hw/ew/e2w.py cases   <folder> --form F --data D --part P   the form's cases, held to its software part P
    python hw/ew/e2w.py expect  <folder> --form F --data D            every run's expectation, then the premise
    python hw/ew/e2w.py compare <folder> <runs> --form F --data D     the card's records judged; exit 0 only on PASS
    python hw/ew/e2w.py short   <folder>                              the short form through every step, the card the
                                                                      first size's stand-in (not in the gate)

Run from the repository's root. DESKTOP ONLY: it imports the model, the statistics package and the experiment as EW
states it (tests/test_ew_e2w.py) and its judge (tests/test_ew_judge.py). Nothing the box runs imports it.

E2K'S CODE WHERE IT FITS (hw/e2k/e2k.py, imported and not edited; the lead's ruling R7): the JSON and bytes helpers,
a blob's hash and coefficients, the cut (`pieces_of`, `case_piece`, `schedule_of`, `check_schedules`, `replay_of`,
`check_replay`), the order file (`order_line`, `read_order`), the box's records (`box_records`), the changed
recording, the records' sink `Kept`, the replay of a list, the continuous stream, the premise, the statistics' reads,
a run's reads, a run's ending, the reads' lines, the s-changed control's line, the card's reads as a part takes them
(`card_of`), and the judge's output compared byte for byte (`judge_differs`). E2C's lines for a learner run
(hw/e2c/e2c.py): each operation's bracket against its window (`ops_lines`), the end registers (`registers_lines`,
`end_of`). Its refusals are E2K's, `E2KRefusal`. WHAT IS EW'S OWN, because E2K's binds E2K's experiment at import:
the cases, the model's runs and expectations, a run's check, the probe of either learner, the card's part and its
judge, the stand-in's day and the command.

WHAT E2W ADDS TO E2K'S DAY:
  - every learner script begins with ("order", p) at next index 0 (hw/ew/order.py, `with_order`), and each learn
    run is handed `--order-max 2`, so `lrn_open` reads `lrn_cap_order` and `lrn_registers` reads both of the
    order's rows (docs/host/ew.md, sections 2 and 5);
  - the full form runs v1.0's learner too, f-learner0-p0: the same piece and frozen blob, the script with the order
    0 (R6). Its records are held to the model's word for word, its operations and registers too, and the probe
    solves v1.0's set at the named t from its own score words;
  - for each learn run, by hw/ew/order.py: `order_line` (the order taken, its write before the first update's), and
    the order's rows at the end against the model's (`order_registers_line`);
  - the experiment's part on the card's reads is E2W's `evaluate`, and its judge E2W's (`test_ew_judge.judge_e2w`),
    whose output must be its output on the software part byte for byte.

WHAT IS JUDGED, and on what authority (docs/model/ew.md). BIT IDENTITY, the model's: every record of every run, each
operation's outcome and its bracket, the learner's registers at the end with the order's two rows, and the sets the
probe solves from the card's own score words. THE PREMISE OF THE PIECES, the statistics': every read of every piece
equal to the statistics' read of the continuous stream there. Then E2W's own judge on the card's reads, whose
counts and verdict must be the software part's. Nothing here is evidence about sensitivity.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import sys
from array import array

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from spec import constants as C  # noqa: E402
from model import inject  # noqa: E402
from model import learner as ML  # noqa: E402
from model import records as MR  # noqa: E402
from model.detector import Core  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_e2f_drift as F  # noqa: E402  E2F's probe, which E2K's and E2C's lines call
import test_ew_e2w as W2  # noqa: E402  E2W as EW states it
import test_ew_judge as J  # noqa: E402  E2W's judge

from hw.e0c import pieces as P0  # noqa: E402
from hw.e2c import e2c as C2  # noqa: E402  E2C's learner lines: ops_lines, registers_lines, end_of
from hw.e2k import e2k as K2  # noqa: E402  E2K's card code, where it takes its layout as an argument
from hw.e2k.errors import E2KRefusal  # noqa: E402
from hw.ew import ew as EW  # noqa: E402  E2W's layout and runs
from hw.ew import order as O  # noqa: E402  the order's script, the model's run loop, the stand-in cards

PROFILE, TAPS, GRID, HEAD = W2.PROFILE, W2.TAPS, K2.GRID, K2.HEAD
BLOCK, RECORD_BYTES = K2.BLOCK, K2.RECORD_BYTES
FORMS = EW.FORMS
MODELS = K2.MODELS                      # the premise's and the reads' models: named, frozen, whitened
ORDER_MAX = C.LEARN_ORDER_MAX           # every learn run's --order-max: the learner is made at the definition's bound
ENTRY_KEYS = K2.ENTRY_KEYS + ("t", "u", "counts", "held_blocks", "records", "order", "law", "unmade")
PART_KEYS = K2.PART_KEYS + ("laws", "order0", "curve_unmade")

if W2.PROFILE != K2.PROFILE:
    raise ImportError("E2W's profile %s is not E2K's %s, whose cut and replay this file imports" % (W2.PROFILE,
                                                                                                   K2.PROFILE))


def say(line):
    print(line, flush=True)


def renamed(line):
    """A line of E2K's or E2C's code, under E2W's name."""
    for theirs in ("== E2K ", "== E2C "):
        if line.startswith(theirs):
            return "== E2W " + line[len(theirs):]
    return line


# ------------------------------------------------------------------ the runs, as the order file names them

def model_of(r):
    """The model a run of the order file reads: a run of the named learner and a load of the named set "named",
    v1.0's learner (its script the order 0's) "reset", a fixed set by its blob, the s-changed control None."""
    if r["kind"] == "learn":
        return "reset" if r["script"].startswith("script0-") else "named"
    if r["blob"].startswith("named-"):
        return "named"
    return None if r["case"].endswith("/changed") else r["blob"][:-len(".blob")]


def named_of(part, model="whitening"):
    """The set at the named t that the software part carries for `model` (the named set; or v1.0's, "reset"), packed
    again from its coefficients and held to its blob hash. NAMED_SET otherwise."""
    e = W2.find(part, model, W2.NAMED_T) if isinstance(part, dict) and part.get("entries") else None
    if e is None:
        raise E2KRefusal("NAMED_SET", "the software part has no %s entry at t = %d" % (model, W2.NAMED_T))
    if e.get("unmade"):                     # a form whose named update made no set has no card day (ew.md, limit 8)
        raise E2KRefusal("NAMED_SET", "the software part's %s at t = %d made no set, %s" % (model, W2.NAMED_T,
                                                                                         e["unmade"]))
    blob = W2.pack_set(e["coefficients"])
    if K2.blob_hash(blob) != e.get("blob_sha256"):
        raise E2KRefusal("NAMED_SET", "the software part's %s coefficients at t = %d do not pack to its blob hash"
                         % (model, W2.NAMED_T))
    return blob


def end_counts(p, learner_end):
    """The learner's counts at the end of its piece, worked from the window rules (E2C's `end_counts`, over E2W's
    blocks), not by the model: since the reset before block RESET_BLOCKS[-1], each block's trials give a pair of
    windows, every one taken, and so does each test trial whose label-1 judge point, its index + 64, the piece
    reaches. The same for either order: the counts do not read it."""
    tests = [r for r in W2.schedule_for(p) if r["index"] >= p["B"] and r["index"] + TAPS <= learner_end]
    pairs = p["block_trials"] * (p["blocks"] - W2.RESET_BLOCKS[-1]) + len(tests)
    return {"lrn_count0": pairs, "lrn_count1": pairs, "lrn_skip_start": 0, "lrn_skip_busy": 0, "lrn_skip_full": 0,
            "lrn_made": p["blocks"], "lrn_unmade": 0, "lrn_early": 0}


# ------------------------------------------------------------------ the cases

def cases(folder, lay, data, part):
    """Every case of the form under `folder` (E2K's `cases`, EW's scripts): table.json, the three blobs (and in the
    full form v1.0's set at the named t), the scripts, the software part, each case's piece.json, schedule.json and
    replay.json, the order file, recordings.sha256 and cases.json. The software part must be this layout's (its plan's
    seed, sizes and recordings)."""
    form, p = lay["form"], lay["plan"]
    EW.check_layout_e2w(lay)
    if part.get("stage") != "e2w" or part.get("name") != p["name"] or part.get("seed") != p["seed"] or \
            part.get("length") != p["length"] or \
            [{k: e.get(k) for k in ("file", "first", "frames", "payload_sha256")} for e in part.get("recordings", [])] \
            != [{k: e[k] for k in ("file", "first", "frames", "payload_sha256")} for e in lay["listing"]]:
        raise E2KRefusal("CASE_SET", "the software part is not this layout's: its stage, name, seed, length or "
                                     "recordings")
    learner, held = EW.pieces_e2w(lay)
    named = named_of(part)
    named0 = named_of(part, "reset") if form == "full" else None
    os.makedirs(folder, exist_ok=True)
    f = W2.K.facts()
    K2.write_json(os.path.join(folder, "table.json"), C2.table())
    K2.write_bytes(os.path.join(folder, "frozen.blob"), f["frozen_blob"])
    K2.write_bytes(os.path.join(folder, "whitened.blob"), f["whitened_blob"])
    K2.write_bytes(os.path.join(folder, "named-%s.blob" % form), named)
    K2.write_json(os.path.join(folder, "script-%s.json" % form), [dict(op) for op in lay["script"]])
    if named0 is not None:
        K2.write_bytes(os.path.join(folder, "named0-%s.blob" % form), named0)
        K2.write_json(os.path.join(folder, "script0-%s.json" % form), [dict(op) for op in lay["script0"]])
    K2.write_json(os.path.join(folder, "software-%s.json" % form), part)
    common = {"profile": PROFILE, "sigma": list(W2.WHITE), "seed": p["seed"], "count_bits": W2.COUNT_BITS,
              "update_frames": p["update_frames"], "spec_sha256": C.SPEC_SHA256}
    cases_ = [("%s/learner" % form, learner[0])] + [("%s/%s" % (form, pc.name), pc) for pc in held]
    reps = {}
    for case, pc in cases_:
        sched, rep = K2.schedule_of(lay, pc), K2.replay_of(lay, pc)
        K2.write_json(os.path.join(folder, case, "piece.json"), dict(common, first=pc.first, frames=pc.frames,
                                                                     truth=len(sched), block=BLOCK))
        K2.write_json(os.path.join(folder, case, "schedule.json"), sched)
        K2.write_json(os.path.join(folder, case, "replay.json"), rep)
        reps[case] = rep
    changed = None
    if form == "short":
        row, new, at = K2.changed_recording(lay, data)
        pc = held[0]
        swapped = {"file": new["file"], "payload_sha256": new["payload_sha256"]}
        rep = {"frames": pc.frames, "recordings": [swapped if r["file"] == row["file"] else r
                                                   for r in reps["%s/%s" % (form, pc.name)]["recordings"]]}
        K2.check_replay(lay, pc, rep, lay["listing"] + [new])
        case = "short/changed"
        K2.write_json(os.path.join(folder, case, "piece.json"), dict(common, first=pc.first, frames=pc.frames,
                                                                     truth=len(K2.schedule_of(lay, pc)), block=BLOCK))
        K2.write_json(os.path.join(folder, case, "schedule.json"), K2.schedule_of(lay, pc))
        K2.write_json(os.path.join(folder, case, "replay.json"), rep)
        reps[case] = rep
        changed = {"file": new["file"], "replaces": row["file"], "payload_sha256": new["payload_sha256"],
                   "stream_index": at, "record": at - pc.first, "field": "score", "against": "s-whitened"}
    runs = EW.runs_e2w(lay)
    with open(os.path.join(folder, "order-%s.txt" % form), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(K2.order_line(r) for r in runs) + "\n")
    files = sorted({r["file"] for rep in reps.values() for r in rep["recordings"]})
    sums_path = os.path.join(folder, "recordings.sha256")
    sums = {}
    if os.path.exists(sums_path):
        with open(sums_path, encoding="utf-8") as fh:
            for line in fh.read().split("\n"):
                if line:
                    h, name = line.split("  ", 1)
                    sums[name] = h
    for name in files:
        sums[name] = K2.sha(K2.read_bytes(os.path.join(data, name)))
    with open(sums_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join("%s  %s\n" % (sums[n], n) for n in sorted(sums)))
    frames = sum(K2.case_piece(lay, r["case"]).frames for r in runs)
    kept, removed = K2.box_records(lay, runs)
    recordings_bytes = sum(os.path.getsize(os.path.join(data, n)) for n in files)
    info = {"seed": p["seed"], "H": lay["H"], "B": lay["B"], "L": lay["L"], "bounds": list(lay["bounds"]),
            "named_epoch": lay["named_epoch"], "named_sha256": K2.blob_hash(named),
            "reset_named_sha256": None if named0 is None else K2.blob_hash(named0), "probe": list(lay["probe"]),
            "order": W2.ORDER, "order_max": ORDER_MAX, "windows": lay["windows"], "windows0": lay["windows0"],
            "runs": [r["name"] for r in runs], "frames": frames, "records_bytes": frames * RECORD_BYTES,
            "recordings": len(files), "recordings_bytes": recordings_bytes, "box_kept_records_bytes": kept,
            "box_largest_removed_bytes": removed,
            "box_needs_bytes": K2.FREE_FLOOR + (kept + removed + len(runs) * K2.TRACE_BYTES + recordings_bytes) * 5 // 4,
            "changed": changed, "plan": dict(p), "listing": lay["listing"],
            "end_counts": end_counts(p, learner[0].frames)}
    path = os.path.join(folder, "cases.json")
    forms = {}
    if os.path.exists(path):
        before = K2.read_json(path)
        if before.get("spec_sha256") != C.SPEC_SHA256 or before.get("stage") != "e2w":
            raise E2KRefusal("CASE_SET", "%s holds cases of another definition or stage" % path)
        forms = before["forms"]
    forms[form] = info
    K2.write_json(path, {"stage": "e2w", "forms": forms, "spec_sha256": C.SPEC_SHA256, "record_bytes": RECORD_BYTES})
    return runs


def layout_of_folder(folder, form):
    """The layout a cases folder holds, made again from its plan and listing and held to its windows, and its form's
    entry of cases.json."""
    got = K2.read_json(os.path.join(folder, "cases.json"))
    if got.get("spec_sha256") != C.SPEC_SHA256 or got.get("stage") != "e2w" or form not in got.get("forms", {}):
        raise E2KRefusal("CASE_SET", "%s holds no E2W %s form of this definition" % (folder, form))
    info = got["forms"][form]
    lay = EW.check_layout_e2w(EW.layout_e2w(info["plan"], form, info["listing"]))
    if [list(w) for w in lay["windows"]] != info["windows"] or [list(w) for w in lay["windows0"]] != info["windows0"]:
        raise E2KRefusal("CASE_SET", "the cases' windows are not EW's for this plan")
    return lay, info


# ------------------------------------------------------------------ the model's side

def summary_of(got, lay):
    """A learn run's outcomes, its end registers with the order's two rows, its updates with each one's order, name and
    law, and its resets, as the expectation keeps them."""
    learner = got["learner"]
    end = C2.end_of(learner, got["latch"], lay["plan"]["update_frames"], W2.COUNT_BITS)
    end.update(lrn_order=learner.order_in_force, lrn_cap_order=learner.order_max)
    return {"outcomes": got["outcomes"], "end": end,
            "updates": [{"u": u["u"], "counts": list(u["counts"]), "outcome": u["outcome"], "order": u.get("order"),
                         "name": u.get("name"), "law": W2.law_of(u),
                         "blob_sha256": None if u["blob"] is None else K2.blob_hash(u["blob"])} for u in learner.updates],
            "resets": [{"r": r["r"], "made": r["made"], "counts": list(r["counts"])} for r in learner.resets]}


def case_run(folder, lay, data, case, runs, whole=(), train=None, learner_class=ML.Learner):
    """Every run of `runs` on one case, in one pass over its frames (E2K's `case_run`, EW's loop): the replay list's
    recordings through the model's replay and injector, then the learner with its script (a learn run, alone) or each
    run's core. Returns ({run name: Kept}, the learn run's summary or None, the replayed payloads' SHA-256). `train`, a
    list, gains the injected samples before H of a learn run."""
    d = os.path.join(folder, case)
    pc = K2.read_json(os.path.join(d, "piece.json"))
    sched, rep = K2.read_json(os.path.join(d, "schedule.json")), K2.read_json(os.path.join(d, "replay.json"))
    seen = []
    injected, truth = inject.inject(PROFILE, K2.replayed(data, rep, seen), sched, pc["frames"])
    kept = dict((r["name"], K2.Kept(pc["block"], r["name"] in whole)) for r in runs)
    summary = None
    if any(r["kind"] == "learn" for r in runs):
        if len(runs) != 1:
            raise E2KRefusal("CASE_SET", "a learn run is made alone: %r" % [r["name"] for r in runs])
        r = runs[0]
        script = K2.read_json(os.path.join(folder, r["script"]))
        k = kept[r["name"]]

        def frames():
            for j, frame in enumerate(injected):
                if train is not None and j < lay["H"]:
                    train.append(frame[0])
                yield frame
        got = O.learner_run(frames(), truth, K2.read_bytes(os.path.join(folder, r["blob"])), script,
                            pc["update_frames"], pc["count_bits"], k.add, r["epoch"], learner_class=learner_class)
        summary = summary_of(got, lay)
    else:
        cores = [(kept[r["name"]], Core(K2.read_bytes(os.path.join(folder, r["blob"])), r["epoch"])) for r in runs]
        for frame in injected:
            for k, core in cores:
                k.add(core.step(frame))
    if seen != [r["payload_sha256"] for r in rep["recordings"]]:
        raise E2KRefusal("PIECE_SET", "case %s: the recordings replayed are not its list's" % case)
    for k in kept.values():
        if k.records != pc["frames"]:
            raise E2KRefusal("RUN_LENGTH", "case %s: %d records of %d frames" % (case, k.records, pc["frames"]))
    return kept, summary, seen


class _Made(Exception):
    """The records asked of `remake` are made: the model's run stops there."""


def model_run(folder, data, r, sink, learner_class=ML.Learner):
    """One run of an order file by the model alone, each record handed to `sink` (E2K's `model_run`, EW's loop).
    Returns the loop's answer for a learn run, else None."""
    d = os.path.join(folder, r["case"])
    pc = K2.read_json(os.path.join(d, "piece.json"))
    sched, rep = K2.read_json(os.path.join(d, "schedule.json")), K2.read_json(os.path.join(d, "replay.json"))
    injected, truth = inject.inject(PROFILE, K2.replayed(data, rep, []), sched, pc["frames"])
    blob = K2.read_bytes(os.path.join(folder, r["blob"]))
    if r["kind"] == "learn":
        return O.learner_run(injected, truth, blob, K2.read_json(os.path.join(folder, r["script"])),
                             pc["update_frames"], pc["count_bits"], sink, r["epoch"], learner_class=learner_class)
    core = Core(blob, r["epoch"])
    for frame in injected:
        sink(core.step(frame))
    return None


def remake(folder, data, r):
    """`hw.e0c.pieces.compare_blocks`'s remake for run `r`: (first, count) -> the model's canonical bytes of its records
    first .. first + count - 1, made again by `model_run` and stopped once made."""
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


def groups_of(order):
    """The order file's runs as the model makes them: each learn run alone, a case's load runs together, in order."""
    out = []
    for r in order:
        same = [g for g in out if g[0] == r["case"] and g[1][0]["kind"] == "load"]
        if r["kind"] == "load" and same:
            same[0][1].append(r)
        else:
            out.append((r["case"], [r]))
    return out


def expect(folder, form, data, out=say, learner_class=ML.Learner):
    """Every run's expectation of a form, then the premise (E2K's `premise`). Writes expect/<run>.json (keep.py's shape,
    and a learn run's summary, script and windows), <run>.reads and <run>.head (and <run>.records for the short form's
    whitened run and its control), train-<form>.bin, stats-<form>-<model>.bin and <form>.json. Each learn run's
    outcomes must all be taken, its last set the software part's (the named set, or v1.0's at the named t), its counts
    at the end the window rules', and its order the script's at every update and at the end."""
    lay, info = layout_of_folder(folder, form)
    order = K2.read_order(folder, form)
    for r in order:
        r["model"] = model_of(r)
    whole = ("s-whitened", "s-changed") if form == "short" else ()
    found = {}
    for case, runs in groups_of(order):
        named_learner = runs[0]["kind"] == "learn" and runs[0]["model"] == "named"
        train = array("h") if named_learner else None
        kept, summary, seen = case_run(folder, lay, data, case, runs, whole, train, learner_class)
        pc = K2.read_json(os.path.join(folder, case, "piece.json"))
        for r in runs:
            k = kept[r["name"]]
            exp = dict(k.done(), name=r["name"], case=case, blob=r["blob"], epoch=r["epoch"], kind=r["kind"],
                       model=r["model"], first=pc["first"], frames=pc["frames"], replay_sha256=seen,
                       spec_sha256=C.SPEC_SHA256)
            if summary is not None:
                v10 = r["model"] == "reset"
                want_order, want_set = (0, info["reset_named_sha256"]) if v10 else (W2.ORDER, info["named_sha256"])
                if any(o is not None for o in summary["outcomes"]) or summary["end"]["lrn_refusal"] is not None:
                    raise E2KRefusal("SCRIPT_WINDOW", "%s: the model's outcomes at the canonical placements are %r"
                                     % (r["name"], summary["outcomes"]))
                if summary["updates"][-1]["blob_sha256"] != want_set:
                    raise E2KRefusal("NAMED_SET", "%s: the learner's last set is %s, not the software part's %s"
                                     % (r["name"], summary["updates"][-1]["blob_sha256"], want_set))
                if summary["end"]["counts"] != info["end_counts"]:
                    raise E2KRefusal("CASE_SET", "%s: the learner's counts at the end %r; by the window rules %r"
                                     % (r["name"], summary["end"]["counts"], info["end_counts"]))
                if summary["end"]["lrn_order"] != want_order or \
                        any(u["order"] != want_order for u in summary["updates"]):
                    raise E2KRefusal("CASE_SET", "%s: the learner's order at its updates and end is not %d"
                                     % (r["name"], want_order))
                exp.update(summary, script=K2.read_json(os.path.join(folder, r["script"])),
                           windows=lay["windows0"] if v10 else lay["windows"])
                if train is not None:
                    K2.write_bytes(os.path.join(folder, "expect", "train-%s.bin" % form), train.tobytes())
            K2.write_json(os.path.join(folder, "expect", r["name"] + ".json"), exp)
            K2.write_bytes(os.path.join(folder, "expect", r["name"] + ".reads"), bytes(k.reads))
            K2.write_bytes(os.path.join(folder, "expect", r["name"] + ".head"), bytes(k.head))
            if k.whole is not None:
                K2.write_bytes(os.path.join(folder, "expect", r["name"] + ".records"), bytes(k.whole))
            out("expect %s: %d records, %s, flags %d" % (r["name"], exp["records"], exp["sha256"][:16], exp["flags"]))
            found[r["name"]] = exp
    K2.premise(folder, lay, data, order, out)
    if form == "short":
        ch = info["changed"]
        got = K2.first_difference(K2.read_bytes(os.path.join(folder, "expect", "s-changed.records")),
                                  K2.read_bytes(os.path.join(folder, "expect", "s-whitened.records")))
        if got is None or (got["record"], got["field"]) != (ch["record"], ch["field"]):
            raise E2KRefusal("CASE_SET", "the model's s-changed run differs from its s-whitened run first at %r, not at "
                             "the changed sample's record %d" % (got, ch["record"]))
        out("expect s-changed: the model's run differs from s-whitened's first at record %d, score %d where it is %d, "
            "as the changed sample predicts" % (got["record"], got["a"], got["b"]))
    return found


# ------------------------------------------------------------------ the card's side

def check_run(folder, runs_dir, r, data_dir):
    """One run against the model's expectation (E2K's `check_run`, EW's `remake`): run_case's ending and PASS line, the
    records by their SHA-256 (whole, or by the box's hashes.json), the flags, the kept reads and head, and the replay
    read back. Returns {"name", "ok", "why", "reads", "report"}."""
    exp = K2.read_json(os.path.join(folder, "expect", r["name"] + ".json"))
    rep = K2.read_json(os.path.join(folder, r["case"], "replay.json"))
    out_dir = os.path.join(runs_dir, r["name"])
    got = {"name": r["name"], "ok": False, "why": [], "reads": None, "report": None}
    why = got["why"]
    try:
        report = K2.read_json(os.path.join(out_dir, "report.json"))
    except (OSError, ValueError):
        why.append("NOT RUN or its files unreadable: no report.json")
        return got
    got["report"] = report
    end = K2.run_end(report)
    if end != "pass":
        why.append("the run ended %s" % end)
    if report.get("records") != exp["frames"] or (report.get("run") or {}).get("records") != exp["frames"]:
        why.append("report.json says %r records of %d" % (report.get("records"), exp["frames"]))
    try:
        with open(os.path.join(runs_dir, r["name"] + ".log"), encoding="utf-8", errors="replace") as fh:
            lines = [x for x in fh.read().split("\n") if x.strip()]
    except OSError:
        lines = []
    if not lines or not lines[-1].startswith("PASS host.run_case"):
        why.append("its log does not end with run_case's PASS line")
    back = report.get("replay") or {}
    if back.get("read_back_sha256") != [x["payload_sha256"] for x in rep["recordings"]] or \
            exp["replay_sha256"] != [x["payload_sha256"] for x in rep["recordings"]]:
        why.append("its replay read back is not its list's for every recording")
    if back.get("guard_intact") is not True:
        why.append("its replay's guard is not intact")
    data = K2.card_records(runs_dir, r)
    if data is not None:
        ident = P0.compare_blocks(data, exp, remake(folder, data_dir, r))
        flags = P0.flags_seen(data)
        if not ident["identical"]:
            why.append("DIFFERENT: %s" % json.dumps(ident["first"]))
        whole = len(data) == exp["frames"] * RECORD_BYTES
        reads = b"".join(data[at * RECORD_BYTES:(at + 1) * RECORD_BYTES]
                         for at in range(GRID - 1, exp["frames"], GRID)) if whole else b""
        head = data[:min(HEAD, exp["frames"]) * RECORD_BYTES]
    else:
        try:
            h = K2.read_json(os.path.join(out_dir, "hashes.json"))
        except (OSError, ValueError):
            h = {}
        flags = h.get("flags")
        if not (h.get("records") == exp["records"] and h.get("sha256") == exp["sha256"] and
                h.get("sha256_coreutils") == exp["sha256"] and h.get("blocks") == exp["blocks"]):
            why.append("DIFFERENT by the box's hashes")
        try:
            reads, head = (K2.read_bytes(os.path.join(out_dir, n + ".bin")) for n in ("reads", "head"))
        except OSError as e:
            why.append("its kept records could not be read: %s" % e)
            reads, head = b"", b""
    if flags != exp["flags"]:
        why.append("flags %r seen where the model's are %r" % (flags, exp["flags"]))
    for kind, mine, theirs in (("reads", reads, os.path.join(folder, "expect", r["name"] + ".reads")),
                               ("first 64 records", head, os.path.join(folder, "expect", r["name"] + ".head"))):
        theirs = K2.read_bytes(theirs)
        if mine != theirs:
            why.append("its %s differ from the model's first at %r" % (kind, K2.first_difference(mine, theirs)))
    try:
        got["reads"] = K2.model_reads(reads, exp["first"])
    except E2KRefusal as e:
        why.append("its reads refused, %s: %s" % (e.name, e.detail))
    got["ok"] = not why
    return got


def run_line(got):
    if got["ok"]:
        return "== E2W RUN %s: IDENTICAL, every record the model's; its kept reads and head the model's; its replay " \
               "read back its list's" % got["name"]
    return "== E2W RUN %s: NOT AS IT MUST BE: %s" % (got["name"], "; ".join(got["why"]))


def probe_line(folder, form, name, data, info, blob_name):
    """E2C's `probe_line` for the set in `blob_name` (the named set, or v1.0's at the named t): the set solved from the
    card's own score words over the probe's records by E2F's `probe`, the windows the model's frames, against that
    set, tap by tap."""
    first, count = info["probe"]
    want = K2.coefficients(K2.read_bytes(os.path.join(folder, blob_name)))
    head = "== E2W PROBE %s: records %d to %d" % (name, first, first + count - 1)
    if len(data) < (first + count) * RECORD_BYTES:
        line = "== E2W PROBE %s: NOT RUN: the card's records end before record %d" % (name, first + count - 1)
        return [line], line
    recs = [{"index": j, "score": P0.RECORD.unpack_from(data, j * RECORD_BYTES)[3]} for j in range(first, first + count)]
    got = F.probe(C2.train_frames(folder, form), recs, TAPS)
    if got["coefficients"] is None:
        line = "%s: the windows rank %d, below %d: no set solved" % (head, got["rank"], TAPS)
        return [line], line
    solved = list(got["coefficients"][0])
    taps = ["   tap %2d: card %d, model %d%s" % (k, c, m, "" if c == m else "  <- NOT the model's")
            for k, (c, m) in enumerate(zip(solved, want))]
    wrong = [k for k, (c, m) in enumerate(zip(solved, want)) if c != m]
    if wrong:
        k = wrong[0]
        line = "%s: tap %d: %d where %s has %d (%d tap(s) differ)" % (head, k, solved[k], blob_name, want[k],
                                                                        len(wrong))
        return [line] + taps, line
    if not got["exact"]:
        line = "%s: the set solved does not give the card's score at every one of the %d records" % (head, count)
        return [line] + taps, line
    return ["%s: the windows rank %d; the set solved from the card's own score words is %s at all %d taps; it gives "
            "the card's score at all %d records" % (head, got["rank"], blob_name, TAPS, count)] + taps, None


def card_part(lay, data, card, learner_class=ML.Learner):
    """The experiment's own part made from the card: `test_ew_e2w.evaluate`, unchanged, on what the card gave and on the
    model where the card gives nothing (E2K's `card_part`).
      - FROM THE CARD: the named learner's records 0 .. H - 1, the named model's reads (its live entry), the frozen
        model's and the whitened filter's reads (each entry made by the experiment's `entry_of` handed them, then
        marked as a replay), each operation's outcome, the flags of every run, each recording as read back.
      - FROM THE MODEL: the continuous stream, and the learner's runs of [0, H) at the order 2 (`learn_again`) and,
        for the full form, at the order 0 (`second_pass`), each the experiment's own call on the plan's script, whose
        sets are the curve's: the curve is software's alone.
    Returns the part, as JSON reads it back."""
    p = lay["plan"]
    noise, train, held, _seen = K2.continuous(lay, data)
    got = {"plan": p, "records": card["records"], "reads": card["named"],
           "train": np.frombuffer(train.tobytes(), dtype=np.int16),
           "held": np.frombuffer(held.tobytes(), dtype=np.int16),
           "noise": np.frombuffer(noise.tobytes(), dtype=np.int16), "flags": card["flags"],
           "held_out_epochs": sorted({r["epoch"] for r in card["named"]}),
           "injection_sha256": MR.digest("truth", lay["schedule"])[0],
           "recordings": [dict(e, replayed_sha256=card["read_back"].get(e["file"])) for e in lay["listing"]]}
    learner, outcomes = W2.learn_again(p, got, W2.ORDER)
    got["learner"] = learner
    got["outcomes"] = [(at, op, arg, name) for (at, op, arg, _model), name in zip(outcomes, card["outcomes"])]
    second = W2.second_pass(p, got) if W2.ORDER0_HOW[lay["form"]] == "second pass" else None
    original = W2.K.entry_of

    def entry_of(p_, got_, model, g, blob, epoch, reads=None):
        if reads is None and model in ("frozen", "whitened"):
            e = original(p_, got_, model, g, blob, epoch, card[model])
            e["in_stream"], e["scores_identical_to_stats"] = False, None
            return e
        return original(p_, got_, model, g, blob, epoch, reads)
    W2.K.entry_of = entry_of
    try:
        part = W2.evaluate(p, got, second=second)
    finally:
        W2.K.entry_of = original
    return json.loads(json.dumps(part))


def verdict_of(part):
    """The instruments' verdict on one part, and for a stated form `not_as_stated`'s: PASS when both find nothing."""
    reasons = W2.instruments(part)
    if part.get("name") in FORMS:
        reasons += W2.not_as_stated([part], (part["name"],))
    return ("PASS" if not reasons else "FAIL"), reasons


def judge_output(parts, form):
    """E2W's own judge on `parts`, the form's alone: (what it printed, as text, and its exit code)."""
    printed = []
    code = J.judge_e2w(parts, (form,), out=printed.append)
    return "".join(x + "\n" for x in printed), code


def judge_lines(folder, lay, data, card):
    """The experiment's part on the card's reads (`card_part`) against the software part: every entry's counts and the
    part's checks the software's, the instruments' verdict the software's, and E2W's judge's output on it the output
    on the software part byte for byte."""
    software = K2.read_json(os.path.join(folder, "software-%s.json" % lay["form"]))
    try:
        part = card_part(lay, data, card)
    except (LearnRefusal, StatRefusal, Refusal, E2KRefusal) as e:
        line = "== E2W PART: NOT the software's: the evaluation refused the card's reads, %s: %s" % (e.name, e.detail)
        return [line], line
    except (KeyError, IndexError, ValueError, TypeError, AssertionError) as e:
        line = "== E2W PART: NOT the software's: the evaluation could not read the card's part (%s: %s)" % (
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
    verdict, reasons = verdict_of(part)
    want, _r = verdict_of(software)
    if verdict != want:
        wrong.append("the verdict %s where the software's is %s (%s)" % (verdict, want, "; ".join(reasons[:3])))
    if wrong:
        line = "== E2W PART: NOT the software's: %s" % "; ".join(wrong[:6])
        return [line], line
    found = ", ".join("%s%s %s" % (e["model"], "" if e["g"] is None else " g=%d" % e["g"],
                                   "no set, %s" % e["unmade"] if e.get("unmade") else e["found"])
                      for e in part["entries"])
    lines = ["== E2W PART: the experiment's part on the card's reads is the software part's, entry by entry and check "
             "by check; the instruments' verdict %s, the software's; found of %d: %s" % (verdict, part["n"], found)]
    mine_out, code = judge_output([part], lay["form"])
    theirs_out, want_code = judge_output([software], lay["form"])
    why = K2.judge_differs(mine_out, code, theirs_out, want_code)
    if why:
        line = "== E2W JUDGE: NOT the software's: E2W's judge on the card's part: %s" % "; ".join(why)
        return lines + [line], line
    lines.append("== E2W JUDGE: E2W's judge (tests/test_ew_judge.py) on the card's part printed its output on the "
                 "software part byte for byte, %d lines, and returned %d, as it did there:" % (
                     len(mine_out.rstrip("\n").split("\n")), code))
    lines.extend("   " + x for x in mine_out.rstrip("\n").split("\n"))
    return lines, None


def learner_lines(folder, form, r, got, data_r, info):
    """(lines, failing lines) of a learn run beyond its records: each operation's bracket and outcome (E2C's
    `ops_lines`), the order before the update's naming (`order_line`), the end registers (E2C's `registers_lines`)
    and the order's two rows, and the probe of the run's own set."""
    exp = K2.read_json(os.path.join(folder, "expect", r["name"] + ".json"))
    report = got["report"] or {}
    lines, bad = [], []
    for fn in (C2.ops_lines, C2.registers_lines):
        ls, b = fn(r["name"], exp, report)
        lines.extend("   " + x for x in ls)
        if b:
            bad.append("   " + b)
    for line, b in (O.order_line(r["name"], (report.get("learner") or {}).get("ops")),
                    O.order_registers_line(r["name"], exp, report)):
        lines.append("   " + line)
        if b:
            bad.append("   " + b)
    if data_r is None:
        lines.append("== E2W PROBE %s: NOT RUN: the learner's records did not come back" % r["name"])
        bad.append(lines[-1])
    else:
        blob = "named0-%s.blob" % form if r["model"] == "reset" else "named-%s.blob" % form
        ls, b = probe_line(folder, form, r["name"], data_r, info, blob)
        lines.extend(ls)
        if b:
            bad.append(b)
    return lines, bad


def compare(folder, runs_dir, form, data, out=print):
    """The judge. Prints its lines and the verdict; writes <runs>/card-e2w-<form>.json; returns 0 on PASS, else 1."""
    lay, info = layout_of_folder(folder, form)
    order = K2.read_order(folder, form)
    lines, bad = [], []
    by_model, read_back, flags = {}, {}, 0
    learn_report, learn_data = None, None
    for r in order:
        r["model"] = model_of(r)
        got = check_run(folder, runs_dir, r, data)
        lines.append(run_line(got))
        if not got["ok"]:
            bad.append(lines[-1])
        if got["reads"] is not None and r["model"] is not None:
            by_model.setdefault(r["model"], []).extend(got["reads"])
        rep = K2.read_json(os.path.join(folder, r["case"], "replay.json"))
        back = ((got["report"] or {}).get("replay") or {}).get("read_back_sha256") or []
        if r["model"] in MODELS:
            for x, h in zip(rep["recordings"], back):
                read_back.setdefault(x["file"], h)
        data_r = K2.card_records(runs_dir, r)
        # The part's flags are the runs the software part made: v1.0's learner ("reset") is held word for word above,
        # its flags with it, and adds nothing here; nor does the s-changed control.
        if data_r is not None and r["model"] in MODELS:
            flags |= P0.flags_seen(data_r)
        elif r["model"] in MODELS:
            try:
                flags |= K2.read_json(os.path.join(runs_dir, r["name"], "hashes.json")).get("flags") or 0
            except (OSError, ValueError):
                pass
        if r["kind"] == "learn":
            ls, b = learner_lines(folder, form, r, got, data_r, info)
            lines.extend(ls)
            bad.extend(b)
            if r["model"] == "named":
                learn_report, learn_data = got["report"] or {}, data_r
    ls, b = K2.reads_lines(folder, lay, by_model)
    lines.extend(renamed(x) for x in ls)
    if b:
        bad.append(renamed(b))
    if form == "short":
        line = renamed(K2.changed_line(folder, runs_dir, info))
        lines.append(line)
        if "SEEN:" not in line or "NOT SEEN" in line:
            bad.append(line)
    if learn_data is not None and not bad:
        ls, b = judge_lines(folder, lay, data, K2.card_of(lay, by_model, learn_report, learn_data, flags, read_back))
        lines.extend(ls)
        if b:
            bad.append(b)
    elif bad:
        lines.append("== E2W PART: NOT RUN: a line above failed")
    verdict = "PASS" if not bad else "FAIL"
    lines.append("== E2W VERDICT %s: %s" % (form, verdict))
    for line in lines:
        out(line)
    K2.write_json(os.path.join(runs_dir, "card-e2w-%s.json" % form), {"form": form, "verdict": verdict, "lines": lines,
                                                                       "failed": bad, "spec_sha256": C.SPEC_SHA256})
    return 0 if verdict == "PASS" else 1


# ------------------------------------------------------------------ the stand-in's day

def argv_for(cases_dir, r, out, data_dir, polls=1000000, script=None):
    """host.run_case's arguments for one run, as hw/ew/box_e2w.sh gives them: E2K's (`hw.e2k.standin.argv_for`), and
    for a learn run `--order-max`, so that the order's rows are read (EH4)."""
    from hw.e2k import standin as KS
    argv = KS.argv_for(cases_dir, r, out, data_dir, polls, script)
    return argv + (["--order-max", str(ORDER_MAX)] if r["kind"] == "learn" else [])


def run(cases_dir, r, out, data_dir, stride=37, learner_class=ML.Learner, polls=1000000, base_read=False, argv=None):
    """One run through run_piece and host.run_case: a learn run on EW's `OrderReplayCard` (E2K's replay card with the
    order's rows), a host-loaded run as E2K's stand-in makes it (E3C's ReplayCard). Returns run_case's exit code."""
    from hw.e2k import standin as KS
    if r["kind"] != "learn":
        return KS.run(cases_dir, r, out, data_dir, stride=stride, polls=polls, base_read=base_read, argv=argv)
    case_dir = os.path.join(cases_dir, r["case"])
    piece = K2.read_json(os.path.join(case_dir, "piece.json"))
    schedule = K2.read_json(os.path.join(case_dir, "schedule.json"))
    blob = K2.read_bytes(os.path.join(cases_dir, r["blob"]))
    card = O.OrderReplayCard(piece["profile"], blob, piece["sigma"], schedule, stride=stride,
                             count_bits=piece["count_bits"], update_frames=piece["update_frames"],
                             learner_class=learner_class, base_read=base_read)
    return O.run_with(card, argv if argv is not None else argv_for(cases_dir, r, out, data_dir, polls), out)


def box_run(cases_dir, data_dir, runs_dir, r, form, **kw):
    """One run as hw/ew/box_e2w.sh makes it (E2K's `box_run`, EW's `run`): run_case into the run's folder and log, the
    records' hash, keep.py, and in the full form a host-loaded run's records.bin and trace.json removed after
    IDENTICAL. Returns (run_case's exit code, keep's)."""
    from hw.e3c import keep
    out = os.path.join(runs_dir, r["name"])
    code = run(cases_dir, r, out, data_dir, **kw)
    path = os.path.join(out, "records.bin")
    if os.path.exists(path):
        with open(path, "rb") as f:
            whole = hashlib.sha256(f.read()).hexdigest()
        with open(os.path.join(out, "records.sha256"), "w", encoding="utf-8", newline="\n") as f:
            f.write("%s  records.bin\n" % whole)
    with contextlib.redirect_stdout(io.StringIO()):
        kept = keep.main([out, out + ".log", os.path.join(cases_dir, r["case"]),
                          os.path.join(cases_dir, "expect", r["name"] + ".json")])
    if form == "full" and kept == 0 and r["kind"] != "learn":
        for name in ("records.bin", "trace.json"):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    return code, kept


def standin_day(folder, lay, data, out=say, **kw):
    """Every run of a form through the box's path, the card the stand-in. Returns the runs folder."""
    runs_dir = os.path.join(folder, "runs-%s" % lay["form"])
    os.makedirs(runs_dir, exist_ok=True)
    for r in K2.read_order(folder, lay["form"]):
        code, kept = box_run(folder, data, runs_dir, r, lay["form"], **kw)
        out("stand-in %s: run_case exit %d, keep exit %d" % (r["name"], code, kept))
    return runs_dir


def short(folder, out=say):
    """The short form through every step on the desktop: its recordings, its software part, its cases, the model's
    expectations, the stand-in's runs and the judge. Returns the judge's exit code."""
    p = W2.plan("short")
    data = os.path.join(folder, "data")
    os.makedirs(data, exist_ok=True)
    listing = W2.write_recordings(p, data)
    if listing != W2.committed_recordings("short"):
        raise E2KRefusal("CASE_SET", "the short form's recordings written are not the committed listing")
    part = W2.evaluate(p, W2.measure(p, data, listing))
    lay = EW.check_layout_e2w(EW.layout_e2w(p, "short", listing))
    cases_dir = os.path.join(folder, "cases")
    cases(cases_dir, lay, data, part)
    expect(cases_dir, "short", data, out)
    runs_dir = standin_day(cases_dir, lay, data, out)
    return compare(cases_dir, runs_dir, "short", data, out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("cases")
    a1.add_argument("folder")
    a1.add_argument("--form", required=True, choices=FORMS)
    a1.add_argument("--data", required=True)
    a1.add_argument("--part", required=True)
    a2 = sub.add_parser("expect")
    a2.add_argument("folder")
    a2.add_argument("--form", required=True, choices=FORMS)
    a2.add_argument("--data", required=True)
    a3 = sub.add_parser("compare")
    a3.add_argument("folder")
    a3.add_argument("runs")
    a3.add_argument("--form", required=True, choices=FORMS)
    a3.add_argument("--data", required=True)
    a4 = sub.add_parser("short")
    a4.add_argument("folder")
    a = ap.parse_args(argv)
    if a.cmd == "cases":
        p = W2.plan(a.form)
        lay = EW.check_layout_e2w(EW.layout_e2w(p, a.form, W2.committed_recordings(a.form)))
        runs = cases(a.folder, lay, a.data, K2.read_json(a.part))
        say("cases %s: %d runs in %s" % (a.form, len(runs), a.folder))
        return 0
    if a.cmd == "expect":
        expect(a.folder, a.form, a.data)
        return 0
    if a.cmd == "compare":
        return compare(a.folder, a.runs, a.form, a.data)
    return short(a.folder)


if __name__ == "__main__":
    sys.exit(main())
