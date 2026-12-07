"""Coloured noise: the model's white noise, then an autoregression of order 1 or 2 from a named frame.

Parcel E2K's generator (round 9, `docs/model/e2k.md`). Stage E2's colour form needs a stream whose noise is white
and then, from a named frame, coloured; and the card replays it from recordings (`source.record`, `source.Replay`).
Integers from end to end, like the source: no float, no `random`.

THE LAW, on each channel, is named by integers:

    v[n] = (p1 / q) v[n - 1] + (p2 / q) v[n - 2] + w[n]

of order 1 when p2 is 0 and 2 otherwise; w is the source's own white noise, the discrete Gaussian of sigma_w =
sigma_num / sigma_den (`source.gaussian_table`). A law is a tuple (p1, p2, q, sigma_num, sigma_den). Round 9's is
(734, -361, 400, 167943, 1000): a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000. The definition does not hold
the colour (round 9's plan, question 1); the experiment's tests do.

THE START, AT THE CHANGE K. The first coloured frame is made from the last white frame alone:

    v[K] = (p1 / (q - p2)) v[K - 1] + w'[K],   w' of sigma' = start_num / start_den

p1 / (q - p2) is a1 / (1 - a2), the law's own lag-1 correlation, so the start is the law's: the pair (v[K], v[K-1])
has the law's stationary second moments when v[K-1] has the law's marginal variance and sigma'^2 is that variance
times (1 - rho1^2). The law then runs from K + 1. Round 9's sigma' is 19,497/50, ruled by the lead on 2026-12-07
(07:59); with the white 1477 it puts the variance at K at 1.0000047 of the law's and no higher after. Under order 1
a sigma' equal to sigma_w makes the start the law's own first step.

FIXED POINT, EACH OUTPUT ROUNDED ONCE. The state V[n] is the process times 2^FRACTION_BITS, an int:

    V[K] = round_half_even(p1 V[K - 1], q - p2) + (w'[K] << FRACTION_BITS)
    V[n] = round_half_even(p1 V[n - 1] + p2 V[n - 2], q) + (w[n] << FRACTION_BITS)        n > K
    y[n] = round_half_even(V[n], 2^FRACTION_BITS)

y[n] is the sample; before K, V[n] is the white sample y[n] times 2^FRACTION_BITS. The state's own rounding is at
most half a unit of 2^-FRACTION_BITS a step, so the state is the real recursion over the same integer innovations to
within that times the law's impulse response's absolute sum, which `tests/test_e2k_colour.py` works from the law;
each sample is then that state rounded once, half to even.

WHITE, THEN COLOURED. `Drift` makes frames 0 to K - 1 as `source.Noise(profile, seed, sigma_num, sigma_den)` makes
them, exactly. Frame n, channel c of the coloured stretch takes the same seed's word n * channels + c, the source's
own rule: through sigma''s table at K and sigma_w's after it. So no word is used twice and the stretches share one
seed. A frame before frame 0 is zeros. Each channel is its own recursion.

Two outcomes only: the answer, or a `Refusal` by name, each a name the definition declares. `Drift` refuses before
any frame, in this order:
    PROFILE_UNKNOWN, SEED_RANGE, NOISE_SIGMA, STREAM_LENGTH, NOISE_RANGE   the white stretch, as `source.Noise`
                    refuses them;
    NOISE_SIGMA     a law that is not five ints, a q below 1, or a recursion that is not stable
                    (|p2| < q, p1 + p2 < q and p2 - p1 < q must all hold);
    NOISE_SIGMA, NOISE_RANGE   sigma_w, as `source.Noise` refuses it;
    NOISE_SIGMA     a start that is not a pair; then NOISE_SIGMA, NOISE_RANGE for sigma', as `source.Noise`;
    STREAM_LENGTH   a change that is not an int from 0 to the frame count.
While running: CHANNELS or SAMPLE_RANGE for a frame handed to `recurse` or `begin` that is not one, and SAMPLE_RANGE
for an output sample outside the profile's range, at its frame (`stream.check_frame`).
"""
from model import source, stream
from model.refusal import Refusal

FRACTION_BITS = 32
ONE = 1 << FRACTION_BITS
HALF = ONE >> 1
LOW = ONE - 1


def check_law(law):
    """The law as a tuple of five ints, or NOISE_SIGMA by name."""
    if type(law) is not tuple or len(law) != 5 or any(type(v) is not int for v in law):
        raise Refusal("NOISE_SIGMA", "a law is five ints (p1, p2, q, sigma_num, sigma_den), not %r" % (law,))
    p1, p2, q, _num, _den = law
    if q < 1:
        raise Refusal("NOISE_SIGMA", "the law's denominator %d is below 1" % q)
    if not (abs(p2) < q and p1 + p2 < q and p2 - p1 < q):
        raise Refusal("NOISE_SIGMA", "the recursion %d/%d, %d/%d is not stable: its variance is not finite"
                      % (p1, q, p2, q))
    return law


def order(law):
    """1 when the law's second coefficient is 0, else 2."""
    return 1 if check_law(law)[1] == 0 else 2


def _divide(n, d):
    """round_half_even(n, d) for d > 0: the integer nearest n / d, a tie to the even one."""
    f, rem = divmod(n, d)
    twice = 2 * rem
    if twice > d or (twice == d and f & 1):
        f += 1
    return f


def _sample(v):
    """The state rounded once to the nearest integer, a tie to even: round_half_even(v, 2^FRACTION_BITS)."""
    f, rem = v >> FRACTION_BITS, v & LOW
    if rem > HALF or (rem == HALF and f & 1):
        f += 1
    return f


def _states(prof, before):
    """The states of the last two frames of `before`, oldest first, as (s1, s2): s1 the last. A missing frame is
    zeros."""
    last = [stream.check_frame(prof, f) for f in tuple(before)[-2:]]
    while len(last) < 2:
        last.insert(0, (0,) * prof["channels"])
    return [v << FRACTION_BITS for v in last[1]], [v << FRACTION_BITS for v in last[0]]


def _run(prof, law, s1, s2, innovations):
    """The law's frames from states s1 (the last) and s2 (the one before), one for each innovation frame."""
    p1, p2, q = law[0], law[1], law[2]
    s1, s2 = list(s1), list(s2)
    for w in innovations:
        stream.check_frame(prof, w)
        out = []
        for c in range(prof["channels"]):
            v = _divide(p1 * s1[c] + p2 * s2[c], q) + (w[c] << FRACTION_BITS)
            s2[c], s1[c] = s1[c], v
            out.append(_sample(v))
        yield stream.check_frame(prof, tuple(out))


def recurse(profile_name, law, before, innovations):
    """The law's frames made from `innovations`, an iterable of frames, one after another, begun from `before`.

    `before` is the frames just before the first, oldest first: at most two are read (the last two), and a missing
    one is zeros. Every innovation frame and every output frame is checked (`stream.check_frame`).
    """
    prof = stream.profile(profile_name)
    check_law(law)
    s1, s2 = _states(prof, before)
    yield from _run(prof, law, s1, s2, innovations)


def begin(profile_name, law, before, first, innovations):
    """The start, then the law: the first frame from the last frame of `before` alone and the innovation frame
    `first`, v = (p1 / (q - p2)) v_before + first; then one frame of the law for each frame of `innovations`.

    A missing frame before is zeros. Every frame handed in and every frame made is checked.
    """
    prof = stream.profile(profile_name)
    p1, p2, q = check_law(law)[:3]
    s0, _older = _states(prof, before)
    stream.check_frame(prof, first)
    s1 = [_divide(p1 * s0[c], q - p2) + (first[c] << FRACTION_BITS) for c in range(prof["channels"])]
    yield stream.check_frame(prof, tuple(_sample(v) for v in s1))
    yield from _run(prof, law, s1, s0, innovations)


class Drift:
    """A stream of `frames` frames: white at sigma_num / sigma_den before `change`; the start at `change`, its
    innovation of sigma' = start[0] / start[1]; the law's recursion after it.

    An iterable, the same every time it is iterated. Refused before any frame, in the order the module's docstring
    gives.
    """

    def __init__(self, profile_name, seed, sigma_num, sigma_den, law, start, change, frames):
        self.white = source.Noise(profile_name, seed, sigma_num, sigma_den, frames)
        self.law = check_law(law)
        self.innovations = source.Noise(profile_name, seed, law[3], law[4], frames)
        if type(start) is not tuple or len(start) != 2:
            raise Refusal("NOISE_SIGMA", "a start is a pair (sigma_num, sigma_den), not %r" % (start,))
        self.firsts = source.Noise(profile_name, seed, start[0], start[1], frames)
        if type(change) is not int or not 0 <= change <= frames:
            raise Refusal("STREAM_LENGTH", "change %r is not a frame from 0 to %d" % (change, frames))
        self.profile_name = profile_name
        self.start = start
        self.change = change
        self.frames = frames

    def __iter__(self):
        before = []
        white = self.white.from_frame(0)
        for _n in range(self.change):
            frame = next(white)
            before.append(frame)
            if len(before) > 2:
                before.pop(0)
            yield frame
        if self.change == self.frames:
            return
        first = next(self.firsts.from_frame(self.change))
        yield from begin(self.profile_name, self.law, before, first, self.innovations.from_frame(self.change + 1))
