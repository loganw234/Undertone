"""Stage E2's noise-colour form on the card, the desktop's side: the cases, the model's expectations, and the judging of
the card's records (round 9, parcel E2K; docs/model/e2k.md, "The card's side").

    python hw/e2k/e2k.py cases   <cases> --form short|full --data <recordings> --part <software part>
    python hw/e2k/e2k.py expect  <cases> --form short|full --data <recordings>
    python hw/e2k/e2k.py compare <cases> <runs> --form short|full --data <recordings>
    python hw/e2k/e2k.py short   <folder>     the short form through every step, the card the first size's stand-in
                                              (a few minutes; not in the gate)

Run from the repository's root. DESKTOP ONLY: this file imports the model, the statistics package, `learn/` and the
experiment as E2K states it (`tests/test_e2k_drift.py`, with E2F's and E2's scripts beside it), as hw/e2c/e2c.py imports
E2F's. Nothing the box runs imports it. `<recordings>` is the folder `python tests/test_e2k_drift.py --record <form>
<folder>` wrote; `cases` adds to it the short form's one changed recording, and reads every other file.

THE PIECES (`pieces_of`). The card runs the form's frames from its recordings, replayed from HBM by round 8's image, in
the source's place; nothing of the colour is in the fabric. The cut is on the grid of 64 from H, each bound a
recording's first frame:
  short   the learner: frames 0 to L, one run, its 34 operations from the frozen set at epoch 0;
          the frozen model and the whitened filter: H to L, each a host-loaded run at epoch 0;
          s-changed: the whitened filter's piece with one sample of one recording changed, its hash made again.
  full    the learner: 0 to B (p0), then B to L under the named set loaded at epoch 16 (p1);
          the frozen model and the whitened filter: H to B and B to L.
Each piece is under hw/e3c/cut.py's most_frames beside its replay (7,894,923 frames under s16x1); its schedule is the
form's truth records in it, moved to its first frame; its replay list is the recordings that tile it, in order.

THE EXPECTATIONS (`expect`): each run made by the model from the same files through `model.source.Replay`: its records'
SHA-256 whole and by blocks, their flags, the records at every local 63 + 64 q (reads) and the first 64 (head), in the
shape hw/e3c/keep.py reads on the box; for the learner, every operation's outcome at its canonical placement, its
registers at the end and the named set. THE PREMISE: every model read of every piece the statistics' read of the
continuous stream there (PIECE_READS otherwise).

THE JUDGING (`compare`), each line on its authority:
  - bit identity (the model's): every run's records against the model's; each learner operation's outcome and its
    bracket inside its window, and the registers at the end (E2C's lines); the probe's set solved from the card's own
    score words, the model's named set at all 64 taps (E2C's line); every read against the continuous stream's;
  - the s-changed control: its run the model's, and different from the whitened run first at the record the changed
    sample predicts, every earlier record the same;
  - THE EXPERIMENT'S OWN PART ON THE CARD'S READS: `tests/test_e2k_drift.py`'s `evaluate`, unchanged, handed the card's
    records where the card gives them; its every entry's counts, the part's checks and the instruments' verdict the
    software part's. That the card's counts equal the software's is no evidence about sensitivity: they are equal
    exactly when every read is the model's.

WHAT IT CANNOT SEE: the card's frames, which never come back (only its records do); anything of the fabric's clocks;
a difference that keeps a block's SHA-256.
"""
import argparse
import hashlib
import json
import os
import struct
import sys
from array import array
from collections import namedtuple

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from spec import constants as C  # noqa: E402
from model import inject, source, weights  # noqa: E402
from model import learner as ML  # noqa: E402
from model import records as MR  # noqa: E402
from model import run as MRun  # noqa: E402
from model.detector import Core  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_e2k_drift as D  # noqa: E402  the experiment as E2K states it
import test_e2k_judge as J  # noqa: E402  the experiment's own judge, its figures STW's (stats/coloured.py)
import test_e2f_drift as F  # noqa: E402  E2F's script, windows and probe, which D runs unchanged

from hw.e0c import pieces as P0  # noqa: E402
from hw.e1c import cut as E1CUT  # noqa: E402
from hw.e2c import e2c as C2  # noqa: E402  E2C's learner lines: ops_lines, registers_lines, probe_line, end_of
from hw.e3c import cut as E3CUT  # noqa: E402
from hw.e2k.errors import E2KRefusal  # noqa: E402

E1 = D.E1
PROFILE, TAPS, GRID, HEAD = D.PROFILE, D.TAPS, 64, 64
BLOCK = 65536                       # records a block hash covers, as E2C's and E1C's
RECORD_BYTES = P0.RECORD_BYTES
MOST = E3CUT.most_frames(PROFILE)    # 7,894,923 under s16x1: a piece beside its replay in one segment
FORMS = ("short", "full")
MODELS = ("named", "frozen", "whitened")
FREE_FLOOR = 5 * 10 ** 9            # bytes: another project's card driver stops under 5 GB free on /data (trap 25)
TRACE_BYTES = 15 * 10 ** 6          # a run's trace.json: ESTIMATE, E0C's 14 MB a piece of 6.4 million frames
CHANGED_AT = 100017                 # the s-changed control's sample: its piece's local frame, in a stated form

Piece = namedtuple("Piece", "name first frames")

if C.PROFILES[PROFILE]["channels"] != 1:
    raise ImportError("E2K is one channel of 16 bits (%s); this file keeps a sample a frame" % PROFILE)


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


def blob_hash(blob):
    return weights.unpack(blob)["sha256"]


def coefficients(blob):
    return list(weights.unpack(blob)["filters"][0][0])


def pack_set(coeffs):
    """A set's blob as the experiment packs every set (`test_e2k_drift.not_as_stated`'s rule)."""
    return weights.pack(PROFILE, [{0: tuple(coeffs)}], (1,), C.RECTIFIERS["pass"], 1, 0)


# ------------------------------------------------------------------ a form as a layout, its pieces and its runs

def layout(p, form, listing, changed_at=None):
    """One form of the experiment as the card runs it, from its plan `p` (`test_e2k_drift.plan`, or `make_plan` for a
    small one) and its recordings' listing: the schedule, E2F's script at its canonical placements and its windows,
    the cut's bounds from H (the short form H alone; the full form H and B), the probe, the named set's epoch, and the
    short form's changed sample (local to its held piece)."""
    if form not in FORMS:
        raise E2KRefusal("CASE_SET", "there is no form %r: %s" % (form, " or ".join(FORMS)))
    ops, wins, placed = F.the_script(p)
    held = p["length"] - p["A"]
    if changed_at is None:
        changed_at = CHANGED_AT if held > 2 * CHANGED_AT else held // 2 + 17
    return {"form": form, "plan": dict(p), "H": p["A"], "B": p["B"], "L": p["length"],
            "bounds": [p["A"]] if form == "short" else [p["A"], p["B"]], "listing": [dict(e) for e in listing],
            "schedule": D.schedule_for(p), "script": [dict(o, after=a) for o, a in zip(ops, placed)],
            "windows": [list(w) for w in wins], "probe": [p["probe"][0], p["probe"][1] - p["probe"][0]],
            "named_epoch": F.BLOCKS, "changed_at": changed_at}


def pieces_of(lay, most=MOST):
    """(the learner's pieces, the held pieces), each a Piece. The held stretch [H, L) is cut at the layout's bounds;
    the learner's first piece is frames 0 to the second bound (L with one bound), its later ones the held pieces after
    the first. Refused: a bound off the grid of 64 from H, not a recording's first frame, or not rising inside (H, L)
    from H (PIECE_CUT); a piece of more than `most` frames (PIECE_LENGTH)."""
    h, length, bounds = lay["H"], lay["L"], lay["bounds"]
    starts = {e["first"] for e in lay["listing"]}
    if not bounds or bounds[0] != h:
        raise E2KRefusal("PIECE_CUT", "the cut's first bound is %r, not H = %d" % (bounds[:1], h))
    for x, y in zip(bounds, list(bounds[1:]) + [length]):
        if y <= x:
            raise E2KRefusal("PIECE_CUT", "a bound at %d and the next at %d: the bounds rise inside [H, L)" % (x, y))
    for x in bounds:
        if (x - h) % GRID:
            raise E2KRefusal("PIECE_CUT", "a bound at %d is off the grid of %d from H = %d" % (x, GRID, h))
        if x not in starts:
            raise E2KRefusal("PIECE_CUT", "a bound at %d is not a recording's first frame" % x)
    held = [Piece("p%d" % q, x, y - x) for q, (x, y) in enumerate(zip(bounds, list(bounds[1:]) + [length]))]
    learner = [Piece("learner", 0, held[1].first if len(held) > 1 else length)] + held[1:]
    for pc in learner + held:
        if pc.frames > most:
            raise E2KRefusal("PIECE_LENGTH", "piece %s holds %d frames; one segment holds %d beside its replay"
                             % (pc.name, pc.frames, most))
    return learner, held


def schedule_of(lay, pc):
    """The form's truth records whose pulses lie in the piece, each index less its first frame. A pulse the piece's
    edge splits is PIECE_CUT."""
    out, end = [], pc.first + pc.frames
    for r in lay["schedule"]:
        last = r["index"] + E1CUT.PULSE_LENGTH[r["pulse_id"]]
        if r["index"] < end and last > pc.first:
            if r["index"] < pc.first or last > end:
                raise E2KRefusal("PIECE_CUT", "the pulse at %d crosses piece %s's edge, [%d, %d)"
                                 % (r["index"], pc.name, pc.first, end))
            out.append(dict(r, index=r["index"] - pc.first))
    return out


def check_schedules(lay, learner, held):
    """The learner's pieces' records, put back, are the form's; the held pieces' are its records from H. PIECE_SET."""
    for pieces, want in ((learner, lay["schedule"]), (held, [r for r in lay["schedule"] if r["index"] >= lay["H"]])):
        back = [dict(r, index=r["index"] + pc.first) for pc in pieces for r in schedule_of(lay, pc)]
        if back != list(want):
            raise E2KRefusal("PIECE_SET", "the pieces' records put back are %d, not the form's %d" % (len(back),
                                                                                                    len(want)))


def replay_of(lay, pc):
    """The piece's replay list, as host.run_case reads it: {"frames", "recordings": [{"file", "payload_sha256"}]}, the
    recordings of the listing that tile the piece, in order."""
    rows = [e for e in lay["listing"] if e["first"] < pc.first + pc.frames and e["first"] + e["frames"] > pc.first]
    rep = {"frames": pc.frames, "recordings": [{"file": e["file"], "payload_sha256": e["payload_sha256"]} for e in rows]}
    check_replay(lay, pc, rep)
    return rep


def check_replay(lay, pc, rep, listing=None):
    """A replay list tiles its piece: each file one of the listing's (or `listing`), the first at the piece's first
    frame, each the next's neighbour, the last ending at the piece's end; its frames the piece's. PIECE_SET."""
    by_file = dict((e["file"], e) for e in (lay["listing"] if listing is None else listing))
    at = pc.first
    if rep.get("frames") != pc.frames or not rep.get("recordings"):
        raise E2KRefusal("PIECE_SET", "piece %s: a replay list of %r frames and %d recordings; the piece is %d frames"
                         % (pc.name, rep.get("frames"), len(rep.get("recordings") or []), pc.frames))
    for k, r in enumerate(rep["recordings"]):
        e = by_file.get(r.get("file"))
        if e is None or r.get("payload_sha256") != e["payload_sha256"]:
            raise E2KRefusal("PIECE_SET", "piece %s: recording %d, %r, is not one of the listing's" % (pc.name, k,
                                                                                                    r.get("file")))
        if e["first"] != at:
            raise E2KRefusal("PIECE_SET", "piece %s: recording %d, %s, starts at frame %d where the list has reached %d:"
                             " %s" % (pc.name, k, e["file"], e["first"], at, "a gap" if e["first"] > at else "a repeat"))
        at += e["frames"]
    if at != pc.first + pc.frames:
        raise E2KRefusal("PIECE_SET", "piece %s: its recordings end at frame %d, not at its end %d"
                         % (pc.name, at, pc.first + pc.frames))
    return rep


def runs_of(lay):
    """The form's runs, in the card day's order: dicts of name, case, blob, epoch, kind (learn or load), script and
    model (None for the control)."""
    form = lay["form"]
    f = form[0]
    learner, held = pieces_of(lay)
    one = len(held) == 1

    def name(what, q):
        return "%s-%s%s" % (f, what, "" if one else "-p%d" % q)
    out = [{"name": name("learner", 0), "case": "%s/learner" % form, "blob": "frozen.blob", "epoch": 0, "kind": "learn",
            "script": "script-%s.json" % form, "model": "named"}]
    for q, pc in enumerate(held):
        if q:
            out.append({"name": name("named", q), "case": "%s/%s" % (form, pc.name), "blob": "named-%s.blob" % form,
                        "epoch": lay["named_epoch"], "kind": "load", "script": "-", "model": "named"})
    for model in ("frozen", "whitened"):
        for q, pc in enumerate(held):
            out.append({"name": name(model, q), "case": "%s/%s" % (form, pc.name), "blob": model + ".blob", "epoch": 0,
                        "kind": "load", "script": "-", "model": model})
    if form == "short":
        out.append({"name": "s-changed", "case": "short/changed", "blob": "whitened.blob", "epoch": 0, "kind": "load",
                    "script": "-", "model": None})
    return out


def box_records(lay, runs):
    """(the bytes of records.bin the box keeps to the day's end, the largest it holds and then removes): the short form
    keeps every run's; the full form a learn run's (the probe and the training replay read it) and removes a host-loaded
    run's once keep finds it IDENTICAL (hw/e2k/box_e2k.sh)."""
    sizes = [(r["kind"], case_piece(lay, r["case"]).frames * RECORD_BYTES) for r in runs]
    if lay["form"] == "short":
        return sum(s for _k, s in sizes), 0
    return sum(s for k, s in sizes if k == "learn"), max([s for k, s in sizes if k != "learn"] or [0])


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
                raise E2KRefusal("CASE_SET", "order-%s.txt's line %r is not six fields, its fifth learn or load"
                                 % (form, line))
            out.append({"name": v[0], "case": v[1], "blob": v[2], "epoch": int(v[3]), "kind": v[4], "script": v[5]})
    return out


def case_piece(lay, case):
    learner, held = pieces_of(lay)
    tail = case.split("/", 1)[1]
    if tail == "learner":
        return learner[0]
    if tail == "changed":
        return Piece("changed", held[0].first, held[0].frames)
    return [pc for pc in held if pc.name == tail][0]


# ------------------------------------------------------------------ the cases

def named_of(part):
    """The named set the software part carries, packed again from its coefficients and held to its blob hash."""
    e = D.find(part, D.MODEL, D.NAMED[D.MODEL]) if isinstance(part, dict) and part.get("entries") else None
    if e is None:
        raise E2KRefusal("NAMED_SET", "the software part has no named entry")
    blob = pack_set(e["coefficients"])
    if blob_hash(blob) != e.get("blob_sha256"):
        raise E2KRefusal("NAMED_SET", "the software part's named coefficients do not pack to its blob hash")
    return blob


def changed_recording(lay, data):
    """The s-changed control's recording: the held piece's recording holding its local frame `changed_at`, written
    again beside the form's own with that one sample moved by one (down at the range's top), its header's hash made
    again (`model.source.record`). Returns (the listing row it replaces, its new row, the stream index changed)."""
    held = pieces_of(lay)[1][0]
    at = held.first + lay["changed_at"]
    row = [e for e in lay["listing"] if e["first"] <= at < e["first"] + e["frames"]][0]
    frames = list(source.Replay(PROFILE, os.path.join(data, row["file"])))
    k = at - row["first"]
    v = frames[k][0]
    frames[k] = (v - 1 if v >= C.PROFILES[PROFILE]["sample_max"] else v + 1,)
    name = row["file"][:-len(".rec")] + "-changed.rec"
    path = os.path.join(data, name)
    source.record(PROFILE, frames, path)
    new = dict(row, file=name, payload_sha256=D.header_sha256(path))
    return row, new, at


def cases(folder, lay, data, part):
    """Every case of the form under `folder`: table.json, the three blobs, the script, the software part, each case's
    piece.json, schedule.json and replay.json, the order file, recordings.sha256 and cases.json. The software part
    must be this layout's (its plan's seed, sizes and recordings), and the named set is packed from it."""
    form, p = lay["form"], lay["plan"]
    if part.get("name") != p["name"] or part.get("seed") != p["seed"] or part.get("length") != p["length"] or \
            [{k: e.get(k) for k in ("file", "first", "frames", "payload_sha256")} for e in part.get("recordings", [])] \
            != [{k: e[k] for k in ("file", "first", "frames", "payload_sha256")} for e in lay["listing"]]:
        raise E2KRefusal("CASE_SET", "the software part is not this layout's: its name, seed, length or recordings")
    learner, held = pieces_of(lay)
    check_schedules(lay, learner, held)
    named = named_of(part)
    os.makedirs(folder, exist_ok=True)
    f = D.facts()
    write_json(os.path.join(folder, "table.json"), C2.table())
    write_bytes(os.path.join(folder, "frozen.blob"), f["frozen_blob"])
    write_bytes(os.path.join(folder, "whitened.blob"), f["whitened_blob"])
    write_bytes(os.path.join(folder, "named-%s.blob" % form), named)
    write_json(os.path.join(folder, "script-%s.json" % form), [dict(op) for op in lay["script"]])
    write_json(os.path.join(folder, "software-%s.json" % form), part)
    common = {"profile": PROFILE, "sigma": list(D.WHITE), "seed": p["seed"], "count_bits": F.COUNT_BITS,
              "update_frames": p["update_frames"], "spec_sha256": C.SPEC_SHA256}
    cases_ = [("%s/learner" % form, learner[0])] + [("%s/%s" % (form, pc.name), pc) for pc in held]
    reps = {}
    for case, pc in cases_:
        sched, rep = schedule_of(lay, pc), replay_of(lay, pc)
        write_json(os.path.join(folder, case, "piece.json"), dict(common, first=pc.first, frames=pc.frames,
                                                                  truth=len(sched), block=BLOCK))
        write_json(os.path.join(folder, case, "schedule.json"), sched)
        write_json(os.path.join(folder, case, "replay.json"), rep)
        reps[case] = rep
    changed = None
    if form == "short":
        row, new, at = changed_recording(lay, data)
        pc = held[0]
        swapped = {"file": new["file"], "payload_sha256": new["payload_sha256"]}
        rep = {"frames": pc.frames, "recordings": [swapped if r["file"] == row["file"] else r
                                                   for r in reps["%s/%s" % (form, pc.name)]["recordings"]]}
        check_replay(lay, pc, rep, lay["listing"] + [new])
        case = "short/changed"
        write_json(os.path.join(folder, case, "piece.json"), dict(common, first=pc.first, frames=pc.frames,
                                                                  truth=len(schedule_of(lay, pc)), block=BLOCK))
        write_json(os.path.join(folder, case, "schedule.json"), schedule_of(lay, pc))
        write_json(os.path.join(folder, case, "replay.json"), rep)
        reps[case] = rep
        changed = {"file": new["file"], "replaces": row["file"], "payload_sha256": new["payload_sha256"],
                   "stream_index": at, "record": at - pc.first, "field": "score", "against": "s-whitened"}
    runs = runs_of(lay)
    with open(os.path.join(folder, "order-%s.txt" % form), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(order_line(r) for r in runs) + "\n")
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
        sums[name] = sha(read_bytes(os.path.join(data, name)))
    with open(sums_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("".join("%s  %s\n" % (sums[n], n) for n in sorted(sums)))
    frames = sum(case_piece(lay, r["case"]).frames for r in runs)
    kept, removed = box_records(lay, runs)
    recordings_bytes = sum(os.path.getsize(os.path.join(data, n)) for n in files)
    info = {"seed": p["seed"], "H": lay["H"], "B": lay["B"], "L": lay["L"], "bounds": list(lay["bounds"]),
            "named_epoch": lay["named_epoch"], "named_sha256": blob_hash(named), "probe": list(lay["probe"]),
            "windows": lay["windows"], "runs": [r["name"] for r in runs], "frames": frames,
            "records_bytes": frames * RECORD_BYTES, "recordings": len(files), "recordings_bytes": recordings_bytes,
            "box_kept_records_bytes": kept, "box_largest_removed_bytes": removed,
            "box_needs_bytes": FREE_FLOOR + (kept + removed + len(runs) * TRACE_BYTES + recordings_bytes) * 5 // 4,
            "changed": changed, "plan": dict(p), "listing": lay["listing"],
            "end_counts": C2.end_counts(p, learner[0].frames)}
    path = os.path.join(folder, "cases.json")
    forms = {}
    if os.path.exists(path):
        before = read_json(path)
        if before.get("spec_sha256") != C.SPEC_SHA256:
            raise E2KRefusal("CASE_SET", "%s holds cases of another definition" % path)
        forms = before["forms"]
    forms[form] = info
    write_json(path, {"forms": forms, "spec_sha256": C.SPEC_SHA256, "record_bytes": RECORD_BYTES})
    return runs


def layout_of_folder(folder, form):
    """The layout a cases folder holds, and its form's entry of cases.json."""
    got = read_json(os.path.join(folder, "cases.json"))
    if got.get("spec_sha256") != C.SPEC_SHA256 or form not in got.get("forms", {}):
        raise E2KRefusal("CASE_SET", "%s holds no %s form of this definition" % (folder, form))
    info = got["forms"][form]
    lay = layout(info["plan"], form, info["listing"])
    if [list(w) for w in lay["windows"]] != info["windows"]:
        raise E2KRefusal("CASE_SET", "the cases' windows are not E2F's for this plan")
    return lay, info


# ------------------------------------------------------------------ the model's side

class Kept:
    """A run's records as the expectation keeps them: the SHA-256 whole and by blocks of `block` records, the OR of the
    flags, the records at every local 63 + 64 q (reads) and the first 64 (head), canonical; all of them with `whole`."""

    def __init__(self, block, whole=False):
        self.block, self.hash, self.blocks, self.buf = block, hashlib.sha256(), [], bytearray()
        self.flags, self.records, self.reads, self.head = 0, 0, bytearray(), bytearray()
        self.whole = bytearray() if whole else None

    def add(self, rec):
        b = MR.pack("score", rec)
        if self.records % GRID == GRID - 1:
            self.reads += b
        if self.records < HEAD:
            self.head += b
        if self.whole is not None:
            self.whole += b
        self.buf += b
        self.flags |= rec["flags"]
        self.records += 1
        if self.records % self.block == 0:
            self._flush()

    def _flush(self):
        self.hash.update(self.buf)
        self.blocks.append(sha(bytes(self.buf)))
        self.buf = bytearray()

    def done(self):
        if self.buf:
            self._flush()
        return {"records": self.records, "sha256": self.hash.hexdigest(), "block": self.block, "blocks": self.blocks,
                "flags": self.flags, "reads_sha256": sha(bytes(self.reads)), "head_sha256": sha(bytes(self.head))}


def replayed(data, rep, seen):
    """The frames of a replay list, each recording read by `model.source.Replay` (which refuses a payload that is not
    its header's, REPLAY_HASH), each header's hash the list's (REPLAY_HASH otherwise). `seen` gains each in order."""
    for r in rep["recordings"]:
        path = os.path.join(data, r["file"])
        block = source.Replay(PROFILE, path)
        h = D.header_sha256(path)
        if h != r["payload_sha256"]:
            raise Refusal("REPLAY_HASH", "%s: its payload's SHA-256 is %s, the list's %s" % (r["file"], h,
                                                                                            r["payload_sha256"]))
        seen.append(h)
        yield from block


def learner_run(injected, truth, blob, script, update_frames, count_bits, sink, epoch=0, stop=None,
                learner_class=ML.Learner):
    """hw/lrnc/windows.py's `run_script` loop, its frames handed in: operation k made when the learner's next index is
    script[k]["after"], an operation landing on a latched name not made and given it, each record handed to `sink`.
    With `stop`, the run ends when the next index reaches it. `learner_class` is for a control's fabric wrong in one
    place. Returns {"learner", "outcomes", "latch"}."""
    learner = learner_class(blob, truth, update_frames, count_bits, epoch)
    do = {"update": learner.update, "commit": learner.commit, "reset": learner.reset}
    outcomes, latch, state, k = [], [], {"seen": 0}, 0
    stream = iter(injected)

    def finishes():
        while state["seen"] < len(learner.updates) and learner.updates[state["seen"]]["outcome"] is not None:
            if learner.updates[state["seen"]]["outcome"] == "unmade":
                latch.append("QUANTISE_INPUT")
            state["seen"] += 1

    while True:
        index = learner.next_index
        if stop is not None and index >= stop:
            break
        finishes()
        while k < len(script) and script[k]["after"] == index:
            op = script[k]
            if latch:
                outcomes.append(latch[0])
            else:
                try:
                    do[op["op"]](op["arg"])
                    outcomes.append(None)
                except Refusal as e:
                    outcomes.append(e.name)
                finishes()
            k += 1
        try:
            frame = next(stream)
        except StopIteration:
            break
        sink(learner.step(frame))
    if stop is None and k != len(script):
        raise E2KRefusal("SCRIPT_WINDOW", "operation %d is placed at %d, which the stream never reached"
                         % (k, script[k]["after"]))
    return {"learner": learner, "outcomes": outcomes, "latch": latch}


def summary_of(got, lay):
    learner = got["learner"]
    return {"outcomes": got["outcomes"],
            "end": C2.end_of(learner, got["latch"], lay["plan"]["update_frames"], F.COUNT_BITS),
            "updates": [{"u": u["u"], "counts": list(u["counts"]), "outcome": u["outcome"],
                         "blob_sha256": None if u["blob"] is None else blob_hash(u["blob"])} for u in learner.updates],
            "resets": [{"r": r["r"], "made": r["made"], "counts": list(r["counts"])} for r in learner.resets]}


def case_run(folder, lay, data, case, runs, whole=(), train=None):
    """Every run of `runs` on one case, in one pass over its frames: the replay list's recordings through the model's
    replay and injector, then the learner with its script (a learn run, alone on its case) or each run's core. Returns
    ({run name: Kept}, the learn run's summary or None, the replayed payloads' SHA-256). `train`, a list, gains the
    injected samples before H of a learn run."""
    d = os.path.join(folder, case)
    pc = read_json(os.path.join(d, "piece.json"))
    sched, rep = read_json(os.path.join(d, "schedule.json")), read_json(os.path.join(d, "replay.json"))
    seen = []
    injected, truth = inject.inject(PROFILE, replayed(data, rep, seen), sched, pc["frames"])
    kept = dict((r["name"], Kept(pc["block"], r["name"] in whole)) for r in runs)
    summary = None
    if any(r["kind"] == "learn" for r in runs):
        if len(runs) != 1:
            raise E2KRefusal("CASE_SET", "a learn run shares no case: %r" % [r["name"] for r in runs])
        r = runs[0]
        script = read_json(os.path.join(folder, r["script"]))
        k = kept[r["name"]]

        def frames():
            for j, frame in enumerate(injected):
                if train is not None and j < lay["H"]:
                    train.append(frame[0])
                yield frame
        got = learner_run(frames(), truth, read_bytes(os.path.join(folder, r["blob"])), script, pc["update_frames"],
                          pc["count_bits"], k.add, r["epoch"])
        summary = summary_of(got, lay)
    else:
        cores = [(kept[r["name"]], Core(read_bytes(os.path.join(folder, r["blob"])), r["epoch"])) for r in runs]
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
    """One run of an order file by the model alone, each record handed to `sink`: its case's recordings through the
    model's replay and injector, then the learner with its script (a learn run) or the core. Returns `learner_run`'s
    answer for a learn run, else None."""
    d = os.path.join(folder, r["case"])
    pc = read_json(os.path.join(d, "piece.json"))
    sched, rep = read_json(os.path.join(d, "schedule.json")), read_json(os.path.join(d, "replay.json"))
    injected, truth = inject.inject(PROFILE, replayed(data, rep, []), sched, pc["frames"])
    blob = read_bytes(os.path.join(folder, r["blob"]))
    if r["kind"] == "learn":
        return learner_run(injected, truth, blob, read_json(os.path.join(folder, r["script"])), pc["update_frames"],
                           pc["count_bits"], sink, r["epoch"], learner_class=learner_class)
    core = Core(blob, r["epoch"])
    for frame in injected:
        sink(core.step(frame))
    return None


def remake(folder, data, r):
    """`hw.e0c.pieces.compare_blocks`'s remake for run `r`: (first, count) -> the model's canonical bytes of its records
    first .. first + count - 1, made again by `model_run` and stopped once they are made. It is called only when a
    block differs, and then names the first differing record, its field and both values."""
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


def model_of(r):
    if r["kind"] == "learn" or r["blob"].startswith("named-"):
        return "named"
    return None if r["case"].endswith("/changed") else r["blob"][:-len(".blob")]


def expect(folder, form, data, out=say):
    """Every run's expectation of a form, then the premise. Writes expect/<run>.json (keep.py's shape, and the
    learner's summary), <run>.reads and <run>.head (and <run>.records for the short form's whitened run and its
    control), train-<form>.bin, stats-<form>-<model>.bin and <form>.json."""
    lay, info = layout_of_folder(folder, form)
    order = read_order(folder, form)
    for r in order:
        r["model"] = model_of(r)
    whole = ("s-whitened", "s-changed") if form == "short" else ()
    found = {}
    for case in sorted({r["case"] for r in order}, key=lambda c: [x["case"] for x in order].index(c)):
        runs = [r for r in order if r["case"] == case]
        train = array("h") if runs[0]["kind"] == "learn" else None
        kept, summary, seen = case_run(folder, lay, data, case, runs, whole, train)
        pc = read_json(os.path.join(folder, case, "piece.json"))
        for r in runs:
            k = kept[r["name"]]
            exp = dict(k.done(), name=r["name"], case=case, blob=r["blob"], epoch=r["epoch"], kind=r["kind"],
                       model=r["model"], first=pc["first"], frames=pc["frames"], replay_sha256=seen,
                       spec_sha256=C.SPEC_SHA256)
            if summary is not None:
                if any(o is not None for o in summary["outcomes"]) or summary["end"]["lrn_refusal"] is not None:
                    raise E2KRefusal("SCRIPT_WINDOW", "%s: the model's outcomes at the canonical placements are %r"
                                     % (r["name"], summary["outcomes"]))
                if summary["updates"][-1]["blob_sha256"] != info["named_sha256"]:
                    raise E2KRefusal("NAMED_SET", "%s: the learner's last set is %s, not the software part's %s"
                                     % (r["name"], summary["updates"][-1]["blob_sha256"], info["named_sha256"]))
                if summary["end"]["counts"] != info["end_counts"]:
                    raise E2KRefusal("CASE_SET", "%s: the learner's counts at the end %r; by the window rules %r"
                                     % (r["name"], summary["end"]["counts"], info["end_counts"]))
                exp.update(summary, script=read_json(os.path.join(folder, r["script"])), windows=lay["windows"])
                write_bytes(os.path.join(folder, "expect", "train-%s.bin" % form), train.tobytes())
            write_json(os.path.join(folder, "expect", r["name"] + ".json"), exp)
            write_bytes(os.path.join(folder, "expect", r["name"] + ".reads"), bytes(k.reads))
            write_bytes(os.path.join(folder, "expect", r["name"] + ".head"), bytes(k.head))
            if k.whole is not None:
                write_bytes(os.path.join(folder, "expect", r["name"] + ".records"), bytes(k.whole))
            out("expect %s: %d records, %s, flags %d" % (r["name"], exp["records"], exp["sha256"][:16], exp["flags"]))
            found[r["name"]] = exp
    premise(folder, lay, data, order, out)
    if form == "short":
        ch = info["changed"]
        got = first_difference(read_bytes(os.path.join(folder, "expect", "s-changed.records")),
                               read_bytes(os.path.join(folder, "expect", "s-whitened.records")))
        if got is None or (got["record"], got["field"]) != (ch["record"], ch["field"]):
            raise E2KRefusal("CASE_SET", "the model's s-changed run differs from its s-whitened run first at %r, not at "
                             "the changed sample's record %d" % (got, ch["record"]))
        out("expect s-changed: the model's run differs from s-whitened's first at record %d, score %d where it is %d, "
            "as the changed sample predicts" % (got["record"], got["a"], got["b"]))
    return found


def continuous(lay, data):
    """The form's continuous stream from its recordings, all of them in order: (the noise as replayed, the injected
    frames 0 .. H - 1, the injected frames H .. L - 1), each an array of int16; and the payloads' SHA-256 replayed."""
    noise, seen = array("h"), []
    rep = {"recordings": [{"file": e["file"], "payload_sha256": e["payload_sha256"]} for e in lay["listing"]]}

    def drawn():
        for frame in replayed(data, rep, seen):
            noise.append(frame[0])
            yield frame
    frames, _truth = inject.inject(PROFILE, drawn(), lay["schedule"], lay["L"])
    train, held = array("h"), array("h")
    for j, frame in enumerate(frames):
        (train if j < lay["H"] else held).append(frame[0])
    return noise, train, held, seen


def stats_reads(folder, form, model):
    data = read_bytes(os.path.join(folder, "expect", "stats-%s-%s.bin" % (form, model)))
    return list(struct.unpack("<%dq" % (len(data) // 8), data))


def premise(folder, lay, data, order, out=say):
    """THE PREMISE: each model's reads of its pieces, put in stream order, are the statistics' reads (E1's
    `stat_scores_at_reads`, exact for integer sets) of the continuous stream from H, every one once. PIECE_READS."""
    form = lay["form"]
    _noise, _train, held, _seen = continuous(lay, data)
    x = np.frombuffer(held.tobytes(), dtype=np.int16)
    counted = {}
    for model in MODELS:
        blob = read_bytes(os.path.join(folder, "named-%s.blob" % form if model == "named" else model + ".blob"))
        coeffs = coefficients(blob)
        if not stat_matched.scores_are_exact(PROFILE, coeffs):
            raise E2KRefusal("PIECE_READS", "the statistics' filter is not exact for the %s set" % model)
        stats = [int(v) for v in E1.stat_scores_at_reads(x, coeffs).tolist()]
        write_bytes(os.path.join(folder, "expect", "stats-%s-%s.bin" % (form, model)),
                    struct.pack("<%dq" % len(stats), *stats))
        mine = {}
        for r in order:
            if r["model"] != model:
                continue
            first = read_json(os.path.join(folder, r["case"], "piece.json"))["first"]
            for rec in model_reads(read_bytes(os.path.join(folder, "expect", r["name"] + ".reads")), first):
                if rec["index"] >= lay["H"] + GRID - 1:
                    if rec["index"] in mine:
                        raise E2KRefusal("PIECE_READS", "%s: two runs read stream index %d" % (model, rec["index"]))
                    mine[rec["index"]] = rec["score"]
        want = dict((lay["H"] + GRID - 1 + GRID * k, s) for k, s in enumerate(stats))
        if mine != want:
            bad = sorted(set(mine) ^ set(want)) or [i for i in sorted(want) if mine[i] != want[i]]
            raise E2KRefusal("PIECE_READS", "%s: the model's pieces read %d records and the continuous stream %d; the "
                             "first at odds is stream index %d" % (model, len(mine), len(want), bad[0]))
        counted[model] = len(mine)
    write_json(os.path.join(folder, "expect", "%s.json" % form), {"form": form, "premise": "EQUAL", "reads": counted,
                                                                  "spec_sha256": C.SPEC_SHA256})
    out("expect %s: the premise EQUAL: every piece's reads the statistics' reads of the continuous stream, %r"
        % (form, counted))


def model_reads(data, first):
    """Canonical records at every local 63 + 64 q (a reads file), each at its stream index."""
    out = []
    for k in range(len(data) // RECORD_BYTES):
        index, epoch, flags, score = P0.RECORD.unpack_from(data, k * RECORD_BYTES)
        if index != GRID - 1 + GRID * k:
            raise E2KRefusal("RECORD_ORDER", "the read %d carries index %d" % (k, index))
        out.append({"index": first + index, "epoch": epoch, "flags": flags, "score": score})
    return out


def first_difference(a, b):
    """The first record at which two records files differ, its field and both values; or None."""
    return C2.first_difference(a, b)


# ------------------------------------------------------------------ the card's side

def run_end(report):
    if "refused" in report:
        return "refused %s" % report["refused"]["name"]
    if "records_refused" in report:
        return "refused %s" % report["records_refused"]["name"]
    for k in ("failed", "close_failed", "deadline"):
        if k in report:
            return k
    return "pass"


def card_records(runs_dir, r):
    """The card's records of a run: records.bin whole when it came back, else None."""
    path = os.path.join(runs_dir, r["name"], "records.bin")
    return read_bytes(path) if os.path.exists(path) else None


def check_run(folder, runs_dir, r, data_dir):
    """One run against the model's expectation: run_case's ending and PASS line, the records by their SHA-256 (whole,
    or by the box's hashes.json when records.bin was removed after keep found it IDENTICAL), the flags, the kept reads
    and head field for field, and the replay read back. A block that differs is made again by the model (`remake`),
    and its first differing record named, field and values. Returns {"name", "ok", "why", "reads" (stream order)}."""
    exp = read_json(os.path.join(folder, "expect", r["name"] + ".json"))
    rep = read_json(os.path.join(folder, r["case"], "replay.json"))
    out_dir = os.path.join(runs_dir, r["name"])
    got = {"name": r["name"], "ok": False, "why": [], "reads": None, "report": None}
    why = got["why"]
    try:
        report = read_json(os.path.join(out_dir, "report.json"))
    except (OSError, ValueError):
        why.append("NOT RUN or its files unreadable: no report.json")
        return got
    got["report"] = report
    end = run_end(report)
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
    data = card_records(runs_dir, r)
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
            h = read_json(os.path.join(out_dir, "hashes.json"))
        except (OSError, ValueError):
            h = {}
        flags = h.get("flags")
        if not (h.get("records") == exp["records"] and h.get("sha256") == exp["sha256"] and
                h.get("sha256_coreutils") == exp["sha256"] and h.get("blocks") == exp["blocks"]):
            why.append("DIFFERENT by the box's hashes")
        try:
            reads, head = (read_bytes(os.path.join(out_dir, n + ".bin")) for n in ("reads", "head"))
        except OSError as e:
            why.append("its kept records could not be read: %s" % e)
            reads, head = b"", b""
    if flags != exp["flags"]:
        why.append("flags %r seen where the model's are %r" % (flags, exp["flags"]))
    for kind, mine, theirs in (("reads", reads, os.path.join(folder, "expect", r["name"] + ".reads")),
                               ("first 64 records", head, os.path.join(folder, "expect", r["name"] + ".head"))):
        theirs = read_bytes(theirs)
        if mine != theirs:
            first = first_difference(mine, theirs)
            why.append("its %s differ from the model's first at %r" % (kind, first))
    try:
        got["reads"] = model_reads(reads, exp["first"])
    except E2KRefusal as e:
        why.append("its reads refused, %s: %s" % (e.name, e.detail))
    got["ok"] = not why
    return got


def run_line(got):
    if got["ok"]:
        return "== E2K RUN %s: IDENTICAL, every record the model's; its kept reads and head the model's; its replay " \
               "read back its list's" % got["name"]
    return "== E2K RUN %s: NOT AS IT MUST BE: %s" % (got["name"], "; ".join(got["why"]))


def reads_lines(folder, lay, by_model):
    """Each model's card reads, in stream order, against the statistics' reads of the continuous stream: every index,
    epoch, flag and score."""
    lines, bad = [], None
    for model in MODELS:
        stats = stats_reads(folder, lay["form"], model)
        epoch = lay["named_epoch"] if model == "named" else 0
        got = sorted((x for x in by_model.get(model, []) if x["index"] >= lay["H"] + GRID - 1),
                     key=lambda x: x["index"])
        wrong = None
        for k, want in enumerate(stats):
            s = lay["H"] + GRID - 1 + GRID * k
            if k >= len(got):
                wrong = "the card's reads end at %d of %d" % (len(got), len(stats))
                break
            x = got[k]
            if (x["index"], x["epoch"], x["flags"], x["score"]) != (s, epoch, 0, want):
                wrong = "read at %d: %r where the continuous stream's is index %d, epoch %d, flags 0, score %d" % (
                    s, x, s, epoch, want)
                break
        if wrong is None and len(got) != len(stats):
            wrong = "the card gave %d reads; the continuous stream has %d" % (len(got), len(stats))
        if wrong:
            lines.append("== E2K READS %s: DIFFER: %s" % (model, wrong))
            bad = bad or lines[-1]
        else:
            lines.append("== E2K READS %s: %d reads, each the continuous stream's, epoch %d, flags 0"
                         % (model, len(stats), epoch))
    return lines, bad


def changed_line(folder, runs_dir, info):
    """The s-changed control: the card's s-changed records differ from its s-whitened records first at the record the
    changed sample predicts, in the score, every earlier record the same; and so do the model's two runs."""
    ch = info["changed"]
    try:
        mine, theirs = (read_bytes(os.path.join(runs_dir, n, "records.bin")) for n in ("s-changed", "s-whitened"))
    except OSError as e:
        return "== E2K CONTROL s-changed: NOT SEEN: its records are not there (%s)" % e
    got = first_difference(mine, theirs)
    if got is None or (got["record"], got["field"]) != (ch["record"], ch["field"]):
        return "== E2K CONTROL s-changed: NOT SEEN: the card's two runs differ first at %r, not at record %d, %s" % (
            got, ch["record"], ch["field"])
    return ("== E2K CONTROL s-changed: SEEN: one sample of %s changed (stream index %d) gives records the same as "
            "s-whitened's to record %d, and different there, score %d where s-whitened's is %d, as predicted" % (
                ch["replaces"], ch["stream_index"], got["record"] - 1, got["a"], got["b"]))


ENTRY_KEYS = ("epoch", "found", "threshold", "k", "above", "m", "threshold_epoch", "blob_sha256", "coefficients",
              "scores_identical_to_stats", "core_agrees", "in_stream", "pairs")
PART_KEYS = ("flags", "training_replay_differ", "probe", "epoch_ranks", "added", "stream_sha256", "noise_sha256",
             "injection_sha256", "recordings", "outcomes", "updates", "resets_made", "epoch_starts",
             "last_window_judged_at", "held_out_epochs")


def card_part(lay, data, card):
    """The experiment's own part made from the card: `test_e2k_drift.evaluate`, unchanged, on what the card gave and on
    the model where the card gives nothing.
      - FROM THE CARD: the learner's records 0 .. H - 1 (the training replay, the probe, the epochs' ranks and starts
        read them), the named model's reads (its live entry), the frozen model's and the whitened filter's reads (each
        entry made by the experiment's `entry_of` handed them, then marked as the software part marks a replay), each
        operation's outcome, the flags of every run, and each recording's payload as the card read it back.
      - FROM THE MODEL: the continuous stream (`continuous`), and the learner's run of [0, H), whose sets are the
        curve's: the curve is software's alone.
    Returns the part, as JSON reads it back."""
    p = lay["plan"]
    h = p["A"]
    noise, train, held, _seen = continuous(lay, data)
    head = [r for r in lay["schedule"] if r["index"] < h]
    ops = [{"op": o["op"], "arg": o["arg"]} for o in lay["script"]]
    placed = [o["after"] for o in lay["script"]]
    _recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in noise[:h]), head, h, D.facts()["frozen_blob"],
                                                     F.placed_script(ops, placed), p["update_frames"], F.COUNT_BITS)
    got = {"plan": p, "records": card["records"], "learner": learner, "reads": card["named"],
           "outcomes": [(at, op, arg, name) for (at, op, arg, _model), name in zip(outcomes, card["outcomes"])],
           "train": np.frombuffer(train.tobytes(), dtype=np.int16),
           "held": np.frombuffer(held.tobytes(), dtype=np.int16),
           "noise": np.frombuffer(noise.tobytes(), dtype=np.int16), "flags": card["flags"],
           "held_out_epochs": sorted({r["epoch"] for r in card["named"]}),
           "injection_sha256": MR.digest("truth", lay["schedule"])[0],
           "recordings": [dict(e, replayed_sha256=card["read_back"].get(e["file"])) for e in lay["listing"]]}
    original = D.entry_of

    def entry_of(p_, got_, model, g, blob, epoch, reads=None):
        if reads is None and model in ("frozen", "whitened"):
            e = original(p_, got_, model, g, blob, epoch, card[model])
            e["in_stream"], e["scores_identical_to_stats"] = False, None
            return e
        return original(p_, got_, model, g, blob, epoch, reads)
    D.entry_of = entry_of
    try:
        part = D.evaluate(p, got)
    finally:
        D.entry_of = original
    return json.loads(json.dumps(part))


def verdict_of(part):
    """The instruments' verdict on one part, and for a stated form `not_as_stated`'s: PASS when both find nothing."""
    reasons = D.instruments(part)
    if part.get("name") in FORMS:
        reasons += D.not_as_stated([part], (part["name"],))
    return ("PASS" if not reasons else "FAIL"), reasons


def judge_lines(folder, lay, data, card):
    """The experiment's part on the card's reads (`card_part`) against the software part: every entry's counts and the
    part's checks the software's, and the instruments' verdict the software's."""
    path = os.path.join(folder, "software-%s.json" % lay["form"])
    software = read_json(path)
    try:
        part = card_part(lay, data, card)
    except (LearnRefusal, StatRefusal, Refusal, E2KRefusal) as e:
        line = "== E2K PART: NOT the software's: the evaluation refused the card's reads, %s: %s" % (e.name, e.detail)
        return [line], line
    except (KeyError, IndexError, ValueError, TypeError, AssertionError) as e:
        line = "== E2K PART: NOT the software's: the evaluation could not read the card's part (%s: %s)" % (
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
        line = "== E2K PART: NOT the software's: %s" % "; ".join(wrong[:6])
        return [line], line
    found = ", ".join("%s%s %d" % (e["model"], "" if e["g"] is None else " g=%d" % e["g"], e["found"])
                      for e in part["entries"])
    lines = ["== E2K PART: the experiment's part on the card's reads is the software part's, entry by entry and check "
             "by check; the instruments' verdict %s, the software's; found of %d: %s" % (verdict, part["n"], found)]
    mine, code = judge_output([part], lay["form"])
    theirs, want = judge_output([software], lay["form"])
    why = judge_differs(mine, code, theirs, want)
    if why:
        line = "== E2K JUDGE: NOT the software's: the experiment's judge on the card's part: %s" % "; ".join(why)
        return lines + [line], line
    lines.append("== E2K JUDGE: the experiment's judge (tests/test_e2k_judge.py) on the card's part printed its output "
                 "on the software part byte for byte, %d lines, and returned %d, as it did there:" % (
                     len(mine.rstrip("\n").split("\n")), code))
    lines.extend("   " + x for x in mine.rstrip("\n").split("\n"))
    return lines, None


def judge_output(parts, form):
    """The experiment's own judge on `parts`, the form's alone: (what it printed, as text, and its exit code)."""
    printed = []
    code = J.judge(parts, (form,), out=printed.append)
    return "".join(x + "\n" for x in printed), code


def judge_differs(card, code, software, want):
    """Why the experiment's judge on the card's part is not what it was on the software part, one clause each: its
    output, byte for byte; its exit code. A list, empty when both are the software's."""
    why = []
    diff = against_output(card, software)
    if diff is not None:
        why.append("its output differs from its software output from line %d: %r against %r" % (diff["line"], diff["card"], diff["software"]))  # clause: judge-output
    if code != want:
        why.append("it returned %d where on the software part it returned %d" % (code, want))  # clause: judge-code
    return why


def against_output(card, software):
    """None when the two outputs are equal byte for byte, else the first line in which they differ (E3C's rule)."""
    if card.encode("utf-8") == software.encode("utf-8"):
        return None
    mine, theirs = card.split("\n"), software.split("\n")
    for i, (x, y) in enumerate(zip(mine, theirs)):
        if x != y:
            return {"line": i + 1, "card": x, "software": y}
    return {"line": min(len(mine), len(theirs)) + 1, "card": None, "software": None}


def card_of(lay, by_model, learn_report, learn_data, flags, read_back):
    """What the card gave, as `card_part` reads it: the learner's records 0 .. H - 1, each model's reads in stream order
    (the named model's from H), each operation's outcome, the OR of every run's flags, and each recording's payload as
    the card read it back."""
    h = lay["H"]
    records = [dict(zip(("index", "epoch", "flags", "score"), P0.RECORD.unpack_from(learn_data, j * RECORD_BYTES)))
               for j in range(h)]
    ops = (learn_report.get("learner") or {}).get("ops") or []
    return {"records": records, "named": sorted((x for x in by_model.get("named", []) if x["index"] >= h),
                                                key=lambda x: x["index"]),
            "frozen": sorted(by_model.get("frozen", []), key=lambda x: x["index"]),
            "whitened": sorted(by_model.get("whitened", []), key=lambda x: x["index"]),
            "outcomes": [o.get("outcome") for o in ops], "flags": flags, "read_back": read_back}


def compare(folder, runs_dir, form, data, out=print):
    """The judge. Prints its lines and the verdict; writes <runs>/card-e2k-<form>.json; returns 0 on PASS, else 1."""
    lay, info = layout_of_folder(folder, form)
    order = read_order(folder, form)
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
        rep = read_json(os.path.join(folder, r["case"], "replay.json"))
        back = ((got["report"] or {}).get("replay") or {}).get("read_back_sha256") or []
        if r["model"] is not None:
            for x, h in zip(rep["recordings"], back):
                read_back.setdefault(x["file"], h)
        data_r = card_records(runs_dir, r)
        if data_r is not None and r["model"] is not None:
            flags |= P0.flags_seen(data_r)
        elif r["model"] is not None:
            try:
                flags |= read_json(os.path.join(runs_dir, r["name"], "hashes.json")).get("flags") or 0
            except (OSError, ValueError):
                pass
        if r["kind"] == "learn":
            exp = read_json(os.path.join(folder, "expect", r["name"] + ".json"))
            report = got["report"] or {}
            for fn in (C2.ops_lines, C2.registers_lines):
                ls, b = fn(r["name"], exp, report)
                lines.extend("   " + x for x in ls)
                if b:
                    bad.append("   " + b)
            learn_report, learn_data = report, data_r
            if data_r is None:
                lines.append("== E2K PROBE %s: NOT RUN: the learner's records did not come back" % r["name"])
                bad.append(lines[-1])
            else:
                ls, b = C2.probe_line(folder, form, r["name"], data_r, info)
                lines.extend(x.replace("== E2C PROBE", "== E2K PROBE") for x in ls)
                if b:
                    bad.append(b.replace("== E2C PROBE", "== E2K PROBE"))
    ls, b = reads_lines(folder, lay, by_model)
    lines.extend(ls)
    if b:
        bad.append(b)
    if form == "short":
        line = changed_line(folder, runs_dir, info)
        lines.append(line)
        if "SEEN:" not in line or "NOT SEEN" in line:
            bad.append(line)
    if learn_data is not None and not bad:
        ls, b = judge_lines(folder, lay, data, card_of(lay, by_model, learn_report, learn_data, flags, read_back))
        lines.extend(ls)
        if b:
            bad.append(b)
    elif bad:
        lines.append("== E2K PART: NOT RUN: a line above failed")
    verdict = "PASS" if not bad else "FAIL"
    lines.append("== E2K VERDICT %s: %s" % (form, verdict))
    for line in lines:
        out(line)
    write_json(os.path.join(runs_dir, "card-e2k-%s.json" % form), {"form": form, "verdict": verdict, "lines": lines,
                                                                    "failed": bad, "spec_sha256": C.SPEC_SHA256})
    return 0 if verdict == "PASS" else 1


# ------------------------------------------------------------------ the short form through every step

def software_part(p, data, listing, committed=None):
    """The experiment's software part of a plan, from its recordings in `data` (`test_e2k_drift.measure`)."""
    return D.evaluate(p, D.measure(p, data, listing, committed=committed))


def standin_day(folder, lay, data, out=say, **kw):
    """Every run of a form through the box's path, the card the stand-in (hw/e2k/standin.py). Returns the runs
    folder."""
    from hw.e2k import standin
    runs_dir = os.path.join(folder, "runs-%s" % lay["form"])
    os.makedirs(runs_dir, exist_ok=True)
    for r in read_order(folder, lay["form"]):
        code, kept = standin.box_run(folder, data, runs_dir, r, lay["form"], **kw)
        out("stand-in %s: run_case exit %d, keep exit %d" % (r["name"], code, kept))
    return runs_dir


def short(folder, out=say):
    """The short form through every step on the desktop: its recordings, its software part, its cases, the model's
    expectations, the stand-in's runs and the judge. Returns the judge's exit code."""
    p = D.plan("short")
    data = os.path.join(folder, "data")
    os.makedirs(data, exist_ok=True)
    listing = D.write_recordings(p, data)
    if listing != D.committed_recordings("short"):
        raise E2KRefusal("CASE_SET", "the short form's recordings written are not the committed listing")
    part = software_part(p, data, listing)
    lay = layout(p, "short", listing)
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
        p = D.plan(a.form)
        runs = cases(a.folder, layout(p, a.form, D.committed_recordings(a.form)), a.data, read_json(a.part))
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
