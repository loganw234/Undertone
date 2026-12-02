"""One run of stage E3 on the card, on the box, after host.run_case: its records held to the model's expectation by
their SHA-256, cut to the records stage E3's judge reads, and found IDENTICAL or not (round 8, parcel E3C;
docs/host/e3c.md, section 3).

    python3 hw/e3c/keep.py <out> <log> <case> <expect>      run with the host tree as the current folder

  <out>     run_case's --out folder: records.bin and report.json, and records.sha256, coreutils' `sha256sum` of
            records.bin, which the box script writes before this runs
  <log>     the run's log: run_case's stdout and stderr
  <case>    the run's case folder: piece.json (its frames) and replay.json (each recording's payload SHA-256)
  <expect>  the model's expectation of the run, `expect/<run>.json` from `hw/e3c/e3c.py expect`

It writes into <out>, whenever records.bin is whole:
  reads.bin    the record at every local 63 + 64 q, in order: one record in 64, each canonical (21 bytes)
  head.bin     records 0 to 63
and always hashes.json, what it found, and prints ONE line, last:
  KEEP <run>: IDENTICAL, ...             exit 0
  KEEP <run>: NOT IDENTICAL: <why>       exit 1
  KEEP <run>: UNREAD: <why>              exit 2, an input it needs could not be read
Only exit 0 lets the box script remove records.bin; any other stops the day (the lead's ruling, 2026-12-02 08:17, Q2).

IDENTICAL means every one of: the log's last line is run_case's PASS line; report.json says no refusal, deadline or
failure, and as many records as frames; records.bin is frames x 21 bytes; its SHA-256 by hashlib and by coreutils is
the expectation's, and so is each block's of the expectation's `block` records; the OR of every record's flags byte is
the expectation's; the reads and the head cut here hash to the expectation's reads and head; every read carries its
place's index; and report.json's replay read back is replay.json's SHA-256 for every recording, its guard intact.

Standard library, `spec/` and `host/library.py`'s record layout. Nothing of the model, numpy, tests/ or learn/.

WHAT IT CANNOT SEE: a difference that keeps a block's SHA-256 (a collision); whether the expectation is the model's
(the desktop made it, and its compare holds the kept reads to the model's reads, field for field).
"""
import hashlib
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from host import library as L  # noqa: E402

RECORD = struct.Struct("<" + "".join(code for _name, _at, _width, code in L.PACKED_FIELDS))
RECORD_BYTES = RECORD.size
FLAGS_AT = [at for name, at, _w, _c in L.PACKED_FIELDS if name == "flags"][0]
INDEX = struct.Struct("<" + [code for name, _a, _w, code in L.PACKED_FIELDS if name == "index"][0])
GRID = 64
HEAD = 64
ENDS = ("refused", "deadline", "failed", "records_refused", "close_failed")
PASS_LINE = "PASS host.run_case"
if RECORD_BYTES != L.RECORD_BYTES or [name for name, *_r in L.PACKED_FIELDS][0] != "index":
    raise ImportError("hw/e3c/keep.py reads a record whose first field is its index, of host/library.py's size")


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def last_line(path):
    """The last line of a log that is not empty, or None."""
    with open(path, encoding="utf-8", errors="replace") as f:
        lines = [x for x in f.read().split("\n") if x.strip()]
    return lines[-1] if lines else None


def cut(data, frames):
    """(reads, head, the place of the first read whose index is not its place, or None): the records at every local
    63 + 64 q and records 0 to 63 of a records file of `frames` records."""
    reads, bad = bytearray(), None
    for at in range(GRID - 1, frames, GRID):
        rec = data[at * RECORD_BYTES:(at + 1) * RECORD_BYTES]
        if bad is None and INDEX.unpack_from(rec)[0] != at:
            bad = at
        reads += rec
    return bytes(reads), bytes(data[:min(HEAD, frames) * RECORD_BYTES]), bad


def flags_seen(data):
    """The OR of every record's flags byte."""
    seen = 0
    for v in set(data[FLAGS_AT::RECORD_BYTES]):
        seen |= v
    return seen


def keep(out, log, case, expect):
    """Returns (exit code, what was found). Writes reads.bin and head.bin when records.bin is whole, and hashes.json."""
    found = {"out": out, "verdict": None, "why": []}
    try:
        piece = _json(os.path.join(case, "piece.json"))
        replay = _json(os.path.join(case, "replay.json"))
        exp = _json(expect)
        frames, block = piece["frames"], exp["block"]
        want_back = [r["payload_sha256"] for r in replay["recordings"]]
    except (OSError, ValueError, KeyError, TypeError) as e:
        found.update(verdict="UNREAD", why=["an input could not be read: %s: %s" % (type(e).__name__, e)])
        return 2, _done(out, found)
    found.update(name=exp.get("name"), frames=frames, block=block)
    why = found["why"]
    try:
        line = last_line(log)
    except OSError as e:
        line = None
        why.append("the log could not be read: %s" % e)
    found["last_line"] = line
    if line is None or not line.startswith(PASS_LINE):
        why.append("the log's last line is not run_case's PASS line: %r" % (line,))
    try:
        report = _json(os.path.join(out, "report.json"))
    except (OSError, ValueError) as e:
        report = None
        why.append("no report.json could be read: %s" % e)
    if report is not None:
        ends = [k for k in ENDS if k in report]
        if ends:
            why.append("report.json ends %s" % ", ".join("%s %s" % (k, report[k]) for k in ends))
        run = report.get("run") or {}
        if report.get("records") != frames or run.get("records") != frames:
            why.append("report.json says %r records written and %r by the kernel, of %d frames"
                       % (report.get("records"), run.get("records"), frames))
        back = report.get("replay") or {}
        found["read_back_sha256"], found["guard_intact"] = back.get("read_back_sha256"), back.get("guard_intact")
        if back.get("read_back_sha256") != want_back:
            why.append("the replay read back is not replay.json's SHA-256 for every recording")
        if back.get("guard_intact") is not True:
            why.append("the replay's guard is not intact: %r" % (back.get("guard_intact"),))
    path = os.path.join(out, "records.bin")
    if not os.path.exists(path):
        why.append("no records.bin")
        found["verdict"] = "NOT IDENTICAL"
        return 1, _done(out, found)
    with open(path, "rb") as f:
        data = f.read()
    found["bytes"] = len(data)
    whole = hashlib.sha256(data).hexdigest()
    blocks = [hashlib.sha256(data[i:i + block * RECORD_BYTES]).hexdigest()
              for i in range(0, len(data), block * RECORD_BYTES)]
    found.update(records=len(data) // RECORD_BYTES, sha256=whole, blocks=blocks, flags=flags_seen(data))
    try:
        with open(os.path.join(out, "records.sha256"), encoding="utf-8") as f:
            found["sha256_coreutils"] = (f.read().split() or [None])[0]
    except OSError:
        found["sha256_coreutils"] = None
    if len(data) != frames * RECORD_BYTES:
        why.append("RUN_LENGTH: records.bin is %d bytes, not %d records of %d" % (len(data), frames, RECORD_BYTES))
    else:
        reads, head, bad = cut(data, frames)
        with open(os.path.join(out, "reads.bin"), "wb") as f:
            f.write(reads)
        with open(os.path.join(out, "head.bin"), "wb") as f:
            f.write(head)
        found.update(reads=len(reads) // RECORD_BYTES, reads_sha256=hashlib.sha256(reads).hexdigest(),
                     head_sha256=hashlib.sha256(head).hexdigest())
        if bad is not None:
            why.append("RECORD_ORDER: the read at place %d carries another index" % bad)
        if found["reads_sha256"] != exp.get("reads_sha256"):
            why.append("the reads cut here are not the model's reads")
        if found["head_sha256"] != exp.get("head_sha256"):
            why.append("the head cut here is not the model's head")
    if found["records"] != exp.get("records"):
        why.append("%d records; the model's run has %r" % (found["records"], exp.get("records")))
    if whole != exp.get("sha256"):
        differ = [b for b in range(max(len(blocks), len(exp.get("blocks") or [])))
                  if b >= len(blocks) or b >= len(exp["blocks"]) or blocks[b] != exp["blocks"][b]]
        why.append("its SHA-256 is not the model's: block(s) %s differ, the first records %d to %d"
                   % (differ[:5], differ[0] * block, (differ[0] + 1) * block - 1) if differ else
                   "its SHA-256 is not the model's, and every block's is")
    elif blocks != exp.get("blocks"):
        why.append("the whole is the model's and the blocks' SHA-256 are not the expectation's")
    if found["sha256_coreutils"] != exp.get("sha256"):
        why.append("coreutils' SHA-256 %r is not the model's" % (found["sha256_coreutils"],))
    if found["flags"] != exp.get("flags"):
        why.append("flags 0x%X seen where the model's are 0x%X" % (found["flags"], exp.get("flags", -1)))
    found["verdict"] = "IDENTICAL" if not why else "NOT IDENTICAL"
    return (0 if not why else 1), _done(out, found)


def _done(out, found):
    try:
        with open(os.path.join(out, "hashes.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(found, f, indent=1)
            f.write("\n")
    except OSError as e:
        found["why"].append("hashes.json could not be written: %s" % e)
    return found


def main(argv):
    if len(argv) != 4:
        print("KEEP: UNREAD: usage: keep.py <out> <log> <case> <expect>", flush=True)
        return 2
    code, found = keep(*argv)
    name = found.get("name") or os.path.basename(os.path.normpath(argv[0]))
    if code == 0:
        print("KEEP %s: IDENTICAL, %d records, every block the model's; %d reads and %d head records kept"
              % (name, found["records"], found["reads"], min(HEAD, found["frames"])), flush=True)
    else:
        print("KEEP %s: %s: %s" % (name, found["verdict"], "; ".join(found["why"])), flush=True)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
