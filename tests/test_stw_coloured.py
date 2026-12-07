"""STW: the coloured case's known answers, each worked by code the module does not use.

The module (`stats.coloured`) works the window's inverse covariance from its closed form. These
tests work the same figures other ways, in this file:

  - the covariance from the Yule-Walker equations, solved here as a linear system in Fractions;
  - C times the module's inverse, multiplied out exactly: the identity, or not;
  - Gauss-Jordan elimination in Fractions on small windows, for the hand cases;
  - numpy's dense solve, and the frequency integral of the source's 14.45b, in floating point;
  - the named figure as integer sums of e0's samples, written out here.

A float from `stats/` is compared with a tolerance, never at full repr (CLAUDE.md, trap 32).
"""
import importlib.util
import math
import os
from fractions import Fraction as F

import numpy as np
import pytest

from spec import constants as C
from stats import coloured, quantise, recovery, theory, tolerance
from stats.errors import StatRefusal

E0 = list(C.PULSES["e0"])
NAMED = coloured.NAMED
LAW = NAMED.colour
A1, A2, SW = F(367, 200), F(-361, 400), F(167943, 1000)
PFA = 0.01


# --------------------------------------------------------------------- the test's own routes

def yule_walker(a1, a2, sigma_w, count):
    """gamma[0..count-1] from the Yule-Walker equations, solved here as a 3 x 3 system in Fractions.

    gamma0 = a1 gamma1 + a2 gamma2 + sigma_w^2;  gamma1 = a1 gamma0 + a2 gamma1;  gamma2 = a1 gamma1 + a2 gamma0.
    """
    m = [[F(1), -a1, -a2, sigma_w * sigma_w],
         [-a1, 1 - a2, F(0), F(0)],
         [-a2, -a1, F(1), F(0)]]
    g = gauss_jordan([row[:3] for row in m], [row[3] for row in m])
    while len(g) < count:
        g.append(a1 * g[-1] + a2 * g[-2])
    return g[:count]


def gauss_jordan(matrix, rhs):
    """x with matrix x = rhs, in Fractions, by elimination with a non-zero pivot."""
    n = len(matrix)
    a = [list(map(F, row)) + [F(rhs[i])] for i, row in enumerate(matrix)]
    for col in range(n):
        piv = next(r for r in range(col, n) if a[r][col] != 0)
        a[col], a[piv] = a[piv], a[col]
        for r in range(n):
            if r != col and a[r][col] != 0:
                f = a[r][col] / a[col][col]
                a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return [a[i][n] / a[i][i] for i in range(n)]


def toeplitz(a1, a2, sigma_w, taps):
    g = yule_walker(a1, a2, sigma_w, taps)
    return [[g[abs(i - j)] for j in range(taps)] for i in range(taps)]


def window_d2(a1, a2, sigma_w, s):
    """s^T C^-1 s by Gauss-Jordan on the window's own covariance."""
    c = toeplitz(a1, a2, sigma_w, len(s))
    x = gauss_jordan(c, s)
    return sum(F(v) * w for v, w in zip(s, x))


def autocorrelation(s, k):
    return sum(s[i] * s[i + k] for i in range(len(s) - k))


# --------------------------------------------------------------------- the named law

def test_stw_the_named_law_is_the_ruled_one():
    """E2K's law, ruled 2026-12-07 07:48: a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000, white before K."""
    assert LAW == coloured.Colour(ar=(A1, A2), sigma_w=SW)
    assert (NAMED.white_sigma, NAMED.pulse, NAMED.amplitude, NAMED.taps, NAMED.pfa, NAMED.profile) == \
        (F(1477), "e0", 1, 64, 0.01, "s16x1")
    g = yule_walker(A1, A2, SW, 3)
    assert coloured.marginal_variance(LAW) == g[0]                       # exact, two routes
    assert g[0] / (SW * SW) == F(24352000, 314847)
    assert float(g[0]) == pytest.approx(2181518.444246, abs=1e-6)
    assert float(1477 ** 2 - g[0]) == pytest.approx(10.555754, abs=1e-6)   # not 1477^2: never "held at 1477"
    assert math.sqrt(g[0]) == pytest.approx(1476.996427, abs=1e-6)
    assert g[1] / g[0] == F(734, 761) == coloured.correlations(LAW, 2)[1]
    assert float(g[2] / g[0]) == pytest.approx(0.86739, abs=5e-6) and float(F(734, 761)) == pytest.approx(0.964520, abs=5e-7)
    assert -A2 == F(19, 20) ** 2                                          # r = 19/20 exactly
    assert 2 * math.pi / math.acos(float(A1) / (2 * 0.95)) == pytest.approx(23.9518, abs=1e-4)


# --------------------------------------------------------------------- the closed-form inverse

LAWS = {
    "named": (A1, A2, SW),
    "hand": (F(1, 2), F(-1, 4), F(1)),
    "one pole 12/13": (F(12, 13), F(0), F(7385, 13)),
    "one pole -3/5": (F(-3, 5), F(0), F(1)),
    "two poles 315/169": (F(315, 169), F(-12, 13), F(1)),
}


def colour_of(law):
    a1, a2, sw = law
    return coloured.Colour((a1,) if a2 == 0 else (a1, a2), sw)


def times_banded(c, p):
    """c x p for p the module's precision, which has at most 5 non-zeros a column: skip its zeros."""
    taps = len(c)
    nz = [[k for k in range(taps) if p[k][j] != 0] for j in range(taps)]
    return [[sum(c[i][k] * p[k][j] for k in nz[j]) for j in range(taps)] for i in range(taps)]


@pytest.mark.parametrize("name", sorted(LAWS))
@pytest.mark.parametrize("taps", [4, 5, 6, 64])
def test_gate_statistics_coloured__the_closed_form_inverse_is_exact(name, taps):
    """C (Yule-Walker, here) times the module's closed-form precision is the identity, exactly."""
    a1, a2, sw = LAWS[name]
    c = toeplitz(a1, a2, sw, taps)
    p = coloured.precision(colour_of(LAWS[name]), taps)
    prod = times_banded(c, p)
    assert all(prod[i][j] == (1 if i == j else 0) for i in range(taps) for j in range(taps))


def test_control_statistics_coloured__the_band_without_its_corners_is_not_the_inverse():
    """The stream's band, written at the window's ends too, is not the window's inverse: the identity check bites."""
    a1, a2, sw = LAWS["named"]
    taps = 6
    d0, d1, d2 = 1 + a1 * a1 + a2 * a2, a1 * a2 - a1, -a2
    band = [[{0: d0, 1: d1, 2: d2}.get(abs(i - j), F(0)) / (sw * sw) for j in range(taps)] for i in range(taps)]
    prod = times_banded(toeplitz(a1, a2, sw, taps), band)
    wrong = [(i, j) for i in range(taps) for j in range(taps) if prod[i][j] != (1 if i == j else 0)]
    assert wrong, "the band without its corners passed for the inverse: the check sees nothing"
    # and the module's precision differs from that band only in the six corner entries at each end
    p = coloured.precision(LAW, taps)
    differ = {(i, j) for i in range(taps) for j in range(taps) if p[i][j] != band[i][j]}
    assert differ == {(0, 0), (0, 1), (1, 0), (1, 1), (4, 4), (4, 5), (5, 4), (5, 5)}


# --------------------------------------------------------------------- the named figure

def test_gate_statistics_coloured__the_named_figure_four_ways():
    """d_w^2 = 454,566,732,925 / 112,819,404,996 for e0 in the named colour, by four routes."""
    s = E0
    assert (s[0], s[1], s[62], s[63]) == (0, 1, -2, 0)
    e, s1, s2 = (autocorrelation(s, k) for k in (0, 1, 2))
    assert (e, s1, s2) == (11_811_446, 10_894_315, 8_296_909)
    exact = F(454_566_732_925, 112_819_404_996)
    # 1. the module's closed form
    assert coloured.whitened_d2(s, LAW) == exact
    # 2. the integer sums, written out here: 160,000 sigma_w^2 d^2 = 829,077 E - 1,117,148 S1 + 288,800 S2 - 651,605
    assert (160_000 * (1 + A1 * A1 + A2 * A2), 160_000 * 2 * (A1 * A2 - A1), 160_000 * 2 * (-A2),
            160_000 * A2 * A2 * (s[1] ** 2 + s[62] ** 2)) == (829_077, -1_117_148, 288_800, 651_605)
    total = 829_077 * e - 1_117_148 * s1 + 288_800 * s2 - 651_605
    assert total == 18_182_669_317
    assert F(total, 160_000) / (SW * SW) == exact
    # 3. C x (the module's set / sigma_w^2) is e0 itself, exactly: the set is C^-1 s
    c = toeplitz(A1, A2, SW, 64)
    x = [v / (SW * SW) for v in coloured.whitened_coefficients(s, LAW, exact=True)]
    assert [sum(c[i][k] * x[k] for k in range(64)) for i in range(64)] == [F(v) for v in s]
    # 4. numpy's dense solve on the float covariance
    cf = np.array([[float(v) for v in row] for row in c])
    sf = np.array(s, dtype=float)
    assert math.sqrt(float(sf @ np.linalg.solve(cf, sf))) == pytest.approx(2.0072752146, rel=1e-9)
    assert math.sqrt(float(exact)) == pytest.approx(2.0072752146, abs=5e-11)


def test_gate_statistics_coloured__the_window_and_the_stream_differ_by_the_ends_term():
    """The stream's figure (14.45b) is the window padded with two zeros; it exceeds the window's by a2^2 (s1^2 + s62^2) / sigma_w^2."""
    window = coloured.whitened_d2(E0, LAW)
    stream = coloured.whitened_d2([0] + E0 + [0], LAW)
    assert stream - window == A2 * A2 * (E0[1] ** 2 + E0[62] ** 2) / (SW * SW)
    assert math.sqrt(float(stream)) == pytest.approx(2.0073111813, abs=5e-11)
    # the frequency integral of 14.45b: (1/2 pi) integral of |S(w)|^2 / Svv(w), on 2^16 points
    n = 1 << 16
    w = 2 * np.pi * np.arange(n) / n
    spectrum = np.exp(-1j * np.outer(w, np.arange(64))) @ np.array(E0, dtype=float)
    svv = float(SW) ** 2 / np.abs(1 - float(A1) * np.exp(-1j * w) - float(A2) * np.exp(-2j * w)) ** 2
    assert math.sqrt(float(np.mean(np.abs(spectrum) ** 2 / svv))) == pytest.approx(math.sqrt(float(stream)), rel=1e-9)
    # the window's cost in efficiency: 1.36e-5, unmeasurable
    cost = theory.pd_matched(PFA, math.sqrt(float(stream))) - theory.pd_matched(PFA, math.sqrt(float(window)))
    assert 1.3e-5 < cost < 1.4e-5


def innovations_d2(s, a1, a2, sigma_w):
    """The stream's d^2 for a finite pulse: the energy of s[n] - a1 s[n-1] - a2 s[n-2], two samples past its end."""
    p = [F(v) for v in s] + [F(0), F(0)]

    def at(i):
        return p[i] if i >= 0 else F(0)
    return sum((p[n] - a1 * at(n - 1) - a2 * at(n - 2)) ** 2 for n in range(len(p))) / (sigma_w * sigma_w)


@pytest.mark.parametrize("name", sorted(LAWS))
def test_gate_statistics_coloured__the_window_is_the_stream_less_two_end_terms(name):
    """For any pulse, s^T C_T^-1 s is the stream's figure less ((a1 s0 + a2 s1)^2 + a2^2 s0^2) / sigma_w^2 at
    the start and the same of s[T-1], s[T-2] at the end (docs/model/stw.md). Exact, on pulses drawn here."""
    a1, a2, sw = LAWS[name]
    rng = np.random.Generator(np.random.PCG64(2026120720))
    for taps in (4, 7, 64):
        for _ in range(3):
            s = [int(v) for v in rng.integers(-500, 501, taps)]
            ends = ((a1 * s[0] + a2 * s[1]) ** 2 + a2 * a2 * s[0] ** 2
                    + (a1 * s[-1] + a2 * s[-2]) ** 2 + a2 * a2 * s[-1] ** 2) / (sw * sw)
            assert coloured.whitened_d2(s, colour_of(LAWS[name])) == innovations_d2(s, a1, a2, sw) - ends
            if taps < 64:     # Gauss-Jordan in Fractions, the module's route not taken
                assert window_d2(a1, a2, sw, s) == innovations_d2(s, a1, a2, sw) - ends


def test_stw_the_rounding_bounds():
    """Rounding each output sample once adds about 1/12 to C's diagonal: d of the whitened set falls by 2.8e-8.
    Rounding the state at every step adds at most 1/4 to the innovation's variance: d falls by 4.4e-6."""
    g = np.array([float(v) for v in yule_walker(A1, A2, SW, 64)])
    k = np.arange(64)
    cov = g[np.abs(k[:, None] - k[None, :])]
    h = coloured.whitened_coefficients(E0, LAW)
    s = np.array(E0, dtype=float)
    d = float(h @ s) / math.sqrt(float(h @ cov @ h))
    d_out = float(h @ s) / math.sqrt(float(h @ (cov + np.eye(64) / 12) @ h))
    assert 1 - d_out / d == pytest.approx(2.8e-8, abs=5e-10)
    # the state's rounding as one more independent innovation: the figure at sigma_w^2 + 1/4
    d_state = math.sqrt(float(coloured.whitened_d2(E0, coloured.Colour(LAW.ar, (SW * SW + F(1, 4)) ** F(1, 2)))))
    assert 1 - d_state / d == pytest.approx(4.4e-6, abs=5e-8)


def test_gate_statistics_coloured__the_named_efficiencies():
    """Frozen e0 0.153507, whitened 0.374836, gap 0.221329: the lead's numpy check of 07:48 and STW's, exactly here."""
    g = yule_walker(A1, A2, SW, 64)
    quad = g[0] * autocorrelation(E0, 0) + 2 * sum(g[k] * autocorrelation(E0, k) for k in range(1, 64))
    d_mf = math.sqrt(float(F(autocorrelation(E0, 0) ** 2) / quad))
    assert coloured.deflection(E0, E0, LAW) == pytest.approx(d_mf, rel=1e-12)
    assert d_mf == pytest.approx(1.3048382084, abs=5e-11)
    fig = coloured.figure(PFA, E0, LAW)
    assert fig["d_whitened"] == pytest.approx(2.0072752146, abs=5e-11)
    assert fig["pd_matched"] == pytest.approx(0.153507, abs=5e-7)
    assert fig["pd_whitened"] == pytest.approx(0.374836, abs=5e-7)
    assert fig["gap"] == pytest.approx(0.221329, abs=5e-7)
    # e0 in white noise at E2's sigma, for scale (D8)
    assert theory.pd_matched(PFA, math.sqrt(autocorrelation(E0, 0)) / 1477) == pytest.approx(0.500206, abs=5e-7)
    assert math.sqrt(autocorrelation(E0, 0)) / 1477 == pytest.approx(2.326864, abs=5e-7)
    # the whitened set, were it to meet white noise of the marginal's variance
    h = coloured.whitened_coefficients(E0, LAW)
    d_white = theory.deflection(h, E0, math.sqrt(float(g[0])))
    assert theory.pd_matched(PFA, d_white) == pytest.approx(0.253197, abs=5e-7)


# --------------------------------------------------------------------- by hand

def hand(law):
    return coloured.Colour((law[0],) if law[1] == 0 else (law[0], law[1]), law[2])


@pytest.mark.parametrize("law, s, expected", [
    # two poles, a1 = 1/2, a2 = -1/4, sigma_w = 1: gamma0 80/63, rho1 2/5
    ((F(1, 2), F(-1, 4), F(1)), [0, 0, 1, 0, 0], F(21, 16)),        # a delta mid-window: the stream's 1 + a1^2 + a2^2
    ((F(1, 2), F(-1, 4), F(1)), [1, 0, 0, 0], F(1)),                # at the window's first sample: one side seen
    ((F(1, 2), F(-1, 4), F(1)), [0, 1, 0, 0], F(5, 4)),             # at its second: 1 + a1^2
    ((F(1, 2), F(-1, 4), F(1)), [1, 2, 3, 0, 0], F(157, 16)),       # the window's
    ((F(1, 2), F(-1, 4), F(1)), [0, 0, 1, 2, 3, 0, 0], F(79, 8)),   # the stream's: two zeros before
    # one pole, a = 1/2, sigma_w = 1
    ((F(1, 2), F(0), F(1)), [0, 1, 2, 3, 0], F(19, 2)),             # the stream's
    ((F(1, 2), F(0), F(1)), [1, 2, 3, 0], F(37, 4)),                # the window's
    ((F(1, 2), F(0), F(1)), [0, 0, 1, 0, 0], F(5, 4)),              # Example 14.2 at sigma_w = 1 (see below)
])
def test_gate_statistics_coloured__the_hand_cases(law, s, expected):
    """Each worked by hand in docs/model/stw.md, and here by Gauss-Jordan on the window's own covariance."""
    a1, a2, sw = law
    assert window_d2(a1, a2, sw, s) == expected
    assert coloured.whitened_d2(s, hand(law)) == expected


def test_gate_statistics_coloured__example_14_2():
    """The source's own worked case: s = delta, R_vv[m] = (1/2)^|m| (unit variance), so sigma_w^2 = 3/4.

    The whitened d^2 is 5/3; unwhitened, the filter of s alone has d^2 = 1. Worked at sigma_w = 1 and scaled:
    d^2 goes as 1 / sigma_w^2.
    """
    law = coloured.Colour((F(1, 2),), F(1))
    delta = [0, 0, 1, 0, 0]
    assert coloured.marginal_variance(law) == F(4, 3)
    assert coloured.whitened_d2(delta, law) * F(4, 3) == F(5, 3)        # scaled to unit variance: sigma_w^2 = 3/4
    d_plain = coloured.deflection(delta, delta, law) ** 2 * 4 / 3
    assert d_plain == pytest.approx(1.0, rel=1e-12)


def test_gate_statistics_coloured__white_noise_is_stats_theory():
    """A colour with a1 = 0 is white: every figure must be STAT's, by STAT's code."""
    rng = np.random.Generator(np.random.PCG64(20261207))
    h = rng.standard_normal(64)
    sigma = 1477.0
    white = coloured.Colour((0,), sigma)
    assert coloured.deflection(h, E0, white) == pytest.approx(theory.deflection(h, E0, sigma), rel=1e-12)
    assert coloured.threshold_known(PFA, h, white) == pytest.approx(recovery.threshold_known_sigma(PFA, sigma, h), rel=1e-12)
    assert np.array_equal(coloured.whitened_coefficients(E0, white), np.array(E0, dtype=float))
    assert coloured.whitened_d2(E0, coloured.Colour((0, 0), F(1477))) == F(11_811_446, 1477 ** 2)


# --------------------------------------------------------------------- the set E2K's model quantises

def test_stw_the_integer_form_and_the_18_bit_set():
    """sigma_w^2 C^-1 e0 is integers over 160,000; its 18-bit set costs nothing measurable and cannot overflow."""
    exact = coloured.whitened_coefficients(E0, LAW, exact=True)
    form = [v * 160_000 for v in exact]
    assert all(v.denominator == 1 for v in form)
    form = [int(v) for v in form]
    assert max(abs(v) for v in form) == 2_062_988 == abs(form[35])
    assert form[:4] == [717_200, -178_862, -853_489, -52_987]
    assert form[60:] == [398_136, 745_683, 452_854, -712_400]
    for k in range(2, 62):    # the interior, written out here
        assert form[k] == 829_077 * E0[k] - 558_574 * (E0[k - 1] + E0[k + 1]) + 144_400 * (E0[k - 2] + E0[k + 2])
    # the corners x 160,000, and the two taps the stream's form would add at k = -1 and 64
    assert (160_000 * (1 + A1 * A1), 160_000 * -A1) == (698_756, -293_600)
    assert (160_000 * -A2 * E0[1], 160_000 * -A2 * E0[62]) == (144_400, -288_800)
    floats = coloured.whitened_coefficients(E0, LAW)
    assert floats.dtype == np.float64 and floats.shape == (64,)
    q18 = quantise.quantise(floats)
    assert np.array_equal(q18, quantise.quantise(form))
    assert int(np.abs(q18).max()) == C.COEFF_MAX == 131_071
    assert int(np.abs(q18).sum()) == 3_180_738 and int(np.abs(q18[q18 != 0]).min()) == 3_367 and (q18 != 0).all()
    assert int(np.abs(q18).sum()) * 32_768 < 2 ** 37        # the largest filter value in s16x1: 2^36.60
    assert math.log2(int(np.abs(q18).sum()) * 32_768) == pytest.approx(36.60, abs=0.005)
    d_real = coloured.deflection(floats, E0, LAW)
    d_q = coloured.deflection(q18, E0, LAW)
    assert 0 < 1 - d_q / d_real < 1e-10
    # the 18-bit set's cost, as docs/model/stw.md states it: d lower by 1.26e-11, Pd by 9.6e-12
    assert 1 - d_q / d_real == pytest.approx(1.26e-11, abs=5e-14)
    assert theory.pd_matched(PFA, d_real) - theory.pd_matched(PFA, d_q) == pytest.approx(9.6e-12, abs=5e-14)
    costs = {bits: theory.pd_matched(PFA, d_real) - theory.pd_matched(PFA, coloured.deflection(quantise.quantise(floats, bits=bits), E0, LAW))
             for bits in (3, 4, 5, 6)}
    assert costs[3] == pytest.approx(0.03037, abs=5e-6) and costs[4] == pytest.approx(0.00895, abs=5e-6)
    assert costs[5] == pytest.approx(0.00045, abs=5e-6) and costs[6] == pytest.approx(0.00017, abs=5e-6)


def test_stw_one_scale_for_the_whole_set():
    """More than one row: row c is sigma_ref^2 C_c^-1 s_c, one scale for the set, and its d is the optimum's.

    The 07:56 wording, each row scaled by its own sigma_w^2, changes the channels' weights: its d is lower.
    """
    rows = [[3 * v for v in E0], [-v for v in E0], [2 * v for v in E0]]
    laws = [LAW, coloured.Colour((F(-3, 5),), F(552765, 100) * F(4, 5)), coloured.Colour((F(4, 5),), F(552765, 100) * F(3, 5))]
    h = coloured.whitened_coefficients(rows, laws, exact=True)
    optimum = math.sqrt(float(coloured.whitened_d2(rows, laws)))
    assert coloured.deflection([[float(v) for v in r] for r in h], rows, laws) == pytest.approx(optimum, rel=1e-12)
    own = [[v * laws[c].sigma_w ** 2 / laws[0].sigma_w ** 2 for v in h[c]] for c in range(3)]
    assert coloured.deflection([[float(v) for v in r] for r in own], rows, laws) < optimum * (1 - 1e-3)


# --------------------------------------------------------------------- the stated limits, and the tolerance, held

SHORT_PFA = 121 / 12_001          # pfa_effective of a threshold from 12,000 scores at 0.01: k = 120


def named():
    fig = coloured.figure(PFA, E0, LAW)
    return fig["d_whitened"], fig["d_matched"]


def shortfall_in_se(h):
    """How far below the named figure a set's predicted efficiency is, in standard errors: (at 100,000 injections
    with a known threshold, at E2K's short form, 4,000 injections and m = 12,000 at pfa_effective)."""
    dw, _ = named()
    d = coloured.deflection(h, E0, LAW)
    long = (theory.pd_matched(PFA, dw) - theory.pd_matched(PFA, d)) / tolerance.tolerance(PFA, dw, 100_000)["se_total"]
    short = ((theory.pd_matched(SHORT_PFA, dw) - theory.pd_matched(SHORT_PFA, d))
             / tolerance.tolerance(SHORT_PFA, dw, 4_000, 12_000)["se_total"])
    return long, short


THETA = math.acos(float(A1) / (2 * 0.95))      # the named law's pole angle; r = 0.95


def whitened_at_period(period):
    """The filter whitened for r 0.95 at another period (a2 the named law's)."""
    return coloured.whitened_coefficients(E0, coloured.Colour((2 * 0.95 * math.cos(2 * math.pi / period), A2), 1))


def whitened_at_radius(r):
    """The filter whitened for the named period at another radius."""
    return coloured.whitened_coefficients(E0, coloured.Colour((2 * r * math.cos(THETA), -r * r), 1))


def test_stw_the_near_colours_pass_as_the_named_one():
    """THE STATED LIMIT (the lead, 07:59), on grids.

    At 100,000 injections with a known threshold:
    - filters whitened for r 0.95 at periods 22 to 28, every quarter frame, are within 2.1 se of the named
      figure, the farthest 2.06 at period 28;
    - for radii 0.93 to 0.98 at the named period, every 0.005, within 1.7 se, the farthest 1.67 at 0.98.
    At E2K's short form, periods 20 to 30 (every half frame) and radii 0.90 to 0.98 (every 0.01) are within
    0.90 and 1.15 se, inside the tolerance's 4: none is told apart from the named colour.
    And the sweep can see: period 18, and radius 0.85, are far outside at 100,000.
    """
    by_period = [shortfall_in_se(whitened_at_period(22 + 0.25 * i))[0] for i in range(25)]
    by_radius = [shortfall_in_se(whitened_at_radius(0.93 + 0.005 * i))[0] for i in range(11)]
    print("\nperiods 22 to 28: largest %.3f se; radii 0.93 to 0.98: largest %.3f se" % (max(by_period), max(by_radius)))
    assert max(by_period) <= 2.1 and max(by_period) == pytest.approx(2.06, abs=0.005) == by_period[-1]
    assert max(by_radius) <= 1.7 and max(by_radius) == pytest.approx(1.67, abs=0.005) == by_radius[-1]
    assert min(by_period + by_radius) >= 0                     # the named filter is the optimum
    short_period = [shortfall_in_se(whitened_at_period(20 + 0.5 * i))[1] for i in range(21)]
    short_radius = [shortfall_in_se(whitened_at_radius(0.90 + 0.01 * i))[1] for i in range(9)]
    print("short form: periods 20 to 30 largest %.3f se; radii 0.90 to 0.98 largest %.3f se"
          % (max(short_period), max(short_radius)))
    assert max(short_period) == pytest.approx(0.90, abs=0.005) and max(short_radius) == pytest.approx(1.15, abs=0.005)
    assert max(short_period + short_radius) < tolerance.Z_GATE
    assert shortfall_in_se(whitened_at_period(18))[0] > 50 and shortfall_in_se(whitened_at_radius(0.85))[0] > 30


def test_stw_the_near_colour_is_a_fifth_of_a_standard_error_away():
    """The filter whitened for (315/169, -12/13), r 0.961 at period 25.2: Pd 0.374557, 0.00028 below the
    named figure, 0.18 se at 100,000 with a known threshold. The gate's control shows it INSIDE."""
    near = coloured.whitened_coefficients(E0, coloured.Colour((F(315, 169), F(-12, 13)), F(1)))
    assert theory.pd_matched(PFA, coloured.deflection(near, E0, LAW)) == pytest.approx(0.374557, abs=5e-7)
    assert shortfall_in_se(near)[0] == pytest.approx(0.18, abs=0.005)


def test_stw_the_stream_band_cut_to_the_window():
    """The stream's band form (the interior rule at every tap, the pulse taken as zero outside the window), cut to
    the core's 64 taps, is 0.00105 below the window's optimum: 0.69 se at 100,000 with a known threshold. INSIDE."""
    d0, d1, d2 = 1 + A1 * A1 + A2 * A2, A1 * A2 - A1, -A2

    def at(i):
        return E0[i] if 0 <= i < 64 else 0
    band = [float(d0 * E0[i] + d1 * (at(i - 1) + at(i + 1)) + d2 * (at(i - 2) + at(i + 2))) for i in range(64)]
    dw, _ = named()
    below = theory.pd_matched(PFA, dw) - theory.pd_matched(PFA, coloured.deflection(band, E0, LAW))
    assert below == pytest.approx(0.00105, abs=5e-6)
    assert shortfall_in_se(band)[0] == pytest.approx(0.69, abs=0.005)


@pytest.mark.parametrize("n, m, pfa, width, catch, gap_se", [
    (100_000, None, 0.01, 0.00612, 0.01225, 144.58),
    (100_000, 100_000, 0.0100099, 0.01892, 0.03784, 46.81),
    (100_000, 300_000, 0.0100033, 0.01201, 0.02403, 73.70),
    (50_000, 150_000, 0.0100066, 0.01699, 0.03398, 52.12),
    (4_000, 12_000, 0.0100825, 0.05999, 0.11997, 14.79),
    (4_000, None, 0.01, 0.03062, 0.06123, 28.92),
    (25_000, 25_000, 0.0100396, 0.03781, 0.07562, 23.44),
    (25_000, None, 0.01, 0.01225, 0.02449, 72.29),
])
def test_stw_the_tolerance_table(n, m, pfa, width, catch, gap_se):
    """docs/model/stw.md's table: with m given, at pfa_effective = (k + 1)/(m + 1), k = floor(0.01 m), as
    threshold_from_scores hands it (the lead, 08:03); with a known threshold at 0.01. The gap is taken at the
    row's own pfa."""
    p = PFA if m is None else (int(F(PFA) * m) + 1) / (m + 1)
    assert p == pytest.approx(pfa, abs=5e-8)
    dw, dm = named()
    t = tolerance.tolerance(p, dw, n, m)
    gap = theory.pd_matched(p, dw) - theory.pd_matched(p, dm)
    assert t["tolerance"] == pytest.approx(width, abs=5e-6)
    assert tolerance.catch_margin(p, dw, n, m) == pytest.approx(catch, abs=5e-6)
    assert gap / t["se_total"] == pytest.approx(gap_se, abs=0.005)
    if (n, m) == (4_000, 12_000):
        # the gap at this pfa over se, 0.221768 / 0.014997 = 14.79 (above), the gap check_whitened works;
        # and the gap at 0.01 over the same se, 14.7585, the figure ruled for E2K at 08:04, which is
        # E2K's 14.7584 worked from the rounded 0.221328 / 0.014997
        assert gap == pytest.approx(0.221768, abs=5e-7)
        assert t["se_total"] == pytest.approx(0.014997, abs=5e-7)
        assert (theory.pd_matched(PFA, dw) - theory.pd_matched(PFA, dm)) / t["se_total"] == pytest.approx(14.7585, abs=5e-5)


# --------------------------------------------------------------------- refusals, each by name

def refused(name, fn, *args, **kwargs):
    with pytest.raises(StatRefusal) as e:
        fn(*args, **kwargs)
    assert e.value.name == name, e.value


def test_stw_each_refusal_by_name():
    two = coloured.Colour((F(1, 2), F(-1, 4)), F(1))
    refused("SHAPE", coloured.whitened_coefficients, [1, 2, 3], two)                       # fewer than 4 taps
    refused("SHAPE", coloured.whitened_coefficients, [[1, 2, 3, 4], [1, 2, 3]], [two, two])  # ragged
    refused("SHAPE", coloured.whitened_coefficients, [[1, 2, 3, 4], [1, 2, 3, 4]], [two])   # one colour, two rows
    refused("SHAPE", coloured.whitened_coefficients, [1, 2, 3, 4], coloured.Colour((0.1, 0.1, 0.1), 1))
    refused("SHAPE", coloured.deflection, [1, 2, 3, 4], [1, 2, 3, 4, 5], two)
    refused("VALUE_TYPE", coloured.whitened_coefficients, [1, 2, True, 4], two)
    refused("VALUE_TYPE", coloured.whitened_coefficients, [1, 2, "3", 4], two)
    refused("VALUE_TYPE", coloured.whitened_coefficients, [1.0, 2, 3, 4], two, exact=True)
    refused("VALUE_TYPE", coloured.whitened_coefficients, [1, 2, 3, 4], ((F(1, 2), F(-1, 4)), F(1)))
    refused("NOT_FINITE", coloured.deflection, [1, 2, float("nan"), 4], [1, 2, 3, 4], two)
    refused("SIGMA", coloured.whitened_coefficients, [1, 2, 3, 4], coloured.Colour((F(1, 2),), 0))
    refused("SIGMA", coloured.whitened_coefficients, [1, 2, 3, 4], coloured.Colour((F(1, 2),), -1))
    for ar in ((F(1),), (F(1, 2), F(3, 5)), (F(0), F(-1)), (F(-8, 5), F(-3, 5))):
        refused("SIGMA", coloured.deflection, [1, 2, 3, 4], [1, 2, 3, 4], coloured.Colour(ar, 1))
    refused("ZERO_SET", coloured.whitened_coefficients, [0, 0, 0, 0], two)
    refused("ZERO_SET", coloured.deflection, [0, 0, 0, 0], [1, 2, 3, 4], two)
    refused("ZERO_SET", coloured.threshold_known, PFA, [0, 0, 0, 0], two)
    refused("INEXACT_INPUT", coloured.deflection, [2 ** 60, 1, 1, 1], [1, 2, 3, 4], two)
    refused("PROBABILITY_RANGE", coloured.threshold_known, 1.0, [1, 2, 3, 4], two)
    fig = coloured.figure(PFA, E0, LAW)
    dw, dm = fig["d_whitened"], fig["d_matched"]
    refused("TOLERANCE_UNDEFINED", coloured.check_whitened, 100, 306, PFA, dw, dm)       # the rival rule
    assert coloured.check_whitened(100, 307, PFA, dw, dm)["catch_margin"] < 0.221329
    refused("TOO_FEW_NOISE_SCORES", coloured.check_whitened, 1500, 4000, PFA, dw, dm, 9_999)
    refused("COUNT_RANGE", coloured.check_whitened, 4001, 4000, PFA, dw, dm)
    # the order: catch_margin's refusals before the rule, the rule before a bad found
    refused("TOO_FEW_NOISE_SCORES", coloured.check_whitened, 100, 306, PFA, dw, dm, 9_999)
    refused("TOLERANCE_UNDEFINED", coloured.check_whitened, 307, 306, PFA, dw, dm)        # found > n, the rule first
    for count in (0, -1, 2.0, True, "3"):
        refused("SHAPE", coloured.correlations, LAW, count)
    assert coloured.correlations(LAW, 1) == [1]


# Each case differs from its coefficients in one way only, so one clause of deflection's shape check
# refuses it; and what that clause's removal would silently work instead, by the tree's own module.
SHAPE_CASES = {
    "one-against-rows": ([1, 2, 3, 4], [[1, 2, 3, 4]], ([1, 2, 3, 4], [1, 2, 3, 4])),
    "row-count": ([[1, 2, 3, 4]] * 2, [[1, 2, 3, 4]] * 3, ([[1, 2, 3, 4]] * 2, [[1, 2, 3, 4]] * 2)),
    "width": ([1, 2, 3, 4], [1, 2, 3, 4, 5], ([1, 2, 3, 4], [1, 2, 3, 4])),
}
SHAPE_LINE = "if one_h != one_s or len(h) != len(s) or len(h[0]) != len(s[0]):"
SHAPE_CLAUSES = {"one-against-rows": "one_h != one_s or ", "row-count": "or len(h) != len(s) ",
                 "width": " or len(h[0]) != len(s[0])"}


@pytest.mark.parametrize("name", sorted(SHAPE_CASES))
def test_stw_deflection_refuses_each_difference_of_shape(name):
    """Each clause of deflection's shape check, alone: in each case the other two clauses hold, and
    one colour serves any number of rows, so nothing else refuses it."""
    coeffs, injected, _ = SHAPE_CASES[name]
    two = coloured.Colour((F(1, 2), F(-1, 4)), F(1))
    refused("SHAPE", coloured.deflection, coeffs, injected, two)


def copy_of_coloured(where, label):
    """stats/coloured.py's text with one clause taken out of deflection's shape check, loaded under a name of
    its own. A clause not found exactly once is refused, PLANT-DOES-NOT-APPLY."""
    with open(coloured.__file__, encoding="utf-8") as f:
        text = f.read()
    clause = SHAPE_CLAUSES[label]
    if text.count(SHAPE_LINE) != 1 or SHAPE_LINE.count(clause) != 1:
        pytest.fail("PLANT-DOES-NOT-APPLY: the shape line is in stats/coloured.py %d time(s), and %r in it %d"
                    % (text.count(SHAPE_LINE), clause, SHAPE_LINE.count(clause)))
    text = text.replace(SHAPE_LINE, SHAPE_LINE.replace(clause, ""))
    name = "coloured_stw_without_%s" % label.replace("-", "_")
    path = os.path.join(str(where), name + ".py")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.mark.parametrize("label", sorted(SHAPE_CLAUSES))
def test_stw_control__deflection_with_one_shape_clause_taken_out_is_caught(tmp_path, label):
    """With one clause taken out of a copy, exactly that clause's case passes unrefused, and gives what the
    tree's module gives for the inputs cut to agree: the copy works the case silently. The other two cases
    are still refused SHAPE. With the width clause out, test_stw_each_refusal_by_name's width line fails
    as well (STW's run of 09:42); that test also holds the clause."""
    copy = copy_of_coloured(tmp_path, label)
    two_copy = copy.Colour((F(1, 2), F(-1, 4)), F(1))
    two = coloured.Colour((F(1, 2), F(-1, 4)), F(1))
    for name, (coeffs, injected, (cut_h, cut_s)) in SHAPE_CASES.items():
        if name == label:
            assert copy.deflection(coeffs, injected, two_copy) == pytest.approx(
                coloured.deflection(cut_h, cut_s, two), rel=1e-12)
        else:
            refused("SHAPE", copy.deflection, coeffs, injected, two_copy)


# --------------------------------------------------------------------- what the doc states

def test_stw_the_score_correlations():
    """Scores 64 and 128 frames apart: the frozen model's +0.0417 and -9.4e-4; the whitened set's near zero."""
    g = [float(v) for v in yule_walker(A1, A2, SW, 200)]
    k = np.arange(64)
    cov0 = np.array(g)[np.abs(k[:, None] - k[None, :])]
    s = np.array(E0, dtype=float)
    h = coloured.whitened_coefficients(E0, LAW)

    def corr(f, lag):
        return float(f @ np.array(g)[np.abs(k[:, None] + lag - k[None, :])] @ f) / float(f @ cov0 @ f)
    assert corr(s, 64) == pytest.approx(0.0417, abs=5e-5)
    assert corr(s, 128) == pytest.approx(-9.42e-4, abs=5e-6)
    assert abs(corr(h, 64)) < 3e-6 and abs(corr(h, 128)) < 1e-8
    assert corr(h, 64) == pytest.approx(2.6e-6, abs=5e-8) and corr(h, 128) == pytest.approx(-4.2e-9, abs=5e-11)


def start_propagation(p0, frames, a1, a2, sw2):
    """The state covariance (v[n-1], v[n]) from p0 at frame K on, in Python floats: [[x, y], [y, z]] each step."""
    out = []
    p = p0
    for _ in range(frames):
        out.append(p)
        x, y, z = p
        # A = [[0, 1], [a2, a1]]: A P A^T + diag(0, sigma_w^2)
        nx = z
        ny = a2 * y + a1 * z
        nz = a2 * a2 * x + 2 * a1 * a2 * y + a1 * a1 * z + sw2
        p = (nx, ny, nz)
    return out


def test_stw_the_start_at_k():
    """E2K's start (two white samples at 1477, then the recursion) overshoots; one special frame does not.

    The special frame, ruled 07:59 into E2K's generator: v[K] = (734/761) v[K-1] + w', w' at 19,497/50.
    """
    a1, a2, sw2 = float(A1), float(A2), float(SW) ** 2
    g0 = float(coloured.marginal_variance(LAW))
    rho1 = 734 / 761
    w2 = 1477.0 ** 2
    first = (w2, a1 * w2, (a1 * a1 + a2 * a2) * w2 + sw2)                    # (v[K-1], v[K]) from two white samples
    e2k = start_propagation(first, 2000, a1, a2, sw2)
    assert [p[2] / g0 for p in e2k[:6]] == pytest.approx([4.1947, 8.874, 13.301, 16.1518, 16.7708, 15.209], abs=6e-4)
    assert max(p[2] for p in e2k) / g0 == pytest.approx(16.7708, abs=5e-5)
    out_of_range = sum(2 * theory.q(32767.5 / math.sqrt(p[2])) for p in e2k)
    assert 1.0e-7 < out_of_range < 1.2e-7
    special = (w2, rho1 * w2, rho1 * rho1 * w2 + (19497 / 50) ** 2)
    cure = start_propagation(special, 2000, a1, a2, sw2)
    assert max(p[2] for p in cure) / g0 == pytest.approx(1.0000047, abs=2e-7)
    assert sum(2 * theory.q(32767.5 / math.sqrt(p[2])) for p in cure) < 1e-100
    assert math.sqrt(float(coloured.marginal_variance(LAW) * (1 - F(734, 761) ** 2))) == pytest.approx(389.939532, abs=1e-6)

    def settled(seq):
        last = 0
        for n, (x, y, z) in enumerate(seq):
            if max(abs(x - g0), abs(y - rho1 * g0), abs(z - g0)) / g0 > 1e-7:
                last = n + 1
        return last
    assert settled(e2k) == 187 and settled(cure) == 39


def test_stw_the_start_does_not_reach_the_judged_windows():
    """E2K's start, without the cure, moves a window's figure by the state's error carried into it.

    A window whose first sample is frame K + j has covariance C + Phi A^j D A^jT Phi^T, D the error of the pair
    (v[K-1], v[K]) against the stationary pair and Phi the window's response to its starting state. At j = 64
    the whitened Pd moves 1.7e-10 and the frozen model's 3.9e-6; from j = 256, under 1e-14 each.
    """
    a1, a2 = float(A1), float(A2)
    g = np.array([float(v) for v in yule_walker(A1, A2, SW, 64)])
    k = np.arange(64)
    cov = g[np.abs(k[:, None] - k[None, :])]
    am = np.array([[0.0, 1.0], [a2, a1]])
    stationary = g[0] * np.array([[1.0, g[1] / g[0]], [g[1] / g[0], 1.0]])
    pair = np.array([[1477.0 ** 2, 0.0], [0.0, 1477.0 ** 2]])
    pair = am @ pair @ am.T + np.array([[0.0, 0.0], [0.0, float(SW) ** 2]])     # (v[K-1], v[K]) as E2K's start makes it
    err = pair - stationary
    phi = np.array([np.linalg.matrix_power(am, t)[1] for t in range(64)])
    h = coloured.whitened_coefficients(E0, LAW)
    s = np.array(E0, dtype=float)

    def shifts(j):
        step = np.linalg.matrix_power(am, j)
        c = cov + phi @ (step @ err @ step.T) @ phi.T
        out = []
        for f in (h, s):
            before = theory.pd_matched(PFA, float(f @ s) / math.sqrt(float(f @ cov @ f)))
            after = theory.pd_matched(PFA, float(f @ s) / math.sqrt(float(f @ c @ f)))
            out.append(abs(after - before))
        return out
    w64, f64 = shifts(64)
    assert 1e-10 < w64 < 3e-10 and f64 == pytest.approx(3.9e-6, abs=5e-8)
    assert max(shifts(256)) < 1e-14 and max(shifts(1024)) < 1e-14
