"""The XRT backend: the seam's seven operations on the card, or under XRT's hardware emulation.

XRT 2.14 reaches a user-managed kernel's registers only from C++ (`xrt::ip`;
its Python binding has no `ip`, read by the lead in cft2204 on 2026-11-24). So
this file calls a small C++ shim, host/xrt_shim.cpp, through `ctypes`, which is
the standard library. The shim is compiled by whoever runs this, against the
machine's XRT; its first lines give the command. Nothing here can be compiled
or run on the desktop: there is no XRT there.

What each operation is, in XRT's own calls (the shim makes one call each):

    Read, Write    xrt::ip::read_register, write_register
    WriteMany      write_register in a loop in C++, in order: one Python call for a batch
    Pause          time.sleep(pause_seconds), 0 by default
    Allocate       xrt::bo(device, size, normal, the memory group of the kernel's buffer argument)
    Fill           bo.write of the bytes at their offset, THEN bo.sync(XCL_BO_SYNC_BO_TO_DEVICE) of
                   [0, offset + length): from the buffer's first byte
    Fetch          bo.sync(XCL_BO_SYNC_BO_FROM_DEVICE) of [0, offset + size), from the buffer's first
                   byte, THEN bo.read of [offset, offset + size)

The two orders are this file's, and are held by tests/test_host_xrt.py against
a fake shim that keeps a host copy and a device copy of every buffer; its
control is a backend that reads before it syncs.

EVERY SYNC STARTS AT THE BUFFER'S FIRST BYTE. Under hardware emulation, XRT
2.14's bo.sync(direction, size, offset) moved [offset, size), not [offset,
offset + size), and zeroed the rest of the host's range (the lead's probe,
2026-11-24, data/BUILD/hwemu_probe_sync.txt in the round's folder): a Fetch at
the guard's offset read the last 124 slots as zeros. A sync of [0, offset +
size) moves the bytes asked for under either reading of the call, and some
before them, which is harmless: a Fetch also brings the device's bytes before
its offset into the host's copy, and a Fill also sends the host's copy of the
bytes before its offset to the device, which the library does only at offset
0, before a start. Whether the card's XRT 2.19 reads the call either way is
the lead's to probe on the card. The fake shim's tests hold the backend under
both readings. On the card, 2026-11-25, XRT 2.19 moved [offset, offset +
size) and left the rest (docs/studies/CARD-first-light.md, row C13); that
probe's range ends at the buffer's end, so it does not tell [offset, offset +
size) from [offset, end), only that the card's XRT does not stop at `size`.

THE MEMORY GROUP is found by the shim from the xclbin: the kernel's argument
whose register offset is `krn_buffer`'s, by OFFSET and never by name (XRT
called the lead's trial argument "buffer_r" where its kernel.xml said
"buffer"). `memory_group` overrides it.

A FAILURE OF XRT is Python's OSError, with the shim's message, raised at the
call that failed and never dropped: it is not a refusal of the contract.

THE C++ PARSE (round 6, parcel HOSTP; docs/host/hostp.md). A shim built with
host/slot_parse.cpp beside host/xrt_shim.cpp exports `ut_parse_slots`, and
`Backend.parse_slots` is then a `SlotParse` of it: the `parse` that
host.library's `packed` takes, answering as `host.library.parse_packed` does.
A shim built without it leaves `parse_slots` None, and `packed` reads by the
library's own Python path. `load_parse(path)` loads the parse alone from any
library that exports it, for hw/e0c/routes.py. The Fetch is not changed.

WHAT IT CANNOT SEE: whether a write landed (a PCIe write is posted, and
`write_register` returns before it lands); whatever XRT does inside one call;
whether the memory group found is the one the kernel's master reaches.
"""
import ctypes
import os
import time

from spec import constants as C

from host import library as L
from host.ops import Read, Write, WriteMany, Pause, Allocate, Fill, Fetch, Buffer

ERROR_BYTES = 1024
SHIM_VARIABLE = "UNDERTONE_XRT_SHIM"      # where the compiled shim is, when no path is given


class SlotParse:
    """The C++ parse, host/slot_parse.cpp's `ut_parse_slots`, from a library that exports it (round 6, HOSTP).

    Called `(data, count)`, it answers as `host.library.parse_packed` does: (columns, the place of the first slot
    that is not a record, or None). `data` (bytes) goes to C without a copy; each column is a bytearray that C
    fills, given by address. The layout C is handed (the slot, the record's bytes, each field's first byte and
    width, the flags' byte, the reserved mask) is made here once, from the definition: the C++ retypes none of it.
    A layout C refuses, or any non-zero return, is an OSError with C's message, as the shim's failures are."""

    def __init__(self, cdll):
        u32, u64 = ctypes.c_uint32, ctypes.c_uint64
        fn = cdll.ut_parse_slots                    # AttributeError when the library does not export it
        fn.argtypes = [ctypes.c_char_p, u64, u32, u32, u32, ctypes.POINTER(u32), ctypes.POINTER(u32), u32, u32,
                       ctypes.POINTER(ctypes.c_void_p), ctypes.POINTER(u64), ctypes.c_char_p, ctypes.c_size_t]
        fn.restype = ctypes.c_int
        self.fn = fn
        self.names = [f[0] for f in L.PACKED_FIELDS]
        self.widths = [f[2] for f in L.PACKED_FIELDS]
        self.offsets_c = (u32 * len(self.names))(*[f[1] for f in L.PACKED_FIELDS])
        self.widths_c = (u32 * len(self.names))(*self.widths)
        self.flags_at = [f[1] for f in L.PACKED_FIELDS if f[0] == "flags"][0]

    def __call__(self, data, count):
        data = data if isinstance(data, bytes) else bytes(data)
        if len(data) != count * L.SLOT:
            raise ValueError("%d bytes are not %d slots" % (len(data), count))
        columns = [bytearray(w * count) for w in self.widths]
        if count == 0:
            return dict(zip(self.names, columns)), None
        views = [(ctypes.c_char * len(c)).from_buffer(c) for c in columns]     # held until C has returned
        pointers = (ctypes.c_void_p * len(views))(*[ctypes.addressof(v) for v in views])
        bad = ctypes.c_uint64()
        err = ctypes.create_string_buffer(ERROR_BYTES)
        rc = self.fn(data, count, L.SLOT, L.RECORD_BYTES, len(views), self.offsets_c, self.widths_c, self.flags_at,
                     C.FLAGS_RESERVED_MASK, pointers, ctypes.byref(bad), err, ERROR_BYTES)
        del views
        if rc != 0:
            raise OSError("C++ parse ut_parse_slots: %s" % (err.value.decode("utf-8", "replace") or "rc %d" % rc))
        return dict(zip(self.names, columns)), (None if bad.value == count else bad.value)


def load_parse(path):
    """The C++ parse alone, from a compiled library at `path` that exports ut_parse_slots."""
    return SlotParse(ctypes.CDLL(path))


def parse_of(cdll):
    """A SlotParse of `cdll` when it exports ut_parse_slots; None when it does not (a shim built without
    host/slot_parse.cpp)."""
    if not hasattr(cdll, "ut_parse_slots"):
        return None
    return SlotParse(cdll)


class CtypesShim:
    """The shim's C functions, each checked: a non-zero return is an OSError with the shim's own message."""

    def __init__(self, path):
        self.lib = ctypes.CDLL(path)
        u32, u64, vp, cp, sz = ctypes.c_uint32, ctypes.c_uint64, ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t
        tail = [cp, sz]
        sigs = {
            "ut_open": [cp, ctypes.c_uint, cp, u32, ctypes.c_int, ctypes.POINTER(vp), ctypes.POINTER(ctypes.c_int)],
            "ut_read": [vp, u32, ctypes.POINTER(u32)],
            "ut_write": [vp, u32, u32],
            "ut_write_many": [vp, ctypes.POINTER(u32), ctypes.POINTER(u32), sz],
            "ut_alloc": [vp, u64, ctypes.POINTER(vp), ctypes.POINTER(u64)],
            "ut_bo_write": [vp, vp, u64, ctypes.c_char_p, u64],
            "ut_bo_sync_to": [vp, vp, u64, u64],
            "ut_bo_sync_from": [vp, vp, u64, u64],
            "ut_bo_read": [vp, vp, u64, ctypes.c_char_p, u64],
            "ut_free": [vp, vp],
        }
        for name, args in sigs.items():
            fn = getattr(self.lib, name)
            fn.argtypes = args + tail
            fn.restype = ctypes.c_int
        self.lib.ut_close.argtypes = [vp]
        self.lib.ut_close.restype = None
        self.parse = parse_of(self.lib)         # None for a shim built without host/slot_parse.cpp

    def _call(self, name, *args):
        err = ctypes.create_string_buffer(ERROR_BYTES)
        rc = getattr(self.lib, name)(*(args + (err, ERROR_BYTES)))
        if rc != 0:
            raise OSError("XRT shim %s: %s" % (name, err.value.decode("utf-8", "replace") or "rc %d" % rc))

    def open(self, xclbin, device, cu_name, buffer_offset, memory_group):
        handle, group = ctypes.c_void_p(), ctypes.c_int()
        self._call("ut_open", xclbin.encode(), device, cu_name.encode(), buffer_offset, memory_group,
                   ctypes.byref(handle), ctypes.byref(group))
        return handle, group.value

    def close(self, handle):
        self.lib.ut_close(handle)

    def read(self, handle, where):
        word = ctypes.c_uint32()
        self._call("ut_read", handle, where, ctypes.byref(word))
        return word.value

    def write(self, handle, where, word):
        self._call("ut_write", handle, where, word)

    def write_many(self, handle, pairs):
        n = len(pairs)
        wheres = (ctypes.c_uint32 * n)(*[p[0] for p in pairs])
        words = (ctypes.c_uint32 * n)(*[p[1] for p in pairs])
        self._call("ut_write_many", handle, wheres, words, n)

    def alloc(self, handle, size):
        bo, address = ctypes.c_void_p(), ctypes.c_uint64()
        self._call("ut_alloc", handle, size, ctypes.byref(bo), ctypes.byref(address))
        return bo, address.value

    def bo_write(self, handle, bo, at, data):
        self._call("ut_bo_write", handle, bo, at, bytes(data), len(data))

    def bo_sync_to(self, handle, bo, at, size):
        self._call("ut_bo_sync_to", handle, bo, at, size)

    def bo_sync_from(self, handle, bo, at, size):
        self._call("ut_bo_sync_from", handle, bo, at, size)

    def bo_read(self, handle, bo, at, size):
        out = ctypes.create_string_buffer(size)
        self._call("ut_bo_read", handle, bo, at, out, size)
        return out.raw

    def free(self, handle, bo):
        self._call("ut_free", handle, bo)


class Backend:
    """The seam's operations on XRT. `shim` is a CtypesShim, or a test's fake with the same methods."""

    def __init__(self, xclbin, device=0, cu_name="undertone_krnl", memory_group=-1, shim=None, shim_path=None,
                 pause_seconds=0.0):
        if shim is None:
            path = shim_path or os.environ.get(SHIM_VARIABLE)
            if not path:
                raise OSError("no XRT shim: give shim_path or set %s to the compiled host/xrt_shim.cpp" % SHIM_VARIABLE)
            shim = CtypesShim(path)
        self.shim = shim
        self.parse_slots = getattr(shim, "parse", None)     # the C++ parse for `packed`, or None (round 6, HOSTP)
        self.pause_seconds = pause_seconds
        self.handle, self.memory_group = shim.open(xclbin, device, cu_name, C.REGISTERS["krn_buffer"][0], memory_group)
        self.buffers = []

    def now(self):
        return time.perf_counter_ns()

    def do(self, op):
        kind = type(op)
        if kind is Read:
            return self.shim.read(self.handle, op.offset)
        if kind is Write:
            self.shim.write(self.handle, op.offset, op.word)
            return None
        if kind is WriteMany:
            if op.pairs:
                self.shim.write_many(self.handle, op.pairs)
            return None
        if kind is Pause:
            if self.pause_seconds:
                time.sleep(self.pause_seconds)
            return None
        if kind is Allocate:
            bo, address = self.shim.alloc(self.handle, op.size)
            self.buffers.append(bo)
            return Buffer(bo, address, op.size)
        if kind is Fill:
            self.shim.bo_write(self.handle, op.buffer.handle, op.offset, op.data)
            self.shim.bo_sync_to(self.handle, op.buffer.handle, 0, op.offset + len(op.data))
            return None
        if kind is Fetch:
            self.shim.bo_sync_from(self.handle, op.buffer.handle, 0, op.offset + op.size)
            return self.shim.bo_read(self.handle, op.buffer.handle, op.offset, op.size)
        raise TypeError("not an operation of the seam: %r" % (op,))

    def close(self):
        """Free every buffer this backend allocated, then the device. A failure is raised after all are tried."""
        failed = None
        for bo in self.buffers:
            try:
                self.shim.free(self.handle, bo)
            except OSError as e:
                failed = failed or e
        self.buffers = []
        self.shim.close(self.handle)
        if failed is not None:
            raise failed

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False
