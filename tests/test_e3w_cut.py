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
  - the sizes: the records the box keeps, the traces (48 at E0C's 15 MB, an ESTIMATE) and the /data floor by E2K's
    rule, 8,016,032,920 bytes, each to the byte.
And each refusal by its name and its reason, 25 plants: on a piece, a replay list, a pulse at either edge, a station,
blocks.json's rows and an order, each check of the cut planted alone.

WHAT THIS CANNOT SEE: whether the recordings on disk are the ones blocks.json names (the experiment and the cases hold
each payload to its SHA-256 when they read it); whether the fabric meets the definition's 256 frames for an update.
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
    assert z["recordings_bytes"] == 4 * 433 * (56 + 2 * BF) == 227113696
    assert z["traces_bytes"] == 48 * W.TRACE_BYTES == 720000000, "ESTIMATE: E0C's trace size a run"
    assert z["box_needs_bytes"] == W.FREE_FLOOR + (z["kept_bytes"] + z["largest_removed_bytes"] + z["traces_bytes"] +
                                                   z["recordings_bytes"]) * 5 // 4 == 8016032920, "the pages' figure"


def test_e3w_cut_each_refusal_by_name(streams):
    """Each check of the cut, planted alone: its name, and its reason, which tells apart the faults one name covers
    (a gap and a repeat in a replay list each name the recording and both frames)."""
    s = streams["HDH"]
    r = W.rule()
    seen = {}

    def refused(fn, *args, **kw):
        with pytest.raises(E3WRefusal) as e:
            fn(*args, **kw)
        return e.value.name, e.value.detail
    seen["a segment one frame short"] = refused(W.pieces, s, r, most=7864319)
    shifted = dict(r, card=dict(r["card"], pieces=[[88, 190], [191, 294], [295, 399]]))
    seen["the learners' pieces not the matched filter's"] = refused(W.pieces, s, shifted)
    gap = dict(r, card=dict(r["card"], matched_pieces=[[0, 86], [88, 190], [191, 294], [295, 399]],
                            pieces=[[88, 190], [191, 294], [295, 399]]))
    seen["a held-out block left out"] = refused(W.pieces, s, gap)
    short_end = dict(r, card=dict(r["card"], matched_pieces=[[0, 86], [87, 190], [191, 294], [295, 398]],
                                  pieces=[[87, 190], [191, 294], [295, 398]]))
    seen["held-out pieces that end a block before the stream's end"] = refused(W.pieces, s, short_end)
    longer = dict(r, card=dict(r["card"], learner_runs=dict(r["card"]["learner_runs"],
                                                            frames=r["card"]["learner_runs"]["frames"] + BF)))
    seen["a learner's piece not the rule's frames"] = refused(W.pieces, s, longer)
    holed = dict(s, listing=[e for e in s["listing"] if e["first"] != H + 87 * BF])
    seen["a recording missing at a piece's bound"] = refused(W.pieces, holed, r)
    pcs = W.pieces(s)
    p1 = pcs["p1"]
    rep = W.replay_of(s, p1)
    recs = rep["recordings"]
    seen["a replay list missing its first recording"] = refused(W.check_replay, s, p1, dict(rep, recordings=recs[1:]))
    seen["a replay list a recording short at its end"] = refused(W.check_replay, s, p1, dict(rep, recordings=recs[:-1]))
    seen["a gap in a replay list"] = refused(W.check_replay, s, p1, dict(rep, recordings=recs[:3] + recs[4:]))
    seen["a repeat in a replay list"] = refused(W.check_replay, s, p1, dict(rep, recordings=recs[:4] + recs[3:]))
    other = dict(recs[3], payload_sha256="0" * 64)
    seen["a recording of another payload"] = refused(W.check_replay, s, p1,
                                                     dict(rep, recordings=recs[:3] + [other] + recs[4:]))
    unknown = dict(recs[3], file="HDH/none.und")
    seen["a file not the stream's"] = refused(W.check_replay, s, p1, dict(rep, recordings=recs[:3] + [unknown] + recs[4:]))
    seen["a replay list claiming a frame fewer"] = refused(W.check_replay, s, p1, dict(rep, frames=p1.frames - 1))
    seen["an empty replay list"] = refused(W.check_replay, s, p1, dict(rep, recordings=[]))
    num, den = amplitude("HDH")
    sched = W.schedule(s, num, den)
    moved = dict(pcs, p2=W.Piece("p2", pcs["p2"].first + BF, pcs["p2"].frames))
    seen["pieces that do not join back"] = refused(W.check_joined, s, moved, sched)
    seen["a pulse the start splits"] = refused(W.schedule_of, W.Piece("x", H + 200, 1000), sched)
    seen["a pulse the end splits"] = refused(W.schedule_of, W.Piece("y", H + 100, 120), sched)
    seen["a station the rule does not hold"] = refused(W.stream, "PAS")
    blocks = W.read_json(W.BLOCKS_PATH)
    row = [x for x in blocks["stations"] if x["station"] == "HDH"][0]
    seen["the station's row twice in blocks.json"] = refused(W.stream, "HDH", blocks=dict(
        blocks, stations=blocks["stations"] + [row]))
    twice = [u for u in row["blocks_used"] if u["role"] == "training" and u["n"] == 100]
    seen["a training block listed twice"] = refused(W.stream, "HDH", blocks=dict(blocks, stations=[
        dict(x, blocks_used=x["blocks_used"] + twice) if x["station"] == "HDH" else x for x in blocks["stations"]]))
    late = dict(r, learner_run=dict(r["learner_run"], c=CC + 64))
    seen["a rule whose c is not E + commit_after"] = refused(W.stream, "HDH", late)
    seen["order 0 for the named model"] = refused(W.runs, "HDH", 0)
    seen["order 3, above the bound"] = refused(W.runs, "HDH", 3)
    seen["order True, which equals 1"] = refused(W.runs, "HDH", True)
    seen["order 1.0, which equals 1"] = refused(W.runs, "HDH", 1.0)
    for k, v in seen.items():
        print("E3W cut's refusal, %s: %s: %s" % (k, v[0], v[1]))
    first, b = p1.first, BF
    want = {
        "a segment one frame short": ("PIECE_LENGTH", "piece learner holds 7864320 frames; one segment holds 7864319"),
        "the learners' pieces not the matched filter's": ("PIECE_CUT", "the learners' pieces are not the matched filter's"),
        "a held-out block left out": ("PIECE_CUT", "piece p1 starts at %d where the held-out pieces have reached %d"
                                      % (H + 88 * b, H + 87 * b)),
        "held-out pieces that end a block before the stream's end": (
            "PIECE_CUT", "the held-out pieces end at %d, not at the stream's end %d" % (H + 399 * b, H + 400 * b)),
        "a learner's piece not the rule's frames": ("PIECE_CUT", "the learner's piece is 7864320 frames, not the rule's "
                                                                 "%d" % (7864320 + b)),
        "a recording missing at a piece's bound": ("PIECE_CUT", "piece learner, [0, %d), is not whole recordings"
                                                   % (H + 87 * b)),
        "a replay list missing its first recording": ("PIECE_SET", "recording 0, %s, starts at %d where the list has "
                                                                   "reached %d" % (recs[1]["file"], first + b, first)),
        "a replay list a recording short at its end": ("PIECE_SET", "its recordings end at %d, not at %d"
                                                       % (first + 103 * b, first + 104 * b)),
        "a gap in a replay list": ("PIECE_SET", "recording 3, %s, starts at %d where the list has reached %d"
                                   % (recs[4]["file"], first + 4 * b, first + 3 * b)),
        "a repeat in a replay list": ("PIECE_SET", "recording 4, %s, starts at %d where the list has reached %d"
                                      % (recs[3]["file"], first + 3 * b, first + 4 * b)),
        "a recording of another payload": ("PIECE_SET", "recording 3, %r, is not the stream's" % recs[3]["file"]),
        "a file not the stream's": ("PIECE_SET", "recording 3, 'HDH/none.und', is not the stream's"),
        "a replay list claiming a frame fewer": ("PIECE_SET", "a replay list of %d frames; the piece is %d"
                                                 % (p1.frames - 1, p1.frames)),
        "an empty replay list": ("PIECE_SET", "piece p1: an empty replay list"),
        "pieces that do not join back": ("PIECE_SET", "pieces learner, p1, p2, p3 put back give"),
        "a pulse the start splits": ("PIECE_CUT", "the pulse at %d crosses piece x's edge, [%d, %d)"
                                     % (H + 192, H + 200, H + 1200)),
        "a pulse the end splits": ("PIECE_CUT", "the pulse at %d crosses piece y's edge, [%d, %d)"
                                   % (H + 192, H + 100, H + 220)),
        "a station the rule does not hold": ("CASE_SET", "there is no station 'PAS'"),
        "the station's row twice in blocks.json": ("CASE_SET", "blocks.json holds 2 rows for HDH, not 1"),
        "a training block listed twice": ("CASE_SET", "HDH: blocks.json holds 2 training blocks numbered 100, not 1"),
        "a rule whose c is not E + commit_after": ("CASE_SET", "the rule's E, c and H are"),
        "order 0 for the named model": ("ORDER_SET", "HDH: order 0 is not one of the rule's candidates"),
        "order 3, above the bound": ("ORDER_SET", "HDH: order 3 is not one of the rule's candidates"),
        "order True, which equals 1": ("ORDER_SET", "HDH: order True is not one of the rule's candidates"),
        "order 1.0, which equals 1": ("ORDER_SET", "HDH: order 1.0 is not one of the rule's candidates"),
    }
    assert sorted(seen) == sorted(want) and len(want) == 25
    assert {k: v[0] for k, v in seen.items()} == {k: v[0] for k, v in want.items()}
    assert not [k for k in want if want[k][1] not in seen[k][1]], [(k, seen[k][1]) for k in want
                                                                  if want[k][1] not in seen[k][1]]
