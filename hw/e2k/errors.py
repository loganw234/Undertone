"""The one way E2K's card scripts say no (round 9, parcel E2K; docs/model/e2k.md, "The card's side").

A refusal that means what one of the definition's refusals means carries the definition's name, read from
`spec.constants.REFUSALS`: a records file whose length is not its piece's is RUN_LENGTH; a record that carries another
index than its place is RECORD_ORDER. A refusal of stage E2's comparison rules is `learn.errors.LearnRefusal`, under
learn's own names. The names below are this folder's own, the host side's, as `hw/e3c/errors.py` declares E3C's: not
part of the contract a bitstream advertises, and none of them is in `spec/`. The first three mean what E3C's names of
the same spelling mean, on E2K's recordings in place of E3's blocks.

Standard library and `spec/` only, so the box may import it.
"""
from spec import constants as C

E2K_NAMES = (
    "PIECE_CUT",       # a bound that is not on the grid of 64 from H, or not a recording's first frame; bounds that
                       # do not rise from H; a pulse a bound splits
    "PIECE_LENGTH",    # a piece of more frames than one segment holds beside its replay (hw/e3c/cut.py, most_frames)
    "PIECE_SET",       # a replay list that does not tile its piece, each frame once (a gap, a repeat, a recording
                       # that crosses the piece's edge); schedules that do not join back into the form's set
    "CASE_SET",        # a plan, a part or a cases folder that is not what `cases` was handed or wrote
    "NAMED_SET",       # the named set made by the model's run is not the one the software part carries
    "PIECE_READS",     # the premise: a model read of a piece that is not the statistics' read of the continuous stream
    "SCRIPT_WINDOW",   # the model's run at the canonical placements does not take every operation
)

NAMES = tuple(C.REFUSALS) + E2K_NAMES


class E2KRefusal(ValueError):
    """A named refusal. `name` is one of `NAMES`."""

    def __init__(self, name, detail=""):
        if name not in NAMES:
            raise ValueError("not a declared refusal name: %r" % (name,))
        self.name = name
        self.detail = detail
        super().__init__("%s: %s" % (name, detail) if detail else name)
