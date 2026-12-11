"""The one way E3W's card scripts say no (round 10, parcel E3W; docs/host/e3w.md).

A refusal that means what one of the definition's refusals means carries the definition's name, read from
`spec.constants.REFUSALS`: a records file whose length is not its piece's is RUN_LENGTH; a record that carries another
index than its place is RECORD_ORDER. A refusal of stage E3's comparison rules is `learn.errors.LearnRefusal`, under
learn's own names. The names below are this folder's own, the host side's, as `hw/e3c/errors.py` and
`hw/e2k/errors.py` declare theirs: not part of the contract a bitstream advertises, and none of them is in `spec/`.
The first three mean what E3C's names of the same spelling mean, on E3W's stream in place of E3S's.

Standard library and `spec/` only, so the box may import it.
"""
from spec import constants as C

E3W_NAMES = (
    "PIECE_CUT",       # a bound that is not a recording's first frame, bounds that do not rise, a piece that is not
                       # the rule's; a pulse a bound splits
    "PIECE_LENGTH",    # a piece of more frames than one segment holds beside its replay (hw/e3c/cut.py, most_frames)
    "PIECE_SET",       # a replay list that does not tile its piece, each frame once; schedules that do not join back
                       # into the stream's set
    "CASE_SET",        # a station, a rule or a cases folder that is not what the cut was handed or wrote
    "ORDER_SET",       # an order that is not one of the rule's candidates, or a station's order not committed
    "RECORDING_SET",   # rule 6: a recording whose payload's SHA-256, or whose frames, are not blocks.json's for its
                       # file, refused before any of its frames is handed on
    "NAMED_SET",       # the card's side: a software part that is not the station's, or whose sets do not pack to its
                       # hashes; a model learn run whose set is not the part's
    "PIECE_READS",     # the premise: a model's reads over its runs that are not the statistics' reads of the
                       # continuous held-out stretch, each once
)

NAMES = tuple(C.REFUSALS) + E3W_NAMES


class E3WRefusal(ValueError):
    """A named refusal. `name` is one of `NAMES`."""

    def __init__(self, name, detail=""):
        if name not in NAMES:
            raise ValueError("not a declared refusal name: %r" % (name,))
        self.name = name
        self.detail = detail
        super().__init__("%s: %s" % (name, detail) if detail else name)
