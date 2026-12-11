"""The solve learn_whiten is designed to make, restated here in Python, against the model's: the positive-definite
check refuses nothing that the stationarity triangle on the rounded law lets through (parcel RTL-W, round 10;
docs/rtl/rtlw.md, section 5; the lead's ruling on RQ6, 2026-12-10).

WHAT "THE FABRIC" MEANS IN THIS FILE: a Python restatement of the design's arithmetic, written from
docs/rtl/rtlw.md and the model's inequalities. It is not rtl/learn/learn.sv, and it reads nothing of it: its triangle
is written from the model's inequality, so no fault in learn.sv's text can reach this test. What it holds is a
property of the arithmetic the design chose. The benches hold learn.sv to the model (rtl/tb/bench_rtlw_learn.py and
its mutants, docs/rtl/rtlw.md, section 11).

THE FABRIC'S SOLVE, so restated, for one channel at order p of 1 or 2, lag sums R_0..R_p over T taps, 2p <= T,
F = law_frac_bits:

    r'_l = R_l u_l, u_l = prod_{m=0..p, m != l} (T - m)                      (`model.whiten.scale`)
    p = 1   check |r'_1| < r'_0;                           A_1 = rhe(r'_1 2^F, r'_0)
    p = 2   check Delta > 0 and |N_2| < Delta;             A_m = rhe(N_m 2^F, Delta)
            Delta = r'_0^2 - r'_1^2, N_1 = r'_1 (r'_0 - r'_2), N_2 = r'_0 r'_2 - r'_1^2
    then the triangle: |A_2| < 2^F, A_1 + A_2 < 2^F, A_2 - A_1 < 2^F (A_2 = 0 at p = 1)

WHAT IS HELD.
- **The claim:** wherever the check refuses, the law the same divisions give without the check fails the triangle,
  and fails `model.whiten.stationary` too. So the check alone decides no outcome at p <= 2.
  - A non-zero divisor's quotient is rounded as `model.whiten.law` rounds a coefficient: `round_half_even` of the
    exact fraction.
  - A zero divisor is answered as the fabric's restoring divider answers it (`restoring`): every quotient bit 1, then
    the rounding's one more, so a magnitude of 2^QB_LAW with the dividend's sign.
- **The closed forms are the model's:** the restated outcome (WHITEN_LAW, or the law) equals `model.whiten.law`'s on
  every case drawn.
- **The triangle is the model's step-down at p <= 2,** on every law worked here.
- **The divider is round_half_even** wherever its quotient fits QB_LAW bits.

THE CASES.
- Every triple (pair at p = 1) of lag sums in a small range, at several T.
- A seeded sample at the real widths, count_bits 32 and T up to 128 under both profiles, drawn four ways:
  - uniform;
  - at the check's edges;
  - near the stationarity triangle's edges, from a law;
  - around a zero divisor.

  Each kind of refusal is counted, and the test fails if any kind was never reached.

THE MODEL'S SIDE OF THE SAME FINDING is LRN-W's (docs/model/lrn-w.md, limit 12 and row C9): in the model a removed
check is seen only at a zero divisor, as a ZeroDivisionError,
`test_control_learner_whitens__the_positive_definite_test_removed_is_seen_only_where_a_divisor_is_zero` (its
control 4), and `test_lrn_w_learner_at_order_2_and_below_the_positive_definite_test_matters_only_where_a_divisor_is_zero`
holds it on a box of lag sums. This file holds it at the real widths, with the fabric's own answer to a zero divisor
in place of the exception: there too the triangle refuses. So in the fabric the check removed alone changes no
output, and the benches drive both zero divisors (r'_0 = 0, and Delta = 0 at order 2) to hold the refusal's name.

THE CONTROLS. Each is the same search given one fault, and must find a counterexample:
  - the triangle without its sum, A_1 + A_2 < 2^F;
  - the triangle without its difference, A_2 - A_1 < 2^F;
  - a zero divisor answered 0 instead of the divider's all ones;
  - the triangle without |A_2| < 2^F.

WHAT IT CANNOT SEE.
- The RTL itself, or any fault in its text: this holds the arithmetic the RTL is designed to make, restated. The
  benches hold the RTL to the model.
- A triple outside the ranges and draws here.
- Whether a triple is the lag sums of any stream: a superset is checked.
- What an unguarded restoring division answers when its quotient does not fit QB_LAW bits: the fabric never divides
  an estimate the check refused, so that answer is not part of the claim.
"""
import itertools
import random
from fractions import Fraction

from spec import constants as C
from model import whiten
from model.refusal import Refusal
from model.weights import round_half_even

F = C.LEARN_LAW_FRAC_BITS
ONE = 1 << F
QB_LAW = F + 2          # the wide divider's quotient bits for a law (docs/rtl/rtlw.md): |a_m| < 2 where the check passes
# Moved by the lead on 2026-12-10, at r10's merge of E3W: the seed first written here, and SEED + 1, were E3W's base
# "against_v1" and its next, ruled at 06:14 (vectors/e3w/rule.json), and test_e3w_prediction holds that no other file
# under the nine tops its guard scans (SEED_TOPS, this folder among them; rtl/ is not scanned, docs/model/e3w.md limit
# 10) holds an E3W seed. 2026121090 and 2026121091 were held by no file of r10 then.
SEED = 2026121090
DRAWS = 6000           # of each kind, under each profile, at each order


# ------------------------------------------------------------------ the fabric's arithmetic

def restoring(dividend, divisor, qb):
    """The fabric's wide divider on magnitudes: qb quotient bits, a bit a step, then the rounding in one place (one
    more when twice the remainder passes the divisor, or equals it with the quotient odd). Returns the magnitude."""
    r, q = dividend >> qb, 0
    for i in range(qb - 1, -1, -1):
        t = (r << 1) | ((dividend >> i) & 1)
        if t >= divisor:
            r, q = t - divisor, (q << 1) | 1
        else:
            r, q = t, q << 1
    twice = r << 1
    return q + (1 if twice > divisor or (twice == divisor and q & 1) else 0)


def divide(num, den, zero=None):
    """A coefficient num 2^F / den as the fabric makes it. `zero` replaces the divider's answer to a zero divisor
    (for a control); None is the divider's own."""
    if den == 0:
        if zero is not None:
            return zero
        mag = restoring(abs(num) << F, 0, QB_LAW)
        return mag if num >= 0 else -mag
    v = Fraction(num, den)
    return round_half_even(v.numerator << F, v.denominator)


def scaled(lags, taps, order):
    return [lags[l] * whiten.scale(taps, order, l) for l in range(order + 1)]


def check(rp, order):
    """The fabric's positive-definite check on r'_0..r'_p."""
    if order == 1:
        return abs(rp[1]) < rp[0]
    delta = rp[0] * rp[0] - rp[1] * rp[1]
    return delta > 0 and abs(rp[0] * rp[2] - rp[1] * rp[1]) < delta


def law_of(rp, order, zero=None):
    """The fabric's divisions, made whether or not the check passed: (A_1,) or (A_1, A_2)."""
    if order == 1:
        return (divide(rp[1], rp[0], zero),)
    delta = rp[0] * rp[0] - rp[1] * rp[1]
    n1 = rp[1] * (rp[0] - rp[2])
    n2 = rp[0] * rp[2] - rp[1] * rp[1]
    return (divide(n1, delta, zero), divide(n2, delta, zero))


def triangle(law):
    a1, a2 = law[0], (law[1] if len(law) > 1 else 0)
    return abs(a2) < ONE and a1 + a2 < ONE and a2 - a1 < ONE


def triangle_without_sum(law):
    a1, a2 = law[0], (law[1] if len(law) > 1 else 0)
    return abs(a2) < ONE and a2 - a1 < ONE


def triangle_without_difference(law):
    a1, a2 = law[0], (law[1] if len(law) > 1 else 0)
    return abs(a2) < ONE and a1 + a2 < ONE


def triangle_without_a2(law):
    a1, a2 = law[0], (law[1] if len(law) > 1 else 0)
    return a1 + a2 < ONE and a2 - a1 < ONE


def kind(rp, order):
    """Why the check refuses, for the count of what was reached; None where it passes."""
    if check(rp, order):
        return None
    if order == 1:
        return "p1-zero-divisor" if rp[0] == 0 else "p1-not-positive-definite"
    delta = rp[0] * rp[0] - rp[1] * rp[1]
    if delta == 0:
        return "p2-zero-divisor"
    return "p2-delta-negative" if delta < 0 else "p2-n2-past-delta"


def counterexamples(cases, tri=triangle, zero=None):
    """The cases the check refuses whose law, the divisions made anyway, passes `tri`: the claim's failures."""
    out = []
    for taps, order, lags in cases:
        rp = scaled(lags, taps, order)
        if not check(rp, order) and tri(law_of(rp, order, zero)):
            out.append((taps, order, lags))
    return out


def fabric_outcome(lags, taps, order):
    rp = scaled(lags, taps, order)
    if not check(rp, order):
        return "WHITEN_LAW"
    law = law_of(rp, order)
    return law if triangle(law) else "WHITEN_LAW"


def model_outcome(lags, taps, order):
    try:
        return whiten.law(list(lags), taps, order, F)
    except Refusal as e:
        assert e.name == "WHITEN_LAW", e
        return "WHITEN_LAW"


# ------------------------------------------------------------------ the cases

def small_cases():
    out = []
    for taps in (2, 3, 4, 5, 8, 128):
        for r0, r1 in itertools.product(range(0, 49), range(-64, 65)):
            out.append((taps, 1, (r0, r1)))
    for taps in (4, 5, 6, 7, 128):
        for r0, r1, r2 in itertools.product(range(0, 17), range(-24, 25), range(-24, 25)):
            out.append((taps, 2, (r0, r1, r2)))
    return out


def bounds(profile):
    prof = C.PROFILES[profile]
    s2 = max(prof["sample_min"] ** 2, prof["sample_max"] ** 2)
    n = (1 << C.LEARN_COUNT_BITS) - 1
    return n, s2


def drawn_cases():
    """The seeded draws at the real widths: (taps, order, lags), each kind DRAWS times a profile and an order."""
    rng = random.Random(SEED)
    out = []
    for profile in sorted(C.PROFILES):
        n, s2 = bounds(profile)
        for order in (1, 2):
            for _ in range(DRAWS):                       # uniform over the ranges a stream can reach
                taps = rng.randint(2 * order, C.MAX_TAPS)
                lag0, lag = n * taps * s2, n * (taps - 1) * s2
                out.append((taps, order, (rng.randint(0, lag0),) + tuple(rng.randint(-lag, lag) for _ in range(order))))
            for _ in range(DRAWS):                       # at the check's edges, a few units either side
                taps = rng.randint(2 * order, C.MAX_TAPS)
                out.append((taps, order, at_the_edge(rng, taps, order, n * taps * s2)))
            for _ in range(DRAWS):                       # near the triangle's edges, from a law
                taps = rng.randint(2 * order, C.MAX_TAPS)
                out.append((taps, order, from_a_law(rng, taps, order, n * taps * s2)))
            for _ in range(DRAWS // 10):                 # a zero divisor, and next to one
                taps = rng.randint(2 * order, C.MAX_TAPS)
                out.append((taps, order, around_zero(rng, taps, order, n * taps * s2)))
    return out


def at_the_edge(rng, taps, order, lag0):
    u = [whiten.scale(taps, order, l) for l in range(order + 1)]
    r0 = rng.randint(1, lag0)
    sign = rng.choice((-1, 1))
    r1 = sign * ((r0 * u[0]) // u[1]) + rng.randint(-3, 3)          # |r'_1| at r'_0, either side
    if order == 1:
        return (r0, r1)
    rp0, rp1 = r0 * u[0], r1 * u[1]
    delta = rp0 * rp0 - rp1 * rp1
    if delta <= 0:                                                    # step 1 refuses: make r'_1 smaller
        r1 = sign * rng.randint(0, (r0 * u[0]) // u[1] // 2)
        rp1 = r1 * u[1]
        delta = rp0 * rp0 - rp1 * rp1
    target = rng.choice((-1, 1)) * delta + rp1 * rp1                  # N_2 at +-Delta: r'_0 r'_2 = r'_1^2 +- Delta
    r2 = (target // rp0) // u[2] + rng.randint(-3, 3)
    return (r0, r1, r2)


def from_a_law(rng, taps, order, lag0):
    """Lag sums from an exact AR law near the triangle's edges: rho_1 = a_1 / (1 - a_2), rho_2 = a_1 rho_1 + a_2,
    r_l = r_0 rho_l, R_l = r_l (T - l), rounded."""
    eps = Fraction(rng.randint(-8, 8), 1 << (F + rng.randint(0, 3)))
    if order == 1:
        a1, a2 = rng.choice((-1, 1)) * (1 + eps), Fraction(0)
    else:
        edge = rng.randint(0, 2)
        if edge == 0:                                                  # a_2 near +-1
            a2 = rng.choice((-1, 1)) * (1 + eps)
            a1 = Fraction(rng.randint(-(1 << 20), 1 << 20), 1 << 21) * (1 - abs(a2)) if abs(a2) < 1 else Fraction(0)
        else:                                                          # a_1 + a_2 or a_2 - a_1 near 1
            a2 = Fraction(rng.randint(-(1 << 22), (1 << 22) - 1), 1 << 22)
            a1 = (1 if edge == 1 else -1) * (1 - a2 + eps)
    if a2 == 1:
        a2 -= Fraction(1, 1 << 40)
    rho1 = a1 / (1 - a2)
    rho2 = a1 * rho1 + a2
    r0 = Fraction(rng.randint(lag0 // 4, lag0), taps)
    rho = (Fraction(1), rho1, rho2)
    return tuple(round(r0 * rho[l] * (taps - l)) for l in range(order + 1))


def around_zero(rng, taps, order, lag0):
    """A zero r'_0, or (p = 2) |r'_1| = r'_0, and the triples next to them."""
    u = [whiten.scale(taps, order, l) for l in range(order + 1)]
    if order == 1 or rng.random() < 0.3:
        return (0,) + tuple(rng.randint(-3, 3) for _ in range(order))
    r0 = u[1] * rng.randint(1, lag0 // u[1])                           # r'_0 a multiple of u_1 u_0, so |r'_1| = r'_0 can be met
    r1 = rng.choice((-1, 1)) * (r0 * u[0] // u[1]) + rng.choice((0, 0, 0, -1, 1))
    return (r0, r1, rng.randint(-lag0, lag0))


# ------------------------------------------------------------------ the tests

def held(cases):
    """Every case: the fabric's outcome is the model's; where the check refuses, the law without it fails the
    triangle and the model's stationarity; the triangle is the model's on every law worked. Returns what each kind
    of refusal reached."""
    reached = {}
    wrong = []
    for taps, order, lags in cases:
        rp = scaled(lags, taps, order)
        law = law_of(rp, order)
        if triangle(law) != whiten.stationary(law, F):
            wrong.append(("the triangle is not the model's step-down", taps, order, lags, law))
        k = kind(rp, order)
        if k is not None:
            reached[k] = reached.get(k, 0) + 1
            if triangle(law):
                wrong.append(("the check refuses and the triangle passes", taps, order, lags, law))
        if fabric_outcome(lags, taps, order) != model_outcome(lags, taps, order):
            wrong.append(("the fabric's outcome is not the model's", taps, order, lags,
                          (fabric_outcome(lags, taps, order), model_outcome(lags, taps, order))))
    assert not wrong, "%d case(s); the first: %r" % (len(wrong), wrong[0])
    return reached


def test_rtlw_every_triple_in_a_small_range():
    reached = held(small_cases())
    want = {"p1-zero-divisor", "p1-not-positive-definite", "p2-zero-divisor", "p2-delta-negative", "p2-n2-past-delta"}
    assert set(reached) == want, "the small range reached %r, not every kind of %r" % (reached, sorted(want))


def test_rtlw_a_seeded_sample_at_the_real_widths():
    reached = held(drawn_cases())
    want = {"p1-zero-divisor", "p1-not-positive-definite", "p2-zero-divisor", "p2-delta-negative", "p2-n2-past-delta"}
    assert set(reached) == want, "the draws reached %r, not every kind of %r" % (reached, sorted(want))


def test_rtlw_the_divider_is_round_half_even():
    rng = random.Random(SEED + 1)
    for _ in range(20000):
        den = rng.randint(1, 1 << rng.randint(1, 200))
        num = rng.randint(-(den << 1), den << 1)                       # |num / den| < 2: the quotient fits QB_LAW bits
        mag = restoring(abs(num) << F, den, QB_LAW)
        assert (mag if num >= 0 else -mag) == round_half_even(num << F, den), (num, den)
    for num in (0, 1, -1, 5, -(1 << 90)):
        assert abs(divide(num, 0)) == 1 << QB_LAW, num                # a zero divisor: all ones, then one more


def test_rtlw_control_a_triangle_without_its_sum():
    found = counterexamples(small_cases(), tri=triangle_without_sum)
    assert found, "the search found nothing with A_1 + A_2 < 2^F taken out"


def test_rtlw_control_a_triangle_without_its_difference():
    found = counterexamples(small_cases(), tri=triangle_without_difference)
    assert found, "the search found nothing with A_2 - A_1 < 2^F taken out"


def test_rtlw_control_a_zero_divisor_answered_zero():
    found = counterexamples(small_cases(), zero=0)
    assert found and all(scaled(l, t, o)[0] == 0 or o == 2 for t, o, l in found), found[:3]


def test_rtlw_control_a_triangle_without_its_a2_bound():
    found = counterexamples(small_cases(), tri=triangle_without_a2)
    assert found, "the search found nothing with |A_2| < 2^F taken out"


def test_rtlw_the_claim_holds_on_the_small_range_by_the_same_search():
    assert counterexamples(small_cases()) == []
