"""The learner's card days, their committed records, held: the committed files are still those each day left, the
tree's LRN-C judge says of the reports of the record made under the tree's definition what it said on its day, and
each record says what its day's printed output says.

Three records. The first card day was the lead's, on 2026-11-27, 08:00:28 to 08:01:35 on the box's U50, with the
image of e67967d (parcel POOLRAM's line: the learner in SLR1, the pool in UltraRAM; DATA_CLK 93 MHz) and the host
tree of LRN-C at 39c2061 (docs/studies/CARD-learn.md). Round 9 made the day again, the lead's, on 2026-12-08,
09:30:18 to 09:31:25, with round 8's image l-r8a (100 MHz, the split floorplan) and the host tree at 8c074f6, under
v1.0's definition (docs/studies/CARD-r9-records.md): its record is under docs/studies/r9-records/lrnc/, in the
first's layout, its day log named for its image (day-l-r8a.log). Round 10 made it again, the lead's, on
2026-12-15, 08:00:09 to 08:01:15 by the box's clock (D1 of v1.1's card day), with img-v11a (4d33a6c9..., l-v11a, the
s16x1 link of d12f8e5, 100 MHz) and the host tree at 4f2a80f, under the tree's definition (docs/studies/CARD-v11.md):
its record is under docs/studies/r10-records/lrnc/, in round 9's layout, its day log named for its image
(day-img-v11a.log). Its first run loaded img-v11a: the log's UUID before is another image's, F9F4E83A..., and after
it is img-v11a's, 2A187041... . The cases and the expectations were made at 4f2a80f under the tree's definition, and
the judge was run from a clean worktree at 4f2a80f; from there to 1ae3248 no file under hw/, host/, model/, learn/ or
spec/ changed. The first record and round 9's are held by their files' hashes and by the agreement of each record
and its output; the tree's judge does not judge either under another definition. The gate cannot run any of the
days again: it needs the card, and the runs' 418 MB of records, and the model's 330 MB of expected records, are not
committed. What a reader has is, for each day, under its folder (docs/studies/learn-card/ for the first):
  - compare-output.txt: what `hw/lrnc/lrnc.py compare` printed on the desktop, a Windows redirect whose
    committed bytes are the run's with each line end made a line feed;
  - card-lrnc.json: what compare wrote beside it;
  - records-sha256.txt: the box's SHA256SUMS of the run folder (each run's records.bin, report.json and log),
    made on the box after the last run, and the same file on the desktop after the copy back;
  - runs/<run>/report.json and runs/<run>.log: each run's report and log, the bytes those sums name;
  - expect/<case>/expected.json and order.txt: the model's expectation of each case (its records' SHA-256, its
    script, windows, outcomes and the learner's registers at the end), from `lrnc.py expect` on the desktop;
  - day-<image>.log: the box's log of the day.

So this file holds five things:
  - each file of each record has the SHA-256 it had when it was put in the tree;
  - the first record and round 9's name earlier definitions than round 10's, and are stale by name under the
    tree's: why the judge reads round 10's. Reads no judge;
  - the tree's judge, given only round 10's committed reports and expectations, prints each run's lines of the
    committed output, word for word: the operations (`_ops_lines`) and the registers at the end
    (`_registers_lines`); and each run's head line is the one its records' SHA-256 against the model's gives. It
    skips by name, LRN-C-CARD-STALE, once the definition has moved past the record's, until the day is made
    again. The first record has been an earlier definition's since round 7's `lrn_reset_at`, and this test read it
    and skipped by that name from then until round 9; round 9's has been since round 10's definition
    (`lrn_order`), and this test read it and skipped by that name from then until round 10's card day;
  - for each record, the record and the printed output agree on what the verdict rests on, reading no definition
    and no judge: the committed reports and logs are the bytes the box's sums name, each run's records hash is the
    model's, flow again is flow, moved is not, the control is SEEN at moved's commit, and the verdict is PASS;
  - the control: one comment line of the definition changed makes the judge's test skip by name.

This file is the lead's and is NOT named test_p0_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed
    in step passes. The day's ledger, the box's log and the box's sums are the evidence of the records;
  - bit identity itself, block by block: it needs the records, not committed. The records are held only by their
    SHA-256, the box's against the model's;
  - the control's first difference: it needs both models' records. The control line is held as printed, and its
    record against moved's commit;
  - whether the model's expectations are the model's: they are held by their hash, as `lrnc.py expect` wrote
    them (round 5's ledger, 2026-11-26 08:49, for the first; round 9's, 2026-12-07 07:32, at 8c074f6, for round
    9's; round 10's, 2026-12-14 16:15, at 4f2a80f, for round 10's), not made again;
  - whether compare is right: its own gates are LRN-C's, in tests/test_lrn_c_*.py.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.lrnc import lrnc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = "learn-card"         # the first card day, 2026-11-27, e67967d's image
NINTH = "r9-records/lrnc"    # round 9's, 2026-12-08, round 8's image l-r8a, v1.0's definition
AGAIN = "r10-records/lrnc"   # round 10's, 2026-12-15, img-v11a, the tree's definition: the record judged
EARLIER = (FIRST, NINTH)
# `sha256sum` of the committed files, taken by the lead when each record was put in the tree, 2026-11-27, 2026-12-08
# and 2026-12-15.
SHA256 = {FIRST: {
    "compare-output.txt": "1eff93400649ac015028dfaa6537f1231dab1e0138815e2e788643ed058c241c",
    "card-lrnc.json": "09612258cd204c7b116dce51a3e45fb0077438a09da4b3d8357f1e4b821823b7",
    "records-sha256.txt": "37fa7fb9c8711dd3957077bf24428ade33377f6aea5b24f9168a8c71dbf1ccf9",
    "day-e67967d.log": "11fdf0639b5fecc0c747c6c6b9dc5dbe229ffe93d97bacf03b2f2f8c8c2a2f22",
    "order.txt": "0089a003647c591ba1cf277d473f61affc8ac771db4706f35edd807dad64cb44",
    "expect/flow/expected.json": "db411c88b913f54f44e16207a1b57abe478ddbd2774ef3b51af04bb68d5de3da",
    "expect/rich/expected.json": "3ed974b9a18de59dae7ae3bb16c819fc5bff32e503933849d1ce8ea131b972e0",
    "expect/moved/expected.json": "6cf1fa0fec98eb916f39c412026299f212d523c788d668070f399084c4af6904",
    "runs/flow/report.json": "f1795338fc2173e032b98a8c2e6b12ae92ba7b2a4462e232017cb1f6c5e5cbcf",
    "runs/flow.log": "a658e4c1dc92908a863f5f3ae62e3901f710d9c7cfccb9ba6afc6fc07557556e",
    "runs/rich/report.json": "8e43055b2ddc7dd162e36629fc64907a31876a31122310cf32cd2b4b19a3f84b",
    "runs/rich.log": "b0db3cf09401404f0874c44eccb425ab44531e0a038233103802d5ec98aa1b6f",
    "runs/moved/report.json": "56a65541281e4ef8a31bde6a1a650719e2b6ee3452a067834310c4a5d95fc796",
    "runs/moved.log": "2167ec22cb9f2f668f1f7e3bd07fc48eec5c7a73eef266e3d3e41f5ceefd74a8",
    "runs/flow-again/report.json": "94eabdd56c4d95dabea415f0a9cd658b8c21f41ead7b5ae774d3787e7e04282f",
    "runs/flow-again.log": "67906976cf91b326cd4e5cdff3a8eac0d787b85a8993f9221b9231ee6cfefa7c",
}, NINTH: {
    "compare-output.txt": "deb24d17670df07403a1289744bd4ce5deab7d099c312ab8fe5606083212249e",
    "card-lrnc.json": "3d9a734082fc57d78e3e8a3cdc9282162873a95cc1ab7cdeffa7edae97e2f730",
    "records-sha256.txt": "ce994021bd0e7a344dc4670fb3dc6af386111b50a0dc4f19ea8e46a5ef92ea78",
    "day-l-r8a.log": "bc47c98eb8eb5e8d0464f7ef1393c0ca3b8db09b71d04275ed47860591bc562a",
    "order.txt": "0089a003647c591ba1cf277d473f61affc8ac771db4706f35edd807dad64cb44",
    "expect/flow/expected.json": "98cbdb64c23d69ad741d6b4562d5da9eb2df7e23e5c0e08b016023e01e77d750",
    "expect/rich/expected.json": "19974ad991f7e2965981b749f2a5740346bfc17a358b55defecf805eb2744e22",
    "expect/moved/expected.json": "9fe27c80d58fcef59347b878a5a95db0b08d1c9b936a7c7c30d327a4fcba2cf3",
    "runs/flow/report.json": "0de3006b07892fb692b07fb51c746e4409f670fb33ed3e4681a6e91db8ecdfb7",
    "runs/flow.log": "5bdffe136a0ea2f6cfef1779421c531a2e871e649123de5a8db31d77fae8e586",
    "runs/rich/report.json": "7b7a2ed320b7f209b1be9e4ec0d92a52785e89deb327174def4f4f1f48a2aadb",
    "runs/rich.log": "da49cbf5959689c006aed7be57c3f9421af18e2a3cf8fb4d7590e7d554a4584c",
    "runs/moved/report.json": "36a2f83c491534b695a32cd2af418206669fc39bd6833a3942753c73fcfc0b95",
    "runs/moved.log": "34f68d7aca95ae7ab268c448cfe38a182c7acd402e3ebbc2bb3d4afdb9bb1def",
    "runs/flow-again/report.json": "98f5d160012024efb759b356d2e93f45348c2f35c4df733745f7a33791e3cbd3",
    "runs/flow-again.log": "4765cf496f48f23e4ab6e1c5db8b61acf272686072d182513e6a06da27ae972b",
}, AGAIN: {
    "compare-output.txt": "f691f3f270f11b1968daaeb51a98d21690a305b6b7b9ff68b1b8fc6307d434e9",
    "card-lrnc.json": "07bae97222fb899bc30d495577d6677789b4b8673e4fdc11395cc7d6b58103a5",
    "records-sha256.txt": "0ee258b0dcfd2e357abca5789e7c6ce700a8f445a3f5faf6824a5fa3c549c071",
    "day-img-v11a.log": "d59ba77a8d43928533c56b0505009646da44d63188a2184aa3973a9671b41623",
    "order.txt": "0089a003647c591ba1cf277d473f61affc8ac771db4706f35edd807dad64cb44",
    "expect/flow/expected.json": "cb64f71594b823f5608050a01a1fdfdd445e962e2ef9b990409738d670abfe40",
    "expect/rich/expected.json": "0ed77313202d3bb72cb8af53e210e5ad6dc494ea455236dd52ba27b436315a90",
    "expect/moved/expected.json": "7b545d7ba1aedd3e8f54ae0c66a905372613325917ec5393f7cd6df949ef4110",
    "runs/flow/report.json": "e5026b2e254e88d7ed9421510e03ddd3644f6449a3b2be29ba876f4f04339d7d",
    "runs/flow.log": "ac88ef3b933290c7ef0e7bdff8e2d32122a24c81016e64987387009ad5b17283",
    "runs/rich/report.json": "1782d4d44347f19914a0774feaa9594c140f690750ceed50d818768966316d94",
    "runs/rich.log": "6a43938e9b6b3294d6d16c6bb895cfc8e37db7246c9e785e937f879e7a0ff5df",
    "runs/moved/report.json": "892110f3a3e1c0c21f44dedba9227fa8a08f925c12f0eda013ca7354f50155d3",
    "runs/moved.log": "f4033211e77dfcc582f7773771141454b6f24ca8dffd0bf0d602f40e728b9b38",
    "runs/flow-again/report.json": "ca5f9df718f53dad85fa40122eaa85eab8b17f2265218c405bfa5b21d789a14f",
    "runs/flow-again.log": "da12ecfccef4d1d248505e89487fa4454379fefabf4de11435f7895f79c982b4",
}}
ORDER = [("flow", "flow"), ("rich", "rich"), ("moved", "moved"), ("flow-again", "flow")]
# Each day's image: its undertone_hw.xclbin's SHA-256, its day log's name, and the end of its path in that log.
IMAGE = {
    FIRST: ("0af21036a760ba40e1c9f73135c8a6b6cd5e38f1f6c8a07b0f09f56826f5a31b", "day-e67967d.log",
            "/build-e67967d/out/undertone_hw.xclbin"),     # e67967d's
    NINTH: ("cd0a60785ec4e69c0787179b2dfac5605fa107afac05834664760b39dea10f04", "day-l-r8a.log",
            "/img-r9/out/undertone_hw.xclbin"),            # l-r8a, the build of 174246a
    AGAIN: ("4d33a6c9b45587dca10bdf979eae3967eb8713345d3979150c9bdd872483f4f8", "day-img-v11a.log",
            "/img-v11a/out/undertone_hw.xclbin"),          # img-v11a, l-v11a, the s16x1 build of d12f8e5
}
VERDICT = "== LRN-C CARD VERDICT: PASS"
STALE = "LRN-C-CARD-STALE"


def folder(which):
    return os.path.join(ROOT, "docs", "studies", *which.split("/"))


def data(name, which=AGAIN):
    with open(os.path.join(folder(which), *name.split("/")), "rb") as f:
        return f.read()


def lines(name, which=AGAIN):
    return data(name, which).decode("utf-8").rstrip("\n").split("\n")


def loaded(name, which=AGAIN):
    return json.loads(data(name, which))


def sums(which=AGAIN):
    """The box's SHA256SUMS as {path: hash}."""
    out = {}
    for line in lines("records-sha256.txt", which):
        digest, path = line.split("  ", 1)
        assert path not in out, "%s twice in the box's sums" % path
        out[path] = digest
    return out


def stale_reason(record):
    """None when the record was made under the tree's definition, else the skip's reason, by name."""
    if record.get("spec_sha256") == C.SPEC_SHA256:
        return None
    return "%s: the card day's record names the definition %s..., the tree's is %s...; the record is not judged " \
           "under another" % (STALE, str(record.get("spec_sha256"))[:12], C.SPEC_SHA256[:12])


@pytest.mark.parametrize("which", [FIRST, NINTH, AGAIN])
def test_lrn_c_card_record_the_files_are_the_ones_each_card_day_left(which):
    for name, want in SHA256[which].items():
        assert hashlib.sha256(data(name, which)).hexdigest() == want, "%s is not the file the card day left" % name
    found = []
    for at, _, files in os.walk(folder(which)):
        found += [os.path.relpath(os.path.join(at, f), folder(which)).replace(os.sep, "/") for f in files
                  if not f.startswith(".")]
    assert sorted(found) == sorted(SHA256[which])
    for name in SHA256[which]:
        assert bytes([13]) not in data(name, which), name


def test_lrn_c_card_record_the_earlier_records_are_earlier_definitions_than_round_10s():
    """Why the judge's test reads round 10's record and not the first or round 9's: each names the definition it
    was made under, the first's earlier than round 9's and round 9's earlier than round 10's, and each earlier one
    is stale by name under the tree's; and so are its expectations. Reads no judge."""
    names = [loaded("card-lrnc.json", which)["spec_sha256"] for which in (FIRST, NINTH, AGAIN)]
    assert all(len(h) == 64 for h in names)
    assert len(set(names)) == 3, names
    for which in EARLIER:
        assert stale_reason(loaded("card-lrnc.json", which)) is not None, which
    for which, name in zip((FIRST, NINTH, AGAIN), names):
        for case in ("flow", "rich", "moved"):
            assert loaded("expect/%s/expected.json" % case, which)["spec_sha256"] == name, (which, case)


def test_lrn_c_card_record_the_trees_judge_says_of_the_committed_reports_what_it_printed_on_the_day():
    """Round 10's record. The judge's own checks of each run's operations and of the learner's registers at the
    end, given the committed report and the model's expectation, print the committed output's lines for that run,
    word for word, and pass. Each run's head line is the one its records' hash against the model's, its report's
    record count and its log's PASS line give. Skips by name, LRN-C-CARD-STALE, once the definition has moved
    past the record's."""
    record = loaded("card-lrnc.json")
    reason = stale_reason(record)
    if reason is not None:
        pytest.skip(reason)
    assert [line.split() for line in lines("order.txt")] == [list(p) for p in ORDER]
    box = sums()
    printed = []
    for run, case in ORDER:
        expected = loaded("expect/%s/expected.json" % case)
        assert expected["spec_sha256"] == C.SPEC_SHA256, "%s's expectation is another definition's" % case
        report = loaded("runs/%s/report.json" % run)
        log = data("runs/%s.log" % run).decode("utf-8")
        identical = box[run + "/records.bin"] == expected["sha256"]
        ended = report["run"]["records"] == expected["frames"] and any(
            line.startswith("PASS host.run_case") for line in log.splitlines())
        assert identical and ended, "%s is not the model's run on the card" % run
        printed.append("== LRN-C RUN %s: IDENTICAL, %d records" % (run, expected["records"]))
        op_lines, ops_ok, ops_bad = lrnc._ops_lines(run, expected, report)
        reg_lines, regs_ok, regs_bad = lrnc._registers_lines(run, expected, report)
        assert ops_ok, ops_bad
        assert regs_ok, regs_bad
        printed += ["   " + x for x in op_lines + reg_lines]
    out = lines("compare-output.txt")
    assert out[:len(printed)] == printed, "the judge no longer says of the reports what it printed on the day"
    assert out[len(printed):] == [out[-2], VERDICT] and out[-2].startswith("== LRN-C CONTROL moved: SEEN:")


@pytest.mark.parametrize("which", [FIRST, NINTH, AGAIN])
def test_lrn_c_card_record_the_record_and_the_printed_output_agree_on_what_the_verdict_rests_on(which):
    """Each record. Reads no definition and no judge of the tree. The committed reports and logs are the bytes the
    box's sums name, and the sums name each run's records, report and log once and nothing else. Each run's
    records hash is its case's expectation's, so flow again's is flow's and moved's is not. The judge's JSON says
    the same of every run, with no failure. The day's log names its image and each run IDENTICAL by that hash, the
    card HEALTHY before and after. The control is SEEN, at moved's commit, in the score. The verdict is PASS."""
    box = sums(which)
    names = [run for run, _ in ORDER]
    assert sorted(box) == sorted([r + "/records.bin" for r in names] + [r + "/report.json" for r in names]
                                 + [r + ".log" for r in names])
    for run in names:
        assert hashlib.sha256(data("runs/%s/report.json" % run, which)).hexdigest() == box[run + "/report.json"], run
        assert hashlib.sha256(data("runs/%s.log" % run, which)).hexdigest() == box[run + ".log"], run
    want = {case: loaded("expect/%s/expected.json" % case, which)["sha256"] for case in ("flow", "rich", "moved")}
    record = loaded("card-lrnc.json", which)
    assert record["verdict"] == "PASS" and record["failed"] == []
    image, day_log, path_end = IMAGE[which]
    day = lines(day_log, which)
    for run, case in ORDER:
        assert box[run + "/records.bin"] == want[case], "%s's records are not its case's expectation's" % run
        got = record["runs"][run]
        assert got == {"identical": True, "first": None, "ended": True, "operations": True, "registers": True,
                       "sha256": want[case]}, run
        assert "%s IDENTICAL by its SHA-256 %s" % (run, want[case]) in day, run
    assert box["flow-again/records.bin"] == box["flow/records.bin"] != box["moved/records.bin"]
    assert any(line.startswith(image + "  ") and line.endswith(path_end) for line in day)
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2
    out = lines("compare-output.txt", which)
    assert out[-1] == VERDICT
    commit = [op["arg"] for op in loaded("expect/moved/expected.json", which)["script"] if op["op"] == "commit"]
    m = re.match(r"^== LRN-C CONTROL moved: SEEN: its own model run's, and different from flow's first at record "
                 r"(\d+), score, (\d+) where flow's is (\d+), as predicted$", out[-2])
    assert m and commit == [int(m.group(1))] and m.group(2) != m.group(3), out[-2]
    assert not [line for line in out if "DIFFERENT" in line or "OUTSIDE" in line or "NOT the model's" in line]


def test_lrn_c_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the skip above. The definition's hash is taken over its bytes, so one comment line changed
    is another definition. Under that hash the judge's test, called as it is, must skip by the name
    LRN-C-CARD-STALE, naming both hashes."""
    with open(os.path.join(ROOT, "spec", "undertone.toml"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    rows = raw.split(b"\n")
    at = next(i for i, row in enumerate(rows) if row.startswith(b"#"))
    rows[at] = rows[at] + b" (a comment changed by this test's control)"
    other = hashlib.sha256(b"\n".join(rows)).hexdigest()
    assert hashlib.sha256(raw).hexdigest() == C.SPEC_SHA256, "the hash is not taken as this control takes it"
    assert other != C.SPEC_SHA256
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    with pytest.raises(pytest.skip.Exception) as skipped:
        test_lrn_c_card_record_the_trees_judge_says_of_the_committed_reports_what_it_printed_on_the_day()
    reason = str(skipped.value)
    assert reason.startswith(STALE + ":") and other[:12] in reason, reason
    print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
