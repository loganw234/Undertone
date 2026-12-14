"""The full run of E2W, the colour try's stream for the learner that whitens at order 2, in software, held: its
committed part is still that part, and the committed verdict is what the tree's own judge says of it.

The run was the lead's, on 2026-12-14: the 245 recordings from 12:36:44 to 12:37:37, the part from them to 12:41:18
and the judge to 12:41:19, one process, beside E1W's and E3W's full runs, from a detached worktree clean at r10's
4f2a80f, under round 10's definition (2f704b5f...). The seed, the injection set and the recordings' hashes
(vectors/ew/) and the prediction (docs/model/ew.md) were fixed before it (docs/studies/E2W-software.md). The gate cannot
make it again. What a reader has is two committed files under docs/studies/e2w/: the part the run wrote, and what the
judge printed for it. If the part is changed afterwards, or the judge is, the page's figures no longer follow from the
tree, and nothing would notice.

So this test holds two things, as tests/test_e2k_full_run.py does for E2K. The part has the SHA-256 it had when the
run ended; the judge's output has the hash of the committed bytes, which are the judge's lines of the run's log with
each line end made a line feed (the log was a redirect on Windows). And the judge of the tree as it stands,
`judge_parts` of tests/test_ew_judge.py for the stage e2w, run on the committed part, prints the committed output, byte
for byte, and returns 0: or, once the definition has changed, refuses the part for that reason alone, and then THIS
TEST SKIPS, by name, E2W-RECORD-STALE. A skip is named and counted on the gate's verdict line, and fails the gate
under --require-all. The control changes one comment line of the definition and requires that skip.

This file is NOT named test_p0_*: it imports the parcel's judge.

What it cannot see:
  - whether the part is what a run on its seed and recordings gives: no part is run here, and the recordings are not
    in the tree. A part with every figure changed in step, and both hashes changed with it, passes;
  - a field of the part that the judge does not read, changed with the hashes remade: a byte moved in `noise_sha256`
    so passed both tests (a plant in a scratch copy, 2026-12-14);
  - whether the run came after the seed, the injection set, the recordings and the prediction were fixed: no file
    carries that; the commits and the ledgers do;
  - whether the judge is right: it holds that the judge has not changed what it says of this part. The judge's own
    clauses and paths are the parcel's, in tests/test_ew_judge.py.
"""
import contextlib
import hashlib
import io
import json
import os

import pytest

import test_ew_judge as EJ
from spec import constants as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "e2w")
STAGE = "e2w"
PART = "ew-e2w-part.json"
OUTPUT = "judge-output.txt"
# `sha256sum` of the committed files, taken when they were put in the tree, 2026-12-14: the part as the run wrote it
# at 4f2a80f, under round 10's definition (2f704b5f...), equal to the run's own parts.sha256; the output the judge's
# 32 lines of the run's log, e2w.log, with their line ends LF (each ended CR LF there).
SHA256 = {
    "ew-e2w-part.json": "e07dd496f32726b56470e1193849a5f953ab6baac3578aea833033ef18b9d4f3",
    "judge-output.txt": "33cc5dbe9cbb7ec31c115f61cd997dfc28d7e43d3d9dca91e69eaf583b4dfe0a",
}
VERDICT = "== E2W SOFTWARE VERDICT: PASS"
FAIL = "== E2W SOFTWARE VERDICT: FAIL"
STATED = "  the parts against the experiment as stated: "
STALE = "E2W-RECORD-STALE"


def data(name):
    with open(os.path.join(FOLDER, name), "rb") as f:
        return f.read()


def judged(paths):
    """What the tree's judge prints for these parts, and what it returns."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = EJ.judge_parts(STAGE, list(paths))
    return out.getvalue(), code


def test_e2w_full_run_the_two_files_are_the_ones_the_run_left():
    for name, want in SHA256.items():
        assert hashlib.sha256(data(name)).hexdigest() == want, "%s is not the file the full run left" % name
    assert sorted(n for n in os.listdir(FOLDER) if not n.startswith(".")) == sorted(SHA256)
    for name in SHA256:
        assert bytes([13]) not in data(name), name


def the_committed_record_against(spec_sha256):
    """None when the part was run under `spec_sha256` and the tree's judge prints the committed output for it. The
    skip's reason when it was run under another and the judge refuses it for that alone. Fails on anything else."""
    committed = data(OUTPUT).decode("utf-8").rstrip("\n").split("\n")
    assert committed[-1] == VERDICT
    named = [line for line in committed if line.startswith("  THE REPORTED MODEL, named before the run")]
    assert len(named) == 1 and "the whitening learner's set at t = 43, order 2" in named[0], named
    assert "found 18767 of 50000, 0.37534" in named[0], named
    held = [line for line in committed if line.startswith("  V") and line[3:4].isdigit()]
    assert [line[:9] for line in held] == ["  V1 HELD", "  V2 HELD", "  V3 HELD", "  V4 HELD", "  V5 HELD"], held
    assert any("(V6, reported; 0 of 9 of the whitening learner's points unmade)" in line for line in committed)
    part = json.loads(data(PART))
    assert part["seed"] == 2026121002 and part["name"] == "full" and part["stage"] == STAGE and part["order"] == 2
    printed, code = judged([os.path.join(FOLDER, PART)])
    if part["spec_sha256"] == spec_sha256:
        assert code == 0
        assert printed.encode("utf-8") == data(OUTPUT), "the judge no longer prints the committed output for the part"
        return None
    lines = printed.rstrip("\n").split("\n")
    new = [line for line in lines if line not in committed]
    gone = [line for line in committed if line not in lines]
    assert code != 0 and lines[-1] == FAIL, lines[-3:]
    # three lines new: the experiment not as stated, the one reason (the hash), and the FAIL; two gone
    assert len(new) == 3 and new[0] == STATED + "NOT AS STATED" and new[2] == FAIL, new
    assert new[1].startswith("    part full: spec_sha256 is '%s" % part["spec_sha256"][:8]), new
    assert gone == [STATED + "as stated", VERDICT], gone
    return ("%s: the full run of E2W was made under the definition %s..., and this tree's is %s...; the judge refuses "
            "its part for that alone, so docs/studies/E2W-software.md's figures are an earlier definition's until the "
            "run is made again" % (STALE, part["spec_sha256"][:12], spec_sha256[:12]))


def test_e2w_full_run_the_trees_judge_says_of_the_committed_part_what_the_committed_output_says():
    """The definition is the one the part was run under: the judge prints the committed output, byte for byte, and
    returns 0. The definition has changed since: the judge must refuse, for that reason ALONE, and this test then
    skips by name, E2W-RECORD-STALE. The control is the last test of this file."""
    reason = the_committed_record_against(C.SPEC_SHA256)
    if reason is not None:
        pytest.skip(reason)


def test_e2w_full_run_a_part_changed_by_one_count_is_seen(tmp_path):
    """One injection fewer found by the reported model, the whitening learner's set at t = 43: the part's hash is
    another, and the judge no longer prints the committed output."""
    text = data(PART).decode("utf-8")
    assert text.count('"found": 18767') == 1
    changed = text.replace('"found": 18767', '"found": 18766', 1).encode("utf-8")
    assert hashlib.sha256(changed).hexdigest() != SHA256[PART]
    p = tmp_path / PART
    p.write_bytes(changed)
    printed, _code = judged([str(p)])
    assert printed.encode("utf-8") != data(OUTPUT)
    print("CONTROL the full run of E2W, one count changed: the judge's last line is %r"
          % printed.rstrip("\n").split("\n")[-1])


def test_e2w_full_run_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the skip. One comment line of the definition changed is another definition to the judge. Under
    that hash THE TEST ABOVE, called as it is, must skip, by the name E2W-RECORD-STALE, and for the judge's refusal on
    the hash alone."""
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
        test_e2w_full_run_the_trees_judge_says_of_the_committed_part_what_the_committed_output_says()
    reason = str(skipped.value)
    assert reason.startswith(STALE + ":") and other[:12] in reason, reason
    print("CONTROL the full run of E2W under a definition with one comment line changed: %s" % reason[:120])
