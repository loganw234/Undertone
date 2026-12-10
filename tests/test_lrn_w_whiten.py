"""The whitening's arithmetic, `model/whiten.py`, each part against a route of its own (LRN-W, round 10).

What each test holds, and by what:
  - the band is 2^(2F) sigma_w^2 C_T^-1 of the rounded law, corners included: against the window's
    covariance worked here from the law's Yule-Walker equations, solved exactly, for laws of orders 1, 2, 3,
    4, 6 and 8 at T in {2p, 2p+1, 2p+2, 2p+5, 16, 64}; and against `stats.coloured.precision`, the
    statistics' own closed form, for p <= 2;
  - Levinson's law and its positive-definite test are the closed forms in integers that the fabric is
    designed to compute (the design's item 3), worked here on random lag sums at p 1 and 2; at p 3 to 8 its
    refusal is Sylvester's criterion, the leading minors worked here, and its law solves the Yule-Walker
    equations;
  - the step-down's stationarity is the triangle at p <= 2; at p 3 to 8 it is every root inside the unit
    circle, on laws built here from chosen roots on the 2^-24 grid exactly, at the edge and one unit of
    2^-24 across it (numpy's roots, from nothing of the tree, judging the last);
  - each entry of `model.whiten` that takes an order refuses T = 2p - 1 and takes T = 2p;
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

import numpy as np
import pytest

from model import weights
from model import whiten as W
from spec import constants as C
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


# ------------------------------------------------------------------ above order 2: E3W's orders 3 to 8 in software

def times(poly, factor):
    out = [F(0)] * (len(poly) + len(factor) - 1)
    for i, a in enumerate(poly):
        for j, b in enumerate(factor):
            out[i + j] += a * b
    return out


def from_roots(reals, pairs):
    """(a_1..a_p) of the law whose prediction-error polynomial is prod (1 - rho z^-1) over `reals` times
    prod (1 - 2x z^-1 + q z^-2) over `pairs`, each pair (x, q) the roots x +- i sqrt(q - x^2), of modulus sqrt(q).
    Written here, from nothing of the tree. The law is stationary exactly when every root is inside the unit
    circle: each |rho| < 1 and each q < 1."""
    poly = [F(1)]
    for rho in reals:
        poly = times(poly, [F(1), -rho])
    for x, q in pairs:
        assert x * x < q
        poly = times(poly, [F(1), -2 * x, q])
    return tuple(-c for c in poly[1:])


def on_the_grid(law):
    """The law times 2^24, which must be whole: the roots are chosen so that it is, and no rounding moves them."""
    out = tuple(a * ONE for a in law)
    assert all(v.denominator == 1 for v in out), law
    return tuple(int(v) for v in out)


def chosen_roots(rng, p, where):
    """p roots in eighths, all inside the circle, or one of them on it or outside it. A real root's denominator is
    8 and a pair's 64, so the law times 2^24 is whole up to p = 8."""
    pairs = [(F(n, 8), F(rng.randint(n * n + 1, 63), 64)) for n in [rng.randint(-7, 7) for _ in range(rng.randint(0, p // 2))]]
    reals = [F(rng.randint(-7, 7), 8) for _ in range(p - 2 * len(pairs))]
    if where != "inside":
        if reals and (not pairs or rng.random() < 0.5):
            n = 8 if where == "on" else rng.randint(9, 16)
            reals[0] = F(rng.choice([n, -n]), 8)
        else:
            pairs[0] = (F(rng.randint(-7, 7), 8), F(64 if where == "on" else rng.randint(65, 128), 64))
    return reals, pairs


@pytest.mark.parametrize("p", range(3, 9))
def test_lrn_w_whiten_above_order_2_the_step_down_is_every_root_inside_the_circle(p):
    """E3W calls `whiten.law` at orders 3 to 8 (lead.md, 06:14), so the step-down is used there. On laws built here
    from chosen roots, exactly on the 2^-24 grid: stationary exactly when every root is inside the unit circle."""
    rng = random.Random(2026121100 + p)
    for k in range(300):
        where = ("inside", "on", "outside")[k % 3]
        reals, pairs = chosen_roots(rng, p, where)
        coefficients = on_the_grid(from_roots(reals, pairs))
        assert len(coefficients) == p
        assert W.stationary(coefficients, FRAC) == (where == "inside"), (where, reals, pairs)


@pytest.mark.parametrize("p", range(3, 9))
def test_lrn_w_whiten_above_order_2_the_step_down_at_the_edge_and_one_unit_across_it(p):
    """At the edge: a real root of 1 or -1, or a pair of modulus 1, and a step inside and outside it, as small as the
    2^-24 grid holds at order p with the other roots at 0 and +-1/2 (2^-(25-p) for a real root, 2^-(26-p) for a
    pair's q). Then each law on the edge moved one unit of 2^-24 in one coefficient, either way: there the
    criterion is numpy's roots, the largest modulus against 1, and a case it cannot decide by 1e-10 is skipped,
    counted."""
    rng = random.Random(2026121200 + p)
    others = [F(rng.randint(-1, 1), 2) for _ in range(p)]
    on_edge = []
    for sign in (1, -1):
        for step in (-1, 0, 1):
            c = on_the_grid(from_roots([sign * (1 + F(step, 2 ** (25 - p)))] + others[:p - 1], []))
            assert W.stationary(c, FRAC) == (step < 0), (sign, step)
            on_edge += [c] if step == 0 else []
    for x in (F(0), F(1, 2), F(-1, 2)):
        for step in (-1, 0, 1):
            c = on_the_grid(from_roots(others[:p - 2], [(x, 1 + F(step, 2 ** (26 - p)))]))
            assert W.stationary(c, FRAC) == (step < 0), (x, step)
            on_edge += [c] if step == 0 else []
    sides, skipped = {True: 0, False: 0}, 0
    for c in on_edge:
        for m in range(p):
            for d in (1, -1):
                moved = c[:m] + (c[m] + d,) + c[m + 1:]
                largest = max(abs(np.roots([1.0] + [-v / ONE for v in moved])))
                if abs(largest - 1) < 1e-10:
                    skipped += 1
                    continue
                assert W.stationary(moved, FRAC) == (largest < 1), (moved, largest)
                sides[bool(largest < 1)] += 1
    print("one unit across the edge at order %d: %d inside, %d outside, %d skipped" % (p, sides[True], sides[False], skipped))
    assert sides[True] + sides[False] >= 8 * p and min(sides.values()) >= 2 * p     # of 10p moved


def leading_minors(r):
    """The leading principal minors of the Toeplitz matrix of r_0..r_p, worked here by elimination without exchanges:
    each is the product of the pivots so far. It stops at the first that is not positive."""
    n = len(r)
    m = [[F(r[abs(i - j)]) for j in range(n)] for i in range(n)]
    out, product = [], F(1)
    for c in range(n):
        product *= m[c][c]
        out.append(product)
        if product <= 0:
            break
        for row in range(c + 1, n):
            f = m[row][c] / m[c][c]
            m[row] = [a - f * b for a, b in zip(m[row], m[c])]
    return out


@pytest.mark.parametrize("p", range(3, 9))
def test_lrn_w_whiten_above_order_2_levinson_refuses_exactly_where_a_leading_minor_is_not_positive(p):
    """Sylvester's criterion: the Toeplitz matrix of r_0..r_p is positive definite exactly when its leading minors
    are all positive. Levinson makes a law exactly then, and the law it makes solves the Yule-Walker equations
    sum_j a_j r_|i-j| = r_i, i = 1..p. The r: the learner's own per-lag estimates from random windows, biased
    autocorrelations (positive definite), random sequences, and r_0 = 0."""
    rng = random.Random(2026121300 + p)
    made = refused = 0
    for k in range(400):
        kind = k % 4
        if kind == 0:
            taps = rng.randint(2 * p, 3 * p)
            x = [rng.randint(-9, 9) for _ in range(taps)]
            r = [F(sum(x[i] * x[i - l] for i in range(l, taps)), taps - l) for l in range(p + 1)]
        elif kind == 1:
            x = [rng.randint(-9, 9) for _ in range(rng.randint(p + 1, p + 6))]
            r = [F(sum(x[i] * x[i - l] for i in range(l, len(x)))) for l in range(p + 1)]
        elif kind == 2:
            r0 = rng.randint(1, 40)
            r = [F(r0)] + [F(rng.randint(-r0, r0)) for _ in range(p)]
        else:
            r = [F(0)] + [F(rng.randint(-3, 3)) for _ in range(p)] if k % 40 == 3 else \
                [F(rng.randint(5 * p, 12 * p))] + [F(rng.randint(-9, 9)) for _ in range(p)]
        a, why = W.levinson(r, p)
        minors = leading_minors(r)
        assert (a is not None) == (len(minors) == p + 1 and minors[-1] > 0), (r, why, minors)
        if a is None:
            refused += 1
            continue
        made += 1
        for i in range(1, p + 1):
            assert sum(a[j - 1] * r[abs(i - j)] for j in range(1, p + 1)) == r[i], (r, i)
    print("Levinson against the leading minors at order %d: %d made, %d refused" % (p, made, refused))
    assert made > 100 and refused > 50, (made, refused)


# ------------------------------------------------------------------ the order against T, at every entry

@pytest.mark.parametrize("p", range(1, 9))
def test_lrn_w_whiten_each_entry_taking_an_order_refuses_t_2p_minus_1_and_takes_t_2p(p):
    """`law`, `whitened`, `law_ranges` and `law_widths` take an order and a T. Each refuses T = 2p - 1, the band's two
    ends overlapping, with the ValueError's own words, and takes T = 2p. (`levinson` takes no T; `scale` is the
    product u_l, defined at any T above p; the rest take the law, not an order.)"""
    lags = [20 * p] + [0] * p             # r_0 = 10 at T = 2p, the rest 0: the law is all zeros
    calls = {
        "law": lambda taps: W.law(lags, taps, p, FRAC),
        "whitened": lambda taps: W.whitened([1] + [0] * (taps - 1), [[v] for v in lags], taps, 1, p, FRAC)["law"],
        "law_ranges": lambda taps: W.law_ranges("s16x1", C.LEARN_COUNT_BITS, taps, p, FRAC),
        "law_widths": lambda taps: W.law_widths("s16x1", C.LEARN_COUNT_BITS, taps, p, FRAC),
    }
    for name, call in calls.items():
        with pytest.raises(ValueError) as e:
            call(2 * p - 1)
        assert str(e.value) == "whitening is at an order of 1 or more with 2 * order <= taps; order %d, taps %d" % (
            p, 2 * p - 1), name
        got = call(2 * p)
        assert got == {"law": (0,) * p, "whitened": ((0,) * p,)}.get(name, got), name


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
    assert W.channel_weights((12, 3, 6), FRAC) == (ONE // 4, ONE, ONE // 2)      # the least in channel 1
    assert W.channel_weights((12, 6, 3), FRAC) == (ONE // 4, ONE // 2, ONE)      # and in channel 2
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
