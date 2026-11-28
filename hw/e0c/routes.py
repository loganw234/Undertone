"""The parse routes on a generation of slots, each timed and each held to parse_slot: the box's timing of round 6's
track E (parcel HOSTP, docs/host/hostp.md). For the lead, on the box; it runs on the desktop too.

    nice -n 19 timeout 600 python3 hw/e0c/routes.py [--parse <a library exporting ut_parse_slots>]
                                                    [--records <a run's records.bin>] [--slots 1280128] [--reps 5]
                                                    [--workers 4,8,16]

Run with the host tree as the current folder. Standard library, `host/`, `spec/` and `model.refusal` only: nothing
here imports from tests/ or needs numpy. `--parse` is the C++ parse built from host/slot_parse.cpp, alone
(`g++ -std=c++17 -O2 -Wall -shared -fPIC host/slot_parse.cpp -o <folder>/libundertone_parse.so`) or inside the
shim's library; without it the C++ route is not run, and the last line says so.

THE SLOTS: `--slots` of them (a generation's 1,280,128 by default), each a record's 21 bytes and the padding's zeros.
From `--records`, a run's records.bin (host/run_case.py's layout), its first records; or else made here by a fixed
rule that sets every field and the allowed flags 0 to 3 (the card's records hold flags 0 alone).

THE ROUTES, each timed `--reps` times with Python's cyclic collector off (as hw/e0c/timed.py runs), every repeat
printed:
  parse_slot      host.library.parse_slot slot by slot, as `records` reads (at most 2 repeats: it is slow)
  iter_unpack     struct.iter_unpack over the buffer to tuples, the padding and flags checked over the buffer
  python          host.library.parse_packed, the library's own path for `packed`
  pool-pickled-K  K worker processes (multiprocessing), each slot chunk sent to its worker, parse_packed there
  pool-shared-K   the same with the slots and the columns in shared memory; each pool's start is timed apart
  c++             host.backend_xrt.SlotParse of `--parse`: what `packed` uses on the card
and apart, the XRT backend's Python copy of a Fetch of the same bytes (a ctypes buffer and its .raw).

EACH IS HELD: its fields equal parse_slot's for every slot, field for field; and on each plant below, its refusal is
parse_slot's, name and detail. A route that names a place hands that slot to parse_slot, as `packed` does. The
27 plants, in copies of the slots: an unwritten slot (every byte 0xA5); a reserved flag; both in one slot; a
reserved flag in an earlier slot and an unwritten slot in a later one, and the reverse; one byte past the record in
an earlier slot and a reserved flag in a later one; the first and the next-to-last byte past the record in two
slots, each way; one non-zero byte at each byte past the record; each reserved flag bit; slot 0 and the last slot
unwritten.

THE LAST LINE of its standard output is "ROUTES: ..." with each route's best and median in ms, exit 0, only when
every route is EQUAL and the SAME on every plant; else "ROUTES-DIFFER: ..." and exit 1. Every line is flushed as it
is printed, so that a log keeps the order of stdout against stderr.

THE CLEANUP (round 6, the box's run of 2026-11-27 19:04; docs/host/hostp.md). The ROUTES line is printed BEFORE the
pools are ended and the shared memory freed, and the cleanup, `release`, tries each step alone, writes a step that
fails to stderr as "CLEANUP: ...", and raises nothing: no failure of it can lose the result or change the exit
code. On the box a segment was already gone at its unlink (FileNotFoundError), and the script ended in a traceback
with no ROUTES line. The cause is BELIEVED to be the pool of 4, forked before the parent's resource tracker existed:
its workers each started a tracker of their own on attaching, and each tracker unlinked the segments at its
worker's end. So every segment is now made before any pool, and every worker forks with the parent's tracker.

WHAT IT CANNOT SEE: XRT (no device is opened: the Fetch's sync and read are not here, only its Python copy); a box
busy with other work (it prints the load average where the platform has one, and nothing else of it).
"""
import argparse
import gc
import hashlib
import os
import platform
import struct
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from spec import constants as C  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from host import library as L  # noqa: E402

GENERATION = 1280128
SLOT, RB = L.SLOT, L.RECORD_BYTES
NAMES = [f[0] for f in L.PACKED_FIELDS]
FLAGS_AT = [f[1] for f in L.PACKED_FIELDS if f[0] == "flags"][0]
NO_PADDING = struct.Struct("<" + "".join(f[3] for f in L.PACKED_FIELDS) + "%dx" % (SLOT - RB))
_UNSIGNED = {1: "B", 2: "H", 4: "I", 8: "Q"}


# ------------------------------------------------------------------ the slots
def slots_from_records(records, n):
    """n slots from a records.bin's first n records: each record's bytes and the padding's zeros."""
    if len(records) < n * RB:
        raise SystemExit("the records file holds %d records, fewer than %d" % (len(records) // RB, n))
    out = bytearray(SLOT * n)
    for k in range(RB):
        out[k::SLOT] = records[k:RB * n:RB]
    return bytes(out)


def slots_made(n):
    """n slots by a fixed rule: index i, epoch i // 400,000, flags i % 4, a score from a 64-bit generator."""
    pad, x, out = bytes(SLOT - RB), 0x9E3779B97F4A7C15, []
    for i in range(n):
        x = (x * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        rec = {"index": i, "epoch": i // 400000, "flags": i % 4, "score": x - (1 << 64) if x >> 63 else x}
        out.append(L.SLOT_FORMAT.pack(*[rec[name] for name, _b, _s in L.SCORE], pad))
    return b"".join(out)


# ------------------------------------------------------------------ the routes: each returns (fields, place)
def route_parse_slot(data, n):
    """parse_slot slot by slot; its fields as columns of ints, or the refusal it raised."""
    recs = [L.parse_slot(data[i * SLOT:(i + 1) * SLOT], i) for i in range(n)]
    return dict((name, [r[name] for r in recs]) for name in NAMES), None


def first_bad(data, n):
    """The place of the first slot that is not a record, by checks over the buffer (the library's pieces)."""
    view = memoryview(data).cast("B")
    first = n
    for at, width in L.PADDING:
        piece = view[at:at + SLOT * (n - 1) + width].cast(_UNSIGNED[width])[0::SLOT // width].tobytes()
        if piece != bytes(len(piece)):
            first = min(first, (len(piece) - len(piece.lstrip(b"\0"))) // width)
    reserved = view[FLAGS_AT:FLAGS_AT + SLOT * (n - 1) + 1][0::SLOT].tobytes().translate(L.RESERVED_TABLE)
    if reserved != bytes(n):
        first = min(first, n - len(reserved.lstrip(b"\0")))
    return None if first == n else first


def route_iter_unpack(data, n):
    place = first_bad(data, n)
    if place is not None:
        return None, place
    return list(NO_PADDING.iter_unpack(data)), None


def route_python(data, n):
    return L.parse_packed(data, n)


def _pickled_work(chunk):
    return L.parse_packed(chunk, len(chunk) // SLOT)


def _chunks(n, parts):
    per = (n + parts - 1) // parts
    return [(i * per, min(n, (i + 1) * per) - i * per) for i in range(parts) if i * per < n]


def route_pool_pickled(pool, parts):
    def run(data, n):
        jobs = _chunks(n, parts)
        got = pool.map(_pickled_work, [data[s * SLOT:(s + c) * SLOT] for s, c in jobs])
        places = [s + p for (s, _c), (_cols, p) in zip(jobs, got) if p is not None]
        if places:
            return None, min(places)
        return dict((name, b"".join(cols[name] for cols, _p in got)) for name in NAMES), None
    return run


_attached = {}


def _shared_work(job):
    from multiprocessing import shared_memory
    name_in, name_out, n, start, count = job
    if name_in not in _attached:       # attached once a worker; the parent alone unlinks, after the pool has ended
        for name in (name_in, name_out):
            _attached[name] = shared_memory.SharedMemory(name=name)
    src = _attached[name_in].buf[start * SLOT:(start + count) * SLOT]
    cols, place = L.parse_packed(src, count)
    del src
    if place is not None:
        return start + place
    out, at = _attached[name_out].buf, 0
    for name, _o, width, _c in L.PACKED_FIELDS:
        out[at + start * width:at + (start + count) * width] = cols[name]
        at += width * n
    return None


def route_pool_shared(pool, parts, shm_in, shm_out):
    def run(data, n):
        shm_in.buf[:len(data)] = data
        got = pool.map(_shared_work, [(shm_in.name, shm_out.name, n, s, c) for s, c in _chunks(n, parts)])
        places = [p for p in got if p is not None]
        if places:
            return None, min(places)
        cols, at = {}, 0
        for name, _o, width, _c in L.PACKED_FIELDS:
            cols[name] = bytes(shm_out.buf[at:at + width * n])
            at += width * n
        return cols, None
    return run


# ------------------------------------------------------------------ holding a route to parse_slot
def as_lists(fields):
    """A route's fields as {name: [ints]}: columns of bytes read little-endian, tuples by place."""
    if isinstance(fields, list):
        return dict((name, [t[k] for t in fields]) for k, name in enumerate(NAMES))
    out = {}
    for name, _o, width, code in L.PACKED_FIELDS:
        col = fields[name]
        if isinstance(col, list):
            out[name] = col
        else:
            out[name] = [v[0] for v in struct.iter_unpack("<" + code, col)]
    return out


def refusal(route, data, n):
    """(name, detail) of the refusal the route leads to, as `packed` makes it: parse_slot on the place it names."""
    try:
        _fields, place = route(data, n)
        if place is not None:
            L.parse_slot(data[place * SLOT:(place + 1) * SLOT], place)
            return ("NONE", "the route named slot %d, which parse_slot reads as a record" % place)
    except Refusal as e:
        return (e.name, e.detail)
    return None


def plants(data, n):
    def put(changes):
        b = bytearray(data)
        for k, at, byte in changes:
            b[k * SLOT + at] = byte
        return bytes(b)

    def unwritten(k):
        return [(k, j, L.PATTERN) for j in range(SLOT)]

    def reserved(k, bit):
        return [(k, FLAGS_AT, data[k * SLOT + FLAGS_AT] | (1 << bit))]

    bits = [b for b in range(8) if (1 << b) & C.FLAGS_RESERVED_MASK]
    a, b = n // 3, 2 * n // 3
    out = [("an unwritten slot at %d" % a, put(unwritten(a))),
           ("a reserved flag at %d" % a, put(reserved(a, bits[0]))),
           ("both in slot %d" % a, put(reserved(a, bits[-1]) + [(a, RB, 1)])),
           ("a reserved flag at %d, an unwritten slot at %d" % (a, b), put(reserved(a, bits[1]) + unwritten(b))),
           ("an unwritten slot at %d, a reserved flag at %d" % (a, b), put(unwritten(a) + reserved(b, bits[2]))),
           ("a byte past the record at %d, a reserved flag at %d" % (a, b), put([(a, RB + 5, 1)] + reserved(b, bits[3]))),
           ("byte %d of slot %d and byte %d of slot %d" % (RB, a, SLOT - 2, b), put([(a, RB, 1), (b, SLOT - 2, 1)])),
           ("byte %d of slot %d and byte %d of slot %d" % (SLOT - 2, a, RB, b), put([(a, SLOT - 2, 1), (b, RB, 1)]))]
    out += [("byte %d of slot %d not zero" % (p, b), put([(b, p, 0x40)])) for p in range(RB, SLOT)]
    out += [("reserved bit %d of slot 0" % bit, put(reserved(0, bit))) for bit in bits]
    out += [("slot 0 unwritten", put(unwritten(0))), ("the last slot unwritten", put(unwritten(n - 1)))]
    return out


# ------------------------------------------------------------------ the run
def timed(fn, reps):
    times, out = [], None
    for _ in range(reps):
        out = None
        a = time.perf_counter_ns()
        out = fn()
        times.append(time.perf_counter_ns() - a)
    return times, out


def summary(times):
    s = sorted(times)
    return s[0] / 1e6, s[len(s) // 2] / 1e6


def say(line):
    """A line of the standard output, flushed at once."""
    print(line, flush=True)


def release(pools, shms, err=None):
    """End every pool and free every shared-memory segment, each step alone, and raise nothing.

    A step that fails (a segment already unlinked, FileNotFoundError on the box; a segment whose buffer is still
    exported, BufferError on Windows; anything else) is written to `err` (stderr by default) as a line beginning
    "CLEANUP:", and the steps after it are still made. Returns those lines."""
    err = sys.stderr if err is None else err
    said = []
    steps = [("pool", "terminate", p.terminate) for p in pools] + [("pool", "join", p.join) for p in pools]
    for shm in shms:
        steps += [("shared memory %s" % shm.name, "close", shm.close), ("shared memory %s" % shm.name, "unlink", shm.unlink)]
    for what, step, call in steps:
        try:
            call()
        except Exception as e:
            said.append("CLEANUP: %s %s: %s: %s" % (what, step, type(e).__name__, e))
    for line in said:
        try:
            print(line, file=err, flush=True)
        except Exception:
            pass
    return said


def main(argv=None, out=None):
    out = say if out is None else out
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--parse", help="a compiled library exporting ut_parse_slots (host/slot_parse.cpp)")
    ap.add_argument("--records", help="a run's records.bin, 21 bytes a record")
    ap.add_argument("--slots", type=int, default=GENERATION)
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--workers", default="4,8,16", help="the counts of worker processes, comma-separated, or none")
    a = ap.parse_args(argv)
    if a.slots < 3 or a.reps < 1:
        ap.error("--slots is 3 or more and --reps 1 or more")
    workers = [int(w) for w in a.workers.split(",") if w and w != "none"]
    n = a.slots
    load = os.getloadavg() if hasattr(os, "getloadavg") else None
    out("routes: Python %s on %s, %s threads, load average %s" % (platform.python_version(), platform.platform(),
                                                                  os.cpu_count(), load))
    if a.records:
        with open(a.records, "rb") as f:
            data = slots_from_records(f.read(), n)
        source = "the first %d records of %s" % (n, a.records)
    else:
        data = slots_made(n)
        source = "%d slots made by the fixed rule" % n
    out("slots: %s, %d bytes, SHA-256 %s" % (source, len(data), hashlib.sha256(data).hexdigest()))
    was = gc.isenabled()
    gc.disable()
    pools, shms, results = [], [], []
    try:
        routes = [("parse_slot", route_parse_slot, min(2, a.reps)), ("iter_unpack", route_iter_unpack, a.reps),
                  ("python", route_python, a.reps)]
        if workers:
            import multiprocessing
            from multiprocessing import shared_memory
            # The segments BEFORE any pool: on Linux the first starts the parent's resource tracker, and every
            # worker forked after it shares that tracker rather than starting one that unlinks at its end.
            shms.append(shared_memory.SharedMemory(create=True, size=len(data)))
            shms.append(shared_memory.SharedMemory(create=True, size=RB * n))
            shm_in, shm_out = shms
            for k in workers:
                t0 = time.perf_counter_ns()
                pool = multiprocessing.Pool(k)
                pools.append(pool)
                pool.map(_pickled_work, [bytes(SLOT)] * k)
                out("pool of %d workers started in %.1f ms" % (k, (time.perf_counter_ns() - t0) / 1e6))
                routes.append(("pool-pickled-%d" % k, route_pool_pickled(pool, k), a.reps))
                routes.append(("pool-shared-%d" % k, route_pool_shared(pool, k, shm_in, shm_out), a.reps))
        if a.parse:
            from host.backend_xrt import load_parse
            with open(a.parse, "rb") as f:
                out("c++: %s, SHA-256 %s" % (a.parse, hashlib.sha256(f.read()).hexdigest()))
            cxx = load_parse(a.parse)
            routes.append(("c++", lambda d, m: cxx(d, m), a.reps))
        truth = None
        for name, route, reps in routes:
            times, (fields, place) = timed(lambda: route(data, n), reps)
            if truth is None:
                truth = fields
            equal = place is None and as_lists(fields) == truth
            best, median = summary(times)
            out("ROUTE %-16s best %9.1f ms, median %9.1f ms; %s; every repeat %s"
                % (name, best, median, "EQUAL" if equal else "DIFFERS", " ".join("%.1f" % (t / 1e6) for t in times)))
            results.append([name, best, median, equal, None])
        import ctypes
        times, _raw = timed(lambda: ctypes.create_string_buffer(len(data)).raw, a.reps)
        best, median = summary(times)
        out("the XRT backend's Python copy of a Fetch of these %d bytes: best %.1f ms, median %.1f ms"
            % (len(data), best, median))
        del truth
        planted = plants(data, n)
        wants = [refusal(route_parse_slot, d, n) for _what, d in planted]
        for (what, _d), want in zip(planted, wants):
            out("PLANT %-44s parse_slot: %s" % (what, "no refusal" if want is None else "%s, %s" % want))
        for (name, route, _reps), row in zip(routes, results):
            same = 0
            for (what, d), want in zip(planted, wants):
                got = want if route is route_parse_slot else refusal(route, d, n)
                if got == want and want is not None:
                    same += 1
                else:
                    out("PLANT %s, %s: parse_slot %r, the route %r" % (name, what, want, got))
            row[4] = same
            out("PLANTS %-16s %d of %d the same as parse_slot's" % (name, same, len(planted)))
        ok = all(r[3] and r[4] == len(planted) for r in results)
        line = "; ".join("%s %.1f / %.1f ms %s" % (r[0], r[1], r[2], "EQUAL" if r[3] and r[4] == len(planted)
                                                   else "DIFFERS") for r in results)
        line += "" if a.parse else "; c++ NOT RUN (no --parse)"
        out(("ROUTES: " if ok else "ROUTES-DIFFER: ") + line)      # the result, before any cleanup
    finally:
        release(pools, shms)
        if was:
            gc.enable()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
