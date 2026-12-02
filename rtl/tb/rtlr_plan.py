"""What the replay's benches predict, worked in plain Python: parcel RTL-R, round 8 (docs/rtl/rtlr.md).

rtl/krnl/undertone_krnl.sv's krnl_replay reads a recording's payload from
memory and offers its frames. This file says, without a simulator and without
the model, what a correct replay must do with given arguments, so that the
benches and a first-size test (tests/test_rtl_r_plan.py) share one statement of
it. It imports the definition's Python copy and nothing else: no cocotb, which
the first size cannot import, and not the model, so that the payload's bytes
written here are a second, independent statement of model.source's layout,
which the first-size test holds equal to the model's.

  frame_bytes, period        a frame's bytes; the source's clocks a frame
  payload                    the bytes of a stream of frames, as model.source
                             lays a recording's payload out: frame by frame,
                             channel by channel, two's complement,
                             little-endian, in the sample's whole bytes
  distinct_frames            frames whose every sample differs from every
                             other, and no sample's bytes all equal
  run_beats, bursts          the beats a run reads, and the bursts it asks
                             for them in, by the replay's rule
  check                      the refusal a start meets, by the replay's order
  frames_before              the frames a run offers when its beat number k
                             is the first answered wrongly
  late_frames                the frames after the first that came later than
                             one period after the frame before

WHAT THIS CANNOT SEE: whether the RTL does any of it. It is the expectation,
not the design. A rule wrong here and in the RTL alike is seen by the
first-size test only where that test's hand-worked cases differ from it.
"""
from spec import constants as C

BEAT = C.MEMORY_SLOT_BYTES          # the master is one slot wide
GROUP = 16                          # beats: no burst crosses a multiple of GROUP x BEAT bytes (512)
RBURST = 16                         # beats a burst at most, or the queue's depth if that is less
PAGE = 4096
TOP = 1 << 64


def frame_bytes(profile):
    p = C.PROFILES[profile]
    return p["channels"] * ((p["sample_bits"] + 7) // 8)


def period(profile):
    """rtl/source/source.sv's clocks a frame: (5 + the search's steps) a channel."""
    return (5 + C.MAX_NOISE_TABLE.bit_length()) * C.PROFILES[profile]["channels"]


def payload(profile, frames):
    """A stream's bytes, written here without the model."""
    p = C.PROFILES[profile]
    size = (p["sample_bits"] + 7) // 8
    out = bytearray()
    for frame in frames:
        assert len(frame) == p["channels"], frame
        for v in frame:
            assert p["sample_min"] <= v <= p["sample_max"], v
            out += (v & ((1 << (8 * size)) - 1)).to_bytes(size, "little")
    return bytes(out)


def _signed(v, bits):
    return v - (1 << bits) if v >> (bits - 1) else v


def distinct_frames(profile, count, bits=None, salt=0):
    """`count` frames whose samples are all different from one another, none of whose bytes are all equal.

    Sample k (frame k // channels, channel k % channels) comes from an odd multiplier modulo 2^bits, a
    permutation, skipping values whose bytes are all one byte; `bits` (the profile's sample bits unless given)
    bounds the magnitude: a value is taken as a `bits`-bit two's complement number. So no two samples of the
    run are equal, a frame skipped, repeated or moved changes the stream at that frame, and a sample whose
    bytes are reordered is another sample."""
    p = C.PROFILES[profile]
    bits = p["sample_bits"] if bits is None else bits
    assert 8 <= bits <= p["sample_bits"]
    size = (p["sample_bits"] + 7) // 8
    mask = (1 << bits) - 1
    mult = (0x9E3779B97F4A7C15 >> (64 - bits)) | 1
    values, k = [], 0
    while len(values) < count * p["channels"]:
        assert k <= mask, "more samples asked for than %d bits hold" % bits
        v = _signed((k * mult + 0x5A5A5 + salt) & mask, bits)
        k += 1
        raw = (v & ((1 << (8 * size)) - 1)).to_bytes(size, "little")
        if len(set(raw)) == 1:
            continue
        values.append(v)
    ch = p["channels"]
    return tuple(tuple(values[i * ch:(i + 1) * ch]) for i in range(count))


def run_beats(base, first, frames, profile):
    """(the first beat's address, the beats the run reads, the bytes of the first beat before the run's first)."""
    fb = frame_bytes(profile)
    start = base + first * fb
    if frames == 0:
        return start - start % BEAT, 0, start % BEAT
    end = base + (first + frames) * fb
    first_beat = start - start % BEAT
    last_end = -(-end // BEAT) * BEAT
    return first_beat, (last_end - first_beat) // BEAT, start % BEAT


def bursts(base, first, frames, profile, queue_beats=64):
    """The bursts the replay asks for, in order: [(address, beats), ...]. Each is as many beats as are left, at
    most RBURST or the queue's depth, and never across a multiple of GROUP beats."""
    addr, left, _skip = run_beats(base, first, frames, profile)
    most = min(RBURST, queue_beats)
    out = []
    while left:
        to_group = GROUP - (addr // BEAT) % GROUP
        n = min(most, left, to_group)
        out.append((addr, n))
        addr += n * BEAT
        left -= n
    return out


def crosses_page(address, beats):
    return address // PAGE != (address + beats * BEAT - 1) // PAGE


def check(base, size, first, frames, rec_base, rec_size, profile):
    """The refusal a replay's start meets, by name, or None: the replay's own checks, in its order."""
    if base % BEAT:
        return "REPLAY_ALIGN"
    need = -(-((first + frames) * frame_bytes(profile)) // BEAT) * BEAT
    if need > size or base + need > TOP:
        return "REPLAY_SIZE"
    if size and rec_size and base < rec_base + rec_size and rec_base < base + size:
        return "REPLAY_OVERLAP"
    return None


def frames_before(first, frames, profile, bad_beat):
    """The frames a run offers when the run's beat number `bad_beat` (from 0, its first beat) is the first answered
    wrongly: every frame whose bytes all lie in the beats before it."""
    fb = frame_bytes(profile)
    skip = (first * fb) % BEAT              # the buffer's base is a beat's multiple
    good = bad_beat * BEAT - skip
    return max(0, min(frames, good // fb))


def late_frames(offer_clocks, profile):
    """Frames after the first offered more than one period after the frame before."""
    gap = period(profile)
    return sum(1 for a, b in zip(offer_clocks, offer_clocks[1:]) if b - a > gap)
