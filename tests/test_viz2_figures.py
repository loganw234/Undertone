"""Parcel VIZ2: the three figures of 2026-12-16 show their records' numbers, and their controls fail as named.

The figures are `e2w-whitening.svg` (stage E2W in software), `e3w-stations.svg` (stage E3W in software)
and `card-v11.svg` (the card's word-for-word record under v1.1). The byte test, the registry and the
copy's baseline are `tests/test_viz_figures.py`'s, which lists these three beside its six; this file
holds what each of the three shows, read back from the SVG and compared with the records read here
independently of `viz`, and the brief's named controls, each on a copy of the tree:

1. a record changed by one count makes a different figure, for each of the three;
2. a figure hand-edited, one value, is stale (the byte test) and its check reports it, for each;
3. E3W: a station's reading changed in a copy of the judge's output is refused VIZ-RECORD-PAIR;
4. the card: a line naming a verdict in no run's shape is refused VIZ-PARSE, and so is a run's line
   whose verdict is neither word.

E2W's whitened figure is worked here by `stats.coloured` from the whitened entry's coefficients, the
judge's way, and held to what the judge printed (d, the figure) and to E2W-software.md's tolerance.
The card's runs are counted here by a rule simpler than the figure's: every line naming IDENTICAL or
DIFFERENT, but the E1C swap lines, which repeat a piece's line; and three of them are held to the
counts CARD-v11.md's day table prints.

Nothing here imports `model/`. The helpers of `test_viz_figures` are read at call time (`vf()`), so that
the two files can each import the other's names without a cycle at import.
"""
import os
import re
import shutil
from fractions import Fraction

import pytest

import viz
from viz.errors import VizRefusal
from viz.records import Reader
from stats import coloured

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAMES = ["e2w-whitening.svg", "e3w-stations.svg", "card-v11.svg"]
COPIED = ["docs/studies/e2w", "docs/studies/e3w", "docs/studies/r10-records", "docs/studies/CARD-v11.md"]
E2W_PART = "docs/studies/e2w/ew-e2w-part.json"
E2W_JUDGE = "docs/studies/e2w/judge-output.txt"
E2W_PAGE = "docs/studies/E2W-software.md"
E3W_JUDGE = "docs/studies/e3w/judge-output.txt"
CARD_V11 = "docs/studies/CARD-v11.md"
RECORDS = "docs/studies/r10-records"
OUTPUTS = ("compare-output.txt", "judge-output.txt", "timed-judge-output.txt", "timed-kept-judge-output.txt")


def vf():
    import test_viz_figures
    return test_viz_figures


def text_of(root, rel):
    return open(vf().path(root, rel), encoding="utf-8").read()


# ---------------------------------------------------------------- E2W


def e2w_expected(root):
    """What E2W's figure must carry, read and worked here."""
    V = vf()
    part = V.load(root, E2W_PART)
    judge = text_of(root, E2W_JUDGE)
    n, m = part["n"], part["m"]
    entries = part["entries"]
    by = lambda model: sorted((e for e in entries if e["model"] == model), key=lambda e: e["t"])  # noqa: E731
    one = lambda model: [e for e in entries if e["model"] == model][0]  # noqa: E731
    named = [e for e in by("whitening") if e["t"] == part["named"]["whitening"]][0]
    pulse = re.search(r", pulse (\w+)\n", judge).group(1)
    num, den = part["amplitude"]
    injected = [s * num // den for s in V.pulses_of(root)[pulse]]
    law = part["law"]
    colour = coloured.Colour(ar=(Fraction(law[0], law[2]), Fraction(law[1], law[2])), sigma_w=Fraction(law[3], law[4]))
    d_white = coloured.deflection(one("whitened")["coefficients"], injected, colour)
    d_frozen = coloured.deflection(one("frozen")["coefficients"], injected, colour)
    check = coloured.check_whitened(named["found"], n, (named["k"] + 1) / (named["m"] + 1), d_white, d_frozen, m)
    return {"part": part, "judge": judge, "n": n, "whitening": by("whitening"), "reset": by("reset"),
            "frozen": one("frozen"), "whitened": one("whitened"), "named": named, "d_white": d_white,
            "d_frozen": d_frozen, "expected": V.nine(check["expected"]), "tolerance": V.nine(check["tolerance"]),
            "reset_at": [x for x in part["resets"] if x > part["change"]][0]}


def e2w_findings(data, root):
    V = vf()
    fig, out = V.Fig(data), []
    x = e2w_expected(root)
    n = x["n"]
    ratio = lambda e: "%d/%d" % (e["found"], n)  # noqa: E731
    for model in ("whitening", "reset"):
        V.check_points(fig, "main", model, [(str(e["u"]), ratio(e)) for e in x[model]], out)
        V.check_polyline(fig, "main", model + "-line", [(e["u"], Fraction(e["found"], n)) for e in x[model]], out)
    V.check_points(fig, "main", "named", [(str(x["named"]["u"]), ratio(x["named"]))], out)
    V.check_hline(fig, "main", "frozen", ratio(x["frozen"]), out)
    V.check_hline(fig, "main", "whitened", ratio(x["whitened"]), out)
    V.check_hline(fig, "main", "whitened-figure", repr(x["expected"]), out)
    line = fig.series("main", "whitened-figure")
    if line and (line[0].get("data-tolerance"), line[0].get("data-d")) != (repr(x["tolerance"]),
                                                                            repr(V.nine(x["d_white"]))):
        out.append("main/whitened-figure: tolerance and d %r" % ((line[0].get("data-tolerance"), line[0].get("data-d")),))
    band = fig.series("main", "whitened-figure-band")
    want = (repr(x["expected"] - x["tolerance"]), repr(x["expected"] + x["tolerance"]))
    if len(band) != 1 or (band[0].get("data-lo"), band[0].get("data-hi")) != want:
        out.append("main/whitened-figure-band: %r, worked %r" % ([(b.get("data-lo"), b.get("data-hi")) for b in band], want))
    ax = fig.axes("main")
    for name, at, label in (("change-at", x["part"]["change"], "the colour changes"),
                            ("reset-at", x["reset_at"], "the learners' sums are reset")):
        els, labels = fig.series("main", name), fig.series("main", name + "-label")
        if len(els) != 1 or els[0].get("data-x") != str(at) or abs(float(els[0].get("x1")) - ax.px(at)) > V.PX:
            out.append("main/%s: %r, the part's %d" % (name, [e.get("data-x") for e in els], at))
        if [t.text for t in labels] != [label]:
            out.append("main/%s: labelled %r" % (name, [t.text for t in labels]))
    V.check_sources(fig, [V.file_line(root, E2W_PART), V.file_line(root, E2W_JUDGE), V.pulses_line(root)], out)
    return out


def test_viz2_e2w_figure_is_held_to_the_judges_print():
    """The whitened filter's d and figure, worked here, are what E2W's judge printed; the tolerance is the page's."""
    x = e2w_expected(ROOT)
    m = re.search(r"\n  the whitened filter d ([0-9.]+) in the colour; found (\d+) of (\d+) \([0-9.]+\); "
                  r"against its own figure ([0-9.]+) ", x["judge"])
    assert ("%.6f" % x["d_white"], "%.4f" % x["expected"]) == (m.group(1), m.group(4)) == ("2.007275", "0.3749")
    v4 = re.search(r"V4 HELD: REACHES: .*\(([0-9.]+) [+-][0-9.]+ se INSIDE\)", x["judge"])
    assert "%.4f" % x["expected"] == v4.group(1)
    tol = re.search(r"inside the tolerance of ([0-9.]+), the frozen model its rival", text_of(ROOT, E2W_PAGE))
    assert "%.5f" % x["tolerance"] == tol.group(1) == "0.01699"
    assert "%.6f" % x["d_frozen"] == re.search(r"the frozen model +d ([0-9.]+) in the colour", x["judge"]).group(1)
    assert (x["named"]["t"], x["named"]["found"]) == (43, 18767)


# ---------------------------------------------------------------- E3W


def e3w_expected(root):
    judge = text_of(root, E3W_JUDGE)
    readings = dict(re.findall(r"([A-Z]{3}) ([A-Z]+)",
                               re.search(r"THE REPORTED READINGS, [^:]*: (.*)", judge).group(1)))
    stations = re.findall(r"(?m)^  ([A-Z]{3}), order \d+: found of", judge)
    parts = [(s, "docs/studies/e3w/e3w-%s-part.json" % s) for s in stations]
    return stations, readings, [(s, rel, vf().load(root, rel)) for s, rel in parts]


def e3w_findings(data, root):
    V = vf()
    fig, out = V.Fig(data), []
    stations, readings, parts = e3w_expected(root)
    ax = fig.axes("main")
    slot = ax.width / len(stations)
    labels = [t.text for t in fig.panels["main"].iter(V.NS + "text") if t.get("text-anchor") == "middle"
              and abs(float(t.get("y")) - (ax.top + ax.height + 16)) < V.PX]
    want = ["%s: %s" % (s, readings[s]) for s in stations]
    if labels != want:
        out.append("main: stations labelled %r, the judge's %r" % (labels, want))
    for s, rel, part in parts:
        if part["comparisons"]["named_vs_matched"]["judge"]["reading"] != readings[s]:
            out.append("%s: the part reads %s" % (rel, part["comparisons"]["named_vs_matched"]["judge"]["reading"]))
    for key, offset in (("matched", -0.25), ("v1", 0.0), ("named", 0.25)):
        bars = fig.series("main", key)
        got = [(b.get("data-station"), b.get("data-found"), b.get("data-y1")) for b in bars]
        exp = [(s, str(p["models"][key]["found"]), "%d/%d" % (p["models"][key]["found"], p["n"])) for s, _, p in parts]
        if got != exp:
            out.append("main/%s bars: %r, the parts' %r" % (key, got, exp))
            continue
        for i, (b, (_, _, y)) in enumerate(zip(bars, exp)):
            bx, by, w, h = (float(b.get(a)) for a in ("x", "y", "width", "height"))
            if abs(bx + w / 2 - (ax.px(i) + offset * slot)) > 2 * V.PX or abs(by - ax.py(Fraction(y))) > V.PX \
                    or abs(by + h - ax.py(0)) > 2 * V.PX:
                out.append("main/%s bar %d: drawn at the wrong place" % (key, i))
    V.check_hline(fig, "main", "false-alarm-rate", repr(parts[0][2]["pfa"]), out)
    if (Fraction(ax.ylo), Fraction(ax.yhi), ax.ys) != (0, 1, "linear"):
        out.append("main: the y axis is %s from %s to %s, not linear from 0 to 1" % (ax.ys, ax.ylo, ax.yhi))
    V.check_sources(fig, [V.file_line(root, E3W_JUDGE)] + [V.file_line(root, rel) for _, rel, _ in parts], out)
    return out


# ---------------------------------------------------------------- the card under v1.1


def card_days(root):
    """[(day, folder)] from CARD-v11.md's day table, read here by its own expression."""
    return re.findall(r"(?m)^\| (D\d+) [^|]+ \|.*\| \[r10-records/([a-z0-9]+)/\]\(r10-records/[a-z0-9]+/\) \|$",
                      text_of(root, CARD_V11))


def card_counts(root):
    """{folder: (runs, differed)}: every line naming IDENTICAL or DIFFERENT, but an E1C swap's line, is a run."""
    out = {}
    top = vf().path(root, RECORDS)
    for here, _dirs, files in os.walk(top):
        for name in files:
            if name not in OUTPUTS:
                continue
            folder = os.path.relpath(here, top).replace(os.sep, "/").split("/")[0]
            runs, differ = out.get(folder, (0, 0))
            for line in open(os.path.join(here, name), encoding="utf-8").read().split("\n"):
                if re.search(r"\b(IDENTICAL|DIFFERENT)\b", line) and not line.startswith("== E1C SWAP"):
                    runs += 1
                    differ += "IDENTICAL" not in line
            out[folder] = (runs, differ)
    return out


def card_findings(data, root):
    V = vf()
    fig, out = V.Fig(data), []
    days = card_days(root)
    counts = card_counts(root)
    if sorted(counts) != sorted(f for _, f in days):
        out.append("record folders %r, the day table's %r" % (sorted(counts), sorted(f for _, f in days)))
        return out
    bars = fig.series("main", "runs")
    got = [(b.get("data-day"), b.get("data-folder"), b.get("data-y1")) for b in bars]
    exp = [(d, f, str(counts[f][0])) for d, f in days]
    if got != exp:
        out.append("main bars: %r, counted %r" % (got, exp))
    else:
        ax = fig.axes("main")
        for i, (b, (_, _, y)) in enumerate(zip(bars, exp)):
            if abs(float(b.get("y")) - ax.py(int(y))) > V.PX or abs(float(b.get("x")) + float(b.get("width")) / 2
                                                                     - ax.px(i)) > 2 * V.PX:
                out.append("main bar %d: drawn at the wrong place" % i)
    notes = [t.text for t in fig.series("main", "runs-count")]
    if notes != [str(counts[f][0]) for _, f in days]:
        out.append("main notes %r" % notes)
    V.check_points(fig, "differed", "differed", [(str(i), str(counts[f][1])) for i, (_, f) in enumerate(days)], out)
    files = sorted(rel for rel in (
        os.path.relpath(os.path.join(h, n), root).replace(os.sep, "/")
        for h, _d, fs in os.walk(V.path(root, RECORDS)) for n in fs) if rel.rsplit("/", 1)[1] in OUTPUTS)
    V.check_sources(fig, [V.file_line(root, CARD_V11)] + [V.file_line(root, rel) for rel in files], out)
    return out


def test_viz2_card_counts_agree_with_the_day_table_where_it_prints_one():
    counts = card_counts(ROOT)
    text = text_of(ROOT, CARD_V11)
    for day, folder, printed in (("D5", "e1", 51), ("D8", "s24c", 12), ("D11", "e3w", 48)):
        assert re.search(r"(?m)^\| %s [^|]+ \|[^\n]*\b%d runs IDENTICAL" % (day, printed), text)
        assert counts[folder] == (printed, 0)
    assert sum(r for r, _ in counts.values()) == 298
    assert all(d == 0 for _, d in counts.values())
    assert [d for d, _ in card_days(ROOT)] == ["D%d" % i for i in range(1, 12)]


# ---------------------------------------------------------------- on the tree

FINDINGS = {"e2w-whitening.svg": e2w_findings, "e3w-stations.svg": e3w_findings, "card-v11.svg": card_findings}


def test_viz2_figures_are_in_the_registry_and_committed():
    assert [n for n, _ in viz.figures.FIGURES][-3:] == NAMES
    for name in NAMES:
        assert name in vf().NAMES and vf().FINDINGS[name] is FINDINGS[name]
        assert os.path.isfile(vf().path(ROOT, "docs/figures/" + name))


@pytest.mark.parametrize("name", NAMES)
def test_viz2_figure_shows_its_records(name):
    found = FINDINGS[name](vf().committed(ROOT, name), ROOT)
    assert found == [], found


# ---------------------------------------------------------------- the named controls, on copies


@pytest.fixture
def tree(tmp_path):
    V = vf()
    for rel in V.COPIED:
        V.copy_into(rel, str(tmp_path))
    os.makedirs(V.path(str(tmp_path), "spec"))
    shutil.copy2(V.path(ROOT, "spec/constants.py"), V.path(str(tmp_path), "spec/constants.py"))
    return str(tmp_path)


def replace_in(tree, rel, old, new, count=1):
    p = vf().path(tree, rel)
    data = open(p, "rb").read()
    assert data.count(old) == count, (rel, old, data.count(old))
    open(p, "wb").write(data.replace(old, new))


# (figure, [(file, old, new, times)], how the committed figure's check against the changed record begins)
RECORD_CHANGES = [
    ("e2w-whitening.svg", [(E2W_PART, b'"found": 18767,', b'"found": 18768,', 1),
                           (E2W_JUDGE, b"found 18767 ", b"found 18768 ", 2)], "main/whitening"),
    ("e3w-stations.svg", [("docs/studies/e3w/e3w-CDM-part.json", b'"found": 82845,', b'"found": 82846,', 1),
                          (E3W_JUDGE, b"the named model 82845;", b"the named model 82846;", 1)], "main/named bars"),
    ("card-v11.svg", [(RECORDS + "/e1w/e1w-full/compare-output.txt", b"== E1W RUN f-learner-p0: IDENTICAL",
                       b"== E1W RUN f-learner-p0: DIFFERENT", 1)], "differed/differed"),
]


@pytest.mark.parametrize("name,edits,report", RECORD_CHANGES, ids=[c[0] for c in RECORD_CHANGES])
def test_viz2_control_a_record_changed_by_one_count_makes_another_figure(tree, name, edits, report):
    before = dict(viz.build(tree))
    for rel, old, new, times in edits:
        replace_in(tree, rel, old, new, times)
    after = dict(viz.build(tree))
    assert vf().drawn(after[name]) != vf().drawn(before[name])
    assert viz.stale(tree) == [name]
    found = FINDINGS[name](vf().committed(tree, name), tree)
    print(found)
    assert found and found[0].startswith(report)
    assert FINDINGS[name](after[name].encode("ascii"), tree) == []


HAND_EDITS = [
    ("e2w-whitening.svg", b'data-series="whitening" data-t="43" data-x="720896" data-y="18767/50000"',
     b'data-series="whitening" data-t="43" data-x="720896" data-y="18768/50000"', "main/whitening"),
    ("e3w-stations.svg", b'data-found="1342"', b'data-found="1343"', "main/named bars"),
    ("card-v11.svg", b'data-y1="51"', b'data-y1="52"', "main bars"),
]


@pytest.mark.parametrize("name,old,new,report", HAND_EDITS, ids=[c[0] for c in HAND_EDITS])
def test_viz2_control_a_figure_edited_by_hand_is_stale(tree, name, old, new, report):
    replace_in(tree, "docs/figures/" + name, old, new)
    assert viz.stale(tree) == [name]
    found = FINDINGS[name](vf().committed(tree, name), tree)
    print(found)
    assert found and found[0].startswith(report)


def refused(name, fn, *args):
    with pytest.raises(VizRefusal) as e:
        fn(*args)
    print(e.value.name, e.value.detail)
    assert e.value.name == name
    return e.value.detail


# Each station's line in E3W's judge output, as committed: (station, order, matched, v1.0, named), and its reading.
# The two controls below change one station at a time, every station in turn, so a check weakened for one station
# alone is caught (the lead's ruling of 2026-12-16 17:05: CDM alone left the other three unseen).
E3W_LINES = [("MPP", 2, 1334, 1334, 1342), ("CDM", 1, 68000, 74626, 82845), ("HDH", 1, 42319, 11485, 8933),
             ("SRN", 1, 15742, 15782, 10031)]
E3W_READS = {"MPP": "REACHES", "CDM": "AHEAD", "HDH": "SHORT", "SRN": "SHORT"}
E3W_OTHER = {"REACHES": "SHORT", "AHEAD": "SHORT", "SHORT": "REACHES"}


def e3w_readings_line(reads):
    return ("every station: " + ", ".join("%s %s" % (s, reads[s]) for s, *_ in E3W_LINES)).encode("ascii")


def e3w_station_line(station, order, counts):
    return ("  %s, order %d: found of 102400, the matched filter %d, v1.0 %d, the named model %d;"
            % ((station, order) + tuple(counts))).encode("ascii")


@pytest.mark.parametrize("station", [s for s, *_ in E3W_LINES])
def test_viz2_control_a_stations_reading_changed_in_the_judges_output_is_refused(tree, station):
    changed = dict(E3W_READS)
    changed[station] = E3W_OTHER[E3W_READS[station]]
    replace_in(tree, E3W_JUDGE, e3w_readings_line(E3W_READS), e3w_readings_line(changed))
    detail = refused("VIZ-RECORD-PAIR", viz.figures.e3w_stations, Reader(tree))
    assert detail == "the judge reads %s %s; %s/e3w-%s-part.json reads %s" % (
        station, changed[station], viz.figures.E3W_FOLDER, station, E3W_READS[station])


@pytest.mark.parametrize("station,which", [(s, w) for s, *_ in E3W_LINES for w in range(3)],
                         ids=["%s-%s" % (s, m) for s, *_ in E3W_LINES for m in ("matched", "v1", "named")])
def test_viz2_control_a_stations_count_changed_in_the_judges_output_alone_is_refused(tree, station, which):
    _, order, *counts = [row for row in E3W_LINES if row[0] == station][0]
    changed = list(counts)
    changed[which] += 1
    replace_in(tree, E3W_JUDGE, e3w_station_line(station, order, counts), e3w_station_line(station, order, changed))
    detail = refused("VIZ-RECORD-PAIR", viz.figures.e3w_stations, Reader(tree))
    assert detail == "the judge's %s line has order, n, found %r; %s/e3w-%s-part.json has %r" % (
        station, (order, 102400, tuple(changed)), viz.figures.E3W_FOLDER, station, (order, 102400, tuple(counts)))


def test_viz2_control_e2w_judge_and_part_must_agree(tree):
    replace_in(tree, E2W_JUDGE, b"reset     t 43, made at 720896", b"reset     t 43, made at 720897")
    refused("VIZ-RECORD-PAIR", viz.figures.e2w_whitening, Reader(tree))


@pytest.mark.parametrize("old,new", [
    (b"== E1W RUN f-learner-p0: IDENTICAL", b"== E1W RUN f-learner-p0: NOT CHECKED"),   # a run's line, no verdict
    (b"== E1W RUN f-learner-p0: IDENTICAL", b"== E1W RUN f-learner-p0: IDENTICAL\n  odd line IDENTICAL here"),
])
def test_viz2_control_a_line_in_no_runs_shape_is_refused(tree, old, new):
    replace_in(tree, RECORDS + "/e1w/e1w-full/compare-output.txt", old, new)
    refused("VIZ-PARSE", viz.figures.card_v11, Reader(tree))


def test_viz2_control_a_record_folder_in_no_day_is_refused(tree):
    src = vf().path(tree, RECORDS + "/e1w")
    shutil.copytree(src, vf().path(tree, RECORDS + "/zz"))
    refused("VIZ-RECORD-PAIR", viz.figures.card_v11, Reader(tree))
