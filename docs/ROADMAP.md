# Roadmap

The lead's file. It holds Logan's decisions as he gave them, the plan of record, and how rounds are held. A parcel does not edit it.

## Where the project stands (2026-12-16)

- **After v1.1, parcel VIZ2 (2026-12-16): figures for the README.** On Logan's word "Lets do a small visuals parcel, ...": three figures made by `viz/` from committed records (E2W, E3W's four stations, and the card under v1.1's definition), one diagram drawn by hand of how a run goes through the card, and the README's section "At a glance" showing them with round 5's pulses. Each commit on a first size PASS; its verifiers found 4 of 6 planted faults and one real error in the diagram, fixed. Merged into `main` on his word "Merge and push", and that evening's "Go ahead and take care of it tonight"; `main` alone pushed. It adds no claim. The record is in [VALIDATION.md](VALIDATION.md), 2026-12-16, parcel VIZ2.
- **Round 10 (2026-12-10 to 15), v1.1's first round, the learner that whitens from the model to the card, on the local branch `r10`. Closed on Logan's word of 2026-12-15, "Go ahead with the close tonight, nice work today". `main` has not moved: on his word of 2026-12-11, "Yes push the branch for a backup", `r10` alone was pushed as a backup at `4f2a80f`, and `origin/r10` is still there; the round's later commits are not pushed.** *Then* released as v1.1 on his words of 2026-12-16, "Yes, go ahead with the release" and "Yes go ahead with all four". `main` and `r10` were pushed at `f6265a8`, the annotated tag `v1.1` was put there, and [the GitHub release "Undertone v1.1"](https://github.com/loganw234/Undertone/releases/tag/v1.1) was published (VALIDATION.md, 2026-12-16). Approved by Logan on 2026-12-10, "Approved, along with longer training windows if needed": the learner that whitens, from the model through software, RTL and the kernel to the card; s24x3 on the card; every card record made again under v1.1's definition. The record is in [VALIDATION.md](VALIDATION.md), round 10's entry, and the plan's close ([plans/R10-v1.1-the-learner-that-whitens.md](plans/R10-v1.1-the-learner-that-whitens.md)).
  - **Four parcels on Opus, verified on Sonnet:**
    - LRN-W, the learner that whitens, in the model: the host sets its order, 0 to 2, and at order 0 it is v1.0's learner word for word ([model/lrn-w.md](model/lrn-w.md));
    - RTL-W, its RTL, wired into the kernel and held to the model under both profiles ([rtl/rtlw.md](rtl/rtlw.md));
    - EW, stages E1 and E2 cast for that learner, E1W and E2W, in software and for the card ([model/ew.md](model/ew.md), [host/ew.md](host/ew.md));
    - E3W, stage E3 cast for it on E3's four stations, in software and for the card, in two parts ([model/e3w.md](model/e3w.md), [host/e3w.md](host/e3w.md)).
    The verifiers found 21 of 21 planted faults, the plan's passes among them: the plan's 6 of 6 (VR10P 4 of 4, VR10N 2 of 2) and the round's own 15 of 15 (VLRN-W, VRTL-W, VEW, VEW2 and VE3W, 3 of 3 each). With the closing verifier VCLOSE10, 23 of 25: it found 2 of its 4, a prose figure beside its row and his word altered, and missed an assertion taken out of a test and a test's helper weakened (VALIDATION.md, round 10's closing verifier). With its narrow pass VNARROW10, 2 of 2, **25 of 27**. Every verifier was on Sonnet.
  - **One change to the definition,** the lead's, committed on `lead/r10-spec` as `4c21eeb` (the ledger, 2026-12-10 06:44): `[learn] order_max = 2` and `law_frac_bits = 24`; the rows `lrn_order` at 0xD58 and `lrn_cap_order` at 0xD5C; the refusals LEARN_ORDER 61 and WHITEN_LAW 62. Its hash begins `2f704b5f`. The software records it made stale were made again under it, every judge's output unchanged (the ledger, 09:58), and merged as `d12f8e5`. The card records it made stale were made again on v1.1's card day (below).
  - **The gate, the lead's P0-10 and P0-11** (`4d9de6e`): the runner takes an interpreter only if it runs, refuses a `PYTHON` that does not, PYTHON-DOES-NOT-RUN, and keeps each run's invocations (CLAUDE.md, trap 40). `a7c300f`: the gate names every inner skip, not the first 20.
  - **The stages in software, by the statistics' authority** (the full runs of 2026-12-14, run `run-123643`, 12:36:44 to 12:57:23):
    - **E1W: PASS** ([studies/E1W-software.md](studies/E1W-software.md)). The named set at order 2 finds 50,241 of 100,000 held-out injections, 0.50241, against E0's efficiency 0.5003: +0.69 se, inside.
    - **E2W: PASS** ([studies/E2W-software.md](studies/E2W-software.md)), trained on 4,096 windows by his word "along with longer training windows if needed". In round 9's colour the named set finds 18,767 of 50,000, 0.37534: a gain of +0.22302 over the frozen model's 0.15232, z +50.03, and it reaches the whitened filter's 0.3749, +0.10 se. Round 9's reset learner gained -0.00548 in the same colour.
    - **E3W: the experiment held at every station** ([studies/E3W-software.md](studies/E3W-software.md)), a try recorded whatever it found: MPP REACHES, CDM AHEAD, HDH SHORT and SRN SHORT. HDH's SHORT was predicted before the run; SRN's was not, its prediction REACHES.
  - **The kernel out of context with the learner that whitens,** 2026-12-10 (the ledger, 10:29; [rtl/krnl.md](rtl/krnl.md)): no register-to-register path failing at 100 MHz under either profile; 195,583 CLB LUTs under s24x3, +18,280 over v1.0's 177,303, and 86,347 under s16x1, +9,462 over 76,885.
  - **Three images, each a plain full link at 100 MHz, the kernel's clock read as DATA_CLK** ([rtl/krnl.md](rtl/krnl.md)):
    - **`l-s24a`,** the first s24x3 image: v1.0's RTL and definition at `cb17547`, 05:32:50 to 09:00:34 on 2026-12-10, 0 failed nets, kept as `img-s24a`. Its script's manifest check could not find `xclbinutil`; run by hand with XRT's setup, it passed (the ledger, 09:04).
    - **`l-v11a`,** s16x1 of `d12f8e5`, 13:18:09 to 15:24:14, 0 failed nets, WNS +0.055 ns, kept as `img-v11a`.
    - **`l-v11b`,** s24x3 of `d12f8e5`, 15:30:51 to 20:30:53, paused 45 min 23 s over the start of cft-fp256's night by agreement (17:55:20 to 18:40:43), 0 failed nets, WNS +0.045 ns, kept as `img-v11b`.
  - **On the card, two days, bit identity by the model's authority:**
    - **S24C's day, 2026-12-11** on his word "Yes, Friday 08:00" ([studies/CARD-s24c.md](studies/CARD-s24c.md)): the first s24x3 card day, on `img-s24a` under v1.0's definition, 08:01:13 to 08:02:50 by the box's clock; 12 runs, every one IDENTICAL. Recorded as `4f2a80f` on his "Yes commit it", its files held by their hashes as a record of v1.0's definition.
    - **v1.1's card day, 2026-12-15** ([studies/CARD-v11.md](studies/CARD-v11.md)): D1 to D11, 08:00:09 to 09:49:58 on the card. D1 to D8 made every older card record again under v1.1's definition, D8 (S24C) on `img-v11b` and the rest on `img-v11a`; D9 to D11 are the first card records of E1W, E2W and E3W, the learner that whitens learning in the fabric, E3W's on E3's recordings replayed from HBM. Every run IDENTICAL, every judge PASS, the card HEALTHY at every start. Recorded as `14542ce` on his "Yes, commit it"; the first size with `--require-all` on that tree passed, 3,926 tests, 0 skipped (run `20261215-151248-1ae3248`).
    - It is bit identity, on one card: in s16x1 on `img-v11a`, in s24x3 on `img-v11b` and on `img-s24a`, each at 100 MHz. E1W's, E2W's and E3W's readings on the card are software's results given again by the card's records, and add nothing about sensitivity on the card.
  - **The box:** `/data/undertone-r10` removed on 2026-12-15 at 11:17:52, after each of its files was found on the desktop by SHA-256 or accounted for (the ledger, 11:18). Round 9's `/data/undertone-r9`, 75M, is left.
  - **Not yet shown:**
    - a clock above 100 MHz;
    - any sensitivity on the card that software does not hold, and sensitivity under s24x3;
    - a law above order 2 in the fabric: orders 3 to 8 are measured in software only, for the record (E3W);
    - covariance between channels, and live data;
    - an incremental link's time on a larger change (W9).
    v1.1's release is still to run, each step asked of him: `--require-all` on both sizes, the README's "v1.1: what it claims", the push, the tag `v1.1` and the GitHub release. *Restated on 2026-12-16:* each step is taken on his word, and v1.1 is released: the tag `v1.1` on `f6265a8`, and the GitHub release published at 10:50:44.
- **Round 9 (2026-12-07 and 08), v1.0's two tries and the card records made again, on the local branch `r9`. Closed on Logan's word of 2026-12-08, "Start the close today", its two closing passes answered that evening. Not pushed: the lead asks him before `main` moves.** *Then* pushed on his word of 2026-12-08, "Push it", after v1.0's first two steps and two verifiers: `main` is `r9`'s tip. *Then* tagged `v1.0` on `199a382` and released on GitHub, on his words "Tag it" and "Publish it". The record is in [VALIDATION.md](VALIDATION.md), round 9's entry, and the plan's close.
  - **Four parcels on Opus, verified on Sonnet:**
    - S24B, the build's `--profile s16x1|s24x3`, s24x3 set at packaging and each HDL parameter read back, the manifest's profile and its check ([rtl/s24b.md](rtl/s24b.md));
    - S24C, s24x3's thirteen runs for the card with the model's expectations and judge, and three bench rows: the library's learner calls under s24x3, and the learner on replayed frames ([host/s24c.md](host/s24c.md));
    - STW, the whitened filter's statistics in coloured noise, from a primary source, and the gate row `statistics-coloured`, the eighteenth ([model/stw.md](model/stw.md));
    - E2K, the colour try: the coloured stream's generator, the experiment cast for the fabric's learner with its prediction committed before the run, its judge, and its cases for the card ([model/e2k.md](model/e2k.md)).
    The verifiers found 21 of 26 planted faults, the plan's passes among them: the plan's 5 of 6 and the round's own 16 of 20. With the closing verifier, 22 of 30 as a measure: it found one of its four before it read the lead's ledger entry that named them ([VALIDATION.md](VALIDATION.md), round 9's closing verifier). With the narrow pass on the answers, which found both of its two, 24 of 32. The five missed were shipped code weakened where no test reached it (VS24B, VSTW, VS24C2), an assertion taken out of a test (VS24C), and a row's two figures swapped (VR9N). Every verifier was on Sonnet.
  - **No change to the definition,** by the plan's question 1: its hash is round 8's, `7f0620d6...`. So the records the round made are under the definition v1.0 would carry.
  - **The s24x3 try: two links, no image** ([rtl/krnl.md](rtl/krnl.md), K47 to K50).
    - The kernel out of context under both profiles: 177,303 CLB LUTs under s24x3 against 76,885 under s16x1, no register-to-register path failing at 100 MHz under either.
    - A placement under s24x3, `l-s24p`, judged PASS. The route from it left one boundary net of the shell's data path partially routed, and wrote no image.
    - One more link, `l-s24l`, under a congestion strategy. Its strategy run placed more congested than the default. The lead's own watcher judged that run and ended the whole build, `impl_1` with it, while `impl_1` was routing. Whether `impl_1`'s route would have ended is not known. The watcher's fault with two implementation runs is a limit now ([rtl/build.md](rtl/build.md), limit 15).
    - **By the plan's answer 4, the try is recorded as made, two links and no image, and v1.0 does not wait for s24x3.** A further link is outside the plan and waits for his word.
  - **The colour try in software: PASS, T1 to T4 HELD** ([studies/E2K-software.md](studies/E2K-software.md)). In one colour, two poles named by three rationals, the whitened filter finds 0.37616 of 50,000 held-out injections against STW's figure 0.3749 (+0.29 se). The reset learner's set, named before the run, finds 0.15194: -0.00548 against the frozen model's 0.15742, z -2.09, and both fall short of the whitened filter. The prediction committed before the run (0.135, a loss) holds. It is a sensitivity result in software, by the statistics' authority.
  - **On the card, 2026-12-08, both days on round 8's image `l-r8a` at 100 MHz: PASS.**
    - **The five stale card days made again,** 09:30:18 to 10:16:09: LRN-C's, round 6's, round 7's, E0's and E1's, every run IDENTICAL and every judge PASS ([studies/CARD-r9-records.md](studies/CARD-r9-records.md)). The nine checks that skipped by name read the new records and pass. The gate's second size then gave the plain `== VERDICT: PASS`, 0 skipped (run `20261208-112704-afcbbd5`), the first since the definition moved past the card records.
    - **The colour try on the card,** 14:00:21 to 14:03:40, on his word "Yes, today": both forms, 10 runs, every record the model's; the set the fabric's learner made from replayed coloured noise, solved from the card's own score words, the model's named set; E2K's judge printing its software output byte for byte ([studies/CARD-e2k.md](studies/CARD-e2k.md)). By the committed box scripts, it is the first card run of the fabric's learner on replayed frames (CARD-e2k.md, CK10).
    - It is bit identity, on one card in s16x1, at 100 MHz. The colour try's counts are software's, read back from the card's records, and add nothing about sensitivity on the card.
  - **The box:** round 3 to 6's folders removed on 2026-12-07 under the plan's answer 2, each after every file in it was found by SHA-256 on the desktop, the missing ones copied back first.
  - **Two bench limits raised on his word,** "Yes, raise them": `host-first` 80 to 160 s and `learn-chain-s24x3` 300 to 600 s, after r9's second size failed on both, RUN-TIMEOUT, on a loaded desktop.
  - **Not yet shown:**
    - s24x3 on the card: there is no s24x3 image;
    - E3 with the set made in the fabric;
    - a learner that whitens: by the colour try, the reset learner relearns the pulse and gains nothing in a new colour;
    - a clock above 100 MHz;
    - an incremental link's time on a larger change (W9). A link the judge refuses, live, was seen on `l-s24l`, but the refusal ended the run beside it too.
    `--require-all` on both sizes is the last of v1.0's items, still to run: the release's first step, asked of him. *Restated that evening:* done on his "Yes, tonight", at `8236baa`, each size 0 skipped, the second the bare `== VERDICT: PASS` (runs `20261208-173306-8236baa` and `20261208-173307-8236baa`); the README's claim written on his next "Yes, tonight" (the [README](../README.md), "v1.0: what it claims"). The push, the tag and the release are still to be asked. *Then* the push, on his "Push it", after the verifiers VV10 and VV10B ([VALIDATION.md](VALIDATION.md)); the tag `v1.0`, on "Tag it"; and the GitHub release, on "Publish it". *Restated by the lead at round 10's close:* s24x3 on the card ran in round 10: on `img-s24a` under v1.0's definition on 2026-12-11, and on `img-v11b` under v1.1's on 2026-12-15. E3 with the set made in the fabric ran on 2026-12-15, D11, E3W's full form on the card. A learner that whitens is round 10's LRN-W; by E2W, it gains +0.22302 over the frozen model in round 9's colour and reaches the whitened filter, in software (round 10's bullet).
- **Round 8 (2026-12-02 and 03), recorded noise in the fabric, stage E3 on the card, on the local branch `r8`. Closed on Logan's word of 2026-12-03, "Close round 8". Not pushed: the lead asks him before `main` moves.** *Then* pushed on his word of 2026-12-04, "Push it": `main` is `r8`'s tip. The record is in [VALIDATION.md](VALIDATION.md), round 8's entries, and the plan's close.
  - **Four parcels on Opus, verified on Sonnet:**
    - PROV, the provenance gate's row, and `hw/manifest.py check --commit` ([rtl/prov.md](rtl/prov.md));
    - RTL-R, the replay in the kernel, `krnl_replay`, which reads a recording's payload from HBM through the kernel's own master and offers its frames in the source's place ([rtl/rtlr.md](rtl/rtlr.md)); then its Q10, the host's replay call held against that RTL;
    - E1F, stage E1 cast for the fabric's learner, in software and for the card ([model/e1f.md](model/e1f.md));
    - E3C, stage E3's cases, expectations and judge for the card, and the host's replay call ([host/e3c.md](host/e3c.md)).
    The verifiers found 22 of 26 planted faults, the plan's passes among them; with the closing verifier VCLOSE8, 25 of 30, and with its narrow pass VNARROW8, 26 of 32. The four missed were two assertions taken out of tests (VE1F, VE1F2), a figure beside a row the verifier checked (VPROV), and shipped code weakened where no test could see it (VE1F).
  - **One change to the definition,** the lead's: the replay's five rows in the kernel's block, `rpl_mode` to `rpl_late` at 0xE3C to 0xE5F, and four refusals, REPLAY_ALIGN, REPLAY_SIZE, REPLAY_OVERLAP and MEMORY_READ, codes 57 to 60. `krn_reset` clears the rows, so a run of noise is as before. The software records it made stale (E1, E2, E2F, E3 and the premise) were made again under it, each the same but for the definition's hash.
  - **Stage E1 for the fabric's learner, in software: PASS** ([studies/E1F-software.md](studies/E1F-software.md)). The learner's set, named before the run, finds 50,010 of 100,000 held-out injections: -0.05 se against E0's efficiency, inside the tolerance, as E1F predicted before the run.
  - **The kernel with the replay at 100 MHz, at its first link** ([rtl/krnl.md](rtl/krnl.md), K46): a full link of `174246a`, the split by default, the kernel clock with +0.267 ns to spare, in 2 h 03 min 36 s. Out of context the replay is 1,592 LUTs under s16x1 and 1,722 under s24x3, above RTL-R's belief of 1,000 to 1,500 ([rtl/rtlr.md](rtl/rtlr.md), RR16).
  - **On the card, 2026-12-03: PASS** ([studies/CARD-r8.md](studies/CARD-r8.md)).
    - E3's held-out stretch at four stations, 32 runs, and its short form's 3: recorded seismic noise replayed from the card's memory by the fabric, every record the model's, and E3's own judge printing its software output byte for byte. The replay kept the source's rate: `rpl_late` read 0 in every run.
    - E1F's short and full forms, 11 runs: every record the model's, and the set the fabric's learner made, solved from the card's own score words, the model's named set.
    - Before each form, the image's manifest was checked against the commit it was built from, `check --commit`, with its control.
    - It is bit identity, on one card in s16x1, at 100 MHz. E3's readings and E1F's 0.50010 are software's results, read back from the card's records.
  - **Every one of D0's sixteen gates has a row** in the registry: 17 rows, provenance's the last.
  - **Not yet shown:**
    - s24x3 on the card: under s24x3 a piece of 100 blocks does not fit beside its records in one segment;
    - noise-colour drift, the other half of D0's E2;
    - E3 with the set made in the fabric: the card ran E3's held-out stretch under the sets the host loaded, as the plan's question 1 had it;
    - a clock above 100 MHz;
    - an incremental link's time on a larger change (W9), and a link the judge refuses, live.
    The nine card records stale by name are made again last, under the final definition. *Restated by the lead at round 9's close:* made again on 2026-12-08, on round 8's image, under the tree's definition, which round 9 held unchanged ([studies/CARD-r9-records.md](studies/CARD-r9-records.md)); the gate skips none. s24x3 on the card: round 9's try gave no image (round 9's bullet). Noise-colour drift: done in software and on the card in round 9.
- **Round 7 (2026-11-30 and 12-01), drift in the fabric, stage E2 on the card, on the local branch `r7`. Closed on Logan's word of 2026-12-01, "Start the close". Not pushed: the lead asks him before `main` moves.** *Then* pushed on his word that afternoon, "Push it": `main` is `r7`'s tip. The record is in [VALIDATION.md](VALIDATION.md), round 7's entries, and the plan's close.
  - **Four parcels on Opus, verified on Sonnet:**
    - LRN-D, the learner that forgets: a reset of its sums at an index the host names, in the model ([model/lrn-d.md](model/lrn-d.md));
    - E2F, stage E2 cast for that learner, in software ([model/e2f.md](model/e2f.md));
    - RTL-E, the injector holding `e1` and the learner's reset, in RTL, in six parts ([rtl/rtle.md](rtl/rtle.md));
    - E2C, the host's reset and E2's cases, expectations and judge for the card ([host/e2c.md](host/e2c.md)).
    The verifiers found 28 of 30 planted faults, the plan's passes among them. The two missed were an assertion taken out of a test (VE2F) and a figure in prose beside a row the verifier checked (VRTLE4). *Then* the closing verifier, VCLOSE7, found its 4 of 4: 32 of 34. *Then* a narrow pass on the answers found its 2 of 2: 34 of 36.
  - **One change to the definition,** the lead's: `lrn_reset_at` at 0xD50, the refusal RESET_PENDING, and the bit `reset_named`. The software records it made stale (E1, E2, E3 and the premise) were made again under it, each the same but for the definition's hash.
  - **Stage E2 for the fabric's learner, in software: PASS** ([studies/E2F-software.md](studies/E2F-software.md)). The reset learner's set, named before the run, finds 0.47465 of 100,000 held-out injections of `e1`: a gain of +0.35127 over the frozen model. It falls short of the e1 filter's figure, as E2F predicted before the run and as round 4's reset model did.
  - **The learner's kernel at 100 MHz, at the second link** ([rtl/rtle.md](rtl/rtle.md), sections 16 and 18).
    - An incremental link of the reset's first RTL reached 53.0 MHz and then crashed, with no image. The worst path ran from the core's next index to every sum bit's clear, across the SLR boundary 11 times.
    - RTL-E's R1 decided the clear a clock later, from registers. A full link then closed at 100 MHz, the kernel clock with +0.169 ns to spare, in 2 h 02 min ([rtl/krnl.md](rtl/krnl.md), K45).
    - The out-of-context check, its first run on the box, put the reset at about nine times RTL-E's estimate of its LUTs. It times register to register only, and could not see the path that failed.
  - **On the card, 2026-12-01, a day early: PASS** ([studies/CARD-r7.md](studies/CARD-r7.md)).
    - E2's short form and its full run in four pieces, 16 runs: every record the model's. The learner made its sets in the fabric and forgot at its two resets, and the set solved from the card's own score words is the model's named set.
    - LRN-C's four runs, 20 of 20 registers each, and E0's ten timed generations both ways, on the new image. Kept open, 8,526 generations an hour.
    - It is bit identity, on one card in s16x1, at 100 MHz. E2's sensitivity is E2F's software result, read back from the card's records.
  - **The build's default floorplan is the split** ([rtl/build.md](rtl/build.md), B29), and the round's second link used it with no option.
  - **Not yet shown:**
    - E3 on the card, which needs a replay source in the fabric;
    - s24x3 on the card;
    - noise-colour drift, the other half of D0's E2;
    - E1 by the fabric's own learner on the card;
    - a clock above 100 MHz;
    - an incremental link's time on a larger change (W9, lost with the failed link), and a link the judge refuses, live.
    The six card records stale by name are made again last, under the final definition.
- **Round 6 (2026-11-27 to 30), routing, the build and the host, at 100 MHz, on the local branch `r6`. Closed on Logan's word of 2026-11-30, "Start the round close, nice work", and pushed on his word that morning, "Go ahead and push": `main` is `r6`'s tip.** The record is in [VALIDATION.md](VALIDATION.md), round 6's entries, and the plan's close.
  - **Three parcels on Opus, verified on Sonnet:**
    - RTL-T, the registers that close 100 MHz ([rtl/rtlt.md](rtl/rtlt.md));
    - BLD, a build that judges a placement and refuses a congested one, places alone, resumes from a placement and checks a new block first ([rtl/build.md](rtl/build.md));
    - HOSTP, the host's work in each generation, with a C++ parse beside the shim ([host/hostp.md](host/hostp.md)).
    BLD and HOSTP came back once each with what the box found in their code (BLD-2, HOSTP-2). The verifiers found 24 of 26 planted faults, the plan's passes among them. The two missed were an assertion taken out of a test (VBLD's first pass) and one plant of the plan's passes. *Then* the closing verifier found its 4 of 4: 28 of 30. *Then* a narrow pass on the answers found its 2 of 2: 30 of 32.
  - **The learner's kernel closes at 100 MHz** ([rtl/krnl.md](rtl/krnl.md), K40 to K42).
    - RTL-T's registers, and the split floorplan (the compute unit in SLR0, the learner in SLR1), chosen by placement-only trials.
    - Routed twice: by `--from-step` from its placement, and by a full link, 2ceb1ff0, WNS +0.028 ns, the clock 100 asked and achieved.
  - **On the card, both days in one morning, 2026-11-30: PASS** ([studies/CARD-r6.md](studies/CARD-r6.md)).
    - E0's ten timed generations through the new host, both ways, on round 5's image and on the round's; LRN-C's four runs on the round's.
    - Every record was the model's, and the from-step image ran too. It is bit identity, not a sensitivity result.
  - **The host: 8,414 generations an hour with the device kept open,** on the round's image, against round 4's 1,273. The card's own run is now 60% of a generation. The Arc got no trial: the box's C++ parse took 27 ms, under the 50 ms bar.
  - **The build:**
    - a placement is judged about 2 h into a link, so a congested one need not run 7 to 9 h to fail;
    - `--from-step` routes a passing placement without placing it again;
    - an incremental link of a small change took 3 h 13 min against a full link's 4 h 00 min, all the saving in routing.
  - **Not yet shown:** a link the judge refuses, live; the out-of-context check run on the box; an incremental link of a larger change; sensitivity from sets learned in the fabric; stage E2 on the card; s24x3.
- **Round 5 (2026-11-25 to 27), learning in the fabric, in simulation and then on the card, on the local branch `r5`. Pushed on Logan's word of 2026-11-27, "Go ahead and close round 5 and then push": `main` is `r5`'s tip.** The record is in [VALIDATION.md](VALIDATION.md), round 5's entries.
  - **Eight parcels on Opus, verified on Sonnet:**
    - VIZ, the figures;
    - LRN-B, the learner of phase B in the model, whose design made the round's one change to the definition;
    - E3S, stage E3 in software on real noise;
    - RTL-L, the learner in RTL;
    - KRNL-L, the learner in the kernel;
    - LRN-C and E1C, the host's sides of two card days;
    - POOLRAM, the core's pool in UltraRAM.
    The verifiers found 40 of 45 planted faults, the plan's passes among them. All five missed were an assertion or a guard taken out of a test. *Restated after the closing verifier,* which found its 3 of 3: 43 of 48. *Then* a narrow pass on the answers found its 2 of 2: 45 of 50.
  - **Learning in the fabric on the card: PASS** ([studies/CARD-learn.md](studies/CARD-learn.md)). On 2026-11-27, four runs of LRN-C's cases on the U50 were the model's word for word. So were every learner operation's outcome and the learner's 19 registers at the end of each run. The learner made its set from the blank set in the fabric, the host committed it, and the control saw it reach the scores at the commit's record. It is bit identity, on one image at a lowered clock, 93.9 MHz; not a sensitivity result.
  - **Stage E1 on the card: PASS** ([studies/CARD-e1.md](studies/CARD-e1.md)). 51 runs on round 3's image at 100 MHz were the model's, and E1's judge says of the card's parts what it said in software. The sets were learned on the desktop.
  - **Stage E3 in software, on real seismic noise: the experiment held at every station** ([studies/E3-software.md](studies/E3-software.md)). The learner named before the run reaches the matched filter at three of four stations, and is short at HDH. *Restated after the closing verifier:* those are the judge's readings, REACHES at MPP, CDM and SRN. The study's own reading is narrower: the learner reached the matched filter at SRN, fell far short at HDH, and the run cannot say at CDM (its error too wide) or at MPP (both models blind to the pulse).
  - **The build:**
    - The learner costs 19,070 LUTs and 12 DSP slices out of context ([studies/SYN-learn.md](studies/SYN-learn.md)).
    - With it, the first link congested and was stopped. A floorplan pinning the learner in SLR1 closed at 100 MHz.
    - POOLRAM's pool in UltraRAM cut the kernel's synthesis from round 3's 329,499 LUTs to 70,607. But with the pin kept, its image runs at 93.9 MHz: the pin is BELIEVED to cost the clock now ([rtl/krnl.md](rtl/krnl.md), section 7). *Restated after the closing verifier:* that belief is row K37 of `docs/rtl/krnl.md` on the branch `lead/krnl-l-nohook`, not in `r5`'s section 7.
    - A link without the pin, `5db05d9` on `lead/krnl-l-nohook`, was stopped mid-route before the card day and is unjudged. *Restated:* it was resumed at 08:50 on 2026-11-27, after cft-fp256's preflight, and was still routing at the round's close.
  - **Not yet shown:** sensitivity from sets learned in the fabric; stage E2 on the card; s24x3 on the card; the URAM pool at 100 MHz.
- **Round 4 (2026-11-25), stage E0 on the card and stage E2 in software, on the local branch `r4`. Nothing of it is pushed; the lead asks Logan first.** Its work is done but for its close: the closing verifier, the narrow passes on its answers, and the push. *Restated by the lead after its narrow pass, 2026-11-25:* the closing verifier and a narrow pass have reported and been answered (VALIDATION.md, round 4's last entries); a second narrow pass, and Logan's word on the push, remain. *Then:* the second narrow pass found its two planted faults and nothing else of weight, and its one small point is answered; Logan's word on the push remains. **Pushed on Logan's word of 2026-11-25, "Yes push, nice job": `main` is `r4`'s tip.**
  - **Two parcels on Opus, verified on Sonnet:** E0C, the host side of stage E0 on the card ([host/e0c.md](host/e0c.md)), past three passes; E2L, stage E2 in software ([model/e2l.md](model/e2l.md)), past one. The verifiers found 9 of 11 planted faults.
  - **The definition gained a second pulse, `e1`,** for E2's drift. The fabric's injector knows `e0` alone and refuses `e1` by name: a stated subset, the lead's call ([rtl/source.md](rtl/source.md), limit 7).
  - **Stage E0 on the card: PASS.** Round 1's E0 stream, in 20 pieces on round 3's image: every record the model's, every count round 1's, every amplitude inside D8's tolerance, and the flipped-bit control seen ([studies/CARD-e0.md](studies/CARD-e0.md)). The card reproduces round 1's sensitivity word for word, which adds nothing to what round 1 said of the detector.
  - **Generations an hour on the card, measured:** 1,273 with this host code, one run a generation. 79% of a generation is the host's Python parse of the records, and 9% is the card ([studies/CARD-e0.md](studies/CARD-e0.md), "The timed runs").
  - **Stage E2 in software: PASS.** After the pulse changes, the adaptive and the reset models each recover what the frozen model misses, about 0.36 of the injections each. The adaptive reaches the new pulse's matched filter within the tolerance; the reset does not, as expected before the run ([studies/E2-software.md](studies/E2-software.md)). Stage E1 was made again under `e1` with the same result.
  - **Not yet shown:** learning in the fabric, and stage E2 on the card. The record is in [VALIDATION.md](VALIDATION.md), round 4's entries.
- **Round 3 (2026-11-24 and 25), first light on the card, run on the local branch `r3`. Pushed on Logan's word of 2026-11-25: `main` is `r3`'s tip.** Its work is done. Its closing verifier found every planted fault, no regression, and four wrong statements of the lead's and one that said more than its evidence, each corrected. A narrow pass on those corrections found its planted faults, no regression and three more wrong statements, each corrected. A second narrow pass found its planted faults, no regression and no other wrong figure; the three things it found left standing are answered in the last commit, which no verifier has read.
  - **Four parcels merged after verifiers on Opus:** LCH-4 (study D3, the faint launches), FLAG (the overflow flag over every source), KRNL (the kernel around the chain) and HOST (the host library). Wave 0, the lead's repairs of the gate, went past two passes of its own.
  - **The lead's BUILD** made one image for the U50 at 100 MHz. Its first two links failed in placement. The third, with one attribute on the core's delay line, closed with 0.122 ns to spare. Asked for 150 and 200 MHz overnight, v++ gave 127.4 and 108.2 ([rtl/krnl.md](rtl/krnl.md), section 7).
  - **The card day:** every score word of ten runs on the U50 equals the reference model's, byte for byte, and a flipped-bit control was seen in both of its runs ([studies/CARD-first-light.md](studies/CARD-first-light.md)). Stage E1 in software was made again under round 3's definition, with the same result.
  - **Not yet shown:** sensitivity on the card, and learning in the fabric. The record is in [VALIDATION.md](VALIDATION.md), round 3's entries.
- **Design:** [D0, the rough design](studies/D0-rough-design.md), approved by Logan on 2026-11-21 with all six of its questions answered as recommended.
- **Plan of record, from 2026-12-10:** **round 10's, [plans/R10-v1.1-the-learner-that-whitens.md](plans/R10-v1.1-the-learner-that-whitens.md), approved by Logan on 2026-12-10 with every recommendation, "Approved, along with longer training windows if needed":** v1.1's first round, the learner that whitens from the model to the card, s24x3 on the card, and every card record made again under v1.1's definition, on the local branch `r10`. *Restated by the lead at its close, 2026-12-15:* every track is done, as the plan's close records: the learner in the model, its stages in software, its RTL and two v1.1 images at 100 MHz, s24x3 on the card on two images, and every card record made again under v1.1's definition. v1.1's release, track G, is not run: each of its steps is asked of him. `r10` was pushed alone as a backup on 2026-12-11, at `4f2a80f`; `main` has not moved. No plan for round 11 is drafted.
- **The plan before it:** **round 9's, [plans/R9-the-two-tries-and-the-records.md](plans/R9-the-two-tries-and-the-records.md), approved by Logan on 2026-12-07 with every recommendation ("Approve all"):** v1.0's two tries, an s24x3 image on the card and noise-colour drift replayed by round 8's image, and the nine stale card records made again on round 8's image, the definition held unchanged, on the local branch `r9`. *Restated by the lead at its close, 2026-12-08:* every track is done as the plan's close records, the s24x3 try made and recorded with no image by its answer 4, and the colour try in software and on the card. Not pushed. No plan for round 10 is drafted. *Then,* that evening, v1.0's first two steps, and `main` moved to `r9`'s tip and pushed on his word "Push it"; the tag and the release are still to be asked. *Then* the tag `v1.0` on `199a382` and the GitHub release, on "Tag it" and "Publish it": v1.0 is released. *The one before it:* **round 8's, [plans/R8-recorded-noise-in-the-fabric.md](plans/R8-recorded-noise-in-the-fabric.md), approved by Logan on 2026-12-02 with every recommendation ("Approve all"):** stage E3 on the card, through a replay of recorded noise in the fabric, with E1 by the fabric's own learner and the provenance gate's row beside it, on the local branch `r8`. *Restated by the lead at its close, 2026-12-03:* every track is done, as the plan's close records. Pushed on his word of 2026-12-04, "Push it": `main` is `r8`'s tip. No plan for round 9 is drafted. *Restated on 2026-12-07:* drafted on `r9-plan` from 06:00 and approved that morning; it is round 9's, above. *The one before it:* round 7's, [plans/R7-drift-in-the-fabric.md](plans/R7-drift-in-the-fabric.md), approved by Logan on 2026-11-30 with every recommendation: stage E2 on the card, with a learner that forgets by a reset of its sums, written in the model first, on the local branch `r7`. *Restated by the lead at its close, 2026-12-01:* every track is done, the build's not as planned, as the plan's close records. Pushed on his word of 2026-12-01, "Push it": `main` is `r7`'s tip. No plan for round 8 is drafted. *Restated on 2026-12-02:* on his word "Tomorrow at 06:00", a draft is on the local branch `r8-plan`, [plans/R8-recorded-noise-in-the-fabric.md](plans/R8-recorded-noise-in-the-fabric.md): stage E3 on the card, through a replay of recorded noise in the fabric. It is not approved. *Then* approved by Logan on 2026-12-02, after 06:53, with every recommendation ("Approve all"); round 8 runs on the local branch `r8`. *The one before it:* round 6's, [plans/R6-routing-build-and-clock.md](plans/R6-routing-build-and-clock.md), approved by Logan on 2026-11-27 with every recommendation: routing that refuses a congested placement early and tries placements cheaply, the registers that close 100 MHz, and a faster host, on the local branch `r6`. *Restated by the lead at its close, 2026-11-30:* every track is done, as the plan's close records. Pushed on his word of that morning: `main` is `r6`'s tip. No plan for round 7 is drafted. *The one before it:* round 5's, [plans/R5-learning-in-fabric-and-real-noise.md](plans/R5-learning-in-fabric-and-real-noise.md), approved by Logan on 2026-11-25 with every recommendation: learning in the fabric, in simulation, and stage E3 in software on real noise, on the local branch `r5`. Its parcels start on 2026-11-26, by his word. *Restated by the lead at round 5's close, 2026-11-27:* by his later words the round began on the evening of 2026-11-25 and went past its plan, onto the card, as the plan's "Logan's word" section records. It closed on `r5` at `804c948` and was pushed on his word; no plan for round 6 is drafted. *Restated after the closing verifier:* `804c948` is the round's last work commit; the closing record and its answers follow it on `r5`. Before it: [round 3, first light on the card](plans/R3-first-light.md), approved by Logan on 2026-11-24 with every recommendation. It ran on the local branch `r3`, and `main` was moved to `r3`'s tip and pushed on Logan's word of 2026-11-25. **Round 4's plan, [plans/R4-card-e0-and-drift.md](plans/R4-card-e0-and-drift.md), was approved by Logan on 2026-11-25 with two changes** (his words below): stage E0 on the card and stage E2 in software, in parallel where they do not conflict, with verifiers on Sonnet and parcels on Opus. It runs on the local branch `r4`; nothing of it is pushed. *Restated by the lead at round 4's close, 2026-11-25:* its work is done on `r4`, both tracks, and waits on its closing verifier and Logan's word to push. *Restated after its narrow pass:* the closing verifier has reported and been answered; it waits on a second narrow pass and Logan's word. *Then:* pushed on his word of 2026-11-25, `main` being `r4`'s tip. Before it: [round 2, the fabric in simulation and the learner](plans/R2-fabric-in-simulation-and-the-learner.md), approved by Logan on 2026-11-23 with one change. Its work was done on the branch `r2`, each piece past verifiers but for what the round's row in the table below names, and `main` was moved to `r2`'s tip and pushed on Logan's word of 2026-11-23. Before it: [round 1, the reference model and the launch-data study](plans/R1-reference-model.md), approved by Logan on 2026-11-23. Its work was done and verified on the branch `r1`, and `main` was moved to `r1`'s tip and pushed on Logan's word of 2026-11-23.
- **Licence:** MIT, by Logan's test of 2026-11-23: the easiest option for others to reuse the work.
- **Built, in software only:** the reference model (`model/`), the statistics that judge sensitivity (`stats/`), and round 1's eleven gates of D0, none of which needs hardware. As a matched filter the model reproduces the textbook curve at five amplitudes. **Nothing of the system is built on a card**: there is RTL in simulation (below), no host library, and nothing placed, timed or on the card. Of D0's sixteen gates, thirteen have a row in the registry (`tests/gates.toml`): round 1's eleven; the comparison rules, held since round 2's learner on stage E1 in software; and bit identity, of whose three parts the first is held, RTL in simulation. Three have no row: capability bits and provenance, which are about a bitstream, and the learner, which is about weights updated in the fabric. *Restated by the lead after round 3's closing verifier:* the registry has 15 rows now, for 14 of D0's sixteen gates. Round 3 added two for capability bits, KRNL's `capability-bits` and HOST's `host-capabilities`. Provenance, which this round holds in the build's manifest and its check, and the learner have no row. *Restated by the lead on 2026-11-25, before round 3's close is written here:* round 3 built a kernel, a host library and a bitstream that closes at 100 MHz ([rtl/krnl.md](rtl/krnl.md), [host/host.md](host/host.md)). On the card day every score word of ten runs on the U50 equals the model's, and a flipped-bit control was seen in both of its runs ([studies/CARD-first-light.md](studies/CARD-first-light.md)). That is bit identity's third part, and nothing about sensitivity on the card.
- **Round 2 (2026-11-23), pushed on Logan's word of that day:** the foundation for RTL. A simulation image of this project's own; a second size of the gate, `bash verify/run.sh --with rtl`; the definition generated as a SystemVerilog package and a C header beside the Python constants; a harness that holds RTL against the model on every score record; and a filter of one tap, written to prove that harness, which is not part of the detector. The register map is whole in the definition: three blocks, fifty-two registers, and three refusal names that are the fabric's alone. How it works is [rtl/README.md](rtl/README.md).
- **The first RTL, in simulation only (2026-11-23):** a noise source and an injector ([rtl/source.md](rtl/source.md)), the detector core with its weight store and the head's hidden layer ([rtl/core.md](rtl/core.md)), and the three wired together ([rtl/seam.md](rtl/seam.md)). Each is held against the reference model word for word under both sample formats, each went past verifiers of its own (the core's last commit, and a mutant of the seam's that the lead re-pointed at its merge, past the round's closing verifier only), and none needed the model changed. Through the chain: every score word is the model's own run; the same samples under other truth records give the same scores; a weight swap lands at its named index; and weights the learner trained are written into the RTL and take effect at the index named. **It is bit identity in a simulator. Nothing is placed, timed or on the card, there is no host library, and no efficiency was read from any of it.**
- **Stage E1 in software (2026-11-23):** a learner that starts blank ([model/lrn-a.md](model/lrn-a.md)) reaches the matched filter's efficiency. The model named before any run, 16,384 truth records: 49,492 of 100,000 held-out injections, 0.4949 against 0.5003, inside the tolerance; the curve over six counts is in [studies/E1-software.md](studies/E1-software.md). **It is a sensitivity result in software, with one seed a count, and says nothing about fabric.**
- **The head has a hidden layer, in the model** (2026-11-23): up to twelve units, as a second version of the configuration blob; a blob without one is unchanged. It passed the four-part test the plan fixed for "simple enough" and two verifiers. It is not trained. **What it costs in fabric is measured in part, and is more than the test's count suggested**: one multiplier of each of the head's shapes takes 3 or 4 DSP slices where the test counted 1, which makes a head of twelve units about 624 or 816 slices by arithmetic, against 48 or 64 for round 1's head and 5,952 on the card. **The head was then synthesised, out of context, as Logan asked: 624 and 816 slices, as the arithmetic said**, which is three to four tenths of the filter bank's slices where the count of multipliers made it one tenth, and about a tenth to a seventh of the card's ([studies/SYN-head.md](studies/SYN-head.md)). It is a thing for Logan to weigh.
- **The launch experiment, [study D2](studies/D2-launch-experiment.md) (2026-11-23):** by a rule frozen before any scored record was opened, 23 Falcon 9 launches of 2024 were seen at the three nearest stations with full records in 66 of 69 launch windows, against none of 204 control windows; a fourth station has records for seven and hit at all seven. A verifier's own scorer agrees on every one of 548 windows. **Within 50 km the launch is loud, not faint**: this shows the source can label a loud event near the pad, and says nothing yet of a faint one farther out, which is what the project wants a label for.
- **Looked at, once:** one rocket launch in public seismic records. By the rule fixed before the data was fetched it is seen at three stations, 16.5, 49.9 and 78.5 km from the pad, and not at 181 or 275 km. At a fourth, 32.6 km, the launch-day figure is as large as at the others, and the rule reads "cannot tell" because one control day has a ten-second stretch in the window. One launch and two control days; not a rate. [D1b](studies/D1b-first-look.md).
- **Committed and pushed:** the setup, under Logan's word of 2026-11-21, up to `d13281f`; and round 1, under his word of 2026-11-23 at its close ("1. Push"). The remote is the public repository `loganw234/Undertone` on GitHub.

### Open with Logan at round 10's close (2026-12-15)

Round 10 ran on the branch `r10`, at `14542ce` when its close began. What the round leaves for him:

1. **v1.1's release, step by step,** each asked of him and none taken yet (the plan's track G; "What v1.1 is", item 6):
   - `--require-all` on both sizes at the round's tip. The first size with `--require-all` passed on the records' tree, run `20261215-151248-1ae3248`, 3,926 tests, 0 skipped; the second size last ran at `a59d222` on 2026-12-11, run `20261211-052154-a59d222`, PASS with the 14 card skips of that day, and has not run with `--require-all` this round;
   - the README's "v1.1: what it claims";
   - the push: `main` is `bf251b0`, and `origin/r10` is `4f2a80f`, the backup of 2026-12-11;
   - the tag `v1.1`;
   - the GitHub release.
   His word of 2026-12-15, "Go ahead with the close tonight, nice work today", is read as leave for the close and its two closing verifiers, not for any of these.
   *Restated on 2026-12-16,* on his word "Yes, go ahead with the release": the first two steps are taken. The second size with `--require-all` on `95efdd0` passed, the bare `== VERDICT: PASS` with none skipped (run `20261216-093706-95efdd0`). The first size had passed on the same tree before its commit (run `20261215-201704-803ad52`). The README has the section "v1.1: what it claims" ([VALIDATION.md](VALIDATION.md), v1.1's first two steps). The push, the tag `v1.1` and the GitHub release are each still asked of him. *Then,* on his word "Yes go ahead with all four", each was taken: `main` and `r10` pushed at `f6265a8`, the tag `v1.1` on it, and the release published.
2. **v1.1, as it stands at round 10's close,** item by item against the plan's "What v1.1 is":
   - **1. A learner that whitens, in the model:** done, LRN-W, merged as `366073f` ([model/lrn-w.md](model/lrn-w.md)). At order 0 it is v1.0's learner word for word.
   - **2. Its stages in software:** done, the full runs of 2026-12-14, recorded as `1ae3248`. E1W PASS, reaching the matched filter; E2W PASS, gaining over the frozen model and reaching the whitened filter; E3W, the try, held at every station: MPP REACHES, CDM AHEAD, HDH SHORT, SRN SHORT. Each is a sensitivity result in software.
   - **3. Its RTL:** done, RTL-W, merged as `144549f`, held to the model word for word under both profiles, every bench and mutant, and wired into the kernel; the second size on the merge `d12f8e5` PASS (run `20261210-115919-d12f8e5`), its 14 skips the card records alone.
   - **4. An s16x1 image with it, at 100 MHz, and on the card:** done. `img-v11a`, of `d12f8e5`; on 2026-12-15, E1W's, E2W's and E3W's card forms (E1W and E2W short and full, E3W full), every record the model's and each learned set solved from the card's own score words the model's; and every older card record made again under v1.1's definition, so the gate skips nothing.
   - **5. s24x3 on the card:** done, under both definitions. `img-s24a` under v1.0's (S24C's day, 2026-12-11, 12 runs IDENTICAL, its record kept by its files' hashes); and `img-v11b`, under v1.1's, D8 of 2026-12-15, 12 runs IDENTICAL.
   - **6. `--require-all` on both sizes, the README's claim, the push, the tag and the release:** still to run, item 1 above, each on his word.
3. **The lead's decisions in the round, each his to overturn.** The whole list is in VALIDATION.md under round 10's "The lead's calls". Among them:
   - LRN-W's design ruled at 2026-12-10 06:04, every question as recommended: the order set by the host, 0 to 2, at `lrn_order`, with `lrn_cap_order`, LEARN_ORDER and WHITEN_LAW, and F = 24;
   - E3W's ruled at 06:14: `order_max` stays 2, though E3W's forecast put HDH SHORT under it, since the figures above order 2 were ESTIMATEs and a bound above 2 changes the fabric's solve; orders 3 to 8 measured in software for the record;
   - E2W's training at 4,096 labelled windows a label, under his word on longer windows;
   - RTL-W's second size failing on one held count, 14 rows against its two new ones' 16: the count moved to 16 by the lead's ruling, with no second size again, its READY resting on that run's rtl stages and the second size on the merge;
   - the s24x3 image of v1.0's RTL, `l-s24a`, started at the opening, before v1.1's definition, and its card day run under v1.0's definition with its record kept by hashes (the plan's L19);
   - `l-v11b` paused over cft-fp256's night 1210 and resumed, by agreement through the Overseer desk;
   - E3W's seed guard, which reads the whole tree: on 2026-12-10 it failed the first size on the merge `24bf106` by finding RTL-W's seed, and RTL-W's seed was moved (`78c4599`); its own files were then widened twice, each to E3W's own records only: `docs/studies/e3w/` on 2026-12-14 with the full runs' parts, and `docs/studies/r10-records/e3w/` on 2026-12-15, after the first gate on the card records failed on it (run `20261215-145107-1ae3248`);
   - the close's gate on the first size only, since the close touches nothing under `rtl/`, `spec/`, `docker/` or the RTL checks.
4. **Rules broken in the round, each recorded in the ledger:** three commands of ours in cft-debris' window on 2026-12-11 before its terms were read (06:25 to 09:00; the ledger, 07:43); E3W's full judge on the card day, 15 min 15 s unbooked, past a 10-minute short-work slot, its time not estimated (the ledger, 2026-12-15 11:18).
5. **Branches and worktrees kept.** Every branch of round 10 is in `r10`: `r10-plan`, `parcel/LRN-W`, `parcel/RTL-W`, `parcel/EW`, `parcel/E3W`, `lead/r10-spec`, `lead/r10-records`, `lead/r10-ew-e3w`, `lead/r10-e3w3`, `lead/r10-s24c` and `lead/r10-sw-records`. Their worktrees are kept until the lead removes them: `LRN-W`, `RTL-W`, `EW`, `E3W`, `R10-SPEC`, `R10-RECORDS`, `r10-sw-records`, and three detached at a commit, `s24c-cb17547` (S24C's card day's host), `r10-full-4f2a80f` (the full runs) and `card10-4f2a80f` (v1.1's card day's judges). Left unmerged from earlier rounds, as round 9's close left them: `lead/krnl-l-nohook`, `lead/krnl-l-split`, `lead/w6-incr`, `seam-final`, `seam-verify` and `trial-e1c`.
6. **The box:** of ours, round 9's `/data/undertone-r9` is left, 75M: its scripts, `image-l-r8a`, three kernel tars, a packaging log and a manifest control (the ledger, 2026-12-15 11:18). Beside it, `/data/undertone-r4`, `-r5`, `-r7` and `-r8`, 8 to 12K each, are empty run folders. Round 10's `/data/undertone-r10` was removed on 2026-12-15. The images `img-s24a`, `img-v11a` and `img-v11b` are kept on the desktop, under `Data/runs/2026-12-10-r10/box/`, each checked against the box's hashes.
7. **What round 11 is.** Nothing is drafted. Among the routes:
   - a clock above 100 MHz, which his word of 2026-11-27 sets aside ("Leave 100MHz as the goal clock for now");
   - sensitivity under s24x3, which the card has run only for bit identity;
   - a law above order 2 in the fabric, which E3W's orders 3 to 8 in software bear on at HDH;
   - the out-of-context check made to time a block's input paths;
   - an incremental link's time on a larger change (W9);
   - and "Routes for later".
8. **The Overseer desk,** his arrangement of 2026-12-08, stays in force: shared hardware and time go through the session "Management | Coordinator", and the TimeSheet stays the lock.
9. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 9's close (2026-12-08)

Round 9 ran on the branch `r9`. What the round leaves for him:

1. **The push.** Not asked yet. The lead asks him before `main` moves, once the closing verifier and its narrow pass are answered. *Answered on 2026-12-08:* "Push it", after v1.0's first two steps and the verifiers VV10 and VV10B. `main` moved to `r9`'s tip by a fast-forward and was pushed; only `main` went out.
2. **v1.0's release, step by step,** each asked of him and none taken yet (the plan's answer 5, track G): `--require-all` on both sizes at the round's tip; the README's claim; the push; the tag; the release. *Restated that evening:* the first two done on his "Yes, tonight", each; the push, the tag and the release still to be asked. *Then* the push, on his "Push it"; the tag and the release still to be asked. *Then* the tag, on "Tag it", and the release, on "Publish it": all five steps done.
3. **The lead's decisions in the round, each his to overturn.** The whole list is in VALIDATION.md under round 9's "The lead's calls". Among them:
   - the colour ruled at 2026-12-07 07:48: two poles, a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000, white before a named frame, with a stationary start, where STW had proposed one pole at 12/13, whose gap between the frozen and the whitened filter was 0.037 against 0.221;
   - the profile set at packaging, held by a control in Vivado on the box, not by a test under Python's Tcl, which would skip on every Linux clone without tkinter;
   - the route from the passing placement first, and then one more link under a congestion strategy, where Vivado's own resolution pointed at a physical constraint on the net's driver and load and a new placement; that the strategy suited the failure is BELIEVED;
   - the records in new folders, `docs/studies/r9-records/`, the first records kept as they were;
   - the close's gate on the first size only, since the close touches nothing under `rtl/`, `spec/`, `docker/` or the RTL checks.
4. **v1.0, as it stands after round 9.** His word of 2026-12-01, before 15:15: "Wait for E3, as well as trying the 24-bit three-channel format and drift". By the lead's reading (round 7's open item 3), with each item's state now:
   - **E3 on the card:** done in round 8, 2026-12-03 ([studies/CARD-r8.md](studies/CARD-r8.md)).
   - **A try of s24x3:** made in round 9 and recorded with no image: two links, the route from a passing placement and one more link (round 9's bullet; [rtl/krnl.md](rtl/krnl.md), K47 to K50). By the plan's answer 4, **v1.0 does not wait for s24x3.** S24C's cases, expectations and judge for the card are in the tree for an image.
   - **A try of noise-colour drift:** done, in software (T1 to T4 HELD, [studies/E2K-software.md](studies/E2K-software.md)) and on the card, both forms the model's word for word ([studies/CARD-e2k.md](studies/CARD-e2k.md)).
   - **Stages E0 to E2 on the card, E1 and E2 with the fabric's own learner:** each has run, every record the model's. E0's day, round 5's E1 day and round 7's E2 day were made again on 2026-12-08 under the tree's definition; round 8's E1 with the fabric's learner was already under it.
   - **All sixteen of D0's gates:** each has a row in the registry; 18 rows, STW's `statistics-coloured` the last.
   - **Every card record under the tree's definition:** done, 2026-12-08 ([studies/CARD-r9-records.md](studies/CARD-r9-records.md)); the gate skips nothing by name.
   - **`--require-all` on both sizes:** still to run, the release's first step (item 2). *Restated that evening:* done, at `8236baa`, each size 0 skipped.
   - "Trying" is a run made and recorded whatever it finds, not a pass required. 200 MHz and "any given input" stay outside v1.0.
5. **Branches left unmerged:** none of round 9's. `r9-plan`, `parcel/S24B`, `parcel/S24C`, `parcel/STW` and `parcel/E2K` are each in `r9`. From earlier rounds, as round 8's close left them: `lead/krnl-l-nohook`, `lead/krnl-l-split`, `lead/w6-incr`, `seam-final`, `seam-verify` and `trial-e1c`.
6. **What round 10 is.** Nothing is drafted. Among the routes:
   - a further s24x3 link, outside round 9's plan, with the watcher made to judge each implementation run or to end only the run it judged ([rtl/build.md](rtl/build.md), limit 15);
   - E3 with its training stretch on the card, the set made by the fabric's learner;
   - a learner that whitens, which the colour try shows the reset learner does not;
   - the out-of-context check made to time a block's input paths;
   - a clock above 100 MHz, his goal, outside v1.0 by the lead's reading;
   - and "Routes for later".
   *Restated by the lead at round 10's close:* drafted on 2026-12-10 as v1.1's first round, on his word "Yes, draft it as a v1.1 goal, ideally with a full cycle from software to fabric as v1 had", and approved that morning; done as round 10's bullet records. Of the routes above, the s24x3 link and the learner that whitens were taken, and E3 learned in the fabric ran as E3W's card form.
7. **The box:** of ours only `/data/undertone-r9` is left, 75M: round 8's image, its build folder's links, and the scripts and packaging tars of 2026-12-07 (the ledger, 2026-12-08 10:25 and 14:05). Round 3 to 6's folders were removed on 2026-12-07. *Restated by the lead at round 10's close:* on 2026-12-15 the box also held `/data/undertone-r4`, `-r5`, `-r7` and `-r8`, 8 to 12K each, empty run folders of ours (round 10's ledger, 2026-12-15 11:18). They were not named here.
8. **The Overseer desk,** his arrangement of 2026-12-08: shared hardware and time go through the session "Management | Coordinator", and the TimeSheet stays the lock. In force for the lead's session since that morning.
9. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 8's close (2026-12-03)

Round 8 ran on the branch `r8`. What the round leaves for him:

1. **The push.** Not asked yet. The lead asks him before `main` moves, once the closing verifier and its narrow passes are answered. *Answered on 2026-12-04:* "Push it". `main` moved to `r8`'s tip by a fast-forward and was pushed; only `main` went out.
2. **The lead's decisions in the round, each his to overturn.** The whole list is in VALIDATION.md under round 8's "The lead's calls". Among them:
   - the replay's rows in the kernel's block, 0xE3C to 0xE5F, where the plan's track A put them in the source's free words; and `krn_reset` clearing every replay row, where it keeps the run's other arguments;
   - E1F's full form cut at H + 64 x 96,000, since E1C's stated cut would overfill the learner's first buffer;
   - E3C's judge taking the card's baseline by equality with the statistics' at every read, not computing it from the card's records;
   - the link started on the merged tip before RTL-R's verifier reported;
   - the card day's host tree, cases and expectations made from `f209bd0`, which differs from `r8`'s tip in `rtl/tb`, `tests` and `docs` alone;
   - the nine card skips at the close: round 7's card record joins the six of before, each stale by its definition's hash.
3. **v1.0, as it stands after round 8.** His word of 2026-12-01, before 15:15: "Wait for E3, as well as trying the 24-bit three-channel format and drift". By the lead's reading (round 7's open item 3), with each item's state now:
   - **E3 on the card:** done, 2026-12-03 ([studies/CARD-r8.md](studies/CARD-r8.md)): recorded noise replayed in the fabric, every record the model's, E3's judge byte for byte.
   - **A try of s24x3 on the card:** not made. Round 9's, with the other try, by the plan's question 4. Under s24x3 a piece of E3's 100 blocks does not fit beside its records in one segment ([host/e3c.md](host/e3c.md), E11; [rtl/rtlr.md](rtl/rtlr.md), limit 15). *Restated by the lead at round 9's close:* made in round 9, two links and no image; by the plan's answer 4 v1.0 does not wait for it ([rtl/krnl.md](rtl/krnl.md), K47 to K50).
   - **A try of noise-colour drift:** not made. The model's coloured-noise form and D8's whitened filter are written and committed before any comparison is made against them. *Restated by the lead at round 9's close:* done in round 9, STW's statistics and E2K's generator committed first, then the run in software and on the card ([studies/E2K-software.md](studies/E2K-software.md), [studies/CARD-e2k.md](studies/CARD-e2k.md)).
   - **Stages E0 to E2 on the card, E1 and E2 with the fabric's own learner:** each has run, every record the model's: E0 in round 4 ([studies/CARD-e0.md](studies/CARD-e0.md)), E2 with the fabric's learner in round 7 ([studies/CARD-r7.md](studies/CARD-r7.md)), E1 with it in round 8 ([studies/CARD-r8.md](studies/CARD-r8.md)).
   - **All sixteen of D0's gates:** each has a row in the registry since PROV, 17 rows.
   - **`--require-all`:** it fails today on the nine card records skipped by name: E0C-CARD-STALE twice, E1C-CARD-STALE, LRN-C-CARD-STALE, R6-CARD-STALE twice and R7-CARD-STALE three times. They are made again last, under the final definition, once the two tries have moved it. *Restated by the lead at round 9's close:* the nine were made again on 2026-12-08 under the definition round 9 held, and skip nothing; `--require-all` on both sizes is still to run.
   - "Trying" is a run made and recorded whatever it finds, not a pass required. 200 MHz and "any given input" stay outside v1.0.
4. **Branches left unmerged:** none of round 8's. `lead/r8-spec`, `lead/r8-records`, `lead/r8-merge`, `parcel/PROV`, `parcel/RTL-R`, `parcel/E1F` and `parcel/E3C` are each in `r8`. From earlier rounds, as round 7's close left them.
5. **What round 9 is.** Nothing is drafted. *Answered on 2026-12-07:* round 9's plan, approved that morning ("Approve all"), [plans/R9-the-two-tries-and-the-records.md](plans/R9-the-two-tries-and-the-records.md). By the plan's question 4, the two tries together: an s24x3 image tried on the card, and noise-colour drift tried by replaying a coloured stream through this round's replay, its source committed first. Then the card records made again under the final definition, and `--require-all`. Among the other routes:
   - E3 with its training stretch on the card, the set made by the fabric's learner;
   - the out-of-context check made to time a block's input paths, or each of its uses to say that it does not;
   - a clock above 100 MHz, his goal, outside v1.0 by the lead's reading;
   - and "Routes for later".
6. **Round 3 to 6's folders on the box,** `/data/undertone-r3` to `-r6`, are still there (the round's ledger, 2026-12-02 07:55 and 2026-12-03 08:36). Whether they are still needed is not read. Round 8's own was removed whole after its copy back. *Answered on 2026-12-07:* by the plan's answer 2, each was hashed on the box, every file not found on the desktop by its SHA-256 copied back first, and each removed after its ALL-HERE, by 07:11:39 on the box's clock. The four folders held 12,703,652,183 bytes, and `/data`'s free bytes went from 10,393,403,392 to 23,206,420,480 ([VALIDATION.md](VALIDATION.md), round 9's entry).
7. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 7's close (2026-12-01)

Round 7 ran on the branch `r7`. What the round leaves for him:

1. **The push.** Not asked yet. The lead asks him before `main` moves, once the closing verifier and its narrow passes are answered. *Answered on 2026-12-01:* "Push it". `main` moved to `r7`'s tip by a fast-forward and was pushed; only `main` went out.
2. **The lead's decisions in the round, each his to overturn.** The whole list is in VALIDATION.md under round 7's "The lead's calls". Among them:
   - the reset's moment, the step that takes frame r, and its refusal RESET_PENDING, with no counter of resets;
   - E2F's probe, a stretch of noise solved exactly, where the plan named impulses; and the frozen model's and the e1 filter's card pieces taken from H;
   - one incremental link with the judge live, in place of a placement-only trial and then a link. It failed;
   - R1 with R1b and `keep_hierarchy`, and not the floorplan's fallback, R0;
   - the card day on the afternoon of 2026-12-01, all four of its steps, read from "some of the quick trials";
   - the six card skips at the close: LRN-C's and round 6's old record tests still skip by name, though CARD-r7 holds their facts under round 7's definition.
3. **v1.0.** *Asked on 2026-12-01 what work remains before a v1.0 release with the project's claim satisfied, his word, before 15:15 (the ledger's entry of 15:15 records it; its minute is not there):* "Wait for E3, as well as trying the 24-bit three-channel format and drift". The lead's reading, his to correct (the round's ledger, 15:15):
   - v1.0 waits for E3 on the card, recorded noise replayed in the fabric;
   - it also waits for a try on the card of s24x3, and of the drift D0's stage E2 names beside the pulse's shape, the noise colour;
   - "trying" is a run made and recorded whatever it finds, not a pass required;
   - 200 MHz and "any given input" stay outside v1.0.
   The lead had recommended v1.0 as the first six items of its answer: round 7's card record; the round's close and push; the README rewritten; E1 by the fabric's learner on the card; a registry row for the provenance gate; and the six stale card records made again. *The lead's reading:* his word keeps those and adds E3 and the two tries. Each of the three is likely to move the definition or the RTL, which makes the card records stale again. So they are made again last, under the final definition.
4. **Branches left unmerged:** none of round 7's. `lead/r7-spec`, `lead/r7-records` and `lead/r7-split` are in `r7`. From earlier rounds, `lead/w6-incr` (by design), `lead/krnl-l-nohook` and `lead/krnl-l-split` stay as they were.
5. **What round 8 is.** Nothing is drafted. *Restated on 2026-12-02:* on his word "Tomorrow at 06:00", a draft is on `r8-plan`, [plans/R8-recorded-noise-in-the-fabric.md](plans/R8-recorded-noise-in-the-fabric.md): E3 on the card through a replay source in the fabric, and, by its question 3, E1 by the fabric's learner and the provenance gate's row beside it. Among the routes the round leaves:
   - E3 on the card, which needs a replay source in the fabric ([rtl/source.md](rtl/source.md), limit 13: "Replay is not here");
   - s24x3 on the card;
   - the noise colour's drift, which needs D8's coloured-noise form, the whitened filter, held in D0 section 6 as believed and uncommitted;
   - E1 by the fabric's own learner on the card;
   - a registry row for the provenance gate;
   - the out-of-context check made to time a block's input paths, or each of its uses to say that it does not;
   - a clock above 100 MHz, his goal, outside v1.0 by the lead's reading;
   - and "Routes for later".
6. **The next morning's card window.** *Answered on 2026-12-01:* "Release it". B0552 and B0553 were released at 15:16; no booking of Undertone's is left on the TimeSheet.
7. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 6's close (2026-11-30)

Round 6 ran on the branch `r6`. What the round leaves for him:

1. **The push.** *Answered on 2026-11-30:* "Go ahead and push". `main` moved to `r6`'s tip by a fast-forward and was pushed; only `main` went out.
2. **The lead's decisions in the round, each his to overturn.** The whole list is in VALIDATION.md under round 6's "The lead's calls". Among them:
   - the split as the round's floorplan, where the pin tied it on the plan's rule;
   - the tree's default floorplan left at `learn`;
   - W6's change, committed on `lead/w6-incr` without the second size;
   - F1 and F2 running the timed generations alone, not the whole of E0;
   - the card day moved to the morning of 2026-11-30, at his request through cft-fp256's lead.
3. **Branches left unmerged:** `lead/w6-incr` (`d41d15b`, W6's change, by design); and, from round 5, `lead/krnl-l-nohook` and `lead/krnl-l-split`. Track D tried the split's floorplan from `r6`'s own `hw/floorplan_split.tcl`, which BLD made from it.
4. **What round 7 is.** Nothing is drafted. *Restated on 2026-11-30:* on his word of about 08:58, a draft is on `r7-plan`, [plans/R7-drift-in-the-fabric.md](plans/R7-drift-in-the-fabric.md): stage E2 on the card, with a learner that forgets. Among the routes the round leaves:
   - the build's default floorplan made the split;
   - the Fetch's 52 ms, now the largest host part after the start;
   - stage E1 with its sets learned in the fabric, on the card;
   - stage E2 on the card, which needs `e1` in the fabric;
   - s24x3, the largest known next addition, for which BLD's placement-only mode was built;
   - a clock above 100 MHz, which his word left out of this round;
   - and "Routes for later".
5. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 5's close (2026-11-27)

Round 5 ran on the branch `r5`. What the round leaves for him:

1. **The push.** *Answered on 2026-11-27:* "Go ahead and close round 5 and then push". `main` is `r5`'s tip, with the earlier push of the figures merged into it (their commits were cherry-picks of `r5`'s own).
2. **The lead's decisions in the round, each his to overturn.** The whole list is in VALIDATION.md under round 5's "The lead's calls". Among them:
   - the day's link started on KRNL-L's READY commit while its verifier read it;
   - the floorplan that pins the learner in SLR1, which is in `r5` and is now believed to cost the clock;
   - a fourth link, the pin taken out, started overnight on the lead's own initiative and past no verifier;
   - the learner's card day run on the new image at its lowered clocks.
3. **Two branches left unmerged:**
   - `lead/krnl-l-nohook` (`5db05d9`, the pin taken out; its link stopped and unjudged; *restated:* stopped through the card day, resumed at 08:50, unjudged at the close; *restated after the push:* it failed in routing at 08:59, 31,380 signals unrouted, with the whole kernel in SLR0 at 56% of its CLBs: round 5's ledger, entry 09:00);
   - `lead/krnl-l-split` (`70e3956`, a second fallback, never linked).
4. **What round 6 is.** Nothing is drafted. *Restated on 2026-11-27:* on his word of about 09:15, a draft is on `r6-plan`, [plans/R6-routing-build-and-clock.md](plans/R6-routing-build-and-clock.md): routing, the build's time and the clock. Among the routes the round leaves:
   - stage E1 with its sets learned in the fabric, on the card;
   - the URAM pool's image at 100 MHz, which the pin's removal may give;
   - stage E2 on the card, which needs `e1` in the fabric;
   - s24x3 on the card;
   - the host's parse, and Logan's 200 MHz goal, under "Routes for later".
5. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 4's close (2026-11-25)

Round 4 ran on the branch `r4`. By his answer to the plan's question 6, the lead asks him before `main` moves and anything is pushed. What the round leaves for him:

1. **Whether `main` moves to `r4` and is pushed**, once the closing verifier's pass and the narrow passes on the lead's answers are clean. **Answered on 2026-11-25, after the second narrow pass: "Yes push, nice job".** `main` is `r4`'s tip and is pushed. The other three are open.
2. **The lead's decisions in the round, each his to overturn.** The whole list is in VALIDATION.md under "The lead's calls" of round 4's first entry. Among them:
   - the fabric's pulses a subset of the definition's, with `e1` refused by name on the card;
   - four other parcels' test files and one bench edited by the lead for that change;
   - the expect run and E2's full run made on the commits the merges then took, not after the merges;
   - E0C's code merged before the last test gaps were closed, the gaps being in tests only;
   - the card day begun half an hour early, when cft-fp256 freed the card.
3. **What round 5 is.** *Answered on 2026-11-25:* on his word "Begin drafting round 5's plan ... Focus on proving things for now rather than speed", the plan is [plans/R5-learning-in-fabric-and-real-noise.md](plans/R5-learning-in-fabric-and-real-noise.md), approved by him that day with every recommendation ("Approve all"). Among the routes the round leaves:
   - stage E2 on the card, which needs `e1` in the fabric and a new image;
   - the host's parse, 79% of a generation;
   - D0's phase B, the learner in the fabric;
   - Logan's 200 MHz goal, and the other routes under "Routes for later".
   Nothing is drafted.
4. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 3's close (2026-11-25)

Round 3 ran on the branch `r3`. By his word on the plan the lead asks him before `main` moves and anything is pushed. What the round leaves for him:

1. **Whether `main` moves to `r3` and is pushed**, once the closing verifier's pass and the narrow pass on the lead's corrections are clean. **Answered on 2026-11-25: yes, once the verifier returns ready**, and draft round 4. His words are below, under "Logan's words, as given". **Then, asked again after the second narrow pass: "Yes, push".** `main` is `r3`'s tip and is pushed. The other three are open.
2. **The lead's decisions in the round, each his to overturn.** Among them, and the whole list is in VALIDATION.md under "The lead's calls" of each round-3 entry:
   - the kernel under Vitis's user-managed protocol, with its registers a block of their own at 0xE00, where the plan put its control below 0x10;
   - the first build keeping the definition's largest pool, which is most of its LUT memory (BELIEVED);
   - two verifiers' findings against parcels' documents restated by the lead, not sent back;
   - no fourth verifier on HOST, and HOST's last change, its syncs from byte 0, merged with no verifier;
   - the box's build started before HOST was READY and KRNL merged;
   - a second link with one setting changed, taken as BUILD's own work, not a design change;
   - the card day's second part at 2^20 frames.
3. **What round 4 is.** The plan's own next step after bit identity is stage E0 on the card, with its statistics: sensitivity on the card. Logan's 200 MHz goal and the other routes are under "Routes for later". Stage E2, the learner in the fabric, is D0's phase B. Nothing is drafted. *Restated by the lead on 2026-11-25:* on his word "Then begin the round 4 draft", the draft is [plans/R4-card-e0-and-drift.md](plans/R4-card-e0-and-drift.md), on the local branch `r4-plan`. It recommends stage E0 on the card and stage E2 in software. **Answered on 2026-11-25:** approved with two changes, his words below. Its stage E0 on the card adds no new fact about sensitivity, since the card equals the model, so this item's "sensitivity on the card" is D0's name for the stage, not what it shows. (Stage E2 is D0's induced drift; this item's "the learner in the fabric" is phase B, not E2.)
4. **Raspberry Shake's licence.** Held, by his word.

### Open with Logan at round 2's close (2026-11-23)

Round 2 was run on the branch `r2`. By his word on the plan the lead asked him before `main` moved. **He answered the first of these that evening, "Yes, push": `main` is `r2`'s tip and is pushed. The other five are open.** What the round leaves for him:

1. **Whether `main` moves to `r2` and is pushed: answered, yes.** His words are below, under "Logan's words, as given".
2. **What the head costs**, now measured: 624 DSP slices under 16-bit samples and 816 under 24-bit, at twelve hidden units, of the card's 5,952. The test for "simple enough" passed on a count of multipliers, which put the head at a tenth of the filter bank; in slices it is three to four tenths. The ways down, each measured or worked in [studies/SYN-head.md](studies/SYN-head.md): fewer hidden units (four is 208 and 272); a smaller bound on the pool or the taps, which narrows the head's multipliers and changes the model's definition; or the head as it is.
3. **The lead's decisions in the round, each his to overturn**: three refusal names that the fabric raises and the model never does, and two bounds the fabric has and the model does not (a noise table of 32,767 entries, 1,024 pending truth records); the core's refusal of a shadow weight write while frames of the old weight set are still in its pipeline, ruled a stated limit and not a finding against the model; the learner's trainer in exact integer arithmetic, where D0 says the host "trains in floating point"; two refusal mutants a module in the RTL benches, in place of two a refusal name; the seam made a parcel where the plan gave it to the lead, and built on the two RTL parcels before either was verified; the seam's document corrected by the lead at the merge and not sent back; the verifier passes on the detector core ended after the third, with one last stream left to the round's closing verifier; and, at the close, **what that verifier then found left as a stated limit and not closed with tests**: two more faults in the core's overflow flag that every bench passes, the RTL right in both (limit 23 of [rtl/core.md](rtl/core.md)).
4. **Which sample format the first build takes: answered on 2026-11-24**, 16-bit samples on one channel, by his approval of round 3's plan with its third question as recommended. The RTL still takes the format as a parameter and every bench runs under both.
5. **Raspberry Shake's licence.** Held, by his word.
6. **For the next round's plan**: the launches seen so far are loud, not faint, within 50 km; the gate's second size is past ten minutes and its runner runs one bench at a time; nothing bounds a single test in simulation; four verifier passes on the detector core each found one more fault in its overflow flag that the bench let through, the last of them two, which asks for a test of the flag over all its sources and both directions at once and not another point test (the closing verifier's two streams are kept in the round's folder); the gate is green, without a word, on a long run's record of an earlier definition; the simulator's warnings are read by no one; there is no host library and nothing on the card.

### Open with Logan (2026-11-23, after his answers at the round's close)

His answers are below, verbatim, under "Logan's words, as given". What they leave open:

1. **What round 2 is: answered.** He approved the plan on 2026-11-23 with one change (his words are below). He asked for it that day ("Yes draft the plan"). The draft is [plans/R2-fabric-in-simulation-and-the-learner.md](plans/R2-fabric-in-simulation-and-the-learner.md); it recommends two tracks, the fabric in simulation and the learner in software, and ends with six questions for him. A seventh, how the RTL simulators are provided, he answered while the draft was being checked: a Docker image of this project's own. Nothing of round 2 has started.
2. **Whether a hidden layer is "simple enough".** His word: "Hidden layer from the start if simple enough, otherwise without for the initial design." The draft proposes a four-part test for it, fixed before the design is drawn, and asks him whether that test is the one he means (its question 2). **Answered by the test, 2026-11-23:** he approved the four-part test with the plan; all four parts held, and the hidden layer is in the model. What is open with him now is its cost in fabric, measured in part that day: see "Where the project stands".
3. **Which sample format the RTL takes.** His word on D0's row D1 was "Proposed is approved", which the lead reads as 16-bit samples on one channel, to start. The draft asks it as its question 3, and recommends RTL that takes the format as a parameter.
4. **Raspberry Shake's licence.** Held, by his word.

Settled by those answers: the push of round 1; the package index's terms.

## Routes for later

Written on Logan's word of 2026-11-25 ("make a note of the general 200mhz goal as well as the potential future routes to explore"). **None is planned or approved.** A round's plan takes one up only with his word. Each figure has a row in the register at the end of this section.

1. **A kernel clock of about 200 MHz: his goal.** The first build runs at 100 MHz (R1). The overnight sweep asked for 200, and v++ lowered the kernel's clock to 108.2 MHz (R2). A link at 150 MHz was still routing when this was written; its result is in round 3's ledger. *Restated by the lead at round 3's close:* it ran at 127.4 MHz ([rtl/krnl.md](rtl/krnl.md), row K30). What stands in the way, in the order the timing reports show it:
   - **The register writes' checks.** In one clock, `configure`'s word count is worked out from the shape registers and compared with the word written, and the result gates every write that is taken, the weight registers' among them (R3, R4). The shape registers change only when written, so the count can be worked out a clock early and held in a register. This is a change to the register interface, not to the detector's datapath. It touches the order in which one write's faults are named, which the benches hold against the model.
   - **The pool's write address**, the worst path at 100 MHz (R1). At 200 MHz Vivado copied that net to spread its load, and its paths met with 0.009 ns to spare. Route 2 below would remove it. *Corrected by the lead after round 3's closing verifier:* that was a misreading. The 0.009 ns is the hold slack of two paths into the pool's memory, under the report's "Min Delay Paths", and their copied cells are `s4_rect_reg`'s, not the write pointer's. The report's ten setup paths for the kernel's clock at 200 MHz all start at `shp_filters_reg[7]`. So whether the pool's setup paths met at 200 MHz is not known: the timing query below would say. *Corrected by the lead after the narrow pass:* the query below runs on the third link's routed design, which is at 100 MHz, and the sweep's routed designs were not kept. So no query on what is kept can say. A 200 MHz link made again, with its routed design kept, would.
   - **Not measured: what fails behind those two.** A row's 128 products are summed in one stage ([rtl/core.md](rtl/core.md), section 10, limit 2). At 200 MHz that may need more stages, which changes the core's latency of eleven clocks and every bench that holds it.
   - **The first step is a timing query, not a change.** The third link's routed design is kept on the box. A query on it that lists every kernel path longer than 5 ns would show what an RTL change has to cover. The sweep's own routed designs were not kept. *Restated by the lead after round 3's second narrow pass:* it would show the paths over 5 ns as that design was placed and routed for 100 MHz. A design placed for 200 MHz may differ, so it is a list to start from, not all an RTL change has to cover.
   - **What the clock buys.** The core takes one sample a clock (R5), and each sample writes a 32-byte record (R6). For on-card noise, the card's part of a stage takes seconds at either clock, and the host's reading and scoring of records is the slower part. For a real sensor the clock does not matter (R9). *Restated by the lead on 2026-11-25:* the core can take a sample a clock, but the chain as built takes one every 20 clocks under 16-bit one-channel samples, because the noise source offers a frame every 20 (round 3's plan, L12), and the card day measured about 200 ns a frame at 100 MHz (R11). So the chain takes 5 x 10^6 samples a second at 100 MHz and 10^7 at 200, not 10^8 and 2 x 10^8. For on-card noise a stage's card time is still seconds at either clock.
2. **The pool out of LUT memory and into URAM.** The kernel holds about half the chip's LUT memory, almost all of it the pool, and uses none of its URAM (R7). Moving the pool would make room for route 3 and remove the worst path at 100 MHz. It changes the RTL and not the model. URAM's read takes more clocks than a LUT memory's, so the pool's forwarding ([rtl/core.md](rtl/core.md), section 3) would change with it: BELIEVED.
3. **Two models on one stream: his concept.** One source and one injector would feed two detector cores on the same clock, and their records would pair up by index. A clock for each would add a crossing between the two and no speed, since a core takes at most one sample a clock. Two copies of today's kernel do not fit, because of their LUT memory (R8). *Restated by the lead after round 3's narrow pass:* by arithmetic, R8's 97.3 percent of the part's LUT memory before the platform's own; no link of two copies was tried. After route 2 they would.
   - **What it is for:** a frozen copy beside a learning copy, both judged against the injector's labels at an equal false-alarm rate, with the learning copy swapped in when it wins. The weight swap for that exists. Stage E2 of [D0](studies/D0-rough-design.md), section 8, already plans several models on one stream.
   - **What it is not for:** one model's detections used as labels for the other. Labels come from the injector, never from a detector (D0, section 8 and row S6). Taking that up would be a hypothesis of its own, with its own control.
   - **When it earns its room.** The noise source is seeded, so two runs one after the other see the identical stream, and they give the same paired comparison with one core. Two cores at once pay off on a stream that cannot be replayed, such as a live sensor.
4. **Records thresholded on the card.** Every sample writes a record, so one hour at 100 MHz is more records than a host can take (R10). Writing only records above a threshold, with counts of the rest, would let a long run measure a lower false-alarm rate than one buffer allows (D0, row D10). It changes the record format and the definition.
5. **One multiplier for many taps.** A real sensor gives about 100 samples a second (R9). At 100 MHz one multiplier could serve many taps in turn, so a much larger model would fit on the same card. It would be a different core, for a real-data stage. No figure for it has been worked.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| R1 | The third link asked 100 MHz and achieved 100 MHz. The kernel clock's routed worst slack is +0.122 ns, on a path from the pool's write pointer to the pool memory's write address, with 0 logic levels | MEASURED | round 3's ledger, 2026-11-24 18:02: the image's info file and the routed timing summary | a reading of the same reports that differs |
| R2 | The sweep's 200 MHz link of the same commit: v++ lowered the kernel's clock to 108.2 MHz; its routed worst slack is -4.242 ns against 5.000 ns | MEASURED | round 3's ledger, 2026-11-25 03:51: the info file's "Achieved Freq: 108.2 MHz" and the routed timing summary | a reading of the same reports that differs |
| R3 | That link's ten worst kernel paths begin at the shape register `shp_filters` and end at the weight registers; the worst is 26 logic levels and 9.218 ns | MEASURED | the same timing summary | a reading of the same report that differs |
| R4 | Those paths are the register writes' checks, which gate every write taken | BELIEVED | [rtl/core/core.sv](../rtl/core/core.sv), the write's checks and `wcode`, read by the lead | a timing query that names the cells on the path |
| R5 | At one sample a clock the core takes 10^8 samples a second at 100 MHz and 2 x 10^8 at 200 MHz. *Restated by the lead on 2026-11-25:* that is the core alone. The chain as built takes a frame every 20 clocks under s16x1 and every 60 under s24x3, the source's rate: 5 x 10^6 a second at 100 MHz and 10^7 at 200, under s16x1 | COMPUTED | D0, row D5; [rtl/core.md](rtl/core.md), a frame taken at every rising edge. The restatement: round 3's plan, L12, from `docs/rtl/source.md`; 10^8 / 20 and 2 x 10^8 / 20 | arithmetic |
| R6 | At 32 bytes a record, that is 3.2 GB/s and 6.4 GB/s of records. *Restated by the lead on 2026-11-25:* at the chain's rate under s16x1, 160 MB/s and 320 MB/s | COMPUTED | [rtl/krnl.md](rtl/krnl.md), section 2, a slot of 32 bytes; R5 | arithmetic |
| R7 | The kernel alone, after synthesis in the third link: 329,499 LUTs, 37.80 percent of the chip's; 196,089 of them as memory, 48.63 percent of the chip's LUT memory; 729 DSP slices of 5,952; 0 URAM of 640 | MEASURED | the third link's synthesis utilisation report for the kernel, kept on the box | a reading of the same report that differs |
| R8 | Two copies of that kernel need 392,178 LUTs as memory of the chip's 403,200, 97.3 percent, before the platform's own | COMPUTED | 2 x 196,089 / 403,200, from R7 | arithmetic |
| R9 | A seismometer of the kind the project has looked at gives about 100 samples a second | BELIEVED | from memory, not read | the stations' own metadata |
| R10 | One hour at 100 MHz is 3.6 x 10^11 samples and 1.152 x 10^13 bytes of records. *Restated by the lead on 2026-11-25:* at the chain's rate under s16x1, 1.8 x 10^10 samples and 5.76 x 10^11 bytes, 72 times the card's 8 GB of HBM, so route 4's reason stands | COMPUTED | 3,600 x 10^8, then x 32, from R5 and R6; the restatement 3,600 x 5 x 10^6, then x 32, and 5.76 x 10^11 / 8 x 10^9; the 8 GB from [studies/P03-platform.md](studies/P03-platform.md) | arithmetic |
| R11 | On the card, at 100 MHz under s16x1, about 200 ns a frame, 20 clocks: 171 to 206 ns in the shortest of four windows and 198 to 202 in the other three | COMPUTED | [studies/CARD-first-light.md](studies/CARD-first-light.md), row C12 | the reads' times |

## Logan's words, as given

Kept verbatim, with their dates. The lead's reading follows each, marked as the lead's.

**2026-11-21, the opening message:**

> I'd like to start researching into various approaches utilizing FPGA for ML, OpenTPU is the current system our work will likely be based on or build off of, however Im more interested in allowing the weights to be adaptable while retaining the speed of FPGA fabric and memory (We have a U50 to utilize), since memory is limited to 8gb and traditional LLM inference isnt particularly interesting I'd like to try a high speed low latency model of some sort, perhaps realtime signals analysis? The adaptive portion of the experiment would be seeing if the model could learn to recognize faint signals or otherwise 'missed events'
>
> Go ahead with some research on the topic to see current works

*The lead's reading:* the goal is adaptable weights at fabric speed on the U50; signal analysis is a suggestion, not a requirement; OpenTPU is a likely starting point, not a fixed one.

**2026-11-21, after the survey:**

> *A few small notes/corrections:
> The card is running on a different machine running linux, proven working along with the needed tooling versions to build for it (see cft-fp256 project)
> My card also lacks the network port, so communication has to go over the PCIE link.
>
> Would a different subject work better for this system? Ideally it would be designed to work on any given input with a properly configured model to start. But a 'easy' target might be better for a start

*The lead's reading:* PCIe is the only data path, so the source is replay from HBM or generation on the card. Two design goals: an input-agnostic core, and an easy first target.

**2026-11-21, on method:**

> Before we begin, look at 'HonestFramework' and 'ParcelRound', they are how I prefer to work with AI on projects, for a project reference cft-fp256 utilizes both. Once you finish reading on both methods set up the project in their fashion and draft the rough design

*The lead's reading:* both methods bind this project from its first file. The lead read HonestFramework at `65447fd` and ParcelRound at `origin/main` `f42242e` (its local checkout is behind; see [CLAUDE.md](../CLAUDE.md)).

**2026-11-21, on the design D0:**

> I've reviewed it, all are approved with the recommendations and you may create a remote with gh and push AOTPU was intended to stand for 'Adaptable OpenTPU', however I was unaware how outdated it had become by this point. So if you have name suggestions which better align with my typical naming I'd be open to them

*The lead's reading:* each of D0's six questions is answered with its recommended option:

1. the first target is a known pulse in on-card white noise, with a recorded seismic stream as stage E3;
2. SystemVerilog with cocotb benches and the Vitis RTL kernel flow;
3. phase A first (the host trains, the fabric swaps), then phase B in the fabric;
4. this project may simulate in `cft2204`, build on `amd-arc-box` and book daytime card windows through the TimeSheet, with only the lead touching the box and the card;
5. the standing rules below carry over;
6. the lead commits the setup.

Beyond the six: the lead may create a remote with `gh` and push. The name was meant as "Adaptable OpenTPU", and he is open to another.

**2026-11-21, on the name and the remote** (by the question dialog, verbatim):

- Which name should the project take on GitHub and in its documents? "Undertone"
- Should the new GitHub repository be private or public? "Public"

*The lead's reading:* the project is Undertone from this date. The lead had recommended another name and a private repository; he chose otherwise on both. The local folder keeps its old name until he renames it.

**2026-11-21, asking for the plan, and on real data:**

> Sure, draft the plan. One concept I had regarding 'training' is utilizing earthquake sensor data but correlating it with SpaceX (or any publicly available) launch times, we can utilize the sensor stations position in relation to the SpaceX site to have different 'levels' of signal to noise with known timestamps. It would also help prevent our fake data from being 'too fitted' for the purpose. I prefer to work with real data when able.

*The lead's reading:* draft the plan for the first round. A proposal for the real-data stage: seismic records labelled by public launch times, with a station's distance from the launch site as the ladder of signal strength. A standing preference: real data where it can be had. The plan takes this up as a study parcel and as a question back to him; it changes nothing in D0 until he answers.

**2026-11-23, starting round 1, and on the licence:**

> Go ahead and begin your work, you may create bookings using TimeSheet if you need any resources. Regarding the license, would MIT be a better fit? Apache was chosen for cft-fp256 since part of that project is a contract and Apache suits that better, but here may be different. I prefer the easiest option for others to reutilize the work if they desire to.

*The lead's reading:* the round starts, with the plan's questions 1 to 5 and 7 as recommended; bookings on the TimeSheet are allowed; the licence is MIT. The lead's fuller reading closes the plan of record. Because the word to push is read from "go ahead", the lead asks again before the push at the round's close.

**2026-11-23, on data services, downloads and two services' terms.** The lead had told him that a study agent queried two station-metadata services before reading that using them accepts their terms, that rows from both were being held out of committed files, and that the study proposed a download for his approval.

> If a public data service exists to query it may to determine if it would be useful here. Downloads are also permitted. Allow EarthScope and I'll look into Raspberry Shake

*The lead's reading:*

1. An agent of this project may query a public data service to find out whether it would be useful.
2. Downloads are permitted. The lead reads this as covering what this project's work needs, the launch-data study's proposed download first: not as leave to fetch anything unrelated to it. It replaces, for this project, the rule carried from cft-fp256 that each file be approved.
3. EarthScope's service may be used, and rows from it committed, with the acknowledgement its terms ask for.
4. Raspberry Shake stays held until he has looked: no request to it, and no row from it in a committed file.

**2026-11-23, at the close of round 1.** The lead had put six things to him: the push; the detector's head, which is one linear layer with no bias where D0 says "a small dense head"; D0's row D1, 16-bit samples on one channel, beside real records of three components of which two files in 25 need 17 bits; a package index whose terms exclude a person on a sanctions list; Raspberry Shake; and what round 2 is. He answered the first five, by number:

> 1. Push
> 2. Hidden layer from the start if simple enough, otherwise without for the initial design.
> 3. Proposed is approved
> 4. I don't believe I'm on a sanctions list so should be good there.
> 5. Stays held for now.

*The lead's reading:*

1. `main` moves to `r1`'s tip and is pushed. This is his word for round 1's push, not a standing word for later ones.
2. The detector's head gets a hidden layer if that is simple enough, and stays one linear layer for the initial design if it is not. He did not say who judges "simple enough". The lead takes it as a question for round 2's plan to answer with a measurement, at a design stop, before any RTL is written: what a hidden layer costs in the model (the datapath, the blob's version, every width after the pool) and in the fabric (multipliers and bits), set beside what one layer costs. Until that is answered the model is as it is.
3. Row D1 of D0 is approved as proposed: 16-bit signed samples on one channel, to start. That is the lead's reading of four words, and there is another: that the wider, three-channel format the lead had described beside it is what he approves. The model runs under both formats and nothing built is tied to either, so the two readings part only when the first RTL target is chosen. The lead asks him then.
4. The package index may be used. Its terms exclude a person on a sanctions list, and he does not believe he is on one. Installs still go into a virtual environment, with the shared cache off.
5. Raspberry Shake stays held: no request to it, and no row from it in a committed file.

The sixth, what round 2 is, he did not answer then. Asked next whether the lead should draft the plan, he said, the same day:

> Yes draft the plan

*The lead's reading:* draft it, for his approval, as with round 1. It is not leave to start round 2, to commit beyond the draft's own branch, or to push.

**2026-11-23, on Docker.** The lead had told him that the WSL environment has no RTL simulator installed, that the sibling project runs its benches in a Docker image, and that the draft asked whether this project should have an image of its own.

> You may install anything needed to the docker environment, or create a new one for this project if needed

*The lead's reading:* a Docker image of this project's own may be created, and what the work needs installed in it. The lead takes the new image and leaves the sibling project's as it is. It answers that one question of the draft. It is not approval of round 2, and no image is built before the round is approved; the lead ran one throwaway container of the base image already on the desktop, to read which versions it offers.

**2026-11-23, approving round 2's plan.** The lead had put the draft's six questions to him, each with a recommendation: which round; the four-part test for "simple enough"; the sample format for the RTL; whether the launch experiment is in this round; whether anything runs on the box; and the push at the close.

> Approved with recommendations except 5 do a synthesis to measure real cost

*The lead's reading:* round 2 starts. Questions 1, 2, 3, 4 and 6 are answered as recommended: both tracks; the test as written; RTL that takes the sample format as a parameter; the launch experiment in this round; and the lead asks again before `main` moves and anything is pushed. Question 5 he answered with its alternative: after the detector core's RTL is READY, the lead makes one synthesis of the head alone on the box, booked on the TimeSheet, to measure what it costs. The plan's notes after approval say what that piece is, its control and its limits. His word is not leave to push.

**2026-11-23, at the close of round 2.** The lead had put five things to him with the round's summary: whether `main` moves to `r2` and is pushed; what the head costs, and the ways down; the lead's decisions in the round; the sample format of the first build; and Raspberry Shake's licence. The first was put as a question of its own, "Move main to r2 and push round 2 to GitHub?", with the lead's recommendation to do it.

> Yes, push

*The lead's reading:* `main` moves to `r2`'s tip and is pushed. It is his word for round 2's push, and not a standing word for later ones. It answers the first of the five and none of the others: they stay open, in "Open with Logan at round 2's close" above.

**2026-11-24, after round 2's push.** The lead had reported the push and asked "Draft the plan for round 3 now?". He changed the session's model to Opus 5.5 and answered:

> Yes, draft it. We are also switching the parcel models to Opus rather than Fable as they have been

*The lead's reading:* the lead drafts round 3's plan, on a local branch, and it goes past a verifier before it comes to him, as round 2's did. **From round 3, every parcel runs on Opus, named when it is sent.** In round 2 the lead named no model for a parcel, so each ran on the session's model, Fable; the verifiers were sent on Opus by name, but for the two closing passes, which ran on the session's model. His word names the parcels. Whether the verifiers stay on Opus, which is now the parcels' model too, the plan puts to him as a question.

**2026-11-24, approving round 3's plan.** The lead had sent him the fifth draft, after four verifier passes, with its seven questions and a recommendation for each, put as one question: "Approve round 3's plan with every recommendation?"

> Approved, aim to work till roughly 6pm today, resuming 6am tomorrow.

*The lead's reading:* round 3 starts, with all seven answered as recommended: shape A, first light on the card; the small first build; 16-bit samples on one channel, which settles which reading of "Proposed is approved" the first build takes; LCH-4, the faint launches, in this round; every verifier on Opus, by name; the card day the lead's alone, in a booked daytime window, with word to him before and after; and the lead asks him again before `main` moves and anything is pushed. His hours: the round's work, the lead's and every agent's, stops at about 18:00 on 2026-11-24 and resumes at 06:00 on 2026-11-25. His word is in the plan, with the reading of each answer. It is not leave to push.

**2026-11-24, on the card and the sibling.** Unasked, while the round ran:

> I don't believe they are utilizing the U50 for anything today until the nightly booking but if you have questions about the build tooling or U50 you can ask the cft-fp256 session

*The lead's reading:* the card may be booked today, in daytime, before cft-fp256's nightly booking; the lead may ask that project's lead about Vitis, the build and the card. It asked that day, and its answers are in the round's ledger: the card left unheld and healthy by 17:45, the image loaded by the host and never programmed by hand, the kernel clock's period read from the routed summary, one heavy link at a time.

**2026-11-24, on the clock.** Unasked, after the build at 100 MHz was planned:

> If it passes well we can also try higher frequencies simply to see where we cap out at. But this is a decent starting point

*The lead's reading:* the first build stays at 100 MHz, the card day's image. If it closes with room, builds at higher kernel clocks find where this design stops closing, one link at a time on the box, each MEASURED by its own routed timing summary; after the card day, and not a change to the first light's target.

**2026-11-24, on a third link.** The first two links for the card failed in placement, a chain of DSP blocks taller than a column; the lead had asked "Add the delay-line attribute to the core and build a third time?":

> Try the third build, if that still fails we send back for changes

*The lead's reading:* one more link, with the attribute `keep` on the core's delay line, the lead's edit, gated on the second size; if it fails too, no fourth by the lead, and the fix goes to a parcel.

**2026-11-24, on a sweep tonight.** The third link routed at 100 MHz with a router's estimate of 0.055 ns to spare, too late for the card that day, whose session moved to the next morning:

> Since the card cant run tonight, go ahead with an overnight frequency sweep, seeing if 100mhz is actually the limit or if Vivado just closed timing tight. The cft project showed similar tight timing at varying speeds

*The lead's reading:* the sweep comes before the card day, not after it, and changes nothing the card day runs: links of the same commit at higher kernel clocks, on the box, one at a time behind the third, at the lowest priority under cft-fp256's night on the box's CPUs, the card untouched. 200 MHz first, then two clocks chosen by what closed. A clock closes when the image carries the clock asked for; v++ lowers a kernel clock that fails, and the clock it lowers to is MEASURED too. Each result is the routed timing summary of its own link: it says where Vivado closed a design, not how that design behaves on the card.

**2026-11-25, on the clock as a goal.** The lead had told him that the 200 MHz link did not close, that v++ lowered the kernel's clock to 108.2 MHz, and that its worst path is the register writes' checks, not the detector's datapath:

> Would we likely be able to go faster if we resolved the issue in RTL? Not right now, but in the future. Ideally Id like to reach ~200mhz just as a goal, but what sort of performance does the frequency translate to for the intended usecase?

*The lead's reading:* about 200 MHz is his goal for the kernel's clock, in a later round and not this one. It is not a requirement of any stage, and nothing of round 3 changes for it. The lead's answer that day: the core takes one sample a clock, so the clock is samples a second; for on-card noise, a stage's time on the card is seconds at either clock; for a real sensor the clock does not matter. *Restated by the lead on 2026-11-25:* the first part of that answer was wrong for the chain as built. Its source offers a frame every 20 clocks under 16-bit samples, so at 100 MHz the chain takes 5 x 10^6 samples a second, not 10^8, and the card day measured about 20 clocks a frame (R5, R11). The rest stands. Logan was told the correction that day. It is route 1 of "Routes for later", above.

**2026-11-25, on two models at once.** After that answer:

> The U50 has 2 clocks correct? I was curious if it would be conceptually possible to place 2 'tiles', one for each clock to allow both to run in parallel to process the same data through 2 models to allow the two to compare to aid learning? Just a concept

*The lead's reading:* a concept, not a request for work. The lead's answer that day: the platform gives a kernel two clocks, but two models on one stream belong on one clock, and a second copy does not fit until the pool leaves LUT memory. A frozen copy beside a learning copy, both judged on the injector's labels, fits the design; one model's detections as the other's labels does not. It is route 3 of "Routes for later", above, with route 2 before it.

**2026-11-25, asking for this note:**

> Go ahead and make a note of the general 200mhz goal as well as the potential future routes to explore like this one

*The lead's reading:* the goal and the routes are written into this file, under "Routes for later", each with what stands in its way and its figures' bases. That section is the note. It plans nothing, and approves nothing.

**2026-11-25, on the push and round 4.** The lead had told him the closing documents were committed and the round's closing verifier was reading the lead's work on a sealed clone, and that after it, and a narrow pass on the lead's corrections, the lead would ask him whether to push.

> Once the verifier returns ready you are clear to push and begin drafting round 4

*The lead's reading:* `main` moves to `r3`'s tip and is pushed once the round's verifiers return it ready. That is the closing verifier's pass if it finds no regression and no wrong answer, or else the narrow pass on the lead's corrections, once that finds none. If a pass finds one, the lead corrects it and the narrow pass reads it, before anything is pushed. Then the lead drafts round 4's plan, on a local branch, past a verifier, for his approval, as rounds 2 and 3 were. His word is leave to push round 3 on that condition. It is not approval of round 4, and nothing of round 4 is built before he approves its plan. *Restated by the lead after the narrow pass, whose verifier read this as going beyond the words:* when he spoke, "the verifier" was the closing pass, which did not return ready, and the reading above set no bound. **The bound: one more narrow pass. If it returns with no regression and no wrong answer, the round is pushed. If not, the lead asks him first.** He is told how his word was read when the push is reported. *Restated by the lead after the second narrow pass:* it returned with no regression and no wrong figure but its planted ones. Its verifier still read the bounded reading as more than his words give, since the verifier he named did not return ready. So the lead asks him before pushing.

**2026-11-25, on the push, asked again.** The lead had told him the three passes' results: 36 of 36 planted faults found, no regression, every wrong statement corrected, the last commit read by no verifier, and that the first pass had needed corrections before it was clean. It asked "Shall I push round 3 now (yes / not yet)?"

> Yes, push. Then begin the round 4 draft

*The lead's reading:* `main` moves to `r3`'s tip, a fast-forward, and is pushed, with the commit that records this word as the tip. Then the lead drafts round 4's plan, on a local branch, past a verifier, for his approval. It is his word for round 3's push, not a standing word for later ones, and not approval of round 4.

**2026-11-25, on generations an hour, while round 4's second draft was with its verifier.**

> As a rough estimate, how many generations could we likely trial per hour? Just considering scheduling for the U50

The lead's answer that day: by the card's own time about 1,000 to 10,000 an hour, since a swap is 0.1 to 0.5 ms and a test on 10,000 injections about 0.26 s; with the host reading, scoring and training between them, about 100 to 1,000, an ESTIMATE, the host's code being the limit and untimed. The lead offered to add a timed measurement to track A's card day. He answered:

> Yes add it

*The lead's reading:* round 4's draft gains one measured row on the card day: a timed run of ten swaps, each part's time taken, so that the rate an hour is MEASURED for that host code. It is a measurement of scheduling, in the plan he has yet to approve, not approval of it.

*Restated by the lead after round 4's third plan pass, whose verifier found both wrong:* the answer's first figure did not follow from its own reason. A test on 10,000 injections at about 0.26 s gives about 14,000 an hour by the card's time alone, and about 9,000 with each run's overhead as round 3's runs had it. The "1,000" was a whole case with Python's start, about 700 to 900 an hour. And the timed run of ten swaps cannot be done as said: the host library reads a run's records only once the run has ended. So the draft now times ten runs in a row, one a generation, and the rate is COMPUTED from their measured parts. *Restated again after the fourth pass:* the answer gave its first range "by the card's own time" with no derivation of the 1,000, so where the 1,000 came from is not known; a whole case would be about 720 to 900 an hour. Its second figure, about 100 to 1,000 with the host's reading, scoring and training, is withdrawn: it is not known. And each timed run opens the device afresh, as round 3's card day did, since the library frees a run's buffer only at close. A swap inside one run needs a library change that round 4 does not make. Logan is told the correction.

**2026-11-25, approving round 4's plan.** The lead had sent him the fifth draft, after four verifier passes, with its seven questions and a recommendation for each, put as one question: "Approve round 4's plan with every recommendation, or change some?"

> Approved except verifiers on Sonnet, parcels on Opus. If possible we can do A and B in parallel, though if it would conflict too much it's acceptable to do A then B.

*The lead's reading:* round 4 starts. Questions 2 to 6 are answered as recommended: round 1's E0 stream on the card in pieces; a change of pulse shape; the overlap of `e1` proposed by E2L's design and ruled by the lead, and told to him; the card day the lead's alone, with word before and after; and the lead asks him again before `main` moves and anything is pushed. Question 7 he answered otherwise: **verifiers on Sonnet**, named in every dispatch; parcels stay on Opus. Question 1: tracks A and B **in parallel where they do not conflict**. The one conflict is the definition, which the card's image fixes, so the second pulse goes onto a branch of track B's own until track A's card day has its tree, and if the tracks meet another conflict, the lead runs A then B, as his word allows. The plan's "Logan's word" section gives the waves. His word is not leave to push.

**2026-11-25, on round 4's push.** The lead had told him the round's results: stage E0 passed on the card and stage E2 in software, with 17 of 19 planted faults found in seven passes, its slips, and that the last commit was read by no verifier. It asked "Shall I push round 4 now: yes, or not yet?"

> Yes push, nice job

*The lead's reading:* `main` moves to `r4`'s tip, a fast-forward, and is pushed, with the commit that records this word as the tip. Only `main` is pushed; `r4`, `r4-plan`, `r4-e1` and the parcel branches stay local. It is his word for round 4's push, not a standing word for later ones. Nothing about round 5 is asked or started.

**2026-11-25, after round 4's push.**

> Begin drafting round 5's plan, the faster host and 200mhz goal can wait till later. Focus on proving things for now rather than speed

*The lead's reading:* round 5 is drafted now, on a local branch, past a verifier, for his approval. A faster host and the 200 MHz goal are set aside for later rounds. The round proves things: claims that rest on an authority, the model for the fabric and `stats/` for sensitivity.

**2026-11-25, approving round 5's plan.** The lead had sent him the third draft, after two verifier passes, with its six questions and a recommendation for each, put as one question: "Approve round 5's plan with every recommendation?"

> Approve all

*The lead's reading:* round 5 starts, as [plans/R5-learning-in-fabric-and-real-noise.md](plans/R5-learning-in-fabric-and-real-noise.md) has it:
- learning in the fabric, in simulation, and stage E3 in software on real noise, in parallel;
- phase B's rule is phase A's;
- the truth isolation and learner gates restated as the plan says;
- real noise from SCEDC;
- parcels on Opus and verifiers on Sonnet.
It is not leave to push. Then, the same evening:

> We will begin work on it starting tomorrow morning. But prep now is fine

*The lead's reading:* no parcel is dispatched and nothing is run for round 5 tonight. Tonight the lead records the approval, cuts the round's branch, and writes the briefs and the worktrees. The parcels start on 2026-11-26, in the morning.

**2026-11-25, about 20:30, after parcel VIZ's figures were sent to him.**

> Push the visualizations to main, go ahead and begin the round now, its alright to work overnight as Im curious to the results of R5, we can hopefully be prepped to do some runs on the card by the time the nightly finished up at 8

*The lead's reading,* in the plan's "Logan's word": the round begins that night and works through it; VIZ's figure commits go to `main` alone and are pushed (`1096118`); one card day is added for 08:00, stage E1 on round 3's image (parcel E1C).

**2026-11-26, about 03:30,** after the lead had offered the learner's timing estimate on the box and named the learner's wiring into the kernel and a card day's host side as the work before learning in the fabric can be tested.

> Run it and go ahead with the parcel dispatch, maybe we can get it ran today before the nightly begins tonight. I'd like to get learning on fabric tested

*The lead's reading:* the estimate runs, and parcels KRNL-L and LRN-C are dispatched at once, pulling into that day what the plan left to a later round. The day's link starts on KRNL-L's READY commit while its verifier reads it; a defect in what the image holds would stop the image.

**2026-11-26, after the lead's report at about 12:13 that the day's link was congested.**

> In the event it does fail, can we prep to have a build ready to start which should hopefully resolve the congestion a bit by spreading to the other SLR?

*The lead's reading:* a fallback is made ready, not started: the learner placed in SLR1 by a hook before placement, tried in Vivado, gated and committed (`9bf71d7`).

**2026-11-26, about 12:39.** Asked "If the current link routes at a lowered clock, use that image for today's card session?":

> Yes, use it

*The lead's reading:* a lowered clock does not stop a card session; the clock is read from the image and stated in the record. The lead read this as standing for the next day's card session too.

**2026-11-26, about 14:25.** Asked "Stop the current link now and start the SLR1 fallback?", after the router had nearly stalled:

> Yes, switch now

*The lead's reading:* the link is stopped by its process group, the fallback started, and that afternoon's card session released unused.

**2026-11-26, the evening** (the round's ledger, 18:16). Asked "Prepare a second fallback that holds the rest of the kernel in SLR0?", after the fallback's placer had moved the whole kernel into SLR1:

> Yes, prepare it

*The lead's reading:* it is made ready and not started (`70e3956`); it is to be built only if the fallback failed, and it did not.

**2026-11-26, about 20:40.** Asked "When should I run the learner's card session?":

> Tomorrow morning

*The lead's reading:* booked for 2026-11-27, 08:00 to 10:30, with cft-fp256's word.

**2026-11-26, about 20:45.**

> Since the overnight window is mostly empty, go ahead and dispatch a parcel tasked with optimizing the build to better balance resources to resolve the issue with future builds. As this is a contained parcel you can handle the approval of it and begin a build once the parcel is verified as Ill be heading to bed. The image we have will be the one used (unless by some chance the new one finishes prior to the nightly run finishing)

*The lead's reading:* parcel POOLRAM moves the core's pool into UltraRAM; the lead rules its design; its link starts once its verifier reports. The new image ended at 01:18, before the nightly, so the learner's card day ran on it first.

**2026-11-27, about 05:28.** Asked whether parcels may read AMD's synthesis guide, UG901, whose site's terms limit its use:

> Regarding the UG901 question, the guide may be used for information and study, not directly included into the project verbatim.

*The lead's reading:* a parcel may fetch and read UG901, and cite it in its own words by section, labelled READ; no passage of it is copied into a committed file. The ruling names UG901; another document whose terms limit its use still goes to him first.

**2026-11-27, about 08:06.** Asked "Shall I write the card record and merge the round's branches into r5?", after learning in the fabric passed on the card:

> Yes, record and merge

*The lead's reading:* POOLRAM's line, which is the image's, is merged into `r5` (`cc996aa`), and the card day's record committed on the second size (`804c948`). The branches of links not used on the card stay unmerged.

**2026-11-27, about 08:30.**

> Go ahead and close round 5 and then push

*The lead's reading:* the round's close is written and goes past a closing verifier; then `main` moves to `r5`'s tip and is pushed. Only `main` is pushed. It is his word for round 5's push, not a standing word for later ones.

**2026-11-27, about 09:15,** after round 5's push:

> Lets draft a plan for round 6 based on improving routing more, ideally making building new bitstreams faster and less likely to cause issue on new additions, as well as trying to up the clock speed if we can

*The lead's reading:* a draft plan on the local branch `r6-plan`, [plans/R6-routing-build-and-clock.md](plans/R6-routing-build-and-clock.md), past a verifier before it goes to him with its questions. It takes up the clock from his word of 2026-11-25 and leaves the host's parse for later.

**2026-11-27, about 10:20,** after reading the third draft:

> Leave 100MHz as the goal clock for now, along with also including a plan to either optimize the python host side or move the work to the arc gpu present on the same machine as the U50 if it might be faster

*The lead's reading:* the round's clock target is 100 MHz, the clock round 5's learner image missed, and no link above it is made in this round. The plan gains a host track: the host's per-generation work, chiefly the parse of the records, measured first on the CPU's own routes; the box's Arc A750 is tried where the measurements leave it room to win. A fourth draft, past a narrow pass, goes back to him. The plan's other questions are still open.

**2026-11-27, about 11:36.** Asked "Approve round 6's plan with every recommendation?", of its fifth draft:

> Approve as recommended

*The lead's reading:* round 6 runs as [plans/R6-routing-build-and-clock.md](plans/R6-routing-build-and-clock.md) has it, each of its eight questions answered as recommended; the plan's last section lists them. Its branch `r6` is cut from `r6-plan`'s tip. It is not leave to push.

**2026-11-30, about 06:22.**

> Monday morning, what does the weekly plan look like for this week?

*The lead's reading:* a question, answered: the card day that afternoon, then the round's close; the push his to give.

**2026-11-30, about 06:26.** Asked "Start the card-day prep this morning?":

> Yes, start prep

*The lead's reading:* the morning's work before the card:
- the gate's second size on `r6`;
- E0's timed cases and the model's expectations made and hashed;
- the host tree and the cases put on the box;
- the day's scripts written.

**2026-11-30, about 07:22.**

> Roughly how long will the card runs need to permit more progress elsewhere?

*The lead's reading:* a question, answered: about an hour of the window, the runs themselves minutes. At about 07:25 cft-fp256's lead wrote that "at Logan's request, the U50 is yours this morning right after our weekend run ends". The card day was moved to 07:50, under B0495 and B0496, and the afternoon's bookings were cancelled once it passed.

**2026-11-30, about 07:59.** Asked "Start the round's close now?", after both card days passed:

> Start the round close, nice work

*The lead's reading:* the round's close is written (the card record, VALIDATION, the ROADMAP, the plan's close, CLAUDE.md) and goes past a closing verifier and its narrow passes. It is not leave to push: the lead asks before `main` moves.

**2026-11-30, about 08:38.** Asked "Push round 6 to main now?", after the closing verifier and its narrow pass were answered:

> Go ahead and push

*The lead's reading:* `main` moves to `r6`'s tip by a fast-forward, with this record of his word in the commit pushed, and only `main` is pushed. The parcels' branches, `lead/w6-incr` and round 5's lead branches stay local. It is his word for round 6's push, not a standing word for later ones.

**2026-11-30, about 08:55,** after round 6's push:

> Where do you think round 7 should push?

*The lead's reading:* a question, answered with a recommendation: stage E2 on the card, the learner adapting in the fabric while the pulse drifts, as the first real addition through round 6's build. Behind it, the clock toward his 200 MHz goal, then s24x3.

**2026-11-30, about 08:58.** Asked "Draft round 7's plan around stage E2 on the card?":

> Sounds good, draft it for E2

*The lead's reading:* a draft plan on the local branch `r7-plan`, cut from `main` at round 6's push, [plans/R7-drift-in-the-fabric.md](plans/R7-drift-in-the-fabric.md). It goes past a verifier on Sonnet before it goes to him with its questions. It is not an approval of the round.

**2026-11-30, about 09:26.** Asked "Approve round 7's plan with every recommendation?", of its third draft:

> Approved

*The lead's reading:* round 7 runs as [plans/R7-drift-in-the-fabric.md](plans/R7-drift-in-the-fabric.md) has it, each of its seven questions answered as recommended; the plan's last section lists them. Its branch `r7` is cut from `r7-plan`'s tip. It is not leave to push.

**2026-11-30, about 15:31,** after the lead's report that the round's first link had failed at 53.0 MHz on the reset's clear, with RTL-E's remedies ranked and R1 recommended (the round's ledger, 14:15 and 15:11). The question put to him is not in the ledger.

> Go with R1 and move the card day

*The lead's reading:*
- RTL-E builds R1, the sums' clear a clock late from registers, with R1b if the routed data asks for it. It was ruled with R1b, `rs_eq`'s rewrite and `keep_hierarchy` on the learner.
- The card day of Tuesday 2026-12-01 08:15 is not held, and its bookings are released.
- A new window is asked of cft-fp256's lead. Wednesday 2026-12-02, 08:15 to 10:15, was agreed and booked (B0552, B0553).

**2026-12-01, about 05:45,** to the day's schedule the lead had set out: RTL-E's part 6 through its gate and into `r7`; the box's cleanup and copy-back; the link of `9bd2915` on cft-fp256's word.

> Yes, start at 06:00

*The lead's reading:* that schedule runs from 06:00, under a desktop booking (B0563). It held a pause of the link at 17:55 and its resume, both after his 17:45, and both named to him for that; neither was needed.

**2026-12-01, about 14:42,** with the image of `9bd2915` closed at 100 MHz and the card day's prep done on the box (the round's ledger, 14:32 and 14:43).

> If the card is free now, we could run some of the quick trials on it to permit more work.

*The lead's reading:* the card, the box and the desktop were each free that afternoon, so the card day runs then, a day early. "Some of the quick trials" is read as the run sheet's four steps, C1 to C4: E2 short, E2 full, LRN-C's four, and E0's ten timed. Together they were about 12 minutes of card time. Booked 14:55 to 16:45: B0567 (u50, exclusive), B0568 (box, sensitive), B0569 (desktop, shared). cft-fp256's lead had no objection. One run at a time, each copied back and judged before the next; the first DIFFERENT, FAIL or unhealthy card stops the day. Wednesday's window stays booked until he says what it is for.

**2026-12-01, before 15:15** (the ledger's entry of 15:15 records it; its minute is not there), asked what work remains before a v1.0 release with the project's claim satisfied. The lead answered from D0 with seven items, and recommended v1.0 as the first six; his question's own words are not in the ledger.

> Wait for E3, as well as trying the 24-bit three-channel format and drift

*The lead's reading, which is his to correct:*
- v1.0 waits for E3 on the card, recorded noise replayed in the fabric;
- it also waits for a try of s24x3 on the card, and of the drift D0's stage E2 names beside the pulse's shape, the noise colour; *restated by the lead, 2026-12-08:* the s24x3 try was made in round 9, two links and no image, so it never reached the card; by round 9's plan, answer 4, approved with "Approve all", v1.0 does not wait for it ([rtl/krnl.md](rtl/krnl.md), K47 to K50);
- "trying" is read as a run made and recorded whatever it finds, not a pass required;
- 200 MHz and "any given input" stay outside v1.0.
Each of the three is likely to move the definition or the RTL, which makes the card records stale again; so they are made again last, under the final definition. Noise-colour drift needs D8's coloured-noise form, the whitened filter, which D0 section 6 holds as believed and uncommitted; its source is committed before any comparison is made against it.

**2026-12-01, about 15:16.** Asked "Release tomorrow's 08:15 card window (B0552/B0553)?", with its reason: E3, s24x3 and colour drift will move the definition, so the card records are made again last, and that afternoon's trials ran all of Wednesday's plan.

> Release it

*The lead's reading:* B0552 (u50, exclusive) and B0553 (box, sensitive), 2026-12-02 08:15 to 10:15, are released, at 15:16. cft-fp256's lead is told; no "card free" message is needed from them. Our folder on the box stays until the round's close.

**2026-12-01, before 15:21** (the ledger's entry of 15:21 records it; the minute of his word is not in the ledger). Asked "Start round 7's close now?":

> Start the close

*The lead's reading:* the round's close is written: the card record, VALIDATION, the ROADMAP, the plan's close, CLAUDE.md, and the README's standing. Then the gate's second size, the commit, and the round's closing verifier with its narrow passes. It is not leave to push: the lead asks before `main` moves.

**2026-12-01, after 16:23,** with the round closed on `r7` at `5dd033d`, its closing verifier and narrow pass answered. Asked "Push round 7 to main?":

> Push it

*The lead's reading:* `main` moves to `r7`'s tip by a fast-forward, `7d50e41` being its ancestor, and `main` alone is pushed. The parcels' branches and the lead's branches stay local.

**2026-12-01, before 16:32** (the round's ledger, 16:32). Asked "When should I draft round 8's plan, E3 on the card first?":

> Tomorrow at 06:00

*The lead's reading:* round 8's draft is begun on 2026-12-02 from 06:00, on a branch `r8-plan` cut from `main`, toward v1.0's scope: E3 on the card first. Drafting is reading and writing, so it fits cft-debris's terms for that morning (no CPU run of ours in B0523, 08:00 to 12:00).

**2026-12-01, before 20:01** (the round's ledger, 20:44; the lead booked the desktop for it at 20:01). With a pasted report that the first size failed on a fresh Linux clone of `main`:

> Some minor issues to fix tonight:

*The lead's reading:* the three faults are reproduced on Linux and fixed on a lead branch, the work's own word; committing and pushing each wait for his. What was found and fixed is VALIDATION.md's section of 2026-12-01 on the Linux clone.

**2026-12-02, before 03:09** (the round's ledger, 03:10). Asked "Commit the fixes on lead/linux-front-door?":

> Commit them

*The lead's reading:* committed on `lead/linux-front-door`, `15c5ba0`, the tree the runs had passed.

**2026-12-02, before 03:11** (the round's ledger, 03:11). Asked "Merge 15c5ba0 into main before round 8's plan starts at 06:00?":

> Merge it

*The lead's reading:* `main` fast-forwarded to `15c5ba0`; not pushed.

**2026-12-02, before 03:12** (the round's ledger, 03:12). Asked "Push main to GitHub?":

> Push it

*The lead's reading:* `main` alone is pushed, `8ee0978..15c5ba0`, a fast-forward. No verifier has read the fixes.

**2026-12-02, before 06:36,** on the morning the draft was set for:

> Its time to begin I believe

*The lead's reading:* the draft of round 8's plan begins now, as his word of 2026-12-01 set it.

**2026-12-02, after 06:53 and before 07:53,** with the plan's third draft sent to him. Asked "Approve round 8's plan with every recommendation?":

> Approve all

*The lead's reading:* round 8 runs as [plans/R8-recorded-noise-in-the-fabric.md](plans/R8-recorded-noise-in-the-fabric.md) has it, each of its seven questions answered as recommended; the plan's last section lists them. It is not leave to push.

**2026-12-02, after 13:47** (the round's ledger, 13:56). Asked "If the link runs past 17:55, may I pause it at 17:58 and resume it around 18:40?":

> Yes, pause and resume

*The lead's reading:* if the link `l-r8a` still runs at 17:55, the lead pauses v++'s session by its process ids from 17:58 (`kill -STOP`, each process checked in state T), and resumes it (`kill -CONT`) once cft-fp256's nightly summary on the box says its long run resumes, or its lead says so, about 18:40. Both after his 17:45, on his word. *Then:* the link had ended at 15:55:45, closed at 100 MHz; the check at 17:55:07 found nothing running, so no pause was made and none was owed (the round's ledger, 17:56).

**2026-12-03, before 18:39** (the round's ledger, 18:44: the lead read it at 18:39). Asked "Shall I start round 8's close?":

> Close round 8

*The lead's reading:* the round's close is written: the card record, VALIDATION, the ROADMAP, the plan's close, CLAUDE.md, and the README's standing, with the restatements the round owes in the tree. Then the gate's first size, booked shared before it starts (the close changes nothing under `rtl/`, `spec/` or `docker/`, and `r8`'s tip passed the second size), the commit, and the round's closing verifier with its narrow passes. It is not leave to push: the lead asks before `main` moves.

**2026-12-04, before 03:33,** with the round closed on `r8` at `b83e577`, its closing verifier and narrow pass answered. Asked "Push round 8 to main?":

> Push it

*The lead's reading:* `main` moves to `r8`'s tip by a fast-forward, `15c5ba0` being its ancestor, and `main` alone is pushed. The parcels' branches and the lead's branches stay local.

**2026-12-04, at about 03:37** (round 8's ledger, its last entry). Asked "When should I draft round 9's plan (the s24x3 and noise-colour drift tries)?":

> That will begin next week on Monday at 6, thats all for this project this week, what was finished since this Monday?

*The lead's reading:* round 9's draft plan begins on Monday 2026-12-07 at 06:00, on a branch cut from `main` (`45fc5b8`), toward v1.0's two tries. Until then nothing of this project runs.

**2026-12-07, before 04:03** (round 9's plan's ledger, 04:04):

> Its Monday morning, go ahead and start prepping for todays work beginning at 6, will we likely be able to release a v1 this week?

*The lead's reading:* before 06:00, reading and the plan's folder only. At 06:00 the draft begins on `r9-plan`, cut from `main`. The answer to his question: possible, not likely; the plan's evidence gives it. That first answer understated the learner's growth under s24x3, and the message that put the plan to him corrected it.

**2026-12-07, after 06:16 and before 06:48,** with the plan's third draft sent to him. Asked "Approve round 9's plan with every recommendation?":

> Approve all

*The lead's reading:* round 9 runs as [plans/R9-the-two-tries-and-the-records.md](plans/R9-the-two-tries-and-the-records.md) has it, each of its seven questions answered as recommended; the plan's last section lists them. Question 2's answer is leave to remove round 3 to 6's folders on the box, each only after the check it names. It is not leave to push, nor to tag or release.

**2026-12-07, between 14:32:31 and 14:41:50** (the round's ledger, 14:42; the time of his word was not read). Asked at 14:31 whether to raise the two bench limits that ran out on r9's second size, `host-first` from 80 to 160 s and `learn-chain-s24x3` from 300 to 600 s, and to run r9's gate again:

> Yes, raise them

*The lead's reading:* the two rows' limits in `rtl/tb/benches.toml` are raised and nothing else, committed on `r9` (`afcbbd5`), and r9's second size runs again, booked. It is not leave to change any other row. *Then:* the second size at `afcbbd5` passed, run `20261207-144216-afcbbd5`.

**2026-12-08, read by the lead at 08:20** (the round's ledger, 08:21). One path in it is shown as `<repos>`, CLAUDE.md's form, in place of the desktop's own; every other word is his:

> From today, 2026-12-08, the session named "Management | Coordinator" (the Overseer) is the go-between for anything about shared hardware or time: a TimeSheet conflict, a window another project holds, an overrun into someone else's booking, or sharing a machine with another project's run. Send those to it, not to the other project. Questions about another project's own work still go to that project directly. The TimeSheet stays the lock: book and release as you do now, and never wait on the Overseer for a free window. How it works is in `<repos>\Overseer\SESSIONS.md`. Read it, record this arrangement in your ledger or memory with today's date and my words, and send the Overseer a one-line hello so we know the channel works. If you have anything you'd like to notify them of as well feel free. Your booking and handoff plan at 8:50 still stands as planned

*The lead's reading:* from 2026-12-08, a scheduling message that cft-fp256's terms of 2026-12-07 call for (more than two gates of ours on the desktop before 16:30, anything on the card, box work that could reach 18:00) goes to the Overseer, not to cft-fp256; a question about another project's own work still goes to it directly. Bookings are made and released as before, and a free window is taken without waiting on the Overseer. The records' card day stands as booked, 09:30 to 12:30. The arrangement is in the lead's memory with his words, and the hello was sent.

**2026-12-08, between 10:25:17 and 11:06:38** (the round's ledger, 11:16: the last clock read before his word and the first after). Asked "Shall I put the five records into the tree and update the nine tests now?":

> Go ahead now

*The lead's reading:* the five card days' records go into the tree, each in a new folder under `docs/studies/r9-records/`, the first records kept; the nine tests are edited to read them; a study page; the gate, then the commit on `r9`, under the plan's record commits. It is not leave to push. *Then:* committed as `b43d5ea`, after the second size's plain PASS, run `20261208-112704-afcbbd5`.

**2026-12-08, after the records' commit, before 13:42:26** (the round's ledger, 13:48). His question:

> Is there any reason not to run it today now?

The lead answered: no hard reason; a tight afternoon; the short form first, then the full form if time allows.

**2026-12-08, before 13:45:21** (the round's ledger, 13:48):

> Yes, today

*The lead's reading:* the colour try's card day runs that afternoon on round 8's image, not on Thursday or Friday, the short form first, booked on the TimeSheet with a notice to the Overseer. *Then:* both forms ran, 14:00:21 to 14:03:40, every run IDENTICAL, both verdicts PASS.

**2026-12-08, after 14:05** (the round's ledger, 14:46). Asked "Write the colour try's study page and record test, gate them, and commit on r9?":

> Yes, record it

*The lead's reading:* the card day's record under `docs/studies/e2k-card/`, its study page `CARD-e2k.md` and its test, the first size, then the commit on `r9`. It is not leave to push. *Then:* committed as `d7f4f0e`, after the first size's PASS with 0 skipped, run `20261208-143306-b43d5ea`.

**2026-12-08, read at about 15:51** (the round's ledger, 15:53). Asked "Start round 9's close?", with the buttons "Start the close" and "Not today":

> Start the close today

*The lead's reading:* the round's close is written as round 8's was: VALIDATION, the ROADMAP, the plan's close, CLAUDE.md and the README's standing, with the restatements the round owes in the tree. Then the gate's first size, booked (the close changes nothing under `rtl/`, `spec/`, `docker/` or the RTL checks), and the close commit if it passes before 17:45; the closing verifier and its narrow pass from 06:00 the next day. It is not leave to push, tag or release: each of v1.0's steps is asked of him.

**2026-12-08, after the close's commit at 16:57:41, before 17:03:06** (the round's ledger, 17:05):

> Go ahead with the closing verifier tonight instead of tomorrow

*The lead's reading:* the closing verifier runs that evening, not from 06:00 the next day, past the owner's usual end of 17:45 by his own word; it is not leave to push, tag or release. *Then:* VCLOSE9 ran from 17:05 and was answered in `cdcfdfa`.

**2026-12-08, after 17:13:06, before 17:28:18** (the round's ledger, 17:29):

> Go ahead with the narrow pass tonight too, aiming to push more work through tonight

*The lead's reading:* the narrow pass runs that evening, and the round's close goes on as far as it can; "push more work through" is getting work done, not leave to push. The push, the tag, the release and `--require-all` are each asked. *Then:* VNARROW9 ran at 17:29 and found both of its plants.

**2026-12-08, after 17:29:13, before 17:31:12** (the round's ledger, 17:32). The lead asked: "Once the narrow pass (VNARROW9) is answered, should I run v1.0's first step tonight: the gate with --require-all on both sizes, about 40 minutes on the desktop, which is free until 21:00? The push, tag and release would still each be asked separately." He chose:

> Yes, tonight (Recommended)

*Then:* both sizes ran side by side from 17:33 and passed, each 0 skipped.

**2026-12-08, after 18:11:51, before 18:12:57** (the round's ledger, 18:11 and after). The lead asked: "Shall I restate the README's claim for v1.0 tonight, as the next step?"

> Yes, tonight

*The lead's reading:* the README gains v1.0's claim and its limits, as the plan's track G has it, gated and committed on `r9` that evening; not leave to push, tag or release.

**2026-12-08, after 18:37:07, before 18:39:14** (the round's ledger, 18:40). Asked "Push r9 to main and origin now, the third step of v1.0's release?", he answered:

> Have a verifier parcel go over the work and ensure v1 requirements are met prior to the push

*The lead's reading:* a verifier on Sonnet goes over v1.0's requirements, the README's claim and the push's hazards before the push, which is then asked again. *Then:* VV10, which missed its plants, and VV10B, the README's section line by line, which found its own; their points answered ([VALIDATION.md](VALIDATION.md)).

**2026-12-08, after 19:10:15, before 19:15:54** (the round's ledger, 19:17). Asked "Push r9 to main and origin now?":

> Push it

*The lead's reading:* `main` moves to `r9`'s tip by a fast-forward, and `main` alone is pushed, as at rounds 7 and 8. Not leave to tag or release.

**2026-12-08, after 19:18:07, before 19:18:40** (the round's ledger, 19:19). Asked "Tag 199a382 as v1.0 and push the tag?":

> Tag it

*The lead's reading:* an annotated tag `v1.0` on `199a382`, and the tag alone pushed; not leave to make the release.

**2026-12-08, after 19:19:07, before 19:35:01** (the round's ledger, 19:35). Asked "Publish the GitHub release "Undertone v1.0" from the tag with those notes?", the notes being the README's section "v1.0: what it claims" with its links made absolute at the tag:

> Publish it

**2026-12-08, after 19:35:31, before 19:36:11.** Asked "Record the tag and release in the docs, commit on r9, and push that commit?":

> Yes, record and push

*The lead's reading:* this commit, documents only, past the document stages; then `main` fast-forwarded to it and pushed, `main` alone. The tag stays on `199a382`.

**After 2026-12-08 19:37:52, before 2026-12-10 05:07:42** (round 10's plan's ledger, 05:15). After v1.0's release:

> Good work on the release. Where would you suggest we begin round 10 at? Likely the larger triple channel bitstream and what else?

The lead recommended:
- the s24x3 image, a plain full link first;
- a learner that whitens, in software;
- E3's training stretch learned in the fabric, on round 8's image.

He answered:

> Yes, draft it as a v1.1 goal, ideally with a full cycle from software to fabric as v1 had

*The lead's reading:* v1.1 is a goal, a list released at the close of the round that completes it. "Ideally with a full cycle" is a preference: the learner that whitens goes the way v1.0's learner went, from the model to the card, as far as it can. The draft began at once on `r10-plan`, cut from `main` at `bf251b0`.

**2026-12-10, after 05:27:13, before 05:29:20** (round 10's plan's ledger). Asked "Approve round 10's plan with every recommendation?", with the plan's third draft sent to him:

> Approved, along with longer training windows if needed

*The lead's reading:* each of the plan's eight questions is answered as recommended. E2W, and E1W if its claim needs it, may train on more windows than E1F's and E2K's layouts give, as many as the claim "reaches" needs, the number ruled with EW's design. It is not leave to push, tag or release. The plan's last section has the reading whole.

**2026-12-10, after 15:34:41, before 15:35:03** (round 10's ledger, 15:36). Asked "Run S24C's card day on the s24x3 image Friday at 08:00?":

> Yes, Friday 08:00

*The lead's reading:* S24C's day runs on Friday 2026-12-11 as `card/RUNSHEET-s24c.md` sets it out, on `img-s24a`, the image of `cb17547` under v1.0's definition, at 100 MHz. It is not leave to commit its record, which the run sheet asks separately. *Then* run on 2026-12-11, 08:01:13 to 08:02:50 by the box's clock: 12 runs, every one IDENTICAL.

**2026-12-11, before 09:13:31** (round 10's ledger, 09:13; the time of his word was not read). Asked "Commit S24C's card record on r10?":

> Yes commit it

*The lead's reading:* the record goes into the tree on a lead branch, its test holding the files by their hashes, as the 14 card records' tests are, with what needs v1.0's model skipped by name; then the first size, and `r10` fast-forwarded to it. Committed as `4f2a80f`; the first size PASS with 15 skips by name (run `20261211-091332-4f2a80f`). Not leave to push.

**2026-12-11** (round 10's ledger, 09:44; the time of his word was not read). Asked "Start the E1W, E2W and E3W full runs today?":

> Not today, that wraps up this weeks work I believe

*The lead's reading:* the week ends; the full runs wait for the next week, then the v1.1 cases and the card days on his word, then the close, then v1.1's push, tag and release, each on his word. At 09:44:36 nothing of ours ran: no booking, no gate and no container.

**2026-12-11, before 09:45:54** (round 10's ledger, 09:46). Asked "Push the r10 branch to GitHub as a backup?":

> Yes push the branch for a backup

*The lead's reading:* `r10` alone is pushed to `origin` as a new branch, a backup and not the round's close; `main`, the tag `v1.0` and the release are not touched, no upstream is set and no pull request is opened. Pushed at 09:45:54: `origin/r10` is `4f2a80f`.

**2026-12-14** (round 10's ledger, 12:37; the time of his word was not read):

> Ready to start work for this week? Sorry didn't get your session started till a bit late

*The lead's reading:* the week begins. The full runs are the lead's by the plan (wave 3) and need no card and no further word; they started at 12:36:44. The card days still wait on his word.

**2026-12-14, after the full runs' end at 12:57:23, before 13:57** (round 10's ledger, 13:57). Asked two questions at 12:58, whether to record the three software results and whether to run v1.1's card day:

> Yes record them, if the card is free today or tomorrow you can run the card day

*The lead's reading:* the three software records are written and committed, and v1.1's card day runs today or tomorrow if the card is free. It is not leave to push, tag or release. The records were committed as `1ae3248` and `r10` fast-forwarded to it; the card day was booked for Tuesday 2026-12-15, 08:00 to 13:00.

**2026-12-15, at 07:17** (round 10's ledger, 07:19). His question:

> Anything you need to prep today before the run?

*The lead's reading:* a question, not a word to start. Nothing was started, and nothing reached the box: cft-fp256's S001 and S003 held to 07:45, and its close-out read the box from 07:45 to 07:50.

**2026-12-15, after 14:00** (round 10's ledger, 15:35). Asked whether to put the card records into the tree on r10 and run the gate, with the commit still waiting for his word:

> Yes, record them

*The lead's reading:* the card day's records go into the tree on `r10`, uncommitted, each stale card record test made to read its new record and the new forms' tests written, and the first size run with `--require-all`. Not leave to commit. The gate passed at 15:34:33, 3,926 tests, 0 skipped (run `20261215-151248-1ae3248`).

**2026-12-15, before 16:53:27** (round 10's ledger, 16:54). Asked "Shall I commit the card records on r10?":

> Yes, commit it

*The lead's reading:* the 24 entries the gate ran on, committed on `r10` as they stood. Committed as `14542ce` at 16:53:55. Not leave to push.

**2026-12-15, before 19:10:58** (round 10's ledger, 19:13). Asked "Shall I start round 10's close?", with the buttons "Start the close" and "Not today":

> Go ahead with the close tonight, nice work today

*The lead's reading:* the close runs tonight on round 9's pattern: the closing documents, the first size, the close's commit, the closing verifier VCLOSE10 with four plants and its narrow pass VNARROW10 with two, each answered, and the round's close recorded. It is not leave to push, tag or release, nor to run `--require-all` on the second size: each of v1.1's release steps is asked of him. Nothing runs on the box tonight.

**2026-12-16, before 09:29** (round 10's ledger, 09:35). Asked "Start v1.1's release with --require-all on both sizes?", with the buttons "Yes, start it" and "Not tonight":

> Yes, go ahead with the release

*The lead's reading:* it starts the release and covers its work in the tree, on v1.0's pattern: `--require-all` on both sizes, the README's "v1.1: what it claims", a verifier pass on that section with plants, its answers, and the first size on the final tree. It is not taken as the push, the tag or the GitHub release. Each of those publishes, and each is put to him once the tree is ready, with the notes shown.

**2026-12-16, before 10:49:58** (round 10's ledger, 10:50). Asked whether to fast-forward `main` to `f6265a8` and push `main` and `r10`, put the annotated tag `v1.1` on that commit, publish the GitHub release "Undertone v1.1" with the notes he was sent, then commit and push the record, with the buttons "Yes, all four" and "Not yet":

> Yes go ahead with all four

*The lead's reading:* the four steps as asked, in that order, and nothing more. No other branch is pushed, and the tag does not move with the record.

**2026-12-16, before 15:59** (VIZ2's ledger, 16:01), after v1.1's release:

> Lets do a small visuals parcel, aiming to make the readme a bit more approachable, aim for 3-6 visual assets for the project using the data we have

*The lead's reading:* one parcel, VIZ2, on Opus, design first, with verifiers on Sonnet: new figures made by `viz/` from committed records, one diagram drawn by hand, and one new section of the README that shows 3 to 6 images. It commits on its own branch; merging into `main` and pushing are asked of him.

**2026-12-16, before 18:04** (VIZ2's ledger, 18:04). Asked "Merge VIZ2 into main and push it?", with the buttons "Merge and push" and "Merge, hold push", the plan put beside it: fast-forward `main`, a record in VALIDATION.md, the first size again, and `main` alone pushed, "tomorrow from 06:00 unless you want it tonight":

> Merge and push

*The lead's reading:* that plan, from 06:00 on 2026-12-17, since his word named no time; the fast-forward, which runs nothing, made at once. Then, before 18:36:

> Go ahead and take care of it tonight

*The lead's reading:* the same plan, that evening. `main` alone is pushed; `r10` and the tags `v1.0` and `v1.1` do not move.

## Standing rules

**Carried over by Logan's word of 2026-11-21** (question 5 of D0). These are rules he set for cft-fp256, read that day from that project's lead notes, which are not in its repository.

- Delete only what you created in this run.
- Stop only processes you started yourself, by process id, never by a name pattern. Other sessions run on this desktop.
- Agents never touch `amd-arc-box` or the card. The lead runs that work.
- Agents test what they can quickly, hand long runs back to the lead, and ask before any run longer than ten minutes.
- No personal path in a committed line. Here this is a gate: the `paths` stage of `verify/run.sh`.
- This file and CLAUDE.md are the lead's.
- No real keys. No git or system configuration changes by agents.
- **Downloads are permitted, by Logan's word of 2026-11-23** (above), where cft-fp256's rule asked approval for each file. The lead's practice under it: each fetched file is logged with its source, its size and its hash; no fetched file is committed; a service's terms are read before its first request; and a service whose terms limit who may use its data waits for Logan.
- Every brief carries a scope ceiling, a time box by the clock, and "no helper agents".
- Long jobs run through the tool that reports their end, never as a detached background process.
- Each agent gets a scratch folder of its own and writes nothing outside it and its deliverables. Line endings are LF.
- Never type a commit id from memory.
- Only a regression or a wrong answer sends work back. Everything else merges as a recorded known limit, and a sentence that claims more than is true is restated at the merge.
- Runs of ten minutes or more on shared hardware are booked through the TimeSheet, with the mode stated.

## How a round is held

- A round's folder is `Data/runs/<date>-<name>/`, with `plan.md`, `briefs/`, `ledger/` and `reports/`. `Data/` is ignored by git and kept on disk, as in cft-fp256.
- The ledger is one file per author, append only, with each heading's time taken from `date`. An agent's final message is its report, and the lead files it under `reports/`.
- The lead's own work goes past a verifier like a parcel's. A verifier reports and fixes nothing, and "found nothing" is an acceptable answer.
- Durable findings are folded into [VALIDATION.md](VALIDATION.md) when the round closes.

## Rounds

| round | what | state |
|---|---|---|
| `2026-12-10-r10-plan` | the draft plan for round 10, [plans/R10-v1.1-the-learner-that-whitens.md](plans/R10-v1.1-the-learner-that-whitens.md): v1.1, the learner that whitens from the model to the card, and s24x3 on the card | drafted 2026-12-10 on the local branch `r10-plan`, cut from `main` at `bf251b0`, on Logan's word "Yes, draft it as a v1.1 goal, ideally with a full cycle from software to fabric as v1 had"; a first draft past a verifier on Sonnet, VR10P, 4 of 4 planted faults found; a second past a narrow pass, VR10N, 2 of 2; the third approved by Logan on 2026-12-10, "Approved, along with longer training windows if needed". The record is in the plan's folder, `Data/runs/2026-12-10-r10-plan/` |
| `2026-12-10-r10` | round 10: v1.1's first round | approved 2026-12-10; its branch `r10`, cut from `r10-plan`'s tip. *Restated by the lead at its close, 2026-12-15:* four parcels merged (LRN-W, RTL-W, EW, E3W in two parts), each built on Opus and past verifiers on Sonnet; 21 of 21 planted faults found with the plan's passes; the closing verifiers' counts are added with their answers. One change to the definition, the lead's, `2f704b5f...`, and the stale software records made again under it. The full runs in software: E1W PASS, E2W PASS, E3W held at every station. Three images at 100 MHz: `img-s24a` (s24x3, v1.0's definition), `img-v11a` (s16x1) and `img-v11b` (s24x3, paused and resumed). Two card days: S24C's on `img-s24a`, 2026-12-11, 12 runs IDENTICAL, the first s24x3 card day; and v1.1's, 2026-12-15, D1 to D11, every older card record made again and the first card records of E1W, E2W and E3W, every run IDENTICAL and every judge PASS. `r10` pushed alone as a backup on 2026-12-11, at `4f2a80f`, on his word "Yes push the branch for a backup". Closed on Logan's word of 2026-12-15, "Go ahead with the close tonight, nice work today"; the close's first size, `--require-all`, run `20261215-193501-14542ce`, PASS, 3,926 tests, 0 skipped; its closing verifier VCLOSE10 found 2 of its 4 and its narrow pass VNARROW10 2 of 2, so 25 of 27 for the round. v1.1's release, each step on his word, not run. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-12-07-r9-plan` | the draft plan for round 9, [plans/R9-the-two-tries-and-the-records.md](plans/R9-the-two-tries-and-the-records.md): v1.0's two tries, s24x3 and noise-colour drift, and the card records made again | drafted 2026-12-07 on the local branch `r9-plan`, cut from `main` at `45fc5b8`, on Logan's word "That will begin next week on Monday at 6"; a first draft past a verifier on Sonnet (VR9P), which found its 4 of 4 planted faults and seven points of the lead's; a second answering them, past a narrow pass (VR9N), which found 1 of its 2 and three points; a third answering those, put to him with seven questions on 2026-12-07, and approved with every recommendation that morning |
| `2026-12-07-r9` | round 9: v1.0's two tries and the card records made again | approved 2026-12-07; its branch `r9`, cut from `r9-plan`'s tip. *Restated by the lead at its close, 2026-12-08:* four parcels merged (S24B, S24C, STW, E2K), each built on Opus and past verifiers; 21 of 26 planted faults found with the plan's passes, 22 of 30 as a measure with the closing verifier, 24 of 32 with the narrow pass. No change to the definition. The s24x3 try: out of context under both profiles, a placement judged PASS, a route from it and one more link, each with no image; recorded by the plan's answer 4, and v1.0 does not wait for it. The colour try: in software, T1 to T4 HELD; on the card, both forms the model's. One card morning, 2026-12-08: the five stale card days made again on round 8's image, every record the model's, and the gate's plain PASS with nothing skipped. Closed on Logan's word of 2026-12-08, "Start the close today"; the close's first size, run `20261208-164018-d7f4f0e`, PASS with 0 skipped; its closing verifier and narrow pass answered that evening; not pushed. *Then* v1.0's first two steps, `--require-all` on both sizes and the README's claim, two verifiers before the push, and the push on his word of 2026-12-08, "Push it"; *then* the tag `v1.0` and the GitHub release, on "Tag it" and "Publish it". The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-12-02-r8-plan` | the draft plan for round 8, [plans/R8-recorded-noise-in-the-fabric.md](plans/R8-recorded-noise-in-the-fabric.md): stage E3 on the card, through a replay of recorded noise in the fabric | drafted 2026-12-02 on the local branch `r8-plan`, cut from `main` at `15c5ba0`, on Logan's word "Tomorrow at 06:00"; a first draft past a verifier on Sonnet (VR8P), which found its 4 of 4 planted faults and ten points of the lead's; a second answering them, past a narrow pass (VR8N), which found its 2 of 2 and two points; a third answering those, put to him with seven questions on 2026-12-02, and approved with every recommendation that morning |
| `2026-12-02-r8` | round 8: recorded noise in the fabric, stage E3 on the card | approved 2026-12-02; its branch `r8`, cut from `r8-plan`'s tip. *Restated by the lead at its close, 2026-12-03:* four parcels merged (PROV, RTL-R with its Q10, E1F, E3C), each built on Opus and past verifiers on Sonnet; 22 of 26 planted faults found with the plan's passes. One definition change, the lead's, and the stale software records made again under it. One full link, which closed at 100 MHz with the replay. One card day, 2026-12-03: E3's short and full forms, every record the model's and E3's judge byte for byte, and E1F's short and full forms, the learner's set the model's. Closed on Logan's word of 2026-12-03; pushed on his word of 2026-12-04. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-30-r7` | round 7: drift in the fabric, stage E2 on the card | approved 2026-11-30 at about 09:26; its branch `r7`, cut from `r7-plan`'s tip. *Restated by the lead at its close, 2026-12-01:* four parcels merged (LRN-D, E2F, RTL-E in six parts, E2C), each built on Opus and past verifiers on Sonnet; 28 of 30 planted faults found with the plan's passes. One definition change, the lead's, and the stale software records made again under it. The first link failed at 53.0 MHz; R1 closed the learner's kernel at 100 MHz. One card day, a day early, 2026-12-01: E2 short and full, LRN-C's four and E0's ten timed, every record the model's. Closed on Logan's word of 2026-12-01, and pushed on his word that day. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-30-r7-plan` | the draft plan for round 7, [plans/R7-drift-in-the-fabric.md](plans/R7-drift-in-the-fabric.md): stage E2 on the card, with a learner that forgets | drafted 2026-11-30 on the local branch `r7-plan`, cut from `main` at `7d50e41`, on Logan's word "Sounds good, draft it for E2"; a first draft past a verifier on Sonnet (VR7P), which found its 4 of 4 planted faults and fifteen points of the lead's; a second answering them, past a narrow pass (VR7N), which found its 2 of 2 and four points; a third answering those, put to him with seven questions on 2026-11-30, and approved with every recommendation at about 09:26 |
| `2026-11-27-r6` | round 6: routing, the build, and the host, at 100 MHz | approved 2026-11-27 at about 11:36; its branch `r6`, cut from `r6-plan`'s tip. *Restated by the lead at its close, 2026-11-30:* three parcels merged (RTL-T, BLD, HOSTP), each built on Opus and past verifiers on Sonnet, BLD and HOSTP each once more with what the box found (BLD-2, HOSTP-2); 24 of 26 planted faults found with the plan's passes (30 of 32 with the closing verifier and its narrow pass). The learner's kernel closed at 100 MHz under the split floorplan. One card morning, F1 and F2, every record the model's; the host at 8,414 generations an hour kept open. W6's incremental link measured. Closed and pushed on Logan's words of 2026-11-30: `main` is `r6`'s tip. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-27-r6-plan` | the draft plan for round 6, [plans/R6-routing-build-and-clock.md](plans/R6-routing-build-and-clock.md): routing, the build, and the host, at 100 MHz | drafted 2026-11-27 on the local branch `r6-plan`, cut from `main` at `264fa7a`; three drafts, past two verifier passes on Sonnet (VR6P, and the narrow VR6N), which found six of seven planted faults; put to Logan on 2026-11-27; a fourth draft on his word of about 10:20, past a narrow pass (VR6H), and a fifth answering it: eight of nine planted faults found over three passes; approved with every recommendation at about 11:36 |
| `2026-11-25-r5` | round 5: learning in the fabric, in simulation, and stage E3 in software on real noise | approved 2026-11-25; its branch `r5`, cut from `r5-plan`'s tip, and its briefs made that evening; its parcels start on 2026-11-26; not pushed. *Restated by the lead at its close, 2026-11-27:* begun that evening on Logan's word, and taken onto the card by his later words. Eight parcels merged (VIZ, LRN-B, E3S, RTL-L, KRNL-L, LRN-C, E1C, POOLRAM), each built on Opus and past verifiers on Sonnet, with the lead's floorplan in POOLRAM's line, 40 of 45 planted faults found with the plan's passes (45 of 50 with the closing verifier and its narrow pass). Two card days: stage E1 on the card, and learning in the fabric on the card, each PASS. Four links. Pushed on Logan's word of 2026-11-27: `main` is `r5`'s tip. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-25-r5-plan` | the draft plan for round 5, [plans/R5-learning-in-fabric-and-real-noise.md](plans/R5-learning-in-fabric-and-real-noise.md), and two verifier passes over its drafts | drafted 2026-11-25 on the local branch `r5-plan`, cut from `main` at round 4's push, on Logan's word "Begin drafting round 5's plan ..."; three drafts, two passes on Sonnet, 7 of 7 planted faults found; approved by Logan on 2026-11-25 with every recommendation |
| `2026-11-25-r4` | round 4: stage E0 on the card, and stage E2 in software | running from 2026-11-25 on the local branch `r4`, cut from `r4-plan`'s tip; not pushed. *Restated by the lead at its close, 2026-11-25:* two parcels merged (E0C, E2L), each built on Opus and past verifiers on Sonnet, four passes, 9 of 11 planted faults found; the lead's `e1` in the definition, the card day and three runs in software; its closing verifier next. *Restated after its narrow pass:* the closing verifier and a narrow pass reported and were answered, 15 of 17 planted faults found in the round; not pushed. *Then* a second narrow pass: 17 of 19. Pushed on Logan's word of 2026-11-25; `main` is `r4`'s tip, and its commits went out with it. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-25-r4-plan` | the draft plan for round 4, [plans/R4-card-e0-and-drift.md](plans/R4-card-e0-and-drift.md), and four verifier passes over its drafts | drafted 2026-11-25 on the local branch `r4-plan`, cut from `main` at round 3's push, on Logan's word "Then begin the round 4 draft"; five drafts, four passes on Opus, 11 of 11 planted faults found; approved by Logan on 2026-11-25 with two changes; its commits are in `r4`'s history; not pushed |
| `2026-11-24-r3` | round 3: first light on the card, and the faint launches | run on 2026-11-24 and 25 on the local branch `r3`, cut from `r3-plan`'s tip: four parcels merged (LCH-4, FLAG, KRNL, HOST), each past verifiers on Opus, and the lead's wave 0, past two passes of its own. HOST's last change, its syncs from byte 0, merged with no verifier. The lead's BUILD, the card day and stage E1 made again are read by the round's closing verifier only. It found every planted fault, no regression, and four wrong statements of the lead's and one that said more than its evidence, each corrected. A narrow pass on those found three more, corrected; a second found none but its planted faults, and its three loose ends are answered in the last commit, which no verifier has read. **Pushed on Logan's word of 2026-11-25: `main` is `r3`'s tip.** The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-24-r3-plan` | the draft plan for round 3, [plans/R3-first-light.md](plans/R3-first-light.md), and four verifier passes over its drafts | drafted 2026-11-24 on the local branch `r3-plan`, on Logan's word "Yes, draft it"; approved by Logan on 2026-11-24 with every recommendation; its commits are in `r3`'s history and went out with round 3's push |
| `2026-11-23-r2` | round 2: the fabric in simulation, the learner, the head, the launch experiment | run on 2026-11-23, on the local branch `r2`: six parcels merged (HEAD, LCH-3, LRN-A, RTL-A, RTL-B, SEAM-2) and the lead's foundation, each past verifiers on sealed clones with planted faults, **but for the detector core's last commit, a mutant of the seam's that the lead re-pointed, and the lead's closing documents, which only the round's closing verifier read**: it found wrong statements in the documents, corrected since, and two more faults the core's bench lets through, left as a stated limit; a narrow pass on those corrections found five more slips in them, corrected in the commit that closes the round in the ledger, which no verifier has read, nor the one after it, which records his word to push; stage E1's full run in software and the head's synthesis, both the lead's. **Pushed on Logan's word of 2026-11-23: `main` is `r2`'s tip.** The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-23-r2-plan` | the draft plan for round 2, and a verifier's three passes over its three drafts | drafted 2026-11-23 on the local branch `r2-plan`; approved by Logan on 2026-11-23 with one change; its commits are in `r2`'s history and went out with round 2's push. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-21-r1-model` | round 1: the reference model, the statistics, and the launch-data study | run on 2026-11-23, on `r1`: five merges of four parcels (LCH twice, MOD-A, MOD-B, STAT), each past a verifier of its own before it merged, and the lead's two pieces, the foundation and the seam, each past a verifier too; pushed on Logan's word of 2026-11-23. The record is in [VALIDATION.md](VALIDATION.md) |
| `2026-11-21-d0-design` | the rough design D0, a verifier pass over it and one re-check | approved by Logan on 2026-11-21; the record is in [VALIDATION.md](VALIDATION.md) |
