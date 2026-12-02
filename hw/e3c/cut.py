"""Stage E3's held-out stretch cut into pieces of whole blocks, each a run of its own on the card, and the reading of a
piece's kept records.

THE STRETCH (docs/model/e3s.md, "The experiment's layout"). A station's stream is its training blocks, then its
held-out blocks, each one recording of `block_frames` frames, replayed in order. The held-out stretch is frames A to
the stream's end: trials of 256 frames with `e0` at frame 192 of each, every figure read from a record at
A + 63 + 64 g. A read's window is frames A + 64 g to A + 64 g + 63, so no window crosses a block's edge, and a block's
last pulse ends on its last frame.

THE PIECES. Each piece is whole held-out blocks: it starts at a block's first frame, A + block_frames x b, and ends at
one, or at the stream's end. The stated cut is four pieces of equal blocks (`stated_bounds`). A piece's run replays its
blocks' payloads in order, frame i of the run being payload frame i; its schedule is the station's truth records whose
pulses lie in it, each index less its first frame (`schedule_of`, E1C's, imported). In its piece each read sits at local
63 + 64 q, where the core's delay line holds the piece's own samples only, and the learned set loaded at epoch 1 is the
set the continuous stream committed at A. Refused by name (hw/e3c/errors.py): a bound that is not a held-out block's
first frame, a first piece not at A, bounds that do not rise or that pass the end, a pulse a bound splits (PIECE_CUT);
a piece of more frames than one segment holds beside its replay (PIECE_LENGTH, `most_frames`); schedules that do not
join back into the station's own (PIECE_SET).

THE KEPT RECORDS. The box keeps of each run the records at its read places (reads.bin) and its first 64 records
(head.bin), each record canonical (model.records.pack's bytes, as host.run_case writes records.bin). `kept_reads`
requires a reads file of exactly one record a read place, each carrying its place's index (RUN_LENGTH, RECORD_ORDER
otherwise), and gives each back at its stream index.

Standard library, `spec/`, `host/library.py`'s constants, and E1C's and E0C's cut helpers. Desktop only: nothing the
box runs imports this file (hw/e3c/keep.py cuts a records file on the box with its own code).

WHAT IT CANNOT SEE: whether a record it reads is the model's (that is the comparison's); anything about the samples the
card read, which never come back.
"""
from collections import namedtuple

from spec import constants as C

from host import library as L
from hw.e0c.pieces import GUARD, RECORD, RECORD_BYTES, SEGMENT_BYTES, SLOT
from hw.e1c import cut as E1CUT
from hw.e1c.errors import E1CRefusal
from hw.e3c.errors import E3CRefusal

GRID = 64                       # the read stride, stage E3's filter's length
HEAD = 64                       # the records kept from a run's start: local 0 to 63

Piece = namedtuple("Piece", "number first frames block blocks")


def frame_bytes(profile):
    """A frame's bytes in a recording's payload: its channels, each sample in its bits rounded up to whole bytes."""
    prof = C.PROFILES[profile]
    return prof["channels"] * ((prof["sample_bits"] + 7) // 8)


def most_frames(profile):
    """The most frames one piece may hold when its records buffer (the library's guard, then a slot a frame) and its
    replay buffer (the library's replay guard, then a payload frame a frame) share one segment of HBM."""
    return (SEGMENT_BYTES - GUARD - L.REPLAY_GUARD) // (SLOT + frame_bytes(profile))


def _plan(p):
    for name in ("A", "length", "block_frames", "training", "held_out"):
        if type(p.get(name)) is not int or p[name] < (0 if name == "A" else 1):
            raise E3CRefusal("PIECE_CUT", "the plan's %s is %r, not a count" % (name, p.get(name)))
    if p["block_frames"] % GRID or p["A"] != p["training"] * p["block_frames"] or \
            p["length"] != p["A"] + p["held_out"] * p["block_frames"]:
        raise E3CRefusal("PIECE_CUT", "a plan whose blocks are not whole reads of %d, or whose A and length are not its "
                         "blocks'" % GRID)


def stated_bounds(p, pieces=4):
    """The stated cut's first frames: `pieces` pieces of equal whole held-out blocks, from A."""
    _plan(p)
    if type(pieces) is not int or pieces < 1 or p["held_out"] % pieces:
        raise E3CRefusal("PIECE_CUT", "%d held-out blocks do not part into %r pieces of whole blocks"
                         % (p["held_out"], pieces))
    per = p["held_out"] // pieces
    return [p["A"] + per * p["block_frames"] * q for q in range(pieces)]


def cut(p, bounds, profile, most=None):
    """The pieces of the plan's held-out stretch, cut at the first frames `bounds`. A tuple of Piece."""
    _plan(p)
    a, length, bf = p["A"], p["length"], p["block_frames"]
    most = most_frames(profile) if most is None else most
    if not isinstance(bounds, (list, tuple)) or not bounds or any(type(x) is not int for x in bounds):
        raise E3CRefusal("PIECE_CUT", "the bounds are a non-empty list of ints, not %r" % (bounds,))
    if bounds[0] != a:
        raise E3CRefusal("PIECE_CUT", "the first piece starts at %d, not at A = %d" % (bounds[0], a))
    out = []
    for q, (first, end) in enumerate(zip(bounds, list(bounds[1:]) + [length])):
        if first < a or (first - a) % bf:
            raise E3CRefusal("PIECE_CUT", "piece %d starts at %d, which is not a held-out block's first frame "
                             "(A + %d b, A = %d)" % (q, first, bf, a))
        if end <= first:
            raise E3CRefusal("PIECE_CUT", "piece %d starts at %d and the next at %d: an overlap, or an empty piece"
                             % (q, first, end))
        if end > length:
            raise E3CRefusal("PIECE_CUT", "piece %d ends at %d, past the stream's %d frames" % (q, end, length))
        if end - first > most:
            raise E3CRefusal("PIECE_LENGTH", "piece %d holds %d frames; one segment holds %d beside its replay"
                             % (q, end - first, most))
        out.append(Piece(q, first, end - first, (first - a) // bf, (end - first) // bf))
    return tuple(out)


def _from_e1c(fn, *args):
    try:
        return fn(*args)
    except E1CRefusal as e:
        raise E3CRefusal(e.name, e.detail)


def schedule_of(piece, schedule):
    """The truth records whose pulses lie in the piece, each index less its first frame (E1C's, imported). A pulse a
    bound splits is refused, PIECE_CUT."""
    return _from_e1c(E1CUT.schedule_of, piece, schedule)


def check_joined(training, pieces, schedules, schedule):
    """The training records and the pieces' schedules put back must be the station's own schedule, PIECE_SET."""
    return _from_e1c(E1CUT.check_joined, training, pieces, schedules, schedule)


def read_places(piece, grid=GRID):
    """The local indexes a piece is read at: every grid - 1 + grid q."""
    return range(grid - 1, piece.frames, grid)


def _records(data, count, what, piece):
    if len(data) != count * RECORD_BYTES:
        raise E3CRefusal("RUN_LENGTH", "piece %d: %d bytes of %s, not %d records of %d bytes"
                         % (piece.number, len(data), what, count, RECORD_BYTES))
    return [RECORD.unpack_from(data, i * RECORD_BYTES) for i in range(count)]


def kept_reads(data, piece, grid=GRID):
    """The records of a reads file (one canonical record a read place, in order), each at its stream index: dicts of
    index, epoch, flags and score."""
    places = read_places(piece, grid)
    out = []
    for at, (index, epoch, flags, score) in zip(places, _records(data, len(places), "reads", piece)):
        if index != at:
            raise E3CRefusal("RECORD_ORDER", "piece %d: the read at place %d carries index %d" % (piece.number, at, index))
        out.append({"index": piece.first + at, "epoch": epoch, "flags": flags, "score": score})
    return out


def kept_head(data, piece, count=HEAD):
    """The records of a head file (a run's first `count` records), each at its local index, in order."""
    out = []
    for at, (index, epoch, flags, score) in enumerate(_records(data, min(count, piece.frames), "the head", piece)):
        if index != at:
            raise E3CRefusal("RECORD_ORDER", "piece %d: the head's record %d carries index %d" % (piece.number, at, index))
        out.append({"index": at, "epoch": epoch, "flags": flags, "score": score})
    return out
