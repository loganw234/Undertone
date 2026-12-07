"""E2K: the card's side of stage E2's noise-colour form through every step on a small plan, the card the first size's
stand-in (hw/e2k/standin.py), and the judge's controls (docs/model/e2k.md, "The card's side").

THE SMALL PLAN is E2C's small (tests/test_e2c_support.py: 96 calibration blocks and 8 test trials, so that each entry's
threshold at a false-alarm probability of 0.01 has its one crossing) with E2K's colour and recordings of 512 frames:
H = 8,704, B = 14,848, L = 15,872, 31 recordings. The statistics' floor of crossings is lowered to 1 for this module
alone, by E2C's `floor`, as E2C's and E1C's tests of a small plan do; the stated forms are judged at the floor of 100.
Each form goes through every step the lead's day takes: its recordings written and its software part made
(`test_e2k_drift.measure` and `evaluate`), `cases`, `expect` (with the premise), the stand-in's runs through
hw/e0c/run_piece.py, host.run_case and hw/e3c/keep.py as hw/e2k/box_e2k.sh gives them, and `compare`.

What a PASS here says: the cases, the expectations, the box's path and the judge agree with each other and with the
model's own run (`model.run.learning`), on a small plan. Nothing about the card: the stand-in is the model.
"""
import contextlib
import io
import os
import shutil
import types

import pytest

from model import inject
from model import learner as ML
from model import records as MR
from model import run as MRun
from model import source
from model.detector import Core
from model.refusal import Refusal

from host import fake, library

import test_e2c_support as S2
import test_e2k_drift as D

from hw.e0c import pieces as P0
from hw.e0c.kernel_model import _at
from hw.e2k import e2k, standin
from hw.e2k.errors import E2KRefusal
from hw.e3c import standin as E3S

RB = P0.RECORD_BYTES


def small_plan(form):
    return D.make_plan("small", 4, 96, 8, D.SHORT_SEED if form == "short" else D.FULL_SEED, held_block=512, delay=384,
                       guard=32)


@pytest.fixture(scope="module", autouse=True)
def floor():
    with S2.floor():
        yield


def day(folder, form):
    """Every step of a small form's day; returns (cases folder, data folder, runs folder, the judge's exit, lines)."""
    p = small_plan(form)
    data = os.path.join(folder, "data")
    os.makedirs(data, exist_ok=True)
    listing = D.small_listing(data, p)
    part = D.evaluate(p, D.measure(p, data, listing, committed=D.E2.own_digest(p, D.schedule_for(p))))
    lay = e2k.layout(p, form, listing)
    cases = os.path.join(folder, "cases")
    e2k.cases(cases, lay, data, part)
    with contextlib.redirect_stdout(io.StringIO()):
        e2k.expect(cases, form, data)
        runs = e2k.standin_day(cases, lay, data)
    code, lines = judged(cases, runs, form, data)
    return cases, data, runs, code, lines


def judged(cases, runs, form, data):
    lines = []
    code = e2k.compare(cases, runs, form, data, out=lines.append)
    return code, lines


@pytest.fixture(scope="module")
def short_day(tmp_path_factory):
    return day(str(tmp_path_factory.mktemp("e2k-card-short")), "short")


@pytest.fixture(scope="module")
def full_day(tmp_path_factory):
    return day(str(tmp_path_factory.mktemp("e2k-card-full")), "full")


@pytest.fixture
def copy(short_day, tmp_path):
    """A copy of the short day's cases, recordings and runs, for a fault."""
    cases, data, runs, _c, _l = short_day
    out = {}
    for name, src in (("cases", cases), ("data", data), ("runs", runs)):
        out[name] = str(tmp_path / name)
        shutil.copytree(src, out[name])
    return out["cases"], out["data"], out["runs"]


def line(lines, head):
    got = [x for x in lines if x.startswith(head)]
    assert len(got) == 1, (head, got)
    return got[0]


# ------------------------------------------------------------------ both forms, PASS

def test_e2k_card_the_short_form_on_the_stand_in_is_every_line_the_models(short_day):
    _cases, _data, runs, code, lines = short_day
    print("E2K card, the small short form on the stand-in:\n" + "\n".join(
        x for x in lines if not x.startswith(("   s-learner op", "   tap"))))
    assert code == 0 and lines[-1] == "== E2K VERDICT short: PASS", lines[-1]
    for name in ("s-learner", "s-frozen", "s-whitened", "s-changed"):
        assert line(lines, "== E2K RUN %s:" % name).endswith(": IDENTICAL, every record the model's; its kept reads and "
                                                             "head the model's; its replay read back its list's")
    ops = [x for x in lines if x.startswith("   s-learner op ")]
    assert len(ops) == 34 and all(", the model's taken; bracket" in x and "inside [" in x for x in ops)
    assert line(lines, "   s-learner registers at the end:") == "   s-learner registers at the end: 20 of 20 the model's"
    assert "the set solved from the card's own score words is the model's named set at all 64 taps" in \
        line(lines, "== E2K PROBE s-learner:")
    for model, epoch in (("named", 16), ("frozen", 0), ("whitened", 0)):
        assert line(lines, "== E2K READS %s:" % model) == \
            "== E2K READS %s: 112 reads, each the continuous stream's, epoch %d, flags 0" % (model, epoch)
    seen = line(lines, "== E2K CONTROL s-changed:")
    assert ": SEEN: one sample of e2k-small-024.rec changed (stream index 12305) gives records the same as " \
           "s-whitened's to record 3600, and different there" in seen, seen
    assert line(lines, "== E2K PART:").startswith("== E2K PART: the experiment's part on the card's reads is the "
                                                  "software part's, entry by entry and check by check")
    judge_said(lines)
    kept = sorted(os.listdir(os.path.join(runs, "s-frozen")))
    assert kept == ["hashes.json", "head.bin", "reads.bin", "records.bin", "records.sha256", "report.json",
                    "trace.json"], "the short form keeps every file"


def test_e2k_card_the_full_form_on_the_stand_in_is_every_line_the_models_and_the_box_keeps_the_learners_records(
        full_day):
    _cases, _data, runs, code, lines = full_day
    assert code == 0 and lines[-1] == "== E2K VERDICT full: PASS", lines[-1]
    names = ["f-learner-p0", "f-named-p1", "f-frozen-p0", "f-frozen-p1", "f-whitened-p0", "f-whitened-p1"]
    for name in names:
        assert ": IDENTICAL, every record the model's" in line(lines, "== E2K RUN %s:" % name)
    for name in names:
        files = set(os.listdir(os.path.join(runs, name)))
        if name == "f-learner-p0":
            assert {"records.bin", "trace.json"} <= files
        else:
            assert not files & {"records.bin", "trace.json"} and {"reads.bin", "head.bin", "hashes.json"} <= files
    for model in ("named", "frozen", "whitened"):
        assert ": 112 reads, each the continuous stream's" in line(lines, "== E2K READS %s:" % model)
    assert line(lines, "== E2K PART:").startswith("== E2K PART: the experiment's part on the card's reads is the "
                                                  "software part's")
    judge_said(lines)
    assert not [x for x in lines if "CONTROL" in x], "the full form has no s-changed"


def judge_said(lines):
    """The JUDGE line of a PASS: the experiment's judge printed its software output byte for byte. On the small plan
    the judge's own verdict is FAIL, the same on both parts: the small plan is not the stated experiment, and its 8
    injections are below every tolerance."""
    said = line(lines, "== E2K JUDGE:")
    print("E2K card, the experiment's judge: %s" % said)
    assert said.startswith("== E2K JUDGE: the experiment's judge (tests/test_e2k_judge.py) on the card's part printed "
                           "its output on the software part byte for byte, ") and said.endswith("and returned 1, as it "
                                                                                                "did there:")
    at = lines.index(said)
    assert lines[at + 1].startswith("   E2K in software, the fabric's reset learner in the colour:")
    assert "   == E2K SOFTWARE VERDICT: FAIL" in lines[at + 1:]
    assert "   " + "  the parts against the experiment as stated: NOT AS STATED" in lines[at + 1:]


# ------------------------------------------------------------------ the JUDGE line's two clauses

JUDGE_CASES = {
    "judge-output": (("a\nb\n", 1, "a\nc\n", 1),
                     "its output differs from its software output from line 2: 'b' against 'c'"),
    "judge-code": (("a\nb\n", 0, "a\nb\n", 1), "it returned 0 where on the software part it returned 1"),
}


def e2k_without(clause):
    """hw/e2k/e2k.py with one clause of the JUDGE line taken out (its marked line made `pass`), run as a module of its
    own: STW's cba8628 is the pattern."""
    mark = "  # clause: " + clause
    with open(e2k.__file__, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    at = [i for i, x in enumerate(lines) if x.endswith(mark)]
    assert len(at) == 1, (clause, at)
    text = lines[at[0]]
    lines[at[0]] = text[:len(text) - len(text.lstrip())] + "pass"
    mod = types.ModuleType("e2k_without_" + clause.replace("-", "_"))
    mod.__file__ = e2k.__file__
    exec(compile("\n".join(lines), mod.__file__, "exec"), mod.__dict__)
    return mod


@pytest.mark.parametrize("clause", sorted(JUDGE_CASES))
def test_e2k_card_control_the_judge_lines_each_clause_alone_and_taken_out(clause):
    args, want = JUDGE_CASES[clause]
    alone = e2k.judge_differs(*args)
    print("E2K card, the JUDGE clause %s alone: %s" % (clause, alone))
    assert alone == [want]
    assert e2k.judge_differs("a\nb\n", 1, "a\nb\n", 1) == []
    mod = e2k_without(clause)
    seen = dict((c, mod.judge_differs(*JUDGE_CASES[c][0])) for c in sorted(JUDGE_CASES))
    print("E2K card, the JUDGE line without the clause %s: %s" % (clause, seen))
    assert seen[clause] == [], "its own case passes unseen: the fault the clause is there for"
    assert all(seen[c] == [JUDGE_CASES[c][1]] for c in JUDGE_CASES if c != clause)


def test_e2k_card_control_the_judges_output_on_the_cards_part_not_the_softwares_fails_the_day(copy, monkeypatch):
    """A field of the card's part that the PART line does not compare, but the judge prints: the named set's update
    index moved by one. The PART line passes; the JUDGE line names the first line of the judge's output that differs."""
    cases, data, runs = copy
    real = e2k.card_part

    def moved(*args):
        part = real(*args)
        e = D.find(part, D.MODEL, D.NAMED[D.MODEL])
        e["u"] += 1
        return part
    monkeypatch.setattr(e2k, "card_part", moved)
    code, lines = judged(cases, runs, "short", data)
    said = line(lines, "== E2K JUDGE:")
    print("E2K card, the named set's update index moved in the card's part: %s" % said)
    assert line(lines, "== E2K PART:").startswith("== E2K PART: the experiment's part on the card's reads is the ")
    assert code == 1 and lines[-1] == "== E2K VERDICT short: FAIL"
    assert said.startswith("== E2K JUDGE: NOT the software's: the experiment's judge on the card's part: its output "
                           "differs from its software output from line ") and "g 8, made at " in said, said
    assert "it returned" not in said, "the judge's code is the software's: only its output differs"


# ------------------------------------------------------------------ the expectations against the model's own run

def test_e2k_card_the_learners_expectation_is_model_run_learning_on_the_continuous_stream(short_day):
    cases, data, _runs, _c, _l = short_day
    lay, _info = e2k.layout_of_folder(cases, "short")
    noise, _train, _held, _seen = e2k.continuous(lay, data)
    ops = [{"op": o["op"], "arg": o["arg"]} for o in lay["script"]]
    recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in noise), lay["schedule"], lay["L"],
                                                    e2k.read_bytes(os.path.join(cases, "frozen.blob")),
                                                    D.E2F.placed_script(ops, [o["after"] for o in lay["script"]]),
                                                    lay["plan"]["update_frames"], D.COUNT_BITS)
    exp = e2k.read_json(os.path.join(cases, "expect", "s-learner.json"))
    assert e2k.sha(b"".join(MR.pack("score", r) for r in recs)) == exp["sha256"]
    assert [name for _i, _op, _arg, name in outcomes] == exp["outcomes"]
    assert e2k.blob_hash(learner.updates[-1]["blob"]) == e2k.read_json(os.path.join(cases, "cases.json"))[
        "forms"]["short"]["named_sha256"]


def test_e2k_card_the_premise_refuses_a_piece_read_that_is_not_the_continuous_streams(copy):
    cases, data, _runs = copy
    lay, _info = e2k.layout_of_folder(cases, "short")
    path = os.path.join(cases, "expect", "s-frozen.reads")
    raw = bytearray(e2k.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(raw, 5 * RB))
    fields[3] += 1
    P0.RECORD.pack_into(raw, 5 * RB, *fields)
    e2k.write_bytes(path, bytes(raw))
    order = e2k.read_order(cases, "short")
    for r in order:
        r["model"] = e2k.model_of(r)
    with pytest.raises(E2KRefusal) as e:
        e2k.premise(cases, lay, data, order, out=lambda x: None)
    print("E2K card, the premise's control: %s" % e.value)
    assert e.value.name == "PIECE_READS" and "frozen" in e.value.detail and \
        "stream index %d" % (lay["H"] + 63 + 64 * 5) in e.value.detail, e.value


# ------------------------------------------------------------------ the s-changed recording

def test_e2k_card_the_changed_recording_with_its_hash_left_is_refused_by_the_model_and_the_library(short_day, tmp_path):
    cases, data, _runs, _c, _l = short_day
    ch = e2k.read_json(os.path.join(cases, "cases.json"))["forms"]["short"]["changed"]
    a, b = (e2k.read_bytes(os.path.join(data, n)) for n in (ch["replaces"], ch["file"]))
    payload = len(a) - 512 * 2                                  # a recording of 512 frames of one 16-bit sample
    at = payload + 2 * (ch["stream_index"] % 512)
    differ = [k for k in range(len(a)) if a[k] != b[k]]
    assert len(a) == len(b) and [k for k in differ if k >= payload] and set(k for k in differ if k >= payload) <= \
        {at, at + 1}, "one sample of the payload, and the header's hash"
    left = bytearray(a)
    left[at:at + 2] = b[at:at + 2]
    assert bytes(left) != a and left[payload:] == b[payload:] and left[:payload] == a[:payload]
    path = str(tmp_path / ch["replaces"])
    e2k.write_bytes(path, bytes(left))
    with pytest.raises(Refusal) as e:
        source.Replay(D.PROFILE, path)
    print("E2K card, the changed sample with its hash left, the model: %s" % e.value)
    assert e.value.name == "REPLAY_HASH"
    with pytest.raises(Refusal) as e:
        library.check_recordings([bytes(left)], D.PROFILE, [D.header_sha256(os.path.join(data, ch["replaces"]))])
    print("E2K card, the changed sample with its hash left, the host library: %s" % e.value)
    assert e.value.name == "REPLAY_HASH"
    library.check_recordings([b], D.PROFILE, [ch["payload_sha256"]])


# ------------------------------------------------------------------ the judge's controls

def test_e2k_card_control_one_record_changed_is_different_and_the_part_is_not_run(copy):
    cases, data, runs = copy
    path = os.path.join(runs, "s-frozen", "records.bin")
    raw = bytearray(e2k.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(raw, 4000 * RB))
    fields[3] += 1
    P0.RECORD.pack_into(raw, 4000 * RB, *fields)
    e2k.write_bytes(path, bytes(raw))
    code, lines = judged(cases, runs, "short", data)
    print("E2K card, one record changed: %s | %s" % (line(lines, "== E2K RUN s-frozen:"), lines[-1]))
    assert code == 1 and lines[-1] == "== E2K VERDICT short: FAIL"
    assert 'NOT AS IT MUST BE: DIFFERENT: {"record": 4000, "field": "score", "card": %d, "model": %d}' % (
        fields[3], fields[3] - 1) in line(lines, "== E2K RUN s-frozen:")
    assert line(lines, "== E2K PART:") == "== E2K PART: NOT RUN: a line above failed"


def test_e2k_card_control_the_changed_runs_records_the_whitened_runs_is_not_seen(copy):
    cases, data, runs = copy
    shutil.copyfile(os.path.join(runs, "s-whitened", "records.bin"), os.path.join(runs, "s-changed", "records.bin"))
    code, lines = judged(cases, runs, "short", data)
    print("E2K card, the changed run's records the whitened run's: %s" % line(lines, "== E2K CONTROL s-changed:"))
    assert code == 1 and line(lines, "== E2K CONTROL s-changed:").startswith("== E2K CONTROL s-changed: NOT SEEN")


class LateReset(ML.Learner):
    """A fabric whose reset is made 128 frames late: in the step that takes frame r + 128."""

    def _reset_due(self, n):
        return n == self._reset["r"] + 129


def predicted(cases, data, r, learner_class):
    """The model's prediction of a fabric wrong in one place, made before the stand-in runs it: the first record at
    which the model's run with `learner_class` differs from its canonical run, its field and both values; and each
    run's learner counts at the end."""
    runs, counts = [], []
    for cls in (ML.Learner, learner_class):
        out = bytearray()
        got = e2k.model_run(cases, data, r, lambda rec: out.extend(MR.pack("score", rec)), learner_class=cls)
        runs.append(bytes(out))
        counts.append(got["learner"].counters())
    return e2k.first_difference(runs[1], runs[0]), counts


def test_e2k_card_control_a_reset_made_128_frames_late_is_different_at_the_record_the_model_predicts(copy):
    cases, data, runs = copy
    lay, _info = e2k.layout_of_folder(cases, "short")
    r = [x for x in e2k.read_order(cases, "short") if x["name"] == "s-learner"][0]
    want, (canonical, late) = predicted(cases, data, r, LateReset)
    p = lay["plan"]
    first_reset = [o for o in lay["script"] if o["op"] == "reset"][0]["arg"]
    u = [x for x in p["updates"] if x > first_reset + 128][0]
    commit = p["commits"][p["updates"].index(u)]
    print("E2K card, a reset made 128 frames late: the model predicts, before the run, %s, and lrn_count0 %d where the "
          "canonical run has %d; the first update after the late reset's frame %d is at %d, committed at %d"
          % (want, late["lrn_count0"], canonical["lrn_count0"], first_reset + 128, u, commit))
    assert want["field"] == "score" and want["record"] == commit, "the first set whose sums the late reset changed"
    assert late["lrn_count0"] == canonical["lrn_count0"] - 1, "one trial's pair of windows judged and then cleared"
    shutil.rmtree(os.path.join(runs, "s-learner"))
    code, kept = standin.box_run(cases, data, runs, r, "short", learner_class=LateReset)
    assert code == 0 and kept == 1, "run_case passes; keep does not find it IDENTICAL"
    code, lines = judged(cases, runs, "short", data)
    head = line(lines, "== E2K RUN s-learner:")
    regs = line(lines, "   s-learner registers at the end:")
    print("E2K card, a reset made 128 frames late: %s\n%s" % (head, regs))
    assert code == 1 and 'DIFFERENT: {"record": %d, "field": "score", "card": %d, "model": %d}' % (
        want["record"], want["a"], want["b"]) in head, head
    assert "lrn_count0 %d where the model has %d" % (late["lrn_count0"], canonical["lrn_count0"]) in regs, regs


def test_e2k_card_control_frames_read_from_the_replay_buffers_guard_are_different_where_the_model_predicts(copy):
    cases, data, runs = copy
    r = [x for x in e2k.read_order(cases, "short") if x["name"] == "s-frozen"][0]
    d = os.path.join(cases, r["case"])
    piece, sched = e2k.read_json(os.path.join(d, "piece.json")), e2k.read_json(os.path.join(d, "schedule.json"))
    files = [e2k.read_bytes(os.path.join(data, x["file"])) for x in e2k.read_json(os.path.join(d, "replay.json"))[
        "recordings"]]
    shifted = E3S.payload_frames(D.PROFILE, library.replay_bytes(library.check_recordings(files, D.PROFILE))[
        :piece["frames"] * 2])                                   # the buffer read from its guard's first byte
    blob = e2k.read_bytes(os.path.join(cases, r["blob"]))
    runs_ = []
    for frames in (None, shifted):
        out = bytearray()
        if frames is None:
            e2k.model_run(cases, data, r, lambda rec: out.extend(MR.pack("score", rec)))
        else:
            core = Core(blob, r["epoch"])
            for frame in inject.inject(D.PROFILE, iter(frames), sched, piece["frames"])[0]:
                out.extend(MR.pack("score", core.step(frame)))
        runs_.append(bytes(out))
    want = e2k.first_difference(runs_[1], runs_[0])
    print("E2K card, frames read from the replay buffer's guard: the model predicts, before the run, %s" % want)
    shutil.rmtree(os.path.join(runs, "s-frozen"))
    code, kept = standin.box_run(cases, data, runs, r, "short", base_read=True)
    assert code == 0 and kept == 1, "run_case passes; keep does not find it IDENTICAL"
    code, lines = judged(cases, runs, "short", data)
    head = line(lines, "== E2K RUN s-frozen:")
    print("E2K card, frames read from the replay buffer's guard: %s" % head)
    assert code == 1 and 'DIFFERENT: {"record": %d, "field": "%s", "card": %d, "model": %d}' % (
        want["record"], want["field"], want["a"], want["b"]) in head, head


def test_e2k_card_control_one_named_read_moved_in_the_cards_part_is_not_the_software_part(copy, monkeypatch):
    cases, data, runs = copy
    lay, _info = e2k.layout_of_folder(cases, "short")
    real = e2k.card_of

    def moved(*args):
        card = real(*args)
        free = [x for x in card["named"] if x["index"] < lay["B"]]
        top = max(free, key=lambda x: x["score"])       # the threshold is a free read's: the top moved to the bottom
        card["named"] = [dict(x, score=x["score"] - 10 ** 12) if x is top else x for x in card["named"]]
        return card
    monkeypatch.setattr(e2k, "card_of", moved)
    code, lines = judged(cases, runs, "short", data)
    part = line(lines, "== E2K PART:")
    print("E2K card, one named read moved in the card's part: %s" % part)
    assert code == 1 and part.startswith("== E2K PART: NOT the software's:") and "reset g=8 threshold" in part, part


# ------------------------------------------------------------------ the stand-in's replay rows

def test_e2k_card_the_stand_ins_replay_rows_are_cleared_by_krn_reset_and_an_unaligned_buffer_is_refused(short_day):
    cases, _data, _runs, _c, _l = short_day
    piece = e2k.read_json(os.path.join(cases, "short", "learner", "piece.json"))
    card = standin.ReplayResetCard(piece["profile"], e2k.read_bytes(os.path.join(cases, "frozen.blob")),
                                   piece["sigma"], [], count_bits=piece["count_bits"],
                                   update_frames=piece["update_frames"])
    for name, value in (("rpl_mode", 1), ("rpl_buffer", library.SLOT + 1), ("rpl_size", 4 * library.SLOT),
                        ("rpl_first", 0), ("krn_frames", 8)):
        card.words.update(fake.value_words(name, value))
    card._start(None, 1)
    assert card.words[_at("krn_refusal")] == e2k.C.REFUSAL_CODES["REPLAY_ALIGN"] and not card.started
    assert card._status(None) == 1 << e2k.C.REGISTER_BITS["krn_status"]["refused"]
    card._reset(None, 1)
    assert [fake.value(card, n) for n in ("rpl_mode", "rpl_buffer", "rpl_size", "rpl_first", "rpl_late")] == [0] * 5
    assert card.words[_at("krn_refusal")] == 0
