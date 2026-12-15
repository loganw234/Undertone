"""s24x3's card days, their committed records, held: the committed files are still those each day left, the cases are
those hashed before each card ran, each record says what its judge's printed output says, and the tree's judges say of
the record made under the tree's definition what they printed.

Two records, each of one start of hw/s24c/box_s24c.sh on the box's U50 (the cases, expectations and judge are parcel
S24C's, docs/host/s24c.md): S24C's shapes, then 12 runs, the eight of first light and the replay and LRN-C's four, each
copied back, checked against the box's SHA256SUMS, and judged on the desktop by
`python -B hw/s24c/s24c.py judge <cases> <runs>`, which printed `== LRN-C CARD VERDICT: PASS` and
`== S24C CARD VERDICT: PASS` on both days.
  - The first, the first s24x3 card day, was the lead's, on 2026-12-11, 08:01:13 to 08:02:50 by the box's clock
    (docs/studies/CARD-s24c.md). It ran img-s24a, round 10's plain full link of cb17547, DATA_CLK 100 MHz, from the host
    tree exported at cb17547, under v1.0's definition 7f0620d6... . The cases were made on the desktop by
    `hw/s24c/s24c.py` at cb17547, in the worktree Data/worktrees/s24c-cb17547, 06:00 to 06:14 that day, and judged in
    that worktree.
  - Round 10 made the day again, the lead's, as D8 of v1.1's card day, on 2026-12-15, 09:17:15 to 09:18:54 by the
    box's clock (docs/studies/CARD-v11.md, D8 and RV9). It ran v1.1's s24x3 image img-v11b (71cdecbf..., the full link
    of d12f8e5 under `--profile s24x3`, the split floorplan, DATA_CLK 100 MHz), the day's only start on that image,
    from the host tree at 4f2a80f, under the tree's definition 2f704b5f... . The cases were made on the desktop at
    4f2a80f by the lead's make_cases_v11.sh (the round's ledger, 2026-12-14 13:57 and 16:15: S24C's seal and pack
    passed, 131 files in its tar) and checked on the box at its prep, before the card day ("every file as box.sha256
    says, 130 files", card/prep_v11.out, the ledger 2026-12-14 16:18); the judge ran in a clean worktree at 4f2a80f,
    Data/worktrees/card10-4f2a80f, whose judges are the tree's, 09:19:42 to 09:19:45, after the copy was CHECKED, 69
    files, at 09:19:41. Its record is under docs/studies/r10-records/s24c/, in the first's layout: path for path the
    same files, but the day's log, which is named for its image's link, day-l-v11b.log where the first has
    day-l-s24a.log.
img-s24a and img-v11b are different images, each s24x3: each record's image, its manifest and its UUID are its own. The
first record is held by its files' hashes, by its cases' list made before its card ran, and by the agreement of its
record and its output; the tree's judges do not judge it under another definition. Round 10's is the record judged.
Every records hash the box took on round 10's day is the one it took on the first's (read from the two days' sums, not
held here: each test below holds a day's hashes to that day's own expectations), and the two days' printed outputs
differ only in the swaps' and the learner's brackets and margins. Inside, the two records differ in the definition's
hash of every file that names one (cases.json, case.json, expected.json, the reports, the judge's two JSONs and the
shapes' identity line), and so in the cases' list's hashes of those files; in the manifest's check, which names each
image's commit; in the day's log, which names each day's image, manifest, host tree and UUID.

The gate cannot run either day again: it needs the card, and the runs' records (681 MB with their traces on the first
day) and the model's expected records are not committed. What a reader has is, for each day, under its folder
(docs/studies/s24c-card/ for the first):
  - cases/: the model's side. cases.json, the run order (order.txt), the cases' own list (box.sha256, made on the
    desktop before the card ran and checked on the box, "every file as box.sha256 says, 130 files"), and for each
    case the files this test and the judges' lines read: argv.txt and case.json; for first light and the replay,
    expected.json; for the replay, replay.json; for LRN-C, script.json, lrnc/order.txt and
    lrnc/expect/<case>/expected.json;
  - judge-output.txt: what the judge printed, a Windows redirect whose committed bytes are the run's with each CR LF
    made LF; card-s24c.json and card-lrnc.json: what the judge wrote into the run folder;
  - records-sha256.txt: the box's SHA256SUMS of the run folder, made on the box after the last run;
  - day-<link>.log: the box's log of the day; shapes.log, manifest-check.txt, manifest-control.txt;
  - runs/<run>/report.json, runs/<run>/records.sha256 and runs/<run>.log: each run's report, the box's hash of its
    records, and its log, the bytes the box's sums name;
  - committed.sha256: every other file's SHA-256 when the record was put in the tree.
Left out of each, with only their hashes here: every records.bin and trace.json of the runs (records-sha256.txt names
them); the six xbutil reports, whose lines that matter the day's log holds; the four planted manifests of the
manifest's control; the cases' blobs, schedule.json, table.json, the replay's recordings, and each case's expected.bin
and the LRN-C expectations' records.bin.

So this file holds, test by test:
  - the files, of each record: committed.sha256 has the hash it had when the record was put in the tree, every file it
    names has its hash, the folder holds nothing else, and no file holds a CR byte or is a .bin;
  - why the judges read round 10's record: the first's cases and record name v1.0's definition, an earlier one than
    round 10's, and the first is stale by name under the tree's; round 10's name round 10's;
  - the model's side, of each record, reading no definition and no judge: each committed case file the box's list
    names has its hash there, and the list names, beside them, exactly the left-out files above; the day's log names
    the box's copies of the list, the order and cases.json by the committed bytes' hashes; every definition the cases
    name is one, the record's; each row of the order names its case's expectation's records hash;
  - the record and the printed output agree, of each record, reading no definition and no judge: the box's sums name
    each run's five files, the shapes log, the six xbutil reports and the manifest's two files, and nothing else; the
    committed files are the bytes the sums name; each run's records hash is its order row's and its expectation's, so
    flow again's is flow's and moved's is not; each report has every record, from an s24x3 image of the record's
    definition; each swap was begun after and taken before its case's indices, and each replay read back its list; the
    judge's JSON says the same of every run, with no failure; the printed lines say IDENTICAL of every run, SEEN of
    each control at its expectation's record and of LRN-C's at moved's commit, and PASS; the day's log names the day's
    host tree, its image and manifest by their SHA-256, its manifest's check at the image's commit and control, its
    kernel clock, the card HEALTHY before and after, another image loaded before and the day's image's UUID after, the
    shapes' identity the record's definition and s24x3, and each run's records as the order's;
  - the tree's judges, round 10's record (skips by name, S24C-CARD-STALE, while the tree's definition is not the
    record's): the tree's S24C reader gives the committed order, and every definition its walk finds is the tree's;
    each run's head line is the one its records' hash against its expectation gives; LRN-C's own line-makers, given the
    committed reports and expectations, print the committed lines after each LRN-C head line word for word;
  - the controls: one comment line of the definition changed makes the judges' test skip by name, naming both
    hashes; and under round 10's record's own definition hash the judges' test runs, and passes.

This file is the lead's and is NOT named test_p0_*.

What it cannot see:
  - whether a record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The days' ledgers, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: it needs the records, not committed. Each run's records are held only by
    their SHA-256, the box's against the model's;
  - the S24C controls' first differences and the values printed for them, and LRN-C's: they need both models'
    records. Each control line is held as printed, and its record against its expectation or moved's commit;
  - the judge's own swap, replay and control lines made again: the judge makes them only with the records in hand.
    They are held as printed, against the numbers of the committed reports and cases;
  - whether the expectations are the model's: they are held by their hash as `s24c.py` wrote them (at cb17547 for the
    first, the round's ledger, 2026-12-11 06:14; at 4f2a80f for round 10's, the ledger, 2026-12-14 16:15), not made
    again; and whether the judge is right: its gates are S24C's, in tests/test_s24c_*.py, and LRN-C's, in
    tests/test_lrn_c_*.py;
  - the images themselves: each day's log names its image and manifest by their SHA-256, and its clock as the image
    declares it; no clock was read on the card. Each UUID here is read from its image's xclbinutil info on the desktop
    (Data/runs/2026-12-10-r10/box/s24a-back/l-s24a/out/ and v11b-back/l-v11b/out/, undertone_hw.xclbin.info), not
    from anything committed;
  - docs/studies/CARD-s24c.md and CARD-v11.md: no test reads the studies, so a figure miscopied there from a record is
    seen only by reading the two side by side.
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
FIRST = "s24c-card"           # the first s24x3 card day, 2026-12-11, img-s24a, v1.0's definition
AGAIN = "r10-records/s24c"    # round 10's, 2026-12-15, img-v11b, the tree's definition: the record judged
# Each day: `sha256sum` of its committed.sha256, taken by the lead when the record was put in the tree (2026-12-11 and
# 2026-12-15); the definition it was made under; its image and the image's manifest, by their SHA-256 and the end of
# their paths on the box; the commit the manifest names; the host tree's folder on the box; the image's xclbin UUID,
# read from its xclbinutil info on the desktop; and the day's log. The manifests' hashes are each one's on the desktop,
# Data/runs/2026-12-10-r10/box/s24a-back/l-s24a/out/ and v11b-back/l-v11b/out/undertone_hw.manifest.txt.
DAY = {
    FIRST: {
        "committed": "0f4bb5c98c4417f655d44c0c068442effbedca37abe0e2d88e1e32ecd1fcb242",
        "definition": "7f0620d66862ff9721f96a32e5035f30da723874182d28bb9ba14803f10eee85",     # v1.0's
        "image": ("c7e4c9a992149515c0abdb9c391a8ab47b5d8d04f5ae45a7d899d304c6bc86f0",
                  "/img-s24a/out/undertone_hw.xclbin"),
        "manifest": ("eccc095c69aa738d15cb35143f362f2e6e89d1a8ffddcd800368a717c1aae15d",
                     "/img-s24a/out/undertone_hw.manifest.txt"),
        "commit": "cb1754774aa1139d4f07bc4c4c5d13efe67f474a",
        "host": "/data/undertone-r10/s24c/host-cb17547",
        "uuid": "D5F830CE-016F-7119-D0BE-624F436B4F8C",
        "log": "day-l-s24a.log",
    },
    AGAIN: {
        "committed": "120e8d6e96eaf1aba4ddf05c82c4ab7e775ccc85e16b04cc7ccb8c856d7bf287",
        "definition": "2f704b5f82811ab009d8ae3b4849bfe8a266f893e01756f6c35133bb76d93fa1",     # round 10's
        "image": ("71cdecbfcb052cae4e499a7983341c3f7665dabe615676df23649f3d702b25bd",
                  "/img-v11b/out/undertone_hw.xclbin"),
        "manifest": ("e59d4b8c4577d064febcec37840bcbd9dba40f4f3447c37b99e47560474f78b8",
                     "/img-v11b/out/undertone_hw.manifest.txt"),
        "commit": "d12f8e58b5f78c4a3d052579f1b462a5e985ae66",
        "host": "/data/undertone-r10/v11/host-4f2a80f",
        "uuid": "2EE9478E-38B3-99D3-E48C-94BA9080AFA9",
        "log": "day-l-v11b.log",
    },
}
ORDER = [("e0_1477", "first/e0_1477"), ("e0", "first/e0"), ("e0_flip", "first/e0_flip"), ("e0_swap", "first/e0_swap"),
         ("hidden", "first/hidden"), ("hidden_swap", "first/hidden_swap"), ("replay", "replay/replay"),
         ("replay_order", "replay/replay_order"), ("flow", "lrnc/flow"), ("rich", "lrnc/rich"),
         ("moved", "lrnc/moved"), ("flow-again", "lrnc/flow")]
S24C_RUNS = [(run, case) for run, case in ORDER if not case.startswith("lrnc/")]
LRNC_RUNS = [(run, case.split("/", 1)[1]) for run, case in ORDER if case.startswith("lrnc/")]
HEALTH = ["%s_%s.txt" % (when, what) for when in ("before", "after") for what in ("dynamic-regions", "electrical",
                                                                                   "thermal")]
IDENTITY = "identity: id 0x554E4454, spec_version 1, spec_hash %s, profile s24x3"
VERDICT = "== S24C CARD VERDICT: PASS"
LRNC_VERDICT = "== LRN-C CARD VERDICT: PASS"
STALE = "S24C-CARD-STALE"


def folder(which):
    return os.path.join(ROOT, "docs", "studies", *which.split("/"))


def data(name, which=AGAIN):
    with open(os.path.join(folder(which), *name.split("/")), "rb") as f:
        return f.read()


def lines(name, which=AGAIN):
    return data(name, which).decode("utf-8").rstrip("\n").split("\n")


def loaded(name, which=AGAIN):
    return json.loads(data(name, which))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def listed(name, which=AGAIN):
    """A `sha256  path` list as {path: hash}, each path once."""
    out = {}
    for line in lines(name, which):
        digest, path = line.split("  ", 1)
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = digest
    return out


def expectation(case, which=AGAIN):
    """The model's expectation of a case of the order (`first/...`, `replay/...` or `lrnc/<case>`)."""
    if case.startswith("lrnc/"):
        return loaded("cases/lrnc/expect/%s/expected.json" % case.split("/", 1)[1], which)
    return loaded("cases/%s/expected.json" % case, which)


def stale_reason(record):
    """None when the record was made under the tree's definition, else the skip's reason, by name."""
    if record.get("spec_sha256") == C.SPEC_SHA256:
        return None
    return "%s: the card day's record names the definition %s..., the tree's is %s...; the record is not judged " \
           "under another" % (STALE, str(record.get("spec_sha256"))[:12], C.SPEC_SHA256[:12])


@pytest.mark.parametrize("which", [FIRST, AGAIN])
def test_s24c_card_record_the_files_are_the_ones_the_card_day_left(which):
    """Each record. committed.sha256 has the hash it had when the record was put in the tree, every file it names has
    its hash, the folder holds nothing else, and no file holds a CR byte or is a .bin, .blob or .und."""
    assert sha(data("committed.sha256", which)) == DAY[which]["committed"], \
        "committed.sha256 is not the list the record was put in with"
    want = listed("committed.sha256", which)
    for name, digest in want.items():
        assert sha(data(name, which)) == digest, "%s is not the file the card day left" % name
    found = []
    for at, _, files in os.walk(folder(which)):
        found += [os.path.relpath(os.path.join(at, f), folder(which)).replace(os.sep, "/") for f in files]
    assert sorted(found) == sorted(list(want) + ["committed.sha256"])
    for name in found:
        assert bytes([13]) not in data(name, which), name
        assert not name.endswith((".bin", ".blob", ".und")), name


def test_s24c_card_record_the_first_record_is_an_earlier_definitions_than_round_10s():
    """Why the judges' test reads round 10's record and not the first: the first's cases, judge's JSONs and reports
    name v1.0's definition, the first day's, an earlier one than round 10's, and the first is stale by name under the
    tree's; round 10's name round 10's. Reads no judge."""
    for which in (FIRST, AGAIN):
        names = [loaded("cases/cases.json", which)["spec_sha256"], loaded("card-s24c.json", which)["spec_sha256"],
                 loaded("card-lrnc.json", which)["spec_sha256"]]
        names += [loaded("runs/%s/report.json" % run, which)["identity"]["spec_hash"] for run, _ in ORDER]
        assert names == [DAY[which]["definition"]] * len(names), which
    assert DAY[FIRST]["definition"] != DAY[AGAIN]["definition"]
    assert stale_reason(loaded("card-s24c.json", FIRST)) is not None


@pytest.mark.parametrize("which", [FIRST, AGAIN])
def test_s24c_card_record_the_cases_are_the_ones_hashed_before_the_card_ran(which):
    """Each record. Reads no definition and no judge. The cases' own list, made on the desktop before the card ran,
    names each committed case file the box read, by its hash, and beside them exactly the files left out; the day's
    log names the box's copies of the list, the order and cases.json by the committed bytes' hashes. Every definition
    the cases name is the record's, and each row of the order names its case and its expectation's records hash."""
    definition = DAY[which]["definition"]
    box = listed("cases/box.sha256", which)
    assert len(box) == 130
    committed = [n[len("cases/"):] for n in listed("committed.sha256", which) if n.startswith("cases/")]
    for name in committed:
        if name in box:
            assert sha(data("cases/" + name, which)) == box[name], name
    held = {n for n in committed if n in box}
    assert held == {n for n in box if n.endswith(("argv.txt", "case.json", "script.json", "replay.json"))
                    or n in ("cases.json", "order.txt", "lrnc/order.txt")}
    left = sorted(set(box) - held)
    assert left and all(n.endswith((".bin", ".blob", ".und", "schedule.json", "table.json")) for n in left), left
    assert sorted(set(committed) - held) == sorted(["box.sha256"] + ["%s/expected.json" % c for _, c in S24C_RUNS]
                                                   + ["lrnc/expect/%s/expected.json" % c for c in
                                                      ("flow", "moved", "rich")])
    day = lines(DAY[which]["log"], which)
    for name in ("box.sha256", "order.txt", "cases.json"):
        assert any(line.startswith(sha(data("cases/" + name, which)) + "  ") and line.endswith("/" + name)
                   for line in day), name
    assert loaded("cases/cases.json", which)["spec_sha256"] == definition
    assert loaded("cases/cases.json", which)["profile"] == "s24x3"
    for name in committed:
        if name.endswith(("case.json", "expected.json")) and "spec_sha256" in loaded("cases/" + name, which):
            assert loaded("cases/" + name, which)["spec_sha256"] == definition, name
    rows = [line.split() for line in lines("cases/order.txt", which)]
    assert [(r[0], r[1]) for r in rows] == ORDER
    for run, case, want in rows:
        assert expectation(case, which)["sha256"] == want, run
    assert [line.split() for line in lines("cases/lrnc/order.txt", which)] == [list(p) for p in LRNC_RUNS]


@pytest.mark.parametrize("which", [FIRST, AGAIN])
def test_s24c_card_record_the_record_and_the_printed_output_agree_on_what_the_verdict_rests_on(which):
    """Each record. Reads no definition and no judge of the tree."""
    day_of = DAY[which]
    definition = day_of["definition"]
    box = listed("records-sha256.txt", which)
    runs = [run for run, _ in ORDER]
    assert sorted(box) == sorted(["%s/%s" % (r, f) for r in runs for f in ("records.bin", "records.sha256",
                                                                          "report.json", "trace.json")]
                                 + [r + ".log" for r in runs] + ["shapes.log", "manifest-check.txt",
                                                                 "manifest-control.txt"] + HEALTH)
    for name in ["shapes.log", "manifest-check.txt", "manifest-control.txt"]:
        assert sha(data(name, which)) == box[name], name
    want = {r[0]: r[2] for r in (line.split() for line in lines("cases/order.txt", which))}
    record = loaded("card-s24c.json", which)
    assert record["verdict"] == "PASS" and record["failed"] == [] and record["spec_sha256"] == definition
    assert record["found"]["shapes"] is True and record["found"]["lrnc"] is True
    out = lines("judge-output.txt", which)
    for run, case in ORDER:
        for f in ("report.json", "records.sha256"):
            assert sha(data("runs/%s/%s" % (run, f), which)) == box["%s/%s" % (run, f)], (run, f)
        assert sha(data("runs/%s.log" % run, which)) == box[run + ".log"], run
        assert lines("runs/%s/records.sha256" % run, which) == ["%s  records.bin" % want[run]], run
        assert box[run + "/records.bin"] == want[run], "%s's records are not its order row's" % run
        exp = expectation(case, which)
        report = loaded("runs/%s/report.json" % run, which)
        assert report["identity"]["spec_hash"] == definition and report["identity"]["profile"] == "s24x3", run
        assert report["run"]["records"] == exp["records"], run
        assert lines("runs/%s.log" % run, which)[-1].startswith("PASS host.run_case: %d records of %d frames" % (
            exp["records"], exp["records"])), run
        if case.startswith("lrnc/"):
            assert "== LRN-C RUN %s: IDENTICAL, %d records" % (run, exp["records"]) in out, run
            continue
        assert "== S24C RUN %s: IDENTICAL, %d records" % (run, exp["records"]) in out, run
        got = record["found"][run]
        c = loaded("cases/%s/case.json" % case, which)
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
            recs = loaded("cases/%s/replay.json" % case, which)["recordings"]
            assert rep["recordings"] == len(recs) and rep["frames"] == c["frames"], run
            assert rep["read_back_sha256"] == [x["payload_sha256"] for x in recs] and rep["guard_intact"] is True
            assert "replay: %d recordings, %d frames; every check as the case's; rpl_late %s (printed, not judged: a " \
                   "rate, not bit identity)" % (len(recs), c["frames"], rep.get("late")) in sub, run
        assert len(sub) == len(extra), (run, sub)
    lrnc_record = loaded("card-lrnc.json", which)
    assert lrnc_record["verdict"] == "PASS" and lrnc_record["failed"] == []
    assert lrnc_record["spec_sha256"] == definition
    for run, case in LRNC_RUNS:
        assert lrnc_record["runs"][run] == {"identical": True, "first": None, "ended": True, "operations": True,
                                            "registers": True, "sha256": want[run]}, run
    assert box["flow-again/records.bin"] == box["flow/records.bin"] != box["moved/records.bin"]
    commit = [op["arg"] for op in expectation("lrnc/moved", which)["script"] if op["op"] == "commit"]
    control = [line for line in out if line.startswith("== LRN-C CONTROL")]
    m = re.match(r"^== LRN-C CONTROL moved: SEEN: its own model run's, and different from flow's first at record "
                 r"(\d+), score, (-?\d+) where flow's is (-?\d+), as predicted$", control[0] if control else "")
    assert len(control) == 1 and m and commit == [int(m.group(1))] and m.group(2) != m.group(3), control
    assert out[0] == "== S24C SHAPES: PASS"
    assert out[-2:] == [LRNC_VERDICT, VERDICT]
    assert not [line for line in out if re.search(r"DIFFERENT|OUTSIDE|NOT |FAIL", line)]
    day = lines(day_of["log"], which)
    assert re.match(r"^== \d\d:\d\d:\d\d s24x3 on the card at /data/undertone-r9/s24c/run-\d{6}; host tree %s; image "
                    r"\S+%s; cases \S+; runs: all$" % (re.escape(day_of["host"]), re.escape(day_of["image"][1])),
                    day[0]), day[0]
    for digest, end in (day_of["image"], day_of["manifest"]):
        assert any(line.startswith(digest + "  ") and line.endswith(end) for line in day), end
    assert any(line.startswith("OK manifest: ") and day_of["commit"] in line and "s24x3" in line for line in day)
    assert "CONTROL-DETECTED all 4 planted manifests refused by name, and the right one accepted" in day
    clocks = [" ".join(line.split()) for line in day if line.strip().startswith(("Name:", "Frequency:"))]
    assert "Name: DATA_CLK" in clocks and clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz"
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2
    uuids = [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")]
    assert len(uuids) == 2 and uuids[1] == "Xclbin UUID: " + day_of["uuid"] != uuids[0], uuids
    shapes = lines("shapes.log", which)
    assert shapes[0] == IDENTITY % definition, shapes[0]
    assert shapes[-1] in day and shapes[-1].startswith("PASS s24c.shapes: the image is s24x3")
    for run in runs:
        assert any(line.startswith("%s records the order's SHA-256, " % run) for line in day), run
    assert day[-1].startswith("== ") and day[-1].endswith(" end")


def test_s24c_card_record_the_trees_judges_say_of_the_committed_files_what_they_printed():
    """Round 10's record. The tree's S24C reader gives the committed order, and every definition its walk of the cases
    finds is the tree's. Each run's head line is the one its records' hash against its expectation, its report's
    records and its log's PASS line give, as the judge makes it. For each LRN-C run, LRN-C's own line-makers, given
    the committed report and expectation, print the committed lines after its head line word for word, and pass. Skips
    by name, S24C-CARD-STALE, while the tree's definition is not the record's."""
    record = loaded("card-s24c.json")
    reason = stale_reason(record)
    if reason is not None:
        pytest.skip(reason)
    cases = os.path.join(folder(AGAIN), "cases")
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
    naming both hashes: the other and round 10's record's."""
    other = _other_definition()
    recorded = DAY[AGAIN]["definition"]
    assert other not in (C.SPEC_SHA256, recorded)
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    with pytest.raises(pytest.skip.Exception) as skipped:
        test_s24c_card_record_the_trees_judges_say_of_the_committed_files_what_they_printed()
    reason = str(skipped.value)
    assert reason.startswith(STALE + ":") and other[:12] in reason and recorded[:12] in reason, reason
    print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])


def test_s24c_card_record_under_the_records_own_definition_hash_the_judges_test_runs_and_passes(monkeypatch):
    """The other side of the skip: what stands between the tree and the judges' test is the definition's hash, and
    nothing else. With the tree's hash set to round 10's record's, the judges' test runs, and passes: the tree's S24C
    reader and LRN-C's line-makers say of the committed files what the day's judge printed. While the tree's definition
    is round 10's, this is the judges' test as it runs anyway; it differs from it once the definition moves on."""
    recorded = DAY[AGAIN]["definition"]
    monkeypatch.setattr(C, "SPEC_SHA256", recorded)
    test_s24c_card_record_the_trees_judges_say_of_the_committed_files_what_they_printed()
    print("CONTROL the card day's record under its own definition hash %s...: the judges' test ran and passed"
          % recorded[:12])
