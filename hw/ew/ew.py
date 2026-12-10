"""Parcel EW's two stages on the card, the desktop's side (round 10; docs/host/ew.md): E1W, stage E1 in white noise,
and E2W, the colour try's stream with a longer training stretch, each for the learner that whitens.

    python hw/ew/ew.py layouts       each stage's and form's layout as the card runs it: its figures, its scripts, its
                                     cut and its runs (no frame drawn; a few seconds)

Run from the repository's root. DESKTOP ONLY: this file imports the model, the statistics package and the experiments
as EW states them (tests/test_ew_e1w.py, tests/test_ew_e2w.py, with E1F's, E2F's and E2K's scripts beside them).
Nothing the box runs imports it.

THIS IS THE FIRST PART: the layouts, the scripts with the learner's order, the cut into pieces and the runs of each
form, and the learner's run loop. The cases, the model's expectations and the judge (`cases`, `expect`, `compare`,
and the stand-in's day) follow once LRN-W's learner and the definition's two rows are in the tree.

OTHER PARCELS' CODE WHERE IT FITS, imported and not edited (the lead's ruling R7, 2026-12-10 06:04):
  - E2W: hw/e2k/e2k.py's cut, `pieces_of`, `schedule_of`, `check_schedules` and `replay_of`, each of which takes its
    layout as an argument; its refusals are E2K's, `E2KRefusal`, under E2K's names.
  - E1W: hw/e1f/e1f.py's `layout`, taken whole and given the order's operation, and hw/e2c/e2c.py's cut,
    `pieces_of` and `schedules_of`; their refusals are E2C's, `E2CRefusal`.
EW declares no refusal name of its own: its lines raise `E2KRefusal` under E2K's names (CASE_SET, SCRIPT_WINDOW).

THE ORDER. The learner of round 10 whitens at the order in force when an update is named (LRN-W's interface, ruled
06:04): the host writes `lrn_order`, and the model's script takes ("order", p). Every learner script here begins with
("order", p) at next index 0, before the first update, which E2F's and E1F's canonical placement also names at 0: the
order 2 for the named learner, and the order 0 for v1.0's learner (E2W's full form, R6). The order is written in both,
since `lrn_order` is not cleared by the learner's own reset and a run that follows another on the card would otherwise
take the last order written. A learner made by the model starts at order 0, so ("order", 0) first changes nothing of a
v1.0 run.

THE RUN LOOP (`learner_run`). E2K's (hw/e2k/e2k.py), with the operation "order" and the latch the update's own name.
E2K's and LRN-C's loops know update, commit and reset (and write_shadow), and latch every unmade update as
QUANTISE_INPUT; the whitening learner names an unmade update QUANTISE_INPUT or WHITEN_LAW (`updates[i]["name"]`). A
whitening run of EW's goes through this loop and through none of theirs (the round's ledger, EW.md, 06:14; accepted
by the lead the same morning).

WHAT IT CANNOT SEE: anything the card does; this part draws no frame but in the loop's own tests.
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from model import learner as ML  # noqa: E402
from model.refusal import Refusal  # noqa: E402

import test_e2f_drift as F  # noqa: E402  E2F's script, windows and placements, over any number of blocks
import test_ew_e1w as W1  # noqa: E402  E1W as EW states it
import test_ew_e2w as W2  # noqa: E402  E2W as EW states it

from hw.e1f import e1f as K1  # noqa: E402  E1F's layout and E2C's code through it
from hw.e2c import e2c as X  # noqa: E402  E2C's cut, for E1W
from hw.e2k import e2k as K2  # noqa: E402  E2K's cut, for E2W
from hw.e2k.errors import E2KRefusal  # noqa: E402

STAGES = ("e1w", "e2w")
FORMS = ("short", "full")
SCRIPT_OPS = ("order", "update", "commit", "reset")
ORDERS = (0, W2.ORDER)                  # the orders EW's experiments run: v1.0's learner and the named one
MOST = K2.MOST                          # 7,894,923 frames under s16x1: a piece beside its replay in one segment


# ------------------------------------------------------------------ the scripts, with the learner's order

def with_order(script, windows, order):
    """A script and its windows with ("order", `order`) first. Its window is [0, the first update's placement]: the
    order an update whitens by is the one in force at its naming, so the write lands before the first naming, and in
    the host's order before it at the same index."""
    if order not in ORDERS:
        raise E2KRefusal("CASE_SET", "an order of %r: EW's experiments run %s" % (order, " and ".join(map(str, ORDERS))))
    first = next(op["after"] for op in script if op["op"] == "update")
    return [{"op": "order", "arg": order, "after": 0}] + [dict(op) for op in script], \
        [[0, first]] + [list(w) for w in windows]


def check_script(name, script, windows):
    """CASE_SET for a script that is not EW's form: the order's operation first, at 0, of one of ORDERS, and no other;
    then E2F's or E1F's operations, each {"op", "arg", "after"} with int arg and after, the afters rising.
    SCRIPT_WINDOW for an operation placed outside its window."""
    if len(script) != len(windows) or not script:
        raise E2KRefusal("CASE_SET", "%s has %d operations and %d windows" % (name, len(script), len(windows)))
    if script[0].get("op") != "order" or script[0].get("after") != 0 or script[0].get("arg") not in ORDERS:
        raise E2KRefusal("CASE_SET", "%s begins with %r, not the learner's order at 0" % (name, script[0]))
    last = 0
    for k, (op, (lo, hi)) in enumerate(zip(script, windows)):
        if (not isinstance(op, dict) or set(op) != {"op", "arg", "after"} or op["op"] not in SCRIPT_OPS
                or (op["op"] == "order") != (k == 0) or type(op["arg"]) is not int or type(op["after"]) is not int
                or op["after"] < last):
            raise E2KRefusal("CASE_SET", "%s's operation %d is %r: EW's are the order first, then %s with an int arg, "
                             "afters rising" % (name, k, op, ", ".join(SCRIPT_OPS[1:])))
        last = op["after"]
        if (lo is not None and op["after"] < lo) or (hi is not None and op["after"] > hi):
            raise E2KRefusal("SCRIPT_WINDOW", "%s's operation %d (%s %d) is placed at %d, outside its window [%s, %s]"
                             % (name, k, op["op"], op["arg"], op["after"], lo, hi))
    return script


def model_script(script):
    """A layout's script as `model.run.learning` takes it: {next index: [(op, arg), ...]} in the host's order."""
    out = {}
    for op in script:
        out.setdefault(op["after"], []).append((op["op"], op["arg"]))
    return out


# ------------------------------------------------------------------ E2W: a form as a layout, its pieces and its runs

def layout_e2w(p, form, listing, changed_at=None):
    """One form of E2W as the card runs it, from its plan `p` (`test_ew_e2w.plan`, or `make_plan` for a small one) and
    its recordings' listing: the schedule; E2F's script over the plan's blocks at its canonical placements, with the
    order 2 first (`script`) and with the order 0 first (`script0`, v1.0's learner); the cut's bounds from H (the
    short form H alone; the full form H and B); the probe; the named set's epoch; and the short form's changed
    sample, local to its held piece (E2K's)."""
    if form not in FORMS:
        raise E2KRefusal("CASE_SET", "there is no form %r: %s" % (form, " or ".join(FORMS)))
    ops, wins, placed = F.the_script(p)
    base = [dict(o, after=a) for o, a in zip(ops, placed)]
    script, windows = with_order(base, wins, W2.ORDER)
    script0, windows0 = with_order(base, wins, 0)
    held = p["length"] - p["A"]
    if changed_at is None:
        changed_at = K2.CHANGED_AT if held > 2 * K2.CHANGED_AT else held // 2 + 17
    return {"stage": "e2w", "form": form, "plan": dict(p), "H": p["A"], "B": p["B"], "L": p["length"],
            "bounds": [p["A"]] if form == "short" else [p["A"], p["B"]], "listing": [dict(e) for e in listing],
            "schedule": W2.schedule_for(p), "script": script, "windows": windows, "script0": script0,
            "windows0": windows0, "probe": [p["probe"][0], p["probe"][1] - p["probe"][0]],
            "named_epoch": p["blocks"], "changed_at": changed_at}


def check_layout_e2w(lay):
    """A layout of E2W's: its scripts EW's form, each operation inside its window, and the order-0 script the named
    one but for its first operation's order."""
    check_script("the script", lay["script"], lay["windows"])
    check_script("the order-0 script", lay["script0"], lay["windows0"])
    if lay["script"][0]["arg"] != W2.ORDER or lay["script0"][0]["arg"] != 0 or lay["script"][1:] != lay["script0"][1:]:
        raise E2KRefusal("CASE_SET", "the two scripts are not the order %d's and the order 0's of one script"
                         % W2.ORDER)
    return lay


def pieces_e2w(lay, most=MOST):
    """(the learner's pieces, the held pieces): E2K's cut (`hw.e2k.e2k.pieces_of`), its schedules checked to join."""
    learner, held = K2.pieces_of(lay, most)
    K2.check_schedules(lay, learner, held)
    return learner, held


def runs_e2w(lay):
    """The form's runs, in the card day's order: dicts of name, case, blob, epoch, kind (learn or load), script, order
    and model (None for the control). E2K's runs (`hw.e2k.e2k.runs_of`), the learner's scripts EW's; in the full form,
    v1.0's learner too (R6): its first piece, 0 to B, with the order-0 script, which the probe and the training's
    replay read."""
    form = lay["form"]
    f = form[0]
    learner, held = pieces_e2w(lay)
    one = len(held) == 1

    def name(what, q):
        return "%s-%s%s" % (f, what, "" if one else "-p%d" % q)
    out = [{"name": name("learner", 0), "case": "%s/learner" % form, "blob": "frozen.blob", "epoch": 0, "kind": "learn",
            "script": "script-%s.json" % form, "order": W2.ORDER, "model": "named"}]
    for q, pc in enumerate(held):
        if q:
            out.append({"name": name("named", q), "case": "%s/%s" % (form, pc.name), "blob": "named-%s.blob" % form,
                        "epoch": lay["named_epoch"], "kind": "load", "script": "-", "order": None, "model": "named"})
    for model in ("frozen", "whitened"):
        for q, pc in enumerate(held):
            out.append({"name": name(model, q), "case": "%s/%s" % (form, pc.name), "blob": model + ".blob", "epoch": 0,
                        "kind": "load", "script": "-", "order": None, "model": model})
    if form == "short":
        out.append({"name": "s-changed", "case": "short/changed", "blob": "whitened.blob", "epoch": 0, "kind": "load",
                    "script": "-", "order": None, "model": None})
    else:
        out.append({"name": "f-learner0-p0", "case": "full/learner", "blob": "frozen.blob", "epoch": 0, "kind": "learn",
                    "script": "script0-full.json", "order": 0, "model": "reset"})
    return out


# ------------------------------------------------------------------ E1W: E1F's layout, with the order

def layout_e1w(p, form, moved=None):
    """One form of E1W as the card runs it: E1F's layout (`hw.e1f.e1f.layout`) of E1W's plan, every learner script
    (the form's, and the short form's moved control) with the order 2 first."""
    lay = K1.layout(p, form, moved)
    lay["script"], lay["windows"] = with_order(lay["script"], lay["windows"], W1.ORDER)
    lay["intended"] = [None] + list(lay["intended"])
    if "moved" in lay:
        m = lay["moved"]
        m["script"], m["windows"] = with_order(m["script"], m["windows"], W1.ORDER)
        m["intended"] = [None] + list(m["intended"])
    lay["stage"] = "e1w"
    return lay


def check_layout_e1w(lay):
    """E1F's keys and cut (`hw.e2c.e2c.LAYOUT_KEYS`), and each learner script EW's form, inside its windows."""
    missing = [k for k in X.LAYOUT_KEYS if k not in lay]
    if missing:
        raise E2KRefusal("CASE_SET", "the layout has no %s" % ", ".join(missing))
    if not lay["bounds"] or lay["bounds"][0] != lay["H"] or not lay["H"] < lay["B"] < lay["L"]:
        raise E2KRefusal("CASE_SET", "the cut's first bound is %r and H, B, L are %d, %d, %d: the cut starts at H"
                         % (lay["bounds"][:1], lay["H"], lay["B"], lay["L"]))
    check_script("the script", lay["script"], lay["windows"])
    if "moved" in lay:
        check_script("the moved script", lay["moved"]["script"], lay["moved"]["windows"])
    return lay


def pieces_e1w(lay):
    """(the learner's piece, the held pieces) and their schedules: E2C's cut (`hw.e2c.e2c.pieces_of`)."""
    learner, held = X.pieces_of(lay)
    X.schedules_of(lay, learner, held)
    return learner, held


def runs_e1w(lay):
    """E1F's runs of the form (`hw.e1f.e1f.runs_of`), each learner run's order 2."""
    _learner, held = pieces_e1w(lay)
    return [dict(r, order=W1.ORDER if r["learn"] else None) for r in K1.runs_of(lay, held)]


def stated_layouts(listings=None):
    """Every stage's and form's layout as EW states them. E2W's needs its recordings' listing: the committed one
    unless `listings` gives it."""
    out = {}
    for form in FORMS:
        out[("e1w", form)] = layout_e1w(W1.plan(form), form)
        listing = (listings or {}).get(form) or W2.committed_recordings(form)
        out[("e2w", form)] = layout_e2w(W2.plan(form), form, listing)
    return out


# ------------------------------------------------------------------ the learner's run loop

def learner_run(injected, truth, blob, script, update_frames, count_bits, sink, epoch=0, stop=None,
                learner_class=ML.Learner):
    """E2K's `learner_run` (hw/e2k/e2k.py) with the learner's order: operation k made when the learner's next index is
    script[k]["after"]; ("order", p) made by `learner.order`; an operation that lands on a latched name not made and
    given it; each record handed to `sink`. The latch is an unmade update's own name (`updates[i]["name"]`,
    QUANTISE_INPUT or WHITEN_LAW); a learner whose updates carry no name is v1.0's, whose one unmade update is
    QUANTISE_INPUT. With `stop`, the run ends when the next index reaches it. Returns {"learner", "outcomes",
    "latch"}."""
    learner = learner_class(blob, truth, update_frames, count_bits, epoch)
    do = {"update": learner.update, "commit": learner.commit, "reset": learner.reset}
    if hasattr(learner, "order"):
        do["order"] = learner.order
    outcomes, latch, state, k = [], [], {"seen": 0}, 0
    stream = iter(injected)

    def finishes():
        while state["seen"] < len(learner.updates) and learner.updates[state["seen"]]["outcome"] is not None:
            u = learner.updates[state["seen"]]
            if u["outcome"] == "unmade":
                latch.append(u.get("name") or "QUANTISE_INPUT")
            state["seen"] += 1

    while True:
        index = learner.next_index
        if stop is not None and index >= stop:
            break
        finishes()
        while k < len(script) and script[k]["after"] == index:
            op = script[k]
            if op["op"] not in do:
                raise E2KRefusal("CASE_SET", "operation %d is %r, which this learner does not make" % (k, op["op"]))
            if latch:
                outcomes.append(latch[0])
            else:
                try:
                    do[op["op"]](op["arg"])
                    outcomes.append(None)
                except Refusal as e:
                    outcomes.append(e.name)
                finishes()
            k += 1
        try:
            frame = next(stream)
        except StopIteration:
            break
        sink(learner.step(frame))
    if stop is None and k != len(script):
        raise E2KRefusal("SCRIPT_WINDOW", "operation %d is placed at %d, which the stream never reached"
                         % (k, script[k]["after"]))
    return {"learner": learner, "outcomes": outcomes, "latch": latch}


# ------------------------------------------------------------------ the command

def describe(lays):
    """Each layout's figures, one line a run."""
    for (stage, form), lay in sorted(lays.items()):
        runs = runs_e1w(lay) if stage == "e1w" else runs_e2w(lay)
        yield ("%s %s: H %d, B %d, L %d; bounds %s; %d operations with the order first; named epoch %d; %d runs"
               % (stage, form, lay["H"], lay["B"], lay["L"], lay["bounds"], len(lay["script"]), lay["named_epoch"],
                  len(runs)))
        learner, held = pieces_e1w(lay) if stage == "e1w" else pieces_e2w(lay)
        for pc in ([learner] if stage == "e1w" else learner) + list(held):
            label = pc.name if hasattr(pc, "name") else "p%s" % (pc.number,)
            yield "  piece %s: frames %d to %d, %d frames" % (label, pc.first, pc.first + pc.frames, pc.frames)
        for r in runs:
            yield "  run %s: %s, %s at epoch %d, order %s" % (r["name"], r["case"], r["blob"], r["epoch"], r["order"])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["layouts"]:
        for line in describe(stated_layouts()):
            print(line)
        return 0
    print(__doc__.split("\n\n")[1], file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
