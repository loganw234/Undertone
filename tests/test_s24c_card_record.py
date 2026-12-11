"""s24x3's first card day, its committed record, held: the committed files are still those the day left, the cases
are those hashed before the card ran, the record says what the judge's printed output says, and the tree's judges say
of the committed files what they printed, under the record's definition.

The card day was the lead's, on 2026-12-11, 08:01:13 to 08:02:50 by the box's clock, on the box's U50
(docs/studies/CARD-s24c.md; the cases, expectations and judge are parcel S24C's, docs/host/s24c.md). It ran the first
s24x3 image, img-s24a, round 10's plain full link of cb17547, DATA_CLK 100 MHz, from the host tree exported at cb17547,
under v1.0's definition 7f0620d6... . The cases were made on the desktop by `hw/s24c/s24c.py` at cb17547, in the
worktree Data/worktrees/s24c-cb17547, 06:00 to 06:14 that day. The 12 runs were made on the box by
hw/s24c/box_s24c.sh, copied back, checked against the box's SHA256SUMS, and judged on the desktop by
`python -B hw/s24c/s24c.py judge <cases> <runs>` in that worktree, which printed `== S24C CARD VERDICT: PASS`. The gate
cannot run the day again: it needs the card, and the runs' records (681 MB with their traces) and the model's expected
records are not committed. What a reader has is under docs/studies/s24c-card/:
  - cases/: the model's side. cases.json, the run order (order.txt), the cases' own list (box.sha256, made on the
    desktop before the card ran and checked on the box, "every file as box.sha256 says, 130 files"), and for each
    case the files this test and the judges' lines read: argv.txt and case.json; for first light and the replay,
    expected.json; for the replay, replay.json; for LRN-C, script.json, lrnc/order.txt and
    lrnc/expect/<case>/expected.json;
  - judge-output.txt: what the judge printed, a Windows redirect whose committed bytes are the run's with each CR LF
    made LF; card-s24c.json and card-lrnc.json: what the judge wrote into the run folder;
  - records-sha256.txt: the box's SHA256SUMS of the run folder, made on the box after the last run;
  - day-l-s24a.log: the box's log of the day; shapes.log, manifest-check.txt, manifest-control.txt;
  - runs/<run>/report.json, runs/<run>/records.sha256 and runs/<run>.log: each run's report, the box's hash of its
    records, and its log, the bytes the box's sums name;
  - committed.sha256: every other file's SHA-256 when the record was put in the tree.
Left out, with only their hashes here: every records.bin and trace.json of the runs (records-sha256.txt names them);
the six xbutil reports, whose lines that matter the day's log holds; the four planted manifests of the manifest's
control; the cases' blobs, schedule.json, table.json, the replay's recordings, and each case's expected.bin and the
LRN-C expectations' records.bin.

So this file holds, test by test:
  - the files: committed.sha256 has the hash it had when the record was put in the tree, every file it names has
    its hash, the folder holds nothing else, and no file holds a CR byte or is a .bin;
  - the model's side, reading no definition and no judge: each committed case file the box's list names has its hash
    there, and the list names, beside them, exactly the left-out files above; the day's log names the box's copies
    of the list, the order and cases.json by the committed bytes' hashes; every definition the cases name is one,
    v1.0's; each row of the order names its case's expectation's records hash;
  - the record and the printed output agree, reading no definition and no judge: the box's sums name each run's five
    files, the shapes log, the six xbutil reports and the manifest's two files, and nothing else; the committed
    files are the bytes the sums name; each run's records hash is its order row's and its expectation's, so flow
    again's is flow's and moved's is not; each report has every record, from the s24x3 image of v1.0's definition;
    each swap was begun after and taken before its case's indices, and each replay read back its list; the judge's
    JSON says the same of every run, with no failure; the printed lines say IDENTICAL of every run, SEEN of each
    control at its expectation's record and of LRN-C's at moved's commit, and PASS; the day's log names the image,
    its manifest's check and control, its kernel clock, the card HEALTHY before and after, and each run's records
    as the order's;
  - the tree's judges (skips by name, S24C-CARD-STALE, while the tree's definition is not the record's): the tree's
    S24C reader gives the committed order, and every definition its walk finds is the tree's; each run's head line is
    the one its records' hash against its expectation gives; LRN-C's own line-makers, given the committed reports and
    expectations, print the committed lines after each LRN-C head line word for word;
  - the controls: one comment line of the definition changed makes the judges' test skip by name, naming both
    hashes; and under the record's own definition hash the judges' test runs, and passes.

This file is the lead's and is NOT named test_p0_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The day's ledger, the box's log and the box's sums are the evidence of the records;
  - bit identity itself, block by block: it needs the records, not committed. Each run's records are held only by
    their SHA-256, the box's against the model's;
  - the S24C controls' first differences and the values printed for them, and LRN-C's: they need both models'
    records. Each control line is held as printed, and its record against its expectation or moved's commit;
  - the judge's own swap, replay and control lines made again: the judge makes them only with the records in hand.
    They are held as printed, against the numbers of the committed reports and cases;
  - whether the expectations are the model's: they are held by their hash as `s24c.py` wrote them at cb17547 (the
    round's ledger, 2026-12-11 06:14), not made again; and whether the judge is right: its gates are S24C's, in
    tests/test_s24c_*.py, and LRN-C's, in tests/test_lrn_c_*.py.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.lrnc import lrnc
from hw.s24c import s24c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "docs", "studies", "s24c-card")
# `sha256sum` of committed.sha256, taken by the lead when the record was put in the tree, 2026-12-11.
COMMITTED = "0f4bb5c98c4417f655d44c0c068442effbedca37abe0e2d88e1e32ecd1fcb242"
RECORD_SPEC = "7f0620d66862ff9721f96a32e5035f30da723874182d28bb9ba14803f10eee85"     # v1.0's definition
IMAGE = ("c7e4c9a992149515c0abdb9c391a8ab47b5d8d04f5ae45a7d899d304c6bc86f0", "/img-s24a/out/undertone_hw.xclbin")
HOST = "cb1754774aa1139d4f07bc4c4c5d13efe67f474a"
ORDER = [("e0_1477", "first/e0_1477"), ("e0", "first/e0"), ("e0_flip", "first/e0_flip"), ("e0_swap", "first/e0_swap"),
         ("hidden", "first/hidden"), ("hidden_swap", "first/hidden_swap"), ("replay", "replay/replay"),
         ("replay_order", "replay/replay_order"), ("flow", "lrnc/flow"), ("rich", "lrnc/rich"),
         ("moved", "lrnc/moved"), ("flow-again", "lrnc/flow")]
S24C_RUNS = [(run, case) for run, case in ORDER if not case.startswith("lrnc/")]
LRNC_RUNS = [(run, case.split("/", 1)[1]) for run, case in ORDER if case.startswith("lrnc/")]
HEALTH = ["%s_%s.txt" % (when, what) for when in ("before", "after") for what in ("dynamic-regions", "electrical",
                                                                                   "thermal")]
VERDICT = "== S24C CARD VERDICT: PASS"
LRNC_VERDICT = "== LRN-C CARD VERDICT: PASS"
STALE = "S24C-CARD-STALE"


def data(name):
    with open(os.path.join(HERE, *name.split("/")), "rb") as f:
        return f.read()


def lines(name):
    return data(name).decode("utf-8").rstrip("\n").split("\n")


def loaded(name):
    return json.loads(data(name))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def listed(name):
    """A `sha256  path` list as {path: hash}, each path once."""
    out = {}
    for line in lines(name):
        digest, path = line.split("  ", 1)
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = digest
    return out


def expectation(case):
    """The model's expectation of a case of the order (`first/...`, `replay/...` or `lrnc/<case>`)."""
    if case.startswith("lrnc/"):
        return loaded("cases/lrnc/expect/%s/expected.json" % case.split("/", 1)[1])
    return loaded("cases/%s/expected.json" % case)


def stale_reason(record):
    """None when the record was made under the tree's definition, else the skip's reason, by name."""
    if record.get("spec_sha256") == C.SPEC_SHA256:
        return None
    return "%s: the card day's record names the definition %s..., the tree's is %s...; the record is not judged " \
           "under another" % (STALE, str(record.get("spec_sha256"))[:12], C.SPEC_SHA256[:12])


def test_s24c_card_record_the_files_are_the_ones_the_card_day_left():
    assert sha(data("committed.sha256")) == COMMITTED, "committed.sha256 is not the list the record was put in with"
    want = listed("committed.sha256")
    for name, digest in want.items():
        assert sha(data(name)) == digest, "%s is not the file the card day left" % name
    found = []
    for at, _, files in os.walk(HERE):
        found += [os.path.relpath(os.path.join(at, f), HERE).replace(os.sep, "/") for f in files]
    assert sorted(found) == sorted(list(want) + ["committed.sha256"])
    for name in found:
        assert bytes([13]) not in data(name), name
        assert not name.endswith((".bin", ".blob", ".und")), name


def test_s24c_card_record_the_cases_are_the_ones_hashed_before_the_card_ran():
    """Reads no definition and no judge. The cases' own list, made on the desktop before the card ran, names each
    committed case file the box read, by its hash, and beside them exactly the files left out; the day's log names
    the box's copies of the list, the order and cases.json by the committed bytes' hashes. Every definition the cases
    name is v1.0's, and each row of the order names its case and its expectation's records hash."""
    box = listed("cases/box.sha256")
    assert len(box) == 130
    committed = [n[len("cases/"):] for n in listed("committed.sha256") if n.startswith("cases/")]
    for name in committed:
        if name in box:
            assert sha(data("cases/" + name)) == box[name], name
    held = {n for n in committed if n in box}
    assert held == {n for n in box if n.endswith(("argv.txt", "case.json", "script.json", "replay.json"))
                    or n in ("cases.json", "order.txt", "lrnc/order.txt")}
    left = sorted(set(box) - held)
    assert left and all(n.endswith((".bin", ".blob", ".und", "schedule.json", "table.json")) for n in left), left
    assert sorted(set(committed) - held) == sorted(["box.sha256"] + ["%s/expected.json" % c for _, c in S24C_RUNS]
                                                   + ["lrnc/expect/%s/expected.json" % c for c in
                                                      ("flow", "moved", "rich")])
    day = lines("day-l-s24a.log")
    for name in ("box.sha256", "order.txt", "cases.json"):
        assert any(line.startswith(sha(data("cases/" + name)) + "  ") and line.endswith("/" + name) for line in day), \
            name
    assert loaded("cases/cases.json")["spec_sha256"] == RECORD_SPEC
    assert loaded("cases/cases.json")["profile"] == "s24x3"
    for name in committed:
        if name.endswith(("case.json", "expected.json")) and "spec_sha256" in loaded("cases/" + name):
            assert loaded("cases/" + name)["spec_sha256"] == RECORD_SPEC, name
    rows = [line.split() for line in lines("cases/order.txt")]
    assert [(r[0], r[1]) for r in rows] == ORDER
    for run, case, want in rows:
        assert expectation(case)["sha256"] == want, run
    assert [line.split() for line in lines("cases/lrnc/order.txt")] == [list(p) for p in LRNC_RUNS]


def test_s24c_card_record_the_record_and_the_printed_output_agree_on_what_the_verdict_rests_on():
    """Reads no definition and no judge of the tree."""
    box = listed("records-sha256.txt")
    runs = [run for run, _ in ORDER]
    assert sorted(box) == sorted(["%s/%s" % (r, f) for r in runs for f in ("records.bin", "records.sha256",
                                                                          "report.json", "trace.json")]
                                 + [r + ".log" for r in runs] + ["shapes.log", "manifest-check.txt",
                                                                 "manifest-control.txt"] + HEALTH)
    for name in ["shapes.log", "manifest-check.txt", "manifest-control.txt"]:
        assert sha(data(name)) == box[name], name
    want = {r[0]: r[2] for r in (line.split() for line in lines("cases/order.txt"))}
    record = loaded("card-s24c.json")
    assert record["verdict"] == "PASS" and record["failed"] == [] and record["spec_sha256"] == RECORD_SPEC
    assert record["found"]["shapes"] is True and record["found"]["lrnc"] is True
    out = lines("judge-output.txt")
    for run, case in ORDER:
        for f in ("report.json", "records.sha256"):
            assert sha(data("runs/%s/%s" % (run, f))) == box["%s/%s" % (run, f)], (run, f)
        assert sha(data("runs/%s.log" % run)) == box[run + ".log"], run
        assert lines("runs/%s/records.sha256" % run) == ["%s  records.bin" % want[run]], run
        assert box[run + "/records.bin"] == want[run], "%s's records are not its order row's" % run
        exp = expectation(case)
        report = loaded("runs/%s/report.json" % run)
        assert report["identity"]["spec_hash"] == RECORD_SPEC and report["identity"]["profile"] == "s24x3", run
        assert report["run"]["records"] == exp["records"], run
        assert lines("runs/%s.log" % run)[-1].startswith("PASS host.run_case: %d records of %d frames" % (
            exp["records"], exp["records"])), run
        if case.startswith("lrnc/"):
            assert "== LRN-C RUN %s: IDENTICAL, %d records" % (run, exp["records"]) in out, run
            continue
        assert "== S24C RUN %s: IDENTICAL, %d records" % (run, exp["records"]) in out, run
        got = record["found"][run]
        c = loaded("cases/%s/case.json" % case)
        extra = {k: True for k, there in (("swap", "swap_at" in c), ("control", "control_of" in c),
                                          ("replay", c["kind"] == "replay")) if there}
        assert got == dict({"identical": True, "first": None, "ended": True, "sha256": want[run],
                            "want": want[run]}, **extra), run
        at = out.index("== S24C RUN %s: IDENTICAL, %d records" % (run, exp["records"]))
        sub = []
        for line in out[at + 1:]:
            if not line.startswith("   "):
                break
            sub.append(line.strip())
        if "swap_at" in c:
            s = report["swap"]
            assert s["next_index_before"] >= c["swap_after"] and -1 < s["next_index_after"] < c["swap_at"], run
            assert "swap: shadow begun at next_index %d (after %d), the commit taken by next_index %d (before %d): " \
                   "as asked" % (s["next_index_before"], c["swap_after"], s["next_index_after"], c["swap_at"]) in sub
        if "control_of" in c:
            assert exp["first_difference"] == {"from": c["control_of"], "record": exp["first_difference"]["record"]}
            assert any(line.startswith("S24C CONTROL %s: SEEN: its own model run's, and different from %s's first at "
                                       "record %d, " % (run, c["control_of"], exp["first_difference"]["record"]))
                       and line.endswith(", as predicted") for line in sub), run
        if c["kind"] == "replay":
            rep = report["replay"]
            recs = loaded("cases/%s/replay.json" % case)["recordings"]
            assert rep["recordings"] == len(recs) and rep["frames"] == c["frames"], run
            assert rep["read_back_sha256"] == [x["payload_sha256"] for x in recs] and rep["guard_intact"] is True
            assert "replay: %d recordings, %d frames; every check as the case's; rpl_late %s (printed, not judged: a " \
                   "rate, not bit identity)" % (len(recs), c["frames"], rep.get("late")) in sub, run
        assert len(sub) == len(extra), (run, sub)
    lrnc_record = loaded("card-lrnc.json")
    assert lrnc_record["verdict"] == "PASS" and lrnc_record["failed"] == []
    assert lrnc_record["spec_sha256"] == RECORD_SPEC
    for run, case in LRNC_RUNS:
        assert lrnc_record["runs"][run] == {"identical": True, "first": None, "ended": True, "operations": True,
                                            "registers": True, "sha256": want[run]}, run
    assert box["flow-again/records.bin"] == box["flow/records.bin"] != box["moved/records.bin"]
    commit = [op["arg"] for op in expectation("lrnc/moved")["script"] if op["op"] == "commit"]
    control = [line for line in out if line.startswith("== LRN-C CONTROL")]
    m = re.match(r"^== LRN-C CONTROL moved: SEEN: its own model run's, and different from flow's first at record "
                 r"(\d+), score, (-?\d+) where flow's is (-?\d+), as predicted$", control[0] if control else "")
    assert len(control) == 1 and m and commit == [int(m.group(1))] and m.group(2) != m.group(3), control
    assert out[0] == "== S24C SHAPES: PASS"
    assert out[-2:] == [LRNC_VERDICT, VERDICT]
    assert not [line for line in out if re.search(r"DIFFERENT|OUTSIDE|NOT |FAIL", line)]
    day = lines("day-l-s24a.log")
    assert any(line.startswith(IMAGE[0] + "  ") and line.endswith(IMAGE[1]) for line in day)
    assert any(line.startswith("OK manifest: ") and HOST in line and "s24x3" in line for line in day)
    assert "CONTROL-DETECTED all 4 planted manifests refused by name, and the right one accepted" in day
    clocks = [" ".join(line.split()) for line in day if line.strip().startswith(("Name:", "Frequency:"))]
    assert "Name: DATA_CLK" in clocks and clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz"
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2
    assert lines("shapes.log")[-1] in day and lines("shapes.log")[-1].startswith("PASS s24c.shapes: the image is s24x3")
    for run in runs:
        assert any(line.startswith("%s records the order's SHA-256, " % run) for line in day), run
    assert day[-1].startswith("== ") and day[-1].endswith(" end")


def test_s24c_card_record_the_trees_judges_say_of_the_committed_files_what_they_printed():
    """The tree's S24C reader gives the committed order, and every definition its walk of the cases finds is the
    tree's. Each run's head line is the one its records' hash against its expectation, its report's records and its
    log's PASS line give, as the judge makes it. For each LRN-C run, LRN-C's own line-makers, given the committed
    report and expectation, print the committed lines after its head line word for word, and pass. Skips by name,
    S24C-CARD-STALE, while the tree's definition is not the record's."""
    record = loaded("card-s24c.json")
    reason = stale_reason(record)
    if reason is not None:
        pytest.skip(reason)
    cases = os.path.join(HERE, "cases")
    assert [(r["run"], r["case"]) for r in s24c.read_order(cases)] == ORDER
    assert [h for _, h in s24c.spec_hashes(cases)] == [C.SPEC_SHA256] * len(s24c.spec_hashes(cases))
    box = listed("records-sha256.txt")
    out = lines("judge-output.txt")
    shapes = s24c.last_line(data("shapes.log").decode("utf-8"))
    assert out[0] == "== S24C SHAPES: %s" % ("PASS" if shapes.startswith("PASS s24c.shapes") else "FAIL")
    for run, case in S24C_RUNS:
        exp = expectation(case)
        log = data("runs/%s.log" % run).decode("utf-8")
        ended = loaded("runs/%s/report.json" % run)["run"]["records"] == loaded("cases/%s/case.json" % case)[
            "frames"] and s24c.last_line(log).startswith("PASS host.run_case")
        assert box[run + "/records.bin"] == exp["sha256"] and ended, run
        assert "== S24C RUN %s: IDENTICAL, %d records" % (run, exp["records"]) in out, run
    for run, case in LRNC_RUNS:
        exp = expectation("lrnc/" + case)
        report = loaded("runs/%s/report.json" % run)
        head = "== LRN-C RUN %s: IDENTICAL, %d records" % (run, exp["records"])
        assert box[run + "/records.bin"] == exp["sha256"], run
        op_lines, ops_ok, ops_bad = lrnc._ops_lines(run, exp, report)
        reg_lines, regs_ok, regs_bad = lrnc._registers_lines(run, exp, report)
        assert ops_ok, ops_bad
        assert regs_ok, regs_bad
        at = out.index(head)
        printed = ["   " + x for x in op_lines + reg_lines]
        assert out[at + 1:at + 1 + len(printed)] == printed, "LRN-C's lines no longer say of %s what they printed" % run
        assert not out[at + 1 + len(printed)].startswith("   "), run


def _other_definition():
    with open(os.path.join(ROOT, "spec", "undertone.toml"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    rows = raw.split(b"\n")
    at = next(i for i, row in enumerate(rows) if row.startswith(b"#"))
    rows[at] = rows[at] + b" (a comment changed by this test's control)"
    assert hashlib.sha256(raw).hexdigest() == C.SPEC_SHA256, "the hash is not taken as this control takes it"
    return hashlib.sha256(b"\n".join(rows)).hexdigest()


def test_s24c_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the skip above. The definition's hash is taken over its bytes, so one comment line changed is
    another definition. Under that hash the judges' test, called as it is, must skip by the name S24C-CARD-STALE,
    naming both hashes."""
    other = _other_definition()
    assert other not in (C.SPEC_SHA256, RECORD_SPEC)
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    with pytest.raises(pytest.skip.Exception) as skipped:
        test_s24c_card_record_the_trees_judges_say_of_the_committed_files_what_they_printed()
    reason = str(skipped.value)
    assert reason.startswith(STALE + ":") and other[:12] in reason and RECORD_SPEC[:12] in reason, reason
    print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])


def test_s24c_card_record_under_the_records_own_definition_hash_the_judges_test_runs_and_passes(monkeypatch):
    """The other side of the skip: what stands between the tree and the judges' test is the definition's hash, and
    nothing else. With the tree's hash set to the record's, the judges' test runs, and passes: the tree's S24C reader
    and LRN-C's line-makers say of the committed files what the day's judge printed."""
    monkeypatch.setattr(C, "SPEC_SHA256", RECORD_SPEC)
    test_s24c_card_record_the_trees_judges_say_of_the_committed_files_what_they_printed()
    print("CONTROL the card day's record under its own definition hash %s...: the judges' test ran and passed"
          % RECORD_SPEC[:12])
