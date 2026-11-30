# The learner that forgets, in the model: the reset of `model/learner.py`

Written by parcel LRN-D in round 7, 2026-11-30, from its design as the lead ruled it (the round's ledger: LRN-D's entries of 09:42 and 09:44, and the lead's entry headed "09:54", which was written at 09:45; none is in the tree). Labels are those of [the design D0](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure on this page is in the register at the end.

## What this is, and what it is not

Round 5's learner of phase B ([lrn-b.md](lrn-b.md)) never forgets: its sums hold every window taken since it was made (its limit 5). Stage E2 in software ([e2l.md](e2l.md)) used two learners that do forget, `learn.adaptive.Window` and `Resetting`. Round 7's plan (`docs/plans/R7-drift-in-the-fabric.md`, track A), approved by Logan on 2026-11-30, puts **E2's reset model alone** into the fabric: a host operation that resets the learner's sums at an index it names. **This page is that reset, written in the model first,** because the model is the authority: parcel RTL-E builds it in RTL and is held to it word for word.

**What a pass here is evidence of:**
- that the learner with resets is `Resetting`'s rule: at every update its counts and sums equal `Resetting.learner()`'s and its set equals `learn.handover.candidate_blob` of `Resetting`'s weights, in E2's own stream and on other layouts, under both profiles;
- that it does what this page says on the cases worked by hand;
- and that the restated truth isolation holds with resets in the script.

**It is not evidence about sensitivity,** which has its own authority, and the fabric's E2 is parcel E2F's run in software. **Nothing here is in the fabric yet.**

**What it is not:** not E2's adaptive model, `Window`, which the plan's question 1 left out; not a forgetting factor; not a withdrawal of a named reset; and not a counter of resets (the lead's ruling: one register for the reset, by Logan's word on the plan's question 2).

## Where it sits

| file | what |
|---|---|
| `model/learner.py` | `Learner.reset`, `reset_at`, `resets`, `reset_status()`; the clear and its moment |
| `model/run.py` | `learning`'s script takes ("reset", r) beside the other three operations |
| `vectors/lrn-d/cases.json` | two cases worked by hand (S5) |
| `tests/test_lrn_d_*.py` | the tests below; `learn/` is imported by the tests alone, to hold the equality |

## The reset

**Named** by `reset(r)`, a host operation, as `update` is. **Refused, in this order:**

| name | when | why |
|---|---|---|
| RESET_PENDING (new) | a reset is named and not made, whatever r | one reset at a time, as one commit at a time: the fabric holds one register for it, and a second write must not move or lose a reset already taken |
| SWAP_INDEX | r not an int (a bool is refused), r below the next index, or r above the index field's most | the index has passed, or there is no frame r to take. It is the update's own name for the same fault |

**Not refused:**
- while an update is named, or made and not finished: **taken** (the plan's reading). The update's set and its snapshot are untouched;
- under any running shape, since it touches no set; and while a commit is scheduled, since it touches no shadow;
- an update named for an index after it, or named while it is pending: **nothing is refused.**

**Made in the step that takes frame r:** when the core's next index becomes r + 1, before any window judged there. Then both sums, every tap and channel, and both counts are 0.

**Nothing else changes:**
- not the core: its active set, shadow, scheduled commit and epoch;
- not an update's set or its snapshot of the sums;
- not the log, nor the six counters of skips, updates and early commits;
- not the windows still to be judged.

**At one next index n, in this order:**
1. a reset at the index n - 1 is made;
2. the windows judged at n;
3. an update named at n is made;
4. an update finishing at n is finished.

Host operations named while the next index is n come after all four, in the script's order. **A reset named at the next index itself is not made at once:** it waits for frame r. **A reset named at the stream's length, after its last frame, is never made,** since there is no frame r.

**By indexes alone.** Let R be the largest index below u at which a reset was taken, or -1 if there is none. An update at u then takes the windows taken at next indexes n with R < n <= u. A window judged at n is judged FULL against the counts of the windows taken since the last reset made before n. START and BUSY read the truth's indexes, so a reset leaves them as they were; FULL reads the counts, so **a reset lifts FULL**.

**Read:**
- `reset_at` is r while a reset is named and not made, else None. It is what the definition's `lrn_reset_at` reads, as r or 0.
- `reset_status()` is `{"reset_named": 0 or 1}`, the definition's bit of `lrn_status`: a reset is named and not made.
- `resets` lists every reset made, each `{"r", "named", "made", "counts", "sums"}`: the next index when it was named, r + 1, and what it cleared.
- **`counters()` and `status()` say nothing new.** Their eight counts and four bits keep their keys and meanings, so every earlier test and bench of them holds unchanged; a reset changes only the two counts. LRN-B's tests compare their whole dicts, and LRN-C's host builds its end state from their names.

### Why the step that takes frame r

The plan's reading put the clear "at the first moment the core's next index is the named index and every window judged there has been judged", after an update made there. Taken literally, it fails one case: an update named at r **when the next index is already r, after the reset was named**, would be made at once from sums already cleared. "An update at the same index first takes the sums" would then hold for one order of naming and not the other.

So the moment is the latest point that reading allows: just before the first window that must go into the new sums. An update at r then takes the sums first, **whichever of the two was named first** (D1). The two readings differ in three ways, and in nothing else:
- that order of naming;
- what the two counts, `reset_at` and `reset_status()` read while the next index is r;
- a reset named at the stream's length, which the literal reading would make at once.

The vector's control "the literal moment" shows the first.

## At the same index as an update: E2's seam

**In E2's layout the reset falls on an update's index** (plan, "What the evidence says"). The layout: 64 taps; block t is frames 16,384 t to 16,384 (t + 1) - 1; a record every 128 frames at 16,384 t + 64 + 128 i. A record j's label 0 is judged at j and its label 1 at j + 64. So block t's 256 windows are judged from 16,384 t + 64 to 16,384 (t + 1), the seam. The window judged at the seam is the block's last label 1, and the seam is the update's u.

**At the seam before block 4, 65,536** (S1):
- the window judged there is taken, and the update at 65,536 takes counts (512, 512): blocks 0 to 3, which are `Resetting`'s after block 3;
- the reset is made at 65,537 and clears them;
- the next window, label 0 of record 65,600 (frames 65,536 to 65,599), is judged at 65,600 into new sums;
- the update at 81,920 takes counts (128, 128), block 4 alone, `Resetting`'s after block 4.

The same holds at 196,608, before block 12, where the reset clears (1,024, 1,024).

**Nothing is skipped in E2's layout, and it sits on every boundary** (S2). The first record is at 64 = T, and START is j < T. Records are 128 = 2T apart, across every seam too, and label 0's BUSY is j - p < 2T. Each block's first label 0 starts at its first frame and its last label 1 ends at its last frame: `labelled_windows`' bounds. So START or BUSY one frame off differs from `Resetting` at frame 0 or at every record, as the controls show.

**The reset's index can be anything from the seam to the seam + 63** with the same run (S3), since it is made by the seam + 64, before the window judged there:
- **at the seam - 1**, block 3's last label 1 goes into the new sums and the update at 65,536 takes counts (0, 1): no set;
- **at the seam + 64**, the update at 81,920 takes counts (127, 128).

That is the reset's own window of indexes, for parcels E2F and E2C (plan, L16).

**Worked by hand, E2's layout scaled to T = 2** (the vector's case 1; s16x1):
- **The layout:** a trial every 4 frames, its pulse at frame 2 of the 4; blocks of 8 frames. Frames 0 to 15 are 3, -1, 7, 5, 2, 4, 9, 6, -2, 1, 8, 3, 0, -4, 5, 7. Records at 2, 6, 10, 14.
- **Updates at 8 and 16, and a reset at 8,** named at 8 while the update at 8 runs, which finishes at 11.
- **update(8):** S0 = (5, 3), S1 = (16, 11), n = (2, 2), D = (22, 16), peak 22: the set (131071, 95324).
- **The reset is made at 9.**
- **update(16):** S0 = (-2, -3), S1 = (13, 10), n = (2, 2), D = (30, 26): the set (131071, 113595).

`Resetting` over block 0 alone gives 11/2 and 4, so (131071, 95324); over block 1 alone 15/2 and 13/2, so (131071, 113595). Never reset, both blocks give (131071, 105865).

**While an update runs:** a reset named then is taken, and the update's set is the one it made at u. **An update after a reset with no window between makes no set** (QUANTISE_INPUT, unmade), and the shadow is left as it was: a commit after it swaps in whatever the shadow holds. In the vector's case 2 that is the start set, which the earlier swap left there. This is a sharp edge for the host's scripts, not a refusal.

## The definition

**The model needs no register:** the reset is a method and a script operation. It needs two names of the definition: the refusal RESET_PENDING, and the bit `reset_named` that `reset_status()` reports. The bit, and the register `lrn_reset_at` that `reset_at` stands for, are checked when `model/learner.py` is imported, as the learner's other names are; the refusal's name is checked by `model.refusal` when it is raised, as every refusal's is.

The lead's change for the fabric and the host (ruled 2026-11-30, D2; committed by the lead as `8491d38` on the branch `lead/r7-spec` and merged into this parcel's), in the learner block's free words:
- `lrn_reset_at = [0xD50, "rw", 2]`: the lower word is kept, and the write of the upper word names `reset(r)`. It reads r while a reset is named and not made, else 0.
- the refusal `RESET_PENDING`, code 56;
- the bit `reset_named = 6` of `lrn_status`.

## How the fabric will be held to this

For RTL-E, the expected words are `model.run.learning`'s for the bench's own script. In addition to [lrn-b.md](lrn-b.md)'s four items (every score record, each refusal register, the counts, counters and bits at the end, the update time):

1. **Every window judged at a next index of r or less** is in the sums and counts an update at r takes. **Every window judged at r + 1 or later** is added to cleared sums, and judged FULL against cleared counts.
2. **An update at r takes the sums and counts before the clear,** whichever was named first. Its copy pass must read each tap before that tap is cleared.
   - The fabric may make that update a frame late, at the edge where the next index is r + 1 (`docs/rtl/learn.md`, section 2.3), when the windows judged at r + 1 begin their adds.
   - So the clear of a tap, the copy's read of it and a new window's add to it can meet in one clock, at any rate up to a frame a clock.
   - In general layouts a window can be judged at r + 1 (label 0 of a record at r + 1, label 1 of one at r + 1 - T). In E2's, the first is 64 frames later.
3. **The clear waits,** as the update does, until no record at r or below can still come (learn.md, section 2.5): a late label-0 window judged at r belongs to the old sums.
4. **A reset written while an update is unfinished is taken.** The copy and the update's later passes are untouched by it.
5. **Its refusals come in the model's order.** The fabric's own (CORE_STOPPED first, as an update's) are RTL-E's to name.
6. **At the end of every run,** `lrn_reset_at` is `reset_at` (or 0) and the bit `reset_named` is `reset_status()`'s. What cleared and when shows only in the sets that follow and in the two counts.
7. **The clear's size:** 12,288 bits of sums under s16x1 and 43,008 under s24x3 at 128 taps, and the two counts (S4). How many clocks it takes is RTL-E's design, inside item 2.

## The tests, and the controls with what each printed

Five files, 125 tests, under both profiles wherever a profile is named (M1).

| file | what it holds |
|---|---|
| `test_lrn_d_support.py` | the rule with resets written a second time, without the model, held to every figure of the vector; the driver |
| `test_lrn_d_vector.py` | each case word for word: judgements, every update's counts, sums, D, peak and set, every reset made with what it cleared, the outcomes, the counters, the status, `reset_at`, `reset_status()`, every score record; and the brief's controls on the vector |
| `test_lrn_d_resetting.py` | the equality with `Resetting` at every update, on four layouts and both naming orders; E2's own stream, its windows block by block, its seams, its resets, its updates and every score record; the reset anywhere in its window; the controls on E2's layout cut to 16 trials a block |
| `test_lrn_d_counts.py` | every refusal and its order, each condition removed alone; taken while an update is named and runs, under every other shape, while a commit is scheduled; the moment to the frame; the order at r + 1; the reset at the next index itself and at the stream's length; `learning`'s operation; the clear's two halves; FULL lifted; nothing else touched; the reads; the import's check of the bit and the register |
| `test_lrn_d_isolation.py` | the gate truth-isolation, restated, with resets (`test_gate_truth_isolation__*`), and its controls (`test_control_truth_isolation__*`) |

**The controls, each with what the same check printed** (M2). Each is a subclass or a patched copy made inside the test; none is a change to the shipped code.

| control | the broken thing | what the check showed |
|---|---|---|
| a reset that leaves a count | label 1's count left | the vector's case 1: update 16 counts (2, 4), set (131071, 123361), not (131071, 113595). E2's cut layout: block 4 counts (16, 80), `Resetting`'s (16, 16) |
| made a frame early | the clear before the windows judged at r | case 1: update 8 counts (0, 1) and no set, where `Resetting` makes (131071, 95324); update 16 counts (2, 3), set (131071, 107478). Cut layout: block 3 counts (0, 1), `Resetting`'s (64, 64). Counts test: the reset at 14 clears (1, 0) where it clears (1, 1) |
| made a frame late | the clear after the windows judged at r + 1 | case 2, the reset at 6 the last of its window: update 9 counts (0, 1), no set, one window FULL; update 16 counts (1, 1) and set (131071, 131071), (-26214, -131071), (-104857, -52428), where the learner's makes none. Cut layout, the reset at the seam + 63: block 4 counts (15, 16). Counts test: made at 16 |
| cleared before the update at the same index | the clear at r, after its windows and before an update at r | case 1: update 8 counts (0, 0) and no set; update 16 the learner's own. Cut layout: blocks 3 and 11 counts (0, 0) |
| a window judged at r into the new sums | the windows of r held back and added after the clear | case 1: update 8 counts (2, 1), set (131071, 101944); update 16 counts (2, 3), set (131071, 107478). Cut layout: block 3 counts (64, 63) |
| never reset | the clear clears nothing | case 1: update 16 counts (4, 4), set (131071, 105865), `Resetting` over both blocks. Case 2: update 9 counts (1, 1), set (-14563, -72817), (29127, 131071), (43690, -29127), and six windows FULL. Cut layout: block 4 counts (80, 80), `Resetting`'s (16, 16) |
| refused while an update runs | UPDATE_UNFINISHED for a reset | case 1: both resets named at 8 refused UPDATE_UNFINISHED; update 16 the never-reset one, (4, 4), (131071, 105865). Cut layout: block 4 counts (80, 80) |
| the plan's literal moment | a reset named at the next index itself made at once | case 2: the update named at 9 after the reset at 9 takes counts (0, 0) and makes no set, where the learner's takes (1, 1) |
| START one frame late; label 0's BUSY one frame late | `j <= T`; `j - p <= 2T` | cut layout, block 0: counts (15, 16), and (1, 16), `Resetting`'s (16, 16) |
| each part of SWAP_INDEX removed alone | a bool; an index below the next one; one past the field's most | each taken, `reset_at` True, 4 and 2^64 |
| the order at r + 1 | the windows at r + 1 judged before the clear | the reset clears (2, 1) and the update at r + 1 takes (0, 0), where they are (1, 1) and (1, 0) |
| the clear's halves, each alone | the counts kept; the sums kept | the update after takes counts (2, 2) with the sums of the windows since the reset; counts (1, 1) with every sum |
| FULL with a count left | label 0's count left at count width 2 | one window FULL and counts (3, 1), where none is FULL and the counts are (1, 1) |
| the reset touching the core or the update | the shadow written with the active set; the update's snapshot emptied | the state differs, and the records first differ at the commit's index, 26; the state differs |
| `learning` without the operation | "reset" left out of `OPERATIONS` | the script refused RECORD_FIELD |
| isolation, truth reaching a score | LRN-B's learner that changes the frame at a truth index, with resets in the script | the real run differs from the frozen model's first at 201 |
| isolation, a reset that reaches the core | it commits the shadow when made; it writes the active set into the shadow | first differences at 801 and at 864 |
| isolation, a reset whose moment the truth decides | made at the first window judged after its index | under no record at all the later reset is refused RESET_PENDING, where it is taken under the real truth |
| RESET_PENDING removed alone | a second reset replaces the one named | the second taken and `reset_at` 12, where it is refused and `reset_at` stays 10 |
| the order of the two refusals | SWAP_INDEX checked first | a pending reset and a past index: SWAP_INDEX, where the learner names RESET_PENDING |
| the bit `reset_named` | never up; up again once a reset is made | up at no next index; up from 3 to the end, where the learner's is up from 3 to 12 |
| the bit for a reset named at next index 0 | down while the next index is 0; down for a reset named at 0 | up at 1 to 5, and at none, where the learner's is up at 0 to 5 |

**One-place faults beyond the controls** (M3). A script of the parcel's, `mutate.py`, which is in its scratch folder for the round and **not in the tree**, made each of 30 faults alone in a copy of the tree and ran these files against it. Every one fails at least one test:
- the moment moved either way, and the clear after the windows at r + 1;
- what `resets` records: not recorded, `made` as r, the counts taken after the clear, `named` as r;
- the reset kept after it is made, and each label's half of the clear;
- each part and boundary of SWAP_INDEX, and `reset_at` off by one or 0;
- the reset clearing a skip counter or the log, dropping an update, refused while an update is unfinished, or made at once;
- `learning` without the operation or calling another;
- RESET_PENDING unchecked and its order, and the bit never up, up after the reset is made, down while the next index is 0, or down for a reset named at 0.

**The first pass left one fault caught only by a control's side effect:** a reset that also zeroes `lrn_skip_full`. The test that the reset touches nothing then held counters that were all 0 when it was made. That test now has a START, a BUSY, an unmade update and an early commit before the reset, and the FULL test a reset after two FULL windows. The fault now fails the FULL test directly.

**Then the round's verifier, VLRND, found one shape that passed every test** of the first commit: the bit `reset_named` down while the next index is 0, for a reset named there. No test read the bit before the first frame. A test of its own now names a reset at next index 0 and reads the bit at once, and the fault, made again by the script, fails it. It is one of the thirty faults above; the other added with it, the bit down for any reset named at 0, already failed a test of the first commit. A fault of a shape not tried here is not shown to be seen.

## Limits

Each is stated by the behaviour it concedes. A fault inside one of these passes every test here.

1. **The model has frames and no clocks.** Whether a fabric meets the moment at its rate, and the order of the clear, the copy's read and a new window's add in one clock (the fabric's item 2), is RTL-E's benches'.
2. **The equality with `Resetting` holds only where both see the same windows:** no window crossing a block's seam, and no record skipped by the learner.
   - `Resetting` sees a block alone. The learner judges BUSY against the record before it across a seam, and takes a window that crosses one.
   - Off E2's boundaries the two are different learners, and nothing is claimed.
   - A reset in the middle of a block has no `Resetting` form. It is held by the vector and the counts tests alone.
3. **The set's equality is by construction for quantise and pack** ([lrn-b.md](lrn-b.md), limit 1). The sums and counts are held against `MeanDifference`'s own numpy sums, which is not by construction.
4. **No register counts resets** (the lead's ruling, D2). A reset made twice with no window between, or made when the counts were already 0, shows in no register: only in the sets that follow and the two counts. A fabric that makes an extra clear in a stretch with no window taken passes every register check.
5. **One reset at a time, and a named reset cannot be withdrawn:** only a new learner drops it, in the fabric a kernel reset.
6. **The host cannot place a reset at an index** (plan, L16). Each reset's window of indexes with the same run is E2F's and E2C's to work out. In E2's layout it is the seam to the seam + 63 (S3), held on the cut layout only at its two ends.
7. **The learner's counts, `reset_at`, `resets` and `reset_status()` depend on the truth,** by design ([lrn-b.md](lrn-b.md), limit 4). The restated gate holds the resets' outcomes the same under every truth, not those reads.
8. **What the tests hold at chosen sizes they hold at those sizes:** 2, 4, 16, 40 and 64 taps; update times of 0, 2, 3, 5, 64 and 256; count widths of 1, 2 and 32; periods of 1, 2, 3, 4 and 8. A fault that depends on a value between them is not seen.
9. **The reset's moment is held against shifts of one frame either way, and against the clear placed after the windows at r + 1 or before an update at r.** A fault that moves the moment only for some index, or only when a particular other operation is named, is seen only where the tests' scripts make it act.

## Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| D1 | The reset at r is made in the step that takes frame r, before the windows judged at r + 1; RESET_PENDING is new, code 56, then SWAP_INDEX; `counters()` and `status()` unchanged | DECISION | the lead's ruling of LRN-D's design, the round's ledger, the entry headed "09:54" (written at 09:45), not in the tree | the lead or the owner ruling otherwise |
| D2 | One register for the reset, `lrn_reset_at` at 0xD50, 2 words; the bit `reset_named` = 6 of `lrn_status`; no counter of resets | DECISION | the same ruling, item 4, on Logan's word on the plan's question 2 | the same |
| S1 | In E2's layout block t's 256 windows are judged at next indexes 16,384 t + 64 to 16,384 (t + 1), the last at the seam; the update at 65,536 takes counts (512, 512), the reset at 65,536 is made at 65,537 and clears them, the next window is judged at 65,600, and the reset at 196,608 clears (1,024, 1,024) | COMPUTED | the layout's arithmetic above; held by `tests/test_lrn_d_resetting.py`, the tests of E2's stream | that test |
| S2 | E2's layout takes every window: none skipped START, BUSY or FULL, and START one frame late or label 0's BUSY one frame late each differs from `Resetting` from block 0 | COMPUTED | the first record at T = 64, records 2T apart; held by the same file's window test and its two controls | that test |
| S3 | A reset anywhere from the seam to the seam + 63 gives the same run; at the seam - 1 the update at the seam takes counts (0, 1), and at the seam + 64 the next update takes (127, 128) in the full layout | COMPUTED | the next window after a seam is judged at the seam + 64; held at both ends of the window, the seam and the seam + 63, named at the seam and 64 frames before it, on the cut layout of 16 trials a block, where the controls give (0, 1) and (15, 16) | `tests/test_lrn_d_resetting.py`, the short layout's tests |
| S4 | The clear touches 12,288 bits of sums under s16x1 and 43,008 under s24x3 at 128 taps | READ | the plan, T1 and L10; `docs/rtl/learn.md`, the sums' widths | those files |
| S5 | The vector's figures were worked by hand, and again by a script of the parcel's that imports nothing of the tree, `make_vector.py`, in its scratch folder for the round and **not in the tree**, which also gave the score records; the tree's own check is `test_lrn_d_support.py`, which works every figure a third way | READ | the round's ledger, LRN-D's entries of 09:42 (case 1) and 10:00 (case 2), not in the tree; `python -m pytest -q -p no:cacheprovider tests/test_lrn_d_support.py` for the third way | a figure of the vector that differs from what `test_lrn_d_support.py` works out |
| M1 | The five files are 125 tests and all pass, in 53.46 s; E2's stream, run once a profile and shared by its tests, is 20.69 s of it, the four slowest calls: 8.65, 4.74, 4.62 and 2.68 s. The first commit's 123 took 75.80 s at 10:36 and 122 of them 45.93 s at 10:34 | MEASURED | `python -m pytest -q -p no:cacheprovider -s --durations=4 tests/test_lrn_d_*.py`, 2026-11-30 11:06:36 to 11:07:31, and the same at 10:34 and 10:36 with `--durations=6`, each after `timesheet.py check desktop --short` said FREE, beside other work on the desktop: "125 passed in 53.46s", "123 passed in 75.80s (0:01:15)", "122 passed in 45.93s", and the durations each printed | a rerun; the times move with the desktop's load |
| M2 | The controls' outputs in the table above, each as printed | MEASURED | the run of 11:06, the 71 lines that hold "CONTROL" | a rerun |
| M3 | The 30 faults listed above, each made alone in a copy of the tree, each fail at least one of these tests; the one caught first only by a control's side effect fails the FULL test since it was strengthened; VLRND's, the bit down while the next index is 0, passed the first commit's 123 tests and fails the test added for it | MEASURED | `mutate.py`, in the parcel's scratch folder for the round, **not in the tree**, run 2026-11-30 at 10:05, 10:06, 10:09, 10:32 and 11:05; the first two with the four tests that need RESET_PENDING left out, before the definition's change was merged; at 11:05 the two faults of the bit at next index 0 against the first commit's tests ("SURVIVED ... 123 passed" for the first, the second caught) and against the new ("CAUGHT", both). Each fault is a one-place edit a reader can make by hand and run these files against | a fault of a shape not tried that passes: each limit above names one |
