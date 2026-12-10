"""Stage E1 in white noise for the learner that whitens (E1W), in software: E1F's experiment whole, under new seeds,
with the learner of round 10 at its order 2, and again at order 0; the authority the card's records of round 10 are
held to. Parcel EW, round 10 (docs/model/ew.md).

E1F (round 8; tests/test_e1f_learn.py, docs/model/e1f.md) found v1.0's learner, as the fabric holds it, inside E0's
efficiency in white noise. The learner that whitens (parcel LRN-W, round 10) estimates a law of order 2 from its own
label-0 windows and whitens D through the window's banded inverse. In white noise the law is near zero, so the set is
near v1.0's: E1W asks that it still reaches the matched filter (the plan's W2).

THE EXPERIMENT, fixed before any run (the round's ledger, 2026-12-10: EW's design of 05:59, ruled by the lead at
06:04 with R1 to R10 as recommended; the injection sets hashed at 06:06 before any run):

  the layout  E1F's, unchanged (R2): its plan (`test_e1f_learn.make_plan`), its script (one update at E, its commit
              8,192 later, the probe to H), its held-out sizes and its card cut. Its injection sets are E1F's byte
              for byte, since a set is its plan's and not its seed's; vectors/ew/injection_sets.json holds them again
  the learner LRN-W's, with ("order", 2) before the update's naming; and the same learner at order 0, v1.0's, on the
              same frames: a second pass, paired with the named set
  the named   the order-2 learner's set at u = E, committed at c, epoch 1 (E1F's named model, at order 2)
  full run    16,384 windows a label, m1 = 200,000, n = 100,000, seed 2026121000: 27,713,536 frames
  short form  1,024 windows a label, m1 = 8,000, n = 4,000, seed 2026121001: 1,171,456 frames

THE PREDICTION, committed before the full run (docs/model/ew.md): E1F's first order, unchanged, since the law's noise
costs order 2 almost nothing against order 0 here. By 100 draws (the design, EW1 to EW5): the law's coefficients
within +- 0.0037 of 0 in the short form and +- 0.0009 in the full; order 2 costs 1.2e-5 against order 0 in the short
form and -7e-8 in the full, on average; a correct learner fails "reaches" 4.9e-4 and 8.7e-5 of the time.

WHAT IS BUILT SO FAR: the plan, the injection sets (rule 1) and the prediction. The run, its part and its judge need
LRN-W's learner, and follow it.

WHAT THIS DOES NOT SHOW: E1W cannot see a fault that matters only where the law is not zero (the window inverse's
corners, the lags' counts): only E2W can. Nothing about the fabric's clocks or the card; nothing at another count,
amplitude, noise level or profile. It is evidence about sensitivity, by D8's authority, in software. Its limits are
docs/model/ew.md's.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _path in (ROOT, HERE):              # run as a script: the tree, and E1's, E1F's and E2K's scripts beside it
    if _path not in sys.path:
        sys.path.insert(0, _path)

from model import records, source  # noqa: E402
from stats import theory, tolerance  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402
import test_e1f_learn as E1F  # noqa: E402
import test_e2f_drift as E2F  # noqa: E402
import test_e2k_drift as K  # noqa: E402

PROFILE, SIGMA, PFA, TAPS = E1F.PROFILE, E1F.SIGMA, E1F.PFA, E1F.TAPS
ORDER = 2                               # the named learner's order, LRN-W's order_max (ruled 06:04)
FULL_SEED, SHORT_SEED = 2026121000, 2026121001
FORMS = E1F.FORMS
VECTORS = os.path.join(ROOT, "vectors", "ew")
PREDICTED = E1F.PREDICTED               # (cosine, D8 at Pfa 0.01, short of E0's): E1F's first order (EW1)
# The instrument on the law (V1): each coefficient within 5 predicted standard deviations of 0, the design's draws
# (EW3): sd 0.00367 and 0.00398 short, 0.00090 and 0.00098 full
LAW_BOUND = {"short": (0.0184, 0.0199), "full": (0.0045, 0.0049)}


# ------------------------------------------------------------ the experiment's parts

def plan(form):
    """E1F's plan of the form, under E1W's seed. `form` is "short" or "full"."""
    if form == "short":
        return E1F.make_plan("short", E1F.SHORT_TRAIN, E1F.SHORT_M_CAL, E1F.SHORT_N, SHORT_SEED)
    if form == "full":
        return E1F.make_plan("full", E1F.FULL_TRAIN, E1F.FULL_M_CAL, E1F.FULL_N, FULL_SEED,
                             learner_reads=E1F.FULL_LEARNER_READS)
    raise ValueError("there is no form %r: a form is \"short\" or \"full\"" % (form,))


def schedule_for(p):
    """The part's injection set: E1F's (`test_e1f_learn.schedule_for`)."""
    return E1F.schedule_for(p)


_committed = {}


def committed_sets():
    """vectors/ew/injection_sets.json's E1W sets, by form."""
    if not _committed:
        with open(os.path.join(VECTORS, "injection_sets.json"), encoding="utf-8") as fh:
            _committed.update(json.load(fh)["sets"]["e1w"])
    return _committed


def check_injection_set(p, schedule, committed=None):
    """E1F's check, against this experiment's committed sets."""
    return E1F.check_injection_set(p, schedule, committed_sets() if committed is None else committed)


def colour_law_in_white():
    """Control C6's figure: the whitened filter for E2K's colour (`test_e2k_drift.facts`), a set made with the colour's
    law and not white noise's, in white noise. Returns (d, P_D at Pfa 0.01)."""
    f = E1.facts()
    d = theory.deflection(K.facts()["whitened_coeffs"], f["injected"], f["sigma"])
    return d, theory.pd_matched(PFA, d)


# ------------------------------------------------------------ the tests

def test_ew_e1w_the_setup_is_e1fs_under_new_seeds():
    for form in FORMS:
        p, q = plan(form), E1F.plan(form)
        assert {k: v for k, v in p.items() if k != "seed"} == {k: v for k, v in q.items() if k != "seed"}, form
        assert p["seed"] != q["seed"] and schedule_for(p) == E1F.schedule_for(q)
    assert (plan("full")["seed"], plan("short")["seed"]) == (2026121000, 2026121001)
    assert (plan("short")["A"], plan("short")["length"], plan("full")["A"], plan("full")["length"]) == \
        (147456, 1171456, 2113536, 27713536)
    # no two streams of the tree share a word: E2F's check, with this file's seeds among them
    seeds = sorted(set(E2F.tree_seeds()) | {SHORT_SEED, FULL_SEED})
    inverse = pow(source.GAMMA, -1, 1 << 64)
    apart = min(min((x - y) * inverse % (1 << 64), (y - x) * inverse % (1 << 64)) for x in seeds for y in seeds if x != y)
    mine = min(min((x - y) * inverse % (1 << 64), (y - x) * inverse % (1 << 64))
               for x in (FULL_SEED, SHORT_SEED) for y in seeds if x != y)
    print("E1W seeds: %d seeds in the tree, the closest two 2^%.2f words apart; E1W's two at least 2^%.2f"
          % (len(seeds), math.log2(apart), math.log2(mine)))
    assert apart > 1 << 40 and mine > 1 << 40 and plan("full")["length"] < 1 << 25


def test_gate_comparison_rules__ew_e1w_rule_1_every_injection_set_is_the_committed_one_by_two_implementations():
    sets = committed_sets()
    assert sorted(sets) == ["full", "short"]
    for form in FORMS:
        p = plan(form)
        schedule = schedule_for(p)
        want = sets[form]
        assert (want["trained_on"], want["training_end"], want["commit"], want["A"], want["B"], want["length"],
                want["calibration_scores"], want["test_trials"]) == \
            (p["trained_on"], p["training_end"], p["commit"], p["A"], p["B"], p["length"], p["m_cal"], p["n"])
        assert E1.independent_digest(schedule) == (want["sha256"], want["records"]) == records.digest("truth", schedule)
        assert schedule[-1]["index"] == want["last_index"] and want["records"] == p["trained_on"] + p["n"]
        assert check_injection_set(p, schedule) == want["sha256"]
        # E1F's sets, byte for byte (R2): its file's own digest of each form
        assert want == E1F.committed_sets()[form]


def test_ew_e1w_the_prediction_is_the_ledgers():
    for form in FORMS:
        cos, pd, short = E1F.prediction(plan(form)["trained_on"])
        assert (round(cos, 5), round(pd, 4), round(short, 4)) == PREDICTED[form]
    # E1's tolerances at E0's figure, each form at its pfa_effective (EW7)
    d = E1.facts()["d"]
    assert 0.0627 < tolerance.tolerance(121 / 12001, d, 4000, 12000)["tolerance"] < 0.0629
    assert 0.01257 < tolerance.tolerance(3001 / 300001, d, 100000, 300000)["tolerance"] < 0.01259
    # control C6's figure (EW28): the colour's whitened filter in white noise, far outside E1's tolerance
    dc, pdc = colour_law_in_white()
    print("E1W: E0's figure %.6f; the colour's whitened filter in white noise d %.6f, P_D %.6f"
          % (theory.pd_matched(PFA, d), dc, pdc))
    assert 1.6618 < dc < 1.6620 and 0.2531 < pdc < 0.2533
    for n, m in ((4000, 12000), (100000, 300000)):  # E1's check refuses it at both forms' sizes, all but surely
        pe = (int(PFA * m) + 1) / (m + 1)
        assert tolerance.rejection_probability(theory.pd_matched(pe, dc), pe, d, n, m) > 0.999999
