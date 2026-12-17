# Undertone

A research project: a small machine-learning model in FPGA fabric whose weights stay adaptable while it runs, on one AMD Alveo U50, tested on whether it can learn to find faint signals it previously missed.

The name is the thing it listens for: a faint signal under the noise. The project began as AOTPU, "Adaptable OpenTPU"; the survey found OpenTPU long unmaintained, and the owner renamed it on 2026-11-21. The first round's records keep the old name.

## At a glance

![How a run goes through the card](docs/diagrams/chain.svg)

How a run goes through the card. The host writes the registers and the weights over PCIe. On the card, the noise source, or a recording replayed from the card's memory, feeds the injector, which adds known pulses and tells only the learner where they are. The detector core scores every frame and writes each score word to the card's memory, and the host reads them back. After the run, a judge compares the score words, word for word, with the reference model's run of the same case. The diagram shows structure, not a result; each label rests on a design page named in [its README](docs/diagrams/README.md).

![The definition's pulses](docs/figures/pulses.svg)

What it listens for: the shapes the injector adds, faint, to the noise, and that the detector is to find. There are two, `e0` and `e1`, each 64 integers of the definition. Authority: the definition.

![Stage E2W: when the noise changes colour](docs/figures/e2w-whitening.svg)

When the noise changes colour, in software (stage E2W): the learner that whitens, at its set named before the run, finds 38% of the held-out injections, where the frozen model finds 15% and v1.0's learner that resets 16%. It reaches the filter whitened for that colour. Authority: the statistics, `stats/`.

![Stage E3W: real seismic noise at four stations](docs/figures/e3w-stations.svg)

On real seismic noise at four stations, in software (stage E3W), the learner that whitens is ahead of the matched filter at CDM. It is short at HDH, as predicted before the run, and at SRN, where it was predicted to reach it. At MPP none of the three detectors sees the pulse, and all three sit near the dashed line, the false-alarm rate: the reading there, REACHES, is one of three blind detectors, not a success. Authority: the statistics.

![The card under v1.1: every run compared with the model's](docs/figures/card-v11.svg)

On the card, under v1.1's definition, every run of every card day was compared word for word with the model's run of the same case, and none differed. That is bit identity, and it adds nothing to the results about sensitivity above. Authority: the model.

## v1.1: what it claims

v1.1 is the tag `v1.1`, on `f6265a8`: the tree at the end of round 10, under the definition whose hash begins `2f704b5f`. It adds a learner that whitens, from the reference model to the card, and the 24-bit three-channel format on the card. It claims what v1.0 claims (the section below), made again under v1.1's definition, and the additions here, each on its own authority ([D0](docs/studies/D0-rough-design.md), section 2), and nothing else.

**1. The fabric computes what the reference model computes, word for word.** The authority is the model.
- **In simulation:** each block's RTL, the blocks wired together, and the kernel are held against the model in the project's simulation image, now with the learner that whitens under both sample formats ([rtlw.md](docs/rtl/rtlw.md)). At v1.1's gate that is 354,422 records identical to the model's, and 342 runs of mutants of the RTL, each failing as named.
- **On one card,** the one AMD Alveo U50, at its image's own clock, in two sample formats:
  - **16 bits on one channel,** on `img-v11a`: every card day v1.0 recorded, made again under v1.1's definition; and the learner that whitens, in white noise from the noise source (E1W), and in two streams replayed from the card's memory: coloured noise (E2W) and real seismic noise at four stations (E3W). Every score word was the model's, and in each form with a learner the set it made in the fabric, worked out from the card's own score words, was the model's ([CARD-v11.md](docs/studies/CARD-v11.md)).
  - **24 bits on three channels, s24x3,** on `img-v11b`: the cases round 9 wrote for the format, the detector, the replay, and the learner on the noise source's frames, 12 runs, every record the model's ([CARD-v11.md](docs/studies/CARD-v11.md), D8). They ran first on 2026-12-11 under v1.0's definition, on `img-s24a`, every record the model's too ([CARD-s24c.md](docs/studies/CARD-s24c.md)).
- **Under v1.1's definition:** every card record the gate judges under the tree's definition was made under it on 2026-12-15, on `img-v11a` and `img-v11b`, each a build of `d12f8e5` at 100 MHz. The records first made under earlier definitions are kept beside them, and the gate holds those only by their files' hashes, as records of their own definitions.

**2. Results about sensitivity, in software.** The authority is the statistics, `stats/`, which never imports the model. v1.0's results (the section below) stand. At order 0 the learner that whitens is v1.0's learner word for word. The software records were made again under v1.1's definition, and each part equalled the earlier one in every key but the definition's hash, each judge's output byte for byte ([VALIDATION.md](docs/VALIDATION.md), round 10). The learner that whitens adds three results:
- **In white noise,** stage E1W, its set at order 2, named before the run, finds 50,241 of 100,000 held-out injections, inside the tolerance of E0's efficiency ([E1W-software.md](docs/studies/E1W-software.md)).
- **When the noise changes colour,** stage E2W on the colour try's stream, its set, named before the run, finds 18,767 of 50,000 held-out injections, 38%, where the frozen model finds 15% and v1.0's learner that resets 16%: a gain of +0.22 over the frozen model, and it reaches the filter whitened for that colour ([E2W-software.md](docs/studies/E2W-software.md)). Where v1.0's learner relearns the pulse, this one whitens.
- **On real seismic noise at four stations,** stage E3W, against the matched filter: ahead at CDM; short at HDH, as predicted before the run, and at SRN, where it was predicted to reach it; at MPP its reading, REACHES, is one of three blind detectors, since none of them sees the pulse there ([E3W-software.md](docs/studies/E3W-software.md)).

**What the card adds to these: nothing.** Where a stage ran on the card, its records are the model's word for word, so the card gives software's counts again. That is bit identity, not a second measurement. Bit identity with the model is not evidence about sensitivity, and a sensitivity result in software is not evidence about the fabric.

**The gate at v1.1:** both sizes with `--require-all` on round 10's closed tree, `95efdd0`. The second size, on 2026-12-16, passed every stage with nothing skipped, the bare `== VERDICT: PASS` (run `20261216-093706-95efdd0`). The first size alone passed on the same tree before its commit, on 2026-12-15 (run `20261215-201704-803ad52`). This section was written after them, in documents only, and the first size with `--require-all` passed on the tree that adds it ([VALIDATION.md](docs/VALIDATION.md), v1.1's first two steps).

**What v1.1 does not claim:**
- **the learner that whitens under s24x3 on the card,** or any learner on replayed frames under s24x3: v1.1's own forms, E1W, E2W and E3W, ran in the 16-bit format only;
- **sensitivity under s24x3:** no sensitivity figure is read from an s24x3 run;
- **a noise law of order above 2, or between channels:** the fabric's learner whitens by a law of order 0 to 2, set by the host, on each channel alone; orders 3 to 8 were measured in software for the record only ([E3W-software.md](docs/studies/E3W-software.md), limit 5);
- **the learner that whitens reaching the matched filter on real noise in general:** at two of E3W's four stations it fell short;
- **a clock above 100 MHz:** by the owner's word of 2026-11-27, "Leave 100MHz as the goal clock for now" ([the roadmap](docs/ROADMAP.md));
- **any card but the one U50, or live data:** every input reaches the fabric as noise made on the card or a recording replayed from its memory;
- **sensitivity outside each stage's own terms:**
  - E1W's and E2W's figures each rest on one training draw under one seed ([E1W-software.md](docs/studies/E1W-software.md), limit 2), and E1W's is for white noise only;
  - E2W's is for one colour of order 2, the learner's own order, one pulse, one noise level and the 16-bit format, with the drift's direction and frame known in advance, judged on one held-out stretch, and no real data ([E2W-software.md](docs/studies/E2W-software.md), limits 2 to 5);
  - E3W's rest on E3's five days at four stations, one amplitude a station set on three hours of one Sunday afternoon, and one learner run a station ([E3W-software.md](docs/studies/E3W-software.md), limits 1 to 7);
- **a clock read on the card:** each image's clock is read from the image and its manifest, and believed, not measured on the card ([CARD-s24c.md](docs/studies/CARD-s24c.md), CS2);
- **the card's records in the tree:** the tree holds them by their hashes, beside what the judges wrote and printed; the records themselves are not committed ([CARD-v11.md](docs/studies/CARD-v11.md), limit 2);
- **the gate on another machine at v1.1:** v1.1's gate ran on the lead's Windows desktop. The first size passed in an Ubuntu 24.04 container on 2026-12-01, on an earlier tree, and nothing has run on macOS ("Where it has run", below).

## v1.0: what it claims

v1.0 is the tag `v1.0`, on `199a382`: the tree at the end of round 9, under the definition whose hash begins `7f0620d6`. It claims two things, each on its own authority ([D0](docs/studies/D0-rough-design.md), section 2), and nothing else.

**1. The fabric computes what the reference model computes, word for word.** The authority is the model.
- **In simulation:** each block's RTL, the blocks wired together, and the kernel are held against the model in the project's simulation image. At v1.0's gate that is 188,374 records identical to the model's, and 293 runs of mutants of the RTL, each failing as named.
- **On one card:** one AMD Alveo U50, in one sample format, 16 bits on one channel, at its image's own clock. On each card day the project has recorded, every score word was the model's. The days covered:
  - the detector under weights the host loads: stages E0 and E1, and stage E3's held-out stretch of real seismic noise at four stations;
  - the learner making its set in the fabric from the blank set: its own cases, stage E1 with the fabric's learner, and stage E2 with a learner that resets at an index the host names;
  - noise recorded, or coloured, replayed from the card's memory in place of the noise source: stage E3 and the colour try.
- **Under v1.0's definition:** every card record the gate judges under the tree's definition was made under it, on round 8's image `l-r8a`, at 100 MHz. The five card days first recorded under earlier definitions were run again on 2026-12-08. Their first records are kept beside them, and the gate holds those only by their files' hashes, as records of their own definitions ([CARD-r9-records.md](docs/studies/CARD-r9-records.md)).

**2. Results about sensitivity, in software.** The authority is the statistics, `stats/`: a textbook formula and its own floating-point code, which never imports the model.
- As a matched filter, the model reproduces the textbook curve at five amplitudes (round 1).
- A learner that starts blank reaches the matched filter's efficiency at stage E1 (round 2, [E1-software.md](docs/studies/E1-software.md)). The fabric's learner, in software, finds 50,010 of 100,000 held-out injections, inside the tolerance of that efficiency (round 8, [E1F-software.md](docs/studies/E1F-software.md)).
- **When the pulse changes,** stage E2, a learner that resets at a named index finds 47% of 100,000 held-out injections of the new pulse, where the frozen model finds 12%: a gain of +0.35 of the injections over the frozen model (round 7, [E2F-software.md](docs/studies/E2F-software.md)).
- **On real seismic noise at four stations,** stage E3, the learner reached the matched filter at one station where both could see the pulse, fell far short at one, and the run cannot say at two. Whether the learner reaches E0's efficiency on real noise: "not in general" (round 5, [E3-software.md](docs/studies/E3-software.md)).
- **When the noise changes colour,** the colour try, the learner that resets finds 15% of 50,000 held-out injections, no better than the frozen model, and the filter whitened for the new colour finds 38%. The learner relearns the pulse; it does not whiten (round 9, [E2K-software.md](docs/studies/E2K-software.md)).

**What the card adds to these: nothing.** Where a stage ran on the card, its records are the model's word for word, so the card gives software's counts again. That is bit identity, not a second measurement. Bit identity with the model is not evidence about sensitivity, and a sensitivity result in software is not evidence about the fabric.

**The gate at v1.0:** both sizes with `--require-all` on round 9's closed tree, `8236baa`, on 2026-12-08. Every stage passed with nothing skipped, the bare `== VERDICT: PASS` (run `20261208-173306-8236baa`), and the first size alone passed too (run `20261208-173307-8236baa`). This section was written after them, in documents only, and the first size with `--require-all` passed on the tree that adds it ([VALIDATION.md](docs/VALIDATION.md), v1.0's first two steps).

**What v1.0 does not claim:**
- **s24x3 on the card,** the 24-bit three-channel format: every image takes 16-bit samples on one channel, and round 9's two s24x3 links gave no image;
- **stage E3 with a set the fabric learned:** the card ran E3's held-out stretch under sets the host loaded, made on the desktop;
- **a learner that whitens:** in a new noise colour the learner relearns the pulse and gains nothing over the frozen model;
- **a clock above 100 MHz,** the owner's goal. Neither 200 MHz nor "any given input" is part of v1.0, by the roadmap's reading of his word of 2026-12-01;
- **any card but the one U50, or live data:** the card has no network port, and every input reaches the fabric as noise made on the card or a recording replayed from its memory;
- **sensitivity outside each stage's own terms:** each figure is for the pulse, the noise, the amplitudes and the profile its stage names, and rests on that stage's draws:
  - round 1's curve is for one pulse, one noise level and one profile ([round 1's plan](docs/plans/R1-reference-model.md), "What the round found");
  - E2's and the colour try's figures each rest on one draw under one seed, judged on one held-out stretch, with the drift known in advance and no real data;
  - E3's rest on five days of records at four stations, with one amplitude a station set on three hours of one Sunday afternoon;
- **a clock read on the card:** each image's clock is read from the image and its manifest, and believed, not measured on the card; for `l-r8a`, 100 MHz ([CARD-r8.md](docs/studies/CARD-r8.md), limit 5);
- **the card's records in the tree:** the tree holds them by their hashes, beside the reports and the judges' printed outputs; the records themselves are not committed ([CARD-r8.md](docs/studies/CARD-r8.md), limit 2);
- **the gate on another machine at v1.0:** v1.0's gate ran on the lead's Windows desktop. The first size passed in an Ubuntu 24.04 container on 2026-12-01, on an earlier tree, and nothing has run on macOS (below).

## Where it stands (2026-12-16)

**Round 10 is done: a learner that whitens, from the model to the card, and the 24-bit three-channel format on the card.** A learner that estimates the colour of the noise and whitens by it was written in the reference model, tested in software, built in the fabric and run on the card. In software, in a new noise colour, it reaches the filter whitened for that colour, where round 9's learner gained nothing; on the card every record was the reference model's. The 24-bit three-channel format gave its first images and ran on the card. Every card day was made again under the new definition. The second release, v1.1, is made: the tag `v1.1` on `f6265a8` and [the GitHub release](https://github.com/loganw234/Undertone/releases/tag/v1.1), published on 2026-12-16. Its claim is the section "v1.1: what it claims" above. The work is done in rounds, each with a plan the owner approves:

- **Round 1 (2026-11-23): the reference model and the statistics, in software.** A plain integer Python model of the noise source, the injector, the detector core, the weight store and the scorer (`model/`), and a second, independent authority for sensitivity (`stats/`). As a matched filter the model reproduces the textbook curve at five amplitudes.
- **Round 2 (2026-11-23): the fabric in simulation, and a learner in software.** SystemVerilog for the noise source, the injector and the detector core, each held against the model word for word in a simulation image of the project's own, and the three wired together ([docs/rtl/README.md](docs/rtl/README.md)). A learner that starts blank reaches the matched filter's efficiency at stage E1 in software ([E1-software.md](docs/studies/E1-software.md)).
- **Round 3 (2026-11-24 and 25): first light on the card.** A Vitis RTL kernel around that chain ([krnl.md](docs/rtl/krnl.md)), a host library over the simulated kernel and XRT ([host.md](docs/host/host.md)), and a build for the U50 that closes at 100 MHz. On the card every score word of ten runs equals the model's ([CARD-first-light.md](docs/studies/CARD-first-light.md)). In real data, rocket launches are seen in public seismic records more often than control windows at four stations 78.5 to 275 km from the pad ([D3](docs/studies/D3-faint-launches.md)).
- **Round 4 (2026-11-25): stage E0 on the card, and stage E2 in software.** Round 1's E0 stream on the card gives the model's every record and round 1's every count ([CARD-e0.md](docs/studies/CARD-e0.md)). In software, after the pulse changes from `e0` to `e1`, the frozen model finds 12% of the injections, and a learner retrained on recent windows, or reset periodically, about 48% ([E2-software.md](docs/studies/E2-software.md)).
- **Round 5 (2026-11-25 to 27): learning in the fabric.** The learner in RTL beside the core, wired into the kernel ([learn.md](docs/rtl/learn.md), [krnl-learn.md](docs/rtl/krnl-learn.md)). On the card, four runs in which the learner made its set from the blank set in the fabric were the model's word for word, every learner operation and register with them, at 93.9 MHz ([CARD-learn.md](docs/studies/CARD-learn.md)). Stage E1 ran on the card with sets learned on the desktop ([CARD-e1.md](docs/studies/CARD-e1.md)). Stage E3 ran in software on real seismic noise at four stations: the learner reached the matched filter at one, fell far short at one, and the run cannot say at the other two ([E3-software.md](docs/studies/E3-software.md)).
- **Round 6 (2026-11-27 to 30): routing, the build and the host.** The learner's kernel closes at 100 MHz, with registers off the score path and a floorplan that splits the kernel across two of the chip's regions ([rtlt.md](docs/rtl/rtlt.md), [krnl.md](docs/rtl/krnl.md)). The build judges a placement before routing it ([build.md](docs/rtl/build.md)), and the host parses records in C++ ([hostp.md](docs/host/hostp.md)). On the card, 8,414 generations an hour with the device kept open, every record the model's ([CARD-r6.md](docs/studies/CARD-r6.md)).
- **Round 7 (2026-11-30 and 12-01): drift in the fabric.**
  - **A learner that forgets:** a reset of its sums at an index the host names, written in the model first ([lrn-d.md](docs/model/lrn-d.md)), then in RTL with an injector that holds the second pulse, `e1` ([rtle.md](docs/rtl/rtle.md)), and in the host ([e2c.md](docs/host/e2c.md)).
  - **Stage E2 for that learner, in software:** its set, named before the run, finds 47% of 100,000 held-out injections of the new pulse, where the frozen model finds 12%: a gain of +0.35 ([E2F-software.md](docs/studies/E2F-software.md)).
  - **The clock:** the reset's first build reached only 53 MHz. With its clear of the sums decided a clock later, the kernel closes at 100 MHz again.
  - **The card, 2026-12-01:** E2's short form and its full run, 16 runs, every record the model's. The set the learner made in the fabric, worked out from the card's own score words, is the model's. On the same image, round 5's learner cases and round 4's timed generations are the model's too ([CARD-r7.md](docs/studies/CARD-r7.md)).
- **Round 8 (2026-12-02 and 03): recorded noise in the fabric.**
  - **A replay in the fabric:** the kernel reads a recording from the card's memory and offers its samples in place of the noise source's, at the source's rate, held against the model word for word in simulation ([rtlr.md](docs/rtl/rtlr.md)). The host checks each recording and writes it there ([e3c.md](docs/host/e3c.md)).
  - **Stage E1 for the fabric's learner, in software:** its set, named before the run, finds 50,010 of 100,000 held-out injections, inside the tolerance of the matched filter's efficiency ([E1F-software.md](docs/studies/E1F-software.md)).
  - **Provenance:** the last of the design's sixteen gates has its row. Each card day checks that the image is the build of the commit it names ([prov.md](docs/rtl/prov.md)).
  - **The card, 2026-12-03:** stage E3's held-out stretch at four stations, 32 runs, and its short form: every record the model's, and E3's judge printed of the card's records what it printed in software, byte for byte. Stage E1 with the fabric's learner, both forms: every record the model's, and the set the learner made in the fabric, worked out from the card's own score words, the model's ([CARD-r8.md](docs/studies/CARD-r8.md)).
- **Round 9 (2026-12-07 and 08): v1.0's two tries, and the card records made again.**
  - **The 24-bit three-channel format, s24x3:** the build takes the format as a profile, the default 16-bit one unchanged ([s24b.md](docs/rtl/s24b.md)), and the card's cases, expectations and judge for it are written ([s24c.md](docs/host/s24c.md)). The kernel under s24x3 was placed, and the placement passed the build's judge; the route from it left one net of the platform's data path partly routed, and one more link was ended by the project's own watcher. **Two links, no image, so no s24x3 card day** ([krnl.md](docs/rtl/krnl.md), K47 to K50). By the plan, v1.0 does not wait for it.
  - **Noise-colour drift, in software:** the noise takes a colour of two poles from a named frame on. The filter whitened for that colour finds 38% of 50,000 held-out injections, as the statistics predict ([stw.md](docs/model/stw.md)); the learner that resets finds 15%, no better than the frozen model, as predicted before the run ([E2K-software.md](docs/studies/E2K-software.md)). The learner relearns the pulse; it does not whiten.
  - **The card, 2026-12-08:** the colour try's two forms, 10 runs, every record the model's, and the set the fabric's learner made from coloured noise replayed from the card's memory, worked out from the card's own score words, the model's ([CARD-e2k.md](docs/studies/CARD-e2k.md)). The same morning, the five card days of rounds 4 to 7 made again on round 8's image, every record the model's and every judge PASS ([CARD-r9-records.md](docs/studies/CARD-r9-records.md)).
- **Round 10 (2026-12-10 to 15): v1.1, a learner that whitens, from the model to the card, and s24x3 on the card.**
  - **A learner that whitens:** from its own noise-only windows it estimates a short law of the noise's colour, of order 0 to 2 as the host sets, and whitens its set by it. At order 0 it is v1.0's learner, word for word. It was written in the model first ([lrn-w.md](docs/model/lrn-w.md)), then in RTL in both sample formats, held to the model word for word in simulation ([rtlw.md](docs/rtl/rtlw.md)).
  - **Its stages in software,** each judged by the statistics: in white noise its set, named before the run, finds 50,241 of 100,000 held-out injections, inside the tolerance of the matched filter's efficiency ([E1W-software.md](docs/studies/E1W-software.md)). In the colour try's stream it finds 38% of 50,000 held-out injections, where the frozen model finds 15% and v1.0's learner 16%: it reaches the filter whitened for that colour, a gain of +0.22 over the frozen model ([E2W-software.md](docs/studies/E2W-software.md)). On real seismic noise at four stations it was ahead of the matched filter at one and fell short at two, one of the two shortfalls predicted before the run; at the fourth its reading, REACHES, is one of three blind detectors, since none of them sees the pulse there ([E3W-software.md](docs/studies/E3W-software.md)).
  - **The 24-bit three-channel format, s24x3:** a plain full link of v1.0's kernel gave the first s24x3 image, at 100 MHz. On 2026-12-11 the cases round 9 wrote for it ran on the card, 12 runs under v1.0's definition, every record the model's ([CARD-s24c.md](docs/studies/CARD-s24c.md)).
  - **v1.1's images:** the round's tree built in each format, each at 100 MHz ([krnl.md](docs/rtl/krnl.md)).
  - **The card, 2026-12-15:** every earlier card day made again on v1.1's images, every record the model's, so the gate again skips nothing. And the learner that whitens on the card, in the 16-bit format: in white noise from the noise source, and in coloured noise and in real seismic noise at four stations, each replayed from the card's memory. Every record was the model's, and each set the learner made in the fabric, worked out from the card's own score words, was the model's ([CARD-v11.md](docs/studies/CARD-v11.md)).

By the owner's word of 2026-12-01, a first release, v1.0, waits for stage E3 on the card, which round 8 has done, and for a try of the 24-bit three-channel format and of drift, which round 9 has made; [the roadmap](docs/ROADMAP.md) has his words and how they are read. The s24x3 try is recorded with no image, and v1.0 does not wait for it. By that reading v1.0 also waits for the card records made under earlier definitions to be made again under the final one, done in round 9, and for the gate to pass with `--require-all` on both sizes, which it did on 2026-12-08. What v1.0 claims, and what it does not, is the section above. Each step of the release was asked of the owner, and on his word of 2026-12-08 the push was made, the tag `v1.0` put on `199a382`, and [the GitHub release](https://github.com/loganw234/Undertone/releases/tag/v1.0) published, its notes the section above.

By the owner's word after v1.0, "Yes, draft it as a v1.1 goal, ideally with a full cycle from software to fabric as v1 had", a second release, v1.1, is the learner that whitens from the model to the card, and s24x3 on the card. Its list is [round 10's plan](docs/plans/R10-v1.1-the-learner-that-whitens.md), "What v1.1 is", approved on 2026-12-10; [the roadmap](docs/ROADMAP.md) has his words and how they are read. Every item of the list is done. On his word of 2026-12-16, "Yes, go ahead with the release", the gate passed with `--require-all` on both sizes, and the section "v1.1: what it claims" was written: what v1.1 claims and what it does not are there. On his next word that morning, "Yes go ahead with all four", the push was made, the tag `v1.1` put on `f6265a8`, and [the GitHub release](https://github.com/loganw234/Undertone/releases/tag/v1.1) published, its notes the section "v1.1: what it claims". The section "v1.0: what it claims" is v1.0's release notes and is kept as it was.

## Does it still hold?

    bash verify/run.sh             # the first size: Python 3 with pytest and numpy, and git; 7 to 22 minutes (2026-11-30 to 12-15)
    bash verify/run.sh --with rtl  # every stage: Docker and the simulation image as well; 24 to 37 minutes alone (2026-12-08 and 12-11), 38 beside the first size (2026-12-08)
    bash verify/run.sh --list      # the stages, with * on what would run
    make verify                    # the same as the first line

Eleven checks, each with a negative control that plants a list of faults and must see every one reported: twenty-two stages, and no cache. Four hold the documents: relative links resolve, no committable file carries a personal path, every row of a claims register names its basis, no text file carries a CR byte. Four hold the build: the generated copies equal the one definition, the tests pass, the model and the statistics import nothing from each other, and every gate has a test and a negative control that carry its name. Three run in the simulation image, built once with `python tools/sim_image.py build`: the image holds what is pinned, a simulator and a compiler read the generated copies as the numbers the Python copy holds, and every bench passes while every mutant of the RTL fails as named. Each check's file states what it cannot see.

**Where it has run.** Until 2026-12-01 the gate ran only on the lead's Windows desktop, in Git Bash. That day a fresh clone on Linux failed the first size, in three ways the desktop could not show. The build tests' stub tools lacked the executable bit, which Git Bash does not need. One figure value differed from the committed one in its last bit, because libm differs between platforms. A `pyproject.toml` in a folder above the clone renamed every test for pytest, so the `model-tests` control misfired. All three are fixed. Since then the first size has also passed on a fresh clone in an Ubuntu 24.04 container (Python 3.12.3, pytest 9.2.0, numpy 2.2.6), with such a `pyproject.toml` above it. The times above are the desktop's. One test compiles `host/slot_parse.cpp` with `g++` and is skipped by name, `HOSTP-NO-CXX`, without it. Nothing has been run on macOS.

A run of the first size says so on its verdict line; only a bare `== VERDICT: PASS` means every stage ran. When stage E1's committed record was made under an earlier definition, the first size passes with one check skipped by name, `E1-RECORD-STALE`, and `--require-all` fails on it. The record was made again under the current definition on 2026-11-25. *Restated on 2026-12-01:* the gate now skips six checks by name, each a card record made under an earlier definition: E0C-CARD-STALE twice, E1C-CARD-STALE, LRN-C-CARD-STALE and R6-CARD-STALE twice. `--require-all` fails on them until they are made again, which waits for the definition's last change before v1.0. *Restated on 2026-12-03, at round 8's close:* nine are skipped now, round 7's card record three times (R7-CARD-STALE) beside the six, since round 8 changed the definition. The software records that change made stale were made again, and skip nothing. *Restated on 2026-12-08, at round 9's close:* none is skipped now. Round 9 held the definition and made the nine card records again under it, and the gate's second size gave the plain `== VERDICT: PASS` (run `20261208-112704-afcbbd5`). *Restated at round 10's close:* round 10 moved the definition once, on 2026-12-10, and every record made under the earlier one skipped by name: 26 checks at first, 14 once the software records were made again that day, each a card record, and 15 with S24C's card record of 2026-12-11. The card day of 2026-12-15 made each card record again under the new definition, and the first size with `--require-all` passed with none skipped (run `20261215-151248-1ae3248`). The second size with `--require-all` is v1.1's first step, still to run. *Restated on 2026-12-16:* it passed, the bare `== VERDICT: PASS` with none skipped (run `20261216-093706-95efdd0`).

## The authority

**When two parts of this project disagree, the reference model is right.** It is a plain Python, integer-only model of the noise source, the injector, the detector core, the weight store and its swap, and the scorer; how its parts meet is [conventions.md](docs/model/conventions.md). The RTL, the host library and the card are held against it word for word, and anything the fabric cannot do exactly is refused by name.

Sensitivity has a second authority, deliberately not the model: `stats/`, a textbook formula and its own floating-point code. The two never import each other, and a stage of the gate holds that. [D0](docs/studies/D0-rough-design.md), section 2, defines both and says what each does not cover.

## What is here

| | |
|---|---|
| [docs/ROADMAP.md](docs/ROADMAP.md) | Where the project stands, the owner's decisions in his words, the plan of record, the routes for later, and how rounds are held. |
| [docs/VALIDATION.md](docs/VALIDATION.md) | The append-only ledger: what ran, when, and what it does and does not show. |
| [docs/studies/D0-rough-design.md](docs/studies/D0-rough-design.md) | The rough design, approved 2026-11-21. The owner's answers to its six questions close it. |
| `docs/plans/` | Each round's plan: [round 1](docs/plans/R1-reference-model.md), [round 2](docs/plans/R2-fabric-in-simulation-and-the-learner.md), [round 3](docs/plans/R3-first-light.md); [round 4](docs/plans/R4-card-e0-and-drift.md); [round 5](docs/plans/R5-learning-in-fabric-and-real-noise.md); [round 6](docs/plans/R6-routing-build-and-clock.md); [round 7](docs/plans/R7-drift-in-the-fabric.md); [round 8](docs/plans/R8-recorded-noise-in-the-fabric.md); [round 9](docs/plans/R9-the-two-tries-and-the-records.md); [round 10](docs/plans/R10-v1.1-the-learner-that-whitens.md). |
| `docs/model/`, `docs/rtl/`, `docs/host/` | How the model, the RTL and the host library work, each page with its register of claims and its limits. The RTL starts at [docs/rtl/README.md](docs/rtl/README.md). |
| `docs/studies/` | The studies: the launch data (D1 to D3), stage E1 in software, the head's synthesis, the card's platform, the card day. |
| [CLAUDE.md](CLAUDE.md) | Notes for an agent working here: the front door and what has already bitten. |
| [PROVENANCE.md](PROVENANCE.md) | What the project has read from outside, and on what terms. |
| [reports/](reports/Adaptive%20FPGA%20ML%20for%20signal%20detection.md) | The literature survey of 2026-11-21. Uncontrolled: read it as leads, not evidence. |
| `research_notes/` | The notes behind that survey. |
| `spec/` | The one definition of the shared facts, and its three generated copies: Python, a SystemVerilog package, a C header. |
| `model/`, `stats/`, `learn/` | The reference model, the statistics, and the learner. |
| `rtl/` | The RTL, and its cocotb benches and mutants under `rtl/tb/`. |
| `host/`, `hw/` | The host library, and the kernel's packaging and build for the card; `hw/card/`, the card day's scripts as they ran. |
| `docker/` | The simulation image: Icarus Verilog and cocotb. |
| `tests/`, `vectors/` | The tests, the gate registry, and frozen known answers with their checksums. |
| `verify/run.sh`, `tools/` | The gate runner, its checks, and the generators. |

## Licence

MIT. See [LICENSE](LICENSE).

## How the work is held

Under two methods of the owner's: HonestFramework (no claim rests on an agent's judgement) and ParcelRound (splitting work across agents without losing the seams). Both are sibling repositories of this one.
