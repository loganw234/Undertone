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
| L2 | **The kernel has never been synthesised under s24x3.** Its parts out of context: the learner with its reset 112,571 LUTs under s24x3 and 29,390 under s16x1, each measured at 100 MHz; without the reset, 74,618 and 19,070 (SL1, untimed). The replay 1,722 LUTs under s24x3 and 1,592 under s16x1. The head alone, at twelve hidden units, 816 DSP slices under s24x3 and 624 under s16x1. The core alone, under s16x1 only: 40,018 LUTs and 707 DSP slices. *Restated by the lead at round 9's close (2026-12-08):* the kernel was synthesised out of context under both profiles on 2026-12-07, at `3fb2ff5`, 100 MHz: s24x3 177,303 CLB LUTs and 786 DSP slices, s16x1 76,885 and 738, 0 failing endpoints each. In the kernel the learner is 114,417 LUTs under s24x3 and 30,331 under s16x1; the core 752 and 704 DSP slices, its head 240 and 192 (`docs/rtl/krnl.md`, K47) | READ | `docs/studies/SYN-learn.md`, SL1 and limit 6; `docs/rtl/rtle.md`, E43, "*Restated by the lead on 2026-11-30*"; `docs/rtl/rtlr.md`, RR16; `docs/studies/SYN-head.md`, its first table; `docs/rtl/poolram.md`, P18 | a synthesis of the kernel under s24x3 |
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
| L14 | The box's /data had 12G free of 234G on 2026-12-02, round 3 to 6's folders still there. Another project's card driver stops under 5 GB free. *Restated by the lead at round 9's close (2026-12-08):* on 2026-12-07 at 06:50:07, wave 0 read 9.7G free, 10,393,403,392 bytes; round 3 to 6's folders were 12,703,652,183 bytes, and after their removal /data had 23,206,420,480 bytes free | READ | round 8's plan, the close, wave 0; CLAUDE.md, trap 25 | `df` on the box |
| L15 | **The card is free on weekday daytimes** from the end of cft-fp256's nightly card, 07:45, to its preflight, which ends by 17:50, except as booked. Today B0702 holds it 07:50 to 09:30 | READ | `python ../TimeSheet/timesheet.py list`, 2026-12-07 05:59 | the TimeSheet |

## What the evidence says

- **Neither try needs a change to the definition,** by the lead's reading. That reading is BELIEVED.
  - s24x3 is already a profile of the definition. Every block takes SAMPLE_BITS and CHANNELS and is held under s24x3 in simulation. What is missing is the packaging, a link and the host's first live run (L1, L4).
  - A coloured stream can be written as recordings (L7) and replayed by round 8's image with no new link (L8, L12). The whitened filter is a coefficient set the host loads, as E3's matched filter was.
  - **If that holds, the nine card records can be made again on round 8's image now,** under what is then v1.0's definition, and not last. That is question 1.
- **s24x3 is the round's largest unknown** (L2).
  - The learner with its reset is 112,571 LUTs under s24x3 against 29,390 under s16x1. Under the split it sits in SLR1, which would then hold about 171,000 LUTs, about 40% (T1). That is an ESTIMATE from figures out of context.
  - **The core has never been synthesised under s24x3.** Its head alone is 816 DSP slices there, against 624 under s16x1, so the core's DSP slices are at least that. The rest of its DSP slices, and its UltraRAM, which sit in SLR0, are not known. *Restated by the lead at round 9's close (2026-12-08):* the floor was wrong. In the kernel, out of context, the head is 240 DSP slices under s24x3 and 192 under s16x1, and the core 752 and 704; SYN-head's 816 and 624 are a head of 192 hidden multipliers in parallel. The kernel uses 786 slices under s24x3. Why the kernel's head is smaller was not traced.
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
  - **E1's day alone does not fit as /data stood.** Its run folder on the box was 7,871,590,876 bytes, 6,761,760,768 of them records (`docs/studies/CARD-e1.md`, CF14). From 12G free, 12 x 2^30 bytes as `df -h` counts, that leaves about 5.0 x 10^9 bytes, at the floor under which another project's card driver stops (L14). So room is made before it: round 3 to 6's folders on the box removed, each first checked as copied back (question 2), or E1's runs split, each part copied back and removed before the next. Wave 0's `df` says how much room there is. *Restated by the lead at round 9's close (2026-12-08):* it read 9.7G, not 12G. Round 3 to 6's folders were removed first (question 2), and E1's day ran with /data above its 14 GB floor.
- **His question this morning, a v1 this week:** possible, not likely. A close on Friday 2026-12-11 is the earliest (T5), and it needs question 1 answered as recommended and the s24x3 link to give an image at its first try. Early the week after is the likelier date. *Restated by the lead at round 9's close (2026-12-08):* the close began on Tuesday 2026-12-08, with no s24x3 image: answer 4 recorded the try after two links on 2026-12-07.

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

*Shows:* a first card result under s24x3, bit identity at its image's own clock; noise-colour drift in software, with the whitened filter as its yardstick, and on the card word for word; every card record under v1.0's definition. *Does not show:* any sensitivity under s24x3 (no E-stage has run in that profile); a learner that whitens; any sensitivity fact on the card that software does not hold. *Restated by the lead at round 9's close (2026-12-08):* the first card result under s24x3 is not shown. Neither link gave an image, so no card day ran under s24x3.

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
| 4 | the card day for both tries. *Restated by the lead at round 9's close (2026-12-08):* the colour try ran alone, on 2026-12-08, on round 8's image | the lead | the image; S24C and E2K merged; a card booking |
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
| T1 | Under s24x3 with the split, SLR1 would hold about 170,973 CLB LUTs, about 39.6% of its 432,047. *Restated by the lead at round 9's close (2026-12-08):* MEASURED in l-s24p's `slr_util_placed.rpt`: SLR1 173,679 CLB LUTs, 40.20%; its CLB sites 43,706, 80.94% (`docs/rtl/krnl.md`, K48) | ESTIMATE | L2, L3: 87,792 + (112,571 - 29,390), the two measured totals of the learner with its reset; 87,792 / 0.2032 = 432,047; 170,973 / 432,047 = 0.396 | the placement |
| T2 | The records made again are about 46 minutes of card runs, the box's host work included. *Restated by the lead at round 9's close (2026-12-08):* the card was ours 09:30:18 to 10:16:09, 45 min 51 s with the copy-backs and judges (MEASURED); the runs alone 32 min 10 s (COMPUTED from the ledger's times) | COMPUTED | L11: 8 + 18 + 1 + 6 + 12.5 minutes, rounded | the card day |
| T3 | The round's box time is a synthesis out of context of about 30 minutes, a placement of about 2 h, and a route or full link of 2 to 4 h. *Restated by the lead at round 9's close (2026-12-08):* out of context 31 min 44 s for both profiles; the placement 1 h 35 min 02 s; the route 1 h 32 min 37 s and the one more link 2 h 26 min 50 s, each with no image (MEASURED; `docs/rtl/krnl.md`, K47 to K50) | ESTIMATE | L13; the core's synthesis out of context took 13 minutes under s16x1 (`docs/rtl/poolram.md`, 21:14 to 21:27); the kernel under s24x3 is larger than any linked so far | the round |
| T4 | At E2F's size, the colour form's card runs replay 77,078,528 frames, 154,157,056 bytes of payload under s16x1, in at least ten pieces of at most 7,894,923 frames. *Restated by the lead at round 9's close (2026-12-08):* E2K's design took 13,078,528 frames from 217 recordings; on the card the full form's six runs were 38,678,528 records, each run under 7,894,923 frames (COMPUTED, `docs/studies/CARD-e2k.md`, CK3) | COMPUTED | L8, L9: 77,078,528 x 2; 77,078,528 / 7,894,923 = 9.76 | E2K's design |
| T5 | The round takes four to six days by the clock, bounded by the s24x3 link and E2K. A close on Friday 2026-12-11 is possible, not likely. *Restated by the lead at round 9's close (2026-12-08):* two days by the calendar, 2026-12-07 to the close's start on 2026-12-08 | ESTIMATE | round 8, two days with one link and one card day; round 7, two days with two links and one card day; this round has two tries, one of them the first link of a new profile, and a card day of records | the round |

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
2. **The records made again: which, in what order, and the room for them.** *(Recommended)* Each of the five card days as it was run, on round 8's image: LRN-C's, round 6's, round 7's, E0's, then E1's, the largest. Each is copied back, checked by SHA-256 and removed from the box before the next. Before E1's, room is made: round 3 to 6's folders on the box, `/data/undertone-r3` to `-r6`, are removed for good. Whether they are still needed has not been read (the ROADMAP, open item 6), and anything in them not copied back has no other copy. So each is removed only after the lead has checked, by SHA-256, that what its round kept is on the desktop; anything not on the desktop is copied back first, and the size freed is read by `du` and written in the ledger. Their size is not known today (*restated by the lead at round 9's close, 2026-12-08:* 12,703,652,183 bytes, read by `du` on the box at 06:50:07 on 2026-12-07); a link's build folder is 1.3 to 1.8 GB (trap 25). Or the newest record of each kind alone, with the older records' tests retired, which weakens the gate and is not recommended. Or the old folders kept, and E1's runs split into parts, each copied back and removed before the next.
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

## The round's close (2026-12-08), restated by the lead

His later words in the round, each verbatim with the lead's reading, are in the ROADMAP's "Logan's words, as given": "Yes, raise them" (2026-12-07), the Overseer desk (2026-12-08, read at 08:20), "Go ahead now", "Yes, today", "Yes, record it" and "Start the close today" (2026-12-08). The round's record is VALIDATION.md's round 9 entry; its ledger is `Data/runs/2026-12-07-r9/ledger/lead.md`, not committed.

- **Wave 0: done on 2026-12-07 by 07:20.** `r9` cut from `d64af03` at 06:49:39. The box's /data read 9.7G free at 06:50:07, 10,393,403,392 bytes, not the 12G of 2026-12-02 that L14 cites. Round 3 to 6's folders on the box held 12,703,652,183 bytes. Every file in them was hashed on the box and matched by SHA-256 among the desktop's files; the 15,027 not found there (r3 9,328, r4 35, r5 5,649, r6 15) were copied back first, and each round read ALL-HERE before its folder was removed, by 07:11:39 on the box's clock. /data then had 23,206,420,480 bytes free. Round 8's `xclbin` went to the box at 07:18, its SHA-256 `cd0a6078...0f04` on both sides, 40,120,646 bytes.
- **Track A, the s24x3 build: done** (S24B, READY `e952a81`, merged as `3a35a00`; [s24b.md](../rtl/s24b.md)).
  - **A profile, not a top of its own:** `hw/build.sh --profile s16x1|s24x3`, s16x1 by default. For s24x3 alone the packaging is given `SAMPLE_BITS=24,CHANNELS=3`, reads each back, and stops `PACKAGE-PROFILE` otherwise. The manifest names its `profile`, `hdl_params` and `instance_params`, and `profile_check` refuses `MANIFEST-PROFILE`.
  - **The s16x1 build is unchanged, as the plan required:** on the box at `3fb2ff5`, 09:18:07 to 09:19:20 on 2026-12-07, the s16x1 packaging's 11 `HDLPARAM:` lines were round 8's byte for byte, against l-r8a's own `package.log` (the correction after approval); the s24x3 packaging's the same with SAMPLE_BITS 24 and CHANNELS 3; a packaging given a name that is no HDL parameter stopped with no `.xo`, CONTROL-DETECTED. That ruled-in control in Vivado replaced a test under Python's Tcl, which would have skipped on every Linux clone without tkinter.
- **Track B, s24x3's cases for the card: done in simulation; no card day** (S24C, `cae4bc9`, its fix `64ef4a2`, its replay row `e55c2df` and that row's fix `61ee216`, merged as `f89c328`).
  - **Thirteen runs designed for the s24x3 image,** one at a time, the first DIFFERENT stopping the day: the raw shapes; `e0_1477`; first light's five at sigma 3579/1; a replay of 64 recordings of 16,385 frames with pulses written in, and its control; LRN-C's four at M = 2^20. With the model's expectations, a judge, and two controls, `e0_flip` (a bit flipped on channel 2) and `replay_order`; held on the desktop against the first size's stand-ins ([s24c.md](../host/s24c.md)).
  - **The host's learner calls held against the RTL under s24x3,** which no bench had done: rows `s24c-learn-s24x3` (flow, limit 800 s) and `s24c-rich-s24x3` (rich, limit 1,000 s).
  - **A row of the learner on replayed frames,** `s24c-learn-replay-s16x1` (limit 300 s), asked for by track D: the fabric's learner had never run on replayed frames.
  - **No s24x3 image, so no s24x3 card day** (track F). The cases, expectations and judge wait in the tree for an image.
- **Track C, the whitened filter's statistics: done** (STW, READY `107473e`, its fixes `b4c9bc7` and `cba8628`, merged as `dc0c10f`; [stw.md](../model/stw.md)). The colour is **two poles**, a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000, ruled at 07:48 against one pole at 12/13 (the evidence's candidate, line 60), whose gap between the frozen and the whitened filter was 0.037 against two poles' 0.221. The whitened filter's detection index has a closed rational form. STW's gate row is `statistics-coloured`, with its control. It imports nothing of the model.
- **Track D, E2's noise-colour form: done, in software and on the card** (E2K, READY `d87f2c1`, merged as `a215c32`; [e2k.md](../model/e2k.md)).
  - **The generator,** `model/colour.py`, writes recordings `model.source.Replay` reads. Its start is stationary: one special frame at the named K, at sigma' = 19,497/50 (the lead's ruling of 07:59, from STW's finding).
  - **The prediction was committed at 08:38** in e2k.md, before any full run: the named set 0.135 against the frozen model's 0.1535 and the whitened filter's 0.375, a loss, not a gain.
  - **The full run in software, the lead's,** 11:45:12 to 11:51:20 on 2026-12-07 at `d87f2c1`: `== E2K SOFTWARE VERDICT: PASS`, its instruments' T1 to T4 HELD (e2k.md's T rows, not this plan's). Committed as `166f3b9` ([E2K-software.md](../studies/E2K-software.md)).
  - **On the card on 2026-12-08,** on round 8's image l-r8a: the short form 14:00:21 to 14:00:40, the full form 14:01:31 to 14:03:40, every run IDENTICAL, `== E2K VERDICT short: PASS` and `== E2K VERDICT full: PASS`. Committed as `d7f4f0e` ([CARD-e2k.md](../studies/CARD-e2k.md)).
- **Track E, the card records made again: done on 2026-12-08** ([CARD-r9-records.md](../studies/CARD-r9-records.md), `b43d5ea`). LRN-C's, round 6's, round 7's, E0's and E1's days, in that order, on l-r8a, 09:30:18 to 10:16:09: every run IDENTICAL, every judge PASS. Each was copied back, CHECKED by SHA-256 and removed from the box before the next. The records are under `docs/studies/r9-records/`, the first records kept as they were. **The nine card skips stopped:** the gate at the records, run `20261208-112704-afcbbd5`, was the plain `== VERDICT: PASS`, 22 of 22 stages, 0 skipped.
- **Track F, the build and the card: done; the s24x3 try gave no image.**
  - **The kernel out of context under both profiles** at 100 MHz, `3fb2ff5`, 09:19:49 to 09:51:33 on 2026-12-07: s24x3 177,303 CLB LUTs and 786 DSP slices, s16x1 76,885 and 738; 0 failing endpoints under each. Read as register to register only (trap 31).
  - **A placement alone,** l-s24p, `e952a81` under s24x3 with the split, 09:58:42 to 11:33:44: the judge PASS, no global region at or above 64x64; Place 30-746's WNS estimate +0.035 ns.
  - **The route from it** by `--from-step vpl.impl.route_design`, the lead's choice (track F gave it), 11:36:35 by its build log's first line (the ledger's 13:16 entry says 11:36:36, the from-step line's time) to 13:09:12 (krnl.md, K49): timing closed in the router's last summary (WNS +0.009 ns), but one boundary net of the shell's C2H data path was left partially routed, and `write_bitstream`'s DRC refused it (RTSTAT-2). **No image.**
  - **One more link,** l-s24l, a full link under `--strategy Congestion_SpreadLogic_high`, 13:12:45 to 15:39:35. v++ ran the default implementation, impl_1, beside the strategy's run. The strategy's run placed more congested than the default (global 64x64 in every direction), and the lead's watcher, which judges every run's log and writes the first refusal (build.md, limit 15), judged that run PLACE-CONGESTED and ended the whole build while impl_1 was routing. **No image.** Whether impl_1's route would have ended is not known. The watcher's fault is a limit in [build.md](../rtl/build.md).
  - **The card days:** the records' (track E) and the colour try's (track D). The two tries did not share a day, as wave 4 had it: there was no s24x3 image.
- **Track G, v1.0's release: asked at the close, step by step; none taken when this was written.** `--require-all` on both sizes at the round's tip is the first step, still to run. *Restated by the lead, 2026-12-08, evening:* the first step done on his "Yes, tonight", at the closed tip `8236baa`, both sizes side by side: the second size the bare `== VERDICT: PASS`, 22 of 22 stages, 0 skipped (run `20261208-173306-8236baa`), and the first size PASS, 0 skipped (run `20261208-173307-8236baa`). The second step, the README's claim, on his "Yes, tonight": the section "v1.0: what it claims". The push, the tag and the release are still to be asked. *Then* the third step, the push, on his "Push it", after two verifiers (VALIDATION.md); the tag and the release are still to be asked. *Then* the fourth and fifth, on "Tag it" and "Publish it": the annotated tag `v1.0` on `199a382`, and the GitHub release "Undertone v1.0", its notes the README's section. Track G is done.
- **Outside the plan, on his word:** the limits of two bench rows raised (`afcbbd5`, "Yes, raise them"): `host-first` 80 to 160 s and `learn-chain-s24x3` 300 to 600 s. Neither limit was round 9's (round 3's and round 5's). r9's second size at `f89c328` had failed with each row RUN-TIMEOUT on a loaded desktop, the simulated times unchanged, and each row alone passed near its limit (66 s of 80, 296 s of 300). The second size at `afcbbd5` then passed, run `20261207-144216-afcbbd5`.

**The questions, as they fell:**
1. **The definition was held unchanged.** `git diff 45fc5b8 d7f4f0e -- spec/` is empty; its hash still begins 7f0620d6. So the records were made early, on the round's second day, under what is v1.0's definition, and no record of the round is stale.
2. **The five card days were made again as they were run,** LRN-C's, round 6's, round 7's, E0's, then E1's, each copied back, checked by SHA-256 and removed before the next. **Round 3 to 6's folders were removed** on 2026-12-07 at 07:11, each after its ALL-HERE, the free bytes after each written in the ledger's 07:17 entry. On the records' day there was nothing left to remove.
3. **The colour try ran with the fabric's learner as it is,** the prediction committed first, and is recorded whatever it found: the named model below the frozen model, as predicted.
4. **No image, then one more link with no image: the try is recorded as made, two links and no image, and v1.0 does not wait for s24x3** (the ledger, 2026-12-07 15:42). The plan's recommendation said "one more link with the fix its reports point to". Vivado's own resolution for the unrouted net pointed to a physical constraint on its driver and load and a new placement; the lead chose a full link with the split under a congestion strategy. That the strategy suited the failure is BELIEVED, from Vivado's strategy table, which was not read that day. A further link would be outside the plan, and on his word.
5. **v1.0's release is at the close,** each step asked of him. None is taken when this was written.
6. **Parcels on Opus, verifiers on Sonnet,** named in every dispatch: S24B, S24C, STW and E2K on Opus; VS24B, VS24C, VSTW and VE2K on Sonnet; the plan's VR9P and VR9N on Sonnet. VS24C2, a narrow pass on `e55c2df` alone, was on Sonnet too: the ledger's entry that sends it (2026-12-07 10:31) does not name its model, and the lead's session's own record of the dispatch does (the ledger, 2026-12-08 16:13). The lead's helpers (the records' two tests, the colour try's record test, and the close's CLOSE9-DOCS) were on Opus. Each verifier's plants found and missed are in VALIDATION.md's round 9 entry.
7. **The records' day** was booked with cft-fp256's lead on 2026-12-07 for Tuesday 2026-12-08, 09:30 to 12:30 (B0732, u50, exclusive; B0733, box, shared), and released at 10:24:56. **The colour try's day** was booked on 2026-12-08 under his Overseer arrangement of that morning, with a notice to the Overseer, not a request: B0845 (u50, exclusive) and B0846 (box, shared), 14:00 to 14:15, released at about 14:05. **The out-of-context runs, the placement, the route and the link** ran at nice 19 on our own shared box bookings (B0746, B0752, B0763, B0780), each in daytime on 2026-12-07; nothing ran through a night.

**The W rows as they fell:**
- **W1** (DECISION): **two links made, no image.** The route from l-s24p and the one more link l-s24l, with their logs and reports copied back by SHA-256 to the round's folder, `box/s24p-place-back/`, `s24r-route-back/` and `s24l-link-back/`, not committed. "An s24x3 image is linked" did not happen; "its reports recorded, whatever it finds" did. MEASURED, from the builds' logs.
- **W2** (BELIEVED): **not tested.** No image, so no s24x3 card day. What stands is in simulation: S24C's two rows under s24x3, and every bench row under its profiles, in r9's second size at `afcbbd5`. W2 stays BELIEVED.
- **W3** (BELIEVED, now MEASURED in software): the whitened filter's efficiency measured by the model in the colour, 0.37616 (18,808 of 50,000), against STW's figure 0.3749, +0.29 se, INSIDE. Sensitivity, by the statistics' authority (D8), in software ([E2K-software.md](../studies/E2K-software.md), EK2).
- **W4** (BELIEVED, now MEASURED in software): the reset learner named before the run, g = 8, over the frozen model: -0.00548, se 0.00262, z -2.09; 0.15194 against the whitened filter's 0.37493, -52.50 se. So it gains nothing over the frozen model beyond chance, and both fall short of the whitened filter. Sensitivity, in software. The card's records give the same counts again (7,871 frozen, 18,808 whitened, 7,597 named), which adds nothing about sensitivity on the card.
- **W5** (BELIEVED, now MEASURED): on the card on 2026-12-08, both forms' runs the model's word for word, replayed by round 8's image: the short form's four runs and the full form's six IDENTICAL; the set the fabric's learner made from replayed coloured noise, solved from the card's own score words, the model's named set at all 64 taps. Bit identity on one card, in s16x1, at l-r8a's 100 MHz ([CARD-e2k.md](../studies/CARD-e2k.md), CK2 and CK3).
- **W6** (DECISION): **the nine card records made again, under v1.0's definition: done** (MEASURED, run `20261208-112704-afcbbd5`, 0 skipped; the first size at the colour try's record, run `20261208-143306-b43d5ea`, 0 skipped). **`--require-all` on both sizes at the round's tip:** still to run, track G's first step, asked of him. *Restated by the lead, 2026-12-08, evening:* **done** (MEASURED, runs `20261208-173306-8236baa`, the second size, and `20261208-173307-8236baa`, the first, each 0 skipped, at `8236baa`).

**The T rows against what was measured:**
- **T1** (ESTIMATE, now MEASURED): SLR1 under the split holds **173,679 CLB LUTs, 40.20%** of its 432,047, in l-s24p's `slr_util_placed.rpt`, against T1's 170,973 (39.6%). From the out-of-context run, 171,878 (39.8%): in the kernel the learner grows by 84,086 LUTs (114,417 - 30,331), where T1 used 83,181. **Two figures T1 did not give moved more:** SLR1's CLB sites used were 43,706, 80.94%, against round 6's 34.14% (K40); and SLR0 held 136,161 CLB LUTs (30.97%), 52 URAM and 778 DSP slices.
- **T2** (COMPUTED): the five days' card runs, from each run's first to last line on the box as the ledger's tables give them, **32 min 10 s** (1,930 s: LRN-C 67 s, round 6's 80 s, round 7's 341 s, E0's 432 s, E1's 1,010 s), COMPUTED. The card was ours from D1's start to D5's last line, 09:30:18 to 10:16:09, **45 min 51 s**, the copy-backs and judges between the days included (MEASURED, CARD-r9-records RD1). T2 said about 46 minutes with the box's host work included. T2's 6 minutes were round 6's whole day (L11); round 9 made again its F2 runs on one image (the ledger, 2026-12-07 07:27), in 80 s.
- **T3** (ESTIMATE): the out-of-context synthesis **31 min 44 s for both profiles** (s24x3 1,211 s, s16x1 693 s), against about 30 minutes; the placement **1 h 35 min 02 s**, against about 2 h; the route from it **1 h 32 min 37 s**, no image; the one more link **2 h 26 min 50 s** until the watcher ended it, no image. Each from its log, MEASURED.
- **T4** (COMPUTED): E2K's design did not take E2F's size. Its full form is 217 recordings, 13,078,528 frames, and on the card six runs: f-learner-p0 6,678,528 records and five host-loaded runs of 6,400,000, **38,678,528 records** in all (COMPUTED, from CK3), each run under 7,894,923 frames. The ruling of 07:48 gave about 38.7M frames against one pole's 57.9M.
- **T5** (ESTIMATE): **two days by the calendar.** Approved on 2026-12-07, his word read before 06:48:27; the close begun on 2026-12-08 on his word, read at about 15:51. Against four to six days, and against "a close on Friday 2026-12-11 is the earliest": the try was recorded after two links on one day, by answer 4, not waited for.

**The plan's figures the round found wrong,** each restated beside its earlier sentence (Part B of this draft lists the places):
- **Track A's packaging log** (line 72, and the answer to VR9N at line 198): already corrected after approval, `8c074f6`, under "Corrections after approval".
- **The core's DSP slices** ("What the evidence says", line 50: "the core's DSP slices are at least that", the head's 816; and the answer to VR9P at line 184): **falsified** by the kernel's out-of-context run, 2026-12-07 09:57. In the kernel the head is 240 DSP slices under s24x3 and 192 under s16x1, the core 752 and 704, the whole kernel 786 and 738. SYN-head's 624 and 816 are a head of 192 hidden multipliers in parallel, out of context; why the kernel's head is smaller was not traced.
- **L2's first sentence,** "The kernel has never been synthesised under s24x3": falsified by its own column, the out-of-context run of 2026-12-07.
- **L14 and the evidence's E1 room** (line 63, "From 12G free"): wave 0 read 9.7G free, 10,393,403,392 bytes, on 2026-12-07 at 06:50:07. Removing round 3 to 6's folders left 23,206,420,480.
- **Question 2's "Their size is not known today":** 12,703,652,183 bytes (5,483,353,818, 3,609,629,987, 3,264,180,796 and 346,487,582), by `du` on the box, 2026-12-07 06:50:07.
- **T1,** as above: 173,679 and 40.20%, not 170,973 and 39.6%.
- **T4's size** (and line 61): the full form on the card is 38,678,528 records in six runs, not 77,078,528 frames in ten pieces or more; the plan had said a shorter full form would do.
- **T5 and line 64's "Friday 2026-12-11 is the earliest":** the close began on Tuesday 2026-12-08.
- **"Shows: a first card result under s24x3"** (the *Shows:* paragraph after track G, line 107): not shown; there is no s24x3 image.
- **Wave 4's "the card day for both tries"** (line 125): the colour try ran alone, on round 8's image.

**Left, for later rounds or his word:**
- An s24x3 image and its card day: S24C's cases wait in the tree. A further link would be outside this plan, and needs his word.
- The watcher's judgment of a `--strategy` link, which runs two implementations (build.md's limit).
- `--require-all` on both sizes, and v1.0's release, step by step (track G).
- A learner that whitens (question 3; outside v1.0 by the lead's reading).
- E3's training stretch on the card; E3's blocks replayed under s24x3; a clock above 100 MHz.

**Owed by the lead at the close,** each done beside its earlier sentence under "*Restated by the lead at round 9's close:*": the watcher's two implementations (build.md); round 9's s24x3 rows (krnl.md); E2K-software.md's limit 1 and e2k.md's "The card's side" (the card day is done); the S24C and S24B docs and rtlr.md's limit 15 where they put an s24x3 card day in the future.
