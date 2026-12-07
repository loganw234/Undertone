"""S24C: the s24x3 card day whole, at the short scale, through the box's own path with the desktop's stand-ins in the
card's place, and the judge's controls. Round 9, parcel S24C; docs/host/s24c.md, sections 3 and 7.

THE DAY (`hw/s24c/s24c.py`'s `day`): the cases at the short scale, every expectation the model's, the order sealed with
each run's want-hash; then shapes over ShapesCard, and each run of the order through hw/e0c/run_piece.py and
host.run_case, unchanged, the card the stand-in of its kind (hw/s24c/standin.py): first light's six, the replay and
its control, LRN-C's four. The judge must say PASS, each control SEEN. And what the box script's refusals read, the
order's wants and cases.json's three fields, is as seal and the case maker write it.

THE CONTROLS (the doc's section 7, C1 to C10), each a fault planted in a copy of the runs, or in a stand-in's subclass
here, never in shipped code; each reported at the run, record and field its fault predicts, the verdict FAIL:
  C1  one bit of one score in e0's records.bin               e0 DIFFERENT at that record, the score
  C2  e0's records one short                                 e0 DIFFERENT at its last record, the file's end
  C3  a run's PASS line dropped from its log                 "no PASS line"
  C4  e0_flip on a card that drops the flip                  "CONTROL e0_flip: NOT SEEN"
  C5  a card that commits e0_swap's swap one index late      e0_swap DIFFERENT at record swap_at, its epoch
  C6  a card whose source has channels 0 and 2 exchanged     e0_1477 DIFFERENT at the record the model predicts, and
                                                             the day stops there: no further run
  C7  a replay read by a 16-bit reader                       replay DIFFERENT at the record the model predicts
  C8  the replay read from the guard; a report whose guard   replay refused INJECT_RANGE at the frame the model names
      is not intact                                          on the frames read, no record; "NOT: the guard intact"
  C9  one of rich's outcomes and one end register changed    LRN-C's FAIL lines, and S24C's verdict FAIL with them
  C10 a case made under another definition                   STALE, before any line

WHAT IT CANNOT SEE: the card (the stand-ins are the model); XRT, the shim, HBM and the fabric's clock; anything at the
card's scale but its arithmetic (tests/test_s24c_cases.py).
"""
import json
import os
import re
import shutil
import tarfile

import pytest

import test_lrn_c_box as LB

from spec import constants as C
from model import source
from model.refusal import Refusal

from hw.e0c import pieces
from hw.e1c.standin import CardModel
from hw.e3c.standin import ReplayCard
from hw.s24c import s24c, standin
from hw.s24c.errors import S24CRefusal

RB = pieces.RECORD_BYTES
WIDTH = dict((C.PULSE_IDS[p], len(C.PULSES[p])) for p in C.PULSE_IDS)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    root = str(tmp_path_factory.mktemp("s24c-day"))
    cases = os.path.join(root, "cases")
    s24c.cases(cases, "short")
    for part in ("first", "replay", "lrnc"):
        s24c.expect(cases, part)
    s24c.seal(cases)
    runs = os.path.join(root, "runs")
    done, stopped = s24c.day(cases, runs)
    return {"cases": cases, "runs": runs, "done": done, "stopped": stopped}


def judged(cases, runs):
    said = []
    code = s24c.judge(cases, runs, say=said.append)
    return code, said


def copy_runs(made, tmp_path):
    out = str(tmp_path / "runs")
    shutil.copytree(made["runs"], out)
    return out


def order_entry(made, run):
    return [r for r in s24c.read_order(made["cases"]) if r["run"] == run][0]


def case_of(made, rel):
    return s24c.read_json(os.path.join(made["cases"], rel, "case.json"))


def kw_for(case):
    truth = len(s24c.read_json(os.path.join(case["_dir"], "schedule.json")))
    return dict(standin.build_caps(), stride=max(1, case["frames"] // 16),
                polls_running=truth // C.MAX_INJECT_PENDING + 3)


def loaded(made, rel):
    case = dict(case_of(made, rel), _dir=os.path.join(made["cases"], rel))
    blob = s24c.read_bytes(os.path.join(case["_dir"], "case.blob"))
    return case, blob


def predicted(case, blob, frames_a, frames_b):
    """The model's first differing record between two streams of a case's frames, worked on the stretch from the
    first frame that differs: the case's truth records inside it, one core each."""
    j = next(i for i, (a, b) in enumerate(zip(frames_a, frames_b)) if a != b)
    cut = min(len(frames_a), j + 4 * 64)
    sched = [r for r in s24c.read_json(os.path.join(case["_dir"], "schedule.json"))
             if r["index"] + WIDTH[r["pulse_id"]] <= cut]
    ra = list(s24c.scored(blob, iter(frames_a[:cut]), sched, cut, case["epoch"]))
    rb = list(s24c.scored(blob, iter(frames_b[:cut]), sched, cut, case["epoch"]))
    return next(k for k, (x, y) in enumerate(zip(ra, rb)) if x != y)


def head_of(said, run):
    return [line for line in said if line.startswith("== S24C RUN %s:" % run)][0]


# ------------------------------------------------------------------------------------------------------ the day

def test_s24c_the_short_day_through_the_boxs_path_passes(made):
    assert made["stopped"] is None
    assert made["done"] == [run for _rel, run in s24c.DAY]
    code, said = judged(made["cases"], made["runs"])
    assert code == 0, said
    assert said[0] == "== S24C SHAPES: PASS"
    assert said[-1] == "== S24C CARD VERDICT: PASS"
    assert "== LRN-C CARD VERDICT: PASS" in said
    for run in ("e0_1477", "e0", "e0_flip", "e0_swap", "hidden", "hidden_swap", "replay", "replay_order"):
        assert head_of(said, run).startswith("== S24C RUN %s: IDENTICAL" % run)
    seen = [line for line in said if "S24C CONTROL" in line]
    assert len(seen) == 2 and all(": SEEN: " in line and line.endswith("as predicted") for line in seen)
    assert sum(1 for line in said if "swap: shadow begun" in line and line.endswith("as asked")) == 2
    assert sum(1 for line in said if line.lstrip().startswith("replay: 16 recordings, 65552 frames; every check")) == 2
    with open(os.path.join(made["runs"], "card-s24c.json"), encoding="utf-8") as f:
        assert json.load(f)["verdict"] == "PASS"


def test_s24c_the_box_gets_every_input_and_no_expectation_each_by_its_sha256(made, tmp_path):
    cases = made["cases"]
    listed = {}
    with open(os.path.join(cases, "box.sha256"), encoding="utf-8") as f:
        for line in f:
            digest, rel = line.rstrip("\n").split("  ", 1)
            listed[rel] = digest
    assert not any(rel.endswith(s24c.EXPECTED_FILES) or rel.startswith("lrnc/expect/") for rel in listed)
    for rel, digest in listed.items():
        assert s24c.sha(s24c.read_bytes(os.path.join(cases, *rel.split("/")))) == digest, rel
    for rel, _run in s24c.DAY:
        assert rel + "/argv.txt" in listed and rel + "/case.json" in listed
    assert "order.txt" in listed and "cases.json" in listed
    assert sum(1 for rel in listed if rel.startswith("replay/recordings/")) == 16
    order = s24c.read_order(cases)
    assert [(r["case"], r["run"]) for r in order] == list(s24c.DAY)
    wants = dict((r["run"], r["want"]) for r in order)
    assert wants["flow-again"] == wants["flow"]
    assert wants["e0_flip"] != wants["e0"] and wants["replay_order"] != wants["replay"]
    flags = set()
    for rel, _run in s24c.DAY:
        with open(os.path.join(cases, rel, "argv.txt"), encoding="utf-8") as f:
            flags |= set(w for w in f.read().split() if w.startswith("--"))
    assert flags <= LB.run_case_flags(), flags - LB.run_case_flags()
    tar = str(tmp_path / "cases.tar")
    s24c.pack(cases, tar)
    with tarfile.open(tar) as t:
        names = sorted(n.split("/", 1)[1] for n in t.getnames())
    assert names == sorted(list(listed) + ["box.sha256"])


def test_s24c_what_the_box_scripts_refusals_read_is_as_seal_and_cases_write_it(made):
    """The fields the box script's refusals read, as the case maker writes them (tests/test_s24c_box.py holds the
    conditions' text): every line of the sealed order is three fields, its want 64 lower-case hex digits, the test of
    the script's want refusal, `^[0-9a-f]{64}$`, taken from the script's own line (an empty want is refused there, the
    lead's ruling of 09:58, point 3); and cases.json's spec_sha256 is the definition's, box_needs_bytes and
    record_bytes whole numbers, each printed by the script's `field` as it reads them."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "hw", "s24c", "box_s24c.sh"), encoding="utf-8") as f:
        script = f.read()
    tests = [line for line in script.split("\n") if '[[ "$want" =~ ' in line]
    assert len(tests) == 1
    pattern = tests[0].split("=~ ", 1)[1].split(" ]]", 1)[0]
    assert pattern == "^[0-9a-f]{64}$"
    with open(os.path.join(made["cases"], "order.txt"), encoding="utf-8", newline="") as f:
        raw = f.read()
    assert "\r" not in raw and raw.endswith("\n")
    lines = [line for line in raw.split("\n") if line]
    assert len(lines) == len(s24c.DAY)
    for line in lines:
        fields = line.split(" ")
        assert len(fields) == 3 and re.search(pattern, fields[2]), line
    for empty in ("", "abc", "A" * 64, "0" * 63):
        assert not re.search(pattern, empty), empty
    with open(os.path.join(made["cases"], "cases.json"), encoding="utf-8") as f:
        info = json.load(f)
    assert info["spec_sha256"] == C.SPEC_SHA256
    assert type(info["box_needs_bytes"]) is int and info["box_needs_bytes"] == s24c.BOX_NEEDS_BYTES
    assert type(info["record_bytes"]) is int and info["record_bytes"] == RB


def test_s24c_each_channel_of_the_recordings_takes_every_value_of_its_top_byte(made):
    """Worked from the files' bytes, not by the case maker: byte 2 of each little-endian 3-byte sample."""
    d = os.path.join(made["cases"], "replay", "recordings")
    tops = [set() for _ in range(3)]
    for name in sorted(os.listdir(d)):
        payload = s24c.read_bytes(os.path.join(d, name))[source.HEADER_BYTES:]
        assert len(payload) == 4097 * 9
        for c in range(3):
            tops[c].update(payload[3 * c + 2::9])
    assert [len(t) for t in tops] == [256, 256, 256]


# ------------------------------------------------------------------------------------------------------ the controls

def test_s24c_control_c1_one_bit_of_one_score_is_named_at_its_record(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    path = os.path.join(runs, "e0", "records.bin")
    data = bytearray(s24c.read_bytes(path))
    r = 1234
    data[r * RB + 13] ^= 1 << 3                       # the score's lowest byte: index 8, epoch 4, flags 1, score 8
    s24c.write_bytes(path, bytes(data))
    code, said = judged(made["cases"], runs)
    assert code == 1
    head = head_of(said, "e0")
    assert head.startswith("== S24C RUN e0: DIFFERENT: 4096 records of 4096; 1 blocks differ; first at record 1234, "
                           "score: "), head
    assert said[-1] == "== S24C CARD VERDICT: FAIL: " + head


def test_s24c_control_c2_records_one_short_are_named_at_the_files_end(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    path = os.path.join(runs, "e0", "records.bin")
    s24c.write_bytes(path, s24c.read_bytes(path)[:-RB])
    code, said = judged(made["cases"], runs)
    assert code == 1
    assert head_of(said, "e0") == ("== S24C RUN e0: DIFFERENT: 4095 records of 4096; 1 blocks differ; first at record "
                                   "4095: the card's file ends at 4095 records; the model has 4096")


def test_s24c_control_c3_a_run_without_its_pass_line_fails(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    log = os.path.join(runs, "e0_1477.log")
    with open(log, encoding="utf-8") as f:
        lines = [x for x in f.read().splitlines() if not x.startswith("PASS host.run_case")]
    s24c.write_lines(log, lines)
    code, said = judged(made["cases"], runs)
    assert code == 1
    assert head_of(said, "e0_1477").endswith("; the run did not end with every record and its PASS line (no PASS line)")
    assert said[-1].startswith("== S24C CARD VERDICT: FAIL: == S24C RUN e0_1477: IDENTICAL")


class DropsTheFlip(CardModel):
    """C4: a card that takes the flipped blob's words and scores with e0's own."""

    def __init__(self, *a, plain=None, **kw):
        self.plain = plain
        super().__init__(*a, **kw)

    def _fill(self):
        kept, self.blob = self.blob, self.plain
        try:
            super()._fill()
        finally:
            self.blob = kept


def test_s24c_control_c4_a_card_that_drops_the_flip_is_not_seen(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    case, flip = loaded(made, "first/e0_flip")
    _e0case, e0 = loaded(made, "first/e0")
    card = DropsTheFlip("s24x3", flip, tuple(case["sigma"]), plain=e0, **kw_for(case))
    code, good = s24c.box_run(made["cases"], runs, order_entry(made, "e0_flip"), card)
    assert code == 0 and not good
    code, said = judged(made["cases"], runs)
    assert code == 1
    first = s24c.read_json(os.path.join(made["cases"], "first", "e0_flip", "expected.json"))["first_difference"]
    assert head_of(said, "e0_flip").startswith("== S24C RUN e0_flip: DIFFERENT: 4096 records of 4096; 1 blocks "
                                               "differ; first at record %d, score" % first["record"])
    control = [line for line in said if "S24C CONTROL e0_flip" in line]
    assert len(control) == 1 and control[0].lstrip().startswith("S24C CONTROL e0_flip: NOT SEEN")


class LateCommit(CardModel):
    """C5: a card that commits a swap one index after the one written."""

    def _commit(self, b, word):
        super()._commit(b, word)
        if self.swap is not None and not getattr(self, "late", False):
            self.late = True
            self.swap = (self.swap[0], self.swap[1] + 1, self.swap[2])
            self._fill()


def test_s24c_control_c5_a_commit_one_index_late_is_named_at_swap_at(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    case, blob = loaded(made, "first/e0_swap")
    swap = s24c.read_bytes(os.path.join(case["_dir"], "swap.blob"))
    card = LateCommit("s24x3", blob, tuple(case["sigma"]), swap, **kw_for(case))
    s24c.box_run(made["cases"], runs, order_entry(made, "e0_swap"), card)
    code, said = judged(made["cases"], runs)
    assert code == 1
    # the commit's record is the first of the new epoch: a commit a record late shows first in the epoch, then the score
    assert head_of(said, "e0_swap") == ("== S24C RUN e0_swap: DIFFERENT: 4096 records of 4096; 1 blocks differ; first "
                                        "at record %d, epoch: the card's 0, the model's 1" % case["swap_at"])


class Exchanged(ReplayCard):
    """C6: a card whose source's channels 0 and 2 are exchanged (a noise run, scored as the replay's stand-in scores)."""

    def _fill(self):
        if self.replay is None:
            noise = source.Noise(self.profile, self.seed, self.sigma[0], self.sigma[1], self.frames)
            self.replay = [(f[2], f[1], f[0]) for f in noise]
        super()._fill()


def test_s24c_control_c6_exchanged_channels_are_named_at_the_predicted_record_and_stop_the_day(made, tmp_path):
    case, blob = loaded(made, "first/e0_1477")
    sigma = tuple(case["sigma"])
    plain = list(source.Noise("s24x3", case["seed"], sigma[0], sigma[1], case["frames"]))
    swapped = [(f[2], f[1], f[0]) for f in plain]
    want = predicted(case, blob, plain, swapped)
    # the day as the box runs it stops at the first run whose records are not its want
    runs = str(tmp_path / "stopped")
    done, stopped = s24c.day(made["cases"], runs, cards={"e0_1477": Exchanged("s24x3", blob, sigma, **kw_for(case))})
    assert (done, stopped) == (["e0_1477"], "e0_1477")
    assert sorted(os.listdir(runs)) == ["e0_1477", "e0_1477.log", "shapes.log"]
    runs = copy_runs(made, tmp_path)
    s24c.box_run(made["cases"], runs, order_entry(made, "e0_1477"), Exchanged("s24x3", blob, sigma, **kw_for(case)))
    code, said = judged(made["cases"], runs)
    assert code == 1
    assert head_of(said, "e0_1477").startswith("== S24C RUN e0_1477: DIFFERENT: 1024 records of 1024; 1 blocks "
                                               "differ; first at record %d, score" % want)


class SixteenBit(ReplayCard):
    """C7: a replay whose reader keeps a sample's low 16 bits, their top bit for its sign."""

    def _fill(self):
        if self.replay is not None:
            self.replay = [tuple(((x & 0xFFFF) ^ 0x8000) - 0x8000 for x in f) for f in self.replay]
        super()._fill()


def replay_frames(made, rel):
    listed = s24c.read_json(os.path.join(made["cases"], rel, "replay.json"))["recordings"]
    out = []
    for r in listed:
        out.extend(source.Replay("s24x3", os.path.join(made["cases"], "replay", "recordings", r["file"])))
    return out


def test_s24c_control_c7_a_16_bit_reader_is_named_at_the_predicted_record(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    case, blob = loaded(made, "replay/replay")
    card = SixteenBit("s24x3", blob, tuple(case["sigma"]), **kw_for(case))
    s24c.box_run(made["cases"], runs, order_entry(made, "replay"), card)
    frames = replay_frames(made, "replay/replay")
    want = predicted(case, blob, frames, card.replay)
    assert any(abs(x) > 32767 for f in frames[:want + 1] for x in f)
    code, said = judged(made["cases"], runs)
    assert code == 1
    assert head_of(said, "replay").startswith("== S24C RUN replay: DIFFERENT: 65552 records of 65552; 1 blocks "
                                              "differ; first at record %d, score" % want)


class KeepsWhatItReads(ReplayCard):
    """ReplayCard, keeping the frames it read for the run (C8's prediction is worked from them)."""

    def _fill(self):
        if self.replay is not None:
            self.read = list(self.replay)
        super()._fill()


def test_s24c_control_c8_a_replay_read_from_the_guard_and_a_guard_not_intact_are_each_named(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    case, blob = loaded(made, "replay/replay")
    card = KeepsWhatItReads("s24x3", blob, tuple(case["sigma"]), base_read=True, **kw_for(case))
    code, good = s24c.box_run(made["cases"], runs, order_entry(made, "replay"), card)
    assert code == 2 and not good
    # The guard's bytes read as frames are no recording's: the model's injector refuses its first pulse on them, as the
    # card's would, at the frame the model names; the run ends refused with no record, and the judge says so.
    assert card.read[:10] != replay_frames(made, "replay/replay")[:10]
    sched = s24c.read_json(os.path.join(case["_dir"], "schedule.json"))
    with pytest.raises(Refusal) as e:
        list(s24c.scored(blob, iter(card.read), sched, case["frames"], case["epoch"]))
    assert e.value.name == "INJECT_RANGE"
    code, said = judged(made["cases"], runs)
    assert code == 1
    head = head_of(said, "replay")
    assert head.startswith("== S24C RUN replay: DIFFERENT: 0 records of 65552; 2 blocks differ; first at record 0: "
                           "the card's file ends at 0 records; the model has 65552; the run did not end")
    assert "'name': 'INJECT_RANGE'" in head and e.value.detail in head
    runs = str(tmp_path / "guard")
    shutil.copytree(made["runs"], runs)
    path = os.path.join(runs, "replay_order", "report.json")
    report = s24c.read_json(path)
    report["replay"]["guard_intact"] = False
    s24c.write_json(path, report)
    code, said = judged(made["cases"], runs)
    assert code == 1
    line = [x for x in said if x.lstrip().startswith("replay: ") and "NOT:" in x]
    assert len(line) == 1 and line[0].rstrip().endswith("NOT: the guard intact; rpl_late 0 (printed, not judged: a "
                                                        "rate, not bit identity)")
    assert said[-1] == "== S24C CARD VERDICT: FAIL: == S24C RUN replay_order: the replay's report: the guard intact"


def test_s24c_control_c9_an_outcome_and_an_end_register_not_the_models_fail_lrn_cs_judge_and_the_day(made, tmp_path):
    runs = copy_runs(made, tmp_path)
    path = os.path.join(runs, "rich", "report.json")
    report = s24c.read_json(path)
    report["learner"]["ops"][3]["outcome"] = None                          # UPDATE_UNFINISHED, said taken
    first_count = sorted(report["learner"]["end"]["counts"])[0]
    report["learner"]["end"]["counts"][first_count] += 1
    s24c.write_json(path, report)
    code, said = judged(made["cases"], runs)
    assert code == 1
    assert any(line.lstrip().startswith("rich op 3 commit(") and line.endswith(": NOT the model's") for line in said)
    assert any(line.lstrip().startswith("rich registers at the end: NOT the model's: %s " % first_count)
               for line in said)
    assert said[-2].startswith("== LRN-C CARD VERDICT: FAIL: ")
    assert said[-1] == "== S24C CARD VERDICT: FAIL: " + said[-2]


def test_s24c_control_c10_a_case_of_another_definition_is_refused_before_any_line(made, tmp_path):
    cases = str(tmp_path / "cases")
    shutil.copytree(made["cases"], cases)
    path = os.path.join(cases, "lrnc", "rich", "case.json")
    case = s24c.read_json(path)
    case["spec_sha256"] = "0" * 64
    s24c.write_json(path, case)
    said = []
    with pytest.raises(S24CRefusal) as e:
        s24c.judge(cases, made["runs"], say=said.append)
    assert e.value.name == "STALE" and e.value.detail.startswith("lrnc/rich was made under the definition 0000")
    assert said == []
