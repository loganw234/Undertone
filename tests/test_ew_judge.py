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
import json
import os
import sys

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
    """{(model, g): d}: each entry's deflection in the colour, from its own coefficients and the pulse as added."""
    injected = list(W2.K.facts()["injected"])
    return dict(((e["model"], e["g"]), SC.deflection(e["coefficients"], injected, COLOUR)) for e in part["entries"])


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
    named = r[("whitening", W2.NAMED_T)]
    zero = r[("reset", W2.NAMED_T)]
    g = named["gain"]
    held = dict.fromkeys(("V1", "V2", "V3", "V4", "V5"), True)
    held["V1"] = not why  # clause: instruments
    held["V2"] = w["reaches"] is not None and w["reaches"]["inside"]  # clause: whitened
    held["V3"] = g is not None and g["z_zero"] > GAIN_Z  # clause: gains
    held["V4"] = named["reaches"] is not None and named["reaches"]["inside"]  # clause: reaches
    held["V5"] = zero["reaches"] is not None and not zero["reaches"]["inside"]  # clause: power
    rests = {"V1": "the instruments hold" if not why else "; ".join(why),
             "V2": KJ.said(w["reaches"], w["reaches_refused"]), "V3": "gain " + KJ.gained(g),
             "V4": KJ.said(named["reaches"], named["reaches_refused"]),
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
        out("  the learners' sets at u_t, both orders, each against its own d in the colour (V6, reported):")
        for t in W2.CURVE + (W2.NAMED_T,):
            for model in W2.MODELS:
                e, x = W2.find(part, model, t), r[(model, t)]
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
            x = r[(e["model"], e["g"])]
            out("  THE REPORTED MODEL, named before the run: the whitening learner's set at t = %d, order %s: found %d "
                "of %d, %.5f; d %.6f in the colour" % (e["g"], e["order"], e["found"], part["n"], x["measured"],
                                                         x["d"]))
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
        missing = [key for key in W1.E1F.NEEDED + ("order0", "law", "order0_equals_trainer") if key not in part]
        if missing:
            ok = False  # clause: e1w-missing
            out("  part %s: it has no %s; nothing of it is read" % (part.get("name"), ", ".join(missing)))
            continue
        r = e1w_result(part)
        e1_held = bool(part["flags"] == 0 and part["scores_identical_to_stats"]
                       and part["core_equals_baseline_on_first_trials"] and r["own"] is not None and r["own"]["inside"]
                       and r["baseline"] is not None and r["baseline"]["inside"])
        why = W1.instruments(part)
        v1 = v2 = True
        v1 = e1_held and not why  # clause: e1w-instruments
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


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
