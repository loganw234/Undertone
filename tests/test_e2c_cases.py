"""E2C: the card's cases of both forms, made from a layout, and each refusal of `cases` by its name.

WHAT THIS HOLDS:
  - at E2F's stated forms, without a run: each form's runs, first frames, frames, truth fed and records' bytes as
    docs/host/e2c.md section 4 states them, and the learner's and the held-out pieces E2F's own cut
    (test_e2f_cut.card_pieces);
  - at the small layout (tests/test_e2c_support.py):
    - each form's runs in the card day's order, their cases, blobs, epochs and scripts, as order-<form>.txt writes
      them and `read_order` and the box read them;
    - each piece's first frame, frames, seed (hw/e0c/pieces.py's seed_at of its first frame) and truth;
    - cases.json's figures: frames, the records' bytes, the truth fed, and the free space the box needs, 5 x 10^9
      bytes and the records with a quarter more, computed in bytes;
    - the named set made from [0, H), held to the software part's, and that part kept for the judge;
    - each refusal alone: CASE_SET, SCRIPT_WINDOW, NAMED_SET (another set, and no part), PIECE_CUT (a bound off the
      grid), PIECE_LENGTH (the learner's piece past one segment), PIECE_SET (schedules that do not join back).
"""
import copy
import os

import pytest

from hw.e0c import pieces as P0
from hw.e2c import e2c
from hw.e2c.errors import E2CRefusal

import test_e2f_cut as FC
import test_e2f_drift as F
import test_e2c_support as S


@pytest.fixture(scope="module")
def made(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("e2c-cases"))
    lays = {"short": S.small("short"), "full": S.small("full")}
    runs = S.cases(folder, lays)
    return folder, lays, runs


def test_e2c_the_cards_cases_are_e2fs_forms_as_section_4_states():
    lays = e2c.stated_layouts()
    figures = {}
    for form, lay in lays.items():
        learner, held = e2c.pieces_of(lay)
        mine, theirs = e2c.schedules_of(lay, learner, held)
        cut = FC.card_pieces(F.plan(form))
        assert [(p.first, p.frames) for p in held] == [(p.first, p.frames) for p in cut["host_loaded"]], form
        assert [(learner.first, learner.frames)] + [(p.first, p.frames) for p in held[1:]] == \
            [(p.first, p.frames) for p in cut["learner"]], form
        truth = dict([("%s/learner" % form, len(mine))] + [("%s/held-p%d" % (form, p.number), len(s))
                                                            for p, s in zip(held, theirs)])
        runs = e2c.runs_of(lay, held)
        figures[form] = {"runs": [(r["name"], r["first"], r["frames"], r["blob"], r["epoch"], truth[r["case"]])
                                  for r in runs],
                         "frames": sum(r["frames"] for r in runs), "bytes": 21 * sum(r["frames"] for r in runs),
                         "truth": sum(truth[r["case"]] for r in runs)}
    assert figures["short"]["runs"] == [("s-learner", 0, 1302528, "frozen.blob", 0, 6048),
                                        ("s-frozen", 278528, 1024000, "frozen.blob", 0, 4000),
                                        ("s-e1", 278528, 1024000, "e1.blob", 0, 4000),
                                        ("s-moved", 0, 1302528, "frozen.blob", 0, 6048)]
    assert (figures["short"]["frames"], figures["short"]["bytes"]) == (4653056, 97714176)
    assert figures["full"]["runs"][:4] == [("f-learner-p0", 0, 6678528, "frozen.blob", 0, 2048),
                                           ("f-learner-p1", 6678528, 6400000, "named-full.blob", 16, 0),
                                           ("f-learner-p2", 13078528, 6400000, "named-full.blob", 16, 50000),
                                           ("f-learner-p3", 19478528, 6400000, "named-full.blob", 16, 50000)]
    assert figures["full"]["runs"][4:] == [("f-%s-p%d" % (m, q), first, 6400000, "%s.blob" % m, 0, t)
                                           for m in ("frozen", "e1")
                                           for q, (first, t) in enumerate(((278528, 0), (6678528, 0),
                                                                           (13078528, 50000), (19478528, 50000)))]
    assert (figures["full"]["frames"], figures["full"]["bytes"]) == (77078528, 1618649088)
    assert figures["short"]["truth"] == 20096 and figures["full"]["truth"] == 302048
    assert 6678528 * 32 + 3968 == 213716864 and 6678528 < P0.MOST_FRAMES
    assert 5 * 10 ** 9 + 1618649088 * 5 // 4 == 7023311360
    print("E2C the cases: short %r; full %r" % ((figures["short"]["frames"], figures["short"]["bytes"],
                                                 figures["short"]["truth"]),
                                                (figures["full"]["frames"], figures["full"]["bytes"],
                                                 figures["full"]["truth"])))


def test_e2c_each_forms_runs_are_in_the_days_order_with_their_blobs_epochs_and_scripts(made):
    folder, _lays, runs = made
    assert [r["name"] for r in e2c.read_order(folder, "short")] == ["s-learner", "s-frozen", "s-e1", "s-moved"]
    assert [r["name"] for r in e2c.read_order(folder, "full")] == \
        ["f-learner-p0", "f-learner-p1", "f-learner-p2", "f-learner-p3", "f-frozen-p0", "f-frozen-p1", "f-frozen-p2",
         "f-frozen-p3", "f-e1-p0", "f-e1-p1", "f-e1-p2", "f-e1-p3"]
    full = dict((r["name"], r) for r in e2c.read_order(folder, "full"))
    assert full["f-learner-p0"] == {"name": "f-learner-p0", "case": "full/learner", "blob": "frozen.blob", "epoch": 0,
                                    "learn": True, "script": "script-full.json"}
    assert full["f-learner-p2"] == {"name": "f-learner-p2", "case": "full/held-p2", "blob": "named-full.blob",
                                    "epoch": 16, "learn": False, "script": "-"}
    assert full["f-e1-p0"]["case"] == "full/held-p0" and full["f-e1-p0"]["blob"] == "e1.blob"
    short = dict((r["name"], r) for r in e2c.read_order(folder, "short"))
    assert short["s-moved"]["script"] == "script-short-moved.json" and short["s-frozen"]["case"] == "short/held-p0"
    assert [e2c.model_of(r) for r in e2c.read_order(folder, "short")] == ["named", "frozen", "e1", None]


def test_e2c_each_piece_is_its_first_frame_its_frames_its_seed_and_its_truth(made):
    folder, lays, _runs = made
    want = {"full/learner": (0, 11776, 64), "full/held-p0": (8704, 3072, 0), "full/held-p1": (11776, 3072, 0),
            "full/held-p2": (14848, 512, 4), "full/held-p3": (15360, 512, 4), "short/learner": (0, 15872, 72),
            "short/held-p0": (8704, 7168, 8)}
    for case, (first, frames, truth) in want.items():
        piece = e2c.read_json(os.path.join(folder, case, "piece.json"))
        sched = e2c.read_json(os.path.join(folder, case, "schedule.json"))
        assert (piece["first"], piece["frames"], piece["truth"], len(sched)) == (first, frames, truth, truth), case
        assert piece["seed"] == P0.seed_at(lays[case.split("/")[0]]["seed"], first, 1), case
    held = e2c.read_json(os.path.join(folder, "full", "held-p2", "schedule.json"))
    assert held[0]["index"] == 64 and held[-1]["index"] == 64 + 128 * 3


def test_e2c_cases_json_states_the_frames_bytes_truth_and_the_boxs_need_in_bytes(made):
    folder, _lays, runs = made
    got = e2c.read_json(os.path.join(folder, "cases.json"))
    assert got["record_bytes"] == 21
    short, full = got["forms"]["short"], got["forms"]["full"]
    assert short["frames"] == 15872 * 2 + 7168 * 2 and full["frames"] == 11776 + (3072 + 512 + 512) + 2 * 7168
    assert short["records_bytes"] == short["frames"] * 21 and full["records_bytes"] == full["frames"] * 21
    assert short["truth"] == 72 + 8 + 8 + 72 and full["truth"] == 64 + (0 + 4 + 4) + 2 * (0 + 0 + 4 + 4)
    for form in (short, full):
        assert form["box_needs_bytes"] == 5 * 10 ** 9 + form["records_bytes"] * 5 // 4
    assert short["named_sha256"] != full["named_sha256"], "the two forms' seeds make two sets"
    assert full["runs"] == [r["name"] for r in runs["full"]]


def test_e2c_the_named_set_is_the_learners_last_set_held_to_the_software_parts_and_that_part_kept(made, tmp_path):
    folder, lays, _runs = made
    named = e2c.read_bytes(os.path.join(folder, "named-full.blob"))
    assert named == e2c.named_set(lays["full"])
    kept = e2c.read_json(os.path.join(folder, "software-full.json"))
    assert e2c.named_of(kept) == e2c.blob_hash(named) == e2c.form_info(folder, "full")["named_sha256"]
    other = copy.deepcopy(kept)
    F.find(other, F.MODEL, 8)["blob_sha256"] = "0" * 64
    with pytest.raises(E2CRefusal) as e:
        e2c.cases(str(tmp_path / "a"), {"full": lays["full"]}, {"full": other})
    assert e.value.name == "NAMED_SET" and "0" * 64 in e.value.detail
    with pytest.raises(E2CRefusal) as e:
        e2c.cases(str(tmp_path / "b"), {"full": lays["full"]}, {})
    assert e.value.name == "NAMED_SET" and "no software part" in e.value.detail


def test_e2c_one_forms_cases_made_after_the_others_keep_the_others(made, tmp_path):
    folder, lays, _runs = made
    out = str(tmp_path / "two")
    software = dict((f, e2c.read_json(os.path.join(folder, "software-%s.json" % f))) for f in ("short", "full"))
    e2c.cases(out, {"short": lays["short"]}, software)
    e2c.cases(out, {"full": lays["full"]}, software)
    assert sorted(e2c.read_json(os.path.join(out, "cases.json"))["forms"]) == ["full", "short"]


def refused(tmp_path, lay, form=None):
    form = form or lay["form"]
    with pytest.raises(E2CRefusal) as e:
        e2c.cases(str(tmp_path / "x"), {form: lay}, {})
    return e.value


def test_e2c_a_layout_that_is_not_one_forms_is_refused_case_set(tmp_path):
    lay = S.small("full")
    del lay["probe"]
    assert refused(tmp_path, lay).name == "CASE_SET"
    assert refused(tmp_path, S.small("full"), form="short").name == "CASE_SET"
    lay = S.small("full")
    lay["taps"] = 128
    assert refused(tmp_path, lay).name == "CASE_SET"
    lay = S.small("full")
    lay["script"][5] = dict(lay["script"][5], op="write_shadow")
    assert refused(tmp_path, lay).name == "CASE_SET"
    lay = S.small("full")
    lay["moved"] = S.small("short")["moved"]
    assert refused(tmp_path, lay).name == "CASE_SET", "the moved control is the short form's"


def test_e2c_an_after_outside_its_window_is_refused_script_window(tmp_path):
    for k, delta in ((1, -100), (2, 200), (7, 200)):          # a commit early, an update late, a reset late
        lay = S.small("full")
        lay["script"][k] = dict(lay["script"][k], after=lay["script"][k]["after"] + delta)
        if delta > 0:
            for j in range(k + 1, len(lay["script"])):
                lay["script"][j] = dict(lay["script"][j], after=max(lay["script"][j]["after"], lay["script"][k]["after"]))
        e = refused(tmp_path, lay)
        assert e.name == "SCRIPT_WINDOW" and "operation %d" % k in e.detail, (k, e)


def test_e2c_a_bound_off_the_grid_is_refused_piece_cut(tmp_path):
    lay = S.small("full")
    lay["bounds"] = [lay["H"], lay["H"] + 64 * 48 + 32, lay["B"], lay["B"] + 512]
    assert refused(tmp_path, lay).name == "PIECE_CUT"


def test_e2c_a_learners_piece_past_one_segment_is_refused_piece_length():
    lay = S.small("full")
    end = lay["H"] + 64 * 131070                               # the first held piece fits a segment exactly
    lay["L"] = end + 64
    lay["B"] = end
    lay["bounds"] = [lay["H"], end]
    with pytest.raises(E2CRefusal) as e:
        e2c.pieces_of(lay)
    assert e.value.name == "PIECE_LENGTH" and str(end) in e.value.detail and end > P0.MOST_FRAMES


def test_e2c_schedules_that_do_not_join_back_are_refused_piece_set():
    """A record past the stream's end lies in no piece: the pieces' schedules put back miss it."""
    lay = S.small("full")
    learner, held = e2c.pieces_of(lay)
    mine, theirs = e2c.schedules_of(lay, learner, held)
    assert len(mine) + sum(len(s) for s in theirs[1:]) == len(lay["schedule"])
    broken = copy.deepcopy(lay)
    broken["schedule"].append({"index": lay["L"] + 64, "pulse_id": 1, "amplitude_num": 1, "amplitude_den": 1})
    with pytest.raises(E2CRefusal) as e:
        e2c.schedules_of(broken, learner, held)
    assert e.value.name == "PIECE_SET"
