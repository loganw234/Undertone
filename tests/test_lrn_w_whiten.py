"""The whitening's arithmetic, `model/whiten.py`, each part against a route of its own (LRN-W, round 10).

What each test holds, and by what:
  - the band is 2^(2F) sigma_w^2 C_T^-1 of the rounded law, corners included: against the window's
    covariance worked here from the law's Yule-Walker equations, solved exactly, for laws of orders 1 to 4
    and T = 2p .. 64; and against `stats.coloured.precision`, the statistics' own closed form, for p <= 2;
  - Levinson's law and its positive-definite test are the fabric's closed forms in integers (the design's
    item 3), worked here on random lag sums;
  - the step-down's stationarity is the triangle at p <= 2;
  - E, the quadratic form, is the fabric's linear form r'_0 G(0, p) + 2 sum r'_l G(l, p - l);
  - the weights; the case W1 worked by hand (the design's item 4); the widths typed from the design's
    item 7.
The controls plant a lag's sum a frame short, one count for every lag, and a corner of the band dropped,
each into W1, and each is seen at the value the design names.

What these cannot see: the refusals by name (they are the learner's tests, once the definition names
them); a fault in `model.weights.quantise`, which W1's set shares with v1.0 (LRN-B's vectors judge it).
"""
import math
import random
from fractions import Fraction as F

import pytest

from model import weights
from model import whiten as W
from stats import coloured

FRAC = 24
ONE = 1 << FRAC


def rhe(p, d):
    """The integer nearest p/d, d > 0, a tie to the even one: written here, not the model's."""
    f, rem = divmod(p, d)
    return f + 1 if 2 * rem > d or (2 * rem == d and f % 2) else f


def rounded(law):
    """A law of Fractions rounded to 2^-24, here."""
    return tuple(rhe(a.numerator * ONE, a.denominator) for a in law)


def covariance(law, taps):
    """The window's covariance of x[t] = sum a_m x[t-m] + w[t], sigma_w = 1, exactly: gamma_0..gamma_p from
    the Yule-Walker equations by Gaussian elimination, the rest by the recursion."""
    p = len(law)
    m = [[F(0)] * (p + 2) for _ in range(p + 1)]
    for l in range(p + 1):
        m[l][l] += 1
        for k in range(1, p + 1):
            m[l][abs(l - k)] -= law[k - 1]
        m[l][p + 1] = F(1 if l == 0 else 0)
    for col in range(p + 1):
        piv = next(r for r in range(col, p + 1) if m[r][col] != 0)
        m[col], m[piv] = m[piv], m[col]
        for r in range(p + 1):
            if r != col and m[r][col] != 0:
                f = m[r][col] / m[col][col]
                m[r] = [a - f * b for a, b in zip(m[r], m[col])]
    gamma = [m[l][p + 1] / m[l][l] for l in range(p + 1)]
    while len(gamma) < taps:
        t = len(gamma)
        gamma.append(sum(law[k - 1] * gamma[t - k] for k in range(1, p + 1)))
    return [[gamma[abs(i - j)] for j in range(taps)] for i in range(taps)]


LAWS = {   # each rounded to 2^-24 first: the band is the rounded law's
    "one pole 1/2": rounded((F(1, 2),)),
    "one pole -9/10": rounded((F(-9, 10),)),
    "one pole 99/100": rounded((F(99, 100),)),
    "the named law": rounded((F(367, 200), F(-361, 400))),
    "two poles 1/2, -1/4": rounded((F(1, 2), F(-1, 4))),
    "two poles -3/5, 1/5": rounded((F(-3, 5), F(1, 5))),
    "three poles": rounded((F(1, 2), F(-1, 4), F(1, 8))),
    "three poles near": rounded((F(6, 5), F(-1, 2), F(1, 10))),
    "four poles": rounded((F(1, 2), F(-1, 4), F(1, 8), F(-1, 16))),
}


def binomial_law(p, root):
    """The law whose prediction-error polynomial is (1 - z / root)^p: every pole at 1 / root."""
    poly = [F(1)]
    for _ in range(p):
        poly = [a - (poly[i - 1] / root if i else 0) for i, a in enumerate(poly + [F(0)])]
    return tuple(-c for c in poly[1:])


HIGHER = {    # the orders E3W calls in software (lead.md, 06:14); the definition's bound stays 2
    "six poles at 1/2": rounded(binomial_law(6, 2)),
    "eight poles at -2/3": rounded(binomial_law(8, F(-3, 2))),
}
LAWS.update(HIGHER)


@pytest.mark.parametrize("name", sorted(LAWS))
def test_gate_learner_whitens__the_band_is_the_windows_inverse_exactly_its_corners_included(name):
    coefficients = LAWS[name]
    p = len(coefficients)
    assert W.stationary(coefficients, FRAC)
    law = [F(a, ONE) for a in coefficients]
    for taps in sorted({2 * p, 2 * p + 1, 2 * p + 2, 2 * p + 5, 16, 64}):
        b = W.band(W.alpha(coefficients, FRAC), taps)
        c = covariance(law, taps)
        for i in range(taps):
            row = [sum(b[i][k] * c[k][j] for k in range(max(0, i - p), min(taps, i + p + 1))) for j in range(taps)]
            assert row == [ONE * ONE if j == i else 0 for j in range(taps)], (name, taps, i)


@pytest.mark.parametrize("name", sorted(LAWS))
def test_lrn_w_whiten_below_2p_taps_the_band_is_not_the_inverse(name):
    """Why the learner refuses an update at 2p > T (LEARN_ORDER): the two ends overlap and the band is wrong."""
    coefficients = LAWS[name]
    p = len(coefficients)
    law = [F(a, ONE) for a in coefficients]
    for taps in range(p + 1, 2 * p):
        b, c = W.band(W.alpha(coefficients, FRAC), taps), covariance(law, taps)
        prod = [[sum(b[i][k] * c[k][j] for k in range(taps)) for j in range(taps)] for i in range(taps)]
        assert prod != [[ONE * ONE if j == i else 0 for j in range(taps)] for i in range(taps)], (name, taps)


@pytest.mark.parametrize("name", [n for n in sorted(LAWS) if len(LAWS[n]) <= 2])
@pytest.mark.parametrize("taps", [4, 5, 9, 64])
def test_gate_learner_whitens__the_band_is_the_statistics_own_closed_form(name, taps):
    coefficients = LAWS[name]
    colour = coloured.Colour(ar=tuple(F(a, ONE) for a in coefficients), sigma_w=F(1))
    precision = coloured.precision(colour, taps)
    b = W.band(W.alpha(coefficients, FRAC), taps)
    assert [[F(v, ONE * ONE) for v in row] for row in b] == precision


# ------------------------------------------------------------------ the solve

def scale(taps, p, l):
    out = 1
    for m in range(p + 1):
        if m != l:
            out *= taps - m
    return out


def closed_form(lags, taps, p):
    """The fabric's route (the design's item 3): (A_1..A_p), or None where the estimate is not positive definite."""
    rp = [lags[l] * scale(taps, p, l) for l in range(p + 1)]
    if not rp[0] > 0:
        return None
    if p == 1:
        return (rhe(rp[1] * ONE, rp[0]),) if abs(rp[1]) < rp[0] else None
    delta = rp[0] * rp[0] - rp[1] * rp[1]
    n1, n2 = rp[1] * (rp[0] - rp[2]), rp[0] * rp[2] - rp[1] * rp[1]
    if not (delta > 0 and abs(n2) < delta):
        return None
    return rhe(n1 * ONE, delta), rhe(n2 * ONE, delta)


def by_levinson(lags, taps, p):
    a, why = W.levinson([F(lags[l], taps - l) for l in range(p + 1)], p)
    return None if a is None else rounded(a)


@pytest.mark.parametrize("p", [1, 2])
def test_gate_learner_whitens__levinson_is_the_fabrics_closed_forms_on_random_lag_sums(p):
    rng = random.Random(2026121000 + p)
    made = refused = 0
    for _ in range(3000):
        taps = rng.randint(2 * p, 128)
        r0 = rng.choice([0, rng.randint(1, 50), rng.randint(1, 10 ** 12)])
        lags = [r0] + [rng.randint(-r0, r0) * (taps - l) // taps for l in range(1, p + 1)]
        want = closed_form(lags, taps, p)
        assert by_levinson(lags, taps, p) == want, (lags, taps)
        made, refused = made + (want is not None), refused + (want is None)
    assert made > 500 and refused > 500, (made, refused)


@pytest.mark.parametrize("name", sorted(LAWS))
def test_gate_learner_whitens__levinson_gives_back_the_law_from_its_own_covariances_at_every_order(name):
    """Given a law's exact autocovariances (worked here by elimination), Levinson returns that law exactly, and the
    whole pass runs at its order: general in p, as E3W uses it at orders 3 to 8."""
    coefficients = LAWS[name]
    p = len(coefficients)
    law = tuple(F(a, ONE) for a in coefficients)
    gamma = covariance(law, p + 1)[0]
    a, why = W.levinson(gamma, p)
    assert why is None and tuple(a) == law
    taps = max(2 * p, 16)
    lags = [gamma[l] * (taps - l) for l in range(p + 1)]              # R_l = r_l (T - l): r is gamma exactly
    den = math.lcm(*(v.denominator for v in lags))
    lags = [int(v * den) for v in lags]                               # a common scale leaves the law as it is
    assert W.law(lags, taps, p, FRAC) == coefficients
    d = [((k * 7) % 5) - 2 for k in range(taps)]
    out = W.whitened(d, [[v] for v in lags], taps, 1, p, FRAC)
    assert out["law"] == (coefficients,) and out["weights"] == (ONE,)
    assert list(out["whitened"]) == [sum(W.band_entry(W.alpha(coefficients, FRAC), taps, i, j) * d[j]
                                          for j in range(taps)) for i in range(taps)]


@pytest.mark.parametrize("taps", [4, 64])
def test_lrn_w_whiten_the_exact_edges_of_the_estimate(taps):
    """|k_1| = 1 is refused (singular); just inside it is not; a zero R_0 is refused."""
    assert by_levinson([taps, taps - 1], taps, 1) is None                 # r_1 = r_0
    assert by_levinson([taps, -(taps - 1)], taps, 1) is None              # r_1 = -r_0
    assert by_levinson([taps * (taps - 1), (taps - 1) * (taps - 1) - 1], taps, 1) is not None
    assert by_levinson([0, 0], taps, 1) is None and by_levinson([0, 0, 0], taps, 2) is None
    assert by_levinson([taps, taps - 1, taps - 2], taps, 2) is None       # r_0 = r_1 = r_2: singular at step 1
    a, why = W.levinson([F(1), F(-1)], 1)
    assert a is None and "singular" in why


def triangle(coefficients):
    a1, a2 = (tuple(coefficients) + (0,))[:2]
    return abs(a2) < ONE and a1 + a2 < ONE and a2 - a1 < ONE


def test_gate_learner_whitens__the_step_down_is_the_triangle_at_order_2_and_below():
    rng = random.Random(2026121002)
    edges = [ONE - 1, ONE, ONE + 1, 2 * ONE - 1, 2 * ONE, 0, 1]
    cases = [(s * a1, t * a2) for a1 in edges for a2 in edges for s in (1, -1) for t in (1, -1)]
    cases += [(rng.randint(-3 * ONE, 3 * ONE), rng.randint(-2 * ONE, 2 * ONE)) for _ in range(4000)]
    for a1, a2 in cases:
        assert W.stationary((a1, a2), FRAC) == triangle((a1, a2)), (a1, a2)
        assert W.stationary((a1,), FRAC) == (abs(a1) < ONE), a1
    inside = sum(triangle(c) for c in cases)          # the triangle is a sixth of the box drawn from
    assert 500 < inside < len(cases) - 500, inside


def test_gate_learner_whitens__the_energy_is_the_fabrics_linear_form():
    rng = random.Random(2026121003)
    for _ in range(500):
        p = rng.choice([1, 2])
        taps = rng.randint(2 * p, 128)
        lags = [rng.randint(0, 10 ** 15)] + [rng.randint(-10 ** 15, 10 ** 15) for _ in range(p)]
        law = tuple(rng.randint(-2 * ONE, 2 * ONE) for _ in range(p))
        al = (ONE,) + tuple(-a for a in law)
        rp = [lags[l] * scale(taps, p, l) for l in range(p + 1)]

        def g(l, top):
            return sum(al[m] * al[m + l] for m in range(top + 1))
        linear = rp[0] * g(0, p) + 2 * sum(rp[l] * g(l, p - l) for l in range(1, p + 1))
        assert W.energy(lags, law, taps, FRAC) == linear


def test_lrn_w_whiten_the_weights():
    assert W.channel_weights((5,), FRAC) == (ONE,)
    assert W.channel_weights((7, 7, 7), FRAC) == (ONE, ONE, ONE)
    assert W.channel_weights((3, 6, 12), FRAC) == (ONE, ONE // 2, ONE // 4)
    assert W.channel_weights((1, 2 * ONE, 2 * ONE - 1), FRAC) == (ONE, 0, 1)     # 1/2 is a tie, to 0; just above, 1


# ------------------------------------------------------------------ W1, worked by hand (the design's item 4)

W1_LABEL0 = [((1,), (1,), (1,), (1,)), ((2,), (0,), (0,), (0,))]
W1_D = [-4, 8, -8, 2]          # S1 = (1, 5, -3, 2), S0 = (3, 1, 1, 1), n0 = n1 = 2


def w1_lags():
    total = [[0], [0], [0]]
    for window in W1_LABEL0:
        for l, row in enumerate(W.lag_products(window, 2)):
            total[l][0] += row[0]
    return total


def test_gate_learner_whitens__w1_worked_by_hand():
    lags = w1_lags()
    assert lags == [[8], [3], [2]]
    assert W.law([8, 3], 4, 1, FRAC) == (1 << 23,)                      # a_1 = (3/3) / (8/4) = 1/2
    b = W.band(W.alpha((1 << 23,), FRAC), 4)
    assert b == [[v << 46 for v in row] for row in ([4, -2, 0, 0], [-2, 5, -2, 0], [0, -2, 5, -2], [0, 0, -2, 4])]
    out = W.whitened(W1_D, lags, 4, 1, 1, FRAC)
    assert out["law"] == ((1 << 23,),) and out["weights"] == (ONE,)
    assert out["whitened"] == tuple(v << 46 for v in (-32, 64, -60, 24))
    assert out["set"] == tuple(v << 70 for v in (-32, 64, -60, 24))
    assert weights.quantise(out["set"]) == (-65536, 131071, -122879, 49152)
    assert weights.quantise(W1_D) == (-65536, 131071, -131071, 32768)      # v1.0's set from the same D


def test_control_learner_whitens__a_lag_sum_a_frame_short_moves_the_law_and_the_set(monkeypatch):
    def short(window, order_max):
        out = [[sum(window[k][c] * window[k - l][c] for k in range(l + (l == 1), len(window)))
                for c in range(len(window[0]))] for l in range(order_max + 1)]
        return out
    monkeypatch.setattr(W, "lag_products", short)
    lags = w1_lags()
    assert lags[1] == [2]
    assert W.law([lags[0][0], lags[1][0]], 4, 1, FRAC) == (rhe(ONE, 3),)            # a_1 = 1/3, not 1/2
    assert weights.quantise(W.whitened(W1_D, lags, 4, 1, 1, FRAC)["set"]) != (-65536, 131071, -122879, 49152)


def test_control_learner_whitens__a_lag_taken_at_the_next_lag_moves_the_law(monkeypatch):
    real = W.lag_products

    def shifted(window, order_max):
        wider = real(window, order_max + 1)
        return [wider[0]] + wider[2:]
    monkeypatch.setattr(W, "lag_products", shifted)
    lags = w1_lags()
    assert lags[1] == [2] and W.law([lags[0][0], lags[1][0]], 4, 1, FRAC) != (1 << 23,)


def test_control_learner_whitens__one_count_for_every_lag_moves_the_law(monkeypatch):
    real = W.levinson

    def biased(r, order):          # undo each lag's own count, so every lag is over T
        taps = 4
        return real([x * (taps - l) / taps for l, x in enumerate(r)], order)
    monkeypatch.setattr(W, "levinson", biased)
    assert W.law([8, 3], 4, 1, FRAC) == (rhe(3 * ONE, 8),)                         # a_1 = 3/8, not 1/2


@pytest.mark.parametrize("end, want", [("near", (-73727, 131071, -122879, 49152)),
                                       ("far", (-65536, 131071, -122879, 53248))])
def test_control_learner_whitens__a_corner_of_the_band_dropped_changes_the_set(monkeypatch, end, want):
    real = W.band_entry

    def no_corner(al, taps, i, j):
        if (end == "near" and (i, j) == (0, 0)) or (end == "far" and (i, j) == (taps - 1, taps - 1)):
            return real(al, taps, 1, 1)            # the interior's sum, where the corner's is truncated
        return real(al, taps, i, j)
    monkeypatch.setattr(W, "band_entry", no_corner)
    got = weights.quantise(W.whitened(W1_D, w1_lags(), 4, 1, 1, FRAC)["set"])
    assert got == want and got != (-65536, 131071, -122879, 49152)


# ------------------------------------------------------------------ the widths (the design's item 7)

WIDTHS = {
    "s16x1": {"lag0": 69, "lag": 70, "scale": 14, "scaled_lag0": 83, "scaled_lag": 84, "delta": 167,
              "numerator": 168, "dividend": 192, "quotient": 27, "coefficient": 26, "band": 52, "whitened": 133,
              "energy": 135, "weight": 25, "set": 157, "peak": 156, "scaled": 174},
    "s24x3": {"lag0": 85, "lag": 86, "scale": 14, "scaled_lag0": 99, "scaled_lag": 100, "delta": 199,
              "numerator": 200, "dividend": 224, "quotient": 27, "coefficient": 26, "band": 52, "whitened": 141,
              "energy": 151, "weight": 25, "set": 165, "peak": 164, "scaled": 182},
}


@pytest.mark.parametrize("profile", sorted(WIDTHS))
def test_lrn_w_whiten_the_widths_are_the_designs(profile):
    assert W.law_widths(profile, 32, 128, 2, FRAC) == WIDTHS[profile]


@pytest.mark.parametrize("profile", sorted(WIDTHS))
def test_lrn_w_whiten_a_window_at_its_extreme_reaches_the_lag_sums_bound(profile):
    """R_0 at n windows of the most negative sample reaches its range exactly; lag 1 its bound."""
    from spec import constants as C
    smin = C.PROFILES[profile]["sample_min"]
    channels = C.PROFILES[profile]["channels"]
    window = tuple((smin,) * channels for _ in range(128))
    one = W.lag_products(window, 2)
    n = (1 << 32) - 1
    r = W.law_ranges(profile, 32, 128, 2, FRAC)
    assert n * one[0][0] == r["lag0"][1] and n * one[1][0] == r["lag"][1]
