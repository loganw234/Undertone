"""The one way S24C's scripts say no. Round 9, parcel S24C; docs/host/s24c.md.

A refusal that means what one of the definition's refusals means carries the definition's name, read from
`spec.constants.REFUSALS`. The names below are this folder's own, the host side's, as `hw/lrnc/errors.py` declares
LRN-C's: they are not part of the contract a bitstream advertises, and none of them is in `spec/`.

Standard library and `spec/` only.
"""
from spec import constants as C

S24C_NAMES = (
    "CASES_EXIST",   # the cases' folder already holds files: cases are written once, into an empty folder
    "CAPS",          # the caps file is not of s24x3, or a case's blob or shape is one its build would refuse
    "SEGMENT",       # a case's records, or its records and its replay, do not fit one memory segment; or first
                     # light's truth records are more than the injector holds before the start
    "TOP_BYTE",      # a channel of the recordings does not take every value of its top byte
    "NOT_SEALED",    # a run's expectation, or the order file, is missing
    "STALE",         # a case was made under another definition than the tree's
)

NAMES = tuple(C.REFUSALS) + S24C_NAMES


class S24CRefusal(ValueError):
    """A named refusal. `name` is one of `NAMES`."""

    def __init__(self, name, detail=""):
        if name not in NAMES:
            raise ValueError("not a declared refusal name: %r" % (name,))
        self.name = name
        self.detail = detail
        super().__init__("%s: %s" % (name, detail) if detail else name)
