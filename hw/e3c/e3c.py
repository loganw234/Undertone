"""Stage E3 on the card, the desktop's side: the cases, the model's expectations, and the judging of the card's records
(round 8, parcel E3C; docs/host/e3c.md).

    python hw/e3c/e3c.py cases   <cases> --data <recordings>             each station's cut, schedules, replay lists and
                                                                         named set (trained here, held to E3's part);
                                                                         the short form; the order files
    python hw/e3c/e3c.py expect  <cases> --data <recordings> --station S --part train|p0|p1|p2|p3
    python hw/e3c/e3c.py expect  <cases> --station S --part join        the premise: the model in pieces against E3's
    python hw/e3c/e3c.py expect  <cases> --data <recordings> --short
    python hw/e3c/e3c.py compare <cases> <runs> --form short|full [--stations S ...] [--data <recordings>]
    python hw/e3c/e3c.py short   <folder>                                  E3's short form through every step, the card
                                                                         the first size's stand-in (not in the gate)

Run from the repository's root. DESKTOP ONLY: this file imports the model, the statistics package, `learn/` and, for
the experiment as stage E3 states it, `tests/test_e3s_experiment.py` (its plans, schedules, injection sets, `replayed`,
`evaluate` and `judge_parts`), as hw/e1c/e1c.py imports E1's. Nothing the box runs imports it. `<recordings>` is the
folder E3S's prep wrote, one recording a block, named as `vectors/e3s/blocks.json` names them; it is read, never written.

THE CASES (`cases`), under <cases>:
  table.json, matched.blob            a noise table (run_case asks for one) and E0's matched filter for e0
  <S>/learned.blob, <S>/station.json  station S's named set, trained here from its last training blocks and held to E3's
                                      committed part (LEARNED_SET), and the station's injection digest and learned keys
  <S>/p<q>/                           piece q: piece.json, schedule.json (its truth records, moved to its first frame),
                                      replay.json (its recordings in order, each with its payload's SHA-256)
  short/b0, short/b10, short/b01      the short form's cases: the short station's first held-out block; its blocks 1
                                      then 0 (s-swapped, the card's control); blocks 0 then 1 (the model's, never run)
  order-short.txt, order-full.txt     every run, in the day's order: name, case, blob, epoch
  recordings.sha256                   each recording a replay list names, its whole file's SHA-256, coreutils' form
  cases.json                          the stations, the forms' figures, the box's need in bytes, the definition's hash
THE EXPECTATIONS (`expect`), under <cases>/expect/: for each run, <run>.json (the SHA-256 of the model's canonical
records whole and of each block, one a recording; their flags; the reads' and the head's SHA-256; the replay's
payloads' SHA-256), <run>.reads and <run>.head (the model's read records and first 64). For each station: <S>-train.json
and .bin (the training stretch through the blank core, its samples, the named set trained again); <S>-p<q>.bin (the
piece's samples); and from `join`, <S>.json and <S>-stat-*.bin: the statistics' reads, THE PREMISE (every model read
the statistics'; E3's own `evaluate` on the model's pieces equal to E3's committed part key for key).
THE JUDGING (`compare`): each run's records by their hashes and its kept records against the model's; each station's
card part, E3's own `evaluate`, unchanged, on the card's learned reads, made only when the card's matched reads are the
statistics' baseline at every read; that part against E3's committed part key for key; E3's own `judge_parts` on the
four card parts, whose output must be docs/studies/e3/run/judge-output.txt byte for byte.

Which authority each line rests on: bit identity (the model); the parts and the judge's output (stage E3's committed
record, and `stats/` inside its judge). The card's counts equal E3's in software exactly when every read is the model's,
so nothing here is new evidence about sensitivity.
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
from model import inject, source, weights  # noqa: E402
from model import records as model_records  # noqa: E402
from model.detector import Core  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from learn import handover, trainer  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_e3s_experiment as E3  # noqa: E402  the experiment as stage E3 states it

from host import library as L  # noqa: E402
from hw.e0c import pieces as P0  # noqa: E402
from hw.e3c import cut as K  # noqa: E402
from hw.e3c.errors import E3CRefusal  # noqa: E402

E1 = E3.E1
PROFILE, TAPS, GRID = E3.PROFILE, E3.TAPS, K.GRID
SETS = (("learned", E3.LEARNED_EPOCH), ("matched", E3.BLANK_EPOCH))
E3_RUN = os.path.join(ROOT, "docs", "studies", "e3", "run")
E3_OUTPUT = os.path.join(E3_RUN, "judge-output.txt")
SHORT_STATION = "SRN"
PIECES = 4
TABLE_SIGMA = (1477, 1)            # the table run_case is handed; a replay run draws no noise from it
FREE_FLOOR = 5 * 10 ** 9           # under it another project's card driver stops (CLAUDE.md, trap 25)
TRACE_BYTES = 15 * 10 ** 6         # a run's trace.json: ESTIMATE, E0C's 14 MB a piece of 6.4 million frames
CORE_READS = E3.CORE_CHECK * E3.READS_PER_TRIAL
LEARNED_KEYS = ("coefficients", "blob_sha256", "learner_counts", "handover_refusal")

if C.PROFILES[PROFILE]["channels"] != 1:
    raise ImportError("stage E3 is one channel of 16 bits (%s); this file keeps a sample a frame" % PROFILE)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write_bytes(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1)
        f.write("\n")


def say(line):
    print(line, flush=True)


# ------------------------------------------------------------------ the stations

def spans_json(spans):
    return dict((role, [list(x) for x in spans[role]]) for role in ("training", "held_out"))


def spans_of(spec):
    return dict((role, [tuple(x) for x in spec["spans"][role]]) for role in ("training", "held_out"))


def stated_station(name):
    """A station as stage E3 states it: its plan, its training and held-out blocks in order (blocks.json), its
    committed injection set, and its blocks' spans in time."""
    p = E3.full_plan(name)
    blocks = read_json(E3.BLOCKS_PATH)
    rows = [{"role": r["role"], "file": r["file"], "payload_sha256": r["payload_sha256"]}
            for r in [s for s in blocks["stations"] if s["station"] == name][0]["blocks_used"]
            if r["role"] in ("training", "held_out")]
    s = E3.committed_set(p)
    return {"station": name, "plan": p, "rows": rows,
            "set": dict((k, s[k]) for k in ("sha256", "records", "amplitude_num", "amplitude_den")),
            "spans": spans_json(E3.utc_spans(name))}


def committed_part(name):
    """E3's committed part of a station (docs/studies/e3/run/e3-<S>.json): the reference a card part is held to."""
    return read_json(os.path.join(E3_RUN, "e3-%s.json" % name))


def schedule_of_spec(spec):
    p = spec["plan"]
    return E3.schedule_for(p, spec["set"]["amplitude_num"], spec["set"]["amplitude_den"])


def check_rows(spec):
    """A station's blocks: its plan's training blocks, then its held-out blocks, each a file and its payload's SHA-256."""
    p, rows = spec["plan"], spec["rows"]
    roles = ["training"] * p["training"] + ["held_out"] * p["held_out"]
    if [r.get("role") for r in rows] != roles or any(not isinstance(r.get("file"), str) or not L._is_digest(
            r.get("payload_sha256")) for r in rows):
        raise E3CRefusal("CASE_SET", "station %s: its blocks are not %d training then %d held-out, each a file and a "
                         "SHA-256" % (spec["station"], p["training"], p["held_out"]))
    return rows


def held_rows(spec):
    return [r for r in check_rows(spec) if r["role"] == "held_out"]


def check_recording_file(data_dir, row, frames):
    """A recording on disk: one recording of `frames` frames whose payload is the row's, RECORDING_SET otherwise.
    Returns its whole file's SHA-256."""
    path = os.path.join(data_dir, row["file"])
    try:
        data = read_bytes(path)
    except OSError as e:
        raise E3CRefusal("RECORDING_SET", "%s: %s" % (row["file"], e))
    try:
        _payload, n, digest = L.check_recording(data, PROFILE)
    except Refusal as e:
        raise E3CRefusal("RECORDING_SET", "%s: %s %s" % (row["file"], e.name, e.detail))
    if n != frames or digest != row["payload_sha256"]:
        raise E3CRefusal("RECORDING_SET", "%s holds %d frames with payload %s; its block is %d frames with %s"
                         % (row["file"], n, digest, frames, row["payload_sha256"]))
    return sha(data)


# ------------------------------------------------------------------ the training, on the desktop

def train_named(spec, data_dir, schedule):
    """The named model, as E3's `measure` makes it: E1's learner on the last named_blocks training blocks, replayed by
    the model and injected with their truth records, handed over at A. Returns (learner, blob or None, refusal)."""
    p = spec["plan"]
    a, bf = p["A"], p["block_frames"]
    first = (p["training"] - p["named_blocks"]) * bf
    rows = check_rows(spec)[p["training"] - p["named_blocks"]:p["training"]]
    local = [dict(r, index=r["index"] - first) for r in schedule if first <= r["index"] < a]
    injected, truth = inject.inject(PROFILE, E3.replayed([os.path.join(data_dir, r["file"]) for r in rows]), local, a - first)
    samples = array("h")
    for frame in injected:
        samples.append(frame[0])
    x = np.frombuffer(samples, dtype=np.int16).reshape(-1, 1)
    labels = [r["index"] for r in truth]
    if x.shape[0] != a - first or any(j + TAPS > a - first for j in labels):
        raise LearnRefusal("TRAINED_ON", "the named set is trained on frames %d to %d and labels reaching past A = %d"
                           % (first, first + x.shape[0] - 1, a))
    learner = trainer.MeanDifference(1, TAPS)
    trainer.train(x, labels, TAPS, learner)
    try:
        return learner, handover.candidate_blob(PROFILE, learner.weights()), None
    except Refusal as e:
        return learner, None, e.name


def learned_info(learner, blob, refusal):
    return {"coefficients": list(handover.coefficients(blob)[0]) if blob is not None else None,
            "blob_sha256": weights.unpack(blob)["sha256"] if blob is not None else None,
            "learner_counts": list(learner.counts), "handover_refusal": refusal}


def check_learned(station, info, reference):
    differ = [k for k in LEARNED_KEYS if reference.get(k, "missing") != info[k]]
    if differ:
        raise E3CRefusal("LEARNED_SET", "station %s: the set trained here is not the set its reference part carries: "
                         "it differs in %s" % (station, ", ".join(differ)))
    return info


# ------------------------------------------------------------------ the cases

def piece_info(spec, case, first, frames, blocks, truth):
    return {"station": spec["station"], "case": case, "first": first, "frames": frames, "blocks": blocks,
            "block": spec["plan"]["block_frames"], "truth": truth, "seed": 0, "profile": PROFILE,
            "spec_sha256": C.SPEC_SHA256}


def write_case(folder, spec, case, first, frames, blocks, schedule):
    """One case folder: piece.json, schedule.json, and replay.json naming the held-out blocks `blocks` in order."""
    held = held_rows(spec)
    d = os.path.join(folder, case)
    write_json(os.path.join(d, "piece.json"), piece_info(spec, case, first, frames, blocks, len(schedule)))
    with open(os.path.join(d, "schedule.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(schedule, f)
    write_json(os.path.join(d, "replay.json"), {"frames": frames, "recordings": [
        {"file": held[b]["file"], "payload_sha256": held[b]["payload_sha256"]} for b in blocks]})


def the_cut(spec):
    p = spec["plan"]
    return K.cut(p, K.stated_bounds(p, PIECES), PROFILE)


def run_name(station, q, which):
    return "%s-p%d-%s" % (station, q, which)


def order_line(r):
    return " ".join(str(r[k]) for k in ("name", "case", "blob", "epoch"))


def read_order(folder, form):
    out = []
    with open(os.path.join(folder, "order-%s.txt" % form), encoding="utf-8") as f:
        for line in f.read().split("\n"):
            if line:
                v = line.split(" ")
                out.append({"name": v[0], "case": v[1], "blob": v[2], "epoch": int(v[3])})
    return out


def full_order(stations):
    order = []
    for s in stations:
        for q in range(PIECES):
            for which, epoch in SETS:
                order.append({"name": run_name(s, q, which), "case": "%s/p%d" % (s, q),
                              "blob": "%s/learned.blob" % s if which == "learned" else "matched.blob", "epoch": epoch})
    return order


def short_order(station):
    return [{"name": "s-matched", "case": "short/b0", "blob": "matched.blob", "epoch": E3.BLANK_EPOCH},
            {"name": "s-learned", "case": "short/b0", "blob": "%s/learned.blob" % station, "epoch": E3.LEARNED_EPOCH},
            {"name": "s-swapped", "case": "short/b10", "blob": "matched.blob", "epoch": E3.BLANK_EPOCH}]


ORDERED = {"name": "s-ordered", "case": "short/b01", "blob": "matched.blob", "epoch": E3.BLANK_EPOCH}


def form_figures(folder, order):
    """A form's figures, in bytes: its runs, frames, records, kept files, and what the box needs free."""
    frames = [read_json(os.path.join(folder, r["case"], "piece.json"))["frames"] for r in order]
    kept = sum((f // GRID + min(K.HEAD, f)) * P0.RECORD_BYTES for f in frames)
    largest = max(frames) * P0.RECORD_BYTES
    return {"runs": len(order), "frames": sum(frames), "records_bytes": sum(frames) * P0.RECORD_BYTES,
            "kept_bytes": kept, "largest_run_bytes": largest,
            "box_needs_bytes": FREE_FLOOR + (largest + TRACE_BYTES + kept) * 5 // 4}


def cases(folder, data_dir, specs=None, references=None, short=SHORT_STATION):
    """Every case of the card day, under `folder`. `specs` are the stations (stage E3's four by default) and
    `references` their reference parts by station (E3's committed parts by default): the last two are for tests on
    a tiny plan. Returns the full form's order."""
    stated = specs is None
    if stated:
        specs = [stated_station(s) for s in E3.RULE["stations"]]
        references = dict((s, committed_part(s)) for s in E3.RULE["stations"])
    if references is None:
        raise E3CRefusal("LEARNED_SET", "stations that are not stage E3's stated four need their reference parts")
    names = [s["station"] for s in specs]
    if len(set(names)) != len(names) or short not in names:
        raise E3CRefusal("CASE_SET", "stations %s, the short form's %r" % (names, short))
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "table.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(list(source.Noise(PROFILE, 0, TABLE_SIGMA[0], TABLE_SIGMA[1], 0).table), f)
    write_bytes(os.path.join(folder, "matched.blob"), E3.matched_blob())
    sums = {}
    for spec in specs:
        p, station = spec["plan"], spec["station"]
        if stated and (p != E3.full_plan(station) or spec != stated_station(station)):
            raise E3CRefusal("CASE_SET", "station %s is not stage E3's as stated" % station)
        rows = check_rows(spec)
        for row in rows:
            sums[row["file"]] = check_recording_file(data_dir, row, p["block_frames"])
        schedule = schedule_of_spec(spec)
        digest = E3.check_injection_set(p, schedule, spec["set"])       # rule 1: before a frame is drawn
        learner, blob, refusal = train_named(spec, data_dir, schedule)
        info = check_learned(station, learned_info(learner, blob, refusal), references[station])
        write_bytes(os.path.join(folder, station, "learned.blob"), blob)
        pcs = the_cut(spec)
        training = [r for r in schedule if r["index"] < p["A"]]
        held = [r for r in schedule if r["index"] >= p["A"]]
        scheds = [K.schedule_of(pc, held) for pc in pcs]
        K.check_joined(training, pcs, scheds, schedule)
        write_json(os.path.join(folder, station, "station.json"),
                   {"station": station, "plan": p, "injection_sha256": digest, "learned": info, "pieces": len(pcs),
                    "stated": stated, "spec_sha256": C.SPEC_SHA256})
        for pc, sched in zip(pcs, scheds):
            write_case(folder, spec, "%s/p%d" % (station, pc.number), pc.first, pc.frames,
                       list(range(pc.block, pc.block + pc.blocks)), sched)
    spec = [s for s in specs if s["station"] == short][0]
    p = spec["plan"]
    held = [r for r in schedule_of_spec(spec) if r["index"] >= p["A"]]
    bf = p["block_frames"]
    one = K.schedule_of(K.Piece(0, p["A"], bf, 0, 1), held)
    two = K.schedule_of(K.Piece(0, p["A"], 2 * bf, 0, 2), held)
    write_case(folder, spec, "short/b0", p["A"], bf, [0], one)
    write_case(folder, spec, "short/b10", p["A"], 2 * bf, [1, 0], two)
    write_case(folder, spec, "short/b01", p["A"], 2 * bf, [0, 1], two)
    order = full_order(names)
    with open(os.path.join(folder, "order-full.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(order_line(r) for r in order) + "\n")
    with open(os.path.join(folder, "order-short.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(order_line(r) for r in short_order(short)) + "\n")
    named = set()
    for r in order + short_order(short):
        named.update(x["file"] for x in read_json(os.path.join(folder, r["case"], "replay.json"))["recordings"])
    with open(os.path.join(folder, "recordings.sha256"), "w", encoding="utf-8", newline="\n") as f:
        f.write("".join("%s  %s\n" % (sums[name], name) for name in sorted(named)))
    write_json(os.path.join(folder, "cases.json"), {
        "stations": specs, "stated": stated, "short_station": short, "pieces": PIECES,
        "spec_sha256": C.SPEC_SHA256, "record_bytes": P0.RECORD_BYTES,
        "forms": {"short": form_figures(folder, short_order(short)), "full": form_figures(folder, order)}})
    return order


def station_spec(folder, station):
    meta = read_json(os.path.join(folder, "cases.json"))
    found = [s for s in meta["stations"] if s["station"] == station]
    if not found:
        raise E3CRefusal("CASE_SET", "no station %r in these cases" % (station,))
    return meta, found[0]


# ------------------------------------------------------------------ the model's side

class Hashed:
    """The SHA-256 of a run's canonical records whole and for each block of `block` records, and the OR of their flags."""

    def __init__(self, block):
        self.block, self.whole, self.blocks, self.buf, self.flags, self.records = block, hashlib.sha256(), [], bytearray(), 0, 0

    def add(self, data, flags):
        self.buf += data
        self.flags |= flags
        self.records += 1
        if self.records % self.block == 0:
            self._flush()

    def _flush(self):
        self.whole.update(self.buf)
        self.blocks.append(sha(bytes(self.buf)))
        self.buf = bytearray()

    def done(self):
        if self.buf:
            self._flush()
        return {"records": self.records, "sha256": self.whole.hexdigest(), "block": self.block, "blocks": self.blocks,
                "flags": self.flags}


def case_frames(folder, data_dir, case):
    """The model's frames of a case, as the card makes them: its recordings replayed by `model.source.Replay` (E3's
    `replayed`) in its replay list's order, and the model's injector with its schedule. Returns (piece.json, the
    replay list, the frames, the list the replay's payload SHA-256 are appended to as each block is replayed)."""
    d = os.path.join(folder, case)
    pc, sched, rep = (read_json(os.path.join(d, n)) for n in ("piece.json", "schedule.json", "replay.json"))
    hashes = []
    frames = E3.replayed([os.path.join(data_dir, r["file"]) for r in rep["recordings"]], hashes)
    injected, _truth = inject.inject(PROFILE, frames, sched, pc["frames"])
    return pc, rep, injected, hashes


def all_runs(folder):
    return dict((r["name"], r) for form in ("short", "full") for r in read_order(folder, form) + ([ORDERED] if form ==
                                                                                                   "short" else []))


def expect_case(folder, data_dir, case, names, keep_records=False):
    """Every run of `names` on one case, its cores stepped on the same frames in one pass. Writes expect/<run>.json,
    <run>.reads and <run>.head (and <run>.records with `keep_records`). Returns (the case's samples, the replay's
    payload SHA-256)."""
    runs = [all_runs(folder)[n] for n in names]
    pc, rep, injected, hashes = case_frames(folder, data_dir, case)
    cores = [Core(read_bytes(os.path.join(folder, r["blob"])), r["epoch"]) for r in runs]
    hashed = [Hashed(pc["block"]) for _r in runs]
    reads, heads, whole = [bytearray() for _r in runs], [bytearray() for _r in runs], [bytearray() for _r in runs]
    samples = array("h")
    for j, frame in enumerate(injected):
        samples.append(frame[0])
        read, head = j % GRID == GRID - 1, j < K.HEAD
        for k, core in enumerate(cores):
            rec = core.step(frame)
            b = model_records.pack("score", rec)
            hashed[k].add(b, rec["flags"])
            if read:
                reads[k] += b
            if head:
                heads[k] += b
            if keep_records:
                whole[k] += b
    want = [r["payload_sha256"] for r in rep["recordings"]]
    if hashes != want:
        raise E3CRefusal("RECORDING_SET", "case %s: the recordings replayed are not its replay list's" % case)
    if len(samples) != pc["frames"]:
        raise E3CRefusal("RUN_LENGTH", "case %s: %d frames made of %d" % (case, len(samples), pc["frames"]))
    for k, r in enumerate(runs):
        e = dict(hashed[k].done(), name=r["name"], case=r["case"], blob=r["blob"], epoch=r["epoch"],
                 frames=pc["frames"], reads_sha256=sha(bytes(reads[k])), head_sha256=sha(bytes(heads[k])),
                 replay_sha256=hashes, spec_sha256=C.SPEC_SHA256)
        write_json(os.path.join(folder, "expect", r["name"] + ".json"), e)
        write_bytes(os.path.join(folder, "expect", r["name"] + ".reads"), bytes(reads[k]))
        write_bytes(os.path.join(folder, "expect", r["name"] + ".head"), bytes(heads[k]))
        if keep_records:
            write_bytes(os.path.join(folder, "expect", r["name"] + ".records"), bytes(whole[k]))
    return samples, hashes


def expect_train(folder, data_dir, station):
    """The station's training stretch as E3's `measure` makes it: every training block replayed, injected and run
    through the blank core; and the named set trained again from it, held to the cases' learned.blob (LEARNED_SET)."""
    _meta, spec = station_spec(folder, station)
    p = spec["plan"]
    a, schedule = p["A"], schedule_of_spec(spec)
    rows = check_rows(spec)[:p["training"]]
    hashes = []
    injected, truth = inject.inject(PROFILE, E3.replayed([os.path.join(data_dir, r["file"]) for r in rows], hashes),
                                    [r for r in schedule if r["index"] < a], a)
    core, h, not_blank, flags = Core(handover.blank_blob(PROFILE, TAPS), E3.BLANK_EPOCH), hashlib.sha256(), 0, 0
    samples = array("h")
    for frame in injected:
        samples.append(frame[0])
        r = core.step(frame)
        h.update(model_records.pack("score", r))
        not_blank += r["score"] != 0
        flags |= r["flags"]
    if hashes != [r["payload_sha256"] for r in rows]:
        raise E3CRefusal("RECORDING_SET", "station %s: the training blocks replayed are not its rows'" % station)
    learner, blob, refusal = learner_from(p, samples, schedule)
    if blob != read_bytes(os.path.join(folder, station, "learned.blob")):
        raise E3CRefusal("LEARNED_SET", "station %s: the set trained again is not the case's learned.blob" % station)
    write_bytes(os.path.join(folder, "expect", "%s-train.bin" % station), samples.tobytes())
    out = dict(learned_info(learner, blob, refusal), station=station, scores_not_zero_while_blank=not_blank,
               flags=flags, blank_records_sha256=h.hexdigest(), training_sha256=hashes,
               samples_sha256=sha(samples.tobytes()), spec_sha256=C.SPEC_SHA256)
    write_json(os.path.join(folder, "expect", "%s-train.json" % station), out)
    return out


def learner_from(p, samples, schedule):
    """E3's named learner from the training stretch's samples, as `measure` makes it at A."""
    a, first = p["A"], (p["training"] - p["named_blocks"]) * p["block_frames"]
    x = (np.frombuffer(samples, dtype=np.int16) if isinstance(samples, (array, bytes)) else np.asarray(samples)).reshape(-1, 1)
    if x.shape[0] != a:
        raise LearnRefusal("TRAINED_ON", "the training is handed %d frames; it reads frames 0 to %d alone, and the "
                           "judged stretch begins at A = %d" % (x.shape[0], a - 1, a))
    learner = trainer.MeanDifference(1, TAPS)
    trainer.train(x[first:], [r["index"] - first for r in schedule if first <= r["index"] < a], TAPS, learner)
    try:
        return learner, handover.candidate_blob(PROFILE, learner.weights()), None
    except Refusal as e:
        return learner, None, e.name


def expect_piece(folder, data_dir, station, q):
    names = [run_name(station, q, which) for which, _e in SETS]
    samples, _hashes = expect_case(folder, data_dir, "%s/p%d" % (station, q), names)
    write_bytes(os.path.join(folder, "expect", "%s-p%d.bin" % (station, q)), samples.tobytes())
    return names


def pieces_of(folder, spec):
    """The station's pieces, read from its case folders and held to the stated cut (PIECE_SET)."""
    station, cut_ = spec["station"], the_cut(spec)
    out = []
    for pc in cut_:
        got = read_json(os.path.join(folder, station, "p%d" % pc.number, "piece.json"))
        if (got["first"], got["frames"], got["blocks"]) != (pc.first, pc.frames, list(range(pc.block, pc.block + pc.blocks))):
            raise E3CRefusal("PIECE_SET", "station %s piece %d is not the stated cut's piece" % (station, pc.number))
        out.append(pc)
    have = sorted(x for x in os.listdir(os.path.join(folder, station)) if x.startswith("p") and
                  os.path.isdir(os.path.join(folder, station, x)))
    if have != ["p%d" % pc.number for pc in cut_]:
        raise E3CRefusal("PIECE_SET", "station %s: pieces %s, the cut's are %s" % (station, have, len(cut_)))
    return out


def injection_of(folder, spec, pcs):
    """The station's truth records as the card was fed them: its training records and each piece's schedule.json
    put back, held to the station's own schedule (PIECE_SET) and then to its committed set (E3's rule 1)."""
    p, schedule = spec["plan"], schedule_of_spec(spec)
    scheds = [read_json(os.path.join(folder, spec["station"], "p%d" % pc.number, "schedule.json")) for pc in pcs]
    joined = K.check_joined([r for r in schedule if r["index"] < p["A"]], pcs, scheds, schedule)
    return E3.check_injection_set(p, joined, spec["set"]), schedule


def samples_of(folder, station, pcs):
    train = np.frombuffer(read_bytes(os.path.join(folder, "expect", "%s-train.bin" % station)), dtype=np.int16)
    held = np.frombuffer(b"".join(read_bytes(os.path.join(folder, "expect", "%s-p%d.bin" % (station, pc.number)))
                                  for pc in pcs), dtype=np.int16)
    return train, held


def reads_of(path_of, pcs, which, station):
    out = []
    for pc in pcs:
        out += K.kept_reads(read_bytes(path_of(run_name(station, pc.number, which))), pc)
    return out


def first_new(head, pc, epoch=E3.BLANK_EPOCH):
    """The stream index of the first record of a head not of `epoch`, or None."""
    return next((pc.first + r["index"] for r in head if r["epoch"] != epoch), None)


def make_got(p, reads, held, train, blob, learner, refusal, flags, first_new_index, not_blank, digest, blocks):
    """What E3's `evaluate` takes as a part's run, assembled from the pieces."""
    return {"reads": reads, "held": held, "train": train, "blob": blob, "refusal": refusal, "learner": learner,
            "flags": flags, "first_new_epoch_index": first_new_index, "scores_not_zero_while_blank": not_blank,
            "injection_sha256": digest, "blocks_sha256": blocks, "truth": None}


def differing(part, reference):
    """The keys in which a part is not the reference part, every key of either."""
    return sorted(k for k in set(part) | set(reference) if part.get(k, "missing") != reference.get(k, "missing"))


def expect_join(folder, station, reference=None):
    """The premise at full scale: every model read the statistics' read of the same samples, and E3's own `evaluate`
    on the model's pieces' learned reads, against the reference part key for key. Writes expect/<S>.json and the
    statistics' reads; refuses PIECE_READS (after writing) when a model read is not the statistics'."""
    meta, spec = station_spec(folder, station)
    p = spec["plan"]
    pcs = pieces_of(folder, spec)
    train_info = read_json(os.path.join(folder, "expect", "%s-train.json" % station))
    digest, schedule = injection_of(folder, spec, pcs)
    train, held = samples_of(folder, station, pcs)
    blob = read_bytes(os.path.join(folder, station, "learned.blob"))
    learner, again, refusal = learner_from(p, train, schedule)
    if again != blob:
        raise E3CRefusal("LEARNED_SET", "station %s: the set trained from the kept samples is not learned.blob" % station)
    path_of = lambda name: os.path.join(folder, "expect", name + ".reads")  # noqa: E731
    learned, matched = reads_of(path_of, pcs, "learned", station), reads_of(path_of, pcs, "matched", station)
    stat_l = E1.stat_scores_at_reads(held, list(handover.coefficients(blob)[0]))
    stat_m = E1.stat_scores_at_reads(held, E3.matched_coefficients())
    write_bytes(os.path.join(folder, "expect", "%s-stat-learned.bin" % station), stat_l.astype("<i8").tobytes())
    write_bytes(os.path.join(folder, "expect", "%s-stat-matched.bin" % station), stat_m.astype("<i8").tobytes())
    premise = {"matched_reads_are_statistics": matched == E1.records_from(p, stat_m, E3.BLANK_EPOCH),
               "learned_scores_are_statistics": [r["score"] for r in learned] == [int(v) for v in stat_l.tolist()]}
    exp = dict((r["name"], read_json(os.path.join(folder, "expect", r["name"] + ".json")))
               for r in full_order([station]))
    flags = train_info["flags"]
    for pc in pcs:
        flags |= exp[run_name(station, pc.number, "learned")]["flags"]
    head = K.kept_head(read_bytes(os.path.join(folder, "expect", run_name(station, 0, "learned") + ".head")), pcs[0])
    blocks = train_info["training_sha256"] + [h for pc in pcs for h in exp[run_name(station, pc.number, "learned")]
                                              ["replay_sha256"]]
    got = make_got(p, learned, held, train, blob, learner, refusal, flags, first_new(head, pcs[0]),
                   train_info["scores_not_zero_while_blank"], digest, blocks)
    part = json.loads(json.dumps(E3.evaluate(p, got, schedule, spans=spans_of(spec))))
    if reference is None and meta["stated"]:
        reference = committed_part(station)
    against = differing(part, reference) if reference is not None else None
    premise.update(against_reference=against, equal=against == [] and premise["matched_reads_are_statistics"] and
                   premise["learned_scores_are_statistics"])
    out = {"station": station, "premise": premise, "model_part": part,
           "stats": {"learned_sha256": sha(stat_l.astype("<i8").tobytes()),
                     "matched_sha256": sha(stat_m.astype("<i8").tobytes())},
           "desktop": dict((k, train_info[k]) for k in ("scores_not_zero_while_blank", "flags", "training_sha256",
                                                         "samples_sha256", "blank_records_sha256") + LEARNED_KEYS),
           "spec_sha256": C.SPEC_SHA256}
    write_json(os.path.join(folder, "expect", "%s.json" % station), out)
    if not (premise["matched_reads_are_statistics"] and premise["learned_scores_are_statistics"]):
        raise E3CRefusal("PIECE_READS", "station %s: a model read is not the statistics' read of the same samples "
                         "(matched %s, learned %s)" % (station, premise["matched_reads_are_statistics"],
                                                       premise["learned_scores_are_statistics"]))
    return out


def expect_short(folder, data_dir):
    """The short form's runs, and the model's run of the short station's first two held-out blocks in order (never run
    on the card): where s-swapped's model run first differs from it, the record, field and both values."""
    expect_case(folder, data_dir, "short/b0", ["s-matched", "s-learned"], keep_records=True)
    expect_case(folder, data_dir, "short/b10", ["s-swapped"], keep_records=True)
    expect_case(folder, data_dir, "short/b01", ["s-ordered"], keep_records=True)
    swapped, ordered = (read_bytes(os.path.join(folder, "expect", n + ".records")) for n in ("s-swapped", "s-ordered"))
    predicted = None
    for r in range(len(swapped) // P0.RECORD_BYTES):
        a = swapped[r * P0.RECORD_BYTES:(r + 1) * P0.RECORD_BYTES]
        b = ordered[r * P0.RECORD_BYTES:(r + 1) * P0.RECORD_BYTES]
        if a != b:
            x, y = P0.RECORD.unpack(a), P0.RECORD.unpack(b)
            field = next(f for f, u, v in zip(P0.SCORE_FIELDS, x, y) if u != v)
            i = P0.SCORE_FIELDS.index(field)
            predicted = {"record": r, "field": field, "swapped": x[i], "ordered": y[i]}
            break
    e = read_json(os.path.join(folder, "expect", "s-swapped.json"))
    write_json(os.path.join(folder, "expect", "s-swapped.json"), dict(e, predicted=predicted, against="s-ordered"))
    return predicted


# ------------------------------------------------------------------ the card's side

def run_end(report):
    """How a run ended, from host.run_case's report.json: "pass", "refused <name>", "failed" or "deadline"."""
    if "refused" in report:
        return "refused %s" % report["refused"]["name"]
    if "records_refused" in report:
        return "refused %s" % report["records_refused"]["name"]
    for k in ("failed", "close_failed", "deadline"):
        if k in report:
            return "deadline" if k == "deadline" else "failed"
    return "pass"


def remake(folder, data_dir, r):
    """A function (first, count) -> the model's canonical bytes of those records of run `r`, made again."""
    def make(first, count):
        _pc, _rep, injected, _h = case_frames(folder, data_dir, r["case"])
        core, out = Core(read_bytes(os.path.join(folder, r["blob"])), r["epoch"]), bytearray()
        for j, frame in enumerate(injected):
            rec = core.step(frame)
            if j >= first + count:
                break
            if j >= first:
                out += model_records.pack("score", rec)
        return bytes(out)
    return make


def check_run(folder, runs, r, data_dir=None):
    """One run of the card day, against the model's expectation: its report, its log's last line, its records by their
    hashes (or, when records.bin came back, by `compare_blocks`), its kept reads and head against the model's, field
    for field, and its replay read back. Returns a report dict; `ok` is its verdict."""
    exp = read_json(os.path.join(folder, "expect", r["name"] + ".json"))
    rep = read_json(os.path.join(folder, r["case"], "replay.json"))
    out_dir = os.path.join(runs, r["name"])
    got = {"name": r["name"], "ok": False, "why": [], "identity": None, "first": None, "end": None}
    why = got["why"]
    try:
        report = read_json(os.path.join(out_dir, "report.json"))
    except (OSError, ValueError):
        why.append("NOT RUN or its files unreadable: no report.json")
        return got
    got["end"] = run_end(report)
    if got["end"] != "pass":
        why.append("the run ended %s" % got["end"])
    if report.get("records") != exp["frames"] or (report.get("run") or {}).get("records") != exp["frames"]:
        why.append("report.json says %r records of %d" % (report.get("records"), exp["frames"]))
    log = os.path.join(runs, r["name"] + ".log")
    last = None
    if os.path.exists(log):
        with open(log, encoding="utf-8", errors="replace") as f:
            lines = [x for x in f.read().split("\n") if x.strip()]
        last = lines[-1] if lines else None
    if last is None or not last.startswith("PASS host.run_case"):
        why.append("its log does not end with run_case's PASS line: %r" % (last,))
    back = report.get("replay") or {}
    want = [x["payload_sha256"] for x in rep["recordings"]]
    got["read_back_sha256"] = back.get("read_back_sha256")
    if back.get("read_back_sha256") != want or want != exp["replay_sha256"]:
        why.append("its replay read back is not blocks.json's for every recording")
    if back.get("guard_intact") is not True:
        why.append("its replay's guard is not intact")
    records = os.path.join(out_dir, "records.bin")
    if os.path.exists(records):
        data = read_bytes(records)
        got["identity"] = P0.compare_blocks(data, exp, remake(folder, data_dir, r) if data_dir else None)
        got["flags"] = P0.flags_seen(data)
        if not got["identity"]["identical"]:
            why.append("DIFFERENT: %s" % json.dumps(got["identity"]["first"]))
    else:
        try:
            h = read_json(os.path.join(out_dir, "hashes.json"))
        except (OSError, ValueError):
            h = {}
        got["flags"] = h.get("flags")
        same = (h.get("records") == exp["records"] and h.get("sha256") == exp["sha256"] and
                h.get("sha256_coreutils") == exp["sha256"] and h.get("blocks") == exp["blocks"])
        got["identity"] = {"identical": same, "records": h.get("records"), "by": "the box's hashes"}
        if not same:
            differ = [b for b, (x, y) in enumerate(zip(h.get("blocks") or [], exp["blocks"])) if x != y]
            why.append("DIFFERENT by the box's hashes%s" % (": block %d (records %d to %d)" % (
                differ[0], differ[0] * exp["block"], (differ[0] + 1) * exp["block"] - 1) if differ else ""))
    if got["flags"] != exp["flags"]:
        why.append("flags %r seen where the model's are %r" % (got["flags"], exp["flags"]))
    pc = K.Piece(0, 0, exp["frames"], 0, 0)
    for kind, name, reader in (("reads", "reads", K.kept_reads), ("first 64 records", "head", K.kept_head)):
        try:
            mine = reader(read_bytes(os.path.join(out_dir, name + ".bin")), pc)
            model = reader(read_bytes(os.path.join(folder, "expect", r["name"] + "." + name)), pc)
        except OSError as e:
            why.append("its %s could not be read: %s" % (kind, e))
            continue
        except E3CRefusal as e:
            why.append("its %s refused, %s: %s" % (kind, e.name, e.detail))
            continue
        bad = next((i for i, (x, y) in enumerate(zip(mine, model)) if x != y), None)
        if bad is not None:
            field = next(f for f in P0.SCORE_FIELDS if mine[bad][f] != model[bad][f])
            got["first"] = {"kind": kind, "record": mine[bad]["index"], "field": field, "card": mine[bad][field],
                            "model": model[bad][field]}
            why.append("its %s differ from the model's first at record %d, %s %r where the model has %r"
                       % (kind, mine[bad]["index"], field, mine[bad][field], model[bad][field]))
        elif len(mine) != len(model):
            why.append("%d of its %s where the model has %d" % (len(mine), kind, len(model)))
    got["ok"] = not why
    return got


def run_line(got):
    if got["ok"]:
        return "== E3C RUN %s: IDENTICAL, %s records, every kept record the model's, its replay read back blocks.json's" % (
            got["name"], got["identity"]["records"])
    return "== E3C RUN %s: NOT AS IT MUST BE: %s" % (got["name"], "; ".join(got["why"]))


def card_part(folder, runs, spec):
    """Station S's card part: E3's own `evaluate`, unchanged, on the card's learned reads, made only when the card's
    matched reads are the statistics' baseline records at every read. Returns (part or None, what was found)."""
    p, station = spec["plan"], spec["station"]
    pcs = pieces_of(folder, spec)
    found = {"made": False, "why": None}
    path_of = lambda name: os.path.join(runs, name, "reads.bin")  # noqa: E731
    try:
        learned, matched = reads_of(path_of, pcs, "learned", station), reads_of(path_of, pcs, "matched", station)
        head = K.kept_head(read_bytes(os.path.join(runs, run_name(station, 0, "learned"), "head.bin")), pcs[0])
        hashes = [read_json(os.path.join(runs, run_name(station, pc.number, "learned"), "hashes.json")) for pc in pcs]
        backs = [read_json(os.path.join(runs, run_name(station, pc.number, "learned"), "report.json"))["replay"]
                 ["read_back_sha256"] for pc in pcs]
    except (OSError, ValueError, KeyError, TypeError) as e:
        found["why"] = "not every run's kept records could be read: %s: %s" % (type(e).__name__, e)
        return None, found
    except E3CRefusal as e:
        found["why"] = "a run's kept records refused, %s: %s" % (e.name, e.detail)
        return None, found
    stat_m = np.frombuffer(read_bytes(os.path.join(folder, "expect", "%s-stat-matched.bin" % station)), dtype="<i8")
    base = E1.records_from(p, stat_m, E3.BLANK_EPOCH)
    if matched != base:
        bad = next((i for i, (x, y) in enumerate(zip(matched, base)) if x != y), min(len(matched), len(base)))
        found["why"] = "the card's baseline reads are not the statistics': first at read %d (%s against %s)" % (
            bad, matched[bad] if bad < len(matched) else None, base[bad] if bad < len(base) else None)
        return None, found
    train_info = read_json(os.path.join(folder, "expect", "%s-train.json" % station))
    digest, schedule = injection_of(folder, spec, pcs)
    train, held = samples_of(folder, station, pcs)
    blob = read_bytes(os.path.join(folder, station, "learned.blob"))
    learner, _again, refusal = learner_from(p, train, schedule)
    if any(type(h.get("flags")) is not int for h in hashes):
        found["why"] = "a learned run's hashes.json holds no flags"
        return None, found
    flags = train_info["flags"]
    for h in hashes:
        flags |= h["flags"]
    core_ok = [r["score"] for r in matched[:CORE_READS]] == [int(v) for v in stat_m[:CORE_READS].tolist()] and \
        len(matched) >= CORE_READS
    blocks = train_info["training_sha256"] + [h for back in backs for h in (back or [])]
    got = make_got(p, learned, held, train, blob, learner, refusal, flags, first_new(head, pcs[0]),
                   train_info["scores_not_zero_while_blank"], digest, blocks)
    try:
        part = E3.evaluate(p, got, schedule, extra={"core_equals_baseline_on_first_trials": bool(core_ok)},
                           spans=spans_of(spec))
    except Exception as e:          # a refusal of E3's rules on the card's reads (THRESHOLD_MIXED, say), by its name
        found["why"] = "E3's evaluate refused the card's reads: %s: %s" % (getattr(e, "name", type(e).__name__), e)
        return None, found
    found.update(made=True, core_equals_baseline=bool(core_ok))
    return json.loads(json.dumps(part)), found


def judge_output(parts, folder):
    """What stage E3's own judge prints for these parts, written as files under `folder`, and what it returns."""
    paths = []
    for part in parts:
        path = os.path.join(folder, "e3-%s.json" % part["station"])
        write_json(path, part)
        paths.append(path)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = E3.judge_parts(paths)
    return buf.getvalue(), code


def against_output(printed, committed):
    """None when the two outputs are equal byte for byte, else the first line in which they differ."""
    if printed.encode("utf-8") == committed:
        return None
    mine, theirs = printed.split("\n"), committed.decode("utf-8").split("\n")
    for i, (x, y) in enumerate(zip(mine, theirs)):
        if x != y:
            return {"line": i + 1, "card": x, "e3": y}
    return {"line": min(len(mine), len(theirs)) + 1, "card": None, "e3": None}


def stale(record):
    """The name a committed card-day record is skipped by once the definition moves, or None."""
    return None if record.get("spec_sha256") == C.SPEC_SHA256 else "E3C-CARD-STALE"


def compare_short(folder, runs, data_dir=None, out=print):
    """The short form: its three runs, each whole on the desktop, and the card's control, s-swapped."""
    ok, record = True, {"runs": {}, "form": "short", "spec_sha256": C.SPEC_SHA256}
    out("E3 on the card, the short form: profile %s" % PROFILE)
    for r in read_order(folder, "short"):
        got = check_run(folder, runs, r, data_dir)
        record["runs"][r["name"]] = got
        out(run_line(got))
        ok = ok and got["ok"]
    exp = read_json(os.path.join(folder, "expect", "s-swapped.json"))
    pred = exp.get("predicted")
    path = os.path.join(runs, "s-swapped", "records.bin")
    seen, first = False, None
    if pred is not None and os.path.exists(path):
        ordered = read_bytes(os.path.join(folder, "expect", "s-ordered.records"))
        other = P0.compare_blocks(read_bytes(path), read_json(os.path.join(folder, "expect", "s-ordered.json")),
                                  lambda lo, n: ordered[lo * P0.RECORD_BYTES:(lo + n) * P0.RECORD_BYTES])
        first = other["first"] or {}
        seen = (not other["identical"] and first.get("record") == pred["record"] and first.get("field") == pred["field"]
                and first.get("card") == pred["swapped"] and first.get("model") == pred["ordered"]
                and record["runs"]["s-swapped"]["ok"])
    record["control"] = {"predicted": pred, "first": first, "seen": seen}
    out("== E3C CONTROL s-swapped: %s; predicted %s, the card against the ordered model run: %s" % (
        "SEEN" if seen else "NOT SEEN", json.dumps(pred), json.dumps(first)))
    ok = ok and seen
    out("== E3 CARD VERDICT short: %s" % ("PASS" if ok else "FAIL"))
    record["verdict"] = "PASS" if ok else "FAIL"
    write_json(os.path.join(runs, "card-e3-short.json"), record)
    return (0 if ok else 1), record


def compare(folder, runs, form="full", stations=None, references=None, committed_output=None, data_dir=None, out=print):
    """The card day's records judged. Returns (exit code, the record). `stations` limits it to some (a day cut short);
    `references` and `committed_output` are for tests on a tiny plan."""
    if form == "short":
        return compare_short(folder, runs, data_dir, out)
    meta = read_json(os.path.join(folder, "cases.json"))
    stated = meta["stated"]
    names = [s["station"] for s in meta["stations"]]
    keep = names if stations is None else [s for s in names if s in stations]
    if stated:
        references = dict((s, committed_part(s)) for s in names) if references is None else references
        committed_output = read_bytes(E3_OUTPUT) if committed_output is None else committed_output
    ok = True
    record = {"form": "full", "runs": {}, "parts": {}, "checks": {}, "spec_sha256": C.SPEC_SHA256}
    out("E3 on the card: profile %s; stations %s" % (PROFILE, ", ".join(keep)))
    out("  bit identity, run by run (the model's authority), and each station's part from the card's own reads:")
    order = dict((r["name"], r) for r in read_order(folder, "full"))
    parts = []
    for station in keep:
        spec = [s for s in meta["stations"] if s["station"] == station][0]
        try:
            premise = read_json(os.path.join(folder, "expect", "%s.json" % station))["premise"]
        except (OSError, ValueError, KeyError):
            premise = {"equal": False, "why": "not made"}
        good = premise.get("equal") is True
        ok = ok and good
        out("== E3C PREMISE %s: %s" % (station, "EQUAL: every model read the statistics', the model in pieces E3's part "
                                       "key for key" if good else "NOT EQUAL or not made: %s" % json.dumps(premise)))
        for r in full_order([station]):
            got = check_run(folder, runs, order[r["name"]], data_dir)
            record["runs"][r["name"]] = got
            out(run_line(got))
            ok = ok and got["ok"]
        try:
            part, found = card_part(folder, runs, spec)
        except (E3CRefusal, LearnRefusal) as e:      # the cases themselves: PIECE_SET, INJECTION_SET, ...
            part, found = None, {"made": False, "why": "the cases refused, %s: %s" % (e.name, e)}
        record["checks"][station] = found
        if part is None:
            ok = False
            out("  %s: NOT MADE: %s" % (station, found["why"]))
            continue
        parts.append(part)
        record["parts"][station] = part
        ref = (references or {}).get(station)
        differ = differing(part, ref) if ref is not None else None
        ok = ok and differ == []
        whose = "E3's committed part" if stated else "its reference part"
        out("  %s: %s; the card's baseline reads the statistics' at every read; the card's core equal to the baseline "
            "on the first %d trials: %s" % (station, "no reference given" if ref is None else (
                "EQUAL to %s, key for key" % whose if not differ else "DIFFERS from %s in %s" % (whose, ", ".join(differ))),
                E3.CORE_CHECK, found["core_equals_baseline"]))
    if stated and len(parts) == len(E3.RULE["stations"]):
        printed, code = judge_output(parts, os.path.join(runs, "judge"))
        diff = against_output(printed, committed_output)
        ok = ok and diff is None and code == 0
        record["judge"] = {"code": code, "equal": diff is None, "first_difference": diff}
        out("  E3's own judge on the four card parts: its output %s; it returned %d" % (
            "EQUAL to docs/studies/e3/run/judge-output.txt, byte for byte" if diff is None else
            "DIFFERS from docs/studies/e3/run/judge-output.txt from line %d: %r against %r" % (
                diff["line"], diff["card"], diff["e3"]), code))
        out("  " + printed.rstrip("\n").split("\n")[-1])
    elif stated:
        ok = False
        record["judge"] = None
        out("  E3's own judge: NOT RUN: it judges the four stations together, and %d parts were made" % len(parts))
    else:
        record["judge"] = None
        out("  E3's own judge: not asked (not the stated run)")
    out("== E3 CARD VERDICT full: %s" % (("PASS, every record of every run the model's, every part E3's key for key, "
                                          "E3's judge's output byte for byte" if stated else
                                          "PASS, every record of every run the model's, every part its reference's key "
                                          "for key; the judge not asked (not the stated run)") if ok else "FAIL"))
    record["verdict"] = "PASS" if ok else "FAIL"
    write_json(os.path.join(runs, "card-e3.json"), record)
    return (0 if ok else 1), record


def short_spec():
    """Stage E3's short form (tests/test_e3s_experiment.py, `SHORT`) as a station: the model's white noise written into
    block recordings by E3S's own `short_stream`, its committed blocks and injection set. Returns (spec, its folder)."""
    s = E3.short_stream()
    p = E3.SHORT
    rows = [{"role": "training" if i < p["training"] else "held_out", "file": os.path.basename(path),
             "payload_sha256": h} for i, (path, h) in enumerate(zip(s["paths"], E3.committed_blocks("short")))]
    sets = E3.committed_sets()["short"]
    return ({"station": "short", "plan": p, "rows": rows, "spans": spans_json(s["spans"]),
             "set": dict((k, sets[k]) for k in ("sha256", "records", "amplitude_num", "amplitude_den"))},
            os.path.dirname(s["paths"][0]))


def short_end_to_end(base, out=say):
    """Stage E3's short form through every step of the card day, the card the first size's stand-in
    (hw/e3c/standin.py): its cases, its expectations, its 3 short and 8 full runs through run_piece, host.run_case's
    replay and keep, as box_e3.sh makes them, and compare, against E3S's own short part. Its exit code is compare's
    for both forms. A few minutes on the desktop; not in the gate. The cut in pieces at the short form's size, where the
    statistics' floor of 100 crossings is met, and the card's side end to end."""
    from hw.e3c import standin
    _got, part = E3.short()
    reference = json.loads(json.dumps(part))
    spec, data = short_spec()
    folder, runs = os.path.join(base, "cases"), os.path.join(base, "runs")
    cases(folder, data, [spec], {"short": reference}, short="short")
    expect_train(folder, data, "short")
    for q in range(PIECES):
        expect_piece(folder, data, "short", q)
    s = expect_join(folder, "short", reference)
    expect_short(folder, data)
    out("the short form in pieces, the model's own run: premise %s" % json.dumps(s["premise"]))
    codes = []
    for form in ("short", "full"):
        for r in read_order(folder, form):
            codes.append(standin.box_run(folder, data, runs, r, form, TABLE_SIGMA))
    out("the stand-in's runs: %d, run_case's and keep's exit codes %s" % (len(codes), sorted(set(codes))))
    short_code, _r = compare(folder, runs, "short", out=out)
    full_code, _r = compare(folder, runs, "full", references={"short": reference}, out=out)
    return 0 if short_code == full_code == 0 and s["premise"]["equal"] and set(codes) == {(0, 0)} else 1


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=("cases", "expect", "compare", "short"))
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--data")
    ap.add_argument("--station")
    ap.add_argument("--part", choices=("train", "p0", "p1", "p2", "p3", "join"))
    ap.add_argument("--short", action="store_true")
    ap.add_argument("--form", choices=("short", "full"), default="full")
    ap.add_argument("--stations", nargs="+")
    a = ap.parse_args(argv)
    if a.what == "short":
        return short_end_to_end(a.paths[0])
    if a.what == "cases":
        if not a.data:
            ap.error("cases reads the recordings: --data <recordings>")
        order = cases(a.paths[0], a.data)
        say("cases: %d runs of the full form and 3 of the short under %s" % (len(order), a.paths[0]))
        return 0
    if a.what == "expect":
        if a.short:
            say("expect short: s-swapped first differs from the ordered run at %s" % json.dumps(expect_short(a.paths[0], a.data)))
        elif a.part == "join":
            s = expect_join(a.paths[0], a.station)
            say("expect %s join: premise %s" % (a.station, json.dumps(s["premise"])))
        elif a.part == "train":
            s = expect_train(a.paths[0], a.data, a.station)
            say("expect %s train: %d scores not 0 while blank, flags %d, the named set again %s" % (
                a.station, s["scores_not_zero_while_blank"], s["flags"], s["blob_sha256"]))
        elif a.part:
            say("expect %s: %s" % (a.part, ", ".join(expect_piece(a.paths[0], a.data, a.station, int(a.part[1:])))))
        else:
            ap.error("expect needs --short, or --station and --part")
        return 0
    code, _record = compare(a.paths[0], a.paths[1], a.form, a.stations, data_dir=a.data)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
