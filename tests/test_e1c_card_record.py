"""Stage E1 on the card, the card days' committed records, held: the committed files are still those each day
left, the tree's E1 judge says of the six parts of the record made under the tree's definition what it said of the
software's, and each record says what its day's printed output says.

Three records. The first card day was the lead's, on 2026-11-26, 08:00 to 08:18 on the box's U50, from a snapshot
of E1C at dc33d30 (docs/studies/CARD-e1.md), on round 3's image, which had no learner. Round 9 made the day again,
the lead's, on 2026-12-08, 09:59:19 to 10:16:09, on round 8's image l-r8a and the host tree at 8c074f6, under v1.0's
definition (docs/studies/CARD-r9-records.md): its record is under docs/studies/r9-records/e1/, in the first's
layout. Its two swap runs are the first `--swap-blob` runs on an image with the learner. Round 10 made it again,
the lead's, on 2026-12-15, 08:26:44 to 08:43:31 by the box's clock (D5 of v1.1's card day), on img-v11a
(4d33a6c9..., l-v11a, the s16x1 link of d12f8e5, 100 MHz), already loaded by D1, and the host tree at 4f2a80f, under
the tree's definition (docs/studies/CARD-v11.md): its record is under docs/studies/r10-records/e1/, in round 9's
layout, the same three files. The cases were made at 4f2a80f under the tree's definition, and the judge was run from
a clean worktree at 4f2a80f; from there to 1ae3248 no file under hw/, host/, model/, learn/, spec/ or stats/, nor
E1's committed parts and output under docs/studies/e1/, changed. The first record and round 9's are held by their
files' hashes and by the agreement of each record and its output; the tree's E1 judge does not judge either under
another definition. The gate cannot run any of the days again: it needs the card, and each day's 6.76 GB of records
are not committed. What a reader has is, for each day, three files under its folder (docs/studies/e1-card/ for the
first):
  - card-e1.json: what `hw/e1c/e1c.py compare` wrote on the desktop from the card's records of the 51 runs: the
    six parts read from the card's own bytes, what each check found (each part's, both swap runs', the flip's),
    the judge's result, the verdict, and the definition's hash;
  - compare-output.txt: what compare printed, a Windows redirect whose committed bytes are the run's with each
    line end made a line feed;
  - records-sha256.txt: the box's SHA256SUMS of the run folder, every records.bin and report.json, made on the
    box after the last run, and the same file on the desktop after the copy back.

So this file holds five things:
  - each file of each record has the SHA-256 it had when it was put in the tree;
  - the first record and round 9's name earlier definitions than round 10's, and are stale by name under the
    tree's: why the judge reads round 10's. Reads no judge;
  - stage E1's own judge (`judge_parts`, through `e1c.judge_output`), given only round 10's record's six parts,
    prints docs/studies/e1/judge-output.txt byte for byte and returns 0, and each part is E1's committed part key
    for key;
  - for each record, its checks and its printed output agree, line by line, on what the verdict rests on: every
    run IDENTICAL, both swaps at the named index and bracketed below it (by the brackets its own day measured),
    the flip at the predicted record by the predicted amount; and the box's sums name exactly the runs the output
    names;
  - the control: one comment line of the definition changed makes the judge's test skip by name.
Each record names its definition's hash. Once the tree's definition moves past round 10's record's, it is an earlier
definition's: the judge's test then SKIPS, by name, E1C-CARD-STALE (`e1c.stale`), and the gate's verdict line counts
the skip, until the day is made again. The first record has been an earlier definition's since round 5, and the
judge's test read it and skipped by that name from then until round 9; round 9's has been since round 10's
definition (`lrn_order`), and the judge's test read it and skipped by that name from then until round 10's card day.
The test of record and output reads no definition and no judge of the tree, and runs everywhere.

This file is the lead's and is NOT named test_p0_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. The record's parts and checks were written from
    the card's records on the desktop; a record with every figure changed in step, and its hash with it,
    passes. The day's ledger, the box's log and the box's sums are the evidence of the records themselves;
  - bit identity itself: it needs the records and the model's expectations, neither committed. The IDENTICAL
    lines and the checks' `identical` are held as what the day wrote, not judged again;
  - whether compare is right: its own gates are E1C's, in tests/test_e1c_*.py;
  - whether the stale record's figures would still hold under a later definition: it does not judge it then.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.e1c import e1c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = "e1-card"          # the first card day, 2026-11-26, round 3's definition and image
NINTH = "r9-records/e1"    # round 9's, 2026-12-08, v1.0's definition, round 8's image l-r8a
AGAIN = "r10-records/e1"   # round 10's, 2026-12-15, the tree's definition, img-v11a: the record judged
EARLIER = (FIRST, NINTH)
# `sha256sum` of the committed files, taken by the lead when each record was put in the tree, 2026-11-26, 2026-12-08
# and 2026-12-15.
SHA256 = {
    FIRST: {
        "card-e1.json": "f5446bc7a66e42080cc63e94abf7acd0b642fbad0c67af2e9ad4ded8124c9145",
        "compare-output.txt": "3a24810534ef13534de0b13f4d752435a89093094411e45762a32dfb5dcb2d16",
        "records-sha256.txt": "67135c9257535d619e4ec27ed7373cddaacf241b6f50978770ecd77fed41ea0b",
    },
    NINTH: {
        "card-e1.json": "c53798b58b15622a1d9d53d9242620a2197d0fa61227dda5d26df111b869c87c",
        "compare-output.txt": "74931e60e625f02e908e37b4900c48f64d2284fdcc23c02d2e71d624af75a64c",
        "records-sha256.txt": "66fd5e921f0b6e46be4176747effae3775d7bc471da5f44781fd307b9dc33753",
    },
    AGAIN: {
        "card-e1.json": "35032fc61dd32ba76b7a5ca88ad19cdf9256aa6123cb08d67b0da3579177a0d8",
        "compare-output.txt": "5449b36d87ab6cd34888172d8a3a72f9c301e0af29edb7cbc4b82ad3b38680b6",
        "records-sha256.txt": "c0fff63a2c839cc385ea64bc06de592f7cf9302fae27eb9d06e7d766e283b624",
    },
}
# The next_index reads that bracket each swap, as each day measured them (a timing of the host's, not the model's).
BRACKETS = {
    FIRST: {"blank": [1049468, 1050033], "matched": [1049776, 1050357]},
    NINTH: {"blank": [1049536, 1050055], "matched": [1049479, 1049983]},
    AGAIN: {"blank": [1049614, 1050156], "matched": [1049433, 1049942]},
}
VERDICT = ("== E1 CARD VERDICT: PASS, every record of every run the model's, every part E1's key for key, E1's "
           "judge's output byte for byte")
JUDGE_LINE = "  E1's own judge on the six card parts: its output EQUAL to docs/studies/e1/judge-output.txt, byte for byte"
FLIP = "== E1C FLIP CONTROL: SEEN, the flip reaches the records at the record predicted and the card ran the flipped set"
SWAP_AT = 2097152
STALE = "E1C-CARD-STALE"


def folder(which):
    return os.path.join(ROOT, "docs", "studies", *which.split("/"))


def data(name, which=AGAIN):
    with open(os.path.join(folder(which), name), "rb") as f:
        return f.read()


def lines(name, which=AGAIN):
    return data(name, which).decode("utf-8").rstrip("\n").split("\n")


def stale_reason(record):
    """None when the record was made under the tree's definition, else the skip's reason, by name."""
    name = e1c.stale(record)
    if name is None:
        return None
    assert name == STALE
    return "%s: the card day's record names the definition %s..., the tree's is %s...; the card's image carries " \
           "the record's definition, and the record is not judged under another" % (
               STALE, str(record.get("spec_sha256"))[:12], C.SPEC_SHA256[:12])


@pytest.mark.parametrize("which", [FIRST, NINTH, AGAIN])
def test_e1c_card_record_the_three_files_are_the_ones_each_card_day_left(which):
    for name, want in SHA256[which].items():
        assert hashlib.sha256(data(name, which)).hexdigest() == want, "%s is not the file the card day left" % name
    assert sorted(n for n in os.listdir(folder(which)) if not n.startswith(".")) == sorted(SHA256[which])
    for name in SHA256[which]:
        assert bytes([13]) not in data(name, which), name


def test_e1c_card_record_the_earlier_records_are_earlier_definitions_than_round_10s():
    """Why the judge's test reads round 10's record and not the first or round 9's: each names the definition it
    was made under, the first's earlier than round 9's and round 9's earlier than round 10's, and each earlier one
    is stale by name under the tree's. Reads no judge."""
    names = [json.loads(data("card-e1.json", which))["spec_sha256"] for which in (FIRST, NINTH, AGAIN)]
    assert all(len(h) == 64 for h in names)
    assert len(set(names)) == 3, names
    for which in EARLIER:
        assert stale_reason(json.loads(data("card-e1.json", which))) is not None, which


def test_e1c_card_record_e1s_judge_says_of_the_cards_six_parts_what_it_said_of_the_softwares(tmp_path):
    """Round 10's record's six parts, read from the card's bytes, handed to stage E1's own judge as compare hands
    them: its output is E1's committed output, byte for byte, and it returns 0; and each part is E1's committed
    part, key for key. Then the printed output's judge lines are those. Skips by name, E1C-CARD-STALE, once the
    definition has moved past the record's."""
    record = json.loads(data("card-e1.json"))
    reason = stale_reason(record)
    if reason is not None:
        pytest.skip(reason)
    parts = sorted(record["parts"], key=lambda p: p["part"])
    assert [p["part"] for p in parts] == list(range(6))
    committed = e1c.committed_parts()
    for p in parts:
        assert e1c.differing(p, committed[p["part"]]) == [], "part %d is not E1's committed part" % p["part"]
    printed, code = e1c.judge_output(parts, str(tmp_path / "judge"))
    assert e1c.against_output(printed, e1c.read_bytes(e1c.E1_OUTPUT)) is None, \
        "E1's judge no longer says of the card's parts what it said of the software's"
    assert code == 0
    out = lines("compare-output.txt")
    at = out.index(JUDGE_LINE)
    assert out[at + 1] == "  " + printed.rstrip("\n").split("\n")[-1]
    assert record["judge"] == {"code": 0, "equal": True, "first_difference": None}


@pytest.mark.parametrize("which", [FIRST, NINTH, AGAIN])
def test_e1c_card_record_the_record_and_the_printed_output_agree_on_what_the_verdict_rests_on(which):
    """Each record. Reads no definition and no judge of the tree. The record's verdict and the output's last
    line are PASS; every run the output names is IDENTICAL with its records' count; each part's check is
    identical, flags 0, the baseline the statistics'; part 5's blank stretch is the card's own; each swap's first
    new epoch is the named index and both next_index reads are below it, the reads its day measured; the flip is
    its own model run's and differs from the learned set's first at the predicted record, in the score field, by
    the predicted amount; and the box's sums name exactly the output's runs, each records.bin and report.json
    once."""
    record = json.loads(data("card-e1.json", which))
    out = lines("compare-output.txt", which)
    assert record["verdict"] == "PASS" and out[-1] == VERDICT
    assert FLIP in out and JUDGE_LINE in out
    runs = {}
    for line in out:
        m = re.match(r"^  (\S+)\s+IDENTICAL: (\d+) records, every word the model's;", line)
        if m:
            runs[m.group(1)] = int(m.group(2))
    judged = ["c%d-p%d-%s" % (c, p, s) for c in range(6) for p in range(4) for s in ("learned", "matched")]
    assert sorted(runs) == sorted(judged + ["swap-blank", "swap-matched"])
    assert all(runs[n] == 6400000 for n in judged) and runs["swap-blank"] == runs["swap-matched"] == 2 * SWAP_AT
    assert not [line for line in out if "DIFFERENT" in line and not line.startswith("the flip control")]
    for c in range(6):
        got = record["checks"][str(c)]
        assert got["identical"] and got["flags"] == 0 and got["learned_flags"] == 0
        assert got["matched_identical_to_stats"] and got["read"]
        assert got["blank_prefix_equal"] is (True if c == 5 else None), c
    for swap, bracket in sorted(BRACKETS[which].items()):
        got = record["checks"]["swap-" + swap]
        assert got["identity"]["identical"] and got["identity"]["records"] == 2 * SWAP_AT
        assert got["first_new_epoch_index"] == SWAP_AT and got["end"] == "pass"
        assert got["next_index"] == bracket and all(v < SWAP_AT for v in bracket)
        assert ("== E1C SWAP %s: IDENTICAL; the first record of the new epoch at %d, the named index %d; the swap "
                "bracketed by next_index %s; SEEN" % (swap, SWAP_AT, SWAP_AT, bracket)) in out
    flip = record["checks"]["flip"]
    first, pred = flip["against_learned"]["first"], flip["predicted"]
    assert flip["identity"]["identical"] and not flip["against_learned"]["identical"]
    assert first["record"] == pred["record"] == 35 and first["field"] == pred["field"] == "score"
    assert first["card"] - first["model"] == pred["difference"] == -7278592
    sums = [line.split("  ", 1)[1] for line in lines("records-sha256.txt", which)]
    names = sorted(judged + ["swap-blank", "swap-matched", "flip-c5-p0"])
    assert sorted(sums) == sorted(n + "/" + f for n in names for f in ("records.bin", "report.json"))


def test_e1c_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the skip above. The definition's hash is taken over its bytes, so one comment line changed
    is another definition. Under that hash the judge's test, called as it is, must skip by the name
    E1C-CARD-STALE, naming both hashes."""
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
        test_e1c_card_record_e1s_judge_says_of_the_cards_six_parts_what_it_said_of_the_softwares(None)
    reason = str(skipped.value)
    assert reason.startswith(STALE + ":") and other[:12] in reason, reason
    print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
