# Stage E3 cast for the whitening learner, on the card: the host's side

Round 10, parcel E3W. The card form of [E3W](../model/e3w.md), ruled self-contained, 48 runs (A5, the lead's ruling of 2026-12-10 06:14). **State:** LRN-W's model is merged into E3W's tree, and RTL-W's learner into r10 (READ, `git log r10`); there is **no image yet**. The cut is built and tested ([`hw/e3w/cut.py`](../../hw/e3w/cut.py), `tests/test_e3w_cut.py`). The cases, the model's expectations, the box's script and the judge are E3W's part 2, which is committed after EW's host call reaches E3W's tree through r10.

The card's result, when there is one, is **bit identity on one card, in s16x1, at its image's own clock**: every record of every run the model's. Its readings are the software's read again from the card's records, and add nothing to what software said about sensitivity.

## 1. Where things are

| file | what it does | state |
|---|---|---|
| `vectors/e3w/rule.json` | the learner run's E, c and H, the gap, the pieces, the 48 runs | committed |
| `hw/e3w/cut.py`, `hw/e3w/errors.py` | each station's stream, schedule, pieces, replay lists, read places, runs and sizes; the refusals by name | built |
| `tests/test_e3w_cut.py` | the cut held to the rule and to E3S's committed injection sets; the sizes to the byte; 25 refusals planted, each check alone, each held to its name and its reason | built |
| `hw/e3w/e3w.py` | `cases`, `expect`, `compare` and `short`, on E2K's pattern (`hw/e2k/e2k.py`), with its own loop for the script operation "order" (EW's note: `hw/e2k`'s `model_run` and `hw/lrnc`'s `run_script` do not know it) | part 2: waits for EW's host call through r10 |
| `hw/e3w/box_e3w.sh` | the box's day, on E3C's and E2K's pattern | waits for the cases |

## 2. The cut

Each station's stream is E3S's kept blocks in this order: training blocks 96 to 127, calibration block 15 (the gap), held-out blocks 0 to 399, 433 recordings of 65,536 frames. E = 2,097,152, c = 2,105,344, H = 2,162,688. Every bound is a recording's first frame, and every piece is at most `most_frames`, 7,894,923 frames under s16x1 (`hw/e3c/cut.py`, READ).

| run | frames | recordings | set, epoch | truth records | records, 21 bytes each |
|---|---|---|---|---|---|
| w-learner, the named order | 7,864,320 | 120: training 96 to 127, calibration 15, held-out 0 to 86 | blank, 0; the order, the update at E, the commit at c; the named set from c, 1 | 38,656 | 165,150,720, kept |
| v-learner, order 0 | 7,864,320 | the same | the same at order 0 | 38,656 | 165,150,720, kept |
| w-p1, w-p2, w-p3 | 6,815,744; 6,815,744; 6,881,280 | held-out 87 to 190, 191 to 294, 295 to 399 | the named set, host-loaded, 1 | 26,624; 26,624; 26,880 | 143,130,624; 143,130,624; 144,506,880, removed once IDENTICAL |
| v-p1, v-p2, v-p3 | the same | the same | v1.0's set, host-loaded, 1 | the same | the same, removed |
| m-p0 to m-p3 | 5,701,632; then as p1 to p3 | held-out 0 to 86; then as above | the matched filter, 0 | 22,272; then as above | 119,734,272; then as above, removed |

- **12 runs a station, 48 in all.** The learner's piece fits with 30,603 frames to spare.
- **The fabric's own committed set scores 89,088 of each learner's 409,600 held-out reads** in its own run; the rest are under host-loaded sets that the probe shows are the fabric's (E1F's arrangement, `docs/model/e1f.md`).
- Each piece's schedule is the stream's truth records in it, moved to its first frame; put back, the learner's piece and p1 to p3 give the stream's records, and p0 to p3 its held-out ones (PIECE_SET otherwise). Its replay list is the recordings that tile it, in order.
- **The stop line does not apply.** It would only if the named training were 128 blocks: 8,388,608 frames against a segment's 7,894,923.

## 3. The steps, and whose each is

All the lead's, as E2K's were:
1. **On the desktop:** the software parts (`--full`, the parts the card is judged against); `hw/e3w/e3w.py cases`; then `expect`, the model over every frame of every run. `expect` is an ESTIMATE of about 330 M frames, 1.5 to 3 hours of one core.
2. **On the box:** `hw/e3w/box_e3w.sh`, started detached; its own booking read by each line's first field (trap 36); /data checked before any run; the runs in order, with keep after each; the first run that is not IDENTICAL stops the day; the run folder's name read from the box (trap 37).
3. **On the desktop, after the copy back and its CHECKED line:** `compare`.

## 4. What the box keeps

| what | size | basis |
|---|---|---|
| the learner runs' records, 8 runs | 1,321,205,760 bytes | COMPUTED |
| the largest host-loaded run's, held until keep finds it IDENTICAL | 144,506,880 bytes | COMPUTED |
| traces, 48 runs at E3C's 15 MB a run | 720,000,000 bytes | ESTIMATE |
| the recordings, 4 x 433 | 227,113,696 bytes | COMPUTED |
| **the script's /data floor:** 5 GB + 5/4 of the above, the arithmetic held to the byte (`tests/test_e3w_cut.py`) | **8,016,032,920 bytes** | ESTIMATE |

Everything is copied back, checked by SHA-256 and removed from the box within the day (trap 25). The box's time is an ESTIMATE of about 20 minutes: E3C's 21 s a run, READ, times 48, plus keep.

## 5. The judge's lines

E2K's, renamed. *Each waits for `hw/e3w/e3w.py`.*
- `== E3W RUN <run>`: IDENTICAL, or the first differing record, with its field and values.
- Each learner operation, the order among them, and the registers at the end (LRN-W's order and refusal fields).
- `== E3W PROBE <learner run>`: the set solved from the card's own score words, rank 64, exact on the 57,344 probe records. At order 0 that set must be E3S's coefficients.
- `== E3W READS <model>`: every read is the statistics' read of the continuous held-out stretch (THE PREMISE).
- `== E3W CONTROL s-changed`: one held-out sample in a host-loaded piece moved by one, its hash made again; the first differing record predicted by the model before any card run, and SEEN there.
- `== E3W PART` and `== E3W JUDGE`: the experiment's `evaluate` and judge on the card's reads, the software's count for count and byte for byte.
- `== E3W VERDICT: PASS`, or FAIL.

## 6. What waits, and for what

- **W3, the update's length in the fabric: settled by the definition** (the lead, 06:40). An update named at u is finished at u + `update_frames`, 256 frames (`spec/undertone.toml`, [learn]; `docs/rtl/learn.md`, section 2.4), at every order; until then a commit is refused UPDATE_UNFINISHED. c = E + 8,192 is far past it. Meeting that inside T1's spare is RTL-W's requirement, and RTL-W's measured clocks are its evidence when they come.
- **W7, the stand-in that whitens, and EW's host call for the order.** The card's small plan and short form run on the stand-in before the image exists.
- **W8, the image:** v1.1's s16x1, and its clock, read from the image. RTL-W is merged into r10; no image is built yet.

## 7. Limits

1. **What the cut cannot see:** whether a record is the model's (that is the comparison's); the samples the card reads, which never come back; whether the fabric meets the definition's 256 frames for an update (W3: RTL-W's measurement, and the card's own operation lines).
2. **The sizes of traces are an ESTIMATE,** E3C's figure for its pieces.
3. **On the card, bit identity only:** the readings are the software's, read again.

## 8. Register

| # | claim | basis | source or command | falsified by |
|---|---|---|---|---|
| H1 | the learner's piece is 7,864,320 frames and every piece fits one segment beside its replay | COMPUTED | `tests/test_e3w_cut.py` | a run of the cut that refuses PIECE_LENGTH |
| H2 | one segment holds 7,894,923 frames beside a replay under s16x1 | READ | `hw/e3c/cut.py`, `most_frames` | another figure from that function |
| H3 | the box needs 8,016,032,920 bytes free on /data for the day: the traces an ESTIMATE, the arithmetic held to the byte | ESTIMATE | `hw/e3w/cut.py`, `sizes`; `tests/test_e3w_cut.py` | the box's own `df` across the day |
| H4 | the box's time is about 20 minutes for 48 runs | ESTIMATE | E3C's 21 s a run (`docs/host/e3c.md`) | the day's own log |
| H5 | 48 runs, self-contained, the order-0 learner run among them | DECISION | the lead's ruling of 2026-12-10 06:14 (A5) | another ruling |
