# Stage E2 on the card: the host's side

Parcel E2C, round 7, 2026-11-30. It covers everything round 7's card day for stage E2 needs except the card itself, which is the lead's. That is the host library's reset of the learner's sums and its script operation, E2's cases for the card in both forms, the model's expectations made on the desktop before the card runs, the judge, a stand-in for the card in the first size, and the box's script. The code is `hw/e2c/`, with additions to `host/` and two lines of `hw/lrnc/windows.py`; the tests in the gate's first size are `tests/test_e2c_*.py`. The design was ruled by the lead on 2026-11-30 at 11:22 (the round's ledger, not committed), with its eight asks as recommended but one: no second loop beside `hw/lrnc/windows.py`'s `run_script`, which gains the reset instead. Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here is in the register at the end.

**What a pass rests on.** Two authorities, never mixed (D0, section 2).
- **Bit identity rests on the model.** The judge holds every record of every card run to the model's run of that piece, word for word. For the learner's run it also holds each operation's outcome and its bracket inside its window, the learner's registers at the end, and the set a probe solves from the card's own score words.
- **The premise of the pieces rests on the statistics.** Every read of every piece must equal the statistics' read of the continuous stream there (`stats/`, numpy's float filter, exact for these integers).

Then E2F's own judge reads the card's reads, and its entries' counts and its verdict must be the software part's. **Nothing here is evidence about sensitivity:** E2F's counts on the card equal the software's exactly when every read is the model's. Sensitivity is E2F's result in software (`docs/model/e2f.md`).

**What has been run.** Everything here is in the first size, on the desktop: on the model, and through `host.run_case` over a stand-in for the card (`hw/e2c/standin.py`), at a small plan of E2F's (section 7). The stated short form was run once through every step with the stand-in (`short`, section 7). **Nothing of E2C has run on the box or on the card.** The image of round 7 is the lead's link, and the full form's expectations are the lead's run, booked.

*Restated by the lead at round 7's close (2026-12-01):* **all of it has run now.**
- **The expectations,** both forms, by the lead on `e900748` on 2026-11-30, 13:44:43 to 13:57:06, each form's premise EQUAL (the round's ledger, 13:57). The host of `7e14a59` ran with them: `git diff e900748 7e14a59` is empty on `model`, `spec`, `learn`, `stats`, `host`, `hw/e0c`, `hw/e2c` and `hw/lrnc` (the ledger, 2026-12-01 14:43).
- **The card,** 2026-12-01, on the image of `9bd2915` at 100 MHz ([rtl/krnl.md](../rtl/krnl.md), K45), by `box_e2.sh` through this library, each form judged by `e2c.py compare` on the desktop before the next (the ledger, 14:56 and 15:05; [CARD-r7.md](../studies/CARD-r7.md)):
  - **the short form:** four runs, each IDENTICAL by SHA-256; the learner's 34 operations, none refused; s-moved first different at record 221,184 in the score, as predicted; E2F's verdict PASS, the software's; `== E2C CARD VERDICT short: PASS`;
  - **the full form:** twelve runs, each IDENTICAL; the probe on records 270,336 to 278,527 rank 64, the set solved from the card's own score words the model's named set at all 64 taps and giving the card's score at all 8,192; 400,000 reads a model, the continuous stream's; E2F's verdict PASS, the software's; `== E2C CARD VERDICT full: PASS`.
- It is bit identity, on one card in s16x1, at 100 MHz. Nothing here is evidence about sensitivity, as limit 15 says.

## 1. Where things are

| what | where |
|---|---|
| the learner's reset, `lrn_reset(at)`, and `lrn_registers`' read of `lrn_reset_at` | `host/library.py`, `LEARNER_PROCEDURES` |
| the reset as a script operation, `{"op": "reset", "arg": r, "after": n}` | `host/run_case.py`, `LEARN_OPS` |
| the model's run of a placed script, the reset among its operations; the end registers' `reset_named` from the model | `hw/lrnc/windows.py`, `run_script` and `end_registers` (one line each, given by name) |
| the cases, the expectations, the judge, a day through the stand-in | `hw/e2c/e2c.py` (desktop) |
| the first size's stand-in for the card | `hw/e2c/standin.py` (desktop) |
| E2C's own refusal names | `hw/e2c/errors.py` |
| the card day's script for the box | `hw/e2c/box_e2.sh` (box) |
| the tests | `tests/test_e2c_library.py`, `test_e2c_run_case.py`, `test_e2c_cases.py`, `test_e2c_expect.py`, `test_e2c_standin.py`, `test_e2c_judge.py`, `test_e2c_box.py`, and the small plan in `test_e2c_support.py` |

**No row is added to `tests/gates.toml`** (the lead's ruling, Q8): these are plain `test_e2c_*` tests, as LRN-C's are.

**Changed outside `hw/e2c/`, each named by the brief or the ruling:**
- `host/library.py`, `host/run_case.py`;
- `hw/lrnc/windows.py`, two lines;
- `tests/test_lrn_c_library.py`, three changes, each with a comment naming the ruling:
  - the `LEARNER_PROCEDURES` tuple;
  - the both-drivers sequence;
  - `lrn_registers`' list of reads.

Every other test of LRN-C passes unchanged.

## 2. The library's reset

`lrn_reset(at)` is the learner's seventh call, in `LEARNER_PROCEDURES`. **`PROCEDURES` stays at fourteen.** It follows the library's rule, as the learner's other calls do ([lrn-c.md](lrn-c.md), section 2):

| step | what | on a refusal |
|---|---|---|
| 1 | `lrn_open`, if it has not run: the two caps read | LEARN_BOUND, nothing written (a kernel with no learner reads 0 there) |
| 2 | `at` must be an int, 0 to 2^64 - 1; a bool is not | SWAP_INDEX, before any operation |
| 3 | `lrn_refusal` read | a code latched there raised, "latched before this call", nothing written |
| 4 | one WriteMany: `lrn_reset_at`'s lower word at 0xD50, then its upper word at 0xD54, which names the reset | |
| 5 | `lrn_refusal` read back | the fabric's CORE_STOPPED, the learner's RESET_PENDING (a reset named and not made) or SWAP_INDEX (`at` below the next index), cleared by a write of 0 and raised by name |

It returns `{"at": at}`. **The core's refusal is neither read nor written:** the row is the learner's own, and `learn_port` never holds it back (RTL-E's design, the round's ledger, 10:31). The model makes the reset in the step that takes frame `at`, when the next index becomes `at + 1`, before any window judged there. An update at `at` takes the sums before the clear, whichever was named first ([lrn-d.md](../model/lrn-d.md)).

**`lrn_registers`** reads every register as before, then **`lrn_reset_at` last**, lower word then upper, so that every earlier read keeps its place. It reads r while a reset is named and not made, else 0. The bit `reset_named` of `lrn_status` is read from the definition, as every bit is: seven bits since round 7.

## 3. The reset in a learner's script, and its window

`host.run_case --learn <script.json>` takes `{"op": "reset", "arg": r, "after": n}` beside update, commit, write_shadow and clear: exactly those keys, "arg" an int (a bool is not). Its form is checked before the backend opens, and argparse refuses a malformed one: exit 2, "error:" on stderr. The run makes it as it makes an update, after a read of `next_index` at least its "after", and records the same keys: its kind, argument, after, polls, both `next_index` reads, outcome, detail and the trace's ns. A refusal of it is its outcome, by name, and the run goes on.

**`hw/lrnc/windows.py`'s `run_script`** makes a reset by the one line `do["reset"] = learner.reset`, the lead's ruling. So E2C's model runs are LRN-C's loop, held equal to `model.run.learning` with resets under both profiles (`test_e2c_run_script_makes_a_reset_as_model_run_learning_does`). **`end_registers`** reads `reset_named` from the model's `reset_status()`.

**A reset's window** is E2F's rule (E2F's design, section 3, ruled 10:59): taken anywhere in [the last reset's r + 1, r], or [0, r] for the first. At the last reset's r that reset is still named, RESET_PENDING; at r + 1, SWAP_INDEX. A reset changes no other operation's outcome, so the updates' and commits' windows are LRN-C's rule. In E2's layout r = u_t, the seam, and the reset is named at its update's after, behind the update's call.

## 4. The cases

From E2F's layouts, its two forms. Profile s16x1, sigma 1477/1, 64 taps, F 256, count_bits 32, `ahead` the build's 1,024, H = 278,528. The blobs:
- **frozen**, `matched_filter(s16x1, e0)`: the learner's start set and the frozen model;
- **e1**, `matched_filter(s16x1, e1)`;
- **named-<form>**, the set the model's learner makes at u_15, made by `cases` from the model's run of [0, H) at the canonical placements. It is held to the software part's hash, NAMED_SET otherwise.

**The runs of a form** (`runs_of`, in the day's order):
- the learner's piece, from frame 0 to the cut's second bound (the stream's end in the short form), from the frozen set at epoch 0, with the 34 operations;
- the learner's later pieces, under the named set loaded at epoch 16;
- the frozen model and the e1 filter on every held piece, at epoch 0;
- in the short form, **s-moved**: the learner's run with the second reset a block late, the lead's control on the card (Q5).

The held pieces are `hw/e1c/cut.py`'s cut of [H, L) at E1C's stated bounds (the short form: H alone). Each piece's seed is `seed_at` of its first frame, and its schedule is its records less that frame.

**Short form,** seed 2026113001, B 790,528, L 1,302,528:

| run | frames | first | blob, epoch | truth fed | records, bytes |
|---|---|---|---|---|---|
| s-learner | 1,302,528 | 0 | frozen, 0; the 34 operations | 6,048 | 27,353,088 |
| s-frozen | 1,024,000 | 278,528 | frozen, 0 | 4,000 | 21,504,000 |
| s-e1 | 1,024,000 | 278,528 | e1, 0 | 4,000 | 21,504,000 |
| s-moved | 1,302,528 | 0 | frozen, 0; the moved script | 6,048 | 27,353,088 |

**Full form,** seed 2026113000, B 13,078,528, L 25,878,528:

| run | frames | first | blob, epoch | truth fed |
|---|---|---|---|---|
| f-learner-p0 | 6,678,528 | 0 | frozen, 0; the 34 operations | 2,048 |
| f-learner-p1, p2, p3 | 6,400,000 each | 6,678,528, 13,078,528, 19,478,528 | named-full, 16 | 0, 50,000, 50,000 |
| f-frozen-p0 to p3 | 6,400,000 each | 278,528, 6,678,528, 13,078,528, 19,478,528 | frozen, 0 | 0, 0, 50,000, 50,000 |
| f-e1-p0 to p3 | the same | the same | e1, 0 | the same |

**Totals:**
- short: 4 runs, 4,653,056 frames, 97,714,176 bytes of records;
- full: 12 runs, 77,078,528 frames, 1,618,649,088 bytes;
- the longest buffer is f-learner-p0's, 213,716,864 bytes, inside one segment.

**The folder** (`python hw/e2c/e2c.py cases <folder> --form short`, then `--form full --software <the lead's full part>`; each form's cases kept beside the other's):
- `table.json`, `frozen.blob`, `e1.blob`, `named-short.blob`, `named-full.blob`;
- `software-<form>.json`: E2F's software part of the form. `cases` makes the short form's by E2F's own `measure` and `evaluate`, and takes the full form's from the lead's committed record. The named set made here must be its named entry's, NAMED_SET otherwise;
- `script-<form>.json`, `script-short-moved.json`;
- `order-<form>.txt`: one line a run, `<name> <case> <blob> <epoch> learn|load <script or ->`;
- `cases.json`: each form's figures (frames, records' bytes, truth fed, the bytes the box needs free), its windows, its intended outcomes, the probe, the counts by hand, the named set's hash, and the definition's hash;
- `<form>/learner/` and `<form>/held-p<q>/`: each a `piece.json` (first, frames, seed, truth) and a `schedule.json`. A held piece's schedule is shared by every run of it.

**Refused by name** (`hw/e2c/errors.py`, beside the definition's names):
- CASE_SET: a layout that is not one form's;
- SCRIPT_WINDOW: an after outside its window;
- NAMED_SET: a named set not the software part's, or no part to hold it to;
- E1C's cut refusals, under the same spellings: PIECE_CUT, PIECE_LENGTH (the learner's piece too), and PIECE_SET (schedules that do not join back).

## 5. The expectations

**Made on the desktop before the card runs,** by `hw/e2c/e2c.py expect`, as E1C's are: block hashes, not records. Each piece's frames are made from its own seed and local schedule, as the card makes them, and every core run on that piece is stepped on the same frames in one pass. The parts are processes of their own: `--part learner`, `held-p<q>`, `stream`, then `join`; with no part, all of them in order.

**What each part makes:**
- **learner:** each learner run through `run_script`, its records hashed whole and by blocks of 65,536.
  - Kept: the records before H, the reads it holds, each operation's outcome, window and margin, the end registers with `lrn_reset_at`, each update's counts and set hash, and each reset's index and counts.
  - Then the form's own script is run over [0, H) with every operation at its window's lo, and again at its hi. Each must be the canonical run in its records, outcomes, end registers, updates and resets, EDGES_DIFFER otherwise.
  - Refused also, by name:
    - SCRIPT_LATCH: an operation on an unmade update's latch;
    - SCRIPT_WINDOW: an outcome not the layout's intended;
    - COUNTS_BY_HAND: counts at the end not the layout's;
    - NAMED_SET: a last set not the cases' named set.
- **held-p<q>:** every host-loaded run on that piece, its records hashed, its reads kept, its samples hashed.
- **stream:** the continuous stream, frames 0 to L from the form's seed and its whole schedule. It makes:
  - each held piece's samples hashed over the same frames;
  - its frames 0 to H - 1 kept, `train-<form>.bin`, 2 bytes a frame: the probe's windows;
  - **the statistics' reads** under each of the three sets, from H at every 64th frame: E1's `stat_scores_at_reads`, numpy's float filter, exact for these integers (`scores_are_exact`), kept as arrays of 8 bytes a read.
- **join, the premise:**
  - each held piece's samples must be the continuous stream's, PIECE_SAMPLES otherwise;
  - every model read of every run must be the statistics' read there, PIECE_READS otherwise;
  - each model's count of reads must be the stream's.

**Time and disk.**
- **The short form's expectations took 105.9 s** in one process (C13). That covers both learner runs, the edges, the held piece's two cores and the continuous stream.
- **The full form's** are about 23 minutes of one core: about 5 to 10 minutes as six processes, the lead's run, booked (C9).
- **On disk:**
  - the short form's `expect/` was 13,175,581 bytes, two learner runs' records before H (5,849,088 bytes each) the most of it (C13's folder);
  - the full form's is about 26 MB (ESTIMATE): one learner run's records before H, 5.8 MB; the frames before H, 0.56 MB; the statistics' reads and the runs' own, 2 x 3 x 3.2 MB; JSON of block hashes.
  - **The model's records are not kept:** 1.6 GB for the full form. A difference past the kept records is named by making its block again through the model.

**Compared** in `compare` by `hw.e0c.pieces.compare_blocks`: IDENTICAL, or the first differing record named with its field and both values. The record is made again from the kept records when they hold it, else by the model's run of the piece.

## 6. The judge

`python hw/e2c/e2c.py compare <cases> <runs> --form short|full`, on the desktop, from each run's `records.bin`, `report.json` and log. Each check, with what it prints:

1. **The premise:** `expect/<form>.json` must say EQUAL. Else: `== E2C PREMISE <form>: NOT EQUAL or not made`.
2. **Each run's bit identity:** `== E2C RUN <name>: IDENTICAL, <n> records`, or `DIFFERENT: {'record', 'field', 'card', 'model'}`. Also:
   - `; flags 0x.. seen where the model's are 0x..`;
   - `; the run did not end with every record and its PASS line (...)`;
   - `NOT RUN or its files unreadable (...)`.
3. **Each operation of a learner run:** `<run> op <k> <op>(<arg>): <outcome>, the model's <outcome>; bracket [b, a] inside|OUTSIDE its window [lo, hi]; margin left <hi - a>`. A line ends `: NOT the model's` when the outcome, kind, argument or after differs. A key the judge reads that is missing from report.json FAILs by its name (`OP_KEYS`), never read as the model's value.
4. **The end registers of a learner run:** `<run> registers at the end: 20 of 20 the model's`, or `NOT the model's: <key> <card> where the model has <model>; ...`. That is the eight counts, the two caps, the seven bits of `lrn_status` (the word holding no undeclared bit and equal to its bits), `lrn_update_at`, `lrn_refusal` and `lrn_reset_at`. A key missing FAILs by its name (`END_KEYS`).
5. **The probe**, on the learner's records [c_15, H): E2F's own `probe` (`tests/test_e2f_drift.py`, its rank and solve `rank_and_solution`, modulo 2^61 - 1), handed the continuous stream's frames from 0 (`train-<form>.bin`) and the card's own records. The windows must have full rank, and the set solved must be the model's at every tap and give the card's score at every record (`exact`). It prints the 64 taps, card beside model. Else one of:
   - `the windows rank <k>, below 64: no set solved`;
   - `tap <k>: <card> where the model's set has <m>`;
   - `the set solved does not give the card's score at every one of the <n> records`.

   **The card's judge uses `probe()` as E2F's commit `5183ee0` has it:** a set is called exact only inside COEFF_MIN to COEFF_MAX, checked in Python's integers. `c069741`'s check was an int64 product that could wrap for a huge solution (E2F's verifier VE2F). The taps are compared before `exact` is read here, so a wrong set fails at its taps under either.
6. **The reads of each model,** every read of every piece in stream order, at H + 63 + 64 k, each with its index (RECORD_ORDER otherwise). Each must be the statistics' read of the continuous stream there, with the model's epoch (16, or 0) and flags 0. It prints `== E2C READS <model>: <n> reads, each the continuous stream's`, or `DIFFER:` and the first that does not.
7. **The short form's control, s-moved:**
   - IDENTICAL to its own model run (check 2);
   - the two model runs, moved and canonical, differ first at E2F's predicted record and field, 221,184 in the score;
   - the card's moved records differ from the canonical model's first there, with the moved model's value.

   Prints `== E2C CONTROL s-moved: SEEN ...`, or `NOT SEEN` and why.
8. **E2F's judge on the card's reads** (`card_part`, `judge_lines`): E2F's own `evaluate`, run on the card's part.
   - **From the card:**
     - the learner run's records before H, which E2F's training replay, probe, epochs' ranks and epoch starts read;
     - the named model's reads, its live entry;
     - the frozen model's and the e1 filter's reads, each entry made by E2's own `entry_of` handed them and then marked, as a replay is, not of the stream;
     - each operation's outcome at its canonical placement;
     - the learner path's flags.
   - **From the model:** the continuous stream's frames and noise, and the learner's run of [0, H), whose sets are the curve's. The curve is software only (E2F's limit 8).
   - **Held to the software part** (`software-<form>.json`: E2F's own short run, made by `cases`; the lead's committed full part):
     - each entry's epoch, found, threshold, k, above, m, threshold epoch, blob, coefficients, identity to the statistics, core check and pairs;
     - the part's flags, training replay, probe, epochs' ranks, drift, stream and injection hashes, operations, updates, resets, epoch starts, last window and held-out epochs;
     - **E2F's verdict**, its `holds` and `not_as_stated`.

   It prints `== E2C E2F JUDGE: every entry's counts and the part's checks the software part's; E2F's verdict <v>, the software's`. Else `NOT the software's:` with each entry, field and both values. A refusal inside E2F's evaluation of the card's reads, a read missing among them, FAILs by its name.
9. **`== E2C CARD VERDICT <form>: PASS`**, exit 0, only when every line above holds. Else `FAIL:` and the first line that failed, exit 1. It writes `card-e2c-<form>.json`.

## 7. The stand-in for the card

`hw/e2c/standin.py`:
- **`ResetCard`** is LRN-C's `LearnerCard` (`hw/lrnc/standin.py`, imported) taught the reset:
  - the write of `lrn_reset_at`'s upper word is `reset(r)` on the model's learner, at the next index where the write lands;
  - its refusal is latched in `lrn_refusal`, and the core's refusal reads 0;
  - `lrn_reset_at` reads r while named, else 0, and `lrn_status` carries `reset_named` from `reset_status()`.
- **A host-loaded run** is E1C's `CardModel` (`hw/e1c/standin.py`), imported unchanged.

Each run goes through `hw/e0c/run_piece.py` and `host.run_case`, unchanged, as the box gives them their arguments. **So the stand-in's records are the model's run with each operation at the index where the host's write landed in it,** and the judge holds them to the canonical run. Like LRN-C's, it is not a kernel. What it does not model is in section 11.

**The scale of the tests** (`tests/test_e2c_support.py`): `layout` of E2F's `make_plan("small", 4, 96, 8, seed, delay=384, guard=32)`.
- That is E2F's SMALL with 96 calibration blocks where SMALL has 16: 16 blocks of 4 trials, H = 8,704, B = 14,848, L = 15,872, E2F's seed for each form.
- Why 96: E2F's evaluation sets each threshold from the signal-free reads at 0.01, which needs one crossing, so m of at least 100; 96 + 8 = 104.
- The statistics' floor of 100 crossings (`stats.recovery`'s `MIN_CROSSINGS`, which `stats.empirical` and `stats.tolerance` import by value) is lowered to 1 inside the tests that evaluate, as E1C's tiny plan did.
- At this plan E2F's verdict is FAIL for the card's part and the software's alike, since its plan is not one of E2F's stated forms. The judge holds the two equal.

**The stated short form through every step,** `python hw/e2c/e2c.py short <folder>`, is the command that shows E2F's verdict PASS through the stand-in. It is not in the gate.

## 8. What runs where, and what crosses

- **The box** runs a `git archive` of this parcel's commit: `host/`, `model/`, `spec/`, `hw/e0c/` and `hw/e2c/`, with the shim built there.
  - `hw/e2c/box_e2.sh` reads its runs from `order-<form>.txt`, in order, or the named ones of it, in that order.
  - Each run is `timeout 900 python3 hw/e0c/run_piece.py` with run_case's arguments and `--polls 2000000`, its stdin closed. A learner run adds `--learn <script> --count-bits 32 --update-frames 256`.
  - Besides those it runs only `python3 -c` with `json` and `sys` (`test_e2c_box.py`).
- **Refused before any run,** each by a line `REFUSED: ...` and exit 1:
  - no order file for the form;
  - the run folder there already;
  - the image missing, or its SHA-256 not the one given;
  - the tree's `SPEC_SHA256` not `cases.json`'s;
  - /data with fewer bytes free than `cases.json`'s `box_needs_bytes` for the form, which is 5 x 10^9 bytes and the form's records with a quarter more (trap 25): 7,023,311,360 for the full form, computed in bytes;
  - a run named that is not in the form's order.
- **After each run** it logs:
  - the exit and the last lines;
  - the records' SHA-256 against the expectation's, a look only;
  - the records' size against frames x 21.

  A host-loaded run's `trace.json` is removed, its size logged: its report holds all the judge reads. A learner run's trace is kept, since it times each operation.
- **At the end** it takes health after and SHA256SUMS of everything left, and logs the run folder's size and /data's free bytes.
- **Desktop to box:** the host tree, the cases folder and its `expect/` JSON files.
  - The short form's cases folder, without `expect/`, was 1,195,203 bytes (C18).
  - The full form's adds about 8 MB (ESTIMATE): two schedules of 50,000 records.
- **On /data at most:** the full form's 1,618,649,088 bytes of records, beside the reports, logs and learner trace. The box refuses to start it with fewer than 7,023,311,360 bytes free.
- **Box to desktop:** the whole run folder: records, reports, logs, the learner runs' traces, the health files and SHA256SUMS. The run folder, the cases and the host tree are then removed from the box, after the copy is checked by SHA-256, the same day (trap 25).

**The day, as the lead would run it** (the lead's ruling, 11:22):
1. On the desktop, on the READY commit:
   - `python hw/e2c/e2c.py cases <cases> --form short`, which makes E2F's short part by E2F's own run, about 20 s;
   - `cases <cases> --form full --software <the lead's full part of E2F, made on 5183ee0 or later>`;
   - `expect <cases> --form short`, about two minutes;
   - for the full form, `expect <cases> --form full --part P`, with P each of `learner`, `held-p0` to `held-p3` and `stream`, a process each, then `--part join`: the lead's run, booked.

   Their SHA-256 go in the ledger before the card runs.
2. Copy the host tree and the cases to the box, and build the shim there.
3. On the box, detached, each start in its own ssh with nothing else in it (traps 19 and 26):

   `nohup setsid bash <tree>/hw/e2c/box_e2.sh <tree> <build> <cases> short <image sha256> > <log> 2>&1 < /dev/null &`

   **The box is held quiet through E2's runs by a sensitive booking** (the lead's ruling).
4. Copy back, check by SHA-256, and judge the short form: `compare <cases> <runs> --form short`. **Go on only on PASS.**
5. The same for the full form: `... full <image sha256>`, f-learner-p0 first.
6. **A run whose bracket falls outside its window is made again once, alone:** `... full <sha> f-learner-p0`, into a new folder, and the newer run is judged. A second miss goes to the lead.
7. Then LRN-C's four runs and E0's ten timed, on their own scripts.

## 9. Where the host lands an operation

**The host lands an operation as LRN-C's does, unchanged.** It waits by rounds of `step` until a read of `next_index` is at least the "after", reads `next_index`, makes the call, and reads `next_index` again. The reset follows its update at the same after: the only operation in E2's script that follows another.

**What the card has shown.** In the twelve committed LRN-C card reports (round 5's four, round 6's eight; 57 operations):
- an operation that waited landed 83 to 359 frames past its after;
- a first operation, at after 0, landed 296 to 443 past it;
- a follower landed up to 3,137 past it: the fourth of four, behind a shadow write of about 1,000 frames;
- a bracket was 157 to 1,251 frames wide;
- a call took 9.3 to 117.8 us;
- a round of the wait was 135 to 322 frames.

So in E2's layout a commit should end within about 900 frames of its after, and a reset within about 1,600 (ESTIMATE). The least margin is 6,912 frames, 1.38 ms.

**Nothing in the kernel paces the frames but the source.** Read in the RTL:
- `rtl/source/source.sv` offers a frame every SAMPLE_CLOCKS x CHANNELS clocks, 20 under s16x1, with no ready input;
- `rtl/krnl/undertone_krnl.sv` wires the source's valid straight into the injector's;
- [source.md](../rtl/source.md) section 2 says there is no back-pressure, and [krnl.md](../rtl/krnl.md) section 4 that nothing slows the source.

So the stream runs at about 200 ns a frame at 100 MHz whatever the host does. A host behind its truth is refused, INJECT_OVERLAP, and a full record queue RECORD_QUEUE, each ending the run by name. What could still land an operation late is a pause of the host's process of more than about 1 ms between the wait's last read and its write (6,912 - 1,600 frames at 200 ns): hence the quiet box.

**How near the edge.** To the edge itself: every placement inside a window gives the same run, held by `expect`'s edge runs on the card's own script. So a landing inside is the model's run at any margin, and the judge prints each margin left. A run is made again only when a bracket is outside its window.

## 10. The tests, and the named controls

| file | holds |
|---|---|
| `test_e2c_library.py` | `lrn_reset`'s operations, written out; SWAP_INDEX before any operation for a str, a bool, -1, 2^64, a float, None; both ends of the field taken; a code latched before, raised with nothing written; RESET_PENDING, SWAP_INDEX and CORE_STOPPED read back by name and cleared; the core's refusal not read; a kernel with no learner LEARN_BOUND; `lrn_registers`' `lrn_reset_at` last and `reset_named`; both drivers the same |
| `test_e2c_run_case.py` | the reset's form, each malformed one refused by argparse before the backend opens; the 34 operations through run_case on the stand-in; RESET_PENDING for a second reset and SWAP_INDEX for one below the next index, each the model's; a reset named at the stream's length read named at the end; `run_script`'s reset equal to `model.run.learning` under both profiles, and without its line another run; `end_registers`' `reset_named` from the learner |
| `test_e2c_cases.py` | E2F's stated forms, without a run: section 4's runs, first frames, frames, truth and bytes, and the pieces E2F's own `card_pieces`; at the small plan, each form's runs, pieces, seeds, truth and figures; the named set and its software part kept; one form's cases kept beside the other's; CASE_SET, SCRIPT_WINDOW, NAMED_SET, PIECE_CUT, PIECE_LENGTH, PIECE_SET, each alone |
| `test_e2c_expect.py` | what an expectation holds; the parts made one at a time the same as at once; the premise; SCRIPT_LATCH, SCRIPT_WINDOW, COUNTS_BY_HAND, NAMED_SET, EDGES_DIFFER, PIECE_SAMPLES, PIECE_READS, CASE_SET, each alone |
| `test_e2c_standin.py` | the stand-in's reset read as the fabric's; RESET_PENDING latched in the learner alone, twice refused_again; the learner's run the expectation's at strides 1 and 37, every landing inside its window |
| `test_e2c_judge.py` | the small day passes in both forms, E2F's verdict the software's; the brief's controls; E2F's judge on the card's reads, each entry's field, each part check and the verdict changed alone, and a refusal or a failure inside E2F's evaluation; each condition of the verdict broken alone; every key the judge reads deleted alone; the command line's exit codes |
| `test_e2c_support.py` | the small plan, E2F's SMALL with 96 calibration blocks |
| `test_e2c_box.py` | what the box runs and imports; every flag one of run_case's; `timeout 900`; no stop after a refused run; the refusals, each before any run; the order's six fields; the size line; the trace removed for a host-loaded run alone; SHA256SUMS; the detached start |

**The brief's controls, each with what it printed** (the small day; row C14):
- `lrn_reset` handed "5", True, -1 and 2^64: each `SWAP_INDEX: a reset at ...; a reset's index is an int inside 0..2^64 - 1`, with no operation after it. A code latched before: `RESET_PENDING: lrn_reset: the learner's refusal was latched before this call, and nothing was written`, its one operation the latch's read.
- **A second reset while one is named,** through run_case on the stand-in: the second's outcome `RESET_PENDING`, detail "the learner RESET_PENDING", the first made at r + 1, and the model's outcome at the same landing RESET_PENDING (`test_e2c_a_second_reset_while_one_is_named_...`).
- **The script's reset** with no "arg", or one that is a str, a bool, a float or None, or with a key more: argparse, exit 2, "error:" and "--learn" on stderr, the backend never made.
- **One record of one run changed,** s-learner's 2,053 and s-frozen's 300, in each field: `== E2C RUN s-learner: DIFFERENT: {'record': 2053, 'field': 'index', 'card': 2054, 'model': 2053}`, and so for epoch, flags (with `; flags 0x1 seen where the model's are 0x0`) and score.
- **A bracket one frame outside its window:** `s-learner op 1 commit(896): taken, the model's taken; bracket [767, 814] OUTSIDE its window [768, 896]`; `op 7 reset(2048): ...; bracket [1961, 2049] OUTSIDE its window [0, 2048]; margin left -1`. Also an update late and the second reset early.
- **The reset made a frame late in the stand-in's fabric:**
  - with r = u_t: `IDENTICAL`, `20 of 20 the model's`, PASS (limit 7);
  - with both resets at u_t + 63: `DIFFERENT: {'record': 2944, 'field': 'score', 'card': 1332544454, 'model': 1325606924}` and `lrn_count0 23 where the model has 24`.
- **The probe's set with one coefficient moved by one:** `tap 0: -12884 where the model's set has -12885 (1 tap(s) differ)`; tap 31, -88039 where -88040; tap 63, 19773 where 19772.
- **A later piece seeded without its offset,** f-frozen-p2: `DIFFERENT: {'record': 1, 'field': 'score', ...}` and `READS frozen: DIFFER: read at 14911: ...`.
- **The end registers wrong:** `reset_named 1 where the model has 0`; `lrn_count1 25 where the model has 24`; `lrn_reset_at 6144 where the model has 0`.
- **E2F's judge on the card's reads not the software's:**
  - a frozen card read raised, its hashes made to match: `E2F JUDGE: NOT the software's: frozen g=None threshold 1446895304.0 where the software's is 1399179503.0; reset g=6 pairs ...`;
  - an entry's count, a part's check, and the verdict each changed alone: each named.

**Also, each condition of the verdict broken alone:** a run's files missing; a run without its PASS line; a run that wrote fewer records; a flag with its expectation made to match; each key the judge reads deleted alone; an outcome, an argument, an after or a kind not the model's; every other register; a read with another index; a read's epoch or flags alone; more reads than the stream has; the probe below full rank and a set that misses a record; the moved control not where E2F predicts, and the moved run the learner's; no premise; no software part; a learner run missing an operation; E2F's judge left out.

## 11. Limits

Each is stated by the behaviour it concedes.

1. **Nothing of E2C has run on the box or on the card.** Everything in the first size is the library against the model, through the stand-in, at a small plan. *Restated by the lead at round 7's close (2026-12-01):* it ran on the box and the card on 2026-12-01, both forms PASS (the restatement under "What has been run", above). The first size is still the library against the model through the stand-in: the card day is no test of the gate's.
2. **The landings are an ESTIMATE until the card day:** LRN-C's 57 operations on two images, and E2's layout has its own. A pause of the box's process longer than the margin left loses the run. The judge sees it (OUTSIDE its window), and the run is made again. *Restated by the lead at round 7's close (2026-12-01):* on the card day the judge, which requires every bracket inside its window (section 6), gave PASS for both forms at the first run of each, so no run was made again (the round's ledger, 14:56 and 15:05). The landings' own margins, against C5's ESTIMATE, are not restated here; the card day's record is [CARD-r7.md](../studies/CARD-r7.md).
3. **The bracket rests on PCIe's ordering**, as LRN-C's limit 3: a read issued after posted writes returns after they land (BELIEVED).
4. **`lrn_reset_at`'s two words are read apart, and nothing holds them.** A reset made between the two reads would read r's lower word and 0. The library reads them at the end of a run, where no reset is named in E2's cases, and every index of E2's cases is below 2^32, so the upper word is 0 throughout.
5. **The stand-in models no block:**
   - no CORE_STOPPED;
   - no clock but its count of polls, and writes land at once and in order;
   - no port shared by the learner's shadow writes and the host's reads;
   - XRT, the box and the card's frame rate vary nothing.

   What it holds is the library's, run_case's and the judge's logic over the model's learner with the reset.
6. **Every read is held to the continuous stream through the statistics' filter of the continuous stream's samples,** exact for these integers. The card's frames never come back. The probe's windows are the model's frames, not the card's.
7. **A reset made a frame late cannot be seen on the card's own case.** With r = u_t, the first window after the seam is judged at u_t + 64, so a reset up to 63 frames late gives the same run. The stand-in's control shows it both ways (`test_e2c_control_a_reset_a_frame_late_is_unseen_at_r_u_t_and_seen_at_u_t_plus_63`). RTL-E's benches hold the moment from both sides in simulation. The lead kept the card's case at r = u_t (11:22).
8. **A reset made twice, or with the counts already 0, shows in no register** (LRN-D's limit 4): only in the sets that follow and the two counts.
9. **The windows are E2F's and LRN-C's rules,** held by `expect`'s edge runs over [0, H) on the card's own script. That nothing after the last operation can differ at an edge is the argument, not a run.
10. **`box_e2.sh` is held by reading its text, not by running it.** `bash -n` was run on it by hand. A change of its behaviour that keeps the lines the test reads passes.
11. **A host-loaded run's trace is removed on the box,** so a question about its own timing is answered from its report.json alone.
12. **The gate never sees E2F's verdict PASS on a card's part.** At the tests' small plan E2F's verdict is FAIL for card and software alike, the plan not one of E2F's stated forms, and the judge holds the two equal. The statistics' floor of crossings is lowered there to 1. The stated short form's PASS through the stand-in is the `short` command's, run by hand.
13. **`compare(..., e2f=False)` leaves E2F's judge out** for the tests of other checks. The verdict is then FAIL, NOT RUN, and a test holds that. A caller that read only the other lines would miss E2F's.
14. **E2F's judge on the card takes the curve, g = 0 to 7, from the model's learner,** not from the card. The card's sets show in its records and the probe; the curve's replays are software's.
15. **One card, s16x1, one clock, one draw a form.** Nothing here is evidence about sensitivity.

## 12. Register

"The first size's tests" is `python -m pytest -q -p no:cacheprovider tests/test_e2c_*.py`. Scratch scripts are in the round's scratch folder, not in the tree.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| C1 | Section 4's runs, frames, first frames, truth fed and records' bytes of each form | COMPUTED | E2F's layouts through `pieces_of`, `schedules_of` and `runs_of`, against E2F's `card_pieces`; held by `test_e2c_the_cards_cases_are_e2fs_forms_as_section_4_states` | that test |
| C2 | The short form is 4 runs, 4,653,056 frames and 97,714,176 bytes of records; the full form 12 runs, 77,078,528 frames and 1,618,649,088 bytes; the longest buffer 213,716,864 bytes | COMPUTED | 2 x 1,302,528 + 2 x 1,024,000; 6,678,528 + 11 x 6,400,000; each x 21; 6,678,528 x 32 + 3,968; held by the test of C1 | that test |
| C3 | The full form needs 7,023,311,360 bytes free on /data before the box starts it | COMPUTED | 5 x 10^9 + 1,618,649,088 x 5 / 4, `cases.json`'s `box_needs_bytes`; held by `test_e2c_the_cards_cases_are_e2fs_forms_as_section_4_states`, and by `test_e2c_cases_json_states_the_frames_bytes_truth_and_the_boxs_need_in_bytes` at the small plan | those tests |
| C4 | In the twelve committed LRN-C card reports, 57 operations: an operation that waited landed 83 to 359 frames past its after; a first one 296 to 443; a follower up to 3,137; brackets 157 to 1,251 frames wide; a call 9.3 to 117.8 us; a round of the wait 135 to 322 frames | MEASURED | the parcel's scratch script landings.py over `docs/studies/learn-card/runs/*/report.json` and `docs/studies/r6-card/lrnc/*/runs/*/report.json`, 2026-11-30 11:10: **not in the tree** | a rerun on those reports |
| C5 | In E2's layout a commit ends within about 900 frames of its after and a reset within about 1,600 | ESTIMATE | C4's widest waited landing and widest brackets: 359 + 524 for a commit; 359 + 588 + 588 for a reset behind its update's call | the card day's brackets |
| C6 | The least margin of E2's operations is 6,912 frames, 1.38 ms | READ | E2F's design, section 2 (the round's ledger, 10:55), ruled 10:59 | E2F's windows |
| C7 | The source offers a frame every 20 clocks under s16x1 with no back-pressure, so about 200 ns a frame at 100 MHz | READ | `rtl/source/source.sv`, THE CLOCKS; [source.md](../rtl/source.md) row S5; [krnl.md](../rtl/krnl.md) section 4; [CARD-first-light.md](../studies/CARD-first-light.md) row C12 | the RTL; the card's brackets |
| C8 | The desktop's cost a frame on E2's layout, under the desktop's other load: the learner over [0, H) with the 34 operations, records packed and hashed, 19.58 us; three cores, packed and hashed, 49.70 us; the source and the injector alone, 2.38 us | MEASURED | the parcel's scratch script rates.py, 2026-11-30 11:16, 278,528, 200,000 and 1,000,000 frames: **not in the tree** | a rerun |
| C9 | The full form's expectations are about 23 minutes of one core, about 5.3 minutes as six processes with six cores free; the short form's about 74 s. *Restated by the lead at round 7's close (2026-12-01):* the lead's run made the full form's six parts as six processes from 13:45:22 to about 13:51 on 2026-11-30, and joined them at 13:51:02, each exit 0: about 5 minutes 40 seconds from the parts' start to the join, against the ESTIMATE's 5.3 (the round's ledger, 13:57) | ESTIMATE | C8's rates over section 4's frames, and two edge runs of [0, H). The 74 s was worked before s-moved was in the short form: it left out s-moved's learner run (about 26 s at C8's rate) and the third run of [0, H), each in C13's measured 105.9 s | the lead's expect run |
| C10 | The box's /data had 13 GB free on 2026-11-30 at 09:27 | READ | the round's ledger, `lead.md`, wave 0 | the box's `df` |
| C11 | The cases' noise table has 13,523 entries | READ | [lrn-c.md](lrn-c.md), row K15 | `len(model.source.gaussian_table(1477, 1))` |
| C12 | The ruling's choices: the card's resets at r = u_t; s-moved; the full form's expectations the lead's; no gate row; no second loop beside `run_script` | DECISION | the lead's ruling, 2026-11-30 11:22 | a later ruling of the lead's |
| C13 | The stated short form through every step with the stand-in: PASS; its four runs IDENTICAL; every bracket inside its window; the probe rank 64 and the named set at all 64 taps, exact on 8,192 records; 16,000 reads a model, each the continuous stream's; s-moved SEEN at 221,184 in the score; E2F's verdict PASS, the software's; its steps 20.5 s (E2F's software part), 5.6 s (cases), 105.9 s (expect), 121.1 s (the four runs through the stand-in), 11.7 s (compare), on a desktop other work shared | MEASURED | `python hw/e2c/e2c.py short <folder>`, 2026-11-30 12:14:20 to 12:18:46, on this parcel's tree before its commit | a rerun |
| C14 | Each control of section 10 printed what it quotes | MEASURED | the parcel's scratch script controls.py, 2026-11-30 12:19:02 to 12:19:32, the small day: **not in the tree**; each line is asserted by its test in `tests/test_e2c_*.py` | those tests |
| C15 | The small plan: H 8,704, B 14,848, L 15,872, 104 signal-free reads, 112 reads a model; E2F's evaluation at the floor of 100 crossings refuses it, TOO_FEW_NOISE_SCORES, and at a floor of 1 makes a part | MEASURED | `test_e2c_support_the_small_layout_is_e2fs_small_with_96_calibration_blocks`; the parcel's scratch script try_small.py, 12:00:57 (E2F's SMALL of 16 blocks refused) and 12:02:19 (96 blocks: measure 0.38 s, evaluate 1.41 s) | that test; a rerun |
| C16 | Faults of this parcel's own, each planted alone in a copy of the tree, each failed the test named for it: 39, one only after a test was added (the reads' count); then 7 in the probe and E2F's judge, one only after a test was added (a failure inside E2F's evaluation of the card's reads); 46 in all | MEASURED | the parcel's scratch script mutate.py, 2026-11-30 11:45:55 to 11:58:11, and 12:24:12 to 12:34:50 after the merge of E2F's code: **not in the tree**; each fault is a one-place edit, listed in the round's ledger | a fault of another shape that passes: the limits name some |
| C17 | The card's judge uses E2F's `probe()` of commit 5183ee0 | READ | `git log`: the merge `a0d769a` of 5183ee0 into this branch | a later merge |
| C18 | C13's short form: its cases folder without `expect/` 1,195,203 bytes; its `expect/` 13,175,581 bytes; its four runs' folder, records, reports, logs and traces through the stand-in, 113,932,038 bytes | MEASURED | `du -sb --exclude=runs --exclude=expect <folder>`, `du -sb <folder>/expect` and `du -sb <folder>/runs` on C13's folder, 2026-11-30 about 12:24 | a rerun |
| C19 | The parcel's tests, run alone: 146 passed in 80.04 s, on a desktop other work shared; the most of it the judge's file, whose small plan is run through the stand-in once and judged about 70 times, a few with E2F's evaluation. That is above the 60 s this parcel's design set itself; the lead accepted it (2026-11-30 12:36). Five tests were added after this run | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_e2c_*.py`, 2026-11-30 12:19:41 to 12:21:03 | a rerun; the times move with the desktop's load |
