"""E1F, the card's side (hw/e1f/e1f.py): the cases of both stated forms as the design gives them, and the small day
through E2C's stand-in, judged, with each control failing at the place it names.

THE STATED CASES (no run): each form's runs, first frames, frames, truth fed, records' bytes, the longest buffer, the
box's need, the windows, the counts at the end by hand, and the moved control's prediction, against the design's
figures (the round's ledger, E1F.md 08:09; docs/model/e1f.md).

THE SMALL DAY (`day`): both forms of a small plan of E1F's, `test_e1f_learn.make_plan("small", 8, 96, 8, seed,
delay=384, guard=32, probe=128)`: 8 trials of training, H = 1,536, B = 7,680, L = 8,704, the commit at 1,408, the probe
its 128 records, 96 calibration reads (so that a threshold at 0.01 has one crossing: k = 1 of m = 104) and 8 test
trials; the full form's cut at H, H + 64 x 48, B and B + 128 x 4. Their cases with E1F's own software part of each, the
model's expectations, and every run of each form through host.run_case and E2C's stand-in (hw/e2c/standin.py). The
statistics' floor of crossings is lowered to 1 for the whole module (E2C's `floor`). At the small plan E1F's verdict is
FAIL for the card's part and the software's alike (the plan is not a stated form, and 8 test trials are fewer than
the core check's 256); the judge holds the two equal.

THE CONTROLS, each alone on a copy of the day, each with what it predicts:
  - one record of one run changed, in each field: DIFFERENT at that record and field;
  - an operation's bracket one frame outside its window, the update after its hi and the commit before its lo, the
    model's outcome kept: OUTSIDE its window, at that operation;
  - the stand-in's fabric making its update before the windows judged at its index: DIFFERENT first at the commit's
    record, in the score, and the probe's taps not the model's;
  - the probe's set with one coefficient moved by one, at taps 0, 31 and 63: the probe names that tap;
  - a blank record's score not 0, the expectation's hashes made to match: the blank line names it;
  - a later piece seeded without its offset: DIFFERENT, and its first read DIFFERs;
  - an end register wrong: named;
  - a matched filter's card read raised, the expectation's hashes made to match: E1F's judge and the reads name it;
  - the moved control not where predicted, and the moved run the learner's: NOT SEEN;
  - every field E1F's judge holds, changed alone in the software part: named;
and each condition of the verdict broken alone, each FAIL by its own line.
"""
import copy as copy_module
import json
import os
import shutil
import struct

import pytest

from spec import constants as C
from hw.e0c import pieces as P0
from hw.e1f import e1f
from hw.e2c import standin
from hw.e2c.errors import E2CRefusal

import test_e1f_learn as T
import test_e1f_script as S
import test_e2c_support as ES

RB = P0.RECORD_BYTES
QUIET = (lambda line: None)
SEEDS = {"short": T.SHORT_SEED, "full": T.FULL_SEED}


def plan(form):
    return T.make_plan("small", 8, 96, 8, SEEDS[form], delay=384, guard=32, probe=128)


def small(form, moved=None):
    return e1f.layout(plan(form), form, moved=moved)


def software(lay):
    """E1F's software part of a small layout's plan, by E1F's own measure and evaluate, at the lowered floor."""
    with ES.floor():
        return e1f.software_part(lay["plan"], committed=T.own_digest(lay["plan"]))


# ------------------------------------------------------------------ the stated cases, without a run

def test_e1f_card_the_stated_cases_are_the_designs_figures():
    lays = e1f.stated_layouts()
    want = {"short": ([("s-learner", 0, 1171456, "blank.blob", 0), ("s-matched", 147456, 1024000, "matched.blob", 0),
                       ("s-moved", 0, 1171456, "blank.blob", 0)], 70705152, 5088381440, 1171456 * 32 + 3968, 5024),
            "full": ([("f-learner-p0", 0, 8257536, "blank.blob", 0), ("f-learner-p1", 8257536, 6656000, "named-full.blob", 1),
                      ("f-learner-p2", 14913536, 6400000, "named-full.blob", 1),
                      ("f-learner-p3", 21313536, 6400000, "named-full.blob", 1),
                      ("f-matched-p0", 2113536, 6144000, "matched.blob", 0),
                      ("f-matched-p1", 8257536, 6656000, "matched.blob", 0),
                      ("f-matched-p2", 14913536, 6400000, "matched.blob", 0),
                      ("f-matched-p3", 21313536, 6400000, "matched.blob", 0)], 1119584256, 6399480320, 264245120, 16384)}
    for form, lay in lays.items():
        e1f.check_layout(lay)
        learner, held = e1f.X.pieces_of(lay)
        mine, theirs = e1f.X.schedules_of(lay, learner, held)
        runs = e1f.runs_of(lay, held)
        rows, records, need, longest, counts = want[form]
        assert [(r["name"], r["first"], r["frames"], r["blob"], r["epoch"]) for r in runs] == rows, form
        frames = sum(r["frames"] for r in runs)
        assert frames * RB == records and e1f.FREE_FLOOR + records * 5 // 4 == need, form
        assert max(r["frames"] for r in runs) * C.MEMORY_SLOT_BYTES + P0.GUARD == longest < 1 << 28, form
        assert lay["end_counts"]["lrn_count0"] == lay["end_counts"]["lrn_count1"] == counts == len(mine), form
        assert [r["learn"] for r in runs] == [True] + [False] * (len(runs) - 2) + [form == "short"], form
        assert [len(s) for s in theirs] == ([4000] if form == "short" else [0, 0, 50000, 50000]), form
    short = lays["short"]
    assert short["script"] == [{"op": "update", "arg": 131072, "after": 0}, {"op": "commit", "arg": 139264, "after": 132352}]
    assert short["windows"] == [[0, 131072], [131328, 139264]] and short["probe"] == [139264, 8192]
    assert short["moved"]["script"][0] == {"op": "update", "arg": 130944, "after": 0}
    assert short["moved"]["windows"] == [[0, 130944], [131200, 139264]]
    assert short["moved"]["predicted"] == {"record": 139264, "field": "score"}
    full = lays["full"]
    assert full["windows"] == [[0, 2097152], [2097408, 2105344]] and full["script"][1]["after"] == 2098432
    assert full["bounds"] == [2113536, 8257536, 14913536, 21313536] and "moved" not in full
    print("E1F the stated cases: short 3 runs, 3,366,912 frames, 70,705,152 bytes of records; full 8 runs, 53,313,536 "
          "frames, 1,119,584,256 bytes; the full form needs 6,399,480,320 bytes free on /data")


@pytest.mark.parametrize("change, name", [
    (lambda lay: lay.pop("bounds"), "CASE_SET"),
    (lambda lay: lay.update(taps=128), "CASE_SET"),
    (lambda lay: lay["script"][1].update(after=lay["windows"][1][1] + 1), "SCRIPT_WINDOW"),
    (lambda lay: lay["script"][1].update(after=lay["windows"][1][0] - 1), "SCRIPT_WINDOW"),
    (lambda lay: lay["script"].append({"op": "reset", "arg": 5, "after": 9999}), "CASE_SET"),
    (lambda lay: lay.update(bounds=[lay["H"] + 64] + lay["bounds"][1:]), "CASE_SET"),
])
def test_e1f_card_a_layout_that_is_not_a_forms_is_refused_by_name(change, name):
    lay = copy_module.deepcopy(small("short"))
    change(lay)
    if lay.get("script") and len(lay["script"]) == 3:
        lay["windows"].append([None, None])
        lay["intended"].append(None)
    with pytest.raises(E2CRefusal) as e:
        e1f.check_layout(lay)
    assert e.value.name == name


# ------------------------------------------------------------------ the small day

@pytest.fixture(scope="module", autouse=True)
def floor():
    with ES.floor():
        yield


def build(folder, layouts, forms=("short", "full"), faults=None):
    e1f.cases(folder, layouts, dict((form, software(lay)) for form, lay in layouts.items()))
    for form in forms:
        e1f.expect(folder, form, out=QUIET)
        e1f.standin_day(folder, form, faults=(faults or {}).get(form))
    return folder


@pytest.fixture(scope="module")
def day(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("e1f-day"))
    return build(folder, {"short": small("short"), "full": small("full")})


@pytest.fixture
def copy(day, tmp_path):
    out = str(tmp_path / "day")
    shutil.copytree(day, out)
    return out


def judged(folder, form, e1f_judge=False):
    lines = []
    code = e1f.compare(folder, os.path.join(folder, "runs"), form, out=lines.append, e1f=e1f_judge)
    return code, lines


def verdict(lines):
    return [line for line in lines if line.startswith("== E1F CARD VERDICT")][0]


def run_path(folder, name, what="records.bin"):
    return os.path.join(folder, "runs", name, what)


def edit_json(path, change):
    with open(path, encoding="utf-8") as f:
        value = json.load(f)
    change(value)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f)


def set_record(folder, name, record, field, value):
    path = run_path(folder, name)
    data = bytearray(e1f.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(data, record * RB))
    fields[P0.SCORE_FIELDS.index(field)] = value
    P0.RECORD.pack_into(data, record * RB, *fields)
    e1f.write_bytes(path, bytes(data))
    return fields


def hashes_made_to_match(folder, name):
    data = e1f.read_bytes(run_path(folder, name))
    whole, blocks = P0.block_hashes(data, e1f.BLOCK)
    edit_json(os.path.join(folder, "expect", name + ".json"), lambda e: e.update(sha256=whole, blocks=blocks))


def test_e1f_card_the_small_layouts_are_as_stated():
    lay = small("short")
    assert (lay["H"], lay["B"], lay["L"]) == (1536, 7680, 8704) and lay["plan"]["commit"] == 1408
    assert lay["script"] == [{"op": "update", "arg": 1024, "after": 0}, {"op": "commit", "arg": 1408, "after": 1312}]
    assert lay["windows"] == [[0, 1024], [1280, 1408]] and lay["probe"] == [1408, 128]
    assert lay["moved"]["predicted"] == {"record": 1408, "field": "score"} and lay["end_counts"]["lrn_count0"] == 16
    full = small("full")
    assert full["bounds"] == [1536, 1536 + 64 * 48, 7680, 7680 + 128 * 4] and full["end_counts"]["lrn_count1"] == 8


@pytest.mark.parametrize("form", ["short", "full"])
def test_e1f_card_the_small_day_through_the_stand_in_passes_every_check(day, form):
    code, lines = judged(day, form, e1f_judge=True)
    assert code == 0 and verdict(lines) == "== E1F CARD VERDICT %s: PASS" % form, verdict(lines)
    runs = [line for line in lines if line.startswith("== E1F RUN ")]
    assert len(runs) == (3 if form == "short" else 8) and all(": IDENTICAL, " in line for line in runs)
    learner = "s-learner" if form == "short" else "f-learner-p0"
    ops = [line for line in lines if line.startswith("   %s op " % learner)]
    assert len(ops) == 2 and all("inside" in line and "NOT" not in line for line in ops)
    assert "   %s registers at the end: 20 of 20 the model's" % learner in lines
    assert "== E1F BLANK %s: records 0 to 1407 each epoch 0, flags 0, score 0: the blank set's" % learner in lines
    assert any(line.startswith("== E1F PROBE %s: records 1408 to 1535: the windows rank 64; the set solved from the "
                               "card's own score words is the model's named set at all 64 taps" % learner)
               for line in lines)
    assert sum(1 for line in lines if line.startswith("== E1F READS ") and "each the continuous stream's" in line) == 2
    assert "== E1F JUDGE: every field of the part the software part's; E1F's verdict FAIL, the software's" in lines
    if form == "short":
        assert any(line.startswith("== E1F CONTROL s-moved: SEEN: different from s-learner's model first at record "
                                   "1408, score") for line in lines)


def test_e1f_card_leaving_e1fs_judge_out_fails_the_verdict_by_name(day):
    code, lines = judged(day, "short", e1f_judge=False)
    assert code == 1 and verdict(lines) == "== E1F CARD VERDICT short: FAIL: == E1F JUDGE: NOT RUN: not asked for"


def test_e1f_card_compare_from_the_command_line_gives_the_judges_exit_code(day, copy, capsys):
    assert e1f.main(["compare", day, os.path.join(day, "runs"), "--form", "short"]) == 0
    assert capsys.readouterr().out.strip().splitlines()[-1] == "== E1F CARD VERDICT short: PASS"
    os.remove(run_path(copy, "s-matched"))
    assert e1f.main(["compare", copy, os.path.join(copy, "runs"), "--form", "short"]) == 1
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("== E1F CARD VERDICT short: FAIL: ")


# ------------------------------------------------------------------ the controls

@pytest.mark.parametrize("name, record", [("s-learner", 300), ("s-learner", 1500), ("s-matched", 1)])
@pytest.mark.parametrize("field", ["index", "epoch", "flags", "score"])
def test_e1f_card_control_one_record_of_one_run_changed_is_named_at_that_record_and_field(copy, name, record, field):
    value = P0.RECORD.unpack_from(e1f.read_bytes(run_path(copy, name)), record * RB)[P0.SCORE_FIELDS.index(field)]
    set_record(copy, name, record, field, value + 1)
    code, lines = judged(copy, "short")
    head = [line for line in lines if line.startswith("== E1F RUN %s:" % name)][0]
    assert code == 1 and "DIFFERENT: {'record': %d, 'field': '%s', 'card': %d, 'model': %d}" % (
        record, field, value + 1, value) in head, head
    assert verdict(lines).startswith("== E1F CARD VERDICT short: FAIL: == E1F RUN %s: DIFFERENT" % name)


@pytest.mark.parametrize("k, side, what", [(1, "before", "commit(1408)"), (0, "after", "update(1024)")])
def test_e1f_card_control_a_bracket_one_frame_outside_its_window_fails_at_that_operation(copy, k, side, what):
    exp = e1f.read_json(os.path.join(copy, "expect", "s-learner.json"))
    lo, hi = exp["windows"][k]

    def change(rep):
        op = rep["learner"]["ops"][k]
        if side == "before":
            op["next_index_before"] = lo - 1
        else:
            op["next_index_after"] = hi + 1
    edit_json(run_path(copy, "s-learner", "report.json"), change)
    code, lines = judged(copy, "short")
    line = [x for x in lines if x.startswith("   s-learner op %d " % k)][0]
    assert code == 1 and what in line and "OUTSIDE its window [%d, %d]" % (lo, hi) in line, line
    assert "NOT the model's" not in line, "the outcome is the model's: only the bracket fails"


def test_e1f_card_control_a_fabric_that_updates_before_its_indexs_windows_is_seen_at_the_commit(tmp_path):
    lays = {"short": small("short", moved=False)}
    faults = {"short": {"s-learner": {"learner_class": S.UpdateFirst}}}
    folder = build(str(tmp_path / "early"), lays, ("short",), faults)
    code, lines = judged(folder, "short")
    head = [line for line in lines if line.startswith("== E1F RUN s-learner:")][0]
    probe = [line for line in lines if line.startswith("== E1F PROBE s-learner")][0]
    print("CONTROL E1F a fabric that makes its update before its index's windows: %s; %s" % (head, probe[:140]))
    assert code == 1 and "DIFFERENT: {'record': 1408, 'field': 'score'" in head, head
    assert "where the model's set has" in probe, probe


@pytest.mark.parametrize("tap", [0, 31, 63])
def test_e1f_card_control_the_probes_set_with_one_coefficient_moved_by_one_is_named_at_that_tap(copy, tap):
    info = e1f.X.form_info(copy, "short")
    first, count = info["probe"]
    frames = e1f.X.train_frames(copy, "short")[:, 0]
    want = e1f.coefficients(e1f.read_bytes(os.path.join(copy, "named-short.blob")))
    path = run_path(copy, "s-learner")
    data = bytearray(e1f.read_bytes(path))
    for j in range(first, first + count):
        fields = list(P0.RECORD.unpack_from(data, j * RB))
        fields[3] += int(frames[j - 63 + tap])
        P0.RECORD.pack_into(data, j * RB, *fields)
    e1f.write_bytes(path, bytes(data))
    code, lines = judged(copy, "short")
    probe = [line for line in lines if line.startswith("== E1F PROBE s-learner")][0]
    assert code == 1 and "tap %d: %d where the model's set has %d (1 tap(s) differ)" % (tap, want[tap] + 1, want[tap]) \
        in probe, probe
    assert "   tap %2d: card %d, model %d  <- NOT the model's" % (tap, want[tap] + 1, want[tap]) in lines


def test_e1f_card_control_a_blank_records_score_not_zero_is_named_by_the_blank_line(copy):
    set_record(copy, "s-learner", 700, "score", 5)
    hashes_made_to_match(copy, "s-learner")
    code, lines = judged(copy, "short")
    blank = [line for line in lines if line.startswith("== E1F BLANK s-learner")][0]
    assert code == 1 and blank == "== E1F BLANK s-learner: 1 of records 0 to 1407 are not the blank set's; the first, " \
                                  "700: index 700, epoch 0, flags 0, score 5", blank
    assert any(x.startswith("== E1F RUN s-learner: IDENTICAL") for x in lines), "the run's own hashes were made to match"


@pytest.mark.parametrize("field, value, said", [("index", 701, "index 701, epoch 0, flags 0, score 0"),
                                                ("epoch", 1, "index 700, epoch 1, flags 0, score 0"),
                                                ("flags", 1, "index 700, epoch 0, flags 1, score 0")])
def test_e1f_card_control_a_blank_records_index_epoch_or_flags_is_named_by_the_blank_line(copy, field, value, said):
    """The blank line's other three fields, each alone (VE1F's finding 3, F: the score's control alone left the epoch's
    condition untried), the expectation's hashes made to match so that the run's own identity passes."""
    set_record(copy, "s-learner", 700, field, value)
    hashes_made_to_match(copy, "s-learner")
    code, lines = judged(copy, "short")
    blank = [line for line in lines if line.startswith("== E1F BLANK s-learner")][0]
    assert code == 1 and blank == "== E1F BLANK s-learner: 1 of records 0 to 1407 are not the blank set's; the first, " \
                                  "700: %s" % said, blank


def test_e1f_card_control_a_later_piece_seeded_without_its_offset_differs_and_its_first_read_differs(copy):
    lay = small("full")
    r = [x for x in e1f.X.read_order(copy, "full") if x["name"] == "f-matched-p2"][0]
    shutil.rmtree(run_path(copy, "f-matched-p2", ""))
    code, _card = standin.run(copy, r, run_path(copy, "f-matched-p2", ""), seed=lay["seed"])
    assert code == 0
    code, lines = judged(copy, "full")
    head = [line for line in lines if line.startswith("== E1F RUN f-matched-p2:")][0]
    reads = [line for line in lines if line.startswith("== E1F READS matched:")][0]
    assert code == 1 and "DIFFERENT" in head
    assert "DIFFER: read at %d:" % (lay["B"] + 63) in reads, reads


@pytest.mark.parametrize("change, said", [
    (lambda end: end["counts"].update(lrn_count0=end["counts"]["lrn_count0"] + 1), "lrn_count0 17 where the model has 16"),
    (lambda end: end["counts"].update(lrn_made=0), "lrn_made 0 where the model has 1"),
    (lambda end: end.update(lrn_update_at=1024), "lrn_update_at 1024 where the model has 0"),
    (lambda end: end["lrn_status"].update(made=0), "made 0 where the model has 1"),
])
def test_e1f_card_control_an_end_register_wrong_is_named(copy, change, said):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: change(rep["learner"]["end"]))
    code, lines = judged(copy, "short")
    regs = [line for line in lines if line.startswith("   s-learner registers")][0]
    assert code == 1 and said in regs and "NOT the model's" in regs, regs


def test_e1f_card_control_a_matched_card_read_that_moves_a_count_is_named_by_e1fs_judge(copy):
    """The matched filter's lowest calibration read raised above every other, the expectation's hashes made to match:
    its threshold moves to what was the highest read, and E1F's part made from the card's reads is not the
    software's."""
    info = e1f.X.form_info(copy, "short")
    data = e1f.read_bytes(run_path(copy, "s-matched"))
    places = [63 + 64 * g for g in range(96)]          # s-matched's local indexes of the calibration reads
    record = min(places, key=lambda j: P0.RECORD.unpack_from(data, j * RB)[3])
    set_record(copy, "s-matched", record, "score", 1 << 40)
    hashes_made_to_match(copy, "s-matched")
    code, lines = judged(copy, "short", e1f_judge=True)
    line = [x for x in lines if x.startswith("== E1F JUDGE")][0]
    assert code == 1 and "NOT the software's" in line and "base_threshold" in line, line
    assert any(x.startswith("== E1F READS matched: DIFFER: read at %d" % (info["H"] + record)) for x in lines)


def test_e1f_card_control_a_named_read_of_another_epoch_is_refused_by_e1fs_evaluation_by_name(copy):
    set_record(copy, "s-learner", 1536 + 63 + 64 * 3, "epoch", 0)
    hashes_made_to_match(copy, "s-learner")
    code, lines = judged(copy, "short", e1f_judge=True)
    line = [x for x in lines if x.startswith("== E1F JUDGE")][0]
    assert code == 1 and line.startswith("== E1F JUDGE: NOT the software's: E1F's evaluation refused the card's reads, "
                                         "THRESHOLD_MIXED: "), line


def test_e1f_card_control_the_moved_run_the_learners_own_is_not_seen(copy):
    shutil.copy(run_path(copy, "s-learner"), run_path(copy, "s-moved"))
    code, lines = judged(copy, "short")
    control = [x for x in lines if x.startswith("== E1F CONTROL s-moved")][0]
    assert code == 1 and "NOT SEEN" in control, control


def test_e1f_card_control_the_moved_control_not_where_predicted_is_not_seen(copy):
    edit_json(os.path.join(copy, "cases.json"), lambda c: c["forms"]["short"]["moved"]["predicted"].update(record=1409))
    code, lines = judged(copy, "short")
    assert code == 1 and any(x.startswith("== E1F CONTROL s-moved: NOT SEEN: the model's own runs differ first at")
                             for x in lines)


_CARD_PART = {}


def card_part_of(day):
    """The card's part E1F's judge makes of the small day's short form, made once by the judge itself and handed
    back as a copy."""
    if "short" not in _CARD_PART:
        real = e1f.card_part

        def keep(lay, card):
            _CARD_PART["short"] = real(lay, card)
            return _CARD_PART["short"]
        e1f.card_part = keep
        try:
            code, _lines = judged(day, "short", e1f_judge=True)
        finally:
            e1f.card_part = real
        assert code == 0 and "short" in _CARD_PART
    return copy_module.deepcopy(_CARD_PART["short"])


def changed(v):
    """A value of a part's field made other, keeping its kind where it has one."""
    if isinstance(v, bool):
        return not v
    if isinstance(v, (int, float)):
        return v + 1
    if isinstance(v, str):
        return v + "0"
    if isinstance(v, list):
        return [changed(v[0])] + v[1:] if v else [0]
    if isinstance(v, dict):
        return dict(v, changed=1)
    return "changed"


# Written out here, not read from e1f's tuple: a field dropped from the judge's tuple leaves its case here failing.
PART_FIELDS = ("found", "threshold", "k", "above", "m", "threshold_epoch", "blob_sha256", "coefficients", "d_learned",
               "base_found", "base_threshold", "base_above", "base_found_known_threshold", "base_only", "learned_only",
               "noise_base_only", "noise_learned_only", "noise_both", "comparison_refused", "scores_identical_to_stats",
               "core_equals_baseline_on_first_trials", "peak_offset", "flags", "training_replay_differ",
               "scores_not_zero_while_blank", "probe", "epoch_ranks", "trainer_sha256", "named_equals_trainer",
               "stream_sha256", "injection_sha256", "outcomes", "updates", "epoch_starts", "last_window_judged_at",
               "learner_counts", "skips", "held_out_epochs")


@pytest.mark.parametrize("field", PART_FIELDS)
def test_e1f_card_control_a_field_of_the_softwares_part_differing_is_named(day, copy, monkeypatch, field):
    part = card_part_of(day)
    monkeypatch.setattr(e1f, "card_part", lambda lay, card: copy_module.deepcopy(part))
    edit_json(os.path.join(copy, "software-short.json"), lambda s: s.update({field: changed(s[field])}))
    code, lines = judged(copy, "short", e1f_judge=True)
    line = [x for x in lines if x.startswith("== E1F JUDGE")][0]
    assert code == 1 and line.startswith("== E1F JUDGE: NOT the software's: %s " % field), line


def test_e1f_card_the_judges_tuple_is_the_fields_the_controls_change():
    assert e1f.PART_KEYS == PART_FIELDS


def test_e1f_card_control_e1fs_verdict_on_the_cards_reads_differing_from_the_softwares_is_named(copy, monkeypatch):
    calls, real = [], e1f.e1f_verdict

    def first_pass(part):
        calls.append(1)
        return ("PASS", []) if len(calls) == 1 else real(part)
    monkeypatch.setattr(e1f, "e1f_verdict", first_pass)
    code, lines = judged(copy, "short", e1f_judge=True)
    line = [x for x in lines if x.startswith("== E1F JUDGE")][0]
    assert code == 1 and "the verdict PASS where the software's is FAIL" in line, line
    assert verdict(lines) == "== E1F CARD VERDICT short: FAIL: " + line and len(calls) == 2


# ------------------------------------------------------------------ each condition of the verdict alone

def test_e1f_card_the_verdict_fails_on_a_runs_files_missing_or_without_its_pass_line(copy):
    with open(os.path.join(copy, "runs", "s-matched.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write("REFUSED host.run_case INJECT_OVERLAP: planted\n")
    code, lines = judged(copy, "short")
    head = [x for x in lines if x.startswith("== E1F RUN s-matched:")][0]
    assert code == 1 and head.startswith("== E1F RUN s-matched: IDENTICAL") and "no PASS line" in head
    os.remove(run_path(copy, "s-matched"))
    code, lines = judged(copy, "short")
    assert code == 1 and any(x.startswith("== E1F RUN s-matched: NOT RUN or its files unreadable") for x in lines)


def test_e1f_card_the_verdict_fails_on_a_flag_whose_records_the_expectation_was_made_to_match(copy):
    set_record(copy, "s-matched", 100, "flags", 1)
    hashes_made_to_match(copy, "s-matched")
    code, lines = judged(copy, "short")
    head = [x for x in lines if x.startswith("== E1F RUN s-matched:")][0]
    assert code == 1 and "IDENTICAL" in head and "flags 0x1 seen where the model's are 0x0" in head


@pytest.mark.parametrize("key", e1f.X.OP_KEYS)
def test_e1f_card_the_verdict_fails_on_a_key_the_judge_reads_missing_from_an_operation(copy, key):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: rep["learner"]["ops"][1].pop(key))
    code, lines = judged(copy, "short")
    assert code == 1 and "   s-learner op 1 commit: report.json has no %s for it: NOT the model's" % key in lines


@pytest.mark.parametrize("key", e1f.X.END_KEYS)
def test_e1f_card_the_verdict_fails_on_an_end_register_missing(copy, key):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: rep["learner"]["end"].pop(key))
    code, lines = judged(copy, "short")
    regs = [line for line in lines if line.startswith("   s-learner registers")][0]
    assert code == 1 and "report.json has no %s" % key in regs


@pytest.mark.parametrize("key, value", [("outcome", "UPDATE_UNFINISHED"), ("arg", 1407), ("after", 1), ("op", "update")])
def test_e1f_card_the_verdict_fails_on_an_operation_that_is_not_the_models_inside_its_window(copy, key, value):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: rep["learner"]["ops"][1].update({key: value}))
    code, lines = judged(copy, "short")
    line = [x for x in lines if x.startswith("   s-learner op 1 ")][0]
    assert code == 1 and line.endswith(": NOT the model's") and "inside" in line, line


def test_e1f_card_the_verdict_fails_on_a_probe_below_full_rank_and_on_a_set_that_misses_a_record(copy):
    info = e1f.X.form_info(copy, "short")
    first, count = info["probe"]
    path = os.path.join(copy, "expect", "train-short.bin")
    kept = e1f.read_bytes(path)
    e1f.write_bytes(path, bytes(len(kept)))
    code, lines = judged(copy, "short")
    assert code == 1 and "== E1F PROBE s-learner: records 1408 to 1535: the windows rank 0, below 64: no set solved" \
        in lines
    e1f.write_bytes(path, kept)
    last = first + count - 1
    value = P0.RECORD.unpack_from(e1f.read_bytes(run_path(copy, "s-learner")), last * RB)[3]
    set_record(copy, "s-learner", last, "score", value + 1)
    code, lines = judged(copy, "short")
    probe = [x for x in lines if x.startswith("== E1F PROBE s-learner")][0]
    assert code == 1 and probe == "== E1F PROBE s-learner: records 1408 to 1535: the set solved does not give the " \
                                  "card's score at every one of the 128 records", probe


def test_e1f_card_the_verdict_fails_on_a_read_the_statistics_give_otherwise_or_a_read_of_another_index(copy):
    path = os.path.join(copy, "expect", "stats-short-named.bin")
    data = bytearray(e1f.read_bytes(path))
    struct.pack_into("<q", data, 8 * 5, struct.unpack_from("<q", data, 8 * 5)[0] + 1)
    e1f.write_bytes(path, bytes(data))
    code, lines = judged(copy, "short")
    reads = [x for x in lines if x.startswith("== E1F READS named:")][0]
    assert code == 1 and "DIFFER: read at %d:" % (1536 + 63 + 64 * 5) in reads
    set_record(copy, "s-matched", 63, "index", 64)
    code, lines = judged(copy, "short")
    assert code == 1 and "== E1F READS s-matched: RECORD_ORDER the record at place 63 carries index 64" in lines


@pytest.mark.parametrize("name, field, value, model, said", [
    ("s-matched", "epoch", 15, "matched", "epoch 15, flags 0"),
    ("s-learner", "flags", 2, "named", "epoch 1, flags 2"),
])
def test_e1f_card_the_verdict_fails_on_a_reads_epoch_or_flags_alone_with_the_records_made_to_match(copy, name, field,
                                                                                                   value, model, said):
    """A read whose epoch or flags is changed, the expectation's hashes made to match the card's bytes: the run is
    IDENTICAL by its hashes, and the reads' own check sees it."""
    local = 63 + 64 * 3 if name == "s-matched" else 1536 + 63 + 64 * 3
    set_record(copy, name, local, field, value)
    hashes_made_to_match(copy, name)
    code, lines = judged(copy, "short")
    reads = [x for x in lines if x.startswith("== E1F READS %s:" % model)][0]
    assert code == 1 and "DIFFER: read at %d: %s" % (1536 + 63 + 64 * 3, said) in reads, reads


def test_e1f_card_the_verdict_fails_without_the_premise_or_the_software_part(copy):
    os.rename(os.path.join(copy, "software-short.json"), os.path.join(copy, "software-short.kept"))
    code, lines = judged(copy, "short", e1f_judge=True)
    assert code == 1 and any(x.startswith("== E1F JUDGE: NOT RUN: no software part at") for x in lines)
    os.rename(os.path.join(copy, "software-short.kept"), os.path.join(copy, "software-short.json"))
    os.remove(os.path.join(copy, "expect", "short.json"))
    code, lines = judged(copy, "short")
    assert code == 1 and verdict(lines).startswith("== E1F CARD VERDICT short: FAIL: == E1F PREMISE short")


# ------------------------------------------------------------------ the expectations' refusals

@pytest.fixture(scope="module")
def made(tmp_path_factory):
    clean = str(tmp_path_factory.mktemp("e1f-cases"))
    e1f.cases(clean, {"short": small("short")}, {"short": software(small("short"))})
    return clean


@pytest.fixture
def fresh(made, tmp_path):
    out = str(tmp_path / "cases")
    shutil.copytree(made, out)
    return out


def test_e1f_card_a_named_set_not_the_software_parts_is_refused(tmp_path):
    lay = small("short")
    other = dict(software(lay), blob_sha256="0" * 64)
    with pytest.raises(E2CRefusal) as e:
        e1f.cases(str(tmp_path / "x"), {"short": lay}, {"short": other})
    assert e.value.name == "NAMED_SET"
    with pytest.raises(E2CRefusal) as e:
        e1f.cases(str(tmp_path / "y"), {"short": lay}, {})
    assert e.value.name == "NAMED_SET"


@pytest.mark.parametrize("change, name", [
    (lambda c: c["forms"]["short"]["end_counts"].update(lrn_count0=15), "COUNTS_BY_HAND"),
    (lambda c: c["forms"]["short"].update(intended=["SWAP_INDEX", None]), "SCRIPT_WINDOW"),
    (lambda c: c["forms"]["short"].update(named_sha256="0" * 64), "NAMED_SET"),
])
def test_e1f_card_an_expectation_refuses_a_case_that_is_not_the_models(fresh, change, name):
    edit_json(os.path.join(fresh, "cases.json"), change)
    with pytest.raises(E2CRefusal) as e:
        e1f.expect(fresh, "short", part="learner", out=QUIET)
    assert e.value.name == name


def test_e1f_card_an_operation_landing_on_an_unmade_updates_latch_is_refused_script_latch(fresh):
    """VE1F's finding 3, E: no test planted one. The update named at 0 for index 0 is made at once from no window,
    unmade, and its QUANTISE_INPUT is latched at its finish, 256; the commit placed at 1,312 lands on the latch, and the
    library would raise it "latched before this call". The expectation refuses the case, SCRIPT_LATCH, by name."""
    edit_json(os.path.join(fresh, "script-short.json"), lambda s: s[0].update(arg=0))
    with pytest.raises(E2CRefusal) as e:
        e1f.expect(fresh, "short", part="learner", out=QUIET)
    print("CONTROL E1F an operation on an unmade update's latch: %s" % e.value)
    assert e.value.name == "SCRIPT_LATCH" and "s-learner: operation 1 lands on" in str(e.value)


@pytest.mark.parametrize("wins, edge", [([[0, 1024 + 64], [1280, 1408]], "hi"), ([[0, 1024], [1279, 1408]], "lo")])
def test_e1f_card_the_edge_runs_refuse_a_window_whose_edge_gives_another_run(wins, edge):
    """VE1F's finding 3, D: the edges were held through test_e1f_script.py's own runs, not through `e1f.edge_runs`.
    Here, through it: the layout's own windows give three runs that are one; a window that reaches an index where its
    operation is refused (the update's hi past its u: SWAP_INDEX; the commit's lo before the update's finish:
    UPDATE_UNFINISHED) gives another run at that edge, refused EDGES_DIFFER by name."""
    lay = small("short", moved=False)
    found = e1f.edge_runs(lay, lay["script"], lay["windows"])
    assert [found[k]["same"] for k in ("canonical", "lo", "hi")] == [True, True, True]
    assert (found["lo"]["placed"], found["hi"]["placed"]) == ([0, 1280], [1024, 1408])
    with pytest.raises(E2CRefusal) as e:
        e1f.edge_runs(lay, lay["script"], wins)
    print("CONTROL E1F the edge runs, the windows %r: %s" % (wins, str(e.value)[:110]))
    assert e.value.name == "EDGES_DIFFER" and ("every operation at its %s " % edge) in str(e.value)


def test_e1f_card_the_premise_refuses_a_piece_or_a_read_not_the_continuous_streams(fresh):
    e1f.expect(fresh, "short", out=QUIET)
    path = os.path.join(fresh, "expect", "stream-short.json")
    edit_json(path, lambda s: s["piece_samples_sha256"].update({"0": "0" * 64}))
    with pytest.raises(E2CRefusal) as e:
        e1f.join(fresh, "short", out=QUIET)
    assert e.value.name == "PIECE_SAMPLES"
    e1f.expect(fresh, "short", part="stream", out=QUIET)
    reads = os.path.join(fresh, "expect", "stats-short-matched.bin")
    data = bytearray(e1f.read_bytes(reads))
    struct.pack_into("<q", data, 0, struct.unpack_from("<q", data, 0)[0] + 1)
    e1f.write_bytes(reads, bytes(data))
    with pytest.raises(E2CRefusal) as e:
        e1f.join(fresh, "short", out=QUIET)
    assert e.value.name == "PIECE_READS"
