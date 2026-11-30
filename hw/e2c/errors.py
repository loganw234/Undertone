"""The one way E2C's scripts say no.

A refusal that means what one of the definition's refusals means carries the definition's name, read from
`spec.constants.REFUSALS` (a records file whose length is not its frames' is RUN_LENGTH; a read whose record carries
another index is RECORD_ORDER). The names below are this folder's own, the host side's, as `hw/e1c/errors.py` declares
E1C's: they are not part of the contract a bitstream advertises, and none of them is in `spec/`. Where a name is
spelt as LRN-C's or E1C's, it means what theirs means, for E2's cases.

Standard library and `spec/` only, so the box may import it (it does not).
"""
from spec import constants as C

E2C_NAMES = (
    "CASE_SET",       # a cases folder, an order file or a layout that is not the form's stated one: a run missing or
                      # one too many, a script not the layout's, a piece not the stated cut's
    "NAMED_SET",      # the named set the desktop made is not the software part's, or there is no part to hold it to
    "SCRIPT_WINDOW",  # an operation's canonical placement outside its own window, or a model outcome at it that is not
                      # the layout's intended one (LRN-C's name)
    "SCRIPT_LATCH",   # an operation that lands while an unmade update's QUANTISE_INPUT is latched (LRN-C's name)
    "EDGES_DIFFER",   # the model's run with every operation at its window's lo, or at its hi, is not the canonical
                      # run up to the held-out stretch (LRN-C's name)
    "COUNTS_BY_HAND", # the model's learner ends with counts that are not the layout's, worked by hand (LRN-C's name)
    "PIECE_SAMPLES",  # a piece's samples, made from its own seed and schedule as the card makes them, are not the
                      # continuous stream's over the same frames
    "PIECE_READS",    # the model's read of a piece is not the statistics' read of the continuous stream there
    "PROBE_SET",      # the probe's solve on the model's own records does not give the model's named set
    "PIECE_CUT",      # E1C's: a bound off the grid of 64 from H, a gap, an overlap, a pulse a bound splits
    "PIECE_LENGTH",   # E1C's: a piece of more frames than one buffer holds in one segment (MOST_FRAMES)
    "PIECE_SET",      # E1C's: pieces' schedules that do not join back into the form's own
)

NAMES = tuple(C.REFUSALS) + E2C_NAMES


class E2CRefusal(ValueError):
    """A named refusal. `name` is one of `NAMES`."""

    def __init__(self, name, detail=""):
        if name not in NAMES:
            raise ValueError("not a declared refusal name: %r" % (name,))
        self.name = name
        self.detail = detail
        super().__init__("%s: %s" % (name, detail) if detail else name)
