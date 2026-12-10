"""E3W's prediction, committed before any run: the whitening learner on E3S's real noise, forecast on the held-out
stretch from the training blocks alone (docs/model/e3w.md, "The prediction"; parcel E3W's design of 2026-12-10 06:13,
ruled by the lead at 06:14, the round's ledger).

    python vectors/e3w/predict.py --data <recordings>            write vectors/e3w/prediction.json
    python vectors/e3w/predict.py --data <recordings> --check    work it again; exit 1 unless every committed figure
                                                                 is prediction.json's, at the digits the table states

<recordings> is the folder of E3S's kept blocks, each file where vectors/e3s/blocks.json names it. Every block read is
held to its header's SHA-256 and to blocks.json's payload_sha256 first. Only training blocks are opened: no
calibration block, and no held-out block. About 30 seconds and 1 GB of memory, one process.

IT IMPORTS the standard library, numpy and spec.constants (e0's integers and COEFF_MAX, shared facts), and nothing of
model/, learn/ or stats/: rule 8 of E3W, held by tests/test_e3w_prediction.py, which parses this file. Its whitening
sets are therefore float approximations of LRN-W's learner, written from LRN-W's design of 06:01 as the lead ruled it
(lead.md 06:04): the label-0 windows' in-window lag products, raw, each lag over its own count; the law of order p by
Levinson in floats; the exact inverse of that law's 64-frame window covariance, corners included, applied to
D = S1 n0 - S0 n1; the set rounded once, peak to COEFF_MAX. v1.0's learner's sets are exact, in integers.

THE FORECAST, an ESTIMATE. A set's deflection on a training stretch is d = h.s / sqrt(h' C h), C the stretch's 64-frame
window covariance: the named blocks 96 to 127 ("named", the primary basis) or blocks 64 to 95 ("64-95"). On the
held-out stretch the matched filter's and v1.0's deflections are READ from E3S's judge output, z - Qinv(found /
102,400), z = Qinv(0.01). A set's held-out found fraction is Q(z - (d_h / d_ref) d_ref,held), anchored to the matched
filter (primary) or to v1.0.

THE STANDARD ERROR, an ESTIMATE. Training blocks 0 to 95 laid out as the held-out stretch is (four windows a trial, e0
added at E3S's amplitude to the fourth), each set at its own threshold at pfa 0.01; whole blocks resampled 400 times
(numpy's default_rng, SEED), each threshold made again in each resample; the paired difference's standard deviation
scaled from 96 blocks to 400. At CDM that estimate is 14 times E3S's own held-out se too small (v1.0 against the
matched filter, 0.0036 against 0.05079), so CDM's readings use E3S's held-out se, READ (SE_FROM_E3S, a DECISION of the
design). MPP's readings are of blind detectors (E3S's limit 2).

THE ORDER, as the experiment will choose it (A2): each candidate's set judged on blocks 64 to 95 in the held-out layout,
at its own threshold; the most found wins, ties to the smaller order. The ruled candidates are 1 and 2 (A1). The
experiment's own step chooses from the learner's own sets (vectors/e3w/order.json); this file's choice is its float
approximation's, and may differ where two orders are close (CDM's, by 0.005).

WHAT IT CANNOT SEE: anything in the held-out stretch that is not in the training stretch (at CDM, E3S's 8- and
128-block sets fell to 0.023 and 0.042 there, where every training-stretch figure says 0.55 to 0.65); the learner's
own integer arithmetic; a refusal the learner would make (it reports where Levinson's steps stop being stationary, and
makes no set above that order).
"""
import argparse
import hashlib
import json
import math
import os
import sys
from statistics import NormalDist

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from spec import constants as C  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "prediction.json")
STATIONS = ("MPP", "CDM", "HDH", "SRN")
E0 = np.array(C.PULSES["e0"], dtype=np.int64)
TAPS = 64
CMAX = C.COEFF_MAX
PFA = 0.01
ND = NormalDist()
ZA = ND.inv_cdf(1 - PFA)            # the forecast's z: Qinv(0.01)
Z_READ = 4.0                        # the reading's: 4 paired standard errors (E3S's)
CANDIDATES = (1, 2)                 # the ruled orders (A1); order_max = 2
ORDERS = (1, 2, 3, 4, 6, 8, 12, 16)  # the forecast's orders, beyond the bound for the record
BOUNDS = (2, 4, 8, 16)              # the rule's choice under each bound, 2 the ruled one
CURVE = (2, 8, 32, 128)             # training blocks a set learns from; 32 the named model's
RESAMPLES = 400
SEED = 20261210
SE_FROM_E3S = ("CDM",)
BLIND = ("MPP",)
TRAINING = 128
NAMED = 32
MAGIC = b"UNDTSTRM"
DIGITS = 4                          # the table's digits, which --check holds


def q(x):
    return 1.0 - ND.cdf(x)


def qinv(p):
    p = min(max(p, 1e-12), 1 - 1e-12)
    return ND.inv_cdf(1.0 - p)


def read_json(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return json.load(f)


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def read_block(path, want):
    """A recording's payload as int64 samples, after its header's SHA-256 and blocks.json's are both its own."""
    with open(path, "rb") as f:
        data = f.read()
    version, bits, ch, res = [int.from_bytes(data[8 + 2 * i:10 + 2 * i], "little") for i in range(4)]
    frames = int.from_bytes(data[16:24], "little")
    payload = data[56:]
    if data[:8] != MAGIC or (version, bits, ch, res) != (1, 16, 1, 0) or len(payload) != 2 * frames:
        raise SystemExit("not an s16x1 recording of version 1: " + path)
    h = hashlib.sha256(payload)
    if h.digest() != data[24:56]:
        raise SystemExit("the payload is not its header's SHA-256: " + path)
    if h.hexdigest() != want:
        raise SystemExit("the payload is not blocks.json's SHA-256: " + path)
    return np.frombuffer(payload, dtype="<i2").astype(np.int64)


def rhe(p, d):
    """p / d rounded half to even, in integers, d > 0."""
    f, rem = divmod(p, d)
    t = 2 * rem
    return f + 1 if (t > d or (t == d and f % 2 == 1)) else f


def quantise_int(vals):
    vals = [int(v) for v in vals]
    peak = max(abs(v) for v in vals)
    return [rhe(v * CMAX, peak) for v in vals]


def quantise_float(v):
    v = np.asarray(v, dtype=np.float64)
    return np.rint(v * CMAX / np.max(np.abs(v))).astype(np.int64)


def levinson(r, top):
    out = {0: (np.zeros(0), float(r[0]))}
    a, e = np.zeros(0), float(r[0])
    for p in range(1, top + 1):
        k = (r[p] - (np.dot(a, r[p - 1:0:-1]) if p > 1 else 0.0)) / e
        a = np.concatenate([a - k * a[::-1], [k]])
        e = e * (1 - k * k)
        out[p] = (a.copy(), e)
    return out


def stationary_through(r, top):
    """The highest order p <= top whose Levinson steps all have |k| < 1 and E > 0 (LRN-W's WHITEN_LAW above it)."""
    a, e = np.zeros(0), float(r[0])
    for p in range(1, top + 1):
        k = (r[p] - (np.dot(a, r[p - 1:0:-1]) if p > 1 else 0.0)) / e
        if not (e > 0 and abs(k) < 1):
            return p - 1
        a = np.concatenate([a - k * a[::-1], [k]])
        e = e * (1 - k * k)
    return top


def ar_gamma(r, a, n=TAPS):
    """The law's autocovariance to lag n - 1: r to lag p, then the law's recursion."""
    p = len(a)
    g = np.zeros(n)
    g[:p + 1] = r[:p + 1]
    for lag in range(p + 1, n):
        g[lag] = np.dot(a, g[lag - 1::-1][:p])
    return g


def toeplitz(g):
    i = np.arange(len(g))
    return g[np.abs(i[:, None] - i[None, :])]


def lag_sums(w, top):
    """The label-0 windows' in-window lag products, raw, each lag over its own count of products."""
    x = w.astype(np.float64)
    return np.array([(x[:, :TAPS - lag] * x[:, lag:]).sum() / (w.shape[0] * (TAPS - lag)) for lag in range(top + 1)])


def the_sets(trials, s, nb):
    """v1.0's set (exact) and the whitening sets at each order, from the last nb training blocks' labelled windows.
    Returns (sets, the order through which the law's steps are stationary)."""
    w0 = np.concatenate([t[:, :TAPS] for t in trials[TRAINING - nb:]])
    w1 = np.concatenate([t[:, TAPS:] for t in trials[TRAINING - nb:]])
    n = w0.shape[0]
    s0 = w0.sum(axis=0)
    s1 = w1.sum(axis=0) + n * s
    dint = [int(a) * n - int(b) * n for a, b in zip(s1.tolist(), s0.tolist())]
    d = np.array(dint, dtype=np.float64)
    out = {"v1": np.array(quantise_int(dint))}
    top = max(ORDERS)
    r = lag_sums(w0, top)
    through = stationary_through(r, top)
    lev = levinson(r, top)
    for p in ORDERS:
        if p <= through:
            out["w%d" % p] = quantise_float(np.linalg.solve(toeplitz(ar_gamma(r, lev[p][0])), d))
    return out, through


def held_layout(blocks):
    """Each block's signal-free windows and injected windows, as the held-out stretch lays them: 4 windows a trial."""
    w = np.stack([b.reshape(-1, TAPS) for b in blocks]).astype(np.float64)
    w = w.reshape(len(blocks), 256, 4, TAPS)
    return w[:, :, :3, :].reshape(len(blocks), 768, TAPS), w[:, :, 3, :]


def per_block(h, s, free, at):
    h = np.asarray(h, dtype=np.float64)
    return free @ h, at @ h + float(h @ s)


def found_at(fs, ats, weights):
    """The found fraction at a pooled threshold over blocks counted by weight, k = floor(pfa m) scores above it."""
    pool = np.repeat(fs, weights, axis=0).ravel()
    k = int(math.floor(PFA * pool.size))
    thr = np.partition(pool, pool.size - 1 - k)[pool.size - 1 - k]
    cnt = (ats > thr).sum(axis=1)
    return float((cnt * weights).sum() / (ats.shape[1] * weights.sum()))


def resampled(h, s, free, at, draws):
    fs, ats = per_block(h, s, free, at)
    return found_at(fs, ats, np.ones(len(fs), dtype=np.int64)), np.array([found_at(fs, ats, w) for w in draws])


def reading(cost, se):
    if se > 0 and cost > Z_READ * se:
        return "SHORT"
    if se > 0 and cost < -Z_READ * se:
        return "AHEAD"
    return "REACHES"


def held_read():
    """E3S's held-out figures, READ from its committed judge output."""
    out = {}
    with open(os.path.join(ROOT, "docs", "studies", "e3", "run", "judge-output.txt"), encoding="utf-8") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) > 15 and parts[0].rstrip(":") in STATIONS and parts[1:4] == ["the", "matched", "filter"]:
                out[parts[0].rstrip(":")] = {"matched": int(parts[4]) / 102400, "v1": int(parts[9]) / 102400,
                                             "se_v1_against_matched": float(parts[15].rstrip(","))}
    if sorted(out) != sorted(STATIONS):
        raise SystemExit("E3S's judge output does not give the four stations' figures")
    return out


def measured_curve(st):
    """v1.0's held-out found fractions at 2, 8, 32 and 128 training blocks, READ from E3S's committed part."""
    part = read_json("docs", "studies", "e3", "run", "e3-%s.json" % st)
    got = {str(c["training_blocks"]): c["found"] / part["n"] for c in part["curve"]}
    got[str(NAMED)] = part["found"] / part["n"]
    return part, got


def station(st, row, data, held, draws, mf):
    s = np.array(row["figures"]["injected"], dtype=np.int64)
    sf = s.astype(np.float64)
    used = [r for r in row["blocks_used"] if r["role"] == "training"]
    if len(used) != TRAINING:
        raise SystemExit("%s: %d training blocks listed, not %d" % (st, len(used), TRAINING))
    tr = [read_block(os.path.join(data, r["file"]), r["payload_sha256"]) for r in used]
    trials = [b.reshape(512, 128) for b in tr]
    sets, through = the_sets(trials, s, NAMED)
    sets["matched"] = mf
    part, measured = measured_curve(st)
    exact = [int(v) for v in sets["v1"]] == part["coefficients"]
    xn = np.concatenate([b.reshape(-1, TAPS) for b in tr[TRAINING - NAMED:]]).astype(np.float64)
    xo = np.concatenate([b.reshape(-1, TAPS) for b in tr[64:96]]).astype(np.float64)
    cov = {"named": np.cov(xn.T), "64-95": np.cov(xo.T)}

    def deflection(h, basis):
        h = np.asarray(h, dtype=np.float64)
        return float(h @ sf) / math.sqrt(float(h @ cov[basis] @ h))

    hr = held[st]
    dref = {"matched": ZA - qinv(hr["matched"]), "v1": ZA - qinv(hr["v1"])}
    forecast = {}
    for name, h in sets.items():
        forecast[name] = {"%s, %s" % (anchor, basis): q(ZA - deflection(h, basis) / deflection(sets[anchor], basis)
                                                         * dref[anchor])
                          for anchor in ("matched", "v1") for basis in ("named", "64-95")}
    free, at = held_layout(tr[:96])
    boot = {name: resampled(h, sf, free, at, draws) for name, h in sets.items()}
    se = {}
    for name in sets:
        se[name] = {base: float(np.std(boot[base][1] - boot[name][1], ddof=1)) * math.sqrt(96 / 400)
                    for base in ("matched", "v1") if base != name}
    f64, a64 = held_layout(tr[64:96])
    one = np.ones(32, dtype=np.int64)
    found64 = {name: found_at(*per_block(h, sf, f64, a64), one) for name, h in sets.items()}

    def chosen(cands):
        names = [(("w%d" % p), p) for p in cands if "w%d" % p in sets]
        best = max(names, key=lambda c: (found64[c[0]], -c[1]))
        return best[1]

    rule = {"orders %s" % ", ".join(str(p) for p in CANDIDATES): chosen(CANDIDATES)}
    for b in BOUNDS[1:]:
        rule["orders 1 to %d, for the record" % b] = chosen([p for p in ORDERS if p <= b])
    order = rule["orders %s" % ", ".join(str(p) for p in CANDIDATES)]
    name = "w%d" % order
    se_used = {base: (hr["se_v1_against_matched"] if st in SE_FROM_E3S else se[name][base]) for base in ("matched", "v1")}
    cost = {"matched": hr["matched"] - forecast[name]["matched, named"], "v1": hr["v1"] - forecast[name]["v1, named"]}
    committed = {
        "order": order,
        "forecast": forecast[name]["matched, named"],
        "forecast_anchored_to_v1": forecast[name]["v1, named"],
        "against_matched": {"cost": cost["matched"], "se": se_used["matched"],
                            "se_from": "E3S's held-out se, READ" if st in SE_FROM_E3S else "the estimate",
                            "reading": reading(cost["matched"], se_used["matched"])},
        "against_v1": {"cost": cost["v1"], "se": se_used["v1"],
                       "se_from": "E3S's held-out se, READ" if st in SE_FROM_E3S else "the estimate",
                       "reading": reading(cost["v1"], se_used["v1"])},
        "blind": st in BLIND,
    }
    curve = {}
    for nb in CURVE:
        cs = sets if nb == NAMED else the_sets(trials, s, nb)[0]
        curve[str(nb)] = {k: (q(ZA - deflection(cs[k], "named") / deflection(mf, "named") * dref["matched"])
                              if k in cs else None) for k in ("v1", "w1", "w2")}
    return {
        "training_blocks_sha256": hashlib.sha256("\n".join(r["payload_sha256"] for r in used).encode()).hexdigest(),
        "training_blocks_read": len(tr),
        "amplitude_num": row["figures"]["amplitude_num"],
        "held_read": hr,
        "v1_named_equals_e3s_part": exact,
        "stationary_through": through,
        "committed": committed,
        "rule": rule,
        "found_64_95": found64,
        "forecast": forecast,
        "se_estimate": se,
        "curve": curve,
        "method_check_v1": {"forecast": {nb: curve[nb]["v1"] for nb in curve}, "measured": measured},
        "coefficients": {k: [int(v) for v in h] for k, h in sets.items()},
    }


def work(data):
    blocks = read_json("vectors", "e3s", "blocks.json")
    held = held_read()
    mf = np.array(quantise_int(E0.tolist()))
    rng = np.random.default_rng(SEED)
    draws = [np.bincount(rng.integers(0, 96, 96), minlength=96) for _ in range(RESAMPLES)]
    out = {
        "what": "E3W's committed prediction (vectors/e3w/predict.py): the whitening learner on E3S's real noise, "
                "forecast on the held-out stretch from the training blocks alone, before any run.",
        "basis": "ESTIMATE: every forecast and every se estimate; READ: E3S's held-out figures and se; "
                 "COMPUTED: the sets, the deflections, the order rule's counts on blocks 64 to 95.",
        "script_sha256": file_sha256(os.path.abspath(__file__)),
        "candidates": list(CANDIDATES), "orders": list(ORDERS), "curve_blocks": list(CURVE),
        "resamples": RESAMPLES, "seed": SEED, "z_reading": Z_READ, "pfa": PFA,
        "se_from_e3s": list(SE_FROM_E3S), "blind": list(BLIND),
        "stations": {},
    }
    for st in STATIONS:
        row = [x for x in blocks["stations"] if x["station"] == st][0]
        out["stations"][st] = station(st, row, data, held, draws, mf)
    return out


def table(pred):
    """The committed table's figures at its digits: what --check holds."""
    rows = {}
    for st in STATIONS:
        c = pred["stations"][st]["committed"]
        rows[st] = (c["order"], round(c["forecast"], DIGITS), round(c["forecast_anchored_to_v1"], DIGITS),
                    round(c["against_matched"]["cost"], DIGITS), round(c["against_matched"]["se"], DIGITS),
                    c["against_matched"]["reading"], round(c["against_v1"]["cost"], DIGITS),
                    round(c["against_v1"]["se"], DIGITS), c["against_v1"]["reading"])
    return rows


def show(pred):
    print("E3W's prediction under order_max 2 (forecast anchored to the matched filter, basis the named blocks):")
    for st, r in table(pred).items():
        print("  %s: order %d, forecast %.4f (%.4f anchored to v1.0); against the matched filter %+.4f, se %.4f, %s; "
              "against v1.0 %+.4f, se %.4f, %s" % ((st,) + r))
    print("  by order, beyond the bound for the record:")
    for st in STATIONS:
        f = pred["stations"][st]["forecast"]
        print("    %s: %s" % (st, " ".join("%d %s" % (p, ("%.4f" % f["w%d" % p]["matched, named"])
                                                         if "w%d" % p in f else "-") for p in ORDERS)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", required=True, help="the folder of E3S's kept blocks")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    pred = work(a.data)
    show(pred)
    if a.check:
        with open(OUT, encoding="utf-8") as f:
            committed = json.load(f)
        want, got = table(committed), table(pred)
        same = all(tuple(want[st]) == tuple(got[st]) for st in STATIONS)
        print("CHECK: %s" % ("the committed table's figures, every one" if same else "DIFFERS from prediction.json"))
        return 0 if same else 1
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(pred, f, indent=1)
        f.write("\n")
    print("wrote %s" % a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
