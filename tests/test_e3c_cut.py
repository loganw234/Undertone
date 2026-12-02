"""E3C: the stated cut of stage E3's held-out stretch, at every station, without the recordings; each of the cut's
refusals alone; and the reading of a run's kept records (hw/e3c/cut.py).

The stated cut: four pieces of 100 held-out blocks a station, first frames 8,388,608, 14,942,208, 21,495,808 and
28,049,408, 6,553,600 frames each; each piece's schedule 25,600 truth records, and the training records with the four
schedules put back are the station's committed injection set, by E3's own check and by E1's independent digest. One
segment holds 7,894,923 frames beside a replay under s16x1 and 6,547,009 under s24x3, so a piece of 100 blocks fits under
the first and is refused under the second (docs/host/e3c.md, rows on the segment).
"""
import pytest

from model import source

import test_e3s_experiment as E3

from hw.e0c import pieces as P0
from hw.e3c import cut as K
from hw.e3c.errors import E3CRefusal

E1 = E3.E1


def stated(station):
    p = E3.full_plan(station)
    s = E3.committed_set(p)
    return p, E3.schedule_for(p, s["amplitude_num"], s["amplitude_den"])


def test_e3c_the_stated_cut_is_four_pieces_of_100_blocks_at_every_station():
    assert K.most_frames("s16x1") == 7894923 and K.most_frames("s24x3") == 6547009
    assert K.frame_bytes("s16x1") == 2 and K.frame_bytes("s24x3") == 9
    for station in E3.RULE["stations"]:
        p, schedule = stated(station)
        cut = K.cut(p, K.stated_bounds(p), "s16x1")
        assert [(x.first, x.frames, x.block, x.blocks) for x in cut] == [
            (8388608, 6553600, 0, 100), (14942208, 6553600, 100, 100), (21495808, 6553600, 200, 100),
            (28049408, 6553600, 300, 100)], station
        training = [r for r in schedule if r["index"] < p["A"]]
        held = [r for r in schedule if r["index"] >= p["A"]]
        scheds = [K.schedule_of(x, held) for x in cut]
        assert [len(s) for s in scheds] == [25600] * 4
        assert scheds[0][0]["index"] == 192 and scheds[3][-1]["index"] == 6553600 - 64
        assert all(r["index"] % 256 == 192 for s in scheds for r in s), "each moved to its piece's first frame"
        joined = K.check_joined(training, cut, scheds, schedule)
        want = E3.committed_set(p)
        assert E3.check_injection_set(p, joined) == want["sha256"]
        assert E1.independent_digest(joined) == (want["sha256"], want["records"])
        assert sum(len(K.read_places(x)) for x in cut) == p["n"] + p["m"] == 409600


def test_e3c_each_refusal_of_the_cut_alone():
    p, schedule = stated("SRN")
    a, bf = p["A"], p["block_frames"]
    good = K.stated_bounds(p)
    assert len(K.cut(p, good, "s16x1")) == 4
    for what, bounds in (("a bound one read past a block's first frame", [a, a + 100 * bf + 64] + good[2:]),
                         ("the first piece not at A", [a + bf] + good[1:]),
                         ("bounds that fall", [good[0], good[1], good[1] - bf, good[3]]),
                         ("an empty piece", [good[0], good[1], good[1], good[3]]),
                         ("a piece at the stream's end", good + [p["length"]]),
                         ("a bound past the end", good + [p["length"] + bf]),
                         ("no bounds", []), ("not ints", [float(a)])):
        with pytest.raises(E3CRefusal) as e:
            K.cut(p, bounds, "s16x1")
        assert e.value.name == "PIECE_CUT", what
    with pytest.raises(E3CRefusal) as e:
        K.stated_bounds(p, 3)
    assert e.value.name == "PIECE_CUT", "400 blocks do not part into 3"
    with pytest.raises(E3CRefusal) as e:
        K.cut(p, good, "s24x3")
    assert e.value.name == "PIECE_LENGTH", "100 blocks of 65,536 under s24x3 do not fit one segment beside their replay"
    assert len(K.cut(p, [a + 99 * bf * q for q in range(4)] + [a + 396 * bf], "s24x3")) == 5, "99 blocks do"
    with pytest.raises(E3CRefusal) as e:
        K.cut(p, good, "s16x1", most=6553599)
    assert e.value.name == "PIECE_LENGTH"
    held = [r for r in schedule if r["index"] >= a]
    with pytest.raises(E3CRefusal) as e:
        K.schedule_of(K.Piece(0, a, 200, 0, 0), held)
    assert e.value.name == "PIECE_CUT", "a bound inside the first pulse splits it"
    cut = K.cut(p, good, "s16x1")
    scheds = [K.schedule_of(x, held) for x in cut]
    training = [r for r in schedule if r["index"] < a]
    for what, s in (("a record dropped", [scheds[0][1:]] + scheds[1:]), ("a record moved", [scheds[0]] + [
            [dict(scheds[1][0], index=scheds[1][0]["index"] + 256)] + scheds[1][1:]] + scheds[2:])):
        with pytest.raises(E3CRefusal) as e:
            K.check_joined(training, cut, s, schedule)
        assert e.value.name == "PIECE_SET", what


def test_e3c_a_runs_kept_reads_and_head_are_read_at_their_places_with_their_indexes():
    piece = K.Piece(0, 1000, 256, 0, 0)
    records = [(j, 1, 0, 7 * j - 50) for j in range(256)]
    reads = b"".join(P0.RECORD.pack(*records[j]) for j in K.read_places(piece))
    got = K.kept_reads(reads, piece)
    assert [r["index"] for r in got] == [1063, 1127, 1191, 1255] and [r["score"] for r in got] == [391, 839, 1287, 1735]
    head = b"".join(P0.RECORD.pack(*r) for r in records[:64])
    assert [r["index"] for r in K.kept_head(head, piece)] == list(range(64))
    for what, data in (("a read short", reads[:-1]), ("a read over", reads + b"\0"), ("a read missing", reads[:-21])):
        with pytest.raises(E3CRefusal) as e:
            K.kept_reads(data, piece)
        assert e.value.name == "RUN_LENGTH", what
    moved = P0.RECORD.pack(64, 1, 0, 0) + reads[21:]
    with pytest.raises(E3CRefusal) as e:
        K.kept_reads(moved, piece)
    assert e.value.name == "RECORD_ORDER"
    with pytest.raises(E3CRefusal) as e:
        K.kept_head(P0.RECORD.pack(1, 1, 0, 0) + head[21:], piece)
    assert e.value.name == "RECORD_ORDER"
    assert source.HEADER_BYTES == 56
