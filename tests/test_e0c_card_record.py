"""Stage E0 on the card, the card days' committed records, held: the committed files are still those each day
left, and the tree's own judges say of the record made under the tree's definition what its committed outputs say.

Three records. The first card day was the lead's, on 2026-11-25, 14:32 to 14:40 on the box's U50, from a snapshot
of r4 at 5661550 (docs/studies/CARD-e0.md), under round 3's definition. Round 9 made the day again, the lead's, on
2026-12-08, 09:47:47 to 09:54:59, on round 8's image l-r8a and the host tree at 8c074f6, under v1.0's definition
(docs/studies/CARD-r9-records.md): its record is under docs/studies/r9-records/e0/, in the first's layout, with the
kept way's two files beside the opened way's (timed-kept.json, timed-kept-judge-output.txt), since box_e0.sh now
runs the ten timed generations both ways. Round 10 made it again, the lead's, on 2026-12-15, 08:15:44 to 08:22:55 by
the box's clock (D4 of v1.1's card day), on img-v11a (4d33a6c9..., l-v11a, the s16x1 link of d12f8e5, 100 MHz),
already loaded by D1, and the host tree at 4f2a80f, under the tree's definition (docs/studies/CARD-v11.md): its
record is under docs/studies/r10-records/e0/, in round 9's layout, its files the same seven. The cases and the
timed expectation were made at 4f2a80f under the tree's definition, and the judges were run from a clean worktree
at 4f2a80f; from there to 1ae3248 no file under hw/, host/, model/, spec/ or stats/ changed. The first record and
round 9's are held by their files' hashes alone: the tree's judges do not judge either under another definition. The
gate cannot run any of the days again: it needs the card. What a reader has is, for the first day, five committed
files under docs/studies/e0-card/:
  - card-e0.json: what `hw/e0c/e0c.py compare` wrote on the desktop from the card's records of the 20 pieces:
    each amplitude's part, read from the card's own bytes, and each piece's report (bit identity by the block
    hashes against the model's expectation, made before the card ran), with the definition's hash;
  - compare-output.txt: what compare printed, the judge's lines and then the flip control's;
  - timed.json: what `hw/e0c/timed.py` wrote on the box for the ten timed generations, their parts and their
    records' SHA-256s (the records themselves stayed on the box);
  - timed-expected.json: the model's run of the ten timed sets (`e0c.py expect --timed`), made before the card ran;
  - timed-judge-output.txt: what `e0c.py timed-judge` printed for them.
The two outputs were Windows redirects; their committed bytes are the run's with each line end made a line feed.

So this file holds four things, three as tests/test_e1_full_run.py does for stage E1:
  - each file of each record has the SHA-256 it had when it was put in the tree, and each folder holds nothing else;
  - the first record and round 9's name earlier definitions than round 10's, and are stale by name under the
    tree's: why the judges read round 10's. Reads no judge;
  - `e0c.judge`, given only round 10's record's parts and pieces and round 1's frozen parts (vectors/e0c/round1/),
    prints the committed output's lines up to and including E0's verdict, byte for byte, and returns 0;
  - `e0c.timed_judge`, given each way's two timed files of round 10's record, prints that way's committed timed
    output, byte for byte, and returns 0.
Each record names its definition's hash. Once the tree's definition moves past round 10's record's, it is an
earlier definition's: the two judges' tests then SKIP, by name, E0C-CARD-STALE (`e0c.stale`), and the gate's verdict
line counts the skip, until the day is made again. The first record has been an earlier definition's since round 4
added the pulse e1, and those two tests skipped by that name from then until round 9; round 9's has been since round
10's definition (`lrn_order`), and they skipped by that name from then until round 10's card day. The last test is
the control: one comment line of the definition changed must make them skip by that name.

This file is the lead's and is NOT named test_p0_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. The record's reports and parts were written
    from the card's records on the desktop; a record with every figure changed in step, and its hash with it,
    passes. The day's ledger and the box's SHA256SUMS are the evidence of the records themselves;
  - the flip control's judgement: it needs the flip's records, which are not committed. Its committed line is
    held as text only;
  - whether the judges are right: it holds that they have not changed what they say of this record. Their own
    gates are E0C's, in tests/test_e0c_*.py;
  - whether the stale records' figures would still hold under a later definition: it does not judge them then.
    The first record and round 9's are not judged at all here, nor held by the agreement of record and output;
    round 10's day, made again, is the one judged.
"""
import hashlib
import json
import os
import shutil

import pytest

import test_seam_e0 as E0
from spec import constants as C

from hw.e0c import e0c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = "e0-card"          # the first card day, 2026-11-25, round 3's definition
NINTH = "r9-records/e0"    # round 9's, 2026-12-08, round 8's image l-r8a, v1.0's definition
AGAIN = "r10-records/e0"   # round 10's, 2026-12-15, img-v11a, the tree's definition: the record judged
EARLIER = (FIRST, NINTH)
# `sha256sum` of the committed files, taken by the lead when each record was put in the tree, 2026-11-25, 2026-12-08
# and 2026-12-15.
SHA256 = {
    FIRST: {
        "card-e0.json": "bfe29da984649cb701e812193565b4f6f770db6c246d9a2500db70b2cc41c3fa",
        "compare-output.txt": "47f882d8b1e7f37b4904a4c3400672ee4626f9824639e31f07087716d9723962",
        "timed.json": "1eefa95fc2cc657db644e5292fa0170bb88580f05d26ea9046a20f136b484ec6",
        "timed-expected.json": "82bb01cb1239984a5cadbd0e5f60b40938c1cbcc683ac6d5086fef2ff3275425",
        "timed-judge-output.txt": "290a20982fc2a1aa63f044735851bb8ff42956d6b1a0add5c595a3692d068bf1",
    },
    NINTH: {
        "card-e0.json": "ec4003a26817e50b53339a8d66a836eddf0cac07cf39e4a64cd89f44b697c483",
        "compare-output.txt": "ffc1bf17d63d765bfcf96d902a2d5e0a1cf294023f518c9ef263fa8c35c33723",
        "timed.json": "403b4cf9972ccc78ef07b9a9e4b59ffb674c6dfcc1967415df66adaee2c6abdf",
        "timed-kept.json": "6b15333f3692cf1dde7aecba1009c3d5a8967c0bb045ba754a7e7dad1acdb692",
        "timed-expected.json": "01ecb78a584599f8cd519c48c3fc832014afa5e35fc72b642e1ed0784c576693",
        "timed-judge-output.txt": "1bb627c3864ddc907bd27e7eedafc58d5e33507f430bdcfd6f34de73659423a0",
        "timed-kept-judge-output.txt": "cd5599622484cdaa4ff27bd7c8861ede47ba2d25ea066fe7fa78d3a659bbbc8b",
    },
    AGAIN: {
        "card-e0.json": "839232247c14b19ed57b2a66b91fa8a6d0513a30f6587da3c7e5b4c4ba3339bd",
        "compare-output.txt": "24d2be13f0c3ea3944bd20411a68a6bcb5965dbe5982b6ec129ee179be485cce",
        "timed.json": "de7f68ccc153575ef28f14a2bb67a2411560ab10564a9b3aa0153df465ad7309",
        "timed-kept.json": "e473e6ebb320afa77370f41b4641db9286f8fc737dc1599182ba27a7b6b17bb9",
        "timed-expected.json": "26db2913985177fa7bc6edc98915c56c8b5d45d364d3f26675528eb101e312a2",
        "timed-judge-output.txt": "02fea20ca51e1dbcc66b0cd1dc5ad56cd413b990b001ee720ea8ca27c55508a8",
        "timed-kept-judge-output.txt": "b625defd3c9b4e8314151399b048b9891d3c1c63caf15f881eb6a645f7997278",
    },
}
# Round 9's and round 10's two timed ways: the device opened each generation, then kept open.
WAYS = (("timed.json", "timed-judge-output.txt"), ("timed-kept.json", "timed-kept-judge-output.txt"))
E0_VERDICT = ("== E0 CARD VERDICT: PASS, every record of every piece the model's, every count round 1's where given, "
              "every amplitude inside D8's tolerance")
FLIP = "== E0C FLIP CONTROL: SEEN, the flip reaches the records and the card ran the flipped blob"
TIMED_VERDICT = "== E0C TIMED VERDICT: PASS, every generation's records and counts the model's"
STALE = "E0C-CARD-STALE"


def folder(which):
    return os.path.join(ROOT, "docs", "studies", *which.split("/"))


def data(name, which=AGAIN):
    with open(os.path.join(folder(which), name), "rb") as f:
        return f.read()


def lines(name, which=AGAIN):
    return data(name, which).decode("utf-8").rstrip("\n").split("\n")


def stale_reason(record):
    """None when the record was made under the tree's definition, else the skip's reason, by name."""
    name = e0c.stale(record)
    if name is None:
        return None
    assert name == STALE
    return "%s: the card day's record names the definition %s..., the tree's is %s...; the card's image carries " \
           "the record's definition, and the record is not judged under another" % (
               STALE, str(record.get("spec_sha256"))[:12], C.SPEC_SHA256[:12])


@pytest.mark.parametrize("which", [FIRST, NINTH, AGAIN])
def test_e0c_card_record_the_files_are_the_ones_each_card_day_left(which):
    for name, want in SHA256[which].items():
        assert hashlib.sha256(data(name, which)).hexdigest() == want, "%s is not the file the card day left" % name
    assert sorted(n for n in os.listdir(folder(which)) if not n.startswith(".")) == sorted(SHA256[which])
    for name in SHA256[which]:
        assert bytes([13]) not in data(name, which), name


def test_e0c_card_record_the_earlier_records_are_earlier_definitions_than_round_10s():
    """Why the judges below read round 10's record and not the first or round 9's: each names the definition it
    was made under, the first's earlier than round 9's and round 9's earlier than round 10's, and each earlier one
    is stale by name under the tree's. Reads no judge."""
    names = [json.loads(data("card-e0.json", which))["spec_sha256"] for which in (FIRST, NINTH, AGAIN)]
    assert all(len(h) == 64 for h in names)
    assert len(set(names)) == 3, names
    for which in EARLIER:
        assert stale_reason(json.loads(data("card-e0.json", which))) is not None, which


def test_e0c_card_record_the_trees_judge_says_of_the_committed_record_what_the_committed_output_says():
    """Round 10's record's 20 pieces, its five parts, and the judge of the tree as it stands, given round 1's frozen
    parts as compare gives them: its lines are the committed output's up to E0's verdict, byte for byte, and it
    returns 0. Then the flip control's line, held as text. Skips by name, E0C-CARD-STALE, once the definition
    has moved past the record's."""
    record = json.loads(data("card-e0.json"))
    reason = stale_reason(record)
    if reason is not None:
        pytest.skip(reason)
    committed = lines("compare-output.txt")
    assert committed[-1] == FLIP and E0_VERDICT in committed
    cut = committed.index(E0_VERDICT) + 1
    assert [r["case"] for r in record["pieces"]] == ["a%dp%d" % (k, p) for k in range(5) for p in range(4)]
    assert all(r["identity"]["identical"] for r in record["pieces"])
    assert [p["part"] for p in record["parts"]] == list(range(5))
    round1 = dict((k, json.loads(open(os.path.join(e0c.ROUND1, "part%d.json" % k), "rb").read().decode("utf-8")))
                  for k in range(len(E0.AMPLITUDES)))
    printed = []
    code = e0c.judge(record["parts"], record["pieces"], round1, E0.not_as_stated, out=printed.append)
    assert printed == committed[:cut], "the tree's judge no longer says of the record what the card day's said"
    assert code == 0
    assert [p["found"] for p in record["parts"]] == [round1[k]["found"] for k in range(5)]


def test_e0c_card_record_the_trees_timed_judge_says_of_the_committed_timed_runs_what_the_committed_output_says(
        tmp_path):
    """Round 10's ten timed generations, each way, against the model's committed expectation: the tree's timed
    judge prints that way's committed output, byte for byte, and returns 0. Skips by name, as the test above."""
    record = json.loads(data("card-e0.json"))
    expected = json.loads(data("timed-expected.json"))
    for timed_name, _ in WAYS:
        assert json.loads(data(timed_name))["spec_sha256"] == expected["spec_sha256"] == record["spec_sha256"]
    reason = stale_reason(record)
    if reason is not None:
        pytest.skip(reason)
    cases = tmp_path / "cases" / "timed"
    cases.mkdir(parents=True)
    shutil.copyfile(os.path.join(folder(AGAIN), "timed-expected.json"), str(cases / "expected.json"))
    for timed_name, output in WAYS:
        timed = json.loads(data(timed_name))
        run = tmp_path / ("run-" + timed_name.split(".")[0])
        run.mkdir()
        shutil.copyfile(os.path.join(folder(AGAIN), timed_name), str(run / "timed.json"))
        printed = []
        code = e0c.timed_judge(str(tmp_path / "cases"), str(run), out=printed.append)
        assert printed == lines(output), "%s: the tree's timed judge no longer prints the committed output" % output
        assert printed[-1] == TIMED_VERDICT and code == 0
        assert [g["end"] for g in timed["generations"]] == ["done"] * 10
        assert timed["collector"] == "disabled" and all(g["collector"] == "disabled" for g in timed["generations"])


def test_e0c_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the two skips above. The definition's hash is taken over its bytes, so one comment line
    changed is another definition. Under that hash the two tests above, called as they are, must each skip by
    the name E0C-CARD-STALE, naming both hashes."""
    with open(os.path.join(ROOT, "spec", "undertone.toml"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    rows = raw.split(b"\n")
    at = next(i for i, row in enumerate(rows) if row.startswith(b"#"))
    rows[at] = rows[at] + b" (a comment changed by this test's control)"
    other = hashlib.sha256(b"\n".join(rows)).hexdigest()
    assert hashlib.sha256(raw).hexdigest() == C.SPEC_SHA256, "the hash is not taken as this control takes it"
    assert other != C.SPEC_SHA256
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    for test in (test_e0c_card_record_the_trees_judge_says_of_the_committed_record_what_the_committed_output_says,
                 test_e0c_card_record_the_trees_timed_judge_says_of_the_committed_timed_runs_what_the_committed_output_says):
        with pytest.raises(pytest.skip.Exception) as skipped:
            if test.__code__.co_argcount:
                test(None)
            else:
                test()
        reason = str(skipped.value)
        assert reason.startswith(STALE + ":") and other[:12] in reason, reason
    print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
