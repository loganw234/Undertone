# Round 7: drift in the fabric, stage E2 on the card

Drafted by the lead on 2026-11-30, after round 6's push, on Logan's word. Asked "Where do you think round 7 should push?", the lead recommended stage E2 on the card, with the learner adapting in the fabric while the pulse drifts, as the first real addition built through round 6's pipeline. His answer: "Sounds good, draft it for E2". **This is the third draft.** The first went past a verifier pass on Sonnet, VR7P; the second, which answered it, past a narrow pass, VR7N. What each found and how each point is answered are near the end. This draft goes to him with its questions.

## What binds it

- **The design:** `docs/studies/D0-rough-design.md`, approved by Logan on 2026-11-21. Its section 2 names two authorities: the model for the fabric, and `stats/` for sensitivity. Its section 8 names stage E2: "Mid-run, the pulse shape or the noise colour changes ... *Shows:* whether adaptation recovers events the frozen model misses, at an equal false-alarm rate."
- **His words,** in the ROADMAP's "Logan's words, as given": the two of 2026-11-30 that open this draft, and the round 6 plan's word keeping the clock at 100 MHz, "Leave 100MHz as the goal clock for now" (2026-11-27).
- **The model is the authority for the fabric.** A learner that forgets is written in the model first and held there before any RTL is written, as round 5's learner was (`docs/model/lrn-b.md`).
- **Each card result is bit identity on one card, in s16x1, at its image's own clock** (CLAUDE.md). Sensitivity on the card is a software result read back from the card's records, and adds nothing to what software says.
- **Any change to the RTL, the host or the definition is held to the model word for word.** Every bench, test and mutant passes, and any that must change is named and ruled first.
- **Only the lead touches the box and the card.** Every run of ten minutes or more is booked. CLAUDE.md's traps bind as written, 19 to 30 above all.
- **The lead's reading of "draft it for E2":**
  - stage E2's drift, round 4's change of pulse from `e0` to `e1` (`docs/model/e2l.md`), run on the card with the learner in the fabric making the sets;
  - its comparisons by D0 section 8's rules, at an equal false-alarm rate;
  - its result, like every card result, bit identity first. The sensitivity figures are the model's, read back from the card's records.

## What rounds 4 to 6 leave

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| L1 | Stage E2 in software passed: on 100,000 held-out injections of `e1` at a false-alarm rate of 0.01, the frozen model (E0's filter for `e0`) found 0.12339 of them, the adaptive model's g = 8 0.48796 and the reset model's g = 8 0.48054, a gain over the frozen model of +0.36457 and +0.35715. The adaptive reached the e1 filter's figure, 0.5002, within the tolerance; the reset did not, at 6.26 standard errors below it | READ | `docs/studies/E2-software.md`, "The result" | that record |
| L2 | E2's learners are software, `learn/adaptive.py`: `Window` keeps the 8 most recent blocks of training and `Resetting` every block since its last reset, resetting every 8 blocks (before blocks 4 and 12). Each refits the difference of the two class means after every block, and its set is committed at the block's end itself: sixteen swaps in one stream | READ | `docs/model/e2l.md`, "The five models"; `tests/test_e2l_drift.py` | those files |
| L3 | E2's stream: 16 training blocks of 128 trials, 16,384 frames each, `e0` in blocks 0 to 7 and `e1` from block 8, the change at frame 131,072 and training's end at A = 262,144. Then calibration from A with no injection, and a test stretch of `e1` trials. The full run is 25,862,144 frames and 102,048 truth records; the short form, in the gate, 1,286,144 frames and 6,048 | READ | `docs/model/e2l.md`, "The experiment" | that file |
| L4 | The fabric's learner, round 5's phase B, is the same rule: an update makes D = S1 n0 - S0 n1 from its sums and counts, quantised and packed as `learn.handover.candidate_blob` makes a set. **It does not forget:** its sums hold every window taken since the learner was made, and "stage E2's adaptive and reset models have no form here" | READ | `docs/model/lrn-b.md`, "The update" and limit 5; `model/learner.py` | that file |
| L5 | `lrn_clear` clears a latched refusal code, not the sums. A kernel reset (`krn_reset`) clears every learner register, the sums and counts among them, and no learner state can be written through the port. So learning cannot carry from one run into the next | READ | `docs/host/lrn-c.md`, the learner's calls; `docs/rtl/krnl-learn.md`; `docs/host/host.md` | those files |
| L6 | A learned set cannot be read back: the shadow and the learner's sums are write-only or internal. A set is seen only through the score records after its commit | READ | `docs/rtl/learn.md`; `docs/rtl/core.md`; `spec/undertone.toml`, `shadow_begin` and `shadow_data` | those files |
| L7 | The fabric commits no earlier than F = 256 frames after an update is named (`update_frames`); the RTL refuses a build with F below 1. The model allows F = 0, and with it the learner's flow is E1's hand-over in software exactly. At 128 taps an update finishes in 2,699 clocks under s16x1, against a budget of 5,100 in F - 1 frames. The update is made from the sums as they stand at u, every window judged there included, and its pass reads a copy of them. E2's software commits at the block's end itself | READ | `docs/rtl/learn.md`, row L13, section 2.3 and its measurement; `rtl/learn/learn.sv`; `docs/model/lrn-b.md`, "The update" | those files |
| L8 | The injector holds `e0` alone, as a table of 64 samples, and refuses any other pulse id as PULSE_UNKNOWN; its store of pending pulses keeps no pulse id. The definition and its generated package already carry `e1` (`PULSE_E1_ID` 1, 64 samples). Teaching the injector `e1` is named a later round's work | READ | `rtl/inject/inject.sv`; `spec/undertone_pkg.sv`; `docs/rtl/source.md`, limit 7 | those files |
| L9 | One run's records fit one segment of HBM up to about 8.4 million frames (8,388,484, COMPUTED in round 4's plan). The longest run so far is LRN-C's rich, 7,340,032 frames. E0's and E1's card days ran their streams in pieces of 6.4 million frames, each piece's seed and schedule moved to its first frame, records 0 to 61 of a piece differing from the unbroken stream's | READ | round 4's plan, L5 to L7; `docs/host/lrn-c.md`; `docs/host/e0c.md` | those files |
| L10 | The learner's block is 0xD00 to 0xE00, 64 words. Its 13 registers take 0xD00 to 0xD4F; 0xD50 to 0xDFC, 44 words, are free, read 0, and a write there latches REGISTER_ACCESS. The sums and their copy are 12,288 bits each under s16x1 and 43,008 under s24x3 | READ | `spec/undertone.toml`; `docs/rtl/learn.md` | those files |
| L11 | **A change to the definition makes records stale by name:** E1's full run (E1-RECORD-STALE), E2's (E2-RECORD-STALE), E3's (E3-RECORD-STALE), the premise (E0C-PREMISE-STALE), and the card records of LRN-C and of round 6 (LRN-C-CARD-STALE, R6-CARD-STALE). E0C's and E1C's card records are stale already. Each such skip is counted on the gate's verdict line | READ | the tests named, each a `*_STALE` name; `CLAUDE.md`, trap 18 | the gate |
| L12 | Those software runs took:<br>- **E1:** six parts at once, 10 min 39 s and then 8 min 59 s end to end, a part nine to eleven minutes of one core.<br>- **E2's full part:** 7 min 44 s, and 10 min 26 s when made again in round 5.<br>- **Round 4's runs under `e1`:** E1's six parts, E2's full part and the premise, 7 to 8 minutes each.<br>- **E3's four stations:** 8 min 34 s to 8 min 42 s, from recordings that are not in the tree | READ | `docs/studies/E1-software.md`, E7; `docs/studies/E2-software.md`, G10; `docs/VALIDATION.md`, round 4's three runs under `e1`; `docs/studies/E3-software.md` | another run |
| L13 | The host refuses an image built under another definition (IMAGE_SPEC). So a change to the definition needs a new image before any card day | READ | round 4's plan; `docs/VALIDATION.md` | the library |
| L14 | Round 6's build: a placement-only trial judged at about 2 h into a link; `--from-step` routes a passing placement without placing it again; an incremental link of a small change took 3 h 13 min 28 s against a full link's 4 h 00 min 29 s, all the saving in routing. The round's image is built with `--floorplan split`; the default is still `learn` | READ | `docs/rtl/build.md`, B24 to B28; `docs/rtl/krnl.md`, K40 to K42 | another link |
| L15 | On the card, with the device kept open, a generation of 1,280,128 frames took 427.9 ms on the round 6 image: the card's run 256.0 ms, the start 81.6, the records 69.8 | READ | `docs/studies/CARD-r6.md`, CR7 and CR8 | another card day |
| L16 | **The host cannot place an operation at an exact index.** LRN-C works out, for each operation, a window of next indexes inside which the model's outcome is the same, and its judge requires each operation's bracket inside its window. A commit named before u + F is refused, and one named after its index has passed is refused SWAP_INDEX | READ | `docs/host/lrn-c.md`, section 3 and its judge; `docs/model/lrn-b.md`, "The shadow and the commit" | those files |
| L17 | **E1's card day cut its held-out stretch on a grid of 64 frames from A,** so that no read's window and no test pulse crosses a piece's bound, each read at local 64 q' + 63 where the delay line holds the piece's own samples. A gate holds that each piece's reads equal the continuous stream's | READ | `hw/e1c/cut.py`'s docstring; `tests/test_e1c_replay.py`, `test_gate_replay__e1c_pieces_read_every_held_out_record_as_the_continuous_stream_does` | those files |
| L18 | **The fabric's set can be shown though it cannot be read:** after a commit, a stretch that puts each tap of each channel alone into a score makes every coefficient a score word. RTL-L's benches were held so | READ | `docs/model/lrn-b.md`, "How the fabric will be held to this", item 1 | that file |
| L19 | `e1`'s last sample is 0, as `e0`'s is. So the fault `source.md`'s limit 7 names, a pulse left one sample early, stays unseen with `e1` too; a pulse whose last sample is not 0 would show it | READ | `spec/undertone_pkg.sv`, `PULSE_E1_SAMPLE_63`; `docs/rtl/source.md`, limit 7 | those files |

## What the evidence says

- **E2 on the card needs a learner that forgets.** The fabric's learner never drops a window (L4), so after the pulse changes its sums are still dominated by `e0`. Without forgetting, the card could run only E2's frozen and e1 filter models, which are host-loaded sets and show nothing of adaptation.
- **E2's reset model is within reach; its adaptive model is larger.** A reset of the sums at an index the host names gives `Resetting`'s learner (L2). `Window` needs the sums of each of the last 8 blocks kept apart, eight times the sums' storage (L10), or a subtraction of the oldest block, which E2L names "another implementation" (`docs/model/e2l.md`, limit 14).
- **In E2's layout the reset falls on the same index as an update.** Each block's last label-1 window is judged at the next block's first frame, which is the update's u, and `Resetting` resets before blocks 4 and 12, at that same u. The update is made from the sums at u, those windows included, and its pass reads a copy of them (L7). So **the reset must clear the sums and counts after the update has taken them, and must leave the copy alone**; and a reset named while that update runs must be taken, not refused.
- **The fabric's E2 is not round 4's run.** Its commits land at least 256 frames after each update (L7), where E2's software commits at the block's end. So its figures are a new software run, the model's, which the card then matches word for word. That run is the authority for the fabric's E2; L1 is not. And its held-out stretch must start after the last commit: E2 reads from A + 63, but under the fabric's schedule the records from A + 63 to the last commit are under the set before it.
- **The host places each operation inside a window, not at an index** (L16). E2's run has sixteen updates, sixteen commits and two resets. Each needs its window worked out as LRN-C's were, the reset's rule among them.
- **The full run must go in pieces, and only the first can learn** (L5, L9). All of E2's learning is in its first 262,144 frames (L3). So the first piece holds the learner, its sixteen updates and commits and two resets, and the start of the held-out stretch. The later pieces run under a set the host loads: the model's final set.
  - The pieces are cut as E1's card day cut its stretch, on a grid of 64 from the held-out stretch's start, each piece's reads held equal to the continuous stream's (L17), and the software run read in the same pieces.
  - That the fabric's final set is the model's must be shown, not only left uncontradicted: the first piece's records after the last commit agree with many sets. **A probe stretch after the last commit** puts each coefficient into a score word (L18), as RTL-L's benches did.
- **A definition change is needed for the reset alone.** The reset needs a register and its refusals in the definition, which makes every record of L11 stale and needs a new image (L13). `e1` is already declared (L8), so the injector needs RTL, not a definition change. A capability naming the injector's pulses would add nothing once the definition changes: an image from an earlier definition is refused anyway (L13).
  - **There is one way with no definition change:** a kernel reset between pieces clears the learner (L5). Pieces cut at the blocks where `Resetting` resets, before blocks 4 and 12, give its resets with no new register. The cost: each piece restarts the delay line and the source, a seam of 62 records in the training stretch; and the detector's set at a piece's start must be the model's, loaded by the host, since the fabric's cannot be carried over.
- **The new addition is small, and the build was made for it.** Two blocks change, the injector and the learner. Round 6's check for a new block, its placement-only trial and its incremental link (L14) get their first real use.
- **One fault stays unseen** (L19): `e1` ends in 0, as `e0` does, so a pulse left one sample early is invisible with either. Showing it would need a test pulse whose last sample is not 0, another definition change. The round states it as a limit.

## What round 7 could be

**A. The learner that forgets, in the model first.** A parcel, LRN-D, in `model/`, `learn/` for its tests' comparisons, `docs/model/` and `tests/`.
- **A host operation that resets the learner's sums,** named at an index as `update` is. The plan's reading, for its design to make exact and the lead to rule:
  - at the moment the core's next index is that index and every window judged there has been judged, an update made there first takes the sums, and then the sums and counts are cleared;
  - a window judged at a later index goes into the new sums;
  - the copy an update's pass reads is left alone, so a reset named while an update runs is taken. In the fabric the copy pass reads the sums a tap a clock from 1 to 2 clocks after the update's edge, and the counts are taken at that edge (`docs/rtl/learn.md`, section 2.3), so the sums are cleared only after the copy pass has read them. RTL-E's design says how;
  - its refusals are the design's: an index already passed, a reset already named and not yet made.
- **It is held to `learn.adaptive.Resetting`** word for word, as LRN-B's learner is held to the trainer, under both profiles. Two things are held:
  - given the same windows and the same resets, the learner's set at each update equals `Resetting`'s hand-over;
  - **the learner's own windows in E2's stream,** taken or skipped under START, BUSY and FULL at frame 0 and at every block's seam, are `Resetting`'s per block.
- **The adaptive model, `Window`, only if question 1 says so.** Its design would say how the fabric holds each block's sums, and what it costs.
- **Truth isolation restated as round 5 did:** no path from a truth record to an output record but through a set the learner makes and a commit the host names. A reset is one more host operation on that path.

**B. The definition, if question 2 takes it.** The lead's, from LRN-D's ruled design:
- the reset's register, from the learner block's free words (L10), its count or status bit, and any refusal name its design adds;
- a capability naming the injector's pulses only if question 3 takes it;
- then `python tools/gen_spec.py` and its three generated copies, committed together.

**Then the stale records are made again under it, by the lead, booked:**
- E1's six parts, E2's full part and the premise;
- E3's four stations, if their recordings are still on disk (read first, in wave 0).
That is twelve jobs of 7 to 11 minutes (T5). The two card records go stale and are made again on the round's card day (F).

**C. E2 for the fabric, in software.** A parcel, E2F, with LRN-D or after it, in `tests/` and `docs/model/`:
- **E2's experiment cast for the fabric's learner.**
  - The same pulses, the same training blocks and the same five rules of D0 section 8, with the same judge's functions.
  - The learner is the model's learner with the reset (A), run by `model.run.learning`. Its schedule: an update at each block's end, a commit F frames later, and a reset with the update before blocks 4 and 12, as `Resetting`'s are.
  - **The held-out stretch starts after the last commit and its probe stretch,** not at A. That changes the layout, so its injection sets are new, hashed and committed before any run, as rule 1 requires.
- **Each operation's window,** worked out as LRN-C's were (L16): sixteen updates, sixteen commits and two resets, the reset's rule among them.
- **The model named before the run,** as E2's were: the reset learner's last snapshot, by question 1.
- **A short form in the gate and a full run, the lead's.** Its result is a new sensitivity result in software, for the learner the fabric will hold. Its first-order prediction is made from the pulses' integers before the run, as E2L's was.
- **What the card runs, and what the desktop judges.** This is the parcel's design, ruled:
  - the short form as one run;
  - the full run in pieces under L9's bound, cut on a grid of 64 as E1C's were, each piece's reads held equal to the continuous stream's (L17);
  - the first piece with the learner, its operations, and a probe stretch after the last commit that shows its set (L18); the rest under the model's final set loaded by the host;
  - the frozen and e1 filter models as host-loaded runs of the same pieces, by question 4.

**D. The RTL.** A parcel, RTL-E, in `rtl/`, `rtl/tb/benches.toml`, `docs/rtl/` and `tests/`. It is held to the model word for word under both profiles:
- **the injector holding `e1`:** its table of pulses by id, the pending store keeping each pulse's id, and PULSE_UNKNOWN only for a pulse the definition does not declare or the build does not hold. The fault of `source.md`'s limit 7 stays unseen with `e1` (L19), and the doc states it as a limit;
- **the learner's reset:** the sums and counts cleared at the named index, after any update made there has taken them, and the copy left alone (A), within the time its design gives;
- **the kernel's register for it,** wired as round 5's learner registers were;
- new mutants, each planting a fault the change could bring: the wrong pulse at an index, a reset a frame late, a reset that leaves a count, a window judged across a reset into the wrong sums.

**E. The host and the card's cases.** A parcel, E2C, in `host/`, `hw/e2c/`, `docs/host/` and `tests/`:
- the library's call for the reset, refused as the learner's other calls are, and its script operation in `host.run_case`;
- the card's E2 cases from C's design, the model's expectations made on the desktop before the card runs, and a judge as E0C's and LRN-C's are:
  - each run's records against the model's, block by block;
  - each operation's outcome against the model's, its bracket inside its window (C);
  - the learner's registers at the end, and the probe stretch's coefficients;
  - then E2's own judge on the card's records;
- a box script for the day, on round 6's pattern.

**F. The build and the card.** The lead's, on the box and the card, booked:
- **the check for a new block** (`hw/ooc.sh`) on the changed injector and learner, its first run on the box (round 6's item 3);
- **a placement-only trial** with the judge live, then a link at 100 MHz with `--floorplan split`. It is incremental from round 6's routed checkpoint if v++ takes it; the definition's change touches every block that reads its constants, which is measured;
- **`--floorplan split` made the default** in `hw/build.sh`, with BLD's tests restated, if question 5 takes it;
- **the card day:** E2 on the card; LRN-C's four runs and E0's ten timed generations on the new image, which make the two stale card records again; the from-step image's question left as round 6 left it.

*Shows:* bit identity of an adaptive run in the fabric, the learner forgetting and making sets while the pulse changes. And the fabric's E2 in software, a sensitivity result for that learner. *Does not show:* a sensitivity fact on the card that software does not hold; the adaptive model, unless question 1 takes it; drift of the noise's colour, the other half of D0's E2.

**Not in this round:**
- a clock above 100 MHz (his word of 2026-11-27);
- s24x3 on the card;
- the Fetch's 52 ms;
- a drift of the noise's colour;
- E2's five models all on the card by host-loaded sets alone, which would show nothing of adaptation.

**Recommended: A and RTL-E's injector part first, in parallel; B when LRN-D's design is ruled; then C, D's learner part and E; then F.**

## The waves

| wave | what | whose | waits for |
|---|---|---|---|
| 0 | `r7` cut; where E3's recordings are, read; the box's /data and the round 6 checkpoint, read | the lead | approval |
| 1 | LRN-D's design and build; RTL-E's design, its injector part built | parcels | wave 0 |
| 2 | the definition (B), and the stale software records made again | the lead | LRN-D's design ruled; RTL-E's injector design ruled |
| 3 | E2F's design and build, its full run the lead's; RTL-E's learner part; E2C's design and build | parcels; the lead | wave 2 |
| 4 | the check for a new block, the placement-only trial, the link | the lead | RTL-E merged |
| 5 | the card day | the lead | the image; E2C merged; a card booking |
| 6 | the round's close | the lead | wave 5 |

## What the round is for

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| W1 | The model's learner, given the same windows and resets, makes `learn.adaptive.Resetting`'s hand-over at every update; and in E2's stream its own windows, at frame 0 and every block's seam, are `Resetting`'s per block; under both profiles, in the gate's first size | DECISION | track A | LRN-D's tests |
| W2 | The fabric's E2 runs in software, its five rules held, its named model judged, its result committed with its commands | DECISION | track C | E2F's run |
| W3 | The reset learner in the fabric recovers events the frozen model misses, in software, by about E2's reset model's gain, 0.36 of the injections | BELIEVED | L1, L2; the reset learner is `Resetting`'s rule, its commits later by F | E2F's full run |
| W4 | The RTL's injector and learner are the model's word for word under both profiles, every bench passing and every new mutant failing as named, in the gate's second size | DECISION | track D | RTL-E's benches |
| W5 | An image of the changed kernel closes at 100 MHz with the split floorplan, its placement judged before routing | BELIEVED | L14: round 6's image closed at +0.028 ns; the change is two blocks | the link |
| W6 | On the card, E2's runs are the model's word for word: the short form in one run, and the full run's pieces, the first with the learner making its sets. The learner's operations, its registers and the probe stretch's coefficients are the model's | BELIEVED | each card day so far; L9, L18 | the card day |
| W7 | On the new image, LRN-C's four runs and E0's ten timed generations are the model's word for word, and the two card records stale under the new definition are made again | BELIEVED | round 6's card day | the card day |
| W8 | Nothing earlier breaks: both sizes of the gate pass at the round's tip, every stale record of L11 made again or skipped by name and stated | DECISION | each round so far | the gate |
| W9 | The incremental link's time is measured against round 6's full link, on a change with a definition's constants in it | DECISION | L14 | that link |

## Other figures

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| T1 | The sums' reset in the fabric clears 12,288 bits of sums under s16x1, and 43,008 under s24x3, with the two counts; the copy is left to the update that reads it. How many clocks it takes, and whether a window can be judged meanwhile, is RTL-E's design | COMPUTED | L10 | RTL-E's design |
| T2 | A Window learner of 8 blocks in the fabric would hold 8 x 12,288 bits of block sums under s16x1, about 98 kbit, and 8 x 43,008 under s24x3, about 344 kbit: 7 x 12,288 = 86,016 and 7 x 43,008 = 301,056 more than today's one set of sums, with the counts | COMPUTED | L10 | LRN-D's design, if question 1 takes it |
| T3 | E2's full run on the card is four pieces: 25,862,144 / 8,388,484 is about 3.08. Four pieces of about 6.47 million frames each sit below the longest run made, 7,340,032; at E0's and E1's 6.4 million a piece it would be five | COMPUTED | L3, L9 | E2F's design |
| T4 | The card's time for E2 is seconds: 25,862,144 frames at about 200 ns a frame is about 5.2 s of card runs, the host's work a piece apart | COMPUTED | L3; L15's 256.0 ms for 1,280,128 frames | the card day |
| T5 | The stale software records are twelve jobs of 7 to 11 minutes: E1's six parts, E2's full part, the premise and E3's four stations. One after another that is about 84 to 132 minutes. Side by side, as E1's six parts ran, it is the longest job's time and more, as the desktop's other work allows. Without E3's recordings, eight jobs. The card records take a card day | ESTIMATE | L12: 12 x 7 = 84, 12 x 11 = 132 | the runs |
| T6 | The round's box time is a placement-only trial of about 2 h and a link of 3 to 4 h, one at a time at nice 19, beside an out-of-context check of about 11 minutes | ESTIMATE | L14; round 6's runs | the round |
| T7 | The round takes four to six days by the clock, bounded by the definition's change and the box | ESTIMATE | round 6's four days; T5, T6 | the round |

## How the round is held

As round 6, with what it taught:
- **Parcels and verifiers named in every dispatch.** Round 6's were parcels on Opus and verifiers on Sonnet; question 6 asks again, since his word on models has been given round by round.
- **The box's first live run of new code finds faults the desktop cannot.** BLD-2 and HOSTP-2 came from round 6's first runs on the box. So each parcel's code that runs on the box runs there before the card day, and a fix comes back to its parcel with a test.
- **A verifier's plants include an assertion taken out of a test,** the kind that was missed in rounds 4, 5 and 6.
- **Every start on the box is one `nohup setsid` command in its own ssh** (trap 26). Ledger headings are copied from `date`.

## What this plan does not settle

- **The reset's exact semantics,** inside the plan's reading (A): its refusals, its order against an update at the same index, and its time in the fabric. LRN-D's design, ruled.
- **Each operation's window** (L16), the reset's rule among them; **where the held-out stretch starts** after the last commit and the probe; **how the pieces are cut** (L17); and how long the probe stretch is. E2F's design, ruled.
- **Whether the incremental link takes a reference whose definition differs.** Measured in F.
- **Whether E3's recordings are still on disk.** Read in wave 0. If they are not, E3 stays stale by name, and the round says so.

## Questions for Logan

1. **Which of E2's learners goes into the fabric, and which is reported?** *(Recommended)* The reset learner alone: one operation that clears the sums at a named index, the smallest change. Its last snapshot is named before the run, as E2's reset model's was. Or the reset and the adaptive window both: the window is E2's model that reached the e1 filter's figure, and needs about 86 kbit more under s16x1 (T2).
2. **The definition's change.** *(Recommended)* One register for the reset, in the learner's free words.
   - Then E1, E2, the premise and E3, if its recordings are on disk, are made again by the lead: twelve jobs of 7 to 11 minutes (T5).
   - The LRN-C and round 6 card records are made again on the card day; E0C's and E1C's stay stale by name.
   - Or no change to the definition: the learner reset by a kernel reset between pieces cut before blocks 4 and 12. The cost: a seam of 62 records in the training stretch at each cut, and the detector's set at each piece's start loaded by the host from the model, not carried by the fabric.
3. **A capability naming the injector's pulses.** *(Recommended)* None: an image of an earlier definition is refused anyway (L13), so it would add nothing the definition's hash does not. Or one, in the same change.
4. **E2 on the card.** *(Recommended)* The short form in one run and the full run in four pieces. The frozen and e1 filter models run on the card too, as host-loaded sets of the same pieces, so that E2's verdict on the card rests on card records alone, at a few seconds of card time a piece. Or the frozen and e1 filter models from the model's own run. Or the short form alone.
5. **The build's default floorplan.** *(Recommended)* Made the split, the round 6 image's (K42), with BLD's tests restated. Or left at `learn`, with the round's image built by option as round 6's was.
6. **Models.** *(Recommended)* Parcels on Opus and verifiers on Sonnet, named in every dispatch, as round 6. His word on models has been given round by round, so it is asked again.
7. **Card and box time.** *(Recommended)* The card day in a weekday daytime window booked with cft-fp256's lead: outside their nightly card (S001, 18:00 to 07:45) and their preflight, as this morning's B0495 (07:50 to 09:30) was (the TimeSheet, read 2026-11-30). Box links at nice 19, on our own shared bookings in their windows. Or weekend box work only on both leads' word, as round 6's was.

## The verifier's pass, answered

**VR7P, on Sonnet,** read the first draft on a sealed clone with four faults the lead planted, and found all four. Its other points on the lead's own text, each answered in this draft:

| its point | the answer |
|---|---|
| L7 said a build with F = 0 is refused; that is the RTL's alone, and the model allows it | L7 restated |
| L15 was labelled MEASURED where it is read from a study | READ |
| T5's 40 minutes had no stated basis | twelve jobs of 7 to 11 minutes, one after another or side by side |
| T1 and track D cleared "the sums and their copy"; the copy feeds the running update's pass | the sums and counts only; the copy left alone |
| the reset and an update fall on the same index in E2's layout, which the draft left as an edge | the plan's reading in A: the update takes the sums first, then the reset clears them; a reset named while the update runs is taken |
| the host places operations in windows, not at indexes, and E2 has 34 of them | L16; each operation's window is E2F's design |
| E2 reads from A + 63, before the fabric's last commit | the held-out stretch starts after the last commit and the probe; new injection sets hashed |
| the pieces' seams, and the software run in the same pieces | L17: cut as E1C's were, each piece's reads held equal to the continuous stream's |
| the set handed to later pieces is only "not contradicted" | L18: a probe stretch after the last commit shows it |
| `e1` ends in 0 too, so the limit-7 fault cannot be made visible | L19; stated as a limit |
| the capability is not required, and question 2's alternative was false: a kernel reset per piece forgets with no new register | the definition's need is the reset alone (question 2); its real alternative is put; the capability is question 3, recommended against |
| question 1's "98 kbit more" overstated the extra | 86 kbit more (T2); the window alone dropped |
| the learner's own windows at the block seams were not said to be tested | W1 and track A hold them |
| the frozen and e1 filter models' source, and the named model, were decided in the draft | questions 1 and 4 |
| the question on card and box time should name the holder and the window | named, question 7 |

**VR7N, on Sonnet,** read the second draft's changes on a sealed clone with two faults the lead planted, and found both. Its other points, each answered in this draft:

| its point | the answer |
|---|---|
| T5 gave 85 to 130 minutes where its basis computes 84 to 132 | 84 to 132 |
| L12 joined two sources' figures for E1 and cited neither one's | each source's figure, with its row |
| the reset's reading left the copy pass to RTL-E without saying the sums must outlast it | track A says so, from `docs/rtl/learn.md` section 2.3 |
| question 7's booking names had no source in the tree | the TimeSheet, read that day |

This third draft went past no verifier.

## Logan's word (2026-11-30, verbatim)

The lead had put the seven questions to him, each with its recommendation, as one question: "Approve round 7's plan with every recommendation?", with the plan's file sent to him.

> Approved

*The lead's reading.* Round 7 runs as this plan has it, each question answered as recommended:

1. **The reset learner alone** goes into the fabric. Its last snapshot is the reported model, named before the run. The adaptive window is not built.
2. **One register for the reset** in the definition, in the learner block's free words. The lead makes the stale records again: E1, E2, the premise, and E3 if its recordings are on disk. The LRN-C and round 6 card records are made again on the card day; E0C's and E1C's stay stale by name.
3. **No capability** naming the injector's pulses.
4. **E2 on the card:** the short form in one run, and the full run in four pieces, the first with the learner and a probe stretch. The frozen and e1 filter models run on the card as host-loaded sets of the same pieces.
5. **The build's default floorplan** is made the split, with BLD's tests restated.
6. **Parcels on Opus and verifiers on Sonnet,** named in every dispatch.
7. **The card day** is in a weekday daytime window booked with cft-fp256's lead. Box links run at nice 19 on our own shared bookings in their windows.

The waves run as written above. His word is not leave to push.
