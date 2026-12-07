# Round 9: v1.0's two tries, s24x3 and noise-colour drift, and the card records made again

Drafted by the lead on 2026-12-07. On 2026-12-04 the lead asked when to draft round 9's plan, and Logan answered: "That will begin next week on Monday at 6". This morning he wrote: "go ahead and start prepping for todays work beginning at 6, will we likely be able to release a v1 this week?" **This is the third draft.** The first went past a verifier pass on Sonnet, VR9P; the second, which answered it, past a narrow pass, VR9N. What each found, and how each point is answered, are near the end. This draft goes to him with its questions.

## What binds it

- **The design:** `docs/studies/D0-rough-design.md`, approved by Logan on 2026-11-21. Its section 2 names two authorities: the model for the fabric, and `stats/` for sensitivity.
  - Its section 8 names stage E2: "Mid-run, the pulse shape or the noise colour changes. Five models see the same stream: frozen; frozen with only its input scaling updated; adaptive; periodically reset; and the matched filter for the new condition (the whitened one, if the noise colour changed)."
  - Its section 6, the third limit on row D8: for coloured noise the optimal filter whitens first. That is "believed, textbook and uncommitted, like D8 itself, and stage E2's noise-colour change needs it".
- **His words,** in the ROADMAP's "Logan's words, as given":
  - v1.0's scope, 2026-12-01: "Wait for E3, as well as trying the 24-bit three-channel format and drift";
  - the clock, 2026-11-27: "Leave 100MHz as the goal clock for now".
- **The lead's reading of v1.0** (the ROADMAP, open item 3 at round 8's close), his to correct:
  - E3 on the card, E0 to E2 on the card with the fabric's learner, and a row for each of D0's sixteen gates are done;
  - left are a try on the card of s24x3, a try of noise-colour drift, the nine card records made again under the final definition, and `--require-all` passing;
  - "trying" is a run made and recorded whatever it finds, not a pass required. 200 MHz and "any given input" stay outside v1.0.
- **The model is the authority for the fabric.** Any change to the RTL, the host or the definition is held to the model word for word. Every bench, test and mutant passes, and any that must change is named and ruled first.
- **Each card result is bit identity on one card, in its profile, at its image's own clock** (CLAUDE.md). Sensitivity is software's result, read back from the card's records. A card day under s24x3 would be the first card result in that profile.
- **Only the lead touches the box and the card.** Every run of ten minutes or more is booked. CLAUDE.md's traps bind as written, 19 to 34 above all.
- **The desktop this week:** cft-fp256's G3E holds it shared today, 09:00 to 16:30 (B0696), and its verifier VG3E tomorrow, 09:00 to 16:30 (B0706). Our runs may share it, at most two gates of ours at once (trap 33).

## What rounds 1 to 8 leave

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| L1 | **The kernel is packaged at s16x1 alone.** `hw/package_kernel.tcl` removes every user parameter, so the IP carries the defaults of `rtl/krnl/undertone_krnl.sv`: 16-bit samples on one channel. `hw/build.sh` takes no profile. `rtl/krnl/krnl_max.sv`'s header: "a build at other maxima is a top of its own" | READ | those three files | those files |
| L2 | **The kernel has never been synthesised under s24x3.** Its parts out of context: the learner with its reset 112,571 LUTs under s24x3 and 29,390 under s16x1, each measured at 100 MHz; without the reset, 74,618 and 19,070 (SL1, untimed). The replay 1,722 LUTs under s24x3 and 1,592 under s16x1. The head alone, at twelve hidden units, 816 DSP slices under s24x3 and 624 under s16x1. The core alone, under s16x1 only: 40,018 LUTs and 707 DSP slices | READ | `docs/studies/SYN-learn.md`, SL1 and limit 6; `docs/rtl/rtle.md`, E43, "*Restated by the lead on 2026-11-30*"; `docs/rtl/rtlr.md`, RR16; `docs/studies/SYN-head.md`, its first table; `docs/rtl/poolram.md`, P18 | a synthesis of the kernel under s24x3 |
| L3 | **What round 8's image uses,** routed: SLR0 116,601 CLB LUTs (26.52%), 163.5 block RAM tiles, 52 URAM (16.25%), 730 DSP slices (25.35%); SLR1 87,792 CLB LUTs (20.32%), 76 block RAM tiles, no URAM, 12 DSP slices | MEASURED | `slr_util_routed.rpt` of `l-r8a`, in round 8's folder, `box/box-back-r8/l-r8a/out/_x_hw/link/vivado/vpl/prj/prj.runs/impl_1/` | another link |
| L4 | **The host takes its profile from the image.** `host/library.py` chooses the definition's profile whose sample bits and channels are `cap_sample_bits` and `cap_channels`, and the fake card serves either profile. But no host has opened an s24x3 image through XRT, and every card day's script fixes s16x1: `PROFILE = "s16x1"` in `hw/card/card.py` and `hw/lrnc/lrnc.py` | READ | those files | a card day under s24x3 |
| L5 | Under s24x3 the chain takes a frame every 60 clocks, against 20 under s16x1; a record queue of 512 covers 30,720 clocks of a memory that takes nothing | READ | `docs/ROADMAP.md`, "Routes for later", R5; `docs/rtl/krnl.md`, K2; each COMPUTED there | another card day |
| L6 | **The model makes no coloured noise, and the learner does not whiten.** LRN-A's rule is a difference of means, which "does not see the noise's covariance. In coloured noise it would converge to the pulse". `stats/` assumes white Gaussian noise of one sigma | READ | `docs/model/lrn-a.md`, limit 1; `docs/model/stat.md`, limit 4; D0, section 6 | those files |
| L7 | **A recording is a header and a payload,** checked before any frame: its magic and version, a reserved field of zero, the profile's sample bits and channels, the payload's length and its SHA-256. Any stream of the profile's samples can be written as one | READ | `model/source.py`, `parse_recording`'s docstring | that file |
| L8 | **The fabric's replay reads a payload from HBM at the source's rate.** `rpl_late` read 0 in all 35 replay runs of round 8's card day. Beside its replay in one segment a piece holds at most 7,894,923 frames under s16x1 and 6,547,009 under s24x3 | READ | `docs/host/e3c.md`, E33, E9 and E11 | another card day |
| L9 | **E2 cast for the fabric's learner** (E2F): the learner resets its sums at an index the host names, and a commit lands no earlier than 256 frames after its update. E2's model 2, the frozen model with its input scaling updated, is the frozen model again. E2F's full run on the card was 77,078,528 frames and 1,618,649,088 bytes of records | READ | `docs/model/e2f.md`, "What this is" and "What the card runs"; `docs/model/e2l.md`, model 2 | those files |
| L10 | **The nine card records stale by name:** E0C-CARD-STALE twice, E1C-CARD-STALE, LRN-C-CARD-STALE, R6-CARD-STALE twice and R7-CARD-STALE three times. R8-CARD-STALE joins them if the definition moves | MEASURED | the first size at round 8's close, run `20261203-194007-d15c007`, its verdict line and `SKIPPED` lines; `tests/test_r8_card_record.py`, `STALE` | the gate |
| L11 | **Their card days' runs:** E0's 14:32 to 14:40 (2.82 GB copied back); E1's 08:00 to 08:18 (7.9 GB kept on the desktop); LRN-C's 08:00:28 to 08:01:35; round 6's 07:50:16 to 07:56:37 (2.45 GB); round 7's 14:55:07 to 15:07:36 | READ | `docs/studies/CARD-e0.md`, `CARD-e1.md`, `CARD-learn.md`, `CARD-r6.md`, `CARD-r7.md` | those files |
| L12 | **Round 8's image is under the tree's definition,** whose hash begins 7f0620d6, and its `xclbin` is kept on the desktop in round 8's folder. The host refuses an image built under another definition, IMAGE_SPEC | READ | `python -c "from spec import constants as C; print(C.SPEC_SHA256)"`, 2026-12-07; `docs/studies/CARD-r8.md`, CR9; round 8's plan, L14 | the definition |
| L13 | Round 8's full link closed at 100 MHz with the split, the kernel clock +0.267 ns, in 2 h 03 min 36 s. Round 6's placement alone took 2 h 05 min 49 s. v++ lowers a clock that does not close (trap 20) | READ | `docs/rtl/krnl.md`, K40 and K46; CLAUDE.md, trap 20 | another link |
| L14 | The box's /data had 12G free of 234G on 2026-12-02, round 3 to 6's folders still there. Another project's card driver stops under 5 GB free | READ | round 8's plan, the close, wave 0; CLAUDE.md, trap 25 | `df` on the box |
| L15 | **The card is free on weekday daytimes** from the end of cft-fp256's nightly card, 07:45, to its preflight, which ends by 17:50, except as booked. Today B0702 holds it 07:50 to 09:30 | READ | `python ../TimeSheet/timesheet.py list`, 2026-12-07 05:59 | the TimeSheet |

## What the evidence says

- **Neither try needs a change to the definition,** by the lead's reading. That reading is BELIEVED.
  - s24x3 is already a profile of the definition. Every block takes SAMPLE_BITS and CHANNELS and is held under s24x3 in simulation. What is missing is the packaging, a link and the host's first live run (L1, L4).
  - A coloured stream can be written as recordings (L7) and replayed by round 8's image with no new link (L8, L12). The whitened filter is a coefficient set the host loads, as E3's matched filter was.
  - **If that holds, the nine card records can be made again on round 8's image now,** under what is then v1.0's definition, and not last. That is question 1.
- **s24x3 is the round's largest unknown** (L2).
  - The learner with its reset is 112,571 LUTs under s24x3 against 29,390 under s16x1. Under the split it sits in SLR1, which would then hold about 171,000 LUTs, about 40% (T1). That is an ESTIMATE from figures out of context.
  - **The core has never been synthesised under s24x3.** Its head alone is 816 DSP slices there, against 624 under s16x1, so the core's DSP slices are at least that. The rest of its DSP slices, and its UltraRAM, which sit in SLR0, are not known.
  - So the first steps are the kernel's synthesis out of context under s24x3, then a placement alone, BLD's mode, which was built for this (the ROADMAP, round 6's open items). A full link follows only a placement the judge passes.
  - If the link does not close at 100 MHz, v++ lowers the clock (L13), and the try would run at its image's own clock. If no image comes, question 4.
- **The s16x1 image stays the tree's.** The s24x3 build adds a profile; it leaves every source and parameter of the s16x1 build as it is. So round 8's image remains the image of the tree's s16x1 RTL, and the records made again on it are the release's. A test holds the s16x1 package's parameters unchanged.
- **The colour try's learner is predicted to gain nothing beyond chance** (L6). The rule converges to the pulse whatever the noise's colour. With the pulse fixed and the colour changed, the frozen model and the reset learner hold the same shape, and only the whitened filter differs. So D0's question for E2, "whether adaptation recovers events the frozen model misses", is predicted before any run to be answered "no, by this learner". The whitened filter's gain over the frozen model measures what is missed. BELIEVED; the software run says. A learner that whitens would be a new design (question 3).
- **The colour try is a chain of four pieces, each before the next:**
  1. the whitened filter's source committed, and `stats/` code giving the detection index of the matched and of the whitened filter in that colour, importing nothing of the model;
  2. the coloured stream's generator in the model, writing recordings;
  3. E2's colour form in software, cast for the fabric's learner as E2F was, its predictions and injection sets committed before the run; a short form in the gate, and a full run, the lead's;
  4. its cases, expectations and judge for the card, the stream replayed by round 8's image.
  - **The colour needs a covariance known in closed form,** so that `stats/` can work the whitened filter without the model, and a whitened filter that the core's taps can hold. A noise of one autoregressive pole is one candidate: its inverse covariance is banded (BELIEVED, textbook). The colour is the parcel's design, ruled by the lead.
- **The colour form on the card is larger than E3's.** At E2F's size it replays 77,078,528 frames, in at least ten pieces (T4). A shorter full form would do for a try; its size is the parcel's design.
- **The records made again are about 46 minutes of card runs** (T2), with up to 7.9 GB a day on the box, E1's run folder, of which 6.76 GB are records (L11), against a /data that is tight (L14). So they run a card day at a time, each copied back, checked by SHA-256 and removed from the box before the next. The scripts are in the tree and each passed on its own day. On round 8's image the box's first run of the older scripts may find faults, as round 8 learned.
  - **E1's day alone does not fit as /data stood.** Its run folder on the box was 7,871,590,876 bytes, 6,761,760,768 of them records (`docs/studies/CARD-e1.md`, CF14). From 12G free, 12 x 2^30 bytes as `df -h` counts, that leaves about 5.0 x 10^9 bytes, at the floor under which another project's card driver stops (L14). So room is made before it: round 3 to 6's folders on the box removed, each first checked as copied back (question 2), or E1's runs split, each part copied back and removed before the next. Wave 0's `df` says how much room there is.
- **His question this morning, a v1 this week:** possible, not likely. A close on Friday 2026-12-11 is the earliest (T5), and it needs question 1 answered as recommended and the s24x3 link to give an image at its first try. Early the week after is the likelier date.

## What round 9 could be

**A. The s24x3 build.** A parcel, S24B, in `hw/`, `docs/rtl/`, `tests/`, and `rtl/krnl/` only if its design needs a top of its own.
- **Its design first, ruled by the lead:** a profile for the build, `--profile s16x1|s24x3`, s16x1 by default, or a top of its own;
  - the kernel's name and ports unchanged, so the host opens either image the same way;
  - the manifest naming the profile, and `check --commit` refusing a manifest whose profile is not the build's;
  - the s16x1 build's sources and HDL parameters unchanged: held by a test of S24B's design in the gate, and on the box by the lead, who compares the `HDLPARAM` lines an s16x1 packaging prints with those of a packaging of `174246a`. ~~Round 8's folder keeps no packaging log to compare with: the lead's `grep -rl HDLPARAM` of it on 2026-12-07 finds only copies of `hw/build.sh`, `hw/package_kernel.tcl` and `docs/rtl/krnl.md` (READ).~~ **False, and corrected after approval:** see "Corrections after approval" at the end.
- **Its out-of-context runs, placement and link are the lead's,** on the box (track F).

**B. s24x3's cases for the card.** A parcel, S24C, in `hw/s24c/`, `docs/host/` and `tests/`:
- first light's cases, LRN-C's four cases and one replay case, under s24x3, each with the model's expectations made on the desktop;
- a judge as the earlier card days' are, every record against the model's, with a flipped-bit control;
- each held first against the fake card under s24x3, and the host's s24x3 path against the RTL in simulation, as RTL-R's Q10 held the replay call.

**C. The whitened filter's statistics.** A parcel, STW, in `docs/sources/`, `stats/`, `docs/model/` and `tests/`, importing nothing of `model/`:
- the source for the whitened matched filter committed with its locator, read in a primary source, as D8's was;
- `stats/` code giving the detection index of the matched filter and of the whitened filter in the colour E2K's design names;
- known answers worked by independent code; a gate row, with its control.

**D. E2's noise-colour form.** A parcel, E2K, in `model/` (the generator alone), `tests/`, `docs/model/`, `hw/e2k/` and `docs/host/`. No RTL changes.
- **The coloured stream's generator,** writing recordings that `model.source.Replay` reads, under both profiles.
- **The instrument first:** the whitened filter's efficiency in the coloured noise, measured by the model, against STW's figure within D0's tolerance. That is E0 in colour.
- **E2's colour form, cast for the fabric's learner:** the frozen model, the reset learner and the whitened filter, at an equal false-alarm rate; the prediction (L6) and the injection sets committed before the run; a short form in the gate, and a full run, the lead's.
- **Its cut into replay pieces, expectations and judge for the card,** reusing E2C's and E3C's code where it fits.
- C and D are separate parcels because `model/` and `stats/` never import each other. A seam test under `tests/` meets them.

**E. The card records made again.** The lead's, on round 8's image, booked:
- E0's, E1's, LRN-C's, round 6's and round 7's card days, each run as its record was made;
- each record committed and its test passing, not skipping;
- early in the round if question 1 takes it, otherwise last, under the final definition.

**F. The build and the card.** The lead's, on the box and the card, booked:
- **the kernel's synthesis out of context under s24x3,** read as register to register only (trap 31);
- **a placement alone** with the split, judged; then **a full link,** or a route from that placement by `--from-step`. That choice is the lead's, his to overturn;
- **the card days:** the records (E); s24x3's try on its own image (B); the colour try on round 8's image (D). The last two may share a day, the image changed between them.

**G. v1.0's release, if question 5 takes it.** At the round's close, each step on his word:
- `--require-all` passing on both sizes at the round's tip;
- the README's claim restated;
- `main` pushed, then a tag `v1.0` and a GitHub release whose notes are the README's claim and its limits.

*Shows:* a first card result under s24x3, bit identity at its image's own clock; noise-colour drift in software, with the whitened filter as its yardstick, and on the card word for word; every card record under v1.0's definition. *Does not show:* any sensitivity under s24x3 (no E-stage has run in that profile); a learner that whitens; any sensitivity fact on the card that software does not hold.

**Not in this round:**
- a clock above 100 MHz (his word of 2026-11-27);
- E3's training stretch on the card, the named set made by the fabric's learner;
- E3's blocks replayed under s24x3, where a piece of 100 blocks does not fit beside its records (L8);
- a learner that whitens (question 3).

**Recommended: C and D's designs at once, A and B beside them; E as soon as question 1 allows; then F; G at the close.**

## The waves

| wave | what | whose | waits for |
|---|---|---|---|
| 0 | `r9` cut; the box's /data read by `df`; round 3 to 6's folders checked against the desktop, and removed if question 2 takes it; round 8's `xclbin` on the box, checked by SHA-256 | the lead | approval |
| 1 | S24B's, S24C's, STW's and E2K's designs; the older card scripts run against the fake card on the desktop | parcels; the lead | wave 0 |
| 2 | the records' card day, if question 1 takes it; S24B built; the out-of-context synthesis and the placement under s24x3 | the lead; parcels | S24B's design ruled; a card booking |
| 3 | the s24x3 link; STW and E2K built; E2K's full run, the lead's | the lead; parcels | a passing placement; STW's figure |
| 4 | the card day for both tries | the lead | the image; S24C and E2K merged; a card booking |
| 5 | the round's close; then G, by question 5 | the lead | wave 4 |

## What the round is for

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| W1 | An s24x3 image is linked, and its reports recorded, whatever it finds | DECISION | track F | the link |
| W2 | On the card under s24x3, every record of S24C's cases is the model's word for word | BELIEVED | every block held under s24x3 in simulation; L4 | the card day |
| W3 | The whitened filter's efficiency in the coloured noise, measured by the model, is STW's figure within D0's tolerance | BELIEVED | D0, D8's fourth limit | E2K's instrument run |
| W4 | E2's colour form in software: the reset learner gains nothing over the frozen model beyond chance, and both fall short of the whitened filter | BELIEVED | L6 | E2K's full run |
| W5 | On the card, the colour form's runs are the model's word for word, replayed by round 8's image | BELIEVED | L8 | the card day |
| W6 | The nine card records are made again under v1.0's definition, and `--require-all` passes on both sizes at the round's tip | DECISION | track E | the gate |

## Other figures

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| T1 | Under s24x3 with the split, SLR1 would hold about 170,973 CLB LUTs, about 39.6% of its 432,047 | ESTIMATE | L2, L3: 87,792 + (112,571 - 29,390), the two measured totals of the learner with its reset; 87,792 / 0.2032 = 432,047; 170,973 / 432,047 = 0.396 | the placement |
| T2 | The records made again are about 46 minutes of card runs, the box's host work included | COMPUTED | L11: 8 + 18 + 1 + 6 + 12.5 minutes, rounded | the card day |
| T3 | The round's box time is a synthesis out of context of about 30 minutes, a placement of about 2 h, and a route or full link of 2 to 4 h | ESTIMATE | L13; the core's synthesis out of context took 13 minutes under s16x1 (`docs/rtl/poolram.md`, 21:14 to 21:27); the kernel under s24x3 is larger than any linked so far | the round |
| T4 | At E2F's size, the colour form's card runs replay 77,078,528 frames, 154,157,056 bytes of payload under s16x1, in at least ten pieces of at most 7,894,923 frames | COMPUTED | L8, L9: 77,078,528 x 2; 77,078,528 / 7,894,923 = 9.76 | E2K's design |
| T5 | The round takes four to six days by the clock, bounded by the s24x3 link and E2K. A close on Friday 2026-12-11 is possible, not likely | ESTIMATE | round 8, two days with one link and one card day; round 7, two days with two links and one card day; this round has two tries, one of them the first link of a new profile, and a card day of records | the round |

## How the round is held

As round 8, with what it taught:
- **Parcels and verifiers named in every dispatch,** by question 6.
- **The box's first live run of new code finds faults the desktop cannot.** So S24C's code and the older card scripts run there before their card day, and a fix comes back to its parcel with a test.
- **A verifier's plants include an assertion taken out of a test, a figure in prose beside a row the verifier checks, his word altered, and shipped code weakened where no test can see it:** the kinds missed in rounds 7 and 8.
- **Every start on the box is one `nohup setsid` command in its own ssh** (trap 26). A watcher's `pgrep` cannot match itself (trap 24). A link's end is watched from its start (trap 22). Ledger headings are copied from `date`.
- **No CPU run of ours falls inside another project's sensitive window,** and at most two gates of ours run at once (trap 33).

## What this plan does not settle

- **How the build takes a profile:** an option or a top of its own. S24B's design, ruled.
- **Whether the kernel under s24x3 fits and closes.** The synthesis and the placement say.
- **The colour's form, and the colour form's size on the card.** E2K's design, ruled, with STW's figure for it.
- **Which primary source states the whitened filter.** STW's search.
- **Whether the older card scripts run on round 8's image as they ran on theirs.** The fake card first, then the box.

## Questions for Logan

1. **The definition this round.** *(Recommended)* Held unchanged: no parcel changes `spec/undertone.toml`, and a design that needs a change comes back to the lead, and from the lead to him. Then the nine card records are made again on round 8's image early in the round, under what is then v1.0's definition. Or the records last, after both tries, as round 7's reading had it: safer if a change turns up, and about a day later.
2. **The records made again: which, in what order, and the room for them.** *(Recommended)* Each of the five card days as it was run, on round 8's image: LRN-C's, round 6's, round 7's, E0's, then E1's, the largest. Each is copied back, checked by SHA-256 and removed from the box before the next. Before E1's, room is made: round 3 to 6's folders on the box, `/data/undertone-r3` to `-r6`, are removed for good. Whether they are still needed has not been read (the ROADMAP, open item 6), and anything in them not copied back has no other copy. So each is removed only after the lead has checked, by SHA-256, that what its round kept is on the desktop; anything not on the desktop is copied back first, and the size freed is read by `du` and written in the ledger. Their size is not known today; a link's build folder is 1.3 to 1.8 GB (trap 25). Or the newest record of each kind alone, with the older records' tests retired, which weakens the gate and is not recommended. Or the old folders kept, and E1's runs split into parts, each copied back and removed before the next.
3. **The colour try, given its prediction.** *(Recommended)* Run with the fabric's learner as it is, the prediction stated before the run, and recorded whatever it finds. Or a learner that whitens designed first. That is new design, outside v1.0 by the lead's reading.
4. **If the s24x3 link closes below 100 MHz, or gives no image.** *(Recommended)* A lower clock is taken: the try runs at its image's own clock, as round 5's learner ran at 93.9 MHz. With no image, one more link with the fix its reports point to. If that fails too, the try is recorded as made, with its reports, and v1.0 does not wait. Or v1.0 waits for s24x3 on the card.
5. **v1.0's release.** *(Recommended)* At the round's close: `--require-all` passing on both sizes, the README's claim restated, `main` pushed, then a tag `v1.0` and a GitHub release. Each step is asked. Or the release in a round of its own.
6. **Models.** *(Recommended)* Parcels on Opus and verifiers on Sonnet, named in every dispatch, as round 8.
7. **Card and box time.** *(Recommended)* As round 8: card days in weekday daytime windows booked with cft-fp256's lead, outside their nightly card; links at nice 19 on our own shared bookings in their windows.

## The verifier's pass, answered

**VR9P, on Sonnet,** read the first draft on a sealed clone with four faults the lead planted, and found all four. Its other points on the lead's own text, each answered in this draft:

| its point | the answer |
|---|---|
| T1 and its prose took the learner with its reset under s16x1 as 19,070 + 9,722 = 28,792, a sum of two bases; rtle.md's E43 measured it at 29,390 | L2, the evidence and T1 use the two measured totals: SLR1 about 170,973 LUTs, 39.6% |
| D8's limit on coloured noise is its third, not its fourth | restated |
| the core's DSP slices under s24x3 are not wholly unknown: the head alone is 816 there (SYN-head.md) | L2 and the evidence give the head's 816 as a floor |
| E1's day wrote 6.76 GB of records on the box; from 12G free that is at the floor another project's driver needs | the evidence says so; question 2 asks to remove round 3 to 6's folders on the box first, or to split E1's day; wave 0 reads `df` |
| L8's 35 replay runs are in e3c.md's E33, not in CARD-r8.md's text | L8 cites E33 |
| the plan answered his question of this morning only through T5 | a bullet of the evidence answers it: possible, not likely; Friday the earliest |
| "gains nothing" may read as "loses nothing"; W4's "beyond chance" is the claim | the evidence says "beyond chance" too |

**Found by the lead in the same pass:** the first draft held the s16x1 build "by a test on the `HDLPARAM` lines", which the gate cannot run, since Vivado prints them on the box. Track A now holds the s16x1 build by a test of S24B's design, and on the box by the lead's comparison with a packaging of `174246a`.

**VR9N, on Sonnet,** read the second draft's changes on a sealed clone with two faults the lead planted, and found one. It missed a row's two figures swapped, L2's head under the two profiles, though it checked that row against its source. Its other points, each answered in this draft:

| its point | the answer |
|---|---|
| "7.9 GB of records a day" and "6.76 GB on the box" mixed two figures: the run folder on the box was 7,871,590,876 bytes, its records 6,761,760,768 (CARD-e1.md, CF14). With the whole folder on the box, the room left is below the floor | the evidence gives both, and works the room from the folder: about 5.0 x 10^9 bytes, at the floor |
| question 2 did not say that the folders' need is unread, that the box may hold the only copy, or how much would be freed | question 2 says each, and that the size is not known until `du` in wave 0 |
| "round 8's folder keeps no packaging log" had no source | track A cites the lead's `grep -rl HDLPARAM` of the folder, READ. **The claim was false;** see "Corrections after approval" |

This third draft went past no verifier.

## Logan's word (2026-12-07, verbatim)

The lead had put the seven questions to him, each with its recommendation, as one question: "Approve round 9's plan with every recommendation?", with the plan's file sent to him and this morning's answer on the learner's growth under s24x3 corrected in the same message.

> Approve all

*The lead's reading.* Round 9 runs as this plan has it, each question answered as recommended:

1. **The definition is held unchanged.** No parcel changes `spec/undertone.toml`; a design that needs a change comes back to the lead, and from the lead to him. The nine card records are made again on round 8's image early in the round.
2. **Each of the five card days is made again as it was run,** LRN-C's, round 6's, round 7's, E0's, then E1's, each copied back, checked by SHA-256 and removed from the box before the next. **Round 3 to 6's folders on the box are removed** before E1's, each only after the lead has checked by SHA-256 that what its round kept is on the desktop, anything not there copied back first, and the size freed written in the ledger.
3. **The colour try runs with the fabric's learner as it is,** its prediction stated before the run, recorded whatever it finds.
4. **A lower clock is taken; with no image, one more link;** if that fails too, the try is recorded as made, and v1.0 does not wait.
5. **v1.0's release at the round's close,** each step asked: `--require-all` on both sizes, the README's claim, the push, the tag and the GitHub release.
6. **Parcels on Opus and verifiers on Sonnet,** named in every dispatch.
7. **Card days in weekday daytime windows** booked with cft-fp256's lead, outside their nightly card; links at nice 19 on our own shared bookings in their windows.

The waves run as written above. His word is not leave to push, nor to tag or release.

## Corrections after approval

Each is the lead's, found after his word, and changes no question's answer. The round's ledger has each entry.

- **2026-12-07 07:20: round 8's folder does keep a packaging log.** Track A, and the answer to VR9N's last point, said it keeps none, "READ" by the lead's `grep -rl HDLPARAM`. That command was cut by `| head -3`, and it showed three copies of source files. The lead read those three lines as the whole result. Round 8's image's own packaging log is `Data/runs/2026-12-02-r8/box/box-back-r8/l-r8a/out/package.log`, not in the tree, with `BUILD_COMMIT` 174246a. Its eleven `HDLPARAM:` lines are SAMPLE_BITS 16, CHANNELS 1, B_FILTERS 4, B_TAPS 128, B_ROWS 4, B_POOL 65536, B_SCORE_SHIFT 31, B_HIDDEN 12, B_HIDDEN_SHIFT 31, RECORD_QUEUE 512 and REPLAY_QUEUE 64 (READ). So the box comparison of the s16x1 build has its reference already, and a fresh packaging of `174246a` is optional. Parcel S24B was told before its design.
