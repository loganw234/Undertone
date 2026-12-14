"""The full run of E3W, stage E3 on real seismic noise for the learner that whitens, in software, held: its committed
parts are still those parts, and the committed verdict is what the tree's own judge says of them.

The run was the lead's, on 2026-12-14: four parts, one a station at the station's committed order
(vectors/e3w/order.json), one after another in one process from 12:36:44 to 12:57:22, and the judge to 12:57:23,
beside E1W's and E2W's full runs, from a detached worktree clean at r10's 4f2a80f, under round 10's definition
(2f704b5f...), on E3's recordings, each held to its SHA-256 in vectors/e3s/blocks.json. The order, the injection sets,
the seeds and the prediction (vectors/e3w/) were committed before it (docs/studies/E3W-software.md). The gate cannot
make it again: the recordings are not in the tree. What a reader has is five committed files under docs/studies/e3w/:
the four parts the run wrote, and what the judge printed for them. If a part is changed afterwards, or the judge is,
the page's figures no longer follow from the tree, and nothing would notice.

So this test holds two things, as tests/test_e3_full_run.py does for E3. Each part has the SHA-256 it had when the run
ended; the judge's output has the hash of the committed bytes, which are the judge's lines of the run's log with each
line end made a line feed (the log was a redirect on Windows). And the judge of the tree as it stands, `judge_parts`
of tests/test_e3w_experiment.py, run on the committed parts, prints the committed output, byte for byte, and returns 0:
or, once the definition has changed, refuses each part for that reason alone, and then THIS TEST SKIPS, by name,
E3W-RECORD-STALE. A skip is named and counted on the gate's verdict line, and fails the gate under --require-all. The
control changes one comment line of the definition and requires that skip.

The parts hold the seeds their judge drew, which are E3W's; the seed guard of tests/test_e3w_prediction.py counts
docs/studies/e3w/ among E3W's own files for that reason.

This file is NOT named test_p0_*: it imports the parcel's script.

What it cannot see:
  - whether a part is what a run on its recordings gives: no part is run here, and the recordings are not in the
    tree. A part with every figure changed in step, and its hash and the output's changed with it, passes;
  - whether the run came after the order, the injection sets and the prediction were committed: the commits and the
    ledgers carry that, and E3W's own tests hold the order file and the prediction;
  - whether the judge is right: it holds that the judge has not changed what it says of these parts. The judge's own
    gates are the parcel's, in tests/test_e3w_experiment.py.
"""
import contextlib
import hashlib
import io
import json
import os

import pytest

import test_e3w_experiment as E3W
from spec import constants as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "e3w")
STATIONS = ("MPP", "CDM", "HDH", "SRN")
ORDERS = (2, 1, 1, 1)
PARTS = ["e3w-%s-part.json" % s for s in STATIONS]
OUTPUT = "judge-output.txt"
# `sha256sum` of the committed files, taken when they were put in the tree, 2026-12-14: the parts as the run wrote them
# at 4f2a80f, under round 10's definition (2f704b5f...), each equal to the run's own parts.sha256; the output the
# judge's 115 lines of the run's log, e3w.log, with their line ends LF (each ended CR LF there).
SHA256 = {
    "e3w-MPP-part.json": "7f9c07454dcee211c8e6f12a9b0da12f15acbb5684418b521460f850fb94563c",
    "e3w-CDM-part.json": "cb76b3db2ba400a49677e5eb4c71d66c43e01e6027444379d6df82280bd871b9",
    "e3w-HDH-part.json": "f89b3b37734ba3f68a7fa726445a2ec011ec8973a6f9def9b1b0b0e9fd54bd08",
    "e3w-SRN-part.json": "52a91b2991271708f31f3464800b1da568a1018a3cf5f063c9a463a65011871f",
    "judge-output.txt": "0f8861247082bf9dd059ca56f38bf6ac70b3b9dc25ed983b187d84bc06b684ce",
}
VERDICT = "== E3W SOFTWARE: the experiment held at every station"
NOT_HELD = "== E3W SOFTWARE: NOT HELD at every station"
READINGS = ("  THE REPORTED READINGS, the named model against the matched filter at every station: "
            "MPP REACHES, CDM AHEAD, HDH SHORT, SRN SHORT")
STALE = "E3W-RECORD-STALE"


def data(name):
    with open(os.path.join(FOLDER, name), "rb") as f:
        return f.read()


def judged(paths):
    """What the tree's judge prints for these parts, and what it returns."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = E3W.judge_parts(list(paths))
    return out.getvalue(), code


def test_e3w_full_run_the_five_files_are_the_ones_the_run_left():
    for name, want in SHA256.items():
        assert hashlib.sha256(data(name)).hexdigest() == want, "%s is not the file the full run left" % name
    assert sorted(n for n in os.listdir(FOLDER) if not n.startswith(".")) == sorted(SHA256)
    for name in SHA256:
        assert bytes([13]) not in data(name), name


def the_committed_record_against(spec_sha256):
    """None when the parts were run under `spec_sha256` and the tree's judge prints the committed output for them. The
    skip's reason when they were run under another and the judge refuses each for that alone. Fails on anything else."""
    committed = data(OUTPUT).decode("utf-8").rstrip("\n").split("\n")
    assert committed[-1] == VERDICT and READINGS in committed
    parts = [json.loads(data(p)) for p in PARTS]
    assert [p["station"] for p in parts] == list(STATIONS)
    assert tuple(p["order"] for p in parts) == ORDERS
    run_under = set(p["spec_sha256"] for p in parts)
    assert len(run_under) == 1, "the four parts were run under %d definitions" % len(run_under)
    under = run_under.pop()
    printed, code = judged([os.path.join(FOLDER, p) for p in PARTS])
    if under == spec_sha256:
        assert code == 0
        assert printed.encode("utf-8") == data(OUTPUT), "the judge no longer prints the committed output for the parts"
        return None
    lines = printed.rstrip("\n").split("\n")
    new = [line for line in lines if line not in committed]
    gone = [line for line in committed if line not in lines]
    assert code != 0 and lines[-1] == NOT_HELD, lines[-3:]
    headers = [line for line in committed if line.endswith("; held: yes")]
    assert len(headers) == 4
    # each station's header now NOT held, one reason a station (the hash), and the verdict NOT HELD; nothing else
    want_new = sorted([h[:-len("yes")] + "NO" for h in headers] +
                      ["    NOT AS STATED: part %s: spec_sha256 is %r, the experiment's is %r" % (s, under, spec_sha256)
                       for s in STATIONS] + [NOT_HELD])
    assert sorted(new) == want_new, new
    assert sorted(gone) == sorted(headers + [VERDICT]), gone
    return ("%s: the full run of E3W was made under the definition %s..., and this tree's is %s...; the judge refuses "
            "its parts for that alone, so docs/studies/E3W-software.md's figures are an earlier definition's until the "
            "run is made again" % (STALE, under[:12], spec_sha256[:12]))


def test_e3w_full_run_the_trees_judge_says_of_the_committed_parts_what_the_committed_output_says():
    """The definition is the one the parts were run under: the judge prints the committed output, byte for byte, and
    returns 0. The definition has changed since: the judge must refuse, for that reason ALONE, and this test then
    skips by name, E3W-RECORD-STALE. The control is the last test of this file."""
    reason = the_committed_record_against(C.SPEC_SHA256)
    if reason is not None:
        pytest.skip(reason)


def test_e3w_full_run_a_part_changed_by_one_count_is_seen(tmp_path):
    """One injection fewer found by HDH's named model: the part's hash is another, and the judge no longer prints the
    committed output."""
    text = data("e3w-HDH-part.json").decode("utf-8")
    assert text.count('"found": 8933') == 1
    changed = text.replace('"found": 8933', '"found": 8932', 1).encode("utf-8")
    assert hashlib.sha256(changed).hexdigest() != SHA256["e3w-HDH-part.json"]
    paths = []
    for p in PARTS:
        q = tmp_path / p
        q.write_bytes(changed if p == "e3w-HDH-part.json" else data(p))
        paths.append(str(q))
    printed, _code = judged(paths)
    assert printed.encode("utf-8") != data(OUTPUT)
    print("CONTROL the full run of E3W, one count changed: the judge's last line is %r"
          % printed.rstrip("\n").split("\n")[-1])


def test_e3w_full_run_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the skip. One comment line of the definition changed is another definition to the judge.
    Under that hash THE TEST ABOVE, called as it is, must skip, by the name E3W-RECORD-STALE, and for the judge's
    refusal on the hash alone."""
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
        test_e3w_full_run_the_trees_judge_says_of_the_committed_parts_what_the_committed_output_says()
    reason = str(skipped.value)
    assert reason.startswith(STALE + ":") and other[:12] in reason, reason
    print("CONTROL the full run of E3W under a definition with one comment line changed: %s" % reason[:120])
