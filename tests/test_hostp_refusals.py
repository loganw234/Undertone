"""HOSTP: the packed read refuses as `records` does, on planted slots; and the named controls that show it can fail.

WHAT THIS HOLDS. On every plant below, in a run's slots over `host.fake`, `Library.packed` raises exactly the
refusal `records` raises, name and detail (so `parse_slot`'s: the first bad slot in order, RECORD_SLOT before
RESERVED_BITS within a slot), by the library's own Python path, under both profiles. The plants are the brief's
four (an unwritten slot; a reserved flag; both in one slot; a reserved flag in an earlier slot and an unwritten
slot in a later one), the fourth's reverse, one byte past the record in an earlier slot and a reserved flag in a
later one (an unwritten slot's own flags byte, 0xA5, is reserved too), a byte past the record at byte 21 of an
earlier slot and at byte 30 of a later one and the reverse (two pieces of the padding), a non-zero byte at each
byte past the record, each reserved flag bit, slot 0 and the last slot unwritten: 27; and the slot past what the
kernel wrote.

ITS CONTROLS, each a parse or a library made here, never a change to the shipped code, each with the plant that
must see it: a parse that checks the padding and not the flags; one that names the LAST bad slot; a library that
raises RESERVED_BITS before RECORD_SLOT within a slot by its own raise; a parse whose padding skips the piece of
bytes 22 and 23. Each is first shown to pass the clean slots, so that only the fault fails it.
"""
import pytest

from spec import constants as C
from model.refusal import Refusal

from host import library as L

import test_hostp_packed as P

SLOT, RB = L.SLOT, L.RECORD_BYTES
FLAGS_AT = [f[1] for f in L.PACKED_FIELDS if f[0] == "flags"][0]
BITS = [b for b in range(8) if (1 << b) & C.FLAGS_RESERVED_MASK]
N = 3000
A, B = N // 3, 2 * N // 3


def put(slots, changes):
    b = bytearray(slots)
    for k, at, byte in changes:
        b[k * SLOT + at] = byte
    return bytes(b)


def unwritten(k):
    return [(k, j, L.PATTERN) for j in range(SLOT)]


def reserved(slots, k, bit):
    return [(k, FLAGS_AT, slots[k * SLOT + FLAGS_AT] | (1 << bit))]


def plants(slots):
    """(what, slots, the refusal parse_slot must give: name and slot) for each plant."""
    out = [
        ("an unwritten slot", put(slots, unwritten(A)), ("RECORD_SLOT", A)),
        ("a reserved flag", put(slots, reserved(slots, A, BITS[0])), ("RESERVED_BITS", A)),
        ("both in one slot", put(slots, reserved(slots, A, BITS[-1]) + [(A, RB + 4, 1)]), ("RECORD_SLOT", A)),
        ("a reserved flag early, an unwritten slot later", put(slots, reserved(slots, A, BITS[1]) + unwritten(B)),
         ("RESERVED_BITS", A)),
        ("an unwritten slot early, a reserved flag later", put(slots, unwritten(A) + reserved(slots, B, BITS[2])),
         ("RECORD_SLOT", A)),
        # an unwritten slot's flags byte is 0xA5, itself reserved, so the plant above has a reserved flag at A too;
        # this one has only a byte past the record at A, so the place must be the least over the padding and flags
        ("a byte past the record early, a reserved flag later",
         put(slots, [(A, RB + 5, 1)] + reserved(slots, B, BITS[3])), ("RECORD_SLOT", A)),
        # two bytes past the record in two of the padding's pieces, in two slots, each way: the place must be the
        # least over the pieces, not the last piece's nor the first's
        ("byte 21 early, byte 30 later", put(slots, [(A, RB, 1), (B, SLOT - 2, 1)]), ("RECORD_SLOT", A)),
        ("byte 30 early, byte 21 later", put(slots, [(A, SLOT - 2, 1), (B, RB, 1)]), ("RECORD_SLOT", A)),
    ]
    out += [("byte %d not zero" % p, put(slots, [(B, p, 0x80)]), ("RECORD_SLOT", B)) for p in range(RB, SLOT)]
    out += [("reserved bit %d" % bit, put(slots, reserved(slots, 0, bit)), ("RESERVED_BITS", 0)) for bit in BITS]
    out += [("slot 0 unwritten", put(slots, unwritten(0)), ("RECORD_SLOT", 0)),
            ("the last slot unwritten", put(slots, unwritten(N - 1)), ("RECORD_SLOT", N - 1))]
    return out


CLEAN = P.slots_of(P.seeded(N))
PLANTS = plants(CLEAN)


def refusal(call):
    try:
        call()
    except Refusal as e:
        return e.name, e.detail
    return None


def both(profile, slots, frames=None, library=None, parse=None):
    host, _b = P.finished(profile, slots, frames=frames, library=library)
    return refusal(host.records), refusal(lambda: P.packed_of(host, parse=parse))


def test_hostp_the_plants_are_what_they_say():
    assert len(PLANTS) == 8 + (SLOT - RB) + len(BITS) + 2 == 27
    for what, slots, (name, slot) in PLANTS:
        got = refusal(lambda: [L.parse_slot(slots[i * SLOT:(i + 1) * SLOT], i) for i in range(N)])
        assert got is not None and got[0] == name and got[1].startswith("slot %d" % slot), what


@pytest.mark.parametrize("profile", P.PROFILES)
def test_hostp_packed_refuses_every_plant_as_records_does(profile):
    for what, slots, (name, slot) in PLANTS:
        by_records, by_packed = both(profile, slots)
        assert by_records == by_packed and by_records[0] == name and by_records[1].startswith("slot %d" % slot), what


@pytest.mark.parametrize("profile", P.PROFILES)
def test_hostp_packed_refuses_the_slot_past_what_the_kernel_wrote(profile):
    """The kernel writes 99 slots of a run of 100 and says 100: slot 99 keeps the pattern, RECORD_SLOT, as
    test_host_records holds for records."""
    slots = P.slots_of(P.seeded(99))
    by_records, by_packed = both(profile, slots, frames=100)
    assert by_records == by_packed and by_records[0] == "RECORD_SLOT" and by_records[1].startswith("slot 99's")


def test_hostp_packed_reads_from_first_and_names_the_slot_by_its_place_in_the_run():
    """A bad slot read from `first` is named by its place in the run, as records names it."""
    slots = put(CLEAN, unwritten(A))
    host, _b = P.finished("s16x1", slots)
    a = refusal(lambda: host.records(A - 5, 10))
    b = refusal(lambda: P.packed_of(host, A - 5, 10))
    assert a == b and a[1].startswith("slot %d's" % A)
    assert refusal(lambda: P.packed_of(host, A + 1, 10)) is None


# ------------------------------------------------------------------ the named controls
def padding_only(data, count):
    """A parse that holds the padding and not the flags."""
    columns, _place = L.parse_packed(data, count)
    clean = bytearray(data)
    for i in range(count):
        clean[i * SLOT + FLAGS_AT] &= 0xFF ^ C.FLAGS_RESERVED_MASK
    return columns, L.parse_packed(bytes(clean), count)[1]


def last_bad(data, count):
    """A parse that names the LAST slot that is not a record."""
    columns, place = L.parse_packed(data, count)
    if place is None:
        return columns, None
    last = place
    for i in range(place, count):
        if L.parse_packed(data[i * SLOT:(i + 1) * SLOT], 1)[1] is not None:
            last = i
    return columns, last


def skips_22(data, count):
    """A parse whose padding check leaves out the piece of bytes 22 and 23."""
    columns, _place = L.parse_packed(data, count)
    clean = bytearray(data)
    for i in range(count):
        clean[i * SLOT + 22:i * SLOT + 24] = b"\0\0"
    return columns, L.parse_packed(bytes(clean), count)[1]


class FlagsFirst(L.Library):
    """A library that raises RESERVED_BITS before RECORD_SLOT within a slot, by its own raise."""

    def packed(self, first=0, count=None, parse=None):
        def flags_first(data, n):
            columns, place = L.parse_packed(data, n)
            if place is not None:
                flags = data[place * SLOT + FLAGS_AT]
                if flags & C.FLAGS_RESERVED_MASK:
                    raise Refusal("RESERVED_BITS", "slot %d: flags 0x%02X" % (first + place, flags))
            return columns, place
        return (yield from super().packed(first, count, flags_first))


def test_hostp_control_a_parse_that_holds_no_flags_passes_a_reserved_flag():
    assert both("s16x1", CLEAN, parse=padding_only) == (None, None)
    what, slots, _want = PLANTS[1]
    by_records, by_packed = both("s16x1", slots, parse=padding_only)
    print("CONTROL padding only, %s: records %r; packed %r" % (what, by_records, by_packed))
    assert by_records[0] == "RESERVED_BITS" and by_packed is None


def test_hostp_control_a_parse_that_names_the_last_bad_slot_is_refused_at_the_later_slot():
    assert both("s16x1", CLEAN, parse=last_bad) == (None, None)
    what, slots, _want = PLANTS[3]
    by_records, by_packed = both("s16x1", slots, parse=last_bad)
    print("CONTROL last bad slot, %s: records %r; packed %r" % (what, by_records, by_packed))
    assert by_records[0] == "RESERVED_BITS" and by_packed[0] == "RECORD_SLOT" and by_packed != by_records


def test_hostp_control_a_library_that_raises_flags_first_differs_on_both_in_one_slot():
    assert both("s16x1", CLEAN, library=FlagsFirst()) == (None, None)
    what, slots, _want = PLANTS[2]
    by_records, by_packed = both("s16x1", slots, library=FlagsFirst())
    print("CONTROL flags first, %s: records %r; packed %r" % (what, by_records, by_packed))
    assert by_records[0] == "RECORD_SLOT" and by_packed[0] == "RESERVED_BITS"


def test_hostp_control_a_parse_that_skips_bytes_22_and_23_passes_byte_22():
    assert both("s16x1", CLEAN, parse=skips_22) == (None, None)
    (what, slots, _want), = [p for p in PLANTS if p[0] == "byte 22 not zero"]
    by_records, by_packed = both("s16x1", slots, parse=skips_22)
    print("CONTROL skips 22 to 23, %s: records %r; packed %r" % (what, by_records, by_packed))
    assert by_records[0] == "RECORD_SLOT" and by_packed is None
