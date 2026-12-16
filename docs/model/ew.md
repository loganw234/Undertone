# Stages E1 and E2's colour try for the learner that whitens: `tests/test_ew_*.py`

Written by parcel EW in round 10, 2026-12-10, from its design as the lead ruled it. The design is in the round's ledger, EW.md, the entry of 05:59. The ruling, R1 to R10 as recommended, is the lead's entry of 06:04 in the same folder. The learner's interface is LRN-W's ruled design, item 7 of its ledger (06:01). The ledgers are not in the tree. Labels are those of [the design D0](../studies/D0-rough-design.md): MEASURED, READ, COMPUTED, ESTIMATE, BELIEVED, SURVEY, DECISION. Every figure on this page is in the register at the end, with the command or test that prints or holds it, or the file it is read from.

**This page is written in parts, as the parcel builds.** The first part has the layouts, the injection sets and recordings, the prediction, the verdicts and controls as ruled, and the card's side as far as it needs neither the definition's new rows nor LRN-W's learner. The second part is the card's day of each stage, written before LRN-W's learner was in the branch and run on it after its merge. What waits for the lead's full runs or the card is marked WAITS.

*Restated after the lead's full runs (2026-12-14):* **both full runs have run, and both judges printed PASS:** E1W from 12:36:44 to 12:43:41 and E2W from 12:36:44 to 12:41:19 on 2026-12-14, at r10's `4f2a80f` under round 10's definition. Their records are [E1W-software.md](../studies/E1W-software.md) and [E2W-software.md](../studies/E2W-software.md). What is marked WAITS below for a full run alone no longer waits for it; what waits for the card still does. Each earlier sentence of this page stands as what was written before the runs.

*Restated by the lead at round 10's close:* **what waited for the card has run.** On v1.1's card day, 2026-12-15, on `img-v11a` (d12f8e5, s16x1, 100 MHz), D9 was E1W's two forms and D10 E2W's. Every run was IDENTICAL, the sets solved from the card's score words were the model's at all 64 taps, and each judge printed its output on the software part byte for byte: `== E1W CARD VERDICT short: PASS` and `full: PASS`, `== E2W VERDICT short: PASS` and `full: PASS` ([CARD-v11.md](../studies/CARD-v11.md); EW33). That is bit identity on one card, by the model's authority. E1W's PASS and E2W's gain of +0.22302 are this page's software results, given again by the card's records, and the card adds nothing to them.

## What this is, and what it is not

Round 10's plan ([R10](../plans/R10-v1.1-the-learner-that-whitens.md)) takes v1.1's learner from the model to the card: a learner that estimates the noise's law from its own label-0 windows and whitens its set by it, at an order the host sets, 0 to 2. At order 0 it is v1.0's learner, word for word. This parcel casts two of the plan's stages for it:
- **E1W:** stage E1 in white noise, E1F's layout ([e1f.md](e1f.md)) at new seeds, the learner at order 2. **What it asks:** does whitening cost anything where there is no colour?
- **E2W:** the colour try's stream ([e2k.md](e2k.md)), white until frame 131,072 and from there the ruled two-pole law, with a longer training stretch. **What it asks:** does the learner that whitens, reset at the change, reach the whitened filter, where v1.0's reset learner gained nothing (E2K's T1 to T4, [E2K-software.md](../studies/E2K-software.md))?

**What a pass here will be evidence of.** Sensitivity, by D8's authority, in software, for the learner the fabric is to hold: one colour, one pulse, one noise level, `s16x1`. **It is not evidence that the fabric is correct.** The card's result will be bit identity against these runs, and adds nothing about sensitivity to them. **What has run:**
- the injection sets, the recordings and the layouts (EW1 to EW5);
- each stage's short form, in the gate, on LRN-W's learner since its merge, with the controls the table below places on it, whose figures are EW6 and EW28's C1, C7 and C8;
- each stage's card day **on the stand-in**, the model behind the box's path, on small plans of 16 trials a block, both forms, with its controls (EW28, EW30). That is limit 6, and "What has run of the second part" below. No run of EW's has been on a card.

Each figure has its row and its basis. **Neither full run has run.** Every figure here about a full run is COMPUTED or an ESTIMATE, and says so.

*Restated after the lead's full runs (2026-12-14):* both have run. **E1W PASS:** the named set at order 2 found 50,241 of 100,000 (0.50241), +0.69 se against E0's figure, its law (0.001275, -0.000060), and -0.00005 against v1.0's set on the same windows, z -0.68 ([E1W-software.md](../studies/E1W-software.md)). **E2W PASS:** the named set at t = 43 found 18,767 of 50,000 (0.37534), +0.10 se against the whitened filter's 0.3749, +0.22302 over the frozen model, z +50.03, v1.0's set -51.41 se outside, 0 of 9 points unmade ([E2W-software.md](../studies/E2W-software.md)). Those figures are MEASURED there. The figures on this page about a full run stay COMPUTED or ESTIMATE, as they were worked before it.

*Restated by the lead at round 10's close:* "No run of EW's has been on a card" was so until 2026-12-15. On that day each stage's two forms ran on the card, `img-v11a`, as D9 and D10 of v1.1's card day, each PASS (EW33).

## Where it sits

| file | what | imports |
|---|---|---|
| `tests/test_ew_e1w.py` | E1W's plan (E1F's, the seeds new), its injection set, its prediction, its part (E1F's evaluation at the order), its instruments, its short form in the gate, and control C6 | the model's records and source, `stats.theory`, `stats.tolerance`, E1's, E1F's, E2F's and E2K's scripts |
| `tests/test_ew_e2w.py` | E2W's plan, its injection set, its recordings and their writer, its first-order prediction at every set of the curve, both orders; its run, part, instruments and plan check (an unmade update among them, ruled (a)); its short form in the gate; controls C2, C3, C4 and C9 | the model, `stats.theory`, `stats.matched`, `learn/`, E3C's cut, E1's, E2's, E2F's and E2K's scripts |
| `tests/test_ew_judge.py` | each stage's judge, V1 to V5 for E2W and E1W's verdict (each of E1's five terms of E1W's V1 a clause of its own), each clause alone and taken out; controls C1, C7, C8 and C14 on the short part | `stats.coloured`, `stats.tolerance`, the two experiments, E2K's judge |
| `tests/test_ew_host.py` | the order's lines in `host/` ([the host's side](../host/ew.md), sections 1 to 4) | `host/`, the definition |
| `vectors/ew/injection_sets.json` | each stage's and form's injection set, hashed before any run | written by code that imports nothing of the project |
| `vectors/ew/recordings.json` | E2W's recordings of each form: file, first frame, frames, payload SHA-256 | written by the experiment's own writer |
| `hw/ew/ew.py` | the card's side on the desktop, its first part: the layouts, the scripts with the order, the cut, the runs | the experiments, E1F's, E2C's and E2K's card code, `hw/ew/order.py` |
| `hw/ew/order.py` | the learner's run loop, the order's script, and the stand-in cards that answer the order's rows, bound to no experiment, so that E3W's card side imports them ([the host's side](../host/ew.md), section 5) | the model's learner, E0C's kernel model, E2C's and E2K's stand-ins and E2K's refusals |
| `tests/test_ew_card.py` | the stated layouts and cut, control C5, the scripts' checks, the loop against E2K's and the model's | the above |
| `hw/ew/e2w.py` | E2W's card day on the desktop: cases, expectations, the stand-in's day, the compare ([the host's side](../host/ew.md), "E2W's card day") | E2W, its judge, E2K's and E2C's card code, `hw/ew/ew.py`, `hw/ew/order.py` |
| `hw/ew/e1w.py` | E1W's card day on the desktop, the same steps (the host's side, "E1W's card day") | E1W, its judge, E1F's, E2C's and E2K's card code, `hw/ew/ew.py`, `hw/ew/order.py` |
| `hw/ew/box_e2w.sh`, `hw/ew/box_e1w.sh` | each stage's runs on the box, the lead's: E2K's and E1F's box scripts but for five lines each | coreutils, `hw/e0c/run_piece.py`, `host.run_case`, `hw/e3c/keep.py` (E2W's), `hw/manifest.py` |
| `tests/test_ew_box.py` | each box script line for line its parent's but for the lines named, and the control: each of its parent's refusal clauses planted alone | `difflib`, E2K's cut test |
| `tests/test_ew_e2w_card.py`, `tests/test_ew_e1w_card.py` | each stage's day through the stand-in on a small plan, judged, and the judge's controls, C15 among them; the fields the judge holds to the software part, held to the part's own keys | the above |

Nothing of `spec/`, `model/`, `stats/`, `learn/`, `rtl/` or another parcel's `hw/` folder is changed by this parcel. `host/` gains the order's lines ([the host's side](../host/ew.md), sections 1 to 4). The tests claim the gate `comparison-rules`, which has a row already, so `tests/gates.toml` gains none (R10).

## E1W: white noise

**The layout is E1F's, whole** (R2; `tests/test_e1f_learn.py`, `make_plan`): `s16x1`, amplitude 1/1, sigma 1477, pfa 0.01; a trial every 128 frames, its pulse at 64; one update at E, its commit at E + 8,192, the probe's 8,192 records to H; then m1 calibration reads at stride 64, and n test trials.

| form | seed | N a label | E | commit | H | B | L | m1 | n |
|---|---|---|---|---|---|---|---|---|---|
| short | 2026121001 | 1,024 | 131,072 | 139,264 | 147,456 | 659,456 | 1,171,456 | 8,000 | 4,000 |
| full | 2026121000 | 16,384 | 2,097,152 | 2,105,344 | 2,113,536 | 14,913,536 | 27,713,536 | 200,000 | 100,000 |

**The injection sets are E1F's, byte for byte,** because a set is the plan's and not the seed's: committed again in `vectors/ew/injection_sets.json` with E1F's SHA-256, and held equal to `vectors/e1f/`'s.

**The models:** the learner's named set at order 2, made at E and committed at E + 8,192, epoch 1; E0's matched filter; and v1.0's learner, the same learner at order 0, a second learning pass over the same frames, paired with the named set and reported.

**The claim:** the named set reaches the matched filter within E1's tolerance, `check_efficiency` at d = 2.3268642, E1F's check 3. E0's figure is 0.500206.

**The verdict:** V1, instruments, E1F's, and the law at the commit within 5 predicted standard deviations of 0 (short |a1| < 0.0184 and |a2| < 0.0199; full |a1| < 0.0045 and |a2| < 0.0049); V2, REACHES; V3, the paired comparison with order 0, reported and not gated.

## E2W: the colour try's stream

**The stream is E2K's:** white noise of sigma 1477 to K = 131,072, then the ruled law (a1 367/200, a2 -361/400, sigma_w 167,943/1,000) from its start (734/761, sigma' 19,497/50), by `model/colour.py`. Each form's noise is written as recordings and read back through `model.source.Replay`: 16,384 frames each for [0, H), 64,000 each for the held stretch. Their payloads' SHA-256 are committed in `vectors/ew/recordings.json`.

**The layout (R1): E2K's, with 44 blocks** of 128 trials, 16,384 frames each, every trial `e0`. The change is at block 8 (K) and the resets go with the updates before blocks 4 and 12 (65,536 and 196,608), as in E2K. The updates are at u_t = 16,384 (t + 1), t = 0 to 43, each commit at u_t + 8,192: 90 operations at their windows' lo + 1,024. E = 720,896; the probe's 8,192 records end at H = 737,280. After the second reset the learner holds 32 coloured blocks, N = 4,096 windows a label, where E2K's held 4.

| form | seed | m1 | n | B | L | truth records | recordings |
|---|---|---|---|---|---|---|---|
| short | 2026121003 | 8,000 | 4,000 | 1,249,280 | 1,761,280 | 9,632 | 45 + 16 = 61 |
| full | 2026121002 | 100,000 | 50,000 | 7,137,280 | 13,537,280 | 55,632 | 45 + 200 = 245 |

**The script of the learner that whitens** is E2F's, with ("order", 2) first at next index 0, before the first update's naming. The order is latched when an update is named, so every update of the run whitens at order 2. **v1.0's reset learner** is the same script with ("order", 0) first, a second pass over the same recordings.

**How v1.0's sets are made in each form** (the lead's ruling, received by 06:38, EW21):
- **In the full run,** the second learning pass is made, and each of its sets is held equal to v1.0's two calls, `weights.quantise` and the matched filter's packing, on the whitening run's own D at the same update. That equality is an instrument of the part. V5's figure is the second pass's.
- **In the short form,** v1.0's sets are those two calls on the run's own D, with no second pass. A tree test holds them equal, set for set, to a second pass at order 0 on a small plan.
- **Why they can be equal:** the sums, the counts and D do not depend on the order. Which windows a learner takes depends on the truth and the update's timing, and the order changes neither. At order 0, LRN-W's learner is exactly those two calls on those values (its design, item 4).

**The models,** each at its own threshold at pfa 0.01, from its own m1 calibration reads (rule 3):
- **(a) frozen:** e0's matched filter, epoch 0;
- **(b) the whitened filter:** the window's exact C^-1 e0, packed as E2K's `facts` packs it, epoch 0;
- **(c) the named set:** the learner's at u_43, committed at 729,088, epoch 44, named before the run (rule 5); its reads are the core's own in the stream;
- **(d) v1.0's reset learner:** its set at u_43, order 0;
- **(e) the curve, both orders:** the sets made at t = 7, 11, 12, 13, 15, 19, 27 and 35, each a replay of H by the statistics' filter.

**The claim:** (c) gains over (a), and reaches (b)'s figure within STW's tolerance.

**The verdict (R4):**
- **V1, instruments:** E2K's list, and the law at the named set within 5 predicted standard deviations of the ruled law;
- **V2:** the whitened filter reaches its STW figure (E2K's T3);
- **V3, GAINS:** (c) over (a), paired, by more than 4 paired standard errors;
- **V4, REACHES:** `check_whitened` on (c), the claim d_w, the rival d_f;
- **V5, POWER:** (d), on the same layout and records, fails V4's check. If it passed, the check could not tell the two apart, and the verdict is FAIL, NO_POWER;
- **V6:** (a), (d) and the curve reported with their gains and paired z, not gated.

**An update that makes no set (ruled (a), the coordinator's word received at 07:55, EW27).** LRN-W's learner refuses a law whose lag sums' estimate is not positive definite, WHITEN_LAW, and that update makes no set: the model's own outcome (LRN-W's limits), which the card latches the same way. It is rare at the stated forms, about 0.006 at the 128 pairs of t = 12 and none seen at 256 (EW26, an ESTIMATE). If it happens:
- **the part keeps the point:** an entry with `"unmade": "WHITEN_LAW"`, where and how it was to be made, and no figure, read or pair; `curve_unmade` lists its t. The run's own record of it, `updates` and `laws`, must say the same, and nothing else may be unmade (`not_as_stated`, `run_reasons`);
- **the judge prints it** as "no set, WHITEN_LAW", and the curve's head says how many of its 9 points were unmade. V1 to V5 read t = 43 alone;
- **if t = 43 is unmade,** V3 and V4 fail by that name: there is no named set to gain or reach. V1, V2 and V5 are read as ever; the probe is not taken;
- **the store's epochs:** an unmade update writes nothing to the shadow, and the store's shadow after a swap holds the set that was active, so the commit after it exchanges back: that epoch runs the set active before the last swap, not the last set made (`model.weights.Store`). The training stretch's replay (`epoch_sets`) follows the store. The learner's windows do not depend on the scores, so every later update is the same with the refusal or without it (C14).

## The prediction, committed before any run

**E2W, first order** (`prediction` in `tests/test_ew_e2w.py`, held by `test_ew_e2w_the_prediction_is_the_ledgers` to the ledger's 06:09). E2K's first order, generalised: the set is B (s + e), B the window's band for the limit law, the limit law Yule-Walker from each lag's mean over the held blocks' autocovariances. At order 0 B is the identity, and the function gives E2K's own PREDICTED again.

| t | blocks held | N a label | the limit law (a1, a2) | order 2 | order 0 |
|---|---|---|---|---|---|
| 7 | 4 white | 512 | (0, 0) | 0.151298 | 0.151298 |
| 11 | 4 white, 4 coloured | 1,024 | (0.35587, 0.26207) | 0.201206 | 0.147772 |
| 12 | 1 coloured | 128 | the ruled law | 0.298165 | 0.099933 |
| 13 | 2 coloured | 256 | the ruled law | 0.332468 | 0.120354 |
| 15 | 4 coloured | 512 | the ruled law | 0.352496 | 0.134716 |
| 19 | 8 coloured | 1,024 | the ruled law | 0.363356 | 0.143443 |
| 27 | 16 coloured | 2,048 | the ruled law | 0.369015 | 0.148290 |
| 35 | 24 coloured | 3,072 | the ruled law | 0.370937 | 0.149986 |
| **43, named** | 32 coloured | 4,096 | the ruled law | **0.371905** | **0.150850** |

- **The references:** the frozen model 0.153507 (d 1.3048382084) and the whitened filter 0.374836 (d 2.0072752146).
- **The named set (c) is predicted to reach:** 0.371905, 0.0029 short of the whitened figure against a full tolerance of 0.0170. Over 400 training draws its mean was 0.3718, P10 0.3711, P90 0.3725; a correct learner fails REACHES with probability about 0.0005 full and 0.0001 short (ESTIMATE).
- **v1.0's learner (d) is predicted to fail REACHES** with probability 1.0000 at both forms, its set 0.150850: V5 has its power.
- **The law at the named set:** a1 1.8348 +- 0.0069 and a2 -0.9023 +- 0.0066 over the draws, against 1.835 and -0.9025.

**E1W** (E1F's own first order, and 100 training draws): the named set 0.4897 short and 0.4995 full; what the law's noise costs against order 0 on the same windows, 1.2e-5 short and under 1e-7 full, under one detection in 100,000 test trials. A correct learner fails REACHES with probability 4.9e-4 short and 8.7e-5 full, the same at order 0 (ESTIMATE). **The whitening is predicted to add nothing measurable in white noise.**

**What these figures cannot see:** LRN-W's integer arithmetic. They are floats, for an idealised learner whose law is estimated lag by lag over its own count of products and whose band carries its corners. The two hazards found while predicting (the ledger, 05:46) were handed to LRN-W's design: without the band's corners the named set's figure falls to about 0.149; Yule-Walker over one common count gives about 0.282. Each would fail E2W's REACHES, and neither shows in white noise.

## The comparison rules, and the controls

**Rule 1.** Every injection set is committed in `vectors/ew/injection_sets.json` before any run that draws a frame (`a626da1`), and held by two implementations, `model.records.digest` and E1's `independent_digest`. A layout one window short is refused, INJECTION_SET, before a frame is read (control C2).

**The recordings.** E2W's 306 recordings' SHA-256 are committed before any run reads them (`10bd0b8`). One sample of one recording changed is refused by the model's replay, REPLAY_HASH, whether the file is written again whole or changed in its payload alone (control C3).

**The controls, as ruled.** Each is built at the step that can hold it; the table says which are in the tree.

| control | the fault | what must see it | in the tree |
|---|---|---|---|
| C1 | order 0 named as E2W's named model | V4 fails | `tests/test_ew_judge.py`, on the short form; the full run's, WAITS |
| C2 | E2W's layout one window short | rule 1, INJECTION_SET, before a frame | yes |
| C3 | one sample of one recording changed | the replay, REPLAY_HASH; on the card, s-changed seen at its record | the replay, yes; the card's in `tests/test_ew_e2w_card.py`, on the stand-in; the card's own, WAITS |
| C4 | a reset misplaced, on the small plan | the sets differ from that reset on; the instrument fails. On the card, every reset 128 frames late: DIFFERENT at the record the model predicts, and `lrn_count0` named | `tests/test_ew_e2w.py` and `tests/test_ew_e2w_card.py`, on the stand-in; the card's own, WAITS |
| C5 | a piece cut off its bound | PIECE_CUT off the grid or inside a recording; PIECE_LENGTH past one segment | yes |
| C6 | E1W: the colour's law held in white noise, d 1.661879, P_D 0.253195 | REACHES fails, with probability above 0.999999 at both forms | its figure, yes; on the short form, `tests/test_ew_e1w.py`; the full run's, WAITS |
| C7 | E2W: the law's sums not cleared at the reset, limit 0.2471 | V4 fails | `tests/test_ew_judge.py`, on the short form; the full run's, WAITS |
| C8 | E2W: the band without its corners | reported, not gated: it fails V4 with probability 0.94 full and 0.86 short | `tests/test_ew_judge.py`, on the short form; the full run's, WAITS |
| C9 | E2K's rule controls, carried over | each by its own line | rules 1 to 5 in `tests/test_ew_e2w.py`; on the card, one record changed, s-changed's records the whitened run's, one named read moved, the judge's output not the software's, in `tests/test_ew_e2w_card.py`, on the stand-in; the card's own, WAITS |
| C10 | E1F's controls for E1W | each by its own line | on the card, one record changed, the moved run the learner's own, the judge's output not the software's, a field E1W adds changed, in `tests/test_ew_e1w_card.py`, on the stand-in; the card's own, WAITS |
| C11 | a fabric that takes the order's write and keeps whitening by 0 | DIFFERENT at the record the model predicts, a commit; the order's rows `lrn_order 0` | both card tests, on the stand-in |
| C12 | v1.0's learner given the order 2's records (E2W full) | DIFFERENT, and its probe names `named0-full.blob` | `tests/test_ew_e2w_card.py`, on the stand-in |
| C13 | each box script with one of its parent's refusal clauses planted | a difference the test does not name | `tests/test_ew_box.py`, 29 plants |
| C14 | E2W: an update unmade, WHITEN_LAW (ruled (a)) | on a run, a learner that refuses at t = 12: the part is made, the point "no set, WHITEN_LAW", the judge's every other line the run's without it, the training stretch the store's, and `expect` refuses the form, SCRIPT_WINDOW. On the short part, t = 12 changes no V; t = 43 fails V3 and V4 by that name. Nine records of an unmade update that do not agree, each not as stated | `tests/test_ew_e2w_card.py`, `tests/test_ew_judge.py` and `tests/test_ew_e2w.py`; the full run's own, WAITS |
| C15 | each check of a card run planted alone (VEW's and VEW2's findings, not ruled): E2W's `check_run`, its 12 reasons by 35 plants on every condition of each (limit 9), four of them on the two runs `compare` leaves out of the part's read-back map and flags (s-changed and v1.0's learner), their read back and their flags; the order's two lines on each stage's learn run; E1W's run's ending, its records and its log three ways, and its flags; E2W's reads' line, which no file of a day fails alone, by a stand-in for E2K's `reads_lines` | the check's own reason, alone or with those named where it cannot come alone (limit 9); the day FAILs, and the run's line is among the lines the judge counts as failing | both card tests, on the stand-in (EW30, EW32) |

*Restated after the lead's full runs (2026-12-14):* the full runs have run ([E1W-software.md](../studies/E1W-software.md), [E2W-software.md](../studies/E2W-software.md)), and **no control was planted on their parts**: the cells "the full run's, WAITS" of C1, C6, C7 and C8, and "the full run's own, WAITS" of C14, stand as not made. On the full run's own records, V5 is C1's check: v1.0's set at t = 43 fails V4's, -51.41 se. C14's case did not arise: 0 of the curve's 9 points were unmade.

*Restated by the lead at round 10's close:* the cells "the card's own, WAITS" waited for the card day, and it ran on 2026-12-15 (EW33). Of them, what the day's own runs carry was made on the card. C3's s-changed was SEEN at record 100,016 of E2W's short form, its records the same as s-whitened's until there. E1F's moved control for E1W, s-moved, was SEEN at record 139,264 of E1W's short form. C4's misplaced resets, and the plants of C9 and C10, were not made on the card's records, which are not committed. Those stand as made on the stand-in.

E1F's other card controls (a bracket outside its window, the probe's coefficient moved, a blank record, a later piece's seed, an end register, a matched read) are held by E1F's own tests on the same functions, which E1W imports unchanged. They are not repeated.

## The card's side, its first part

`hw/ew/ew.py` imports the functions of E2K's, E1F's and E2C's card code that take their layout as an argument, and edits none of them (R7). What is its own: the layouts with the order and the runs. The learner's run loop and the stand-in cards are `hw/ew/order.py`'s, which binds no experiment, so that E3W's card side imports them.

The host's lines for the order, `lrn_set_order`, `lrn_open`'s `order_max` and the script's ("order", p), are stated in [the host's side](../host/ew.md).

**The order on the card.** Every learner script begins with ("order", p) at next index 0, its window [0, the end of the first update's window]. The order an update whitens by is the one in force at its naming, and nothing else the learner does reads it. So any landing before the first update's write gives the model's records, and the host makes the order's write first. The first form of the window, [0, the first update's placement], was [0, 0] in each of EW's layouts, which a card never meets: `host.run_case` makes every learner operation after `krn_start`. On round 9's E2K card day an operation placed at 0 landed at 441 to 891; on the stand-in, at its stride. E3W found it by reading (2026-12-10), before any stand-in day of EW's had run. `tests/test_ew_card.py` now holds the windows against those landings, through E2C's own judge of a bracket (EW22 to EW24). It is written in both orders, 2 for the named learner and 0 for v1.0's, because `lrn_order` is not cleared by the learner's own reset, and a run that followed another on the card would otherwise take the last order written. A learner the model makes starts at order 0, so ("order", 0) first changes nothing of a v1.0 run.

**The stated cut.** No recording is read to make it.

| stage, form | run | frames | first | recordings | truth records |
|---|---|---|---|---|---|
| E2W short | s-learner, order 2 | 1,761,280 | 0 | 61 | 9,632 |
| | s-frozen, s-whitened, s-changed | 1,024,000 each | 737,280 | 16 | 4,000 |
| E2W full | f-learner-p0, order 2 | 7,137,280 | 0 | 145 | 5,632 |
| | f-named-p1, epoch 44 | 6,400,000 | 7,137,280 | 100 | 50,000 |
| | f-frozen and f-whitened at p0 | 6,400,000 each | 737,280 | 100 | 0 |
| | f-frozen and f-whitened at p1 | 6,400,000 each | 7,137,280 | 100 | 50,000 |
| | f-learner0-p0, order 0 (R6) | 7,137,280 | 0 | 145 | 5,632 |
| E1W short, full | E1F's runs, the learner's at order 2 | E1F's | | none: the fabric's source | E1F's |

- E2W's short form is 4,833,280 frames in all, and its full form 46,274,560.
- Each E2W piece is under one segment's bound beside its replay, 7,894,923 frames under `s16x1`. The full form's learner piece is 757,643 under it.
- **Control C5:** the full form's second bound moved to H + 112 x 64,000 = 7,905,280, a recording's first frame on the grid, is refused PIECE_LENGTH; moved off the grid by 32, or onto it but inside a recording, PIECE_CUT.

**E1W's layouts are E1F's,** held so by a test: each form's layout, its seed and the order's operation taken out, equals E1F's layout of the same form.

**The run loop.** `learner_run` is E2K's loop with the order: ("order", p) made by `learner.order`, and an unmade update latched under its own name, QUANTISE_INPUT or WHITEN_LAW, read from `updates[i]["name"]`. The earlier loops (`hw/e2k/e2k.py`, `hw/lrnc/windows.py`) know no "order" and latch every unmade update as QUANTISE_INPUT, so a whitening run goes through none of them, and none of them is edited. On v1.0's learner, a script without the order is E2K's loop's run record for record and outcome for outcome, and the model's own `run.learning` gives the same records. A script with the order, on a learner that does not make it, is refused CASE_SET before a frame is read.

## The card's side, its second part

Each stage's card day is stated in [the host's side](../host/ew.md), sections 6 and 7: the commands, the runs, what `cases` writes, and what `compare` judges. `hw/ew/e2w.py` and `hw/ew/e1w.py` import E2K's, E1F's and E2C's card code where it takes its layout or folder as an argument, and edit none of it (R7). Their own code is the code that runs the learner, since every earlier loop makes no order. It also covers the cases, the expectations, the card's part and its judge.

**What a card day's PASS will say** is bit identity, the model's authority: every record of every run, each operation's outcome and bracket, the registers at the end with the order's two rows, the sets the probe solves from the card's own score words. Then each stage's own evaluation on the card's reads, field by field the software part's, and its judge's output the software's byte for byte. **Nothing on the card is evidence about sensitivity;** that is the software part's, read back.

**What has run of the second part:** since LRN-W's merge (05d4293), each stage's day on the stand-in, on small plans of 16 trials a block, both forms, every run IDENTICAL and each judged PASS, with the controls C10 to C12, C14 and C15 (EW28, EW30). **WAITS:** the stated forms' days, which need the lead's full runs and RTL-W's kernel.

*Restated after the lead's full runs (2026-12-14):* the full runs have run ([E1W-software.md](../studies/E1W-software.md), [E2W-software.md](../studies/E2W-software.md)). The stated forms' card days have not.

*Restated by the lead at round 10's close:* **the stated forms' card days have run,** on RTL-W's kernel in `img-v11a` on 2026-12-15, D9 and D10, both forms of each stage PASS (EW33). This page's "What a card day's PASS will say" is what they said.

## Limits

1. **Neither full run has run.** They are the lead's. The short forms run in the gate on LRN-W's learner since its merge (05d4293), and so do the small plans of the card tests. No figure of a full run is on this page: every figure about one is COMPUTED or an ESTIMATE, and E1W-software.md and E2W-software.md are written after the lead's full runs (R8).
   *Restated after the lead's full runs (2026-12-14):* both have run, and both passed. Their records are [E1W-software.md](../studies/E1W-software.md) and [E2W-software.md](../studies/E2W-software.md), with their parts and judges' output, written by an agent of the lead's, since parcel EW's had gone, on Logan's word that day, "Yes record them". This page's figures about the runs stay as they were worked before them.
2. **The predictions are floats for an idealised learner.** LRN-W's integer arithmetic, its law on a grid of 2^-24, is not modelled. A law on a grid of 2^-8 would cost at most 2.3e-4.
3. **The failure probabilities are ESTIMATEs:** Gaussian held-out counts averaged over 100 to 400 training draws. The 0.0005 rests on the tail of 400 draws.
4. **E1W cannot see either hazard,** nor any fault that matters only when the law is not zero.
5. **Its scope:** one colour, one pulse, one level, `s16x1`. Nothing of E3W.
6. **The card's side has run on the stand-in only,** the model behind the box's path, on small plans of 16 trials a block: each stage's two forms through every step, and their controls, on LRN-W's learner since its merge. A PASS there says the cases, the expectations, the box's path and the judge agree with each other and with the model; nothing about a card. The stated forms' card days wait for the lead's full runs and RTL-W's kernel.
   *Restated after the lead's full runs (2026-12-14):* the full runs have run ([E1W-software.md](../studies/E1W-software.md), [E2W-software.md](../studies/E2W-software.md)). The stated forms' card days have not.
   *Restated by the lead at round 10's close:* they have, on 2026-12-15 on `img-v11a`, D9 and D10 of v1.1's card day, each form PASS (EW33). The card's side has now run on a card as well as on the stand-in.
7. **The box scripts are held to their parents by text, not by a run.** No box script of EW's has run anywhere; the lead's card day is their first run.
   *Restated by the lead at round 10's close:* that first run was on 2026-12-15: `hw/ew/box_e1w.sh` for D9, 09:19:53 to 09:23:26, and `hw/ew/box_e2w.sh` for D10, 09:26:34 to 09:30:23, each form's runs IDENTICAL (EW33). The text test still holds them to their parents.
8. **A form with an unmade update has no card day** (the coordinator's word, received after 07:55). The host latches the update's name, the next operation is refused, and `expect` refuses the form by name, SCRIPT_WINDOW, before any card time (C14). So that form's card day cannot run, and nothing wrong is claimed: the card is not asked to show what it would do there. EW has built no card-side path for it. If a full run's part has an unmade update, that form's card day is planned again then, and the lead decides it.
9. **What C15 plants, by condition, and what it cannot plant from the card's side alone** (VEW's and VEW2's findings, 2026-12-10). E2W's `check_run` holds 12 reasons, by 35 plants, one or more on every condition of each reason:
   - report.json missing and not JSON;
   - each of `run_end`'s five endings (refused, records refused, failed, close failed, deadline);
   - the report's two record counts;
   - the log missing, empty, with no PASS line, and with its PASS line not the last;
   - the read back against the replay's list, and the expectation's list against it;
   - the guard false and not reported;
   - on the records' path, one record changed and the flags;
   - on the box's path, each of the four fields of `hashes.json` (`records`, `sha256`, `sha256_coreutils`, `blocks`), the file missing and not JSON, and its flags;
   - each kept file missing, each changed, and a read out of its place.

   E1W's run's ending: its records and its log (missing, with no PASS line, with its PASS line not the last); and its flags.

   **Not planted alone:** a records.bin that is not whole. It is never the model's records, so it comes only with DIFFERENT.

   **What the card's side cannot plant alone, or no plant can show:**
   - **The flags.** A record's flags are in its hash, so no change to a card's records moves the flags and not the records. The flags' check is planted in the model's expectation, and, for E2W's held runs, in the box's `hashes.json`, which the box writes beside the hash.
   - **The read back's second half** holds the expectation's list to the replay's, both the model's. It is planted in the expectation.
   - **Reasons that come together.** A read out of its place is never the model's read, so "its reads refused" comes only with "its reads differ". A kept file missing gives three reasons.
   - **The key tuples** (`ENTRY_KEYS`, `PART_KEYS`) are held to every key of the part but a named list. On it: the entry's name (`model`, `g`), by which the two parts' entries are paired; the plan's and the experiment's own keys, which `evaluate` copies from them into the card's part and the software's alike and `not_as_stated` holds; and E1W's `trainer_counts`, E1's trainer on the model's own frames, which `card_part` takes from the model. A key on the list is not compared, for that reason, and no test fails when one of them differs.
   - **The runs `compare` leaves out of the part's read back and flags** (v1.0's learner, s-changed; VEW2's M10 and M11). That adding them would change nothing is an argument ([the host's side](../host/ew.md), "What the card's part takes of the runs"), whose premise a test holds on both small days. No test can tell the code from a `compare` that adds them.

## Register

"The parcel's tests" is `python -m pytest -q -p no:cacheprovider tests/test_ew_e1w.py tests/test_ew_e2w.py tests/test_ew_card.py tests/test_ew_box.py tests/test_ew_e2w_card.py tests/test_ew_e1w_card.py tests/test_ew_judge.py tests/test_ew_host.py`. Scratch scripts are in the round's scratch folder, `scratch/EW/`, not in the tree.

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| EW1 | E1W's layout is E1F's: the figures of its table; its injection sets E1F's SHA-256, 9f6e1f9f... (5,024 records) and 59043120... (116,384) | COMPUTED | `test_ew_e1w_the_setup_is_e1fs_under_new_seeds` and `test_gate_comparison_rules__ew_e1w_rule_1_every_injection_set_is_the_committed_one_by_two_implementations` | those tests |
| EW2 | The seeds 2026121000 to 2026121003, the tree's seeds with them at least 2^54.20 words apart, these at least 2^56.20 | COMPUTED | `test_ew_e2w_the_setup_is_the_one_stated`, through `test_e2f_drift.tree_seeds` | a seed added nearer |
| EW3 | E2W's layout: E 720,896, H 737,280, B and L of each form, 90 operations, 9,632 and 55,632 truth records, 61 and 245 recordings | COMPUTED | `test_ew_e2w_the_setup_is_the_one_stated` | that test |
| EW4 | E2W's injection sets 99486f18... (short) and e0c519a2... (full), worked at 06:06 by a script that imports nothing of the project, before any frame | READ | the round's ledger, EW.md, 06:06; `vectors/ew/injection_sets.json`; `test_gate_comparison_rules__ew_e2w_rule_1_every_injection_set_is_the_committed_one_by_two_implementations` | a digest that differs |
| EW5 | The recordings: 61 in 7.4 s, 245 in 63.5 s, 13,537,280 frames | MEASURED | `make_recordings.py` (scratch), 2026-12-10 06:11, recorded in the round's ledger at 06:13 | a rerun; the times move with the desktop's load |
| EW6 | C2 refused INJECTION_SET and C3 refused REPLAY_HASH, written whole and in the payload alone | MEASURED | `test_control_comparison_rules__ew_e2w_rule_1_a_layout_one_window_short_is_refused` and `test_control_comparison_rules__ew_e2w_a_recording_with_one_sample_changed_is_refused`, 2026-12-10 06:13 | a rerun |
| EW7 | E2W's first-order table, both orders; at order 0 E2K's PREDICTED again | COMPUTED | `test_ew_e2w_the_prediction_is_the_ledgers`, to the ledger's 06:09 | the formula worked again |
| EW8 | The whitened filter d 2.0072752146, P_D 0.374836; the frozen model d 1.3048382084, P_D 0.153507 | READ | e2k.md, K13 | E2K's figures changed |
| EW9 | The named set's draws at N 4,096: mean 0.3718, P10 0.3711, P90 0.3725; the law a1 1.8348 +- 0.0069, a2 -0.9023 +- 0.0066 | COMPUTED | `ew_predict.py` (scratch), `e2wfine_400.out`, 400 draws, the ledger's 05:59 | the simulation run again with another seed, within its own spread |
| EW10 | A correct learner fails E2W's REACHES with probability about 0.0005 full and 0.0001 short; v1.0's with 1.0000 at both | ESTIMATE | the same, through `stats.tolerance.rejection_probability` | the full runs |
| EW11 | E1W's named set 0.4897 short and 0.4995 full; the law's cost 1.2e-5 short and under 1e-7 full; fails REACHES 4.9e-4 short and 8.7e-5 full | ESTIMATE | `ew_predict.py` (scratch), `e1w_100.out`, 100 draws, the ledger's 05:59; the first order E1F's | the full runs |
| EW12 | Without the band's corners the named set's figure is about 0.149 at N 4,096; Yule-Walker over one common count about 0.282 | COMPUTED | `ew_corners.py` and `ew_predict.py` (scratch), `e2wfine_400.out`, the ledger's 05:46 and 05:59 | the simulation run again |
| EW13 | C6: the colour's whitened filter in white noise, d 1.661879, P_D 0.253195, refused with probability above 0.999999 at both forms | COMPUTED | `test_ew_e1w_the_prediction_is_the_ledgers` | that test |
| EW14 | The tolerances: E1's 0.06276 short, 0.01258 full; STW's at the whitened figure 0.05999 short, 0.01699 full | READ | e1f.md; e2k.md, K18 | either page's figures changed |
| EW15 | The stated cut: E2W's short form 4 runs, 4,833,280 frames; its full form 7 runs, 46,274,560; each run's frames, first frame, recordings and truth records as in the table | COMPUTED | `test_ew_card_e2w_the_short_form_is_one_learner_piece_and_three_held_runs_of_1024000_frames` and its full form's twin | those tests |
| EW16 | One segment holds 7,894,923 frames beside a replay under `s16x1` | READ | `hw/e3c/cut.py`, `most_frames`, through `hw/e2k/e2k.py`'s `MOST` | E3C's figure changed |
| EW17 | C5: a bound at 7,905,280 refused PIECE_LENGTH; at B + 32 and B + 64 PIECE_CUT | MEASURED | `test_ew_card_control_c5_a_bound_moved_past_the_segment_or_off_the_cut_is_refused`, 2026-12-10 06:19 | a rerun |
| EW18 | E1W's layouts are E1F's but for the seed and the order | MEASURED | `test_ew_card_e1w_each_form_is_e1fs_layout_with_e1ws_seed_and_the_order_2_first`, 2026-12-10 06:19 | a rerun |
| EW19 | On v1.0's learner, EW's loop is E2K's and the model's on the small plan, 90 operations taken | MEASURED | `test_ew_card_the_loop_on_v10s_learner_is_e2ks_loop_and_the_models_run`, 2026-12-10 06:19; `tests/test_ew_card.py` 11 passed in 3.98 s | a rerun |
| EW20 | The order and the run loop, the verdict's lines, R1 to R10 | DECISION | the lead's ruling, 06:04, in the round's folder | the lead deciding otherwise |
| EW21 | v1.0's sets: a second pass in the full run, held equal to the sets from D; from D in the short form | DECISION | the lead's ruling, received by 06:38, the coordinator's message to EW | the lead deciding otherwise |
| EW22 | On a card, an operation placed at next index 0 landed at 441 to 891 (round 9's E2K card day) and at 296 to 711 (LRN-C's), never at 0 | READ | docs/studies/e2k-card/full and short, compare-output.txt line 2; docs/studies/learn-card/compare-output.txt | another card day |
| EW23 | On the stand-in through host.run_case, an operation placed at 0 lands at the stand-in's stride: [37, 37], [64, 64] and [1, 1] at strides 37, 64 and 1 | MEASURED | LRN-C's flow case, 2026-12-10 07:18:54 (EW's scratch, `first_bracket.py`) | a rerun |
| EW24 | The order's window [0, the end of the first update's window] holds each landing of EW22 and EW23 in all 7 of EW's learner scripts, by E2C's `ops_lines`; the first form, [0, 0], fails it | MEASURED | `test_ew_card_the_orders_window_holds_where_a_card_and_the_stand_in_land_an_operation_placed_at_0`, 42 landings, 2026-12-10 07:20:31; the first form planted in memory, seen 07:20:53 (EW's scratch, `old_window.py`) | a rerun |
| EW25 | C13: each box script is its parent's line for line but for five lines; each of 29 refusal clauses planted alone, 17 in E2W's script and 12 in E1W's, is a difference the test does not name | MEASURED | `tests/test_ew_box.py`, with `tests/test_ew_card.py` 52 passed in 8.13 s, 2026-12-10 07:40:53 | a rerun; a change to either parent |
| EW26 | LRN-W's law at order 2 is refused WHITEN_LAW from N label-0 windows of E2K's colour alone with probability 0.331 at N 4, 0.277 at 8, 0.190 at 16, 0.102 at 32, 0.0060 +- 0.0017 at 128 (t = 12 in the stated forms) and 0 of 2,000 at 256 (t = 13) | ESTIMATE | a float simulation, not the learner's integers: 2,000 draws at each N of independent 64-frame windows of the stationary law, the per-lag sums, Levinson refused where a reflection coefficient reaches 1, the law rounded to 2^-24 and held to the triangle (EW's scratch, `whiten_law_risk.py`, 2026-12-10 07:53:30) | the full run's own updates; the learner's integers on more draws |
| EW27 | An unmade update on the curve is an entry "no set, WHITEN_LAW" that the judge prints; V1 to V5 read t = 43 alone, and an unmade t = 43 fails V4 by name; a figure over the curve says how many points were unmade. A form with an unmade update has no card day, and is replanned if the full run shows one. The small card plans take 16 trials a block | DECISION | the coordinator's words, received at 07:55 and after it, in the round's folder | the lead deciding otherwise |
| EW28 | On LRN-W's learner, at 16 trials a block on the stand-in, each stage's two small forms PASS, every run IDENTICAL. C11: DIFFERENT at record 2432 (E2W) and 1408 (E1W), each a commit, as predicted. C4 on the card: DIFFERENT at record 10624, `lrn_count0` 519 where the model's is 520. C14 on a run: the update at t = 12 unmade, every other update the run's, the training stretch 0 records off the store's sets and 2,048 off the last sets made, the judge's lines the run's but for the curve's head, the point and V1's reasons one fewer, and `expect` refused SCRIPT_WINDOW. C1, C7 and C8 on the short form: V4 FAILED, -13.94, -7.39 and -11.12 se, where the named set's own V4 HELD at -0.55 | MEASURED | the parcel's tests, 183 passed in 178.86 s, 2026-12-10 08:13:23 to 08:16:24 (EW's scratch, `wt_all2.out`) | a rerun; a change to LRN-W's learner |
| EW29 | The parcel's tests take 172.98 s alone in one process, 183 tests. The slowest are E2W's short form (34.73 s), the E2W card days' two setups (17.34 s and 13.06 s) and E1W's short form (13.81 s). This is what `model-tests` grows by, BELIEVED: that stage runs every test in one pytest, and its own figure is the lead's gate | MEASURED | the parcel's tests with `--durations=40`, 2026-12-10 08:09:12 to 08:12:07 (EW's scratch, `wt_all.out`, one failure there fixed before EW28's run) | the gate's own `model-tests` time |
| EW30 | VEW's findings answered, on the stand-in's small days: C15 (E2W's `check_run`, its 12 reasons by 21 plants, every reason by its text but not every condition of each: the box's hashes 2 of their 4, the log neither missing nor with its PASS line before another, until EW32; each the run's own reason alone or with those named, and the day FAILs with the run's line among its failing lines; the order's two lines on each learn run; E1W's run's ending, both halves, and its flags; E2W's reads' line); each of E1's five terms of E1W's V1 a clause, alone failing V1 by its own line and taken out passing its case unseen; the key tuples held to the part's own keys; C1 holding the named set's own V4 HELD (-0.55 se) beside v1.0's set FAILED (-13.94 se). The parcel's tests: 225 passed in 310.72 s, on a desktop other work shared | MEASURED | the parcel's tests, `python -m pytest -q -p no:cacheprovider tests/test_ew_*.py`, 2026-12-10 12:40:07 to 12:45:23 (EW's scratch, `all_fix.out`) | a rerun; a change to `check_run`, `compare` or either judge |
| EW31 | VEW's edits made again, each one exact-string edit in a copy of the tree, the tests of its file that can see it run on it: 35 of 35 caught, none not applying. J1 to J6 (E1's terms and E1W's instruments in `judge_e1w`); W1, W1b, W2, W2a, W2b, W10, W12 (E1W's `compare`, its keys, its control); CR1 to CR15 (each `why.append` of `check_run`, and VEW's three whole clauses, the guard's, the flags' and the run ended's); W3a to W3e (each failing line of E2W's `compare`); W9 and W11 (E2W's key tuples) | MEASURED | EW's scratch `vew_edits.py`, in four runs from 2026-12-10 12:03:24 to 12:39:51 (`vew_all.out`) | an edit not on the list; a CAUGHT that a later change to the tests loses |
| EW32 | VEW2's findings answered, on the stand-in's small days. C15 plants E2W's `check_run` by condition, 35 plants (limit 9); E1W reads its log's last line, as E2W does, and plants its log three ways. VEW2's edits, made again in EW's form: M5, M6, M12, M15 (E2W) and M15 in E1W's old form each CAUGHT, by the plant of its condition; M10 and M11 NOT CAUGHT, on the whole E2W card test (53 passed each), as limit 9 says, the premise of its argument held on both small days (13 and 57 recordings of the listing, each the models' runs' read back; the flags among theirs). The parcel's tests: 242 passed in 275.73 s, on a desktop other work shared | MEASURED | EW's scratch `vew_edits.py`, 2026-12-10 13:03:48 to 13:10:26 (`vew2_m.out`) and 13:10:42 to 13:14:24 (`vew2_whole.out`); the parcel's tests, 13:10:45 to 13:15:23 (`all_fix2.out`) | a rerun; a change to `check_run` or `compare` |
| EW33 | *The lead's, round 10's close.* v1.1's card day, 2026-12-15, on `img-v11a` (d12f8e5, s16x1, DATA_CLK 100 MHz), from the host tree and cases at 4f2a80f: D9, E1W short and full by `hw/ew/box_e1w.sh`, 09:19:53 to 09:23:26, 3 and 8 runs IDENTICAL, the set solved from the card's score words the model's named set at all 64 taps, s-moved SEEN at record 139,264, PASS both; D10, E2W short and full by `hw/ew/box_e2w.sh`, 09:26:34 to 09:30:23, 4 and 7 runs IDENTICAL, the probe solving `named-short.blob`, `named-full.blob` and `named0-full.blob` at all 64 taps, s-changed SEEN at record 100,016, PASS both; each judge's output on the software part byte for byte. No fault was planted on the card's records | READ | [CARD-v11.md](../studies/CARD-v11.md), D9, D10, RV11 and RV14; the round's ledger, `lead.md`, 2026-12-15 09:32; the day logs under [r10-records/e1w/](../studies/r10-records/e1w/) and [r10-records/e2w/](../studies/r10-records/e2w/) | the record with another line |
