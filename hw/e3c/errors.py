"""The one way E3C's scripts say no.

A refusal that means what one of the definition's refusals means carries the definition's name, read from
`spec.constants.REFUSALS`: a kept read whose record carries another index than its place is RECORD_ORDER; a records or
reads file whose length is not its piece's is RUN_LENGTH. A refusal of stage E3's comparison rules is
`learn.errors.LearnRefusal`, under learn's and E3's own names (INJECTION_SET, TRAINED_ON). The names below are this
folder's own, the host side's, as `hw/e1c/errors.py` declares E1C's: not part of the contract a bitstream advertises,
and none of them is in `spec/`. The first four mean what E1C's names of the same spelling mean, on stage E3's grid of
whole blocks in place of E1's grid of 64 frames.

Standard library and `spec/` only, so the box may import it.
"""
from spec import constants as C

E3C_NAMES = (
    "PIECE_CUT",       # a piece's first frame not a held-out block's first frame; a gap, an overlap or an empty piece;
                       # a pulse a bound splits
    "PIECE_LENGTH",    # a piece of more frames than one segment holds beside its replay (hw/e3c/cut.py, most_frames)
    "PIECE_SET",       # schedules that do not join back into the station's committed set; case folders that are not
                       # the stated cut, each piece once
    "LEARNED_SET",     # a set the desktop trained that is not the set the station's reference part carries
    "RECORDING_SET",   # a recording missing, not one recording of the block's frames, or whose payload is not its row's
                       # SHA-256 (vectors/e3s/blocks.json for a stated station)
    "CASE_SET",        # a station, a plan or a set of blocks that is not the stated one, or a cases folder that is not
                       # what `cases` wrote
    "PIECE_READS",     # the premise: a model read that is not the statistics' read of the same samples
)

NAMES = tuple(C.REFUSALS) + E3C_NAMES


class E3CRefusal(ValueError):
    """A named refusal. `name` is one of `NAMES`."""

    def __init__(self, name, detail=""):
        if name not in NAMES:
            raise ValueError("not a declared refusal name: %r" % (name,))
        self.name = name
        self.detail = detail
        super().__init__("%s: %s" % (name, detail) if detail else name)
