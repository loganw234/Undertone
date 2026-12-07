"""E2K: the coloured-noise generator, `model/colour.py`, held against answers worked by hand and by code of this file's.

THE LAW round 9 ruled (the lead, 2026-12-07 07:48, on E2K's design of 07:44): two poles,

    v[n] = (367/200) v[n-1] - (361/400) v[n-2] + w[n],   sigma_w = 167,943/1,000,

white at sigma 1477/1 before the change K. As `model.colour` takes it: LAW = (734, -361, 400, 167943, 1000). Its
marginal variance is COMPUTED from those rationals by Yule-Walker here, never held at 1477^2: 4.84e-6 below it, a
marginal sigma of 1476.9964.

THE START the lead ruled at 07:59 (STW found the burst of a start from two white frames, 16.77 gamma0 at K + 4): one
frame at K from the last white frame alone, v[K] = (734/761) v[K-1] + w', w' of sigma' = START = 19,497/50; the law
from K + 1. 734/761 is the law's own rho1, p1 / (q - p2).

WHAT IS HELD, each with what it alone would catch:
  - the law and its start on hand-worked cases of order 1 and 2, ties among them (a rounding of the wrong kind or
    place; a start that reads the frame two before);
  - the state against a 128-bit reference of the same start and law, within the bound the law's impulse response
    gives (a state rounded to whole samples, or with too few fraction bits), and each sample the reference rounded once;
  - the white stretch equal to `source.Noise`'s frames, frame for frame, under both profiles (another seed, word or
    table before the change);
  - every coloured frame against its rule: y[K] - rho1 y[K-1] is the start's innovation, and from K + 1
    y[n] - a1 y[n-1] - a2 y[n-2] the law's, each the source's draw for frame n to within the rounding's bound, both
    profiles (another law, start, word or table); its controls, the law moved by one in p1, another seed, another
    sigma', and the start from two white frames;
  - under order 1 a start of sigma_w is the law's first step, frame for frame;
  - the start's second moments from K on, worked exactly from the tables' own variances: the law's to 1e-5, and its
    peak; the start from two white frames, its control, 16.77 gamma0;
  - the same measured: 4,000 starts, each from its own draws, their variance at K to K + 8 against gamma0 within 4
    standard errors; the start from two white frames outside it;
  - the sample variance and lag-1 and lag-2 correlations against the law's, within 4 standard errors by Bartlett's
    formula (the colour STW's figure is for); its control, the white stream and another law;
  - a recording of the stream read back by `source.Replay`, frame for frame;
  - every refusal by name, SAMPLE_RANGE at the frame chosen innovations predict;
  - the module holds no float and imports nothing but the model.

WHAT IT CANNOT SEE: a law near this one passes the statistical tests (the residual test sees a change of one in p1);
the bound on the state is worked for this law and the hand-worked ones, not for every law the module takes; the
measured start sees a burst of several gamma0, not one of 1e-5, which only the exact working sees.
"""
import ast
import hashlib
import math
import os
from fractions import Fraction

import numpy as np
import pytest

from spec import constants as C
from model import colour, source, weights
from model.refusal import Refusal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAW = (734, -361, 400, 167943, 1000)
START = (19497, 50)
WHITE = (1477, 1)
PROFILES = ("s16x1", "s24x3")
SEED = 2026120703


def a1a2(law):
    return Fraction(law[0], law[2]), Fraction(law[1], law[2])


def rho1_of(law):
    """The law's lag-1 correlation, the start's coefficient: a1 / (1 - a2) = p1 / (q - p2)."""
    return Fraction(law[0], law[2] - law[1])


def autocovariance(law, lags, sw2=None):
    """The law's autocovariance at lags 0 .. lags - 1, exactly, by Yule-Walker: gamma_0 from the innovation's variance,
    gamma_1 = a1 gamma_0 / (1 - a2), gamma_k = a1 gamma_(k-1) + a2 gamma_(k-2)."""
    a1, a2 = a1a2(law)
    sw2 = Fraction(law[3], law[4]) ** 2 if sw2 is None else sw2
    g0 = sw2 * (1 - a2) / ((1 + a2) * ((1 - a2) ** 2 - a1 ** 2))
    out = [g0, a1 * g0 / (1 - a2)]
    while len(out) < lags:
        out.append(a1 * out[-1] + a2 * out[-2])
    return out[:lags]


def fixed_point_reference(law, before, innovations, bits, first=None):
    """The start and the law written again here at `bits` fraction bits, the rounding by `weights.round_half_even`:
    (states, samples) of one channel. With `first` None, the law alone from the two frames before (`colour.recurse`);
    else the start from the last frame before, its innovation `first`, then the law (`colour.begin`)."""
    p1, p2, q = law[0], law[1], law[2]
    s2, s1 = [v << bits for v in ([0, 0] + list(before))[-2:]]
    states, samples = [], []
    if first is not None:
        s2, s1 = s1, weights.round_half_even(p1 * s1, q - p2) + (first << bits)
        states.append(s1)
        samples.append(weights.round_half_even(s1, 1 << bits))
    for w in innovations:
        v = weights.round_half_even(p1 * s1 + p2 * s2, q) + (w << bits)
        s2, s1 = s1, v
        states.append(v)
        samples.append(weights.round_half_even(v, 1 << bits))
    return states, samples


def impulse_abs_sum(law, steps=4000):
    """The sum of |h_k| of the law's impulse response, in floats: the gain from a per-step error to the state."""
    a1, a2 = law[0] / law[2], law[1] / law[2]
    h1, h2, total = 1.0, 0.0, 1.0
    for _ in range(steps):
        h1, h2 = a1 * h1 + a2 * h2, h1
        total += abs(h1)
    return total


def table_var(sigma):
    return Fraction(*source.table_variance(source.gaussian_table(sigma[0], sigma[1], 32767)))


_streams = {}


def stream_of(profile, change, frames, law=LAW, seed=SEED, start=START):
    key = (profile, change, frames, law, seed, start)
    if key not in _streams:
        _streams[key] = list(colour.Drift(profile, seed, WHITE[0], WHITE[1], law, start, change, frames))
    return _streams[key]


# ------------------------------------------------------------ the law and its start

def test_e2k_colour_the_ruled_law_and_its_variance_computed_from_its_rationals():
    a1, a2 = a1a2(LAW)
    assert (a1, a2, Fraction(LAW[3], LAW[4])) == (Fraction(367, 200), Fraction(-361, 400), Fraction(167943, 1000))
    assert colour.order(LAW) == 2 and colour.check_law(LAW) == LAW
    g = autocovariance(LAW, 3)
    assert g[0] / Fraction(LAW[3], LAW[4]) ** 2 == Fraction(24352000, 314847)
    ratio = float(g[0] / 1477 ** 2) - 1
    rho1 = rho1_of(LAW)
    sp2 = g[0] * (1 - rho1 ** 2)
    print("E2K law: a1 %s, a2 %s, sigma_w %s; marginal variance %.3f, sigma %.4f, %.3e of 1477^2; rho1 %s = %.5f; "
          "|pole| %s; the start's sigma' for the marginal variance %.6f, ruled %s = %.2f"
          % (a1, a2, Fraction(LAW[3], LAW[4]), float(g[0]), math.sqrt(float(g[0])), ratio, rho1, float(rho1),
             math.sqrt(-float(a2)), math.sqrt(float(sp2)), Fraction(*START), START[0] / START[1]))
    assert abs(float(g[0]) - 2181518.444) < 1e-3 and round(math.sqrt(float(g[0])), 4) == 1476.9964
    assert -4.85e-6 < ratio < -4.83e-6, "the variance is 4.84e-6 below 1477^2, not held at it"
    assert rho1 == Fraction(734, 761) == g[1] / g[0] and round(float(rho1), 5) == 0.96452
    assert -a2 == Fraction(19, 20) ** 2 and round(math.sqrt(float(sp2)), 2) == START[0] / START[1]
    period = 2 * math.pi / math.acos(float(a1) / (2 * math.sqrt(-float(a2))))
    assert abs(period - 23.952) < 5e-4
    assert 0.95 ** 315 < 1e-7 < 0.95 ** 314 and 0.95 ** 865 < 2.0 ** -64 < 0.95 ** 864


# ------------------------------------------------------------ the recursion and the start, by hand

HAND = (
    # law, before, innovations, the samples worked by hand: colour.recurse
    ((1, 0, 2, 1, 1), [0], [2, 0, 0, 0], [2, 1, 0, 0]),             # 2, 1, 0.5, 0.25: 0.5 to even, 0
    ((1, 0, 2, 1, 1), [0], [3, 0, 0, 0], [3, 2, 1, 0]),             # 3, 1.5, 0.75, 0.375: 1.5 to even, 2
    ((1, 0, 2, 1, 1), [0], [-3, 0, 0, 0], [-3, -2, -1, 0]),         # -3, -1.5, -0.75, -0.375
    ((1, 0, 2, 1, 1), [5], [0, 1, 0], [2, 2, 1]),                   # 2.5, 2.25, 1.125: 2.5 to even, 2
    ((1, 0, 2, 1, 1), [0], [1, 1, 1, 0], [1, 2, 2, 1]),             # 1, 1.5, 1.75, 0.875: the state keeps its halves
    ((1, -1, 2, 1, 1), [0, 0], [4, 0, 0, 0, 0], [4, 2, -1, -2, 0]),  # 4, 2, 1 - 2, -0.5 - 1, -0.75 + 0.5
    ((1, -1, 2, 1, 1), [6, 2], [0, 0, 1], [-2, -2, 1]),             # 1 - 3, -1 - 1, -1 + 1 + 1
)

HAND_START = (
    # law, before, the start's innovation, the law's innovations, the samples worked by hand: colour.begin
    ((1, -1, 2, 1, 1), [2], 0, [0, 0], [1, -1, -1]),                # 2/3; (2/3 - 2)/2; (-2/3 - 2/3)/2: each -2/3
    ((1, -1, 2, 1, 1), [5, 7], 1, [0, 0], [3, -2, -3]),             # 7/3 + 1; (10/3 - 7)/2; (-11/6 - 10/3)/2
    ((1, -1, 2, 1, 1), [], 2, [0], [2, 1]),                         # 0 + 2; (2 - 0)/2: the frame before is zeros
    ((1, 0, 2, 1, 1), [5], 0, [1, 0], [2, 2, 1]),                   # order 1: 5/2 to even; 1.25 + 1; 1.125
)


def test_e2k_colour_the_law_and_its_start_give_the_hand_worked_samples():
    for law, before, innov, want in HAND:
        got = [f[0] for f in colour.recurse("s16x1", law, [(v,) for v in before], [(w,) for w in innov])]
        assert got == want, (law, before, innov, got)
        assert fixed_point_reference(law, before, innov, colour.FRACTION_BITS)[1] == want
    for law, before, first, innov, want in HAND_START:
        got = [f[0] for f in colour.begin("s16x1", law, [(v,) for v in before], (first,), [(w,) for w in innov])]
        assert got == want, (law, before, first, innov, got)
        assert fixed_point_reference(law, before, innov, colour.FRACTION_BITS, first)[1] == want
    print("E2K by hand: %d cases of the law and %d of its start, ties to even among them" % (len(HAND), len(HAND_START)))


def test_e2k_colour_control_a_rounding_or_a_start_of_another_kind_misses_the_hand_worked_samples():
    """The hand cases are chosen to catch: rounding a tie upward; rounding the state to whole samples each step; a
    start that is the law's step from the two frames before."""
    want_tie = HAND[0][3]
    upward = [math.floor(x + 0.5) for x in (2, 1, 0.5, 0.25)]          # HAND[0]'s exact values, a tie rounded up
    law, before, innov, want_half = HAND[4]
    whole = fixed_point_reference(law, before, innov, 0)[1]            # the state rounded to whole samples each step
    law, before, first, innov, want_start = HAND_START[1]
    as_law = fixed_point_reference(law, before, [first] + innov, 32)[1]
    print("CONTROL E2K by hand: a tie rounded upward gives %r where the hand gives %r; a whole-sample state %r where "
          "%r; the law's step for the start %r where %r" % (upward, want_tie, whole, want_half, as_law, want_start))
    assert upward != want_tie and whole != want_half and as_law != want_start


def test_e2k_colour_under_order_1_a_start_of_sigma_w_is_the_laws_first_step():
    law = (12, 0, 13, 7385, 13)                  # a = 12/13, sigma_w = 1477 * 5/13: the marginal sigma is 1477
    assert autocovariance(law, 1)[0] == 1477 ** 2
    for profile in PROFILES:
        frames, change = 2000, 700
        got = list(colour.Drift(profile, SEED, WHITE[0], WHITE[1], law, (7385, 13), change, frames))
        white = list(source.Noise(profile, SEED, WHITE[0], WHITE[1], frames))
        innov = source.Noise(profile, SEED, law[3], law[4], frames).from_frame(change)
        assert got == white[:change] + list(colour.recurse(profile, law, white[change - 2:change], innov))
    print("E2K order 1: a start of sigma_w is the law's first step, frame for frame, under both profiles")


def test_e2k_colour_the_state_is_the_128_bit_reference_within_the_bound_and_each_sample_is_rounded_once():
    innov = [f[0] for f in source.Noise("s16x1", SEED, LAW[3], LAW[4], 20000)]
    first = next(iter(source.Noise("s16x1", SEED + 1, START[0], START[1], 1)))[0]
    before = [1500, -800]
    got = [f[0] for f in colour.begin("s16x1", LAW, [(v,) for v in before], (first,), [(w,) for w in innov])]
    states32, samples32 = fixed_point_reference(LAW, before, innov, 32, first)
    states128, _ = fixed_point_reference(LAW, before, innov, 128, first)
    assert got == samples32, "the module is the start and the law this file writes again"
    bound = impulse_abs_sum(LAW) / 2                     # in units of 2^-32, from the state's half-unit roundings
    worst = max(abs(Fraction(a, 1 << 32) - Fraction(b, 1 << 128)) for a, b in zip(states32, states128)) * (1 << 32)
    near_half = sum(1 for b in states128 if abs(Fraction(b, 1 << 128) % 1 - Fraction(1, 2)) * (1 << 32) <= bound)
    differ = sum(1 for a, b in zip(samples32, states128) if a != weights.round_half_even(b, 1 << 128))
    print("E2K fixed point: the state within %.3f units of 2^-32 of the 128-bit reference over %d frames; the bound "
          "%.3f (impulse response's absolute sum %.3f); samples not the reference rounded once: %d, of %d within the "
          "bound of a half" % (float(worst), len(got), bound, 2 * bound, differ, near_half))
    assert worst <= bound and bound < 100, "the state's error is under 100 units of 2^-32: under 2.4e-8 of a sample"
    assert differ <= near_half and differ == 0


def test_e2k_colour_control_a_state_rounded_to_whole_samples_leaves_the_bound():
    innov = [f[0] for f in source.Noise("s16x1", SEED, LAW[3], LAW[4], 2000)]
    whole = fixed_point_reference(LAW, [0, 0], innov, 0, 0)[0]
    exact = fixed_point_reference(LAW, [0, 0], innov, 128, 0)[0]
    worst = max(abs(Fraction(a) - Fraction(b, 1 << 128)) for a, b in zip(whole, exact)) * (1 << 32)
    print("CONTROL E2K fixed point: a state of whole samples is %.3e units of 2^-32 from the reference; the bound is %.3f"
          % (float(worst), impulse_abs_sum(LAW) / 2))
    assert worst > impulse_abs_sum(LAW) / 2


# ------------------------------------------------------------ the stream

@pytest.mark.parametrize("profile", PROFILES)
def test_e2k_colour_before_the_change_the_stream_is_the_white_source_exactly(profile):
    frames, change = 3000, 1200
    got = stream_of(profile, change, frames)
    white = list(source.Noise(profile, SEED, WHITE[0], WHITE[1], frames))
    assert got[:change] == white[:change] and got[change:] != white[change:]
    assert stream_of(profile, frames, frames) == white, "a change at the end is the white source whole"
    assert all(type(f) is tuple and len(f) == C.PROFILES[profile]["channels"] for f in got)
    print("E2K %s: the first %d frames are source.Noise's, frame for frame" % (profile, change))


def residuals(frames, change, law, profile, seed=SEED, start=START):
    """For each frame from the change, its rule's residual against the source's draw for that frame, in rationals,
    channel by channel: at the change y[K] - rho1 y[K-1] - w'[K]; after it y[n] - a1 y[n-1] - a2 y[n-2] - w[n].
    Returns (the largest magnitude at the change, the largest after it, the count of frames)."""
    a1, a2 = a1a2(law)
    rho1 = rho1_of(law)
    firsts = source.Noise(profile, seed, start[0], start[1], len(frames)).from_frame(change)
    innov = source.Noise(profile, seed, law[3], law[4], len(frames)).from_frame(change + 1)
    at_k, after = Fraction(0), Fraction(0)
    first = next(firsts)
    for c in range(len(first)):
        y1 = frames[change - 1][c] if change >= 1 else 0
        at_k = max(at_k, abs(frames[change][c] - rho1 * y1 - first[c]))
    count = 1
    for k, w in enumerate(innov):
        n = change + 1 + k
        count += 1
        for c in range(len(w)):
            y2 = frames[n - 2][c] if n >= 2 else 0
            after = max(after, abs(frames[n][c] - a1 * frames[n - 1][c] - a2 * y2 - w[c]))
    return at_k, after, count


def residual_bound(law):
    """A sample is its state rounded once, within 1/2 + the state's error; so a residual is within
    (1 + |a1| + |a2|) times that (the start's, within (1 + rho1) times it, is less)."""
    a1, a2 = a1a2(law)
    return (1 + abs(a1) + abs(a2)) * (Fraction(1, 2) + Fraction(1, 1 << 25))


@pytest.mark.parametrize("profile", PROFILES)
def test_e2k_colour_every_coloured_frame_is_its_rule_driven_by_the_sources_draw(profile):
    frames = stream_of(profile, 1200, 3000)
    at_k, after, count = residuals(frames, 1200, LAW, profile)
    print("E2K %s: %d coloured frames, the start's and then the law's, each within the bound %.4f of its rule: %.4f "
          "at the change, %.4f after it" % (profile, count, float(residual_bound(LAW)), float(at_k), float(after)))
    assert count == 1800 and at_k <= residual_bound(LAW) and after <= residual_bound(LAW)
    if C.PROFILES[profile]["channels"] > 1:
        assert len({tuple(f[c] for f in frames[1200:1300]) for c in range(3)}) == 3, "each channel its own"


def test_e2k_colour_control_another_law_seed_or_start_leaves_the_residuals_bound():
    bound = residual_bound(LAW)
    moved = (LAW[0] + 1,) + LAW[1:]
    p1 = residuals(stream_of("s16x1", 1200, 3000, law=moved), 1200, LAW, "s16x1")[1]
    seed = residuals(stream_of("s16x1", 1200, 3000, seed=SEED + 1), 1200, LAW, "s16x1")[1]
    sigma = residuals(stream_of("s16x1", 1200, 3000, start=(1477, 1)), 1200, LAW, "s16x1")[0]
    white = stream_of("s16x1", 3000, 3000)
    innov = source.Noise("s16x1", SEED, LAW[3], LAW[4], 3000).from_frame(1200)
    two_white = white[:1200] + list(colour.recurse("s16x1", LAW, white[1198:1200], innov))
    old = residuals(two_white, 1200, LAW, "s16x1")[0]
    print("CONTROL E2K residual, judged by the ruled law and start: a stream of p1 = %d, largest residual after the "
          "change %.3f; another seed %.1f; a start of sigma' 1477, at the change %.1f; the law's step from two white "
          "frames at the change %.1f; the bound %.4f" % (moved[0], float(p1), float(seed), float(sigma), float(old),
                                                         float(bound)))
    assert min(p1, seed, sigma, old) > bound


def moments_from(white_var, start_var, sw2, steps=3000, old=False):
    """Var x_n / gamma0 and Cov(x_n, x_(n-1)) / gamma1 for n = K .. K + steps, exactly, from the white frames' variance,
    the start's innovation's and the law's. `old`: the law's step from the two white frames in the start's place."""
    a1, a2 = a1a2(LAW)
    g0, g1 = autocovariance(LAW, 2, sw2)
    if old:
        v1, c = (a1 * a1 + a2 * a2) * white_var + sw2, a1 * white_var
    else:
        rho1 = rho1_of(LAW)
        v1, c = rho1 * rho1 * white_var + start_var, rho1 * white_var
    v2, out = white_var, [(v1 / g0, c / g1)]
    for _ in range(steps):
        vn = a1 * a1 * v1 + 2 * a1 * a2 * c + a2 * a2 * v2 + sw2
        c, v2, v1 = a1 * v1 + a2 * c, v1, vn
        out.append((v1 / g0, c / g1))
    return out


def test_e2k_colour_from_the_start_on_the_second_moments_are_the_laws_to_1e_5():
    white, sp, sw = table_var(WHITE), table_var(START), table_var(LAW[3:])
    for label, have, want in (("1477", white, Fraction(1477) ** 2), ("sigma'", sp, Fraction(*START) ** 2),
                              ("sigma_w", sw, Fraction(*LAW[3:]) ** 2)):
        assert abs(have / want - 1) < Fraction(1, 10 ** 18), label
    new = moments_from(white, sp, sw)
    dv = [abs(float(v - 1)) for v, _c in new]
    dc = [abs(float(c - 1)) for _v, c in new]
    print("E2K the start, worked exactly from the tables' variances: Var / gamma0 at K .. K+3 %s; the largest "
          "|Var / gamma0 - 1| from K on %.3e, at K+%d; the largest |Cov / gamma1 - 1| %.3e"
          % (", ".join("%.9f" % float(v) for v, _c in new[:4]), max(dv), dv.index(max(dv)), max(dc)))
    assert abs(float(new[0][0]) - 1.000004669) < 1e-9
    assert max(dv[1:]) < dv[0], "no higher after K"
    assert max(dv) < 1e-5 and max(dc) < 1e-5


def test_e2k_colour_control_the_start_from_two_white_frames_bursts():
    old = moments_from(table_var(WHITE), table_var(START), table_var(LAW[3:]), steps=40, old=True)
    v = [float(x) for x, _c in old]
    print("CONTROL E2K the law's step from two independent white frames: Var / gamma0 at K .. K+5 %s; peak %.4f at K+%d"
          % (", ".join("%.2f" % x for x in v[:6]), max(v), v.index(max(v))))
    assert round(max(v), 2) == 16.77 and v.index(max(v)) == 4


def measured_starts(starts, old=False, after=8):
    """`starts` starts, each from its own draws: the last two white frames, the start's innovation and the law's,
    each from a source of its own seed, so that no two share a word. Returns an array (starts, after + 1) of the
    frames K .. K + after. `old`: the law's step from the two white frames in the start's place."""
    white = list(source.Noise("s16x1", SEED + 10, WHITE[0], WHITE[1], 2 * starts))
    firsts = list(source.Noise("s16x1", SEED + 11, START[0], START[1], starts))
    innov = list(source.Noise("s16x1", SEED + 12, LAW[3], LAW[4], (after + 1) * starts))
    out = np.empty((starts, after + 1))
    for i in range(starts):
        before = white[2 * i:2 * i + 2]
        if old:
            frames = colour.recurse("s16x1", LAW, before, innov[(after + 1) * i:(after + 1) * (i + 1)])
        else:
            frames = colour.begin("s16x1", LAW, before, firsts[i], innov[(after + 1) * i:(after + 1) * i + after])
        out[i] = [f[0] for f in frames]
    return out


def start_z(x):
    g0 = float(autocovariance(LAW, 1)[0])
    var = (x * x).mean(axis=0) / g0
    return var, (var - 1) / math.sqrt(2 / x.shape[0])


def test_e2k_colour_measured_the_start_holds_the_laws_variance():
    var, z = start_z(measured_starts(4000))
    print("E2K the start measured over 4,000 starts: Var / gamma0 at K .. K+8 %s; in standard errors %s"
          % (", ".join("%.3f" % v for v in var), ", ".join("%+.2f" % v for v in z)))
    assert np.all(np.abs(z) < 4)


def test_e2k_colour_control_measured_the_start_from_two_white_frames_does_not():
    var, z = start_z(measured_starts(4000, old=True))
    print("CONTROL E2K the law's step from two white frames, measured over 4,000 starts: Var / gamma0 at K .. K+8 %s"
          % ", ".join("%.2f" % v for v in var))
    assert np.max(z) > 4


def bartlett_se(rho, k, n):
    """The standard error of a sample autocorrelation at lag k of n samples, by Bartlett's formula, from the law's rho."""
    lags = len(rho)

    def r(j):
        j = abs(j)
        return rho[j] if j < lags else 0.0
    total = sum((r(j + k) + r(j - k) - 2 * r(j) * r(k)) ** 2 for j in range(-lags + 1, lags))
    return math.sqrt(total / n)


def second_order(x, law):
    """Sample variance and lag-1, lag-2 correlations of x, each against the law's, in standard errors."""
    g = [float(v) for v in autocovariance(law, 600)]
    rho = [v / g[0] for v in g]
    n = len(x)
    x = x.astype(np.float64)
    var = float(np.mean(x * x))
    se_var = math.sqrt(2 * (g[0] ** 2 + 2 * sum(v * v for v in g[1:])) / n)    # Bartlett's, at lag 0, mean known
    out = {"var": (var, g[0], (var - g[0]) / se_var)}
    for k in (1, 2):
        rk = float(np.mean(x[:-k] * x[k:])) / var
        out["rho%d" % k] = (rk, rho[k], (rk - rho[k]) / bartlett_se(rho, k, n))
    return out


def test_e2k_colour_the_streams_second_order_statistics_are_the_laws():
    frames, change = 202000, 2000
    x = np.array([f[0] for f in stream_of("s16x1", change, frames, seed=SEED + 2)][change:])
    got = second_order(x, LAW)
    print("E2K second order, %d frames from the change: %s" % (
        len(x), "; ".join("%s %.5f against %.5f, %+.2f se" % (k, *v) for k, v in got.items())))
    assert all(abs(v[2]) < 4 for v in got.values())


def test_e2k_colour_control_the_white_stream_and_another_law_are_not_the_laws_second_order():
    frames, change = 202000, 2000
    other = (700, -361, 400, 167943, 1000)
    for label, law, ch in (("white", LAW, frames), ("a1 = 7/4", other, change)):
        stream = stream_of("s16x1", ch, frames, law=law, seed=SEED + 2)
        x = np.array([f[0] for f in stream][change:])
        got = second_order(x, LAW)
        worst = max(abs(v[2]) for v in got.values())
        print("CONTROL E2K second order, the %s stream judged by the ruled law: %s" % (
            label, "; ".join("%s %+.1f se" % (k, v[2]) for k, v in got.items())))
        assert worst > 4, label
    _streams.clear()


@pytest.mark.parametrize("profile", PROFILES)
def test_e2k_colour_a_recording_of_the_stream_reads_back_frame_for_frame(profile, tmp_path):
    frames = stream_of(profile, 1200, 3000)
    path = str(tmp_path / "e2k.rec")
    assert source.record(profile, frames, path) == 3000
    assert list(source.Replay(profile, path)) == frames
    data = open(path, "rb").read()
    assert data[24:56] == hashlib.sha256(source.stream_bytes(profile, frames)).digest()
    again = list(colour.Drift(profile, SEED, WHITE[0], WHITE[1], LAW, START, 1200, 3000))
    assert again == frames, "the same seed, the same stream"


# ------------------------------------------------------------ the refusals

def test_e2k_colour_every_refusal_by_name():
    good = dict(profile_name="s16x1", seed=SEED, sigma_num=1477, sigma_den=1, law=LAW, start=START, change=10,
                frames=20)
    cases = [
        ("an unknown profile", dict(profile_name="s8x1"), "PROFILE_UNKNOWN"),
        ("a seed past 64 bits", dict(seed=1 << 64), "SEED_RANGE"),
        ("a white sigma below 1", dict(sigma_num=1, sigma_den=2), "NOISE_SIGMA"),
        ("a negative frame count", dict(frames=-1), "STREAM_LENGTH"),
        ("a law of four ints", dict(law=LAW[:4]), "NOISE_SIGMA"),
        ("a law with a float", dict(law=(734.0,) + LAW[1:]), "NOISE_SIGMA"),
        ("a law with a bool", dict(law=(True,) + LAW[1:]), "NOISE_SIGMA"),
        ("a law that is a list", dict(law=list(LAW)), "NOISE_SIGMA"),
        ("a q of 0", dict(law=(0, 0, 0, 1, 1)), "NOISE_SIGMA"),
        ("|p2| = q", dict(law=(0, -400, 400, 1, 1)), "NOISE_SIGMA"),
        ("p1 + p2 = q", dict(law=(761, -361, 400, 1, 1)), "NOISE_SIGMA"),
        ("p2 - p1 = q", dict(law=(-761, -361, 400, 1, 1)), "NOISE_SIGMA"),
        ("order 1 at a = 1", dict(law=(400, 0, 400, 1, 1)), "NOISE_SIGMA"),
        ("sigma_w below 1", dict(law=LAW[:3] + (999, 1000)), "NOISE_SIGMA"),
        ("sigma_w too wide for s16x1", dict(law=LAW[:3] + (5000, 1)), "NOISE_RANGE"),
        ("a start that is not a pair", dict(start=(19497,)), "NOISE_SIGMA"),
        ("a start that is a list", dict(start=list(START)), "NOISE_SIGMA"),
        ("a start of None", dict(start=None), "NOISE_SIGMA"),
        ("a start with a float", dict(start=(389.94, 1)), "NOISE_SIGMA"),
        ("a start below 1", dict(start=(1, 2)), "NOISE_SIGMA"),
        ("a start too wide for s16x1", dict(start=(5000, 1)), "NOISE_RANGE"),
        ("a change past the end", dict(change=21), "STREAM_LENGTH"),
        ("a change before the start", dict(change=-1), "STREAM_LENGTH"),
        ("a change that is not an int", dict(change=10.0), "STREAM_LENGTH"),
        ("a bad law before a bad start", dict(law=LAW[:4], start=None), "NOISE_SIGMA"),
        ("a bad start before a bad change", dict(start=(5000, 1), change=-1), "NOISE_RANGE"),
    ]
    for what, change, name in cases:
        with pytest.raises(Refusal) as e:
            colour.Drift(**dict(good, **change))
        assert e.value.name == name, what
    assert colour.check_law((760, -361, 400, 1, 1)) and colour.check_law((-760, -361, 400, 1, 1))
    assert colour.check_law((399, 0, 400, 1, 1)) and colour.order((399, 0, 400, 1, 1)) == 1
    print("E2K refusals: %d cases, each by its name; the stability triangle's edges taken just inside" % len(cases))


def test_e2k_colour_a_sample_outside_the_range_is_refused_at_the_frame_the_innovations_predict():
    law = (399, 0, 400, 1, 1)
    top = C.PROFILES["s16x1"]["sample_max"]
    got = colour.recurse("s16x1", law, [], [(top,), (top,), (top,)])
    assert next(got) == (top,)                     # 32,767 from a zero state
    with pytest.raises(Refusal) as e:              # 32,685.08... + 32,767: past the range at the second frame
        next(got)
    assert e.value.name == "SAMPLE_RANGE"
    got = colour.begin("s16x1", law, [(top,)], (top,), [])
    with pytest.raises(Refusal) as e:              # the start: 32,685.08... + 32,767, past the range at once
        next(got)
    assert e.value.name == "SAMPLE_RANGE"
    for call in (lambda: list(colour.recurse("s16x1", LAW, [], [(1, 2)])),
                 lambda: list(colour.begin("s16x1", LAW, [], (1, 2), []))):
        with pytest.raises(Refusal) as e:
            call()
        assert e.value.name == "CHANNELS"
    for call in (lambda: list(colour.recurse("s16x1", LAW, [(top + 1,)], [(0,)])),
                 lambda: list(colour.begin("s16x1", LAW, [(top + 1,)], (0,), []))):
        with pytest.raises(Refusal) as e:
            call()
        assert e.value.name == "SAMPLE_RANGE"
    print("E2K refusals while running: SAMPLE_RANGE at the second frame of 32,767s under a = 399/400, and at the "
          "start; CHANNELS; a frame before out of range")


def test_e2k_colour_the_module_holds_no_float_and_imports_only_the_model():
    with open(os.path.join(ROOT, "model", "colour.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    imported = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported |= {a.name.split(".")[0] for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            imported.add((node.module or "").split(".")[0])
        assert not isinstance(node, ast.Div), "a true division"
        assert not (isinstance(node, ast.Constant) and isinstance(node.value, (float, complex))), "a float constant"
        assert not (isinstance(node, ast.Name) and node.id in ("float", "round", "hash", "id", "set", "frozenset"))
    assert imported == {"model"}
