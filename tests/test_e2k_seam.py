"""The seam of the coloured statistics and the model's coloured stream (round 9, parcel E2K; gate statistics-coloured).

`stats/coloured.py` (parcel STW) says, from a textbook's formula, what a set finds in the ruled colour. `model/colour.py`
(this parcel) makes the colour, in integers, as the card replays it. Neither imports the other. Here they meet:

    the model's stream, white for CHANGE frames and then the ruled law from the ruled start; m signal-free windows,
    one every 64 frames, then n injections of e0 at amplitude 1, one every 128 frames (the model's injector);
    the whitened set the model runs (quantised by the model, `test_e2k_drift.facts`), scored by the statistics'
    exact filter at every read, and by the model's core on the reads either side of the change from noise to
    injections; its threshold measured from the m signal-free scores (`stats.recovery.threshold_from_scores`);
    its count of the n judged by `stats.coloured.check_whitened` at the set's own `deflection` in the colour,
    the frozen model's the rival.

THE GATE: that count is INSIDE; the frozen model's count on the same stream is INSIDE its own coloured figure; and the
colour the statistics name is the model's law, with each figure the statistics give equal to the one E2K works from
the law by its own code (`test_e2k_drift.predicted_frozen_and_whitened`, a covariance matrix in numpy).
THE CONTROLS: the model's white stream at the same sigma, the colour left out, is OUTSIDE the coloured figure, below
it (the whitened set's P_D there is 0.2532 against 0.3748, about 7 standard errors at these sizes); and the frozen
set's count on the coloured stream is OUTSIDE the whitened figure.

SIZES: m 12,000 and n 2,000. The catch margin, 8 standard errors, is 0.135 against a gap to the rival of 0.222 at the
threshold's pfa_effective (as `check_whitened` works it), so `check_whitened` checks and does not refuse. The score's correlation at 64 lags is 2.6e-6 (STW's figure), so the
signal-free windows sit side by side.

WHAT IT CANNOT SEE: a colour near the named one (STW's sweep: periods 22 to 28 and radii 0.93 to 0.98 pass);
anything of the learner; anything of the card.
"""
import math
import os
import sys
from fractions import Fraction

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (ROOT, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from spec import constants as C  # noqa: E402
from model import colour, inject, source  # noqa: E402
from model.detector import Core  # noqa: E402
from stats import coloured as SC  # noqa: E402
from stats import matched as stat_matched  # noqa: E402
from stats import recovery, tolerance  # noqa: E402

import test_e2k_drift as D  # noqa: E402

TAPS = D.TAPS
CHANGE = 64                 # white frames before the colour; the ruled start makes the stream stationary from here
FREE_SPACING = 64           # a signal-free read a window
AT_SPACING = 128            # an injection, then a window of noise before the next
SEAM_M, SEAM_N = 12000, 2000
CORE_READS = 32             # reads the model's core is held to, each side of the change from noise to injections
SEEDS = {"gate": 2026120720, "white": 2026120721}
COLOUR = SC.Colour(ar=(Fraction(D.LAW[0], D.LAW[2]), Fraction(D.LAW[1], D.LAW[2])),
                   sigma_w=Fraction(D.LAW[3], D.LAW[4]))


def layout(m, n):
    """(signal-free reads, injections' truth indexes, frames). A read is a window's last frame."""
    free = [CHANGE + FREE_SPACING * j + TAPS - 1 for j in range(m)]
    first = CHANGE + FREE_SPACING * m + TAPS
    at = [first + AT_SPACING * i for i in range(n)]
    return free, at, at[-1] + AT_SPACING


def stream(seed, m, n, coloured=True):
    """Channel 0 of the model's stream with the injections, as int64, and the reads: (x, free, at_reads)."""
    free, at, frames = layout(m, n)
    if coloured:
        frames_in = iter(colour.Drift(D.PROFILE, seed, D.WHITE[0], D.WHITE[1], D.LAW, D.START, CHANGE, frames))
    else:
        frames_in = source.Noise(D.PROFILE, seed, D.WHITE[0], D.WHITE[1], frames).from_frame(0)
    schedule = [{"index": i, "pulse_id": C.PULSE_IDS["e0"], "amplitude_num": D.AMPLITUDE[0],
                 "amplitude_den": D.AMPLITUDE[1]} for i in at]
    out, _truth = inject.inject(D.PROFILE, frames_in, schedule, frames)
    x = np.fromiter((f[0] for f in out), dtype=np.int64, count=frames)
    return x, free, [i + TAPS - 1 for i in at]


def counted(x, free, at_reads, coeffs):
    """(found, threshold record, scores): the statistics' exact filter at every frame, the threshold from the
    signal-free reads, an injection found when its read is strictly above it."""
    assert stat_matched.scores_are_exact(D.PROFILE, coeffs)
    scores = stat_matched.matched_scores(x.reshape(-1, 1), D.PROFILE, coeffs)
    t = recovery.threshold_from_scores(scores[free], D.PFA)
    return int((scores[at_reads] > t["threshold"]).sum()), t, scores


def core_agrees(x, blob, scores, reads):
    """Is the model's core, holding `blob`, the statistics' exact filter at each of `reads`? It starts at the first
    read's window, so every window it reads is whole."""
    a = reads[0] - (TAPS - 1)
    core = Core(blob)
    got = [core.step((int(v),))["score"] for v in x[a:reads[-1] + 1].tolist()]
    return [got[r - a] for r in reads] == [int(scores[r]) for r in reads]


_seam = {}


def seam():
    """The gate's stream, counted under the whitened and the frozen sets: once a session."""
    if not _seam:
        f = D.facts()
        x, free, at_reads = stream(SEEDS["gate"], SEAM_M, SEAM_N)
        for name in ("whitened", "frozen"):
            found, t, scores = counted(x, free, at_reads, f[name + "_coeffs"])
            near = free[-CORE_READS:] + at_reads[:CORE_READS]
            _seam[name] = {"found": found, "t": t, "core": core_agrees(x, f[name + "_blob"], scores, near)}
        _seam["x"] = x
    return _seam


def figures():
    """(d of the whitened set, d of the frozen set): the sets the model runs, each by the statistics' `deflection`."""
    f = D.facts()
    return (SC.deflection(f["whitened_coeffs"], list(f["injected"]), COLOUR),
            SC.deflection(f["frozen_coeffs"], list(f["injected"]), COLOUR))


def e2k_d(coeffs):
    """This parcel's d of a set in the colour: (h . s) / sqrt(h' C h), C the law's window covariance in floats."""
    cm = D.covariance(D.LAW, TAPS)
    s = np.array(D.facts()["injected"], dtype=float)
    h = np.array(coeffs, dtype=float)
    return float(h @ s) / math.sqrt(float(h @ cm @ h))


def test_gate_statistics_coloured__e2k_the_named_colour_is_the_models_law_and_its_figures_e2ks():
    assert SC.NAMED.colour == COLOUR
    assert (SC.NAMED.white_sigma, SC.NAMED.amplitude, SC.NAMED.pulse, SC.NAMED.taps, SC.NAMED.pfa,
            SC.NAMED.profile) == (Fraction(D.WHITE[0], D.WHITE[1]), Fraction(D.AMPLITUDE[0], D.AMPLITUDE[1]), "e0",
                                  TAPS, D.PFA, D.PROFILE)
    f = D.facts()
    injected = list(f["injected"])
    # the ideal whitened filter: d^2 = s' C^-1 s, worked exactly by each code, one from the window's precision by
    # Yule-Walker (E2K), one from the closed-form precision (STW)
    assert D.whitened_d_squared(D.LAW, injected) == SC.whitened_d2(injected, COLOUR)
    # the ideal matched filter, the pulse itself, and each set the model runs: one d by two codes
    (e_f, _), (e_w, _) = D.predicted_frozen_and_whitened()
    ideal = SC.deflection(injected, injected, COLOUR)
    d_w, d_f = figures()
    mine = {"whitened": e2k_d(f["whitened_coeffs"]), "frozen": e2k_d(f["frozen_coeffs"])}
    print("E2K seam, the figures: the whitened set d %.12f (the statistics) and %.12f (E2K); the ideal whitened "
          "filter %.12f; the frozen set %.12f and %.12f; the pulse itself %.12f and %.12f (E2K), the frozen set's 18 "
          "bits moving its d by %+.3g of it (the pulse is not the optimum in a colour)" % (
              d_w, mine["whitened"], e_w, d_f, mine["frozen"], ideal, e_f, (d_f - ideal) / ideal))
    assert abs(ideal - e_f) <= 1e-12 * e_f
    assert abs(d_w - mine["whitened"]) <= 1e-12 * d_w and abs(d_f - mine["frozen"]) <= 1e-12 * d_f
    assert max(d_w, d_f, ideal) <= e_w * (1 + 1e-15), "no set beats the window's optimum"


def test_gate_statistics_coloured__e2k_the_models_coloured_stream_finds_the_whitened_figure():
    s = seam()
    d_w, d_f = figures()
    w, fz = s["whitened"], s["frozen"]
    check = SC.check_whitened(w["found"], SEAM_N, w["t"]["pfa_effective"], d_w, d_f, SEAM_M)
    own = tolerance.check_efficiency(fz["found"], SEAM_N, fz["t"]["pfa_effective"], d_f, SEAM_M)
    print("E2K seam, seed %d, m %d, n %d: the whitened set found %d (%.5f) against %.5f, %+.2f se, %s; the rival "
          "%.5f, the gap %.5f, the catch margin %.5f; the frozen set found %d (%.5f) against its own %.5f, %+.2f se, "
          "%s; the core agrees: whitened %s, frozen %s" % (
              SEEDS["gate"], SEAM_M, SEAM_N, w["found"], check["measured"], check["expected"], check["z_score"],
              "INSIDE" if check["inside"] else "OUTSIDE", check["rival"], check["gap"], check["catch_margin"],
              fz["found"], own["measured"], own["expected"], own["z_score"], "INSIDE" if own["inside"] else "OUTSIDE",
              w["core"], fz["core"]))
    assert w["core"] and fz["core"]
    assert check["inside"] and own["inside"]


def test_control_statistics_coloured__e2k_the_white_stream_is_outside_the_coloured_figure():
    f = D.facts()
    d_w, d_f = figures()
    x, free, at_reads = stream(SEEDS["white"], SEAM_M, SEAM_N, coloured=False)
    found, t, _scores = counted(x, free, at_reads, f["whitened_coeffs"])
    check = SC.check_whitened(found, SEAM_N, t["pfa_effective"], d_w, d_f, SEAM_M)
    print("E2K seam control, the white stream, seed %d: the whitened set found %d (%.5f) against the coloured figure "
          "%.5f, %+.2f se, %s" % (SEEDS["white"], found, check["measured"], check["expected"], check["z_score"],
                                  "INSIDE" if check["inside"] else "OUTSIDE"))
    assert not check["inside"] and check["deviation"] < 0


def test_control_statistics_coloured__e2k_the_frozen_sets_count_is_outside_the_whitened_figure():
    s = seam()
    d_w, d_f = figures()
    fz = s["frozen"]
    check = SC.check_whitened(fz["found"], SEAM_N, fz["t"]["pfa_effective"], d_w, d_f, SEAM_M)
    print("E2K seam control, the frozen set's count claimed as the whitened set's: %d (%.5f) against %.5f, %+.2f se, "
          "%s" % (fz["found"], check["measured"], check["expected"], check["z_score"],
                  "INSIDE" if check["inside"] else "OUTSIDE"))
    assert not check["inside"] and check["deviation"] < 0
