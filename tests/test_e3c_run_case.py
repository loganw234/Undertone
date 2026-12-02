"""E3C: a replay run through the box's own path, `hw/e0c/run_piece.py` and `host.run_case`, unchanged but for round 8's
`--replay` and `--recordings`, the card the stand-in of `hw/e3c/standin.py`, on the tiny day (tests/test_e3c_support.py).

  - A piece of each set, and the short form's s-swapped: run_case exits 0; its records are the model's run of the case
    byte for byte; report.json's replay read back is the replay list's SHA-256 for every recording, its guard intact
    and rpl_late 0; and keep, as the box runs it, finds the run IDENTICAL.
  - Before the backend opens: a recording file missing is Python's own error and no backend is made; a replay list of
    another form, one without --recordings, and one of other frames than --frames are argparse's, exit 2.
  - A recording whose payload is not the list's SHA-256: REFUSED REPLAY_HASH, exit 2, and the replay call wrote
    nothing.
  - The fabric's own refusals at krn_start, REPLAY_ALIGN, REPLAY_SIZE and REPLAY_OVERLAP: each raised by run_case by
    its name, exit 2; and the stand-in's own checks of them, each reached through the library by one row written wrong.
  - The guard's control: a card that reads its frames from the buffer's first byte differs from the model's run at its
    first records.
"""
import hashlib
import json
import os
import shutil

import pytest

from spec import constants as C
from model.refusal import Refusal

from host import library as L
from host.drive import Host

from hw.e0c import pieces as P0
from hw.e3c import e3c, standin
from hw.e3c import keep as KEEP

import test_e3c_support as S


def order(name):
    d = S.day()
    return [r for form in ("short", "full") for r in e3c.read_order(d["folder"], form) if r["name"] == name][0]


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run(tmp_path, name, folder=None, data=None, **kw):
    d = S.day()
    out = os.path.join(str(tmp_path), name)
    code = standin.run(folder or d["folder"], order(name), out, data or d["data"], e3c.TABLE_SIGMA, **kw)
    return code, out


@pytest.mark.parametrize("name", ("TA-p1-learned", "TA-p2-matched", "s-swapped"))
def test_e3c_a_replay_run_through_run_case_is_the_models_and_keep_finds_it_identical(tmp_path, name):
    d = S.day()
    code, out = run(tmp_path, name)
    assert code == 0
    model, hashes = S.model_records_of(d["folder"], d["data"], order(name))
    with open(os.path.join(out, "records.bin"), "rb") as f:
        assert f.read() == model
    report = read(os.path.join(out, "report.json"))
    rep = read(os.path.join(d["folder"], order(name)["case"], "replay.json"))
    want = [x["payload_sha256"] for x in rep["recordings"]]
    assert hashes == want and report["replay"]["read_back_sha256"] == want
    assert report["replay"]["guard_intact"] is True and report["replay"]["late"] == 0
    assert report["replay"]["frames"] == rep["frames"] == report["run"]["records"]
    assert report["replay"]["address"] % 32 == 0 and report["replay"]["declared"] == -(-2 * rep["frames"] // 32) * 32
    log = os.path.join(str(tmp_path), name + ".log")
    with open(log, "w", encoding="utf-8") as f:
        f.write("PASS host.run_case: as the box's log ends\n")
    with open(os.path.join(out, "records.bin"), "rb") as f:
        whole = hashlib.sha256(f.read()).hexdigest()
    with open(os.path.join(out, "records.sha256"), "w", encoding="utf-8") as f:
        f.write("%s  records.bin\n" % whole)
    assert KEEP.main([out, log, os.path.join(d["folder"], order(name)["case"]),
                      os.path.join(d["folder"], "expect", name + ".json")]) == 0


def test_e3c_the_tiny_day_through_run_case_the_library_and_keep_passes_the_judge(tmp_path):
    d = S.day()
    runs = os.path.join(str(tmp_path), "runs")
    for form in ("short", "full"):
        for r in e3c.read_order(d["folder"], form):
            assert standin.box_run(d["folder"], d["data"], runs, r, form, e3c.TABLE_SIGMA) == (0, 0), r["name"]
    assert not os.path.exists(os.path.join(runs, "TA-p0-learned", "records.bin"))
    assert os.path.exists(os.path.join(runs, "s-swapped", "records.bin")), "the short form keeps every file"
    for form in ("short", "full"):
        code, record, lines = S.judge(runs, form=form)
        assert code == 0 and lines[-1].startswith("== E3 CARD VERDICT %s: PASS" % form), lines
    assert record["parts"]["TA"] == d["refs"]["TA"]


def test_e3c_run_cases_replay_arguments_are_checked_before_the_backend_opens(tmp_path, capsys):
    d = S.day()
    data = os.path.join(str(tmp_path), "data")
    shutil.copytree(d["data"], data)
    held = [r for r in d["spec"]["rows"] if r["role"] == "held_out"]
    os.remove(os.path.join(data, held[20]["file"]))           # a block of piece 1, blocks 16 to 31
    with pytest.raises(FileNotFoundError):
        run(tmp_path, "TA-p1-learned", data=data)
    assert standin.run.made == [], "no backend was made"
    folder = S.cases_copy(tmp_path)
    path = os.path.join(folder, "TA", "p1", "replay.json")
    good = read(path)
    for what, bad in (("not a dict", [1]), ("no recordings", {"frames": 10240}),
                      ("a key more", dict(good, more=1)), ("a recording's key", dict(good, recordings=[{"file": "x"}])),
                      ("other frames", dict(good, frames=10239))):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(bad, f)
        with pytest.raises(SystemExit) as e:
            run(tmp_path, "TA-p1-learned", folder=folder)
        assert e.value.code == 2 and "error:" in capsys.readouterr().err and standin.run.made == [], what
    with open(path, "w", encoding="utf-8") as f:
        json.dump(good, f)
    with pytest.raises(SystemExit) as e:
        standin.run(folder, dict(order("TA-p1-learned")), os.path.join(str(tmp_path), "x"), d["data"],
                    e3c.TABLE_SIGMA, extra=["--recordings", ""])
    assert e.value.code == 2 and "given together" in capsys.readouterr().err and standin.run.made == []


def test_e3c_a_recording_not_its_lists_hash_is_refused_replay_hash_and_the_call_wrote_nothing(tmp_path):
    folder = S.cases_copy(tmp_path)
    path = os.path.join(folder, "TA", "p2", "replay.json")
    rep = read(path)
    rep["recordings"][3]["payload_sha256"] = rep["recordings"][4]["payload_sha256"]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rep, f)
    code, out = run(tmp_path, "TA-p2-learned", folder=folder)
    report = read(os.path.join(out, "report.json"))
    assert code == 2 and report["refused"]["name"] == "REPLAY_HASH" and "recording 3" in report["refused"]["detail"]
    with open(os.path.join(out, "trace.json"), encoding="utf-8") as f:
        trace = json.load(f)
    replay = [row for row in trace if row[0] == "replay"]
    assert replay == [], "the replay call made no operation at all: its checks come before its first read"


@pytest.mark.parametrize("name", ("REPLAY_ALIGN", "REPLAY_SIZE", "REPLAY_OVERLAP"))
def test_e3c_the_fabrics_refusal_at_the_start_is_raised_by_run_case_by_its_name(tmp_path, name):
    code, out = run(tmp_path, "TA-p0-matched", refuse=name)
    report = read(os.path.join(out, "report.json"))
    print("CONTROL e3c run_case, the fabric's %s at the start: exit %d, %s" % (name, code, report["refused"]))
    assert code == 2 and report["refused"]["name"] == name and report["records"] == 0


def test_e3c_the_stand_ins_own_checks_are_reached_through_the_library_by_one_row_written_wrong():
    d = S.day()
    r = order("TA-p0-matched")
    case = os.path.join(d["folder"], r["case"])
    pc, sched = read(os.path.join(case, "piece.json")), read(os.path.join(case, "schedule.json"))
    rep = standin.run_case.read_replay(os.path.join(case, "replay.json"), d["data"])
    with open(os.path.join(d["folder"], r["blob"]), "rb") as f:
        blob = f.read()
    with open(os.path.join(d["folder"], "table.json"), encoding="utf-8") as f:
        table = json.load(f)
    for name, row, change in (("REPLAY_ALIGN", "rpl_buffer", lambda v: v + 16), ("REPLAY_SIZE", "rpl_size", lambda v: v - 32),
                              ("REPLAY_OVERLAP", "rpl_size", lambda v: v + (1 << 20)), (None, "rpl_size", lambda v: v + 32)):
        card = standin.ReplayCard(pc["profile"], blob, e3c.TABLE_SIGMA, polls_running=pc["truth"] // 1024 + 3)
        lib = Host(card)
        lib.reset()
        lib.load(blob, epoch=r["epoch"])
        got = standin.run_case._call(lib, "replay", rep["recordings"], rep["expected"])
        value = got["address"] if row == "rpl_buffer" else got["declared"]
        for where, word in L.words_of(row, change(value)):
            lib.raw_write(where, word)
        if name is None:
            lib.start(pc["seed"], table, pc["frames"], sched)
            assert lib.finish(100)["records"] == pc["frames"], "a buffer longer than the run is taken"
            continue
        with pytest.raises(Refusal) as e:
            lib.start(pc["seed"], table, pc["frames"], sched)
        assert e.value.name == name, (name, e.value)


def test_e3c_control_a_card_reading_its_frames_from_the_guard_differs_at_its_first_records(tmp_path):
    d = S.day()
    code, out = run(tmp_path, "TA-p0-matched", base_read=True)
    assert code == 0
    exp = read(os.path.join(d["folder"], "expect", "TA-p0-matched.json"))
    with open(os.path.join(out, "records.bin"), "rb") as f:
        rep = P0.compare_blocks(f.read(), exp, e3c.remake(d["folder"], d["data"], order("TA-p0-matched")))
    assert not rep["identical"] and rep["first"]["field"] == "score" and rep["first"]["record"] < 64, rep["first"]
    assert C.PROFILES["s16x1"]["sample_bits"] == 16 and int.from_bytes(b"\xa5\xa5", "little", signed=True) == -23131
