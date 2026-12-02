"""The replay's predictions (rtl/tb/rtlr_plan.py), held to cases worked by hand. Parcel RTL-R, round 8.

rtlr_plan says what krnl_replay must do: the beats a run reads, the bursts it asks for them in, the refusal a start
meets, the frames a run offers before a bad beat, the frames that came late, and the payload's bytes. The benches
build their expectations and their mutants' predictions from it, so each of its answers is held here to a number
worked by hand in this file's comments, and its payload to model.source's own (two statements of one layout, written
apart). docs/rtl/rtlr.md's register cites these.

WHAT THIS CANNOT SEE: the RTL. It holds the expectation, not the design.
"""
import importlib.util
import os
import random

from spec import constants as C
from model import source

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load_plan():
    """rtl/tb/rtlr_plan.py, loaded by its path, so that rtl/tb is put on no import path here."""
    spec = importlib.util.spec_from_file_location("rtlr_plan", os.path.join(ROOT, "rtl", "tb", "rtlr_plan.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


plan = _load_plan()
BASE = 0x1_0003_4000          # bench_rtlr_replay's buffer: above 2^32, on a 4 KB page


def test_rtl_r_frame_bytes_and_period():
    # 16 bits on one channel, 2 bytes; 24 bits on three, 9. The source's 5 + 15 clocks a sample, a sample a channel.
    assert (plan.frame_bytes("s16x1"), plan.frame_bytes("s24x3")) == (2, 9)
    assert (plan.period("s16x1"), plan.period("s24x3")) == (20, 60)
    assert plan.BEAT == 32 and plan.GROUP * plan.BEAT == 512 and plan.PAGE % (plan.GROUP * plan.BEAT) == 0


def test_rtl_r_payload_is_the_models():
    """The payload written here without the model is model.source's, byte for byte, under both profiles."""
    for profile in C.PROFILES:
        frames = plan.distinct_frames(profile, 50)
        assert plan.payload(profile, frames) == source.stream_bytes(profile, frames)
        rec = source.recording(profile, frames)
        assert rec[source.HEADER_BYTES:] == plan.payload(profile, frames)
        assert source.parse_recording(profile, rec) == frames


def test_rtl_r_payload_by_hand():
    # Little-endian two's complement in each sample's bytes: -32767 is 0x8001, 4660 is 0x1234; -8191487 is
    # 0x830201 in 24 bits (8,585,729 - 16,777,216), 3153936 is 0x302010, -2 is 0xFFFFFE.
    assert plan.payload("s16x1", [(-32767,), (32767,), (0,), (4660,), (-2,)]) == bytes(
        [0x01, 0x80, 0xFF, 0x7F, 0x00, 0x00, 0x34, 0x12, 0xFE, 0xFF])
    assert plan.payload("s24x3", [(-8191487, 8388607, -8388608), (3153936, -2, 0)]) == bytes(
        [0x01, 0x02, 0x83, 0xFF, 0xFF, 0x7F, 0x00, 0x00, 0x80, 0x10, 0x20, 0x30, 0xFE, 0xFF, 0xFF, 0x00, 0x00, 0x00])


def test_rtl_r_distinct_frames():
    for profile, bits in (("s16x1", None), ("s24x3", None), ("s16x1", 14), ("s24x3", 14)):
        p = C.PROFILES[profile]
        frames = plan.distinct_frames(profile, 2600 if p["channels"] == 1 else 600, bits=bits)
        samples = [v for f in frames for v in f]
        assert len(set(samples)) == len(samples), "two samples are equal"
        size = p["sample_bits"] // 8
        for v in samples:
            raw = (v & ((1 << (8 * size)) - 1)).to_bytes(size, "little")
            assert len(set(raw)) > 1, "a sample whose bytes are all one byte: %d" % v
            top = 1 << ((bits or p["sample_bits"]) - 1)
            assert -top <= v < top


def test_rtl_r_run_beats_by_hand():
    # r2 under s16x1: frames 5 to 304, bytes 10 to 609 from the base, beats 0 to 19.
    assert plan.run_beats(BASE, 5, 300, "s16x1") == (BASE, 20, 10)
    # r3 under s16x1: frames 1,003 to 2,502, bytes 2,006 to 5,005: beats 62 (1,984) to 156 (4,992), 95 of them.
    assert plan.run_beats(BASE, 1003, 1500, "s16x1") == (BASE + 62 * 32, 95, 22)
    # r3 under s24x3: frames 200 to 499, bytes 1,800 to 4,499: beats 56 (1,792) to 140 (4,480), 85 of them.
    assert plan.run_beats(BASE, 200, 300, "s24x3") == (BASE + 56 * 32, 85, 8)
    # r2 under s24x3: frames 7 to 106, bytes 63 to 962: beats 1 to 30.
    assert plan.run_beats(BASE, 7, 100, "s24x3") == (BASE + 32, 30, 31)
    # No frames: no beats.
    assert plan.run_beats(BASE, 3, 0, "s16x1")[1] == 0


def test_rtl_r_bursts_by_hand():
    # r2 under s16x1: 20 beats from beat 0: 16 to the 512-byte boundary, then 4.
    assert plan.bursts(BASE, 5, 300, "s16x1") == [(BASE, 16), (BASE + 512, 4)]
    # Buffer frame 256 is byte 512, the second burst's first beat; beat 15 is buffer frames 240 to 255. Run frame
    # 251 is buffer frame 256: a second burst begun a beat early gives run frame 251 buffer frame 240 (rtlr.md, R7).
    assert 256 * 2 == 512 and 15 * 32 // 2 == 240 and 5 + 251 == 256
    # r3 under s16x1: from beat 62, 2 beats to beat 64, then bursts of 16 on the boundaries, the last 13.
    b = plan.bursts(BASE, 1003, 1500, "s16x1")
    assert b[0] == (BASE + 62 * 32, 2) and b[1] == (BASE + 64 * 32, 16) and b[-1] == (BASE + 144 * 32, 13)
    assert sum(n for _a, n in b) == 95 and not any(plan.crosses_page(a, n) for a, n in b)
    assert any((a + n * 32) % 4096 == 0 for a, n in b), "no burst ends at r3's page"
    # Under krnl_small's queue of 8 beats a burst is at most 8.
    b = plan.bursts(BASE, 1003, 1500, "s16x1", queue_beats=8)
    assert max(n for _a, n in b) == 8 and sum(n for _a, n in b) == 95
    # r3 under s24x3: from beat 56, 8 beats to beat 64, then 16s.
    assert plan.bursts(BASE, 200, 300, "s24x3")[:2] == [(BASE + 56 * 32, 8), (BASE + 64 * 32, 16)]
    # The first burst of the RLAST case under s24x3: from beat 1, 15 beats to beat 16.
    assert plan.bursts(BASE, 7, 300, "s24x3")[0] == (BASE + 32, 15)


def test_rtl_r_bursts_never_cross_a_page():
    rng = random.Random(20261202)
    for _ in range(300):
        profile = rng.choice(list(C.PROFILES))
        base = rng.randrange(0, 1 << 40) * 32
        first, n = rng.randrange(0, 5000), rng.randrange(1, 3000)
        b = plan.bursts(base, first, n, profile, rng.choice([8, 16, 64]))
        start, beats, _skip = plan.run_beats(base, first, n, profile)
        assert b[0][0] == start and sum(k for _a, k in b) == beats
        assert all(b[i][0] + b[i][1] * 32 == b[i + 1][0] for i in range(len(b) - 1))
        assert not any(plan.crosses_page(a, k) or (a // 512) != ((a + k * 32 - 1) // 512) for a, k in b)


def test_rtl_r_beats_as_the_rtl_counts_them():
    """krnl_replay counts beats as (need >> 5) - (first x FB >> 5), need the run's end rounded up to a beat, from a
    base that is a beat's multiple: the same count as the plan's from the run's first and last bytes."""
    rng = random.Random(1202)
    for _ in range(500):
        profile = rng.choice(list(C.PROFILES))
        fb = plan.frame_bytes(profile)
        base = rng.randrange(0, 1 << 50) * 32
        first, n = rng.randrange(0, 1 << 20), rng.randrange(1, 1 << 16)
        need = -(-((first + n) * fb) // 32) * 32
        assert (need >> 5) - ((first * fb) >> 5) == plan.run_beats(base, first, n, profile)[1]


def test_rtl_r_check_by_hand():
    size = 4096
    # Every bit below a beat's: misaligned.
    for k in range(5):
        assert plan.check(BASE + (1 << k), size, 0, 10, 0, 0, "s16x1") == "REPLAY_ALIGN"
    # Misaligned and short: the alignment first.
    assert plan.check(BASE + 1, 1, 0, 10, 0, 0, "s16x1") == "REPLAY_ALIGN"
    # 10 frames under s24x3 are 90 bytes, whose beats need 96: 95 short, 96 taken.
    assert plan.check(BASE, 95, 0, 10, 0, 0, "s24x3") == "REPLAY_SIZE"
    assert plan.check(BASE, 96, 0, 10, 0, 0, "s24x3") is None
    # 17 frames under s16x1 are 34 bytes, whose beats need 64: 63 short.
    assert plan.check(BASE, 63, 0, 17, 0, 0, "s16x1") == "REPLAY_SIZE"
    assert plan.check(BASE, 64, 0, 17, 0, 0, "s16x1") is None
    # From 2^64 - 32 with 16 frames before the run's 10: 52 bytes, 64 by the beat, past 2^64 though the size is not
    # short; and the first frame and the frames past 2^64.
    assert plan.check((1 << 64) - 32, (1 << 64) - 1, 16, 10, 0, 0, "s16x1") == "REPLAY_SIZE"
    assert plan.check((1 << 64) - 32, (1 << 64) - 1, 0, 16, 0, 0, "s16x1") is None      # 32 bytes end at 2^64
    assert plan.check(BASE, size, (1 << 64) - 1, 5, 0, 0, "s16x1") == "REPLAY_SIZE"
    # The records: sharing a byte at either end or around, refused; touching at either end, taken.
    assert plan.check(BASE, size, 0, 10, BASE - 64, 65, "s16x1") == "REPLAY_OVERLAP"
    assert plan.check(BASE, size, 0, 10, BASE + size - 1, 64, "s16x1") == "REPLAY_OVERLAP"
    assert plan.check(BASE, size, 0, 10, BASE - 32, size + 64, "s16x1") == "REPLAY_OVERLAP"
    assert plan.check(BASE, size, 0, 10, BASE - 64, 64, "s16x1") is None
    assert plan.check(BASE, size, 0, 10, BASE + size, 64, "s16x1") is None
    # An empty extent shares no byte: records of no bytes inside the buffer, and a buffer of no bytes for no frames.
    assert plan.check(BASE, size, 0, 10, BASE + 32, 0, "s16x1") is None
    assert plan.check(BASE, 0, 0, 0, BASE - 32, 64, "s16x1") is None


def test_rtl_r_frames_before_a_bad_beat_by_hand():
    # Frame 5 under s16x1 starts at byte 10; beats 0 to 2 hold 96 bytes: (96 - 10) // 2 = 43.
    assert plan.frames_before(5, 1300, "s16x1", 3) == 43
    # Frame 7 under s24x3 starts at byte 63, 31 into beat 1: 13 beats, 416 - 31 = 385 bytes, 42 frames.
    assert plan.frames_before(7, 300, "s24x3", 13) == 42
    # The kernel bench's: frame 13 under s16x1, byte 26: (128 - 26) // 2 = 51; frame 5 under s24x3, byte 45, 13
    # into beat 1: (128 - 13) // 9 = 12.
    assert plan.frames_before(13, 129, "s16x1", 4) == 51
    assert plan.frames_before(5, 69, "s24x3", 4) == 12
    # Never more than the run, never fewer than none.
    assert plan.frames_before(0, 3, "s16x1", 10) == 3 and plan.frames_before(7, 300, "s24x3", 0) == 0


def test_rtl_r_late_frames_by_hand():
    assert plan.late_frames([0, 20, 40, 65, 85, 105], "s16x1") == 1
    assert plan.late_frames([100, 160, 221, 281], "s24x3") == 1
    assert plan.late_frames([0, 20, 40], "s16x1") == 0
