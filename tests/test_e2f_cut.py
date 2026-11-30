"""E2F: what the card runs of stage E2 cast for the fabric's learner, cut under one buffer's bound, and the probe that
shows the learner's set though it cannot be read (docs/model/e2f.md).

THE CUT (`card_pieces`). The short form is one run of the learner, frames 0 to L - 1; the frozen model and the e1
filter are each one host-loaded run of the held-out stretch, H to L - 1. The full run is cut on the grid of 64 frames
counted from H, as E1C's held-out stretch was (hw/e1c/cut.py, imported):
  - the learner's path: piece 1 is frames 0 to H + 64 m1/2 - 1, with the learner, its 34 operations, the probe and the
    calibration stretch's first half; pieces 2 to 4 are E1C's stated cut's last three, each a run of its own under the
    model's final set loaded by the host at epoch 16, its seed the part's advanced to its first frame and its schedule
    moved by it;
  - the frozen model's and the e1 filter's: E1C's stated cut of the held-out stretch exactly, four pieces from H, each
    at epoch 0.
Each piece holds at most `hw.e0c.pieces.MOST_FRAMES` frames; no test pulse crosses a bound; every read, at local
64 q + 63, has its window inside its piece and is the continuous stream's read. The gate `replay` holds that on a small
plan under both profiles, every read and every record from local 63 on, with E1C's two controls and an off-grid cut.

THE PROBE (`test_e2f_drift.probe`, for parcel E2C's judge). A set in the fabric cannot be read (the plan's L6), and the
card's source makes only seeded noise and the injector's pulses, so no stretch can put each coefficient alone into a
score (L18). But under the matched-filter configuration a score is exactly its window times the coefficients: records
whose windows have full rank fix the set. Held here on the model's own core under both profiles, and its controls: too
few records, windows of no rank, and a set one coefficient off, which the probe returns as it is.
"""
import numpy as np
import pytest

from spec import constants as C
from model import inject, source, weights
from model import run as model_run
from model.detector import Core
from learn import handover

import test_e2l_drift as E2
import test_e2f_drift as T
import test_e2f_script as S
from hw.e0c.pieces import MOST_FRAMES, seed_at
from hw.e1c import cut as K
from hw.e1c.errors import E1CRefusal


def card_pieces(p, channels=1):
    """The card's runs of a part: {"learner": its pieces, "host_loaded": the frozen model's and the e1 filter's}, each a
    tuple of `hw.e1c.cut.Piece`. The short form is one piece a path. Refused by E1C's names: PIECE_CUT for a cut off
    the grid or a split pulse, PIECE_LENGTH for a piece past one buffer."""
    if p["name"] != "full":
        return {"learner": (K.Piece(0, 0, p["length"], p["seed"]),),
                "host_loaded": K.cut(p["A"], p["length"], [p["A"]], p["seed"], channels)}
    held = K.cut(p["A"], p["length"], K.stated_bounds(p["A"], p["B"], p["m_cal"], p["n"]), p["seed"], channels)
    first = held[1].first
    if first > MOST_FRAMES:
        raise E1CRefusal("PIECE_LENGTH", "the learner's first piece holds %d frames; one buffer holds %d" % (first, MOST_FRAMES))
    return {"learner": (K.Piece(0, 0, first, p["seed"]),) + held[1:], "host_loaded": held}


def piece_schedules(pieces, schedule):
    return [K.schedule_of(x, schedule) for x in pieces]


def test_e2f_cut_the_card_runs_of_both_forms():
    full = T.plan("full")
    cut = card_pieces(full)
    assert [(x.first, x.frames) for x in cut["learner"]] == [(0, 6678528), (6678528, 6400000), (13078528, 6400000),
                                                             (19478528, 6400000)]
    assert [(x.first, x.frames) for x in cut["host_loaded"]] == [(278528, 6400000), (6678528, 6400000),
                                                                 (13078528, 6400000), (19478528, 6400000)]
    assert cut["learner"][1:] == cut["host_loaded"][1:], "the three later pieces are one cut"
    assert all((x.first - full["A"]) % 64 == 0 for x in cut["host_loaded"]) and max(x.frames for x in cut["learner"]) < MOST_FRAMES
    assert [x.seed for x in cut["learner"]] == [full["seed"]] + [seed_at(full["seed"], x.first, 1) for x in cut["learner"][1:]]
    schedule = T.schedule_for(full)
    for path in ("learner", "host_loaded"):
        scheds = piece_schedules(cut[path], schedule)
        training = [r for r in schedule if r["index"] < full["A"]] if path == "host_loaded" else []
        assert K.check_joined(training, cut[path], scheds, schedule) == schedule, path
    reads = [len(K.read_places(x)) for x in cut["host_loaded"]]
    assert reads == [100000] * 4 and sum(reads) == full["m_cal"] + 2 * full["n"]
    learner_reads = [r for r in K.read_places(cut["learner"][0]) if r >= full["A"]]
    assert len(learner_reads) == 100000 and learner_reads[0] == full["A"] + 63
    frames = sum(x.frames for x in cut["learner"]) + 2 * sum(x.frames for x in cut["host_loaded"])
    assert frames == 77078528 and frames * 21 == 1618649088, "the design's figures, frames and bytes of records on the card"
    short = T.plan("short")
    one = card_pieces(short)
    assert [(x.first, x.frames) for x in one["learner"]] == [(0, 1302528)]
    assert [(x.first, x.frames) for x in one["host_loaded"]] == [(278528, 1024000)]
    print("E2F the card's cut: the full run's learner pieces %s; the frozen model's and the e1 filter's %s; %d frames on the "
          "card, %d bytes of records at 21 a record" % ([(x.first, x.frames) for x in cut["learner"]],
                                                        [(x.first, x.frames) for x in cut["host_loaded"]], frames, frames * 21))


def test_e2f_cut_control_a_bound_off_the_grid_or_a_piece_past_one_buffer_is_refused():
    full = T.plan("full")
    bounds = K.stated_bounds(full["A"], full["B"], full["m_cal"], full["n"])
    for k, moved in ((1, bounds[1] + 32), (1, bounds[1] - 1), (2, bounds[2] + 65), (3, bounds[3] + 1)):
        with pytest.raises(E1CRefusal) as e:
            K.cut(full["A"], full["length"], bounds[:k] + [moved] + bounds[k + 1:], full["seed"], 1)
        assert e.value.name == "PIECE_CUT", moved
    # A test pulse fills one block of the grid exactly, so no bound on it splits one; a piece built by hand 96 frames past
    # its bound starts inside a pulse, and its schedule is refused.
    inside = K.Piece(3, bounds[3] + 96, full["length"] - bounds[3] - 96, seed_at(full["seed"], bounds[3] + 96, 1))
    with pytest.raises(E1CRefusal) as e:
        K.schedule_of(inside, T.schedule_for(full))
    assert e.value.name == "PIECE_CUT"
    # held-out pieces of 8,299,968 frames, each inside one buffer, put the learner's first at 8,578,496, past it
    m_cal = 259374
    wide = dict(full, m_cal=m_cal, B=full["A"] + 64 * m_cal, length=full["A"] + 64 * m_cal + 128 * full["n"])
    assert max(x.frames for x in K.cut(wide["A"], wide["length"], K.stated_bounds(wide["A"], wide["B"], m_cal, wide["n"]),
                                       wide["seed"], 1)) == 8299968 < MOST_FRAMES
    with pytest.raises(E1CRefusal) as e:
        card_pieces(wide)
    assert e.value.name == "PIECE_LENGTH" and "8578496" in str(e.value)
    print("CONTROL E2F the cut: bounds off the grid of 64 refused PIECE_CUT; a pulse split refused PIECE_CUT; a piece past "
          "one buffer refused PIECE_LENGTH")


# ------------------------------------------------------------ the pieces' reads, on a small plan

SMALL = S.SMALL
SMALL_FULL = dict(SMALL, name="full")     # the small plan cut as the full run is


def continuous(profile):
    """The small plan's continuous stream: one `learning` call, its records, and the frozen model's and the e1
    filter's records over the same injected frames."""
    ops, _wins, placed = T.the_script(SMALL)
    recs, _truth, _outcomes, learner = S.whole_run(profile, SMALL, T.placed_script(ops, placed))
    frames, _t = inject.inject(profile, S.frames_of(profile), E2.schedule_for(SMALL), SMALL["length"])
    frames = list(frames)
    host = {name: list(Core(blob, 0).run(frames)) for name, blob in host_blobs(profile).items()}
    return recs, learner, host, frames


def host_blobs(profile):
    channels = C.PROFILES[profile]["channels"]
    gains = tuple(range(1, channels + 1))
    return {"frozen": weights.matched_filter(profile, C.PULSES["e0"], gains),
            "e1 filter": weights.matched_filter(profile, C.PULSES["e1"], gains)}


def run_piece(profile, piece, blob, epoch, schedule=None, seed=None):
    """A later piece as the card runs it: a fresh core holding `blob` at `epoch`, its frames the piece's own seed's,
    its schedule moved to its first frame."""
    sched = K.schedule_of(piece, E2.schedule_for(SMALL)) if schedule is None else schedule
    noise = source.Noise(profile, piece.seed if seed is None else seed, T.SIGMA[0], T.SIGMA[1], piece.frames)
    frames, _truth = inject.inject(profile, noise, sched, piece.frames)
    return list(Core(blob, epoch).run(frames))


def reads_of(piece, records):
    return [dict(records[j], index=piece.first + j) for j in K.read_places(piece)]


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_gate_replay__e2f_pieces_read_every_held_out_record_as_the_continuous_stream_does(profile):
    channels = C.PROFILES[profile]["channels"]
    recs, learner, host, _frames = continuous(profile)
    cut = card_pieces(SMALL_FULL, channels)
    assert [(x.first, x.frames) for x in cut["learner"]] == [(0, 9216), (9216, 512), (9728, 512), (10240, 512)]
    assert [(x.first, x.frames) for x in cut["host_loaded"]] == [(8704, 512), (9216, 512), (9728, 512), (10240, 512)]
    final = learner.updates[-1]["blob"]
    want = [recs[i] for i in range(SMALL["A"] + 63, SMALL["length"], 64)]
    # the learner's path: piece 1 with the learner and its script, then the final set loaded at epoch 16
    first = cut["learner"][0]
    ops, _wins, placed = T.the_script(SMALL)
    p1, _truth, _outcomes, _learner = model_run.learning(
        S.frames_of(profile)[:first.frames], K.schedule_of(first, E2.schedule_for(SMALL)), first.frames,
        S.start_blob(profile), T.placed_script(ops, placed), SMALL["update_frames"], T.COUNT_BITS)
    assert list(p1) == list(recs[:first.frames]), "piece 1 is the stream's own start, every record"
    reads = [r for r in reads_of(first, list(p1)) if r["index"] >= SMALL["A"]]
    some_differ = 0
    for x in cut["learner"][1:]:
        mine = run_piece(profile, x, final, 16)
        for j, r in enumerate(mine):
            same = dict(r, index=r["index"] + x.first) == recs[x.first + j]
            if j >= 63:
                assert same, (profile, x.number, j)
            else:
                some_differ += not same
        reads += reads_of(x, mine)
    assert reads == want and len(reads) == SMALL["m_cal"] + 2 * SMALL["n"]
    assert some_differ > 0, "a piece's first 63 records meet zeros where the continuous stream had samples"
    # the frozen model's and the e1 filter's path: E1C's stated cut from H, each piece at epoch 0
    for name, blob in host_blobs(profile).items():
        theirs = [host[name][i] for i in range(SMALL["A"] + 63, SMALL["length"], 64)]
        mine = [r for x in cut["host_loaded"] for r in reads_of(x, run_piece(profile, x, blob, 0))]
        assert mine == theirs, name
    assert len({r["score"] for r in reads}) == len(reads), "the reads are all different scores: a stream that can show a fault"


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_control_replay__e2f_a_piece_off_the_grid_seeded_without_its_offset_or_a_block_late_differs_where_predicted(profile):
    """Three faults of a later piece. Started 32 frames past its bound (built by hand: `cut` refuses it), its read at the
    bound + 63 is its local 31, whose window holds 32 zeros: that read differs. Seeded with the part's seed: the first
    read, local 63, differs. A test piece's schedule a block late: the first difference is its first at-index read,
    local 127, and its signal-free read before it, local 63, is the stream's."""
    channels = C.PROFILES[profile]["channels"]
    recs, learner, _host, _frames = continuous(profile)
    final = learner.updates[-1]["blob"]
    cut = card_pieces(SMALL_FULL, channels)
    x = cut["learner"][1]
    off = K.Piece(x.number, x.first + 32, x.frames - 32, seed_at(SMALL["seed"], x.first + 32, channels))
    mine = run_piece(profile, off, final, 16, schedule=[])
    j = x.first + 63 - off.first
    assert j == 31 and mine[j]["score"] != recs[x.first + 63]["score"], "the read at the bound + 63 differs"
    print("CONTROL E2F a piece off the grid by 32 (%s): the read at %d is its local %d, score %d where the stream's is %d"
          % (profile, x.first + 63, j, mine[j]["score"], recs[x.first + 63]["score"]))
    unseeded = run_piece(profile, x, final, 16, seed=SMALL["seed"])
    first = next(k for k in range(63, x.frames) if dict(unseeded[k], index=unseeded[k]["index"] + x.first) != recs[x.first + k])
    assert first == 63, first
    test = cut["learner"][2]
    late = [dict(r, index=r["index"] + 64) for r in K.schedule_of(test, E2.schedule_for(SMALL)) if r["index"] + 128 <= test.frames]
    shifted = run_piece(profile, test, final, 16, schedule=late)
    differ = [k for k in K.read_places(test) if dict(shifted[k], index=shifted[k]["index"] + test.first) != recs[test.first + k]]
    assert differ[0] == 127 and dict(shifted[63], index=shifted[63]["index"] + test.first) == recs[test.first + 63]
    print("CONTROL E2F a piece seeded without its offset (%s): first difference at local %d; a schedule a block late: at "
          "local %d" % (profile, first, differ[0]))


# ------------------------------------------------------------ the probe

def test_gate_replay__e2f_the_probe_fixes_the_named_set_from_its_scores():
    got, part = T.short()
    p = got["plan"]
    lo, hi = p["probe"]
    found = T.probe(got["train"], got["records"][lo:hi], T.TAPS)
    named = list(handover.coefficients(got["learner"].updates[-1]["blob"])[0])
    assert (found["records"], found["rank"], found["exact"], found["coefficients"]) == (8192, 64, True, [named])
    assert part["probe"] == {"records": 8192, "rank": 64, "exact": True, "equals_named": True}
    assert part["epoch_ranks"] == [64] * 17
    print("E2F the probe: records %d to %d, rank %d, the set solved from the first 64 and every one of the %d exact: the "
          "named set, coefficient by coefficient (its first four %s)" % (lo, lo + 63, found["rank"], found["records"],
                                                                         named[:4]))


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_gate_replay__e2f_the_probe_returns_the_cores_own_set_under_both_profiles(profile):
    """On the model's own core, a set of 16 taps on every channel (48 coefficients under s24x3) and noise frames: the
    probe solves the core's records to the blob's coefficients."""
    channels = C.PROFILES[profile]["channels"]
    taps = 16
    rows = tuple(tuple((7 * k + 3 * c) % 23 - 11 + c for k in range(taps)) for c in range(channels))
    blob = handover.candidate_blob(profile, rows)
    coeffs = [list(r) for r in handover.coefficients(blob)]
    frames = S.frames_of(profile)[:2000]
    recs = list(Core(blob).run(frames))
    found = T.probe(np.array(frames), recs[500:700], taps, channels)
    assert (found["rank"], found["exact"], found["coefficients"]) == (taps * channels, True, coeffs), profile


def test_control_replay__e2f_the_probe_without_full_rank_solves_nothing_and_a_set_one_off_is_returned_as_it_is():
    got, _part = T.short()
    p = got["plan"]
    lo, hi = p["probe"]
    recs = got["records"][lo:hi]
    named = list(handover.coefficients(got["learner"].updates[-1]["blob"])[0])
    short = T.probe(got["train"], recs[:63], T.TAPS)
    assert short["rank"] == 63 and short["coefficients"] is None and not short["exact"]
    same = T.probe(got["train"], [dict(recs[0], index=recs[0]["index"])] * 64, T.TAPS)
    assert same["rank"] == 1 and same["coefficients"] is None
    rows = T.window_rows(got["train"], [r["index"] for r in recs], T.TAPS)
    for tap in (0, 31, 63):
        moved = list(named)
        moved[tap] += 1
        scores = rows @ np.array(moved, dtype=np.int64)
        assert any(int(s) != r["score"] for s, r in zip(scores, recs)), tap
        found = T.probe(got["train"], [dict(r, score=int(s)) for r, s in zip(recs, scores)], T.TAPS)
        assert found["coefficients"] == [moved] and found["exact"] and found["coefficients"] != [named], tap
    broken = [dict(r) for r in recs]
    broken[5000]["score"] += 1
    found = T.probe(got["train"], broken, T.TAPS)
    assert found["coefficients"] == [named] and not found["exact"], "solved from the first 64; record 5,000 not a set's"
    print("CONTROL E2F the probe: 63 records, rank 63, nothing solved; 64 copies of one window, rank 1; the named set with "
          "tap 0, 31 or 63 moved by one, each returned as moved; one score of the 8,192 moved by one, not exact")


def test_control_replay__e2f_the_probe_calls_no_set_outside_the_coefficient_range_exact_however_its_products_wrap():
    """The verifier VE2F's finding, 2026-11-30: the probe's first check worked each row times the solution in int64,
    and a solution's residues reach about 2^60. Here, on frames made for it (4 taps), a set with a coefficient of
    2^50 + 3 solves exactly from four records, and a fifth record, whose window holds 16,384 at tap 0, has a product of
    2^64 + 45,802: in int64 it wraps to 45,802, which is the fifth record's score. The int64 check called that exact.
    The probe now does not, by the range (the same set with the four records alone is exact in integers and still not
    exact) and by its integers (`holds_in_integers` on the five rows). The range's four edges are held too."""
    taps = 4
    values = [300, -500, 200, 700, -100, 400, -600] + [0] * 8 + [16384, 250, -350, 450]
    frames = np.array([[v] for v in values], dtype=np.int64)
    at = [3, 4, 5, 6, 18]
    big = [(1 << 50) + 3, -7, 11, 5]
    rows = T.window_rows(frames, at, taps).tolist()
    exact = [sum(a * b for a, b in zip(row, big)) for row in rows]
    wrapped = [(v + (1 << 63)) % (1 << 64) - (1 << 63) for v in exact]
    assert exact[:4] == wrapped[:4] and exact[4] == (1 << 64) + 45802 and wrapped[4] == 45802
    assert np.array_equal(np.array(rows, dtype=np.int64) @ np.array(big, dtype=np.int64), np.array(wrapped, dtype=np.int64)), \
        "in int64 the set gives the wrapped scores: the old check's arithmetic"
    assert not T.holds_in_integers(rows, big, wrapped) and T.holds_in_integers(rows, big, exact)
    garbled = T.probe(frames, [{"index": n, "score": s} for n, s in zip(at, wrapped)], taps)
    assert (garbled["rank"], garbled["coefficients"], garbled["exact"]) == (4, [big], False)
    honest = T.probe(frames, [{"index": n, "score": s} for n, s in zip(at[:4], exact[:4])], taps)
    assert (honest["coefficients"], honest["exact"]) == ([big], False), "exact in integers, and outside the range"
    edges = {}
    for first in (C.COEFF_MIN, C.COEFF_MAX, C.COEFF_MIN - 1, C.COEFF_MAX + 1):
        c = [first, -7, 11, 5]
        scores = [sum(a * b for a, b in zip(row, c)) for row in rows]
        got = T.probe(frames, [{"index": n, "score": s} for n, s in zip(at, scores)], taps)
        assert got["coefficients"] == [c], first
        edges[first] = got["exact"]
    assert edges == {C.COEFF_MIN: True, C.COEFF_MAX: True, C.COEFF_MIN - 1: False, C.COEFF_MAX + 1: False}
    print("CONTROL E2F the probe's range: a set with a coefficient of 2^50 + 3 whose fifth product, 2^64 + 45802, wraps "
          "in int64 to the fifth score, 45802: not exact; the same set from its four exact records alone: not exact; "
          "a first coefficient of %d, %d, %d, %d: exact %s" % (C.COEFF_MIN, C.COEFF_MAX, C.COEFF_MIN - 1, C.COEFF_MAX + 1,
                                                                [edges[k] for k in (C.COEFF_MIN, C.COEFF_MAX, C.COEFF_MIN - 1,
                                                                                    C.COEFF_MAX + 1)]))
