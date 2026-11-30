# The host's work in each generation, faster, word for word

Parcel HOSTP, round 6, 2026-11-27. This is track E of [the round's plan](../plans/R6-routing-build-and-clock.md): the host's work in each generation, held to the library's own parse word for word. The design and its measurements were ruled by the lead at 12:13 that day, all five questions answered yes (the round's ledger, not committed). Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here has a row in the register at the end.

**What a pass is evidence of.** Every route reads a run's slots into the same fields as the library's `parse_slot`, field for field. Every route also refuses where `parse_slot` refuses, by the same name and words. Each faster route is held to `parse_slot`, never to the model: the model judges a card day's records afterwards, on the desktop, as it always has. **Nothing here is evidence about sensitivity, and nothing here has run on the card or the box.** The box's timing of these routes is the lead's (section 7), and F1 is the card day that runs them.

## 1. Where things are

| what | where |
|---|---|
| the new call, its answer, and the library's own bulk parse | `host/library.py`: `Library.packed`, `Packed`, `parse_packed` |
| the buffer kept from one start to the next | `host/library.py`: `Library.start(..., keep=True)` |
| the C++ parse | `host/slot_parse.cpp` |
| its binding | `host/backend_xrt.py`: `SlotParse`, `parse_of`, `load_parse`, `Backend.parse_slots` |
| the shim's build line, with the parse | `host/xrt_shim.cpp`, its header |
| E0C's timed run on the new path, both ways | `hw/e0c/timed.py` (`--keep-open`, `score_packed`) |
| the card day's script, a second timed run | `hw/e0c/box_e0.sh` |
| the box's timing of the routes | `hw/e0c/routes.py` |
| the tests | `tests/test_hostp_packed.py`, `test_hostp_refusals.py`, `test_hostp_cxx.py`, `test_hostp_keep.py`, `test_hostp_timed.py` |

`records`, `host/run_case.py`, `host/ops.py`, `host/drive.py`, `host/fake.py`, `spec/` and `model/` are unchanged. The definition is unchanged, so no record goes stale.

## 2. Why: where a generation's time went

Round 4's ten timed generations on the card averaged 2,828 ms ([CARD-e0.md](../studies/CARD-e0.md), CE12; HP1). The records took 2,232 ms of that. Only 53 ms of it was the fetch from the card; the rest was `parse_slot`, one `struct` unpack, two checks and one dict for each of 1,280,128 slots, 1.70 us a slot (HP2). The card's own run was 256 ms.

## 3. The routes, measured on the desktop

**The slots** are the learner's card day's saved records, made back into slots in the parcel's scratch folder: each record's 21 bytes and 11 zero bytes. The records are round 5's `card-l/runs/run-080028/{flow,flow-again,moved,rich}/records.bin`, read only. A generation's size, 1,280,128 slots, is taken from the start of each run (HP3).

**The routes:**
- `parse_slot`, slot by slot, as `records` reads.
- `iter_unpack`: `struct.iter_unpack` over the whole buffer to tuples, with the padding and flags checked over the buffer.
- **"one-op", the library's own `parse_packed`.** Each field of the score record is one strided copy of the slots, viewed as items of the field's width. The bytes past the record are checked in three such pieces under today's definition: byte 21, bytes 22 to 23, and bytes 24 to 31. The flags column is held to the reserved mask by `bytes.translate`.
- Multiprocessing: the slots in chunks across worker processes, each running one-op, either pickled to the workers or through shared memory.
- The C++ parse through `ctypes`.

**Two sets of timings,** each on a desktop the TimeSheet called FREE before every run, and each shared with work whose load is not known here:
- **Set A**, 2026-11-27 12:00:25 to 12:01:20, by the parcel's scratch scripts, with Python's cyclic collector on. The desktop was shared with another project's verifier (B0452) and with this round's other parcels (HP4, HP5).
- **Set B**, 14:32:13 to 14:35:49, by the committed `hw/e0c/routes.py` with the collector off, as `timed.py` runs. Booked beside it were this round's two verifiers (B0470, B0473) and another project's two windows (B0461, B0467), by the lead's ledger (HP17).

Each cell is the best and the median of 5 to 9 repeats, in ms; `parse_slot`'s is the best of 2. The C++ is a 64-bit DLL built by `/c/msys64/mingw64/bin/g++.exe` (MinGW's x86_64 compiler, not the box's), loaded into the desktop's 64-bit Python:

| route | set | flow | flow-again | moved | rich |
|---|---|---|---|---|---|
| `parse_slot` | A | 2,792 | 3,036 | 2,908 | 2,828 |
| `parse_slot` | B | 3,600 | 3,030 | 2,796 | 2,873 |
| `iter_unpack`, checks over the buffer | A | 232 / 234 | 256 / 257 | 225 / 245 | 247 / 295 |
| `iter_unpack`, checks over the buffer | B | 128 / 162 | 95 / 110 | 88 / 92 | 92 / 104 |
| one-op (`parse_packed`) | A | 65 / 76 | 59 / 76 | 68 / 71 | 58 / 62 |
| one-op (`parse_packed`) | B | 104 / 113 | 62 / 66 | 63 / 71 | 51 / 53 |
| 4 workers, chunks pickled | B | 158 / 179 | 115 / 139 | 108 / 116 | 99 / 111 |
| 4 workers, shared memory | A | 47 / 50 | 54 / 67 | 45 / 50 | 45 / 51 |
| 4 workers, shared memory | B | 52 / 54 | 40 / 42 | 38 / 47 | 40 / 48 |
| C++ through `ctypes`, 64-bit, columns in bytearrays | A | 20 / 22 | 18 / 22 | 17 / 21 | 15 / 19 |
| C++ through `ctypes`, 64-bit, columns in bytearrays | B | 29 / 34 | 22 / 24 | 19 / 21 | 14 / 16 |
| the XRT backend's Python copy of a Fetch | A | 20 / 22 | 29 / 30 | 21 / 22 | 22 / 23 |
| the XRT backend's Python copy of a Fetch | B | 31 / 32 | 21 / 24 | 17 / 21 | 18 / 18 |

Set B's first run, flow's, was slower on every route than its other three, which is BELIEVED to be the load beside it. **`iter_unpack` is about half as fast with the collector on (set A) as off (set B):** it makes 1,280,128 tuples, and a full collection walks them. The other routes make few objects and move less between the sets. In set B every route was also EQUAL and the same as `parse_slot` on all 27 plants of the tree (below), and each run of `routes.py` took 49 to 62 s whole (HP18).

**Also measured, in set A** (HP6):
- The workers with their chunks pickled lose to one process: 141 to 214 ms for 2 to 6 workers. Each pool's start took 430 to 624 ms, outside those figures.
- The C++ parse alone, by its own clock: 9.3 to 17.4 ms built 64-bit, and **13.0 to 17.6 ms built 32-bit by the PATH's g++**, MSYS2's mingw32.
- The XRT backend's Python copy of a Fetch of a generation's bytes, a `ctypes` buffer and its `.raw`, took best 19.6 to 28.6 ms and median 21.7 to 30.1. That copy is inside every route's fetch, the new one too (limit 4).

**Every route is `parse_slot`'s, field for field, on every record there is:** all 19,922,944 records of the four runs (HP7). **No record of the four has a flag set**, so the tests make the allowed values 1 to 3 themselves. **Every route refuses as `parse_slot` does** on 24 plants, by the same name and detail. They are the brief's four (an unwritten slot; a reserved flag; both in one slot; a reserved flag in an earlier slot and an unwritten slot in a later one), the fourth's reverse, a non-zero byte at each of the 11 bytes past the record, each of the 6 reserved bits, and slot 0 and the last slot unwritten (HP8).

**The tree holds 27 plants, three more than set A had.** My own mutant pass found that the 24 did not hold the one-op parse to taking the least place, first over the padding and the flags, then over the padding's pieces (HP14).
- The first gap is there because an unwritten slot's flags byte, 0xA5, is itself reserved. So "an unwritten slot early, a reserved flag later" has a reserved flag early too. The new plant is a single byte past the record in an earlier slot and a reserved flag in a later one.
- The second gap is there because every plant marked one slot, or a whole slot. The new plants are byte 21 of an earlier slot and byte 30 of a later one, and the reverse.

`tests/test_hostp_refusals.py` and `hw/e0c/routes.py` carry all 27.

**The choice** (HP9):
- **The C++ parse in the XRT backend, with one-op beside it in Python**, giving the same answer on the fake backend and on a shim built without the C++.
- Multiprocessing is not chosen. It loses to one-op when pickled, and to the C++ with shared memory, and it costs half a second of start and four processes. **`multiprocessing` stays off the library's list of modules.** The box's script still times it (section 7).
- numpy is not a route: Logan's answer to the plan's question 5.

**The rest of a generation**, over `host.fake` on the desktop, three repeats each: set A at 12:06 by the scratch `gen_parts.py`, collector on (HP10); set B at 14:36:43 by the scratch `gen_parts_b.py` over the committed code, collector off (HP19):
- `start` took 102 to 121 ms (A) and 105 to 126 (B). Of that, the library's own checks of the table and the schedule before any write were 36 to 39 (A) and 29 to 47 (B), and the pattern's bytes 8 to 10 (A) and 9 to 11 (B). A second start into the kept buffer took 82 to 137 ms (B), no better than a first over the fake, whose Allocate is only a bytearray.
- The score's 20,000 reads took 15.8 to 20.2 ms (A) and 11.3 to 13.0 (B) from dicts, and 5.7 to 9.2 (A) and 4.5 to 5.4 (B) from the packed columns.
- The records' canonical bytes took 1,136 to 1,279 ms (A) and 1,012 to 1,078 (B) from dicts, and 113 to 127 (A) and 102 to 153 (B) from the packed columns.
- `packed` itself, the fake's Fetch with the Python path, took 81 to 98 ms (B), against `records`' 2,592 to 2,966.

On the card, round 4's `start` was 94 ms, of which its Allocate took 9.7 to 10.2 ms and its Fill 7.5 to 7.8 (HP11). **So keeping the buffer saves about a tenth of `start` (HP15), and most of `start` is the library's own Python** (limit 9).

## 4. The new call: `Library.packed(first=0, count=None, parse=None)`

**Its answer is a `Packed`.** It holds `first` and `count`, and `columns`: for each field of the definition's score record, by name, the field's little-endian bytes for every slot in order, `count` times its width. The bytes are copied from the slots and never interpreted. Its methods:
- `value(name, i)`, read by `struct` on any host;
- `column(name)`, a `memoryview` in the host's own byte order, refused with a ValueError on a host that is not little-endian;
- `record(i)`, the dict `parse_slot` makes;
- `canonical()`, the records' bytes as `host/run_case.py` writes `records.bin`.

**Its operations are `records`' own:** the same Fetch of the same bytes, and nothing else. So a trace, and `timed.py`'s fetch, mean what they meant. It is not in `PROCEDURES`. It is driven by `host.drive.run_by_calls`, as the learner's calls are (the lead's ruling).

**Its refusals are `records`':**
- the same ValueErrors when no run has finished and for a range outside the run;
- RUN_LENGTH when the kernel says more records than frames;
- an empty answer for `count` 0;
- the same ValueError for a fetch of the wrong length;
- **RECORD_SLOT and RESERVED_BITS from `parse_slot` itself.** The parse names the place of the first slot in order that is not a record, and the library hands that one slot to `parse_slot`. So the name and the words are `parse_slot`'s, and within a slot RECORD_SLOT comes before RESERVED_BITS, by construction.

**What it holds of a parse's answer** is a ValueError for each of: a place outside the slots; a place `parse_slot` reads as a record; columns that are not the record's fields, or not `count` long. A parse that answers "none" for a slot that is not a record is not seen (limit 3).

**`records` stands beside it, unchanged** in code, answer, refusals and operations, and every caller of `records` keeps it (limit 5).

## 5. The C++ parse, and its binding

**`host/slot_parse.cpp` holds one C function, `ut_parse_slots`.**
- In one pass it finds the first slot whose padding, OR-ed with its flags and the reserved mask, is not zero. In the same pass it copies every field of every slot into that field's column, byte for byte.
- **It retypes no fact of the definition.** The layout comes from Python, made by `SlotParse` from `spec/constants.py`: the slot, the record's bytes, each field's place and width, the flags' byte and the mask.
- It returns 1 with a message for a layout it cannot take. Python raises that as an OSError, the shim's convention.
- It uses no XRT, so it compiles alone.

**On the box** it is built into the shim's own library. The shim's build line, in `host/xrt_shim.cpp`'s header, gains the one file:

    g++ -std=c++17 -O2 -Wall -shared -fPIC host/xrt_shim.cpp host/slot_parse.cpp -I"$XILINX_XRT/include" -L"$XILINX_XRT/lib" -lxrt_coreutil -o <a folder outside the tree>/libundertone_xrt.so

A shim built without it still works. `Backend.parse_slots` is then None, and `packed` reads by the library's own Python.

**The binding,** in `host/backend_xrt.py`, the one file of the library `ctypes` may be in:
- `SlotParse` hands the fetched bytes to C without a copy, and gives C each column as a bytearray by address.
- `parse_of(cdll)` is a `SlotParse` when the library exports the function, and None when it does not. `CtypesShim.parse` is that.

## 6. The rest of a generation, and E0C's timed run both ways

**The buffer kept:** `start(..., keep=True)`.
- It uses again the buffer an earlier kept start allocated, when the size is this run's. Otherwise it allocates anew, and keeps that buffer.
- **Every start fills its buffer with the pattern, kept or not.** So a slot nothing wrote in this run is RECORD_SLOT, and the earlier run's record there cannot pass ([host.md](host.md), section 5).
- A refusal already latched is raised before the kept buffer is filled, and the last run's records stay readable (host.md, section 3).
- `reset` keeps the buffer.
- **`keep=False`, the default, is today's start exactly**, held against `vectors/host/writes.json`.

**The device kept open:** `hw/e0c/timed.py --keep-open`.
- The device is opened in generation 0 and closed after the last. One `Library` serves the ten, each generation starting with `keep=True` and having a trace of its own.
- "open" is 0 after generation 0, and "close" is 0 before the last. So each sum is its parts', and the total holds one open and one close.
- An end that is not done still resets, reads the kernel's answer, closes, and stops the ten.
- The ten would otherwise hold ten buffers of 41 MB until the close (HP16, limit 7).

**Both ways** the timed run now reads by `packed`:
- with the backend's `parse_slots` when it has one, and the library's Python path otherwise;
- the score from the packed columns (`score_packed`: `score`'s places, RECORD_ORDER and strict crossing);
- `records.bin` from `canonical()`, the same bytes as before, so the desktop's comparison with the model stands.

The part named "records" keeps its name, so `e0c.py timed-judge` and `tests/test_e0c_timed.py` stand. `timed.json` gains "kept_open", "parse" ("shim" or "python") and each generation's "buffer" ("allocated" or "kept"). By default each generation opens the device afresh, as round 4's did. `hw/e0c/box_e0.sh` runs the ten twice: as before into `timed/`, then `--keep-open` into `timed-kept/`. That is the plan's W10, for F1.

## 7. The box's timing: `hw/e0c/routes.py`

The script uses the standard library, `host/`, `spec/` and `model.refusal` alone, which `tests/test_e0c_compare.py`'s own box check holds.
- **What it times,** with the collector off and every repeat printed: `parse_slot`, `iter_unpack`, the library's `parse_packed`, pools of workers pickled and shared for each `--workers` count, and the C++ of `--parse`. Apart, it times the Fetch's Python copy.
- **What it holds:** every route equal to `parse_slot` field for field, and the same as `parse_slot` on each of the 27 plants of section 3.
- **Its last line of standard output** is `ROUTES: ...` with each route's best and median, exit 0. Otherwise it is `ROUTES-DIFFER: ...` and exit 1. It is printed before any cleanup (below), and every line is flushed as it is printed.
- **Its slots** are a run's records.bin given by `--records`, or a fixed rule's slots, which set the flags 0 to 3.

**The lead's run on the box,** after 19:00 or another day (the lead's ruling), in a snapshot of the merge holding `host/`, `spec/`, `model/` and `hw/e0c/`:

    g++ -std=c++17 -O2 -Wall -shared -fPIC host/slot_parse.cpp -o <folder>/libundertone_parse.so
    nice -n 19 timeout 600 python3 hw/e0c/routes.py --parse <folder>/libundertone_parse.so --workers 4,8,16 [--records <a records.bin>]

**The box's run, set C** (the lead's, 2026-11-27 19:04:08 to 19:05:58, the g++ build included). It ran on an export of `f437835`, under Python 3.12.3 and g++ 13.3.0, on 1,280,128 slots of the fixed rule, the box at a load average of about 27 on its 36 threads. Its log is `reports/s1.log` in the round's folder (HP21, HP22):

| route | best ms | median ms |
|---|---|---|
| `parse_slot` | 5,926.9 | 5,969.6 |
| `iter_unpack`, checks over the buffer | 268.1 | 268.1 |
| one-op (`parse_packed`) | 148.2 | 148.2 |
| 4, 8 and 16 workers, chunks pickled | 166.9, 105.2, 85.4 | 168.0, 106.5, 91.5 |
| 4, 8 and 16 workers, shared memory | 42.3, 33.0, 26.5 | 42.7, 41.4, 33.6 |
| **C++ through `ctypes`** | **27.3** | **27.3** |
| the XRT backend's Python copy of a Fetch | 63.7 | 64.0 |

- Every route was EQUAL to `parse_slot`, and the same as `parse_slot` on 27 of 27 plants.
- The pools started in 15 to 43 ms, against 420 to 624 on the desktop: Linux forks its workers, and Windows spawns them.
- **So the Arc gets no trial** (HP23): the best route the library can take on the box, the C++, is 27.3 ms, under the lead's bar of 50, at a load of 27.
- 16 workers through shared memory were as fast at their best (26.5 ms against the C++'s 27.3) and slower at their median (33.6 against 27.3), and are not a route the library takes (section 3). *Restated by the lead at the merge, from VHOSTP's narrow pass.*
- **The Fetch's own Python copy, 63.7 ms on the loaded box, is now the larger host cost.** It is `host/ops.py`'s and every backend's, and a later round's (limit 4).

**The run ended in a traceback, and the cleanup is mended** (HP24):
- **What happened.** Every figure and plant was printed first. Then the cleanup's `shm.unlink()` raised FileNotFoundError for a segment already gone, so the `ROUTES:` line was never printed, and the run exited 1.
- **The cause is BELIEVED, from the log and Python 3.12's `multiprocessing`; it ran on Linux only in the lead's run.**
  - The pool of 4 was made before the shared memory. So on Linux its workers were forked before the parent's resource tracker existed, and each started a tracker of its own when it attached the segments.
  - At their end those trackers unlinked the segments as "leaked". The log's warnings, "There appear to be 2 leaked shared_memory objects" and then ENOENT for both names, are theirs.
- **The mend:**
  - the `ROUTES:` line is printed before the cleanup;
  - the cleanup, `release`, tries each step alone, writes a failure to stderr as a `CLEANUP:` line, and raises nothing;
  - the one pair of segments is made before any pool;
  - every line is flushed as it is printed.
- **What the desktop's tests can reach.** Windows has no unlink and spawns its workers, so neither the box's trackers nor its FileNotFoundError can happen here. The tests plant the failures in the parent's own objects (section 8). **That the new order stops the trackers' unlink only the box can show** (limit 13).
- **The box's second run** (the lead's, 2026-11-28 09:03:24 to 09:05:04, on an export of `cb27304`, at a load average of about 29; HP25):
  - It exited 0, and its last line was `ROUTES:`, every route EQUAL and 27 of 27 plants the same.
  - Its stderr was empty: no `CLEANUP:` line, no warning of leaked shared memory, no traceback. No `psm_` segment was left in `/dev/shm`, and there was none before.
  - The C++ was 27.4 ms best and 27.5 median, where the first run gave 27.3. 16 workers through shared memory gave 36.4 best and 41.5 median.
  - So the failure did not come again in one run. That making the segments first is why stays BELIEVED (limit 13). *Added by the lead.*

## 8. The tests and the controls

`python -m pytest -q -p no:cacheprovider tests/test_hostp_*.py`: 57 tests (HP13). With no `g++` on the PATH, the C++ tests skip by name, `HOSTP-NO-CXX`; a gate run that counts that skip is not a plain pass.

| file | holds |
|---|---|
| `test_hostp_packed.py` | `packed` is `records` field for field: on 20,000 seeded records reaching every field's ends and the flags 0 to 3, under both profiles, and on the scripted kernel's run. `value`, `record`, `column` and `canonical` agree, `canonical` is `timed.canonical`'s bytes, and the operations are `records`' by both drivers. Also covered: the refusals before the fetch, RUN_LENGTH, a short fetch, what the library holds of a parse's answer, the layout from the definition, and `column` refused on a big-endian host |
| `test_hostp_refusals.py` | the 27 plants of section 3 (on 3,000 slots) and the slot past what the kernel wrote: `packed` refuses each exactly as `records` does, under both profiles. A bad slot read from `first` is named by its place in the run |
| `test_hostp_cxx.py` | `host/slot_parse.cpp` compiled with a driver by the PATH's g++, `-Werror`: its columns and place are `parse_packed`'s on 20,000 seeded slots and all 27 plants. On a layout made in the test with one field of each width, 1, 2, 4 and 8, its columns and place are `struct`'s over the same bytes, on 3,000 random slots clean and with four faults planted. It refuses 7 layouts with its messages. `SlotParse` through a `ctypes` stand-in gives `parse_packed`'s answer and the definition's layout, and raises C's failure as an OSError. `parse_of`; the XRT backend over `test_host_xrt.py`'s fake shim carrying the parse, read by `packed` as `records` reads |
| `test_hostp_keep.py` | `keep=False` and no `keep` are the hand-worked `start_v1`, and so is a first kept start. A second kept start is that without the Allocate, filling the same buffer again; `reset` keeps it, and another size allocates anew. The slot a run did not write into a kept buffer is RECORD_SLOT by `packed` and `records`. A latched refusal before a kept start, in each of the four registers, changes nothing below the seam. `keep` must be a bool |
| `test_hostp_timed.py` | `--keep-open` over one stand-in for the ten: one open and one close, one Allocate, the parts, the "buffer" and "parse" fields, records.bin equal to the default mode's, and `timed-judge` PASS. An end not done stops the ten. `score_packed` is `score`. `routes.py`'s imports; a short run of it, from made slots and from a records.bin; `box_e0.sh`'s second run. **`routes.py`'s cleanup:** the `ROUTES:` line printed before `release`. With every unlink raising FileNotFoundError, as on the box, the result is still the last line and the exit 0, each failure a `CLEANUP:` line on stderr, both segments closed and unlinked, and both made before any pool. With a close raising BufferError the run still goes on to every step. `release` itself tries every step in order and raises nothing |

**The named controls,** each made inside a test and never a change to the shipped code. Each is first shown to pass the clean case. Their output, as printed (2026-11-27 12:59, HP13's run):

| control | what saw it |
|---|---|
| a parse that holds the padding and not the flags | "CONTROL padding only, a reserved flag: records ('RESERVED_BITS', 'slot 1000: flags 0x07'); packed None" |
| a parse that names the last bad slot | "CONTROL last bad slot, a reserved flag early, an unwritten slot later: records ('RESERVED_BITS', 'slot 1000: flags 0x0B'); packed ('RECORD_SLOT', "slot 2000's bytes past its record are not zero (a5a5a5a5a5a5a5a5a5a5a5): nothing wrote a record there")" |
| a library that raises RESERVED_BITS first within a slot | "CONTROL flags first, both in one slot: records ('RECORD_SLOT', "slot 1000's bytes past its record are not zero (0000000001000000000000): nothing wrote a record there"); packed ('RESERVED_BITS', 'slot 1000: flags 0x83')" |
| a parse whose padding skips bytes 22 and 23 | "CONTROL skips 22 to 23, byte 22 not zero: records ('RECORD_SLOT', "slot 2000's bytes past its record are not zero (0080000000000000000000): nothing wrote a record there"); packed None" |
| a binding that hands C the offsets reversed | "the stand-in was handed offsets [13, 9, 8, 0]; the columns that differ: ['epoch', 'flags', 'index', 'score']" |
| a library whose second start skips its Fill | "slot 59 read as" run 1's record there, `{'index': 12245449001360183253, ...}` for both, where RECORD_SLOT was due |
| sets 3 and 4 exchanged under `--keep-open` | "gen 3 gen3.blob DIFFERENT; found 3, noise 1 (the model's 0, 1) DIFFER" and "gen 4 gen4.blob DIFFERENT; found 0, noise 1 (the model's 3, 1) DIFFER" |
| `routes.py` with its cleanup as it was on the box, every unlink raising FileNotFoundError (2026-11-28 08:28) | "CONTROL routes, the old cleanup: FileNotFoundError: [Errno 2] No such file or directory: '/psm_planted'", with the first segment unlinked and the second never reached |
| a route in `routes.py` that holds no flags | `PLANTS python           19 of 27 the same as parse_slot's`, and the last line `ROUTES-DIFFER: parse_slot 1.5 / 1.5 ms EQUAL; iter_unpack 0.1 / 0.1 ms EQUAL; python 0.2 / 0.2 ms DIFFERS; c++ NOT RUN (no --parse)`, exit 1 |

**My own pass as a verifier would make it** (HP14). I planted 32 faults, each alone, in a copy of the tree: 16 in `host/library.py`, 3 in the binding, 4 in the C++, 5 in `timed.py`, 1 in `routes.py`, 1 in `box_e0.sh`, and 2 more in `host/library.py` added after the first pass. For each I ran the tests named for it.
- The first pass, on the commit of 12:45, saw 28 of 30.
- Not seen: "the flags place not the least" (the 24 plants did not separate it, section 3), and "packed holds no fetch length" (my mutant had left the check in place, so it was not the fault its name says; I rewrote it).
- With the 27 plants and the two padding mutants, the third pass saw 32 of 32.
- The C++ mask mutant was at first seen only by `-Werror` (an unused variable), not by a comparison. It was rewritten to keep the low four bits of the mask, and the comparison then saw it.
- **The verifier VHOSTP found what my pass missed: the C++'s copy of a 2-byte field ran under no test.** The score record has fields of 8, 4 and 1 bytes and none of 2, so no layout of the definition reaches that branch, and a mutant copying 1 byte there passed every test. `SlotParse` makes its layout from the definition alone, so the new test reaches `ut_parse_slots` through its own driver. It uses a layout with one field of each width, each but the first at an offset its width does not divide, held against `struct` over the same bytes. Two mutants of the 2-byte copy, one byte copied and the copy one byte late, pass the earlier test of the same file and fail the new one (HP20).
- **The box found the cleanup's fault** (section 7), and five faults of the mended cleanup, each planted alone, are each seen by its tests (HP24). One of those mutants was itself broken at first (an indentation error, seen only as a collection error). It was mended, and then failed the ordering test.

## 9. Limits

Each is stated by the behaviour it concedes.

1. **The timings are the desktop's, under shared load, and not the box's.**
   - The desktop is Windows, with Python 3.12.15 and MinGW's g++ 16.1.0: 64-bit for the `ctypes` figures and 32-bit for the PATH's build. The box is Linux, with g++ 13.3.0 and Python 3.12.3 (host.md, H19), and its CPU and memory are not read here.
   - The 32-bit and 64-bit parse alone measured alike, which is BELIEVED to say the parse is bound by memory, not by the word's width (HP6).
   - Round 4's slot-by-slot parse on the box, 1.70 us a slot, was no slower than this desktop's 2.18 to 2.37 (HP2, HP4). That the box is no slower for the new routes is BELIEVED; `routes.py` on the box measures it.
2. **The first size holds the C++ as the PATH's 32-bit g++ builds it**, through a driver, and the binding through a `ctypes` stand-in. The box's own build of the shim first meets `parse_slot` in `routes.py`, and its records first meet the model in F1.
3. **A parse that answers "none" for a slot that is not a record is not seen when it runs.** The library cannot see it without a second scan, which is what the parse saves. Each parse is held to `parse_slot` by the tests and by `routes.py`.
4. **The Fetch's Python copy stays:** a median of 18 to 32 ms here over both sets, and a median of 64.0 ms (best 63.7) on the loaded box, more than the C++ parse's 27.3 there, for every route (HP6, HP17, HP21). A fetch and parse in one, from the buffer object's own memory, would need an eighth operation of the seam in `host/ops.py` and in every backend. That is not HOSTP's (the lead's ruling).
5. **`records`, `host/run_case.py` and E0's 20 pieces still parse slot by slot,** about 11 s of each piece's 6.4 million records at round 4's rate (COMPUTED, HP2).
6. **`packed` is not driven over the simulated kernel.** It makes only `records`' Fetch, which that backend answers, but no bench runs it. Its first size is over `host.fake`, which models no block.
7. **Kept open:** what XRT and the card do across ten runs in one open is F1's to see. Without the kept buffer, ten would be held until the close, and whether the card's memory group would take ten is not read. *Restated by the lead after the card day of 2026-11-30:* ten runs in one open, in one kept buffer, were each the model's word for word, on each of three images. That is 427 to 455 ms a generation, 7,918 to 8,439 an hour ([CARD-r6.md](../studies/CARD-r6.md), CR2, CR3, CR7). What thousands of runs in one open do is not seen.
8. **`column` reads in the host's byte order** and is refused on a big-endian host; `value` reads little-endian on any host. Neither has run on a big-endian host.
9. **`start`'s own Python is now the larger host part, and it is unchanged:** the checks of the table and the schedule before any write were 36 to 39 ms of `start`'s 102 to 121 over the fake here (HP10).
10. **The stand-ins model no block.** `--keep-open`'s is a `ModelKernel` taking each set at its reset. A real kernel's state across runs in one open is not modelled.
11. **The C++ trusts the sizes it is handed;** `SlotParse` makes them the fetched bytes and `count` times each width.
12. **Nothing here is evidence about sensitivity, or about the card.**
13. **What only the box can show of `routes.py`'s cleanup.**
    - Its tests on the desktop plant FileNotFoundError and BufferError in the parent's own objects. Windows has no unlink, and spawns its workers rather than forking them, so the box's cause cannot happen here.
    - That making the segments before any pool stops the trackers' unlink is BELIEVED. One run on the box has since ended with its `ROUTES:` line, exit 0, and no warning of leaked shared memory (section 7, HP25). One run without the failure does not show its cause.
    - Under any cause, the `ROUTES:` line now comes before the cleanup, and no failure of the cleanup changes the exit.
14. **Two parts of that cleanup are held by no test** (VHOSTP's narrow pass on HOSTP-2). Every line of the standard output, the `ROUTES:` line among them, is printed with `flush=True` (`say`), so that it reaches the log before a cleanup that could stop the process; and each `CLEANUP:` line is printed inside a guard of its own, so that a failing stderr cannot itself escape `release()`. Either could be removed and every test would still pass. *Added by the lead at the merge.*

## 10. Register

Set A's commands are the parcel's scratch scripts (`routes.py`, `slot_parse.cpp`, `gen_parts.py` in the parcel's scratch folder, not in the tree; their output files beside them). The ledger's entry of 12:09 holds their figures.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| HP1 | Round 4's ten timed generations averaged 2,828 ms: records 2,232 (the fetch 53 inside), finish 256, open 208, start 94, close 23, score 13 | READ | [CARD-e0.md](../studies/CARD-e0.md), CE12 and "The timed runs" | that record |
| HP2 | Round 4's parse on the box was 1.70 us a slot: (2,232 - 53) ms over 1,280,128 slots; E0's piece of 6.4 million records is then about 11 s of parse | COMPUTED | HP1; 2,179 / 1,280,128; 6,400,000 x 1.70 us | a timed parse on the box |
| HP3 | The four runs' records are 4,194,304, 4,194,304, 4,194,304 and 7,340,032 (19,922,944 in all), and a generation's slots are 40,964,096 bytes | MEASURED | the scratch `routes.py make` (11:56:50) and `whole` (12:03:30 to 12:04:51) | those files |
| HP4 | Set A's rows of section 3's table: each route's best and median on each run's generation | MEASURED | the scratch `routes.py time <slots>` for each run, 12:00:25 to 12:01:20, its output files `time-<run>-2.txt`; the DLL by `/c/msys64/mingw64/bin/g++.exe -std=c++17 -O2 -Wall -Wextra -shared -static` | a rerun, or `hw/e0c/routes.py` on the same slots |
| HP5 | The desktop at set A: FREE on the TimeSheet before each run; shared with another project's verifier (B0452) and this round's parcels; Python 3.12.15, 64-bit, 12 threads | MEASURED | `timesheet.py check desktop --short` before each run; the lead's entry of 11:50; `python -c` of `struct.calcsize('P')` and `os.cpu_count()` | the TimeSheet's log |
| HP6 | Pickled pools of 2, 4 and 6 workers took 185 to 214, 162 to 163 and 141 to 142 ms (best), each pool's start 430 to 624 ms. The C++ parse alone took 9.3 to 17.4 ms in 64-bit and 13.0 to 17.6 ms in 32-bit. A `ctypes` buffer of the generation and its `.raw` took best 19.6 to 28.6 ms, median 21.7 to 30.1 | MEASURED | the scratch `routes.py time` at 11:57 and 11:58 (`time-flow-1.txt`, `time-moved-1.txt`) and 12:00 to 12:01; `slot_parse64.exe` and `slot_parse32.exe slots-moved.bin 9` at 12:00:00 | a rerun |
| HP7 | Every route's fields equal `parse_slot`'s on all 19,922,944 records, and no record has a flag set | MEASURED | the scratch `routes.py whole`, 12:03:30 to 12:04:51, `whole.txt` | a record that differs |
| HP8 | Every route's refusal equals `parse_slot`'s, name and detail, on the 24 plants | MEASURED | the scratch `routes.py plant slots-rich.bin`, 12:02:29 to 12:03:15, "ALL PLANTS EQUAL"; held in the tree by `test_hostp_refusals.py` and `test_hostp_cxx.py` | a plant that differs |
| HP9 | The C++ in the XRT backend with one-op beside it is the route; multiprocessing and numpy are not | DECISION | the design, ruled by the lead, 2026-11-27 12:13; the plan's question 5 | not applicable |
| HP10 | Over `host.fake`, `start` took 102 to 121 ms (its checks 36 to 39, its pattern 8 to 10); the score 15.8 to 20.2 ms from dicts and 5.7 to 9.2 from columns; the canonical bytes 1,136 to 1,279 ms from dicts and 113 to 127 from columns | MEASURED | the scratch `gen_parts.py slots-moved.bin`, 12:06:14 to 12:06:29, three repeats | a rerun |
| HP11 | Round 4's start on the card held an Allocate of 9.7 to 10.2 ms and a Fill of 7.5 to 7.8 ms | READ | [e0-card/timed.json](../studies/e0-card/timed.json), each generation's `trace_ns` | that file |
| HP12 | `routes.py` on the box takes about 2 minutes at a generation's size with `--workers 4,8,16`: three pools in place of the desktop's one, at about the desktop's rate. *Restated 2026-11-28:* the box's run took 1 min 50 s, the C++'s build included (HP22) | ESTIMATE | HP18's 49 to 62 s with one pool; HP2 | the lead's run |
| HP13 | HOSTP's tests are 57 in five files, and pass; the controls printed section 8's lines | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_hostp_*.py`, 2026-11-28 08:28:13 to 08:28:36: "57 passed"; the controls' lines from the same files with `-s`, 2026-11-27 12:59:08 to 12:59:30 (when they were 51) and 2026-11-28 08:27:55 (the old cleanup's) | that command |
| HP14 | Of 32 faults planted alone in a copy, each is seen by its tests: 28 of 30 at the first pass, 32 of 32 after the plants and two mutants were added | MEASURED | the parcel's scratch `mutate.py <tree> <copy>`, 12:45 to 12:48 (`mutate-1.txt`), 12:54 to 12:58 (`mutate-3.txt`), and the mask mutant again at 12:58:56 (`mutate-3b.txt`) | a planted fault the tests pass |
| HP15 | Keeping the buffer saves the Allocate alone, about a tenth of round 4's `start` on the card: 9.7 to 10.2 ms of 94 | COMPUTED | HP1, HP11; 10.2 / 94 = 0.11 | a timed start with the buffer kept |
| HP16 | A generation's buffer is the guard and its slots, 40,968,064 bytes, about 41 MB; ten of them 409,680,640 bytes | COMPUTED | `host/library.py`, GUARD 3,968 and SLOT 32; 3,968 + 1,280,128 x 32; x 10 | the definition's slot |
| HP17 | Set B's rows of section 3's table, and every route EQUAL and the same as `parse_slot` on 27 of 27 plants, on each run; each pool of 4 started in 420 to 576 ms. The desktop FREE before each run, with B0470, B0473, B0461 and B0467 booked beside it | MEASURED | `python hw/e0c/routes.py --records <run>/records.bin --parse <the DLL> --workers 4 --reps 5` on the tree at 31e6740 with `routes.py`'s shared-memory change, for each run, 14:32:13 to 14:35:49 (`setb-<run>.txt` in the parcel's scratch); the DLL of `host/slot_parse.cpp` (SHA-256 1152506a...) by mingw64's g++, SHA-256 b124a443...; `timesheet.py check desktop --short` before each; the lead's ledger, entries 12:57 to 14:26 | a rerun |
| HP18 | Each run of `routes.py` at a generation's size, with one pool of 4, took 62, 52, 49 and 52 s whole on the desktop | MEASURED | the start and exit times in each `setb-<run>.txt` (HP17) | a rerun |
| HP19 | Over `host.fake` with the committed code and the collector off: `start` 104.5 to 125.6 ms, a kept second start 82.0 to 137.1, its checks 28.9 to 46.9, its pattern 8.5 to 11.4; `records` 2,592 to 2,966 and `packed` 81.4 to 97.8; the score 11.3 to 13.0 from dicts and 4.5 to 5.4 packed; the canonical bytes 1,012 to 1,078 from dicts and 101.7 to 152.6 packed | MEASURED | the scratch `gen_parts_b.py slots-moved.bin <tree>`, 14:36:43 to 14:36:57, three repeats (`setb-gen-parts.txt`) | a rerun |
| HP20 | The C++ copying 1 byte of a 2-byte field, and copying it from one byte late, each fail `test_hostp_cxx_parse_copies_a_field_of_each_width_on_a_layout_of_each`, after the file's first test passed | MEASURED | the parcel's scratch `mutate.py` with `HOSTP_ONLY="2-byte field"`, 15:15:25 to 15:15:40 (`mutate-4.txt`): "1 failed, 1 passed" for each | a 2-byte copy the test passes |
| HP21 | The box's set C, section 7's table: each route's best and median on 1,280,128 slots of the fixed rule (SHA-256 e28f23ad...), every route EQUAL and 27 of 27 plants the same, the pools started in 19.9, 15.4 and 43.2 ms, at a load average of 26.996 | READ | the lead's run, `reports/s1.log` in the round's folder (SHA-256 9c75a9aa...), its lines 106 to 179; `lead.md`, entry 2026-11-27 19:08 | that log |
| HP22 | The box's run was 19:04:08 to 19:05:58, the C++ built there by g++ 13.3.0 (6bec6259...), on an export of `f437835` under Python 3.12.3; it ended at its cleanup in FileNotFoundError for `/psm_164e3203`, exit 1, with no `ROUTES:` line, after the leaked-memory warnings of trackers | READ | `reports/s1.log`, lines 103 to 189 | that log |
| HP23 | The Arc gets no trial: the box's best route the library takes, the C++, 27.3 ms, is under the bar of 50 ms | DECISION | the plan's question 4 as answered; the lead's entry of 2026-11-27 19:08 | not applicable |
| HP24 | With every unlink planted to raise FileNotFoundError, `routes.py` ends `ROUTES:` with exit 0, each failure on stderr; each of 5 faults planted alone in a copy is seen (the result after the cleanup, a failure not caught, a stop at the first failure, the failures on stdout, a pool made before the segments) | MEASURED | `tests/test_hostp_timed.py`'s cleanup tests, 2026-11-28 08:28; the parcel's scratch `mutate.py` with `HOSTP_ONLY="cleanup:"`, 08:29:07 to 08:30:33 (`mutate-5.txt`), the first fault again after its mutant was mended, 08:30:50 (`mutate-5b.txt`) | a planted fault the tests pass |
| HP25 | The box's second run of `routes.py`, 2026-11-28 09:03:24 to 09:05:04, on an export of `cb27304`: exit 0, its last line `ROUTES:` with every route EQUAL; stderr empty (0 `CLEANUP:` lines, 0 warnings of leaked shared memory, 0 tracebacks); 0 `psm_` segments in `/dev/shm` before and after; c++ 27.4 / 27.5 ms, pool-shared-16 36.4 / 41.5 ms (best / median); load average 29.29 at its start | READ | the lead's run, `box/box_s2.sh` (SHA-256 5b0dcd8d...); `reports/s2/` in the round's folder: `s2.log` (d77685c2...), `s2.out` (6fbb15cc...), `s2.err` (empty, e3b0c442...), the same on the box and the desktop | a run on the box that fails at its cleanup |
