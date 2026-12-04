# Round 8: recorded noise in the fabric, stage E3 on the card

Drafted by the lead on 2026-12-02. On 2026-12-01 the lead asked, "When should I draft round 8's plan, E3 on the card first?", and Logan answered: "Tomorrow at 06:00". **This is the third draft.** The first went past a verifier pass on Sonnet, VR8P; the second, which answered it, past a narrow pass, VR8N. What each found and how each point is answered are near the end. This draft goes to him with its questions.

## What binds it

- **The design:** `docs/studies/D0-rough-design.md`, approved by Logan on 2026-11-21. Its section 2 names two authorities: the model for the fabric, and `stats/` for sensitivity. Its section 8 names stage E3, "a recorded stream. Real noise from HBM, with injections. Seismic archives are the candidate. Not designed here." Round 5's parcel E3S designed it in software ([e3s.md](../model/e3s.md)).
- **His words,** in the ROADMAP's "Logan's words, as given":
  - v1.0's scope, 2026-12-01: "Wait for E3, as well as trying the 24-bit three-channel format and drift";
  - the clock, 2026-11-27: "Leave 100MHz as the goal clock for now".
- **The model is the authority for the fabric.** A recorded stream's frames are the frames `model.source.Replay` gives for its recordings. A replay in the fabric is held to them word for word, under both profiles, before any card day.
- **Each card result is bit identity on one card, in s16x1, at its image's own clock** (CLAUDE.md). E3's sensitivity is E3's software result, read back from the card's records. It adds nothing to what software says.
- **Any change to the RTL, the host or the definition is held to the model word for word.** Every bench, test and mutant passes, and any that must change is named and ruled first.
- **Only the lead touches the box and the card.** Every run of ten minutes or more is booked. CLAUDE.md's traps bind as written, 19 to 32 above all.
- **The desktop on 2026-12-02:** cft-debris holds B0523, sensitive, 08:00 to 12:00. By the terms agreed on 2026-11-30, no CPU run of ours falls inside it, an agent's included.
- **The lead's reading of "E3 on the card first":**
  - stage E3's experiment, as E3S fixed it and the lead ran it, run on the card;
  - each station's recorded held-out noise replayed from HBM by the fabric, `e0` injected by the fabric's injector, and the scores made by the fabric's core under the sets E3's software run named;
  - every record the model's, and E3's own judge then reading the card's records.

## What rounds 5 to 7 leave

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| L1 | Stage E3 in software held at every station. On 102,400 held-out injections of `e0` a station, each model at its own threshold from 307,200 signal-free scores, the judge read MPP REACHES, CDM REACHES, HDH SHORT and SRN REACHES. The study's own reading is narrower: the learner reached the matched filter at SRN, fell far short at HDH, and the run cannot say at CDM (its error too wide) or at MPP (both models blind to the pulse) | READ | `docs/studies/E3-software.md`, "The result" | that record |
| L2 | E3's layout, a station a part: 128 training blocks then 400 held-out blocks, each block 65,536 frames and one recording, replayed in order by `model.source.Replay`. Training is 8,388,608 frames, trials of 128 with `e0` at frame 64. The held-out stretch is 26,214,400 frames, trials of 256 with `e0` at frame 192, read at A + 63 + 64 g. The named model is the learner of the last 32 training blocks, 16,384 truth records, committed at A. **No window crosses a block's edge** | READ | `docs/model/e3s.md`, "The experiment's layout" | that file |
| L3 | The recordings are not in the tree. Each of the 544 kept blocks a station (16 calibration, 128 training, 400 held-out) is held to its SHA-256 in `vectors/e3s/blocks.json`. Round 7 copied them into its round's folder: 2,176 files, 282 MB, on the desktop on 2026-12-02 | MEASURED | the files under `Data/runs/2026-11-30-r7/e3-recordings` counted by `find -type f`, and `du -sh` on it, 2026-12-02; `docs/plans/R7-drift-in-the-fabric.md`, the close, wave 0 | another count |
| L4 | `model.source.Replay` reads one recording, a header and a payload. Before any frame it refuses, by name: a bad magic, version or length, REPLAY_FORMAT; a reserved field not zero, RESERVED_BITS; sample bits or channels not the profile's, REPLAY_PROFILE; a payload whose SHA-256 is not the header's, REPLAY_HASH; a sample outside the profile's range, SAMPLE_RANGE | READ | `model/source.py`, the reader's docstring and its checks | that file |
| L5 | **The fabric has no replay.** `docs/rtl/source.md`, limit 13: "Replay is not here". The fabric's source draws its noise from a table of at most 32,767 entries, which the host writes through `src_table_length` and `src_table_entry` | READ | `docs/rtl/source.md`; `spec/undertone.toml`, `[fabric] max_noise_table` and the source's registers | those files |
| L6 | **The kernel reads nothing from memory.** Its one AXI4 master, `m_axi_gmem`, is 256 bits wide and only writes; its read channels are tied off. `hw/link.cfg` puts it on HBM[0] | READ | `docs/rtl/krnl.md`, sections 1 and 7 | that file |
| L7 | One run's records fit one segment of HBM up to 8,388,484 frames. The card's HBM is 32 pseudo-channels; a segment is 2^28 bytes if "8GB" is 8 x 2^30 bytes and the segments are equal. *Restated by the lead at round 8's close (2026-12-03), from E3C's F3:* that bound is the records' alone. Beside a replay in the same segment a piece holds at most 7,894,923 frames under s16x1, and 6,547,009 under s24x3 | READ | `docs/host/lrn-c.md`, K16; `docs/studies/P03-platform.md`, P6 and P7 | those files |
| L8 | The source's block is 0xF00 to 0xF80. Its seven registers take 0xF00 to 0xF27; 0xF28 to 0xF7C, 22 words, are free. *Restated by the lead at round 8's close (2026-12-03), from RTL-R's F1:* 21 are usable. 0xF28 is a hole an earlier bench holds as "no row here", so a row there would break it. The replay's rows went into the kernel's block instead (the lead's ruling A1) | COMPUTED | `spec/undertone.toml`, `[blocks]` and `src_seed` to `cap_noise_table`: (0xF80 - 0xF28) / 4 = 22 | that file |
| L9 | The chain takes a frame every 20 clocks under s16x1 and every 60 under s24x3, the source's rate. On the card at 100 MHz under s16x1 that is about 200 ns a frame. Both figures are COMPUTED in their source | READ | `docs/ROADMAP.md`, "Routes for later", R5 and R11, each COMPUTED there | another card day |
| L10 | **Stage E1's card day loaded its sets from the host.** The sets were learned on the desktop; 51 runs on round 3's image at 100 MHz were the model's; E1's judge says of the card's parts what it said in software. Its held-out stretch was cut on a grid of 64 frames from A, and a gate holds that each piece's reads equal the continuous stream's | READ | `docs/ROADMAP.md`, round 5; `hw/e1c/cut.py`'s docstring; `tests/test_e1c_replay.py` | those files |
| L11 | The injector's store holds 1,024 truth records, and the host writes them while a run goes (`--ahead`) | READ | `docs/host/e0c.md`, "One process a piece" and X9 | that file |
| L12 | **A change to the definition makes records stale by name.** The tree's skip names today: E1-RECORD-STALE, E1C-E1-RECORD-STALE, E2-RECORD-STALE, E2F-RECORD-STALE, E3-RECORD-STALE and E0C-PREMISE-STALE for software records; E0C-CARD-STALE, E1C-CARD-STALE, LRN-C-CARD-STALE, R6-CARD-STALE and R7-CARD-STALE for card records. The first four card names skip already; R7-CARD-STALE does not | MEASURED | `grep -o -E '[A-Z0-9_-]+-STALE' tests/*.py`, 2026-12-02; the gate's verdict of 2026-12-01, six inner skips | the gate |
| L13 | Round 7 made its stale software records again side by side, twelve jobs in about 19 minutes. E2F's full run took 8 minutes 57 seconds | READ | `docs/plans/R7-drift-in-the-fabric.md`, the close, T5; `docs/studies/E2F-software.md` | another run |
| L14 | The host refuses an image built under another definition, IMAGE_SPEC. So a change to the definition needs a new image before any card day | READ | round 4's plan; `docs/VALIDATION.md` | the library |
| L15 | Round 7's full link closed at 100 MHz with the split floorplan, its kernel clock +0.169 ns, in 2 h 02 min 05 s. Its incremental link failed in `write_bitstream`. The out-of-context check times a block from register to register and nothing else; that limit cost round 7 a link | READ | `docs/rtl/krnl.md`, K45; `docs/rtl/rtle.md`, sections 16 and 18; CLAUDE.md, trap 31 | another link |
| L16 | E1's card day kept 7.9 GB of records, traces and logs on the desktop. The box's /data is tight, and another project's card driver stops under 5 GB free | READ | `docs/studies/CARD-e1.md`, limit 9; CLAUDE.md, trap 25 | those files |

## What the evidence says

- **E3 on the card needs one new thing in the fabric: frames read from memory.** The fabric has no replay (L5), and the kernel reads nothing from memory (L6). The injector, the core and the learner need no change: a replayed frame enters the injector where a noise frame does today.
- **The model needs no change, by the lead's reading.** The fabric would read a payload, not a recording with its header (L4). So the host checks each recording's header and hash on the desktop, and against `vectors/e3s/blocks.json`, before it writes the payload into a buffer. The model's frames for a run are then `Replay`'s frames of the same recordings, in order, as E3's software run made them. That reading is BELIEVED. RTL-R's design confirms it, or names a change to the model, which is then written there first.
- **A change to the definition is needed.** The replay needs registers (its buffer, and how a run takes its frames from it) and refusal names for its own faults: a buffer misaligned or shorter than the run, and a read answered with an error, as MEMORY_WRITE is for a write. The source's block has room (L8).
  - The change makes six software records stale (L12). The lead makes them again, as round 7 did (L13).
  - R7-CARD-STALE joins the four card skips. By v1.0's reading, the card records are made again last, under the final definition.
- **The held-out stretch cuts cleanly at a block's edge.** No window crosses a block's edge, and a block is 65,536 frames, 1,024 reads of the grid of 64 (L2). So a piece that starts at a block's first frame reads every window as the continuous stream does, once its injector's schedule is moved to its first frame. That must still be held by a test, as E1's card day held its cut (L10).
  - A piece of 100 blocks is 6,553,600 frames, under the 8,388,484 frames of records one buffer holds in a segment (L7). The held-out stretch is four such pieces a station.
  - A piece's records take most of a segment (T2). So the replay's payloads go on another segment, or are loaded a piece at a time. Which is RTL-R's and E3C's design.
- **The training stretch need not run on the card** while the sets are the host's (L10). E3's whole held-out stretch, at four stations and for two sets, is 32 runs and about 42 seconds of card time if the replay keeps the source's rate (T1).
- **The records are the round's largest cost on the box.** 32 runs kept whole are 6.7 GB of records (T1), against a /data that is tight (L16). *Restated by the lead at round 8's close (2026-12-03):* 4.4 GB at 21 bytes a record (T1, restated); the box kept 69,645,261 bytes of the full form. How much the box keeps, and how the rest is judged before it is removed, is E3C's design. One way is a hash of each piece's records against the model's, with only the records E3's judge reads kept (one in 64).
- **Replay serves later rounds too.** A stream made on the desktop could be replayed with no new generator in the fabric. That is why the lead puts replay before the two tries of v1.0 (question 4). It is BELIEVED, and no part of this round depends on it.
  - **The model makes no coloured noise today.** Noise-colour drift needs D8's coloured-noise form, the whitened filter, which D0 section 6 holds as believed and uncommitted. Its source is committed before any comparison is made against it (the ROADMAP's reading of his v1.0 word). Replay would carry such a stream to the card; it would not make it.

## What round 8 could be

**A. The replay in RTL.** A parcel, RTL-R, in `rtl/`, `rtl/tb/benches.toml`, `docs/rtl/`, `hw/` (the packaging and `link.cfg`) and `tests/`.
- **Its design first, ruled by the lead:**
  - where the read path sits: the master's read channels, or a second master on another segment;
  - how frames are fetched ahead of the source's offer, so that a run never waits on memory;
  - how a short buffer, a misaligned one and a read error are refused;
  - its registers in the source's free words (L8), under both profiles.
    *Restated by the lead at round 8's close (2026-12-03):* the design put them in the kernel's block, 0xE3C to 0xE5F, the lead's ruling A1 (the close, Track A).
- **Held to the model word for word:** the frames the fabric offers equal `Replay`'s; and through the kernel, every record equals the model's run of the same recordings, under both profiles.
- **New mutants,** each a fault the change could bring: a frame skipped, a frame repeated at a burst's edge, samples in the wrong byte order, a read from the wrong address, a read error not refused, the noise table's frames offered in replay's place.
- **Its out-of-context check states its limit** (L15): a block whose inputs come from another SLR is judged by a link.

**B. The definition.** The lead's, from RTL-R's ruled design:
- the replay's registers and refusal names, and a capability only if question 7 takes it;
- then `python tools/gen_spec.py` and its three generated copies, committed together.

**Then the stale software records are made again under it, by the lead, booked** (L12, L13): E1's six parts, E2's full part, E2F's full part, the premise and E3's four stations.

**C. E3 on the card's cases.** A parcel, E3C, in `host/`, `hw/e3c/`, `docs/host/` and `tests/`:
- **the replay buffer in the library:** a call that writes a payload into a buffer the run reads, after the recording's header, its SHA-256 and `blocks.json`'s hash are checked;
- **the cut:** each station's held-out stretch in four pieces of 100 blocks, each piece's reads held equal to the continuous stream's (L10);
- **the model's expectations,** made on the desktop before the card runs;
- **a judge,** as E1C's is:
  - each piece's records against the model's;
  - then E3's own judge on the card's records, which must print what it printed in software;
- **what the box keeps** of 6.7 GB of records, and how the rest is judged before it is removed (T1, L16);
- **a box script** for the day, on round 7's pattern.

**D. E1 by the fabric's own learner, if question 3 takes it.** A parcel, E1F, in `tests/`, `docs/model/`, `hw/e1f/` and `docs/host/`. No RTL changes.
- **E1's experiment cast for the fabric's learner,** as E2F cast E2: the learner makes its set in the fabric, commits land F frames after their update, and the held-out stretch starts after the last commit and a probe stretch that shows the set.
- **A new software run,** the authority for the fabric's E1, with its injection sets hashed and committed before it; a short form in the gate and a full run, the lead's.
- **Its cases, expectations and judge for the card,** reusing E2C's code where it fits.

**E. The provenance gate's row, if question 3 takes it.** A small parcel, PROV, in `tests/` and `tests/gates.toml`:
- a test named `test_gate_provenance__...` on `hw/manifest.py`'s check: a bitstream from another build refused, the right one accepted (D0's row);
- its controls, D0's: a manifest written by hand, and a checker that refuses everything.
- It closes the sixteenth of D0's gates.

**F. The build and the card.** The lead's, on the box and the card, booked:
- **the out-of-context check** on the changed blocks, read as register to register only (L15);
- **a full link at 100 MHz,** the split floorplan by default. A full link and not an incremental one, since round 7's incremental link failed (L15). That is the lead's call, his to overturn;
- **the card day:** E3's 32 runs; E1F's runs if question 3 takes it. The from-step image's question stays as round 6 left it.

*Shows:* bit identity of recorded noise in the fabric, read from HBM, with the card's records giving E3's software readings again. *Does not show:* any sensitivity fact on the card that software does not hold; E3 with a set learned in the fabric, unless question 1 takes it; s24x3; noise-colour drift.

**Not in this round:**
- a try of s24x3 on the card, and a try of noise-colour drift (question 4);
- the stale card records, made again last under the final definition;
- a clock above 100 MHz (his word of 2026-11-27);
- E3's curve on the card: its three learners are reported, not judged, in software;
- the training stretch on the card, while the sets are the host's.

**Recommended: A first; B when RTL-R's design is ruled; C beside A; D and E beside both, by question 3; then F.**

## The waves

| wave | what | whose | waits for |
|---|---|---|---|
| 0 | `r8` cut; the recordings' hashes against `blocks.json`; the box's /data read | the lead | approval |
| 1 | RTL-R's design; E3C's design; E1F's and PROV's designs and builds | parcels | wave 0 |
| 2 | the definition (B), and the stale software records made again | the lead | RTL-R's design ruled |
| 3 | RTL-R built; E3C built; E1F's full run, the lead's | parcels; the lead | wave 2 |
| 4 | the out-of-context check and the link | the lead | RTL-R merged |
| 5 | the card day | the lead | the image; E3C merged; a card booking |
| 6 | the round's close | the lead | wave 5 |

## What the round is for

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| W1 | The RTL's replay offers `Replay`'s frames word for word, and through the kernel every record is the model's run of the same recordings, under both profiles; every bench passes and every new mutant fails as named, in the gate's second size | DECISION | track A | RTL-R's benches |
| W2 | An image with the replay closes at 100 MHz with the split floorplan | BELIEVED | L15: round 7's image closed at +0.169 ns; the change is one block and a read path | the link |
| W3 | On the card, E3's 32 runs are the model's word for word, and E3's judge prints of the card's records what it printed in software | BELIEVED | each card day so far; L2, L10 | the card day |
| W4 | Each held-out piece cut at a block's edge reads every window as the continuous stream does | BELIEVED | L2: no window crosses a block's edge | E3C's test |
| W5 | Nothing earlier breaks: both sizes of the gate pass at the round's tip, every stale record of L12 made again or skipped by name and stated | DECISION | each round so far | the gate |
| W6 | If question 3 takes them: the fabric's E1 in software, its rules held and its named model judged, then on the card word for word; and the provenance gate's row, with its control | DECISION | tracks D and E | E1F's run; the registry |

## Other figures

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| T1 | E3 on the card: 4 stations x 4 pieces x 2 sets = 32 runs of 6,553,600 frames, 209,715,200 frames in all; 6,710,886,400 bytes of records kept whole, and about 105 MB if one record in 64 is kept. **If the replay keeps the source's rate,** a frame every 20 clocks, that is about 41.9 s of card time at 200 ns a frame; the replay's rate is RTL-R's design. *Restated by the lead at round 8's close (2026-12-03), from E3C's F1:* 6,710,886,400 bytes are the HBM buffer's 32-byte slots. The records the box writes are 21 bytes each: 4,404,019,200 bytes whole for the 32 runs, and the reads kept, one in 64, 68,812,800, not 104,857,600. On the card day every replay's `rpl_late` read 0: the replay kept the source's rate | COMPUTED | L2, L9; 100 x 65,536 = 6,553,600; 32 x 6,553,600 = 209,715,200; x 200 ns = 41.94 s; x 32 bytes = 6,710,886,400; / 64 = 104,857,600 | the card day |
| T2 | The replay's payloads: a station's held-out stretch is 52,428,800 bytes under s16x1, and the four stations' 209,715,200 bytes, 200 MiB, which alone fit in one segment of 2^28 bytes. **A piece's records also take 209,715,200 bytes,** on the segment the kernel writes. So the payloads and a piece's records do not fit in one segment together, 400 MiB against 256. *Restated by the lead at round 8's close (2026-12-03), from E3C's F2:* a piece's own payload does fit beside its records, under s16x1: 222,830,464 of 268,435,456 bytes, with a 4 KB guard. So a piece at a time needed no second segment, and the card day ran so. Under s24x3 a piece of 100 blocks does not fit | COMPUTED | 26,214,400 x 2 = 52,428,800; x 4 = 209,715,200 = 200 x 2^20; 6,553,600 x 32 = 209,715,200; L6, L7 | RTL-R's design |
| T3 | The stale software records are thirteen jobs: round 7's twelve and E2F's full part. Side by side, about 20 to 30 minutes, as the desktop's other work allows | ESTIMATE | L13: twelve in about 19 minutes; E2F's 8 min 57 s | the runs |
| T4 | The round's box time is an out-of-context check of about 25 minutes and one full link of 2 to 4 h | ESTIMATE | round 7's close, T6: its out-of-context check 24 min 50 s for three runs; round 6's full link 4 h 00 min 29 s; round 7's 2 h 02 min 05 s (L15) | the round |
| T5 | The round takes three to five days by the clock, bounded by RTL-R and the box | ESTIMATE | round 7's two days, which changed two blocks and added none; round 6's four | the round |

## How the round is held

As round 7, with what it taught:
- **Parcels and verifiers named in every dispatch.** Round 7's were parcels on Opus and verifiers on Sonnet; question 5 asks again, since his word on models has been given round by round.
- **The box's first live run of new code finds faults the desktop cannot.** So E3C's code runs there before the card day, and a fix comes back to its parcel with a test.
- **A verifier's plants include an assertion taken out of a test** and a figure in prose beside a row the verifier checks: the two kinds missed in round 7.
- **Every start on the box is one `nohup setsid` command in its own ssh** (trap 26). A watcher's `pgrep` cannot match itself (trap 24). Ledger headings are copied from `date`.
- **A long run's booking is checked against its end** (trap 22), and no CPU run of ours falls inside another project's sensitive window.

## What this plan does not settle

- **The replay's design:** where its read path sits, how far ahead it fetches, its rate, its registers and refusals. RTL-R's design, ruled.
- **Where the payloads sit:** on another segment, or loaded a piece at a time, since a piece's records take most of the kernel's segment (T2). RTL-R's and E3C's designs.
- **Whether the model needs a change.** The lead's reading is that it does not; RTL-R's design says.
- **What the box keeps** of each run's records, and how the rest is judged first. E3C's design, ruled.
- **Whether the recordings on the desktop are still each their `blocks.json` hash.** Read in wave 0.

## Questions for Logan

1. **Which sets score E3 on the card?** *(Recommended)* The host's: the named learner's and the matched filter's sets from E3's software run, loaded as E1's card day loaded its own. Or the learner in the fabric, making E3's named set from the last 32 training blocks. That needs E3 cast for the fabric's learner first, a new software run, as E2F was for E2.
2. **How much of E3 runs on the card?** *(Recommended)* All four stations' whole held-out stretch, both sets: 32 runs, about 42 seconds of card time at the source's rate (T1). Or the named learner's set alone, with the matched filter's scores from the model's run. Or one station.
3. **What else this round takes.** *(Recommended)* E1 by the fabric's own learner (track D) and the provenance gate's row (track E), beside E3. Neither changes the RTL. Both are in v1.0's list as the lead read his word of 2026-12-01: it kept the six items the lead recommended and added E3 and the two tries (ROADMAP, round 7's open item 3). Or E3 alone.
4. **When the two tries are made.** *(Recommended)* Round 9, together: an s24x3 image tried on the card, and noise-colour drift tried by replaying a coloured stream. The model makes none today: its coloured-noise form and the whitened filter are written and committed first. Or the s24x3 image linked in this round, after this round's own link.
5. **Models.** *(Recommended)* Parcels on Opus and verifiers on Sonnet, named in every dispatch, as round 7. His word on models has been given round by round, so it is asked again.
6. **Card and box time.** *(Recommended)* As round 7: the card day in a weekday daytime window booked with cft-fp256's lead, outside their nightly card (S001, 18:00 to 07:45, read on the TimeSheet 2026-12-02); box links at nice 19 on our own shared bookings in their windows.
7. **A capability for the replay.** *(Recommended)* None: an image of an earlier definition is refused anyway (L14), as round 7's question 3 found for the injector's pulses. Or a capability register naming the replay, in the same change.

## The verifier's pass, answered

**VR8P, on Sonnet,** read the first draft on a sealed clone with four faults the lead planted, and found all four. Its other points on the lead's own text, each answered in this draft:

| its point | the answer |
|---|---|
| T2 put the payloads in one segment, where a piece's records take 200 MiB of the kernel's: together 400 MiB against 256 | T2 restated; where the payloads sit is RTL-R's and E3C's design, and the plan does not settle it |
| L7's bound is the records buffer's, not the payload's | the cut's bullet names it so |
| L9 is labelled READ where its source rows are COMPUTED | READ kept: this plan labels a figure taken from another document READ, and the row now says they are COMPUTED there. That is the lead's call |
| T1's card time holds only if the replay keeps the source's rate | T1 says so; the rate is RTL-R's design |
| "no capability" extended round 7's ruling without asking | question 7 |
| the full link over an incremental one was stated flatly | the lead's call, his to overturn, in track F |
| "both are in v1.0's list" is the lead's reading | question 3 says whose |
| the model makes no coloured noise; the drift needs the whitened filter first | "What the evidence says" and question 4 name the dependency |
| T4 cited L15 for the out-of-context check's time | round 7's close, T6 |
| T5's "no new block" was loose: round 7 changed RTL | "changed two blocks and added none" |

**VR8N, on Sonnet,** read the second draft's changes on a sealed clone with two faults the lead planted, and found both. Its other points, each answered in this draft:

| its point | the answer |
|---|---|
| the answer on L9 claimed VR7P had ruled on READ against COMPUTED; VR7P ruled on MEASURED against READ | the answer restated as this plan's own convention, the lead's call |
| question 2 and the evidence's training-stretch bullet gave 42 seconds without T1's condition | each says "at the source's rate" |

This third draft went past no verifier.

## Logan's word (2026-12-02, verbatim)

The lead had put the seven questions to him, each with its recommendation, as one question: "Approve round 8's plan with every recommendation?", with the plan's file sent to him.

> Approve all

*The lead's reading.* Round 8 runs as this plan has it, each question answered as recommended:

1. **E3's sets on the card are the host's:** the named learner's and the matched filter's, from E3's software run.
2. **All four stations' whole held-out stretch, both sets,** 32 runs.
3. **E1 by the fabric's own learner (E1F) and the provenance gate's row (PROV)** run beside E3.
4. **The two tries are round 9's,** together.
5. **Parcels on Opus and verifiers on Sonnet,** named in every dispatch.
6. **The card day** is in a weekday daytime window booked with cft-fp256's lead. Box links run at nice 19 on our own shared bookings in their windows.
7. **No capability** for the replay.

The waves run as written above. His word is not leave to push.

## The round's close (2026-12-03), restated by the lead

His later words in the round, each verbatim with the lead's reading, are in the ROADMAP's "Logan's words, as given": "Yes, pause and resume" (2026-12-02) and "Close round 8" (2026-12-03). The round's record is VALIDATION.md's round 8 entry; its ledger is `Data/runs/2026-12-02-r8/ledger/lead.md`, not committed.

- **Wave 0: done.** `r8` cut from `r8-plan`'s tip, `cdae31b`, at 07:53:44. The box's /data had 12G free of 234G, round 3 to 6's folders still there. **All 2,176 recordings hold their payload's SHA-256 in `vectors/e3s/blocks.json`**, 544 a station, each 56 + 131,072 bytes (10:48:24 to 10:48:26, after B0523's release). So the plan's open point on the recordings is answered.
- **Track A, the replay in RTL: done** (RTL-R, `4559618`, and its Q10, `d15c007`; [rtlr.md](../rtl/rtlr.md)).
  - **The read path is `m_axi_gmem`'s read channels,** no second master; `hw/kernel.xml`, `hw/package_kernel.tcl` and `hw/link.cfg` are unchanged. Frames come at the source's rate, never faster, in bursts that never cross 512 bytes, asked for only while the queue has room.
  - **Its registers are the kernel's, not the source's** (the lead's ruling A1; the plan left the design open): five rows at 0xE3C to 0xE5F, and the refusals in `krn_refusal`. Rows in the source's block would have needed new ports on `source.sv`, which two other parents instantiate.
  - **The model needed no change,** as the plan's reading had it: the fabric reads a payload and never a header, and the host checks each recording's header, its hash and `blocks.json`'s before it writes the payload.
  - **W1 holds:** the gate's second size at `f209bd0`, every bench passing under both profiles and every mutant failing as named, RTL-R's 21 among the 289 runs; with Q10, 412 tests in 54 runs of 48 benches, 175,632 records identical to the model's.
  - The plan's mutants are there: a frame skipped (`a-frame-skipped`), a beat read twice at a burst's edge, samples big-endian, a read from the wrong address (`first-frame-ignored`), a read error taken (`read-error-taken`), and the noise table's frames in the replay's place (`replay-start-runs-the-noise`).
  - **Its out-of-context check states its limit** (rtlr.md section 10): under s16x1, 1,592 LUTs, 1,471 registers, WNS +6.561 ns, 0 failing; read as register to register only.
- **Track B, the definition: done** (`2aba270`, on `lead/r8-spec`). Five rows, four names (REPLAY_ALIGN 57, REPLAY_SIZE 58, REPLAY_OVERLAP 59, MEMORY_READ 60), no capability (question 7). Its hash begins 7f0620d6.
  - **Its second size could not pass** until RTL-R's rows were built. So the change went onto a lead branch and reached `r8` with RTL-R, as round 7's did.
  - **The stale software records were made again** (`34fd60a`): thirteen jobs, side by side, 11:02:18 to 11:29:49. Each part equals the committed one in every key but the definition's hash, and each judge's output is the committed one byte for byte. The six skips L12 named stopped.
- **Track C, E3 on the card's cases: done** (E3C, `7f09851`; [e3c.md](../host/e3c.md)).
  - **The cut:** each station's held-out stretch in four pieces of 100 blocks at A + 6,553,600 q, each piece's reads held equal to the continuous stream's under both profiles (the gate `replay`). **W4 holds** there, and on the card day each station's premise was EQUAL.
  - **Where the payloads sit:** in the records buffer's memory group, a piece at a time (E3C's F2, below). The plan's open point is answered so.
  - **What the box keeps:** `keep.py` judges each run by its 100 blocks' SHA-256 and keeps the reads, one record in 64, and the first 64 records; the rest is removed after keep's exit 0. 69,645,261 bytes came back for the full form.
  - **The judge:** E3's own `evaluate` on the card's learned reads, made only when the card's matched reads equal the statistics' at every read; then E3's own judge on the four card parts, its output byte for byte.
  - **The replay call:** `Library.replay`, one Allocate, one Fill with a guard of 4,096 bytes of 0xA5, one WriteMany with `rpl_mode` last; held against the RTL by RTL-R's Q10 before the card day.
- **Track D, E1 by the fabric's own learner: done** (E1F, `4897f7c` and `428230d`; [e1f.md](../model/e1f.md), [E1F-software.md](../studies/E1F-software.md)).
  - **The software run, the lead's, PASS:** the named set 50,010 of 100,000, -0.05 se against E0's figure, inside the tolerance, as predicted before the run.
  - **The cut departs from E1C's stated cut** (E1F's ask 4, ruled): E1C's would make the learner's first piece 8,513,536 frames, over one buffer's 8,388,484.
- **Track E, the provenance gate's row: done** (PROV, `e947020`; [prov.md](../rtl/prov.md)). The row `provenance`, 9 gate tests and 18 controls; `check --commit`, the lead's X1; the card-day scripts calling it, X2. **Every one of D0's sixteen gates has a row.**
- **Track F, the build and the card: done.**
  - **The out-of-context check** of `krnl_replay` under both profiles at 100 MHz, 13:50:14 to 13:53:50: 0 failing endpoints each.
  - **A full link of `174246a`** with the split by default: it closed. The kernel clock's slack +0.267 ns (the design's +0.055, on a platform transceiver clock; [krnl.md](../rtl/krnl.md), K46), DATA_CLK 100 asked and achieved, HBM 450, in 2 h 03 min 36 s. **W2 holds.** The image is `r8`'s RTL: `git diff 174246a d15c007 -- rtl spec hw ':!rtl/tb'` is empty.
  - **The card day: done on 2026-12-03, 08:15:05 to 08:31:08, every step PASS** ([CARD-r8.md](../studies/CARD-r8.md)), in a weekday daytime window booked with cft-fp256's lead (question 6).
    - **W3 holds:** E3's 32 runs, each IDENTICAL; each station's card part E3's committed part key for key; E3's judge printing its software output byte for byte. The short form's three runs too, its control s-swapped SEEN at record 1.
    - **W6 holds:** E1F's short and full forms on the card, every record the model's, the probe's set the model's named set at all 64 taps; and the provenance gate's row, with its control.
  - No from-step image was made this round, so its question stays as round 6 left it.
- **W5 holds, with nine skips by name.** Both sizes pass at `f209bd0`, and the second at `d15c007`'s tree, each with nine inner checks skipped by name, every one a card record's. The software records of L12 were made again, and their skips stopped. **R7-CARD-STALE joined the card skips,** as "What the evidence says" foresaw. At the close, the first size, run `20261203-194007-d15c007`: PASS for the first size with the same nine skipped by name, 2979 tests, 0 failed.

**The questions, as they fell:**
1. **The host's sets scored E3 on the card:** the named learner's and the matched filter's, E3C training the named set again on the desktop and holding it to E3's committed part (LEARNED_SET).
2. **All four stations' whole held-out stretch, both sets: 32 runs,** and the short form's three before them.
3. **E1F and PROV ran beside E3,** and both reached the card day: E1F's two forms on the card, and PROV's `check --commit` before each form.
4. **The two tries are round 9's.** Not begun.
5. **Parcels on Opus and verifiers on Sonnet,** named in every dispatch. The close's two agents were on Opus.
6. **The card day** was Thursday 2026-12-03, 08:15 to 10:45 (B0626, u50, exclusive; B0627, box, sensitive), booked with cft-fp256's lead, and released at 08:33:35 and 08:36:09. The link ran at nice 19 on our own shared booking (B0625), released at 17:56:04.
7. **No capability** for the replay.

**The T rows against what was measured:**
- **T1:** 32 runs of 6,553,600 frames, 209,715,200 in all, as computed. **Its bytes were the HBM buffer's 32-byte slots** (E3C's F1, below): the records the box wrote were 21 bytes a record, 4,404,019,200 whole for the 32 runs, and the reads kept 68,812,800, not 104,857,600. The card's own time was not taken apart from the host's: the full form's run folder was written from 08:15:58 to 08:27:13, about 21 s a run with the host's work. **The rate's condition held:** `rpl_late` read 0 in each of the 35 replay runs, so the replay kept the source's rate.
- **T2:** the four stations' payloads and a piece's records do not fit one segment together, as T2 said. **A piece's own payload does,** under s16x1: 222,830,464 of 268,435,456 bytes (E3C's F2). So a piece at a time needed no second segment, and the day ran so.
- **T3:** thirteen jobs side by side, 11:02:18 to 11:29:49: 27 min 31 s (COMPUTED from the ledger's times), inside the ESTIMATE's 20 to 30 minutes, on a desktop the parcels' work shared.
- **T4:** the out-of-context check took 3 min 36 s for its two runs (107 and 109 s), against the ESTIMATE's about 25 minutes, which was round 7's three runs of larger blocks; the full link 2 h 03 min 36 s, inside 2 to 4 h.
- **T5:** two days by the calendar: approved 2026-12-02, read at 07:53; the card day done 2026-12-03 08:31; the close begun on his word, read at 18:39. Against three to five.

**The plan's figures the round found wrong,** each restated beside its earlier sentence (Part B of this draft lists the places):
- **T1's bytes** (E3C's F1, the round's ledger 08:17): 6,710,886,400 bytes are the HBM buffer's 32-byte slots. `records.bin` holds 21-byte records: 4,404,019,200 bytes whole, and the reads kept 68,812,800, not 104,857,600.
- **T2's reading** (E3C's F2): under s16x1 a piece's own payload fits beside its records in one segment, 222,830,464 of 268,435,456 bytes, so a piece at a time needs no second segment for E3. Under s24x3 a piece of 100 blocks does not fit (e3c.md, E11).
- **L7's bound beside a replay** (E3C's F3): beside a replay in the same segment, a piece holds at most 7,894,923 frames under s16x1, not 8,388,484, which is the records' bound alone.
- **L8's free words** (RTL-R's F1, the round's ledger 08:28): 21 usable words, not 22. 0xF28 is a hole an earlier bench holds as "no row here", as 0xE38 is in the kernel's block.

**Left, for later rounds or his word:**
- The two tries of v1.0: s24x3 on the card, and noise-colour drift. By question 4, round 9's.
- The nine card skips, made again last, under the final definition; then `--require-all`.
- E3's training stretch on the card, the named set made by the fabric's learner (question 1 left it out).
- s24x3 for the replay: a piece of 100 blocks does not fit beside its records in one segment (rtlr.md, limit 15).
- A clock above 100 MHz, his goal; outside v1.0 by the lead's reading.
- W9 of round 7, an incremental link's time on a larger change, and a link the judge refuses, live.
- The out-of-context check times register to register only.
- Round 3 to 6's folders on the box.

**Owed by the lead at the close.** Each is done at the close, beside its earlier sentence, under "*Restated by the lead at round 8's close (2026-12-03)*": VE1F2's relative paths (e1f.md, limit 19); VE3C's four assertions (e3c.md, section 2 and limit 18); VQ10's three points (rtlr.md, section 7, limit 20 and RR15); the link's row (krnl.md, K46); and every sentence of the round's documents that put the card day or the out-of-context check in the future (VALIDATION.md, round 8's "Changed after the last pass", lists each).
