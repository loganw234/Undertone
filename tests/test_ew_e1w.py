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
              same frames, paired with the named set: in the full run a second pass, in the short form v1.0's two
              calls on the update's own D
  the named   the order-2 learner's set at u = E, committed at c, epoch 1 (E1F's named model, at order 2)
  full run    16,384 windows a label, m1 = 200,000, n = 100,000, seed 2026121000: 27,713,536 frames
  short form  1,024 windows a label, m1 = 8,000, n = 4,000, seed 2026121001: 1,171,456 frames

THE PREDICTION, committed before the full run (docs/model/ew.md): E1F's first order, unchanged, since the law's noise
costs order 2 almost nothing against order 0 here. By 100 draws (the design, EW1 to EW5): the law's coefficients
within +- 0.0037 of 0 in the short form and +- 0.0009 in the full; order 2 costs 1.2e-5 against order 0 in the short
form and -7e-8 in the full, on average; a correct learner fails "reaches" 4.9e-4 and 8.7e-5 of the time.

WHAT IS BUILT SO FAR: the plan, the injection sets (rule 1), the prediction, and the run, its part, its instruments
and its plan's check (`measure`, `evaluate`, `instruments`, `holds`, `not_as_stated`; the judge is
tests/test_ew_judge.py). v1.0's set beside the named one is, in the full run, a second learning pass at order 0 on
the same frames, held equal to the same update's D through v1.0's two calls (`test_ew_e2w.order0_blob`); in the short
form it is the set from D (the lead's ruling, received by 06:38). The run takes ("order", p), which only LRN-W's
learner makes: the tests that run it follow that learner into this branch.

WHAT THIS DOES NOT SHOW: E1W cannot see a fault that matters only where the law is not zero (the window inverse's
corners, the lags' counts): only E2W can. Nothing about the fabric's clocks or the card; nothing at another count,
amplitude, noise level or profile. It is evidence about sensitivity, by D8's authority, in software. Its limits are
docs/model/ew.md's.
"""
import json
import math
import os
import sys
from fractions import Fraction

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _path in (ROOT, HERE):              # run as a script: the tree, and E1's, E1F's and E2K's scripts beside it
    if _path not in sys.path:
        sys.path.insert(0, _path)

from model import records, source, weights  # noqa: E402
from model import run as MRun  # noqa: E402
from stats import theory, tolerance  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402
import test_e1f_learn as E1F  # noqa: E402
import test_e2f_drift as E2F  # noqa: E402
import test_e2k_drift as K  # noqa: E402
import test_ew_e2w as W2  # noqa: E402  E2W's law reader and v1.0's set from an update's D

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


def ruled_law():
    """E2K's ruled colour's law (`test_e2k_drift.LAW`: a1 734/400, a2 -361/400) as a law of the definition's grid,
    (A_1, A_2) in 2^-LAW_FRAC_BITS, each rounded half to even as `model.whiten.law` rounds: control C6's law."""
    return tuple(round(Fraction(v, K.LAW[2]) * 2 ** W2.LAW_FRAC_BITS) for v in K.LAW[:2])


# ------------------------------------------------------------ the run: E1F's, the learner at ORDER

def ordered(p, order, ops=None, placed=None):
    """E1F's script at its canonical placements (or `ops` at `placed`), with ("order", `order`) first at next index 0,
    before the update E1F also places at 0: (ops, placed)."""
    if ops is None:
        ops, _wins, placed = E1F.the_script(p)
    return [{"op": "order", "arg": order}] + [dict(o) for o in ops], [0] + list(placed)


def measure(p, schedule=None, committed=None, ops=None, placed=None, update_frames=None, progress=None):
    """E1F's run (`test_e1f_learn.measure`) of E1W's plan, the learner at ORDER: the noise, the injector, the learner
    with its script over [0, H), then the core alone on H. Rule 1 is checked before a frame is drawn, against E1W's
    committed sets. The arguments but `p` are for the controls; the experiment passes none."""
    if ops is None:
        ops, placed = ordered(p, ORDER)
    return E1F.measure(p, schedule=schedule, committed=committed_sets() if committed is None else committed, ops=ops,
                       placed=placed, update_frames=update_frames, progress=progress)


def law_of(u):
    return W2.law_of(u)


ORDER0_HOW = W2.ORDER0_HOW     # the lead's ruling, received by 06:38: the full run's v1.0 set is a second pass


def second_pass(p, got):
    """The literal second learning pass at order 0: v1.0's learner itself on the same frames [0, H), the same
    truth and E1F's script with ("order", 0) first (`model.run.learning`, as E1F's `split_run` makes the first).
    {"learner", "outcomes"}."""
    a = p["A"]
    head = [r for r in schedule_for(p) if r["index"] < a]
    ops, placed = ordered(p, 0)
    _recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in got["noise"][:a]), head, a,
                                                     E1F.blank_blob(), E2F.placed_script(ops, placed),
                                                     p["update_frames"], E2F.COUNT_BITS)
    return {"learner": learner, "outcomes": outcomes}


def order0(p, got, second=None):
    """v1.0's set beside the named one: the second pass's set at the update when `second` is given (the full run's),
    else the same update's D through v1.0's two calls (`test_ew_e2w.order0_blob`, the short form's); its reads a
    replay of H by the statistics' filter, its own threshold, and its counts against the named set's at an equal
    false-alarm rate (E1's functions). The paired comparison is V3's, reported. With a second pass, its outcomes and
    update are recorded, and whether its set is the one from D."""
    f = E1.facts()
    a = p["A"]
    from_d = W2.order0_blob(got["learner"].updates[0])
    blob = from_d if second is None else (second["learner"].updates or [{"blob": None}])[0]["blob"]
    coeffs = E1F.coefficients_of(blob)
    free0, at0 = E1.split(p, E1.records_from(p, E1.stat_scores_at_reads(got["held"], coeffs), E1F.LEARNED_EPOCH))
    zero = E1.entry("order 0", free0, at0, a)
    free, at = E1.split(p, got["reads"])
    named = E1.entry(E1F.MODEL, free, at, a)
    d0 = theory.deflection(coeffs, f["injected"], f["sigma"]) if any(coeffs) else None
    d2 = theory.deflection(E1F.coefficients_of(E1F.named_blob(got)), f["injected"], f["sigma"])
    out = {"blob_sha256": weights.unpack(blob)["sha256"] if blob is not None else None, "coefficients": coeffs,
           "d": d0, "found": int(zero["hits"].sum()), "k": zero["threshold"]["k"], "above": zero["threshold"]["above"],
           "threshold": zero["threshold"]["threshold"], "pairs": None, "refused": None,
           "how": "from D" if second is None else "second pass", "outcomes": None, "updates": None,
           "equal_to_from_d": None}
    if second is not None:
        out["outcomes"] = [[i, op, arg, name] for i, op, arg, name in second["outcomes"]]
        out["updates"] = [[u["u"], u["counts"][0], u["counts"][1], u["outcome"], u.get("order"), u.get("name")]
                          for u in second["learner"].updates]
        out["equal_to_from_d"] = len(second["learner"].updates) == 1 and blob == from_d
    try:
        pe = zero["threshold"]["pfa_effective"]
        pr = E1.compare_at_equal_rate(zero, named, tolerance.roc_slope(pe, d0 if d0 is not None else 0.0),
                                      tolerance.roc_slope(pe, d2))
        out["pairs"] = {"ref_only": pr["a_only"], "other_only": pr["b_only"], "noise_ref_only": pr["noise_a_only"],
                        "noise_other_only": pr["noise_b_only"], "noise_both": pr["noise_both"]}
    except LearnRefusal as e:
        out["refused"] = e.name
    return out


def evaluate(p, got, second=None):
    """One part's record: E1F's (`test_e1f_learn.evaluate`), whose fields E1's and E1F's judges read, with the named
    update's order, name and law, and v1.0's set beside it (`order0`, from `second` when given). E1F's
    "named_equals_trainer" is E1's trainer against the order-2 set, which whitens, and is reported; the instrument is
    v1.0's set against the trainer, "order0_equals_trainer"."""
    part = E1F.evaluate(p, got)
    u = got["learner"].updates[0]
    zero = order0(p, got, second)
    part.update(stage="e1w", order=ORDER, law_frac_bits=W2.LAW_FRAC_BITS, update_order=u.get("order"),
                update_name=u.get("name"), law=law_of(u), order0=zero,
                order0_equals_trainer=zero["blob_sha256"] == part["trainer_sha256"])
    return part


# ------------------------------------------------------------ the verdict's conditions, the plan, and the named model

E1F_RUN_REASONS = E1F.run_reasons      # E1F's own, kept: `not_as_stated` puts `run_reasons` in its place while it runs


def run_reasons(p, facts):
    """E1F's `run_reasons`, the script with the order first."""
    ops, placed = ordered(p, ORDER)
    want = [[at, o["op"], o["arg"], None] for o, at in zip(ops, placed)]
    reasons = [] if facts.get("outcomes") == want else \
        ["the run: outcomes is %r, the plan's is %r" % (facts.get("outcomes", "missing"), want)]
    ops1, _wins, placed1 = E1F.the_script(p)            # E1F's own, without the order: the rest is E1F's to judge
    fixed = dict(facts, outcomes=[[at, o["op"], o["arg"], None] for o, at in zip(ops1, placed1)])
    return reasons + E1F_RUN_REASONS(p, fixed)


def instruments(part):
    """Why the instruments beyond E1's do not hold: a list, empty when they do. The records before H, the probe, v1.0's
    set against E1's trainer on the same windows, the named update's order and name, and its law within LAW_BOUND of 0
    (V1)."""
    reasons = []
    if part.get("training_replay_differ") != 0:
        reasons.append("%r of the records before H are not the statistics' filter of their frames"
                       % (part.get("training_replay_differ"),))
    want_probe = {"records": part["probe_stretch"][1] - part["probe_stretch"][0], "rank": TAPS, "exact": True,
                  "equals_named": True}
    if part.get("probe") != want_probe:
        reasons.append("the probe is %r, not %r" % (part.get("probe"), want_probe))
    if part.get("order0_equals_trainer") is not True:
        reasons.append("v1.0's set is not E1's trainer's on the same windows")
    z = part.get("order0") or {}
    if z.get("how") == "second pass" and z.get("equal_to_from_d") is not True:
        reasons.append("the second pass at order 0 made a set that is not v1.0's two calls on the run's own D")
    if (part.get("update_order"), part.get("update_name")) != (ORDER, None):
        reasons.append("the named update is at order %r and named %r, not order %d and made" % (
            part.get("update_order"), part.get("update_name"), ORDER))
    law, bound = part.get("law"), LAW_BOUND.get(part.get("name"))
    if not isinstance(law, list) or len(law) != ORDER:
        reasons.append("the named set's law is %r, not %d coefficients" % (law, ORDER))
    elif bound is None:
        reasons.append("the named set's law is %r; the plan %r has no bound on it, which only the stated forms have"
                       % (law, part.get("name")))
    else:
        for k, (a, b) in enumerate(zip(law, bound)):
            if abs(a) > b * 2 ** W2.LAW_FRAC_BITS:
                reasons.append("the named set's a%d is %.6f, outside +- %.4f" % (k + 1, a / 2 ** W2.LAW_FRAC_BITS, b))
    return reasons


def holds(part, r=None):
    """V1 and V2: E1's verdict (the flags, every read the statistics', the core equal to the baseline, the named set
    and the baseline inside their own D8, and check 3, the named set inside E0's efficiency) and `instruments`."""
    r = E1.result(part) if r is None else r
    return bool(E1.holds(part, r)) and not instruments(part)


def not_as_stated(parts, parts_wanted=("full",)):
    """Why these parts are not the experiment this file states: E1F's `not_as_stated` held to E1W's plan and committed
    sets, the script with the order first, and E1W's own fields."""
    reasons = []
    saved = (E1F.plan, E1F.committed_sets, E1F.run_reasons)
    try:
        E1F.plan, E1F.committed_sets, E1F.run_reasons = plan, committed_sets, run_reasons
        reasons += E1F.not_as_stated(parts, parts_wanted)
    finally:
        E1F.plan, E1F.committed_sets, E1F.run_reasons = saved
    for part in parts:
        name = part.get("name")
        if name not in parts_wanted or name not in FORMS:
            continue
        p = plan(name)
        k = int(Fraction(PFA) * p["m"])
        for field, want in (("stage", "e1w"), ("order", ORDER), ("law_frac_bits", W2.LAW_FRAC_BITS)):
            if part.get(field, "missing") != want:
                reasons.append("part %s: %s is %r, the experiment's is %r" % (name, field, part.get(field, "missing"),
                                                                             want))
        z = part.get("order0") or {}
        if z.get("how") != ORDER0_HOW[name]:
            reasons.append("part %s: its v1.0 set is made %r, the experiment's is made %r" % (name, z.get("how"),
                                                                                             ORDER0_HOW[name]))
        if z.get("how") == "second pass":
            ops, placed = ordered(p, 0)
            for key, want in (("outcomes", [[at, o["op"], o["arg"], None] for o, at in zip(ops, placed)]),
                              ("updates", [[p["update"], p["trained_on"], p["trained_on"], "made", 0, None]])):
                if z.get(key, "missing") != want:
                    reasons.append("part %s: the second pass at order 0: %s is %r, the plan's is %r" % (
                        name, key, z.get(key, "missing"), want))
        c = [(z.get("pairs") or {}).get(x) for x in ("ref_only", "other_only", "noise_ref_only", "noise_other_only",
                                                       "noise_both")]
        if z.get("refused") is not None or not all(type(v) is int and v >= 0 for v in c) or \
                part.get("found") != z.get("found", -1) - c[0] + c[1] or c[2] != c[3] or c[2] + c[4] != k or \
                (z.get("k"), z.get("above")) != (k, k):
            reasons.append("part %s: v1.0's set's counts against the named set's are not an equal-rate comparison that "
                           "adds up: %r" % (name, z))
    return reasons


def report(part):
    """The reported model's part and result (E1F's `report`, rule 5): the order-2 learner's set made at E,
    committed as epoch 1; any other is refused."""
    return E1F.report(part)


# ------------------------------------------------------------ the commands

def full_part(out, form="full"):
    """A form's part, written to `out`: the full run, the lead's, or the short form's."""
    p = plan(form)
    print("E1W %s run: %d frames, seed %d, %d training records, order %d, the update at %d, the commit at %d, held out "
          "from %d" % (form, p["length"], p["seed"], p["trained_on"], ORDER, p["update"], p["commit"], p["A"]),
          flush=True)
    got = measure(p, progress=E1F.SPACING * 20000)
    part = evaluate(p, got, second_pass(p, got) if ORDER0_HOW[form] == "second pass" else None)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(part, fh, indent=1)
        fh.write("\n")
    print("wrote %s; the instruments: %s" % (out, instruments(part) or "they hold"))
    return part


_short = {}


def short():
    """The short form, run once a session."""
    if not _short:
        p = plan("short")
        got = measure(p)
        _short.update(got=got, part=evaluate(p, got))
    return _short["got"], _short["part"]


def main(argv):
    for form in FORMS:
        if argv[:1] == ["--" + form]:
            full_part(argv[argv.index("--out") + 1] if "--out" in argv else "ew-e1w-%spart.json" % (
                "" if form == "full" else "short-"), form)
            return 0
    print("usage: python tests/test_ew_e1w.py --full|--short [--out <part.json>]", file=sys.stderr)
    return 2


# ------------------------------------------------------------ the tests

def test_ew_e1w_the_setup_is_e1fs_under_new_seeds():
    assert ORDER == W2.C.LEARN_ORDER_MAX == 2, "the order is the definition's order_max (ruled 06:04)"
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
    # control C6's figure (EW13): the colour's whitened filter in white noise, far outside E1's tolerance
    dc, pdc = colour_law_in_white()
    print("E1W: E0's figure %.6f; the colour's whitened filter in white noise d %.6f, P_D %.6f"
          % (theory.pd_matched(PFA, d), dc, pdc))
    assert 1.6618 < dc < 1.6620 and 0.2531 < pdc < 0.2533
    for n, m in ((4000, 12000), (100000, 300000)):  # E1's check refuses it at both forms' sizes, all but surely
        pe = (int(PFA * m) + 1) / (m + 1)
        assert tolerance.rejection_probability(theory.pd_matched(pe, dc), pe, d, n, m) > 0.999999


# ------------------------------------------------------------ the short form (the learner's run, in the gate)

def test_gate_comparison_rules__ew_e1w_the_short_form_is_the_stated_experiment_and_its_instruments_hold():
    got, part = short()
    p = got["plan"]
    reasons, broken = not_as_stated([part], ("short",)), instruments(part)
    r = E1.result(part)
    z = part["order0"]
    print("E1W short form: seed %d, %d truth records, the update at %d at order %s, the commit at %d, held out from %d; "
          "the plan: %s; the instruments: %s" % (p["seed"], p["trained_on"], p["update"], part["update_order"],
                                                 p["commit"], p["A"], reasons or "as stated", broken or "they hold"))
    print("E1W short form: the law a1 %.6f, a2 %.6f; the named set found %d of %d (%.5f), d %.4f; against its own D8 "
          "%+.2f se, against E0's %+.2f se (%s); v1.0's set %s found %d, d %.4f" % (
              part["law"][0] / 2 ** W2.LAW_FRAC_BITS, part["law"][1] / 2 ** W2.LAW_FRAC_BITS, part["found"], p["n"],
              r["measured"], part["d_learned"], r["own"]["z_score"], r["e0"]["z_score"],
              "INSIDE" if r["e0"]["inside"] else "OUTSIDE", z["how"], z["found"], z["d"]))
    assert reasons == [] and broken == []
    assert part["flags"] == 0 and part["held_out_epochs"] == [E1F.LEARNED_EPOCH] and part["training_replay_differ"] == 0
    assert part["learner_counts"] == [p["trained_on"]] * 2 and part["order0_equals_trainer"] is True


def test_gate_comparison_rules__ew_e1w_the_law_is_the_yule_walker_law_of_the_learners_own_windows():
    """The named update's law is the exact Yule-Walker law of its label-0 windows, the windows E1's trainer takes
    over [0, E) (`learn.trainer.labelled_windows`), each window's in-window lag products worked by numpy: within half a
    step of 2^-24. The windows of N - 1 records give another law."""
    import numpy as np
    from learn import trainer
    got, part = short()
    p = got["plan"]
    e = p["training_end"]
    x = got["train"][:e].astype(np.int64)
    labels = [r["index"] for r in got["truth"] if r["index"] + TAPS <= e]      # E1F's `trainer_of`'s records

    def lags_of(indexes):
        lags = [0] * (ORDER + 1)
        for first, label in trainer.labelled_windows(indexes, TAPS, e):
            if label == 0:
                w = x[first:first + TAPS]
                for lag in range(ORDER + 1):
                    lags[lag] += int(np.dot(w[lag:], w[:TAPS - lag]))
        return lags
    assert len(labels) == p["trained_on"]
    law = W2.yule_walker(lags_of(labels), TAPS)
    got_law = [Fraction(a, 2 ** W2.LAW_FRAC_BITS) for a in part["law"]]
    worst = max(abs(a - b) for a, b in zip(got_law, law))
    fewer = W2.yule_walker(lags_of(labels[:-1]), TAPS)
    print("E1W short form: the law (%.8f, %.8f), the windows' Yule-Walker (%.8f, %.8f), %.3g apart; with N - 1 "
          "records' windows (%.8f, %.8f)" % (got_law[0], got_law[1], law[0], law[1], worst, fewer[0], fewer[1]))
    assert worst <= Fraction(1, 2 ** (W2.LAW_FRAC_BITS + 1))
    assert max(abs(a - b) for a, b in zip(got_law, fewer)) > Fraction(1, 2 ** (W2.LAW_FRAC_BITS + 1))


def test_control_comparison_rules__ew_e1w_the_plan_sees_parts_that_are_not_the_stated_experiment():
    """C10's plan: E1F's changes to a part, each leaving every found count as it was (`stated_changes`), and the
    order's, each alone not as stated."""
    _got, part = short()
    p = plan("short")
    changes = dict(E1F.stated_changes(p))
    changes.update({
        "another order": lambda ps: ps.__setitem__("order", 1),
        "another law grid": lambda ps: ps.__setitem__("law_frac_bits", 16),
        "the order's operation another order": lambda ps: ps["outcomes"][0].__setitem__(2, 1),
        "the order's operation refused": lambda ps: ps["outcomes"][0].__setitem__(3, "LEARN_ORDER"),
        "v1.0's set by a second pass in the short form": lambda ps: ps["order0"].update(how="second pass"),
        "v1.0's counts that do not add up": lambda ps: ps["order0"]["pairs"].update(
            other_only=ps["order0"]["pairs"]["other_only"] + 1),
        "v1.0's set at another rate": lambda ps: ps["order0"].update(above=ps["order0"]["above"] - 1),
        "another stage": lambda ps: ps.__setitem__("stage", "e1f"),
    })
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        assert not_as_stated([ps], ("short",)), what
    assert not_as_stated([part], ("short",)) == [] and not_as_stated([part]) != []
    print("CONTROL E1W the plan: %d changes to the short form's part, each not as stated" % len(changes))


def test_control_comparison_rules__ew_e1w_the_instruments_see_each_fault_alone():
    _got, part = short()
    step = 2 ** W2.LAW_FRAC_BITS
    changes = {
        "a training record out of place": lambda ps: ps.__setitem__("training_replay_differ", 1),
        "the probe inexact": lambda ps: ps["probe"].__setitem__("exact", False),
        "the probe another set": lambda ps: ps["probe"].__setitem__("equals_named", False),
        "the probe short of rank": lambda ps: ps["probe"].__setitem__("rank", TAPS - 1),
        "v1.0's set not the trainer's": lambda ps: ps.__setitem__("order0_equals_trainer", False),
        "a second pass not the set from D": lambda ps: ps["order0"].update(how="second pass", equal_to_from_d=False),
        "the named update at order 0": lambda ps: ps.__setitem__("update_order", 0),
        "the named update unmade": lambda ps: ps.__setitem__("update_name", "WHITEN_LAW"),
        "a1 outside its bound": lambda ps: ps["law"].__setitem__(0, int(LAW_BOUND["short"][0] * step) + 1),
        "a2 outside its bound": lambda ps: ps["law"].__setitem__(1, -int(LAW_BOUND["short"][1] * step) - 1),
        "no law": lambda ps: ps.__setitem__("law", None),
    }
    for what, change in changes.items():
        ps = json.loads(json.dumps(part))
        change(ps)
        assert instruments(ps), what
    assert instruments(part) == []
    print("CONTROL E1W instruments: %d faults, each alone, each seen" % len(changes))


def test_gate_comparison_rules__ew_e1w_rule_5_the_reported_model_is_the_named_one():
    _got, part = short()
    named, _r = report(part)
    assert named["named"] == {"model": E1F.MODEL, "u": 131072, "epoch": 1, "trained_on": 1024} and named["reported"]


def test_control_comparison_rules__ew_e1w_rule_5_another_model_is_refused():
    _got, part = short()
    e = plan("short")["update"]
    for model, u, epoch in (("matched", None, None), (E1F.MODEL, e - E1F.SPACING, None), (E1F.MODEL, str(e), None),
                            (E1F.MODEL, None, 0), ("trainer", None, None), ("order 0", None, None)):
        with pytest.raises(LearnRefusal) as err:
            E1F.report(part, model, u, epoch)
        assert err.value.name == "NOT_THE_NAMED_MODEL", (model, u, epoch)
    print("CONTROL E1W rule 5: the matched filter, a set made a trial early, the update's index as a string, epoch 0, "
          "E1's trainer and v1.0's set, each asked for: NOT_THE_NAMED_MODEL")


def test_control_comparison_rules__ew_e1w_c6_the_colours_law_held_in_white_noise_fails_reaches(monkeypatch):
    """Control C6: the learner's own D and lag sums at its update, whitened by the colour's ruled law in place of the
    law they give (`model.whiten.law` stood in, this test alone). Its set, on the short form's held-out records at its
    own threshold, must fail E1's check against E0's efficiency (predicted with probability above 0.999999)."""
    from model import whiten
    got, part = short()
    p = got["plan"]
    u = got["learner"].updates[0]

    def made(stood_in=None):
        if stood_in is not None:
            monkeypatch.setattr(whiten, "law", lambda *args, **kwargs: stood_in)
        try:
            out = whiten.whitened(list(u["difference"]), u["lags"], TAPS, 1, ORDER, W2.LAW_FRAC_BITS)
        finally:
            monkeypatch.undo()
        return W2.pack_set(weights.quantise(list(out["set"])))
    assert made() == u["blob"], "the learner's own set, made again from its D and lags"
    ruled = ruled_law()
    blob = made(ruled)
    coeffs = E1F.coefficients_of(blob)
    free, at = E1.split(p, E1.records_from(p, E1.stat_scores_at_reads(got["held"], coeffs), E1F.LEARNED_EPOCH))
    entry = E1.entry("C6", free, at, p["A"])
    f = E1.facts()
    m = p["m"]
    found = int(entry["hits"].sum())
    check = tolerance.check_efficiency(found, p["n"], entry["threshold"]["pfa_effective"], f["d"], m)
    d = theory.deflection(coeffs, f["injected"], f["sigma"])
    print("CONTROL E1W C6: the law (%d, %d) in 2^-%d; its set's d %.6f in white noise; found %d of %d (%.5f) against "
          "E0's %.6f, %+.2f se: %s" % (ruled[0], ruled[1], W2.LAW_FRAC_BITS, d, found, p["n"], found / p["n"],
                                      check["expected"], check["z_score"], "INSIDE" if check["inside"] else "OUTSIDE"))
    assert not check["inside"] and blob != u["blob"]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
