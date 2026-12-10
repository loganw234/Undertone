"""E1W on the card, the desktop's side (round 10, parcel EW; docs/host/ew.md, "E1W's card day"): the cases, the model's
expectations, the stand-in's day, and the judging of the card's records.

    python hw/ew/e1w.py cases   <folder> --form short             the short form's cases, held to E1W's own short run
    python hw/ew/e1w.py cases   <folder> --form full --software P  the full form's, held to E1W's full part P (the lead's)
    python hw/ew/e1w.py expect  <folder> --form F [--part P]       as E1F's: learner, held-p<q>, stream, then join
    python hw/ew/e1w.py compare <folder> <runs folder> --form F    the card's records judged; exit 0 only on PASS
    python hw/ew/e1w.py short   <folder>                           the short form through every step, the card the first
                                                                   size's stand-in (not in the gate)

Run from the repository's root. DESKTOP ONLY: it imports the model, the statistics package and the experiment as EW
states it (tests/test_ew_e1w.py) and its judge (tests/test_ew_judge.py). Nothing the box runs imports it.

E1F'S CODE WHERE IT FITS (hw/e1f/e1f.py, imported and not edited; the lead's ruling R7): the blobs, the counts by hand,
the runs and their models, the held pieces' and the continuous stream's expectations, the premise (`join`), the head of
a run's records, the probe's, the blank stretch's and the reads' lines, and the control s-moved's line; and through it
E2C's (hw/e2c/e2c.py): the JSON helpers, the cut, the order file, the records' sink `Hashed`, the layout a folder holds,
the card's reads, the operations' and the end registers' lines. EW's layout, the order first in every learner script,
is hw/ew/ew.py's. WHAT IS EW'S OWN, because E1F's runs the learner through hw/lrnc/windows.py's `run_script`, which
makes no order, and binds E1F's experiment at import: the model's learner run (hw/ew/order.py's loop over the layout's
noise and injector), the named set, the cases, the learner's expectations and their edges, the remake, the card's part
and its judge, the compare, and the stand-in's day.

WHAT E1W ADDS TO E1F'S DAY: every learner script begins with ("order", 2) at next index 0, each learner run is handed
`--order-max 2`; for each learner run, `order_line` and the order's rows at the end (hw/ew/order.py); the experiment's
part on the card's reads is E1W's `evaluate` (the full form's with its second pass at order 0, from the model), held to
the software part field by field, E1W's verdict the software's, and E1W's judge (`test_ew_judge.judge_e1w`) printing its
output on the software part byte for byte.

WHAT IS JUDGED, and on what authority (docs/model/ew.md). BIT IDENTITY, the model's: every record of every run, each
operation's outcome and its bracket, the learner's registers at the end with the order's two rows, the blank stretch,
and the set the probe solves from the card's own score words. THE PREMISE OF THE PIECES, the statistics': every read of
every piece equal to the statistics' read of the continuous stream there. Nothing here is evidence about sensitivity.
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for _p in (ROOT, os.path.join(ROOT, "tests")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import numpy as np  # noqa: E402

from spec import constants as C  # noqa: E402
from model import inject, source  # noqa: E402
from model import learner as ML  # noqa: E402
from model import records as MR  # noqa: E402
from model import run as MRun  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats.errors import StatRefusal  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402

import test_ew_e1w as W1  # noqa: E402  E1W as EW states it
import test_ew_judge as J  # noqa: E402  E1W's judge

from hw.e0c import pieces as P0  # noqa: E402
from hw.e1f import e1f as K1  # noqa: E402  E1F's card code, where it takes its layout or folder as an argument
from hw.e2c import e2c as X  # noqa: E402  E2C's card code, through E1F's
from hw.e2c.errors import E2CRefusal  # noqa: E402
from hw.e2k import e2k as K2  # noqa: E402  the judge's output compared byte for byte (`judge_differs`)
from hw.e2k.errors import E2KRefusal  # noqa: E402
from hw.ew import ew as EW  # noqa: E402  E1W's layout and runs
from hw.ew import order as O  # noqa: E402  the order's script, the model's run loop, the stand-in cards
from hw.lrnc import windows as W  # noqa: E402  the edges' placements

PROFILE, TAPS, GRID = K1.PROFILE, K1.TAPS, K1.GRID
BLOCK, RECORD_BYTES = K1.BLOCK, K1.RECORD_BYTES
FORMS, MODELS = K1.FORMS, K1.MODELS
FREE_FLOOR = K1.FREE_FLOOR
ORDER_MAX = C.LEARN_ORDER_MAX           # every learner run's --order-max: the learner is made at the definition's bound
PART_KEYS = K1.PART_KEYS + ("stage", "order", "law_frac_bits", "update_order", "update_name", "law", "order0",
                            "order0_equals_trainer")

read_json, write_json, read_bytes, write_bytes, say = X.read_json, X.write_json, X.read_bytes, X.write_bytes, X.say
sha, blob_hash = X.sha, X.blob_hash


def renamed(line):
    """A line of E1F's code, under E1W's name."""
    return "== E1W " + line[len("== E1F "):] if line.startswith("== E1F ") else line


# ------------------------------------------------------------------ the model's learner run

def model_run(lay, frames, schedule, script, placed, sink=None, learner_class=ML.Learner, stop=None):
    """The model's learner run of a layout's stream, frames 0 to `frames`, from the blank set, with `script` at
    `placed`: E1F's `model_run` with the order, hw/ew/order.py's loop over the layout's noise and injector. `sink`,
    when given, is handed each record's canonical bytes; with `stop`, the run ends when the next index reaches it.
    Returns the loop's {"learner", "outcomes", "latch"}."""
    noise = source.Noise(PROFILE, lay["seed"], lay["sigma"][0], lay["sigma"][1], frames)
    injected, truth = inject.inject(PROFILE, noise, schedule, frames)
    ops = [dict(op, after=a) for op, a in zip(script, placed)]
    return O.learner_run(injected, truth, K1.blank_blob(), ops, lay["update_frames"], lay["count_bits"],
                         (lambda rec: None) if sink is None else (lambda rec: sink(MR.pack("score", rec))), 0,
                         stop=stop, learner_class=learner_class)


def summary_of(got, lay):
    """E2C's summary of a learner run (outcomes, end registers, updates, resets), with the order's two rows at the end
    and each update's order, name and law."""
    s = X.summary_of(got, lay)
    learner = got["learner"]
    s["end"].update(lrn_order=learner.order_in_force, lrn_cap_order=learner.order_max)
    for row, u in zip(s["updates"], learner.updates):
        row.update(order=u.get("order"), name=u.get("name"), law=W1.law_of(u))
    return s


def named_set(lay):
    """The set the model's learner makes at its update, over [0, H) at the canonical placements, the order first; and
    the epoch the core holds at H. NAMED_SET if the update made no set."""
    sink = X.Hashed(BLOCK)
    got = model_run(lay, lay["H"], X.training_schedule(lay), lay["script"], [op["after"] for op in lay["script"]], sink)
    updates = got["learner"].updates
    if not updates or updates[-1]["blob"] is None:
        raise E2CRefusal("NAMED_SET", "the learner's update made no set")
    if sink.epoch != lay["named_epoch"]:
        raise E2CRefusal("CASE_SET", "the core holds epoch %r at H, not the layout's named epoch %d"
                         % (sink.epoch, lay["named_epoch"]))
    return updates[-1]["blob"]


# ------------------------------------------------------------------ the cases

def cases(folder, layouts, software):
    """Every case of the card day under `folder`, for each form of `layouts` ({form: EW's E1W layout}): E1F's `cases`
    with EW's layout check and runs, the named set made with the order, cases.json's "order" and "order_max" (the box
    script hands the latter to every learner run). `software` maps a form to its E1W software part, whose named set
    the one made here must be (NAMED_SET otherwise). Returns {form: [runs]}."""
    os.makedirs(folder, exist_ok=True)
    write_json(os.path.join(folder, "table.json"), X.table())
    write_bytes(os.path.join(folder, "blank.blob"), K1.blank_blob())
    write_bytes(os.path.join(folder, "matched.blob"), K1.matched_blob())
    forms, out = {}, {}
    for form, lay in layouts.items():
        EW.check_layout_e1w(lay)
        if lay["form"] != form or lay.get("stage") != "e1w":
            raise E2CRefusal("CASE_SET", "the layout handed as %s is of form %s, stage %s" % (form, lay["form"],
                                                                                             lay.get("stage")))
        learner, held = X.pieces_of(lay)
        mine, theirs = X.schedules_of(lay, learner, held)
        named = named_set(lay)
        part = software.get(form)
        reference = part.get("blob_sha256") if isinstance(part, dict) and part.get("stage") == "e1w" else None
        if reference is None:
            raise E2CRefusal("NAMED_SET", "%s: no E1W software part's named set to hold the set made here to" % form)
        if blob_hash(named) != reference:
            raise E2CRefusal("NAMED_SET", "%s: the named set made here is %s; the software part's is %s"
                             % (form, blob_hash(named), reference))
        write_json(os.path.join(folder, "software-%s.json" % form), part)
        write_bytes(os.path.join(folder, "named-%s.blob" % form), named)
        write_json(os.path.join(folder, "script-%s.json" % form), X.placed_ops(lay["script"]))
        if "moved" in lay:
            write_json(os.path.join(folder, "script-%s-moved.json" % form), X.placed_ops(lay["moved"]["script"]))
        common = {"profile": PROFILE, "sigma": list(lay["sigma"]), "count_bits": lay["count_bits"],
                  "update_frames": lay["update_frames"], "spec_sha256": C.SPEC_SHA256}
        for piece, sched, case in [(learner, mine, "%s/learner" % form)] + [
                (p, s, "%s/held-p%d" % (form, p.number)) for p, s in zip(held, theirs)]:
            d = os.path.join(folder, case)
            write_json(os.path.join(d, "piece.json"), dict(common, first=piece.first, frames=piece.frames,
                                                           seed=piece.seed, truth=len(sched)))
            write_json(os.path.join(d, "schedule.json"), sched)
        runs = EW.runs_e1w(lay)
        with open(os.path.join(folder, "order-%s.txt" % form), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(X.order_line(r) for r in runs) + "\n")
        records = sum(r["frames"] for r in runs) * RECORD_BYTES
        truth = dict([("%s/learner" % form, len(mine))] + [("%s/held-p%d" % (form, p.number), len(s))
                                                            for p, s in zip(held, theirs)])
        forms[form] = {"seed": lay["seed"], "H": lay["H"], "B": lay["B"], "L": lay["L"], "bounds": list(lay["bounds"]),
                       "learner_frames": learner.frames, "named_epoch": lay["named_epoch"],
                       "named_sha256": blob_hash(named), "plan": dict(lay["plan"]),
                       "order": W1.ORDER, "order_max": ORDER_MAX,
                       "windows": [list(w) for w in lay["windows"]], "intended": list(lay["intended"]),
                       "probe": list(lay["probe"]), "end_counts": dict(lay["end_counts"]),
                       "runs": [r["name"] for r in runs], "frames": sum(r["frames"] for r in runs),
                       "records_bytes": records, "truth": sum(truth[r["case"]] for r in runs),
                       "longest_buffer_bytes": max(r["frames"] for r in runs) * C.MEMORY_SLOT_BYTES + P0.GUARD,
                       "box_needs_bytes": FREE_FLOOR + records * 5 // 4,
                       "moved": None if "moved" not in lay else {
                           "windows": [list(w) for w in lay["moved"]["windows"]],
                           "intended": list(lay["moved"]["intended"]), "predicted": dict(lay["moved"]["predicted"])}}
        out[form] = runs
    path = os.path.join(folder, "cases.json")
    if os.path.exists(path):                    # one form's cases made after the other's keep the other's
        before = read_json(path)
        if before.get("spec_sha256") != C.SPEC_SHA256 or before.get("stage") != "e1w":
            raise E2CRefusal("CASE_SET", "%s holds cases of another definition or stage" % path)
        forms = dict(before["forms"], **forms)
    write_json(path, {"stage": "e1w", "forms": forms, "spec_sha256": C.SPEC_SHA256, "record_bytes": RECORD_BYTES})
    return out


def layout_of_folder(folder, form):
    """E2C's layout of a cases folder, held to be E1W's: the stage, and the script beginning with the order."""
    got = read_json(os.path.join(folder, "cases.json"))
    if got.get("stage") != "e1w" or got.get("spec_sha256") != C.SPEC_SHA256:
        raise E2CRefusal("CASE_SET", "%s holds no E1W cases of this definition" % folder)
    lay, info = X.layout_of_folder(folder, form)
    if not lay["script"] or lay["script"][0].get("op") != "order" or lay["script"][0].get("arg") != info["order"]:
        raise E2CRefusal("CASE_SET", "the %s form's script does not begin with the order %r" % (form, info["order"]))
    return lay, info


# ------------------------------------------------------------------ the expectations

def edge_runs(lay, script, wins):
    """The model's runs of [0, H) with every operation at its window's lo, and at its hi (hw/lrnc/windows.py's
    `edge_placements`), each required to be the canonical run there: records, outcomes, end registers, updates. The
    order's window ends with the update's, so at hi both land there, the order first."""
    sched = X.training_schedule(lay)
    canonical = [op["after"] for op in script]
    low, high = W.edge_placements(script, [tuple(w) for w in wins], lay["H"])
    found, base = {}, None
    for edge, placed in (("canonical", canonical), ("lo", low), ("hi", high)):
        s = X.Hashed(BLOCK)
        got = model_run(lay, lay["H"], sched, script, placed, s)
        h = s.done()
        mine = (h["sha256"], summary_of(got, lay))
        if base is None:
            base = mine
        found[edge] = {"placed": placed, "sha256": h["sha256"], "same": mine == base}
        if mine != base:
            raise E2CRefusal("EDGES_DIFFER", "every operation at its %s (%r) gives another run over [0, H): records %s, "
                             "outcomes %r" % (edge, placed, h["sha256"], mine[1]["outcomes"]))
    return found


def _expect_learner(folder, lay, info, r, script, wins, intended, block, out):
    """One learner run's expectation (E1F's, with the order): the canonical run, and for the form's own script its
    edges over [0, H)."""
    sched = read_json(os.path.join(folder, r["case"], "schedule.json"))
    piece = read_json(os.path.join(folder, r["case"], "piece.json"))
    sink = X.Hashed(block, 0, lay["H"], keep=lay["H"])
    got = model_run(lay, piece["frames"], sched, script, [op["after"] for op in script], sink)
    hashes = sink.done()
    summary = summary_of(got, lay)
    latched = [k for k, o in enumerate(got["outcomes"]) if o in ("QUANTISE_INPUT", "WHITEN_LAW")]
    if latched:
        raise E2CRefusal("SCRIPT_LATCH", "%s: operation %d lands on an unmade update's %s"
                         % (r["name"], latched[0], got["outcomes"][latched[0]]))
    if got["outcomes"] != list(intended):
        raise E2CRefusal("SCRIPT_WINDOW", "%s: the model's outcomes at the canonical placement are %r, not the "
                         "layout's %r" % (r["name"], got["outcomes"], list(intended)))
    if summary["end"]["counts"] != info["end_counts"]:
        raise E2CRefusal("COUNTS_BY_HAND", "%s: the model's counts at the end %r; by hand %r"
                         % (r["name"], summary["end"]["counts"], info["end_counts"]))
    if summary["end"]["lrn_order"] != info["order"] or any(u["order"] != info["order"] for u in summary["updates"]):
        raise E2CRefusal("CASE_SET", "%s: the learner's order at its update and end is not %d" % (r["name"],
                                                                                                info["order"]))
    edges = {}
    if r["model"] == "named":
        if summary["updates"][-1]["blob_sha256"] != info["named_sha256"]:
            raise E2CRefusal("NAMED_SET", "%s: the learner's set is %s, not the cases' named set %s"
                             % (r["name"], summary["updates"][-1]["blob_sha256"], info["named_sha256"]))
        edges = edge_runs(lay, script, wins)
    exp = dict(hashes, name=r["name"], case=r["case"], blob=r["blob"], epoch=r["epoch"], learn=True, first=0,
               frames=piece["frames"], model=r.get("model"), script=script, windows=[list(w) for w in wins],
               margins=W.margins(script, wins), edges=edges, kept=len(sink.kept) // RECORD_BYTES,
               reads=X._reads_meta(sink.reads), spec_sha256=C.SPEC_SHA256, **summary)
    write_bytes(os.path.join(folder, "expect", r["name"] + ".kept.bin"), bytes(sink.kept))
    write_bytes(os.path.join(folder, "expect", r["name"] + ".reads.bin"), K1._reads_bin(sink.reads))
    write_json(os.path.join(folder, "expect", r["name"] + ".json"), exp)
    out("expect %s: %d records, %s; %d operations as the layout intends; counts at the end %r; order %d" % (
        r["name"], exp["records"], exp["sha256"][:16], len(script), summary["end"]["counts"],
        summary["end"]["lrn_order"]))
    return exp


def expect(folder, form, part=None, block=BLOCK, out=say):
    """The expectations of a form, or of one part of it, as E1F's `expect`: "learner" (EW's, with the order),
    "held-p<q>" and "stream" (E1F's), "join" (E1F's premise). With no part, all of them, then the join."""
    lay, info = layout_of_folder(folder, form)
    os.makedirs(os.path.join(folder, "expect"), exist_ok=True)
    order = X.read_order(folder, form)
    held_cases = sorted({r["case"] for r in order if not r["learn"]})
    parts = ["learner"] + [c.split("/")[1] for c in held_cases] + ["stream", "join"] if part is None else [part]
    for p in parts:
        if p == "learner":
            for r in [x for x in order if x["learn"]]:
                src = lay if K1.model_of(r) == "named" else lay["moved"]
                _expect_learner(folder, lay, info, dict(r, model=K1.model_of(r)), src["script"], src["windows"],
                                src["intended"], block, out)
        elif p == "stream":
            K1._expect_stream(folder, lay, block, out)
        elif p == "join":
            K1.join(folder, form, out)
        elif "%s/%s" % (form, p) in held_cases:
            K1._expect_held(folder, lay, "%s/%s" % (form, p), block, out)
        else:
            raise E2CRefusal("CASE_SET", "no part %r of the %s form: learner, %s, stream or join"
                             % (p, form, ", ".join(c.split("/")[1] for c in held_cases)))


# ------------------------------------------------------------------ the card's side

def remake(folder, form, r, exp):
    """E1F's `remake`, a learner run's records made again by EW's loop: (first, count) -> the model's canonical bytes
    of those records of the run."""
    if not exp["learn"]:
        return K1.remake(folder, form, r, exp)

    def make(first, count):
        if exp.get("kept") and first + count <= exp["kept"]:
            return read_bytes(os.path.join(folder, "expect", r["name"] + ".kept.bin"))[
                first * RECORD_BYTES:(first + count) * RECORD_BYTES]
        got, n = bytearray(), [0]

        def sink(data):
            if first <= n[0] < first + count:
                got.extend(data)
            n[0] += 1
        lay, _info = layout_of_folder(folder, form)
        sched = read_json(os.path.join(folder, r["case"], "schedule.json"))
        model_run(lay, exp["frames"], sched, exp["script"], [op["after"] for op in exp["script"]], sink,
                  stop=first + count)
        return bytes(got)
    return make


def card_part(lay, card, form):
    """E1W's own part made from the card: `test_ew_e1w.evaluate`, run on what the card gave and on the model where the
    card gives nothing (E1F's `card_part`, E1W's evaluation).
      - FROM THE CARD: the learner's records before H, the named model's reads, the matched filter's reads (handed to
        E1F's `evaluate` as its `matched_reads`), each operation's outcome at its canonical placement, and the flags
        of the learner's path.
      - FROM THE MODEL: the continuous stream's frames, the learner's run of [0, H) at the order 2, the script E1W's
        (`test_ew_e1w.ordered`), and in the full form the second pass at order 0 (`second_pass`).
    Returns the part, as JSON reads it back."""
    p = lay["plan"]
    h = p["A"]
    noise, train, held = X.continuous(lay)
    head = [r for r in lay["schedule"] if r["index"] < h]
    ops, placed = W1.ordered(p, W1.ORDER)               # the software's script and placements (`test_ew_e1w.measure`)
    _recs, _truth, outcomes, learner = MRun.learning(((int(v),) for v in noise[:h]), head, h, K1.blank_blob(),
                                                     W1.E2F.placed_script(ops, placed), p["update_frames"],
                                                     W1.E1F.COUNT_BITS)
    del _recs
    got = {"plan": p, "head": card["head"], "learner": learner, "reads": card["named"],
           "outcomes": [(at, op, arg, name) for (at, op, arg, _model), name in zip(outcomes, card["outcomes"])],
           "train": np.frombuffer(train.tobytes(), dtype=np.int16),
           "held": np.frombuffer(held.tobytes(), dtype=np.int16),
           "noise": np.frombuffer(noise.tobytes(), dtype=np.int16), "flags": card["flags"],
           "held_out_epochs": sorted({r["epoch"] for r in card["named"]}), "truth": lay["schedule"],
           "injection_sha256": MR.digest("truth", lay["schedule"])[0]}
    second = W1.second_pass(p, got) if W1.ORDER0_HOW[form] == "second pass" else None
    # E1W's `evaluate` calls E1F's without the matched filter's reads; on the card they are the card's, as E1F's own
    # card part hands them. E1F's `evaluate` is handed them for this one call, and put back whatever happens.
    original = W1.E1F.evaluate

    def evaluate(p_, got_, **kw):
        return original(p_, got_, matched_reads=card["matched"], **kw)
    W1.E1F.evaluate = evaluate
    try:
        part = W1.evaluate(p, got, second)
    finally:
        W1.E1F.evaluate = original
    return json.loads(json.dumps(part))


def e1w_verdict(part):
    """E1W's verdict on one part: PASS when its `holds` and `not_as_stated` find nothing. A part whose plan is not one
    of the stated forms (a small plan's, in the tests) is not judged by `not_as_stated`, and is said so."""
    name = part.get("name")
    reasons = W1.not_as_stated([part], (name,)) if name in FORMS else ["the plan %r is not one of E1W's stated forms"
                                                                        % (name,)]
    return ("PASS" if W1.holds(part) and not reasons else "FAIL"), reasons


def judge_output(parts, form):
    """E1W's own judge on `parts`, the form's alone: (what it printed, as text, and its exit code)."""
    printed = []
    code = J.judge_e1w(parts, (form,), out=printed.append)
    return "".join(x + "\n" for x in printed), code


def judge_lines(folder, form, lay, card):
    """E1W's evaluation on the card's reads (`card_part`): each field of the part the software part's, E1W's verdict
    the software part's, and E1W's judge's output on it its output on the software part byte for byte."""
    path = os.path.join(folder, "software-%s.json" % form)
    if not os.path.exists(path):
        line = "== E1W JUDGE: NOT RUN: no software part at %s" % path
        return [line], line
    software = read_json(path)
    try:
        part = card_part(lay, card, form)
    except (LearnRefusal, StatRefusal, Refusal, E2CRefusal, E2KRefusal) as e:
        line = "== E1W JUDGE: NOT the software's: E1W's evaluation refused the card's reads, %s: %s" % (e.name,
                                                                                                       e.detail)
        return [line], line
    except (KeyError, IndexError, ValueError, TypeError, AssertionError) as e:   # E1's split asserts its reads' indexes
        line = "== E1W JUDGE: NOT the software's: E1W's evaluation could not read the card's part (%s: %s)" % (
            type(e).__name__, e)
        return [line], line
    wrong = []
    for field in PART_KEYS:
        if part.get(field, "missing") != software.get(field, "missing"):
            wrong.append("%s %r where the software's is %r" % (field, part.get(field, "missing"),
                                                               software.get(field, "missing")))
    verdict, reasons = e1w_verdict(part)
    want, _theirs = e1w_verdict(software)
    if verdict != want:
        wrong.append("the verdict %s where the software's is %s (%s)" % (verdict, want, "; ".join(reasons[:3])))
    if wrong:
        line = "== E1W JUDGE: NOT the software's: %s" % "; ".join(wrong)
        return [line], line
    lines = ["== E1W JUDGE: every field of the part the software part's; E1W's verdict %s, the software's" % verdict]
    mine, code = judge_output([part], form)
    theirs, want_code = judge_output([software], form)
    why = K2.judge_differs(mine, code, theirs, want_code)
    if why:
        line = "== E1W JUDGE OUTPUT: NOT the software's: E1W's judge on the card's part: %s" % "; ".join(why)
        return lines + [line], line
    lines.append("== E1W JUDGE OUTPUT: E1W's judge (tests/test_ew_judge.py) on the card's part printed its output on "
                 "the software part byte for byte, %d lines, and returned %d, as it did there:" % (
                     len(mine.rstrip("\n").split("\n")), code))
    lines.extend("   " + x for x in mine.rstrip("\n").split("\n"))
    return lines, None


def compare(folder, runs_dir, form, out=print, e1w=True):
    """The judge (E1F's `compare`, with the order's lines and E1W's part). Prints its lines and the verdict; writes
    <runs>/card-e1w-<form>.json; returns 0 on PASS, else 1. `e1w=False` leaves E1W's judge on the card's reads out,
    for a test of another check; the verdict is then FAIL, "NOT RUN", whatever else holds."""
    lay, info = layout_of_folder(folder, form)
    lines, failed, found = [], [], {}
    named_flags, outcomes = 0, None
    premise_path = os.path.join(folder, "expect", "%s.json" % form)
    premise = read_json(premise_path) if os.path.exists(premise_path) else {}
    if premise.get("premise") != "EQUAL":
        lines.append("== E1W PREMISE %s: NOT EQUAL or not made (%s)" % (form, premise_path))
        failed.append(lines[-1])
    epochs = {"named": info["named_epoch"], "matched": 0}
    reads = dict((m, []) for m in MODELS)
    order = X.read_order(folder, form)
    learner_data = {}
    for r in order:
        exp = read_json(os.path.join(folder, "expect", r["name"] + ".json"))
        run_dir = os.path.join(runs_dir, r["name"])
        try:
            data = read_bytes(os.path.join(run_dir, "records.bin"))
            report = read_json(os.path.join(run_dir, "report.json"))
            log_path, log = run_dir.rstrip("/\\") + ".log", ""
            if os.path.exists(log_path):
                with open(log_path, encoding="utf-8", errors="replace") as fh:
                    log = fh.read()
        except (OSError, ValueError) as e:
            lines.append("== E1W RUN %s: NOT RUN or its files unreadable (%s)" % (r["name"], e))
            failed.append(lines[-1])
            found[r["name"]] = {"files": str(e)}
            continue
        ident = P0.compare_blocks(data, exp, remake(folder, form, r, exp))
        # The log's last line, as E2W's, E2K's and E3C's checks read it, where E1F's reads any line (VEW2's M15): every
        # log of E1F's and E2K's card days ends with run_case's PASS line.
        last = [x for x in log.split("\n") if x.strip()][-1:]
        passed = bool(last) and last[0].startswith("PASS host.run_case")
        ended = isinstance(report.get("run"), dict) and report["run"].get("records") == exp["records"] and passed
        flags = P0.flags_seen(data)
        head = "== E1W RUN %s: %s" % (r["name"], "IDENTICAL, %d records" % ident["records"] if ident["identical"]
                                      else "DIFFERENT: %r" % (ident["first"],))
        if flags != exp["flags"]:
            head += "; flags 0x%X seen where the model's are 0x%X" % (flags, exp["flags"])
        if not ended:
            said = (report.get("run") or {}).get("records") if isinstance(report.get("run"), dict) else None
            head += "; the run did not end with every record and its PASS line (%s)" % (
                report.get("refused") or report.get("deadline") or report.get("failed") or
                ("report.json says %r records of %d" % (said, exp["records"]) if said != exp["records"] else
                 "its log does not end with run_case's PASS line"))
        lines.append(head)
        ok = ident["identical"] and ended and flags == exp["flags"]
        bad = None if ok else head
        if r["learn"]:
            more, b1 = X.ops_lines(r["name"], exp, report)
            regs, b2 = X.registers_lines(r["name"], exp, report)
            o1, b3 = O.order_line(r["name"], (report.get("learner") or {}).get("ops"))
            o2, b4 = O.order_registers_line(r["name"], exp, report)
            lines += ["   " + x for x in more + regs + [o1, o2]]
            bad = bad or b1 or b2 or b3 or b4
            learner_data[r["name"]] = data
        if bad:
            failed.append(bad)
        if exp["model"] == "named":
            named_flags |= flags
        if r["name"] == order[0]["name"]:
            ops = (report.get("learner") or {}).get("ops")
            outcomes = [o.get("outcome") if isinstance(o, dict) else "MISSING" for o in ops] if isinstance(ops, list) \
                else None
        if exp["model"] is not None:
            try:
                reads[exp["model"]] += X.card_reads(data, exp["first"], exp["frames"], info["H"])
            except E2CRefusal as e:
                lines.append("== E1W READS %s: %s %s" % (r["name"], e.name, e.detail))
                failed.append(lines[-1])
        found[r["name"]] = {"identical": ident["identical"], "first": ident["first"], "ended": ended,
                            "sha256": sha(data)}
    learner_name = order[0]["name"]
    if learner_name in learner_data:
        line, bad = K1.blank_line(learner_name, learner_data[learner_name], info)
        more, bad2 = K1.probe_line(folder, form, learner_name, learner_data[learner_name], info)
        more = [renamed(x) for x in [line] + more]
        bad = renamed(bad or bad2) if (bad or bad2) else None
    else:
        more = ["== E1W PROBE %s: NOT RUN: no records of the learner's run" % learner_name]
        bad = more[0]
    lines += more
    if bad:
        failed.append(bad)
    more, bad = K1.reads_lines(folder, form, reads, info, epochs)
    lines += [renamed(x) for x in more]
    if bad:
        failed.append(renamed(bad))
    for name in [r["name"] for r in order if r["learn"] and r["name"] != learner_name]:
        lines.append(renamed(K1.moved_line(folder, form, runs_dir, info, learner_name, name)))
        if ": SEEN:" not in lines[-1]:
            failed.append(lines[-1])
    script = lay["script"]
    if not e1w:
        more = ["== E1W JUDGE: NOT RUN: not asked for"]
        bad = more[0]
    elif learner_name not in learner_data or outcomes is None or len(outcomes) != len(script) \
            or len(learner_data[learner_name]) < info["H"] * RECORD_BYTES:
        more = ["== E1W JUDGE: NOT RUN: the learner's run has not its records before H and its %d operations"
                % len(script)]
        bad = more[0]
    else:
        def as_dicts(xs):
            return [{"index": i, "epoch": e, "flags": f, "score": s} for i, e, f, s in sorted(xs)]
        card = {"head": K1.head_of_bytes(learner_data[learner_name], info["H"]), "named": as_dicts(reads["named"]),
                "matched": as_dicts(reads["matched"]), "outcomes": outcomes, "flags": named_flags}
        more, bad = judge_lines(folder, form, lay, card)
    lines += more
    if bad:
        failed.append(bad)
    verdict = "PASS" if not failed else "FAIL"
    lines.append("== E1W CARD VERDICT %s: %s%s" % (form, verdict, "" if not failed else ": %s" % failed[0]))
    for line in lines:
        out(line)
    write_json(os.path.join(runs_dir, "card-e1w-%s.json" % form), {"form": form, "verdict": verdict, "runs": found,
                                                                  "failed": failed, "spec_sha256": C.SPEC_SHA256})
    return 0 if verdict == "PASS" else 1


# ------------------------------------------------------------------ a day through the stand-in

def argv_for(cases_dir, r, out, polls=1000000, seed=None, script=None):
    """host.run_case's arguments for one run, as hw/ew/box_e1w.sh gives them: E2C's (`hw.e2c.standin.argv_for`), and
    for a learner run `--order-max`, so that the order's rows are read (EH4)."""
    from hw.e2c import standin as CS
    argv = CS.argv_for(cases_dir, r, out, polls, seed, script)
    return argv + (["--order-max", str(ORDER_MAX)] if r["learn"] else [])


def run(cases_dir, r, out, stride=37, learner_class=ML.Learner, polls=1000000, seed=None, script=None, argv=None):
    """One run through run_piece and host.run_case: a learner run on EW's `OrderResetCard` (E2C's reset card with the
    order's rows), a host-loaded run as E2C's stand-in makes it. Returns run_case's exit code."""
    from hw.e2c import standin as CS
    if not r["learn"]:
        return CS.run(cases_dir, r, out, stride=stride, polls=polls, seed=seed, script=script, argv=argv)[0]
    case_dir = os.path.join(cases_dir, r["case"])
    piece = read_json(os.path.join(case_dir, "piece.json"))
    schedule = read_json(os.path.join(case_dir, "schedule.json"))
    card = O.OrderResetCard(piece["profile"], read_bytes(os.path.join(cases_dir, r["blob"])), piece["sigma"], schedule,
                            stride=stride, count_bits=piece["count_bits"], update_frames=piece["update_frames"],
                            learner_class=learner_class)
    return O.run_with(card, argv if argv is not None else argv_for(cases_dir, r, out, polls, seed, script), out)


def standin_day(folder, form, stride=37, faults=None):
    """Every run of a form's order through the first size's stand-in, into <folder>/runs (E1F's `standin_day`, EW's
    `run`). `faults` maps a run's name to keyword arguments of `run`: a control's. Returns {name: run_case's exit}."""
    runs_dir = os.path.join(folder, "runs")
    os.makedirs(runs_dir, exist_ok=True)
    codes = {}
    for r in X.read_order(folder, form):
        kwargs = dict((faults or {}).get(r["name"], {}))
        codes[r["name"]] = run(folder, r, os.path.join(runs_dir, r["name"]), stride=stride, **kwargs)
    return codes


def software_part(p, committed=None, second=None):
    """E1W's software part of a plan, made here by its own `measure` and `evaluate`; `committed` is for a plan E1W
    does not state, `second` "second pass" for the full form's v1.0 set."""
    got = W1.measure(p, committed=committed)
    return json.loads(json.dumps(W1.evaluate(p, got, W1.second_pass(p, got) if second == "second pass" else None)))


def short(folder, out=say):
    """E1W's short form through every step of the card day, the card the first size's stand-in. Returns the judge's
    exit code. Each step's time is printed."""
    import time
    marks = [("start", time.perf_counter())]
    part = software_part(W1.plan("short"))
    marks.append(("E1W's software part", time.perf_counter()))
    cases(folder, {"short": EW.check_layout_e1w(EW.layout_e1w(W1.plan("short"), "short"))}, {"short": part})
    marks.append(("cases", time.perf_counter()))
    expect(folder, "short", out=out)
    marks.append(("expect", time.perf_counter()))
    codes = standin_day(folder, "short")
    marks.append(("the runs through the stand-in %r" % codes, time.perf_counter()))
    code = compare(folder, os.path.join(folder, "runs"), "short", out=out)
    marks.append(("compare", time.perf_counter()))
    for (_a, t0), (what, t1) in zip(marks, marks[1:]):
        out("E1W short: %s took %.1f s" % (what, t1 - t0))
    return code


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    p = sub.add_parser("cases")
    p.add_argument("folder")
    p.add_argument("--form", required=True, choices=FORMS)
    p.add_argument("--software", help="E1W's software part of the form: the lead's committed record for the full run; "
                                      "for the short form, made here by E1W's own run when not given")
    p = sub.add_parser("expect")
    p.add_argument("folder")
    p.add_argument("--form", required=True, choices=FORMS)
    p.add_argument("--part")
    p = sub.add_parser("compare")
    p.add_argument("folder")
    p.add_argument("runs")
    p.add_argument("--form", required=True, choices=FORMS)
    p = sub.add_parser("short")
    p.add_argument("folder")
    a = ap.parse_args(argv)
    if a.what == "short":
        return short(a.folder)
    if a.what == "cases":
        if a.software:
            part = read_json(a.software)
        elif a.form == "short":
            part = software_part(W1.plan("short"))
        else:
            ap.error("--form full needs --software, the lead's committed record of E1W's full run (NAMED_SET otherwise)")
        lay = EW.check_layout_e1w(EW.layout_e1w(W1.plan(a.form), a.form))
        runs = cases(a.folder, {a.form: lay}, {a.form: part})
        say("cases of the %s form written to %s: %d runs" % (a.form, a.folder, len(runs[a.form])))
        return 0
    if a.what == "expect":
        expect(a.folder, a.form, a.part)
        return 0
    return compare(a.folder, a.runs, a.form)


if __name__ == "__main__":
    sys.exit(main())
