"""The injector holding e1 beside e0: rtl/inject/inject.sv against model/inject.py (parcel RTL-E, round 7;
docs/rtl/rtle.md).

It runs once under each profile: the runner sets UNDERTONE_PROFILE and builds the injector with that profile's
SAMPLE_BITS and CHANNELS. Every comparison drives frames through `harness.exchange`, loads the schedule through
the register port (source_bus.py), and holds what comes out against what `model.inject.inject` hands out,
through `harness.hold`, ending with the refusal register as one more word, as bench_inject.py does: so for each
comparison of frames the evidence counts one word more than the frames compared.

  e1_stream_is_the_models           e1 alone: its first record alone; bench_inject's six amplitudes, all e1,
                                    with gaps and a frame every clock, every non-zero sample changing its frame
                                    and the latency 52; e1 at 1/2 on a quiet stream, fifteen ties whose floor is
                                    even
  e0_and_e1_interleaved             the six amplitudes with the pulses alternating, e0 first and then e1 first,
                                    six records held at once and the last written of the other pulse from the
                                    first; four records that touch, e0 e1 e0 e1, a frame every clock, so the
                                    head's pulse changes between consecutive frames; records written while a
                                    stream runs, each of the other pulse from the one in flight
  the_change_at_a_record_boundary   E2's layout (docs/model/e2l.md): a trial every 128 frames, its pulse at
                                    frame 64 of the 128, amplitude 1/1, e0 for trials 0 to 5 and e1 from 6;
                                    twelve records through the store
  same_index_either_pulse           one record at index 5, 7/3, as e0 and again as e1: each the model's, and the
                                    two streams differ at exactly the 55 frames this file's own arithmetic says
  refusals_with_e1                  INJECT_OVERLAP by e1's length; e1 and e0 that touch; PULSE_UNKNOWN for an
                                    undeclared id after an e1 and for the largest id; RECORD_FIELD before the
                                    pulse; INJECT_RANGE at e1's largest and smallest samples, the range's ends
                                    exactly; INJECT_PENDING on a store of alternating pulses, one more than
                                    it holds refused and as many as it holds taken, 200 frames held; an e1 record
                                    offered after the run has ended, REGISTER_ACCESS
  control_model_wrong_pulse         the model side: the comparison is handed three wrong models, worked by this
                                    file's own arithmetic (every record as e1, every record as e0, e1's sample 45
                                    one more), and must report each at the frame worked out here

WHOSE EXPECTATION. The frames and the names are the model's, but where bench_inject.py's docstring says the
expectation is this design's (INJECT_PENDING, REGISTER_ACCESS), as there.

The definition must declare e0 and e1 and no other pulse: each test stops by name, PULSES-NOT-E0-E1, before it
drives anything, if it does not (docs/rtl/rtle.md, limit 5).

WHAT THIS BENCH DOES NOT SEE (docs/rtl/rtle.md, section 7): a record that leaves the store one sample early,
since both pulses end in 0; a length read from the other pulse, since both are 64; a table fault confined to the
nine samples where both pulses are 0; the store's pulse read at a slot past the twelfth; e1 through the seam,
the kernel or the learner's tops.
"""
import itertools
import os
import random

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C
from model import inject, source
from model.refusal import Refusal

import harness
import source_bus as bus

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
CHANNELS = PROF["channels"]
FRAME_BYTES = (CHANNELS * PROF["sample_bits"] + 7) // 8
E0, E1 = C.PULSE_IDS.get("e0"), C.PULSE_IDS.get("e1")
UNDECLARED = max(C.PULSE_IDS.values()) + 1
TRUTH = dict((f[0], f[1]) for f in C.RECORDS["truth"])
PULSE_BITS = min(p["sample_bits"] for p in C.PROFILES.values())
LATENCY = 5 + (PULSE_BITS + TRUTH["amplitude_num"] - 1)     # the design's 52
PENDING = C.MAX_INJECT_PENDING
SIGMA = {"s16x1": (1000, 1), "s24x3": (5000, 1)}[PROFILE]
SEED = 2026113007
PREFIX = b"undertone-rtl-e/inject-frames/"

# bench_inject's six amplitudes at its six indexes: every one of magnitude 1 or more, so every non-zero sample of
# either pulse changes its frame, and moves when the sample moves by one.
SIX = [(5, 3, 2), (100, -7, 4), (230, 1, 1), (400, 5, 3), (520, -2, 1), (700, 33, 10)]
SIX_FRAMES = 800
TRIAL, TRIALS, CHANGE = 128, 12, 6          # E2's layout, cut to twelve trials


def the_pulses():
    """{id: samples} for e0 and e1, or a stop by name: this bench is written for those two and no other."""
    if sorted(C.PULSE_IDS) != ["e0", "e1"]:
        raise AssertionError("PULSES-NOT-E0-E1: the definition declares %s; this bench and the injector hold e0 "
                             "and e1 (docs/rtl/rtle.md, limit 5)" % sorted(C.PULSE_IDS))
    return {E0: C.PULSES["e0"], E1: C.PULSES["e1"]}


def nonzero(pid):
    return sum(1 for s in the_pulses()[pid] if s != 0)


def own_round(num, den):
    """num / den to the nearest integer, a tie to the even one: this file's own, for the controls and counts."""
    q, r = divmod(num, den)
    if 2 * r > den or (2 * r == den and q % 2 == 1):
        q += 1
    return q


def own_stream(frames, schedule, table=None, fix=None):
    """The frames with each record's pulse added, by this file's arithmetic and not the model's. `table(record)`
    names the pulse whose samples are read (the record's own by default); `fix(pid, j, sample)` changes one."""
    pulses, add = the_pulses(), {}
    for r in schedule:
        pid = r["pulse_id"] if table is None else table(r)
        for j, s in enumerate(pulses[pid]):
            s = s if fix is None else fix(pid, j, s)
            add[r["index"] + j] = own_round(s * r["amplitude_num"], r["amplitude_den"])
    return [tuple(v + add.get(n, 0) for v in f) for n, f in enumerate(frames)]


def rec(index, num, den, pulse_id):
    return {"index": index, "pulse_id": pulse_id, "amplitude_num": num, "amplitude_den": den}


_noise = {}


def noise_frames(count, seed):
    """The input stream: seeded noise from the model, a different value in every channel."""
    if (count, seed) not in _noise:
        _noise[(count, seed)] = list(source.Noise(PROFILE, seed, SIGMA[0], SIGMA[1], count))
    return _noise[(count, seed)]


def steady(count):
    """A quiet input that still differs by channel: channel c holds 5 * c - 3."""
    return [tuple(5 * c - 3 for c in range(CHANNELS))] * count


def frame_words(frames):
    return [harness.frame_word(PROFILE, f) for f in frames]


def model_outcome(frames, schedule, declared=None):
    """(the frames the model hands out, the name it refused by or None). `declared` is the stream's length as the
    model is told it, for a schedule with records past the frames driven."""
    out = []
    try:
        stream, _truth = inject.inject(PROFILE, iter(frames), list(schedule),
                                       len(frames) if declared is None else declared)
        for frame in itertools.islice(stream, len(frames)):
            out.append(frame)
    except Refusal as e:
        return out, e.name
    return out, None


def truth_writes(record):
    """One truth record as the writes that offer it: a field a row, the denominator last (bench_inject's)."""
    top = 1 << (TRUTH["amplitude_num"] - 1)
    assert -top <= record["amplitude_num"] < top, "a numerator of %d does not fit its field" % record["amplitude_num"]
    assert 0 <= record["amplitude_den"] <= bus.WORD_MASK and 0 <= record["pulse_id"] <= bus.WORD_MASK
    return (bus.words_of("inj_truth_index", record["index"])
            + [(bus.offset("inj_truth_pulse_id"), record["pulse_id"]),
               (bus.offset("inj_truth_amplitude_num"), record["amplitude_num"] & bus.WORD_MASK),
               (bus.offset("inj_truth_amplitude_den"), record["amplitude_den"])])


async def begin(dut):
    the_pulses()
    b = bus.Bus(dut, stream_in=True)
    await b.reset()
    return b


async def load(b, schedule):
    pairs = []
    for record in schedule:
        pairs += truth_writes(record)
    if pairs:
        await b.write_many(pairs)


def driver(dut, frames, expect, gap_seed=0, max_gap=2):
    return harness.exchange(dut, frame_words(frames), expect, out_data="out_frame", gap_seed=gap_seed,
                            max_gap=max_gap, max_latency=LATENCY + 16, settle=LATENCY + 16)


async def hold_stream(b, test, label, seen, unknown, model_frames, refused_as):
    """THE COMPARISON: the frames, then the refusal register against the name the model refused by, or none."""
    code = await b.read(bus.offset("inj_refusal"))
    return harness.hold(test, label, seen + [bus.account(FRAME_BYTES, code)],
                        frame_words(model_frames) + [bus.account(FRAME_BYTES, bus.code_of(refused_as))],
                        width_bytes=FRAME_BYTES + 1, prefix=PREFIX, unknown=unknown)


async def run_case(b, test, label, frames, schedule, *, declared=None, expected=None, gap_seed=0, max_gap=2):
    """Reset, load a schedule, drive the frames, hold what comes out. Returns (the RTL's digest, the latencies
    seen, the name refused by or None, the model's frames)."""
    await b.reset()
    await load(b, schedule)
    model_frames, name = model_outcome(frames, schedule, declared) if expected is None else expected
    seen, seen_at, sent_at, unknown = await driver(b.dut, frames, len(model_frames), gap_seed, max_gap)
    _count, _model, rtl = await hold_stream(b, test, label, seen, unknown, model_frames, name)
    return rtl, sorted(set(s - t for s, t in zip(seen_at, sent_at))), name, model_frames


def changed(frames, out):
    return sum(1 for a, c in zip(frames, out) if a != c)


# ---------------------------------------------------------------- e1, and the two together

@cocotb.test()
async def e1_stream_is_the_models(dut):
    test = "e1_stream_is_the_models"
    b = await begin(dut)
    frames = noise_frames(SIX_FRAMES, 41)
    # e1's first record alone, short, so that a wrong table is caught at once: e0's would differ at frame 6.
    _rtl, _lat, name, out = await run_case(b, test, "e1's first record alone", frames[:100], [rec(5, 3, 2, E1)],
                                           gap_seed=SEED)
    assert name is None and changed(frames[:100], out) == nonzero(E1), (name, changed(frames[:100], out))
    schedule = [rec(i, n, d, E1) for i, n, d in SIX]
    for label, max_gap in (("the six amplitudes, with gaps", 2), ("the six amplitudes, a frame every clock", 0)):
        _rtl, latencies, name, out = await run_case(b, test, label, frames, schedule, gap_seed=SEED, max_gap=max_gap)
        assert name is None and len(out) == len(frames), (name, len(out))
        assert changed(frames, out) == len(SIX) * nonzero(E1), changed(frames, out)
        assert latencies == [LATENCY] and LATENCY == 52, latencies      # truth is not in the timing, for e1 too
    # Ties: e1 at 1/2. Its odd samples are ties, and fifteen of them have an even floor, where the rule and
    # rounding upward differ (this file's count, from the pulse; e0 also has fifteen).
    ties = [rec(3, 1, 2, E1)]
    assert sum(1 for s in the_pulses()[E1] if s % 2 == 1 and (s // 2) % 2 == 0) == 15
    _rtl, _lat, name, _out = await run_case(b, test, "e1 at 1/2 on a quiet stream", steady(80), ties, gap_seed=SEED + 1)
    assert name is None, name


@cocotb.test()
async def e0_and_e1_interleaved(dut):
    test = "e0_and_e1_interleaved"
    b = await begin(dut)
    frames = noise_frames(SIX_FRAMES, 42)
    for label, order in (("alternating, e0 first and e1 written last", (E0, E1)),
                         ("alternating, e1 first and e0 written last", (E1, E0))):
        schedule = [rec(i, n, d, order[k % 2]) for k, (i, n, d) in enumerate(SIX)]
        _rtl, _lat, name, out = await run_case(b, test, label, frames, schedule, gap_seed=SEED + 2, max_gap=1)
        assert name is None and changed(frames, out) == 3 * nonzero(E0) + 3 * nonzero(E1), (name, changed(frames, out))
    # Four records that touch: the head's pulse changes between two consecutive frames, a frame every clock.
    touching = [rec(10 + 64 * k, n, d, (E0, E1)[k % 2]) for k, (n, d) in enumerate(((3, 2), (-5, 3), (7, 4), (-2, 1)))]
    assert all(a["index"] + len(the_pulses()[a["pulse_id"]]) == z["index"] for a, z in zip(touching, touching[1:]))
    _rtl, _lat, name, out = await run_case(b, test, "e0 e1 e0 e1, touching, a frame every clock", frames[:300],
                                           touching, gap_seed=SEED + 3, max_gap=0)
    assert name is None and changed(frames[:300], out) == 2 * nonzero(E0) + 2 * nonzero(E1)
    # RECORDS WRITTEN WHILE THE STREAM RUNS, each of the other pulse from the record in flight: e1 at 120 written
    # about 60 frames in, while e0 at 20 is being added; e0 at 250 about 150 frames in, while e1 at 120 is. The
    # model is given the whole schedule before frame 0.
    later = [rec(20, 3, 2, E0), rec(120, -5, 4, E1), rec(250, 7, 3, E0)]
    short = frames[:400]
    model_frames, refused = model_outcome(short, later)
    assert refused is None and model_frames[120:184] != short[120:184]
    await b.reset()
    await load(b, later[:1])
    task = cocotb.start_soon(driver(b.dut, short, len(short), gap_seed=SEED + 4, max_gap=0))
    for _ in range(60):
        await FallingEdge(b.dut.clk)
    await b.write_many(truth_writes(later[1]))
    for _ in range(85):
        await FallingEdge(b.dut.clk)
    await b.write_many(truth_writes(later[2]))
    seen, _seen_at, _sent_at, unknown = await task
    await hold_stream(b, test, "e1 then e0 written while the stream runs", seen, unknown, model_frames, None)


@cocotb.test()
async def the_change_at_a_record_boundary(dut):
    """E2's layout, cut to twelve trials: the last e0 at 704, the change at frame 768, the first e1 at 832."""
    test = "the_change_at_a_record_boundary"
    b = await begin(dut)
    schedule = [rec(TRIAL * k + TRIAL // 2, 1, 1, E0 if k < CHANGE else E1) for k in range(TRIALS)]
    assert [r["index"] for r in schedule if r["pulse_id"] == E0][-1] == 704
    assert [r["index"] for r in schedule if r["pulse_id"] == E1][0] == 832 and CHANGE * TRIAL == 768
    frames = noise_frames(TRIAL * TRIALS, 43)
    for label, max_gap in (("a frame every clock", 0), ("with gaps", 1)):
        _rtl, _lat, name, out = await run_case(b, test, label, frames, schedule, gap_seed=SEED + 5, max_gap=max_gap)
        assert name is None and changed(frames, out) == CHANGE * nonzero(E0) + (TRIALS - CHANGE) * nonzero(E1)


@cocotb.test()
async def same_index_either_pulse(dut):
    test = "same_index_either_pulse"
    b = await begin(dut)
    frames = noise_frames(100, 44)
    digests, outs = {}, {}
    for pid, pname in ((E0, "e0"), (E1, "e1")):
        rtl, _lat, name, out = await run_case(b, test, "%s at index 5, 7/3" % pname, frames, [rec(5, 7, 3, pid)],
                                              gap_seed=SEED + 6, max_gap=1)
        assert name is None and out == own_stream(frames, [rec(5, 7, 3, pid)]), name
        digests[pid], outs[pid] = rtl, out
    # This file's own arithmetic: the frames where the two pulses add different samples at 7/3. The model's two
    # streams must differ there and nowhere else, and so must the RTL's (they are the model's, held above).
    pulses = the_pulses()
    differ = [5 + j for j in range(len(pulses[E0])) if own_round(7 * pulses[E0][j], 3) != own_round(7 * pulses[E1][j], 3)]
    assert len(differ) == 55 and differ[0] == 6 and differ[-1] == 67, differ
    assert [n for n in range(len(frames)) if outs[E0][n] != outs[E1][n]] == differ
    assert digests[E0] != digests[E1]


# ---------------------------------------------------------------- the refusals, with e1

async def refused_at_the_write(b, test, label, schedule, want, frames=None):
    """A schedule the model refuses before any frame: no frame comes out, and the register names it."""
    frames = steady(40) if frames is None else frames
    _rtl, _lat, name, out = await run_case(b, test, label, frames, schedule)
    assert name == want and out == [], (name, len(out))


def widest_amplitude(frames, index, sign, pid):
    """The whole amplitude of the largest magnitude, of this sign, that the model adds without refusing."""
    low, high = 1, PROF["sample_max"] + 1000
    assert model_outcome(frames, [rec(index, sign * low, 1, pid)])[1] is None
    assert model_outcome(frames, [rec(index, sign * high, 1, pid)])[1] == "INJECT_RANGE"
    while high - low > 1:
        mid = (low + high) // 2
        if model_outcome(frames, [rec(index, sign * mid, 1, pid)])[1] is None:
            low = mid
        else:
            high = mid
    return low


@cocotb.test()
async def refusals_with_e1(dut):
    test = "refusals_with_e1"
    b = await begin(dut)
    pulses = the_pulses()
    L1 = len(pulses[E1])
    # INJECT_OVERLAP, by e1's own length.
    await refused_at_the_write(b, test, "e1 at 100 and e0 at its last sample", [rec(100, 1, 1, E1), rec(100 + L1 - 1, 1, 1, E0)],
                               "INJECT_OVERLAP", frames=steady(300))
    await refused_at_the_write(b, test, "e0 and e1 at one index", [rec(100, 1, 1, E0), rec(100, 1, 1, E1)],
                               "INJECT_OVERLAP", frames=steady(300))
    await refused_at_the_write(b, test, "e1 twice at one index", [rec(100, 1, 1, E1), rec(100, 2, 1, E1)],
                               "INJECT_OVERLAP", frames=steady(300))
    for label, schedule in (("e1 then e0, touching", [rec(100, 1, 1, E1), rec(100 + L1, 2, 1, E0)]),
                            ("e0 then e1, touching", [rec(100, 1, 1, E0), rec(100 + len(pulses[E0]), 2, 1, E1)])):
        _rtl, _lat, name, out = await run_case(b, test, label, steady(300), schedule)
        assert name is None and changed(steady(300), out) == nonzero(E0) + nonzero(E1), (label, name)
    # PULSE_UNKNOWN only for a pulse the definition does not declare.
    await refused_at_the_write(b, test, "an undeclared id after an e1 record", [rec(10, 1, 1, E1), rec(100, 1, 1, UNDECLARED)],
                               "PULSE_UNKNOWN", frames=steady(300))
    await refused_at_the_write(b, test, "the largest id", [rec(5, 1, 1, (1 << TRUTH["pulse_id"]) - 1)], "PULSE_UNKNOWN")
    # RECORD_FIELD, judged before the pulse.
    await refused_at_the_write(b, test, "e1 with a denominator of 0", [rec(5, 1, 0, E1)], "RECORD_FIELD")
    await refused_at_the_write(b, test, "an undeclared id with a denominator of 0: the field first",
                               [rec(5, 1, 0, UNDECLARED)], "RECORD_FIELD")
    # INJECT_RANGE at e1's own extremes: its largest sample is at 34, its smallest at 30 (each once).
    peak, trough = max(pulses[E1]), min(pulses[E1])
    assert (pulses[E1].index(peak), pulses[E1].index(trough)) == (34, 30)
    for label, frames in (("a quiet stream", steady(120)), ("noise", noise_frames(120, 45))):
        for sign in (1, -1):
            widest = widest_amplitude(frames, 10, sign, E1)
            _rtl, _lat, name, out = await run_case(b, test, "%s, e1 at %d/1: the widest that fits" % (label, sign * widest),
                                                   frames, [rec(10, sign * widest, 1, E1)])
            assert name is None and len(out) == len(frames)
            _rtl, _lat, name, out = await run_case(b, test, "%s, e1 at %d/1: one more" % (label, sign * (widest + 1)),
                                                   frames, [rec(10, sign * (widest + 1), 1, E1)])
            assert name == "INJECT_RANGE" and 10 < len(out) < 10 + L1, (name, len(out))
    for end, edge, extreme, step in (("the largest sample", PROF["sample_max"], peak, 1),
                                     ("the smallest sample", PROF["sample_min"], trough, -1)):
        for past in (0, step):
            frame = tuple(5 * c - 3 for c in range(CHANNELS - 1)) + (edge - extreme + past,)
            frames = [frame] * 120
            label = "e1, a sum %s %s" % ("equal to" if past == 0 else "one past", end)
            _rtl, _lat, name, out = await run_case(b, test, label, frames, [rec(10, 1, 1, E1)])
            if past == 0:
                assert name is None and len(out) == len(frames) and edge in [f[-1] for f in out], (label, name)
            else:
                assert name == "INJECT_RANGE" and len(out) == 10 + pulses[E1].index(extreme), (label, name, len(out))
    # INJECT_PENDING on a store whose records alternate e1 and e0 (the expectation is this design's).
    far = 1000000
    full = [rec(8, 3, 2, E1), rec(100, -1, 1, E0)] + [rec(far + L1 * k, 1, 1, (E1, E0)[k % 2]) for k in range(PENDING - 2)]
    assert len(full) == PENDING
    await run_case(b, test, "one record more than the store holds", steady(40), full + [rec(far + L1 * PENDING, 1, 1, E1)],
                   expected=([], "INJECT_PENDING"))
    # The other side, added after the verifier VRTLE (round 7): exactly as many as it holds, the pulses alternating,
    # and 200 frames held against the model; e1 at 8 and e0 at 100 are added and leave the store.
    frames = noise_frames(200, 46)
    _rtl, _lat, name, out = await run_case(b, test, "as many as the store holds, the pulses alternating", frames, full,
                                           declared=far + L1 * PENDING)
    assert name is None and changed(frames, out) == nonzero(E0) + nonzero(E1), (name, changed(frames, out))
    assert await b.read(bus.offset("inj_pending")) == PENDING - 2       # two have had their last sample added
    # An e1 record offered after the run has ended (the lead's ruling, as bench_inject's).
    await b.reset()
    await load(b, [rec(5, 1, 0, E1)])
    await b.write(bus.offset("inj_refusal"), 0)
    await b.write_many(truth_writes(rec(50, 1, 1, E1)))
    await hold_stream(b, test, "an e1 record offered after the run has ended", [], None, [], "REGISTER_ACCESS")


# ---------------------------------------------------------------- the control, on the model side

@cocotb.test()
async def control_model_wrong_pulse(dut):
    """The comparison handed a wrong model must report it at the frame worked out here, by this file's arithmetic:
    the first alternating schedule (e0 at 5 first, e1 at 100 next) under e0_and_e1_interleaved's noise."""
    test = "control_model_wrong_pulse"
    b = await begin(dut)
    frames = noise_frames(SIX_FRAMES, 42)
    schedule = [rec(i, n, d, (E0, E1)[k % 2]) for k, (i, n, d) in enumerate(SIX)]
    right, refused = model_outcome(frames, schedule)
    assert refused is None and right == own_stream(frames, schedule), "this file's arithmetic is not the model's"
    await b.reset()
    await load(b, schedule)
    seen, _seen_at, _sent_at, unknown = await driver(b.dut, frames, len(frames), gap_seed=SEED + 7)
    await hold_stream(b, test, "the right model", seen, unknown, right, None)
    wrong_models = (
        # e0 at 5, 3/2: its sample 1 is 1, which gives 2; e1's is 2, which gives 3.
        ("every record as e1", own_stream(frames, schedule, table=lambda r: E1), 6),
        # e1 at 100, -7/4: its sample 1 is 2, which gives -3.5, a tie, -4; e0's is 1, which gives -2.
        ("every record as e0", own_stream(frames, schedule, table=lambda r: E0), 101),
        # e1 at 100, -7/4: its sample 45 is -657, which gives 1149.75, 1150; -656 gives 1148.
        ("e1's sample 45 one more", own_stream(frames, schedule, fix=lambda pid, j, s: s + 1 if (pid, j) == (E1, 45) else s), 145),
    )
    for label, wrong, where in wrong_models:
        differs = [i for i in range(len(right)) if wrong[i] != right[i]]
        assert differs and differs[0] == where, (label, differs[:3])
        try:
            await hold_stream(b, test, label, seen, unknown, wrong, None)
        except harness.Mismatch as e:
            assert e.kind == "WORD" and e.at == where, str(e)
            continue
        raise AssertionError("the comparison was handed a wrong model (%s) and reported nothing" % label)
