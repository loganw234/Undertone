"""E2C: the model's expectations of the card's runs, made on the desktop, and each of their refusals alone.

WHAT THIS HOLDS, at the small layout (tests/test_e2c_support.py):
  - an expectation of a run is the SHA-256 of the model's records whole and by blocks, their flags, the reads it holds
    and, for a learner run, its operations' outcomes, windows and margins, its end registers with lrn_reset_at, its
    updates, its resets and its edge runs; the learner's records before H are kept;
  - the parts made one at a time (learner, each held piece, the stream, then the join) are the parts made at once;
  - THE PREMISE (`join`): every held piece's samples are the continuous stream's over its frames, and every model read
    of every run is the statistics' read of the continuous stream there; each count of reads is the stream's;
  - each refusal alone, on a copy of a cases folder with one thing changed: SCRIPT_LATCH, SCRIPT_WINDOW,
    COUNTS_BY_HAND, NAMED_SET, EDGES_DIFFER, PIECE_SAMPLES, PIECE_READS, CASE_SET (a part that is not the form's).
"""
import json
import os
import shutil
import struct

import pytest

from hw.e0c import pieces as P0
from hw.e2c import e2c
from hw.e2c.errors import E2CRefusal

import test_e2c_support as S

QUIET = (lambda line: None)


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("e2c-expect"))
    lays = {"short": S.small("short"), "full": S.small("full")}
    S.cases(folder, lays)
    clean = str(tmp_path_factory.mktemp("e2c-expect-clean"))
    shutil.copytree(folder, clean, dirs_exist_ok=True)
    for form in ("short", "full"):
        e2c.expect(folder, form, out=QUIET)
    return folder, clean, lays


@pytest.fixture
def fresh(made, tmp_path):
    out = str(tmp_path / "cases")
    shutil.copytree(made[1], out)
    return out


def edit_json(path, change):
    with open(path, encoding="utf-8") as f:
        value = json.load(f)
    change(value)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f)


def test_e2c_a_learner_runs_expectation_holds_what_the_judge_reads(made):
    folder, _clean, lays = made
    exp = e2c.read_json(os.path.join(folder, "expect", "f-learner-p0.json"))
    assert exp["records"] == S.H + 64 * 48 == 11776 and len(exp["blocks"]) == 1 and exp["flags"] == 0
    assert exp["outcomes"] == [None] * 34 and len(exp["windows"]) == 34
    assert exp["margins"][7] == 2048 - lays["full"]["script"][7]["after"]
    assert exp["end"]["lrn_reset_at"] == 0 and exp["end"]["lrn_status"]["reset_named"] == 0
    assert exp["end"]["counts"] == lays["full"]["end_counts"]
    assert [(r["r"], r["made"]) for r in exp["resets"]] == [(2048, 2049), (6144, 6145)]
    assert [u["counts"] for u in exp["updates"]][3:5] == [[16, 16], [4, 4]], "the reset with update 3 clears the sums"
    assert exp["edges"]["lo"]["same"] and exp["edges"]["hi"]["same"] and exp["kept"] == lays["full"]["H"]
    assert exp["reads"]["count"] == 48 and exp["reads"]["first_index"] == lays["full"]["H"] + 63
    kept = e2c.read_bytes(os.path.join(folder, "expect", "f-learner-p0.kept.bin"))
    assert len(kept) == lays["full"]["H"] * P0.RECORD_BYTES


def test_e2c_the_parts_made_one_at_a_time_are_the_parts_made_at_once(made, tmp_path):
    folder, clean, _lays = made
    out = str(tmp_path / "parts")
    shutil.copytree(clean, out)
    for part in ("learner", "held-p0", "held-p1", "held-p2", "held-p3", "stream", "join"):
        e2c.expect(out, "full", part=part, out=QUIET)
    for name in sorted(os.listdir(os.path.join(folder, "expect"))):
        if name.startswith(("f-", "stream-full", "stats-full", "train-full", "full.json")):
            assert e2c.read_bytes(os.path.join(out, "expect", name)) == \
                e2c.read_bytes(os.path.join(folder, "expect", name)), name
    with pytest.raises(E2CRefusal) as e:
        e2c.expect(out, "full", part="held-p9", out=QUIET)
    assert e.value.name == "CASE_SET"


def test_e2c_the_premise_holds_every_piece_to_the_continuous_stream(made):
    folder, _clean, _lays = made
    for form, reads in (("short", S.M1 + 2 * S.N), ("full", S.M1 + 2 * S.N)):
        got = e2c.read_json(os.path.join(folder, "expect", "%s.json" % form))
        assert got["premise"] == "EQUAL" and got["reads"] == {"named": reads, "frozen": reads, "e1": reads}


def expect_refused(folder, form="short", part=None):
    with pytest.raises(E2CRefusal) as e:
        e2c.expect(folder, form, part=part, out=QUIET)
    return e.value


def test_e2c_an_operation_landing_on_a_latched_quantise_input_is_refused_script_latch(fresh):
    """An update at 100 sees one label-0 window and no label-1: its set is all zero, unmade, and QUANTISE_INPUT is
    latched at its finish, 356; the commit after it lands on that latch."""
    edit_json(os.path.join(fresh, "script-short.json"), lambda s: s[0].update(arg=100))
    e = expect_refused(fresh, part="learner")
    assert e.name == "SCRIPT_LATCH" and "operation 1" in e.detail


def test_e2c_outcomes_that_are_not_the_layouts_intended_are_refused_script_window(fresh):
    edit_json(os.path.join(fresh, "cases.json"), lambda c: c["forms"]["short"]["intended"].__setitem__(7, "SWAP_INDEX"))
    e = expect_refused(fresh, part="learner")
    assert e.name == "SCRIPT_WINDOW" and "s-learner" in e.detail


def test_e2c_counts_at_the_end_that_are_not_the_layouts_by_hand_are_refused_counts_by_hand(fresh):
    edit_json(os.path.join(fresh, "cases.json"),
              lambda c: c["forms"]["short"]["end_counts"].update(lrn_count0=23))
    e = expect_refused(fresh, part="learner")
    assert e.name == "COUNTS_BY_HAND" and "'lrn_count0': 24" in e.detail


def test_e2c_a_last_set_that_is_not_the_cases_named_set_is_refused_named_set(fresh):
    edit_json(os.path.join(fresh, "cases.json"), lambda c: c["forms"]["short"].update(named_sha256="0" * 64))
    e = expect_refused(fresh, part="learner")
    assert e.name == "NAMED_SET" and "0" * 64 in e.detail


def test_e2c_a_window_whose_edge_gives_another_run_is_refused_edges_differ(fresh):
    """A commit's window widened below u + F: at that lo the commit is refused UPDATE_UNFINISHED, another run."""
    edit_json(os.path.join(fresh, "cases.json"), lambda c: c["forms"]["short"]["windows"][1].__setitem__(0, 700))
    e = expect_refused(fresh, part="learner")
    assert e.name == "EDGES_DIFFER" and "its lo" in e.detail


def test_e2c_a_held_piece_seeded_without_its_offset_is_refused_piece_samples(fresh):
    lay = S.small("full")
    edit_json(os.path.join(fresh, "full", "held-p2", "piece.json"), lambda p: p.update(seed=lay["seed"]))
    for part in ("learner", "held-p0", "held-p1", "held-p2", "held-p3", "stream"):
        e2c.expect(fresh, "full", part=part, out=QUIET)
    e = expect_refused(fresh, form="full", part="join")
    assert e.name == "PIECE_SAMPLES" and "f-learner-p2" in e.detail


def test_e2c_a_statistics_read_the_model_does_not_give_is_refused_piece_reads(fresh):
    for part in ("learner", "held-p0", "stream"):
        e2c.expect(fresh, "short", part=part, out=QUIET)
    path = os.path.join(fresh, "expect", "stats-short-e1.bin")
    data = bytearray(e2c.read_bytes(path))
    struct.pack_into("<q", data, 8 * 9, struct.unpack_from("<q", data, 8 * 9)[0] - 1)
    e2c.write_bytes(path, bytes(data))
    e = expect_refused(fresh, part="join")
    assert e.name == "PIECE_READS" and "s-e1" in e.detail and "read 9" in e.detail
