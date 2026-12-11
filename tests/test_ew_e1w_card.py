"""EW: the card's side of E1W (hw/ew/e1w.py) on E1F's small day, the card the first size's stand-in, and the judge's
controls (docs/host/ew.md, "E1W's card day").

THE SMALL DAY: both forms of E1F's small plan (tests/test_e1f_card.py's: 8 trials of training, H = 1,536, B = 7,680,
L = 8,704, the commit at 1,408, the probe its 128 records, 96 calibration reads and 8 test trials) under E1W's seeds,
with EW's layout (the order 2 first in every learner script). Their cases with E1W's own software part of each (the
full form's with its second pass at order 0), the model's expectations, and every run of each form through
host.run_case and the stand-in (a learner run on hw/ew/order.py's `OrderResetCard`, with `--order-max 2`). The
statistics' floor of crossings is lowered to 1 for the whole module (E2C's `floor`). At the small plan E1W's verdict is
FAIL for the card's part and the software's alike (the plan is not a stated form); the judge holds the two equal.

What a PASS here says: the cases, the expectations, the box's path and the judge agree with each other and with the
model's own run (`model.run.learning`), on a small plan. Nothing about the card: the stand-in is the model.
"""
import os
import shutil

import pytest

from model import learner as ML
from model import records as MR
from model import run as MRun

import test_e2c_support as ES
import test_ew_e1w as W1

from hw.e0c import pieces as P0
from hw.e2c import e2c as X
from hw.ew import e1w
from hw.ew import ew as EW
from hw.ew import order as O

QUIET = (lambda line: None)
SEEDS = {"short": W1.SHORT_SEED, "full": W1.FULL_SEED}


def plan(form):
    return W1.E1F.make_plan("small", 8, 96, 8, SEEDS[form], delay=384, guard=32, probe=128)


def small(form):
    return EW.check_layout_e1w(EW.layout_e1w(plan(form), form))


def software(lay):
    """E1W's software part of a small layout's plan, by E1W's own measure and evaluate, at the lowered floor."""
    with ES.floor():
        return e1w.software_part(lay["plan"], committed=W1.E1F.own_digest(lay["plan"]),
                                 second=W1.ORDER0_HOW[lay["form"]])


@pytest.fixture(scope="module", autouse=True)
def floor():
    with ES.floor():
        yield


@pytest.fixture(scope="module")
def day(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("ew-e1w-day"))
    layouts = {"short": small("short"), "full": small("full")}
    e1w.cases(folder, layouts, dict((form, software(lay)) for form, lay in layouts.items()))
    for form in ("short", "full"):
        e1w.expect(folder, form, out=QUIET)
        e1w.standin_day(folder, form)
    return folder


@pytest.fixture
def copy(day, tmp_path):
    out = str(tmp_path / "day")
    shutil.copytree(day, out)
    return out


def judged(folder, form, e1w_judge=True):
    lines = []
    code = e1w.compare(folder, os.path.join(folder, "runs"), form, out=lines.append, e1w=e1w_judge)
    return code, lines


def verdict(lines):
    return [line for line in lines if line.startswith("== E1W CARD VERDICT")][0]


def line(lines, head):
    got = [x for x in lines if x.startswith(head)]
    assert len(got) == 1, (head, got)
    return got[0]


def failed_of(folder, form="short"):
    """The lines the judge counted as failing, as its own record of the day keeps them (card-e1w-<form>.json)."""
    return e1w.read_json(os.path.join(folder, "runs", "card-e1w-%s.json" % form))["failed"]


def test_ew_e1w_card_the_small_layouts_are_e1fs_with_the_order_first():
    lay = small("short")
    assert (lay["H"], lay["B"], lay["L"]) == (1536, 7680, 8704) and lay["plan"]["commit"] == 1408
    assert lay["script"] == [{"op": "order", "arg": 2, "after": 0}, {"op": "update", "arg": 1024, "after": 0},
                             {"op": "commit", "arg": 1408, "after": 1312}]
    assert lay["windows"] == [[0, 1024], [0, 1024], [1280, 1408]] and lay["intended"] == [None] * 3
    assert lay["moved"]["script"][0] == {"op": "order", "arg": 2, "after": 0}


@pytest.mark.parametrize("form", ["short", "full"])
def test_ew_e1w_card_the_small_day_through_the_stand_in_passes_every_check(day, form):
    code, lines = judged(day, form)
    print("EW E1W card, the small %s form on the stand-in:\n%s" % (form, "\n".join(
        x for x in lines if not x.startswith("   tap"))))
    assert code == 0 and verdict(lines) == "== E1W CARD VERDICT %s: PASS" % form, verdict(lines)
    runs = [x for x in lines if x.startswith("== E1W RUN ")]
    assert len(runs) == (3 if form == "short" else 8) and all(": IDENTICAL, " in x for x in runs)
    learner = "s-learner" if form == "short" else "f-learner-p0"
    ops = [x for x in lines if x.startswith("   %s op " % learner)]
    assert len(ops) == 3 and all("inside" in x and "NOT" not in x for x in ops)
    assert ops[0].startswith("   %s op 0 order(2): taken, the model's taken; bracket [" % learner)
    assert line(lines, "   %s: the order(2) landed by next index " % learner).endswith(
        ": the order in force at its naming")
    assert "   %s the order's rows at the end: lrn_order 2, lrn_cap_order 2, the model's" % learner in lines
    assert "   %s registers at the end: 20 of 20 the model's" % learner in lines
    assert "== E1W BLANK %s: records 0 to 1407 each epoch 0, flags 0, score 0: the blank set's" % learner in lines
    assert line(lines, "== E1W PROBE %s:" % learner).startswith(
        "== E1W PROBE %s: records 1408 to 1535: the windows rank 64; the set solved from the card's own score words is "
        "the model's named set at all 64 taps" % learner)
    assert sum(1 for x in lines if x.startswith("== E1W READS ") and "each the continuous stream's" in x) == 2
    assert "== E1W JUDGE: every field of the part the software part's; E1W's verdict FAIL, the software's" in lines
    assert line(lines, "== E1W JUDGE OUTPUT:").startswith("== E1W JUDGE OUTPUT: E1W's judge (tests/test_ew_judge.py) "
                                                         "on the card's part printed its output on the software part "
                                                         "byte for byte, ")
    if form == "short":
        assert line(lines, "== E1W CONTROL s-moved:").startswith("== E1W CONTROL s-moved: SEEN: different from "
                                                                 "s-learner's model first at record 1408, score")
    else:
        part = e1w.read_json(os.path.join(day, "software-full.json"))
        assert part["order0"]["how"] == "second pass" and part["order0"]["equal_to_from_d"] is True


def test_ew_e1w_card_the_learners_expectation_is_model_run_learning_on_the_continuous_stream(day):
    """The expectation's learner run is hw/ew/order.py's loop; here it is `model.run.learning`, the model's own run,
    over the continuous stream, the script at its placements."""
    lay, info = e1w.layout_of_folder(day, "short")
    noise, _train, _held = X.continuous(lay)
    recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in noise), lay["schedule"], lay["L"],
                                                    e1w.K1.blank_blob(), O.model_script(lay["script"]),
                                                    lay["update_frames"], lay["count_bits"])
    exp = e1w.read_json(os.path.join(day, "expect", "s-learner.json"))
    assert e1w.sha(b"".join(MR.pack("score", r) for r in recs)) == exp["sha256"]
    assert [o for _i, _op, _arg, o in outcomes] == exp["outcomes"] == [None] * 3
    assert e1w.blob_hash(learner.updates[-1]["blob"]) == info["named_sha256"]
    assert learner.order_in_force == exp["end"]["lrn_order"] == 2 and exp["updates"][0]["order"] == 2


def test_ew_e1w_card_leaving_e1ws_judge_out_fails_the_verdict_by_name(day):
    code, lines = judged(day, "short", e1w_judge=False)
    assert code == 1 and verdict(lines) == "== E1W CARD VERDICT short: FAIL: == E1W JUDGE: NOT RUN: not asked for"


# ------------------------------------------------------------------ the controls

class OrderIgnored(ML.Learner):
    """A fabric that takes the order's write and keeps whitening by 0: lrn_order reads 0 and its set is v1.0's."""

    def order(self, p):
        return None


def test_ew_e1w_card_control_a_fabric_that_keeps_the_order_0_is_different_at_the_commit(copy):
    """Control: the fabric takes lrn_order's write and does not whiten. The model predicts, before the run, the first
    record at which that run differs from the canonical one, the commit's, in the score; the judge names it, and the
    order's rows at the end, lrn_order 0."""
    lay, _info = e1w.layout_of_folder(copy, "short")
    r = [x for x in X.read_order(copy, "short") if x["name"] == "s-learner"][0]
    sched = e1w.read_json(os.path.join(copy, r["case"], "schedule.json"))
    runs = []
    for cls in (ML.Learner, OrderIgnored):
        out = bytearray()
        e1w.model_run(lay, lay["L"], sched, lay["script"], [o["after"] for o in lay["script"]], out.extend,
                      learner_class=cls)
        runs.append(bytes(out))
    want = X.first_difference(runs[1], runs[0])
    print("EW E1W card, a fabric that keeps the order 0: the model predicts, before the run, %s" % want)
    assert want is not None and (want["record"], want["field"]) == (lay["plan"]["commit"], "score"), want
    shutil.rmtree(os.path.join(copy, "runs", "s-learner"))
    assert e1w.run(copy, r, os.path.join(copy, "runs", "s-learner"), learner_class=OrderIgnored) == 0
    code, lines = judged(copy, "short")
    head = line(lines, "== E1W RUN s-learner:")
    rows = line(lines, "   s-learner the order's rows at the end:")
    print("EW E1W card, a fabric that keeps the order 0: %s\n%s" % (head, rows))
    assert code == 1 and head.startswith("== E1W RUN s-learner: DIFFERENT: ") and \
        "'record': %d, 'field': 'score'" % want["record"] in head, head
    assert rows == "   s-learner the order's rows at the end: lrn_order 0, lrn_cap_order 2 where the model's are 2 " \
                   "and 2: NOT the model's", rows


def test_ew_e1w_card_control_one_record_of_the_learners_run_changed_is_named_at_that_record(copy):
    """One score of the learner's run raised by one, in the probe's stretch: DIFFERENT at that record, in the score,
    through EW's remake of the learner's run."""
    path = os.path.join(copy, "runs", "s-learner", "records.bin")
    raw = bytearray(e1w.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(raw, 1500 * P0.RECORD_BYTES))
    fields[3] += 1
    P0.RECORD.pack_into(raw, 1500 * P0.RECORD_BYTES, *fields)
    e1w.write_bytes(path, bytes(raw))
    code, lines = judged(copy, "short")
    head = line(lines, "== E1W RUN s-learner:")
    print("EW E1W card, one record changed: %s | %s" % (head, verdict(lines)))
    assert code == 1 and head.startswith("== E1W RUN s-learner: DIFFERENT: ") and \
        "{'record': 1500, 'field': 'score', 'card': %d, 'model': %d}" % (fields[3], fields[3] - 1) in head, head


def test_ew_e1w_card_control_the_moved_run_the_learners_own_is_not_seen(copy):
    shutil.copyfile(os.path.join(copy, "runs", "s-learner", "records.bin"),
                    os.path.join(copy, "runs", "s-moved", "records.bin"))
    code, lines = judged(copy, "short")
    said = line(lines, "== E1W CONTROL s-moved:")
    print("EW E1W card, the moved run's records the learner's: %s" % said)
    assert code == 1 and said.startswith("== E1W CONTROL s-moved: NOT SEEN"), said
    # s-moved's own run line fails too (its records are not its expectation's), so the code alone cannot say that the
    # control's line is counted (VEW's W12): the judge's record of what failed must hold it.
    assert said in failed_of(copy), "the verdict fails by the control's own line"


def test_ew_e1w_card_control_the_judges_output_on_the_cards_part_not_the_softwares_fails_the_day(copy, monkeypatch):
    """A field of the card's part that the JUDGE line does not compare, but E1W's judge prints: the part's seed moved
    by one. The JUDGE line passes; the JUDGE OUTPUT line names the first line that differs, and not the code."""
    real = e1w.card_part

    def moved(*args, **kwargs):
        part = real(*args, **kwargs)
        part["seed"] += 1
        return part
    monkeypatch.setattr(e1w, "card_part", moved)
    code, lines = judged(copy, "short")
    said = line(lines, "== E1W JUDGE OUTPUT:")
    print("EW E1W card, the part's seed moved in the card's part: %s" % said)
    assert line(lines, "== E1W JUDGE:").startswith("== E1W JUDGE: every field of the part the software part's")
    assert code == 1 and said.startswith("== E1W JUDGE OUTPUT: NOT the software's: E1W's judge on the card's part: "
                                         "its output differs from its software output from line 2: "), said
    assert "seed %d" % (SEEDS["short"] + 1) in said and "it returned" not in said, said


def test_ew_e1w_card_control_a_field_e1w_adds_changed_in_the_cards_part_is_named(copy, monkeypatch):
    """The named update's law, E1W's field beside E1F's, moved by one in the card's part: the JUDGE line names it."""
    real = e1w.card_part

    def moved(*args, **kwargs):
        part = real(*args, **kwargs)
        part["law"] = [part["law"][0] + 1] + part["law"][1:]
        return part
    monkeypatch.setattr(e1w, "card_part", moved)
    code, lines = judged(copy, "short")
    said = line(lines, "== E1W JUDGE:")
    print("EW E1W card, the law moved by one in the card's part: %s" % said)
    assert code == 1 and said.startswith("== E1W JUDGE: NOT the software's: law [") and "law" in e1w.PART_KEYS, said


# ------------------------------------------------------------------ C15: each check of a run planted alone (VEW)

def edit_json(path, fn):
    x = e1w.read_json(path)
    fn(x)
    e1w.write_json(path, x)


def no_pass_line(folder, name):
    with open(os.path.join(folder, "runs", name + ".log"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("FAILED host.run_case: planted\n")


def no_log(folder, name):
    os.remove(os.path.join(folder, "runs", name + ".log"))


def pass_line_not_last(folder, name):
    """The log's PASS line kept, and a line after it: E1W reads the log's last line, as E2W does (VEW2's M15)."""
    with open(os.path.join(folder, "runs", name + ".log"), "a", encoding="utf-8", newline="\n") as fh:
        fh.write("planted: a line after run_case's PASS line\n")


def in_report(fn):
    return lambda folder, name: edit_json(os.path.join(folder, "runs", name, "report.json"), fn)


def order_late(report):
    """The order's write landed a frame after the first update's began: each bracket inside its window still."""
    ops = report["learner"]["ops"]
    ops[0]["next_index_after"] = next(o for o in ops[1:] if o["op"] == "update")["next_index_before"] + 1


# Each check of a run in `compare` that no other check sees, planted alone: (run, plant, the failing line's head, its
# tail). The flags are planted in the model's expectation: a record's flags are in its hash, so no change to the
# card's records makes the flags differ and the records not. The two plants of `ended` are its two halves.
NOT_ENDED = "; the run did not end with every record and its PASS line (its log does not end with run_case's PASS line)"
RUN_PLANTS = {
    "no PASS line": ("s-matched", no_pass_line, "== E1W RUN s-matched: IDENTICAL, ", NOT_ENDED),
    "no log": ("s-matched", no_log, "== E1W RUN s-matched: IDENTICAL, ", NOT_ENDED),
    "the PASS line not the log's last": ("s-matched", pass_line_not_last, "== E1W RUN s-matched: IDENTICAL, ",
                                         NOT_ENDED),
    "the run's records one short in report.json": (
        "s-matched", in_report(lambda x: x["run"].update(records=x["run"]["records"] - 1)),
        "== E1W RUN s-matched: IDENTICAL, ", "; the run did not end with every record and its PASS line (report.json "
                                             "says %d records of %d)"),
    "the expectation's flags": (
        "s-matched", lambda folder, name: edit_json(os.path.join(folder, "expect", name + ".json"),
                                                    lambda x: x.update(flags=1)),
        "== E1W RUN s-matched: IDENTICAL, ", "; flags 0x0 seen where the model's are 0x1"),
    "the order landed after the first update's naming": (
        "s-learner", in_report(order_late), "s-learner: the order(2), taken, landed by next index ",
        ": NOT before its naming"),
    "lrn_order at the end not the model's": (
        "s-learner", in_report(lambda x: x["learner"]["end"].update(lrn_order=1)),
        "s-learner the order's rows at the end: lrn_order 1, lrn_cap_order 2 where the model's are 2 and 2: NOT the "
        "model's", ""),
}


@pytest.mark.parametrize("plant", sorted(RUN_PLANTS))
def test_control_comparison_rules__ew_e1w_card_c15_each_check_of_a_run_planted_alone_is_the_one_line_the_day_fails_by(
        plant, copy):
    """Control C15 (VEW's finding, 2026-12-10): the run's ending (both halves), its flags, and the order's two lines,
    each planted alone in a copy of the small short day. The day FAILs, and the one line it counts as failing is the
    plant's: every other check of the day, E1W's judge on the card's reads among them, holds."""
    name, plant_fn, head, tail = RUN_PLANTS[plant]
    exp = e1w.read_json(os.path.join(copy, "expect", name + ".json"))
    if "%d" in tail:
        tail = tail % (exp["records"] - 1, exp["records"])
    plant_fn(copy, name)
    code, lines = judged(copy, "short")
    failed = failed_of(copy)
    print("CONTROL EW C15 E1W, %s: %s" % (plant, failed))
    if name == "s-learner":
        ops = e1w.read_json(os.path.join(copy, "runs", name, "report.json"))["learner"]["ops"]
        assert len(ops) == len(exp["windows"]) and all(
            (lo is None or lo <= o["next_index_before"]) and (hi is None or o["next_index_after"] <= hi)
            for o, (lo, hi) in zip(ops, exp["windows"])), "the plant moves no bracket out of its window"
    assert code == 1 and verdict(lines).startswith("== E1W CARD VERDICT short: FAIL: ")
    assert len(failed) == 1 and failed[0].startswith(head) and failed[0].endswith(tail), failed


# ------------------------------------------------------------------ the fields the card's part is held to (VEW's W10)

# A part's keys E1W's judge on the card's reads does not compare: the plan's and the experiment's own, which E1W's
# `evaluate` copies from them on the card's part and the software's alike and `not_as_stated` holds to the plan; and
# trainer_counts, E1's trainer on the model's own frames, which `card_part` takes from the model.
PART_NOT_COMPARED = ("A", "B", "amplitude", "commit", "count_bits", "d_matched", "delay", "guard", "labelled_windows",
                     "length", "n", "name", "named", "pfa", "probe_stretch", "profile", "rate_floor", "rate_label",
                     "reported", "seed", "sigma", "spacing", "spec_sha256", "taps", "trained_on", "trainer_counts",
                     "training_end", "update", "update_frames")


def test_ew_e1w_card_the_keys_the_judge_holds_are_every_key_of_the_part_but_those_named(day):
    """PART_KEYS is every key of E1W's part but those named above. A key the part gains, or one taken off the tuple,
    fails here."""
    part = e1w.read_json(os.path.join(day, "software-short.json"))
    assert len(set(e1w.PART_KEYS)) == len(e1w.PART_KEYS) and not set(PART_NOT_COMPARED) & set(e1w.PART_KEYS)
    assert sorted(set(e1w.PART_KEYS) | set(PART_NOT_COMPARED)) == sorted(part)
