"""HOSTP: the C++ parse (host/slot_parse.cpp) and its binding (host.backend_xrt.SlotParse) against the Python path.

WHAT THIS HOLDS.
  - host/slot_parse.cpp, compiled here with a driver this file writes, by the PATH's g++ (on this desktop MSYS2's
    mingw32 g++, which builds 32-bit code; the box's is 64-bit Linux g++, so this holds the source as this compiler
    builds it, and nothing of the box's build): on 20,000 seeded slots and on every plant of
    tests/test_hostp_refusals.py, its columns and the place it names are `host.library.parse_packed`'s, byte for
    byte; on a layout made here with one field of each width, 1, 2, 4 and 8 (the score record has no field of 2
    bytes, so its own layout never runs that copy), its columns and place are struct's over the same bytes, clean
    and with faults planted; and it refuses, rc 1 with its message, each layout it cannot take.
  - SlotParse, over a stand-in `ut_parse_slots` that ctypes calls back into (this file's, from the layout it is
    handed, slot by slot): the argument types, the layout made from the definition, the columns handed by address
    and the place handed back give `parse_packed`'s answer on the seeded slots and every plant; a non-zero return
    is an OSError with C's message; and through the XRT backend over the fake shim of tests/test_host_xrt.py,
    `packed` with `Backend.parse_slots` gives `records`' records. A shim without the parse leaves it None.
WITH NO g++ ON THE PATH the compiled tests skip by name, HOSTP-NO-CXX (the lead's ruling, 2026-11-27 12:13).

ITS CONTROL. A binding that hands C the fields' offsets in reverse order, made here (a layout C takes): the
columns it hands back differ from parse_packed's, and the stand-in shows the offsets it was handed.
"""
import ctypes
import os
import random
import shutil
import struct
import subprocess

import pytest

from spec import constants as C

from host import backend_xrt as X
from host import library as L
from host.ops import Allocate
from host.drive import run_by_calls

import test_hostp_packed as P
import test_hostp_refusals as R
import test_host_xrt as HX

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLOT, RB = L.SLOT, L.RECORD_BYTES
OFFSETS = [f[1] for f in L.PACKED_FIELDS]
WIDTHS = [f[2] for f in L.PACKED_FIELDS]
FLAGS_AT = R.FLAGS_AT

DRIVER = r"""
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <vector>

extern "C" int ut_parse_slots(const unsigned char *, std::uint64_t, std::uint32_t, std::uint32_t, std::uint32_t,
                              const std::uint32_t *, const std::uint32_t *, std::uint32_t, std::uint32_t, void **,
                              std::uint64_t *, char *, std::size_t);

// argv[1]: n (u64), slot, record_bytes, nfields, offsets[nfields], widths[nfields], flags_offset, mask (u32 each),
// then the slots. argv[2]: rc (i32), first_bad (u64), the message (256 bytes), then each column.
int main(int argc, char **argv) {
    if (argc != 3) return 2;
    std::FILE *f = std::fopen(argv[1], "rb");
    if (!f) return 3;
    std::vector<unsigned char> in;
    unsigned char buf[65536];
    std::size_t got;
    while ((got = std::fread(buf, 1, sizeof buf, f)) > 0) in.insert(in.end(), buf, buf + got);
    std::fclose(f);
    std::size_t at = 0;
    auto u32 = [&]() { std::uint32_t v; std::memcpy(&v, in.data() + at, 4); at += 4; return v; };
    std::uint64_t n;
    std::memcpy(&n, in.data(), 8);
    at = 8;
    std::uint32_t slot = u32(), record = u32(), nf = u32();
    std::vector<std::uint32_t> offs(nf), wids(nf);
    for (std::uint32_t i = 0; i < nf; ++i) offs[i] = u32();
    for (std::uint32_t i = 0; i < nf; ++i) wids[i] = u32();
    std::uint32_t flags = u32(), mask = u32();
    std::vector<std::vector<unsigned char>> cols(nf);
    std::vector<void *> ptrs(nf);
    for (std::uint32_t i = 0; i < nf; ++i) {
        cols[i].assign(static_cast<std::size_t>(n) * (wids[i] <= 8 ? wids[i] : 0) + 1, 0);
        ptrs[i] = cols[i].data();
    }
    std::uint64_t bad = 12345;
    char err[256] = {0};
    int rc = ut_parse_slots(in.data() + at, n, slot, record, nf, offs.data(), wids.data(), flags, mask,
                            nf ? ptrs.data() : nullptr, &bad, err, sizeof err);
    std::FILE *o = std::fopen(argv[2], "wb");
    if (!o) return 4;
    std::fwrite(&rc, 4, 1, o);
    std::fwrite(&bad, 8, 1, o);
    std::fwrite(err, 1, sizeof err, o);
    if (rc == 0)
        for (std::uint32_t i = 0; i < nf; ++i) std::fwrite(cols[i].data(), 1, static_cast<std::size_t>(n) * wids[i], o);
    std::fclose(o);
    return 0;
}
"""


@pytest.fixture(scope="module")
def driver(tmp_path_factory):
    gxx = shutil.which("g++")
    if gxx is None:
        pytest.skip("HOSTP-NO-CXX: no g++ on the PATH, so host/slot_parse.cpp is not compiled here")
    d = tmp_path_factory.mktemp("cxx")
    src = d / "driver.cpp"
    src.write_text("#include <cstring>\n" + DRIVER, encoding="utf-8")
    exe = str(d / ("driver.exe" if os.name == "nt" else "driver"))
    cmd = [gxx, "-std=c++17", "-O2", "-Wall", "-Wextra", "-Werror", os.path.join(ROOT, "host", "slot_parse.cpp"),
           str(src), "-o", exe] + (["-static"] if os.name == "nt" else [])
    made = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    assert made.returncode == 0, made.stdout + made.stderr
    return exe, d


def run_driver(driver, slots, n=None, slot=SLOT, record=RB, offsets=OFFSETS, widths=WIDTHS, flags=FLAGS_AT,
               mask=C.FLAGS_RESERVED_MASK):
    exe, d = driver
    n = len(slots) // SLOT if n is None else n
    head = struct.pack("<QIII", n, slot, record, len(offsets)) + struct.pack("<%dI" % len(offsets), *offsets)
    head += struct.pack("<%dI" % len(widths), *widths) + struct.pack("<II", flags, mask)
    (d / "in.bin").write_bytes(head + slots)
    ran = subprocess.run([exe, str(d / "in.bin"), str(d / "out.bin")], capture_output=True, timeout=120)
    assert ran.returncode == 0, ran
    out = (d / "out.bin").read_bytes()
    rc, bad = struct.unpack_from("<iQ", out, 0)
    message = out[12:12 + 256].split(b"\0")[0].decode()
    columns, at = [], 12 + 256
    if rc == 0:
        for width in widths:                       # the columns in the order of the layout handed in
            columns.append(out[at:at + n * width])
            at += n * width
    if rc == 0 and (offsets, widths) == (OFFSETS, WIDTHS):
        columns = dict(zip([f[0] for f in L.PACKED_FIELDS], columns))
    return rc, (None if bad == n else bad), columns, message


SEEDED = P.slots_of(P.seeded(20000))


def test_hostp_cxx_parse_is_the_python_paths_on_seeded_slots_and_every_plant(driver):
    rc, place, columns, _m = run_driver(driver, SEEDED)
    want_columns, want_place = L.parse_packed(SEEDED, 20000)
    assert rc == 0 and place is None and columns == want_columns
    for what, slots, (name, slot) in R.PLANTS:
        rc, place, columns, _m = run_driver(driver, slots)
        want_columns, want_place = L.parse_packed(slots, R.N)
        assert rc == 0 and place == want_place == slot and columns == want_columns, what


def by_struct(slots, n, slot, record, offsets, widths, flags, mask):
    """What ut_parse_slots must answer, made without it: each field's values by struct over the slots, packed again
    little-endian, and the first slot whose bytes past the record are not zero or whose flags hold a masked bit."""
    columns = []
    for at, width in zip(offsets, widths):
        code = {1: "B", 2: "H", 4: "I", 8: "Q"}[width]
        values = [struct.unpack_from("<" + code, slots, i * slot + at)[0] for i in range(n)]
        columns.append(struct.pack("<%d%s" % (n, code), *values))
    bad = [i for i in range(n) if slots[i * slot + flags] & mask or any(slots[i * slot + record:(i + 1) * slot])]
    return columns, (bad[0] if bad else None)


def test_hostp_cxx_parse_copies_a_field_of_each_width_on_a_layout_of_each(driver):
    """The score record has fields of 8, 4 and 1 bytes and none of 2, so no layout of the definition runs the C++'s
    copy of a 2-byte field (VHOSTP's finding, the lead's entry of 15:13). A layout made here has one field of each
    width, 1, 2, 4 and 8, each but the first at an offset its width does not divide, in a record of 15 bytes and a
    slot of 24, the 1-byte field the flags with bits 4 to 7 reserved: the C++'s columns and place are struct's, on
    3,000 slots whose fields are drawn at random, clean and with each kind of fault planted."""
    rng = random.Random(2026112715)
    n, slot, record, offsets, widths, flags, mask = 3000, 24, 15, [0, 1, 3, 7], [1, 2, 4, 8], 0, 0xF0
    clean = bytearray()
    for _i in range(n):
        clean += bytes([rng.randrange(16)]) + rng.randbytes(record - 1) + bytes(slot - record)
    clean = bytes(clean)
    two = struct.unpack_from("<%dH" % n, by_struct(clean, n, slot, record, offsets, widths, flags, mask)[0][1])
    assert sum(1 for v in two if v >> 8 and v & 0xFF) > n // 2, "the 2-byte field's two bytes both vary"
    cases = [("clean", clean)]
    for what, changes in (("a byte past the record at 1000", [(1000, 20, 1)]), ("a reserved flag at 1000", [(1000, 0, 0x80)]),
                          ("a byte past the record at 2000, a reserved flag at 1000", [(2000, 15, 4), (1000, 0, 0x10)]),
                          ("the last byte of the last slot", [(n - 1, slot - 1, 0xFF)])):
        b = bytearray(clean)
        for k, at, byte in changes:
            b[k * slot + at] |= byte
        cases.append((what, bytes(b)))
    for what, slots in cases:
        rc, place, columns, message = run_driver(driver, slots, n=n, slot=slot, record=record, offsets=offsets,
                                                 widths=widths, flags=flags, mask=mask)
        want_columns, want_place = by_struct(slots, n, slot, record, offsets, widths, flags, mask)
        assert (rc, message) == (0, ""), what
        assert place == want_place and columns == want_columns, what
    assert [by_struct(s, n, slot, record, offsets, widths, flags, mask)[1] for _w, s in cases] == \
        [None, 1000, 1000, 1000, n - 1], "the plants are what they say"


def test_hostp_cxx_parse_refuses_a_layout_it_cannot_take(driver):
    few = SEEDED[:10 * SLOT]
    cases = [
        (dict(widths=[8, 4, 1, 3]), "ut_parse_slots: field 3 of 3 bytes at byte 13"),
        (dict(offsets=[0, 8, 12, 14]), "ut_parse_slots: field 3 of 8 bytes at byte 14"),
        (dict(record=33), "ut_parse_slots: a record of 33 bytes past a slot of 32"),
        (dict(flags=21), "ut_parse_slots: flags at byte 21, mask 252, in a record of 21 bytes"),
        (dict(mask=256), "ut_parse_slots: flags at byte 12, mask 256, in a record of 21 bytes"),
        (dict(offsets=[], widths=[]), "ut_parse_slots: 0 fields; 1 to 16 are taken"),
        (dict(offsets=[0] * 17, widths=[1] * 17), "ut_parse_slots: 17 fields; 1 to 16 are taken"),
    ]
    for change, said in cases:
        rc, _place, _cols, message = run_driver(driver, few, n=10, **change)
        assert (rc, message) == (1, said), change


# ------------------------------------------------------------------ the binding, through a stand-in C function
PROTOTYPE = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_uint64, ctypes.c_uint32, ctypes.c_uint32,
                             ctypes.c_uint32, ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(ctypes.c_uint32),
                             ctypes.c_uint32, ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p),
                             ctypes.POINTER(ctypes.c_uint64), ctypes.c_void_p, ctypes.c_size_t)


class StandIn:
    """What the binding's `cdll` is asked for: `ut_parse_slots`, here a function ctypes calls back into, which
    parses slot by slot from the layout it is handed (not the library's code) and records each call's layout."""

    def __init__(self, fail=None):
        self.calls, self.fail = [], fail
        self.ut_parse_slots = PROTOTYPE(self._parse)

    def _parse(self, data, n, slot, record, nf, offsets, widths, flags, mask, columns, first_bad, err, errlen):
        offs, wids = [offsets[i] for i in range(nf)], [widths[i] for i in range(nf)]
        self.calls.append((n, slot, record, offs, wids, flags, mask))
        fail = self.fail
        if any(w not in (1, 2, 4, 8) or o + w > record for o, w in zip(offs, wids)):    # as the C++ refuses
            fail = "a layout it cannot take"
        if fail:
            ctypes.memmove(err, fail.encode() + b"\0", len(fail) + 1)
            return 1
        raw = ctypes.string_at(data, n * slot)
        bad = n
        for i in range(n):
            s = raw[i * slot:(i + 1) * slot]
            if bad == n and (s[flags] & mask or any(s[record:])):
                bad = i
        for f in range(nf):
            col = b"".join(raw[i * slot + offs[f]:i * slot + offs[f] + wids[f]] for i in range(n))
            ctypes.memmove(columns[f], col, len(col))
        first_bad[0] = bad
        return 0


def test_hostp_binding_gives_the_python_paths_answer_through_ctypes():
    stand = StandIn()
    parse = X.SlotParse(stand)
    few = SEEDED[:2000 * SLOT]
    assert parse(few, 2000) == L.parse_packed(few, 2000)
    assert stand.calls[-1] == (2000, SLOT, RB, OFFSETS, WIDTHS, FLAGS_AT, C.FLAGS_RESERVED_MASK)
    for what, slots, (_name, slot) in R.PLANTS[:5] + R.PLANTS[-2:]:
        cols, place = parse(slots, R.N)
        assert place == slot and (cols, place) == L.parse_packed(slots, R.N), what
    cols, place = parse(b"", 0)
    assert place is None and set(cols) == {f[0] for f in L.PACKED_FIELDS} and all(len(c) == 0 for c in cols.values())
    assert parse(bytearray(few), 2000) == L.parse_packed(few, 2000), "a bytearray goes to C as bytes do"
    with pytest.raises(ValueError):
        parse(few[:-1], 2000)


def test_hostp_parse_of_a_library_with_and_without_the_parse():
    assert X.parse_of(object()) is None, "a shim built without host/slot_parse.cpp"
    assert isinstance(X.parse_of(StandIn()), X.SlotParse)


def test_hostp_binding_raises_cs_refusal_as_an_oserror():
    parse = X.SlotParse(StandIn(fail="ut_parse_slots: a layout it cannot take"))
    with pytest.raises(OSError) as e:
        parse(SEEDED[:SLOT * 4], 4)
    assert str(e.value) == "C++ parse ut_parse_slots: ut_parse_slots: a layout it cannot take"


class Reversed(X.SlotParse):
    """The control: a binding that hands C the fields' offsets in reverse order (a layout C takes: each field still
    inside the record, each column its own width)."""

    def __init__(self, cdll):
        super().__init__(cdll)
        self.offsets_c = (ctypes.c_uint32 * len(OFFSETS))(*[RB - o - w for o, w in zip(OFFSETS, WIDTHS)])


def test_hostp_control_binding_with_the_offsets_reversed_differs():
    few = SEEDED[:500 * SLOT]
    stand = StandIn()
    assert X.SlotParse(stand)(few, 500) == L.parse_packed(few, 500)
    got = Reversed(stand)(few, 500)
    want = L.parse_packed(few, 500)
    differ = sorted(name for name in want[0] if got[0][name] != want[0][name])
    print("CONTROL offsets reversed: the stand-in was handed offsets %r; the columns that differ: %s"
          % (stand.calls[-1][3], differ))
    assert stand.calls[-1][3] == [RB - o - w for o, w in zip(OFFSETS, WIDTHS)] and differ


def test_hostp_xrt_backend_carries_the_parse_and_packed_reads_through_it():
    """Over the fake shim of test_host_xrt.py: a shim with no `parse` leaves Backend.parse_slots None; one with it
    hands it on, and `packed` with it reads a buffer the device holds as `records` does."""
    b, _shim = HX.backend()
    assert b.parse_slots is None

    class WithParse(HX.FakeShim):
        parse = X.SlotParse(StandIn())

    b, shim = HX.backend(WithParse())
    assert b.parse_slots is WithParse.parse
    recs = P.seeded(300)
    buf = b.do(Allocate(L.GUARD + 300 * SLOT))
    shim.device[buf.handle][L.GUARD:] = P.slots_of(recs)
    lib = L.Library()
    lib.run_state = L.RunState(buf, 300, [], 1)
    lib.run_state.records = 300
    p = run_by_calls(lib.packed(parse=b.parse_slots), b)
    assert [p.record(i) for i in range(300)] == run_by_calls(lib.records(), b) == recs
