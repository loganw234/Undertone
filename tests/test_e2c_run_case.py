"""E2C: the reset as an operation of a learner's script in `host.run_case --learn`, through the stand-in for the card.

WHAT THIS HOLDS:
  - the script's form for "reset": exactly "op", "after" and "arg", an int (a bool is not); each malformed form
    refused by argparse, exit 2, "error:" on stderr, before the backend opens (Backend made to fail if it is made);
  - a reset made through run_case and the library over `hw/e2c/standin.py`'s ResetCard: its entry in report.json, its
    refusals as outcomes by name with the run going on (RESET_PENDING for a second reset while one is named,
    SWAP_INDEX for one below the next index), each the model's at the same landing;
  - `lrn_registers` at the end reads lrn_reset_at and reset_named as the model's learner has them, a reset named at
    the stream's length among them (never made: the bit reads 1 at the end);
  - hw/lrnc/windows.py's `end_registers` reads reset_named from the learner, and its `run_script` makes a reset.
Everything runs at the small layout (tests/test_e2c_support.py) under s16x1, the card's profile; `run_script` and
`end_registers` are held under both profiles.
"""
import contextlib
import io
import json
import os

import pytest

from spec import constants as C
from model import inject, run, source, weights
from model import learner as ML
from model import records as MR

from host import run_case
from hw.e2c import e2c, standin
from hw.lrnc import windows as W

import test_e2c_support as S


@pytest.fixture(scope="module")
def cases(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("e2c-run-case"))
    S.cases(folder, {"short": S.small("short", moved=False)})
    return folder


def learner_run(folder):
    return [r for r in e2c.read_order(folder, "short") if r["learn"]][0]


def script_file(folder, name, ops):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ops, f)
    return path


def report_of(out):
    with open(os.path.join(out, "report.json"), encoding="utf-8") as f:
        return json.load(f)


def log_of(out):
    with open(out + ".log", encoding="utf-8") as f:
        return f.read()


# ------------------------------------------------------------------ the script's form

@pytest.mark.parametrize("op, why", [
    ({"op": "reset", "after": 0}, "no arg"),
    ({"op": "reset", "after": 0, "arg": "2048"}, "a str"),
    ({"op": "reset", "after": 0, "arg": True}, "a bool"),
    ({"op": "reset", "after": 0, "arg": 2048.0}, "a float"),
    ({"op": "reset", "after": 0, "arg": None}, "None"),
    ({"op": "reset", "after": 0, "arg": 2048, "blob": "frozen.blob"}, "a key more"),
    ({"op": "reset", "arg": 2048}, "no after"),
])
def test_e2c_a_malformed_reset_is_refused_by_argparse_before_the_backend_opens(cases, tmp_path, op, why):
    path = script_file(str(tmp_path), "bad.json", [{"op": "update", "arg": 512, "after": 0}, op])
    argv = standin.argv_for(cases, learner_run(cases), str(tmp_path / "out"), script=path)
    kept, made = run_case.Backend, []
    run_case.Backend = lambda *a, **kw: made.append(1) or (_ for _ in ()).throw(AssertionError("opened"))
    err = io.StringIO()
    try:
        with contextlib.redirect_stderr(err), pytest.raises(SystemExit) as e:
            run_case.main(argv)
    finally:
        run_case.Backend = kept
    assert e.value.code == 2 and "error:" in err.getvalue() and "--learn" in err.getvalue(), why
    assert made == [], "the backend was made for %s" % why


def test_e2c_a_well_formed_reset_is_read_as_one_operation_with_its_arg(cases, tmp_path):
    path = script_file(str(tmp_path), "good.json", [{"op": "reset", "arg": 2048, "after": 7}])
    assert run_case.read_script(path, 100) == [{"op": "reset", "arg": 2048, "after": 7}]
    assert run_case.LEARN_OPS["reset"] == "lrn_reset"


# ------------------------------------------------------------------ resets through run_case on the stand-in

def placed_run(folder, ops, out, **kwargs):
    """The script through run_case on the stand-in: (exit code, report, log, the stand-in)."""
    path = script_file(folder, os.path.basename(out) + ".json", ops)
    code, card = standin.run(folder, learner_run(folder), out, script=path, **kwargs)
    return code, report_of(out), log_of(out), card


def model_at(folder, ops, landed):
    """The model's run of the small short form with each operation at the next index where the stand-in landed it."""
    lay = S.small("short", moved=False)
    script = {}
    for op, (n, _kind, _arg, _name) in zip(ops, landed):
        script.setdefault(n, []).append((op["op"], op["arg"]))
    noise = source.Noise("s16x1", lay["seed"], 1477, 1, lay["L"])
    return run.learning(noise, lay["schedule"], lay["L"], e2c.frozen_blob(), script)


def test_e2c_the_whole_script_through_run_case_is_every_reset_taken_and_recorded(cases, tmp_path):
    lay = S.small("short", moved=False)
    code, rep, log, card = placed_run(cases, lay["script"], str(tmp_path / "whole"))
    assert code == 0 and log.strip().splitlines()[-1].endswith("34 learner operation(s), 0 refused by name")
    resets = [o for o in rep["learner"]["ops"] if o["op"] == "reset"]
    assert [o["arg"] for o in resets] == [2048, 6144] and all(o["outcome"] is None for o in resets)
    assert set(resets[0]) == {"k", "op", "after", "polls", "arg", "next_index_before", "outcome", "detail", "ns",
                              "next_index_after"}
    assert [(r["r"], r["made"]) for r in card.learner.resets] == [(2048, 2049), (6144, 6145)]
    end = rep["learner"]["end"]
    assert end["lrn_reset_at"] == 0 and end["lrn_status"]["reset_named"] == 0
    assert end["counts"] == lay["end_counts"]


def test_e2c_a_second_reset_while_one_is_named_is_refused_reset_pending_by_name_and_the_run_goes_on(cases, tmp_path):
    ops = [{"op": "reset", "arg": 2048, "after": 0}, {"op": "reset", "arg": 6144, "after": 100}]
    code, rep, log, card = placed_run(cases, ops, str(tmp_path / "two"))
    got = rep["learner"]["ops"]
    assert code == 0 and log.strip().splitlines()[-1].endswith("2 learner operation(s), 1 refused by name")
    assert got[0]["outcome"] is None and got[1]["outcome"] == "RESET_PENDING"
    assert "the learner RESET_PENDING" in got[1]["detail"]
    assert [(r["r"], r["made"]) for r in card.learner.resets] == [(2048, 2049)], "the first reset made at its r"
    _records, _truth, outcomes, _learner = model_at(cases, ops, card.landed)
    assert [o[3] for o in outcomes] == [None, "RESET_PENDING"]
    assert rep["learner"]["end"]["lrn_refusal"] is None, "the library cleared what it raised"


def test_e2c_a_reset_below_the_next_index_is_refused_swap_index_by_name(cases, tmp_path):
    ops = [{"op": "reset", "arg": 10, "after": 100}]
    code, rep, _log, card = placed_run(cases, ops, str(tmp_path / "below"))
    assert code == 0 and rep["learner"]["ops"][0]["outcome"] == "SWAP_INDEX"
    assert card.learner.resets == [] and card.learner.reset_at is None


def test_e2c_a_reset_named_at_the_streams_length_is_never_made_and_reads_named_at_the_end(cases, tmp_path):
    lay = S.small("short", moved=False)
    ops = [{"op": "reset", "arg": lay["L"], "after": 9000}]
    code, rep, _log, card = placed_run(cases, ops, str(tmp_path / "end"))
    end = rep["learner"]["end"]
    assert code == 0 and end["lrn_reset_at"] == lay["L"] and end["lrn_status"]["reset_named"] == 1
    assert end["lrn_status_word"] >> C.REGISTER_BITS["lrn_status"]["reset_named"] & 1 == 1
    mine = e2c.end_of(card.learner, [], lay["update_frames"], lay["count_bits"])
    assert mine["lrn_reset_at"] == lay["L"] and mine["lrn_status"]["reset_named"] == 1
    assert dict((k, end[k]) for k in ("lrn_reset_at", "lrn_status", "counts")) == \
        dict((k, mine[k]) for k in ("lrn_reset_at", "lrn_status", "counts"))


# ------------------------------------------------------------------ hw/lrnc/windows.py's two changes

@pytest.mark.parametrize("profile, gains", [("s16x1", (1,)), ("s24x3", (1, 1, 1))])
def test_e2c_run_script_makes_a_reset_as_model_run_learning_does(profile, gains):
    lay = S.small("short", moved=False)
    blob = weights.matched_filter(profile, C.PULSES["e0"], gains)
    frames = lay["H"]
    sched = [r for r in lay["schedule"] if r["index"] + 64 <= frames]
    ops = [dict(op) for op in lay["script"]]
    placed = [op["after"] for op in ops]
    sunk = []
    got = W.run_script(profile, lay["seed"], (1477, 1), frames, sched, blob, ops, placed, lay["update_frames"],
                       lay["count_bits"], sink=sunk.append)
    script = {}
    for op, at in zip(ops, placed):
        script.setdefault(at, []).append((op["op"], op["arg"]))
    noise = source.Noise(profile, lay["seed"], 1477, 1, frames)
    records, _truth, outcomes, learner = run.learning(noise, sched, frames, blob, script)
    assert sunk == [MR.pack("score", r) for r in records]
    assert got["outcomes"] == [o[3] for o in outcomes] == [None] * 34
    assert [(r["r"], r["made"], r["counts"]) for r in got["learner"].resets] == \
        [(r["r"], r["made"], r["counts"]) for r in learner.resets] and len(learner.resets) == 2


def test_e2c_run_script_without_its_reset_line_gives_another_run():
    """The control of the line given by name: a script whose resets the loop does not make (they are dropped) gives
    other sets than the script's own, so the line is what makes them."""
    lay = S.small("short", moved=False)
    sched = [r for r in lay["schedule"] if r["index"] + 64 <= lay["H"]]
    kept = [op for op in lay["script"] if op["op"] != "reset"]
    a = e2c.model_run(lay, lay["H"], sched, lay["script"], [op["after"] for op in lay["script"]])
    b = e2c.model_run(lay, lay["H"], sched, kept, [op["after"] for op in kept])
    assert len(a["learner"].resets) == 2 and b["learner"].resets == []
    assert a["learner"].updates[-1]["blob"] != b["learner"].updates[-1]["blob"]


@pytest.mark.parametrize("profile, gains", [("s16x1", (1,)), ("s24x3", (1, 1, 1))])
def test_e2c_end_registers_reads_reset_named_from_the_learner(profile, gains):
    blob = weights.matched_filter(profile, C.PULSES["e0"], gains)
    learner = ML.Learner(blob, [{"index": 100}])
    assert W.end_registers(learner, [], 256, 32)["lrn_status"]["reset_named"] == 0
    learner.reset(50)
    assert W.end_registers(learner, [], 256, 32)["lrn_status"]["reset_named"] == 1
    assert e2c.end_of(learner, [], 256, 32)["lrn_reset_at"] == 50

    class Lies(ML.Learner):
        def reset_status(self):
            return {"reset_named": 1}
    assert W.end_registers(Lies(blob, [{"index": 100}]), [], 256, 32)["lrn_status"]["reset_named"] == 1, \
        "the bit is the learner's reset_status(), not a constant"
