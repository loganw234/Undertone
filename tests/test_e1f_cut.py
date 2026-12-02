"""E1F: what the card runs of stage E1 with the fabric's learner, cut under one buffer's bound, and the probe that shows
the learner's set though it cannot be read (docs/model/e1f.md).

THE CUT (`card_pieces`). The short form is one run of the learner, frames 0 to L - 1; the matched filter is one
host-loaded run of the held-out stretch, H to L - 1. The full run is cut on the grid of 64 frames counted from H, as
E1C's held-out stretch was (hw/e1c/cut.py, imported), at `test_e1f_learn.card_bounds`: H, H + 64 x 96,000, B and
B + 128 x 50,000.
  - the learner's path: piece 1 is frames 0 to H + 64 x 96,000 - 1, with the learner, its two operations, the probe
    and the calibration stretch's first 96,000 reads; pieces 2 to 4 each a run of its own under the model's named set
    loaded by the host at epoch 1, its seed the part's advanced to its first frame and its schedule moved by it;
  - the matched filter's: the same cut of the held-out stretch, four pieces from H, each at epoch 0.
E1C's stated cut (the calibration stretch's halves) would make the learner's first piece 8,513,536 frames, past one
buffer: refused, PIECE_LENGTH. Each piece holds at most `hw.e0c.pieces.MOST_FRAMES` frames; no test pulse crosses a
bound; every read, at local 64 q + 63, has its window inside its piece and is the continuous stream's read. The gate
`replay` holds that on a small plan under both profiles, every read and every record from local 63 on, with E1C's
two controls and an off-grid cut.

THE PROBE (`test_e2f_drift.probe`, for the card's judge). Under the matched-filter configuration a score is exactly its
window times the coefficients: records whose windows have full rank fix the set. Held on the short form's own probe
stretch, with its controls: too few records, windows of no rank, a set one coefficient off (returned as it is), and
one score moved (not exact).
"""
import numpy as np
import pytest

from spec import constants as C
from model import inject, source, weights
from model import run as model_run
from model.detector import Core

import test_e1f_learn as T
import test_e1f_script as S
from hw.e0c.pieces import MOST_FRAMES, seed_at
from hw.e1c import cut as K
from hw.e1c.errors import E1CRefusal

RECORD_BYTES = 21                       # a score record on disk: index 8, epoch 4, flags 1, score 8 (hw/e0c/pieces.py)


def card_pieces(p, channels=1, bounds=None):
    """The card's runs of a part: {"learner": its pieces, "host_loaded": the matched filter's}, each a tuple of
    `hw.e1c.cut.Piece`. The short form is one piece a path. Refused by E1C's names: PIECE_CUT for a cut off the grid or
    a split pulse, PIECE_LENGTH for a piece past one buffer, the learner's first among them."""
    if p["name"] != "full":
        return {"learner": (K.Piece(0, 0, p["length"], p["seed"]),),
                "host_loaded": K.cut(p["A"], p["length"], [p["A"]], p["seed"], channels)}
    held = K.cut(p["A"], p["length"], T.card_bounds(p) if bounds is None else bounds, p["seed"], channels)
    first = held[1].first
    if first > MOST_FRAMES:
        raise E1CRefusal("PIECE_LENGTH", "the learner's first piece holds %d frames; one buffer holds %d" % (first, MOST_FRAMES))
    return {"learner": (K.Piece(0, 0, first, p["seed"]),) + held[1:], "host_loaded": held}


def piece_schedules(pieces, schedule):
    return [K.schedule_of(x, schedule) for x in pieces]


def test_e1f_cut_the_card_runs_of_both_forms():
    full = T.plan("full")
    cut = card_pieces(full)
    assert [(x.first, x.frames) for x in cut["learner"]] == [(0, 8257536), (8257536, 6656000), (14913536, 6400000),
                                                             (21313536, 6400000)]
    assert [(x.first, x.frames) for x in cut["host_loaded"]] == [(2113536, 6144000), (8257536, 6656000),
                                                                 (14913536, 6400000), (21313536, 6400000)]
    assert cut["learner"][1:] == cut["host_loaded"][1:], "the three later pieces are one cut"
    assert all((x.first - full["A"]) % 64 == 0 for x in cut["host_loaded"])
    assert max(x.frames for x in cut["learner"]) == 8257536 < MOST_FRAMES == 8388484
    assert 8257536 * 32 + 3968 == 264245120 < 1 << 28, "the learner's buffer inside one segment"
    assert [x.seed for x in cut["learner"]] == [full["seed"]] + [seed_at(full["seed"], x.first, 1) for x in cut["learner"][1:]]
    schedule = T.schedule_for(full)
    for path in ("learner", "host_loaded"):
        scheds = piece_schedules(cut[path], schedule)
        training = [r for r in schedule if r["index"] < full["A"]] if path == "host_loaded" else []
        assert K.check_joined(training, cut[path], scheds, schedule) == schedule, path
    assert [len(s) for s in piece_schedules(cut["learner"], schedule)] == [16384, 0, 50000, 50000]
    reads = [len(K.read_places(x)) for x in cut["host_loaded"]]
    assert reads == [96000, 104000, 100000, 100000] and sum(reads) == full["m_cal"] + 2 * full["n"]
    learner_reads = [r for r in K.read_places(cut["learner"][0]) if r >= full["A"]]
    assert len(learner_reads) == 96000 and learner_reads[0] == full["A"] + 63
    frames = sum(x.frames for x in cut["learner"]) + sum(x.frames for x in cut["host_loaded"])
    assert sum(x.frames for x in cut["learner"]) == full["length"] and frames == 53313536
    assert frames * RECORD_BYTES == 1119584256, "the design's figures, frames and bytes of records on the card"
    short = T.plan("short")
    one = card_pieces(short)
    assert [(x.first, x.frames) for x in one["learner"]] == [(0, 1171456)]
    assert [(x.first, x.frames) for x in one["host_loaded"]] == [(147456, 1024000)]
    print("E1F the card's cut: the full run's learner pieces %s; the matched filter's %s; %d frames on the card, %d bytes "
          "of records at %d a record" % ([(x.first, x.frames) for x in cut["learner"]],
                                         [(x.first, x.frames) for x in cut["host_loaded"]], frames,
                                         frames * RECORD_BYTES, RECORD_BYTES))


def test_e1f_cut_control_a_bound_off_the_grid_a_split_pulse_or_e1cs_stated_cut_is_refused():
    full = T.plan("full")
    bounds = T.card_bounds(full)
    for k, moved in ((1, bounds[1] + 32), (1, bounds[1] - 1), (2, bounds[2] + 65), (3, bounds[3] + 1)):
        with pytest.raises(E1CRefusal) as e:
            K.cut(full["A"], full["length"], bounds[:k] + [moved] + bounds[k + 1:], full["seed"], 1)
        assert e.value.name == "PIECE_CUT", moved
    inside = K.Piece(3, bounds[3] + 96, full["length"] - bounds[3] - 96, seed_at(full["seed"], bounds[3] + 96, 1))
    with pytest.raises(E1CRefusal) as e:
        K.schedule_of(inside, T.schedule_for(full))
    assert e.value.name == "PIECE_CUT"
    stated = K.stated_bounds(full["A"], full["B"], full["m_cal"], full["n"])
    assert max(x.frames for x in K.cut(full["A"], full["length"], stated, full["seed"], 1)) == 6400000 < MOST_FRAMES
    with pytest.raises(E1CRefusal) as e:
        card_pieces(full, bounds=stated)
    assert e.value.name == "PIECE_LENGTH" and "8513536" in str(e.value)
    print("CONTROL E1F the cut: bounds off the grid of 64 refused PIECE_CUT; a pulse split refused PIECE_CUT; E1C's "
          "stated cut for the learner's path refused PIECE_LENGTH, %s" % str(e.value)[:90])


# ------------------------------------------------------------ the pieces' reads, on a small plan

SMALL = S.SMALL
SMALL_FULL = dict(SMALL, name="full")     # the small plan cut as the full run is


def matched_blob(profile):
    channels = C.PROFILES[profile]["channels"]
    return weights.matched_filter(profile, C.PULSES["e0"], tuple(range(1, channels + 1)))


def continuous(profile):
    """The small plan's continuous stream: one `learning` call with every truth record, its records, and the matched
    filter's records over the same injected frames."""
    ops, _wins, placed = T.the_script(SMALL)
    recs, _truth, _outcomes, learner = S.whole_run(profile, SMALL, T.F.placed_script(ops, placed))
    frames, _t = inject.inject(profile, S.frames_of(profile), T.schedule_for(SMALL), SMALL["length"])
    host = list(Core(matched_blob(profile), 0).run(list(frames)))
    return recs, learner, host


def run_piece(profile, piece, blob, epoch, schedule=None, seed=None):
    """A later piece as the card runs it: a fresh core holding `blob` at `epoch`, its frames the piece's own seed's,
    its schedule moved to its first frame."""
    sched = K.schedule_of(piece, T.schedule_for(SMALL)) if schedule is None else schedule
    noise = source.Noise(profile, piece.seed if seed is None else seed, T.SIGMA[0], T.SIGMA[1], piece.frames)
    frames, _truth = inject.inject(profile, noise, sched, piece.frames)
    return list(Core(blob, epoch).run(frames))


def reads_of(piece, recs):
    return [dict(recs[j], index=piece.first + j) for j in K.read_places(piece)]


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_gate_replay__e1f_pieces_read_every_held_out_record_as_the_continuous_stream_does(profile):
    channels = C.PROFILES[profile]["channels"]
    recs, learner, host = continuous(profile)
    cut = card_pieces(SMALL_FULL, channels)
    assert [(x.first, x.frames) for x in cut["learner"]] == [(0, 4608), (4608, 3072), (7680, 512), (8192, 512)]
    assert [(x.first, x.frames) for x in cut["host_loaded"]] == [(1536, 3072), (4608, 3072), (7680, 512), (8192, 512)]
    named = learner.updates[-1]["blob"]
    want = [recs[i] for i in range(SMALL["A"] + 63, SMALL["length"], 64)]
    # the learner's path: piece 1 with the learner and its script, then the named set loaded at epoch 1
    first = cut["learner"][0]
    ops, _wins, placed = T.the_script(SMALL)
    p1, _truth, _outcomes, _learner = model_run.learning(
        S.frames_of(profile)[:first.frames], K.schedule_of(first, T.schedule_for(SMALL)), first.frames,
        T.blank_blob(profile), T.F.placed_script(ops, placed), SMALL["update_frames"], T.COUNT_BITS)
    assert list(p1) == list(recs[:first.frames]), "piece 1 is the stream's own start, every record"
    reads = [r for r in reads_of(first, list(p1)) if r["index"] >= SMALL["A"]]
    some_differ = 0
    for x in cut["learner"][1:]:
        mine = run_piece(profile, x, named, T.LEARNED_EPOCH)
        for j, r in enumerate(mine):
            same = dict(r, index=r["index"] + x.first) == recs[x.first + j]
            if j >= 63:
                assert same, (profile, x.number, j)
            else:
                some_differ += not same
        reads += reads_of(x, mine)
    assert reads == want and len(reads) == SMALL["m_cal"] + 2 * SMALL["n"]
    assert some_differ > 0, "a piece's first 63 records meet zeros where the continuous stream had samples"
    # the matched filter's path: the same cut from H, each piece at epoch 0
    theirs = [host[i] for i in range(SMALL["A"] + 63, SMALL["length"], 64)]
    mine = [r for x in cut["host_loaded"] for r in reads_of(x, run_piece(profile, x, matched_blob(profile), 0))]
    assert mine == theirs
    assert len({r["score"] for r in reads}) == len(reads), "the reads are all different scores: a stream that can show a fault"


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_control_replay__e1f_a_piece_off_the_grid_seeded_without_its_offset_or_a_block_late_differs_where_predicted(profile):
    """Three faults of a later piece. Started 32 frames past its bound (built by hand: `cut` refuses it), its read at the
    bound + 63 is its local 31, whose window holds 32 zeros: that read differs. Seeded with the part's seed: the first
    read, local 63, differs. A test piece's schedule a block late: the first difference is its first at-index read,
    local 127, and its signal-free read before it, local 63, is the stream's."""
    channels = C.PROFILES[profile]["channels"]
    recs, learner, _host = continuous(profile)
    named = learner.updates[-1]["blob"]
    cut = card_pieces(SMALL_FULL, channels)
    x = cut["learner"][1]
    off = K.Piece(x.number, x.first + 32, x.frames - 32, seed_at(SMALL["seed"], x.first + 32, channels))
    mine = run_piece(profile, off, named, T.LEARNED_EPOCH, schedule=[])
    j = x.first + 63 - off.first
    assert j == 31 and mine[j]["score"] != recs[x.first + 63]["score"], "the read at the bound + 63 differs"
    print("CONTROL E1F a piece off the grid by 32 (%s): the read at %d is its local %d, score %d where the stream's is %d"
          % (profile, x.first + 63, j, mine[j]["score"], recs[x.first + 63]["score"]))
    unseeded = run_piece(profile, x, named, T.LEARNED_EPOCH, seed=SMALL["seed"])
    first = next(k for k in range(63, x.frames) if dict(unseeded[k], index=unseeded[k]["index"] + x.first) != recs[x.first + k])
    assert first == 63, first
    test = cut["learner"][2]
    late = [dict(r, index=r["index"] + 64) for r in K.schedule_of(test, T.schedule_for(SMALL)) if r["index"] + 128 <= test.frames]
    shifted = run_piece(profile, test, named, T.LEARNED_EPOCH, schedule=late)
    differ = [k for k in K.read_places(test) if dict(shifted[k], index=shifted[k]["index"] + test.first) != recs[test.first + k]]
    assert differ[0] == 127 and dict(shifted[63], index=shifted[63]["index"] + test.first) == recs[test.first + 63]
    print("CONTROL E1F a piece seeded without its offset (%s): first difference at local %d; a schedule a block late: at "
          "local %d" % (profile, first, differ[0]))


# ------------------------------------------------------------ the probe

def test_gate_replay__e1f_the_probe_fixes_the_named_set_from_its_scores():
    got, part = T.short()
    p = got["plan"]
    found = T.F.probe(got["train"], T.probe_records(p, got["head"]), T.TAPS)
    named = T.coefficients_of(T.named_blob(got))
    assert (found["records"], found["rank"], found["exact"], found["coefficients"]) == (8192, 64, True, [named])
    assert part["probe"] == {"records": 8192, "rank": 64, "exact": True, "equals_named": True}
    assert part["epoch_ranks"] == [64, 64]
    lo = p["probe"][0]
    print("E1F the probe: records %d to %d, rank %d, the set solved from the first 64 and every one of the %d exact: the "
          "named set, coefficient by coefficient (its first four %s)" % (lo, lo + 63, found["rank"], found["records"],
                                                                         named[:4]))


def test_control_replay__e1f_the_probe_without_full_rank_solves_nothing_and_a_set_one_off_is_returned_as_it_is():
    got, _part = T.short()
    p = got["plan"]
    recs = T.probe_records(p, got["head"])
    named = T.coefficients_of(T.named_blob(got))
    short = T.F.probe(got["train"], recs[:63], T.TAPS)
    assert short["rank"] == 63 and short["coefficients"] is None and not short["exact"]
    same = T.F.probe(got["train"], [dict(recs[0])] * 64, T.TAPS)
    assert same["rank"] == 1 and same["coefficients"] is None
    rows = T.F.window_rows(got["train"], [r["index"] for r in recs], T.TAPS)
    for tap in (0, 31, 63):
        moved = list(named)
        moved[tap] += 1
        scores = rows @ np.array(moved, dtype=np.int64)
        assert any(int(s) != r["score"] for s, r in zip(scores, recs)), tap
        found = T.F.probe(got["train"], [dict(r, score=int(s)) for r, s in zip(recs, scores)], T.TAPS)
        assert found["coefficients"] == [moved] and found["exact"] and found["coefficients"] != [named], tap
    broken = [dict(r) for r in recs]
    broken[5000]["score"] += 1
    found = T.F.probe(got["train"], broken, T.TAPS)
    assert found["coefficients"] == [named] and not found["exact"], "solved from the first 64; record 5,000 not a set's"
    print("CONTROL E1F the probe: 63 records, rank 63, nothing solved; 64 copies of one window, rank 1; the named set with "
          "tap 0, 31 or 63 moved by one, each returned as moved; one score of the 8,192 moved by one, not exact")
