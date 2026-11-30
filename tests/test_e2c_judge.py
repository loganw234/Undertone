"""E2C: the judge, on the small day through the stand-in, and each of its controls failing at the place it names.

THE DAY (`day`): both forms of the small layout (tests/test_e2c_support.py), their cases with E2F's software part of
each, the model's expectations, and every run of each form through host.run_case and the stand-in
(hw/e2c/standin.py). The judge is `hw.e2c.e2c.compare`, with E2F's own probe and E2F's own evaluation and verdict.
The statistics' floor of crossings is lowered to 1 for the whole module (`floor`, test_e2c_support), since the small
plan's 104 signal-free reads give one crossing at 0.01. At the small plan E2F's verdict is FAIL for the card's part and
the software's alike, its plan not one of E2F's stated forms; the judge holds the two equal.

THE CONTROLS, each alone on a copy of the day, each with what it predicts:
  - one record of one run changed, in each field, in a learner run and in a held piece: DIFFERENT at that record;
  - an operation's bracket one frame outside its window, each side alone, a commit early and a reset and an update
    late, the model's outcome kept: OUTSIDE its window, at that operation;
  - the reset made a frame late in the stand-in's fabric: with E2F's r = u_t the same run (docs/host/e2c.md, limit 7),
    and with both resets at u_t + 63 the window judged at u_t + 64 is lost: DIFFERENT first at the next commit;
  - the probe's set with one coefficient moved by one, at taps 0, 31 and 63: the probe names that tap;
  - a later piece seeded without its offset: DIFFERENT, and its first read DIFFERs;
  - the end registers' reset_named, lrn_count1 or lrn_reset_at wrong: named;
  - E2F's verdict on the card's reads differing from the software's: named;
and each condition of the verdict broken alone, each FAIL by its own line.
"""
import copy as copy_module
import json
import os
import shutil
import struct

import pytest

from model import learner as ML

from hw.e0c import pieces as P0
from hw.e2c import e2c, standin

import test_e2c_support as S

RB = P0.RECORD_BYTES


@pytest.fixture(scope="module", autouse=True)
def floor():
    with S.floor():
        yield


def build(folder, layouts, forms=("short", "full"), faults=None):
    S.cases(folder, layouts)
    for form in forms:
        e2c.expect(folder, form, out=lambda line: None)
        e2c.standin_day(folder, form, faults=(faults or {}).get(form))
    return folder


@pytest.fixture(scope="module")
def day(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("e2c-day"))
    return build(folder, {"short": S.small("short"), "full": S.small("full")})


@pytest.fixture
def copy(day, tmp_path):
    out = str(tmp_path / "day")
    shutil.copytree(day, out)
    return out


def judged(folder, form, e2f=False):
    """The judge on a day's runs. E2F's judge on the card's reads, about a second and a half at the small plan, is
    asked for only by the tests that hold it or a PASS; the others' verdicts carry its NOT RUN after their own line."""
    lines = []
    code = e2c.compare(folder, os.path.join(folder, "runs"), form, out=lines.append, e2f=e2f)
    return code, lines


def verdict(lines):
    return [line for line in lines if line.startswith("== E2C CARD VERDICT")][0]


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
    data = bytearray(e2c.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(data, record * RB))
    fields[P0.SCORE_FIELDS.index(field)] = value
    P0.RECORD.pack_into(data, record * RB, *fields)
    e2c.write_bytes(path, bytes(data))
    return fields


# ------------------------------------------------------------------ the day as it should go

@pytest.mark.parametrize("form", ["short", "full"])
def test_e2c_the_small_day_through_the_stand_in_passes_every_check(day, form):
    code, lines = judged(day, form, e2f=True)
    assert code == 0 and verdict(lines) == "== E2C CARD VERDICT %s: PASS" % form, verdict(lines)
    runs = [line for line in lines if line.startswith("== E2C RUN ")]
    assert len(runs) == (4 if form == "short" else 12) and all(": IDENTICAL, " in line for line in runs)
    learner = "s-learner" if form == "short" else "f-learner-p0"
    ops = [line for line in lines if line.startswith("   %s op " % learner)]
    assert len(ops) == 34 and all("inside" in line and "NOT" not in line for line in ops)
    assert "   %s registers at the end: 20 of 20 the model's" % learner in lines
    assert any(line.startswith("== E2C PROBE %s: records 8576 to 8703: the windows rank 64; the set solved from the "
                               "card's own score words is the model's named set at all 64 taps" % learner)
               for line in lines)
    assert sum(1 for line in lines if line.startswith("== E2C READS ") and "each the continuous stream's" in line) == 3
    assert "== E2C E2F JUDGE: every entry's counts and the part's checks the software part's; E2F's verdict FAIL, the " \
           "software's" in lines
    if form == "short":
        assert any(line.startswith("== E2C CONTROL s-moved: SEEN: different from s-learner's model first at record "
                                   "7040, score") for line in lines)


def test_e2c_leaving_e2fs_judge_out_fails_the_verdict_by_name(day):
    code, lines = judged(day, "short", e2f=False)
    assert code == 1 and verdict(lines) == "== E2C CARD VERDICT short: FAIL: == E2C E2F JUDGE: NOT RUN: not asked for"


def test_e2c_compare_from_the_command_line_gives_the_judges_exit_code(day, capsys):
    assert e2c.main(["compare", day, os.path.join(day, "runs"), "--form", "short"]) == 0
    assert capsys.readouterr().out.strip().splitlines()[-1] == "== E2C CARD VERDICT short: PASS"


def test_e2c_compare_from_the_command_line_exits_1_on_a_fail(copy, capsys):
    os.remove(run_path(copy, "s-e1"))
    assert e2c.main(["compare", copy, os.path.join(copy, "runs"), "--form", "short"]) == 1
    assert capsys.readouterr().out.strip().splitlines()[-1].startswith("== E2C CARD VERDICT short: FAIL: ")


# ------------------------------------------------------------------ the brief's controls

@pytest.mark.parametrize("name, record", [("s-learner", 2053), ("s-learner", 8600), ("s-frozen", 300), ("s-e1", 1)])
@pytest.mark.parametrize("field", ["index", "epoch", "flags", "score"])
def test_e2c_control_one_record_of_one_run_changed_is_named_at_that_record_and_field(copy, name, record, field):
    value = P0.RECORD.unpack_from(e2c.read_bytes(run_path(copy, name)), record * RB)[P0.SCORE_FIELDS.index(field)]
    set_record(copy, name, record, field, value + 1)
    code, lines = judged(copy, "short")
    head = [line for line in lines if line.startswith("== E2C RUN %s:" % name)][0]
    assert code == 1 and "DIFFERENT: {'record': %d, 'field': '%s', 'card': %d, 'model': %d}" % (
        record, field, value + 1, value) in head, head
    assert verdict(lines).startswith("== E2C CARD VERDICT short: FAIL: == E2C RUN %s: DIFFERENT" % name)


@pytest.mark.parametrize("k, side, what", [(1, "before", "commit(896)"), (7, "after", "reset(2048)"),
                                           (6, "after", "update(2048)"), (24, "before", "reset(6144)")])
def test_e2c_control_a_bracket_one_frame_outside_its_window_fails_at_that_operation(copy, k, side, what):
    exp = e2c.read_json(os.path.join(copy, "expect", "s-learner.json"))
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
    assert verdict(lines).endswith(line.strip()) or line.strip() in verdict(lines)


class LateReset(ML.Learner):
    """A fabric whose reset is made a frame late: in the step that takes frame r + 1."""

    def _reset_due(self, n):
        return n == self._reset["r"] + 2


def test_e2c_control_a_reset_a_frame_late_is_unseen_at_r_u_t_and_seen_at_u_t_plus_63(tmp_path):
    lays = {"short": S.small("short", moved=False)}
    late = {"short": {"s-learner": {"learner_class": LateReset}}}
    unseen = build(str(tmp_path / "at-u"), lays, ("short",), late)
    code, lines = judged(unseen, "short", e2f=True)
    assert code == 0, "limit 7: with r = u_t a reset a frame late gives the same run: %s" % verdict(lines)
    lays63 = {"short": S.small("short", moved=False, offset=63)}
    assert e2c.named_set(lays63["short"]) == e2c.named_set(lays["short"]), "u_t + 63 is E2F's equivalent argument"
    seen = build(str(tmp_path / "at-u63"), lays63, ("short",), late)
    code, lines = judged(seen, "short")
    head = [line for line in lines if line.startswith("== E2C RUN s-learner:")][0]
    assert code == 1 and "DIFFERENT: {'record': 2944, 'field': 'score'" in head, head
    regs = [line for line in lines if line.startswith("   s-learner registers")][0]
    assert "lrn_count0 23 where the model has 24" in regs, regs


@pytest.mark.parametrize("tap", [0, 31, 63])
def test_e2c_control_the_probes_set_with_one_coefficient_moved_by_one_is_named_at_that_tap(copy, tap):
    info = e2c.form_info(copy, "short")
    first, count = info["probe"]
    frames = e2c.train_frames(copy, "short")[:, 0]               # the stream's frames from 0: record j's window ends at j
    want = e2c.coefficients(e2c.read_bytes(os.path.join(copy, "named-short.blob")))
    path = run_path(copy, "s-learner")
    data = bytearray(e2c.read_bytes(path))
    for j in range(first, first + count):
        fields = list(P0.RECORD.unpack_from(data, j * RB))
        fields[3] += int(frames[j - 63 + tap])
        P0.RECORD.pack_into(data, j * RB, *fields)
    e2c.write_bytes(path, bytes(data))
    code, lines = judged(copy, "short")
    probe = [line for line in lines if line.startswith("== E2C PROBE s-learner")][0]
    assert code == 1 and "tap %d: %d where the model's set has %d (1 tap(s) differ)" % (tap, want[tap] + 1, want[tap]) \
        in probe, probe
    assert "   tap %2d: card %d, model %d  <- NOT the model's" % (tap, want[tap] + 1, want[tap]) in lines


def test_e2c_control_a_later_piece_seeded_without_its_offset_differs_and_its_first_read_differs(copy):
    lay = S.small("full")
    r = [x for x in e2c.read_order(copy, "full") if x["name"] == "f-frozen-p2"][0]
    shutil.rmtree(run_path(copy, "f-frozen-p2", ""))
    code, _card = standin.run(copy, r, run_path(copy, "f-frozen-p2", ""), seed=lay["seed"])
    assert code == 0
    code, lines = judged(copy, "full")
    head = [line for line in lines if line.startswith("== E2C RUN f-frozen-p2:")][0]
    reads = [line for line in lines if line.startswith("== E2C READS frozen:")][0]
    assert code == 1 and "DIFFERENT" in head
    assert "DIFFER: read at %d:" % (lay["B"] + 63) in reads, reads


@pytest.mark.parametrize("change, said", [
    (lambda end: (end["lrn_status"].update(reset_named=1),
                  end.update(lrn_status_word=end["lrn_status_word"] | (1 << 6))), "reset_named 1 where the model has 0"),
    (lambda end: end["counts"].update(lrn_count1=end["counts"]["lrn_count1"] + 1), "lrn_count1 25 where the model has 24"),
    (lambda end: end.update(lrn_reset_at=6144), "lrn_reset_at 6144 where the model has 0"),
])
def test_e2c_control_an_end_register_wrong_is_named(copy, change, said):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: change(rep["learner"]["end"]))
    code, lines = judged(copy, "short")
    regs = [line for line in lines if line.startswith("   s-learner registers")][0]
    assert code == 1 and said in regs and "NOT the model's" in regs, regs


def test_e2c_control_e2fs_verdict_on_the_cards_reads_differing_from_the_softwares_is_named(copy, monkeypatch):
    """E2F's verdict on the card's part PASS where the software part's is FAIL: a verdict wrapped inside the test, the
    card's part (judged first) PASS and the software's as E2F gives it."""
    calls, real = [], e2c.e2f_verdict

    def first_pass(part):
        calls.append(1)
        return ("PASS", []) if len(calls) == 1 else real(part)
    monkeypatch.setattr(e2c, "e2f_verdict", first_pass)
    code, lines = judged(copy, "short", e2f=True)
    line = [x for x in lines if x.startswith("== E2C E2F JUDGE")][0]
    assert code == 1 and "the verdict PASS where the software's is FAIL" in line, line
    assert verdict(lines) == "== E2C CARD VERDICT short: FAIL: " + line and len(calls) == 2


_CARD_PART = {}


def card_part_of(day):
    """The card's part E2F's judge makes of the small day's short form, made once by the judge itself (its own
    `card_part`, recorded as compare calls it) and handed back as a copy."""
    if "short" not in _CARD_PART:
        real = e2c.card_part

        def keep(lay, card):
            _CARD_PART["short"] = real(lay, card)
            return _CARD_PART["short"]
        e2c.card_part = keep
        try:
            code, _lines = judged(day, "short", e2f=True)
        finally:
            e2c.card_part = real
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


# Written out here, not read from e2c's tuples: a field dropped from the judge's tuple leaves its case here failing.
ENTRY_FIELDS = ("epoch", "found", "threshold", "k", "above", "m", "threshold_epoch", "blob_sha256", "coefficients",
                "scores_identical_to_stats", "core_agrees", "pairs")
PART_FIELDS = ("flags", "training_replay_differ", "probe", "epoch_ranks", "drift", "stream_sha256", "injection_sha256",
               "outcomes", "updates", "resets_made", "epoch_starts", "last_window_judged_at", "held_out_epochs")


@pytest.mark.parametrize("field", ENTRY_FIELDS)
def test_e2c_control_an_entrys_field_on_the_card_differing_from_the_softwares_is_named(day, copy, monkeypatch, field):
    """Every field the judge holds an entry to, changed alone in the software part's named entry (reset g=8): named.
    The card's part is the judge's own of the day, made once (`card_part_of`), so that each case costs a comparison."""
    part = card_part_of(day)
    monkeypatch.setattr(e2c, "card_part", lambda lay, card: copy_module.deepcopy(part))

    def change(s):
        e = [x for x in s["entries"] if (x["model"], x["g"]) == ("reset", 8)][0]
        e[field] = changed(e[field])
    edit_json(os.path.join(copy, "software-short.json"), change)
    code, lines = judged(copy, "short", e2f=True)
    line = [x for x in lines if x.startswith("== E2C E2F JUDGE")][0]
    assert code == 1 and line.startswith("== E2C E2F JUDGE: NOT the software's: reset g=8 %s " % field), line


@pytest.mark.parametrize("field", PART_FIELDS)
def test_e2c_control_a_part_check_of_the_softwares_differing_is_named(day, copy, monkeypatch, field):
    """Every part check the judge holds, changed alone in the software part: named."""
    part = card_part_of(day)
    monkeypatch.setattr(e2c, "card_part", lambda lay, card: copy_module.deepcopy(part))
    edit_json(os.path.join(copy, "software-short.json"), lambda s: s.update({field: changed(s[field])}))
    code, lines = judged(copy, "short", e2f=True)
    line = [x for x in lines if x.startswith("== E2C E2F JUDGE")][0]
    assert code == 1 and line.startswith("== E2C E2F JUDGE: NOT the software's: %s " % field), line


def test_e2c_the_judges_tuples_are_the_fields_the_controls_change():
    """A field added to the judge's tuples without a control here is seen: the tuples are the controls' fields."""
    assert e2c.ENTRY_KEYS == ENTRY_FIELDS and e2c.PART_KEYS == PART_FIELDS


def test_e2c_e2fs_evaluation_refusing_the_cards_reads_fails_by_its_name(copy):
    """A frozen read of another epoch (hashes made to match): E2F's evaluation refuses it, THRESHOLD_MIXED, by name."""
    set_record(copy, "s-frozen", 63 + 64 * 3, "epoch", 15)
    data = e2c.read_bytes(run_path(copy, "s-frozen"))
    whole, blocks = P0.block_hashes(data, e2c.BLOCK)
    edit_json(os.path.join(copy, "expect", "s-frozen.json"), lambda e: e.update(sha256=whole, blocks=blocks))
    code, lines = judged(copy, "short", e2f=True)
    line = [x for x in lines if x.startswith("== E2C E2F JUDGE")][0]
    assert code == 1 and line.startswith("== E2C E2F JUDGE: NOT the software's: E2F's evaluation refused the card's "
                                         "reads, THRESHOLD_MIXED: "), line


def test_e2c_e2fs_evaluation_failing_on_missing_card_reads_fails_by_what_it_raised(copy):
    """s-e1's records gone: its reads are missing, E1's split asserts, and the judge says it could not read them."""
    os.remove(run_path(copy, "s-e1"))
    code, lines = judged(copy, "short", e2f=True)
    line = [x for x in lines if x.startswith("== E2C E2F JUDGE")][0]
    assert code == 1 and line.startswith("== E2C E2F JUDGE: NOT the software's: E2F's evaluation could not read the "
                                         "card's part (AssertionError"), line


def test_e2c_control_a_card_read_that_moves_an_entrys_count_is_named_by_e2fs_judge(copy):
    """One of the frozen model's card reads, the last calibration read, raised above every other: its signal-free
    crossing count moves, and E2F's entry made from the card's reads is not the software's. The expectation's hashes
    are made to match the card's bytes, so that the run's own identity passes and this check and the reads' see it."""
    info = e2c.form_info(copy, "short")
    record = info["H"] + 63 + 64 * (S.M1 - 1) - info["H"]          # s-frozen's local index of the last calibration read
    set_record(copy, "s-frozen", record, "score", 1 << 40)
    data = e2c.read_bytes(run_path(copy, "s-frozen"))
    whole, blocks = P0.block_hashes(data, e2c.BLOCK)
    edit_json(os.path.join(copy, "expect", "s-frozen.json"), lambda e: e.update(sha256=whole, blocks=blocks))
    code, lines = judged(copy, "short", e2f=True)
    line = [x for x in lines if x.startswith("== E2C E2F JUDGE")][0]
    assert code == 1 and "NOT the software's" in line and "frozen g=None" in line, line
    assert any(x.startswith("== E2C READS frozen: DIFFER") for x in lines)


# ------------------------------------------------------------------ each condition of the verdict alone

def only_failing(lines):
    return [x for x in lines if ("NOT" in x or "DIFFER" in x or "OUTSIDE" in x or "FAIL" in x or "did not end" in x
                                 or "flags 0x" in x) and not x.startswith("   tap")]


def test_e2c_the_verdict_fails_on_a_runs_files_missing(copy):
    os.remove(run_path(copy, "s-e1"))
    code, lines = judged(copy, "short")
    assert code == 1 and any(x.startswith("== E2C RUN s-e1: NOT RUN or its files unreadable") for x in lines)


def test_e2c_the_verdict_fails_on_a_run_without_its_pass_line(copy):
    with open(os.path.join(copy, "runs", "s-frozen.log"), "w", encoding="utf-8", newline="\n") as f:
        f.write("REFUSED host.run_case INJECT_OVERLAP: planted\n")
    code, lines = judged(copy, "short")
    head = [x for x in lines if x.startswith("== E2C RUN s-frozen:")][0]
    assert code == 1 and head.startswith("== E2C RUN s-frozen: IDENTICAL") and "no PASS line" in head


def test_e2c_the_verdict_fails_on_a_flag_whose_records_the_expectation_was_made_to_match(copy):
    set_record(copy, "s-e1", 100, "flags", 1)
    exp_path = os.path.join(copy, "expect", "s-e1.json")
    data = e2c.read_bytes(run_path(copy, "s-e1"))
    whole, blocks = P0.block_hashes(data, e2c.BLOCK)
    edit_json(exp_path, lambda e: e.update(sha256=whole, blocks=blocks))
    code, lines = judged(copy, "short")
    head = [x for x in lines if x.startswith("== E2C RUN s-e1:")][0]
    assert code == 1 and "IDENTICAL" in head and "flags 0x1 seen where the model's are 0x0" in head


@pytest.mark.parametrize("key", e2c.OP_KEYS)
def test_e2c_the_verdict_fails_on_a_key_the_judge_reads_missing_from_an_operation(copy, key):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: rep["learner"]["ops"][7].pop(key))
    code, lines = judged(copy, "short")
    assert code == 1 and "   s-learner op 7 reset: report.json has no %s for it: NOT the model's" % key in lines


@pytest.mark.parametrize("key", e2c.END_KEYS)
def test_e2c_the_verdict_fails_on_an_end_register_missing(copy, key):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: rep["learner"]["end"].pop(key))
    code, lines = judged(copy, "short")
    regs = [line for line in lines if line.startswith("   s-learner registers")][0]
    assert code == 1 and "report.json has no %s" % key in regs


@pytest.mark.parametrize("key, value", [("outcome", "SWAP_INDEX"), ("arg", 2047), ("after", 1), ("op", "update")])
def test_e2c_the_verdict_fails_on_an_operation_that_is_not_the_models_inside_its_window(copy, key, value):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: rep["learner"]["ops"][7].update({key: value}))
    code, lines = judged(copy, "short")
    line = [x for x in lines if x.startswith("   s-learner op 7 ")][0]
    assert code == 1 and line.endswith(": NOT the model's") and "inside" in line, line


@pytest.mark.parametrize("change, said", [
    (lambda end: end.update(lrn_refusal="RESET_PENDING"), "lrn_refusal 'RESET_PENDING' where the model has None"),
    (lambda end: end.update(lrn_update_at=7168), "lrn_update_at 7168 where the model has 0"),
    (lambda end: end["caps"].update(lrn_cap_update_frames=255), "lrn_cap_update_frames 255 where the model has 256"),
    (lambda end: end.update(lrn_status_word=end["lrn_status_word"] | (1 << 7)), "a bit the definition does not declare"),
    (lambda end: end.update(lrn_status_word=end["lrn_status_word"] ^ (1 << 6)), "is not its 7 bits"),
    (lambda end: end["lrn_status"].update(made=0), "made 0 where the model has 1"),
])
def test_e2c_the_verdict_fails_on_each_other_end_register_wrong(copy, change, said):
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: change(rep["learner"]["end"]))
    code, lines = judged(copy, "short")
    regs = [line for line in lines if line.startswith("   s-learner registers")][0]
    assert code == 1 and said in regs, regs


def test_e2c_the_verdict_fails_on_a_run_that_says_it_wrote_fewer_records(copy):
    edit_json(run_path(copy, "s-e1", "report.json"), lambda rep: rep["run"].update(records=rep["run"]["records"] - 1))
    code, lines = judged(copy, "short")
    head = [x for x in lines if x.startswith("== E2C RUN s-e1:")][0]
    assert code == 1 and "IDENTICAL" in head and "did not end with every record" in head


def test_e2c_the_verdict_fails_on_a_read_whose_record_carries_another_index(copy):
    set_record(copy, "s-frozen", 63, "index", 64)
    code, lines = judged(copy, "short")
    assert code == 1 and "== E2C READS s-frozen: RECORD_ORDER the record at place 63 carries index 64" in lines


def test_e2c_the_verdict_fails_on_a_probe_below_full_rank_and_on_a_set_that_misses_a_record(copy):
    info = e2c.form_info(copy, "short")
    first, count = info["probe"]
    path = os.path.join(copy, "expect", "train-short.bin")
    kept = e2c.read_bytes(path)
    e2c.write_bytes(path, bytes(len(kept)))
    code, lines = judged(copy, "short")
    assert code == 1 and "== E2C PROBE s-learner: records 8576 to 8703: the windows rank 0, below 64: no set solved" \
        in lines
    e2c.write_bytes(path, kept)
    last = first + count - 1
    value = P0.RECORD.unpack_from(e2c.read_bytes(run_path(copy, "s-learner")), last * RB)[3]
    set_record(copy, "s-learner", last, "score", value + 1)
    code, lines = judged(copy, "short")
    probe = [x for x in lines if x.startswith("== E2C PROBE s-learner")][0]
    assert code == 1 and probe == "== E2C PROBE s-learner: records 8576 to 8703: the set solved does not give the " \
                                  "card's score at every one of the 128 records", probe


def test_e2c_the_verdict_fails_with_no_software_part_or_no_learner_operations(copy):
    os.rename(os.path.join(copy, "software-short.json"), os.path.join(copy, "software-short.kept"))
    code, lines = judged(copy, "short", e2f=True)
    assert code == 1 and any(x.startswith("== E2C E2F JUDGE: NOT RUN: no software part at") for x in lines)
    os.rename(os.path.join(copy, "software-short.kept"), os.path.join(copy, "software-short.json"))
    edit_json(run_path(copy, "s-learner", "report.json"), lambda rep: rep["learner"]["ops"].pop())
    code, lines = judged(copy, "short", e2f=True)
    assert code == 1 and "== E2C E2F JUDGE: NOT RUN: the learner's run has not its records before H and its 34 " \
                         "operations" in lines


def test_e2c_the_verdict_fails_on_a_read_the_statistics_give_otherwise(copy):
    path = os.path.join(copy, "expect", "stats-short-named.bin")
    data = bytearray(e2c.read_bytes(path))
    struct.pack_into("<q", data, 8 * 5, struct.unpack_from("<q", data, 8 * 5)[0] + 1)
    e2c.write_bytes(path, bytes(data))
    code, lines = judged(copy, "short")
    reads = [x for x in lines if x.startswith("== E2C READS named:")][0]
    assert code == 1 and "DIFFER: read at %d:" % (S.H + 63 + 64 * 5) in reads
    assert all(": IDENTICAL, " in x for x in lines if x.startswith("== E2C RUN "))


@pytest.mark.parametrize("field, value, said", [("epoch", 15, "epoch 15, flags 0"), ("flags", 2, "epoch 0, flags 2")])
def test_e2c_the_verdict_fails_on_a_reads_epoch_or_flags_alone_with_the_records_made_to_match(copy, field, value, said):
    """A read whose epoch or flags is changed, the expectation's hashes made to match the card's bytes: the run is
    IDENTICAL by its hashes, and the reads' own check alone sees it (the flags check of the run as well, for flags)."""
    name = "s-e1" if field == "flags" else "s-frozen"
    set_record(copy, name, 63 + 64 * 3, field, value)
    data = e2c.read_bytes(run_path(copy, name))
    whole, blocks = P0.block_hashes(data, e2c.BLOCK)
    edit_json(os.path.join(copy, "expect", name + ".json"), lambda e: e.update(sha256=whole, blocks=blocks))
    code, lines = judged(copy, "short")
    model = "e1" if field == "flags" else "frozen"
    reads = [x for x in lines if x.startswith("== E2C READS %s:" % model)][0]
    assert code == 1 and "DIFFER: read at %d: %s" % (S.H + 63 + 64 * 3, said) in reads, reads


def test_e2c_the_reads_check_refuses_more_reads_than_the_continuous_stream_has(copy):
    """Every read the stream has, each right, and one more after them (a run read twice, say): DIFFER by the count."""
    info = e2c.form_info(copy, "short")
    reads = {}
    for model in e2c.MODELS:
        epoch = info["named_epoch"] if model == "named" else 0
        reads[model] = [(info["H"] + 63 + 64 * k, epoch, 0, s) for k, s in enumerate(e2c.stats_reads(copy, "short", model))]
    lines, bad = e2c.reads_lines(copy, "short", reads, info, {"named": 16, "frozen": 0, "e1": 0})
    assert bad is None and all("each the continuous stream's" in x for x in lines)
    reads["e1"].append((info["L"] + 63, 0, 0, 0))
    lines, bad = e2c.reads_lines(copy, "short", reads, info, {"named": 16, "frozen": 0, "e1": 0})
    n = S.M1 + 2 * S.N
    assert bad == "== E2C READS e1: DIFFER: the card gave %d reads; the continuous stream has %d" % (n + 1, n)


def test_e2c_the_verdict_fails_when_the_moved_control_is_not_where_e2f_predicts(copy):
    edit_json(os.path.join(copy, "cases.json"),
              lambda c: c["forms"]["short"]["moved"]["predicted"].update(record=7041))
    code, lines = judged(copy, "short")
    assert code == 1 and any(x.startswith("== E2C CONTROL s-moved: NOT SEEN: the model's own runs differ first at")
                             for x in lines)


def test_e2c_the_verdict_fails_when_the_moved_run_is_the_learners(copy):
    shutil.copy(run_path(copy, "s-learner"), run_path(copy, "s-moved"))
    code, lines = judged(copy, "short")
    control = [x for x in lines if x.startswith("== E2C CONTROL s-moved")][0]
    assert code == 1 and "NOT SEEN" in control


def test_e2c_the_verdict_fails_without_the_premise(copy):
    os.remove(os.path.join(copy, "expect", "short.json"))
    code, lines = judged(copy, "short")
    assert code == 1 and any(x.startswith("== E2C PREMISE short: NOT EQUAL or not made") for x in lines)
    assert verdict(lines).startswith("== E2C CARD VERDICT short: FAIL: == E2C PREMISE short")
