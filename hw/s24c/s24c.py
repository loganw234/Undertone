"""s24x3's cases for the card, the model's expectations, and the judge. Round 9, parcel S24C; docs/host/s24c.md.

    python hw/s24c/s24c.py cases  <folder> [--scale card|short]   the cases' inputs (the desktop)
    python hw/s24c/s24c.py expect <folder> first|replay|lrnc [<case>]   the model's expectations, one process a part
    python hw/s24c/s24c.py seal   <folder>                        order.txt with each run's want-hash; box.sha256
    python hw/s24c/s24c.py pack   <folder> <tar>                  the files the box needs, and nothing of the model's
    python hw/s24c/s24c.py judge  <folder> <runs>                 the day's runs against the model's, the verdict
    python hw/s24c/s24c.py short  <folder>                        the whole day at the short scale, the stand-ins
                                                                  in the card's place (the first size's)

Every card day before round 9 was s16x1, and each of its scripts fixes that profile. These are the s24x3 image's
cases (the lead's ruling of 2026-12-07 07:39 on S24C's design of 07:37), all of one stream's kind:
  - THE MATCHED FILTER is e0's at gains (3, -2, 1), 64 taps: one filter of three rows. Distinct gains, one negative,
    so an exchange of channels or a lost sign changes the scores.
  - SIGMA 3579/1, the largest integer sigma whose noise table fits max_noise_table (its largest magnitude 32,767):
    the table loaded at its capability, which no earlier card day did (each loaded sigma 1477/1's, 13,523 entries).
  - THE AMPLITUDE CYCLE, the truth records in turn: e0 1/1, e0 17227/2, e0 -17227/2, e1 13777/2, e0 3/7. 17227/2 and
    13777/2 are the largest half-integers whose pulse, with the table's largest noise, stays inside the profile
    (8,387,862 and 8,388,517 against 8,388,607); the halves tie under rounding half to even. They carry the
    stream past 16 bits: the source's own samples never pass 32,767.

THE CASES, in three blocks under <folder>:
  first/   first light's layout (hw/card/card.py's), seed 2026112302, a truth record every 128 frames from 64, one
           fewer than the stream has spans, all written before the start:
             e0_1477      the matched filter on sigma 1477/1's table, e0 at 1/1: only the profile changed from round
                          3's first light; the day's short case
             e0           the matched filter, sigma 3579/1, the cycle
             e0_flip      the control: e0's blob with bit 12 of channel 2's largest coefficient flipped. Its run must
                          DIFFER from e0's expectation at the record the model predicts and EQUAL its own
             e0_swap      e0, then a swap to the matched filter written backwards at 65,536 after 8,192 (scaled)
             hidden       a seeded shape at the build's maxima: K filters of T taps, one row each, reading channels 2,
                          0, 1, 2, ...; H units; pool 3; abs and abs; the two shifts by card.py's rule on 2,048 frames
             hidden_swap  hidden, then other weights of its shape at 98,304 after 8,192 (scaled)
  replay/  R recordings of L frames (64 of 16,385 on the card: 9 bytes past a slot each, so the joins fall at every
           byte of a beat), the model's noise at sigma 3579/1 with e0 pulses written in before the writing, one every
           256 frames from 0 at amplitudes n/2 run over -17,227..17,227 (never 0): refused, TOP_BYTE, unless each
           channel's samples take all 256 values of their top byte. The fabric's truth is the cycle every 256
           frames from 128. replay_order, its control, is the same recordings with the first two exchanged.
  lrnc/    LRN-C's four cases, hw/lrnc/lrnc.py's `case` at M (2^20 on the card): its layout, script, indexes and
           seeds, with the profile, sigma, the schedule's pulses and amplitudes (the cycle) and the two blobs changed,
           laid out as `lrnc.cases` lays them, so that `lrnc.expect`, `lrnc.compare` and its stand-in take them.
Each case folder has its run's arguments for host.run_case (argv.txt, one a line, @C@ for the cases' folder); the box
adds --xclbin, --shim, --out and --polls (hw/s24c/box_s24c.sh).

THE EXPECTATION IS ALWAYS THE MODEL'S, made from the case's own files: first light's by model.detector.Core on
model.inject.inject's stream (a swap a shadow write and a commit before the first frame, card.py's account); the
replay's by model.source.Replay of the recordings in the list's order; LRN-C's by `lrnc.expect`.

THE JUDGE prints a line for each run and `== S24C CARD VERDICT: PASS` or `FAIL: <the first failure>`, and exits 0
on PASS alone. See `judge`.

Refusals are hw.s24c.errors.S24CRefusal, by name: CASES_EXIST, CAPS, SEGMENT, TOP_BYTE, NOT_SEALED, STALE; and
LRN-C's own (hw/lrnc/errors.py) from its expectation, unchanged.

Desktop only: it imports the model. Nothing the box runs imports it.

WHAT IT CANNOT SEE: what the box makes of the arguments it writes (the stand-ins run them here); the card's own
reading of a table, a blob or a recording, but by the records that come back.
"""
import argparse
import contextlib
import hashlib
import io
import json
import os
import random
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from spec import constants as C                       # noqa: E402
from model import inject, records as MR, source, weights   # noqa: E402
from model.detector import Core                       # noqa: E402
from model.refusal import Refusal                     # noqa: E402
from hw.s24c.errors import S24CRefusal                # noqa: E402
from hw.lrnc.errors import LrncRefusal                # noqa: E402
from learn import handover                            # noqa: E402

from host import blob as HB                           # noqa: E402
from host import library as L                         # noqa: E402

from hw.e0c import pieces                             # noqa: E402
from hw.lrnc import lrnc                              # noqa: E402

PROFILE = "s24x3"
PROF = C.PROFILES[PROFILE]
GAINS = (3, -2, 1)
SIGMA = (3579, 1)
SIGMA_EARLIER = (1477, 1)
SEED = 2026112302                     # first light's (hw/card/card.py)
REPLAY_SEED = 2026120711
SPACING, FIRST = 128, 64
E0 = tuple(C.PULSES["e0"])
LARGEST_NUM = 17227
CYCLE = (("e0", 1, 1), ("e0", LARGEST_NUM, 2), ("e0", -LARGEST_NUM, 2), ("e1", 13777, 2), ("e0", 3, 7))
FLIP = (0, 2, 12)                     # filter, channel, bit: at that row's first tap of the largest magnitude
SHAPE_SEED, SWAP_SEED = 20261124, 20261125
READS = (2, 0, 1)                     # hidden filter k reads channel READS[k % 3]
POOL_HIDDEN = 3
PROBE = 2048
ABS = C.RECTIFIERS["abs"]
OVERFLOW = 1 << C.FLAGS["overflow"]
BLOCK = 1 << 16
RECORD_BYTES = pieces.RECORD_BYTES
FRAME_BYTES = (PROF["sample_bits"] + 7) // 8 * PROF["channels"]
BAKED_SPACING, FABRIC_PHASE = 256, 128
BOX_NEEDS_BYTES = 12 * (1 << 30) + 2 * 10 ** 9       # the lead's floor kept at 07:17 and the day's bytes (Q6)
CAPS_FILE = os.path.join(HERE, "caps-s24x3.json")
MOST_FRAMES = pieces.MOST_FRAMES                      # one segment: 8,388,484
MOST_BESIDE_REPLAY = (pieces.SEGMENT_BYTES - pieces.GUARD - L.REPLAY_GUARD) // (pieces.SLOT + FRAME_BYTES)

SCALES = {
    "card": {"first": 1 << 17, "earlier": 1 << 14, "m": 1 << 20, "recordings": 64, "each": 16385},
    # 16 x 4,097: the fewest frames, in steps of a power of two plus one, at which the baked pulses alone reach all 256
    # values of each channel's top byte (16 x 1,025 reached 236, 16 x 2,049 254: the parcel's count, 2026-12-07)
    "short": {"first": 1 << 12, "earlier": 1 << 10, "m": 2048, "recordings": 16, "each": 4097},
}
FIRST_CASES = ("e0_1477", "e0", "e0_flip", "e0_swap", "hidden", "hidden_swap")
REPLAY_CASES = ("replay", "replay_order")
DAY = tuple(("first/" + n, n) for n in FIRST_CASES) + tuple(("replay/" + n, n) for n in REPLAY_CASES) + \
    tuple(("lrnc/" + case, run) for run, case in lrnc.RUNS)
EXPECTED_FILES = ("expected.bin", "expected.json")


# ---------------------------------------------------------------------------------------------------- files

def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, value):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=1)
        f.write("\n")


def read_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def write_bytes(path, data):
    with open(path, "wb") as f:
        f.write(data)


def write_lines(path, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for line in lines:
            f.write("%s\n" % line)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_caps(path=CAPS_FILE):
    want = read_json(path)
    if want.get("profile") != PROFILE:
        raise S24CRefusal("CAPS", "the caps file is of %r, not %s" % (want.get("profile"), PROFILE))
    caps = want["caps"]
    if (caps["cap_sample_bits"], caps["cap_channels"]) != (PROF["sample_bits"], PROF["channels"]):
        raise S24CRefusal("CAPS", "the caps file's sample bits and channels are not %s's" % PROFILE)
    return caps


def identity_of(caps):
    return {"profile": PROFILE, "caps": caps}


def fits(blob, caps, what):
    """By refusal: a blob the image (as the caps say it is) would take."""
    try:
        HB.against(HB.read(blob), identity_of(caps))
    except Refusal as e:
        raise S24CRefusal("CAPS", "%s: the build would refuse it, %s: %s" % (what, e.name, e.detail))


# ---------------------------------------------------------------------------------------------------- the stream

def cycle_schedule(frames, first=FIRST, spacing=SPACING):
    n = frames // spacing - 1
    out = []
    for i in range(n):
        p, a, d = CYCLE[i % len(CYCLE)]
        out.append({"index": first + spacing * i, "pulse_id": C.PULSE_IDS[p], "amplitude_num": a, "amplitude_den": d})
    return out


def plain_schedule(frames):
    return [{"index": FIRST + SPACING * i, "pulse_id": C.PULSE_IDS["e0"], "amplitude_num": 1, "amplitude_den": 1}
            for i in range(frames // SPACING - 1)]


def scored(blob, frames_in, schedule, frames, epoch=0, swap=None):
    """The model's records of a stream, one at a time (dicts): the injector over `frames_in`, one core at `epoch`, and
    a swap (blob, at) written and committed before the first frame, card.py's account."""
    injected, _truth = inject.inject(PROFILE, frames_in, schedule, frames)
    core = Core(blob, epoch)
    if swap is not None:
        core.write_shadow(swap[0])
        core.commit(swap[1])
    for frame in injected:
        yield core.step(frame)


def packed(recs):
    return b"".join(MR.pack("score", r) for r in recs)


def noise(seed, sigma, frames):
    return source.Noise(PROFILE, seed, sigma[0], sigma[1], frames)


_TABLES = {}


def table_of(sigma):
    """The noise table the library writes for `sigma` (model.source's, whole: the library hands over all but its
    last entry). Made once a process."""
    sigma = tuple(sigma)
    if sigma not in _TABLES:
        _TABLES[sigma] = tuple(noise(0, sigma, 0).table)
    return list(_TABLES[sigma])


def first_difference(a, b):
    """The first record at which two records files differ, or None; a shorter file differs at its end."""
    n = min(len(a), len(b)) // RECORD_BYTES
    size = BLOCK * RECORD_BYTES
    for at in range(0, n * RECORD_BYTES, size):
        if a[at:at + size] != b[at:at + size]:
            for r in range(at // RECORD_BYTES, min(n, (at + size) // RECORD_BYTES)):
                if a[r * RECORD_BYTES:(r + 1) * RECORD_BYTES] != b[r * RECORD_BYTES:(r + 1) * RECORD_BYTES]:
                    return r
    return None if len(a) == len(b) else n


def expected_of(data):
    whole, blocks = pieces.block_hashes(data, BLOCK)
    return {"records": len(data) // RECORD_BYTES, "sha256": whole, "block": BLOCK, "blocks": blocks}


# ---------------------------------------------------------------------------------------------------- blobs

def matched():
    return weights.matched_filter(PROFILE, E0, GAINS)


def backwards():
    return weights.matched_filter(PROFILE, tuple(reversed(E0)), GAINS)


def flipped(blob, where=FLIP):
    """`blob` with bit `bit` of filter k, channel c's first tap of the largest magnitude flipped, as an 18-bit two's
    complement word: (blob, {"filter", "channel", "tap", "bit", "before", "after"})."""
    k, ch, bit = where
    config = weights.unpack(blob)
    rows = [dict((c, list(row)) for c, row in f.items()) for f in config["filters"]]
    row = rows[k][ch]
    tap = max(range(len(row)), key=lambda m: (abs(row[m]), -m))
    v = row[tap]
    w = v ^ (1 << bit)
    if w > C.COEFF_MAX:
        w -= 1 << C.COEFF_BITS
    row[tap] = w
    out = weights.pack(PROFILE, rows, list(config["head"]), config["rectifier"], config["pool"], config["score_shift"])
    return out, {"filter": k, "channel": ch, "tap": tap, "bit": bit, "before": v, "after": w}


def hidden_parts(rng, caps):
    """A seeded shape at the build's maxima: cap_filters filters of cap_taps taps, one row each, reading channels
    2, 0, 1, 2, ...; cap_hidden units. Refused, CAPS, when the build has fewer rows than filters or a pool under 3."""
    k, t, h = caps["cap_filters"], caps["cap_taps"], caps["cap_hidden"]
    if k > caps["cap_rows"] or caps["cap_pool"] < POOL_HIDDEN or h < 1:
        raise S24CRefusal("CAPS", "the hidden case wants a row a filter (%d of %d rows), a pool of %d (%d) and a hidden "
                      "unit (%d)" % (k, caps["cap_rows"], POOL_HIDDEN, caps["cap_pool"], h))
    filters = [{READS[i % len(READS)]: [rng.randint(C.COEFF_MIN, C.COEFF_MAX) for _ in range(t)]} for i in range(k)]
    units = [[rng.randint(C.COEFF_MIN, C.COEFF_MAX) for _ in range(k)] for _ in range(h)]
    head = [rng.randint(C.COEFF_MIN, C.COEFF_MAX) for _ in range(h)]
    return filters, units, head


def hidden_blob(parts, hidden_shift, score_shift):
    filters, units, head = parts
    return weights.pack(PROFILE, filters, head, ABS, POOL_HIDDEN, score_shift, units, hidden_shift, ABS)


def overflowed(blob, probe=PROBE):
    sched = cycle_schedule(probe)
    return sum(1 for r in scored(blob, noise(SEED, SIGMA, probe), sched, probe) if r["flags"] & OVERFLOW)


def choose_shifts(parts, probe=PROBE):
    """card.py's rule: the smallest hidden shift, then the smallest score shift, that keep the model's run of the first
    `probe` frames free of the overflow flag. A DECISION, not a result."""
    hidden_shift = next(h for h in range(C.MAX_HIDDEN_SHIFT + 1)
                        if overflowed(hidden_blob(parts, h, C.MAX_SCORE_SHIFT), probe) == 0)
    score_shift = next(s for s in range(C.MAX_SCORE_SHIFT + 1)
                       if overflowed(hidden_blob(parts, hidden_shift, s), probe) == 0)
    return hidden_shift, score_shift


# ---------------------------------------------------------------------------------------------------- the cases

def argv_lines(case_rel, case, extra=()):
    at = "@C@/" + case_rel + "/"
    lines = ["--blob", at + "case.blob", "--table", at + "table.json", "--seed", str(case["seed"]),
             "--frames", str(case["frames"]), "--schedule", at + "schedule.json", "--epoch", str(case.get("epoch", 0))]
    return lines + list(extra)


def _first_case(folder, name, blob, sigma, frames, schedule, extra, swap_blob=None):
    rel = "first/" + name
    d = os.path.join(folder, rel)
    os.makedirs(d)
    write_bytes(os.path.join(d, "case.blob"), blob)
    write_json(os.path.join(d, "table.json"), table_of(sigma))
    write_json(os.path.join(d, "schedule.json"), schedule)
    case = dict({"kind": "first", "case": name, "profile": PROFILE, "frames": frames, "seed": SEED,
                 "sigma": list(sigma), "epoch": 0, "truth_records": len(schedule), "blob_sha256": sha(blob),
                 "spec_sha256": C.SPEC_SHA256}, **extra)
    more = []
    if swap_blob is not None:
        write_bytes(os.path.join(d, "swap.blob"), swap_blob)
        case["swap_blob_sha256"] = sha(swap_blob)
        more = ["--swap-blob", "@C@/" + rel + "/swap.blob", "--swap-at", str(case["swap_at"]),
                "--swap-after", str(case["swap_after"])]
    write_json(os.path.join(d, "case.json"), case)
    write_lines(os.path.join(d, "argv.txt"), argv_lines(rel, case, more))
    return case


def first_cases(folder, scale, caps):
    frames, earlier = scale["first"], scale["earlier"]
    for f in (frames, earlier):
        if f > MOST_FRAMES:
            raise S24CRefusal("SEGMENT", "%d frames; one segment holds %d" % (f, MOST_FRAMES))
    if len(cycle_schedule(frames)) > C.MAX_INJECT_PENDING:
        raise S24CRefusal("SEGMENT", "first light's truth records are each written before the start: at most %d"
                      % C.MAX_INJECT_PENDING)
    e0 = matched()
    fits(e0, caps, "e0's matched filter")
    _first_case(folder, "e0_1477", e0, SIGMA_EARLIER, earlier, plain_schedule(earlier),
                {"blob": "e0's matched filter, gains (3, -2, 1)", "why": "the short case: only the profile changed "
                 "from round 3's first light, on sigma 1477/1's table"})
    sched = cycle_schedule(frames)
    _first_case(folder, "e0", e0, SIGMA, frames, sched, {"blob": "e0's matched filter, gains (3, -2, 1)"})
    flip, where = flipped(e0)
    _first_case(folder, "e0_flip", flip, SIGMA, frames, sched,
                {"blob": "e0's matched filter with filter %(filter)d channel %(channel)d tap %(tap)d bit %(bit)d "
                 "flipped: %(before)d to %(after)d" % where, "flip": where, "control_of": "first/e0",
                 "expected_is": "the flipped blob's own run; the run must DIFFER from first/e0's at the predicted record"})
    at, after = 65536 * frames // (1 << 17), 8192 * frames // (1 << 17)
    back = backwards()
    fits(back, caps, "e0 written backwards")
    _first_case(folder, "e0_swap", e0, SIGMA, frames, sched,
                {"blob": "e0's matched filter", "swap_to": "e0's matched filter written backwards", "swap_at": at,
                 "swap_after": after}, swap_blob=back)
    parts = hidden_parts(random.Random(SHAPE_SEED), caps)
    hidden_shift, score_shift = choose_shifts(parts)
    hid = hidden_blob(parts, hidden_shift, score_shift)
    fits(hid, caps, "the hidden case")
    shape = {"hidden_shift": hidden_shift, "score_shift": score_shift, "filters": caps["cap_filters"],
             "taps": caps["cap_taps"], "hidden": caps["cap_hidden"],
             "reads": [READS[i % len(READS)] for i in range(caps["cap_filters"])]}
    _first_case(folder, "hidden", hid, SIGMA, frames, sched,
                dict({"blob": "seeded %d at the build's maxima, pool 3, abs and abs" % SHAPE_SEED}, **shape))
    other = hidden_blob(hidden_parts(random.Random(SWAP_SEED), caps), hidden_shift, score_shift)
    at, after = 98304 * frames // (1 << 17), 8192 * frames // (1 << 17)
    _first_case(folder, "hidden_swap", hid, SIGMA, frames, sched,
                dict({"blob": "the hidden case's", "swap_to": "seeded %d, the same shape and shifts" % SWAP_SEED,
                      "swap_at": at, "swap_after": after}, **shape), swap_blob=other)


def baked_schedule(total):
    """The pulses written into the recordings: e0 every 256 frames from 0, amplitude n/2, n run over -17,227..17,227
    in order, never 0."""
    k = total // BAKED_SPACING - 1
    out = []
    for i in range(k):
        n = -LARGEST_NUM + (2 * LARGEST_NUM * i) // max(1, k - 1)
        out.append({"index": BAKED_SPACING * i, "pulse_id": C.PULSE_IDS["e0"], "amplitude_num": n or 1,
                    "amplitude_den": 2})
    return out


def fabric_schedule(total):
    return cycle_schedule(total, first=FABRIC_PHASE, spacing=BAKED_SPACING)


def replay_cases(folder, scale, caps):
    count, each = scale["recordings"], scale["each"]
    total = count * each
    if total > MOST_BESIDE_REPLAY:
        raise S24CRefusal("SEGMENT", "%d frames; beside its replay one segment holds %d" % (total, MOST_BESIDE_REPLAY))
    rec_dir = os.path.join(folder, "replay", "recordings")
    os.makedirs(rec_dir)
    baked = baked_schedule(total)
    injected, _truth = inject.inject(PROFILE, noise(REPLAY_SEED, SIGMA, total), baked, total)
    tops = [set() for _ in range(PROF["channels"])]
    listed = []
    for r in range(count):
        frames = [next(injected) for _ in range(each)]
        for frame in frames:
            for c, x in enumerate(frame):
                tops[c].add((x & 0xFFFFFF) >> 16)
        name = "r%02d.und" % r
        data = source.recording(PROFILE, frames)
        write_bytes(os.path.join(rec_dir, name), data)
        listed.append({"file": name, "payload_sha256": sha(data[source.HEADER_BYTES:])})
    for _rest in injected:
        raise AssertionError("the stream is longer than its recordings")
    short = [(c, len(t)) for c, t in enumerate(tops) if len(t) != 256]
    if short:
        raise S24CRefusal("TOP_BYTE", "channel %d's samples take %d of the 256 values of their top byte" % short[0])
    e0 = matched()
    fits(e0, caps, "the replay's matched filter")
    fabric = fabric_schedule(total)
    order = {"replay": listed, "replay_order": [listed[1], listed[0]] + listed[2:]}
    for name in REPLAY_CASES:
        rel = "replay/" + name
        d = os.path.join(folder, rel)
        os.makedirs(d)
        write_bytes(os.path.join(d, "case.blob"), e0)
        write_json(os.path.join(d, "table.json"), table_of(SIGMA))
        write_json(os.path.join(d, "schedule.json"), fabric)
        write_json(os.path.join(d, "replay.json"), {"frames": total, "recordings": order[name]})
        case = {"kind": "replay", "case": name, "profile": PROFILE, "frames": total, "seed": REPLAY_SEED,
                "sigma": list(SIGMA), "epoch": 0, "truth_records": len(fabric), "blob_sha256": sha(e0),
                "recordings": count, "frames_each": each, "baked_pulses": len(baked),
                "blob": "e0's matched filter, gains (3, -2, 1)", "spec_sha256": C.SPEC_SHA256}
        if name == "replay_order":
            case.update(control_of="replay/replay", expected_is="its own list's run; the run must DIFFER from "
                        "replay/replay's at the predicted record")
        write_json(os.path.join(d, "case.json"), case)
        write_lines(os.path.join(d, "argv.txt"), argv_lines(rel, case, ["--replay", "@C@/" + rel + "/replay.json",
                                                                         "--recordings", "@C@/replay/recordings"]))


def lrnc_case(name, m):
    c = lrnc.case(name, m, "blank")
    c["profile"], c["sigma"] = PROFILE, list(SIGMA)
    for i, r in enumerate(c["schedule"]):
        p, a, d = CYCLE[i % len(CYCLE)]
        r.update(pulse_id=C.PULSE_IDS[p], amplitude_num=a, amplitude_den=d)
    return c


def lrnc_cases(folder, m, caps):
    """LRN-C's cases in `lrnc.cases`'s layout, with argv.txt beside each."""
    d0 = os.path.join(folder, "lrnc")
    os.makedirs(d0)
    blobs = {"blank.blob": handover.blank_blob(PROFILE, lrnc.TAPS), "matched.blob": matched()}
    for b, data in blobs.items():
        fits(data, caps, "LRN-C's " + b)
    table = None
    for name in lrnc.CASES:
        c = lrnc_case(name, m)
        if c["frames"] > MOST_FRAMES:
            raise S24CRefusal("SEGMENT", "%s: %d frames; one segment holds %d" % (name, c["frames"], MOST_FRAMES))
        d = os.path.join(d0, name)
        os.makedirs(d)
        info = dict((k, v) for k, v in c.items() if k not in ("schedule", "script"))
        info.update(kind="lrnc", spec_sha256=C.SPEC_SHA256)
        write_json(os.path.join(d, "case.json"), info)
        write_json(os.path.join(d, "schedule.json"), c["schedule"])
        write_json(os.path.join(d, "script.json"), c["script"])
        for b, data in blobs.items():
            write_bytes(os.path.join(d, b), data)
        rel = "lrnc/" + name
        write_lines(os.path.join(d, "argv.txt"), [
            "--blob", "@C@/%s/%s" % (rel, info["blob"]), "--table", "@C@/lrnc/table.json", "--seed", str(info["seed"]),
            "--frames", str(info["frames"]), "--schedule", "@C@/%s/schedule.json" % rel,
            "--learn", "@C@/%s/script.json" % rel, "--count-bits", str(info["count_bits"]),
            "--update-frames", str(info["update_frames"]), "--epoch", str(info["epoch"])])
        if table is None:
            table = table_of(SIGMA)
    write_json(os.path.join(d0, "table.json"), table)
    write_lines(os.path.join(d0, "order.txt"), ["%s %s" % (run, case) for run, case in lrnc.RUNS])


def cases(folder, scale_name="card", caps_path=CAPS_FILE):
    """Write the day's inputs under `folder`, which must not hold anything yet."""
    if os.path.exists(folder) and os.listdir(folder):
        raise S24CRefusal("CASES_EXIST", "%s already holds files" % folder)
    scale = SCALES[scale_name]
    caps = read_caps(caps_path)
    os.makedirs(folder, exist_ok=True)
    write_json(os.path.join(folder, "cases.json"), {
        "profile": PROFILE, "scale": scale_name, "spec_sha256": C.SPEC_SHA256, "box_needs_bytes": BOX_NEEDS_BYTES,
        "record_bytes": RECORD_BYTES, "caps": caps, "gains": list(GAINS), "sigma": list(SIGMA),
        "cycle": [list(x) for x in CYCLE], "sizes": scale})
    first_cases(folder, scale, caps)
    replay_cases(folder, scale, caps)
    lrnc_cases(folder, scale["m"], caps)
    return folder


# ---------------------------------------------------------------------------------------------------- expect

def first_expected_bytes(folder, rel):
    d = os.path.join(folder, rel)
    case = read_json(os.path.join(d, "case.json"))
    blob = read_bytes(os.path.join(d, "case.blob"))
    sched = read_json(os.path.join(d, "schedule.json"))
    swap = (read_bytes(os.path.join(d, "swap.blob")), case["swap_at"]) if "swap_at" in case else None
    sigma = tuple(case["sigma"])
    return packed(scored(blob, noise(case["seed"], sigma, case["frames"]), sched, case["frames"], case["epoch"], swap))


def replay_expected_bytes(folder, rel):
    d = os.path.join(folder, rel)
    case = read_json(os.path.join(d, "case.json"))
    listed = read_json(os.path.join(d, "replay.json"))
    frames = []
    for r in listed["recordings"]:
        frames.extend(source.Replay(PROFILE, os.path.join(folder, "replay", "recordings", r["file"])))
    if len(frames) != case["frames"] or listed["frames"] != case["frames"]:
        raise AssertionError("%s: the recordings hold %d frames; the case %d" % (rel, len(frames), case["frames"]))
    blob = read_bytes(os.path.join(d, "case.blob"))
    sched = read_json(os.path.join(d, "schedule.json"))
    return packed(scored(blob, iter(frames), sched, case["frames"], case["epoch"]))


def _expect_one(folder, rel, make, made=None):
    """One case's expectation; `made` keeps each case's model bytes for the call, so that a control's original is
    run once."""
    made = {} if made is None else made

    def run(r):
        if r not in made:
            made[r] = make(folder, r)
        return made[r]

    d = os.path.join(folder, rel)
    case = read_json(os.path.join(d, "case.json"))
    data = run(rel)
    out = expected_of(data)
    if "control_of" in case:
        other = run(case["control_of"])
        r = first_difference(data, other)
        if r is None:
            raise AssertionError("%s: the control's run is its original's: it shows nothing" % rel)
        out["first_difference"] = {"from": case["control_of"], "record": r}
    write_bytes(os.path.join(d, "expected.bin"), data)
    write_json(os.path.join(d, "expected.json"), out)
    return out


def expect(folder, part, name=None):
    made = {}
    if part == "first":
        names = [name] if name else list(FIRST_CASES)
        return [_expect_one(folder, "first/" + n, first_expected_bytes, made) for n in names]
    if part == "replay":
        names = [name] if name else list(REPLAY_CASES)
        return [_expect_one(folder, "replay/" + n, replay_expected_bytes, made) for n in names]
    if part == "lrnc":
        names = [name] if name else list(lrnc.CASES)
        return [lrnc.expect(os.path.join(folder, "lrnc"), n) for n in names]
    raise ValueError("first, replay or lrnc, not %r" % (part,))


# ---------------------------------------------------------------------------------------------------- seal, pack

def want_of(folder, rel):
    if rel.startswith("lrnc/"):
        path = os.path.join(folder, "lrnc", "expect", rel.split("/", 1)[1], "expected.json")
    else:
        path = os.path.join(folder, rel, "expected.json")
    if not os.path.exists(path):
        raise S24CRefusal("NOT_SEALED", "%s has no expectation yet (%s)" % (rel, path))
    return read_json(path)["sha256"]


def box_files(folder):
    """Every file the box needs, relative, sorted: everything but the model's expectations and box.sha256."""
    out = []
    for top, dirs, files in os.walk(folder):
        rel_top = os.path.relpath(top, folder).replace(os.sep, "/")
        if rel_top == "lrnc/expect" or rel_top.startswith("lrnc/expect/"):
            continue
        for f in files:
            rel = f if rel_top == "." else rel_top + "/" + f
            if f in EXPECTED_FILES or rel == "box.sha256":
                continue
            out.append(rel)
    return sorted(out)


def seal(folder):
    """order.txt, the day's runs in order, each `<run> <case folder> <the SHA-256 its records must have>`; then
    box.sha256, coreutils' form, of every file the box needs."""
    lines = ["%s %s %s" % (run, rel, want_of(folder, rel)) for rel, run in DAY]
    write_lines(os.path.join(folder, "order.txt"), lines)
    sums = ["%s  %s" % (sha(read_bytes(os.path.join(folder, *rel.split("/")))), rel) for rel in box_files(folder)]
    write_lines(os.path.join(folder, "box.sha256"), sums)
    return lines


def read_order(folder):
    path = os.path.join(folder, "order.txt")
    if not os.path.exists(path):
        raise S24CRefusal("NOT_SEALED", "%s has no order.txt: run seal after every expectation" % folder)
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                run, rel, want = line.split()
                out.append({"run": run, "case": rel, "want": want})
    return out


def pack(folder, tar_path):
    """A tar of the box's files under the folder's own name, box.sha256 among them."""
    name = os.path.basename(os.path.normpath(folder))
    files = box_files(folder) + ["box.sha256"]
    with tarfile.open(tar_path, "w") as t:
        for rel in files:
            t.add(os.path.join(folder, *rel.split("/")), arcname=name + "/" + rel, recursive=False)
    return files


# ---------------------------------------------------------------------------------------------------- the judge

def last_line(text):
    lines = [x for x in text.splitlines() if x.strip()]
    return lines[-1] if lines else ""


def spec_hashes(folder):
    out = [("cases.json", read_json(os.path.join(folder, "cases.json"))["spec_sha256"])]
    for top, _dirs, files in os.walk(folder):
        if "case.json" in files:
            out.append((os.path.relpath(top, folder).replace(os.sep, "/"),
                        read_json(os.path.join(top, "case.json"))["spec_sha256"]))
    return out


def _difference_text(first):
    if first is None:
        return "?"
    if "field" in first:
        return "record %d, %s: the card's %s, the model's %s" % (first["record"], first["field"], first["card"],
                                                                first["model"])
    return "record %d: %s" % (first["record"], first.get("why", ""))


def _compare(data, folder, rel):
    exp = read_json(os.path.join(folder, rel, "expected.json"))
    mine = read_bytes(os.path.join(folder, rel, "expected.bin"))
    return pieces.compare_blocks(data, exp, remake=lambda first, count: mine[first * RECORD_BYTES:
                                                                             (first + count) * RECORD_BYTES]), exp


def judge_run(folder, runs, r):
    """One run of first light's or the replay's: (lines, the first failure or None, what was found)."""
    run, rel = r["run"], r["case"]
    case = read_json(os.path.join(folder, rel, "case.json"))
    out = os.path.join(runs, run)
    try:
        data = read_bytes(os.path.join(out, "records.bin"))
        report = read_json(os.path.join(out, "report.json"))
        log_path = out.rstrip("/\\") + ".log"
        log = open(log_path, encoding="utf-8").read() if os.path.exists(log_path) else ""
    except (OSError, ValueError) as e:
        head = "== S24C RUN %s: NOT RUN or its files unreadable (%s)" % (run, e)
        return [head], head, {"files": str(e)}
    ident, exp = _compare(data, folder, rel)
    passed = last_line(log).startswith("PASS host.run_case")
    ran = report.get("run") if isinstance(report.get("run"), dict) else {}
    ended = ran.get("records") == case["frames"] and passed
    head = "== S24C RUN %s: %s" % (run, "IDENTICAL, %d records" % ident["records"] if ident["identical"] else
                                   "DIFFERENT: %d records of %d; %d blocks differ; first at %s"
                                   % (ident["records"], ident["expected_records"], ident["blocks_differ"],
                                      _difference_text(ident["first"])))
    failure = None
    if not ended:
        head += "; the run did not end with every record and its PASS line (%s)" % (
            report.get("refused") or report.get("deadline") or report.get("failed") or
            ("no PASS line" if not passed else "%s records" % ran.get("records")))
    if not (ident["identical"] and ended):
        failure = head
    sub = []
    found = {"identical": ident["identical"], "first": ident["first"], "ended": ended, "sha256": sha(data),
             "want": r["want"]}
    if "swap_at" in case:
        s = report.get("swap") if isinstance(report.get("swap"), dict) else {}
        good = s.get("next_index_before", -1) >= case["swap_after"] and \
            -1 < s.get("next_index_after", -1) < case["swap_at"]
        sub.append("swap: shadow begun at next_index %s (after %d), the commit taken by next_index %s (before %d): %s"
                   % (s.get("next_index_before"), case["swap_after"], s.get("next_index_after"), case["swap_at"],
                      "as asked" if good else "NOT AS ASKED"))
        found["swap"] = good
        if not good and failure is None:
            failure = "== S24C RUN %s: the swap not as asked" % run
    if "control_of" in case:
        other, _oexp = _compare(data, folder, case["control_of"])
        predicted = exp["first_difference"]["record"]
        got = other["first"]["record"] if other["first"] else None
        seen = ident["identical"] and not other["identical"] and got == predicted
        line = "== S24C CONTROL %s: %s: %s %s's first at %s, %s" % (
            run, "SEEN" if seen else "NOT SEEN", "its own model run's, and different from" if ident["identical"]
            else "NOT its own model run's; against", case["control_of"], _difference_text(other["first"]),
            "as predicted" if got == predicted else "where the model predicts record %d" % predicted)
        sub.append(line.replace("== ", "", 1))
        found["control"] = seen
        if not seen and failure is None:
            failure = line
    if case["kind"] == "replay":
        rep = report.get("replay") if isinstance(report.get("replay"), dict) else {}
        listed = read_json(os.path.join(folder, rel, "replay.json"))["recordings"]
        hashes = [x["payload_sha256"] for x in listed]
        checks = [("recordings", rep.get("recordings") == len(listed)), ("frames", rep.get("frames") == case["frames"]),
                  ("each payload read back its own", rep.get("read_back_sha256") == hashes),
                  ("the guard intact", rep.get("guard_intact") is True)]
        bad = [what for what, ok in checks if not ok]
        sub.append("replay: %d recordings, %s frames; %s; rpl_late %s (printed, not judged: a rate, not bit identity)"
                   % (len(listed), rep.get("frames"), "every check as the case's" if not bad else
                      "NOT: " + ", ".join(bad), rep.get("late")))
        found["replay"] = not bad
        if bad and failure is None:
            failure = "== S24C RUN %s: the replay's report: %s" % (run, ", ".join(bad))
    return [head] + ["   " + x for x in sub], failure, found


def judge(folder, runs, say=print):
    """The judge. Prints its lines and the verdict; writes <runs>/card-s24c.json; returns 0 on PASS, else 1."""
    stale = [(where, h) for where, h in spec_hashes(folder) if h != C.SPEC_SHA256]
    if stale:
        raise S24CRefusal("STALE", "%s was made under the definition %s, not the tree's %s" % (stale[0][0], stale[0][1][:16],
                                                                                         C.SPEC_SHA256[:16]))
    order = read_order(folder)
    lines, failed, found = [], [], {}
    shapes_log = os.path.join(runs, "shapes.log")
    text = open(shapes_log, encoding="utf-8").read() if os.path.exists(shapes_log) else ""
    ok = last_line(text).startswith("PASS s24c.shapes")
    lines.append("== S24C SHAPES: %s" % ("PASS" if ok else "FAIL: %s" % (last_line(text) or "no log")))
    found["shapes"] = ok
    if not ok:
        failed.append(lines[-1])
    for r in order:
        if r["case"].startswith("lrnc/"):
            continue
        got, failure, what = judge_run(folder, runs, r)
        lines += got
        found[r["run"]] = what
        if failure:
            failed.append(failure)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = lrnc.compare(os.path.join(folder, "lrnc"), runs)
    said = buf.getvalue().splitlines()
    lines += said
    ok = code == 0 and bool(said) and said[-1] == "== LRN-C CARD VERDICT: PASS"
    found["lrnc"] = ok
    if not ok:
        failed.append(said[-1] if said else "== LRN-C: no verdict")
    verdict = "PASS" if not failed else "FAIL"
    lines.append("== S24C CARD VERDICT: %s%s" % (verdict, "" if not failed else ": %s" % failed[0]))
    for line in lines:
        say(line)
    write_json(os.path.join(runs, "card-s24c.json"), {"verdict": verdict, "found": found, "failed": failed,
                                                      "spec_sha256": C.SPEC_SHA256})
    return 0 if verdict == "PASS" else 1


# ---------------------------------------------------------------------------------------------------- the day, stood in

def argv_of(folder, rel, out, polls):
    """host.run_case's arguments for one run, as the box gives them, the stand-in in the image's and shim's place."""
    with open(os.path.join(folder, rel, "argv.txt"), encoding="utf-8") as f:
        lines = [x.rstrip("\n") for x in f if x.strip()]
    case_root = os.path.abspath(folder).replace(os.sep, "/")
    return ["--xclbin", "stand-in", "--shim", "stand-in"] + [x.replace("@C@", case_root) for x in lines] + \
        ["--out", out, "--polls", str(polls)]


def box_run(folder, runs, r, card=None, polls=1000000):
    """One run of the order as hw/s24c/box_s24c.sh makes it: hw/e0c/run_piece.py and host.run_case, unchanged, its
    stdout into <runs>/<run>.log, the card a stand-in (`card`, or the case's own from hw/s24c/standin.py); then
    records.sha256 as coreutils writes it. Returns (run_case's exit code, whether the records are the want)."""
    from host import run_case
    from hw.e0c import run_piece
    from hw.s24c import standin
    out = os.path.join(runs, r["run"])
    made = card if card is not None else standin.card_for(folder, r["case"])
    kept = run_case.Backend
    run_case.Backend = lambda *a, **kw: made
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            code = run_piece.main(argv_of(folder, r["case"], out, polls))
    finally:
        run_case.Backend = kept
    write_lines(out.rstrip("/\\") + ".log", said.getvalue().splitlines())
    path = os.path.join(out, "records.bin")
    if not os.path.exists(path):
        return code, False
    whole = sha(read_bytes(path))
    write_lines(os.path.join(out, "records.sha256"), ["%s  records.bin" % whole])
    return code, whole == r["want"]


def shapes_run(runs, card=None):
    """The day's step 0 against a stand-in (a ShapesCard of the caps file's build by default): <runs>/shapes.log."""
    from hw.s24c import shapes, standin
    want = shapes.read_caps()
    made = card if card is not None else standin.ShapesCard(want["profile"], want["caps"])
    said = []
    code = shapes.run(made, want, say=said.append)
    write_lines(os.path.join(runs, "shapes.log"), said)
    return code


def day(folder, runs, cards=None, shapes_card=None):
    """The day as the box runs it, the stand-ins in the card's place: shapes, then each run of the order, stopping at
    the first whose records are missing or not its want. `cards` maps a run to a stand-in a test plants. Returns the
    runs made, and the one that stopped the day or None."""
    os.makedirs(runs, exist_ok=True)
    made = []
    if shapes_run(runs, shapes_card) != 0:
        return made, "shapes"
    for r in read_order(folder):
        _code, good = box_run(folder, runs, r, (cards or {}).get(r["run"]))
        made.append(r["run"])
        if not good:
            return made, r["run"]
    return made, None


def short(folder):
    """The whole day at the short scale: cases, every expectation, seal, the day with the stand-ins, the judge."""
    c = os.path.join(folder, "cases")
    cases(c, "short")
    for part in ("first", "replay", "lrnc"):
        expect(c, part)
    seal(c)
    runs = os.path.join(folder, "runs")
    day(c, runs)
    return judge(c, runs)


# ---------------------------------------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description="s24x3's cases for the card (docs/host/s24c.md)")
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("cases")
    p.add_argument("folder")
    p.add_argument("--scale", choices=sorted(SCALES), default="card")
    p = sub.add_parser("expect")
    p.add_argument("folder")
    p.add_argument("part", choices=("first", "replay", "lrnc"))
    p.add_argument("case", nargs="?")
    p = sub.add_parser("seal")
    p.add_argument("folder")
    p = sub.add_parser("pack")
    p.add_argument("folder")
    p.add_argument("tar")
    p = sub.add_parser("judge")
    p.add_argument("folder")
    p.add_argument("runs")
    p = sub.add_parser("short")
    p.add_argument("folder")
    a = ap.parse_args(argv)
    try:
        if a.what == "cases":
            cases(a.folder, a.scale)
            print("cases written: %s (%s)" % (a.folder, a.scale))
            return 0
        if a.what == "expect":
            for e in expect(a.folder, a.part, a.case):
                print("expected: %d records, %s" % (e["records"], e["sha256"]))
            return 0
        if a.what == "seal":
            for line in seal(a.folder):
                print(line)
            return 0
        if a.what == "pack":
            print("%d files in %s" % (len(pack(a.folder, a.tar)), a.tar))
            return 0
        if a.what == "judge":
            return judge(a.folder, a.runs)
        return short(a.folder)
    except (S24CRefusal, LrncRefusal, Refusal) as e:
        print("REFUSED s24c %s: %s" % (e.name, e.detail))
        return 2


if __name__ == "__main__":
    sys.exit(main())
