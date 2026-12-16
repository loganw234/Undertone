# E1W and E2W on the card: the host's side

Round 10, parcel EW. The design is in the round's ledger, `ledger/EW.md` (05:59), ruled by the lead at 06:04. The definition's rows came with `lead/r10-spec` (4c21eeb), merged into the parcel on the coordinator's word at 06:45. The stage's own design is [ew.md](../model/ew.md).

**This page states the host's lines for the learner that whitens,** and each stage's card day: its cases, expectations, stand-in day, box script and compare (sections 6 and 7). Those were written before LRN-W's learner was in the parcel's branch, and run only after it.

## 1. The definition's rows, as the host uses them

| row | where | what the host does with it |
|---|---|---|
| `lrn_order` | 0xD58, rw, one word | `lrn_set_order(p)` writes it. `lrn_registers` reads it last, for a case that names its order |
| `lrn_cap_order` | 0xD5C, ro, one word | `lrn_open(..., order_max)` reads it third, and holds it to the case's. `lrn_registers` reads it after `lrn_order` |
| LEARN_ORDER | refusal 61 | the library refuses it before any write, for an order that is not an int 0 to the build's cap; it also reads it back from `lrn_refusal`, the fabric's |
| WHITEN_LAW | refusal 62 | latched at an update's finish, as QUANTISE_INPUT is; `lrn_clear` reads it by name like any code |
| `[learn] order_max` | 2 | `LEARN_ORDER_MAX`: the bound on `order_max` and on a cap read |
| `[learn] law_frac_bits` | 24 | not the host's: no row carries a law |

## 2. The order is read only for a case that names it

**`lrn_open` takes a third argument, `order_max`:** the order the case's model learner is made with.
- **Without it,** `lrn_open` reads the two caps it read before round 10, and nothing else. `lrn_registers` reads the 22 words it read before, ending at `lrn_reset_at`'s upper word. **So every case of rounds 5 to 9 makes the same operations and the same report as before, on any image.** Each earlier test that holds those reads by offset is unchanged and passes.
- **With it,** `lrn_open` reads `lrn_cap_order` third. It refuses LEARN_BOUND, by name and with nothing written, in three cases:
  - an `order_max` that is not an int 0 to 2, before any read;
  - a cap outside 0 to 2;
  - a cap that is not the case's.

  A learner that does not whiten reads 0 there, so a case that needs order 2 is refused on such an image before the reset. `lrn_registers` then reads `lrn_order` and `lrn_cap_order` after `lrn_reset_at`.

**This is narrower than the design's section 5,** which had `lrn_open` read the cap for every case. Read so, every learner case's trace would grow by one read, and `lrn_registers`' answer by two rows. That would change round 5's and round 7's tests of the read order, and the form of every record made again this round. The narrower form gives a whitening case everything the design gives it, and leaves an earlier case as it was.

**The lead ruled it as proposed** (the coordinator's message, received between 06:53:21 and 06:54:01, EH4). The reason given: the records made again keep their form. And a learner at an order other than 0 could not hide in them, since they are judged word for word against the model at order 0. What it concedes is limit 4. E1W's and E2W's cases pass `order_max`, so v1.1's card day reads both rows.

## 3. The library's call that writes the order

`lrn_set_order(p)`, beside `lrn_reset`. It is in `WHITEN_PROCEDURES`, not in `LEARNER_PROCEDURES`, whose seven names round 5's and round 7's tests hold. Its steps:

| step | what | refused |
|---|---|---|
| 1 | `lrn_open`, if it has not run | LEARN_BOUND, nothing written |
| 2 | `p` must be an int, 0 to the build's cap as `lrn_open` read it, or 0 to 2 when it was not read; a bool is not | LEARN_ORDER, before any operation |
| 3 | `lrn_refusal` read | a code latched there raised, "latched before this call", nothing written |
| 4 | one Write of `p` at 0xD58 | |
| 5 | `lrn_refusal` read back | the fabric's LEARN_ORDER (an order above the build's), or CORE_STOPPED, cleared by a write of 0 and raised by name |

The core's refusal is neither read nor written: the row is the learner's own. The learner latches the order at an update's naming, takes a write at any time, and keeps the order over its own reset. `krn_reset` sets it to 0. So **every learner script of the stages begins with ("order", p) at 0, at order 0 too:** a run after another would otherwise take the last order written ([ew.md](../model/ew.md), the card's side).

## 4. The order in a learner's script

`host.run_case --learn` takes `{"op": "order", "after": n, "arg": p}`, the same form as a reset: exactly those three keys, `arg` an int, and a bool is not one. It is made through `lrn_set_order`. A refusal is the operation's outcome by name, and the run goes on, as for every operation. `--order-max n` hands `n` to `lrn_open`. Without it the order rows are not read, and a script's ("order", p) is checked against the definition's bound only.

**No C++ change:** `host/slot_parse.cpp` parses the core's records, which are unchanged (BELIEVED, EH5).

## 5. The order's code for other stages

**E3W's card side imports EW's run loop and stand-in cards** (the coordinator's word, received 2026-12-10 between 07:09:58 and 07:13:21, EH7). So they live in `hw/ew/order.py`, which binds no experiment when it is imported. It imports the model, `spec/`, and four modules of other parcels' card code, each bound to no experiment: E0C's kernel model, E2C's and E2K's stand-ins, and E2K's refusals.

`hw/e2k/e2k.py` binds `test_e2k_drift` when it is imported, which is why EW could not reuse its cases. `hw/ew/ew.py` binds EW's two experiments in the same way, and imports this module. The interface takes every plan, stream, script and expectation as an argument:

| name | what it takes | what it gives |
|---|---|---|
| `with_order(script, windows, order, orders=None)` | a script and its windows, as E2F's and E1F's are; the order; the orders allowed, 0 to `LEARN_ORDER_MAX` when None | the script with ("order", p) first at next index 0, and its window [0, the end of the first update's window]. CASE_SET (`E2KRefusal`) for an order that is not an int of `orders`, a bool among them, or for a script with no update |
| `order_line(name, ops)` | a run's report's operations, as `host.run_case` writes them | a line, and the line again when it fails: operation 0 is the order, taken, its write landed no later than the first update's began (`next_index_after` against `next_index_before`). Each operation's bracket against its window is E2C's `ops_lines` |
| `order_registers_line(name, exp, report)` | an expectation, whose `end` holds `lrn_order` and `lrn_cap_order`; a run's report, from a case run with `--order-max` | a line, and the line again when it fails: the order's two rows at the end as `lrn_registers` read them, against the model's. E2C's `registers_lines` reads neither |
| `model_script(script)` | a script | `{next index: [(op, arg), ...]}`, as `model.run.learning` takes it |
| `learner_run(injected, truth, blob, script, update_frames, count_bits, sink, epoch=0, stop=None, learner_class=Learner)` | the injected frames and their truth; the blob; the script; the learner's two caps; a sink for each record; a stop index | `{"learner", "outcomes", "latch"}`: each operation made when the learner's next index is its `after`, an operation on a latched name not made and given the name, an unmade update's own name latched. CASE_SET for an operation the learner does not make, SCRIPT_WINDOW for one the stream never reached |
| `OrderResetCard(profile, blob, sigma, schedule, ...)` | E2C's `ResetCard`'s arguments | the reset card, with the order's rows (below): a run of noise |
| `OrderReplayCard(profile, blob, sigma, schedule, ..., base_read=False)` | E2K's `ReplayResetCard`'s arguments | the replay card, with the order's rows: a run of replayed frames |
| `run_with(card, argv, out)` | a card; `host.run_case`'s arguments, as the stage's box script gives them, with `--order-max` for a case that reads the order's rows; the run's folder | run_case's exit code; `out`.log its stdout, as the box's |

**The order's rows on a stand-in card** (`OrderCard`, the mixin both cards take first):
- A write of `lrn_order` is the model learner's `order(word)`, at the learner's next index then, as an update's write is its `update`. A refusal, LEARN_ORDER, is latched in `lrn_refusal`, as an update's is. Each write lands in the card's `landed` as (next index, "order", word, the name latched or None).
- `lrn_order` reads the order in force: 0 before `krn_start` and after `krn_reset`. The learner's own reset leaves it.
- `lrn_cap_order` reads `host.fake`'s, the definition's `LEARN_ORDER_MAX`.
- An unmade update latches its own name at its finish, QUANTISE_INPUT or WHITEN_LAW. LRN-C's card latches QUANTISE_INPUT for any.

The cards model what their two parents model, and two things less. A write of `lrn_order` before `krn_start` is refused by the card's own check, an AssertionError, where the register would hold it into the run. `host.run_case` makes every learner operation after the start. And the order's latch has no timing in the fabric: the write lands at once, at the next index the host's write reaches.

`tests/test_ew_card.py` holds two things here. In a fresh interpreter, importing `hw.ew.order` loads no module of `tests/` and no experiment's card module. The control: importing `hw.ew.ew` loads both of EW's experiments and E2K's (EH8). `with_order` takes 0, 1 and 2 and refuses -1, 3, a bool, a float and a string.

## 6. E2W's card day

**The lead's day, in order.** Each step is one command, and each is the lead's:
1. The form's recordings: `python tests/test_ew_e2w.py --record short|full <folder>`. Their SHA-256 are committed (`vectors/ew/recordings.json`).
2. The form's software part. For the full form it is the lead's committed full run (`--full`); for the short form, `--short` makes it.
3. `python hw/ew/e2w.py cases <folder> --form F --data <recordings> --part <part.json>`. The named set made here must be the software part's, by the experiment's own `find` and `pack_set` at t = 43 (NAMED_SET otherwise).
4. `python hw/ew/e2w.py expect <folder> --form F --data <recordings>`: every run's expectation, then the premise.
5. On the box, detached: `hw/ew/box_e2w.sh`, its arguments in its header.
6. The run folder copied back and checked by SHA-256, then `python hw/ew/e2w.py compare <folder> <runs> --form F --data <recordings>`. Exit 0 only on PASS.

**The runs.** The short form's are E2K's four: s-learner at order 2, s-frozen, s-whitened, and s-changed (one sample of one recording changed, C3). The full form's are E2K's six with the learner at order 2, and **f-learner0-p0**: v1.0's learner on the same piece, the same frozen blob, its script beginning ("order", 0) (R6).

**What `cases` writes beyond E2K's:**
- `named-<form>.blob`, the order 2's named set, and in the full form `named0-full.blob`, v1.0's set from the second pass;
- `script-<form>.json` and in the full form `script0-full.json`, each beginning with its order;
- in `cases.json`, the stage `e2w`, and for each form its `order`, `order_max` (2: the box script hands it to every learn run, and refuses a form without one of one digit), its windows with the order's, and the counts at the end by hand.

**What `compare` judges beyond E2K's lines.** For each learn run:
- E2C's `ops_lines`, now with the order's operation;
- `order_line`: the order taken, landed before the first update's write began;
- E2C's `registers_lines`;
- `order_registers_line`: `lrn_order` 2 (0 for f-learner0-p0), `lrn_cap_order` 2;
- the probe: for f-learner0-p0 the set solved from its own score words must be `named0-full.blob`.

The part on the card's reads is E2W's own `evaluate`: the learner learned again from the card's records at order 2, by `test_ew_e2w.learn_again`, and in the full form v1.0's set by the second pass. Each entry and check must be the software part's, and E2W's judge (`test_ew_judge.judge_e2w`) on it must print its output on the software part byte for byte. The verdict line is `== E2W VERDICT <form>: PASS|FAIL`, and the judgement is written to `<runs>/card-e2w-<form>.json`.

**What the card's part takes of the runs, and what it leaves.** The recordings as read back, and the flags, that the card's part is handed are those of the runs of the models the software part made: the named set's, the frozen model's and the whitened filter's (`r["model"] in MODELS`). v1.0's learner (f-learner0-p0, its model "reset") and the control s-changed (its model none) are left out, because the software part is made from the models' runs alone. Each of them is held on its own by its run's check, `check_run`: its replay read back against its own list, and its flags against its own expectation. A failure there fails the day by the run's line, before the part is made. C15 plants each of the four alone, the read back and the flags of each of the two runs.

**That adding them would change nothing is an argument, not a check** (VEW2's M10 and M11, [the model's side](../model/ew.md), limit 9):
- On a day whose runs all pass, each of them replays only recordings of the listing that the models' runs replay, and reads them back with the same hashes. Its expectation's flags are among the models' runs' flags. A test holds this premise on both small days.
- On a day where one of them does not pass, its own check fails the day first.

So no test can tell the code from a `compare` that adds them.

**The stand-in.** `standin_day` runs every run of a form's order through `hw/e0c/run_piece.py`, `host.run_case` and `hw/e3c/keep.py`, with the arguments the box script gives. A learn run is on `OrderReplayCard`, with `--order-max 2`; a load run is E2K's. `python hw/ew/e2w.py short <folder>` takes the short form through every step on the stand-in. It is not in the gate.

**A form with an unmade update has no card day** ([the model's side](../model/ew.md), limit 8). The host latches the update's name and the next operation is refused by it, so `expect` refuses the form, SCRIPT_WINDOW, before any card time; with the named set unmade, `cases` refuses it first, NAMED_SET. Control C14 shows the first on a learner that refuses at t = 12. The part's `unmade` and `curve_unmade` are among the fields `compare` holds to the software part's.

**The box script** is E2K's `hw/e2k/box_e2k.sh` line for line, but for five lines: the round's folder, the stage's name, its own hash, the order read from `cases.json` and refused before any run, and `--order-max` on a learn run. `tests/test_ew_box.py` holds that by a diff against its parent, and its control plants each of E2K's refusal clauses, one at a time. Each plant is a difference the test does not name, and is seen.

## 7. E1W's card day

**The lead's day, in order:**
1. `python hw/ew/e1w.py cases <folder> --form F --software <part.json>`. The full form's part is the lead's committed full run; the short form's is made here when not given. The named set made here must be the part's.
2. `python hw/ew/e1w.py expect <folder> --form F`: the learner, each held piece, the stream, then E1F's premise (`join`).
3. On the box, detached: `hw/ew/box_e1w.sh`, its arguments in its header.
4. The copy back checked by SHA-256, then `python hw/ew/e1w.py compare <folder> <runs> --form F`. Exit 0 only on PASS.

**The runs are E1F's,** each learner script beginning ("order", 2) at 0, the short form's moved control's too. E1W has no order-0 run on the card (R6 names E2W's alone).

**What is E1F's and what is EW's own.** `hw/ew/e1w.py` imports E1F's code where it takes its layout or folder as an argument: the blobs, the runs, the held pieces' and the stream's expectations, the premise, the blank stretch's, the probe's and the reads' lines, and the moved control's line. Those lines are printed under E1W's name. What is its own:
- the learner's run: hw/ew/order.py's loop, since E1F's goes through `hw/lrnc/windows.py`'s `run_script`, which makes no order;
- the named set, the cases, the learner's expectations and their edges, and the remake;
- the card's part, its judge, the compare, and the stand-in's day.

**What `compare` judges beyond E1F's lines.** For each learner run, `order_line` and `order_registers_line`. The part on the card's reads is E1W's own `evaluate`, with the full form's second pass at order 0, and the matched filter's reads the card's: E1F's `evaluate` is handed them for that one call. Each field of `PART_KEYS` must be the software part's, E1F's and E1W's, and E1W's verdict must be the software's. E1W's judge (`test_ew_judge.judge_e1w`) on the card's part must print its output on the software part byte for byte. The verdict line is `== E1W CARD VERDICT <form>: PASS|FAIL`, and the judgement is written to `<runs>/card-e1w-<form>.json`.

**The stand-in.** A learner run is on `OrderResetCard`, with `--order-max 2`; a host-loaded run is E2C's stand-in's. `python hw/ew/e1w.py short <folder>` takes the short form through every step. It is not in the gate.

**The box script** is E1F's `hw/e1f/box_e1f.sh` line for line, but for five lines of the same kinds as E2W's, held by the same test.

## 8. A docstring changed

`host/library.py`, `lrn_clear`, said: *"an unmade update's QUANTISE_INPUT is latched at its finish, between calls, and this is how the host reads it."* That stays true at order 0. With the whitening, an update at order 1 or more may also latch WHITEN_LAW at its finish.

It now says, as proposed and ruled (the coordinator's message, received between 06:53:21 and 06:54:01, EH6):

> an unmade update's QUANTISE_INPUT, or at order 1 or more its WHITEN_LAW (round 10), is latched at its finish, between calls, and this is how the host reads it.

The docstring alone changed. The code needs no change: `lrn_clear` reads any code by name.

## 9. The tests

`tests/test_ew_host.py`, against `host.fake.Registers`. Each value is written out by hand:
- the definition's rows as the host uses them;
- `lrn_open` without an order, its reads as before;
- `lrn_open` with an order, at caps 0, 1 and 2, the cap read third and held to the case's; a cap outside the bound, and an `order_max` that is not one, refused;
- `lrn_set_order`'s operations at 0, 1 and 2, and its refusals before any operation (nine forms);
- a code latched before the call; the fabric's LEARN_ORDER and CORE_STOPPED read back and cleared;
- `lrn_registers` with and without the order;
- both drivers alike;
- `run_case`'s script with "order", and five malformed forms refused.

`host.fake`'s `LEARNER_BUILD` gains `lrn_cap_order` at 2, the definition's order_max, so a fake learner build answers the cap. No earlier test reads it.

## 10. Limits

1. **Nothing here is held against a kernel.** The fake card models no refusal, and answers what it holds. The stand-in day, the model behind the box's path, holds the calls against the model next, and has run on LRN-W's learner since its merge (05d4293). The card's day holds them against the fabric, and waits for RTL-W's kernel.
   *Restated by the lead at round 10's close:* **the card's days have run,** on v1.1's card day of 2026-12-15, on `img-v11a`, RTL-W's kernel in the s16x1 link of d12f8e5 at 100 MHz ([CARD-v11.md](../studies/CARD-v11.md)). D9 was E1W's two forms, 3 and 8 runs IDENTICAL, the set solved from the card's score words the model's at all 64 taps, `== E1W CARD VERDICT short: PASS` and `full: PASS`. D10 was E2W's two forms, 4 and 7 runs IDENTICAL, the probe solving `named-short.blob`, `named-full.blob` and `named0-full.blob` at all 64 taps, `== E2W VERDICT short: PASS` and `full: PASS`. Each judge printed its output on the software part byte for byte. That is bit identity on one card, in s16x1, at 100 MHz. The sensitivity it repeats is the full runs' software result (EH9).
2. **The fabric's answers to a write of `lrn_order`** (LEARN_ORDER latched in `lrn_refusal`, and the order kept) are the definition's text, as read. RTL-W's design states them for the RTL.
3. **A case that writes ("order", p) without `--order-max`** is held to the definition's bound alone, not to the build's. The fabric then refuses an order above its cap, and the outcome reads LEARN_ORDER by name. Every case of EW's names its order.
4. **A case without `order_max` does not read `lrn_order` or `lrn_cap_order`** (EH4, ruled). On v1.1's image, such a case shows the order only through its records. That is every case of rounds 5 to 9, and each record made again from one. Those records are judged word for word against the model at order 0, so a learner whitening at another order would show there as a difference, but no register says which order it ran at. E1W's and E2W's cases pass `order_max`, so their card day reads both rows.

## 11. Register

"EW's host tests" is `python -m pytest -q -p no:cacheprovider tests/test_ew_host.py`.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| EH1 | The rows: `lrn_order` 0xD58 rw one word, `lrn_cap_order` 0xD5C ro one word, LEARN_ORDER 61, WHITEN_LAW 62, order_max 2, law_frac_bits 24 | READ | `spec/undertone.toml` at 4c21eeb, through `spec/constants.py`; held by `test_ew_the_definitions_rows_are_the_ones_the_host_writes_and_reads` | a change to the definition |
| EH2 | Section 2's and 3's operations, refusals and reads are as stated | MEASURED | EW's host tests, 2026-12-10 06:48:50 to 06:49:14, among 230 passed with round 5's and round 7's library and run_case tests | a rerun |
| EH3 | No earlier host test changes and each passes: round 5's and round 7's library tests; the host's suites but the C++ build's (`tests/test_hostp_cxx.py`, not run); and the run_case and stand-in suites of LRN-C, E2C, E3C and S24C | MEASURED | 21 files, 256 passed in 101.59 s, 2026-12-10 06:49:26 to 06:51:11; and the 6 files of EH2 | a rerun |
| EH4 | The order's rows are read only for a case that names its order | DECISION | the lead's ruling, the coordinator's message received between 06:53:21 and 06:54:01 | a later ruling of the lead's |
| EH5 | `host/slot_parse.cpp` needs no change: the core's records are unchanged | BELIEVED | the definition's diff at 4c21eeb adds no record field | RTL-W's design |
| EH6 | `lrn_clear`'s docstring names WHITEN_LAW beside QUANTISE_INPUT; the docstring alone changed | DECISION | the lead's ruling, the same message | a later ruling of the lead's |
| EH7 | EW's run loop and its order cards are importable without binding EW's experiment, their plan, stream, script and expectations taken as arguments, for E3W's card side | DECISION | the coordinator's word, received between 07:09:58 and 07:13:21 | a later word of the lead's |
| EH8 | Importing `hw.ew.order` in a fresh interpreter loads no module of `tests/` and no experiment's card module; importing `hw.ew.ew` loads twelve, `test_ew_e1w`, `test_ew_e2w` and `hw.e2k.e2k` among them | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_ew_card.py`, 13 passed, 2026-12-10 07:13:21 to 07:13:30 | a module of `hw/ew/order.py`'s imports that binds an experiment |
| EH9 | *The lead's, round 10's close.* On 2026-12-15 on `img-v11a` (d12f8e5, s16x1, DATA_CLK 100 MHz): D9, E1W short and full, 09:19:53 to 09:23:26, 3 and 8 runs IDENTICAL, the set solved from the card's score words the model's named set at all 64 taps, s-moved SEEN at record 139,264, PASS both; D10, E2W short and full, 09:26:34 to 09:30:23, 4 and 7 runs IDENTICAL, the probe's sets the model's at all 64 taps, s-changed SEEN at record 100,016, PASS both; each judge's output on the software part byte for byte | READ | [CARD-v11.md](../studies/CARD-v11.md), D9, D10, RV11 and RV14; the records [r10-records/e1w/](../studies/r10-records/e1w/) and [r10-records/e2w/](../studies/r10-records/e2w/) | a record of that day with another line |
