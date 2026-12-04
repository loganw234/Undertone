# Provenance: the build's manifest held as D0's gate

Round 8, parcel PROV. D0 has sixteen gates ([D0](../studies/D0-rough-design.md), section 9). Until this round the registry, `tests/gates.toml`, had a row for fifteen of them; provenance had none. Its check had existed since round 3, in the build's manifest ([build.md](build.md), section 7; `hw/manifest.py`), held by `tests/test_build_manifest.py` and by `hw/manifest.py control` on the box. This parcel gives it a row, held by tests named for it, each with its control, and adds one comparison to the check, `check --commit` (section 6), on the lead's ruling of 2026-12-02 08:13.

**What this rests on.** The build's own writer and checker, and our builds' own text as the tools printed it. Not the card, not the reference model, not sensitivity.

## 1. D0's row, in its own words

D0's table has four columns: "gate", "what it holds", "its negative control" and "the way it could pass while testing nothing". Its row for this gate:

- **what it holds:** "a bitstream carries its commit, its clock as applied and its timing result";
- **its negative control:** "a bitstream from another build must be refused, and the right one accepted";
- **the way it could pass while testing nothing:** "a manifest written by hand; a checker that refuses everything".

The second cell is held here by the gate's tests (the refusal and the acceptance). The third cell's two shapes are what the controls show the gate is not fooled by.

**What an image carries of its own provenance** (P7): its bytes, so its SHA-256; its clocks, as `xclbinutil --info` prints them (Scalable Clocks' DATA_CLK, the kernel's, trap 20; System Clocks' requested and achieved); and the definition's hash in its identity block, which only the card reads. **It carries no commit:** l-r1's "User Added Key Value Pairs" are empty. So the commit is the manifest's word, bound to the image by the manifest's SHA-256. The timing result reaches the image only as its clock: v++ lowers a clock that does not close (trap 20). e67967d was asked for 100 MHz; its kernel clock's slack at 10 ns was -0.649 ns, and it achieved 93.9 MHz, which is 1000 / (10 + 0.649) (P5, P6). The slack figures themselves are the routed report's text, copied by the writer.

## 2. What holds each part

| D0's part | what holds it here | what does not |
|---|---|---|
| its commit | the writer writes the build's BUILD_COMMIT (G4), as the box wrote it (G5); `check --commit` refuses a manifest naming another (G8); a recorded manifest's commit is the tree its build hashed (G7) | the image: it carries no commit |
| its clock as applied | the writer writes DATA_CLK, 93 where 100 was asked (G4, G5); `check` refuses a clock that is not the image's, MANIFEST-CLOCK (G3) | a reader wrong only on an image's text other than these (section 8, limit 5) |
| its timing result | the writer writes the routed summary's design slack and every clock's row, as the box did (G4, G5); the image's clock below the asked is the coarse result, checked as above | the slack is the report's text: nothing checks it against the image (section 8, limit 2) |
| another build's image refused | `check`, MANIFEST-HASH, both ways and for a same-size image one byte off (G2); with the day's commit, another build's image with its own manifest, MANIFEST-COMMIT (G8) | without `--commit`, an image and its own manifest of another build agree, and are accepted (section 8, limit 3) |
| the right one accepted | `check` and its command line (G1); the box's own `control` (G6) | |
| a manifest written by hand | the hash and the clock by the check (G1, in the first control); the commit and the slack by G4 and G5, against what the build gave, and not by the check | `check` on the box accepts a hand-written slack, and a hand-written commit unless `--commit` names another (the first control pins the check's answer) |
| a checker that refuses everything | the acceptance, G1, with G6's and G8's (section 5) | |

## 3. The builds made here

`tests/test_prov_manifest.py` makes builds as `hw/build.sh` makes them. Each is a tree (rtl/, hw/, spec/ and BUILD_COMMIT) and an out folder as a link leaves it:
- a stand-in image, bytes of the test's own, a length of its own for each build;
- the build's real routed timing summary, cut in `vectors/prov/`;
- the manifest, written by `hw/manifest.py`'s own `write_manifest` at the tree's root, with the arguments `hw/build.sh` hands it and no `info`, so that the writer asks xclbinutil as on the box.

**xclbinutil is stood in for.** For an image file, the stand-in answers the real `xclbinutil --info` text of the build whose bytes the file holds, looked up by the file's SHA-256, and an error line for any other bytes. The writer and the check reach the image only through it.

| build | what it is | its text |
|---|---|---|
| l-r1 | round 7's card image, the full link of 9bd2915 | asked 100; DATA_CLK 100, requested 100, achieved 100 (P2); design slack +0.055 ns, the kernel clock's +0.169 ns (P4) |
| e67967d | the learner's image of round 5, loaded on round 5's and round 6's card days | asked 100; DATA_CLK 93, achieved 93.9 (P3); design and kernel clock slack -0.649 ns (P5) |
| noclk | a stand-in made here | l-r1's text with DATA_CLK and KERNEL_CLK renamed, so that no reader of either name reads a kernel clock |

## 4. The gate's tests

Each is a plain function, called by its `test_gate_provenance__...` with `hw/manifest.py` as it is, and by the controls with copies broken one way each. The check is read as the box runs it, on the command line: what `hw/manifest.py check` prints and returns, compared with the exact line expected.

| | test (`test_gate_provenance__` ...) | what it asserts | the faults it catches (section 5), with which others |
|---|---|---|---|
| G1 | `the_right_image_is_accepted_against_the_manifest_its_build_wrote` | for l-r1 and e67967d, the command prints "OK manifest: ..." and returns 0, which it does only when `check` gives None | a checker that refuses everything (with G6, G8); a writer that writes the clock asked as the clock applied (with G3 to G6, G8) |
| G2 | `an_image_from_another_build_is_refused_by_name` | each build's image against the other's manifest, and l-r1's image with one byte changed (the same length) against its own: "REFUSED MANIFEST-HASH: the image's SHA-256 is ...; the manifest says ...", the two hashes in that order, and 1 returned | the hash comparison taken out (with G6, G8); a check by size (with G6); the hashes named the wrong way round (with G8); a command that exits 0 on a refusal (with G3, G8); a checker that accepts everything |
| G3 | `a_clock_that_is_not_the_one_the_image_carries_is_refused_by_name` | e67967d's image against its manifest with the clock written as the clock asked: MANIFEST-CLOCK naming 93 and 100; noclk's image against the manifest its build wrote (`unread`) and against one saying `None`: MANIFEST-CLOCK each; 1 returned each | the clock comparison taken out (with G6); `clock is None` taken out (alone); the reader of KERNEL_CLK (with G4, and G5 unless the box's records were made by it too) |
| G4 | `the_manifest_carries_its_builds_commit_clock_as_applied_and_timing_result` | each manifest's commit, tree hash (by the rule written in the test), clock asked, clock applied, timing report, design slack and the kernel clock's row, each against the build or the figure read by hand from its text | a commit, clock or slack written by hand (with G5, and G1 for the clock); the tree hashed without spec/ (alone); the clock asked written from the image (with G5); no timing report named (with G5) |
| G5 | `the_manifest_made_here_is_the_one_the_box_wrote_for_that_build` | the writer's manifest here, on the build's real text, has the box's manifest's lines (`vectors/prov/manifest-*.txt`) for every field of where it came from, every `intra_clock` row, and the round 6 clocks where the box's has them | a box record with a field written by hand (alone: G4 reads no record) |
| G6 | `the_boxs_own_control_accepts_the_right_image_and_refuses_both_plants` | `manifest.control`, run here with the stand-in, accepts the right image, refuses both plants by name, prints CONTROL-DETECTED and returns 0 | a control returning 1 when it has detected both plants (alone); the hash or the clock comparison taken out, or a check by size (with G2 or G3) |
| G7 | `a_recorded_manifests_commit_is_the_tree_its_build_hashed` (`tests/test_prov_tree.py`) | section 7 | a recorded manifest whose commit is not the tree its build hashed |
| G8 | `given_the_days_commit_another_builds_image_and_manifest_are_refused` | `check --commit` (section 6): l-r1's commit accepts l-r1's image and manifest; e67967d's image with its own manifest is accepted without a commit and refused MANIFEST-COMMIT with l-r1's; l-r1's own is refused for seven characters of its commit, one short, none, upper case, a space after; another image against l-r1's manifest is refused MANIFEST-HASH first | the commit comparison taken out, or made by prefix (alone) |
| | `the_check_as_it_is_passes_every_function_and_a_copy_of_it_does_too` | every function above passes on `hw/manifest.py`, and on an unchanged copy loaded as the controls load theirs | a control whose verdict is the copying's and not the fault's |

## 5. The controls

Each control of `tests/test_prov_manifest.py` runs the functions G1 to G6 and G8 on a broken thing. Where a row names the functions that catch it, the control asserts that exactly those do and every other passes, except the first row, which asserts among G1, G4 and G5. The last row's control is part B's, on its judge.

| control (`test_control_provenance__` ...) | what is broken | what catches it |
|---|---|---|
| `a_manifest_with_one_field_written_by_hand_is_caught` | each build's manifest with one field written by hand, or its line taken out: the hash, the clock applied, the commit, the design slack, the kernel clock's row | the hash: G1, and not G4 or G5. The clock: G1, G4 and G5. The commit and the slack: G4 and G5, not G1, and `check` accepts the manifest, asserted |
| `a_checker_that_refuses_everything_is_caught_by_the_acceptance` | a check that refuses every image, the right one as MANIFEST-HASH | G1, G6, G8; G2 and G3 pass |
| `a_checker_that_accepts_everything_is_caught_by_the_refusals` | a check that accepts every image | G2, G3, G6, G8 |
| `a_copy_of_the_tool_broken_one_way_is_caught_by_the_functions_named` | a copy of `hw/manifest.py` with one change, which writes the builds' manifests and checks them, as the one file does both on the box: `hash_out`, the hash comparison taken out; `clock_out`, the clock comparison; `none_out`, `clock is None`; `by_size`, the image compared by its size; `hash_named_swapped`, the refusal naming the two hashes the wrong way round; `exits_0`, the command returning 0 on a refusal; `control_exits_1`, the control returning 1 when it has detected both; `tree_without_spec`, the tree hashed without spec/; `asked_written_as_applied`, the clock asked written from the image; `timing_report_unread`, no timing report named | in that order: G2, G6, G8; G3, G6; G3; G2, G6; G2, G8; G2, G3, G8; G6; G4; G4, G5; G4, G5 |
| `a_box_record_with_a_field_written_by_hand_is_caught_by_the_writer_here` | a manifest the box wrote with one field written by hand: each of target, commit, platform, part, clock asked, clock applied, timing report, design slack, the kernel clock's row, and l-r1's four round 6 clocks | G5 |
| `a_reader_of_the_wrong_clock_is_caught_by_the_clock_carried_and_not_by_the_hash` | the reader of KERNEL_CLK (the fault mended in 68989eb), writing and checking; the same with the box's records written by it too, as round 3's third link's was; a writer that writes the clock asked as the clock applied | the reader: G3, G4, G5, and G1 and G2 pass; with such records: G3 and G4; the writer: G1, G3, G4, G5, G6, G8 |
| `check_commit_with_its_comparison_taken_out_or_loosened_is_caught` | `check --commit` with its comparison taken out; compared by prefix | G8 alone |
| `a_recorded_manifest_with_its_commit_written_by_hand_is_caught` | each agreeing record with another's commit, with no commit, with no tree hash; d-split-full's mended by hand to its clean tree, or given another; a judge that accepts everything; a judge whose rule leaves out one of rtl/, hw/, spec/; a rule that keeps bytecode; a rule without the zero bytes | G7, each of the 17 (the last two by its first step, that the rule is the writer's); the records and rule as they are pass |

A copy is `hw/manifest.py`'s text with one change, loaded under a module name of its own. A change whose text is not found exactly once is refused by name, `PLANT-DOES-NOT-APPLY`, so a later edit of the file cannot make a control plant nothing.

## 6. `check --commit`, the day's statement of which build it wants

`hw/manifest.py check --xclbin F --manifest M --commit C` refuses `MANIFEST-COMMIT` when the manifest's `commit` is not C, compared as the whole string, after the hash and the clock. Without `--commit` the check is what it was, and every test of `tests/test_build_manifest.py` is unchanged. `MANIFEST-COMMIT` is the build tool's name, as `MANIFEST-HASH` is, not the definition's.

**Why:** an image and its own manifest of another build agree with each other. W6's image, d41d15b, has round 6's definition and other RTL (a free-running count of clocks, [build.md](build.md), section 9): the host's IMAGE_SPEC takes it, and `check` with its own manifest says OK. Only a statement of which build the day wants refuses it. Before this round a card day did that only by typing the image's SHA-256 on its script's command line (`hw/e2c/box_e2.sh`).

**What the card day runs** (the lead's ruling, X2): this round's card-day scripts, E3C's and E1F's, each run `hw/manifest.py check --commit <the image's build commit>` and `control` on the day's image with its build's manifest, before the first run, and refuse the day on any refusal. The manifest's check last ran on a card day in round 3 (P8). *Restated by the lead at round 8's close (2026-12-03):* it ran on round 8's card day, before each of its four forms, on the image of `l-r8a` and its manifest: `OK manifest` with `--commit 174246a8...`, and the control `CONTROL-DETECTED`, each time. At the first, the control refused a planted hash, MANIFEST-HASH, and a planted clock of 101, MANIFEST-CLOCK, and accepted the true manifest (P12).

`control` plants no commit. On the box, the commit comparison's only control is this gate's, on a copy of the file (section 5).

## 7. A recorded manifest's commit against its tree

`tests/test_prov_tree.py` judges the manifests the box wrote, copied whole into `vectors/prov/`. The rule of `tree_hash` (a SHA-256 over every file under rtl/, hw/ and spec/: its path, a zero byte, its bytes, a zero byte, sorted; `__pycache__` and `.pyc` left out) is recomputed by the test's own code over `git archive <commit> rtl hw spec`, which is how the box's export is made. It must give the manifest's `tree_sha256`, or the manifest is refused `TREE-NOT-COMMIT`. The test first shows that its rule and `hw/manifest.py`'s `tree_hash` give one hash on a tree with bytecode in it.

A commit that is not in the clone's history skips the test by name, `PROV-NO-HISTORY`: the verdict line counts it, and `--require-all` fails on it.

## 8. Limits

1. **No image and no xclbinutil run here.** The images are stand-in bytes. The text and the reports are real images' text, paired with the bytes by the test, not read from them. Whether a later image's text reads as these do is the box's: `hw/manifest.py check` and `control`.
2. **The commit and the slack are the build's word.** `check` accepts a manifest with either written by hand, given the right hash and clock; a control asserts that it does. The gate holds the writer, not a manifest found on the box. Section 7 holds a recorded manifest's commit against its tree, never against its image.
3. **Without `--commit`, an image and its own manifest of another build are accepted,** and the host's IMAGE_SPEC accepts one of the same definition. `--commit` compares the manifest with C and nothing more: a manifest written by hand with the day's commit passes it.
4. **`control` plants no commit,** so the commit comparison has no control on the box.
5. **One reader writes the clock and checks it** (`hw/manifest.py`'s stated limit). G3, G4 and G5 hold it on two images' text; `tests/test_build_manifest.py` holds it on five. A reader wrong only on another image's text is not seen.
6. **`read_manifest` keeps a field's first line,** so a manifest with a field written twice is read by its first. No test here plants a field written twice.
7. **A manifest that copies every field from the image and the reports by hand is the writer's, byte for byte,** and nothing can tell them apart. Round 3's third link's manifest was written so, by the lead, with the build's own reader.
8. **Section 7 needs the history,** and reads git's export as the box's tar is made. A tree the build changed shows as not its commit, as f437835's did: the record's fault, not the commit's. A manifest whose commit and tree hash were both written by hand, and agree, is not seen.
9. **Profiles.** A manifest names none, and every image here is s16x1. Nothing is under s24x3.
10. **The build's other fields** (the options, the judge's lines, the placement's files, the utilisation) are not provenance and are not held here; `tests/test_build_manifest.py` holds them.

## 9. Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| P1 | D0's row for the gate: "a bitstream carries its commit, its clock as applied and its timing result"; "a bitstream from another build must be refused, and the right one accepted"; "a manifest written by hand; a checker that refuses everything" | READ | `docs/studies/D0-rough-design.md`, section 9, its heading row and the row `provenance` | that file |
| P2 | l-r1's image: DATA_CLK 100 MHz; System Clocks' `ulp_ucs_aclk_kernel_00` requested 100 and achieved 100; HBM 450 | READ | `vectors/prov/info-l-r1.txt` (`sources.json` says where it was cut) | that file |
| P3 | e67967d's image: DATA_CLK 93 MHz; requested 100 and achieved 93.9; HBM 382 | READ | `vectors/bld/info-e67967d.txt` | that file |
| P4 | l-r1's routed summary: the design's WNS +0.055 ns; the kernel clock's +0.169 ns, 0 failing endpoints of 285,968 | READ | `vectors/prov/timing-l-r1.txt` | that file |
| P5 | e67967d's routed summary: the design's WNS -0.649 ns; the kernel clock's -0.649 ns, TNS -2,974.292 ns, 10,494 failing endpoints of 283,488 | READ | `vectors/prov/timing-e67967d.txt` | that file |
| P6 | The clock e67967d achieved is the one its slack allows at 10 ns: 1000 / (10 + 0.649) = 93.9 MHz | COMPUTED | P3, P5: 1000 / 10.649 = 93.905 | arithmetic |
| P7 | l-r1's image carries no commit: its "User Added Key Value Pairs" read `<empty>`, and its "Generated By" holds v++'s command line, with the clock asked and the build folder's paths | READ | `<repos>/AOTPU/Data/runs/2026-11-30-r7/box/box-back-r1/l-r1/out/undertone_hw.xclbin.info`, lines 362 to 386 | that file |
| P8 | The manifest's check ran on round 3's card day (2026-11-25), twice, and its control once; the card-day scripts of rounds 4 to 7 do not call it, and no ledger of those rounds records a run | READ | `hw/card/box_card.sh`, `hw/card/box_card20.sh`; `hw/e0c/box_e0.sh`, `hw/e1c/box_e1.sh`, `hw/lrnc/box_lrnc.sh`, `hw/e2c/box_e2.sh`; round 3's ledger, `lead.md`, lines 565 and 591; a search of every round's ledger for `manifest.py check`, `OK manifest` and `MANIFEST-HASH` | a record of a run in rounds 4 to 7 |
| P9 | f437835's clean tree hashes to 1c2e183a...; the box's manifests of its images say 7f90d5e9..., Python's bytecode having been written into the tree they hashed | READ | [build.md](build.md), B26; `hw/manifest.py`, `tree_hash`'s docstring | B26's command |
| P10 | The recorded manifests of l-r1 (9bd2915, tree 8540f581...), e67967d (cc0f495a...) and 9bf71d7 (1fde0843...) each carry the tree of their commit's `git archive` of rtl/, hw/ and spec/, by the rule recomputed in the test; d-split-full's (f437835, 7f90d5e9...) does not, the commit's tree beginning 1c2e183a | MEASURED | `python -m pytest -q -p no:cacheprovider tests/test_prov_tree.py`, on this desktop, 2026-12-02 | that command on another clone |
| P11 | Every gate test and control of sections 4 and 5 passes, each control's functions catching exactly as section 5 says | MEASURED | `python -m pytest -v -s -p no:cacheprovider tests/test_prov_manifest.py tests/test_prov_tree.py`, on this desktop, 2026-12-02; each control prints its verdicts | that command |
| P12 | *The lead's, round 8's close (2026-12-03).* On the card day of 2026-12-03 the box's scripts ran `check --commit 174246a8...` and `control` on `l-r8a`'s image (cd0a6078...0f04) and its manifest before each of the four forms, E3's short and full by `box_e3.sh` and E1F's short and full by `box_e1f.sh`: each `OK manifest` and `CONTROL-DETECTED`; the first form's control refused a planted hash, MANIFEST-HASH, and a planted clock of 101, MANIFEST-CLOCK, and accepted the true manifest | READ | the round's ledger, `lead.md`, 2026-12-03 08:16, 08:30 and 08:36; the E3 forms' `manifest-check.txt` in the copied-back run folders; [CARD-r8.md](../studies/CARD-r8.md) | that record |
