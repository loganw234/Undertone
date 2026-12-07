"""The whitened matched filter in coloured Gaussian noise: D0 row D8's third limit, given a figure.

THE CASE. On each channel the noise is a stationary Gaussian autoregression of order 1 or 2,

    v[n] = a1 v[n-1] + a2 v[n-2] + w[n],     w white Gaussian of standard deviation sigma_w,

the channels independent. A pulse s, known in shape and amplitude, is tested at a known
arrival time by a filter of T taps, the core's window. Then (docs/sources/D8-coloured.md,
docs/model/stw.md), summed over channels:

    the optimal filter within the window    h = C^-1 s          C the WINDOW's T x T covariance
    its detection index                     d^2 = s^T C^-1 s
    any filter h                            d_h = (h . s) / sqrt(h^T C h)
    either one                              Pd = Q(Q^-1(Pfa) - d)

A law is NAMED by (a1, a2, sigma_w). Its marginal variance is computed from them,

    gamma0 = sigma_w^2 (1 - a2) / ((1 + a2) ((1 - a2)^2 - a1^2)),

and never held to a round number. One pole is a2 = 0.

THE WINDOW'S INVERSE, IN CLOSED FORM. sigma_w^2 C^-1 is a band Toeplitz matrix of width 2:
diagonal 1 + a1^2 + a2^2, first off-diagonal a1 a2 - a1, second off-diagonal -a2. Its two
ends differ, the same at each end by persymmetry: (0,0) = 1, (1,1) = 1 + a1^2, (0,1) = -a1.
With a2 = 0 it is the one-pole tridiagonal. Derived in docs/model/stw.md; the tests hold
C times it equal to the identity exactly, in rationals.

EXACT ARITHMETIC, AND WHERE IT ENDS. Every value is taken at its exact value, as a
`fractions.Fraction`: an int or a Fraction as itself, a float as the binary fraction it holds.
Every sum, quadratic form and ratio is worked exactly. Where a float is needed it is rounded
once, to the exact rational's nearest float: a coefficient of `whitened_coefficients`, d^2
(num^2 / quad in `deflection`, `whitened_d2` in `figure`), and h^T C h in `threshold_known`.
d is the IEEE square root of the rounded d^2, so it is the same float on every platform,
whatever numpy's summation order. That is two roundings, not one: d can differ in its last
place from the nearest float to the exact root. A threshold is sqrt(float(h^T C h)) times
`q_inv(pfa)`, and a Pd is `stats.theory`'s Q of a float. Those are floating point, not exact.

THE WINDOW IS NOT THE STREAM. The chapter's optimum acts on the whole stream (its 14.45b) and
reaches two samples beyond the pulse at each end. A pulse whose two end samples at each end
are zero is held as well by a window as by the stream; any other is not, and the figure here
is the window's.

THE CONTRACT. `Colour`, `NAMED`, `whitened_coefficients`, `deflection`, `threshold_known` and
`check_whitened` are what E2K's seam test calls, ruled by the lead on 2026-12-07. A change to
them goes through the lead. The rest of this file is its own.

TEST STREAMS ONLY. `ar_noise` makes this package's test streams, as `stats.synth` does: numpy's
generator, a Gaussian in floating point, the recursion in float64, each sample rounded once. It
is not the instrument's generator, which is the model's.

Limits.
  - Stationary noise only. A stream that begins, or changes colour, at a frame is outside every
    formula here until its start has died away (docs/model/stw.md, "The start").
  - Gaussian noise. The model's discrete Gaussian, its integer rounding and its fixed-point
    recursion are bounded in docs/model/stw.md, not measured by anything here.
  - Order 1 or 2, every channel independent of every other. A window of at least 4 taps.
  - A test at one known index. A detector sliding over a stream is not described.

Nothing here imports from `model/`.
"""
import collections
import math
from fractions import Fraction

import numpy as np

from stats import tolerance
from stats.errors import StatRefusal
from stats.matched import profile_facts
from stats.theory import _number, _probability, pd_matched, q_inv

Colour = collections.namedtuple("Colour", ["ar", "sigma_w"])
Colour.__doc__ = """One channel's law: ar is (a1,) or (a1, a2); sigma_w is the innovation's standard deviation."""

Named = collections.namedtuple("Named", ["colour", "white_sigma", "pulse", "amplitude", "taps", "pfa", "profile"])

# The colour ruled for round 9's colour try, on parcel E2K's law (the lead, 2026-12-07 07:48).
# The marginal sigma is COMPUTED from these, 1476.9964; it is not 1477.
NAMED = Named(colour=Colour(ar=(Fraction(367, 200), Fraction(-361, 400)), sigma_w=Fraction(167943, 1000)),
              white_sigma=Fraction(1477), pulse="e0", amplitude=1, taps=64, pfa=0.01, profile="s16x1")

MIN_TAPS = 4
_EXACT_INT = 2 ** 53


# --------------------------------------------------------------------- reading what is passed in

def _value(x, what, exact):
    """The number's exact value as a Fraction, or a refusal. With `exact`, a float is refused."""
    if isinstance(x, (bool, np.bool_)):
        raise StatRefusal("VALUE_TYPE", "%s is %r: a bool is not a number here" % (what, x))
    if isinstance(x, (int, np.integer)):
        x = int(x)
        if abs(x) > _EXACT_INT:
            raise StatRefusal("INEXACT_INPUT", "%s is %d, beyond 2^53" % (what, x))
        return Fraction(x)
    if isinstance(x, Fraction):
        return x
    if isinstance(x, (float, np.floating)):
        if exact:
            raise StatRefusal("VALUE_TYPE", "%s is the float %r; exact=True takes ints and Fractions" % (what, x))
        x = float(x)
        if not math.isfinite(x):
            raise StatRefusal("NOT_FINITE", "%s is %r" % (what, x))
        return Fraction(x)
    raise StatRefusal("VALUE_TYPE", "%s is %r" % (what, x))


def _rows(values, what, exact):
    """(the rows, each a list of Fractions; True when one row was passed). One or two dimensions."""
    if isinstance(values, np.ndarray):
        if values.ndim not in (1, 2):
            raise StatRefusal("SHAPE", "%s has %d dimensions" % (what, values.ndim))
        raw = values.tolist()
    elif isinstance(values, (list, tuple)):
        raw = list(values)
    else:
        raise StatRefusal("SHAPE", "%s is not a sequence: %r" % (what, values))
    if not raw:
        raise StatRefusal("SHAPE", "%s is empty" % what)
    nested = [isinstance(r, (list, tuple, np.ndarray)) for r in raw]
    if all(nested):
        rows, one = [r.tolist() if isinstance(r, np.ndarray) else list(r) for r in raw], False
    elif not any(nested):
        rows, one = [raw], True
    else:
        raise StatRefusal("SHAPE", "%s mixes rows and bare values" % what)
    width = len(rows[0])
    for r in rows:
        if len(r) != width:
            raise StatRefusal("SHAPE", "%s has rows of %d and %d values" % (what, width, len(r)))
        if any(isinstance(v, (list, tuple, np.ndarray)) for v in r):
            raise StatRefusal("SHAPE", "%s has more than two dimensions" % what)
    if width < MIN_TAPS:
        raise StatRefusal("SHAPE", "%s has %d taps; the closed form needs at least %d" % (what, width, MIN_TAPS))
    return [[_value(v, what, exact) for v in r] for r in rows], one


def _law(colour, exact=False):
    """(a1, a2, sigma_w) as Fractions, a2 = 0 for one pole; or a refusal."""
    if not isinstance(colour, Colour):
        raise StatRefusal("VALUE_TYPE", "a colour is a stats.coloured.Colour, not %r" % (colour,))
    ar = colour.ar
    if not isinstance(ar, (tuple, list)) or len(ar) not in (1, 2):
        raise StatRefusal("SHAPE", "ar is %r: one coefficient or two" % (ar,))
    a1 = _value(ar[0], "a1", exact)
    a2 = _value(ar[1], "a2", exact) if len(ar) == 2 else Fraction(0)
    sigma_w = _value(colour.sigma_w, "sigma_w", exact)
    if not sigma_w > 0:
        raise StatRefusal("SIGMA", "sigma_w is %r, not positive" % (colour.sigma_w,))
    if not (abs(a2) < 1 and a1 + a2 < 1 and a2 - a1 < 1):
        raise StatRefusal("SIGMA", "ar %r is outside the stationary triangle |a2| < 1, a1 + a2 < 1, a2 - a1 < 1: "
                                   "its marginal sigma is not a positive finite number" % (tuple(ar),))
    return a1, a2, sigma_w


def _laws(colours, count, exact=False):
    if isinstance(colours, Colour):
        return [_law(colours, exact)] * count
    if not isinstance(colours, (list, tuple)) or not all(isinstance(c, Colour) for c in colours):
        raise StatRefusal("VALUE_TYPE", "colours is a Colour or a sequence of them, not %r" % (colours,))
    if len(colours) != count:
        raise StatRefusal("SHAPE", "%d colour(s) for %d row(s)" % (len(colours), count))
    return [_law(c, exact) for c in colours]


def _all_zero(rows):
    return all(v == 0 for r in rows for v in r)


# --------------------------------------------------------------------- the law's own figures

def marginal_variance(colour):
    """gamma0, the stationary variance, as a Fraction: exact for a rational law."""
    a1, a2, sigma_w = _law(colour)
    return sigma_w * sigma_w * (1 - a2) / ((1 + a2) * ((1 - a2) ** 2 - a1 * a1))


def correlations(colour, count):
    """rho[0..count-1] as Fractions: rho[0] = 1, rho[1] = a1 / (1 - a2), rho[k] = a1 rho[k-1] + a2 rho[k-2].

    Refused: SHAPE for a `count` that is not an int of at least 1; the law's own refusals.
    """
    if type(count) is not int or count < 1:
        raise StatRefusal("SHAPE", "count is %r, not an int of at least 1" % (count,))
    a1, a2, _ = _law(colour)
    return _rho(a1, a2, count)


def _rho(a1, a2, count):
    r = [Fraction(1), a1 / (1 - a2)]
    while len(r) < count:
        r.append(a1 * r[-1] + a2 * r[-2])
    return r[:count]


def covariance(colour, taps):
    """The window's covariance, gamma0 rho[|i - j|], as a list of rows of Fractions."""
    if type(taps) is not int or taps < MIN_TAPS:
        raise StatRefusal("SHAPE", "taps is %r, not an int of at least %d" % (taps, MIN_TAPS))
    g0 = marginal_variance(colour)
    r = correlations(colour, taps)
    return [[g0 * r[abs(i - j)] for j in range(taps)] for i in range(taps)]


def _qprime_times(a1, a2, x):
    """sigma_w^2 C^-1 x, from the closed form, in Fractions."""
    t = len(x)
    d0, d1, d2 = 1 + a1 * a1 + a2 * a2, a1 * a2 - a1, -a2

    def at(i):
        return x[i] if 0 <= i < t else 0
    out = [d0 * x[i] + d1 * (at(i - 1) + at(i + 1)) + d2 * (at(i - 2) + at(i + 2)) for i in range(t)]
    # The two ends: (0,0) = 1, (0,1) = (1,0) = -a1, (1,1) = 1 + a1^2, and the same mirrored.
    for first, second in ((0, 1), (t - 1, t - 2)):
        out[first] += (1 - d0) * x[first] + (-a1 - d1) * x[second]
        out[second] += (-a1 - d1) * x[first] + (1 + a1 * a1 - d0) * x[second]
    return out


def precision(colour, taps):
    """The window's inverse covariance from the closed form, as a list of rows of Fractions."""
    if type(taps) is not int or taps < MIN_TAPS:
        raise StatRefusal("SHAPE", "taps is %r, not an int of at least %d" % (taps, MIN_TAPS))
    a1, a2, sigma_w = _law(colour)
    s2 = sigma_w * sigma_w
    cols = []
    for j in range(taps):
        e = [Fraction(0)] * taps
        e[j] = Fraction(1)
        cols.append([v / s2 for v in _qprime_times(a1, a2, e)])
    return [[cols[j][i] for j in range(taps)] for i in range(taps)]


def _quad(h, a1, a2, sigma_w):
    """h^T C h for one row, exactly: gamma0 (R(0) + 2 sum over k > 0 of rho[k] R(k)), R the row's autocorrelation."""
    t = len(h)
    r = _rho(a1, a2, t)
    g0 = sigma_w * sigma_w * (1 - a2) / ((1 + a2) * ((1 - a2) ** 2 - a1 * a1))
    total = sum(v * v for v in h)
    for k in range(1, t):
        rk = sum(h[i] * h[i + k] for i in range(t - k))
        if rk:
            total += 2 * r[k] * rk
    return g0 * total


# --------------------------------------------------------------------- the contract

def whitened_coefficients(pulse_rows, colours, exact=False):
    """The optimal filter within the window, in the correlation form: oldest sample first.

    `pulse_rows`: the pulse at unit amplitude, one row of `taps` numbers or a sequence of rows,
    one per channel. `colours`: one Colour for every row, or one per row.

    Returns row c = sigma_ref^2 C_c^-1 s_c, one scale for the whole set, sigma_ref the first
    row's sigma_w (for one row, sigma_w^2 C^-1 s). Any positive scale of the whole set has the
    same d. With exact=False a float64 array of the set's shape; with exact=True nested lists of
    Fractions of the same shape, and every input must be an int or a Fraction.

    Refused: SHAPE, VALUE_TYPE, NOT_FINITE, SIGMA, ZERO_SET (every row zero), INEXACT_INPUT.
    """
    rows, one = _rows(pulse_rows, "pulse_rows", exact)
    laws = _laws(colours, len(rows), exact)
    if _all_zero(rows):
        raise StatRefusal("ZERO_SET", "every sample of the pulse is zero")
    ref = laws[0][2] * laws[0][2]
    out = []
    for (a1, a2, sigma_w), r in zip(laws, rows):
        scale = ref / (sigma_w * sigma_w)
        out.append([scale * v for v in _qprime_times(a1, a2, r)])
    if exact:
        return out[0] if one else out
    arr = np.array([[float(v) for v in r] for r in out], dtype=np.float64)
    return arr[0] if one else arr


def deflection(coeffs, injected, colours):
    """d of any filter in the coloured noise: (sum h_c . s_c) / sqrt(sum h_c^T C_c h_c).

    `coeffs`: any coefficient set, real or quantised. `injected`: the samples actually added,
    the same shape. C_c is colour c's stationary window covariance; channels are independent.
    The ratio d^2 = num^2 / quad is worked exactly and rounded once; d is its IEEE square root,
    the same float on every platform, which can differ in its last place from the nearest float
    to the exact root. It can be negative, as `stats.theory.deflection`.

    Refused: SHAPE, VALUE_TYPE, NOT_FINITE, SIGMA, ZERO_SET (coeffs all zero), INEXACT_INPUT.
    SHAPE when `coeffs` and `injected` differ in shape: one row against a sequence of rows, a
    different number of rows, or a different width.
    """
    h, one_h = _rows(coeffs, "coeffs", False)
    s, one_s = _rows(injected, "injected", False)
    if one_h != one_s or len(h) != len(s) or len(h[0]) != len(s[0]):
        raise StatRefusal("SHAPE", "coeffs and injected differ in shape")
    laws = _laws(colours, len(h))
    if _all_zero(h):
        raise StatRefusal("ZERO_SET", "every coefficient is zero")
    num = sum(a * b for hr, sr in zip(h, s) for a, b in zip(hr, sr))
    quad = sum(_quad(hr, *law) for hr, law in zip(h, laws))
    d = math.sqrt(float(num * num / quad))
    return -d if num < 0 else d


def threshold_known(pfa, coeffs, colours):
    """Q^-1(pfa) sqrt(sum h_c^T C_c h_c): the level the stationary noise's score exceeds with probability pfa.

    In the units of the score sum h . x, before any shift the model applies to its score. The
    quadratic form is worked exactly and rounded once; its IEEE square root is then multiplied by
    `q_inv(pfa)`, a float worked in floating point, so the threshold is not exact.
    Refused: PROBABILITY_RANGE, VALUE_TYPE, NOT_FINITE, SHAPE, SIGMA, ZERO_SET, INEXACT_INPUT.
    """
    pfa = _probability(pfa, "pfa")
    h, _ = _rows(coeffs, "coeffs", False)
    laws = _laws(colours, len(h))
    if _all_zero(h):
        raise StatRefusal("ZERO_SET", "every coefficient is zero")
    quad = sum(_quad(hr, *law) for hr, law in zip(h, laws))
    return q_inv(pfa) * math.sqrt(float(quad))


def check_whitened(found, n, pfa, d_claim, d_rival, m=None, z=tolerance.Z_GATE):
    """`stats.tolerance.check_efficiency` for a claimed figure, refused when it cannot tell the claim from its rival.

    `d_claim` is `deflection` of the set the detector ran; `d_rival` that of the rival set (the
    frozen model's). With `m` given, pass as `pfa` the `pfa_effective` of
    `stats.recovery.threshold_from_scores`. The rule (the lead, 2026-12-07 07:35): when the catch
    margin, (z + 4) se, exceeds the gap between the two predicted efficiencies, a pass would say
    nothing about which of the two ran, and the check is refused TOLERANCE_UNDEFINED.

    Returns check_efficiency's dict plus `rival` (the rival's predicted efficiency), `gap` and
    `catch_margin`. Refused in this order, as the code runs:
      1. `pd_matched`, of `pfa`, `d_claim` and `d_rival`: PROBABILITY_RANGE, VALUE_TYPE, NOT_FINITE;
      2. `tolerance.catch_margin`, of `n`, `m` and `z`: COUNT_RANGE, TOO_FEW_NOISE_SCORES,
         VALUE_TYPE, NOT_FINITE, and TOLERANCE_UNDEFINED when n Pd (1 - Pd) is below 25;
      3. the rule: TOLERANCE_UNDEFINED;
      4. `check_efficiency`, where only `found` is still unchecked: COUNT_RANGE.
    So a bad `found` at sizes the rule refuses is refused TOLERANCE_UNDEFINED, not COUNT_RANGE.
    """
    expected = pd_matched(pfa, d_claim)
    rival = pd_matched(pfa, d_rival)
    gap = abs(expected - rival)
    margin = tolerance.catch_margin(pfa, d_claim, n, m, z)
    if margin > gap:
        raise StatRefusal("TOLERANCE_UNDEFINED",
                          "the catch margin %.5f exceeds the gap %.5f between the claim (%.5f) and its rival (%.5f): "
                          "at these sizes a pass cannot tell them apart" % (margin, gap, expected, rival))
    out = tolerance.check_efficiency(found, n, pfa, d_claim, m, z)
    out.update(rival=rival, gap=gap, catch_margin=margin)
    return out


# --------------------------------------------------------------------- this module's own

def whitened_d2(injected, colours):
    """d^2 of the window's optimum, sum s_c^T C_c^-1 s_c, as a Fraction: exact for rational inputs."""
    s, _ = _rows(injected, "injected", False)
    laws = _laws(colours, len(s))
    if _all_zero(s):
        raise StatRefusal("ZERO_SET", "every sample of the pulse is zero")
    total = Fraction(0)
    for (a1, a2, sigma_w), r in zip(laws, s):
        total += sum(a * b for a, b in zip(r, _qprime_times(a1, a2, r))) / (sigma_w * sigma_w)
    return total


def figure(pfa, injected, colours):
    """The two figures: the matched filter of the injected samples (the frozen model's set) and the whitened filter.

    Returns d_matched, pd_matched, d_whitened, pd_whitened and gap (pd_whitened - pd_matched).
    d_whitened is the IEEE square root of the exact d^2 rounded once, and d_matched is `deflection`'s:
    each the same float on every platform, and each can differ in its last place from the nearest
    float to the exact root. The Pd are `stats.theory`'s, in floating point.
    """
    pfa = _probability(pfa, "pfa")
    d_w = math.sqrt(float(whitened_d2(injected, colours)))
    d_m = deflection(injected, injected, colours)
    p_w, p_m = pd_matched(pfa, d_w), pd_matched(pfa, d_m)
    return {"d_matched": d_m, "pd_matched": p_m, "d_whitened": d_w, "pd_whitened": p_w, "gap": p_w - p_m}


def ar_noise(profile_name, frames, colours, seed, piece=12_800):
    """TEST STREAMS ONLY: rounded stationary autoregressive noise, an int32 array (frames, channels).

    The stream is frames / piece independent pieces of `piece` frames, each begun stationary by
    a joint draw of its first two samples (v0 at the marginal sigma, v1 = rho1 v0 plus the rest at
    sigma sqrt(1 - rho1^2)), then the recursion, in float64, elementwise across the pieces, with
    no BLAS: the floats are IEEE's on every platform. Each sample is rounded half to even once.
    A window that lies wholly in one piece sees the stationary law; one across a piece's edge
    does not, so lay trials on a grid that divides `piece`. Each channel is its own draw.
    """
    channels, low, high = profile_facts(profile_name)
    for value, what, least in ((frames, "frames", 1), (piece, "piece", 2)):
        if type(value) is not int or value < least:
            raise StatRefusal("SHAPE", "%s is %r" % (what, value))
    if frames % piece:
        raise StatRefusal("SHAPE", "frames %d is not a whole number of pieces of %d" % (frames, piece))
    if type(seed) is not int or seed < 0:
        raise StatRefusal("VALUE_TYPE", "seed is %r, not a non-negative int" % (seed,))
    laws = _laws(colours, channels)
    rng = np.random.Generator(np.random.PCG64(seed))
    pieces = frames // piece
    out = np.empty((frames, channels), dtype=np.int32)
    for c, (a1, a2, sigma_w) in enumerate(laws):
        g0 = sigma_w * sigma_w * (1 - a2) / ((1 + a2) * ((1 - a2) ** 2 - a1 * a1))
        rho1 = a1 / (1 - a2)
        sig, cond = math.sqrt(float(g0)), math.sqrt(float(g0 * (1 - rho1 * rho1)))
        a1f, a2f, swf, r1f = float(a1), float(a2), float(sigma_w), float(rho1)
        view = out[:, c].reshape(pieces, piece)
        older = rng.standard_normal(pieces) * sig
        newer = r1f * older + rng.standard_normal(pieces) * cond
        for n, v in ((0, older), (1, newer)):
            view[:, n] = _rounded(v, low, high)
        for n in range(2, piece):
            older, newer = newer, a1f * newer + a2f * older + rng.standard_normal(pieces) * swf
            view[:, n] = _rounded(newer, low, high)
    return out


def _rounded(v, low, high):
    r = np.rint(v)
    if r.min() < low or r.max() > high:
        raise StatRefusal("SAMPLE_RANGE", "a sample of %d..%d is outside %d..%d" % (int(r.min()), int(r.max()), low, high))
    return r
