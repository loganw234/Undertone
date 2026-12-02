"""E3C: the model's expectations, made on the desktop before the card runs (hw/e3c/e3c.py expect).

On the tiny day: every run's expectation holds its records' SHA-256 whole and a block at a time, one a recording, its
reads and head, and its replay's payloads' SHA-256, which are the replay list's; the training stretch through the blank
core scores 0 everywhere, its blocks the rows'; and THE PREMISE: every model read is the statistics' read of the same
samples, and E3's own `evaluate` on the model's pieces equals E3's own `measure` and `evaluate` of the continuous stream,
key for key. Then each refusal alone, in a copy of the cases: a model read changed (PIECE_READS, after the premise is
written false); a learned.blob that is not the set trained again (LEARNED_SET); a replay list whose hash is not the
recording's (RECORDING_SET); a piece.json moved (PIECE_SET); and a reference with one key changed, DIFFERS naming it.
"""
import json
import os
import shutil

import pytest

from hw.e0c import pieces as P0
from hw.e3c import e3c
from hw.e3c.errors import E3CRefusal

import test_e3c_support as S


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def copy(tmp_path):
    out = os.path.join(str(tmp_path), "cases")
    shutil.copytree(S.day()["folder"], out)
    return out


def test_e3c_each_runs_expectation_and_the_training_stretch_are_what_the_card_is_held_to():
    d = S.day()
    folder = d["folder"]
    for q in range(4):
        rep = read(os.path.join(folder, "TA", "p%d" % q, "replay.json"))
        for which in ("learned", "matched"):
            e = read(os.path.join(folder, "expect", "TA-p%d-%s.json" % (q, which)))
            assert (e["records"], e["frames"], e["block"], len(e["blocks"]), e["flags"]) == (16384, 16384, 1024, 16, 0)
            assert e["replay_sha256"] == [x["payload_sha256"] for x in rep["recordings"]]
            with open(os.path.join(folder, "expect", "TA-p%d-%s.reads" % (q, which)), "rb") as f:
                reads = f.read()
            assert len(reads) == 256 * 21 and [P0.RECORD.unpack_from(reads, 21 * k)[0] for k in range(256)] == \
                [63 + 64 * k for k in range(256)]
            assert e["epoch"] == (1 if which == "learned" else 0)
    t = read(os.path.join(folder, "expect", "TA-train.json"))
    assert t["scores_not_zero_while_blank"] == 0 and t["flags"] == 0
    assert t["training_sha256"] == [r["payload_sha256"] for r in d["spec"]["rows"][:4]]
    assert all(t[k] == d["refs"]["TA"][k] for k in e3c.LEARNED_KEYS)


def test_e3c_the_premise_the_model_in_pieces_is_e3s_continuous_part_key_for_key():
    d = S.day()
    s = read(os.path.join(d["folder"], "expect", "TA.json"))
    assert s["premise"] == {"matched_reads_are_statistics": True, "learned_scores_are_statistics": True,
                            "against_reference": [], "equal": True}
    assert s["model_part"] == d["refs"]["TA"]
    assert s["model_part"]["blocks_sha256"] == [r["payload_sha256"] for r in d["spec"]["rows"]]


def test_e3c_the_short_forms_control_is_predicted_from_the_models_own_two_runs():
    d = S.day()
    e = read(os.path.join(d["folder"], "expect", "s-swapped.json"))
    pred = e["predicted"]
    assert e["against"] == "s-ordered" and pred["field"] == "score" and pred["swapped"] != pred["ordered"]
    with open(os.path.join(d["folder"], "expect", "s-swapped.records"), "rb") as f:
        swapped = f.read()
    with open(os.path.join(d["folder"], "expect", "s-ordered.records"), "rb") as f:
        ordered = f.read()
    r = pred["record"]
    assert swapped[:21 * r] == ordered[:21 * r] and swapped[21 * r:21 * (r + 1)] != ordered[21 * r:21 * (r + 1)]
    assert len(swapped) == len(ordered) == 2048 * 21


def test_e3c_each_refusal_of_expect_alone(tmp_path):
    d = S.day()
    folder = copy(tmp_path)
    path = os.path.join(folder, "expect", "TA-p2-matched.reads")
    with open(path, "rb") as f:
        kept = f.read()
    rec = list(P0.RECORD.unpack_from(kept, 21 * 7))
    rec[3] += 1
    with open(path, "wb") as f:
        f.write(kept[:21 * 7] + P0.RECORD.pack(*rec) + kept[21 * 8:])
    with S.floor(), pytest.raises(E3CRefusal) as e:
        e3c.expect_join(folder, "TA", d["refs"]["TA"])
    assert e.value.name == "PIECE_READS"
    premise = read(os.path.join(folder, "expect", "TA.json"))["premise"]
    assert premise["matched_reads_are_statistics"] is False and premise["equal"] is False
    with open(path, "wb") as f:
        f.write(kept)
    other = dict(d["refs"]["TA"], found=d["refs"]["TA"]["found"] + 1)
    with S.floor():
        s = e3c.expect_join(folder, "TA", other)
    assert s["premise"]["against_reference"] == ["found"] and s["premise"]["equal"] is False
    blob = os.path.join(folder, "TA", "learned.blob")
    with open(blob, "rb") as f:
        kept_blob = f.read()
    shutil.copyfile(os.path.join(folder, "matched.blob"), blob)
    with pytest.raises(E3CRefusal) as e:
        e3c.expect_train(folder, d["data"], "TA")
    assert e.value.name == "LEARNED_SET"
    with open(blob, "wb") as f:
        f.write(kept_blob)
    rep = os.path.join(folder, "TA", "p1", "replay.json")
    r = read(rep)
    r["recordings"][4]["payload_sha256"] = r["recordings"][5]["payload_sha256"]
    with open(rep, "w", encoding="utf-8") as f:
        json.dump(r, f)
    with pytest.raises(E3CRefusal) as e:
        e3c.expect_piece(folder, d["data"], "TA", 1)
    assert e.value.name == "RECORDING_SET"
    pc = os.path.join(folder, "TA", "p3", "piece.json")
    p = read(pc)
    with open(pc, "w", encoding="utf-8") as f:
        json.dump(dict(p, first=p["first"] + 1024), f)
    with S.floor(), pytest.raises(E3CRefusal) as e:
        e3c.expect_join(folder, "TA", d["refs"]["TA"])
    assert e.value.name == "PIECE_SET"
