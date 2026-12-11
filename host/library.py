"""The host library's every call, written once, as procedures over the seam's operations.

A procedure is a generator: it yields the operations of `host.ops` and is sent
each one's result. It does no I/O and imports nothing that does, so the same
code drives the simulated kernel (through a coroutine driver) and XRT (through
a call driver): `host.drive` makes both from the list `PROCEDURES`.

THE RULE. A call refuses BEFORE ANY WRITE what it can know from its own inputs
(the blob, the table, the schedule, its numbers) and from the identity and
capability registers. What depends on a block's state it leaves to that block
and READS BACK BY NAME, from the block's refusal register, after each group of
writes; a code read is cleared (a write of 0) and raised. Before a call's first
write it reads the same registers, and one already latched is raised, "latched
before this call", with nothing written. So the library keeps no copy of any
block's state machine. Two exceptions: SWAP_SHAPE for a shadow (the core sees a
shadow's count of words, not its shape), and three things only the host sees,
each raised under the name of what it means: RUN_START (a start that changed
nothing), RUN_LENGTH (a run done with fewer records than asked and nothing
latched) and INJECT_OVERLAP (a run done before the library offered a record).

The library never retries, and never waits without a bound: `finish` polls at
most the number of times it is given, and past it raises Python's TimeoutError
(the lead's ruling, 2026-11-24): a deadline is the caller's, not a refusal of
an input, and the run may still be going.

WHAT IT CANNOT SEE, each a limit of docs/host/host.md: a block that takes a
write and does something else with it (only the comparison with the model sees
that); a refusal of a block it did not write in that call, until a later call
reads it; whether a write landed, other than through a register that says so.
"""
import hashlib
import struct
import sys

from spec import constants as C
from model.refusal import Refusal

from host import blob as B
from host.ops import Read, Write, WriteMany, Pause, Allocate, Fill, Fetch

WORD_BITS = C.BUS["word_bits"]
WORD_BYTES = WORD_BITS // 8
WORD_MASK = (1 << WORD_BITS) - 1
SLOT = C.MEMORY_SLOT_BYTES
PATTERN = 0xA5                    # every byte of a buffer before a start: a slot never written keeps it
GUARD = SLOT * 124                # 3,968 bytes before slot 0: non-zero, and slot 4 starts a page of 4,096
NAME_OF = dict((code, name) for name, code in C.REFUSAL_CODES.items())
KRN = C.REGISTER_BITS["krn_status"]
RUNNING, DONE, REFUSED = (1 << KRN["running"]), (1 << KRN["done"]), (1 << KRN["refused"])
# The four refusal registers, in the chain's order: a block's refusal ends a run, and the kernel's follows it.
CHAIN = (("source", "src_refusal"), ("injector", "inj_refusal"), ("core", "refusal"), ("kernel", "krn_refusal"))
CAPS = tuple(sorted((n for n in C.REGISTERS if n.startswith("cap_")), key=lambda n: C.REGISTERS[n][0]))
TRUTH = C.RECORDS["truth"]
SCORE = C.RECORDS["score"]
INDEX_LIMIT = 1 << 64

# The slot's reader, built from the definition's score record: each field little-endian, then the padding.
_CODES = {(64, "unsigned"): "Q", (64, "signed"): "q", (32, "unsigned"): "I", (32, "signed"): "i",
          (16, "unsigned"): "H", (16, "signed"): "h", (8, "unsigned"): "B", (8, "signed"): "b"}
for _name, _bits, _sign in SCORE:
    if (_bits, _sign) not in _CODES:
        raise ImportError("host/library.py reads fields of 8, 16, 32 and 64 bits; the score record's %s is %d %s"
                          % (_name, _bits, _sign))
RECORD_BYTES = sum(bits for _n, bits, _s in SCORE) // 8
if RECORD_BYTES > SLOT:
    raise ImportError("a score record of %d bytes does not fit a slot of %d" % (RECORD_BYTES, SLOT))
SLOT_FORMAT = struct.Struct("<" + "".join(_CODES[(bits, sign)] for _n, bits, sign in SCORE) + "%ds" % (SLOT - RECORD_BYTES))

# The packed reader (round 6, parcel HOSTP; docs/host/hostp.md), built from the same definition at import: each field
# of the score record, and each piece of the slot past it, is read for every slot by ONE strided copy of the slots
# viewed as items of its width. A width must divide the slot for that view's stride.
_UNSIGNED = {1: "B", 2: "H", 4: "I", 8: "Q"}
PACKED_FIELDS = []               # (name, its first byte in the slot, its width in bytes, its struct code)
_at = 0
for _name, _bits, _sign in SCORE:
    if SLOT % (_bits // 8):
        raise ImportError("host/library.py packs a field whose width divides the slot; %s's %d bytes do not divide %d"
                          % (_name, _bits // 8, SLOT))
    PACKED_FIELDS.append((_name, _at, _bits // 8, _CODES[(_bits, _sign)]))
    _at += _bits // 8
PADDING = []                     # (first byte, width): the bytes past the record, each piece the widest its place allows
_at = RECORD_BYTES
while _at < SLOT:
    _w = [w for w in (8, 4, 2, 1) if _at % w == 0 and _at + w <= SLOT and SLOT % w == 0][0]
    PADDING.append((_at, _w))
    _at += _w
_FIELD = dict((f[0], f) for f in PACKED_FIELDS)
if "flags" not in _FIELD or _FIELD["flags"][2] != 1:
    raise ImportError("host/library.py reads the score record's flags as one byte")
RESERVED_TABLE = bytes(1 if v & C.FLAGS_RESERVED_MASK else 0 for v in range(256))   # a flags byte -> 1 if reserved

PROCEDURES = ("open", "reset", "load", "write_shadow", "commit", "swap", "start", "step", "finish", "run",
              "records", "refusals", "raw_read", "raw_write")

# The learner's calls (round 5, parcel LRN-C; docs/host/lrn-c.md). They are NOT in PROCEDURES, which the two
# drivers of host/drive.py are made from and tests/test_host_drivers.py holds at its fourteen names: they are
# driven by host.drive.run_by_calls and run_by_coroutines, which take any procedure (the lead's ruling,
# 2026-11-26 03:57, question 2).
LEARNER_PROCEDURES = ("lrn_open", "lrn_update", "lrn_commit", "lrn_write_shadow", "lrn_clear", "lrn_registers",
                      "lrn_reset")
# `lrn_reset` is round 7's (parcel E2C; docs/host/e2c.md): the learner's reset of its sums, at lrn_reset_at.
# The packed read (round 6, parcel HOSTP; docs/host/hostp.md), `packed`, is outside PROCEDURES for the same reason,
# and is driven the same way (the lead's ruling, 2026-11-27 12:13, question 4).
LRN_CAPS = ("lrn_cap_count_bits", "lrn_cap_update_frames")
LRN_COUNTS = ("lrn_count0", "lrn_count1", "lrn_skip_start", "lrn_skip_busy", "lrn_skip_full", "lrn_made",
              "lrn_unmade", "lrn_early")
LRN_STATUS = C.REGISTER_BITS["lrn_status"]
for _name in LRN_CAPS + LRN_COUNTS + ("lrn_update_at", "lrn_status", "lrn_refusal", "lrn_reset_at"):
    if _name not in C.REGISTERS:
        raise ImportError("host/library.py reads the learner's register %s, which the definition does not declare" % _name)
# The learner that whitens (round 10, parcel EW; docs/host/ew.md): `lrn_set_order` writes lrn_order, and lrn_open
# reads lrn_cap_order. Both rows are read only for a case that names the order it needs (`lrn_open`'s `order_max`),
# so a case of rounds 5 to 9 makes the same operations and reads the same rows as before, on any image. Not in
# LEARNER_PROCEDURES, whose seven names tests/test_lrn_c_library.py and tests/test_e2c_library.py hold.
WHITEN_PROCEDURES = ("lrn_set_order",)
for _name in ("lrn_order", "lrn_cap_order"):
    if _name not in C.REGISTERS:
        raise ImportError("host/library.py reads the learner's register %s, which the definition does not declare" % _name)


def offset(name, word=0):
    return C.REGISTERS[name][0] + word * WORD_BYTES


def words_of(name, value):
    """A value as the writes that carry it into its row: the lowest word at the lowest offset."""
    first, _access, count = C.REGISTERS[name]
    if not 0 <= value < (1 << (WORD_BITS * count)):
        raise ValueError("%r does not fit %s's %d word(s)" % (value, name, count))
    return [(first + WORD_BYTES * i, (value >> (WORD_BITS * i)) & WORD_MASK) for i in range(count)]


def named(code, detail):
    """The refusal a register's code names. A code no name has is an image that does not speak this definition."""
    if code in NAME_OF:
        return Refusal(NAME_OF[code], detail)
    return Refusal("IMAGE_SPEC", "%s: the code %d, which no declared name has" % (detail, code))


def _is_int(v, lo, hi):
    return type(v) is int and lo <= v <= hi


def _refused_and_still(status):
    """krn_status says a refusal is latched and nothing runs: the kernel will do nothing more on its own."""
    return bool(status & REFUSED) and not status & RUNNING


def _field_range(bits, sign):
    return (-(1 << (bits - 1)), (1 << (bits - 1)) - 1) if sign == "signed" else (0, (1 << bits) - 1)


def check_record(kind, fields_declared, record):
    """RECORD_FIELD, as the model's `records.check` has it: exactly the declared fields, each an int that fits."""
    if not isinstance(record, dict) or set(record) != {f[0] for f in fields_declared}:
        raise Refusal("RECORD_FIELD", "a %s record has exactly the fields %s" % (kind, ", ".join(f[0] for f in fields_declared)))
    for name, bits, sign in fields_declared:
        lo, hi = _field_range(bits, sign)
        if not _is_int(record[name], lo, hi):
            raise Refusal("RECORD_FIELD", "%s.%s = %r does not fit %d %s bits" % (kind, name, record[name], bits, sign))


def pulse_length(pulse_id):
    names = [n for n in sorted(C.PULSE_IDS) if C.PULSE_IDS[n] == pulse_id]
    if type(pulse_id) is not int or len(names) != 1:
        raise Refusal("PULSE_UNKNOWN", "pulse_id %r names no declared pulse" % (pulse_id,))
    return len(C.PULSES[names[0]])


def check_schedule(schedule, frames):
    """The schedule, checked in `model.inject.schedule`'s order by this library's own code; a list of copies."""
    if not isinstance(schedule, (list, tuple)):
        raise Refusal("RECORD_FIELD", "a schedule is a list of truth records")
    out, free_from = [], 0
    for record in schedule:
        check_record("truth", TRUTH, record)
        if record["amplitude_den"] == 0:
            raise Refusal("RECORD_FIELD", "truth.amplitude_den = 0")
        last = record["index"] + pulse_length(record["pulse_id"])
        if record["index"] < free_from:
            raise Refusal("INJECT_OVERLAP", "the record at %d starts before %d, where the one before it ends"
                          % (record["index"], free_from))
        if last > frames:
            raise Refusal("INJECT_PAST_END", "the record at %d ends at %d, past a run of %d frames" % (record["index"], last, frames))
        out.append(dict(record))
        free_from = last
    return out


def check_table(table, most):
    """NOISE_TABLE: not the form the model's tables have; NOISE_RANGE: longer than the build holds."""
    one = 1 << 63
    if not isinstance(table, (list, tuple)) or not table or any(type(v) is not int for v in table):
        raise Refusal("NOISE_TABLE", "a table is a non-empty list of ints")
    if table[-1] != one or any(not 0 <= v < one for v in table[:-1]) or any(a > b for a, b in zip(table, table[1:])):
        raise Refusal("NOISE_TABLE", "a table's entries rise, each below 2^63 but the last, which is 2^63: "
                      "the library hands over every entry but the last")
    if len(table) - 1 > most:
        raise Refusal("NOISE_RANGE", "a table whose largest magnitude is %d; the build holds %d" % (len(table) - 1, most))


def truth_pairs(record):
    """One truth record as its five writes: the index's two words, the pulse, the numerator as a word, the
    denominator last, whose write offers the record."""
    return (words_of("inj_truth_index", record["index"])
            + [(offset("inj_truth_pulse_id"), record["pulse_id"]),
               (offset("inj_truth_amplitude_num"), record["amplitude_num"] & WORD_MASK),
               (offset("inj_truth_amplitude_den"), record["amplitude_den"])])


# ---------------------------------------------------------------- a replay's recordings (round 8, parcel E3C)
#
# A SECOND READER of a recording, on purpose, as host/blob.py is of a blob: the format of model/source.py's docstring
# and its HEADER, written again here from its description, importing nothing of model/ but the refusal. If the library
# took a recording's payload from the model's own reader, a fault in that reader would pass both sides.
# tests/test_e3c_library.py holds the two readers to one answer, under both profiles, on recordings made by the model
# and on each fault alone (docs/host/e3c.md).
RECORDING_MAGIC = b"UNDTSTRM"
RECORDING_VERSION = 1
RECORDING_HEADER = (("magic", 8), ("version", 2), ("sample_bits", 2), ("channels", 2), ("reserved", 2),
                    ("frames", 8), ("sha256", 32))
RECORDING_HEADER_BYTES = sum(size for _name, size in RECORDING_HEADER)
REPLAY_GUARD = 4096              # bytes of the pattern before a replay buffer's first payload byte (docs/host/e3c.md)
# model.source refuses a sample outside its profile's range, SAMPLE_RANGE. Under each profile of the definition every
# value a payload's whole bytes can hold is inside that range, so no payload can meet it and this reader checks no
# sample; a profile under which one could would be passed unseen, so it is refused here, at import.
for _rname, _rprof in sorted(C.PROFILES.items()):
    _rbits = 8 * ((_rprof["sample_bits"] + 7) // 8)
    if (_rprof["sample_min"], _rprof["sample_max"]) != (-(1 << (_rbits - 1)), (1 << (_rbits - 1)) - 1):
        raise ImportError("host/library.py checks no sample of a recording: profile %s's range %d..%d is not every "
                          "value of its %d bits" % (_rname, _rprof["sample_min"], _rprof["sample_max"], _rbits))


def check_recording(data, profile, i=0):
    """One recording's payload, (payload, frames, its SHA-256 in hex), or a refusal by name, in
    model.source.parse_recording's order: fewer bytes than a header, a first field that is not the magic, or a version
    that is not 1, REPLAY_FORMAT; a reserved field not zero, RESERVED_BITS; sample bits or channels not the profile's,
    REPLAY_PROFILE; a payload that is not frames x channels x sample bytes, REPLAY_FORMAT; a payload whose SHA-256 is
    not the header's, REPLAY_HASH. `i` is its place in a replay, for the detail."""
    prof = C.PROFILES[profile]
    if not isinstance(data, (bytes, bytearray)):
        raise Refusal("REPLAY_FORMAT", "recording %d is bytes, not %s" % (i, type(data).__name__))
    data = bytes(data)
    if len(data) < RECORDING_HEADER_BYTES:
        raise Refusal("REPLAY_FORMAT", "recording %d: %d bytes is shorter than the %d-byte header"
                      % (i, len(data), RECORDING_HEADER_BYTES))
    field, at = {}, 0
    for name, size in RECORDING_HEADER:
        raw = data[at:at + size]
        field[name] = raw if name in ("magic", "sha256") else int.from_bytes(raw, "little")
        at += size
    if field["magic"] != RECORDING_MAGIC:
        raise Refusal("REPLAY_FORMAT", "recording %d: the first %d bytes are not %r" % (i, len(RECORDING_MAGIC),
                                                                                       RECORDING_MAGIC))
    if field["version"] != RECORDING_VERSION:
        raise Refusal("REPLAY_FORMAT", "recording %d: format version %d, this library reads %d"
                      % (i, field["version"], RECORDING_VERSION))
    if field["reserved"] != 0:
        raise Refusal("RESERVED_BITS", "recording %d: header reserved = 0x%04X" % (i, field["reserved"]))
    if (field["sample_bits"], field["channels"]) != (prof["sample_bits"], prof["channels"]):
        raise Refusal("REPLAY_PROFILE", "recording %d is %d bits on %d channel(s); the build's profile %s is %d on %d"
                      % (i, field["sample_bits"], field["channels"], profile, prof["sample_bits"], prof["channels"]))
    payload = data[RECORDING_HEADER_BYTES:]
    want = field["frames"] * prof["channels"] * ((prof["sample_bits"] + 7) // 8)
    if len(payload) != want:
        raise Refusal("REPLAY_FORMAT", "recording %d: the header says %d frames, which is %d payload bytes; there are %d"
                      % (i, field["frames"], want, len(payload)))
    digest = hashlib.sha256(payload).digest()
    if digest != field["sha256"]:
        raise Refusal("REPLAY_HASH", "recording %d: the payload's SHA-256 is not the header's" % i)
    return payload, field["frames"], digest.hex()


def _is_digest(h):
    return isinstance(h, str) and len(h) == 64 and all(c in "0123456789abcdef" for c in h)


def check_recordings(recordings, profile, expected=None):
    """A replay's recordings checked, each in order: its own checks (`check_recording`), then, with `expected`, its
    payload's SHA-256 against the caller's (REPLAY_HASH). Refused also, REPLAY_FORMAT: a replay that is not a non-empty
    list of recordings, or that holds no frame. `expected` is None, or a list of lower-case hex SHA-256s, one a
    recording: anything else is the caller's error, ValueError. Writes nothing and reads no register. Returns a dict:
    payloads, frames (each recording's), total (frames), bytes (the payloads'), sha256 (each payload's)."""
    if not isinstance(recordings, (list, tuple)) or not recordings:
        raise Refusal("REPLAY_FORMAT", "a replay is a non-empty list of recordings, not %s" % type(recordings).__name__)
    if expected is not None and (not isinstance(expected, (list, tuple)) or len(expected) != len(recordings)
                                 or not all(_is_digest(h) for h in expected)):
        raise ValueError("expected is None or one lower-case hex SHA-256 a recording (%d), not %r"
                         % (len(recordings), expected if not isinstance(expected, (list, tuple)) else
                            "a list of %d" % len(expected)))
    out = {"payloads": [], "frames": [], "sha256": []}
    for i, data in enumerate(recordings):
        payload, frames, digest = check_recording(data, profile, i)
        if expected is not None and digest != expected[i]:
            raise Refusal("REPLAY_HASH", "recording %d's payload hashes to %s; the caller's is %s" % (i, digest, expected[i]))
        out["payloads"].append(payload)
        out["frames"].append(frames)
        out["sha256"].append(digest)
    out["total"] = sum(out["frames"])
    out["bytes"] = sum(len(x) for x in out["payloads"])
    if out["total"] == 0:
        raise Refusal("REPLAY_FORMAT", "a replay of %d recordings that holds no frame" % len(recordings))
    return out


def replay_bytes(checked):
    """A replay buffer's bytes: REPLAY_GUARD bytes of the pattern, then each payload, in order."""
    return bytes([PATTERN]) * REPLAY_GUARD + b"".join(checked["payloads"])


def replay_read_back(data, checked):
    """What a replay buffer read back holds: (each recording's payload SHA-256 as `data` holds it, in order, and
    whether its guard is still the pattern). `data` is the buffer's bytes from its first, guard and all."""
    if len(data) != REPLAY_GUARD + checked["bytes"]:
        raise ValueError("%d bytes read back of a replay buffer of %d" % (len(data), REPLAY_GUARD + checked["bytes"]))
    out, at = [], REPLAY_GUARD
    for payload in checked["payloads"]:
        out.append(hashlib.sha256(data[at:at + len(payload)]).hexdigest())
        at += len(payload)
    return out, data[:REPLAY_GUARD] == bytes([PATTERN]) * REPLAY_GUARD


def parse_slot(data, n):
    """Slot n of a run as a score record, in the model's own form; RECORD_SLOT or RESERVED_BITS otherwise."""
    *values, pad = SLOT_FORMAT.unpack(data)
    if pad != bytes(len(pad)):
        raise Refusal("RECORD_SLOT", "slot %d's bytes past its record are not zero (%s): nothing wrote a record there"
                      % (n, pad.hex()))
    record = dict((field[0], v) for field, v in zip(SCORE, values))
    if record["flags"] & C.FLAGS_RESERVED_MASK:
        raise Refusal("RESERVED_BITS", "slot %d: flags 0x%02X" % (n, record["flags"]))
    return record


def _plane(view, count, at, width):
    """Bytes `at` to `at + width` of each of `count` slots, packed in order: one strided copy of the slots viewed,
    from byte `at` to the last slot's item, as `width`-byte items. Copied, never interpreted."""
    return view[at:at + SLOT * (count - 1) + width].cast(_UNSIGNED[width])[0::SLOT // width].tobytes()


def parse_packed(data, count):
    """This library's own parse of `count` slots, over the buffer and not slot by slot (round 6, HOSTP).

    Returns (columns, place): for each field of the score record its bytes for every slot in order, and the place
    (from 0) of the first slot in order that is not a record, or None. Not a record is what `parse_slot` refuses:
    a byte past the record not zero, or a reserved flag set. It names the place and raises nothing: `Library.packed`
    hands that one slot to `parse_slot`, so the refusal is parse_slot's own. The XRT backend's C++ parse
    (host/slot_parse.cpp) answers in the same form."""
    view = memoryview(data).cast("B")
    if len(view) != count * SLOT:
        raise ValueError("%d bytes are not %d slots" % (len(view), count))
    if count == 0:
        return dict((name, b"") for name, _a, _w, _c in PACKED_FIELDS), None
    columns = dict((name, _plane(view, count, at, width)) for name, at, width, _c in PACKED_FIELDS)
    first = count
    for at, width in PADDING:
        piece = _plane(view, count, at, width)
        if piece != bytes(len(piece)):
            first = min(first, (len(piece) - len(piece.lstrip(b"\0"))) // width)
    reserved = columns["flags"].translate(RESERVED_TABLE)
    if reserved != bytes(count):
        first = min(first, count - len(reserved.lstrip(b"\0")))
    return columns, (None if first == count else first)


class Packed:
    """A run's score records as packed fields: what `Library.packed` hands back (round 6, HOSTP).

    `first` and `count` are the slots read; `columns` holds, for each field of the score record by name, that
    field's little-endian bytes for each slot in order, `count` times its width. `value`, `record` and `canonical`
    read them on any host; `column` is a memoryview in the host's own byte order, so it is refused (ValueError) on a
    host that is not little-endian."""

    def __init__(self, first, count, columns):
        self.first, self.count, self.columns = first, count, columns

    def __len__(self):
        return self.count

    def value(self, name, i):
        """The field `name` of the record at place `i` (slot `first + i`)."""
        _n, _at, width, code = _FIELD[name]
        if type(i) is not int or not 0 <= i < self.count:
            raise IndexError("place %r of %d records" % (i, self.count))
        return struct.unpack_from("<" + code, self.columns[name], width * i)[0]

    def column(self, name):
        """The field `name` of every record, as a memoryview of ints, without a copy."""
        if sys.byteorder != "little":
            raise ValueError("a column's memoryview reads in the host's byte order, and this host is %s-endian; "
                             "read it by value()" % sys.byteorder)
        return memoryview(self.columns[name]).cast(_FIELD[name][3])

    def record(self, i):
        """The record at place `i` as `parse_slot` gives it: a dict of every field."""
        return dict((name, self.value(name, i)) for name, _a, _w, _c in PACKED_FIELDS)

    def canonical(self):
        """The records' canonical bytes, RECORD_BYTES each in order: what host/run_case.py writes to records.bin."""
        out = bytearray(RECORD_BYTES * self.count)
        for name, at, width, _c in PACKED_FIELDS:
            column = self.columns[name]
            for b in range(width):
                out[at + b::RECORD_BYTES] = column[b::width]
        return bytes(out)


class RunState:
    """What the library knows of the run it started: its buffer, its schedule, and how far it fed it."""

    def __init__(self, buffer, frames, schedule, ahead):
        self.buffer, self.frames, self.schedule, self.ahead = buffer, frames, schedule, ahead
        self.sent = 0                 # truth records written
        self.before = 0               # of those, before the start
        self.least_slack = None       # the least (index - next_index) when a record was written while it ran
        self.records = None           # krn_records, read at the end
        self.peak = None


class ReplayState:
    """What the library knows of the replay it armed (round 8, parcel E3C): its buffer, the recordings checked into it,
    and the size it declared in rpl_size."""

    def __init__(self, buffer, checked, declared, address):
        self.buffer, self.checked, self.declared, self.address = buffer, checked, declared, address


class Library:
    """The procedures. One object holds what the library knows: the identity it read, the shape it loaded,
    the run it started. The drivers in `host.drive` run its procedures."""

    pattern = PATTERN
    guard = GUARD

    def __init__(self):
        self.identity = None
        self.shape = None
        self.run_state = None

    # -------------------------------------------------------------- pieces every call uses

    def _value(self, name):
        value = 0
        for i in range(C.REGISTERS[name][2]):
            w = yield Read(offset(name, i))
            value |= w << (WORD_BITS * i)
        return value

    def _latched(self, registers, what):
        """Raise a refusal already latched in any of these registers, before anything is written.
        Returns how many reads it made."""
        made = 0
        for block, register in CHAIN:
            if register in registers:
                code = yield Read(offset(register))
                made += 1
                if code:
                    raise named(code, "%s: the %s's refusal was latched before this call, and nothing was written"
                                % (what, block))
        return made

    def _after(self, register, what):
        """Read one block's refusal after a group of writes; a code is cleared and raised."""
        code = yield Read(offset(register))
        if code:
            yield Write(offset(register), 0)
            block = [b for b, r in CHAIN if r == register][0]
            raise named(code, "the %s refused %s" % (block, what))
        return code

    def _ident(self):
        if self.identity is None:
            yield from self.open()
        return self.identity

    def _checked(self, blob):
        """The blob read and held to the definition, then to the build: nothing written."""
        ident = yield from self._ident()
        config = B.read(blob)
        self._against(config, ident)
        return config

    # The two places a control of the tests replaces: what the build is held to, and the words written.
    def _against(self, config, ident):
        B.against(config, ident)

    def _words(self, config):
        return [w & WORD_MASK for w in B.words(config)]

    # -------------------------------------------------------------- the calls

    def open(self):
        """Read the identity block and every capability register; refuse an image of another definition.
        Writes nothing."""
        magic = yield from self._value("id")
        version = yield from self._value("spec_version")
        spec_hash = yield from self._value("spec_hash")
        caps = {}
        for name in CAPS:
            caps[name] = yield from self._value(name)
        wrong = []
        if magic != C.BUS["magic"]:
            wrong.append("id 0x%08X, not 0x%08X" % (magic, C.BUS["magic"]))
        if version != C.SPEC_VERSION:
            wrong.append("spec_version %d, not %d" % (version, C.SPEC_VERSION))
        if spec_hash != int(C.SPEC_SHA256, 16):
            wrong.append("spec_hash %064x, not %s" % (spec_hash, C.SPEC_SHA256))
        if caps["cap_coeff_bits"] != C.COEFF_BITS:
            wrong.append("cap_coeff_bits %d, not %d" % (caps["cap_coeff_bits"], C.COEFF_BITS))
        if wrong:
            raise Refusal("IMAGE_SPEC", "; ".join(wrong))
        found = [name for name, p in sorted(C.PROFILES.items())
                 if (p["sample_bits"], p["channels"]) == (caps["cap_sample_bits"], caps["cap_channels"])]
        if len(found) != 1:
            raise Refusal("PROFILE_UNKNOWN", "the build's samples are %d bits on %d channel(s), which no profile is"
                          % (caps["cap_sample_bits"], caps["cap_channels"]))
        self.identity = {"id": magic, "spec_version": version, "spec_hash": spec_hash, "caps": caps,
                         "profile": found[0]}
        return self.identity

    def reset(self):
        """krn_reset: the three blocks and the run back to their reset state. The library forgets its shape."""
        yield Write(offset("krn_reset"), 1)
        codes = []
        for block, register in CHAIN:
            code = yield Read(offset(register))
            codes.append((block, register, code))
        for block, register, code in codes:
            if code:
                yield Write(offset(register), 0)
                raise named(code, "the %s refused the reset" % block)
        self.shape, self.run_state = None, None
        self.replay_state = None      # krn_reset clears the replay's rows (round 8, the lead's ruling A8)

    def load(self, blob, epoch=0):
        """The core configured from a blob and started at an epoch. Returns the shape and the count of words."""
        config = yield from self._checked(blob)
        if not _is_int(epoch, 0, (1 << 32) - 1):
            raise Refusal("SWAP_EPOCH", "a start epoch of %r" % (epoch,))
        words = self._words(config)
        yield from self._latched(("refusal",), "load")
        pairs = [(offset(name), value) for name, value in B.shape_scalars(config)]
        pairs += [(offset("shape_masks", k), m) for k, m in enumerate(B.masks(config))]
        pairs.append((offset("configure"), len(words)))
        yield WriteMany(tuple(pairs))
        yield from self._after("refusal", "the shape")
        yield WriteMany(tuple([(offset("shadow_data"), w) for w in words] + [(offset("start"), epoch)]))
        yield from self._after("refusal", "the weights or the start")
        self.shape = B.shape(config)
        return {"shape": self.shape, "words": len(words)}

    def _shadow_config(self, blob):
        config = yield from self._checked(blob)
        if self.shape is None:
            raise Refusal("SWAP_SHAPE", "no shape was loaded through this library since its last reset")
        if B.shape(config) != self.shape:
            raise Refusal("SWAP_SHAPE", "the blob's shape %r is not the running shape %r" % (B.shape(config), self.shape))
        return config

    def _shadow_pairs(self, config):
        words = self._words(config)
        return [(offset("shadow_begin"), len(words))] + [(offset("shadow_data"), w) for w in words]

    @staticmethod
    def _at(at):
        if not _is_int(at, 0, INDEX_LIMIT - 1):
            raise Refusal("SWAP_INDEX", "a commit at %r" % (at,))
        return words_of("commit_at", at)

    def write_shadow(self, blob):
        """A whole weight set into the shadow."""
        config = yield from self._shadow_config(blob)
        yield from self._latched(("refusal",), "write_shadow")
        yield WriteMany(tuple(self._shadow_pairs(config)))
        yield from self._after("refusal", "the shadow's words")

    def commit(self, at):
        """The swap scheduled at output index `at`: the commit_at's lower word, then its upper, the commit."""
        pairs = self._at(at)
        yield from self._latched(("refusal",), "commit")
        yield WriteMany(tuple(pairs))
        yield from self._after("refusal", "the commit at %d" % at)

    def swap(self, blob, at, batch=True):
        """write_shadow and commit. Between the first shadow write and the read that says the commit was taken
        the library makes exactly the shadow's writes, ONE READ of the core's refusal (after the shadow's last
        word, so that no commit follows a refused shadow) and the commit's writes; nothing else. Returns
        next_index read just before and just after those, and the positions, among this call's operations
        counted from 0, of the first shadow write and the accepting read. `batch=False` writes each word as a
        Write of its own, so that each can be timed."""
        config = yield from self._shadow_config(blob)
        commit = self._at(at)
        pairs = self._shadow_pairs(config)
        n = yield from self._latched(("refusal",), "swap")
        before = 0
        for i in range(C.REGISTERS["next_index"][2]):
            w = yield Read(offset("next_index", i))
            before |= w << (WORD_BITS * i)
            n += 1
        first_shadow = n
        if batch:
            yield WriteMany(tuple(pairs))
            n += 1
        else:
            for where, word in pairs:
                yield Write(where, word)
                n += 1
        code = yield Read(offset("refusal"))
        n += 1
        if code:
            yield Write(offset("refusal"), 0)
            raise named(code, "the core refused the shadow's words")
        if batch:
            yield WriteMany(tuple(commit))
            n += 1
        else:
            for where, word in commit:
                yield Write(where, word)
                n += 1
        accepting = n
        code = yield Read(offset("refusal"))
        n += 1
        if code:
            yield Write(offset("refusal"), 0)
            raise named(code, "the core refused the commit at %d" % at)
        after = 0
        for i in range(C.REGISTERS["next_index"][2]):
            w = yield Read(offset("next_index", i))
            after |= w << (WORD_BITS * i)
        return {"next_index_before": before, "next_index_after": after, "first_shadow_op": first_shadow,
                "accepting_op": accepting, "at": at}

    kept = None                  # the buffer a start with keep=True allocated (round 6, HOSTP); a class default, so
                                 # that Library.__init__ stays as it was

    def start(self, seed, table, frames, schedule, ahead=None, keep=False):
        """Everything a run needs, written, and the kernel started. Returns the run's buffer.

        `keep=True` (round 6, HOSTP) uses again the buffer an earlier start with keep=True allocated, when its size
        is this run's, in place of a new Allocate; the new one is kept otherwise. EVERY start fills its buffer with
        the pattern, kept or not, so a slot nothing wrote in this run is RECORD_SLOT. `reset` does not forget the
        kept buffer, which the backend holds until its close. `keep=False`, the default, is today's start exactly."""
        if type(keep) is not bool:
            raise ValueError("keep is True or False, not %r" % (keep,))
        ident = yield from self._ident()
        caps = ident["caps"]
        if not _is_int(seed, 0, INDEX_LIMIT - 1):
            raise Refusal("SEED_RANGE", "seed %r" % (seed,))
        check_table(table, caps["cap_noise_table"])
        if not _is_int(frames, 1, INDEX_LIMIT - 1):
            raise Refusal("STREAM_LENGTH", "a run of %r frames" % (frames,))
        schedule = check_schedule(schedule, frames)
        ahead = caps["cap_inject_pending"] if ahead is None else ahead
        if not _is_int(ahead, 1, caps["cap_inject_pending"]):
            raise Refusal("INJECT_PENDING", "ahead %r; the build's store holds %d" % (ahead, caps["cap_inject_pending"]))
        if self.replay_state is not None and frames > self.replay_state.checked["total"]:
            # round 8, parcel E3C: the fabric would refuse it at krn_start; the library knows it from its own inputs
            raise Refusal("REPLAY_SIZE", "a run of %d frames from a replay of %d" % (frames, self.replay_state.checked["total"]))
        # A refusal already latched is raised before anything below the seam changes: before the buffer is
        # allocated or filled, and before the last run's state is replaced, whose records stay readable.
        yield from self._latched(tuple(r for _b, r in CHAIN), "start")
        size = self.guard + frames * SLOT
        if keep and self.kept is not None and self.kept.size == size:
            buffer = self.kept
        else:
            buffer = yield Allocate(size)
            if keep:
                self.kept = buffer
        yield Fill(buffer, 0, bytes([self.pattern]) * size)
        state = RunState(buffer, frames, schedule, ahead)
        self.run_state = state
        pairs = self._table_pairs(table) + words_of("src_seed", seed)
        yield WriteMany(tuple(pairs))
        yield from self._after("src_refusal", "the table or the seed")
        first = schedule[:ahead]
        if first:
            pairs = []
            for record in first:
                pairs += truth_pairs(record)
            yield WriteMany(tuple(pairs))
            state.sent = state.before = len(first)
            yield from self._after("inj_refusal", "the truth records written before the start")
        yield WriteMany(tuple(words_of("krn_buffer", buffer.address + self.guard) + words_of("krn_size", frames * SLOT)
                              + words_of("krn_frames", frames)))
        yield from self._after("krn_refusal", "the run's arguments")
        yield Write(offset("krn_start"), 1)
        status = yield Read(offset("krn_status"))
        if _refused_and_still(status):
            # Raises the start's refusal by its name, each cleared. The kernel wrote nothing of this run: its
            # krn_records still holds the last run's count (a refused start clears it not), so that count is
            # named in the detail as the last run's, and this run's records are none.
            yield from self._conclude(state, refused_start=True)
            raise Refusal("RUN_START", "observed: after the start write krn_status says refused (0x%X) and the "
                          "run's account says nothing else" % status)
        if not status & (RUNNING | DONE | REFUSED):
            raise Refusal("RUN_START", "after the start write the kernel says none of running, done or refused "
                          "(krn_status 0x%X): the start reached nothing that answered" % status)
        return buffer

    def _table_pairs(self, table):
        """The writes that hand a table over: its length, then every entry but the last, two words each."""
        pairs = [(offset("src_table_length"), len(table) - 1)]
        for entry in table[:-1]:
            pairs += words_of("src_table_entry", entry)
        return pairs

    def step(self):
        """One round of a run: the kernel's status, and as many truth records as bring the store to `ahead`.
        Returns (krn_status, records written so far). A kernel that says refused and is not running will do
        nothing more: the round ends the run there, and raises its refusal by name (`_conclude`)."""
        state = self.run_state
        status = yield Read(offset("krn_status"))
        if _refused_and_still(status):
            yield from self._conclude(state)
            return status, state.sent
        if state.sent < len(state.schedule) and not status & (DONE | REFUSED):
            refused = yield Read(offset("inj_refusal"))
            pending = yield Read(offset("inj_pending"))
            room = max(0, state.ahead - pending)
            batch = state.schedule[state.sent:state.sent + room]
            if batch and not refused:
                at = yield from self._value("next_index")
                slack = batch[0]["index"] - at
                state.least_slack = slack if state.least_slack is None else min(state.least_slack, slack)
                pairs = []
                for record in batch:
                    pairs += truth_pairs(record)
                yield WriteMany(tuple(pairs))
                state.sent += len(batch)
        return status, state.sent

    def finish(self, polls):
        """Step and pause until the kernel says done, or says refused while not running, at most `polls`
        rounds; then read every refusal.

        Returns the run's report; raises the first refusal in the chain's order, with all in its detail; raises
        TimeoutError past `polls`, writing nothing more. A refusal latched while the kernel still runs (its
        queue full, a memory error) ends the wait at done, which the kernel raises once its source has ended."""
        state = self.run_state
        if not _is_int(polls, 1, 1 << 62):
            raise ValueError("polls is a count of at least 1, not %r" % (polls,))
        for _ in range(polls):
            status, _sent = yield from self.step()
            if status & DONE or _refused_and_still(status):
                break
            yield Pause()
        else:
            status = yield Read(offset("krn_status"))
            records = yield from self._value("krn_records")
            raise TimeoutError("after %d polls the kernel has not said done: krn_status 0x%X, krn_records %d, of %d "
                               "frames asked for; the run may still be going" % (polls, status, records, state.frames))
        return (yield from self._conclude(state))

    def _conclude(self, state, refused_start=False):
        """The run's account: every refusal register in the chain's order, krn_records and krn_queue_peak. The
        first refusal latched is raised by its name, every one in its detail, each cleared; else the report.
        After a refused start the kernel wrote nothing of this run, and krn_records is its LAST run's count: the
        run's records are taken as none, and the detail names that count as the last run's."""
        codes = []
        for block, register in CHAIN:
            code = yield Read(offset(register))
            codes.append((block, register, code))
        counted = yield from self._value("krn_records")
        state.records = 0 if refused_start else counted
        state.peak = yield Read(offset("krn_queue_peak"))
        latched = [(b, r, c) for b, r, c in codes if c]
        report = {"frames": state.frames, "records": state.records, "queue_peak": state.peak,
                  "truth_before_start": state.before, "truth_while_running": state.sent - state.before,
                  "least_slack": state.least_slack}
        if latched:
            for _b, register, _c in latched:
                yield Write(offset(register), 0)
            said = "; ".join("%s %s" % (b, NAME_OF.get(c, "code %d" % c)) for b, _r, c in codes if c)
            block, _r, code = latched[0]
            if refused_start:
                raise named(code, "the start was refused: %s; no record of this run was written (krn_records reads "
                            "%d, the last run's count, which a refused start does not clear)" % (said, counted))
            raise named(code, "the run ended refused: %s; %d of %d records written; truth written %d before the "
                        "start and %d while it ran, the least slack %s" % (said, state.records, state.frames,
                                                                            state.before, state.sent - state.before,
                                                                            state.least_slack))
        if state.records != state.frames:
            raise Refusal("RUN_LENGTH", "observed: the kernel says done with %d of %d records and nothing latched"
                          % (state.records, state.frames))
        if state.sent != len(state.schedule):
            raise Refusal("INJECT_OVERLAP", "observed: the run ended with %d of %d truth records offered; the stream "
                          "passed the others before the library wrote them" % (state.sent, len(state.schedule)))
        return report

    def run(self, seed, table, frames, schedule, polls, ahead=None):
        """start, then finish."""
        yield from self.start(seed, table, frames, schedule, ahead)
        return (yield from self.finish(polls))

    def records(self, first=0, count=None):
        """The last run's score records, read from its buffer: `count` slots from `first`, by default every
        record the kernel said it wrote. A slot nothing wrote is refused, RECORD_SLOT."""
        state = self.run_state
        if state is None or state.records is None:
            raise ValueError("no run has finished through this library")
        if count is None and state.records > state.frames:
            raise Refusal("RUN_LENGTH", "the kernel says it wrote %d records of a run of %d: past the buffer's slots, "
                          "and none is read" % (state.records, state.frames))
        count = state.records - first if count is None else count
        if not _is_int(first, 0, INDEX_LIMIT - 1) or not _is_int(count, 0, INDEX_LIMIT - 1) or first + count > state.frames:
            raise ValueError("slots %r to %r of a run of %d" % (first, count, state.frames))
        if count == 0:
            return []
        data = yield Fetch(state.buffer, self.guard + first * SLOT, count * SLOT)
        if len(data) != count * SLOT:
            raise ValueError("the backend handed back %d bytes for %d" % (len(data), count * SLOT))
        return [parse_slot(data[i * SLOT:(i + 1) * SLOT], first + i) for i in range(count)]

    def packed(self, first=0, count=None, parse=None):
        """The last run's score records as packed fields, a `Packed` (round 6, HOSTP; docs/host/hostp.md): `count`
        slots from `first`, by default every record the kernel said it wrote. It makes `records`' operations exactly
        (one Fetch of the same bytes) and refuses as `records` does: the same ValueErrors and RUN_LENGTH before the
        Fetch, and the first slot in order that is not a record handed to `parse_slot`, which raises RECORD_SLOT or
        RESERVED_BITS in its own words. It is not in PROCEDURES: drive it by host.drive.run_by_calls.

        `parse(data, count) -> (columns, place or None)` reads the slots: the XRT backend's C++ parse
        (`Backend.parse_slots`), or by default this library's own `parse_packed`. What the library holds of its
        answer is a ValueError: a place outside the slots, a place parse_slot reads as a record, or columns that are
        not the score record's fields at `count` each. A parse that answers None for a slot that is not a record is
        not seen here (docs/host/hostp.md, limits)."""
        state = self.run_state
        if state is None or state.records is None:
            raise ValueError("no run has finished through this library")
        if count is None and state.records > state.frames:
            raise Refusal("RUN_LENGTH", "the kernel says it wrote %d records of a run of %d: past the buffer's slots, "
                          "and none is read" % (state.records, state.frames))
        count = state.records - first if count is None else count
        if not _is_int(first, 0, INDEX_LIMIT - 1) or not _is_int(count, 0, INDEX_LIMIT - 1) or first + count > state.frames:
            raise ValueError("slots %r to %r of a run of %d" % (first, count, state.frames))
        if count == 0:
            return Packed(first, 0, dict((name, b"") for name, _a, _w, _c in PACKED_FIELDS))
        data = yield Fetch(state.buffer, self.guard + first * SLOT, count * SLOT)
        if len(data) != count * SLOT:
            raise ValueError("the backend handed back %d bytes for %d" % (len(data), count * SLOT))
        columns, place = (parse_packed if parse is None else parse)(data, count)
        if place is not None:
            if not _is_int(place, 0, count - 1):
                raise ValueError("the parse named place %r of %d slots" % (place, count))
            parse_slot(data[place * SLOT:(place + 1) * SLOT], first + place)
            raise ValueError("the parse named slot %d as not a record, and parse_slot reads it as one" % (first + place))
        if (not isinstance(columns, dict) or set(columns) != set(_FIELD)
                or any(len(columns[name]) != width * count for name, _a, width, _c in PACKED_FIELDS)):
            raise ValueError("the parse's columns are not the score record's fields, %d slots of each" % count)
        return Packed(first, count, columns)

    def refusals(self):
        """Each block's refusal register, by name or None. Clears nothing."""
        out = {}
        for block, register in CHAIN:
            code = yield Read(offset(register))
            out[block] = None if code == 0 else NAME_OF.get(code, "code %d" % code)
        return out

    def raw_read(self, where):
        """One read at a byte offset. For tests. Checks nothing."""
        return (yield Read(where))

    def raw_write(self, where, word):
        """One write at a byte offset. For tests, and the card day's raw shape. Checks nothing, reads nothing back."""
        yield Write(where, word)

    # -------------------------------------------------------------- the learner's calls (round 5, parcel LRN-C)
    #
    # The learner's block, 0xD00 to 0xDFF (docs/rtl/learn.md, section 3). The same rule as every call above:
    # what the call can know from its inputs and the capability registers is refused before any write; what
    # depends on the learner's state is read back by name, from lrn_refusal (and the core's refusal, for a
    # commit or a shadow write), cleared and raised. A code already latched is raised with nothing written.
    #
    # The calls of round 3 (`commit`, `write_shadow`, `swap`) are unchanged and read only the core's refusal:
    # a commit the learner holds back, UPDATE_UNFINISHED, is latched in lrn_refusal and the core's register
    # reads 0, so they return as if taken. A caller of a learner kernel uses `lrn_commit` and
    # `lrn_write_shadow` (the model's own limit: a caller of the core's own commit is not held to
    # UPDATE_UNFINISHED).

    learner_caps = None          # what lrn_open read: {"count_bits", "update_frames"}; a class default, so that
                                 # Library.__init__ stays as it was

    def lrn_open(self, count_bits=None, update_frames=None, order_max=None):
        """Read the learner's two capability registers and refuse, LEARN_BOUND, a build whose learner is outside
        the definition's bounds (count_bits 1..LEARN_COUNT_BITS, update_frames 0..LEARN_UPDATE_FRAMES), a kernel
        with no learner among them (it reads 0 at 0xD00 to 0xDFF), or one that is not what the case names.
        Runs `open` first if it has not run. Writes nothing. Returns {"count_bits", "update_frames"}.

        With `order_max` (round 10, parcel EW; docs/host/ew.md), the order the case's model learner is made with: it
        must be an int 0..LEARN_ORDER_MAX, else LEARN_BOUND before any read; lrn_cap_order is read third, refused
        LEARN_BOUND outside 0..LEARN_ORDER_MAX or when it is not `order_max`, and the answer gains "order_max". A
        learner that does not whiten reads 0 there. Without it, lrn_cap_order is not read."""
        if order_max is not None and not _is_int(order_max, 0, C.LEARN_ORDER_MAX):
            raise Refusal("LEARN_BOUND", "the case's model run needs order_max %r, outside 0..%d"
                          % (order_max, C.LEARN_ORDER_MAX))
        yield from self._ident()
        bits = yield from self._value("lrn_cap_count_bits")
        frames = yield from self._value("lrn_cap_update_frames")
        orders = None if order_max is None else (yield from self._value("lrn_cap_order"))
        wrong = []
        if not 1 <= bits <= C.LEARN_COUNT_BITS:
            wrong.append("lrn_cap_count_bits reads %d, outside 1..%d" % (bits, C.LEARN_COUNT_BITS))
        if not 0 <= frames <= C.LEARN_UPDATE_FRAMES:
            wrong.append("lrn_cap_update_frames reads %d, outside 0..%d" % (frames, C.LEARN_UPDATE_FRAMES))
        if orders is not None and not 0 <= orders <= C.LEARN_ORDER_MAX:
            wrong.append("lrn_cap_order reads %d, outside 0..%d" % (orders, C.LEARN_ORDER_MAX))
        if wrong:
            if bits == 0 and frames == 0:
                wrong.append("no learner answers at 0x%X to 0x%X: a kernel without the learner reads 0 there"
                             % (C.BLOCKS["learner"][0], C.BLOCKS["learner"][1] - 1))
            raise Refusal("LEARN_BOUND", "; ".join(wrong))
        for asked, have, what in ((count_bits, bits, "count_bits"), (update_frames, frames, "update_frames"),
                                  (order_max, orders, "order_max")):
            if asked is not None and asked != have:
                raise Refusal("LEARN_BOUND", "the case's model run needs %s %r; the build's is %d" % (what, asked, have))
        self.learner_caps = {"count_bits": bits, "update_frames": frames}
        if orders is not None:
            self.learner_caps["order_max"] = orders
        return dict(self.learner_caps)

    def _lrn(self):
        if self.learner_caps is None:
            yield from self.lrn_open()
        return self.learner_caps

    def _lrn_latched(self, core, what):
        """A code already latched in lrn_refusal (and, with `core`, the core's refusal) raised, nothing written."""
        for register, block in (("lrn_refusal", "learner"), ("refusal", "core"))[:2 if core else 1]:
            code = yield Read(offset(register))
            if code:
                raise named(code, "%s: the %s's refusal was latched before this call, and nothing was written"
                            % (what, block))

    def _lrn_after(self, core, what):
        """lrn_refusal (and, with `core`, the core's refusal) read after a group of writes. Each code is cleared
        (a write of 0); the learner's is raised first, since a write the learner holds back reaches no block."""
        codes = []
        for register, block in (("lrn_refusal", "learner"), ("refusal", "core"))[:2 if core else 1]:
            code = yield Read(offset(register))
            codes.append((register, block, code))
        latched = [(r, b, c) for r, b, c in codes if c]
        if latched:
            for register, _b, _c in latched:
                yield Write(offset(register), 0)
            said = "; ".join("the %s %s" % (b, NAME_OF.get(c, "code %d" % c)) for _r, b, c in latched)
            raise named(latched[0][2], "%s refused: %s" % (what, said))

    def lrn_update(self, at):
        """Name an update at output index `at`: lrn_update_at's lower word, then its upper, which names it.
        SWAP_INDEX before any write for an `at` that is not 0 to 2^64 - 1, or whose finish, `at` + the build's
        update_frames, passes it. Then lrn_refusal read back: the learner's UPDATE_UNFINISHED, SWAP_SHAPE,
        SWAP_PENDING, SWAP_INDEX (or the fabric's CORE_STOPPED, WEIGHT_COUNT), cleared and raised."""
        caps = yield from self._lrn()
        if not _is_int(at, 0, INDEX_LIMIT - 1) or at + caps["update_frames"] > INDEX_LIMIT - 1:
            raise Refusal("SWAP_INDEX", "an update at %r; it finishes %d frames on, inside 0..2^64 - 1"
                          % (at, caps["update_frames"]))
        yield from self._lrn_latched(False, "lrn_update")
        yield WriteMany(tuple(words_of("lrn_update_at", at)))
        yield from self._lrn_after(False, "the update at %d" % at)
        return {"at": at}

    def lrn_reset(self, at):
        """Name a reset of the learner's sums and counts at output index `at` (round 7, parcel E2C; docs/host/e2c.md):
        lrn_reset_at's lower word, then its upper word, which names it. The model makes it in the step that takes
        frame `at` (model/learner.py, THE RESET). SWAP_INDEX before any write for an `at` that is not an int 0..2^64 - 1
        (a bool is not an int here). A code already latched in lrn_refusal is raised with nothing written. Then
        lrn_refusal read back: the fabric's CORE_STOPPED, the learner's RESET_PENDING (a reset is named and not made)
        or SWAP_INDEX (`at` below the next index), cleared and raised. The core's refusal is not read: the row is the
        learner's own, and nothing of the core is written."""
        yield from self._lrn()
        if not _is_int(at, 0, INDEX_LIMIT - 1):
            raise Refusal("SWAP_INDEX", "a reset at %r; a reset's index is an int inside 0..2^64 - 1" % (at,))
        yield from self._lrn_latched(False, "lrn_reset")
        yield WriteMany(tuple(words_of("lrn_reset_at", at)))
        yield from self._lrn_after(False, "the reset at %d" % at)
        return {"at": at}

    def lrn_set_order(self, order):
        """Write lrn_order (round 10, parcel EW; docs/host/ew.md): the order the next update named whitens by. The
        learner latches it at an update's naming, takes a write at any time, and keeps it over its own reset; it is 0
        when the learner is made and after krn_reset. LEARN_ORDER before any write for an order that is not an int
        0..the build's lrn_cap_order, as `lrn_open` read it with `order_max`, or 0..LEARN_ORDER_MAX when it was not
        read (a bool is not an int here). A code already latched in lrn_refusal is raised with nothing written. Then
        lrn_refusal read back: the fabric's LEARN_ORDER (the order above the build's), cleared and raised. The core's
        refusal is not read: the row is the learner's own."""
        caps = yield from self._lrn()
        top = caps.get("order_max", C.LEARN_ORDER_MAX)
        if not _is_int(order, 0, top):
            raise Refusal("LEARN_ORDER", "an order of %r; this build's learner takes 0..%d" % (order, top))
        yield from self._lrn_latched(False, "lrn_set_order")
        yield Write(offset("lrn_order"), order)
        yield from self._lrn_after(False, "the order %d" % order)
        return {"order": order}

    def lrn_commit(self, at):
        """`commit`'s writes, read back from the learner as well as the core: UPDATE_UNFINISHED (the learner held
        the commit back, and counted it lrn_early), or the core's SWAP_PENDING, SWAP_INDEX, SWAP_EPOCH."""
        yield from self._lrn()
        pairs = self._at(at)
        yield from self._lrn_latched(True, "lrn_commit")
        yield WriteMany(tuple(pairs))
        yield from self._lrn_after(True, "the commit at %d" % at)
        return {"at": at}

    def lrn_write_shadow(self, blob):
        """`write_shadow`'s writes, read back from the learner as well as the core: UPDATE_UNFINISHED (the learner
        held the shadow's writes back), or the core's own (SWAP_PENDING, WEIGHT_COUNT, ...)."""
        yield from self._lrn()
        config = yield from self._shadow_config(blob)
        yield from self._lrn_latched(True, "lrn_write_shadow")
        yield WriteMany(tuple(self._shadow_pairs(config)))
        yield from self._lrn_after(True, "the shadow's words")
        return {"words": len(self._words(config))}

    def lrn_clear(self):
        """lrn_refusal read, and a code cleared (a write of 0). Returns its name, or None. It reads a state and does
        not raise, as `refusals` does not: an unmade update's QUANTISE_INPUT, or at order 1 or more its WHITEN_LAW
        (round 10), is latched at its finish, between calls, and this is how the host reads it."""
        yield from self._lrn()
        code = yield Read(offset("lrn_refusal"))
        if code:
            yield Write(offset("lrn_refusal"), 0)
        return None if code == 0 else NAME_OF.get(code, "code %d" % code)

    def lrn_registers(self):
        """Every learner register, read and nothing cleared: lrn_update_at, lrn_status (its word and every bit the
        definition names: seven since round 7's reset_named), lrn_refusal by name, the eight counts, the two caps, and
        last lrn_reset_at (round 7, parcel E2C: r while a reset is named and not made, else 0), so that every earlier
        read keeps its place. Each 64-bit counter is read lower word then upper word, one after the other: the lower
        read holds that counter's upper word for the next. lrn_reset_at's two words are read the same way, and nothing
        holds them: a reset made between the two reads would read r's lower word and 0 (docs/host/e2c.md, limits).
        When `lrn_open` was given `order_max` (round 10, parcel EW; docs/host/ew.md), lrn_order and lrn_cap_order
        are read after lrn_reset_at, "lrn_order" and "lrn_cap_order" in the answer; otherwise neither is read."""
        yield from self._lrn()
        out = {"lrn_update_at": (yield from self._value("lrn_update_at"))}
        word = yield Read(offset("lrn_status"))
        out["lrn_status_word"] = word
        out["lrn_status"] = dict((bit, (word >> at) & 1) for bit, at in sorted(LRN_STATUS.items(), key=lambda x: x[1]))
        code = yield Read(offset("lrn_refusal"))
        out["lrn_refusal"] = None if code == 0 else NAME_OF.get(code, "code %d" % code)
        out["counts"] = {}
        for name in LRN_COUNTS:
            out["counts"][name] = yield from self._value(name)
        out["caps"] = {}
        for name in LRN_CAPS:
            out["caps"][name] = yield from self._value(name)
        out["lrn_reset_at"] = yield from self._value("lrn_reset_at")
        if "order_max" in self.learner_caps:     # round 10, parcel EW: a case that names its order reads its rows last
            out["lrn_order"] = yield from self._value("lrn_order")
            out["lrn_cap_order"] = yield from self._value("lrn_cap_order")
        return out

    # -------------------------------------------------------------- the replay (round 8, parcel E3C)
    #
    # The kernel's replay rows (RTL-R's design, ruled 2026-12-02 08:28): rpl_mode (1 arms the replay), rpl_buffer (the
    # address of the buffer's frame 0), rpl_size (its bytes from there), rpl_first (the buffer's frame that is the run's
    # frame 0), and rpl_late (read only). krn_start starts the run; the replay's own refusals (REPLAY_ALIGN,
    # REPLAY_SIZE, REPLAY_OVERLAP) answer krn_start, and MEMORY_READ the run, each latched in krn_refusal, so `start`
    # and `finish` raise them by name as they raise the kernel's. krn_reset clears every replay row, so a run of noise
    # after it is today's run, and the library writes nothing new for it. Outside PROCEDURES, as the learner's calls are.

    replay_state = None          # what `replay` armed; a class default, so that Library.__init__ stays as it was

    def replay(self, recordings, expected=None):
        """Arm a replay of `recordings` (each a recording's whole bytes, in order) for the next `start`.

        Before any write, by this library's own reader of a recording (`check_recordings`): each recording's header and
        hash, its profile the build's, and with `expected` its payload's SHA-256 the caller's (REPLAY_FORMAT,
        RESERVED_BITS, REPLAY_PROFILE, REPLAY_HASH); then a refusal already latched in any block is raised, nothing
        written. Then one Allocate of REPLAY_GUARD bytes and the payloads rounded up to whole slots; one Fill of the
        pattern, the payloads in order and the pattern again to the slot; one WriteMany of rpl_buffer (the payloads'
        first byte, past the guard), rpl_size (the payloads' bytes rounded up to a slot), rpl_first 0 and last rpl_mode
        1; krn_refusal read back, a code (REGISTER_ACCESS, KERNEL_BUSY) cleared and raised. Returns {"recordings",
        "frames", "bytes", "declared", "address"}. A slot is the master's beat, 32 bytes (RTL-R's design, N2 and N3)."""
        ident = yield from self._ident()
        checked = check_recordings(recordings, ident["profile"], expected)
        declared = -(-checked["bytes"] // SLOT) * SLOT
        yield from self._latched(tuple(r for _b, r in CHAIN), "replay")
        buffer = yield Allocate(REPLAY_GUARD + declared)
        yield Fill(buffer, 0, replay_bytes(checked) + bytes([self.pattern]) * (declared - checked["bytes"]))
        address = buffer.address + REPLAY_GUARD
        yield WriteMany(tuple(words_of("rpl_buffer", address) + words_of("rpl_size", declared)
                              + words_of("rpl_first", 0) + words_of("rpl_mode", 1)))
        yield from self._after("krn_refusal", "the replay's rows")
        self.replay_state = ReplayState(buffer, checked, declared, address)
        return {"recordings": len(checked["payloads"]), "frames": checked["total"], "bytes": checked["bytes"],
                "declared": declared, "address": address}

    def replay_report(self):
        """After a run: the replay buffer read back (one Fetch, guard and payloads) and each recording's payload
        SHA-256 as the device's memory then holds it, whether the guard is still the pattern, and rpl_late (frames
        after the first that were not ready at their slot). ValueError when no replay was armed since the last reset."""
        state = self.replay_state
        if state is None:
            raise ValueError("no replay was armed through this library since its last reset")
        data = yield Fetch(state.buffer, 0, REPLAY_GUARD + state.checked["bytes"])
        hashes, guard = replay_read_back(data, state.checked)
        late = yield from self._value("rpl_late")
        return {"read_back_sha256": hashes, "guard_intact": guard, "late": late}
