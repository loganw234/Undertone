"""E3W: the card's side of stage E3 cast for the whitening learner, through every step on a small plan, the card the
first size's stand-in (EW's OrderReplayCard, hw/ew/order.py, and E3C's ReplayCard), and the judge's controls
(docs/host/e3w.md).

THE SMALL PLAN is the short form's coloured stream cut smaller, so that the gate runs it in minutes: the short form's
last 4 training blocks, its gap block and its first 10 held-out blocks (tests/test_e3w_experiment.py, `short_blocks`),
each cut into 8 recordings of 2,048 frames: 32 training, 8 in the gap, 80 held-out (the fewest the statistics'
resampling takes, 20 joins of four); E = 65,536, c = E + 8,192, H = E + 16,384, L = 245,760; n 640, m 1,920; the
order 2, the colour law's own; the short form's amplitude and seeds. Its rule 1 is its own digest. The statistics'
floor of crossings is lowered to 1 for this module alone, by E2C's `floor`, as E2K's and E2C's card tests of a small
plan do; the stated forms are judged at the floor of 100. Nothing here says how well the small plan's model finds:
its part is printed, and held to the card's, and nothing more.
The small form goes through every step the lead's day takes: its recordings written and its software part made (the
experiment's `learner_run` and `evaluate`), `cases`, `expect` (with the premise), the stand-in's runs through
hw/e0c/run_piece.py, host.run_case and hw/e3c/keep.py as hw/e3w/box_e3w.sh gives them, and `compare`.

What a PASS here says: the cases, the expectations, the box's path and the judge agree with each other and with the
model's own run, on a small plan. Nothing about the card: the stand-in is the model.
"""
import contextlib
import hashlib
import io
import os
import shutil

import pytest

import test_e3w_experiment as X    # first: it puts docs/studies/e3 on the import path, for e3prep
import test_e2c_support as S2

from model import learner as ML
from model import records as MR

import e3prep

from hw.e0c import pieces as P0
from hw.e3w import cut as W
from hw.e3w import e3w

RB = P0.RECORD_BYTES
SMALL_BLOCK = 2048
SPLIT = X.SHORT_RULE["block_frames"] // SMALL_BLOCK
TRAINING, GAP, HELD = 32, SPLIT, 80
CHANGED_FILE = "small/held_out-%03d.und" % (e3w.CHANGED_AT // SMALL_BLOCK)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "hw", "e3w", "box_e3w.sh")


@pytest.fixture(scope="module", autouse=True)
def floor():
    with S2.floor():
        yield


def small_rows(data):
    """The small plan's recordings, written under `data`, and their rows in the stream's order."""
    used, _figures = X.short_blocks()
    big = X.SHORT_RULE["use"]["training"]
    blocks = [("training", e) for e in used["training"][big - TRAINING // SPLIT:]] + \
        [("calibration", used["calibration"][X.SHORT_RULE["gap_calibration_block"]])] + \
        [("held_out", e) for e in used["held_out"][:HELD // SPLIT]]
    os.makedirs(os.path.join(data, "small"), exist_ok=True)
    rows, counts = [], {}
    for role, e in blocks:
        for q in range(SPLIT):
            x = e["x"][q * SMALL_BLOCK:(q + 1) * SMALL_BLOCK]
            n = counts.get(role, 0)
            counts[role] = n + 1
            name = "small/%s-%03d.und" % (role, n)
            with open(os.path.join(data, name), "wb") as f:
                f.write(e3prep.recording_bytes(x))
            rows.append({"file": name, "payload_sha256": hashlib.sha256(e3prep.payload(x)).hexdigest(), "role": role,
                         "n": n, "first": len(rows) * SMALL_BLOCK, "frames": SMALL_BLOCK})
    return rows


def small_made(data):
    """The small plan's rows, its `made` (plan, stream, schedule, its own committed digest) and its software part."""
    rows = small_rows(data)
    e = TRAINING * SMALL_BLOCK
    h = e + GAP * SMALL_BLOCK
    st = {"station": "small", "E": e, "c": e + X.RULE["learner_run"]["commit_after"], "H": h,
          "L": h + HELD * SMALL_BLOCK, "block": SMALL_BLOCK, "listing": None, "layout": dict(W.e3s_rule()["layout"]),
          "held_out": HELD, "training": TRAINING, "e3s_training": TRAINING}
    p = X.plan_of(st, X.SHORT_RULE["seeds"], "e3w-small", [2, 8, 32])
    sched = W.schedule(st, *X.SHORT_AMPLITUDE)
    committed = dict(zip(("sha256", "records"), MR.digest("truth", sched)))
    order = X.SHORT_RULE["order"]
    x = X.read_stretch(rows, data)
    head = x[:p["H"] + X.CORE_FRAMES]
    runs = {"v1": X.learner_run(p, 0, head, sched, committed), "named": X.learner_run(p, order, head, sched, committed)}
    held = X.add_pulses(x[p["H"]:], sched, p["H"])
    train_sched = [r for r in sched if r["index"] < p["update"]]
    x_train = X.add_pulses(x[:p["update"]], train_sched)
    part = X.evaluate(p, order, runs, held, x_train, train_sched, [r["payload_sha256"] for r in rows])
    made = {"plan": p, "stream": st, "schedule": sched, "committed": committed}
    return rows, made, part


def day(folder, **kw):
    """Every step of the small form's day; returns (cases folder, data folder, runs folder, the judge's exit, lines)."""
    data = os.path.join(folder, "data")
    rows, made, part = small_made(data)
    lay = e3w.layout("short", "small", X.SHORT_RULE["order"], rows, made)
    cases = os.path.join(folder, "cases")
    e3w.cases(cases, [lay], data, {"small": part})
    with contextlib.redirect_stdout(io.StringIO()):
        e3w.expect(cases, "short", data)
        runs = e3w.standin_day(cases, "short", data, **kw)
    code, lines = judged(cases, runs, data)
    return cases, data, runs, code, lines


def judged(cases, runs, data):
    lines = []
    code = e3w.compare(cases, runs, "short", data, out=lines.append)
    return code, lines


@pytest.fixture(scope="module")
def small_day(tmp_path_factory):
    return day(str(tmp_path_factory.mktemp("e3w-card-small")))


@pytest.fixture
def copy(small_day, tmp_path):
    """A copy of the small day's cases, recordings and runs, for a fault."""
    cases, data, runs, _c, _l = small_day
    out = {}
    for name, src in (("cases", cases), ("data", data), ("runs", runs)):
        out[name] = str(tmp_path / name)
        shutil.copytree(src, out[name])
    return out["cases"], out["data"], out["runs"]


def line(lines, head):
    got = [x for x in lines if x.startswith(head)]
    assert len(got) == 1, (head, got)
    return got[0]


# ------------------------------------------------------------------ the small form, PASS

def test_e3w_card_the_small_form_on_the_stand_in_is_every_line_the_models(small_day):
    _cases, _data, runs, code, lines = small_day
    print("E3W card, the small form on the stand-in:\n" + "\n".join(lines))
    assert code == 0 and lines[-1] == "== E3W VERDICT short: PASS", lines[-1]
    for name in ("s-w-learner", "s-v-learner", "s-matched", "s-changed"):
        assert line(lines, "== E3W RUN %s:" % name).endswith(": IDENTICAL, every record the model's; its kept reads and "
                                                             "head the model's; its replay read back its list's")
    for name, order in (("s-w-learner", 2), ("s-v-learner", 0)):
        ops = [x for x in lines if x.startswith("   %s op " % name)]
        assert len(ops) == 3 and all(", the model's taken; bracket" in x and "inside [" in x for x in ops), ops
        assert line(lines, "   %s registers at the end:" % name).endswith(" the model's") and \
            "NOT" not in line(lines, "   %s registers at the end:" % name)
        assert line(lines, "   %s the order:" % name) == (
            "   %s the order: %d written before the update's naming; lrn_order %d and lrn_cap_order 2 at the end, the "
            "model's" % (name, order, order))
        assert line(lines, "== E3W PROBE %s:" % name).endswith(
            "rank 64, exact on every record, the set the software part names at all 64 taps")
    for model, epoch in (("matched", 0), ("v1", 1), ("named", 1)):
        assert line(lines, "== E3W READS small %s:" % model) == \
            "== E3W READS small %s: %d reads, each the continuous stream's, epoch %d, flags 0" % (
                model, HELD * SMALL_BLOCK // 64, epoch)
    seen = line(lines, "== E3W CONTROL s-changed:")
    assert ": SEEN: one sample of %s changed" % CHANGED_FILE in seen and "as predicted" in seen, seen
    assert line(lines, "== E3W PART small:").startswith(
        "== E3W PART small: the experiment's part on the card's reads is the software part's, key for key")
    assert line(lines, "== E3W JUDGE:").startswith("== E3W JUDGE: the experiment's judge (tests/test_e3w_experiment.py) "
                                                   "on the card's parts printed its output on the software parts byte "
                                                   "for byte")
    kept = sorted(os.listdir(os.path.join(runs, "s-matched")))
    assert kept == ["hashes.json", "head.bin", "reads.bin", "records.bin", "records.sha256", "report.json",
                    "trace.json"], "the short form keeps every file"


# ------------------------------------------------------------------ the full form's runs, read from the cut

def test_e3w_card_the_full_forms_runs_are_the_cuts_and_the_box_keeps_the_learners_records():
    lays = [e3w.layout("full", s, X.committed_order(s)) for s in X.RULE["stations"]]
    runs = [r for lay in lays for r in lay["runs"]]
    assert len(runs) == 48
    for lay in lays:
        s = lay["station"]
        by = dict((r["name"], r) for r in lay["runs"])
        assert [r["name"] for r in lay["runs"]] == [x["name"] for x in W.runs(s, lay["order"])]
        assert by["%s-w-learner" % s]["script"] == "%s/script-w.json" % s and by["%s-w-learner" % s]["epoch"] == 0
        assert by["%s-w-p1" % s]["blob"] == "%s/named.blob" % s and by["%s-w-p1" % s]["epoch"] == 1
        assert by["%s-v-p3" % s]["blob"] == "%s/v1.blob" % s and by["%s-m-p0" % s]["blob"] == "matched.blob"
        ops, windows = lay["scripts"]["w"]
        assert [o["op"] for o in ops] == ["order", "update", "commit"] and ops[0]["arg"] == lay["order"]
        assert windows == [[0, 2097152], [0, 2097152], [2097408, 2105344]] and \
            [o["after"] for o in ops] == [0, 0, 2098432]
        assert lay["scripts"]["v"][0][0]["arg"] == 0
    assert e3w.box_records(lays) == (1321205760, 144506880)


def test_e3w_card_an_order_not_committed_or_a_form_without_its_station_is_refused():
    for form, station, order, name in (("full", "HDH", 3, "ORDER_SET"), ("full", "short", 2, "CASE_SET"),
                                       ("short", "HDH", 2, "CASE_SET"), ("long", "HDH", 1, "CASE_SET")):
        with pytest.raises(e3w.E3WRefusal) as e:
            e3w.layout(form, station, order)
        assert e.value.name == name, (form, station, order, e.value)


# ------------------------------------------------------------------ the judge's controls

def test_e3w_card_control_one_record_changed_is_different_and_the_part_is_not_run(copy):
    cases, data, runs = copy
    path = os.path.join(runs, "s-matched", "records.bin")
    raw = bytearray(e3w.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(raw, 4000 * RB))
    fields[3] += 1
    P0.RECORD.pack_into(raw, 4000 * RB, *fields)
    e3w.write_bytes(path, bytes(raw))
    code, lines = judged(cases, runs, data)
    print("E3W card C10, one record changed: %s | %s" % (line(lines, "== E3W RUN s-matched:"), lines[-1]))
    assert code == 1 and lines[-1] == "== E3W VERDICT short: FAIL"
    assert 'NOT AS IT MUST BE: DIFFERENT: {"record": 4000, "field": "score", "card": %d, "model": %d}' % (
        fields[3], fields[3] - 1) in line(lines, "== E3W RUN s-matched:")
    assert line(lines, "== E3W PART:") == "== E3W PART: NOT RUN: a line above failed"


def test_e3w_card_control_the_changed_runs_records_the_matched_runs_is_not_seen(copy):
    cases, data, runs = copy
    shutil.copyfile(os.path.join(runs, "s-matched", "records.bin"), os.path.join(runs, "s-changed", "records.bin"))
    code, lines = judged(cases, runs, data)
    print("E3W card C3 (c), the changed run's records the matched run's: %s" % line(lines, "== E3W CONTROL s-changed:"))
    assert code == 1 and line(lines, "== E3W CONTROL s-changed:").startswith("== E3W CONTROL s-changed: NOT SEEN")


def test_e3w_card_control_the_order_written_after_the_updates_naming_or_read_back_wrong_is_not_the_models(copy):
    cases, data, runs = copy
    path = os.path.join(runs, "s-w-learner", "report.json")
    report = e3w.read_json(path)
    good = e3w.read_json(path)
    ops = report["learner"]["ops"]
    ops[0]["next_index_after"] = ops[1]["next_index_before"] + 1
    e3w.write_json(path, report)
    code, lines = judged(cases, runs, data)
    late = line(lines, "   s-w-learner the order:")
    report = good
    report["learner"]["end"]["lrn_order"] = 1
    e3w.write_json(path, report)
    code2, lines2 = judged(cases, runs, data)
    wrong = line(lines2, "   s-w-learner the order:")
    print("E3W card, the order written late: %s\nE3W card, lrn_order read back 1: %s" % (late, wrong))
    assert code == 1 and "NOT the model's: the order's write is not made before the update's naming" in late
    assert code2 == 1 and "NOT the model's: lrn_order 1 where the model has 2" in wrong


class NoOrder(ML.Learner):
    """A fabric whose learner takes the order's write and whitens by nothing: the order stays 0."""

    def order(self, p):
        return None


def test_e3w_card_control_a_fabric_that_does_not_whiten_is_different_and_its_probe_solves_v1s_set(copy):
    cases, data, runs = copy
    r = [x for x in e3w.read_order(cases, "short") if x["name"] == "s-w-learner"][0]
    shutil.rmtree(os.path.join(runs, r["name"]))
    with contextlib.redirect_stdout(io.StringIO()):
        code, kept = e3w.box_run(cases, data, runs, r, "short", learner_class=NoOrder)
    code2, lines = judged(cases, runs, data)
    probe = line(lines, "== E3W PROBE s-w-learner:")
    print("E3W card, a fabric that does not whiten: run_case %d, keep %d; %s\n%s\n%s" % (
        code, kept, line(lines, "== E3W RUN s-w-learner:")[:160], line(lines, "   s-w-learner the order:"), probe))
    assert code == 0 and kept == 1 and code2 == 1
    assert "NOT AS IT MUST BE: DIFFERENT" in line(lines, "== E3W RUN s-w-learner:")
    assert "lrn_order 0 where the model has 2" in line(lines, "   s-w-learner the order:")
    assert ": NOT the model's set:" in probe


def test_e3w_card_control_one_named_read_moved_in_the_cards_part_is_not_the_software_part(copy, monkeypatch):
    cases, data, runs = copy
    real = e3w.card_part

    def moved(folder, lay, data_, card):
        named = card["reads"]["named"]
        top = max(named, key=lambda x: x["score"])
        card["reads"]["named"] = [dict(x, score=x["score"] - 10 ** 12) if x is top else x for x in named]
        return real(folder, lay, data_, card)
    monkeypatch.setattr(e3w, "card_part", moved)
    code, lines = judged(cases, runs, data)
    part = line(lines, "== E3W PART small:")
    print("E3W card, one named read moved in the card's part: %s" % part[:300])
    assert code == 1 and part.startswith("== E3W PART small: NOT the software's: it differs at") and \
        "named" in part.split("differs at", 1)[1], part


# ------------------------------------------------------------------ the box's script, read and never run

def box_text():
    with open(SCRIPT, encoding="utf-8") as f:
        return f.read()


def box_code():
    return [x for x in box_text().split("\n") if x.strip() and not x.lstrip().startswith("#")]


def test_e3w_card_the_box_script_hands_a_learn_run_its_order_max_and_refuses_before_any_run():
    lines = box_code()
    text = "\n".join(lines)
    learn = [x for x in lines if x.strip().startswith('learn="--learn')]
    assert len(learn) == 1 and '--order-max $(field "$d/piece.json" order_max)' in learn[0], learn
    runs = [x for x in lines if "python3 hw/e0c/run_piece.py" in x]
    assert len(runs) == 1 and '(cd "$H" && timeout 900 python3 hw/e0c/run_piece.py' in runs[0]
    assert "K=/data/undertone-r10/e3w" in text and "hw/e3c/keep.py" in text
    first_run = text.index("one \"$name\"")
    for refusal in ("no order file", "exists", "no image at", "the image is", "the tree's definition is",
                    "bytes free; the", "no run $name in", "are not each their SHA-256", "the manifest's check of",
                    "the manifest's control did not pass"):
        at = text.find(refusal)
        assert 0 <= at < first_run, refusal
    assert 'while read -r name case blob epoch kind script; do' in text
    assert 'if [ "$FORM" = full ] && [ "$kind" = load ]; then' in text
