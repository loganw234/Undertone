"""What LRN-W's test files share. It holds no gate.

Three kinds of thing:

- the frozen vector, vectors/lrn-w/cases.json, worked by hand and by a script of the parcel's that imports nothing
  of the tree, and a reader for it;
- the whitening learner's rule WRITTEN OUT A THIRD TIME (`worked`), using nothing of `model/`: the windows (LRN-D's
  `judged`, with resets), the counts, sums and lag sums, D, and at an order of 1 or more each channel's law by the
  fabric's closed forms in integers (the design's item 3), the energies, the weights, the band and the set; then
  the set quantised, peak to COEFF_MAX, half to even. This file's own test holds it to every figure of the vector;
- a driver, `drive`, which steps a `model.learner.Learner` over frames with a script of host operations, the order
  and the reset among them, as `model.run.learning` does, without the injector; and `run_case`.
"""
import json
import os

import test_lrn_b_support as B
import test_lrn_d_support as D
from spec import constants as C
from model.learner import Learner
from model.refusal import Refusal

ROOT = B.ROOT
PROFILES = B.PROFILES
VECTOR = os.path.join(ROOT, "vectors", "lrn-w", "cases.json")
FRAC = 24
ONE = 1 << FRAC


def vector():
    with open(VECTOR, encoding="utf-8") as f:
        return json.load(f)


def cases():
    return vector()["cases"]


def case_named(name):
    return [c for c in cases() if c["name"] == name][0]


# ------------------------------------------------------------ the rule, a third time

def scale(taps, p, l):
    out = 1
    for m in range(p + 1):
        if m != l:
            out *= taps - m
    return out


def closed_law(lag, taps, p):
    """(A_1..A_p) by the closed forms on r'_l = R_l u_l, or None: not positive definite, or the rounded law outside
    the triangle. p is 1 or 2."""
    rp = [lag[l] * scale(taps, p, l) for l in range(p + 1)]
    if not rp[0] > 0:
        return None
    if p == 1:
        if not abs(rp[1]) < rp[0]:
            return None
        a = (B.nearest_even(rp[1] * ONE, rp[0]), 0)
    else:
        delta = rp[0] * rp[0] - rp[1] * rp[1]
        n1, n2 = rp[1] * (rp[0] - rp[2]), rp[0] * rp[2] - rp[1] * rp[1]
        if not (delta > 0 and abs(n2) < delta):
            return None
        a = (B.nearest_even(n1 * ONE, delta), B.nearest_even(n2 * ONE, delta))
    if not (abs(a[1]) < ONE and a[0] + a[1] < ONE and a[1] - a[0] < ONE):
        return None
    return list(a[:p])


def band_row(al, taps, i):
    p = len(al) - 1
    out = []
    for j in range(taps):
        l = abs(i - j)
        if l > p:
            out.append(0)
            continue
        top = min(i, j, taps - 1 - i, taps - 1 - j, p - l)
        out.append(sum(al[m] * al[m + l] for m in range(top + 1)))
    return out


def linear_energy(lag, a, taps):
    p = len(a)
    al = [ONE] + [-v for v in a]
    rp = [lag[l] * scale(taps, p, l) for l in range(p + 1)]

    def g(l, top):
        return sum(al[m] * al[m + l] for m in range(top + 1))
    return rp[0] * g(0, p) + 2 * sum(rp[l] * g(l, p - l) for l in range(1, p + 1))


def worked(frames, indexes, taps, u, order, resets=(), order_max=2):
    """Every figure of the update at u at `order`, from the frames, the indexes and the resets' indexes alone."""
    chans = len(frames[0])
    low = max([r for r in resets if r < u], default=-1)
    sums = [[[0] * chans for _ in range(taps)] for _ in (0, 1)]
    lags = [[0] * chans for _ in range(order_max + 1)]
    counts = [0, 0]
    for at, _j, label, o, first in D.judged(indexes, taps, resets):
        if low < at <= u and o == "taken":
            w = [frames[first + k] if first + k >= 0 else (0,) * chans for k in range(taps)]
            for k in range(taps):
                for c in range(chans):
                    sums[label][k][c] += w[k][c]
            if label == 0:
                for l in range(order_max + 1):
                    for c in range(chans):
                        lags[l][c] += sum(w[k][c] * w[k - l][c] for k in range(l, taps))
            counts[label] += 1
    d = [sums[1][k][c] * counts[0] - sums[0][k][c] * counts[1] for c in range(chans) for k in range(taps)]
    out = {"counts": counts, "sum_label_0": sums[0], "sum_label_1": sums[1], "lags": lags, "difference": d,
           "law": None, "weights": None, "whitened": None, "peak": None, "coefficients": None, "name": None}
    y = d
    if order:
        laws = [closed_law([lags[l][c] for l in range(order + 1)], taps, order) for c in range(chans)]
        if None in laws:
            out["name"] = "WHITEN_LAW"
            return out
        es = [linear_energy([lags[l][c] for l in range(order + 1)], laws[c], taps) for c in range(chans)]
        w = [B.nearest_even(min(es) * ONE, e) for e in es]
        y = []
        for c in range(chans):
            al = [ONE] + [-v for v in laws[c]]
            row = d[c * taps:(c + 1) * taps]
            y.extend(w[c] * sum(b * x for b, x in zip(band_row(al, taps, i), row)) for i in range(taps))
        out["law"], out["weights"], out["whitened"] = laws, w, y
    m = max(abs(v) for v in y)
    out["peak"] = m
    if m == 0:
        out["name"] = "QUANTISE_INPUT"
        return out
    q = [B.nearest_even(v * C.COEFF_MAX, m) for v in y]
    out["coefficients"] = [q[c * taps:(c + 1) * taps] for c in range(chans)]
    return out


# ------------------------------------------------------------ the driver

def drive(blob, frames, truth, script, update_frames, count_bits=C.LEARN_COUNT_BITS, make=Learner, order_max=2):
    """`model.run.learning`'s loop with the frames as given and no injector, the order and the reset among its
    operations. Returns (records, outcomes, learner). An operation's argument "start" is the start blob."""
    learner = make(blob, truth, update_frames, count_bits, 0, order_max)
    ops = {"update": learner.update, "commit": learner.commit, "reset": learner.reset, "order": learner.order,
           "write_shadow": lambda a: learner.write_shadow(blob if a == "start" else a)}
    out, outcomes = [], []
    for i in range(len(frames) + 1):
        assert learner.next_index == i
        for op, argument in script.get(i, ()):
            try:
                ops[op](argument)
                outcomes.append((i, op, argument, None))
            except Refusal as e:
                outcomes.append((i, op, argument, e.name))
        if i < len(frames):
            out.append(learner.step(tuple(frames[i])))
    return out, outcomes, learner


def script_of(case, before=()):
    script = {}
    for i, op, argument in list(before) + case["script"]:
        script.setdefault(i, []).append((op, argument))
    return script


def run_case(case, make=Learner, script=None, order_max=None):
    frames = [tuple(f) for f in case["frames"]]
    truth = [B.rec(j) for j in case["truth_indexes"]]
    return drive(B.start_blob(case["profile"], case["taps"]), frames, truth, script_of(case) if script is None else script,
                 case["update_frames"], case["count_bits"], make, case.get("order_max", 2) if order_max is None else order_max)


def update_view(update):
    """An update of the learner in the vector's terms."""
    tup = lambda v: None if v is None else [list(x) for x in v]      # noqa: E731
    return {"u": update["u"], "finish": update["finish"], "order": update["order"], "counts": list(update["counts"]),
            "sum_label_0": [list(r) for r in update["sums"][0]], "sum_label_1": [list(r) for r in update["sums"][1]],
            "lags": tup(update["lags"]), "difference": list(update["difference"]), "law": tup(update["law"]),
            "weights": None if update["weights"] is None else list(update["weights"]),
            "whitened": None if update["whitened"] is None else list(update["whitened"]),
            "coefficients": B.rows_of(update["blob"]) if update["blob"] is not None else None,
            "outcome": update["outcome"], "name": update["name"]}


VIEW_KEYS = ("u", "finish", "order", "counts", "sum_label_0", "sum_label_1", "lags", "difference", "law", "weights",
             "whitened", "coefficients", "outcome", "name")


# ------------------------------------------------------------ this file's own test

def test_lrn_w_support_the_rule_written_again_gives_every_figure_of_the_vector():
    """The third route is held to the vector: each update's figures, at the order its naming took, and the scores
    after each commit."""
    seen = 0
    for case in cases():
        taps, frames = case["taps"], case["frames"]
        frames = [tuple(f) for f in frames]
        got = [list(t[:4]) for t in D.judged(case["truth_indexes"], taps, case["resets"]) if t[0] <= len(frames)]
        assert got == case["judged"], case["name"]
        for u in case["updates"]:
            w = worked(frames, case["truth_indexes"], taps, u["u"], u["order"], case["resets"], case["order_max"])
            for key in w:
                assert w[key] == u[key], (case["name"], u["u"], key)
            seen += 1
        commits = [o[2] for o in case["outcomes"] if o[1] == "commit" and o[3] is None]
        made = [u for u in case["updates"] if u["coefficients"] is not None]
        zero = [[0] * taps for _ in frames[0]]
        for k, at in enumerate(commits):
            end = commits[k + 1] if k + 1 < len(commits) else len(frames)
            rows = [u for u in made if u["finish"] <= at][-1]["coefficients"] if made else zero
            assert [s[3] for s in case["scores"][at:end]] == B.scores_of(frames, rows, taps)[at:end], case["name"]
            assert {s[1] for s in case["scores"][at:end]} == {k + 1}
        first = commits[0] if commits else len(frames)
        assert all(s[3] == 0 and s[1] == 0 for s in case["scores"][:first]), case["name"]
    assert seen == 10
