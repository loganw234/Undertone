"""STW: the statistics gate in coloured noise. The whitened filter is inside the tolerance of its figure,
the frozen model is inside its own figure far below it, and a filter wrong by a stated margin or
whitened for the wrong colour is outside.

THE DATA. `stats.coloured.ar_noise` streams: stationary autoregressive noise in pieces of 12,800 frames,
each piece begun stationary, with the pulse added at a fixed spacing. They exercise the code in
`stats/`. They are not the instrument's generator: the model's coloured stream is E2K's seam test's.

  s16x1   the named law (stats.coloured.NAMED: a1 = 367/200, a2 = -361/400, sigma_w = 167,943/1,000),
          e0 at amplitude 1; 100,000 injections 128 frames apart from frame 0. Each gap holds one
          signal-free score, so the measured threshold comes from the stream itself (m = 100,000).
  s24x3   e0 with gains (3, -1, 2), each channel its own colour and its own draw: the named law with
          sigma_w scaled by 5527.65 / 1477, one pole at -3/5, one pole at 4/5, each marginal near
          5527.65; 25,000 injections 128 apart (m = 25,000).

  128 divides 12,800, so every trial's window and every signal-free score's lies inside one piece.

THE OPERATING POINT. Pfa 0.01, e0 at amplitude 1, 64 taps. In the named colour the whitened filter's d
is 2.0072752 (Pd 0.374836) and the frozen model's, the pulse itself as the filter, 1.3048382 (Pd
0.153507): a gap of 0.221329. White e0 at 1477 is D8's 0.500206.

EQUAL FALSE-ALARM RATE, NEVER EQUAL THRESHOLD. Every set is given its own threshold:
`stats.coloured.threshold_known` for the stationary law, or one measured from its own signal-free
scores by `stats.recovery.threshold_from_scores`, whose pfa_effective is what is handed on with m.

THE TOLERANCE. 4 standard errors, through `stats.coloured.check_whitened` with the frozen model as the
rival, or `stats.tolerance.check_efficiency` where a set is judged against its own figure.

THE CHANCE OF A FALSE ALARM IN THESE TESTS. Seeds are fixed, so the answers do not change from run to
run. Over seeds, each `inside` assertion fails for a correct implementation with probability 6.3e-5,
and each `outside` passes for its fault with the probability its docstring gives. A control prints
the figures it saw: run pytest with -s to read them.

A float from `stats/` is compared with a tolerance, never at full repr (CLAUDE.md, trap 32).
"""
import math
from fractions import Fraction as F

import numpy as np
import pytest

from spec import constants as C
from stats import coloured, matched, quantise, recovery, synth, theory, tolerance
from stats.errors import StatRefusal

PFA = 0.01
PULSE = C.PULSES["e0"]
TAPS = len(PULSE)
SPACING = 128
PIECE = 12_800
LAW = coloured.NAMED.colour
A1, A2, SW = F(367, 200), F(-361, 400), F(167943, 1000)
SIGMA24 = F(552765, 100)                       # 5527.65, the marginal sigma of STAT's s24x3
COLOURS24 = (coloured.Colour(LAW.ar, LAW.sigma_w * SIGMA24 / 1477),
             coloured.Colour((F(-3, 5),), SIGMA24 * F(4, 5)),
             coloured.Colour((F(4, 5),), SIGMA24 * F(3, 5)))

SETUPS = {
    "s16x1": {"gains": (1,), "colours": LAW, "injections": 100_000, "seed": 2026120710},
    "s24x3": {"gains": (3, -1, 2), "colours": COLOURS24, "injections": 25_000, "seed": 2026120711},
}
# The figures each setup is built to give (COMPUTED; docs/model/stw.md). The s16x1 pair is held to
# the closed form in tests/test_stw_coloured.py.
FIGURES = {"s16x1": {"pd_w": 0.374836, "pd_m": 0.153507, "places": 6},
           "s24x3": {"pd_w": 0.44472, "pd_m": 0.17991, "places": 5}}


class Data:
    """One profile's stream, its truth, and what each coefficient set found on it.

    Only the counts and the signal-free scores are kept: a full score array is 100 MB.
    """

    def __init__(self, profile_name):
        s = SETUPS[profile_name]
        self.profile = profile_name
        self.colours = s["colours"]
        self.rows = matched.template(PULSE, s["gains"])
        self.truth = synth.schedule(s["injections"], SPACING)
        frames = s["injections"] * SPACING
        self.noise = coloured.ar_noise(profile_name, frames, self.colours, s["seed"], piece=PIECE)
        self.stream = synth.inject(self.noise, profile_name, self.rows, self.truth)
        self.whitened = coloured.whitened_coefficients(self.rows, self.colours)
        self.d_w = coloured.deflection(self.whitened, self.rows, self.colours)
        self.d_m = coloured.deflection(self.rows, self.rows, self.colours)
        self._cache = {}

    def count(self, scores, threshold, truth=None):
        return recovery.recovery_count(scores, self.truth if truth is None else truth, threshold,
                                       lag=TAPS - 1, taps=TAPS, pulse_len=TAPS)

    def evaluate(self, key, coeffs):
        """Filter the stream once with `coeffs`, and count what it found at the injected index.

        "known"      at threshold_known for THIS set in the stationary law
        "measured"   at the threshold measured from this set's own signal-free scores, "threshold"
                     what threshold_from_scores returned and "free" those scores
        """
        have = self._cache.get(key)
        if have is None:
            scores = matched.matched_scores(self.stream, self.profile, coeffs)
            free = recovery.signal_free_scores(scores, TAPS, self.truth, TAPS)
            known = coloured.threshold_known(PFA, coeffs, self.colours)
            t = recovery.threshold_from_scores(free, PFA)
            have = {"known_threshold": known, "known": self.count(scores, known), "free": free,
                    "threshold": t, "measured": self.count(scores, t["threshold"])}
            self._cache[key] = have
        return have

    def d_of(self, coeffs):
        return coloured.deflection(coeffs, self.rows, self.colours)


_BUILT = {}


def built(profile_name):
    """Each profile's stream is made once for the whole file."""
    if profile_name not in _BUILT:
        _BUILT[profile_name] = Data(profile_name)
    return _BUILT[profile_name]


@pytest.fixture(params=sorted(SETUPS))
def data(request):
    return built(request.param)


@pytest.fixture
def data16():
    return built("s16x1")


@pytest.fixture
def data24():
    return built("s24x3")


def show(label, c, extra=""):
    print("\n%s: found %d of %d, efficiency %.5f, figure %.5f, deviation %+.5f = %+.1f se, tolerance %.5f, %s%s"
          % (label, c["found"], c["n"], c["measured"], c["expected"], c["deviation"], c["z_score"],
             c["tolerance"], "INSIDE" if c["inside"] else "OUTSIDE", extra))


def correct_set(data, which):
    return data.whitened if which == "real" else quantise.quantise(data.whitened)


def as_whitened(data, r):
    """The check, with the CLAIM that the detector ran the whitened filter and the frozen model as the rival."""
    return coloured.check_whitened(r["at_index"], r["n"], PFA, data.d_w, data.d_m)


def as_whitened_measured(data, have):
    t = have["threshold"]
    return coloured.check_whitened(have["measured"]["at_index"], have["measured"]["n"], t["pfa_effective"],
                                   data.d_w, data.d_m, t["m"])


def stream_d(pulse, a1, a2, sigma_w):
    """The stream's d, the chapter's 14.45b for a finite pulse: the innovations' energy over sigma_w^2.

    Worked here in Fractions from the recursion, two samples past the pulse's end; the module does not
    use this route.
    """
    p = [F(v) for v in pulse] + [F(0), F(0)]

    def at(i):
        return p[i] if i >= 0 else F(0)
    energy = sum((p[n] - a1 * at(n - 1) - a2 * at(n - 2)) ** 2 for n in range(len(p)))
    return math.sqrt(float(energy / (sigma_w * sigma_w)))


# --------------------------------------------------------------------- the data is what it says

def test_stw_the_setups_are_at_the_stated_operating_point(data):
    s = SETUPS[data.profile]
    channels = C.PROFILES[data.profile]["channels"]
    assert data.stream.shape == (s["injections"] * SPACING, channels)
    assert len(data.truth) == s["injections"] and int(data.truth[1] - data.truth[0]) == SPACING
    assert SPACING >= recovery.minimum_spacing(TAPS, TAPS, TAPS - 1, 0) and PIECE % SPACING == 0
    f = FIGURES[data.profile]
    assert theory.pd_matched(PFA, data.d_w) == pytest.approx(f["pd_w"], abs=0.5 * 10 ** -f["places"])
    assert theory.pd_matched(PFA, data.d_m) == pytest.approx(f["pd_m"], abs=0.5 * 10 ** -f["places"])
    if data.profile == "s16x1":
        assert data.d_w == pytest.approx(2.0072752146, rel=1e-9)
        assert data.d_m == pytest.approx(1.3048382084, rel=1e-9)
    else:
        # channel 0's sigma_w is the named law's scaled to the profile's sigma, exactly
        assert COLOURS24[0].sigma_w == F(18566602479, 29540000)
        for colour in COLOURS24:
            assert math.sqrt(float(coloured.marginal_variance(colour))) == pytest.approx(5527.65, abs=0.02)


def test_stw_the_test_noise_has_its_law(data):
    """Each channel's variance and lag-1 and lag-2 correlations are the law's, within 5 standard errors.

    The standard error is read from the spread of the pieces' own estimates. Each piece also begins
    stationary: over the pieces, the variance at each of the first 8 frames is within half the
    marginal of it. A start from two white samples would give 4.2 to 16.8 times it (test_stw_coloured).
    """
    colours = [data.colours] * 1 if isinstance(data.colours, coloured.Colour) else list(data.colours)
    for c, colour in enumerate(colours):
        x = data.noise[:, c].astype(np.float64).reshape(-1, PIECE)
        pieces = x.shape[0]
        var_p = (x * x).mean(axis=1)
        law_var = float(coloured.marginal_variance(colour)) + 1 / 12
        rho = [float(v) for v in coloured.correlations(colour, 3)]
        se_var = float(var_p.std(ddof=1)) / math.sqrt(pieces)
        print("\n%s channel %d: variance %.1f, the law's %.1f, %+.1f se (se %.2e relative)"
              % (data.profile, c, var_p.mean(), law_var, (var_p.mean() - law_var) / se_var, se_var / law_var))
        assert se_var / law_var < 0.01
        assert abs(float(var_p.mean()) - law_var) <= 5 * se_var
        for lag in (1, 2):
            cov_p = (x[:, :-lag] * x[:, lag:]).mean(axis=1)
            pooled = float(cov_p.mean() / var_p.mean())
            se = float((cov_p / var_p).std(ddof=1)) / math.sqrt(pieces)
            print("  lag %d: %.5f, the law's %.5f, %+.1f se (se %.1e)" % (lag, pooled, rho[lag], (pooled - rho[lag]) / se, se))
            assert se < 1e-3
            assert abs(pooled - rho[lag]) <= 5 * se
        start = (x[:, :8] ** 2).mean(axis=0) / law_var
        print("  the first 8 frames over %d pieces, variance / the law's: %s" % (pieces, " ".join("%.3f" % v for v in start)))
        assert ((start > 0.5) & (start < 1.5)).all()
    for a in range(len(colours)):
        for b in range(a + 1, len(colours)):
            assert not np.array_equal(data.noise[:, a], data.noise[:, b]), "two channels carry one stream"


# --------------------------------------------------------------------- the gate: a correct filter

@pytest.mark.parametrize("which", ["real", "quantised"])
def test_gate_statistics_coloured__the_whitened_filter_is_inside_its_figure__known_threshold(data, which):
    coeffs = correct_set(data, which)
    if which == "quantised":
        assert matched.scores_are_exact(data.profile, coeffs)
        assert int(np.abs(coeffs).max()) == C.COEFF_MAX
        assert data.d_of(coeffs) == pytest.approx(data.d_w, rel=1e-9)
    r = data.evaluate(which, coeffs)["known"]
    c = as_whitened(data, r)
    show("%s whitened %s, known threshold" % (data.profile, which), c, "; the frozen model's %.5f" % c["rival"])
    assert r["n"] == SETUPS[data.profile]["injections"]
    assert c["inside"], c
    assert c["gap"] > c["catch_margin"]


@pytest.mark.parametrize("which", ["real", "quantised"])
def test_gate_statistics_coloured__the_whitened_filter_is_inside_its_figure__measured_threshold(data, which):
    coeffs = correct_set(data, which)
    have = data.evaluate(which, coeffs)
    t = have["threshold"]
    c = as_whitened_measured(data, have)
    show("%s whitened %s, measured threshold (m = %d, pfa_effective %.7f)" % (data.profile, which, t["m"], t["pfa_effective"]), c)
    assert t["m"] == SETUPS[data.profile]["injections"]
    assert t["k"] == t["above"] == t["m"] // 100
    assert c["inside"], c
    # The measured threshold is near the known one: within 5 of its standard errors, which in the
    # score's standard units is sqrt(pfa (1 - pfa) / m) / density(Q^-1(pfa)).
    z01 = theory.q_inv(PFA)
    density = math.exp(-0.5 * z01 * z01) / math.sqrt(2 * math.pi)
    sd = have["known_threshold"] / z01
    assert abs(t["threshold"] - have["known_threshold"]) / sd <= 5 * math.sqrt(PFA * (1 - PFA) / t["m"]) / density
    assert c["se_total"] > 2 * c["se_binomial"]


def test_gate_statistics_coloured__the_frozen_model_is_inside_its_own_coloured_figure(data):
    """The formula holds for any filter, not only the optimum: the pulse itself as the filter, in the colour."""
    have = data.evaluate("frozen", data.rows)
    c = tolerance.check_efficiency(have["known"]["at_index"], have["known"]["n"], PFA, data.d_m)
    show("%s frozen, its own coloured figure, known threshold" % data.profile, c)
    assert c["inside"], c
    t = have["threshold"]
    cm = tolerance.check_efficiency(have["measured"]["at_index"], have["measured"]["n"], t["pfa_effective"], data.d_m, t["m"])
    show("%s frozen, its own coloured figure, measured threshold (m = %d)" % (data.profile, t["m"]), cm)
    assert cm["inside"], cm


def test_gate_statistics_coloured__noise_alone_crosses_the_known_threshold_at_the_stated_rate(data):
    """A threshold that gave the wrong false-alarm rate would move every efficiency in this file.

    The frozen model's signal-free scores, 128 frames apart, correlate by -9.4e-4 in this colour; the
    whitened set's by -4.2e-9. Both are far below what would move a count of 100,000 (docs/model/stw.md).
    """
    for key, coeffs in (("quantised", correct_set(data, "quantised")), ("frozen", data.rows)):
        have = data.evaluate(key, coeffs)
        free = have["free"]
        crossings = int((free > have["known_threshold"]).sum())
        c = tolerance.check_count(crossings, len(free), PFA)
        print("\n%s %s, noise alone: %d of %d cross, rate %.5f, %+.1f se from %.2f"
              % (data.profile, key, crossings, len(free), c["measured"], c["z_score"], PFA))
        assert len(free) == SETUPS[data.profile]["injections"]
        assert c["inside"], c


def short_form(data16, coeffs):
    """E2K's short form's sizes on this stream: the first 4,000 injections, a threshold from the first 12,000 gaps."""
    scores = matched.matched_scores(data16.stream, "s16x1", coeffs)
    free = recovery.signal_free_scores(scores, TAPS, data16.truth, TAPS)[:12_000]
    t = recovery.threshold_from_scores(free, PFA)
    r = data16.count(scores, t["threshold"], truth=data16.truth[:4_000])
    return coloured.check_whitened(r["at_index"], r["n"], t["pfa_effective"], data16.d_w, data16.d_m, t["m"]), t


def test_gate_statistics_coloured__at_e2ks_short_form_sizes_the_whitened_filter_is_inside(data16):
    """n 4,000 and m 12,000, the sizes of E2K's seam test: the check checks (14.8 se between the two
    figures), and the whitened filter is inside."""
    c, t = short_form(data16, quantise.quantise(data16.whitened))
    show("s16x1 whitened 18-bit, E2K's short form's sizes (m = %d, pfa_effective %.7f)" % (t["m"], t["pfa_effective"]), c)
    assert (c["n"], t["m"]) == (4_000, 12_000)
    assert t["pfa_effective"] == pytest.approx(121 / 12_001, rel=1e-12)
    assert c["gap"] / c["se_total"] == pytest.approx(14.79, abs=0.01)
    assert c["inside"], c


# --------------------------------------------------------------------- the controls: wrong filters

def tap_17_flipped(data16):
    wrong = data16.whitened.copy()
    wrong[0, 17] = -wrong[0, 17]
    return wrong


def test_control_statistics_coloured__one_tap_with_its_sign_flipped_falls_outside(data16):
    """THE STATED MARGIN. Tap 17 of the whitened set is -671,613 / 160,000; the wrong set has +671,613 / 160,000.

    Its predicted efficiency is 0.35796, 0.01688 below the figure: 11.0 standard errors at 100,000
    injections with a known threshold, and 7.0 beyond the tolerance's edge. The chance of this fault
    landing inside is Q(7.0), about 1e-12. It is more than the catch margin, 0.01225.
    """
    assert coloured.whitened_coefficients(list(PULSE), LAW, exact=True)[17] * 160_000 == -671_613
    wrong = tap_17_flipped(data16)
    d_wrong = data16.d_of(wrong)
    predicted = theory.pd_matched(PFA, d_wrong)
    r = data16.evaluate("tap 17 flipped", wrong)["known"]
    c = as_whitened(data16, r)
    show("CONTROL s16x1 tap 17 flipped", c, "; its own prediction %.5f" % predicted)
    assert predicted == pytest.approx(0.35796, abs=5e-6)
    assert c["expected"] - predicted == pytest.approx(0.01688, abs=5e-6)
    assert c["expected"] - predicted > tolerance.catch_margin(PFA, data16.d_w, r["n"])
    assert not c["inside"], "a filter wrong by the stated margin passed the check"
    assert c["deviation"] < -c["tolerance"], "and it must fall BELOW"
    own = tolerance.check_efficiency(r["at_index"], r["n"], PFA, d_wrong)
    assert own["inside"], "it fell outside, but not where its own prediction puts it: %r" % (own,)


def test_control_statistics_coloured__a_tolerance_for_the_wrong_trial_count_would_pass_that_fault(data16):
    """The trap, on the detector itself: the tap-17 fault, judged with a tolerance worked for 5,000
    injections when 100,000 were run, is INSIDE. The right count puts it outside.

    The trap shows the same thing at either size: a tolerance worked for fewer injections than were made
    passes a real fault. The design of 07:56 named 10,000 injections (0.01936). The fault's own spread at
    100,000 is 0.00152, so its measured shortfall passes 0.01936 on about one seed in twenty, and the
    control's verdict would hang on the seed. At 5,000 the tolerance is 0.02738, 6.9 of the fault's
    standard errors above its predicted shortfall. Ruled as changed by the lead, 2026-12-07 08:35.
    """
    c = as_whitened(data16, data16.evaluate("tap 17 flipped", tap_17_flipped(data16))["known"])
    assert tolerance.tolerance(PFA, data16.d_w, 10_000)["tolerance"] == pytest.approx(0.01936, abs=5e-6)
    too_wide = tolerance.tolerance(PFA, data16.d_w, 5_000)["tolerance"]
    assert too_wide == pytest.approx(0.02738, abs=5e-6)
    print("\ntap 17 flipped: deviation %+.5f; the tolerance for 100,000 is %.5f, for 5,000 %.5f"
          % (c["deviation"], c["tolerance"], too_wide))
    assert abs(c["deviation"]) <= too_wide, "the too-wide tolerance did not pass the fault: the control shows nothing"
    assert not c["inside"]


def test_control_statistics_coloured__the_frozen_model_judged_as_the_whitened_filter_falls_outside(data):
    """The colour costs the frozen model 0.221329 at s16x1: 144.58 se at 100,000 injections. At s24x3,
    0.26481: 84.26 se at 25,000. And at s16x1 the frozen model is also outside D8's white figure, 0.500206:
    the stream is coloured, not white. Each lies so far beyond the tolerance's edge that no chance of
    landing inside is worth a number.
    """
    have = data.evaluate("frozen", data.rows)
    c = as_whitened(data, have["known"])
    show("CONTROL %s frozen model as the whitened filter" % data.profile, c,
         "; the gap %.5f is %.2f se" % (c["gap"], c["gap"] / c["se_total"]))
    assert not c["inside"]
    assert c["deviation"] < -c["tolerance"]
    assert c["gap"] / c["se_total"] == pytest.approx({"s16x1": 144.58, "s24x3": 84.25}[data.profile], abs=0.05)
    cm = as_whitened_measured(data, have)
    show("CONTROL %s frozen model as the whitened filter, measured threshold" % data.profile, cm)
    assert not cm["inside"]
    if data.profile == "s16x1":
        d_white = theory.deflection(data.rows, data.rows, 1477)
        white = tolerance.check_efficiency(have["known"]["at_index"], have["known"]["n"], PFA, d_white)
        show("CONTROL s16x1 frozen model against D8's white figure", white)
        assert white["expected"] == pytest.approx(0.500206, abs=5e-7)
        assert not white["inside"] and white["deviation"] < -white["tolerance"]


def test_control_statistics_coloured__at_e2ks_short_form_sizes_the_frozen_model_falls_outside(data16):
    """n 4,000 and m 12,000: the frozen model judged as the whitened filter is 14.8 se below, against a
    tolerance of 4 se. The chance of landing inside is Q(10.8), about 2e-27."""
    c, t = short_form(data16, data16.rows)
    show("CONTROL s16x1 frozen model, E2K's short form's sizes (m = %d)" % t["m"], c)
    assert not c["inside"]
    assert c["deviation"] < -c["tolerance"]


WRONG_COLOURS = {
    # name: (the colour the filter is whitened for, its predicted efficiency in the named colour, se at 100,000)
    "one pole 12/13": (coloured.Colour((F(12, 13),), F(7385, 13)), 0.25264, 79.8),
    "the conjugate, a1 to -a1": (coloured.Colour((-A1, A2), SW), 0.14710, 148.8),
    "r 0.95 at period 18": (coloured.Colour((2 * 0.95 * math.cos(2 * math.pi / 18), A2), SW), 0.28004, 61.9),
}


@pytest.mark.parametrize("name", sorted(WRONG_COLOURS))
def test_control_statistics_coloured__a_filter_whitened_for_the_wrong_colour_falls_outside(data16, name):
    """Whitened for another law, the filter is judged as the named one. The least of the three effects,
    period 18 at the named radius, is 0.09479 below: 61.9 se, and 57.9 beyond the tolerance's edge."""
    colour, stated, stated_se = WRONG_COLOURS[name]
    wrong = coloured.whitened_coefficients(data16.rows, colour)
    d_wrong = data16.d_of(wrong)
    predicted = theory.pd_matched(PFA, d_wrong)
    r = data16.evaluate("whitened for " + name, wrong)["known"]
    c = as_whitened(data16, r)
    show("CONTROL s16x1 whitened for %s" % name, c, "; its own prediction %.5f" % predicted)
    assert predicted == pytest.approx(stated, abs=5e-6)
    assert (c["expected"] - predicted) / c["se_total"] == pytest.approx(stated_se, abs=0.05)
    assert not c["inside"]
    assert c["deviation"] < -c["tolerance"]
    own = tolerance.check_efficiency(r["at_index"], r["n"], PFA, d_wrong)
    assert own["inside"], own


NEAR = coloured.Colour((F(315, 169), F(-12, 13)), F(1))


def test_control_statistics_coloured__a_near_colour_is_inside_and_check_whitened_refuses_to_call_it(data16):
    """A STATED LIMIT, shown. The filter whitened for (315/169, -12/13), r 0.961 at period 25.2, predicts
    0.374557: 0.00028 below the named figure, 0.18 se at 100,000. It is INSIDE, and it would be at any
    size the gate uses. Named as the rival, check_whitened refuses: its catch margin, 0.01225, is
    larger than the gap."""
    near = coloured.whitened_coefficients(data16.rows, NEAR)
    d_near = data16.d_of(near)
    assert theory.pd_matched(PFA, d_near) == pytest.approx(0.374557, abs=5e-7)
    r = data16.evaluate("whitened for the near colour", near)["known"]
    c = tolerance.check_efficiency(r["at_index"], r["n"], PFA, data16.d_w)
    show("CONTROL s16x1 whitened for (315/169, -12/13), judged as the named filter", c)
    assert c["inside"], "the near colour was told apart: the stated limit is wrong"
    with pytest.raises(StatRefusal) as e:
        coloured.check_whitened(r["at_index"], r["n"], PFA, data16.d_w, d_near)
    assert e.value.name == "TOLERANCE_UNDEFINED" and "catch margin" in str(e.value)


def test_control_statistics_coloured__one_channel_whitened_for_another_channels_colour_falls_outside(data24):
    """A FAULT IN ONE CHANNEL ONLY. Channel 2 (one pole 4/5) whitened as if it had channel 0's colour (the
    named law): predicted 0.3831, 0.0616 below the figure 0.4447, 19.6 se at 25,000 and 15.6 beyond the
    tolerance's edge. The chance of landing inside is Q(15.6), below 1e-50."""
    wrong = coloured.whitened_coefficients(data24.rows, [COLOURS24[0], COLOURS24[1], COLOURS24[0]])
    assert np.array_equal(wrong[:2], data24.whitened[:2])
    d_wrong = data24.d_of(wrong)
    predicted = theory.pd_matched(PFA, d_wrong)
    r = data24.evaluate("channel 2 for channel 0's colour", wrong)["known"]
    c = as_whitened(data24, r)
    show("CONTROL s24x3 channel 2 whitened for channel 0's colour", c, "; its own prediction %.5f" % predicted)
    assert predicted == pytest.approx(0.38314, abs=5e-6)
    assert (c["expected"] - predicted) / c["se_total"] == pytest.approx(19.6, abs=0.05)
    assert not c["inside"]
    assert c["deviation"] < -c["tolerance"]
    assert tolerance.check_efficiency(r["at_index"], r["n"], PFA, d_wrong)["inside"]


def test_control_statistics_coloured__a_figure_that_ignores_the_window_is_refuted(data16):
    """THE WINDOW. e0 rolled by 8 samples has non-zero samples within two of each end (its first two are
    0 and -33, its last two 133 and 58), so the chapter's stream optimum reaches outside the 64 taps. The window's own optimum, injected into the same noise, is predicted at
    0.37365 by the window's figure and 0.38638 by the stream's (computed here from the innovations, a
    route the module does not use). It is INSIDE the first and OUTSIDE the second, 8.3 se above it.
    The chance of landing inside the stream's figure is Q(4.3), about 1e-5.
    """
    rolled = np.roll(np.asarray(PULSE, dtype=np.int64), 8)
    assert rolled[:2].tolist() == [0, -33] and rolled[-2:].tolist() == [133, 58]
    stream = synth.inject(data16.noise, "s16x1", rolled.reshape(1, -1), data16.truth)
    h = coloured.whitened_coefficients(rolled.tolist(), LAW)
    d_win = coloured.deflection(h, rolled.tolist(), LAW)
    d_str = stream_d(rolled.tolist(), A1, A2, SW)
    assert theory.pd_matched(PFA, d_win) == pytest.approx(0.37365, abs=5e-6)
    assert theory.pd_matched(PFA, d_str) == pytest.approx(0.38638, abs=5e-6)
    r = data16.count(matched.matched_scores(stream, "s16x1", h), coloured.threshold_known(PFA, h, LAW))
    window = tolerance.check_efficiency(r["at_index"], r["n"], PFA, d_win)
    whole = tolerance.check_efficiency(r["at_index"], r["n"], PFA, d_str)
    show("CONTROL s16x1 e0 rolled by 8, the window's figure", window)
    show("CONTROL s16x1 e0 rolled by 8, the stream's figure", whole)
    assert window["inside"], window
    assert not whole["inside"] and whole["deviation"] < -whole["tolerance"]
    # and on e0 itself the two figures differ by 1.36e-5, nothing a count can see
    e0 = list(PULSE)
    gap = theory.pd_matched(PFA, stream_d(e0, A1, A2, SW)) - theory.pd_matched(PFA, data16.d_w)
    assert gap == pytest.approx(1.36e-5, abs=5e-8)


@pytest.mark.parametrize("m, refuses, checks", [(None, 306, 307), (12_000, 389, 390), (10_000, 411, 412)])
def test_control_statistics_coloured__check_whitened_refuses_where_a_pass_cannot_tell_claim_from_rival(m, refuses, checks):
    """The rule ruled at 07:35: refused TOLERANCE_UNDEFINED when the catch margin exceeds the gap between
    the claim and its rival. With m given, at pfa_effective (k + 1)/(m + 1), as threshold_from_scores
    hands it: 121/12,001 at m = 12,000, 101/10,001 at m = 10,000."""
    fig = coloured.figure(PFA, list(PULSE), LAW)
    pfa = PFA if m is None else (int(F(PFA) * m) + 1) / (m + 1)
    with pytest.raises(StatRefusal) as e:
        coloured.check_whitened(refuses // 3, refuses, pfa, fig["d_whitened"], fig["d_matched"], m)
    assert e.value.name == "TOLERANCE_UNDEFINED" and "catch margin" in str(e.value)
    c = coloured.check_whitened(checks // 3, checks, pfa, fig["d_whitened"], fig["d_matched"], m)
    assert c["catch_margin"] <= c["gap"]
    print("\nm %s: refused at n %d, checks from n %d (catch margin %.5f, gap %.5f)" % (m, refuses, checks, c["catch_margin"], c["gap"]))


# --------------------------------------------------------------------- the cost of quantisation

def test_stw_quantising_to_18_bits_costs_nothing_that_can_be_measured(data16):
    """Same stream, same injections, the real whitened set against its 18-bit set, each at its own threshold.

    The 18-bit set's d is lower by 1.26e-11 relative, so the two should disagree on almost none of
    100,000 injections. More than 5 would be an error (STAT's rule).
    """
    real = data16.evaluate("real", data16.whitened)["known"]
    q18 = quantise.quantise(data16.whitened)
    assert 0 < 1 - data16.d_of(q18) / data16.d_w < 2e-11
    cost = recovery.paired_cost(real["hits_at_index"], data16.evaluate("quantised", q18)["known"]["hits_at_index"])
    print("\n18-bit cost: a_only %d, b_only %d, cost %+.2e, se %.2e" % (cost["a_only"], cost["b_only"], cost["cost"], cost["se"]))
    assert cost["n"] == 100_000
    assert cost["a_only"] + cost["b_only"] <= 5


def test_stw_a_coarse_quantiser_has_a_cost_and_the_paired_count_finds_it(data16):
    """Three-bit coefficients of the whitened set: predicted efficiency 0.34447, a cost of 0.03037.

    Paired on the same injections, the cost is found within 4 of its paired standard errors, and
    stands far clear of zero. Judged as the whitened filter, the 3-bit set is outside.
    """
    real = data16.evaluate("real", data16.whitened)["known"]
    q3 = quantise.quantise(data16.whitened, bits=3)
    assert int(np.abs(q3).max()) == 3
    predicted_cost = theory.pd_matched(PFA, data16.d_w) - theory.pd_matched(PFA, data16.d_of(q3))
    assert predicted_cost == pytest.approx(0.03037, abs=5e-6)
    coarse = data16.evaluate("three bits", q3)["known"]
    cost = recovery.paired_cost(real["hits_at_index"], coarse["hits_at_index"])
    print("\n3-bit cost: a_only %d, b_only %d, cost %.5f, paired se %.5f, predicted %.5f"
          % (cost["a_only"], cost["b_only"], cost["cost"], cost["se"], predicted_cost))
    assert abs(cost["cost"] - predicted_cost) <= 4 * cost["se"]
    assert cost["cost"] > 10 * cost["se"], "the cost is there and the paired count did not see it"
    assert not as_whitened(data16, coarse)["inside"]
