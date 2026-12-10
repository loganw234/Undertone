"""E3W's stream and the card's cut (round 10, parcel E3W; hw/e3w/cut.py; docs/model/e3w.md, "The learner's run";
docs/host/e3w.md, "The cut").

Held here, from the committed vectors alone (the recordings are not in the tree):
  - each station's stream: training blocks 96 to 127, calibration block 15, held-out blocks 0 to 399, 433 recordings,
    each blocks.json's row; E, c, H and L;
  - its schedule: 16,384 training records and 102,400 held-out injections, and every one of them, moved back to E3S's
    stream, is E3S's committed injection set's record there (by E3S's own arithmetic, docs/studies/e3/e3sets.py, and
    its digest held to vectors/e3s/injection_sets.json); none in the gap;
  - the pieces: the learner's 7,864,320 frames and p0 to p3, each whole recordings, each under one segment beside its
    replay, their schedules joining back, their replay lists tiling them, their read places the held-out stretch's;
  - the runs: twelve a station, 48, the named model's order one of the rule's candidates;
  - the sizes: the records the box keeps and the /data floor of the design (ESTIMATE, E2K's rule).
And each refusal by name, on a piece, a replay list, a station and an order planted wrong.

WHAT THIS CANNOT SEE: whether the recordings on disk are the ones blocks.json names (the experiment and the cases hold
each payload to its SHA-256 when they read it); whether the learner's update and commit fit their windows in the fabric.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E3DIR = os.path.join(ROOT, "docs", "studies", "e3")
for _p in (ROOT, E3DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import e3sets  # noqa: E402  E3S's injection sets, by arithmetic that imports nothing of model/

from hw.e0c.pieces import RECORD_BYTES  # noqa: E402
from hw.e3c import cut as E3CUT  # noqa: E402
from hw.e3w import cut as W  # noqa: E402
from hw.e3w.errors import E3WRefusal  # noqa: E402

STATIONS = ("MPP", "CDM", "HDH", "SRN")
BF = 65536
E, CC, H = 2097152, 2105344, 2162688


def amplitude(station):
    s = W.read_json(os.path.join(ROOT, "vectors", "e3s", "injection_sets.json"))["stations"][station]
    return s["amplitude_num"], s["amplitude_den"]


@pytest.fixture(scope="module")
def streams():
    return {st: W.stream(st) for st in STATIONS}


def test_e3w_cut_each_stream_is_the_rules_blocks_in_order(streams):
    blocks = W.read_json(W.BLOCKS_PATH)
    for st in STATIONS:
        s = streams[st]
        used = [u for x in blocks["stations"] if x["station"] == st for u in x["blocks_used"]]
        want = [u for u in used if u["role"] == "training" and 96 <= u["n"] <= 127] + \
            [u for u in used if u["role"] == "calibration" and u["n"] == 15] + \
            [u for u in used if u["role"] == "held_out"]
        assert [(e["file"], e["payload_sha256"]) for e in s["listing"]] == [(u["file"], u["payload_sha256"]) for u in want]
        assert [e["first"] for e in s["listing"]] == [k * BF for k in range(433)]
        assert (s["E"], s["c"], s["H"], s["L"]) == (E, CC, H, H + 400 * BF)
        assert s["listing"][32]["role"] == "calibration" and s["listing"][32]["first"] == E
    print("E3W streams: 433 recordings a station; E %d, c %d, H %d, L %d" % (E, CC, H, H + 400 * BF))


def test_e3w_cut_the_schedule_is_e3s_committed_set_on_these_blocks_and_none_in_the_gap(streams):
    sets = W.read_json(os.path.join(ROOT, "vectors", "e3s", "injection_sets.json"))
    lay = W.e3s_rule()["layout"]
    for st in STATIONS:
        s = streams[st]
        num, den = amplitude(st)
        e3s_rows = e3sets.schedule(num, den, BF, 128, 400, lay)
        assert e3sets.digest(e3s_rows) == (sets["stations"][st]["sha256"], sets["stations"][st]["records"])
        mine = W.schedule(s, num, den)
        assert len(mine) == 32 * 512 + 400 * 256 == 118784
        assert not [t for t in mine if E <= t["index"] < H]
        kept = [(i, a, d) for i, a, d in e3s_rows if i >= 96 * BF]
        assert [(W.in_e3s(s, t["index"]), t["amplitude_num"], t["amplitude_den"]) for t in mine] == kept
    with pytest.raises(E3WRefusal) as e:
        W.in_e3s(streams["HDH"], E + 5)
    assert e.value.name == "CASE_SET"


def test_e3w_cut_the_committed_injection_sets_are_the_cuts_own(streams):
    committed = W.read_json(os.path.join(ROOT, "vectors", "e3w", "injection_sets.json"))
    again = W.injection_sets(committed["short"]["amplitude_num"])
    assert again == committed
    e3s = W.read_json(os.path.join(ROOT, "vectors", "e3s", "injection_sets.json"))
    for st in STATIONS:
        c = committed["stations"][st]
        assert c["e3s_sha256"] == e3s["stations"][st]["sha256"]
        assert (c["records"], c["training_records"], c["held_out_injections"]) == (118784, 16384, 102400)
    sh = committed["short"]
    assert (sh["records"], sh["training_records"], sh["held_out_injections"], sh["E"], sh["H"]) == \
        (12288, 4096, 8192, 524288, 540672)


def test_e3w_cut_the_pieces_are_whole_recordings_under_one_segment_and_join_back(streams):
    most = E3CUT.most_frames(W.PROFILE)
    s = streams["SRN"]
    pcs = W.pieces(s)
    got = {n: (pc.first, pc.frames) for n, pc in pcs.items()}
    print("E3W pieces: %s; one segment holds %d beside its replay" % (got, most))
    assert got == {"learner": (0, 7864320), "p0": (H, 87 * BF), "p1": (H + 87 * BF, 104 * BF),
                   "p2": (H + 191 * BF, 104 * BF), "p3": (H + 295 * BF, 105 * BF)}
    assert most == 7894923 and max(f for _a, f in got.values()) == 7864320 and most - 7864320 == 30603
    num, den = amplitude("SRN")
    sched = W.schedule(s, num, den)
    W.check_joined(s, pcs, sched)
    for pc in pcs.values():
        rep = W.replay_of(s, pc)
        assert len(rep["recordings"]) == pc.frames // BF
    reads = {n: list(W.read_places(s, pc)) for n, pc in pcs.items()}
    assert reads["learner"][0] == H + 63 and len(reads["learner"]) == 87 * 1024
    assert all(reads[n][0] == 63 for n in ("p0", "p1", "p2", "p3"))
    assert sum(len(reads[n]) for n in ("p0", "p1", "p2", "p3")) == 400 * 1024
    assert [r + pcs["learner"].first for r in reads["learner"]] == [r + pcs["p0"].first for r in reads["p0"]]


def test_e3w_cut_twelve_runs_a_station_and_the_days_sizes(streams):
    days = []
    names = []
    for st in STATIONS:
        rs = W.runs(st, 1)
        assert len(rs) == 12 and [x["kind"] for x in rs].count("learn") == 2
        assert {x["order"] for x in rs if x["kind"] == "learn"} == {1, 0}
        names += [x["name"] for x in rs]
        days.append((streams[st], W.pieces(streams[st]), rs))
    assert len(names) == len(set(names)) == 48
    z = W.sizes(days)
    print("E3W card day: %s" % z)
    assert z["kept_bytes"] == 8 * 7864320 * RECORD_BYTES == 8 * 165150720
    assert z["largest_removed_bytes"] == 105 * BF * RECORD_BYTES == 144506880
    assert 104 * BF * RECORD_BYTES == 143130624 and 87 * BF * RECORD_BYTES == 119734272
    assert z["recordings_bytes"] == 4 * 433 * (56 + 2 * BF)
    assert 7.9e9 < z["box_needs_bytes"] < 8.1e9


def test_control_e3w_cut_each_refusal_by_name(streams):
    s = streams["HDH"]
    r = W.rule()
    seen = {}

    def name_of(fn, *args, **kw):
        with pytest.raises(E3WRefusal) as e:
            fn(*args, **kw)
        return e.value.name
    seen["a segment one frame short"] = name_of(W.pieces, s, r, most=7864319)
    shifted = dict(r, card=dict(r["card"], pieces=[[88, 190], [191, 294], [295, 399]]))
    seen["the learners' pieces not the matched filter's"] = name_of(W.pieces, s, shifted)
    gap = dict(r, card=dict(r["card"], matched_pieces=[[0, 86], [88, 190], [191, 294], [295, 399]],
                            pieces=[[88, 190], [191, 294], [295, 399]]))
    seen["a held-out block left out"] = name_of(W.pieces, s, gap)
    pcs = W.pieces(s)
    rep = W.replay_of(s, pcs["p1"])
    seen["a replay list missing a recording"] = name_of(W.check_replay, s, pcs["p1"],
                                                        dict(rep, recordings=rep["recordings"][1:]))
    other = dict(rep["recordings"][3], payload_sha256="0" * 64)
    seen["a recording of another payload"] = name_of(W.check_replay, s, pcs["p1"],
                                                     dict(rep, recordings=rep["recordings"][:3] + [other] +
                                                          rep["recordings"][4:]))
    num, den = amplitude("HDH")
    sched = W.schedule(s, num, den)
    moved = dict(pcs, p2=W.Piece("p2", pcs["p2"].first + BF, pcs["p2"].frames))
    seen["pieces that do not join back"] = name_of(W.check_joined, s, moved, sched)
    seen["a pulse the edge splits"] = name_of(W.schedule_of, W.Piece("x", H + 200, 1000), sched)
    seen["a station the rule does not hold"] = name_of(W.stream, "PAS")
    seen["order 0 for the named model"] = name_of(W.runs, "HDH", 0)
    seen["order 3, above the bound"] = name_of(W.runs, "HDH", 3)
    late = dict(r, learner_run=dict(r["learner_run"], c=CC + 64))
    seen["a rule whose c is not E + commit_after"] = name_of(W.stream, "HDH", late)
    print("E3W cut's refusals: %s" % seen)
    assert seen == {
        "a segment one frame short": "PIECE_LENGTH",
        "the learners' pieces not the matched filter's": "PIECE_CUT",
        "a held-out block left out": "PIECE_CUT",
        "a replay list missing a recording": "PIECE_SET",
        "a recording of another payload": "PIECE_SET",
        "pieces that do not join back": "PIECE_SET",
        "a pulse the edge splits": "PIECE_CUT",
        "a station the rule does not hold": "CASE_SET",
        "order 0 for the named model": "ORDER_SET",
        "order 3, above the bound": "ORDER_SET",
        "a rule whose c is not E + commit_after": "CASE_SET",
    }
