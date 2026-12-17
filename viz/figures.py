"""The figures, one function each, and the registry `FIGURES`.

A figure function takes a `viz.records.Reader` rooted at a tree and returns the
SVG text. Every number it draws is read from a committed record through that
reader, or is `stats/`' formula evaluated at parameters read from a record,
rounded to 9 significant digits (`viz.svg.worked`: libm differs by platform). No
figure types a number that a record holds. What is typed is presentation: the
pixel layout, the colours, the theory curve's sampling step (`CURVE_STEP`), and
the words.

To add a figure: write a function here, add a line to `FIGURES`, run
`python -m viz`, and commit the figure with the record (docs/figures/README.md,
"Adding a figure").
"""
import math
import re
from fractions import Fraction

from stats import coloured
from stats.theory import deflection, pd_matched
from stats.tolerance import tolerance

from viz.errors import VizRefusal
from viz.records import field, fraction_pair
from viz.svg import (SERIES, Figure, CategoryAxis, LinearAxis, Log10Axis, Panel, Ratio, worked)

CURVE_STEP = Fraction(1, 100)   # the D8 curve is sampled at every hundredth of the amplitude
PLOT_LEFT = 84
PLOT_WIDTH = 440
LEGEND_X = PLOT_LEFT + PLOT_WIDTH + 24
WIDTH = 820

E0_SOFTWARE = "vectors/e0c/round1"
E0_CARD = "docs/studies/e0-card/card-e0.json"
E1_FOLDER = "docs/studies/e1"
E2_PART = "docs/studies/e2/e2-part.json"
E2_JUDGE = "docs/studies/e2/judge-output.txt"
TIMED = "docs/studies/e0-card/timed.json"


def agree(rows, key, what):
    """The one value `key` takes across rows, or VIZ-RECORD-PAIR."""
    values = []
    for where, row in rows:
        v = row[key]
        if v not in values:
            values.append(v)
    if len(values) != 1:
        raise VizRefusal("VIZ-RECORD-PAIR", "%s disagree on %s: %r" % (what, key, values))
    return values[0]


def sigma_text(sigma):
    return "%d/%d" % sigma


# ---------------------------------------------------------------- stage E0


def _e0_part(part, where):
    return {
        "where": where,
        "amplitude": fraction_pair(part, "amplitude", where),
        "n": field(part, "n", "int", where),
        "found": field(part, "found", "int", where),
        "d": field(part, "d", "number", where),
        "pfa": field(part, "pfa", "number", where),
        "sigma": fraction_pair(part, "sigma", where),
        "expected": field(part, "expected", "number", where),
        "profile": field(part, "profile", "str", where),
    }


PAIRED = ("n", "d", "pfa", "sigma", "expected", "profile")


def e0_efficiency(r):
    soft = [_e0_part(r.json(rel), rel) for rel in r.glob(E0_SOFTWARE, r"part(\d+)\.json")]
    card_rec = r.json(E0_CARD)
    card_parts = field(card_rec, "parts", "list", E0_CARD)
    card = [_e0_part(p, "%s parts[%d]" % (E0_CARD, i)) for i, p in enumerate(card_parts)]
    pulses = r.pulses()
    if "e0" not in pulses:
        raise VizRefusal("VIZ-RECORD-FIELD", "PULSES has no e0")
    e0 = pulses["e0"]

    pairs = []
    for s in soft:
        mates = [c for c in card if c["amplitude"] == s["amplitude"]]
        if len(mates) != 1:
            raise VizRefusal("VIZ-RECORD-PAIR", "%s: %d card parts at amplitude %d/%d, not 1"
                             % (s["where"], len(mates), s["amplitude"][0], s["amplitude"][1]))
        c = mates[0]
        for key in PAIRED:
            if c[key] != s[key]:
                raise VizRefusal("VIZ-RECORD-PAIR", "%s and %s differ in %s: %r and %r"
                                 % (s["where"], c["where"], key, s[key], c[key]))
        pairs.append((s, c))
    if len(card) != len(soft):
        raise VizRefusal("VIZ-RECORD-PAIR", "%d card parts and %d software parts" % (len(card), len(soft)))
    rows = [(s["where"], s) for s in soft]
    sigma = agree(rows, "sigma", "the E0 parts")
    pfa = agree(rows, "pfa", "the E0 parts")
    profile = agree(rows, "profile", "the E0 parts")
    sigma_f = sigma[0] / sigma[1]

    amps = [Ratio(*s["amplitude"]) for s, _ in pairs]
    top = max(Fraction(*s["amplitude"]) for s, _ in pairs)
    steps = math.ceil(top / CURVE_STEP)
    curve = []
    for k in range(steps + 1):
        a = k * CURVE_STEP
        d = deflection(e0, [float(a) * x for x in e0], sigma_f)
        curve.append((float(a), worked(pd_matched(pfa, d))))
    judged = [tolerance(s["pfa"], s["d"], s["n"]) for s, _ in pairs]
    tols = [worked(t["tolerance"]) for t in judged]
    z = agree([("stats.tolerance", t) for t in judged], "z", "the tolerances")
    soft_off = [float(Ratio(s["found"], s["n"])) - s["expected"] for s, _ in pairs]
    card_off = [float(Ratio(c["found"], c["n"])) - c["expected"] for _, c in pairs]
    diffs = [c["found"] - s["found"] for s, c in pairs]

    yvals = [Ratio(s["found"], s["n"]) for s, _ in pairs] + [Ratio(c["found"], c["n"]) for _, c in pairs]
    yvals += [y for _, y in curve]
    fig = Figure("e0-efficiency", "Stage E0: efficiency against amplitude, software and card",
                 ["The matched filter for e0; profile %s, sigma %s, Pfa %s; each point one part of %s injections"
                  % (profile, sigma_text(sigma), repr(pfa), ", ".join(sorted(set(str(s["n"]) for s, _ in pairs)))),
                  "Authority: stats/ (D8 and its tolerance) for the top two panels; the reference model for the",
                  "lowest, card found less software found at each amplitude (counts, not words)"],
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = LinearAxis("amplitude (of the definition's e0)", amps)
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 260, xaxis,
                               LinearAxis("efficiency (found / injections)", yvals)))
    resid = fig.add_panel(Panel("residual", PLOT_LEFT, top_px + 260 + 58, PLOT_WIDTH, 130, xaxis,
                                LinearAxis("efficiency - D8", soft_off + card_off + tols + [-t for t in tols])))
    strip = fig.add_panel(Panel("strip", PLOT_LEFT, top_px + 260 + 58 + 130 + 58, PLOT_WIDTH, 70, xaxis,
                                LinearAxis("card - software", diffs)))

    main.line("d8-curve", curve, SERIES["green"])
    for s, c in pairs:
        main.point("software", Ratio(*s["amplitude"]), Ratio(s["found"], s["n"]), SERIES["blue"],
                   shape="circle", filled=True, size=3.5)
        main.point("card", Ratio(*c["amplitude"]), Ratio(c["found"], c["n"]), SERIES["orange"],
                   shape="square", filled=False, size=6.5)
    for (s, c), tol, so, co in zip(pairs, tols, soft_off, card_off):
        a = Ratio(*s["amplitude"])
        resid.errorbar("d8-tolerance", a, -tol, tol, SERIES["green"])
        resid.point("software-offset", a, so, SERIES["blue"], shape="circle", filled=True, size=3.5,
                    extra={"data-expected": repr(s["expected"])})
        resid.point("card-offset", a, co, SERIES["orange"], shape="square", filled=False, size=6.5,
                    extra={"data-expected": repr(c["expected"])})
    for (s, c), dv in zip(pairs, diffs):
        strip.point("card-minus-software", Ratio(*s["amplitude"]), dv, SERIES["orange"], shape="diamond",
                    filled=True, size=4.0)

    fig.legend("line", SERIES["green"], "D8: stats.theory.pd_matched")
    fig.legend("marker", SERIES["blue"], "software, round 1", shape="circle")
    fig.legend("marker", SERIES["orange"], "card, round 4", shape="square", filled=False)
    fig.legend("errorbar", SERIES["green"], "D8's tolerance about 0, %g se" % z)
    fig.legend("marker", SERIES["orange"], "lowest: card less software", shape="diamond")
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


# ---------------------------------------------------------------- stage E1


def _e1_part(part, where):
    return {
        "where": where,
        "labelled_windows": field(part, "labelled_windows", "int", where),
        "n": field(part, "n", "int", where),
        "m": field(part, "m", "int", where),
        "k": field(part, "k", "int", where),
        "found": field(part, "found", "int", where),
        "base_found": field(part, "base_found", "int", where),
        "d_learned": field(part, "d_learned", "number", where),
        "d_matched": field(part, "d_matched", "number", where),
        "pfa": field(part, "pfa", "number", where),
        "sigma": fraction_pair(part, "sigma", where),
        "profile": field(part, "profile", "str", where),
    }


def e1_learning(r):
    parts = [_e1_part(r.json(rel), rel) for rel in r.glob(E1_FOLDER, r"c(\d+)\.json")]
    rows = [(p["where"], p) for p in parts]
    pfa = agree(rows, "pfa", "the E1 parts")
    d_matched = agree(rows, "d_matched", "the E1 parts")
    n = agree(rows, "n", "the E1 parts")
    m = agree(rows, "m", "the E1 parts")
    k = agree(rows, "k", "the E1 parts")
    sigma = agree(rows, "sigma", "the E1 parts")
    profile = agree(rows, "profile", "the E1 parts")
    # Each part's threshold was measured from m signal-free scores, k of them above it. Its
    # false-alarm probability is then stats.recovery.threshold_from_scores's pfa_effective,
    # (k + 1) / (m + 1), which is what E1's judge hands D8 and the tolerance; not the target pfa.
    pfa_effective = (k + 1) / (m + 1)
    e0_figure = worked(pd_matched(pfa_effective, d_matched))
    judged = tolerance(pfa_effective, d_matched, n, m)
    tol = worked(judged["tolerance"])
    own = [worked(pd_matched(pfa_effective, p["d_learned"])) for p in parts]

    yvals = [Ratio(p["found"], p["n"]) for p in parts] + [Ratio(p["base_found"], p["n"]) for p in parts]
    yvals += own + [e0_figure - tol, e0_figure + tol]
    fig = Figure("e1-learning", "Stage E1: the learner's efficiency against labelled windows",
                 ["Each point one part, its own seed, scored on %d held-out injections at its own threshold"
                  % n,
                  "measured from m = %d signal-free scores, k = %d; profile %s, sigma %s, target Pfa %s"
                  % (m, k, profile, sigma_text(sigma), repr(pfa)),
                  "D8 and its tolerance at the threshold's Pfa, (k + 1) / (m + 1), with the threshold's own term.",
                  "Authority: stats/. Software only."],
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = Log10Axis("labelled windows the learner was given (log scale)",
                      [p["labelled_windows"] for p in parts])
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 320, xaxis,
                               LinearAxis("efficiency (found / injections)", yvals)))
    main.hband("e0-tolerance", e0_figure - tol, e0_figure + tol, SERIES["green"])
    main.hline("e0-figure", e0_figure, SERIES["green"], dash="dashed")
    main.line("learned-line", [(p["labelled_windows"], Ratio(p["found"], p["n"])) for p in parts],
              SERIES["blue"], width=1.0)
    for p, o in zip(parts, own):
        main.point("own-d8", p["labelled_windows"], o, SERIES["purple"], shape="diamond", filled=False,
                   size=4.5)
        main.point("matched", p["labelled_windows"], Ratio(p["base_found"], p["n"]), SERIES["grey"],
                   shape="triangle", filled=True, size=3.5)
        main.point("learned", p["labelled_windows"], Ratio(p["found"], p["n"]), SERIES["blue"],
                   shape="circle", filled=True, size=3.5)
    fig.legend("marker", SERIES["blue"], "the learned filter", shape="circle")
    fig.legend("marker", SERIES["purple"], "D8 at that part's own d", shape="diamond", filled=False)
    fig.legend("marker", SERIES["grey"], "the matched filter, same part", shape="triangle")
    fig.legend("line", SERIES["green"], "E0's figure: D8 at the matched d", dash="dashed")
    fig.legend("band", SERIES["green"], "its tolerance, %g se (stats.tolerance)" % judged["z"])
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


# ---------------------------------------------------------------- stage E2


def _e2_entry(e, where):
    return {
        "where": where,
        "model": field(e, "model", "str", where),
        "g": e.get("g") if type(e) is dict else None,
        "found": field(e, "found", "int", where),
    }


def parse_e2_predictions(text):
    """({model: {g: (found, gain text, predicted text)}}, windows a step of g) from the judge's output.

    A section opens on a line "  the adaptive model, g = labelled windows after the
    change / <w>:" or the same of "the reset model", and holds lines of four spaces.
    Both headers must be in that shape and name one w, or VIZ-PARSE. Within a
    section, a line "    g ..." must be in the shape read, or VIZ-PARSE; a line
    "    one reading ..." is passed over; any other line of four spaces is refused.
    A line of two spaces ends the section.
    """
    out = {}
    per_g = set()
    section = None
    for number, line in enumerate(text.split("\n"), 1):
        if line.startswith("  the adaptive model,") or line.startswith("  the reset model,"):
            m = HEADER.fullmatch(line)
            if not m:
                raise VizRefusal("VIZ-PARSE", "%s line %d is not a section's header: %r" % (E2_JUDGE, number, line))
            section = m.group(1)
            per_g.add(int(m.group(2)))
        elif section and line.startswith("    "):
            if line.startswith("    one reading"):
                continue
            m = SNAPSHOT.fullmatch(line)
            if not m:
                raise VizRefusal("VIZ-PARSE", "%s line %d is not a snapshot line: %r" % (E2_JUDGE, number, line))
            g = int(m.group(1))
            if g in out.setdefault(section, {}):
                raise VizRefusal("VIZ-PARSE", "%s line %d: g %d twice in the %s model" % (E2_JUDGE, number, g, section))
            out[section][g] = (int(m.group(2)), m.group(3), m.group(4))
        else:
            section = None
    for model in ("adaptive", "reset"):
        if not out.get(model):
            raise VizRefusal("VIZ-PARSE", "%s holds no snapshot line of the %s model" % (E2_JUDGE, model))
    if len(per_g) != 1:
        raise VizRefusal("VIZ-PARSE", "%s names %r labelled windows a step of g, not one figure"
                         % (E2_JUDGE, sorted(per_g)))
    return out, per_g.pop()


HEADER = re.compile(r"  the (adaptive|reset) model, g = labelled windows after the change / (\d+):")
SNAPSHOT = re.compile(
    r"    g (\d+) \( *\d+ windows\) blocks \d+-\d+: found (\d+) \(0\.\d+\), own .*; "
    r"gain over frozen ([+-]\d+\.\d+) se \d+\.\d+ \(z [+-]\d+\.\d+\); "
    r"predicted ([+-]\d+\.\d+) \([+-]\d+\.\d+ se\)")


def e2_recovery(r):
    part = r.json(E2_PART)
    judge = r.text(E2_JUDGE)
    n = field(part, "n", "int", E2_PART)
    pfa = field(part, "pfa", "number", E2_PART)
    profile = field(part, "profile", "str", E2_PART)
    sigma = fraction_pair(part, "sigma", E2_PART)
    raw = field(part, "entries", "list", E2_PART)
    entries = [_e2_entry(e, "%s entries[%d]" % (E2_PART, i)) for i, e in enumerate(raw)]

    def one(model):
        found = [e for e in entries if e["model"] == model]
        if len(found) != 1:
            raise VizRefusal("VIZ-RECORD-FIELD", "%s holds %d entries of model %r, not 1" % (E2_PART, len(found), model))
        return found[0]

    def curve(model):
        found = [e for e in entries if e["model"] == model]
        for e in found:
            if type(e["g"]) is not int:
                raise VizRefusal("VIZ-RECORD-FIELD", "%s field 'g' is %r, not int" % (e["where"], e["g"]))
        gs = [e["g"] for e in found]
        if not found or len(set(gs)) != len(gs):
            raise VizRefusal("VIZ-RECORD-FIELD", "%s: the %s model's g are %r" % (E2_PART, model, gs))
        return sorted(found, key=lambda e: e["g"])

    frozen, best = one("frozen"), one("e1")
    learners = {"adaptive": curve("adaptive"), "reset": curve("reset")}
    predicted, per_g = parse_e2_predictions(judge)
    for model, rows in learners.items():
        if sorted(predicted[model]) != [e["g"] for e in rows]:
            raise VizRefusal("VIZ-RECORD-PAIR", "the judge's %s snapshots are at g %r, the part's at %r"
                             % (model, sorted(predicted[model]), [e["g"] for e in rows]))
        for e in rows:
            if predicted[model][e["g"]][0] != e["found"]:
                raise VizRefusal("VIZ-RECORD-PAIR", "the judge's %s g %d found %d, the part's %d"
                                 % (model, e["g"], predicted[model][e["g"]][0], e["found"]))
    base = Ratio(frozen["found"], n)
    pred = {model: [(e["g"], float(base) + float(predicted[model][e["g"]][2]), predicted[model][e["g"]][2])
                    for e in rows] for model, rows in learners.items()}

    yvals = [base, Ratio(best["found"], n)]
    yvals += [Ratio(e["found"], n) for rows in learners.values() for e in rows]
    yvals += [y for rows in pred.values() for _, y, _ in rows]
    fig = Figure("e2-recovery", "Stage E2: recovery after the drift from e0 to e1",
                 ["Each point a snapshot after g x %d labelled windows of e1, all scored on the same %d" % (per_g, n),
                  "held-out injections of e1, each at its own threshold; profile %s, sigma %s, Pfa %s"
                  % (profile, sigma_text(sigma), repr(pfa)),
                  "Authority: stats/ (D8) for the efficiencies; the dashed predictions are E2L's first-order",
                  "derivation, printed by the judge, which is not stats/'. Software only."],
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = LinearAxis("g (labelled windows after the change / %d)" % per_g,
                       [e["g"] for rows in learners.values() for e in rows])
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 320, xaxis,
                               LinearAxis("efficiency (found / injections)", yvals)))
    main.hline("e1-filter", Ratio(best["found"], n), SERIES["green"], width=2.0)
    main.hline("frozen", base, SERIES["grey"], width=2.0)
    style = {"adaptive": (SERIES["blue"], "circle"), "reset": (SERIES["orange"], "square")}
    for model, rows in learners.items():
        colour, shape = style[model]
        main.line(model + "-predicted-line", [(g, y) for g, y, _ in pred[model]], colour, dash="dashed",
                  width=1.0)
        main.line(model + "-line", [(e["g"], Ratio(e["found"], n)) for e in rows], colour, width=1.0)
        for g, y, gain in pred[model]:
            main.point(model + "-predicted", g, y, colour, shape=shape, filled=False, size=3.0,
                       extra={"data-predicted-gain": gain, "data-base": "%d/%d" % (base.num, base.den)})
        for e in rows:
            main.point(model, e["g"], Ratio(e["found"], n), colour, shape=shape, filled=True,
                       size=3.5 if shape == "circle" else 3.0)
    fig.legend("marker", SERIES["blue"], "adaptive", shape="circle")
    fig.legend("marker", SERIES["orange"], "reset", shape="square")
    fig.legend("line", SERIES["blue"], "first-order prediction", dash="dashed")
    fig.legend("line", SERIES["green"], "the e1 filter")
    fig.legend("line", SERIES["grey"], "the frozen model (e0's filter)")
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


# ---------------------------------------------------------------- the card's timed runs

COLOUR_ORDER = ("blue", "orange", "green", "purple", "red", "teal", "grey", "brown", "pink", "olive")


def card_timed(r):
    rec = r.json(TIMED)
    gens = field(rec, "generations", "list", TIMED)
    frames = field(rec, "frames", "int", TIMED)
    trials = field(rec, "trials", "int", TIMED)
    rows = []
    keys = None
    for i, g in enumerate(gens):
        where = "%s generations[%d]" % (TIMED, i)
        number = field(g, "generation", "int", where)
        parts = field(g, "parts_ns", "dict", where)
        total = field(g, "sum_ns", "int", where)
        these = list(parts)
        if keys is None:
            keys = these
        if these != keys:
            raise VizRefusal("VIZ-RECORD-FIELD", "%s parts_ns has keys %r, not %r" % (where, these, keys))
        values = [field(parts, k, "int", where + " parts_ns") for k in keys]
        if sum(values) != total:
            raise VizRefusal("VIZ-RECORD-FIELD", "%s: its parts sum to %d ns, its sum_ns is %d"
                             % (where, sum(values), total))
        rows.append((number, values, total))
    if not rows:
        raise VizRefusal("VIZ-RECORD-FIELD", "%s holds no generation" % TIMED)
    if len(keys) > len(COLOUR_ORDER):
        raise VizRefusal("VIZ-RECORD-FIELD", "%d parts and %d colours" % (len(keys), len(COLOUR_ORDER)))
    rows.sort(key=lambda row: row[0])
    numbers = [row[0] for row in rows]
    if len(set(numbers)) != len(numbers):
        raise VizRefusal("VIZ-RECORD-FIELD", "%s: generation numbers %r" % (TIMED, numbers))

    fig = Figure("card-timed", "The card's timed generations: where the time goes",
                 ["One bar a generation: the device opened, weights loaded, %d frames run with %d injections,"
                  % (frames, trials),
                  "the records read back and scored, the device closed. Each part as the host timed it.",
                  "Authority: neither. A wall clock of one session of this host code on the U50."],
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = CategoryAxis("generation", numbers)
    yaxis = LinearAxis("time (ms)", [Ratio(total, 10 ** 6) for _, _, total in rows])
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 320, xaxis, yaxis))
    for slot, (number, values, total) in enumerate(rows):
        below = 0
        for k, v in zip(keys, values):
            main.bar(k, slot, Ratio(below, 10 ** 6), Ratio(below + v, 10 ** 6),
                     SERIES[COLOUR_ORDER[keys.index(k)]],
                     extra={"data-ns": str(v), "data-generation": str(number)})
            below += v
    for k in reversed(keys):
        fig.legend("bar", SERIES[COLOUR_ORDER[keys.index(k)]], k)
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


# ---------------------------------------------------------------- the pulses

def pulses(r):
    value = r.pulses()
    names = sorted(value)
    if len(names) > len(COLOUR_ORDER):
        raise VizRefusal("VIZ-RECORD-FIELD", "%d pulses and %d colours" % (len(names), len(COLOUR_ORDER)))
    lengths = sorted(set(len(value[k]) for k in names))
    fig = Figure("pulses", "The definition's pulses",
                 ["%s, %s samples, each oldest sample first (conventions.md, CV2)"
                  % (", ".join(names), " and ".join(str(n) for n in lengths)),
                  "Authority: the definition, spec/undertone.toml, through its generated copy spec/constants.py"],
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = LinearAxis("tap (sample offset from the truth index, frames)", [len(value[k]) - 1 for k in names],
                       most=8)
    yaxis = LinearAxis("sample value (integer)", [s for k in names for s in value[k]])
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 320, xaxis, yaxis))
    for i, k in enumerate(names):
        colour = SERIES[COLOUR_ORDER[i]]
        main.line(k + "-line", list(enumerate(value[k])), colour, width=1.5)
        for tap, s in enumerate(value[k]):
            main.point(k, tap, s, colour, shape="circle", filled=True, size=2.0)
        fig.legend("marker", colour, k, shape="circle")
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


# ---------------------------------------------------------------- the launch studies, D2 and D3

LAUNCH_STUDIES = (("D2", "docs/studies/d2/scored-output.txt"), ("D3", "docs/studies/d3/scored-output.txt"))
KINDS = (("launch", "launch windows"), ("wrong", "wrong windows, closing just before T0"),
         ("shifted", "windows an hour early"), ("control", "control windows, whole weeks away"))
KIND_COLOURS = ("blue", "orange", "purple", "grey")
BAR_WIDTH = 0.18                        # of a station's slot: four bars a slot
BAR_OFFSETS = (-0.3, -0.1, 0.1, 0.3)    # each bar's centre from its slot's centre, in slots
WINDOW_ROW = re.compile(r"\| (\d{4}-\d{3}) \| (CI\.[A-Z0-9]+) \| (launch|wrong|shifted|control) \| [^|]* \| "
                        r"[^|]* \| [^|]* \| (yes|no|-) \| [^|]*\|")
TEST_ROW = re.compile(r"\| (CI\.[A-Z0-9]+) \| (\d+\.\d) \| \d+ \| (\d+) of (\d+) \| (\d+) of (\d+) \| .*\|")
CONTROLS_ROW = re.compile(r"\| (CI\.[A-Z0-9]+) \| (\d+) of (\d+) \| [^|]+ \| (\d+) of (\d+) \| [^|]+ \| [^|]+ \|")


def parse_scored(text, rel):
    """(stations [(name, km text)], {(station, kind): (hits, windows with a record)}) from a study's output.

    The counts are the table "Every window", one row a window: its hit "yes" or "no", or "-" for no
    record, which is not counted. The station rows of the two summary tables are read too, the
    test's (launch and control) and the controls' (wrong and an hour early), and each count there
    must equal the windows' (VIZ-RECORD-PAIR). A row starting "| 20" or "| CI." in neither shape
    is refused, VIZ-PARSE. The stations are drawn in the test table's order.
    """
    stations, summary, counts = [], {}, {}
    for number, line in enumerate(text.split("\n"), 1):
        if line.startswith("| 20"):
            m = WINDOW_ROW.fullmatch(line)
            if not m:
                raise VizRefusal("VIZ-PARSE", "%s line %d is not a window row: %r" % (rel, number, line))
            hits, usable = counts.get((m.group(2), m.group(3)), (0, 0))
            if m.group(4) != "-":
                hits, usable = hits + (m.group(4) == "yes"), usable + 1
            counts[(m.group(2), m.group(3))] = (hits, usable)
        elif line.startswith("| CI."):
            t, c = TEST_ROW.fullmatch(line), CONTROLS_ROW.fullmatch(line)
            if t and not c:
                stations.append((t.group(1), t.group(2)))
                summary[(t.group(1), "launch")] = (int(t.group(3)), int(t.group(4)))
                summary[(t.group(1), "control")] = (int(t.group(5)), int(t.group(6)))
            elif c and not t:
                summary[(c.group(1), "wrong")] = (int(c.group(2)), int(c.group(3)))
                summary[(c.group(1), "shifted")] = (int(c.group(4)), int(c.group(5)))
            else:
                raise VizRefusal("VIZ-PARSE", "%s line %d is not a station row: %r" % (rel, number, line))
    if not stations:
        raise VizRefusal("VIZ-PARSE", "%s holds no station row" % rel)
    for station, _ in stations:
        for kind, _ in KINDS:
            if counts.get((station, kind)) != summary.get((station, kind)):
                raise VizRefusal("VIZ-RECORD-PAIR", "%s: %s's %s windows count %r, its summary %r"
                                 % (rel, station, kind, counts.get((station, kind)), summary.get((station, kind))))
    return stations, counts


def launch_windows(r):
    studies = [(name, rel, parse_scored(r.text(rel), rel)) for name, rel in LAUNCH_STUDIES]
    fig = Figure("launch-windows", "Studies D2 and D3: launch windows against control windows, by station",
                 ["The share of each kind of window with a record in which the study's frozen rule found a hit,",
                  "at each of its stations, nearest the pad first. Each bar carries its hits and its windows.",
                  "Authority: neither. Each study's own rule and Fisher's exact test; no detector was run."],
                 WIDTH)
    top = fig.top_of_plots()
    colours = [SERIES[c] for c in KIND_COLOURS]
    for i, (name, rel, (stations, counts)) in enumerate(studies):
        shares = []
        for station, _ in stations:
            for kind, _ in KINDS:
                hits, usable = counts[(station, kind)]
                if usable == 0:
                    raise VizRefusal("VIZ-RECORD-FIELD", "%s: %s has no %s window with a record"
                                     % (rel, station, kind))
                shares.append(Ratio(hits, usable))
        xaxis = CategoryAxis("%s: station (its distance from the pad)" % name,
                             ["%s (%s km)" % (s, km) for s, km in stations])
        panel = fig.add_panel(Panel(name.lower(), PLOT_LEFT, top + i * (220 + 64), PLOT_WIDTH, 220, xaxis,
                                    LinearAxis("share of windows that hit", shares)))
        for slot, (station, _) in enumerate(stations):
            for (kind, _), colour, offset in zip(KINDS, colours, BAR_OFFSETS):
                hits, usable = counts[(station, kind)]
                panel.bar(kind, slot, 0, Ratio(hits, usable), colour, offset=offset, width=BAR_WIDTH,
                          extra={"data-station": station, "data-hits": str(hits), "data-windows": str(usable)})
    for (kind, label), colour in zip(KINDS, colours):
        fig.legend("bar", colour, label)
    fig.source(r.log)
    return fig.render(LEGEND_X, top + 8)


# ---------------------------------------------------------------- stage E2W, the learner that whitens

E2W_PART = "docs/studies/e2w/ew-e2w-part.json"
E2W_JUDGE = "docs/studies/e2w/judge-output.txt"
E2W_HEADER = re.compile(r"E2W in software, .*; Pfa [0-9.]+, amplitude (\d+)/(\d+), pulse (\w+)")
E2W_FIXED = re.compile(r"  the (frozen model|whitened filter) +d [0-9.]+ in the colour; found (\d+) of (\d+) .*")
E2W_SET = re.compile(r"    (whitening|reset) +t +(\d+), made at (\d+) from \d+ blocks, order (\d+)"
                     r"(?:, law \([^)]*\))?: d [0-9.]+; found (\d+) .*")
E2W_NAMED = re.compile(r"  THE REPORTED MODEL, named before the run: the whitening learner's set at t = (\d+), "
                       r"order (\d+): found (\d+) of (\d+), .*")


def parse_e2w_judge(text):
    """What E2W's judge printed: (amplitude, pulse name, {frozen model|whitened filter: found},
    {(model, t): (u, order, found)}, (named t, order, found)). A line that begins as one of these and
    is not in its shape is refused VIZ-PARSE, and so is a judge's output missing any of them."""
    header, fixed, sets, named = None, {}, {}, None
    for number, line in enumerate(text.split("\n"), 1):
        def refuse(what):
            raise VizRefusal("VIZ-PARSE", "%s line %d is not %s: %r" % (E2W_JUDGE, number, what, line))
        if line.startswith("E2W in software"):
            m = E2W_HEADER.fullmatch(line)
            if not m or header:
                refuse("the one header")
            header = (int(m.group(1)), int(m.group(2))), m.group(3)
        elif line.startswith("  the frozen model") or line.startswith("  the whitened filter"):
            m = E2W_FIXED.fullmatch(line)
            if not m:
                refuse("a fixed model's line")
            fixed[m.group(1)] = int(m.group(2))
        elif line.startswith("    whitening") or line.startswith("    reset"):
            m = E2W_SET.fullmatch(line)
            if not m or (m.group(1), int(m.group(2))) in sets:
                refuse("a learner's set, once")
            sets[(m.group(1), int(m.group(2)))] = (int(m.group(3)), int(m.group(4)), int(m.group(5)))
        elif line.startswith("  THE REPORTED MODEL"):
            m = E2W_NAMED.fullmatch(line)
            if not m or named:
                refuse("the one reported model")
            named = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if not header or sorted(fixed) != ["frozen model", "whitened filter"] or not sets or not named:
        raise VizRefusal("VIZ-PARSE", "%s lacks its header, a fixed model, the sets or the reported model" % E2W_JUDGE)
    return header[0], header[1], fixed, sets, named


def e2w_whitening(r):
    part = r.json(E2W_PART)
    judge = r.text(E2W_JUDGE)
    n = field(part, "n", "int", E2W_PART)
    m = field(part, "m", "int", E2W_PART)
    pfa = field(part, "pfa", "number", E2W_PART)
    profile = field(part, "profile", "str", E2W_PART)
    change = field(part, "change", "int", E2W_PART)
    end = field(part, "training_end", "int", E2W_PART)
    resets = field(part, "resets", "list", E2W_PART)
    law = field(part, "law", "list", E2W_PART)
    amplitude = fraction_pair(part, "amplitude", E2W_PART)
    named_t = field(field(part, "named", "dict", E2W_PART), "whitening", "int", E2W_PART + " named")
    if len(law) != 5 or not all(type(v) is int for v in law) or law[2] <= 0 or law[4] <= 0:
        raise VizRefusal("VIZ-RECORD-FIELD", "%s field 'law' is %r, not [a1, a2, their denominator, "
                         "sigma_w's numerator, its denominator] of ints" % (E2W_PART, law))
    after = [x for x in resets if type(x) is int and x > change]
    if len(resets) != 2 or not all(type(x) is int for x in resets) or len(after) != 1:
        raise VizRefusal("VIZ-RECORD-FIELD", "%s field 'resets' is %r: not two frames, one after the change"
                         % (E2W_PART, resets))
    reset = after[0]
    entries = []
    for i, e in enumerate(field(part, "entries", "list", E2W_PART)):
        where = "%s entries[%d]" % (E2W_PART, i)
        row = {"where": where, "model": field(e, "model", "str", where), "found": field(e, "found", "int", where),
               "k": field(e, "k", "int", where), "m": field(e, "m", "int", where),
               "coefficients": field(e, "coefficients", "list", where)}
        if row["model"] in ("whitening", "reset"):
            row.update(t=field(e, "t", "int", where), u=field(e, "u", "int", where),
                       order=field(e, "order", "int", where))
        entries.append(row)

    def one(model):
        found = [e for e in entries if e["model"] == model]
        if len(found) != 1:
            raise VizRefusal("VIZ-RECORD-FIELD", "%s holds %d entries of model %r, not 1" % (E2W_PART, len(found), model))
        return found[0]

    frozen, white = one("frozen"), one("whitened")
    learners = {}
    for model in ("whitening", "reset"):
        rows = sorted((e for e in entries if e["model"] == model), key=lambda e: e["t"])
        ts = [e["t"] for e in rows]
        if not rows or len(set(ts)) != len(ts):
            raise VizRefusal("VIZ-RECORD-FIELD", "%s: the %s learner's t are %r" % (E2W_PART, model, ts))
        learners[model] = rows
    orders = {model: agree([(e["where"], e) for e in rows], "order", "the %s learner's sets" % model)
              for model, rows in learners.items()}
    named = [e for e in learners["whitening"] if e["t"] == named_t]
    if len(named) != 1:
        raise VizRefusal("VIZ-RECORD-FIELD", "%s names t %d, and the whitening learner has %d sets there"
                         % (E2W_PART, named_t, len(named)))
    named = named[0]

    # The judge's printed counts against the part's, each one.
    amp, pulse_name, fixed, sets, reported = parse_e2w_judge(judge)
    if amp != amplitude:
        raise VizRefusal("VIZ-RECORD-PAIR", "the judge's amplitude %d/%d, the part's %d/%d" % (amp + amplitude))
    for label, e in (("frozen model", frozen), ("whitened filter", white)):
        if fixed[label] != e["found"]:
            raise VizRefusal("VIZ-RECORD-PAIR", "the judge's %s found %d, the part's %d" % (label, fixed[label], e["found"]))
    part_sets = dict(((e["model"], e["t"]), (e["u"], e["order"], e["found"])) for rows in learners.values() for e in rows)
    if sets != part_sets:
        raise VizRefusal("VIZ-RECORD-PAIR", "the judge's sets (model, t): (u, order, found) differ from the part's: "
                         "%r against %r" % (sorted(set(sets.items()) ^ set(part_sets.items())), len(part_sets)))
    if reported != (named["t"], named["order"], named["found"]):
        raise VizRefusal("VIZ-RECORD-PAIR", "the judge's reported model is t, order, found %r; the part's named set %r"
                         % (reported, (named["t"], named["order"], named["found"])))

    # The whitened filter's own figure in the colour: stats/' formula, the judge's way (V4).
    pulse = r.pulses()
    if pulse_name not in pulse:
        raise VizRefusal("VIZ-RECORD-FIELD", "the judge's pulse %r is not in PULSES" % pulse_name)
    num, den = amplitude
    if any(s * num % den for s in pulse[pulse_name]):
        raise VizRefusal("VIZ-RECORD-FIELD", "amplitude %d/%d does not scale %s to integers" % (num, den, pulse_name))
    injected = [s * num // den for s in pulse[pulse_name]]
    colour = coloured.Colour(ar=(Fraction(law[0], law[2]), Fraction(law[1], law[2])),
                             sigma_w=Fraction(law[3], law[4]))
    d_white = coloured.deflection(white["coefficients"], injected, colour)
    d_frozen = coloured.deflection(frozen["coefficients"], injected, colour)
    pe = (named["k"] + 1) / (named["m"] + 1)
    check = coloured.check_whitened(named["found"], n, pe, d_white, d_frozen, m)
    expected, tol = worked(check["expected"]), worked(check["tolerance"])

    yvals = [Ratio(e["found"], n) for e in entries] + [expected + tol]
    fig = Figure("e2w-whitening", "Stage E2W: when the noise changes colour, the learner that whitens",
                 ["Each point a learner's set at a snapshot, all scored on the same %d held-out injections of %s,"
                  % (n, pulse_name),
                  "each at its own threshold; profile %s, Pfa %s. The colour changes at frame %d, and both"
                  % (profile, repr(pfa), change),
                  "learners' sums are reset at frame %d; the set named before the run is ringed." % reset,
                  "Authority: stats/ (D8 in the colour, stats/coloured.py). Software only: the card adds nothing."],
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = LinearAxis("training frame (the frame of each snapshot)", [end])
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 320, xaxis,
                               LinearAxis("efficiency (found / injections)", yvals)))
    main.hband("whitened-figure-band", expected - tol, expected + tol, SERIES["green"])
    main.hline("whitened-figure", expected, SERIES["green"], dash="dashed", width=1.0,
               extra={"data-d": repr(worked(d_white)), "data-tolerance": repr(tol),
                      "data-pfa-effective": "%d/%d" % (named["k"] + 1, named["m"] + 1)})
    main.hline("whitened", Ratio(white["found"], n), SERIES["green"], width=2.0)
    main.hline("frozen", Ratio(frozen["found"], n), SERIES["grey"], width=2.0,
               extra={"data-d": repr(worked(d_frozen))})
    main.vline("change-at", change, SERIES["grey"], dash="dashed", width=1.0, label="the colour changes", row=1)
    main.vline("reset-at", reset, SERIES["grey"], dash="dotted", width=1.0, label="the learners' sums are reset")
    style = {"whitening": (SERIES["blue"], "circle"), "reset": (SERIES["orange"], "square")}
    for model, rows in learners.items():
        colour_, shape = style[model]
        main.line(model + "-line", [(e["u"], Ratio(e["found"], n)) for e in rows], colour_, width=1.0)
        for e in rows:
            main.point(model, e["u"], Ratio(e["found"], n), colour_, shape=shape, filled=True,
                       size=3.5 if shape == "circle" else 3.0, extra={"data-t": str(e["t"])})
    main.point("named", named["u"], Ratio(named["found"], n), SERIES["blue"], shape="circle", filled=False,
               size=7.0, extra={"data-t": str(named["t"])})
    fig.legend("marker", SERIES["blue"], "the learner that whitens (order %d)" % orders["whitening"], shape="circle")
    fig.legend("marker", SERIES["orange"], "v1.0's learner that resets (order %d)" % orders["reset"], shape="square")
    fig.legend("marker", SERIES["blue"], "the set named before the run", shape="circle", filled=False)
    fig.legend("line", SERIES["green"], "the filter whitened for the colour")
    fig.legend("line", SERIES["green"], "its own figure (stats/)", dash="dashed")
    fig.legend("band", SERIES["green"], "and its tolerance")
    fig.legend("line", SERIES["grey"], "the frozen model")
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


# ---------------------------------------------------------------- stage E3W, four stations

E3W_FOLDER = "docs/studies/e3w"
E3W_JUDGE = "docs/studies/e3w/judge-output.txt"
E3W_STATION = re.compile(r"  ([A-Z]{3}), order (\d+): found of (\d+), the matched filter (\d+), v1\.0 (\d+), "
                         r"the named model (\d+); held: (yes|no)")
E3W_READINGS = re.compile(r"  THE REPORTED READINGS, the named model against the matched filter at every station: "
                          r"(.*)")
E3W_READING = re.compile(r"([A-Z]{3}) ([A-Z]+)")
E3W_MODELS = (("matched", "the matched filter of e0", "grey"), ("v1", "v1.0's learner", "orange"),
              ("named", "the learner that whitens, its named set", "blue"))
E3W_OFFSETS = (-0.25, 0.0, 0.25)       # each bar's centre from its slot's centre, in slots
E3W_BAR_WIDTH = 0.22                   # of a station's slot


def parse_e3w_judge(text):
    """([(station, order, n, (matched, v1, named), held)], {station: reading}) from E3W's judge.

    A line that begins as a station's line, or as the readings' line, and is not in its shape is
    refused VIZ-PARSE; so is an output with no station line, or no readings' line, or one whose
    readings do not name each station once, in the stations' order."""
    stations, readings = [], None
    for number, line in enumerate(text.split("\n"), 1):
        if re.match(r"  [A-Z]{3}, order", line):
            m = E3W_STATION.fullmatch(line)
            if not m:
                raise VizRefusal("VIZ-PARSE", "%s line %d is not a station's line: %r" % (E3W_JUDGE, number, line))
            stations.append((m.group(1), int(m.group(2)), int(m.group(3)),
                             (int(m.group(4)), int(m.group(5)), int(m.group(6))), m.group(7)))
        elif line.startswith("  THE REPORTED READINGS"):
            m = E3W_READINGS.fullmatch(line)
            if not m or readings is not None:
                raise VizRefusal("VIZ-PARSE", "%s line %d is not the one readings' line: %r" % (E3W_JUDGE, number, line))
            readings = []
            for item in m.group(1).split(", "):
                one = E3W_READING.fullmatch(item)
                if not one:
                    raise VizRefusal("VIZ-PARSE", "%s line %d: %r is not a station and a reading" % (E3W_JUDGE, number, item))
                readings.append((one.group(1), one.group(2)))
    if not stations or readings is None:
        raise VizRefusal("VIZ-PARSE", "%s has no station line or no readings' line" % E3W_JUDGE)
    if [s for s, _ in readings] != [s[0] for s in stations]:
        raise VizRefusal("VIZ-PARSE", "%s: the readings name %r, the station lines %r"
                         % (E3W_JUDGE, [s for s, _ in readings], [s[0] for s in stations]))
    return stations, dict(readings)


def e3w_stations(r):
    judge = r.text(E3W_JUDGE)
    stations, readings = parse_e3w_judge(judge)
    rows = []
    for station, order, n_judge, counts, held in stations:
        rel = "%s/e3w-%s-part.json" % (E3W_FOLDER, station)
        part = r.json(rel)
        if field(part, "station", "str", rel) != station:
            raise VizRefusal("VIZ-RECORD-PAIR", "%s names station %r" % (rel, part["station"]))
        n = field(part, "n", "int", rel)
        models = field(part, "models", "dict", rel)
        found = tuple(field(field(models, key, "dict", rel + " models"), "found", "int", rel + " models." + key)
                      for key, _, _ in E3W_MODELS)
        reading = field(field(field(field(part, "comparisons", "dict", rel), "named_vs_matched", "dict",
                                    rel + " comparisons"), "judge", "dict", rel + " comparisons.named_vs_matched"),
                        "reading", "str", rel + " comparisons.named_vs_matched.judge")
        if (order, n_judge, counts) != (field(part, "order", "int", rel), n, found):
            raise VizRefusal("VIZ-RECORD-PAIR", "the judge's %s line has order, n, found %r; %s has %r"
                             % (station, (order, n_judge, counts), rel, (part["order"], n, found)))
        if readings[station] != reading:
            raise VizRefusal("VIZ-RECORD-PAIR", "the judge reads %s %s; %s reads %s"
                             % (station, readings[station], rel, reading))
        rows.append({"where": rel, "station": station, "order": order, "n": n, "found": found, "held": held,
                     "reading": reading, "pfa": field(part, "pfa", "number", rel),
                     "profile": field(part, "profile", "str", rel)})
    pfa = agree([(row["where"], row) for row in rows], "pfa", "the stations' parts")
    profile = agree([(row["where"], row) for row in rows], "profile", "the stations' parts")
    n = agree([(row["where"], row) for row in rows], "n", "the stations' parts")

    fig = Figure("e3w-stations", "Stage E3W: real seismic noise at four stations",
                 ["The share of %d held-out injections of e0 each detector found at each station, each at its own"
                  % n,
                  "threshold; profile %s. Each station is labelled with the judge's reading of the learner that"
                  % profile,
                  "whitens against the matched filter. The dashed line is the false-alarm rate, Pfa %s: what a"
                  % repr(pfa),
                  "detector that sees nothing finds. Where all three sit near it, none sees the pulse, and a",
                  "reading there is a reading of three blind detectors, not a success.",
                  "Authority: stats/ (E3W's judge). Software only: the card adds nothing."],
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = CategoryAxis("station: the learner that whitens against the matched filter",
                         ["%s: %s" % (row["station"], row["reading"]) for row in rows])
    yaxis = LinearAxis("efficiency (found / injections)", [1])
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 300, xaxis, yaxis))
    for slot, row in enumerate(rows):
        for (key, _, colour), offset, found in zip(E3W_MODELS, E3W_OFFSETS, row["found"]):
            main.bar(key, slot, 0, Ratio(found, row["n"]), SERIES[colour], offset=offset, width=E3W_BAR_WIDTH,
                     extra={"data-station": row["station"], "data-found": str(found),
                            "data-reading": row["reading"], "data-order": str(row["order"]),
                            "data-held": row["held"]})
    main.hline("false-alarm-rate", pfa, SERIES["red"], dash="dashed", width=1.5)
    for key, label, colour in E3W_MODELS:
        fig.legend("bar", SERIES[colour], label)
    fig.legend("line", SERIES["red"], "the false-alarm rate", dash="dashed")
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


# ---------------------------------------------------------------- the card under v1.1

CARD_V11 = "docs/studies/CARD-v11.md"
CARD_V11_RECORDS = "docs/studies/r10-records"
CARD_V11_OUTPUTS = ("compare-output.txt", "judge-output.txt", "timed-judge-output.txt", "timed-kept-judge-output.txt")
DAY_START = re.compile(r"\| D\d+ [^|]")
DAY_ROW = re.compile(r"\| (D\d+) ([^|]+?) \| [^|]* \| [^|]* \| [^|]* \| "
                     r"\[r10-records/([a-z0-9]+)/\]\(r10-records/([a-z0-9]+)/\) \|")
RUN_SHAPES = (
    re.compile(r"== [A-Z0-9-]+ RUN \S+: ((IDENTICAL|DIFFERENT)\b.*)"),
    re.compile(r"  \S+ +((IDENTICAL|DIFFERENT): .*)"),
    re.compile(r"  gen \d+ +\S+ +((IDENTICAL|DIFFERENT); .*)"),
    re.compile(r"the flip control, \S+: against the flipped (?:blob|set)'s own model run ((IDENTICAL|DIFFERENT); .*)"),
)
NOT_A_RUN = re.compile(r"== E1C SWAP .*")   # repeats the swap's piece line, which is counted


def parse_card_days(text):
    """[(day, form, folder)] from CARD-v11.md's day table, in its order. A row that begins "| D<n> "
    and a word, and is not in the table's shape, is refused VIZ-PARSE."""
    days = []
    for number, line in enumerate(text.split("\n"), 1):
        if DAY_START.match(line):
            m = DAY_ROW.fullmatch(line)
            if not m or m.group(3) != m.group(4):
                raise VizRefusal("VIZ-PARSE", "%s line %d is not a day's row: %r" % (CARD_V11, number, line))
            days.append((m.group(1), m.group(2), m.group(3)))
    if not days:
        raise VizRefusal("VIZ-PARSE", "%s holds no day's row" % CARD_V11)
    if len(set(d[2] for d in days)) != len(days):
        raise VizRefusal("VIZ-PARSE", "%s names a record folder twice" % CARD_V11)
    return days


def count_runs(text, rel):
    """(runs, runs not IDENTICAL) in one judge's printed output. A run is a line in one of RUN_SHAPES.
    A line holding IDENTICAL or DIFFERENT in none of them, and not NOT_A_RUN, is refused VIZ-PARSE."""
    runs = differ = 0
    for number, line in enumerate(text.split("\n"), 1):
        for shape in RUN_SHAPES:
            m = shape.fullmatch(line)
            if m:
                runs += 1
                differ += m.group(2) != "IDENTICAL"
                break
        else:
            if line.startswith("== ") and " RUN " in line:
                raise VizRefusal("VIZ-PARSE", "%s line %d is a run's line in no run's shape: %r" % (rel, number, line))
            if ("IDENTICAL" in line or "DIFFERENT" in line) and not NOT_A_RUN.fullmatch(line):
                raise VizRefusal("VIZ-PARSE", "%s line %d names a verdict in no run's shape: %r" % (rel, number, line))
    return runs, differ


def card_v11(r):
    days = parse_card_days(r.text(CARD_V11))
    folders = [d[2] for d in days]
    counts = dict((f, [0, 0]) for f in folders)
    for rel in r.walk(CARD_V11_RECORDS, CARD_V11_OUTPUTS):
        folder = rel[len(CARD_V11_RECORDS) + 1:].split("/", 1)[0]
        if folder not in counts:
            raise VizRefusal("VIZ-RECORD-PAIR", "%s is in no day of %s" % (rel, CARD_V11))
        runs, differ = count_runs(r.text(rel), rel)
        counts[folder][0] += runs
        counts[folder][1] += differ
    for f in folders:
        if counts[f][0] == 0:
            raise VizRefusal("VIZ-RECORD-PAIR", "%s's day has no run in %s/%s" % (f, CARD_V11_RECORDS, f))
    runs = [counts[f][0] for f in folders]
    differ = [counts[f][1] for f in folders]
    forms = ", ".join("%s %s" % (day, form) for day, form, _ in days)
    words, line = [], ""
    for item in forms.split(", "):
        if line and len(line) + len(item) + 2 > 96:
            words.append(line + ",")
            line = item
        else:
            line = item if not line else line + ", " + item
    words.append(line)

    fig = Figure("card-v11", "The card under v1.1: every run compared with the model's",
                 ["Each bar a card day of v1.1's record (CARD-v11.md): its runs, each compared word for word, after",
                  "the run, with the model's run of the same case; beneath, how many differed. A control's run counts",
                  "as one run, against its own model run. D8 ran in s24x3, every other day in s16x1.",
                  "Authority: the model. Bit identity, not a measurement: nothing about sensitivity."] + words,
                 WIDTH)
    top_px = fig.top_of_plots()
    xaxis = CategoryAxis("card day", [day for day, _, _ in days])
    main = fig.add_panel(Panel("main", PLOT_LEFT, top_px, PLOT_WIDTH, 240, xaxis,
                               LinearAxis("runs compared with the model", runs)))
    for slot, ((day, form, folder), n_runs) in enumerate(zip(days, runs)):
        main.bar("runs", slot, 0, n_runs, SERIES["blue"], width=0.6,
                 extra={"data-day": day, "data-folder": folder})
        main.note("runs-count", slot, n_runs, str(n_runs), dy=-4, size=10)
    strip = fig.add_panel(Panel("differed", PLOT_LEFT, top_px + 240 + 64, PLOT_WIDTH, 50, xaxis,
                                LinearAxis("differed", differ + [1], most=1)))
    for slot, ((day, form, folder), n_diff) in enumerate(zip(days, differ)):
        strip.point("differed", slot, n_diff, SERIES["red"], shape="circle", filled=True, size=3.0,
                    extra={"data-day": day, "data-folder": folder})
        strip.note("differed-count", slot, n_diff, str(n_diff), dy=-8, size=10)
    fig.legend("bar", SERIES["blue"], "runs compared word for word")
    fig.legend("marker", SERIES["red"], "runs that differed", shape="circle")
    fig.source(r.log)
    return fig.render(LEGEND_X, top_px + 8)


FIGURES = (
    ("e0-efficiency.svg", e0_efficiency),
    ("e1-learning.svg", e1_learning),
    ("e2-recovery.svg", e2_recovery),
    ("card-timed.svg", card_timed),
    ("pulses.svg", pulses),
    ("launch-windows.svg", launch_windows),
    ("e2w-whitening.svg", e2w_whitening),
    ("e3w-stations.svg", e3w_stations),
    ("card-v11.svg", card_v11),
)
