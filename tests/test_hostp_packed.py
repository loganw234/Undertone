"""HOSTP: the library's packed read (`Library.packed`, `host.library.Packed`, `parse_packed`) against `records`.

WHAT THIS HOLDS, over `host.fake` (words in a dict: it models no block):
  - `packed` hands back `records`' records, field for field, on 20,000 seeded records that reach every field's
    ends and every allowed flag value (0 to 3, which the card's own records never held), under both profiles, and
    on the scripted kernel's own run; `value`, `record`, `column` and `canonical` agree with them, and `canonical`
    is records.bin's bytes (hw/e0c/timed.py's `canonical`, host/run_case.py's layout);
  - `packed` makes `records`' operations exactly (one Fetch of the same bytes), by both drivers;
  - before its Fetch it refuses as `records` does: no run, RUN_LENGTH, a range outside the run, count 0; and a
    backend that hands back too few bytes;
  - what the library holds of a parse's answer: a place outside, a place that parses, columns not the record's.
The refusals on planted slots are tests/test_hostp_refusals.py's.
"""
import asyncio
import random

import pytest

from spec import constants as C
from model.refusal import Refusal

from host import fake, library as L, ops
from host.drive import Host, run_by_calls, run_by_coroutines
from hw.e0c import timed

PROFILES = sorted(C.PROFILES)
SLOT, RB = L.SLOT, L.RECORD_BYTES
TABLE = [1 << 63]          # the least table the library takes: one entry, 2^63, handed over as nothing
PAD = bytes(SLOT - RB)


def slot_of(rec):
    return L.SLOT_FORMAT.pack(*[rec[name] for name, _b, _s in L.SCORE], PAD)


def field_ends():
    ends = {}
    for name, bits, sign in L.SCORE:
        ends[name] = (0, 3) if name == "flags" else L._field_range(bits, sign)
    return ends


def seeded(n, seed=2026112706):
    """n score records: the first 16 at every field's ends (the flags at 0 and 3), the rest drawn in range."""
    rng, ends, out = random.Random(seed), field_ends(), []
    names = [name for name, _b, _s in L.SCORE]
    for i in range(n):
        if i < 16:
            out.append(dict((name, ends[name][(i >> k) & 1]) for k, name in enumerate(names)))
        else:
            out.append(dict((name, rng.randint(*ends[name])) for name in names))
    return out


def slots_of(recs):
    return b"".join(slot_of(r) for r in recs)


class Kernel(fake.Registers):
    """A backend whose kernel, at krn_start, writes `slots` (bytes, from the run's first slot) at krn_buffer and says
    it wrote `says` records (the run's frames by default); then running for `polls_running` reads, then done."""

    def __init__(self, profile, slots, says=None, polls_running=2):
        super().__init__(fake.identity_words(profile))
        self.slots, self.says, self.polls_running, self.left = slots, says, polls_running, None
        self.on_write[C.REGISTERS["krn_start"][0]] = self._start
        self.on_read[C.REGISTERS["krn_status"][0]] = self._status

    def _start(self, b, word):
        base = fake.value(self, "krn_buffer")
        handle = [h for h, at in self.addresses.items() if at <= base < at + len(self.memory[h])][0]
        at = base - self.addresses[handle]
        self.memory[handle][at:at + len(self.slots)] = self.slots
        frames = fake.value(self, "krn_frames")
        self.words.update(fake.value_words("krn_records", frames if self.says is None else self.says))
        self.left = self.polls_running

    def _status(self, b):
        bits = C.REGISTER_BITS["krn_status"]
        if self.left is None:
            return 0
        if self.left > 0:
            self.left -= 1
            return 1 << bits["running"]
        return 1 << bits["done"]


def finished(profile, slots, frames=None, says=None, library=None, keep=False, backend=None):
    """A run through the library to its end over a Kernel: (host, backend)."""
    frames = len(slots) // SLOT if frames is None else frames
    backend = Kernel(profile, slots, says) if backend is None else backend
    host = Host(backend, library=library)
    host.open()
    host.reset()
    host.start(1, TABLE, frames, [], keep=keep)
    host.finish(50)
    return host, backend


def packed_of(host, *args, **kwargs):
    return run_by_calls(host.library.packed(*args, **kwargs), host.backend, host.trace, "packed")


def same_as_records(p, recs):
    assert len(p) == p.count == len(recs)
    assert [p.record(i) for i in range(len(recs))] == recs
    for name, _b, _s in L.SCORE:
        assert list(p.column(name)) == [r[name] for r in recs], name
        assert [p.value(name, i) for i in (0, len(recs) - 1)] == [recs[0][name], recs[-1][name]], name
    assert p.canonical() == timed.canonical(recs)


@pytest.mark.parametrize("profile", PROFILES)
def test_hostp_packed_is_records_field_for_field_on_seeded_records(profile):
    """Every record of 20,000, each field to its ends and the flags 0 to 3: packed's are records'."""
    recs = seeded(20000)
    assert {r["flags"] for r in recs} == {0, 1, 2, 3}
    host, _b = finished(profile, slots_of(recs))
    got = host.records()
    assert got == recs
    same_as_records(packed_of(host), got)
    part = packed_of(host, 7, 300)
    assert part.first == 7 and [part.record(i) for i in range(300)] == got[7:307]


@pytest.mark.parametrize("profile", PROFILES)
def test_hostp_packed_on_the_scripted_kernels_run(profile):
    backend = fake.scripted_kernel(profile, polls_running=2)
    host = Host(backend)
    host.open()
    host.reset()
    host.start(5, TABLE, 600, [])
    host.finish(20)
    same_as_records(packed_of(host), host.records())


def test_hostp_packed_makes_records_operations_by_both_drivers():
    """One Fetch of the same buffer, offset and size as `records`' own, and nothing else; the coroutine driver
    makes the same and answers the same."""
    host, backend = finished("s16x1", slots_of(seeded(500)))
    mark = len(backend.ops)
    recs = host.records()
    by_records = [ops.key(op) for op in backend.ops[mark:]]
    mark = len(backend.ops)
    p = packed_of(host)
    by_packed = [ops.key(op) for op in backend.ops[mark:]]
    assert by_records == by_packed and [k[0] for k in by_packed] == ["Fetch"]
    trace = []
    q = asyncio.run(run_by_coroutines(host.library.packed(), fake.AsyncRegisters(backend), trace, "packed"))
    assert [ops.key(e.op) for e in trace] == by_packed
    assert q.columns == p.columns
    same_as_records(q, recs)


def test_hostp_packed_refuses_before_its_fetch_as_records_does():
    lib = L.Library()
    with pytest.raises(ValueError) as e:
        run_by_calls(lib.packed(), fake.Registers())
    assert str(e.value) == "no run has finished through this library"
    host, backend = finished("s16x1", slots_of(seeded(40)))
    for first, count in ((-1, 3), (39, 2), (0, 41), (0.5, 1), (0, -1)):
        mark = len(backend.ops)
        with pytest.raises(ValueError) as a:
            host.records(first, count)
        with pytest.raises(ValueError) as b:
            packed_of(host, first, count)
        assert str(a.value) == str(b.value) and backend.ops[mark:] == [], (first, count)
    mark = len(backend.ops)
    empty = packed_of(host, 3, 0)
    assert len(empty) == 0 and empty.canonical() == b"" and host.records(3, 0) == [] and backend.ops[mark:] == []
    assert set(empty.columns) == {name for name, _b, _s in L.SCORE}


def test_hostp_packed_refuses_run_length_as_records_does():
    """A kernel that says 41 records of a run of 40: finish raises RUN_LENGTH, and then so do records and packed,
    with nothing fetched."""
    backend = Kernel("s16x1", slots_of(seeded(40)), says=41)
    host = Host(backend)
    host.open()
    host.reset()
    host.start(1, TABLE, 40, [])
    with pytest.raises(Refusal) as e:
        host.finish(50)
    assert e.value.name == "RUN_LENGTH"
    mark = len(backend.ops)
    with pytest.raises(Refusal) as a:
        host.records()
    with pytest.raises(Refusal) as b:
        packed_of(host)
    assert (a.value.name, a.value.detail) == (b.value.name, b.value.detail) and a.value.name == "RUN_LENGTH"
    assert backend.ops[mark:] == []


class Short(Kernel):
    """A backend that hands back one byte fewer than it was asked for."""

    def do(self, op):
        got = super().do(op)
        return got[:-1] if type(op) is ops.Fetch else got


def test_hostp_packed_refuses_a_short_fetch_as_records_does():
    recs = seeded(30)
    host, _b = finished("s16x1", slots_of(recs), backend=Short("s16x1", slots_of(recs)))
    with pytest.raises(ValueError) as a:
        host.records()
    with pytest.raises(ValueError) as b:
        packed_of(host)
    assert str(a.value) == str(b.value) == "the backend handed back %d bytes for %d" % (30 * SLOT - 1, 30 * SLOT)


def test_hostp_what_the_library_holds_of_a_parses_answer():
    """A place outside the slots, a place parse_slot reads as a record, and columns that are not the score record's
    fields at count each: each a ValueError, named. A place that IS a bad slot is raised by parse_slot (the
    refusals' own file)."""
    recs = seeded(50)
    host, _b = finished("s16x1", slots_of(recs))
    good, _none = L.parse_packed(slots_of(recs), 50)

    def answering(columns, place):
        return lambda data, count: (columns, place)

    cases = [
        (answering(good, 50), "the parse named place 50 of 50 slots"),
        (answering(good, -1), "the parse named place -1 of 50 slots"),
        (answering(good, 7), "the parse named slot 7 as not a record, and parse_slot reads it as one"),
        (answering(dict(good, extra=b""), None), "the parse's columns are not the score record's fields, 50 slots of each"),
        (answering(dict((k, v) for k, v in good.items() if k != "epoch"), None),
         "the parse's columns are not the score record's fields, 50 slots of each"),
        (answering(dict(good, score=good["score"][:-8]), None),
         "the parse's columns are not the score record's fields, 50 slots of each"),
        (answering(list(good.items()), None), "the parse's columns are not the score record's fields, 50 slots of each"),
    ]
    for parse, said in cases:
        with pytest.raises(ValueError) as e:
            packed_of(host, parse=parse)
        assert str(e.value) == said
    same_as_records(packed_of(host, parse=answering(good, None)), recs)


def test_hostp_packed_layout_is_the_definitions():
    """The fields' places and widths are the score record's, in order, and the padding's pieces cover the bytes past
    the record exactly, each the widest its place allows."""
    at = 0
    for (name, bits, sign), (n2, a2, w2, code) in zip(L.SCORE, L.PACKED_FIELDS):
        assert (n2, a2, w2, code) == (name, at, bits // 8, L._CODES[(bits, sign)])
        at += bits // 8
    assert at == RB
    covered = []
    for a, w in L.PADDING:
        assert a % w == 0 and SLOT % w == 0
        covered += list(range(a, a + w))
    assert covered == list(range(RB, SLOT))
    assert L.PADDING == [(21, 1), (22, 2), (24, 8)], "under today's definition: a record of 21 bytes in a slot of 32"
    assert [v for v in range(256) if L.RESERVED_TABLE[v]] == [v for v in range(256) if v & C.FLAGS_RESERVED_MASK]


def test_hostp_parse_packed_takes_whole_slots_and_none():
    slots = slots_of(seeded(5))
    for wrong in (slots[:-1], slots + b"\0"):
        with pytest.raises(ValueError) as e:
            L.parse_packed(wrong, 5)
        assert str(e.value) == "%d bytes are not 5 slots" % len(wrong)
    columns, place = L.parse_packed(b"", 0)
    assert place is None and columns == dict((name, b"") for name, _b, _s in L.SCORE)
    columns, place = L.parse_packed(bytearray(slots), 5)
    assert (columns, place) == L.parse_packed(slots, 5), "a bytearray is read as bytes are"


def test_hostp_packed_value_and_column_refuse_what_they_cannot_read(monkeypatch):
    p = L.Packed(0, 2, L.parse_packed(slots_of(seeded(2)), 2)[0])
    for i in (-1, 2, 1.0, True):
        with pytest.raises(IndexError):
            p.value("index", i)
    monkeypatch.setattr(L.sys, "byteorder", "big")
    with pytest.raises(ValueError) as e:
        p.column("score")
    assert "big-endian" in str(e.value)
    assert p.value("score", 1) == seeded(2)[1]["score"], "value reads little-endian on any host"
