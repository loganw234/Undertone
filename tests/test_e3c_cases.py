"""E3C: the cases of the card day, on the tiny day and at E3's stated stations without the recordings
(hw/e3c/e3c.py cases).

What a cases folder holds, each held here: every station's four pieces (piece.json, schedule.json, replay.json naming
its own held-out blocks in order with their SHA-256), its named set trained from its last training blocks and equal to
its reference part's, the short form's three cases (the first held-out block; blocks 1 then 0; blocks 0 then 1), the
order files' lines, recordings.sha256 (every recording a replay list names, its whole file's SHA-256), and cases.json's
figures in bytes, the box's need among them. Then each refusal alone: a recording whose payload is not its row's, and
one missing (RECORDING_SET); a set trained that is not the reference's (LEARNED_SET); another injection set
(INJECTION_SET, E3's own); a station's rows out of order, or a short station not among the stations (CASE_SET); no
reference parts for stations not E3's (LEARNED_SET).
"""
import hashlib
import json
import os
import shutil

import pytest

from model import source
from learn.errors import LearnRefusal

import test_e3s_experiment as E3

from hw.e3c import e3c
from hw.e3c.errors import E3CRefusal

import test_e3c_support as S


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def test_e3c_the_tiny_days_cases_are_its_stations_pieces_set_and_short_form():
    d = S.day()
    folder, spec = d["folder"], d["spec"]
    held = [r for r in spec["rows"] if r["role"] == "held_out"]
    for q in range(4):
        pc = read(os.path.join(folder, "TA", "p%d" % q, "piece.json"))
        assert (pc["first"], pc["frames"], pc["blocks"], pc["truth"], pc["block"]) == (
            4096 + 16384 * q, 16384, list(range(16 * q, 16 * q + 16)), 64, 1024)
        rep = read(os.path.join(folder, "TA", "p%d" % q, "replay.json"))
        assert rep == {"frames": 16384, "recordings": [{"file": r["file"], "payload_sha256": r["payload_sha256"]}
                                                        for r in held[16 * q:16 * q + 16]]}
        sched = read(os.path.join(folder, "TA", "p%d" % q, "schedule.json"))
        assert [r["index"] for r in sched] == [192 + 256 * t for t in range(64)]
    station = read(os.path.join(folder, "TA", "station.json"))
    ref = d["refs"]["TA"]
    assert all(station["learned"][k] == ref[k] for k in e3c.LEARNED_KEYS) and station["injection_sha256"] == spec["set"]["sha256"]
    for case, blocks in (("short/b0", [0]), ("short/b10", [1, 0]), ("short/b01", [0, 1])):
        rep = read(os.path.join(folder, case, "replay.json"))
        assert [x["file"] for x in rep["recordings"]] == [held[b]["file"] for b in blocks], case
    with open(os.path.join(folder, "order-full.txt"), encoding="utf-8") as f:
        lines = f.read().split("\n")
    assert lines[:2] == ["TA-p0-learned TA/p0 TA/learned.blob 1", "TA-p0-matched TA/p0 matched.blob 0"] and len(lines) == 9
    with open(os.path.join(folder, "order-short.txt"), encoding="utf-8") as f:
        assert f.read() == ("s-matched short/b0 matched.blob 0\ns-learned short/b0 TA/learned.blob 1\n"
                            "s-swapped short/b10 matched.blob 0\n")
    with open(os.path.join(folder, "recordings.sha256"), encoding="utf-8") as f:
        sums = [line.split("  ") for line in f.read().split("\n") if line]
    assert [name for _h, name in sums] == sorted(r["file"] for r in held)
    for h, name in sums:
        with open(os.path.join(d["data"], name), "rb") as f:
            assert hashlib.sha256(f.read()).hexdigest() == h
    meta = read(os.path.join(folder, "cases.json"))
    full = meta["forms"]["full"]
    assert (full["runs"], full["frames"], full["records_bytes"]) == (8, 131072, 131072 * 21)
    assert full["kept_bytes"] == 8 * (256 + 64) * 21 and full["largest_run_bytes"] == 16384 * 21
    assert full["box_needs_bytes"] == 5 * 10 ** 9 + (16384 * 21 + 15 * 10 ** 6 + 8 * (256 + 64) * 21) * 5 // 4
    short = meta["forms"]["short"]
    assert (short["runs"], short["frames"]) == (3, 1024 + 1024 + 2048)
    assert meta["short_station"] == "TA" and meta["stated"] is False and meta["record_bytes"] == 21


def test_e3c_the_stated_forms_figures_are_the_designs(tmp_path):
    """At E3's four stations, without the recordings: the full form's 32 runs, their order and bytes, and what the
    box needs free, by `form_figures` over 32 pieces of 6,553,600 frames."""
    order = e3c.full_order(E3.RULE["stations"])
    assert len(order) == 32 and order[0]["name"] == "MPP-p0-learned" and order[-1]["name"] == "SRN-p3-matched"
    assert [r["name"] for r in order[:3]] == ["MPP-p0-learned", "MPP-p0-matched", "MPP-p1-learned"]
    for r in order:
        os.makedirs(os.path.join(str(tmp_path), r["case"]), exist_ok=True)
        with open(os.path.join(str(tmp_path), r["case"], "piece.json"), "w", encoding="utf-8") as f:
            json.dump({"frames": 6553600}, f)
    got = e3c.form_figures(str(tmp_path), order)
    assert (got["runs"], got["frames"], got["records_bytes"]) == (32, 209715200, 4404019200)
    assert got["kept_bytes"] == 68855808 and got["largest_run_bytes"] == 137625600
    assert got["box_needs_bytes"] == 5276851760


def test_e3c_each_refusal_of_cases_alone(tmp_path):
    d = S.day()
    spec, refs = d["spec"], d["refs"]
    data = os.path.join(str(tmp_path), "data")
    shutil.copytree(d["data"], data)
    out = os.path.join(str(tmp_path), "cases")
    held = [r for r in spec["rows"] if r["role"] == "held_out"]
    one = os.path.join(data, held[7]["file"])
    with open(one, "rb") as f:
        kept = f.read()
    frames = source.parse_recording(S.PROFILE, kept)
    other = source.recording(S.PROFILE, [(v[0] + 1,) for v in frames])
    for what, content in (("a payload not its row's", other), ("a recording missing", None)):
        if content is None:
            os.remove(one)
        else:
            with open(one, "wb") as f:
                f.write(content)
        with pytest.raises(E3CRefusal) as e:
            e3c.cases(out, data, [spec], refs, short="TA")
        assert e.value.name == "RECORDING_SET" and held[7]["file"] in e.value.detail, what
        with open(one, "wb") as f:
            f.write(kept)
    wrong = dict(refs["TA"], coefficients=[c + (k == 5) for k, c in enumerate(refs["TA"]["coefficients"])])
    with pytest.raises(E3CRefusal) as e:
        e3c.cases(out, data, [spec], {"TA": wrong}, short="TA")
    assert e.value.name == "LEARNED_SET" and "coefficients" in e.value.detail
    with pytest.raises(LearnRefusal) as e:
        e3c.cases(out, data, [dict(spec, set=dict(spec["set"], sha256="0" * 64))], refs, short="TA")
    assert e.value.name == "INJECTION_SET"
    rows = list(spec["rows"])
    rows[3], rows[4] = rows[4], rows[3]
    for what, specs, short in (("rows out of order", [dict(spec, rows=rows)], "TA"), ("no such short station", [spec], "TB"),
                               ("a station twice", [spec, spec], "TA")):
        with pytest.raises(E3CRefusal) as e:
            e3c.cases(out, data, specs, refs, short=short)
        assert e.value.name == "CASE_SET", what
    with pytest.raises(E3CRefusal) as e:
        e3c.cases(out, data, [spec], None, short="TA")
    assert e.value.name == "LEARNED_SET"
