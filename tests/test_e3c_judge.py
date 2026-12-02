"""E3C: the judge of the card's records (hw/e3c/e3c.py compare), on the tiny day and on the stated path.

THE TINY DAY (tests/test_e3c_support.py): its 8 full runs and 3 short ones, written as the box leaves them, PASS: every
run IDENTICAL, every kept record the model's, the premise EQUAL, the station's card part E3's own `evaluate` on the
card's learned reads and EQUAL to E3's own continuous part key for key; the short form's control SEEN. E3's judge is
not asked of the tiny day: its plan is not one E3 states.

Then each fault alone, each FAIL by the line that says why:
  - one field of a kept read changed, in a learned run and in a matched run: that read named;
  - a learned at-injection read raised over its threshold, the expectation made to match, so that every run reads
    IDENTICAL: the card part DIFFERS in found and in the judge's counts;
  - a matched read changed, the expectation made to match: the part NOT MADE, the card's baseline not the statistics';
  - a learned run's replay read back one hash off: the run's line, and the part DIFFERS in blocks_sha256;
  - the learned piece 0's first record at epoch 0, the expectation made to match: DIFFERS in first_new_epoch_index;
  - a flag in a learned run's hashes, the expectation made to match: DIFFERS in flags;
  - each other condition of the verdict alone: the premise not EQUAL; a run's report missing; its PASS line missing;
    the box's hash of its records, by hashlib and by coreutils; its guard; its reads missing; no reference part;
  - the short form's control predicted a record late, or s-swapped's records the ordered run's: NOT SEEN.

THE STATED PATH, with E3's committed parts standing in for the four card parts: E3's own judge prints
docs/studies/e3/run/judge-output.txt byte for byte, and compare PASSES; one count changed by one, every field that
follows from it moved with it, makes the output differ, and the verdict FAIL; a judge that prints one line more, or
returns 1, FAILs; three stations FAIL, NOT RUN. When E3's committed parts are of another definition than the tree's,
that test holds that the hash is their only difference and skips by name, E3C-E3-RECORD-STALE.
"""
import json
import os

import pytest

from spec import constants as C

import test_e3s_experiment as E3

from hw.e0c import pieces as P0
from hw.e3c import e3c

import test_e3c_support as S


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


def change_record(path, k, field, value):
    with open(path, "rb") as f:
        data = f.read()
    rec = list(P0.RECORD.unpack_from(data, 21 * k))
    rec[P0.SCORE_FIELDS.index(field)] = value(rec[P0.SCORE_FIELDS.index(field)])
    with open(path, "wb") as f:
        f.write(data[:21 * k] + P0.RECORD.pack(*rec) + data[21 * (k + 1):])


def failed(code, lines, *phrases):
    said = "\n".join(lines)
    assert code == 1 and "== E3 CARD VERDICT full: FAIL" in said, said[-600:]
    for phrase in phrases:
        assert phrase in said, (phrase, said[-1500:])
        print("CONTROL e3c judge: %s" % next(line for line in lines if phrase in line).strip()[:400])
    return said


def test_e3c_the_tiny_day_passes_every_run_identical_and_its_part_e3s_own_key_for_key():
    d = S.day()
    code, record, lines = S.judge(d["runs"])
    said = "\n".join(lines)
    assert code == 0 and record["verdict"] == "PASS", said
    assert said.count("IDENTICAL, 16384 records, every kept record the model's") == 8
    assert "== E3C PREMISE TA: EQUAL" in said and "TA: EQUAL to its reference part, key for key" in said
    assert "E3's own judge: not asked (not the stated run)" in said and lines[-1].startswith("== E3 CARD VERDICT full: PASS")
    assert record["parts"]["TA"] == d["refs"]["TA"]
    assert record["checks"]["TA"]["core_equals_baseline"] is True
    code, record, lines = S.judge(d["runs"], form="short")
    assert code == 0 and "== E3C CONTROL s-swapped: SEEN" in "\n".join(lines), lines
    assert lines[-1] == "== E3 CARD VERDICT short: PASS"


def test_e3c_a_kept_read_changed_in_any_field_is_named_at_that_read(tmp_path):
    for name, k in (("TA-p2-learned", 41), ("TA-p0-matched", 3)):
        for field in P0.SCORE_FIELDS:
            runs = S.runs_copy(tmp_path / ("%s-%s" % (name, field)))
            change_record(os.path.join(runs, name, "reads.bin"), k, field, lambda v: v ^ 1)
            code, _record, lines = S.judge(runs)
            if field == "index":
                failed(code, lines, "== E3C RUN %s: NOT AS IT MUST BE" % name, "RECORD_ORDER")
            else:
                failed(code, lines, "== E3C RUN %s: NOT AS IT MUST BE" % name,
                       "its reads differ from the model's first at record %d, %s" % (63 + 64 * k, field))


def at_injection_below(part_threshold, path):
    with open(path, "rb") as f:
        data = f.read()
    for k in range(3, len(data) // 21, 4):
        if P0.RECORD.unpack_from(data, 21 * k)[3] <= part_threshold:
            return k
    raise AssertionError("no at-injection read below the threshold")


def test_e3c_control_a_learned_read_over_its_threshold_with_its_expectation_made_to_match_changes_the_part(tmp_path):
    d = S.day()
    folder, runs = S.cases_copy(tmp_path), S.runs_copy(tmp_path)
    name = "TA-p1-learned"
    k = at_injection_below(d["refs"]["TA"]["threshold"], os.path.join(runs, name, "reads.bin"))
    for path in (os.path.join(runs, name, "reads.bin"), os.path.join(folder, "expect", name + ".reads")):
        change_record(path, k, "score", lambda v: 1 << 40)
    code, record, lines = S.judge(runs, folder=folder)
    said = failed(code, lines, "TA: DIFFERS from its reference part in")
    assert "found" in record["parts"]["TA"] and record["parts"]["TA"]["found"] == d["refs"]["TA"]["found"] + 1
    assert "IDENTICAL, 16384 records" in said and said.count("NOT AS IT MUST BE") == 0, "every run reads IDENTICAL"
    differ = said.split("DIFFERS from its reference part in ")[1].split(";")[0].split(", ")
    assert "found" in differ and "judge" in differ


def test_e3c_control_a_matched_read_not_the_statistics_makes_no_part(tmp_path):
    folder, runs = S.cases_copy(tmp_path), S.runs_copy(tmp_path)
    name = "TA-p3-matched"
    for path in (os.path.join(runs, name, "reads.bin"), os.path.join(folder, "expect", name + ".reads")):
        change_record(path, 17, "score", lambda v: v + 1)
    code, record, lines = S.judge(runs, folder=folder)
    failed(code, lines, "TA: NOT MADE: the card's baseline reads are not the statistics': first at read %d" % (3 * 256 + 17))
    assert "TA" not in record["parts"]


def test_e3c_a_replay_read_back_one_hash_off_fails_the_run_and_the_parts_blocks(tmp_path):
    runs = S.runs_copy(tmp_path)
    path = os.path.join(runs, "TA-p2-learned", "report.json")
    r = read(path)
    r["replay"]["read_back_sha256"][6] = "0" * 64
    write(path, r)
    code, record, lines = S.judge(runs)
    failed(code, lines, "== E3C RUN TA-p2-learned: NOT AS IT MUST BE: its replay read back is not blocks.json's",
           "DIFFERS from its reference part in blocks_sha256")


def test_e3c_the_first_record_of_the_learned_piece_at_epoch_0_moves_first_new_epoch_index(tmp_path):
    folder, runs = S.cases_copy(tmp_path), S.runs_copy(tmp_path)
    for path in (os.path.join(runs, "TA-p0-learned", "head.bin"), os.path.join(folder, "expect", "TA-p0-learned.head")):
        change_record(path, 0, "epoch", lambda v: 0)
    code, record, lines = S.judge(runs, folder=folder)
    failed(code, lines, "DIFFERS from its reference part in first_new_epoch_index")
    assert record["parts"]["TA"]["first_new_epoch_index"] == 4096 + 1
    # the card's head alone: the run is not the model's, and the part's index is the card's, not the model's
    runs = S.runs_copy(tmp_path / "the card's alone")
    change_record(os.path.join(runs, "TA-p0-learned", "head.bin"), 0, "epoch", lambda v: 0)
    code, record, lines = S.judge(runs)
    failed(code, lines, "== E3C RUN TA-p0-learned: NOT AS IT MUST BE: its first 64 records differ from the model's first "
           "at record 0, epoch 0 where the model has 1", "DIFFERS from its reference part in first_new_epoch_index")
    assert record["parts"]["TA"]["first_new_epoch_index"] == 4096 + 1, "the card's own head"


def test_e3c_a_flag_with_its_expectation_made_to_match_is_in_the_parts_flags(tmp_path):
    folder, runs = S.cases_copy(tmp_path), S.runs_copy(tmp_path)
    for path in (os.path.join(runs, "TA-p3-learned", "hashes.json"), os.path.join(folder, "expect", "TA-p3-learned.json")):
        r = read(path)
        r["flags"] = 2
        write(path, r)
    code, record, lines = S.judge(runs, folder=folder)
    failed(code, lines, "DIFFERS from its reference part in flags")
    assert record["parts"]["TA"]["flags"] == 2


def test_e3c_control_the_verdict_fails_on_each_of_its_other_conditions_alone(tmp_path):
    def premise(folder, runs):
        p = os.path.join(folder, "expect", "TA.json")
        r = read(p)
        r["premise"]["equal"] = False
        write(p, r)

    def no_report(folder, runs):
        os.remove(os.path.join(runs, "TA-p1-matched", "report.json"))

    def no_pass(folder, runs):
        with open(os.path.join(runs, "TA-p1-matched.log"), "w", encoding="utf-8") as f:
            f.write("FAILED host.run_case: planted\n")

    def hashlib_hash(folder, runs):
        p = os.path.join(runs, "TA-p2-matched", "hashes.json")
        r = read(p)
        r["blocks"][4] = "0" * 64
        write(p, r)

    def coreutils_hash(folder, runs):
        p = os.path.join(runs, "TA-p2-matched", "hashes.json")
        r = read(p)
        r["sha256_coreutils"] = "0" * 64
        write(p, r)

    def guard(folder, runs):
        p = os.path.join(runs, "TA-p0-matched", "report.json")
        r = read(p)
        r["replay"]["guard_intact"] = False
        write(p, r)

    def no_reads(folder, runs):
        os.remove(os.path.join(runs, "TA-p3-learned", "reads.bin"))

    for what, plant, phrase in (("the premise", premise, "== E3C PREMISE TA: NOT EQUAL"),
                                ("a report missing", no_report, "TA-p1-matched: NOT AS IT MUST BE: NOT RUN"),
                                ("no PASS line", no_pass, "does not end with run_case's PASS line"),
                                ("the box's block hash", hashlib_hash, "DIFFERENT by the box's hashes: block 4"),
                                ("coreutils' hash", coreutils_hash, "TA-p2-matched: NOT AS IT MUST BE: DIFFERENT by the box's hashes"),
                                ("the guard", guard, "its replay's guard is not intact"),
                                ("the reads missing", no_reads, "TA: NOT MADE: not every run's kept records could be read")):
        folder, runs = S.cases_copy(tmp_path / what.replace(" ", "-")), S.runs_copy(tmp_path / what.replace(" ", "-"))
        plant(folder, runs)
        code, _record, lines = S.judge(runs, folder=folder)
        failed(code, lines, phrase)
    code, _record, lines = S.judge(S.day()["runs"], references={})
    failed(code, lines, "TA: no reference given")


def test_e3c_control_the_short_forms_control_not_where_the_model_predicts_is_not_seen(tmp_path):
    d = S.day()
    folder = S.cases_copy(tmp_path)
    p = os.path.join(folder, "expect", "s-swapped.json")
    e = read(p)
    write(p, dict(e, predicted=dict(e["predicted"], record=e["predicted"]["record"] + 1)))
    code, _record, lines = S.judge(d["runs"], form="short", folder=folder)
    assert code == 1 and "== E3C CONTROL s-swapped: NOT SEEN" in "\n".join(lines) and lines[-1] == "== E3 CARD VERDICT short: FAIL"
    runs = S.runs_copy(tmp_path)
    with open(os.path.join(d["folder"], "expect", "s-ordered.records"), "rb") as f:
        ordered = f.read()
    with open(os.path.join(runs, "s-swapped", "records.bin"), "wb") as f:
        f.write(ordered)
    code, _record, lines = S.judge(runs, form="short")
    said = "\n".join(lines)
    assert code == 1 and "== E3C RUN s-swapped: NOT AS IT MUST BE: DIFFERENT" in said and "NOT SEEN" in said


# ------------------------------------------------------------------ the stated path

def committed():
    return dict((s, e3c.committed_part(s)) for s in E3.RULE["stations"])


def fresh_or_skip():
    """E3's committed parts are read for their counts; when they carry another definition's hash, that hash must be
    their only difference from the tree's facts, and the stated path skips by name."""
    parts = committed()
    if all(p["spec_sha256"] == C.SPEC_SHA256 for p in parts.values()):
        return parts
    for s, part in parts.items():
        reasons = E3.not_as_stated(part)
        assert reasons and all("spec_sha256" in r for r in reasons), (s, reasons)
    pytest.skip("E3C-E3-RECORD-STALE: E3's committed parts are of another definition than the tree's")


def stated_folder(tmp_path, monkeypatch, parts, judge=None):
    """A stated cases folder whose card parts are E3's committed parts: check_run and card_part stood in."""
    folder, runs = os.path.join(str(tmp_path), "cases"), os.path.join(str(tmp_path), "runs")
    os.makedirs(os.path.join(folder, "expect"))
    os.makedirs(runs)
    stations = [{"station": s} for s in E3.RULE["stations"]]
    write(os.path.join(folder, "cases.json"), {"stated": True, "stations": stations})
    with open(os.path.join(folder, "order-full.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(e3c.order_line(r) for r in e3c.full_order(E3.RULE["stations"])) + "\n")
    for s in E3.RULE["stations"]:
        write(os.path.join(folder, "expect", "%s.json" % s), {"premise": {"equal": True}})
    monkeypatch.setattr(e3c, "check_run", lambda folder, runs, r, data_dir=None: {
        "name": r["name"], "ok": True, "why": [], "identity": {"records": 6553600}})
    monkeypatch.setattr(e3c, "card_part", lambda folder, runs, spec: (parts[spec["station"]],
                                                                       {"made": True, "core_equals_baseline": True}))
    if judge is not None:
        monkeypatch.setattr(E3, "judge_parts", judge)
    return folder, runs


def test_gate_statistics__e3c_the_committed_counts_through_the_card_judge_reprint_e3s_output(tmp_path, monkeypatch):
    parts = fresh_or_skip()
    printed, code = e3c.judge_output([parts[s] for s in E3.RULE["stations"]], str(tmp_path / "judge"))
    with open(e3c.E3_OUTPUT, "rb") as f:
        assert printed.encode("utf-8") == f.read() and code == 0
    folder, runs = stated_folder(tmp_path, monkeypatch, parts)
    lines = []
    code, record = e3c.compare(folder, runs, out=lines.append)
    assert code == 0 and record["judge"] == {"code": 0, "equal": True, "first_difference": None}, lines
    assert lines[-1].startswith("== E3 CARD VERDICT full: PASS, every record of every run the model's, every part E3's")
    lines = []
    code, record = e3c.compare(folder, runs, stations=["SRN", "HDH", "CDM"], out=lines.append)
    assert code == 1 and "E3's own judge: NOT RUN: it judges the four stations together, and 3 parts were made" in \
        "\n".join(lines) and lines[-1] == "== E3 CARD VERDICT full: FAIL"


def test_control_statistics__e3c_a_count_changed_by_one_in_the_cards_tally_changes_the_judges_output(tmp_path, monkeypatch):
    parts = fresh_or_skip()
    srn = json.loads(json.dumps(parts["SRN"]))
    j = srn["judge"]
    srn["found"] += 1
    j.update(other_found=j["other_found"] + 1, other_only=j["other_only"] + 1)
    j["other_efficiency"] = j["other_found"] / j["n"]
    j["cost"] = (j["reference_only"] - j["other_only"]) / j["n"]
    moved = dict(parts, SRN=srn)
    printed, code = e3c.judge_output([moved[s] for s in E3.RULE["stations"]], str(tmp_path / "judge"))
    with open(e3c.E3_OUTPUT, "rb") as f:
        committed_output = f.read()
    diff = e3c.against_output(printed, committed_output)
    assert diff is not None and diff["line"] == 38 and diff["card"].startswith("  SRN: the matched filter 15742 of 102400, "
                                                                               "the learner 15783 of 102400")
    folder, runs = stated_folder(tmp_path, monkeypatch, moved)
    lines = []
    code, record = e3c.compare(folder, runs, references=parts, out=lines.append)
    assert code == 1 and "SRN: DIFFERS from E3's committed part in found, judge" in "\n".join(lines)
    assert record["judge"]["first_difference"]["line"] == 38


@pytest.mark.parametrize("fault", ("a line more", "exit 1"))
def test_control_statistics__e3c_a_judge_that_prints_a_line_more_or_returns_1_fails(tmp_path, monkeypatch, fault):
    parts = fresh_or_skip()
    real = E3.judge_parts

    def judge(paths, refused=()):
        code = real(paths, refused)
        if fault == "a line more":
            print("a line more")
            return code
        return 1

    folder, runs = stated_folder(tmp_path, monkeypatch, parts, judge)
    lines = []
    code, record = e3c.compare(folder, runs, out=lines.append)
    assert code == 1 and record["verdict"] == "FAIL"
    assert record["judge"]["equal"] is (fault == "exit 1") and record["judge"]["code"] == (0 if fault == "a line more" else 1)


def test_e3c_stale_names_a_card_record_of_another_definition():
    assert e3c.stale({"spec_sha256": C.SPEC_SHA256}) is None
    assert e3c.stale({"spec_sha256": "0" * 64}) == "E3C-CARD-STALE"
    assert e3c.stale({}) == "E3C-CARD-STALE"
