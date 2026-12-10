"""The learner that whitens (round 10, parcel LRN-W; docs/model/lrn-w.md): the law, the band, the pass.

v1.0's learner makes its set from D, the difference of its two labels' sums (`model/learner.py`). In white
noise that is the matched filter's set. In coloured noise the window's optimum is C^-1 D, C the window's
covariance; this module makes it, exactly and in integers, from a short autoregressive law that the
learner estimates from its own label-0 windows. `model/learner.py` calls it at an update made at an order
of 1 or more; at order 0 it is not called, and the learner is v1.0's word for word.

THE LAW of order p of one channel, x[t] = a_1 x[t-1] + ... + a_p x[t-p] + w[t], is estimated from the
LAG SUMS of the taken label-0 windows, each window x[0..T-1] oldest first:

    R_l = sum over the windows of  sum_{k=l}^{T-1} x[k] x[k-l]          l = 0 .. p

Products inside one window only. Each lag is divided by its own count of products, r_l = R_l / (T - l):
one count for every lag biases the law (LRN-W's design, item 0). n0 is common to every lag and channel
and is left out. The law is Yule-Walker's, solved by Levinson-Durbin in exact rationals:

    E_0 = r_0;  for i = 1..p:  k_i = (r_i - sum_{j<i} a_j r_{i-j}) / E_{i-1},  a updated,  E_i = E_{i-1} (1 - k_i^2)

refused WHITEN_LAW unless E_{i-1} > 0 and |k_i| < 1 at every step: the Toeplitz matrix of r_0..r_p
positive definite. Each a_m is then rounded ONCE to a multiple of 2^-F, F = frac_bits, half to even:
A_m = round_half_even(a_m 2^F). The rounded law must be stationary, by the step-down of its reflection
coefficients, each |k| < 1 (at p <= 2 the triangle |A_2| < 2^F, A_1 + A_2 < 2^F, A_2 - A_1 < 2^F), or it
is refused WHITEN_LAW.

THE BAND. With Alpha = (2^F, -A_1, .., -A_p), for a window of T >= 2p taps,

    B[i][j] = sum_{m=0}^{M} Alpha_m Alpha_{m+|i-j|},   M = min(i, j, T-1-i, T-1-j, p - |i-j|),   0 for |i-j| > p

which is 2^(2F) sigma_w^2 C_T^-1 of the rounded law, exactly, its corners included (the design's item 5;
`tests/test_lrn_w_whiten.py` holds it). Below T = 2p it is not the inverse; the learner refuses such an
update first, LEARN_ORDER.

THE PASS, each channel c:  D_w[c][i] = sum_j B_c[i][j] D[c][j],  then Y[c][i] = w_c D_w[c][i], with

    E_c = sum_{m,n} Alpha_m Alpha_n r'_|m-n|,   r'_l = R_l u_l,   u_l = prod_{m=0..p, m != l} (T - m)
    w_c = round_half_even(2^F E_min, E_c),      E_min the least E_c over the channels

E_c is the rounded law's prediction error on the channel's own lag sums, at a scale common to every
channel (r'_l = r_l times prod_{m=0..p} (T - m)), and positive whenever the exact law passed. The weight
makes the set's rows the optimum's to one common scale (STW's C6). Under one channel w = 2^F, a common
factor. Y goes to `model.weights.quantise` as v1.0's D does.

GENERAL IN p. The law, the step-down, the band, the energy and the pass are written for any order p with
2p <= T; the definition's bound, order_max = 2, is held only where the order is written and where a
learner is made (`model/learner.py`). E3W calls these at orders 3, 4, 6 and 8 in software (lead.md, 06:14).

EVERYTHING IS AN INT, or a Fraction inside the solve; nothing here creates or accepts a float. This file
imports the standard library, the definition's generated constants and the model's own modules, and
nothing of `learn/`, `stats/` or numpy. It reads no constant of round 10's: the order and F are passed.

Limits (docs/model/lrn-w.md has them all): each channel's law alone, no covariance between channels; the
per-lag estimate is not guaranteed positive definite, so WHITEN_LAW can refuse a law a longer training
would make; a law within about 2^-(F+1) of the stationarity edge rounds outside it and is refused; under
the weights, a channel whose E is 2^(F+1) times the least or more gets weight 0.
"""
from fractions import Fraction
from math import comb

from model import stream
from model.detector import bits_for
from model.refusal import Refusal
from model.weights import round_half_even
from spec import constants as C


def _check_order(order, taps):
    if type(order) is not int or order < 1 or 2 * order > taps:
        raise ValueError("whitening is at an order of 1 or more with 2 * order <= taps; order %r, taps %r"
                         % (order, taps))


# ------------------------------------------------------------------ the estimate

def lag_products(window, order_max):
    """One window's lag products, [lag][channel]: sum_{k=l}^{T-1} x[k][c] x[k-l][c] for l = 0..order_max.

    `window` is the delay line, oldest frame first, each frame a sequence of channel values."""
    taps, channels = len(window), len(window[0])
    return [[sum(window[k][c] * window[k - l][c] for k in range(l, taps)) for c in range(channels)]
            for l in range(order_max + 1)]


# ------------------------------------------------------------------ the solve

def levinson(r, order):
    """(a_1..a_p as Fractions, None), or (None, why) where the Toeplitz matrix of r_0..r_p is not positive
    definite: E_{i-1} <= 0 or |k_i| >= 1 at some step."""
    if not r[0] > 0:
        return None, "r_0 is %s: no energy (no label-0 window taken, or the channel's frames all zero)" % (r[0],)
    a, e = [], Fraction(r[0])
    for i in range(1, order + 1):
        k = (r[i] - sum(a[j - 1] * r[i - j] for j in range(1, i))) / e
        if not -1 < k < 1:
            return None, "the reflection coefficient k_%d is %s: the estimate is %s" % (
                i, k, "singular" if abs(k) == 1 else "not positive definite")
        a = [a[j - 1] - k * a[i - 1 - j] for j in range(1, i)] + [k]
        e = e * (1 - k * k)
    return a, None


def stationary(coefficients, frac_bits):
    """True if the law (A_1..A_p) / 2^F is stationary: every reflection coefficient of its step-down has
    |k| < 1. At p <= 2 that is the triangle |A_2| < 2^F, A_1 + A_2 < 2^F, A_2 - A_1 < 2^F."""
    a = [Fraction(v, 1 << frac_bits) for v in coefficients]
    while a:
        k = a[-1]
        if not -1 < k < 1:
            return False
        i = len(a)
        a = [(a[j] + k * a[i - 2 - j]) / (1 - k * k) for j in range(i - 1)]
    return True


def law(lags, taps, order, frac_bits, channel=0):
    """One channel's law at `order`, from its lag sums R_0..R_order: (A_1..A_order), ints, each a_m 2^F
    rounded once, half to even. Refused WHITEN_LAW where it cannot be made."""
    _check_order(order, taps)
    r = [Fraction(lags[l], taps - l) for l in range(order + 1)]
    a, why = levinson(r, order)
    if a is None:
        raise Refusal("WHITEN_LAW", "channel %d at order %d: %s" % (channel, order, why))
    coefficients = tuple(round_half_even(v.numerator << frac_bits, v.denominator) for v in a)
    if not stationary(coefficients, frac_bits):
        raise Refusal("WHITEN_LAW", "channel %d at order %d: the law rounded to 2^-%d, %r, is not stationary"
                      % (channel, order, frac_bits, coefficients))
    return coefficients


# ------------------------------------------------------------------ the band and the pass

def alpha(coefficients, frac_bits):
    """(2^F, -A_1, .., -A_p): the law's prediction-error filter, at the scale 2^F."""
    return (1 << frac_bits,) + tuple(-v for v in coefficients)


def band_entry(al, taps, i, j):
    """B[i][j] of the band 2^(2F) sigma_w^2 C_T^-1, from Alpha: the corners' sums are truncated."""
    p, l = len(al) - 1, abs(i - j)
    if l > p:
        return 0
    top = min(i, j, taps - 1 - i, taps - 1 - j, p - l)
    return sum(al[m] * al[m + l] for m in range(top + 1))


def band(al, taps):
    """The whole T x T band, a list of rows of ints."""
    return [[band_entry(al, taps, i, j) for j in range(taps)] for i in range(taps)]


def whiten(row, al):
    """One channel's D_w: the band times its row of D, tap 0 the oldest."""
    taps, p = len(row), len(al) - 1
    return [sum(band_entry(al, taps, i, j) * row[j] for j in range(max(0, i - p), min(taps, i + p + 1)))
            for i in range(taps)]


def scale(taps, order, l):
    """u_l = prod_{m=0..p, m != l} (T - m): r'_l = R_l u_l = r_l prod_{m=0..p} (T - m)."""
    out = 1
    for m in range(order + 1):
        if m != l:
            out *= taps - m
    return out


def energy(lags, coefficients, taps, frac_bits):
    """E = sum_{m,n} Alpha_m Alpha_n r'_|m-n|: the rounded law's prediction error on the channel's own lag
    sums, at the scale prod_{m=0..p} (T - m) 2^(2F) common to every channel."""
    p = len(coefficients)
    rp = [lags[l] * scale(taps, p, l) for l in range(p + 1)]
    al = alpha(coefficients, frac_bits)
    return sum(al[m] * al[n] * rp[abs(m - n)] for m in range(p + 1) for n in range(p + 1))


def channel_weights(energies, frac_bits):
    """w_c = round_half_even(2^F E_min, E_c): 2^F at the least E, less elsewhere."""
    least = min(energies)
    return tuple(round_half_even(least << frac_bits, e) for e in energies)


def whitened(d, lags, taps, channels, order, frac_bits):
    """The set before quantising, and what made it, from D ([c * taps + k], as `Learner._difference` lays
    it) and the lag sums ([lag][channel]). Each channel's law in order, then the energies and weights, then
    the pass. Refused WHITEN_LAW at the first channel whose law cannot be made.

    {"law": per channel (A_1..A_p), "energies": per channel E, "weights": per channel w,
     "whitened": D_w as D is laid out, "set": Y = w_c D_w as D is laid out}"""
    _check_order(order, taps)
    if len(d) != channels * taps:
        raise ValueError("D has %d values; %d channels of %d taps is %d" % (len(d), channels, taps, channels * taps))
    own = [[lags[l][c] for l in range(order + 1)] for c in range(channels)]
    laws = tuple(law(own[c], taps, order, frac_bits, c) for c in range(channels))
    energies = tuple(energy(own[c], laws[c], taps, frac_bits) for c in range(channels))
    w = channel_weights(energies, frac_bits)
    dw = []
    for c in range(channels):
        dw.extend(whiten(d[c * taps:(c + 1) * taps], alpha(laws[c], frac_bits)))
    return {"law": laws, "energies": energies, "weights": w, "whitened": tuple(dw),
            "set": tuple(w[c] * dw[c * taps + k] for c in range(channels) for k in range(taps))}


# ------------------------------------------------------------------ the widths

UNSIGNED = ("lag0", "scale", "scaled_lag0", "energy", "weight", "peak")


def law_ranges(profile_name, count_bits, taps, order, frac_bits):
    """The extreme values of the whitening's arithmetic under a profile: {value: (lowest, highest)}.

    With n = 2^count_bits - 1 windows at most, |x| at most s, the largest sample magnitude:
      lag0, lag            R_0 in 0..n T s^2; R_l in -+ n (T - 1) s^2
      scale                u_l, the largest
      scaled_lag0, scaled_lag   r'_0 = R_0 u_0; r'_l = R_l u_l, the largest u_l for l >= 1
      delta, numerator, dividend   the fabric's closed forms (order 1: r'_0 and r'_1; order 2: Delta and
                           N_1, N_2), and a numerator times 2^F; at order 1 and 2 alone, the definition's
      quotient             A_m before the stationarity check: a positive definite estimate has
                           |a_m| < C(p, m), so |A_m| <= C(p, m) 2^F
      coefficient          A_m after it, |A_m| < C(p, m) 2^F
      band                 an entry of B, |G| <= sum_m |Alpha_m| |Alpha_m+l|
      whitened             D_w: a row of B sums in magnitude to at most (sum_m C(p, m) 2^F)^2 = 2^(2F+2p)
      energy               E <= r'_0 2^(2F+2p), since |r'_l| <= r'_0 when positive definite
      weight, set, peak, scaled   w in 0..2^F; Y = w D_w; its peak; Y COEFF_MAX
    """
    _check_order(order, taps)
    prof = stream.profile(profile_name)
    n = (1 << count_bits) - 1
    smin, smax = prof["sample_min"], prof["sample_max"]
    s2 = max(smin * smin, smax * smax)
    lag0, lag = n * taps * s2, n * (taps - 1) * s2
    r0 = lag0 * scale(taps, order, 0)
    rl = lag * max(scale(taps, order, l) for l in range(1, order + 1))
    one = 1 << frac_bits
    amax = [comb(order, m) * one for m in range(order + 1)]
    g = max(sum(amax[m] * amax[m + l] for m in range(order + 1 - l)) for l in range(order + 1))
    row = sum(amax) ** 2
    d = n * n * (smax - smin)
    q = max(amax[1:])
    y = one * row * d
    out = {"lag0": (0, lag0), "lag": (-lag, lag), "scale": (0, max(scale(taps, order, l) for l in range(order + 1))),
           "scaled_lag0": (0, r0), "scaled_lag": (-rl, rl)}
    if order <= 2:        # the fabric's closed forms exist at the definition's orders alone
        if order == 1:
            delta, numerator = (0, r0), (-rl, rl)
        else:
            delta, numerator = (-rl * rl, r0 * r0), (-rl * (r0 + rl), rl * (r0 + rl))
        out.update({"delta": delta, "numerator": numerator, "dividend": (numerator[0] * one, numerator[1] * one)})
    out.update({"quotient": (-q, q), "coefficient": (-(q - 1), q - 1), "band": (-g, g), "whitened": (-row * d, row * d),
                "energy": (0, r0 * row), "weight": (0, one), "set": (-y, y), "peak": (0, y),
                "scaled": (-y * C.COEFF_MAX, y * C.COEFF_MAX)})
    return out


def law_widths(profile_name, count_bits, taps, order, frac_bits):
    """The width, in bits, of each value of `law_ranges`: unsigned for UNSIGNED, signed for the rest."""
    out = {}
    for name, (lo, hi) in law_ranges(profile_name, count_bits, taps, order, frac_bits).items():
        out[name] = hi.bit_length() if name in UNSIGNED else bits_for(lo, hi)
    return out
