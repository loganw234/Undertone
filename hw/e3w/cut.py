"""Stage E3 cast for the whitening learner (E3W): one station's stream as the learner's run reads it, and the card's
twelve runs a station with their pieces, schedules, replay lists and sizes (round 10, parcel E3W; docs/model/e3w.md,
"The learner's run"; docs/host/e3w.md, "The cut"). Every number is read from vectors/e3w/rule.json and E3S's
vectors/e3s/blocks.json.

THE STREAM (`stream`). E3S's kept blocks of one station, each one recording of `BLOCK` frames, in this order:
  training blocks 96 to 127    frames 0 to E - 1, E = 2,097,152; trials of 128 frames, e0 at frame 64 of each
  calibration block 15         frames E to H - 1, H = E + 65,536: no injection; the update's and the commit's gap
  held-out blocks 0 to 399     frames H to L - 1, L = H + 400 x 65,536; trials of 256 frames, e0 at frame 192 of each
The update is named at E, the commit at c = E + 8,192, and the probe's records are c to H - 1. The held-out reads are
at H + 63 + 64 g: E3S's windows, their indexes moved by H - A. No read's window meets the gap.

THE RUNS (`runs`), twelve a station, each a run of its own on the card, its frames replayed from HBM:
  w-learner      frames 0 to H + 87 blocks: the learner at the station's order (vectors/e3w/order.json), written
                 before its naming; its update at E and its commit at c; the probe; held-out blocks 0 to 86 under the
                 set it committed. Its records are kept whole on the box.
  w-p1 to w-p3   held-out blocks 87 to 190, 191 to 294 and 295 to 399, the named set host-loaded at epoch 1
  v-learner      the same frames at order 0, v1.0's learner; v-p1 to v-p3 its set host-loaded at epoch 1
  m-p0 to m-p3   held-out blocks 0 to 86, 87 to 190, 191 to 294, 295 to 399 under the matched filter at epoch 0
Each piece is under hw/e3c/cut.py's most_frames beside its replay (7,894,923 frames under s16x1); its schedule is the
stream's truth records in it, moved to its first frame; its replay list is the recordings that tile it, in order.

Refused by name (hw/e3w/errors.py), each with its reason, which tells apart the faults one name covers (a gap and a
repeat in a replay list each name the recording and both frames): a station the rule does not hold, blocks.json rows
that are not the rule's, a station's row or a block listed twice (CASE_SET); a piece that is not a recording's first
frame to another's, a learner's piece not the rule's frames, held-out pieces that do not tile H to L, a pulse either
edge splits (PIECE_CUT); a piece of more frames than one segment holds beside its replay (PIECE_LENGTH); a replay list
empty, claiming other frames than its piece's, naming a file or payload not the stream's, with a gap or a repeat, or
ending short of its piece, and schedules that do not join back into the stream's (PIECE_SET); an order that is not an
int of the rule's candidates, True and 1.0 among them (ORDER_SET).

Standard library, `spec/`, hw/e3c/cut.py's `most_frames`, hw/e0c/pieces.py's `RECORD_BYTES` and hw/e3w/errors.py.
Desktop only: nothing the box runs imports this file.

WHAT IT CANNOT SEE: whether a record is the model's (that is the comparison's); the samples the card reads, which
never come back; whether the fabric meets the definition's `update_frames`, 256, for an update at any order (the
commit at E + 8,192 is far past it; RTL-W's measured clocks are the evidence).
"""
import hashlib
import json
import os
import struct
import sys
from collections import namedtuple

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from spec import constants as C  # noqa: E402

from hw.e0c.pieces import RECORD_BYTES  # noqa: E402
from hw.e3c import cut as E3CUT  # noqa: E402
from hw.e3w.errors import E3WRefusal  # noqa: E402

RULE_PATH = os.path.join(ROOT, "vectors", "e3w", "rule.json")
BLOCKS_PATH = os.path.join(ROOT, "vectors", "e3s", "blocks.json")
E3S_RULE_PATH = os.path.join(ROOT, "vectors", "e3s", "rule.json")
PROFILE = "s16x1"
GRID = 64                           # the read stride, the filter's length
HEADER_BYTES = 56                   # a recording's header before its payload (model/source.py's format, version 1)
FREE_FLOOR = 5 * 10 ** 9            # bytes: another project's card driver stops under 5 GB free on /data (trap 25)
TRACE_BYTES = 15 * 10 ** 6          # a run's trace.json: ESTIMATE, E0C's 14 MB a piece of 6.4 million frames
MODELS = ("w", "v", "m")            # the whitening learner (the named model), v1.0's learner, the matched filter

Piece = namedtuple("Piece", "name first frames")


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def rule():
    return read_json(RULE_PATH)


def e3s_rule():
    return read_json(E3S_RULE_PATH)


def stream(station, r=None, blocks=None):
    """One station's stream: a dict of station, E, c, H, L, block, the listing (one row a recording, in order: file,
    payload_sha256, role, n, first, frames) and the layout's trial sizes. CASE_SET for a station or rows not the rule's."""
    r = rule() if r is None else r
    s3 = e3s_rule()
    blocks = read_json(BLOCKS_PATH) if blocks is None else blocks
    if station not in r["stations"]:
        raise E3WRefusal("CASE_SET", "there is no station %r: the stations are %s" % (station, r["stations"]))
    rows = [s for s in blocks["stations"] if s["station"] == station]
    if len(rows) != 1:
        raise E3WRefusal("CASE_SET", "blocks.json holds %d rows for %s, not 1" % (len(rows), station))
    used = rows[0]["blocks_used"]
    bf = s3["block_frames"]
    run = r["learner_run"]
    t0, t1 = run["training_blocks"]
    gap = run["gap"]["calibration_block"]

    def pick(role, n):
        got = [u for u in used if u["role"] == role and u["n"] == n]
        if len(got) != 1:
            raise E3WRefusal("CASE_SET", "%s: blocks.json holds %d %s blocks numbered %d, not 1" % (station, len(got),
                                                                                                 role, n))
        return got[0]
    order = [pick("training", n) for n in range(t0, t1 + 1)] + [pick("calibration", gap)] + \
        [pick("held_out", n) for n in range(s3["use"]["held_out"])]
    listing = [{"file": u["file"], "payload_sha256": u["payload_sha256"], "role": u["role"], "n": u["n"],
                "first": k * bf, "frames": bf} for k, u in enumerate(order)]
    e = (t1 - t0 + 1) * bf
    h = e + bf
    if (e, e + run["commit_after"], h) != (run["E"], run["c"], run["H"]):
        raise E3WRefusal("CASE_SET", "the rule's E, c and H are %s, not the blocks' %s"
                         % ((run["E"], run["c"], run["H"]), (e, e + run["commit_after"], h)))
    return {"station": station, "E": e, "c": run["c"], "H": h, "L": h + s3["use"]["held_out"] * bf, "block": bf,
            "listing": listing, "layout": dict(s3["layout"]), "held_out": s3["use"]["held_out"],
            "training": t1 - t0 + 1, "e3s_training": s3["use"]["training"]}


def schedule(st, num, den):
    """The stream's truth records, in order: e0 at frame 64 of each training trial of 128, none in the gap, e0 at frame
    192 of each held-out trial of 256; dicts of index, pulse_id, amplitude_num, amplitude_den, as E3S's."""
    lay, bf, pid = st["layout"], st["block"], C.PULSE_IDS["e0"]
    out = []
    for b in range(st["training"]):
        for i in range(bf // lay["training_trial"]):
            out.append(b * bf + lay["training_first"] + lay["training_trial"] * i)
    for b in range(st["held_out"]):
        for i in range(bf // lay["held_trial"]):
            out.append(st["H"] + b * bf + lay["held_first"] + lay["held_trial"] * i)
    return [{"index": i, "pulse_id": pid, "amplitude_num": num, "amplitude_den": den} for i in out]


def short_layout(r=None):
    """The short form's stream, as `stream` gives a station's without its listing (the short form's recordings are
    written by the experiment): calibration blocks first in its own run of the colour, then the learner's run of
    training blocks 0 to 31, calibration block 63 as the gap, and the 128 held-out blocks."""
    r = rule() if r is None else r
    sh, run = r["short"], r["learner_run"]
    bf = sh["block_frames"]
    e = sh["use"]["training"] * bf
    h = e + bf
    return {"station": "short", "E": e, "c": e + run["commit_after"], "H": h, "L": h + sh["use"]["held_out"] * bf,
            "block": bf, "listing": None, "layout": dict(e3s_rule()["layout"]), "held_out": sh["use"]["held_out"],
            "training": sh["use"]["training"], "e3s_training": sh["use"]["training"]}


def digest(sched):
    """The truth records' (SHA-256, count), by the arithmetic of model.records.digest("truth", ...) and of E3S's
    docs/studies/e3/e3sets.py, written again here so that the three can be held to each other."""
    h = hashlib.sha256(b"undertone-records" + bytes([0]) + b"truth" + bytes([0]))
    for t in sched:
        h.update(struct.pack("<QHiI", t["index"], t["pulse_id"], t["amplitude_num"], t["amplitude_den"]))
    return h.hexdigest(), len(sched)


def set_entry(st, num, den):
    sched = schedule(st, num, den)
    sha, count = digest(sched)
    return {"sha256": sha, "records": count, "amplitude_num": num, "amplitude_den": den, "block_frames": st["block"],
            "training_blocks": st["training"], "held_out_blocks": st["held_out"], "E": st["E"], "H": st["H"],
            "training_records": sum(1 for t in sched if t["index"] < st["E"]),
            "held_out_injections": sum(1 for t in sched if t["index"] >= st["H"]),
            "first_index": sched[0]["index"], "last_index": sched[-1]["index"]}


def injection_sets(short_num, r=None):
    """vectors/e3w/injection_sets.json's content: each station's set on E3W's stream (E3S's amplitude, its records
    E3S's committed ones on these blocks), and the short form's at `short_num` / 65,536."""
    r = rule() if r is None else r
    e3s = read_json(os.path.join(ROOT, "vectors", "e3s", "injection_sets.json"))
    out = {"what": "E3W's injection sets, committed before any run (rule 1): each station's truth records on E3W's "
                   "stream, and the short form's. hw/e3w/cut.py's `sets` writes them.",
           "how_worked": "Arithmetic on the rule and E3S's committed amplitudes; nothing of model/. A station's records are "
                         "E3S's committed set's on training blocks 96 to 127 and the held-out blocks, moved to E3W's "
                         "indexes (tests/test_e3w_cut.py). The short form's amplitude is E3S's rule on its own "
                         "calibration blocks, worked by the experiment and held there.",
           "stations": {}}
    for station in r["stations"]:
        src = e3s["stations"][station]
        out["stations"][station] = dict(set_entry(stream(station, r), src["amplitude_num"], src["amplitude_den"]),
                                        e3s_sha256=src["sha256"])
    out["short"] = set_entry(short_layout(r), short_num, 65536)
    return out


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="write vectors/e3w/injection_sets.json")
    ap.add_argument("command", choices=["sets"])
    ap.add_argument("--short-amplitude", type=int, required=True, help="the short form's amplitude numerator, of 65,536")
    a = ap.parse_args(argv)
    path = os.path.join(ROOT, "vectors", "e3w", "injection_sets.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(injection_sets(a.short_amplitude), f, indent=1)
        f.write("\n")
    print("wrote %s" % path)
    return 0


def in_e3s(st, index):
    """A stream index of E3W's at E3S's index of the same frame (E3S's stream: 128 training blocks, then held-out)."""
    bf, first_training = st["block"], st["e3s_training"] - st["training"]
    if index < st["E"]:
        return (first_training * bf) + index
    if index >= st["H"]:
        return st["e3s_training"] * bf + (index - st["H"])
    raise E3WRefusal("CASE_SET", "frame %d is in the gap, which E3S's stream does not hold" % index)


def pieces(st, r=None, most=None):
    """The station's pieces: a dict of name to Piece, `learner` and p0 to p3. PIECE_CUT or PIECE_LENGTH."""
    r = rule() if r is None else r
    most = E3CUT.most_frames(PROFILE) if most is None else most
    bf, h = st["block"], st["H"]
    card = r["card"]
    held = [Piece("p%d" % q, h + a * bf, (b - a + 1) * bf) for q, (a, b) in enumerate(card["matched_pieces"])]
    if [[pc.first, pc.frames] for pc in held[1:]] != [[h + a * bf, (b - a + 1) * bf] for a, b in card["pieces"]]:
        raise E3WRefusal("PIECE_CUT", "the learners' pieces are not the matched filter's p1 to p3")
    out = {"learner": Piece("learner", 0, held[0].first + held[0].frames)}
    if out["learner"].frames != card["learner_runs"]["frames"]:
        raise E3WRefusal("PIECE_CUT", "the learner's piece is %d frames, not the rule's %d"
                         % (out["learner"].frames, card["learner_runs"]["frames"]))
    out.update((pc.name, pc) for pc in held)
    starts = {e["first"] for e in st["listing"]}
    at = h
    for pc in held:
        if pc.first != at:
            raise E3WRefusal("PIECE_CUT", "piece %s starts at %d where the held-out pieces have reached %d"
                             % (pc.name, pc.first, at))
        at += pc.frames
    if at != st["L"]:
        raise E3WRefusal("PIECE_CUT", "the held-out pieces end at %d, not at the stream's end %d" % (at, st["L"]))
    for pc in out.values():
        end = pc.first + pc.frames
        if pc.first not in starts or (end != st["L"] and end not in starts):
            raise E3WRefusal("PIECE_CUT", "piece %s, [%d, %d), is not whole recordings" % (pc.name, pc.first, end))
        if pc.frames > most:
            raise E3WRefusal("PIECE_LENGTH", "piece %s holds %d frames; one segment holds %d beside its replay"
                             % (pc.name, pc.frames, most))
    return out


def schedule_of(pc, sched):
    """The truth records whose pulses lie in the piece, each index less its first frame; a pulse its edge splits is
    PIECE_CUT."""
    out, end, length = [], pc.first + pc.frames, len(C.PULSES["e0"])
    for t in sched:
        last = t["index"] + length
        if t["index"] < end and last > pc.first:
            if t["index"] < pc.first or last > end:
                raise E3WRefusal("PIECE_CUT", "the pulse at %d crosses piece %s's edge, [%d, %d)"
                                 % (t["index"], pc.name, pc.first, end))
            out.append(dict(t, index=t["index"] - pc.first))
    return out


def check_joined(st, pcs, sched):
    """The learner's piece and p1 to p3 put back are the stream's records; p0 to p3 put back are its held-out ones."""
    held = [t for t in sched if t["index"] >= st["H"]]
    for names, want in ((("learner", "p1", "p2", "p3"), sched), (("p0", "p1", "p2", "p3"), held)):
        back = [dict(t, index=t["index"] + pcs[n].first) for n in names for t in schedule_of(pcs[n], sched)]
        if back != want:
            raise E3WRefusal("PIECE_SET", "pieces %s put back give %d records, not the stream's %d"
                             % (", ".join(names), len(back), len(want)))


def replay_of(st, pc):
    """The piece's replay list, as host.run_case reads it: {"frames", "recordings": [{"file", "payload_sha256"}]}."""
    rows = [e for e in st["listing"] if e["first"] < pc.first + pc.frames and e["first"] + e["frames"] > pc.first]
    rep = {"frames": pc.frames, "recordings": [{"file": e["file"], "payload_sha256": e["payload_sha256"]} for e in rows]}
    return check_replay(st, pc, rep)


def check_replay(st, pc, rep):
    """A replay list tiles its piece: each file the listing's, the first at the piece's first frame, each the next's
    neighbour, the last ending at the piece's end. PIECE_SET."""
    by_file = {e["file"]: e for e in st["listing"]}
    if rep.get("frames") != pc.frames:
        raise E3WRefusal("PIECE_SET", "piece %s: a replay list of %r frames; the piece is %d" % (pc.name,
                                                                                               rep.get("frames"),
                                                                                               pc.frames))
    if not rep.get("recordings"):
        raise E3WRefusal("PIECE_SET", "piece %s: an empty replay list" % pc.name)
    at = pc.first
    for k, x in enumerate(rep["recordings"]):
        e = by_file.get(x.get("file"))
        if e is None or x.get("payload_sha256") != e["payload_sha256"]:
            raise E3WRefusal("PIECE_SET", "piece %s: recording %d, %r, is not the stream's" % (pc.name, k, x.get("file")))
        if e["first"] != at:
            raise E3WRefusal("PIECE_SET", "piece %s: recording %d, %s, starts at %d where the list has reached %d"
                             % (pc.name, k, e["file"], e["first"], at))
        at += e["frames"]
    if at != pc.first + pc.frames:
        raise E3WRefusal("PIECE_SET", "piece %s: its recordings end at %d, not at %d" % (pc.name, at,
                                                                                         pc.first + pc.frames))
    return rep


def read_places(st, pc):
    """A piece's held-out read places, local: every H + 63 + 64 g inside it, less its first frame."""
    first = max(pc.first, st["H"])
    lo = st["H"] + GRID - 1 + GRID * -(-(first - st["H"]) // GRID)
    return range(lo - pc.first, pc.frames, GRID)


def runs(station, order, r=None):
    """The station's twelve runs, in the card day's order: dicts of name, model, piece, kind (learn or load), order (the
    learner's, for a learn run) and epoch (the loaded set's, for a load run). ORDER_SET for an order not a candidate."""
    r = rule() if r is None else r
    if type(order) is not int or order not in r["order"]["candidates"]:
        raise E3WRefusal("ORDER_SET", "%s: order %r is not one of the rule's candidates %s"
                         % (station, order, r["order"]["candidates"]))
    out = []
    for model, p in (("w", order), ("v", 0)):
        out.append({"name": "%s-%s-learner" % (station, model), "model": model, "piece": "learner", "kind": "learn",
                    "order": p, "epoch": None})
        for q in (1, 2, 3):
            out.append({"name": "%s-%s-p%d" % (station, model, q), "model": model, "piece": "p%d" % q, "kind": "load",
                        "order": None, "epoch": 1})
    for q in (0, 1, 2, 3):
        out.append({"name": "%s-m-p%d" % (station, q), "model": "m", "piece": "p%d" % q, "kind": "load",
                    "order": None, "epoch": 0})
    return out


def recording_bytes(st):
    return HEADER_BYTES + st["block"] * C.PROFILES[PROFILE]["channels"] * ((C.PROFILES[PROFILE]["sample_bits"] + 7) // 8)


def sizes(stations_runs):
    """The card day's sizes over (station's stream, its pieces, its runs) triples: frames, records, what the box keeps
    (a learn run's records, whole), the largest load run's (held, then removed once IDENTICAL), the recordings, and the
    free space /data needs (E2K's rule: the floor + 5/4 of kept, largest removed, traces and recordings)."""
    frames = kept = largest = recordings = count = 0
    for st, pcs, rs in stations_runs:
        for x in rs:
            n = pcs[x["piece"]].frames
            frames += n
            count += 1
            if x["kind"] == "learn":
                kept += n * RECORD_BYTES
            else:
                largest = max(largest, n * RECORD_BYTES)
        recordings += len(st["listing"]) * recording_bytes(st)
    traces = count * TRACE_BYTES
    return {"runs": count, "frames": frames, "records_bytes": frames * RECORD_BYTES, "kept_bytes": kept,
            "largest_removed_bytes": largest, "traces_bytes": traces, "recordings_bytes": recordings,
            "box_needs_bytes": FREE_FLOOR + (kept + largest + traces + recordings) * 5 // 4}


if __name__ == "__main__":
    sys.exit(main())
