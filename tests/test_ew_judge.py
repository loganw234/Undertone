"""E1W and E2W, judged (round 10, parcel EW; docs/model/ew.md, "The verdicts").

    python tests/test_ew_judge.py --judge e2w ew-e2w-part.json              E2W's full run's part, the lead's
    python tests/test_ew_judge.py --judge e1w ew-e1w-part.json              E1W's full run's part, the lead's
    python tests/test_ew_judge.py --judge-short e2w|e1w <part.json>         a short form's part

A part is `tests/test_ew_e2w.py`'s or `tests/test_ew_e1w.py`'s `evaluate`. Each figure is the statistics': for E2W,
parcel STW's `stats/coloured.py` (`deflection` in the colour, `check_whitened`), as E2K's judge; for E1W, E1's
`result` (D8's own figure, check 3 against E0's efficiency).

E2W'S VERDICT, PASS or FAIL (the design's V1 to V5, ruled 06:04, R4); V6 is reported and not in it:
  V1  instruments: the part is the stated experiment (`not_as_stated`) and its instruments hold (`instruments`, the
      named set's law among them);
  V2  the whitened filter reaches its own figure: `check_whitened`, the frozen model its rival, INSIDE;
  V3  GAINS: the named set's paired gain over the frozen model is more than GAIN_Z paired standard errors;
  V4  REACHES: the named set INSIDE the whitened filter's figure through `check_whitened`, the frozen model's d its
      rival;
  V5  POWER: v1.0's set at the same t, on the same records, is not INSIDE V4's check. Were it, the check could not
      tell the two learners apart, and the verdict is FAIL, NO_POWER, whatever V4 says;
  V6  reported: every entry's figure against its own d in the colour, and the curve's gains, both orders.
An update of the whitening learner that made no set (ruled (a)) is printed "no set, WHITEN_LAW" in V6, whose head says
how many of the curve's points were unmade, and has no figure. V1 to V5 read t = 43 alone; if t = 43 is unmade, V3
and V4 fail by that name (control C14).
Three more paths print FAIL, each a part the judge cannot read: a part without one entry for every model and set;
figures that cannot be worked (StatRefusal, KeyError or TypeError); and the reported model refused (rule 5).

E1W'S VERDICT (V1 to V3): V1, E1's instruments (the flags, every read the statistics', the core equal to the
baseline, the named set and the baseline inside their own D8) and E1W's (`test_ew_e1w.instruments`: the records
before H, the probe, v1.0's set against E1's trainer, the named update's order, its law within its bound) and the
part the stated experiment; V2, REACHES: check 3, the named set inside E0's efficiency; V3, the paired comparison with
v1.0's set from the same D, reported and not in the verdict.

A paired standard error is E2's (`test_e2l_drift.paired`, LRN-A's derivation, two measured thresholds).
WHAT IT TAKES ON TRUST: the counts, as E1's, E2's, E2F's and E2K's judges do. WHAT IT CANNOT SEE: anything of the
card, whose records the card's judge holds to the model's.
"""
import importlib.util
import json
import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (ROOT, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from stats import coloured as SC  # noqa: E402
from stats import tolerance  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_lrn_a_e1 as E1  # noqa: E402
import test_e2k_judge as KJ  # noqa: E402
import test_ew_e1w as W1  # noqa: E402
import test_ew_e2w as W2  # noqa: E402

E2 = W2.E2
GAIN_Z = 4.0                    # V3: a gain more than this many paired standard errors above zero
COLOUR = KJ.COLOUR              # E2K's ruled colour as STW's `Colour`
STAGES = ("e1w", "e2w")


# ------------------------------------------------------------ E2W

def figures(part):
    """{(model, g): d}: each entry's deflection in the colour, from its own coefficients and the pulse as added. An
    unmade entry (no set, ruled (a)) has none."""
    injected = list(W2.K.facts()["injected"])
    return dict(((e["model"], e["g"]), SC.deflection(e["coefficients"], injected, COLOUR)) for e in part["entries"]
                if not e.get("unmade"))


def checked(fn, *args):
    try:
        return fn(*args), None
    except StatRefusal as x:
        return None, x.name


def result(part):
    """What an E2W part's numbers say, entry by entry, from the part alone and the colour."""
    n, m = part["n"], part["m"]
    d = figures(part)
    d_frozen, d_white = d[("frozen", None)], d[("whitened", None)]
    out = {}
    for e in part["entries"]:
        if e.get("unmade"):                 # no set, no figure (ruled (a))
            continue
        key = (e["model"], e["g"])
        pe = (e["k"] + 1) / (e["m"] + 1)
        r = {"measured": e["found"] / n, "pfa_effective": pe, "d": d[key]}
        r["own"], r["own_refused"] = checked(tolerance.check_efficiency, e["found"], n, pe, d[key], m)
        if e["model"] != "frozen":
            r["reaches"], r["reaches_refused"] = checked(SC.check_whitened, e["found"], n, pe, d_white, d_frozen, m)
            r["gain"] = E2.paired(e["pairs"].get("frozen"), n, m, d_frozen, d[key], pe)
        if e["model"] in W2.MODELS:
            r["shortfall"] = E2.paired(e["pairs"].get("whitened"), n, m, d_white, d[key], pe)
        if e["model"] == "whitening":
            r["over_reset"] = E2.paired(e["pairs"].get("reset"), n, m, d[("reset", e["g"])], d[key], pe)
        out[key] = r
    return out


def verdicts(part, r):
    """[(V, held, what it rests on)] for V1 to V5 on one part. Each V's condition is one statement, marked as a
    clause, so that a copy of this file with the clause taken out holds it whatever the part says."""
    why = list(W2.instruments(part))
    w = r[("whitened", None)]
    unmade = (W2.find(part, "whitening", W2.NAMED_T) or {}).get("unmade")
    no_set = "the named set at t = %d: no set, %s" % (W2.NAMED_T, unmade)
    named = r.get(("whitening", W2.NAMED_T)) or {"gain": None, "reaches": None, "reaches_refused": no_set}
    zero = r[("reset", W2.NAMED_T)]
    g = named["gain"]
    held = dict.fromkeys(("V1", "V2", "V3", "V4", "V5"), True)
    held["V1"] = not why  # clause: instruments
    held["V2"] = w["reaches"] is not None and w["reaches"]["inside"]  # clause: whitened
    held["V3"] = g is not None and g["z_zero"] > GAIN_Z  # clause: gains
    held["V4"] = named["reaches"] is not None and named["reaches"]["inside"]  # clause: reaches
    held["V5"] = zero["reaches"] is not None and not zero["reaches"]["inside"]  # clause: power
    rests = {"V1": "the instruments hold" if not why else "; ".join(why),
             "V2": KJ.said(w["reaches"], w["reaches_refused"]),
             "V3": no_set if unmade else "gain " + KJ.gained(g),
             "V4": no_set if unmade else KJ.said(named["reaches"], named["reaches_refused"]),
             "V5": "v1.0's set: " + KJ.said(zero["reaches"], zero["reaches_refused"])}
    return [(v, held[v], rests[v]) for v in ("V1", "V2", "V3", "V4", "V5")]


STATEMENTS = {"V1": "instruments", "V2": "the whitened filter reaches its own figure",
              "V3": "GAINS: the named set over the frozen model by more than %d paired standard errors" % GAIN_Z,
              "V4": "REACHES: the named set inside the whitened filter's figure, the frozen model its rival",
              "V5": "POWER: v1.0's set at the same t not inside V4's check"}


def judge_e2w(parts, parts_wanted=("full",), out=print):
    """Prints E2W's judge's lines for the parts and returns 0 on PASS, 1 on FAIL."""
    reasons = W2.not_as_stated(parts, parts_wanted)  # clause: as-stated
    ok = not reasons
    out("E2W in software, the learner that whitens in the colour: profile %s, white sigma %d/%d before the change, "
        "the law a1 %s, a2 %s, sigma_w %s from it; order %d; Pfa %.2f, amplitude %d/%d, pulse e0" % (
            W2.PROFILE, W2.WHITE[0], W2.WHITE[1], COLOUR.ar[0], COLOUR.ar[1], COLOUR.sigma_w, W2.ORDER, W2.PFA,
            W2.AMPLITUDE[0], W2.AMPLITUDE[1]))
    for part in parts:
        if any(W2.find(part, model, g) is None for model, g, _e in W2.wanted_entries()):
            ok = False  # clause: missing-entry
            out("  part %s: not every model and set has one entry; nothing of it is read" % part.get("name"))
            continue
        try:
            r = result(part)
            vs = verdicts(part, r)
        except (StatRefusal, KeyError, TypeError) as x:
            ok = False  # clause: unworkable
            out("  part %s: its figures could not be worked: %s" % (part.get("name"), x))
            continue
        out("  part %s, seed %d: %d held-out injections of e0 from %d, %d signal-free reads, k %d" % (
            part["name"], part["seed"], part["n"], part["A"], part["m"], W2.find(part, "frozen")["k"]))
        z = part.get("order0") or {}
        out("  v1.0's sets: %s" % ("a second learning pass at order 0, its sets %s" % (
            "each v1.0's two calls on the run's own D" if z.get("sets_differ_from_d") == [] else
            "NOT v1.0's two calls on the run's own D at updates %r" % (z.get("sets_differ_from_d"),))
            if z.get("how") == "second pass" else "v1.0's two calls on the run's own D at each update (%r)" % (
                z.get("how"),)))
        for model, label in (("frozen", "the frozen model"), ("whitened", "the whitened filter")):
            e, x = W2.find(part, model), r[(model, None)]
            out("  %-19s d %.6f in the colour; found %d of %d (%.5f); against its own figure %s" % (
                label, x["d"], e["found"], part["n"], x["measured"], KJ.said(x["own"], x["own_refused"])))
        points = W2.CURVE + (W2.NAMED_T,)
        out("  the learners' sets at u_t, both orders, each against its own d in the colour (V6, reported; %d of %d "
            "of the whitening learner's points unmade):" % (sum(1 for t in points if W2.find(part, "whitening", t)
                                                                  .get("unmade")), len(points)))
        for t in points:
            for model in W2.MODELS:
                e = W2.find(part, model, t)
                if e.get("unmade"):         # ruled (a): printed, and read by no V
                    out("    %-9s t %2d, unmade at %d from %d blocks, order %s: no set, %s" % (
                        model, t, e["u"], len(e["held_blocks"]), e["order"], e["unmade"]))
                    continue
                x = r[(model, t)]
                out("    %-9s t %2d, made at %d from %d blocks, order %s%s: d %.6f; found %d (%.5f), own %s; over the "
                    "frozen model %s; against the whitened filter %s%s" % (
                        model, t, e["u"], len(e["held_blocks"]), e["order"],
                        "" if e.get("law") is None else ", law (%.5f, %.5f)" % tuple(
                            v / 2 ** W2.LAW_FRAC_BITS for v in e["law"]),
                        x["d"], e["found"], x["measured"], KJ.said(x["own"], x["own_refused"]), KJ.gained(x["gain"]),
                        KJ.gained(x["shortfall"]),
                        "; over v1.0's %s" % KJ.gained(x["over_reset"]) if model == "whitening" else ""))
        try:
            e = W2.report(part)
            if e.get("unmade"):             # V3 and V4 fail by its name below
                out("  THE REPORTED MODEL, named before the run: the whitening learner's set at t = %d, order %s: no "
                    "set, %s" % (e["g"], e["order"], e["unmade"]))
            else:
                x = r[(e["model"], e["g"])]
                out("  THE REPORTED MODEL, named before the run: the whitening learner's set at t = %d, order %s: "
                    "found %d of %d, %.5f; d %.6f in the colour" % (e["g"], e["order"], e["found"], part["n"],
                                                                     x["measured"], x["d"]))
        except LearnRefusal as err:
            ok = False  # clause: report-refused
            out("  THE REPORTED MODEL: refused, %s" % err)
        for v, held, rests in vs:
            ok = ok and held
            out("  %s %s: %s (%s)" % (v, "HELD" if held else ("FAIL, NO_POWER" if v == "V5" else "FAILED"),
                                      STATEMENTS[v], rests))
    out("  the parts against the experiment as stated: %s" % ("as stated" if not reasons else "NOT AS STATED"))
    for reason in reasons:
        out("    " + reason)
    out("== E2W SOFTWARE VERDICT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


# ------------------------------------------------------------ E1W

E1W_NEEDED = ("order0", "law", "order0_equals_trainer")     # E1W's keys beside E1F's, each read by the judge


def e1w_result(part):
    """E1's `result` (check 2, check 3, the baseline, the paired cost against it), and V3: the named set against
    v1.0's set from the same D, paired."""
    r = E1.result(part)
    z = part["order0"]
    pe = (part["k"] + 1) / (part["m"] + 1)
    r["over_order0"] = None if z.get("pairs") is None or z.get("d") is None else \
        E2.paired(z["pairs"], part["n"], part["m"], z["d"], part["d_learned"], pe)
    return r


def judge_e1w(parts, parts_wanted=("full",), out=print):
    """Prints E1W's judge's lines for the parts and returns 0 on PASS, 1 on FAIL."""
    reasons = W1.not_as_stated(parts, parts_wanted)  # clause: e1w-as-stated
    ok = not reasons
    f = E1.facts()
    out("E1W in software, E1 with the learner that whitens at order %d: profile %s, sigma %d/%d, Pfa %.2f, amplitude "
        "%d/%d; the matched filter's d is %.4f" % (W1.ORDER, W1.PROFILE, W1.SIGMA[0], W1.SIGMA[1], W1.PFA,
                                                   E1.AMPLITUDE[0], E1.AMPLITUDE[1], f["d"]))
    for part in parts:
        missing = [key for key in W1.E1F.NEEDED + E1W_NEEDED if key not in part]
        if missing:
            ok = False  # clause: e1w-missing
            out("  part %s: it has no %s; nothing of it is read" % (part.get("name"), ", ".join(missing)))
            continue
        r = e1w_result(part)
        e1 = dict.fromkeys(("flags", "stats", "core", "own", "baseline"), True)     # E1's terms of V1, each a clause
        e1["flags"] = part["flags"] == 0  # clause: e1w-flags
        e1["stats"] = bool(part["scores_identical_to_stats"])  # clause: e1w-stats
        e1["core"] = bool(part["core_equals_baseline_on_first_trials"])  # clause: e1w-core
        e1["own"] = r["own"] is not None and r["own"]["inside"]  # clause: e1w-own
        e1["baseline"] = r["baseline"] is not None and r["baseline"]["inside"]  # clause: e1w-baseline
        e1_held = all(e1.values())
        why = W1.instruments(part)
        v1 = v2 = True
        v1 = not why  # clause: e1w-instruments
        v1 = v1 and e1_held
        v2 = r["e0"] is not None and r["e0"]["inside"]  # clause: e1w-reaches
        ok = ok and v1 and v2
        law = part["law"]
        out("  part %s, seed %d: the learner's set at order %s made at %s from %d truth records, committed at %s; the "
            "law (%s); %d held-out injections, %d signal-free reads, k %d" % (
                part["name"], part["seed"], part.get("update_order"), part.get("update"), part["trained_on"],
                part.get("commit"), "none" if not isinstance(law, list) else ", ".join(
                    "%.6f" % (v / 2 ** W2.LAW_FRAC_BITS) for v in law), part["n"], part["m"], part["k"]))
        out("  the named set: found %d of %d (%.5f); its d %s; against its own D8 %s; against E0's D8 %s" % (
            part["found"], part["n"], r["measured"], "none" if part["d_learned"] is None else "%.4f" % part["d_learned"],
            KJ.said(r["own"], r.get("own_refused")), KJ.said(r["e0"], r.get("e0_refused"))))
        z = part["order0"]
        out("  v1.0's set (order 0, %s): found %d of %d; its d %s; E1's trainer's on the same windows: %s; "
            "the named set over it %s (V3, reported)" % (
                "a second learning pass, %s v1.0's two calls on the run's own D" % (
                    "equal to" if z.get("equal_to_from_d") is True else "NOT equal to")
                if z.get("how") == "second pass" else "v1.0's two calls on the run's own D",
                z["found"], part["n"], "none" if z["d"] is None else "%.4f" % z["d"],
                "yes" if part["order0_equals_trainer"] else "NO", KJ.gained(r["over_order0"])))
        out("  V1 %s: instruments (%s)" % ("HELD" if v1 else "FAILED", "they hold" if v1 else "; ".join(
            why + ([] if e1_held else ["E1's: flags %r, reads the statistics' %r, the core the baseline's %r, its own "
                                       "D8 %s, the baseline's %s" % (
                                           part["flags"], part["scores_identical_to_stats"],
                                           part["core_equals_baseline_on_first_trials"],
                                           KJ.said(r["own"], r.get("own_refused")),
                                           KJ.said(r["baseline"], r.get("baseline_refused")))]))))
        out("  V2 %s: REACHES, the named set inside E0's efficiency (%s)" % (
            "HELD" if v2 else "FAILED", KJ.said(r["e0"], r.get("e0_refused"))))
        try:
            W1.report(part)
        except LearnRefusal as err:
            ok = False  # clause: e1w-report-refused
            out("  THE REPORTED MODEL: refused, %s" % err)
    out("  the parts against the experiment as stated: %s" % ("as stated" if not reasons else "NOT AS STATED"))
    for reason in reasons:
        out("    " + reason)
    out("== E1W SOFTWARE VERDICT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


# ------------------------------------------------------------ the command

JUDGES = {"e1w": judge_e1w, "e2w": judge_e2w}


def judge_parts(stage, paths, parts_wanted=("full",), out=print):
    parts = []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            parts.append(json.load(fh))
    return JUDGES[stage](parts, parts_wanted, out)


def main(argv):
    for flag, wanted in (("--judge", ("full",)), ("--judge-short", ("short",))):
        if len(argv) >= 3 and argv[0] == flag and argv[1] in STAGES:
            return judge_parts(argv[1], argv[2:], wanted)
    print(__doc__.split("\n\n")[0], file=sys.stderr)
    return 2


# ------------------------------------------------------------ the gate's short forms, judged

def short_part(stage):
    """A copy of the session's short-form part of a stage, as a file would hold it."""
    _got, part = (W2 if stage == "e2w" else W1).short()
    return json.loads(json.dumps(part))


def judged(stage, part, wanted=("short",), mod=None):
    lines = []
    code = (mod or sys.modules[__name__]).JUDGES[stage]([part], wanted, out=lines.append)
    return code, lines


def test_ew_judge_the_colour_is_e2ks_and_the_bars_are_the_designs():
    assert COLOUR == KJ.COLOUR and SC.NAMED.colour == COLOUR
    assert (GAIN_Z, W2.LAW_Z, W2.LAW_SD, STAGES) == (4.0, 5, (0.00686, 0.00661), ("e1w", "e2w"))


@pytest.mark.parametrize("stage", STAGES)
def test_gate_comparison_rules__ew_judge_each_short_form_is_judged_and_every_line_printed(stage):
    code, lines = judged(stage, short_part(stage))
    print("\n".join(lines))
    assert "  the parts against the experiment as stated: as stated" in lines
    want = ("V1", "V2", "V3", "V4", "V5") if stage == "e2w" else ("V1", "V2")
    assert [x.split()[0] for x in lines if x.startswith(tuple("  %s " % v for v in want))] == list(want)
    assert lines[-1] == "== %s SOFTWARE VERDICT: %s" % (stage.upper(), "PASS" if code == 0 else "FAIL")


# ------------------------------------------------------------ C1, C7 and C8: the named set made otherwise

def with_named(got, part, blob):
    """The short part with its named entry made again from `blob`: a replay of H by the statistics' filter (E2K's
    `entry_of`), its own threshold and hits, and its pairs worked again against the frozen model, the whitened filter
    and v1.0's set at the same t (E2K's `pair_counts`)."""
    p, K, t = W2.plan("short"), W2.K, W2.NAMED_T
    f = K.facts()
    frozen = K.entry_of(p, got, "frozen", None, f["frozen_blob"], 0)
    whitened = K.entry_of(p, got, "whitened", None, f["whitened_blob"], 0)
    reset = K.entry_of(p, got, "reset", t, W2.order0_blob(got["learner"].updates[t]), t + 1)
    e = K.entry_of(p, got, "whitening", t, blob, t + 1)
    new = json.loads(json.dumps(part))
    named = W2.find(new, "whitening", t)
    for key in ("coefficients", "blob_sha256", "found", "threshold", "k", "above", "m", "threshold_epoch"):
        named[key] = e[key]
    named["pairs"] = {"frozen": K.pair_counts(frozen, e), "whitened": K.pair_counts(whitened, e),
                      "reset": K.pair_counts(reset, e)}
    return new


def v4_of(part):
    """V4's line and whether it held, on a part."""
    r = result(part)
    (_v, held, rests), = [x for x in verdicts(part, r) if x[0] == "V4"]
    e = W2.find(part, "whitening", W2.NAMED_T)
    return held, "found %d of %d; %s" % (e["found"], part["n"], rests)


def made_again(u, monkeypatch=None, **stood_in):
    """The named update's set made again from its own D and lag sums (`model.whiten.whitened`, then v1.0's two calls),
    with `stood_in` functions of `model.whiten` in place of its own for that call alone."""
    from model import whiten, weights
    for name, fn in stood_in.items():
        monkeypatch.setattr(whiten, name, fn)
    try:
        out = whiten.whitened(list(u["difference"]), u["lags"], W2.TAPS, 1, W2.ORDER, W2.LAW_FRAC_BITS)
    finally:
        if stood_in:
            monkeypatch.undo()
    return W2.pack_set(weights.quantise(list(out["set"]))), out["law"][0]


def test_control_comparison_rules__ew_judge_c1_v10s_set_named_fails_v4():
    """Control C1: v1.0's set at the named t, order 0, put in the named set's place. V4 must fail (a pass is predicted
    with probability under 1e-4); V5 makes the same check of it in every run."""
    got, part = W2.short()
    blob = W2.order0_blob(got["learner"].updates[W2.NAMED_T])
    held, line = v4_of(with_named(got, part, blob))
    mine, own = v4_of(json.loads(json.dumps(part)))
    print("CONTROL EW C1: v1.0's set named: V4 %s (%s); the named set's own V4 %s (%s)" % (
        "HELD" if held else "FAILED", line, "HELD" if mine else "FAILED", own))
    assert not held, line
    assert mine, "the same V4 holds for the named set itself, so the failure is the planted set's: %s" % own


def test_control_comparison_rules__ew_judge_c7_the_laws_sums_not_cleared_at_the_reset_fails_v4(monkeypatch):
    """Control C7: the learner with its reset clearing the means' sums and counts but not the law's lag sums
    (`model.learner.Learner._clear_lags` stood in, this test alone), learned again over the short form's [0, H). Its
    named set's law is the white and the coloured blocks' together, the design's limit 0.2471; V4 must fail."""
    from model import learner as ML
    got, part = W2.short()
    p = W2.plan("short")
    monkeypatch.setattr(ML.Learner, "_clear_lags", lambda self: None)
    learner, _outcomes = W2.learn_again(p, got, W2.ORDER)
    monkeypatch.undo()
    u = learner.updates[W2.NAMED_T]
    named = W2.find(part, "whitening", W2.NAMED_T)
    held, line = v4_of(with_named(got, part, u["blob"]))
    print("CONTROL EW C7: the lag sums kept through the reset: the law (%.6f, %.6f) where the run's is (%.6f, %.6f); "
          "V4 %s (%s)" % (W2.law_of(u)[0] / 2 ** W2.LAW_FRAC_BITS, W2.law_of(u)[1] / 2 ** W2.LAW_FRAC_BITS,
                          named["law"][0] / 2 ** W2.LAW_FRAC_BITS, named["law"][1] / 2 ** W2.LAW_FRAC_BITS,
                          "HELD" if held else "FAILED", line))
    assert W2.law_of(u) != named["law"] and not held


def no_corners(al, taps, i, j):
    """The band's entry B[i][j] with every sum taken whole, as in the band's interior: the corners not truncated."""
    p, lag = len(al) - 1, abs(i - j)
    if lag > p:
        return 0
    return sum(al[m] * al[m + lag] for m in range(p - lag + 1))


def test_ew_judge_c8_the_band_without_its_corners_is_reported(monkeypatch):
    """Control C8, reported and not gated: the named update's own D and law through the band without its corners
    (`model.whiten.band_entry` stood in for that call alone). It fails V4 with probability 0.94 full and only 0.86
    short (EW12), so the short form's fixed draw may land where it passes; this prints which."""
    got, part = W2.short()
    u = got["learner"].updates[W2.NAMED_T]
    again, law = made_again(u)
    assert again == u["blob"] and list(law) == W2.law_of(u), "the named set made again is the learner's"
    blob, _law = made_again(u, monkeypatch, band_entry=no_corners)
    held, line = v4_of(with_named(got, part, blob))
    print("CONTROL EW C8 (reported): the band without its corners: V4 %s (%s)" % ("HELD" if held else "FAILED", line))
    assert blob != u["blob"]


# ------------------------------------------------------------ C14: an update unmade, ruled (a)

def verdict_lines(lines):
    return [x for x in lines if x.startswith(("  V1 ", "  V2 ", "  V3 ", "  V4 ", "  V5 "))]


@pytest.mark.parametrize("t", [W2.CURVE[2], W2.NAMED_T])
def test_control_comparison_rules__ew_judge_c14_an_update_unmade_is_printed_no_set_and_v1_to_v5_read_t43_alone(t):
    """Control C14 (ruled (a), the coordinator's word received at 07:55): the short part with the whitening learner's
    update at t recorded unmade by WHITEN_LAW, each record of it as `evaluate` makes one (`test_ew_e2w.unmade_at_t`).
    The part is as stated; the judge prints the point "no set, WHITEN_LAW" and says over the curve how many points were
    unmade. At t = 12, V1 to V5 are the stated part's, line for line. At t = 43, V3 and V4 fail by that name and V1, V2
    and V5 are the stated part's. The learner itself refusing at t = 12, on a run, is tests/test_ew_e2w_card.py's."""
    base_code, base = judged("e2w", short_part("e2w"))
    part = W2.unmade_at_t(short_part("e2w"), t)
    code, lines = judged("e2w", part)
    print("\n".join(lines))
    head = [x for x in lines if x.startswith("  the learners' sets at u_t")]
    no_set = [x for x in lines if "no set, WHITEN_LAW" in x]
    assert "  the parts against the experiment as stated: as stated" in lines
    assert head == ["  the learners' sets at u_t, both orders, each against its own d in the colour (V6, reported; 1 "
                    "of 9 of the whitening learner's points unmade):"]
    assert ("    whitening t %2d, unmade at %d from %d blocks, order %d: no set, WHITEN_LAW"
            % (t, part["updates"][t][0], len(W2.held_blocks(t, part["blocks"])), W2.ORDER)) in lines
    mine, theirs = verdict_lines(lines), verdict_lines(base)
    if t != W2.NAMED_T:
        assert mine == theirs and code == base_code and len(no_set) == 1
        return
    changed = [v for v, (a, b) in zip(("V1", "V2", "V3", "V4", "V5"), zip(mine, theirs)) if a != b]
    assert changed == ["V3", "V4"] and code == 1
    assert [x for x in mine if x.startswith(("  V3 ", "  V4 "))] == [
        "  V3 FAILED: %s (the named set at t = %d: no set, WHITEN_LAW)" % (STATEMENTS["V3"], W2.NAMED_T),
        "  V4 FAILED: %s (the named set at t = %d: no set, WHITEN_LAW)" % (STATEMENTS["V4"], W2.NAMED_T)]
    assert any(x.startswith("  THE REPORTED MODEL, named before the run: the whitening learner's set at t = 43, "
                            "order 2: no set, WHITEN_LAW") for x in lines)


# ------------------------------------------------------------ each clause of each verdict, alone and taken out

def shimmed(module, **over):
    """A stand-in for a module: every name the module has, with `over` in place of its own."""
    ns = types.SimpleNamespace(**dict((k, getattr(module, k)) for k in dir(module) if not k.startswith("__")))
    for k, v in over.items():
        setattr(ns, k, v)
    return ns


def move_found(part, model, g, by):
    """An E2W entry's found count moved by `by`, and every pair's counts with it so that they still add up, each count
    kept at 0 or more: the part stays the stated experiment, and only what reads the entry's count can see it."""
    e = W2.find(part, model, g)
    e["found"] += by
    for counts in e["pairs"].values():          # e the pair's other: e.found = ref.found - ref_only + other_only
        if counts["other_only"] + by >= 0:
            counts["other_only"] += by
        else:
            counts["ref_only"] -= by
    for other in part["entries"]:               # e the pair's ref: other.found = e.found - ref_only + other_only
        for ref, counts in other["pairs"].items():
            if other is not e and W2.find(part, ref, other["g"] if ref == "reset" else None) is e:
                if counts["ref_only"] + by >= 0:
                    counts["ref_only"] += by
                else:
                    counts["other_only"] -= by
    assert all(v >= 0 for x in part["entries"] for c in x["pairs"].values() for k, v in c.items() if k != "refused")
    assert W2.not_as_stated([part], ("short",)) == [], "the moved part is still the stated experiment"
    return part


def moved_until(part, model, g, step, inside):
    """The entry moved by `step` at a time until `inside(found)`, worked through `check_whitened` alone, is False; then
    one step more."""
    d = figures(part)
    e = W2.find(part, model, g)
    pe = (e["k"] + 1) / (e["m"] + 1)
    by = 0
    while inside(SC.check_whitened(e["found"] + by, part["n"], pe, d[("whitened", None)], d[("frozen", None)],
                                   part["m"])["inside"]):
        by += step
        assert abs(by) < part["n"], "no move of the count changes the check"
    return move_found(part, model, g, by + step)


def gains_lost(part):
    """The frozen model's count moved up until the named set's paired gain over it is GAIN_Z paired standard errors or
    less, the counts adding up: only V3 reads it."""
    d = figures(part)
    named = W2.find(part, "whitening", W2.NAMED_T)
    pe = (named["k"] + 1) / (named["m"] + 1)
    by = 0
    while True:
        c = dict(named["pairs"]["frozen"], ref_only=named["pairs"]["frozen"]["ref_only"] + by)
        g = E2.paired(c, part["n"], part["m"], d[("frozen", None)], d[("whitening", W2.NAMED_T)], pe)
        if g["z_zero"] <= GAIN_Z:
            break
        by += 10
        assert by < part["n"]
    return move_found(part, "frozen", None, by)


def zero_set(part):
    """v1.0's set at the curve's first t with every coefficient zero, carried with its own blob hash: still the stated
    experiment, since the judge holds a set's coefficients to their own hash; the statistics refuse its figure."""
    from model import weights
    e = W2.find(part, "reset", W2.CURVE[0])
    e["coefficients"] = [0] * len(e["coefficients"])
    e["blob_sha256"] = weights.unpack(W2.pack_set(e["coefficients"]))["sha256"]
    assert W2.not_as_stated([part], ("short",)) == [] and W2.instruments(part) == []
    return part


def entry_missing(mod, part, monkeypatch):
    """The part as the judge's lookup sees it with v1.0's set at the curve's first t gone: `find`, as the judge calls
    it, answers None there (E2K's case). `not_as_stated` and `result` see the whole part."""
    real = W2.find

    def find(p, model, g=None):
        return None if (model, g) == ("reset", W2.CURVE[0]) else real(p, model, g)
    monkeypatch.setattr(mod, "W2", shimmed(W2, find=find))
    return part


def report_other(mod, part, monkeypatch):
    """`report`, as the judge calls it, asked for v1.0's set at the named t: refused NOT_THE_NAMED_MODEL."""
    real = W2.report

    def report(p, model="whitening", g=None):
        return real(p, "reset", W2.NAMED_T)
    monkeypatch.setattr(mod, "W2", shimmed(W2, report=report))
    return part


def e1w_outside(which):
    """A case: E1's `result`, as E1W's judge calls it, answering `which` OUTSIDE and nothing else changed. For check 3
    ("e0"): a stated part cannot be moved outside E0's efficiency and kept inside its own D8. For the named set's own D8
    ("own"): its count moves check 3 with it, and the pairs of both comparisons; the counts where one is outside and
    the other inside are a band of about 0.01 between two d's. So each case stands in for the one call."""
    def make(mod, part, monkeypatch):
        real = E1.result

        def result_(p):
            r = real(p)
            r[which] = dict(r[which], inside=False)
            return r
        monkeypatch.setattr(mod, "E1", shimmed(E1, result=result_))
        return part
    return make


def e1w_baseline_moved(part):
    """The matched filter's count and its count by the matched filter alone moved up together, one at a time, until
    the baseline is outside its own D8 (`check_efficiency` alone, as E1's `result` calls it): the named set's count,
    the pairs' sums and every other check are as they were, and the part is still the stated experiment."""
    f = E1.facts()
    pe = (part["k"] + 1) / (part["m"] + 1)
    by = 0
    while tolerance.check_efficiency(part["base_found"] + by, part["n"], pe, f["d"], part["m"])["inside"]:
        by += 1
        assert by < part["n"], "no move of the count changes the check"
    part["base_found"] += by
    part["base_only"] += by
    assert W1.not_as_stated([part], ("short",)) == [] and W1.instruments(part) == []
    return part


def e1w_set(**fields):
    """A case: E1W's part with `fields` set, each read by V1 alone."""
    def make(mod, part, monkeypatch):
        part.update(fields)
        return part
    return make


def e1w_report_other(mod, part, monkeypatch):
    """`report`, as E1W's judge calls it, asked for the matched filter: refused NOT_THE_NAMED_MODEL."""
    monkeypatch.setattr(mod, "W1", shimmed(W1, report=lambda p: W1.E1F.report(p, "matched")))
    return part


def flagged(part, value=1):
    part["flags"] = value
    return part


def reset_late(part):
    part["resets_made"][0][1] += 1
    return part


def popped(part, key):
    part.pop(key)
    return part


PATHS = ("missing-entry", "report-refused", "unworkable", "e1w-missing", "e1w-report-refused")


def paths_taken(mod, stage, part):
    """Which of the judge's paths for a part it cannot read the judge `mod` would take, each condition as it writes it."""
    taken = set()
    if stage == "e2w":
        if any(mod.W2.find(part, model, g) is None for model, g, _e in mod.W2.wanted_entries()):
            taken.add("missing-entry")
        try:
            mod.result(part)
        except (StatRefusal, KeyError, TypeError):
            taken.add("unworkable")
        try:
            mod.W2.report(part)
        except LearnRefusal:
            taken.add("report-refused")
    else:
        if any(key not in part for key in mod.W1.E1F.NEEDED + mod.E1W_NEEDED):
            taken.add("e1w-missing")
        try:
            mod.W1.report(part)
        except LearnRefusal:
            taken.add("e1w-report-refused")
    return taken


# Each clause of each verdict and each path, its stage, the case that fails it alone, and the one line by which the
# judge says so. The moves are worked from the part's own counts through the statistics' check (`moved_until`,
# `gains_lost`), each within its pairs' counts. Of the paths, the zero set is a stated part; the others stand in for
# one call of the judge's each.
CASES = {
    "instruments": ("e2w", lambda mod, part, mp: flagged(part),
                    "  V1 FAILED: instruments (a record carries flags 1"),
    "whitened": ("e2w", lambda mod, part, mp: moved_until(part, "whitened", None, -10, lambda inside: inside),
                 "  V2 FAILED: the whitened filter reaches its own figure ("),
    "gains": ("e2w", lambda mod, part, mp: gains_lost(part),
              "  V3 FAILED: GAINS: the named set over the frozen model"),
    "reaches": ("e2w", lambda mod, part, mp: moved_until(part, "whitening", W2.NAMED_T, -10, lambda inside: inside),
                "  V4 FAILED: REACHES: the named set inside the whitened filter's figure"),
    "power": ("e2w", lambda mod, part, mp: moved_until(part, "reset", W2.NAMED_T, 10, lambda inside: not inside),
              "  V5 FAIL, NO_POWER: POWER: v1.0's set at the same t not inside V4's check"),
    "as-stated": ("e2w", lambda mod, part, mp: reset_late(part),
                  "  the parts against the experiment as stated: NOT AS STATED"),
    "missing-entry": ("e2w", entry_missing,
                      "  part short: not every model and set has one entry; nothing of it is read"),
    "unworkable": ("e2w", lambda mod, part, mp: zero_set(part),
                   "  part short: its figures could not be worked: "),
    "report-refused": ("e2w", report_other,
                       "  THE REPORTED MODEL: refused, NOT_THE_NAMED_MODEL"),
    "e1w-as-stated": ("e1w", lambda mod, part, mp: dict.update(part, seed=W1.FULL_SEED) or part,
                      "  the parts against the experiment as stated: NOT AS STATED"),
    "e1w-missing": ("e1w", lambda mod, part, mp: popped(part, "order0_equals_trainer"),
                    "  part short: it has no order0_equals_trainer; nothing of it is read"),
    "e1w-flags": ("e1w", lambda mod, part, mp: flagged(part, 2),
                  "  V1 FAILED: instruments (E1's: flags 2"),
    "e1w-stats": ("e1w", e1w_set(scores_identical_to_stats=False),
                  "  V1 FAILED: instruments (E1's: flags 0, reads the statistics' False, the core the baseline's True"),
    "e1w-core": ("e1w", e1w_set(core_equals_baseline_on_first_trials=False),
                 "  V1 FAILED: instruments (E1's: flags 0, reads the statistics' True, the core the baseline's False"),
    "e1w-own": ("e1w", e1w_outside("own"),
                "  V1 FAILED: instruments (E1's: flags 0, reads the statistics' True, the core the baseline's True, its "
                "own D8 "),
    "e1w-baseline": ("e1w", lambda mod, part, mp: e1w_baseline_moved(part),
                     "  V1 FAILED: instruments (E1's: flags 0, reads the statistics' True, the core the baseline's True, "
                     "its own D8 "),
    "e1w-instruments": ("e1w", e1w_set(training_replay_differ=1),
                        "  V1 FAILED: instruments (1 of the records before H are not the statistics' filter of their "
                        "frames)"),
    "e1w-reaches": ("e1w", e1w_outside("e0"),
                    "  V2 FAILED: REACHES, the named set inside E0's efficiency"),
    "e1w-report-refused": ("e1w", e1w_report_other,
                           "  THE REPORTED MODEL: refused, NOT_THE_NAMED_MODEL"),
}
ALSO = {"e1w-own": "se OUTSIDE, the baseline's ", "e1w-baseline": "se INSIDE, the baseline's "}  # and in the line
TAKEN_OUT = {"as-stated": "reasons = []", "e1w-as-stated": "reasons = []"}     # every other line becomes "pass"


def failing(lines):
    """The judge's lines that fail its verdict: each V not held, the parts not as stated, and each path's line."""
    return [x for x in lines if " FAILED: " in x or " FAIL, NO_POWER: " in x or x.endswith(": NOT AS STATED")
            or x.endswith("; nothing of it is read") or ": its figures could not be worked: " in x
            or x.startswith("  THE REPORTED MODEL: refused")]


def without(clause, folder):
    """A copy of this file in `folder` with one clause taken out: the line that carries its mark replaced by a
    statement that drops it, loaded as a module of its own (E2K's judge's `without`, STW's cba8628). A mark not found
    exactly once is refused, PLANT-DOES-NOT-APPLY. The import path is put back as it was once the copy is loaded."""
    mark = "  # clause: " + clause
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    at = [i for i, x in enumerate(lines) if x.endswith(mark)]
    if len(at) != 1:
        pytest.fail("PLANT-DOES-NOT-APPLY: the mark %r ends %d line(s) of tests/test_ew_judge.py, not one"
                    % (mark.strip(), len(at)))
    text = lines[at[0]]
    lines[at[0]] = text[:len(text) - len(text.lstrip())] + TAKEN_OUT.get(clause, "pass")
    name = "ew_judge_without_" + clause.replace("-", "_")
    path = os.path.join(str(folder), name + ".py")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    saved = list(sys.path)
    try:
        spec = importlib.util.spec_from_file_location(name, path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.path[:] = saved
    return mod


def run_case(mod, case, monkeypatch, before=None):
    stage, make, _want = CASES[case]
    part = make(mod, short_part(stage), monkeypatch)
    if before is not None:
        before(mod, stage, part)
    code, lines = judged(stage, part, mod=mod)
    monkeypatch.undo()
    return code, lines


def test_ew_judge_every_clause_has_a_case_and_a_mark():
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        text = fh.read()
    marks = sorted(x.rsplit("# clause: ", 1)[1] for x in text.split("\n") if x.rstrip().endswith(tuple(
        "  # clause: " + c for c in CASES)))
    assert marks == sorted(CASES)
    assert set(PATHS) < set(CASES)


def test_ew_judge_control_a_mark_not_found_once_is_plant_does_not_apply(tmp_path):
    with pytest.raises(pytest.fail.Exception, match="PLANT-DOES-NOT-APPLY"):
        without("no-such-clause", tmp_path)
    assert os.listdir(str(tmp_path)) == [], "no copy is written"


@pytest.mark.parametrize("clause", sorted(CASES))
def test_control_comparison_rules__ew_judge_each_clause_alone_fails_the_verdict_by_its_own_line(clause, monkeypatch):
    """Before the judge runs, the part as it will see it takes none of the judge's paths for a part it cannot read but
    the case's own; then the verdict FAILs by the case's line and no other."""
    def before(mod, stage, part):
        taken = paths_taken(mod, stage, part)
        print("EW judge, the case %s: the paths its part takes before the judge runs: %s" % (clause, sorted(taken)))
        assert taken == set(PATHS) & {clause}, taken
    code, lines = run_case(sys.modules[__name__], clause, monkeypatch, before)
    got = failing(lines)
    stage = CASES[clause][0]
    print("EW judge, the clause %s alone: %s | %s" % (clause, got, lines[-1]))
    assert code == 1 and lines[-1] == "== %s SOFTWARE VERDICT: FAIL" % stage.upper()
    assert len(got) == 1 and got[0].startswith(CASES[clause][2]) and ALSO.get(clause, "") in got[0], got


@pytest.mark.parametrize("clause", sorted(CASES))
def test_control_comparison_rules__ew_judge_with_one_clause_taken_out_its_case_passes_unseen_and_every_other_is_caught(
        clause, monkeypatch, tmp_path):
    mod = without(clause, tmp_path)
    seen = {}
    for case in sorted(CASES):
        code, lines = run_case(mod, case, monkeypatch)
        seen[case] = (code, failing(lines))
    print("EW judge without the clause %s: %s" % (clause, dict((k, v[0]) for k, v in seen.items())))
    printed = seen[clause][1]
    assert seen[clause][0] == 0, "its own case passes: the fault the clause is there for"
    if clause in PATHS:                 # a path's line is still printed, and decides nothing
        assert len(printed) == 1 and printed[0].startswith(CASES[clause][2]), printed
    else:
        assert printed == [], printed
    for case in sorted(CASES):
        if case != clause:
            assert seen[case][0] == 1 and len(seen[case][1]) == 1 and seen[case][1][0].startswith(CASES[case][2])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
