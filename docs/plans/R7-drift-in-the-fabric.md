# Round 7: drift in the fabric, stage E2 on the card

Drafted by the lead on 2026-11-30, after round 6's push, on Logan's word. Asked "Where do you think round 7 should push?", the lead recommended stage E2 on the card, with the learner adapting in the fabric while the pulse drifts, as the first real addition built through round 6's pipeline. His answer: "Sounds good, draft it for E2". **This is the first draft.** It goes past a verifier pass on Sonnet before it goes to him with its questions.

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
| L7 | The fabric commits no earlier than F = 256 frames after an update is named (`update_frames`), and a build with F = 0 is refused. At 128 taps an update finishes in 2,699 clocks under s16x1, against a budget of 5,100 in F - 1 frames. E2's software commits at the block's end itself | READ | `docs/rtl/learn.md`, row L13 and its measurement; `docs/model/lrn-b.md` | those files |
| L8 | The injector holds `e0` alone, as a table of 64 samples, and refuses any other pulse id as PULSE_UNKNOWN; its store of pending pulses keeps no pulse id. The definition and its generated package already carry `e1` (`PULSE_E1_ID` 1, 64 samples). Teaching the injector `e1` is named a later round's work | READ | `rtl/inject/inject.sv`; `spec/undertone_pkg.sv`; `docs/rtl/source.md`, limit 7 | those files |
| L9 | One run's records fit one segment of HBM up to about 8.4 million frames (8,388,484, COMPUTED in round 4's plan). The longest run so far is LRN-C's rich, 7,340,032 frames. E0's and E1's card days ran their streams in pieces of 6.4 million frames, each piece's seed and schedule moved to its first frame, records 0 to 61 of a piece differing from the unbroken stream's | READ | round 4's plan, L5 to L7; `docs/host/lrn-c.md`; `docs/host/e0c.md` | those files |
| L10 | The learner's block is 0xD00 to 0xE00, 64 words. Its 13 registers take 0xD00 to 0xD4F; 0xD50 to 0xDFC, 44 words, are free, read 0, and a write there latches REGISTER_ACCESS. The sums and their copy are 12,288 bits each under s16x1 and 43,008 under s24x3 | READ | `spec/undertone.toml`; `docs/rtl/learn.md` | those files |
| L11 | **A change to the definition makes records stale by name:** E1's full run (E1-RECORD-STALE), E2's (E2-RECORD-STALE), E3's (E3-RECORD-STALE), the premise (E0C-PREMISE-STALE), and the card records of LRN-C and of round 6 (LRN-C-CARD-STALE, R6-CARD-STALE). E0C's and E1C's card records are stale already. Each such skip is counted on the gate's verdict line | READ | the tests named, each a `*_STALE` name; `CLAUDE.md`, trap 18 | the gate |
| L12 | Those software runs took: E1's six parts at once, 7 to 11 minutes a part; E2's full part 7 min 44 s, and 10 min 26 s when made again in round 5; the premise 7 to 8 minutes; E3's four stations 8 min 34 s to 8 min 42 s, from recordings that are not in the tree | READ | `docs/studies/E1-software.md`; `docs/studies/E2-software.md`, G10; `docs/VALIDATION.md`, round 4; `docs/studies/E3-software.md` | another run |
| L13 | The host refuses an image built under another definition (IMAGE_SPEC). So a change to the definition needs a new image before any card day | READ | round 4's plan; `docs/VALIDATION.md` | the library |
| L14 | Round 6's build: a placement-only trial judged at about 2 h into a link; `--from-step` routes a passing placement without placing it again; an incremental link of a small change took 3 h 13 min 28 s against a full link's 4 h 00 min 29 s, all the saving in routing. The round's image is built with `--floorplan split`; the default is still `learn` | READ | `docs/rtl/build.md`, B24 to B28; `docs/rtl/krnl.md`, K40 to K42 | another link |
| L15 | On the card, with the device kept open, a generation of 1,280,128 frames took 427.9 ms on the round 6 image: the card's run 256.0 ms, the start 81.6, the records 69.8 | MEASURED | `docs/studies/CARD-r6.md`, CR7 and CR8 | another card day |

## What the evidence says

- **E2 on the card needs a learner that forgets.** The fabric's learner never drops a window (L4), so after the pulse changes its sums are still dominated by `e0`. Without forgetting, the card could run only E2's frozen and e1 filter models, which are host-loaded sets and show nothing of adaptation.
- **E2's reset model is within reach; its adaptive model is larger.** A reset of the sums at an index the host names gives `Resetting`'s learner (L2). `Window` needs the sums of each of the last 8 blocks kept apart, eight times the sums' storage (L10), or a subtraction of the oldest block, which E2L names "another implementation" (`docs/model/e2l.md`, limit 14).
- **The fabric's E2 is not round 4's run.** Its commits land at least 256 frames after each update (L7), where E2's software commits at the block's end. So its figures are a new software run, the model's, which the card then matches word for word. That run is the authority for the fabric's E2; L1 is not.
- **The full run must go in pieces, and only the first can learn** (L5, L9). All of E2's learning is in its first 262,144 frames (L3). So the first piece holds the learner, its sixteen updates and commits, and the start of the held-out stretch. The later pieces run under a set the host loads: the model's final set, which equals the fabric's only if the first piece's records after the last commit are the model's word for word (L6).
- **A definition change is the round's largest fixed cost.** A reset of the sums needs a register and its refusals in the definition. Teaching the injector `e1` is best said in a capability. Either makes every record of L11 stale, and needs a new image (L13).
- **The new addition is small, and the build was made for it.** Two blocks change, the injector and the learner. Round 6's check for a new block, its placement-only trial and its incremental link (L14) get their first real use.

## What round 7 could be

**A. The learner that forgets, in the model first.** A parcel, LRN-D, in `model/`, `learn/` for its tests' comparisons, `docs/model/` and `tests/`.
- **A host operation that resets the learner's sums,** named at an index as `update` is. At the first moment the core's next index is that index, the sums and counts are cleared; a window judged before it is in the old sums, one judged after it in the new. Its refusals are ruled in its design. The likely ones: an update named and not finished; an index already passed.
- **It is held to `learn.adaptive.Resetting`** word for word, as LRN-B's learner is held to the trainer: given the same windows and the same resets, the learner's set at each update equals `Resetting`'s hand-over, under both profiles.
- **The adaptive model, `Window`, only if question 1 says so.** Its design would say how the fabric holds each block's sums, and what it costs.
- **Truth isolation restated as round 5 did:** no path from a truth record to an output record but through a set the learner makes and a commit the host names. A reset is one more host operation on that path.

**B. The definition.** The lead's, from LRN-D's ruled design, and from RTL-E's for the injector:
- the reset's register, from the learner block's free words (L10), its count or status bit, and any refusal name its design adds;
- a capability that says which pulses the injector holds, so the host can refuse a case whose pulse the image does not hold;
- then `python tools/gen_spec.py` and its three generated copies, committed together.

**Then the stale records are made again under it, by the lead, booked:** E1's six parts, E2's full part, the premise, and E3's four stations if their recordings are still on disk (read first, in wave 0). That is about 40 minutes of the desktop at once (L12). The two card records go stale and are made again on the round's card day (F).

**C. E2 for the fabric, in software.** A parcel, E2F, with LRN-D or after it, in `tests/` and `docs/model/`:
- **E2's experiment cast for the fabric's learner:** the same stream, the same injection sets as hashed in round 4 (`vectors/e2l/`), the same five rules of D0 section 8 and the same judge's functions. The learner is the model's learner with the reset (A), run by `model.run.learning`. Its schedule: an update at each block's end, a commit F frames later, and a reset every 8 blocks, as `Resetting`'s are.
- **The model named before the run,** as E2's were: the reset learner's last snapshot.
- **A short form in the gate and a full run, the lead's.** Its result is a new sensitivity result in software, for the learner the fabric will hold. Its first-order prediction is made from the pulses' integers before the run, as E2L's was.
- **What the card runs, and what the desktop judges.** This is the parcel's design, ruled:
  - the short form as one run, 1,286,144 frames;
  - the full run in pieces under L9's bound: the first with the learner, the rest under the model's final set loaded by the host;
  - the frozen and e1 filter models as host-loaded runs of the same pieces, or as the model's own run, by the design's argument.

**D. The RTL.** A parcel, RTL-E, in `rtl/`, `rtl/tb/benches.toml`, `docs/rtl/` and `tests/`. It is held to the model word for word under both profiles:
- **the injector holding `e1`:** its table of pulses by id, the pending store keeping each pulse's id, and PULSE_UNKNOWN only for a pulse the definition does not declare or the build does not hold. It must keep the fault source.md's limit 7 names visible: a pulse left one sample early is unseen while both pulses end in 0;
- **the learner's reset:** the sums, counts and copy cleared at the named index, within the time its design gives;
- **the kernel's register for it,** wired as round 5's learner registers were;
- new mutants, each planting a fault the change could bring: the wrong pulse at an index, a reset a frame late, a reset that leaves a count, a window judged across a reset into the wrong sums.

**E. The host and the card's cases.** A parcel, E2C, in `host/`, `hw/e2c/`, `docs/host/` and `tests/`:
- the library's call for the reset, refused as the learner's other calls are, and its script operation in `host.run_case`;
- the card's E2 cases from C's design, the model's expectations made on the desktop before the card runs, and a judge as E0C's and LRN-C's are: each run's records against the model's, block by block, the learner's operations and registers, then E2's own judge on the card's records;
- a box script for the day, on round 6's pattern.

**F. The build and the card.** The lead's, on the box and the card, booked:
- **the check for a new block** (`hw/ooc.sh`) on the changed injector and learner, its first run on the box (round 6's item 3);
- **a placement-only trial** with the judge live, then a link at 100 MHz with `--floorplan split`. It is incremental from round 6's routed checkpoint if v++ takes it; the definition's change touches every block that reads its constants, which is measured;
- **`--floorplan split` made the default** in `hw/build.sh`, with BLD's tests restated (question 4);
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
| W1 | The model's learner, given the same windows and resets, makes `learn.adaptive.Resetting`'s hand-over at every update, under both profiles, in the gate's first size | DECISION | track A | LRN-D's tests |
| W2 | The fabric's E2 runs in software, its five rules held, its named model judged, its result committed with its commands | DECISION | track C | E2F's run |
| W3 | The reset learner in the fabric recovers events the frozen model misses, in software, by about E2's reset model's gain, 0.36 of the injections | BELIEVED | L1, L2; the reset learner is `Resetting`'s rule, its commits later by F | E2F's full run |
| W4 | The RTL's injector and learner are the model's word for word under both profiles, every bench passing and every new mutant failing as named, in the gate's second size | DECISION | track D | RTL-E's benches |
| W5 | An image of the changed kernel closes at 100 MHz with the split floorplan, its placement judged before routing | BELIEVED | L14: round 6's image closed at +0.028 ns; the change is two blocks | the link |
| W6 | On the card, E2's runs are the model's word for word: the short form in one run, and the full run's pieces, the first with the learner making its sets, the learner's operations and registers the model's | BELIEVED | each card day so far; L9 | the card day |
| W7 | On the new image, LRN-C's four runs and E0's ten timed generations are the model's word for word, and the two card records stale under the new definition are made again | BELIEVED | round 6's card day | the card day |
| W8 | Nothing earlier breaks: both sizes of the gate pass at the round's tip, every stale record of L11 made again or skipped by name and stated | DECISION | each round so far | the gate |
| W9 | The incremental link's time is measured against round 6's full link, on a change with a definition's constants in it | DECISION | L14 | that link |

## Other figures

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| T1 | The sums' reset in the fabric clears 2 x 12,288 bits under s16x1, the sums and their copy, and 2 x 43,008 under s24x3. How many clocks it takes, and whether a window can be judged meanwhile, is RTL-E's design | COMPUTED | L10 | RTL-E's design |
| T2 | A Window learner of 8 blocks in the fabric would hold 8 x 12,288 bits of block sums under s16x1, about 98 kbit, and 8 x 43,008 under s24x3, about 344 kbit | COMPUTED | L10: 8 x 12,288 = 98,304; 8 x 43,008 = 344,064 | LRN-D's design, if question 1 takes it |
| T3 | E2's full run on the card is four pieces at L9's bound: 25,862,144 / 8,388,484 is about 3.1 | COMPUTED | L3, L9 | E2F's design |
| T4 | The card's time for E2 is seconds: 25,862,144 frames at about 200 ns a frame is about 5.2 s of card runs, the host's work a piece apart | COMPUTED | L3; L15's 256.0 ms for 1,280,128 frames | the card day |
| T5 | The stale software records take about 40 minutes of the desktop made again together, and the card records a card day | ESTIMATE | L12 | the runs |
| T6 | The round's box time is a placement-only trial of about 2 h and a link of 3 to 4 h, one at a time at nice 19, beside an out-of-context check of about 11 minutes | ESTIMATE | L14; round 6's runs | the round |
| T7 | The round takes four to six days by the clock, bounded by the definition's change and the box | ESTIMATE | round 6's four days; T5, T6 | the round |

## How the round is held

As round 6, with what it taught:
- **Parcels and verifiers named in every dispatch.** Round 6's were parcels on Opus and verifiers on Sonnet; question 5 asks again.
- **The box's first live run of new code finds faults the desktop cannot.** BLD-2 and HOSTP-2 came from round 6's first runs on the box. So each parcel's code that runs on the box runs there before the card day, and a fix comes back to its parcel with a test.
- **A verifier's plants include an assertion taken out of a test,** the kind that was missed in rounds 4, 5 and 6.
- **Every start on the box is one `nohup setsid` command in its own ssh** (trap 26). Ledger headings are copied from `date`.

## What this plan does not settle

- **The reset's exact semantics:** whether it clears at the named index alone or also drops a window judged in the same frame; its refusals; its time in the fabric. LRN-D's design, ruled.
- **How the full run's later pieces hold the model's set** (L6), and whether the frozen and e1 filter models run on the card or come from the model's own run. E2F's design, ruled.
- **Whether the incremental link takes a reference whose definition differs.** Measured in F.
- **Whether E3's recordings are still on disk.** Read in wave 0. If they are not, E3 stays stale by name, and the round says so.

## Questions for Logan

1. **Which of E2's learners goes into the fabric?** *(Recommended)* The reset learner alone: one operation that clears the sums at a named index, the smallest change, E2's named reset model. Or the reset and the adaptive window both, the window needing about 98 kbit more under s16x1 (T2). Or the window alone.
2. **The definition's change.** *(Recommended)* Yes: a register for the reset in the learner's block, and a capability naming the injector's pulses. Then E1, E2, the premise and E3 (if its recordings are on disk) are made again by the lead, about 40 minutes; the LRN-C and round 6 card records are made again on the card day; E0C's and E1C's stay stale by name. Or no change to the definition, which leaves E2 on the card with nothing that forgets.
3. **The size of E2 on the card.** *(Recommended)* The short form in one run, and the full run in four pieces: the first with the learner, the rest under the model's final set loaded by the host. Or the short form alone.
4. **The build's default floorplan.** *(Recommended)* Made the split, the round 6 image's, with BLD's tests restated. Or left at `learn`.
5. **Models.** *(Recommended)* Parcels on Opus and verifiers on Sonnet, named in every dispatch, as round 6.
6. **Card and box time.** *(Recommended)* The card day in a weekday window booked with cft-fp256's lead, as this morning's was; box links at nice 19 on our own shared bookings in their windows. Or weekend work only on both leads' word, as round 6's.
