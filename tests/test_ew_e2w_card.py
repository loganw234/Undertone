"""EW: the card's side of E2W through every step on a small plan, the card the first size's stand-in, and the judge's
controls (docs/host/ew.md, "E2W's card day").

THE SMALL PLAN is test_ew_e2w's SMALL with 16 trials a block where SMALL has 4 (44 blocks, 96 calibration windows and 8
test trials, held recordings of 512 frames), the short form under E2W's short seed and the full form under its full
seed. At 4 trials a block, the updates just after the second reset latch WHITEN_LAW in both forms: a law from 4 to 12
pairs of windows of the colour whose Toeplitz matrix is not positive definite, which LRN-W's design allows (its limits).
A form with an unmade update has no card day: the host latches the name, the next operation is refused, and `expect`
refuses the form before any card time (docs/model/ew.md, limit 8; control C14 below). So the day takes 16, at which every
update of both forms made its set (EW's scratch `small_updates.py`, on LRN-W's learner, 2026-12-10 07:50:14). The statistics'
floor of crossings is lowered to 1 for this module alone, by E2C's `floor`, as E2K's card tests do; the stated forms
are judged at the floor of 100. Each form goes through every step the lead's day takes: its recordings written and its
software part made (`test_ew_e2w.measure` and `evaluate`, the full form's with its second pass at order 0), `cases`,
`expect` (with the premise), the stand-in's runs through hw/e0c/run_piece.py, host.run_case and hw/e3c/keep.py as
hw/ew/box_e2w.sh gives them (a learn run on hw/ew/order.py's `OrderReplayCard`, with `--order-max 2`), and `compare`.

What a PASS here says: the cases, the expectations, the box's path and the judge agree with each other and with the
model's own run (`model.run.learning`), on a small plan. Nothing about the card: the stand-in is the model.
"""
import ast
import contextlib
import inspect
import io
import json
import os
import re
import shutil
import textwrap

import pytest

from model import learner as ML
from model import records as MR
from model import run as MRun
from model.refusal import Refusal
from learn import handover

import test_e2c_support as S2
import test_ew_e2w as W2
import test_ew_judge as J

from hw.e0c import pieces as P0
from hw.e2k import e2k as K2
from hw.ew import e2w
from hw.ew import ew as EW
from hw.ew import order as O

RB = P0.RECORD_BYTES


def small_plan(form):
    return W2.make_plan("small", 16, 96, 8, W2.SHORT_SEED if form == "short" else W2.FULL_SEED, held_block=512,
                        delay=384, guard=32)


@pytest.fixture(scope="module", autouse=True)
def floor():
    with S2.floor():
        yield


_parts = {}                             # each form's recordings' listing, run and software part, kept by `day`


def day(folder, form):
    """Every step of a small form's day; returns (cases folder, data folder, runs folder, the judge's exit, lines)."""
    p = small_plan(form)
    data = os.path.join(folder, "data")
    os.makedirs(data, exist_ok=True)
    listing = W2.write_recordings(p, data)
    got = W2.measure(p, data, listing, committed=W2.E2.own_digest(p, W2.schedule_for(p)))
    second = W2.second_pass(p, got) if W2.ORDER0_HOW[form] == "second pass" else None
    part = W2.evaluate(p, got, second=second)
    _parts[form] = {"listing": listing, "got": got, "part": json.loads(json.dumps(part))}
    lay = EW.check_layout_e2w(EW.layout_e2w(p, form, listing))
    cases = os.path.join(folder, "cases")
    e2w.cases(cases, lay, data, part)
    with contextlib.redirect_stdout(io.StringIO()):
        e2w.expect(cases, form, data)
        runs = e2w.standin_day(cases, lay, data)
    code, lines = judged(cases, runs, form, data)
    return cases, data, runs, code, lines


def judged(cases, runs, form, data):
    lines = []
    code = e2w.compare(cases, runs, form, data, out=lines.append)
    return code, lines


@pytest.fixture(scope="module")
def short_day(tmp_path_factory):
    return day(str(tmp_path_factory.mktemp("ew-e2w-card-short")), "short")


@pytest.fixture(scope="module")
def full_day(tmp_path_factory):
    return day(str(tmp_path_factory.mktemp("ew-e2w-card-full")), "full")


def copied(the_day, tmp_path):
    cases, data, runs, _c, _l = the_day
    out = {}
    for name, src in (("cases", cases), ("data", data), ("runs", runs)):
        out[name] = str(tmp_path / name)
        shutil.copytree(src, out[name])
    return out["cases"], out["data"], out["runs"]


@pytest.fixture
def copy(short_day, tmp_path):
    """A copy of the short day's cases, recordings and runs, for a fault."""
    return copied(short_day, tmp_path)


@pytest.fixture
def copy_full(full_day, tmp_path):
    """A copy of the full day's, for a fault."""
    return copied(full_day, tmp_path)


def line(lines, head):
    got = [x for x in lines if x.startswith(head)]
    assert len(got) == 1, (head, got)
    return got[0]


def reads_of(p):
    return (p["length"] - p["A"]) // 64


def failed_of(runs, form):
    """The lines the judge counted as failing, as its own record of the day keeps them (card-e2w-<form>.json)."""
    return K2.read_json(os.path.join(runs, "card-e2w-%s.json" % form))["failed"]


# ------------------------------------------------------------------ both forms, PASS

def learner_said(lines, name, script, order, blob):
    """A learn run's lines on a PASS: every operation the model's and inside its window, the order before the first
    update's naming, the registers and the order's rows the model's, and the probe's set the run's own."""
    ops = [x for x in lines if x.startswith("   %s op " % name)]
    assert len(ops) == len(script) and all(", the model's taken; bracket" in x and "inside [" in x for x in ops), ops
    assert ops[0].startswith("   %s op 0 order(%d): taken, the model's taken; bracket [" % (name, order)), ops[0]
    said = line(lines, "   %s: the order(%d) landed by next index " % (name, order))
    assert said.endswith(": the order in force at its naming"), said
    assert line(lines, "   %s registers at the end:" % name).endswith("the model's")
    assert line(lines, "   %s the order's rows at the end:" % name) == \
        "   %s the order's rows at the end: lrn_order %d, lrn_cap_order 2, the model's" % (name, order)
    assert "the set solved from the card's own score words is %s at all 64 taps" % blob in \
        line(lines, "== E2W PROBE %s:" % name)


def test_ew_e2w_card_the_short_form_on_the_stand_in_is_every_line_the_models(short_day):
    cases, _data, runs, code, lines = short_day
    lay, _info = e2w.layout_of_folder(cases, "short")
    print("EW E2W card, the small short form on the stand-in:\n" + "\n".join(
        x for x in lines if not x.startswith(("   s-learner op", "   tap"))))
    assert code == 0 and lines[-1] == "== E2W VERDICT short: PASS", lines[-1]
    for name in ("s-learner", "s-frozen", "s-whitened", "s-changed"):
        assert line(lines, "== E2W RUN %s:" % name).endswith(": IDENTICAL, every record the model's; its kept reads and "
                                                             "head the model's; its replay read back its list's")
    learner_said(lines, "s-learner", lay["script"], W2.ORDER, "named-short.blob")
    for model, epoch in (("named", W2.BLOCKS), ("frozen", 0), ("whitened", 0)):
        assert line(lines, "== E2W READS %s:" % model) == \
            "== E2W READS %s: %d reads, each the continuous stream's, epoch %d, flags 0" % (model, reads_of(lay["plan"]),
                                                                                             epoch)
    assert ": SEEN: one sample of " in line(lines, "== E2W CONTROL s-changed:")
    assert line(lines, "== E2W PART:").startswith("== E2W PART: the experiment's part on the card's reads is the "
                                                  "software part's, entry by entry and check by check")
    said = line(lines, "== E2W JUDGE:")
    assert said.startswith("== E2W JUDGE: E2W's judge (tests/test_ew_judge.py) on the card's part printed its output "
                           "on the software part byte for byte, "), said
    kept = sorted(os.listdir(os.path.join(runs, "s-frozen")))
    assert kept == ["hashes.json", "head.bin", "reads.bin", "records.bin", "records.sha256", "report.json",
                    "trace.json"], "the short form keeps every file"


def test_ew_e2w_card_the_full_form_on_the_stand_in_is_every_line_the_models_v10s_learner_beside_it(full_day):
    cases, _data, runs, code, lines = full_day
    lay, info = e2w.layout_of_folder(cases, "full")
    print("EW E2W card, the small full form on the stand-in:\n" + "\n".join(
        x for x in lines if not x.startswith(("   f-learner-p0 op", "   f-learner0-p0 op", "   tap"))))
    assert code == 0 and lines[-1] == "== E2W VERDICT full: PASS", lines[-1]
    names = ["f-learner-p0", "f-named-p1", "f-frozen-p0", "f-frozen-p1", "f-whitened-p0", "f-whitened-p1",
             "f-learner0-p0"]
    assert info["runs"] == names
    for name in names:
        assert ": IDENTICAL, every record the model's" in line(lines, "== E2W RUN %s:" % name)
    learner_said(lines, "f-learner-p0", lay["script"], W2.ORDER, "named-full.blob")
    learner_said(lines, "f-learner0-p0", lay["script0"], 0, "named0-full.blob")
    assert info["named_sha256"] != info["reset_named_sha256"], "the order 2's named set is not v1.0's"
    for name in names:
        files = set(os.listdir(os.path.join(runs, name)))
        if name.startswith("f-learner"):
            assert {"records.bin", "trace.json"} <= files
        else:
            assert not files & {"records.bin", "trace.json"} and {"reads.bin", "head.bin", "hashes.json"} <= files
    for model in ("named", "frozen", "whitened"):
        assert ": %d reads, each the continuous stream's" % reads_of(lay["plan"]) in \
            line(lines, "== E2W READS %s:" % model)
    assert line(lines, "== E2W PART:").startswith("== E2W PART: the experiment's part on the card's reads is the "
                                                  "software part's")
    assert line(lines, "== E2W JUDGE:").startswith("== E2W JUDGE: E2W's judge ")
    assert not [x for x in lines if "CONTROL" in x], "the full form has no s-changed"


# ------------------------------------------------------------------ the expectations against the model's own run

@pytest.mark.parametrize("which", ["short s-learner", "full f-learner0-p0"])
def test_ew_e2w_card_each_learners_expectation_is_model_run_learning_on_the_continuous_stream(which, short_day,
                                                                                             full_day):
    """The expectation's learn runs are hw/ew/order.py's loop; here each is `model.run.learning`, the model's own
    run, over the continuous stream to the run's piece's end, with the script at its placements."""
    form, name = which.split(" ")
    cases, data = (short_day if form == "short" else full_day)[:2]
    lay, info = e2w.layout_of_folder(cases, form)
    r = [x for x in K2.read_order(cases, form) if x["name"] == name][0]
    end = K2.case_piece(lay, r["case"]).frames
    noise, _train, _held, _seen = K2.continuous(lay, data)
    script = K2.read_json(os.path.join(cases, r["script"]))
    recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in noise[:end]),
                                                    [x for x in lay["schedule"] if x["index"] < end], end,
                                                    K2.read_bytes(os.path.join(cases, "frozen.blob")),
                                                    O.model_script(script), lay["plan"]["update_frames"],
                                                    W2.COUNT_BITS)
    exp = K2.read_json(os.path.join(cases, "expect", name + ".json"))
    want = info["named_sha256"] if script[0]["arg"] == W2.ORDER else info["reset_named_sha256"]
    print("EW E2W card, %s by model.run.learning: %d records, %d operations, the last set %s" % (
        which, len(recs), len(outcomes), K2.blob_hash(learner.updates[-1]["blob"])[:16]))
    assert K2.sha(b"".join(MR.pack("score", x) for x in recs)) == exp["sha256"]
    assert [o for _i, _op, _arg, o in outcomes] == exp["outcomes"] and len(outcomes) == len(script)
    assert K2.blob_hash(learner.updates[-1]["blob"]) == want
    assert learner.order_in_force == exp["end"]["lrn_order"] == script[0]["arg"]


# ------------------------------------------------------------------ the judge's controls

class OrderIgnored(ML.Learner):
    """A fabric that takes the order's write and keeps whitening by 0: lrn_order reads 0 and every set is v1.0's."""

    def order(self, p):
        return None


def predicted(cases, data, r, learner_class):
    """The model's prediction of a fabric wrong in one place, made before the stand-in runs it: the first record at
    which the model's run with `learner_class` differs from its canonical run, its field and both values."""
    runs = []
    for cls in (ML.Learner, learner_class):
        out = bytearray()
        e2w.model_run(cases, data, r, lambda rec: out.extend(MR.pack("score", rec)), learner_class=cls)
        runs.append(bytes(out))
    return K2.first_difference(runs[1], runs[0])


def test_ew_e2w_card_control_a_fabric_that_keeps_the_order_0_is_different_where_the_model_predicts(copy):
    """Control: the fabric takes lrn_order's write and does not whiten (its learner v1.0's). The model predicts, before
    the run, the first record at which that run differs from the canonical one: the commit of the first update whose
    set at order 2 is not v1.0's. The judge names that record, and the order's rows at the end, lrn_order 0."""
    cases, data, runs = copy
    lay, _info = e2w.layout_of_folder(cases, "short")
    r = [x for x in K2.read_order(cases, "short") if x["name"] == "s-learner"][0]
    want = predicted(cases, data, r, OrderIgnored)
    print("EW E2W card, a fabric that keeps the order 0: the model predicts, before the run, %s" % want)
    assert want is not None and want["field"] == "score" and want["record"] in lay["plan"]["commits"], want
    shutil.rmtree(os.path.join(runs, "s-learner"))
    code, kept = e2w.box_run(cases, data, runs, r, "short", learner_class=OrderIgnored)
    assert code == 0 and kept == 1, "run_case passes; keep does not find it IDENTICAL"
    code, lines = judged(cases, runs, "short", data)
    head = line(lines, "== E2W RUN s-learner:")
    rows = line(lines, "   s-learner the order's rows at the end:")
    print("EW E2W card, a fabric that keeps the order 0: %s\n%s" % (head, rows))
    assert code == 1 and lines[-1] == "== E2W VERDICT short: FAIL"
    assert 'DIFFERENT: {"record": %d, "field": "score", "card": %d, "model": %d}' % (
        want["record"], want["a"], want["b"]) in head, head
    assert rows == "   s-learner the order's rows at the end: lrn_order 0, lrn_cap_order 2 where the model's are 2 " \
                   "and 2: NOT the model's", rows
    assert line(lines, "== E2W PART:") == "== E2W PART: NOT RUN: a line above failed"


class LateReset(ML.Learner):
    """A fabric whose reset is made 128 frames late: in the step that takes frame r + 128 (E2K's control, on the
    learner that whitens: its lag sums are cleared with its other sums)."""

    def _reset_due(self, n):
        return n == self._reset["r"] + 129


def test_ew_e2w_card_control_c4_a_reset_made_128_frames_late_is_different_at_the_record_the_model_predicts(copy):
    """Control C4 on the card: every reset made 128 frames late. The model predicts, before the run, the first record
    that differs, the commit of the first update after the first late reset's frame, in the score; and lrn_count0 one
    pair short at the end. The judge names both."""
    cases, data, runs = copy
    lay, _info = e2w.layout_of_folder(cases, "short")
    r = [x for x in K2.read_order(cases, "short") if x["name"] == "s-learner"][0]
    want = predicted(cases, data, r, LateReset)
    counts = []
    for cls in (ML.Learner, LateReset):
        counts.append(e2w.model_run(cases, data, r, lambda rec: None, learner_class=cls)["learner"].counters())
    p = lay["plan"]
    first_reset = [o for o in lay["script"] if o["op"] == "reset"][0]["arg"]
    u = [x for x in p["updates"] if x > first_reset + 128][0]
    commit = p["commits"][p["updates"].index(u)]
    print("EW E2W card, a reset made 128 frames late: the model predicts, before the run, %s, and lrn_count0 %d where "
          "the canonical run has %d; the first update after frame %d is at %d, committed at %d"
          % (want, counts[1]["lrn_count0"], counts[0]["lrn_count0"], first_reset + 128, u, commit))
    assert want["field"] == "score" and want["record"] == commit, "the first set whose sums the late reset changed"
    assert counts[1]["lrn_count0"] == counts[0]["lrn_count0"] - 1, "one trial's pair of windows judged, then cleared"
    shutil.rmtree(os.path.join(runs, "s-learner"))
    code, kept = e2w.box_run(cases, data, runs, r, "short", learner_class=LateReset)
    assert code == 0 and kept == 1, "run_case passes; keep does not find it IDENTICAL"
    code, lines = judged(cases, runs, "short", data)
    head = line(lines, "== E2W RUN s-learner:")
    regs = line(lines, "   s-learner registers at the end:")
    print("EW E2W card, a reset made 128 frames late: %s\n%s" % (head, regs))
    assert code == 1 and 'DIFFERENT: {"record": %d, "field": "score", "card": %d, "model": %d}' % (
        want["record"], want["a"], want["b"]) in head, head
    assert "lrn_count0 %d where the model has %d" % (counts[1]["lrn_count0"], counts[0]["lrn_count0"]) in regs, regs


def test_ew_e2w_card_control_v10s_learner_given_the_order_2s_records_is_different_and_its_probe_names_it(copy_full):
    """Control: f-learner0-p0's records are f-learner-p0's. Its run is DIFFERENT, and the set its probe solves is the
    named set, not v1.0's: the judge tells the two learn runs of one case apart."""
    cases, data, runs = copy_full
    shutil.copyfile(os.path.join(runs, "f-learner-p0", "records.bin"),
                    os.path.join(runs, "f-learner0-p0", "records.bin"))
    code, lines = judged(cases, runs, "full", data)
    head = line(lines, "== E2W RUN f-learner0-p0:")
    probe = line(lines, "== E2W PROBE f-learner0-p0:")
    print("EW E2W card, v1.0's learner given the order 2's records: %s\n%s" % (head, probe))
    assert code == 1 and "NOT AS IT MUST BE: DIFFERENT: " in head, head
    assert " where named0-full.blob has " in probe, probe
    assert ": IDENTICAL, " in line(lines, "== E2W RUN f-learner-p0:")


def test_ew_e2w_card_control_one_record_changed_is_different_and_the_part_is_not_run(copy):
    cases, data, runs = copy
    path = os.path.join(runs, "s-frozen", "records.bin")
    raw = bytearray(K2.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(raw, 4000 * RB))
    fields[3] += 1
    P0.RECORD.pack_into(raw, 4000 * RB, *fields)
    K2.write_bytes(path, bytes(raw))
    code, lines = judged(cases, runs, "short", data)
    print("EW E2W card, one record changed: %s | %s" % (line(lines, "== E2W RUN s-frozen:"), lines[-1]))
    assert code == 1 and lines[-1] == "== E2W VERDICT short: FAIL"
    assert 'NOT AS IT MUST BE: DIFFERENT: {"record": 4000, "field": "score", "card": %d, "model": %d}' % (
        fields[3], fields[3] - 1) in line(lines, "== E2W RUN s-frozen:")
    assert line(lines, "== E2W PART:") == "== E2W PART: NOT RUN: a line above failed"


def test_ew_e2w_card_control_the_changed_runs_records_the_whitened_runs_is_not_seen(copy):
    cases, data, runs = copy
    shutil.copyfile(os.path.join(runs, "s-whitened", "records.bin"), os.path.join(runs, "s-changed", "records.bin"))
    code, lines = judged(cases, runs, "short", data)
    said = line(lines, "== E2W CONTROL s-changed:")
    print("EW E2W card, the changed run's records the whitened run's: %s" % said)
    assert code == 1 and said.startswith("== E2W CONTROL s-changed: NOT SEEN"), said
    # s-changed's own run line fails too (its records are not its expectation's), so the code alone cannot say that the
    # control's line is counted: the judge's record of what failed must hold it.
    assert said in failed_of(runs, "short"), "the verdict fails by the control's own line"


def test_ew_e2w_card_control_one_named_read_moved_in_the_cards_part_is_not_the_software_part(copy, monkeypatch):
    """The card's part with the top free read of the named model moved to the bottom: the PART line names the
    named entry's threshold, which the free reads set."""
    cases, data, runs = copy
    lay, _info = e2w.layout_of_folder(cases, "short")
    real = K2.card_of

    def moved(*args):
        card = real(*args)
        free = [x for x in card["named"] if x["index"] < lay["B"]]
        top = max(free, key=lambda x: x["score"])
        card["named"] = [dict(x, score=x["score"] - 10 ** 12) if x is top else x for x in card["named"]]
        return card
    monkeypatch.setattr(K2, "card_of", moved)
    code, lines = judged(cases, runs, "short", data)
    part = line(lines, "== E2W PART:")
    print("EW E2W card, one named read moved in the card's part: %s" % part)
    assert code == 1 and part.startswith("== E2W PART: NOT the software's:") and \
        "whitening g=%d threshold" % W2.NAMED_T in part, part


def test_ew_e2w_card_control_the_judges_output_on_the_cards_part_not_the_softwares_fails_the_day(copy, monkeypatch):
    """A field of the card's part that the PART line does not compare, but E2W's judge prints: the part's seed moved
    by one (every entry's field is compared, ENTRY_KEYS). The PART line passes; the JUDGE line names the first line of
    the judge's output that differs, and not its code."""
    cases, data, runs = copy
    real = e2w.card_part

    def moved(*args, **kwargs):
        part = real(*args, **kwargs)
        part["seed"] += 1
        return part
    monkeypatch.setattr(e2w, "card_part", moved)
    code, lines = judged(cases, runs, "short", data)
    said = line(lines, "== E2W JUDGE:")
    print("EW E2W card, the part's seed moved in the card's part: %s" % said)
    assert line(lines, "== E2W PART:").startswith("== E2W PART: the experiment's part on the card's reads is the ")
    assert code == 1 and lines[-1] == "== E2W VERDICT short: FAIL"
    assert said.startswith("== E2W JUDGE: NOT the software's: E2W's judge on the card's part: its output differs "
                           "from its software output from line 2: "), said
    assert "seed %d" % (W2.SHORT_SEED + 1) in said and "it returned" not in said, said


# ------------------------------------------------------------ C14: a learner that refuses at t = 12 (ruled (a))

class RefusesAt12(ML.Learner):
    """C14's learner: LRN-W's, with the law of the update at t = 12 refused WHITEN_LAW, as LRN-W's own law is where the
    lag sums' estimate is not positive definite. At order 0, and at every other update, it is LRN-W's."""
    AT = W2.CURVE[2]

    def _set(self, u, d):
        if len(self.updates) == self.AT and u["order"] > 0:
            raise Refusal("WHITEN_LAW", "C14: the law of the update at t = %d refused" % self.AT)
        return super()._set(u, d)


def stale_epoch_sets(p, got):
    """The epochs' sets as if an unmade update's commit kept the last set made: what `test_ew_e2w.epoch_sets` is not."""
    last =list(W2.E2.facts()["frozen_coeffs"])
    sets = [last]
    for u in got["learner"].updates:
        if u["blob"] is not None:
            last = list(handover.coefficients(u["blob"])[0])
        sets.append(last)
    return sets


def test_control_comparison_rules__ew_e2w_card_c14_a_learner_that_refuses_at_t12_is_no_set_there_and_no_card_day(
        short_day, tmp_path, monkeypatch):
    """Control C14 (ruled (a), the coordinator's word received at 07:55), on a run: the short small form learned again
    by `RefusesAt12`. The update at t = 12 ends unmade, WHITEN_LAW, and every other update is the run's without it, set
    for set. The part is made (`evaluate`): its entry at t = 12 is "no set, WHITEN_LAW", "curve_unmade" is [12], the run
    is as stated (`run_reasons`), and the training stretch is the statistics' filter of its frames under the store's
    sets, the epoch after t = 12 under the set the shadow held (`test_ew_e2w.epoch_sets`), and not under the last set
    made. E2W's judge on it prints every line it prints on the run without the refusal, but the curve's head, which
    says 1 of 9 points unmade, and the point's own line, "no set, WHITEN_LAW": V1 to V5 read t = 43 alone. And the form
    has no card day: `expect`, its learner the same, refuses it by name before any card time (ew.md, limit 8)."""
    _cases, data, _runs, _c, _l = short_day
    p, base = small_plan("short"), _parts["short"]
    with monkeypatch.context() as m:
        m.setattr(ML, "Learner", RefusesAt12)
        got = W2.measure(p, data, base["listing"], committed=W2.E2.own_digest(p, W2.schedule_for(p)))
    mine, theirs = got["learner"].updates, base["got"]["learner"].updates
    t = RefusesAt12.AT
    assert (mine[t]["outcome"], mine[t]["name"], mine[t]["blob"], W2.law_of(mine[t])) == ("unmade", "WHITEN_LAW", None,
                                                                                         None)
    assert [k for k, (a, b) in enumerate(zip(mine, theirs)) if (a["blob"], a["counts"], W2.law_of(a)) !=
            (b["blob"], b["counts"], W2.law_of(b))] == [t]
    part = W2.evaluate(p, got)
    e = W2.find(part, "whitening", t)
    with monkeypatch.context() as m:
        m.setattr(W2, "epoch_sets", stale_epoch_sets)
        stale = W2.training_replay(p, got)
    print("CONTROL EW C14, a learner that refuses at t = %d: the entry %r; curve_unmade %r; the run as stated: %s; "
          "the training stretch off the store's sets at %d records, off the last sets made at %d"
          % (t, {k: e[k] for k in ("g", "u", "order", "unmade", "pairs")}, part["curve_unmade"],
             W2.run_reasons(p, part) or "yes", part["training_replay_differ"], stale))
    assert e["unmade"] == "WHITEN_LAW" and e["pairs"] == {} and e["in_stream"] is False and "found" not in e
    assert part["curve_unmade"] == [t] and W2.run_reasons(p, part) == [] and part["flags"] == 0
    assert part["training_replay_differ"] == 0 and stale > 0
    # The small plan's instruments fail as ever (its 8 test trials, not CORE_CHECK's 256); the unmade point has no
    # replay to check, and is the one reason fewer.
    assert W2.instruments(part) == [x for x in W2.instruments(base["part"]) if not x.startswith("whitening g=%d:" % t)]
    lines, base_lines = [], []
    J.judge_e2w([json.loads(json.dumps(part))], ("small",), out=lines.append)
    J.judge_e2w([base["part"]], ("small",), out=base_lines.append)
    differ = [(a, b) for a, b in zip(base_lines, lines) if a != b]
    print("\n".join(lines))
    assert len(lines) == len(base_lines) and len(differ) == 3, differ
    assert differ[0][1].startswith("  the learners' sets at u_t") and "; 1 of 9 of the whitening learner's points " \
        "unmade):" in differ[0][1] and "; 0 of 9 of" in differ[0][0]
    assert differ[1][1] == "    whitening t %2d, unmade at %d from %d blocks, order %d: no set, WHITEN_LAW" % (
        t, p["updates"][t], len(W2.held_blocks(t, p["blocks"])), W2.ORDER)
    # V1 FAILED on both, the small plan's: its reasons one fewer, the unmade point's replay check.
    one = "whitening g=%d: the core is not its replay on the first %d test trials; " % (t, W2.CORE_CHECK)
    assert differ[2][0].startswith("  V1 FAILED: ") and one in differ[2][0] and differ[2][1] == differ[2][0].replace(
        one, "")
    cases = str(tmp_path / "cases")
    lay = EW.check_layout_e2w(EW.layout_e2w(p, "short", base["listing"]))
    e2w.cases(cases, lay, data, part)
    with pytest.raises(e2w.E2KRefusal) as refused:
        with contextlib.redirect_stdout(io.StringIO()):
            e2w.expect(cases, "short", data, learner_class=RefusesAt12)
    print("CONTROL EW C14, expect on the form: refused %s: %s" % (refused.value.name, refused.value.detail))
    assert refused.value.name == "SCRIPT_WINDOW" and "WHITEN_LAW" in refused.value.detail


# ------------------------------------------------------------ C15: each check of a run planted alone (VEW's finding)

def edit_json(path, fn):
    x = K2.read_json(path)
    fn(x)
    K2.write_json(path, x)


def edit_record(path, at, field, by):
    """One field of one record of a records file moved by `by`: field 0 the index, 3 the score."""
    raw = bytearray(K2.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(raw, at * RB))
    fields[field] += by
    P0.RECORD.pack_into(raw, at * RB, *fields)
    K2.write_bytes(path, bytes(raw))


def in_report(fn):
    return lambda cases, runs, name: edit_json(os.path.join(runs, name, "report.json"), fn)


def in_expectation(fn):
    return lambda cases, runs, name: edit_json(os.path.join(cases, "expect", name + ".json"), fn)


def in_hashes(fn):
    return lambda cases, runs, name: edit_json(os.path.join(runs, name, "hashes.json"), fn)


def in_records(file, at, field):
    return lambda cases, runs, name: edit_record(os.path.join(runs, name, file), at, field, 1)


def removed(file):
    return lambda cases, runs, name: os.remove(os.path.join(runs, name, file))


def no_pass_line(cases, runs, name):
    with open(os.path.join(runs, name + ".log"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("FAILED host.run_case: planted\n")


def no_log(cases, runs, name):
    os.remove(os.path.join(runs, name + ".log"))


def empty_log(cases, runs, name):
    with open(os.path.join(runs, name + ".log"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n")


def pass_line_not_last(cases, runs, name):
    """The log's PASS line kept, and a line after it: the check reads the log's last line, not any line."""
    with open(os.path.join(runs, name + ".log"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write("planted: a line after run_case's PASS line\n")


def unreadable(file):
    def plant(cases, runs, name):
        with open(os.path.join(runs, name, file), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("{ planted: not JSON\n")
    return plant


def order_late(report):
    """The order's write landed a frame after the first update's began: each bracket inside its window still."""
    ops = report["learner"]["ops"]
    ops[0]["next_index_after"] = next(o for o in ops[1:] if o["op"] == "update")["next_index_before"] + 1


# Each reason `check_run` gives, by the plant that gives it alone (or with the reasons it cannot be given without):
# (form, run, plant, the format strings of its reasons in `check_run`'s order, a text the first reason holds). The
# short form keeps every run's records; the full form's held runs keep the box's hashes and kept records alone, so
# the reasons of that path are planted there. Two reasons are planted in the model's expectation, each the half of a
# condition that no file of the card's reaches alone: the replay's list (the card's half is planted beside it), and
# the flags on the records' path, where a record's flags are in its hash (the box's flags are planted beside it).
RUN_PLANTS = {
    "no report.json": ("short", "s-frozen", removed("report.json"),
                       ["NOT RUN or its files unreadable: no report.json"], ""),
    "the run ended at its deadline": ("short", "s-frozen", in_report(lambda x: x.update(deadline="planted")),
                                      ["the run ended %s"], "deadline"),
    "the run refused": ("short", "s-frozen", in_report(lambda x: x.update(refused={"name": "PLANTED"})),
                        ["the run ended %s"], "refused PLANTED"),
    "the run's records refused": ("short", "s-frozen",
                                  in_report(lambda x: x.update(records_refused={"name": "PLANTED"})),
                                  ["the run ended %s"], "refused PLANTED"),
    "the run failed": ("short", "s-frozen", in_report(lambda x: x.update(failed="planted")),
                       ["the run ended %s"], "failed"),
    "the device's close failed": ("short", "s-frozen", in_report(lambda x: x.update(close_failed="planted")),
                                  ["the run ended %s"], "close_failed"),
    "report.json's records one short": ("short", "s-frozen", in_report(lambda x: x.update(records=x["records"] - 1)),
                                        ["report.json says %r records of %d"], ""),
    "the run's records one short": ("short", "s-frozen",
                                    in_report(lambda x: x["run"].update(records=x["run"]["records"] - 1)),
                                    ["report.json says %r records of %d"], ""),
    "no PASS line": ("short", "s-frozen", no_pass_line, ["its log does not end with run_case's PASS line"], ""),
    "report.json unreadable": ("short", "s-frozen", unreadable("report.json"),
                               ["NOT RUN or its files unreadable: no report.json"], ""),
    "no log": ("short", "s-frozen", no_log, ["its log does not end with run_case's PASS line"], ""),
    "an empty log": ("short", "s-frozen", empty_log, ["its log does not end with run_case's PASS line"], ""),
    "the PASS line not the log's last": ("short", "s-frozen", pass_line_not_last,
                                         ["its log does not end with run_case's PASS line"], ""),
    "a recording read back otherwise": ("short", "s-frozen", in_report(
        lambda x: x["replay"]["read_back_sha256"].__setitem__(0, "0" * 64)),
        ["its replay read back is not its list's for every recording"], ""),
    "the expectation's replay list otherwise": ("short", "s-frozen", in_expectation(
        lambda x: x["replay_sha256"].__setitem__(0, "0" * 64)),
        ["its replay read back is not its list's for every recording"], ""),
    "the guard": ("short", "s-frozen", in_report(lambda x: x["replay"].update(guard_intact=False)),
                  ["its replay's guard is not intact"], ""),
    "the guard not reported": ("short", "s-frozen", in_report(lambda x: x["replay"].pop("guard_intact")),
                               ["its replay's guard is not intact"], ""),
    "one record changed": ("short", "s-frozen", in_records("records.bin", 4000, 3), ["DIFFERENT: %s"],
                           '{"record": 4000, "field": "score"'),
    "the expectation's flags": ("short", "s-frozen", in_expectation(lambda x: x.update(flags=1)),
                                ["flags %r seen where the model's are %r"], "flags 0 seen where the model's are 1"),
    "the box's hash": ("full", "f-frozen-p0", in_hashes(lambda x: x.update(sha256="0" * 64)),
                       ["DIFFERENT by the box's hashes"], ""),
    "the box's block hash": ("full", "f-frozen-p0", in_hashes(lambda x: x["blocks"].__setitem__(0, "0" * 64)),
                             ["DIFFERENT by the box's hashes"], ""),
    "the box's coreutils hash": ("full", "f-frozen-p0", in_hashes(lambda x: x.update(sha256_coreutils="0" * 64)),
                                 ["DIFFERENT by the box's hashes"], ""),
    "the box's record count": ("full", "f-frozen-p0", in_hashes(lambda x: x.update(records=x["records"] - 1)),
                               ["DIFFERENT by the box's hashes"], ""),
    "the box's hashes missing": ("full", "f-frozen-p0", removed("hashes.json"),
                                 ["DIFFERENT by the box's hashes", "flags %r seen where the model's are %r"],
                                 "DIFFERENT by the box's hashes"),
    "the box's hashes unreadable": ("full", "f-frozen-p0", unreadable("hashes.json"),
                                    ["DIFFERENT by the box's hashes", "flags %r seen where the model's are %r"],
                                    "DIFFERENT by the box's hashes"),
    "the kept head missing": ("full", "f-frozen-p0", removed("head.bin"),
                              ["its kept records could not be read: %s", "its %s differ from the model's first at %r",
                               "its %s differ from the model's first at %r"], ""),
    "the box's flags": ("full", "f-frozen-p0", in_hashes(lambda x: x.update(flags=1)),
                        ["flags %r seen where the model's are %r"], "flags 1 seen where the model's are 0"),
    "the kept reads missing": ("full", "f-frozen-p0", removed("reads.bin"),
                               ["its kept records could not be read: %s", "its %s differ from the model's first at %r",
                                "its %s differ from the model's first at %r"], ""),
    "one kept read changed": ("full", "f-frozen-p0", in_records("reads.bin", 5, 3),
                              ["its %s differ from the model's first at %r"], "its reads differ"),
    "one head record changed": ("full", "f-frozen-p0", in_records("head.bin", 5, 3),
                                ["its %s differ from the model's first at %r"], "its first 64 records differ"),
    "a kept read out of its place": ("full", "f-frozen-p0", in_records("reads.bin", 0, 0),
                                     ["its %s differ from the model's first at %r", "its reads refused, %s: %s"],
                                     "its reads differ"),
    # The two runs `compare` leaves out of the part's read-back map and flags (VEW's item 3): each is held by its own
    # check, its read back and its flags, and fails the day by its own line.
    "s-changed's read back": ("short", "s-changed", in_report(
        lambda x: x["replay"]["read_back_sha256"].__setitem__(0, "0" * 64)),
        ["its replay read back is not its list's for every recording"], ""),
    "s-changed's flags": ("short", "s-changed", in_expectation(lambda x: x.update(flags=1)),
                          ["flags %r seen where the model's are %r"], "flags 0 seen where the model's are 1"),
    "v1.0's learner's read back": ("full", "f-learner0-p0", in_report(
        lambda x: x["replay"]["read_back_sha256"].__setitem__(0, "0" * 64)),
        ["its replay read back is not its list's for every recording"], ""),
    "v1.0's learner's flags": ("full", "f-learner0-p0", in_expectation(lambda x: x.update(flags=1)),
                               ["flags %r seen where the model's are %r"], "flags 0 seen where the model's are 1"),
}


def as_pattern(template):
    """A `why.append`'s format string as a pattern its reasons match whole."""
    text = re.escape(template)
    for mark in ("%s", "%r", "%d"):
        text = text.replace(mark, ".*")
    return re.compile(text + r"\Z", re.DOTALL)


def why_templates():
    """The format string of every `why.append` in `hw/ew/e2w.py`'s `check_run`, in its order."""
    tree = ast.parse(textwrap.dedent(inspect.getsource(e2w.check_run)))
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "append" and \
                isinstance(node.func.value, ast.Name) and node.func.value.id == "why":
            arg = node.args[0]
            out.append((arg.left if isinstance(arg, ast.BinOp) else arg).value)
    return out


def test_ew_e2w_card_every_reason_check_run_gives_has_its_plant():
    """C15's coverage: the reasons the plants give are every `why.append` of `check_run`, none left without a plant."""
    templates = why_templates()
    planted = sorted({t for v in RUN_PLANTS.values() for t in v[3]})
    print("EW E2W card, check_run's %d reasons, each planted: %s" % (len(templates), planted))
    assert len(templates) == 12 and sorted(set(templates)) == planted


LEFT_OUT = {"short": ["s-changed"], "full": ["f-learner0-p0"]}


def test_ew_e2w_card_the_runs_left_out_of_the_parts_read_back_and_flags_would_add_nothing_to_them(short_day,
                                                                                                    full_day):
    """Limit 9's argument for `compare`'s `r["model"] in MODELS` (VEW2's M10 and M11), its premise held on both small
    days. The runs it leaves out are v1.0's learner and s-changed, and no other. For every recording of the layout's
    listing that such a run replays, the models' runs read back that recording, and the same hash. The flags its
    expectation holds are among the models' runs' flags. A card run that is not so fails its own check before the part
    is made (C15's four plants on these runs). So adding these runs to the map and the flags, as M10 and M11 do,
    changes neither on a day whose runs all pass. On a day where one fails, the day FAILs first. No test can tell M10
    or M11 from the code, and limit 9 names them."""
    for form, the_day in (("short", short_day), ("full", full_day)):
        cases, _data, runs, _c, _l = the_day
        lay, _info = e2w.layout_of_folder(cases, form)
        listing = {e["file"] for e in lay["listing"]}
        kept, flags, out = {}, 0, []
        for r in K2.read_order(cases, form):
            model = e2w.model_of(r)
            rep = K2.read_json(os.path.join(cases, r["case"], "replay.json"))
            back = K2.read_json(os.path.join(runs, r["name"], "report.json"))["replay"]["read_back_sha256"]
            exp = K2.read_json(os.path.join(cases, "expect", r["name"] + ".json"))
            pairs = dict((x["file"], h) for x, h in zip(rep["recordings"], back) if x["file"] in listing)
            if model in e2w.MODELS:
                for file, h in pairs.items():
                    kept.setdefault(file, h)
                flags |= exp["flags"]
            else:
                out.append((r["name"], pairs, exp["flags"]))
        print("EW E2W card, %s: left out %r, each recording of the listing it replays %r" % (
            form, [n for n, _p, _f in out], [len(p) for _n, p, _f in out]))
        assert [n for n, _p, _f in out] == LEFT_OUT[form], form
        for name, pairs, f in out:
            assert pairs and all(kept.get(file) == h for file, h in pairs.items()), (form, name)
            assert f | flags == flags, (form, name, f, flags)


@pytest.fixture(scope="module")
def planted(short_day, full_day, tmp_path_factory):
    """A copy of each small form's day for C15, each plant's files put back after it."""
    return dict((form, copied(the_day, tmp_path_factory.mktemp("ew-e2w-planted-" + form)))
                for form, the_day in (("short", short_day), ("full", full_day)))


def kept_files(cases, runs, name):
    """Every file a plant on the run may change, and its bytes."""
    out = {}
    for path in (os.path.join(runs, name + ".log"), os.path.join(cases, "expect", name + ".json")):
        out[path] = K2.read_bytes(path)
    for file in os.listdir(os.path.join(runs, name)):
        out[os.path.join(runs, name, file)] = K2.read_bytes(os.path.join(runs, name, file))
    return out


def put_back(files):
    for path, data in files.items():
        K2.write_bytes(path, data)


@pytest.mark.parametrize("plant", sorted(RUN_PLANTS))
def test_control_comparison_rules__ew_e2w_card_c15_each_check_of_a_run_planted_alone_is_its_reason_and_fails_the_day(
        plant, planted):
    """Control C15 (VEW's finding, 2026-12-10): each check of `check_run`, planted alone in a copy of a small form's
    day. The run's check gives that reason and no other (or, where one reason cannot come alone, the ones named), and
    `compare` FAILs the day with the run's own line among the lines it counts as failing."""
    form, name, plant_fn, want, holds = RUN_PLANTS[plant]
    cases, data, runs = planted[form]
    r = [x for x in K2.read_order(cases, form) if x["name"] == name][0]
    files = kept_files(cases, runs, name)
    try:
        plant_fn(cases, runs, name)
        got = e2w.check_run(cases, runs, r, data)
        code, lines = judged(cases, runs, form, data)
        failed = failed_of(runs, form)
    finally:
        put_back(files)
    print("CONTROL EW C15, %s: %s | %s" % (plant, e2w.run_line(got), lines[-1]))
    assert len(got["why"]) == len(want) and all(as_pattern(t).match(w) for t, w in zip(want, got["why"])), got["why"]
    assert holds in got["why"][0], got["why"]
    assert code == 1 and lines[-1] == "== E2W VERDICT %s: FAIL" % form
    assert e2w.run_line(got) in failed, failed
    assert e2w.check_run(cases, runs, r, data)["ok"], "the run's files put back"


ORDER_PLANTS = {
    "the order landed after the first update's naming": (
        order_late, "   s-learner: the order(2), taken, landed by next index ", ": NOT before its naming"),
    "lrn_order at the end not the model's": (
        lambda x: x["learner"]["end"].update(lrn_order=1),
        "   s-learner the order's rows at the end: lrn_order 1, lrn_cap_order 2 where the model's are 2 and 2: NOT the "
        "model's", ""),
}


@pytest.mark.parametrize("plant", sorted(ORDER_PLANTS))
def test_control_comparison_rules__ew_e2w_card_c15_each_of_the_orders_two_lines_planted_alone_fails_the_day(plant,
                                                                                                         planted):
    """C15 on the learn run's two lines of the order (`order_line`, `order_registers_line`): each planted alone in
    s-learner's report.json, every operation's bracket inside its window still, is the one line the day fails by."""
    fn, head, tail = ORDER_PLANTS[plant]
    cases, data, runs = planted["short"]
    exp = K2.read_json(os.path.join(cases, "expect", "s-learner.json"))
    files = kept_files(cases, runs, "s-learner")
    try:
        in_report(fn)(cases, runs, "s-learner")
        report = K2.read_json(os.path.join(runs, "s-learner", "report.json"))
        code, lines = judged(cases, runs, "short", data)
        failed = failed_of(runs, "short")
    finally:
        put_back(files)
    print("CONTROL EW C15, %s: %s" % (plant, failed))
    assert inside_windows(report["learner"]["ops"], exp["windows"]), "the plant moves no bracket out of its window"
    assert code == 1 and len(failed) == 1 and failed[0].startswith(head) and failed[0].endswith(tail), failed


def test_control_comparison_rules__ew_e2w_card_c15_a_reads_line_that_fails_fails_the_day(copy, monkeypatch):
    """C15 on the reads' line (E2K's `reads_lines`), which no file of a day fails alone: a read that is not the
    stream's is first a run that is not its expectation's, and its run's line fails before it. E2K's function stands
    in, its lines with one failing line more; the day FAILs by that line alone, and the part is not made."""
    cases, data, runs = copy
    real = K2.reads_lines

    def failing(*args):
        ls, _b = real(*args)
        return ls + ["== E2K READS named: planted"], "== E2K READS named: planted"
    monkeypatch.setattr(K2, "reads_lines", failing)
    code, lines = judged(cases, runs, "short", data)
    print("CONTROL EW C15, a reads line that fails: %s" % failed_of(runs, "short"))
    assert code == 1 and failed_of(runs, "short") == ["== E2W READS named: planted"]
    assert line(lines, "== E2W PART:") == "== E2W PART: NOT RUN: a line above failed"


def inside_windows(ops, windows):
    return len(ops) == len(windows) and all((lo is None or lo <= o["next_index_before"]) and
                                            (hi is None or o["next_index_after"] <= hi)
                                            for o, (lo, hi) in zip(ops, windows))


# ------------------------------------------------------------ the fields the card's part is held to (VEW's W9 to W11)

# An entry's keys the judge does not compare field by field: the entry's own name, by which the two parts' entries
# are paired and their lists compared whole.
ENTRY_NAMES = ("model", "g")
# A part's keys the judge does not compare: the plan's and the experiment's own, which `evaluate` copies from them on
# the card's part and the software's alike and `not_as_stated` holds to the plan, and the entries, compared one by one.
PART_NOT_COMPARED = ("A", "B", "amplitude", "block_trials", "blocks", "change", "count_bits", "delay", "entries", "guard",
                     "held_block", "law", "law_frac_bits", "length", "m", "m_cal", "n", "name", "named", "order",
                     "peak_offsets", "pfa", "probe_stretch", "profile", "rate_floor", "rate_label", "resets", "seed",
                     "spacing", "spec_sha256", "stage", "start", "taps", "training_end", "update_frames", "white")


def test_ew_e2w_card_the_keys_the_judge_holds_are_every_key_of_the_part_but_those_named(short_day):
    """ENTRY_KEYS is every key an entry of the part can carry, an unmade entry's among them, but its name; PART_KEYS
    is every key of the part but those named above. A key the part gains, or one taken off either tuple, fails here."""
    part = _parts["short"]["part"]
    entries = part["entries"] + [W2.unmade_entry(dict(W2.find(part, "whitening", W2.NAMED_T)))]
    keys = set()
    for e in entries:
        keys |= set(e)
    assert len(set(e2w.ENTRY_KEYS)) == len(e2w.ENTRY_KEYS) and len(set(e2w.PART_KEYS)) == len(e2w.PART_KEYS)
    assert sorted(e2w.ENTRY_KEYS) == sorted(keys - set(ENTRY_NAMES))
    assert not set(PART_NOT_COMPARED) & set(e2w.PART_KEYS)
    assert sorted(set(e2w.PART_KEYS) | set(PART_NOT_COMPARED)) == sorted(part)
