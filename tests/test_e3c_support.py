"""E3C: the tiny day the tests run the card's side at, made from stage E3's own plan, and the statistics' floor it needs.

A TINY STATION is `test_e3s_experiment.make_plan("tiny-<S>", S, 1024, 4, 64, 2, (4,), seed, seed + 20, 40)`: stage E3's
layout (trials of 128 in training with e0 at 64, trials of 256 held out with e0 at 192, reads at A + 63 + 64 g) on
blocks of 1,024 frames, 4 training blocks (A = 4,096), 64 held-out blocks (four pieces of 16, 16,384 frames each), the
named model the last 2 training blocks (16 truth records), the curve the learner of all 4, 40 resamples. Its blocks
are the model's noise (sigma 1477) written as recordings by `model.source.recording`; e0 at amplitude 1. Its reference
part is E3's own `measure` and `evaluate` of its continuous stream (`reference`).

WHY 64 HELD-OUT BLOCKS: E3's core check runs the core over the first 256 held-out trials, 65,536 frames, and is False
for a stretch shorter than that; 64 blocks of 1,024 are exactly 256 trials, so the check is met and can fail. And E3's
evaluation resamples whole blocks and carries each threshold between halves of them, and `stats.empirical` refuses
fewer than 20 blocks to resample (MIN_BLOCKS): 64 gives each half 32. Its 768 signal-free reads give a threshold 7
crossings, so the statistics' floor of 100 (stats.recovery's MIN_CROSSINGS, which stats.empirical and stats.tolerance
import by value) is lowered to 1 inside `floor`, as E1C's and E2C's tests do. The stated stations are judged at the
floor of 100.

THE CARD of these tests (`card_run`) is the model's run of a case written as host.run_case writes a run's folder
(records.bin, report.json with the replay's read back, a log ending with run_case's PASS line), coreutils' hash stood in
by hashlib, then `hw/e3c/keep.py` as the box runs it, and records.bin removed after IDENTICAL in the full form, as the
box removes it. It stands in for the card, the library and the box together: what it does not model is
docs/host/e3c.md's limits. `day()` makes the whole tiny day once a session: cases, expectations, 3 short runs and 8
full runs.
"""
import atexit
import contextlib
import hashlib
import json
import os
import shutil
import tempfile

from model import records as model_records
from model import source
from model.detector import Core
from stats import empirical, recovery, tolerance

import test_e3s_experiment as E3

from hw.e3c import e3c
from hw.e3c import keep as KEEP

E1 = E3.E1
PROFILE = E3.PROFILE
BF, TRAINING, HELD, NAMED = 1024, 4, 64, 2
SIGMA = (1477, 1)
AMPLITUDE = (65536, 65536)
STATION, SEED = "TA", 2026120230
SAMPLE_US = 10000


def plan(station=STATION, seed=SEED):
    return E3.make_plan("tiny-" + station, station, BF, TRAINING, HELD, NAMED, (TRAINING,), seed, seed + 20, 40)


@contextlib.contextmanager
def floor():
    """The statistics' floor of crossings lowered to 1, in every module that holds it, and put back."""
    kept = [(m, m.MIN_CROSSINGS) for m in (recovery, empirical, tolerance)]
    try:
        for m, _v in kept:
            m.MIN_CROSSINGS = 1
        yield
    finally:
        for m, v in kept:
            m.MIN_CROSSINGS = v


def make_station(data, station=STATION, seed=SEED):
    """A tiny station: its recordings written under `data`, and its spec as hw/e3c/e3c.py takes a station."""
    p = plan(station, seed)
    count = TRAINING + HELD
    frames = list(source.Noise(PROFILE, seed, SIGMA[0], SIGMA[1], count * BF))
    os.makedirs(os.path.join(data, station), exist_ok=True)
    rows, spans = [], {"training": [], "held_out": []}
    for b in range(count):
        role, i = ("training", b) if b < TRAINING else ("held_out", b - TRAINING)
        name = "%s/%s-%03d.und" % (station, role, i)
        data_bytes = source.recording(PROFILE, frames[b * BF:(b + 1) * BF])
        with open(os.path.join(data, name), "wb") as f:
            f.write(data_bytes)
        digest = hashlib.sha256(data_bytes[source.HEADER_BYTES:]).hexdigest()
        rows.append({"role": role, "file": name, "payload_sha256": digest})
        spans[role].append([b * BF * SAMPLE_US, (b + 1) * BF * SAMPLE_US, digest])
    schedule = E3.schedule_for(p, *AMPLITUDE)
    sha, n = E1.independent_digest(schedule)
    return {"station": station, "plan": p, "rows": rows, "spans": spans,
            "set": {"sha256": sha, "records": n, "amplitude_num": AMPLITUDE[0], "amplitude_den": AMPLITUDE[1]}}


def reference(data, spec):
    """E3's own `measure` and `evaluate` of the station's continuous stream: the part its card part must be."""
    p = spec["plan"]
    schedule = e3c.schedule_of_spec(spec)
    with floor():
        got = E3.measure(p, [os.path.join(data, r["file"]) for r in spec["rows"]], schedule, committed=spec["set"])
        part = E3.evaluate(p, got, schedule, spans=e3c.spans_of(spec))
    return json.loads(json.dumps(part))


def model_records_of(folder, data, r):
    """The model's canonical records of one run of the order files."""
    _pc, _rep, injected, hashes = e3c.case_frames(folder, data, r["case"])
    with open(os.path.join(folder, r["blob"]), "rb") as f:
        core = Core(f.read(), r["epoch"])
    out = bytearray()
    for frame in injected:
        out += model_records.pack("score", core.step(frame))
    return bytes(out), hashes


def card_run(folder, data, runs, r, form, change=None, report_change=None, log_line=None):
    """One run as the box leaves it: the model's run written as host.run_case writes a run's folder, coreutils' hash
    stood in by hashlib, then keep.py; records.bin removed after IDENTICAL in the full form. `change(bytes) -> bytes`
    plants a fault in the records, `report_change(dict)` in report.json, `log_line` replaces the PASS line. Returns
    keep's exit code."""
    out = os.path.join(runs, r["name"])
    os.makedirs(out, exist_ok=True)
    data_bytes, hashes = model_records_of(folder, data, r)
    if change is not None:
        data_bytes = change(data_bytes)
    n = len(data_bytes) // KEEP.RECORD_BYTES
    with open(os.path.join(out, "records.bin"), "wb") as f:
        f.write(data_bytes)
    report = {"identity": {}, "run": {"frames": n, "records": n}, "records": n,
              "replay": {"recordings": len(hashes), "frames": n, "read_back_sha256": hashes, "guard_intact": True}}
    if report_change is not None:
        report_change(report)
    with open(os.path.join(out, "report.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f)
    log = os.path.join(runs, r["name"] + ".log")
    with open(log, "w", encoding="utf-8", newline="\n") as f:
        f.write((log_line if log_line is not None else "PASS host.run_case: %d records of %d frames written to %s"
                 % (n, n, out)) + "\n")
    with open(os.path.join(out, "records.sha256"), "w", encoding="utf-8", newline="\n") as f:
        f.write("%s  %s\n" % (hashlib.sha256(data_bytes).hexdigest(), os.path.join(out, "records.bin")))
    code = KEEP.main([out, log, os.path.join(folder, r["case"]), os.path.join(folder, "expect", r["name"] + ".json")])
    if form == "full" and code == 0:
        os.remove(os.path.join(out, "records.bin"))
    return code


_day = {}


def day():
    """The tiny day, made once a session: (cases folder, recordings folder, runs folder, references, spec)."""
    if "folder" not in _day:
        base = tempfile.mkdtemp(prefix="e3c-day-")
        atexit.register(shutil.rmtree, base, True)
        data, folder, runs = (os.path.join(base, x) for x in ("data", "cases", "runs"))
        spec = make_station(data)
        refs = {STATION: reference(data, spec)}
        e3c.cases(folder, data, [spec], refs, short=STATION)
        e3c.expect_train(folder, data, STATION)
        for q in range(e3c.PIECES):
            e3c.expect_piece(folder, data, STATION, q)
        with floor():
            e3c.expect_join(folder, STATION, refs[STATION])
        e3c.expect_short(folder, data)
        codes = {}
        for form in ("short", "full"):
            for r in e3c.read_order(folder, form):
                codes[r["name"]] = card_run(folder, data, runs, r, form)
        _day.update(base=base, folder=folder, data=data, runs=runs, refs=refs, spec=spec, codes=codes)
    return _day


def runs_copy(tmp_path):
    """A copy of the tiny day's runs folder, for a test to plant a fault in."""
    out = os.path.join(str(tmp_path), "runs")
    shutil.copytree(day()["runs"], out)
    return out


def cases_copy(tmp_path):
    """A copy of the tiny day's cases folder, its expectations in it, for a test to plant a fault in."""
    out = os.path.join(str(tmp_path), "cases")
    shutil.copytree(day()["folder"], out)
    return out


def judge(runs, form="full", folder=None, references=None, **kw):
    """compare on the tiny day at the lowered floor: (exit code, the record, the lines printed)."""
    d = day()
    lines = []
    with floor():
        code, record = e3c.compare(folder or d["folder"], runs, form,
                                   references=d["refs"] if references is None else references, data_dir=d["data"],
                                   out=lines.append, **kw)
    return code, record, lines


def test_e3c_support_the_tiny_station_is_e3s_layout_on_blocks_of_1024():
    p = plan()
    assert (p["A"], p["length"], p["n"], p["m"], p["named_records"]) == (4096, 69632, 256, 768, 16)
    assert (p["trials_per_block"], p["reads_per_block"], p["curve_blocks"]) == (4, 16, [4])
    assert p["n"] == E3.CORE_CHECK, "the held-out stretch is exactly the core check's 256 trials"
    d = day()
    assert d["codes"] == dict((r["name"], 0) for form in ("short", "full") for r in e3c.read_order(d["folder"], form)), \
        "every run of the tiny day is IDENTICAL by keep"
    ref = d["refs"][STATION]
    assert ref["first_new_epoch_index"] == 4096 and ref["flags"] == 0 and ref["blocks_disjoint"] == 68
    assert ref["comparison_refused"] is None and ref["judge"]["n"] == 256 and ref["judge"]["m"] == 768
    assert ref["core_equals_baseline_on_first_trials"] is True and ref["scores_identical_to_stats"] is True
