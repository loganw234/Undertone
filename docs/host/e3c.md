# Stage E3 on the card: the host's side

Parcel E3C, round 8, 2026-12-02. It covers everything round 8's card day for stage E3 needs except the card itself and the fabric's replay, which are the lead's and parcel RTL-R's: the cut of each station's held-out stretch into pieces, the model's expectations made on the desktop before the card runs, what the box keeps of each run, the judge, the box's script, and the host library's check of a replay's recordings. Its design was ruled by the lead on 2026-12-02 at 08:17 with every ask as recommended (the round's ledger, not committed). The code is `hw/e3c/` and additions to `host/library.py`; the tests in the gate's first size are `tests/test_e3c_*.py`. Labels are D0's: MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure here is in the register at the end.

**What it is for.** Stage E3 on the card (`docs/plans/R8-recorded-noise-in-the-fabric.md`, track C). Each station's recorded held-out noise is replayed from HBM by the fabric, `e0` is injected by the fabric's injector, and the core scores it under the two sets E3's software run named: the learner of the last 32 training blocks and E0's matched filter, both loaded by the host (the plan's question 1). Every record of every run is held to the model's, and E3's own judge then reads the card's reads.

**What a pass rests on.** Two authorities, never mixed (D0, section 2):
- **Bit identity rests on the model.** Every record of every run is the model's record of that run, by its block's SHA-256 and the run's; every record the judge reads, and the first 64 of each run, field for field.
- **The counts rest on stage E3's committed record** ([E3-software.md](../studies/E3-software.md)) and on `stats/` inside E3's judge. Each card part must equal E3's committed part key for key, and E3's judge must print its committed output byte for byte.

**It adds no new fact about sensitivity.** The card's counts equal E3's in software exactly when every read is the model's. E3's readings (MPP REACHES, CDM REACHES, HDH SHORT, SRN REACHES) are E3's software result, read back.

**What has been run.** Everything here is in the first size, on the desktop: on the model, over the fake backend, and through `run_piece` and run_case's replay with the stand-in, at a tiny plan of E3's (section 9). Beside it, once each: E3's short form through every step, outside the gate (E29, PASS); the expectations' two paths timed on one real block (E16); and 50 one-place faults, each caught (E30). **Nothing of E3C has run on the box or on the card.** The expectations' full run and the card day are the lead's.

*Restated by the lead at round 8's close (2026-12-03):* **all of it has run now.**
- **The expectations,** both forms, by the lead on an export of `f209bd0` on 2026-12-02, 14:12:22 to 14:33:16: the cases, E3's twenty parts and four joins, and the short form, each exit 0, every station's premise EQUAL. The run printed the SHA-256 of every expectation file, E3C's among the day's 58, before the card ran (E32).
- **Over the simulated kernel:** this library's `replay` call was held against RTL-R's replay before the card day (section 6, restated there).
- **The card,** 2026-12-03, on the image `l-r8a`, a full link of `174246a` at DATA_CLK 100 MHz ([krnl.md](../rtl/krnl.md), K46), by `box_e3.sh` through this library, each form judged by `e3c.py compare` on the desktop before the next (the round's ledger, `lead.md`, 08:16 and 08:30; [CARD-r8.md](../studies/CARD-r8.md); E33):
  - **the short form:** its three runs IDENTICAL; the control s-swapped SEEN at record 1, in the score, as predicted; `== E3 CARD VERDICT short: PASS`;
  - **the full form:** its 32 runs, each IDENTICAL by keep; each station's premise EQUAL; every kept record the model's; each replay read back as `blocks.json`'s; each station's card part EQUAL to E3's committed part, key for key; E3's own judge on the four card parts printing `docs/studies/e3/run/judge-output.txt` byte for byte; `== E3 CARD VERDICT full: PASS`.
- Each replay's `rpl_late` read 0 and its guard intact, in all 35 replay runs (E33).
- It is bit identity, on one card in `s16x1`, at 100 MHz. E3's readings are E3's software result read back, as limit 12 says. The first size is still the model's card (limit 9): the card day is no test of the gate's.

## 1. Where things are

| what | where |
|---|---|
| the cut of a station's held-out stretch into pieces of whole blocks, and the reading of a run's kept records | `hw/e3c/cut.py` (desktop) |
| the cases, the expectations, the judge | `hw/e3c/e3c.py` (desktop) |
| what the box keeps of a run, and whether the day goes on | `hw/e3c/keep.py` (box) |
| E3C's own refusal names | `hw/e3c/errors.py` |
| the first size's stand-in for the card, taught the replay | `hw/e3c/standin.py` (desktop) |
| the card day's script for the box | `hw/e3c/box_e3.sh` (box) |
| the library's second reader of a recording, a replay's checks, and the replay call | `host/library.py`: `check_recording`, `check_recordings`, `replay_bytes`, `replay_read_back`, `Library.replay`, `Library.replay_report`, and two lines of `start` and `reset` |
| a replay run from files | `host/run_case.py`: `--replay`, `--recordings`, `read_replay` |
| the tests | `tests/test_e3c_cut.py`, `test_e3c_replay.py`, `test_e3c_library.py`, `test_e3c_replay_call.py`, `test_e3c_run_case.py`, `test_e3c_keep.py`, `test_e3c_cases.py`, `test_e3c_expect.py`, `test_e3c_judge.py`, `test_e3c_box.py`, and the tiny day in `test_e3c_support.py` |

**Imported, not copied, and not changed:**
- `tests/test_e3s_experiment.py`, by `hw/e3c/e3c.py` on the desktop only: its plans, schedules and injection sets, `replayed`, `evaluate`, `judge_parts` and `not_as_stated`, and through it `tests/test_lrn_a_e1.py`'s `wired`, `records_from` and `stat_scores_at_reads`;
- `learn.trainer` and `learn.handover`;
- from `hw/e1c/cut.py`: `schedule_of` and `check_joined`; from `hw/e0c/pieces.py`: the record's layout, `compare_blocks` and `flags_seen`;
- `hw/e0c/run_piece.py`, on the box.

**Gate rows: none added.** The tests claim two existing rows of `tests/gates.toml`:

| row | its tests here | its controls here |
|---|---|---|
| `replay` | `test_gate_replay__e3c_pieces_of_whole_blocks_read_every_held_out_record_as_the_continuous_stream_does` | `test_control_replay__e3c_a_piece_replayed_a_block_late_or_its_blocks_exchanged_differs_at_its_first_read`, `test_control_replay__e3c_a_schedule_a_trial_late_differs_first_at_its_first_at_injection_read` |
| `statistics` | `test_gate_statistics__e3c_the_committed_counts_through_the_card_judge_reprint_e3s_output` | `test_control_statistics__e3c_a_count_changed_by_one_in_the_cards_tally_changes_the_judges_output`, `test_control_statistics__e3c_a_judge_that_prints_a_line_more_or_returns_1_fails` |

D0's gate `bit identity` is held by the stage `rtl-benches`, so no pytest test may claim it. E3C's tests of the card's side over the tiny day claim no gate, as E1C's and E2C's do not.

## 2. The cut

**A station's stream as E3 states it** (`full_plan` in `tests/test_e3s_experiment.py`): 128 training blocks then 400 held-out blocks, each one recording of 65,536 frames, replayed in order. A = 8,388,608, the first held-out frame; the stream ends at 34,603,008 (E1). Held out, trials of 256 frames carry `e0` at frame 192, and every figure is read from a record at A + 63 + 64 g.

**Four pieces of 100 held-out blocks** (E2):
- piece q holds held-out blocks 100 q to 100 q + 99, and starts at A + 6,553,600 q: 8,388,608, 14,942,208, 21,495,808 and 28,049,408;
- each is 6,553,600 frames, one run on the card;
- its replay is its 100 recordings' payloads in order: frame i of the run is payload frame i;
- its schedule is the station's held-out truth records whose pulses lie in it, each index less its first frame: 25,600 records at local 192 + 256 t + 65,536 b (E3).

**Why every read equals the continuous stream's.** A read's window is local 64 q to 64 q + 63, whole inside one block, since E3's layout has no window that crosses a block's edge, and a block's last pulse ends on its last frame (E4). In its piece the core's delay line holds the piece's own samples from local 63 on; the injector carries nothing across a block's edge; and the set loaded at epoch 1 is the set the continuous stream committed at A, at epoch 1. Records 0 to 62 of a piece differ, the delay line holding zeros there. None of them is read, and each is still held to the model's run of the piece by its block's SHA-256.

**Refused by name** (`hw/e3c/errors.py`):
- PIECE_CUT: a bound that is not a held-out block's first frame (a grid of 65,536, coarser than E1C's 64; *restated by the lead at round 8's merge, 2026-12-02,* where it said "tighter", VE3C's point 6); a first piece not at A; bounds that do not rise, or that pass the stream's end; a pulse a bound splits;
- PIECE_LENGTH: a piece of more frames than one segment of HBM holds beside its replay: 7,894,923 frames under s16x1 and 6,547,009 under s24x3 (E9). So a piece of 100 blocks fits under s16x1 and is refused under s24x3, where 99 blocks would fit (E11);
- PIECE_SET: schedules that do not join back into the station's own; a cases folder whose pieces are not the stated cut.

**The test of the plan's W4**, the gate `replay`, under both profiles: small recordings made in the test with distinct samples, blocks of 512 frames, 2 training and 8 held-out blocks in four pieces of two. The continuous stream is E3's own wiring with the hand-over at A; each piece is a fresh core holding the new set at epoch 1 over its own blocks' replay. Every read and every record from local 63 on is the continuous stream's, some record of 0 to 62 is not, and the reads are all different scores. Its controls: a piece replayed a block late, or with its two blocks exchanged, differs at its first read, local 63; a piece whose schedule is a trial late differs first at its first at-injection read, local 255, and not at the three signal-free reads before it.

*Restated by the lead at round 8's close (2026-12-03), a limit of the verifier VE3C's pass (its point 5):* four assertions of the gate test were judged by reading to be tied to no fault: `some_differ > 0` (the "some record of 0 to 62 is not" above), the `at` assertion (every fourth read at an injection), and the two lengths, `len(mine) == x.frames` and `len(reads) == HELD * BF // 64`, which the equalities before them imply. None was tried against the controls, by the verifier or since, so whether a fault each would catch exists is not known (limit 18).

## 3. The model's expectations

**Made on the desktop before the card runs,** by `hw/e3c/e3c.py expect`, from E3's recordings (read only) and the cases. Each case's frames are made as the card makes them: the model's own `Replay` of its recordings in its replay list's order (E3's `replayed`), each held to its payload's SHA-256 (RECORDING_SET otherwise), and the model's injector with its schedule. Every run on one case is stepped on the same frames in one pass, its own core at its epoch: the named set at epoch 1, the matched filter at epoch 0.

**For each run,** `expect/<run>.json`: its record count; the SHA-256 of the model's canonical records whole and of each block of 65,536, one block a recording, 100 a piece; the OR of their flags; the SHA-256 of its reads and of its first 64 records, with the records themselves in `<run>.reads` and `<run>.head`; its replay's 100 payload SHA-256; the definition's hash.

**For each station:**
- `<S>-train.json` and `.bin`: the 128 training blocks replayed, injected and run through E3's blank core, as E3's `measure` runs them: the count of scores not 0, their flags, their records' hash, the training blocks' payload SHA-256, and the samples; and the named set trained again from those samples, which must be the case's `learned.blob` (LEARNED_SET otherwise);
- `<S>-p<q>.bin`: each piece's samples, as the model made them;
- `<S>.json` and `<S>-stat-*.bin`, from `join`: the statistics' reads under both sets (E1's `stat_scores_at_reads`, numpy's float filter, exact for these integers), and **the premise**: every model read is the statistics' read of the same samples (PIECE_READS otherwise), and E3's own `evaluate`, unchanged, on the model's pieces' learned reads, equals E3's committed part key for key.

**Split into processes** so that the lead can run them side by side: for each station `--part train`, `p0` to `p3`, then `join`; and `--short`. Twenty-five in all (E21).

**Time.** Measured on one real block of SRN's (E16), on a desktop that was also running the lead's first size and three parcels' tests, so a figure under that load and not a clean rate: 30.16 us a frame for the piece path (the replay, the injector and two cores, packed and hashed) and 13.17 us for the training path (the blank core). So a piece is about 3.3 minutes of one core, a station's training stretch about 1.8, a station about 15 to 17 with its join, and the 25 processes about 8 to 12 minutes from start to end with ten cores free (E28, an ESTIMATE from those rates).

**Disk** (E17): about 372 MB, none of it in the tree. The model's records are not kept; a difference past the kept records is named by making its block again through the model (`compare_blocks`).

## 4. What the box keeps

After each run, host.run_case leaves `records.bin` whole, 137,625,600 bytes for a piece (E5). The box script writes coreutils' `sha256sum` of it into `records.sha256`, then runs `hw/e3c/keep.py`, which:
- refuses a file that is not frames x 21 bytes (RUN_LENGTH);
- hashes it whole and a block of 65,536 records at a time with Python's hashlib, and ORs every record's flags byte;
- cuts `reads.bin` (the record at every local 63 + 64 q, each required to carry its place's index, RECORD_ORDER) and `head.bin` (records 0 to 63);
- holds all of that, coreutils' hash among it, the reads' and the head's SHA-256 and report.json's replay read back, to `expect/<run>.json`;
- writes `hashes.json` and prints one line: IDENTICAL, exit 0; NOT IDENTICAL and why, exit 1; UNREAD, exit 2.

Only exit 0 lets the script remove `records.bin` and `trace.json`, and only in the full form; the short form keeps every file, for the desktop's judging whole. **Any other exit stops the day** (the lead's ruling, Q2), every file of that run kept.

**Kept for the full form's 32 runs** (E6): 68,812,800 bytes of reads and 43,008 of heads, with JSON and logs, about 70 MB to copy back (E19).

**What is then shown of every record:** that its block of 65,536 records, and the run whole, have the model's SHA-256, by hashlib for every block and by hashlib and coreutils for the whole; and that its flags byte, ORed with every other, is the model's. **Of the read records and the first 64, more:** each one's four fields against the model's record, on the desktop, and each read's index at its place. **What is not shown:** any unread record's fields, on the desktop or ever after; a difference that keeps its block's SHA-256; and the box's own hashing of each block, which coreutils does not repeat.

## 5. The judge

`python hw/e3c/e3c.py compare <cases> <runs> --form short|full [--stations S ...] [--data <recordings>]`, on the desktop:

1. **Each run** (`check_run`): its report ends PASS with as many records as frames; its log's last line is run_case's PASS line; its records are the model's, by the box's hashes (hashlib whole and by blocks, and coreutils) or, where `records.bin` came back, by `compare_blocks`, which names the first differing record with `--data`; its kept reads and head equal the model's, field for field, the first difference named; its replay read back is `blocks.json`'s SHA-256 for every recording, its guard intact. It prints `== E3C RUN <name>: IDENTICAL, ...` or `NOT AS IT MUST BE:` and every reason.
2. **Each station's premise:** `expect/<S>.json` must say EQUAL.
3. **Each station's card part** (`card_part`): E3's own `evaluate`, unchanged, handed the card's learned reads; made only when the card's matched reads equal the statistics' baseline records at every read (index, epoch 0, flags 0, score), else `NOT MADE` with the first difference. A refusal inside `evaluate` of the card's reads (THRESHOLD_MIXED, say, for a read of another epoch), or of the cases themselves (PIECE_SET, INJECTION_SET), is `NOT MADE` too, by its name. Then the card part against E3's committed part, key for key: EQUAL, or DIFFERS naming the keys.
4. **E3's own judge** (`judge_parts`) on the four card parts, written as files. Its output must be `docs/studies/e3/run/judge-output.txt` byte for byte, and its exit code 0.
5. **The short form** (`--form short`): its three runs, each whole; and the card's control, s-swapped (section 8).
6. `== E3 CARD VERDICT full: PASS`, exit 0, only when every line above holds; else FAIL. `compare` writes `card-e3.json`. `--stations` judges the stations made, for a day cut short: E3's judge is then NOT RUN, and the verdict FAIL.

**Where each key of a card part comes from:**

| keys of E3's part | from |
|---|---|
| name, station, plan, profile, pfa, z, taps, n, m, rate_floor, rate_label, reported, spec_sha256 | E3's plan and the tree's definition, imported |
| k, above, threshold, threshold_epoch, held_out_epochs, found | the card's learned reads |
| scores_identical_to_stats | the card's learned reads against the statistics' filter on the desktop's held-out samples, `evaluate`'s own line |
| base_threshold, base_above, base_found, and the matched filter's side of judge, carry, density and judge_four_block_joins | the statistics' baseline scores, which the card's matched reads equal at every read: no part is made otherwise |
| comparison_refused, judge, carry, density, judge_four_block_joins | `stats.empirical` on those two |
| core_equals_baseline_on_first_trials | the card's: its matched reads of the first 256 held-out trials against the statistics' 1,024 baseline scores, handed to `evaluate` in `extra` over the model core's check |
| first_new_epoch_index | the card's: the stream index of the first record not of epoch 0 in the head of the station's learned piece 0, A by the load |
| flags | the OR of the card's learned runs' flags over every record, and the desktop's training stretch's |
| blocks_sha256 | the 128 training blocks' from the desktop's replay; the 400 held-out blocks' as the card's memory held them, read back after each learned run |
| injection_sha256 | E3's `check_injection_set` on the training records and the four schedules the card was fed, put back |
| coefficients, blob_sha256, peak_offset, learner_counts, handover_refusal | the desktop's training, held to E3's committed part (LEARNED_SET) |
| scores_not_zero_while_blank | the desktop's blank core over the training stretch |
| stream_sha256 | the desktop's samples |
| curve | the statistics' filter on the desktop's samples, against the baseline |
| blocks_disjoint | `blocks.json`'s spans |

**So E3's conditions** (e3s.md, "The reading, and when the experiment held") are met on the card's records where the card has them: the part as stated, with its held-out blocks from the card's memory and its truth records as the card was fed them; no flag in any learned record (and, in the verdict, in any matched one); every learned read the statistics'; the card's own core equal to the baseline on the first 256 trials; each threshold's k of m and its carry from the card's learned reads, and the matched filter's by equality. **What is the model's and not the card's:** the training stretch (its flags, `scores_not_zero_while_blank`, and the set itself, by question 1), the samples (`stream_sha256`), and the curve.

## 6. The host's replay buffer

**The kernel's replay rows** are RTL-R's ruled design (the round's ledger, 2026-12-02 08:28): `rpl_mode` (1 arms the replay), `rpl_buffer` (the address of the buffer's frame 0), `rpl_size` (its bytes from there), `rpl_first` (the buffer's frame that is the run's frame 0) and `rpl_late` (read only: frames after the first not ready at their slot), in the kernel's block. `krn_start` starts the run. The replay's own refusals, REPLAY_ALIGN, REPLAY_SIZE and REPLAY_OVERLAP at the start and MEMORY_READ during the run, are latched in `krn_refusal`. `krn_reset` clears every replay row, so a run of noise after it is today's run. The replay reads through `m_axi_gmem`'s read channels, so its buffer is allocated in the same memory group as the records buffer, `krn_buffer`'s, and the seam between the library and its backends does not change: `host/ops.py`, `host/fake.py`, `host/backend_xrt.py` and `host/xrt_shim.cpp` are as they were.

**`replay(recordings, expected=None)`**, outside PROCEDURES as the learner's calls are. `recordings` is each recording's whole bytes, in order; `expected` is None, or the payloads' SHA-256, one a recording, the caller's (`blocks.json`'s for an E3 block).
1. **Before any write**, by the library's own reader of a recording (`check_recording`, `check_recordings`), in `model.source.parse_recording`'s order and under its names: fewer bytes than a header, a first field that is not the magic, or a version not 1, REPLAY_FORMAT; a reserved field not zero, RESERVED_BITS; sample bits or channels not the build's profile, REPLAY_PROFILE; a payload not frames x channels x sample bytes, REPLAY_FORMAT; a payload whose SHA-256 is not the header's, REPLAY_HASH; then the caller's hash, REPLAY_HASH. A replay of no recording, or of no frame, REPLAY_FORMAT; an `expected` of another form, the caller's ValueError. Then a refusal already latched in any block is raised, "latched before this call", nothing written.
2. **One Allocate** of the guard, 4,096 bytes, and the payloads rounded up to a slot of 32 bytes, the master's beat; **one Fill** of the guard (the pattern 0xA5), the payloads in order, and the pattern again to the slot.
3. **One WriteMany:** `rpl_buffer`, the payloads' first byte past the guard; `rpl_size`, the payloads' bytes rounded up to a slot; `rpl_first` 0; and last `rpl_mode` 1. Then `krn_refusal` read back: a code (REGISTER_ACCESS, KERNEL_BUSY) cleared by a write of 0 and raised.

It returns `{"recordings", "frames", "bytes", "declared", "address"}`. **The guard** sits before the payloads, never read by the fabric (RTL-R's N2): a card that read from the buffer's first byte would replay samples of -23,131 (E27), and its records would differ at once.

**`start`**, while a replay is armed, refuses a run of more frames than it holds, REPLAY_SIZE, before any write: the fabric would refuse it at `krn_start`, and the library knows it from its own inputs. **While none is armed, `start` is today's, operation for operation.** **`reset`** forgets the replay, as the fabric's `krn_reset` clears its rows.

**`replay_report()`**, after a run: one Fetch of the buffer, guard and payloads, and each recording's payload SHA-256 as the device's memory then holds it; whether the guard is still the pattern; and `rpl_late`.

**`host/run_case.py`** takes `--replay <list.json> --recordings <folder>`, given together. The list is `{"frames", "recordings": [{"file", "payload_sha256"}, ...]}`; its form is checked and each file read before the backend opens (a form refused by argparse, exit 2; a missing file Python's own error), and its frames must be `--frames`. After `load` it makes the call; after `finish`, `replay_report`. report.json's `"replay"` holds both answers. **Without `--replay`, run_case is today's.**

**The stand-in** (`hw/e3c/standin.py`, desktop only) is E1C's CardModel taught the replay rows: at `krn_start` with `rpl_mode` 1 it refuses REPLAY_ALIGN, REPLAY_SIZE and REPLAY_OVERLAP in the fabric's order, latched in `krn_refusal`, or takes the run's frames from the bytes at `rpl_buffer` in its memory, as the model lays a payload out, and makes the model's run of them; `krn_reset` clears the rows; `rpl_late` reads 0. It models no block, no AXI, no HBM bank, no queue and no MEMORY_READ.

**Over the simulated kernel:** a case of RTL-R's replay bench makes a run through this call (`rtl/tb/krnl_host.py`, RTL-R's file), once this call is in `r8`; the second size then holds it against the RTL (the lead's ruling, Q10). *Restated by the lead at round 8's close (2026-12-03):* it does, since `d15c007`, before the card day. The bench is `rtl/tb/bench_rtlr_host.py`, its row `rtlr-host`, not a case in `krnl_host.py`. It drives this call, unchanged, through its coroutine driver in the card's order over the packaged top under both profiles: every record the model's, the four rows as the kernel took them, `rpl_mode` written last, the guard never read, and two controls, a library writing the guard's address and one declaring `rpl_size` unrounded ([rtlr.md](../rtl/rtlr.md), section 7 and RR15). The second size at `d15c007`'s tree passed with it (run `20261202-143846-f209bd0`).

## 7. The box's script

`hw/e3c/box_e3.sh`, on E2C's pattern. It is started detached, one start in an ssh of its own with nothing else in it (CLAUDE.md, traps 19 and 26):

    nohup setsid bash <tree>/hw/e3c/box_e3.sh <tree> <build> <cases> <recordings> <short|full> <image sha256> <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &

- **The host tree** is a `git archive` of E3C's commit: `host/`, `model/`, `spec/`, `hw/e0c/`, `hw/e3c/`, and `hw/manifest.py` with `hw/judge_place.py`, which it imports by its bare name, with the shim built there. Nothing it runs imports `tests/`, `learn/`, `stats/` or numpy.
- **What it runs:** `python3 hw/e0c/run_piece.py`, `python3 hw/e3c/keep.py`, `python3 hw/manifest.py` and `python3 -c` with json and sys, besides the shell's own tools.
- **Refused before any run,** each by a line `REFUSED: ...` and exit 1: no order file for the form; the run folder there already; the image missing or not the SHA-256 given; the tree's definition not the cases'; /data with fewer bytes free than `cases.json`'s `box_needs_bytes` for the form; a run named that is not in the order; the recordings not each their SHA-256 in the cases' `recordings.sha256`; **the manifest's check** (`hw/manifest.py check --commit <build commit>`, its line `OK manifest`) or **its control** (its line `CONTROL-DETECTED`) not passing, each logged (the lead's ruling of 2026-12-02 08:13, PROV's X2).
- **Each run:** `timeout 900 python3 hw/e0c/run_piece.py` with run_case's arguments, its case's `--replay` list and the `--recordings` folder, `--polls 2000000`, its stdin closed; then `sha256sum records.bin > records.sha256`; then `keep.py`.
- **The first run keep does not find IDENTICAL stops the day:** no further run starts, nothing of it is removed, and the script goes on to health after and SHA256SUMS, with a line `STOPPED at <run>`.
- **At the end:** health after, the processes holding the card, SHA256SUMS of every file kept, the run folder's size and /data's free bytes. Everything is under `/data/undertone-r8/e3c/run-<form>-<time>`.
- **To the box:** the host tree; the cases folder without the expectations' reads, heads, records and samples; the 1,600 held-out recordings, 209,804,800 bytes (E12), with `recordings.sha256`. *Restated by the lead at round 8's close (2026-12-03):* the day sent all 2,176 of E3's recordings, in one tar of 287,447,040 bytes, and the box's prep found every recording the cases name to be its SHA-256 (E32).
- **Back:** the run folder whole, about 70 MB (E19). It is checked by SHA-256 on the desktop; then the run folder, the cases, the recordings and the host tree are removed from the box the same day (CLAUDE.md, trap 25). *Restated by the lead at round 8's close (2026-12-03):* so it was: each form's folder came back with every file of its SHA256SUMS the same, and `/data/undertone-r8` was removed whole at 08:36 (E33).

## 8. The day

**Before, on the desktop,** on the READY commit and under the definition the image carries: `python hw/e3c/e3c.py cases <cases> --data <recordings>`, then the expectations, the lead's run, booked: for each station S, `expect <cases> --data <recordings> --station S --part train`, `p0` to `p3`, then `--part join`; and `expect <cases> --data <recordings> --short`. Every `join` must say its premise EQUAL. Their SHA-256 go in the ledger before the card runs.

1. **The short form** (`box_e3.sh ... short ...`), three runs on SRN's first held-out block: `s-matched` (the matched filter, epoch 0), `s-learned` (SRN's named set, epoch 1), and **the card's control `s-swapped`**: SRN's held-out blocks 1 then 0 under the matched filter. Every recording in it is whole and its own hash, so every check of the host passes and only the order is changed. It must be IDENTICAL to its own model run, and differ from the model's run of blocks 0 then 1 first at the record and field where the model's two runs first differ, by the swapped run's value (`expect --short` predicts it). Copy back, check, and `compare <cases> <runs> --form short`: **go on only on PASS.**
2. **The full form** (`... full ...`): 32 runs, station by station in E3's order MPP, CDM, HDH, SRN, pieces 0 to 3, each piece learned then matched. Each is judged on the box by keep before the next; the first not IDENTICAL stops the day.
3. **Copy back,** check by SHA-256, remove from the box, then `compare <cases> <runs>`.

The card itself is about 42 s at the source's rate (E14), and the box about 12 to 20 minutes for the full form (E15). *Restated by the lead at round 8's close (2026-12-03):* the day ran as this section says, the short form then the full, each judged on the desktop before the next, and nothing stopped it. The full form's run folder was written from 08:15:58 to 08:27:13, 11 min 15 s, about 21 s a run (E15). The card's own part was not timed apart; every replay's `rpl_late` read 0, so no frame after the first waited past its slot (E33).

## 9. The tests and the controls

`python -m pytest -q -p no:cacheprovider tests/test_e3c_*.py`. Each control plants one fault and the same check reports it.

| file | holds |
|---|---|
| `test_e3c_cut.py` | the stated cut at all four stations, without the recordings: first frames, frames, blocks, 25,600 records a piece, joined back the committed set by E3's check and E1's independent digest; the segment's bounds; each refusal of the cut alone; the kept reads and head read at their places, RUN_LENGTH and RECORD_ORDER |
| `test_e3c_replay.py` | the gate `replay` and its two controls, under both profiles (section 2) |
| `test_e3c_library.py` | the library's recording format the model's; the two readers one answer on the model's recordings and the same name on each fault alone and on four pairs of faults (their order), under both profiles; a replay's list: the caller's hashes, its form, no recording or no frame; the buffer's bytes and its read back; a profile whose range is not its bytes stopping the library at import |
| `test_e3c_replay_call.py` | the replay call over the fake backend, under both profiles: its operations written out; each refusal before any write; REGISTER_ACCESS and KERNEL_BUSY answered after the rows, cleared and raised; `start`'s REPLAY_SIZE before any write, as many or fewer frames taken; `reset` forgetting the replay, and a run after it writing no replay row; a noise run's `start` the same whether or not a replay was armed and reset; `replay_report` recording by recording, the guard, `rpl_late` |
| `test_e3c_run_case.py` | a replay run through `run_piece` and run_case on the stand-in: the model's records, the read back, keep IDENTICAL; the whole tiny day that way, PASS; a missing recording, a list of another form, without `--recordings`, of other frames, each before the backend opens; REPLAY_HASH with the call writing nothing; the fabric's three refusals at the start by name; the stand-in's own checks reached by one row written wrong, and a longer buffer taken; the guard's control |
| `test_e3c_keep.py` | keep on a run of the tiny day: IDENTICAL; one word changed in each field at a read and at a record no read takes, in the first and last block; RUN_LENGTH three ways; a read back one hash off; the guard; refused; no PASS line; coreutils' hash; no records; UNREAD |
| `test_e3c_cases.py` | the tiny day's cases; the stated full form's figures by `form_figures`; RECORDING_SET twice, LEARNED_SET twice, INJECTION_SET, CASE_SET three ways |
| `test_e3c_expect.py` | each run's expectation and the training stretch; the premise EQUAL, the model in pieces E3's continuous part key for key; the short control's prediction; PIECE_READS, a reference one key off, LEARNED_SET, RECORDING_SET, PIECE_SET, each alone |
| `test_e3c_judge.py` | the tiny day PASS; a kept read changed in each field; a learned read over its threshold, a matched read changed, the first record's epoch, a flag, each with its expectation made to match; the first record's epoch in the card's head alone, the part's index the card's; a read back off; each other condition of the verdict alone; the short control not seen two ways; the stated path with E3's committed parts stood in, and its controls; `stale` |
| `test_e3c_box.py` | the box script's text: what it runs and imports, every flag run_case's, `timeout 900`, the stop on the first run not IDENTICAL, records removed only after keep's exit 0 and only in the full form, its eleven refusals before any run with the manifest's check and control, the order's four fields, the detached start |
| `test_e3c_support.py` | the tiny day: a station of 4 training and 64 held-out blocks of 1,024 frames, made once a session |

**The short form end to end, outside the gate:** `python hw/e3c/e3c.py short <folder>` runs E3's short form (E3S's own white-noise recordings, blocks of 16,384 frames, 128 held out in four pieces of 32) through every step: its cases, its expectations, its 3 short and 8 full runs through `run_piece`, run_case's replay and keep on the stand-in, and `compare` against E3S's own short part, at the statistics' floor of 100 crossings.

**The tiny day** is E3's own plan on blocks of 1,024 frames: 4 training blocks, 64 held-out blocks in four pieces of 16, the named model the last 2 training blocks, the curve all 4, 40 resamples. Its 64 held-out blocks are exactly the 256 trials E3's core check runs over, so that check is met and can fail; they give each half of the carry more than the 20 blocks `stats.empirical` resamples; and its 768 signal-free reads give a threshold 7 crossings, so the statistics' floor of 100 crossings is lowered to 1 inside the tests that evaluate, as E1C's and E2C's tests do. Its card is the model's run of each case written as host.run_case writes a run's folder, then `keep.py` as the box runs it: it stands in for the card, the library and the box together.

## 10. Limits

Each is stated by the behaviour it concedes.

1. **Bit identity's own.** A fault the model and the card share passes.
2. **An unread record is seen only through its block's SHA-256, and is not kept.** A collision passes, and once the box has removed a run's records no question about one record of it can be answered but by making the run again.
3. **The box's hashing and keep's cutting run on the box.** The desktop sees the kept records against the model's field for field, and the hashes as the box wrote them: hashlib's for every block, and coreutils' beside it for the whole.
4. **The training stretch is not on the card**, by the plan's question 1. The set is the desktop's, trained again from the recordings and held to E3's committed part; `scores_not_zero_while_blank` and the training stretch's flags are the model's; the hand-over at A is a load at epoch 1, not a swap.
5. **The card's samples are never seen.** `stream_sha256` is the desktop's. The replay's bytes are seen as the card's memory held them after the run, by the read back, not as the fabric read them frame by frame: a fault that read the right bytes in the wrong order and left the memory as it was is seen by the records alone.
6. **The baseline's keys of a card part are computed from the statistics' scores**, held equal to the card's matched reads at every read: the card's by equality, not by computation (the lead's ruling, Q1).
7. **The curve is software's**: the statistics' filter on the desktop's samples, as E3's curve is reported and not judged.
8. **The library's check of a recording is its own code**, held to model.source's names on the faults the tests plant. A fault both readers share passes. SAMPLE_RANGE cannot be met under either profile, and a profile under which it could stops the library at import.
9. **The first size's card is the model.** Most tests take the tiny day's runs as the model's run of each case written as run_case writes a run's folder (`card_run`): the card, the library's replay and the box together. One test runs the whole tiny day through `run_piece`, run_case's replay and keep with the stand-in, which models no block (section 6). What the card day meets that neither does (XRT, the box, the fabric's replay and its queue, HBM, a read late or answered with an error, the host keeping up with 24,576 truth records while a run goes) is the card day's, and RTL-R's benches' in simulation.
10. **The gate never sees E3's judge PASS on a card part made from a card's reads.** The stated path is held with E3's committed parts stood in for the card's, and the tiny day's judge is not asked: its plan is not one E3 states. The statistics' floor of crossings is lowered to 1 for the tiny day.
11. **`box_e3.sh` is held by reading its text, not by running it.** A change of its behaviour that keeps the lines the test reads passes.
12. **One card, s16x1, one clock; nothing about sensitivity.** E3's readings on the card are E3's software result read back.
13. **Under s24x3 a piece of 100 blocks does not fit one segment beside its records** (E11); nothing of this round runs s24x3 on the card.
14. **`box_needs_bytes` carries an ESTIMATE**: a run's trace taken as 15 MB, from E0C's 14 MB a piece.
15. **The card's core check is implied by the baseline's equality.** A card part is made only when the card's matched reads equal the statistics' at every read, so its core check, the first 1,024 of those reads, is then true whenever the run holds 256 trials. A core check computed wrongly as always true passes every test.
16. **The short form's runs are judged whole on the desktop; the full form's by the box's hashes and its kept records** (section 4), so a full-form difference outside the kept records is named only by its block.
17. **The stated path's tests read E3's committed parts,** which carry the definition they were made under. While they are of another definition than the tree's, those tests skip by name, `E3C-E3-RECORD-STALE`, after holding that the hash is the parts' only difference: four skips in the gate's first size until E3's parts are made again under round 8's definition. *Restated by the lead at round 8's close (2026-12-03):* they were made again on 2026-12-02 (`34fd60a`, merged `7fe07f0`; [E3-software.md](../studies/E3-software.md), H14), and these four skips stopped: the second size at `f209bd0` skipped nine checks by name, every one a card record's.
18. **Four assertions of the gate `replay`'s test may be tied to no fault.** *Added by the lead at round 8's close (2026-12-03), from the verifier VE3C (its point 5):* `some_differ > 0`, the `at` assertion and the two lengths the equalities imply were judged so by reading, and not tried against the controls (section 2, restated there). A fault that only one of them would catch, if there is one, is not known to be caught.

## 11. Register

"The first size's tests" is `python -m pytest -q -p no:cacheprovider tests/test_e3c_*.py`.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| E1 | A station's stream: 128 training blocks then 400 held-out, each 65,536 frames; A 8,388,608; length 34,603,008 | READ | [e3s.md](../model/e3s.md), R4; `tests/test_e3s_experiment.py`, its setup test | that file |
| E2 | Four pieces of 6,553,600 frames, first at 8,388,608, 14,942,208, 21,495,808 and 28,049,408, blocks 0, 100, 200 and 300 | COMPUTED | 100 x 65,536; A + 6,553,600 q; held by `test_e3c_the_stated_cut_is_four_pieces_of_100_blocks_at_every_station` | that test |
| E3 | A piece's schedule is 25,600 truth records, each at 192 mod 256 locally, the last at 6,553,536; a station's reads 409,600, n plus m; the first 256 held-out trials are 1,024 reads | COMPUTED | 100 x 256; 99 x 65,536 + 192 + 256 x 255; held by the same test; 256 x 4 | that test |
| E4 | A held-out block's last pulse starts at local 65,472 and ends at 65,536, its block's end | COMPUTED | 192 + 256 x 255; + 64 | arithmetic |
| E5 | A piece's `records.bin` is 137,625,600 bytes; the full form's 32 runs 4,404,019,200 | COMPUTED | 6,553,600 x 21; x 32; held by `test_e3c_the_stated_forms_figures_are_the_designs` | that test |
| E6 | Kept for the full form: 68,812,800 bytes of reads and 43,008 of heads, 68,855,808 in all | COMPUTED | 32 x 102,400 x 21; 32 x 64 x 21; held by the same test | that test |
| E7 | The box needs 5,276,851,760 bytes free before the full form | COMPUTED | 5 x 10^9 + 5/4 x (137,625,600 + E8's 15,000,000 + 68,855,808), `form_figures`; held by the same test | that test |
| E8 | A run's trace.json is about 15 MB | ESTIMATE | E0C's 14 MB a piece of 6.4 million frames (`docs/host/e0c.md`, READ) | the card day's sizes |
| E9 | One segment holds 7,894,923 frames of a piece beside its replay under s16x1, and 6,547,009 under s24x3 | COMPUTED | (2^28 - 3,968 - 4,096) / (32 + 2), and / (32 + 9), rounded down; held by `test_e3c_the_stated_cut_is_four_pieces_of_100_blocks_at_every_station` | that test |
| E10 | A segment is 2^28 bytes | READ | the plan's L7, itself COMPUTED in `docs/studies/P03-platform.md`, P7, under two conditions | a build's memory map |
| E11 | Under s24x3 a piece of 100 blocks is refused, PIECE_LENGTH, and pieces of 99 blocks are taken | COMPUTED | 6,553,600 is above 6,547,009 and 6,488,064 is not; held by `test_e3c_each_refusal_of_the_cut_alone` | that test |
| E12 | The held-out recordings are 1,600 files of 131,128 bytes, 209,804,800 in all | COMPUTED | 4 x 400; 56 + 65,536 x 2; x 1,600 | arithmetic |
| E13 | A piece's `schedule.json` is about 1.9 MB | ESTIMATE | E0C's 3,741,320 bytes for 50,000 records (`docs/host/e0c.md`, READ), x 25,600 / 50,000 | `cases` |
| E14 | The card's time for the full form is about 42 s at the source's rate | READ | the plan, T1 | the card day |
| E15 | The box's time for the full form is 12 to 20 minutes. *Restated by the lead at round 8's close (2026-12-03):* on the card day the full form's run folder was written from 08:15:58 to 08:27:13, 11 min 15 s for its 32 runs, under the ESTIMATE's low end (E33) | ESTIMATE | E0C's X15, 20 to 35 s a piece of 6.4 million frames (`docs/host/e0c.md`), x 32, and keep | the card day's log |
| E16 | The expectations' paths on one real block each, SRN's held-out block 0 and training block 127, 65,536 frames each, on a desktop also running the lead's first size and three parcels' tests: the piece path 30.16 us a frame (1.98 s), the training path 13.17 us (0.86 s) | MEASURED | the parcel's scratch script `rate.py <worktree> <the recordings> SRN 0 127`, 2026-12-02 10:49:59 to 10:50:03, gated on the TimeSheet's FREE: **not in the tree**; it runs E3's `replayed`, `model.inject.inject`, `model.detector.Core` and `model.records.pack` as `expect_case` does, without the cutting of the reads | a rerun |
| E17 | The expectations' disk is about 372 MB: the model's reads 68,812,800 bytes, the statistics' arrays 26,214,400, the samples 276,824,064 | COMPUTED | 32 x 102,400 x 21; 4 x 2 x 409,600 x 8; 4 x 34,603,008 x 2 | `du -sb` of `expect/` |
| E18 | E3's software readings: MPP REACHES, CDM REACHES, HDH SHORT, SRN REACHES | READ | [E3-software.md](../studies/E3-software.md), "The result" | that record |
| E19 | About 70 MB come back from the box for the full form. *Restated by the lead at round 8's close (2026-12-03):* the full form's run folder on the box was 69,645,261 bytes, 200 files in its SHA256SUMS (E33) | ESTIMATE | E6, with reports, logs and JSON | the copy back |
| E20 | A piece's truth records: 1,024 written before the start and 24,576 while the run goes | COMPUTED | the injector's store, 1,024 (the plan, L11); 25,600 less that | arithmetic |
| E21 | The expectations are 25 processes | COMPUTED | 4 stations x 6 parts, and the short form | arithmetic |
| E22 | The tiny day: A 4,096, length 69,632, n 256 (the core check's 256 trials), m 768, k 7, four pieces of 16,384 frames, 256 reads a piece | COMPUTED | 4 x 1,024; 68 x 1,024; 64 x 4; 3 n; floor(0.01 m); 16 x 1,024; / 64; held by `test_e3c_support_the_tiny_station_is_e3s_layout_on_blocks_of_1024` and `test_e3c_the_tiny_days_cases_are_its_stations_pieces_set_and_short_form` | those tests |
| E23 | The box script refuses on eleven conditions, each before any run | COMPUTED | its lines, counted by `test_e3c_the_box_scripts_refusals_are_each_before_any_run_the_manifests_check_and_control_among_them` | that test |
| E24 | The ruling's choices: E3's own `evaluate` on the card's reads with the baseline held by equality; the day stopped at the first run not IDENTICAL; s-swapped; the library's own reader; the guard; 25 processes; keep beside run_case; no gate row; the set trained again; the bench's case RTL-R's | DECISION | the lead's ruling, 2026-12-02 08:17 | a later ruling of the lead's |
| E25 | The tiny day's choices: blocks of 1,024 frames, 4 training and 64 held-out, pieces of 16 blocks, the named model the last 2 training blocks, the curve all 4, 40 resamples, e0 at amplitude 1, sigma 1477 | DECISION | `tests/test_e3c_support.py`, its plan | a change to that file |
| E26 | `stats.empirical` refuses fewer than 20 blocks to resample, and the statistics' floor is 100 crossings | READ | `stats/empirical.py`, MIN_BLOCKS; `stats/recovery.py`, MIN_CROSSINGS | those files |
| E27 | A guard's sample under s16x1 is -23,131 | COMPUTED | 0xA5A5 as a signed 16-bit word: 42,405 - 65,536; held by `test_e3c_control_a_card_reading_its_frames_from_the_guard_differs_at_its_first_records` | that test |
| E28 | A piece about 3.3 minutes of one core, a station's training stretch about 1.8, a station about 15 to 17 with its join, the 25 processes about 8 to 12 minutes from start to end with ten cores free | ESTIMATE | E16 x 6,553,600 frames = 197.7 s; x 8,388,608 = 110.5 s; the joins and the desktop's other work guessed | the lead's expect run |
| E29 | E3's short form through every step with the stand-in: the premise EQUAL; 11 runs, each run_case's and keep's exit 0; the three short runs IDENTICAL and s-swapped SEEN, first different at record 1 in the score, 74,520 where the ordered run has 134,730; the 8 full runs IDENTICAL, 524,288 records each; the card part EQUAL to E3S's own short part key for key; both verdicts PASS; 11:20:14 to 11:27:45, under the lead's reruns | MEASURED | `python hw/e3c/e3c.py short <scratch>/short-day`, 2026-12-02, on the worktree at `2aba270` with this parcel's files uncommitted, gated on FREE | a rerun |
| E30 | 50 one-place faults, each made alone in a copy of the tree and each caught by the test file named for it: 49 at the first try; the 50th (`card_part` taking `first_new_epoch_index` from the model's head) after its test was strengthened | MEASURED | the parcel's scratch `mutate.py` with `faults.json`, 2026-12-02 10:52:44 to 11:20:04, each fault gated on FREE: **not in the tree**; each fault is a one-place edit listed in the round's ledger | a fault of another shape that passes: the limits name some |
| E31 | The first size's tests: 69 passed and 4 skipped by name, E3C-E3-RECORD-STALE, in 151.2 s, on a desktop also running the lead's reruns of the stale software records | MEASURED | `python -m pytest -q -s -p no:cacheprovider -rs tests/test_e3c_*.py`, 2026-12-02 11:29:07 to 11:32:04, on `2aba270` with this parcel's files uncommitted, gated on FREE | a rerun; the time moves with the desktop's load |
| E32 | *The lead's, round 8's close (2026-12-03).* The day's desktop side on an export of `f209bd0`, 2026-12-02 14:12:22 to 14:33:16, exit 0, no part failed: E3C's cases 14:12:24 to 14:12:49; its twenty parts and the short form, each exit 0; the four joins each `premise {"matched_reads_are_statistics": true, "learned_scores_are_statistics": true, "against_reference": [], "equal": true}`; the SHA-256 of the day's 58 expectation files printed, E3C's `expect/MPP.json` 8a83b67d..., `CDM.json` 729bef22..., `HDH.json` 98901ff1..., `SRN.json` 9cd100ba... among them. To the box, 14:35: all 2,176 of E3's recordings in one tar, 287,447,040 bytes (1b1d18d4...), and the box's prep "every recording E3C's cases name as its SHA-256" | READ | the round's ledger, `lead.md`, 2026-12-02 14:34 and 14:36, from the lead's `card_prep8.sh` and `start_c8.sh` outputs, in the round's folder and not committed | those outputs |
| E33 | *The lead's, round 8's close (2026-12-03).* The card day on `l-r8a`'s image of `174246a`, DATA_CLK 100 MHz, through `box_e3.sh`, each form after `OK manifest` at that commit, `CONTROL-DETECTED` and the card HEALTHY. The short form, 08:15:06 to 08:15:15: s-matched and s-learned 65,536 records each, s-swapped 131,072, each IDENTICAL; s-swapped SEEN at record 1, the score, -132,030 against the ordered run's -238,680, as predicted; `== E3 CARD VERDICT short: PASS`. The full form, 08:15:58 to 08:27:13: 32 runs of 6,553,600 records, each IDENTICAL by keep, 102,400 reads and 64 head records kept each; each station's premise EQUAL and its card part EQUAL to E3's committed part key for key; E3's judge's output `docs/studies/e3/run/judge-output.txt` byte for byte, exit 0; `== E3 CARD VERDICT full: PASS`; its folder on the box 69,645,261 bytes, 200 files in its SHA256SUMS; each form's folder the same on the desktop by SHA-256; `/data/undertone-r8` removed whole at 08:36:05 to 08:36:07. In all 35 replay runs' `report.json`, the replay's `late` 0 and `guard_intact` true | READ | the round's ledger, `lead.md`, 2026-12-03 08:16, 08:30 and 08:36; the 35 `report.json` files of the copied-back run folders, read at the close's drafting, 2026-12-03; [CARD-r8.md](../studies/CARD-r8.md) | that record |
