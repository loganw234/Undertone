"""Stage E2's noise-colour form, judged (round 9, parcel E2K; docs/model/e2k.md, "The verdict, and the try's findings").

    python tests/test_e2k_judge.py --judge e2k-part.json              the full run's part, the lead's
    python tests/test_e2k_judge.py --judge-short e2k-short-part.json  the short form's part

A part (`tests/test_e2k_drift.py`'s `evaluate`) holds counts, thresholds, pair counts and coefficients. This file works
each entry's figure in the colour from its coefficients, by the statistics' authority (parcel STW's `stats/coloured.py`,
its ruled signatures: `Colour`, `NAMED`, `deflection`, `check_whitened`), and judges.

THE VERDICT, PASS or FAIL, is the instruments' alone (the lead's ruling, 07:48). It needs every one of:
  - the part is the stated experiment (`not_as_stated`) and its instruments hold (`instruments`);
  - every entry but the whitened filter INSIDE its own coloured figure: `stats.tolerance.check_efficiency` at the
    entry's own deflection in the colour, at pfa_effective = (k + 1) / (m + 1), with m given;
  - the whitened filter INSIDE its own figure through `stats.coloured.check_whitened`, the frozen model's d its
    rival: the same check at the same figure, refused when it cannot tell the claim from the rival.
Each clause has a case that fails it alone, and a control that takes it out of a copy of this file and finds its case
passing (the tests at the end; STW's cba8628 is the pattern). Three more paths print FAIL, each a part the judge cannot
read: a part without one entry for every model and set; figures that cannot be worked (StatRefusal, KeyError or
TypeError); and the reported model refused by `D.report` (rule 5). Each has a case and a control in the same table,
marked as the clauses are (the lead's message of 11:32): a stated part with a zero set reaches the second; the first
and the third each stand in for one call of the judge's, since no stated part reaches them.
THE TRY'S FINDINGS, each printed HELD or NOT HELD with its z, none of them in the verdict (the page's table):
  T1  the colour is there: the whitened filter gains over the frozen model by more than 4 paired standard errors;
  T2  both fall short of the whitened filter: the named model OUTSIDE, below the whitened filter's figure;
  T3  W4's "gains nothing beyond chance": the named model's gain over the frozen model is not more than 4 paired
      standard errors above zero;
  T4  the named model against its prediction: its found fraction beside the draws' P10 to P90, reported, and HELD
      when it is between them.
A paired standard error is E2's (`test_e2l_drift.paired`, LRN-A's derivation, two measured thresholds).

WHAT IT TAKES ON TRUST: the counts, as E1's, E2's and E2F's judges do. WHAT IT CANNOT SEE: a colour near the named one
(docs/model/e2k.md, its limits); anything of the card, whose records the card's judge holds to the model's.
"""
import importlib.util
import json
import os
import sys
import types
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (ROOT, HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import pytest  # noqa: E402

from stats import coloured as SC  # noqa: E402
from stats import tolerance  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_e2k_drift as D  # noqa: E402

E2 = D.E2
GAIN_Z = 4.0                    # T1 and T3: a gain more than this many paired standard errors above zero
DRAWS = (0.1085, 0.1730)        # T4: the named set's figure over trainings, P10 and P90 (the page's row K15)
PREDICTED_NAMED = 0.135         # the prediction committed in the page before the full run (row K17)
COLOUR = SC.Colour(ar=(Fraction(D.LAW[0], D.LAW[2]), Fraction(D.LAW[1], D.LAW[2])),
                   sigma_w=Fraction(D.LAW[3], D.LAW[4]))


def figures(part):
    """{(model, g): d}: each entry's deflection in the colour, from its own coefficients and the pulse as added."""
    injected = list(D.facts()["injected"])
    return dict(((e["model"], e["g"]), SC.deflection(e["coefficients"], injected, COLOUR)) for e in part["entries"])


def checked(fn, *args):
    try:
        return fn(*args), None
    except StatRefusal as x:
        return None, x.name


def result(part):
    """What a part's numbers say, entry by entry, from the part alone and the colour."""
    n, m = part["n"], part["m"]
    d = figures(part)
    d_frozen, d_white = d[("frozen", None)], d[("whitened", None)]
    out = {}
    for e in part["entries"]:
        key = (e["model"], e["g"])
        pe = (e["k"] + 1) / (e["m"] + 1)
        r = {"measured": e["found"] / n, "pfa_effective": pe, "d": d[key]}
        r["own"], r["own_refused"] = checked(tolerance.check_efficiency, e["found"], n, pe, d[key], m)
        r["best"], r["best_refused"] = checked(tolerance.check_efficiency, e["found"], n, pe, d_white, m)
        r["gain"] = None if e["model"] == "frozen" else \
            E2.paired(e["pairs"].get("frozen"), n, m, d_frozen, d[key], pe)
        r["shortfall"] = None if e["model"] in ("frozen", "whitened") else \
            E2.paired(e["pairs"].get("whitened"), n, m, d_white, d[key], pe)
        if e["model"] == "whitened":
            r["whitened"], r["whitened_refused"] = checked(SC.check_whitened, e["found"], n, pe, d_white, d_frozen, m)
        out[key] = r
    return out


def holds(part, r):
    """The verdict's conditions on one part but 'the part is the stated experiment', one clause each: the instruments;
    every entry but the whitened filter INSIDE its own figure, and not refused; the whitened filter INSIDE its own
    figure through check_whitened, and not refused. (check_whitened is check_efficiency at its own figure with the
    refusal added, so the whitened filter is judged there alone.) A list of reasons, empty when held."""
    reasons = list(D.instruments(part))  # clause: instruments
    for (model, g), x in sorted(r.items(), key=lambda kv: str(kv[0])):
        if model == "whitened":
            continue
        if x["own"] is None:
            reasons.append("%s g=%s: its own figure REFUSED by the statistics, %s" % (model, g, x["own_refused"]))  # clause: own-refused
        elif not x["own"]["inside"]:
            reasons.append("%s g=%s: OUTSIDE its own figure, %+.2f se" % (model, g, x["own"]["z_score"]))  # clause: own-outside
    w = r[("whitened", None)]
    if w["whitened"] is None:
        reasons.append("the whitened filter: check_whitened REFUSED, %s" % w["whitened_refused"])  # clause: whitened-refused
    elif not w["whitened"]["inside"]:
        reasons.append("the whitened filter: OUTSIDE its figure through check_whitened, %+.2f se" % w["whitened"]["z_score"])  # clause: whitened-outside
    return reasons


def gained(v):
    return "not compared" if v is None else "%+.5f, se %.5f, z %+.2f" % (v["gain"], v["se"], v["z_zero"])


def findings(part, r):
    """[(T, statement, held, what it rests on)]: the try's findings, none of them in the verdict."""
    named = r[(D.MODEL, D.NAMED[D.MODEL])]
    t1 = r[("whitened", None)]["gain"]
    g = named["gain"]
    b = named["best"]
    return [
        ("T1", "the colour is there: the whitened filter gains over the frozen model by more than %d paired standard "
               "errors" % GAIN_Z, t1 is not None and t1["z_zero"] > GAIN_Z, "gain " + gained(t1)),
        ("T2", "both fall short of the whitened filter: the named model OUTSIDE, below the whitened filter's figure",
         b is not None and not b["inside"] and b["deviation"] < 0,
         "REFUSED by the statistics, %s" % named["best_refused"] if b is None else
         "%.5f against %.5f, %+.2f se" % (b["measured"], b["expected"], b["z_score"])),
        ("T3", "W4's \"gains nothing beyond chance\": the named model's gain over the frozen model is not more than %d "
               "paired standard errors above zero" % GAIN_Z, g is not None and g["z_zero"] <= GAIN_Z, "gain " + gained(g)),
        ("T4", "the named model against its prediction: its found fraction within the draws' P10 to P90, %.4f to %.4f"
               % DRAWS, DRAWS[0] <= named["measured"] <= DRAWS[1],
         "%.5f; the prediction %.3f" % (named["measured"], PREDICTED_NAMED)),
    ]


def said(v, refused=None):
    return "REFUSED by the statistics (%s)" % refused if v is None else "%.4f %+.2f se %s" % (
        v["expected"], v["z_score"], "INSIDE" if v["inside"] else "OUTSIDE")


def judge(parts, parts_wanted=("full",), out=print):
    """Prints the judge's lines for the parts and returns 0 on PASS, 1 on FAIL."""
    reasons = D.not_as_stated(parts, parts_wanted)  # clause: as-stated
    ok = not reasons
    out("E2K in software, the fabric's reset learner in the colour: profile %s, white sigma %d/%d before the change, "
        "the law a1 %s, a2 %s, sigma_w %s from it; Pfa %.2f, amplitude %d/%d, pulse e0" % (
            D.PROFILE, D.WHITE[0], D.WHITE[1], COLOUR.ar[0], COLOUR.ar[1], COLOUR.sigma_w, D.PFA, D.AMPLITUDE[0],
            D.AMPLITUDE[1]))
    for part in parts:
        wanted = [("frozen", None), ("whitened", None)] + [(D.MODEL, g) for g in range(len(D.JUDGED))]
        if any(D.find(part, model, g) is None for model, g in wanted):
            ok = False  # clause: missing-entry
            out("  part %s: not every model and set has one entry; nothing of it is read" % part.get("name"))
            continue
        try:
            r = result(part)
        except (StatRefusal, KeyError, TypeError) as x:
            ok = False  # clause: unworkable
            out("  part %s: its figures could not be worked: %s" % (part.get("name"), x))
            continue
        why = holds(part, r)
        ok = ok and not why
        out("  part %s, seed %d: %d held-out injections of e0 from %d, %d signal-free reads, k %d" % (
            part["name"], part["seed"], part["n"], part["A"], part["m"], D.find(part, "frozen")["k"]))
        for model, label in (("frozen", "the frozen model"), ("whitened", "the whitened filter")):
            e, x = D.find(part, model), r[(model, None)]
            out("  %-19s d %.6f in the colour; found %d of %d (%.5f); against its own figure %s" % (
                label, x["d"], e["found"], part["n"], x["measured"], said(x["own"], x["own_refused"])))
        w = r[("whitened", None)]["whitened"]
        out("  the whitened filter through check_whitened, the frozen model its rival: %s" % (
            said(None, r[("whitened", None)]["whitened_refused"]) if w is None else
            "%s; the rival %.4f, the gap %.4f, the catch margin %.4f" % (said(w), w["rival"], w["gap"],
                                                                        w["catch_margin"])))
        out("  the reset learner's sets, g = labelled windows after the change / 256:")
        for g in range(len(D.JUDGED)):
            e, x = D.find(part, D.MODEL, g), r[(D.MODEL, g)]
            out("    g %d, made at %d: d %.6f; found %d (%.5f), own %s; over the frozen model %s; against the whitened "
                "filter %s" % (g, e["u"], x["d"], e["found"], x["measured"], said(x["own"], x["own_refused"]),
                               gained(x["gain"]), gained(x["shortfall"])))
        try:
            e = D.report(part)
            x = r[(e["model"], e["g"])]
            out("  THE REPORTED MODEL, named before the run: the reset learner's set at g = %d: found %d of %d, %.5f; "
                "d %.6f in the colour" % (e["g"], e["found"], part["n"], x["measured"], x["d"]))
        except LearnRefusal as err:
            ok = False  # clause: report-refused
            out("  THE REPORTED MODEL: refused, %s" % err)
        for reason in why:
            out("  the verdict's condition not met: %s" % reason)
        for t, statement, held, rests in findings(part, r):
            out("  %s %s: %s (%s)" % (t, "HELD" if held else "NOT HELD", statement, rests))
    out("  the parts against the experiment as stated: %s" % ("as stated" if not reasons else "NOT AS STATED"))
    for reason in reasons:
        out("    " + reason)
    out("== E2K SOFTWARE VERDICT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def judge_parts(paths, parts_wanted=("full",), out=print):
    parts = []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            parts.append(json.load(fh))
    return judge(parts, parts_wanted, out)


def main(argv):
    if "--judge" in argv:
        return judge_parts(argv[argv.index("--judge") + 1:])
    if "--judge-short" in argv:
        return judge_parts(argv[argv.index("--judge-short") + 1:], ("short",))
    print(__doc__)
    return 2


# ------------------------------------------------------------ the gate's short form, judged

def short_part():
    """A copy of the session's short-form part, as a file would hold it."""
    _got, part = D.short()
    return json.loads(json.dumps(part))


def judged(part, wanted=("short",)):
    lines = []
    code = judge([part], wanted, out=lines.append)
    return code, lines


def test_e2k_judge_the_colour_is_the_named_one_of_the_statistics():
    assert SC.NAMED.colour == COLOUR
    assert (SC.NAMED.white_sigma, SC.NAMED.amplitude, SC.NAMED.pulse, SC.NAMED.taps, SC.NAMED.pfa,
            SC.NAMED.profile) == (Fraction(D.WHITE[0], D.WHITE[1]), Fraction(D.AMPLITUDE[0], D.AMPLITUDE[1]), "e0",
                                  D.TAPS, D.PFA, D.PROFILE)


def test_e2k_judge_the_short_form_is_judged_and_every_finding_printed():
    code, lines = judged(short_part())
    print("\n".join(lines))
    assert "  the parts against the experiment as stated: as stated" in lines
    assert [x.split()[0] for x in lines if x.startswith(("  T1 ", "  T2 ", "  T3 ", "  T4 "))] == ["T1", "T2", "T3", "T4"]
    assert lines[-1] == "== E2K SOFTWARE VERDICT: %s" % ("PASS" if code == 0 else "FAIL")


# ------------------------------------------------------------ each clause of the verdict, alone and taken out

def move_found(part, model, g, by):
    """An entry's found count moved by `by`, and every pair's counts with it so that they still add up: the part stays
    the stated experiment, and only the entry's own figure can see the fault."""
    e = D.find(part, model, g)
    e["found"] += by
    for ref, counts in e["pairs"].items():         # e is the pair's other: e.found = ref.found - ref_only + other_only
        counts["other_only"] += by
    for other in part["entries"]:                   # e is the pair's ref: other.found = e.found - ref_only + other_only
        if other is not e and model in other["pairs"]:
            other["pairs"][model]["ref_only"] += by
    assert all(v >= 0 for x in part["entries"] for c in x["pairs"].values() for k, v in c.items() if k != "refused")
    assert D.not_as_stated([part], ("short",)) == [], "the moved part is still the stated experiment"
    return part


def shimmed(module, **over):
    """A stand-in for a module: every name the module has, with `over` in place of its own."""
    ns = types.SimpleNamespace(**dict((k, getattr(module, k)) for k in dir(module) if not k.startswith("__")))
    for k, v in over.items():
        setattr(ns, k, v)
    return ns


def refuse_frozen(mod, part, monkeypatch):
    d_frozen = mod.figures(part)[("frozen", None)]
    real = tolerance.check_efficiency

    def check(found, n, pfa, d, m=None, z=tolerance.Z_GATE):
        if d == d_frozen:
            raise StatRefusal("TOLERANCE_UNDEFINED", "the case's: the frozen model's own figure refused")
        return real(found, n, pfa, d, m, z)
    monkeypatch.setattr(mod, "tolerance", shimmed(tolerance, check_efficiency=check))
    return part


def refuse_whitened(mod, part, monkeypatch):
    def check(*args, **kwargs):
        raise StatRefusal("TOLERANCE_UNDEFINED", "the case's: check_whitened refused")
    monkeypatch.setattr(mod, "SC", shimmed(SC, check_whitened=check))
    return part


def flagged(part):
    part["flags"] = 1
    return part


def named_coefficients_moved(part):
    e = D.find(part, D.MODEL, D.NAMED[D.MODEL])
    e["coefficients"] = [c + 1 for c in e["coefficients"]]
    return part


def entry_missing(mod, part, monkeypatch):
    """The part as the judge's own lookup sees it with one entry gone: `find`, as the judge calls it, answers None for
    the reset learner at g = 0 and finds every other entry as the tree's does. A part that carried no such entry would
    also be NOT AS STATED (`not_as_stated` names its entries), so the case stands in for the judge's lookup alone; the
    plan, the statistics and `D.report` see the whole part."""
    real = D.find                                   # bound now: the stand-in replaces this file's own D too

    def find(p, model, g=None):
        return None if (model, g) == (D.MODEL, 0) else real(p, model, g)
    monkeypatch.setattr(mod, "D", shimmed(D, find=find))
    return part


def zero_set(mod, part, monkeypatch):
    """The reset learner's set at g = 0 with every coefficient zero, carried with its own blob hash. Nothing is stood
    in: the part is still the stated experiment, since the judge holds a set's coefficients to their own hash and not
    to the learner, and the statistics refuse its figure, ZERO_SET."""
    e = D.find(part, D.MODEL, 0)
    e["coefficients"] = [0] * len(e["coefficients"])
    e["blob_sha256"] = D.weights.unpack(D.weights.pack(D.PROFILE, [{0: tuple(e["coefficients"])}], (1,),
                                                       D.C.RECTIFIERS["pass"], 1, 0))["sha256"]
    assert D.not_as_stated([part], ("short",)) == [], "the part with the zero set is still the stated experiment"
    assert D.instruments(part) == [], "and its instruments hold"
    return part


def report_other(mod, part, monkeypatch):
    """`D.report`, as the judge calls it, asked for the reset learner at g = 0 and not the named g = 8: `D.report`'s own
    refusal, NOT_THE_NAMED_MODEL. A part that passed the entry check has the named entry, and `D.report` refuses only
    another model or a missing entry, so no part reaches this path; the case stands in for the judge's call alone."""
    real, model_name = D.report, D.MODEL           # bound now: the stand-in replaces this file's own D too

    def report(p, model=model_name, g=None):
        return real(p, model, 0)
    monkeypatch.setattr(mod, "D", shimmed(D, report=report))
    return part


PATHS = ("missing-entry", "report-refused", "unworkable")     # the judge's paths for a part it cannot read


def paths_taken(mod, part):
    """Which of the three paths the judge `mod` would take for this part: each path's condition as the judge writes
    it, the entries found by its lookup, its figures worked, and its reported model given by `D.report`."""
    taken = set()
    wanted = [("frozen", None), ("whitened", None)] + [(D.MODEL, g) for g in range(len(D.JUDGED))]
    if any(mod.D.find(part, model, g) is None for model, g in wanted):
        taken.add("missing-entry")
    try:
        mod.result(part)
    except (StatRefusal, KeyError, TypeError):
        taken.add("unworkable")
    try:
        mod.D.report(part)
    except LearnRefusal:
        taken.add("report-refused")
    return taken


# Each clause of the verdict and each of the three paths, the case that fails it alone, and the one line by which the
# judge says so. The moves: reset g=0 250 up is +5.71 se of its own figure; the whitened filter 500 down is -6.45 se of
# its own (2026-12-07 10:24); each within its pairs' counts. The two refusals cannot be reached by a stated part (its
# sizes are fixed), so each case stands the statistics in for one call. Of the three paths, the zero set is a stated
# part; the missing entry and the reported model refused stand in for one call of the judge's each.
CASES = {
    "instruments": (lambda mod, part, mp: flagged(part),
                    "  the verdict's condition not met: a record carries flags 1"),
    "own-refused": (refuse_frozen,
                    "  the verdict's condition not met: frozen g=None: its own figure REFUSED by the statistics, "
                    "TOLERANCE_UNDEFINED"),
    "own-outside": (lambda mod, part, mp: move_found(part, D.MODEL, 0, 250),
                    "  the verdict's condition not met: reset g=0: OUTSIDE its own figure, +"),
    "whitened-refused": (refuse_whitened,
                         "  the verdict's condition not met: the whitened filter: check_whitened REFUSED, "
                         "TOLERANCE_UNDEFINED"),
    "whitened-outside": (lambda mod, part, mp: move_found(part, "whitened", None, -500),
                         "  the verdict's condition not met: the whitened filter: OUTSIDE its figure through "
                         "check_whitened, -"),
    "as-stated": (lambda mod, part, mp: named_coefficients_moved(part),
                  "  the parts against the experiment as stated: NOT AS STATED"),
    "missing-entry": (entry_missing,
                      "  part short: not every model and set has one entry; nothing of it is read"),
    "unworkable": (zero_set,
                   "  part short: its figures could not be worked: ZERO_SET: every coefficient is zero"),
    "report-refused": (report_other,
                       "  THE REPORTED MODEL: refused, NOT_THE_NAMED_MODEL: reset at g = 0 was asked for; the model "
                       "named before the run is {'reset': 8}"),
}
TAKEN_OUT = {"instruments": "reasons = []", "as-stated": "reasons = []"}      # the others' lines become "pass"


def failing(lines):
    """The judge's lines that fail the verdict: each unmet condition, the parts not as stated, and each of the three
    paths for a part it cannot read."""
    return [x for x in lines if "condition not met" in x or x.endswith(": NOT AS STATED")
            or x.endswith(": not every model and set has one entry; nothing of it is read")
            or ": its figures could not be worked: " in x or x.startswith("  THE REPORTED MODEL: refused")]


def without(clause, folder):
    """A copy of this file in `folder` with one clause taken out: the line that carries its mark replaced by a
    statement that drops it, the rest as it is, loaded as a module of its own (STW's cba8628). A mark not found
    exactly once is refused, PLANT-DOES-NOT-APPLY: the copy would not be the fault named. The copy's own lines put
    its folder on the import path; the path is put back as it was once the copy is loaded."""
    mark = "  # clause: " + clause
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    at = [i for i, x in enumerate(lines) if x.endswith(mark)]
    if len(at) != 1:
        pytest.fail("PLANT-DOES-NOT-APPLY: the mark %r ends %d line(s) of tests/test_e2k_judge.py, not one"
                    % (mark.strip(), len(at)))
    text = lines[at[0]]
    lines[at[0]] = text[:len(text) - len(text.lstrip())] + TAKEN_OUT.get(clause, "pass")
    name = "e2k_judge_without_" + clause.replace("-", "_")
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
    make, _want = CASES[case]
    part = make(mod, short_part(), monkeypatch)
    if before is not None:
        before(mod, part)
    lines = []
    code = mod.judge([part], ("short",), out=lines.append)
    monkeypatch.undo()
    return code, lines


def test_e2k_judge_every_clause_has_a_case_and_a_mark():
    with open(os.path.abspath(__file__), encoding="utf-8") as fh:
        text = fh.read()
    marks = sorted(x.rsplit("# clause: ", 1)[1] for x in text.split("\n") if x.rstrip().endswith(tuple(
        "  # clause: " + c for c in CASES)))
    assert marks == sorted(CASES)
    assert set(PATHS) < set(CASES)


def test_e2k_judge_control_a_mark_not_found_once_is_plant_does_not_apply(tmp_path):
    with pytest.raises(pytest.fail.Exception, match="PLANT-DOES-NOT-APPLY"):
        without("no-such-clause", tmp_path)
    assert os.listdir(str(tmp_path)) == [], "no copy is written"


@pytest.mark.parametrize("clause", sorted(CASES))
def test_e2k_judge_control_each_clause_alone_fails_the_verdict_by_its_own_line(clause, monkeypatch):
    """Before the judge runs, the part as it will see it takes none of the three paths for a part it cannot read but
    the case's own; then the verdict FAILs by the case's line and no other."""
    def before(mod, part):
        taken = paths_taken(mod, part)
        print("E2K judge, the case %s: the paths its part takes before the judge runs: %s" % (clause, sorted(taken)))
        assert taken == set(PATHS) & {clause}, taken
    code, lines = run_case(sys.modules[__name__], clause, monkeypatch, before)
    got = failing(lines)
    print("E2K judge, the clause %s alone: %s | %s" % (clause, got, lines[-1]))
    assert code == 1 and lines[-1] == "== E2K SOFTWARE VERDICT: FAIL"
    assert len(got) == 1 and got[0].startswith(CASES[clause][1]), got


@pytest.mark.parametrize("clause", sorted(CASES))
def test_e2k_judge_control_with_one_clause_taken_out_its_case_passes_unseen_and_every_other_is_caught(clause,
                                                                                                    monkeypatch,
                                                                                                    tmp_path):
    mod = without(clause, tmp_path)
    seen = {}
    for case in sorted(CASES):
        code, lines = run_case(mod, case, monkeypatch)
        seen[case] = (code, failing(lines))
    print("E2K judge without the clause %s: %s" % (clause, dict((k, v[0]) for k, v in seen.items())))
    printed = [CASES[clause][1]] if clause in PATHS else []    # a path's line is still printed, and decides nothing
    assert seen[clause] == (0, printed), "its own case passes: the fault the clause is there for"
    for case in sorted(CASES):
        if case != clause:
            assert seen[case][0] == 1 and len(seen[case][1]) == 1 and seen[case][1][0].startswith(CASES[case][1])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
