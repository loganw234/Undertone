"""E3C: a held-out stretch of recordings cut into pieces of whole blocks, each run as a run of its own from its own
replay, reads every record stage E3 reads exactly as the continuous stream does (the plan's W4).

The gate `replay`, on the model, under both profiles, with a learned set whose rows differ from channel to channel.
The continuous stream is stage E3's own wiring (`wired` of tests/test_lrn_a_e1.py, as E3's `measure` uses it): every
block's recording replayed in order by `model.source.Replay`, one core holding the old set, the new one written into
its shadow and committed at A. Each piece is a fresh core holding the new set at epoch 1, over the replay of its own
blocks only, with its schedule moved to its first frame (hw/e3c/cut.py). Expected: every read at A + 63 + 64 g is the
continuous stream's record, index for its stream index, epoch, flags and score; so is every record of a piece from
its local 63 on; and some record of 0 to 62 is not, the delay line holding zeros there, which is why none is read.

Its controls, each under both profiles: a piece replayed a block late differs at its first read, local 63; a piece
whose two blocks are exchanged differs at local 63 too; a piece whose schedule is a trial (256 frames) late differs
first at its first at-injection read, local 255, and not at the three signal-free reads before it.

The small stream: blocks of 512 frames (two held-out trials of 256, or four training trials of 128), 2 training blocks
(A = 1,024) and 8 held-out ones, cut into four pieces of two blocks. Its recordings are the model's noise, sigma 1477,
written by `model.source.recording`; e0 at amplitude 3/4, so that a pulse is no whole multiple of a sample.
"""
import itertools
import os

import pytest

from spec import constants as C
from model import inject, source
from model.detector import Core
from learn import handover

import test_e3s_experiment as E3

from hw.e3c import cut as K

E1 = E3.E1
BF, TRAINING, HELD = 512, 2, 8
SEED, SIGMA = 2026120231, (1477, 1)
AMPLITUDE = (49152, 65536)


def plan():
    return E3.make_plan("replay", "replay", BF, TRAINING, HELD, TRAINING, (), 1, 2, 10)


def sets(profile):
    channels = C.PROFILES[profile]["channels"]
    old = handover.candidate_blob(profile, tuple(tuple((c + 2) * (k - 30) + c for k in range(64)) for c in range(channels)))
    new = handover.candidate_blob(profile, tuple(tuple(((k * (c + 3)) % 17) - 8 + c for k in range(64))
                                                 for c in range(channels)))
    return old, new


def recordings(profile, folder):
    p = plan()
    frames = list(source.Noise(profile, SEED, SIGMA[0], SIGMA[1], p["length"]))
    paths = []
    for b in range(TRAINING + HELD):
        path = os.path.join(folder, "%s-%02d.und" % (profile, b))
        source.record(profile, frames[b * BF:(b + 1) * BF], path)
        paths.append(path)
    return paths


def replay(profile, paths):
    return itertools.chain.from_iterable(source.Replay(profile, path) for path in paths)


def continuous(profile, paths):
    p = plan()
    old, new = sets(profile)
    pairs, _truth = E1.wired(profile, replay(profile, paths), E3.schedule_for(p, *AMPLITUDE), p["length"], old,
                             (p["A"], lambda: new, p["A"]))
    return [r for _f, r in pairs]


def pieces(profile):
    p = plan()
    return K.cut(p, K.stated_bounds(p, 4), profile)


def piece_records(profile, paths, piece, blocks=None, shift=0):
    """A piece's own run: a fresh core holding the new set at epoch 1, over the replay of `blocks` (the piece's own by
    default) with its schedule moved to its first frame and then `shift` frames more."""
    p = plan()
    _old, new = sets(profile)
    held = [r for r in E3.schedule_for(p, *AMPLITUDE) if r["index"] >= p["A"]]
    blocks = list(range(piece.block, piece.block + piece.blocks)) if blocks is None else blocks
    sched = [dict(r, index=r["index"] + shift) for r in K.schedule_of(piece, held) if r["index"] + shift + 64 <= piece.frames]
    frames, _truth = inject.inject(profile, replay(profile, [paths[TRAINING + b] for b in blocks]), sched, piece.frames)
    return list(Core(new, 1).run(frames))


def same(piece, mine, whole, j):
    return dict(mine[j], index=mine[j]["index"] + piece.first) == whole[piece.first + j]


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_gate_replay__e3c_pieces_of_whole_blocks_read_every_held_out_record_as_the_continuous_stream_does(profile, tmp_path):
    paths = recordings(profile, str(tmp_path))
    whole = continuous(profile, paths)
    p = plan()
    assert [r["epoch"] for r in whole] == [0] * p["A"] + [1] * (p["length"] - p["A"]), "the continuous stream swaps at A"
    cut = pieces(profile)
    assert [(x.first, x.frames, x.block, x.blocks) for x in cut] == [(1024, 1024, 0, 2), (2048, 1024, 2, 2),
                                                                      (3072, 1024, 4, 2), (4096, 1024, 6, 2)]
    reads, some_differ = [], 0
    for x in cut:
        mine = piece_records(profile, paths, x)
        assert len(mine) == x.frames
        for j in range(x.frames):
            if j >= 63:
                assert same(x, mine, whole, j), (profile, x.number, j)
            else:
                some_differ += not same(x, mine, whole, j)
        reads += [dict(mine[j], index=x.first + j) for j in K.read_places(x)]
    assert reads == [whole[i] for i in range(p["A"] + 63, p["length"], 64)] and len(reads) == HELD * BF // 64
    assert some_differ > 0, "a piece's first 63 records meet zeros where the continuous stream had samples"
    assert len({r["score"] for r in reads}) == len(reads), "the reads are all different scores: a stream that can show a fault"
    at = [r for i, r in enumerate(reads) if i % 4 == 3]
    assert [r["index"] for r in at] == [p["A"] + 255 + 256 * t for t in range(HELD * 2)], "every fourth read is at an injection"


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_control_replay__e3c_a_piece_replayed_a_block_late_or_its_blocks_exchanged_differs_at_its_first_read(profile, tmp_path):
    paths = recordings(profile, str(tmp_path))
    whole = continuous(profile, paths)
    for x in pieces(profile)[:3]:
        for what, blocks in (("a block late", [x.block + 1, x.block + 2]), ("exchanged", [x.block + 1, x.block])):
            mine = piece_records(profile, paths, x, blocks=blocks)
            first = next(j for j in range(63, x.frames) if not same(x, mine, whole, j))
            print("CONTROL e3c replay %s, piece %d replayed %s: first differs at local %d" % (profile, x.number, what, first))
            assert first == 63, (profile, x.number, what, first)
            assert mine[63]["score"] != whole[x.first + 63]["score"]


@pytest.mark.parametrize("profile", sorted(C.PROFILES))
def test_control_replay__e3c_a_schedule_a_trial_late_differs_first_at_its_first_at_injection_read(profile, tmp_path):
    paths = recordings(profile, str(tmp_path))
    whole = continuous(profile, paths)
    x = pieces(profile)[1]
    mine = piece_records(profile, paths, x, shift=256)
    places = list(K.read_places(x))
    differ = [j for j in places if not same(x, mine, whole, j)]
    print("CONTROL e3c replay %s, piece 1's schedule a trial late: the reads first differ at local %s" % (profile, differ[:3]))
    assert differ[0] == 255, (profile, differ[:3])
    assert all(same(x, mine, whole, j) for j in (63, 127, 191)), "the three signal-free reads before it"
