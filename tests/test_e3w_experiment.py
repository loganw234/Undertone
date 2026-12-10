"""Stage E3 cast for the whitening learner (E3W), in software: does LRN-W's learner, which whitens by a short law it
learns, reach the matched filter's efficiency on E3S's real seismic noise, and v1.0's learner's?

THE EXPERIMENT, fixed before any run (the round's ledger: E3W's design of 2026-12-10 06:13, ruled by the lead at
06:14, A1 to A10 as recommended; vectors/e3w/rule.json): E3S's stations, blocks, amplitudes, layout, counts, judge,
carry and joins, unchanged (docs/model/e3s.md), with three models (e0's matched filter; v1.0's learner, the learner at
order 0; THE NAMED MODEL, the learner at the station's order from vectors/e3w/order.json, 1 or 2) and the learner's
run of hw/e3w/cut.py: training blocks 96 to 127, calibration block 15 as the gap (the order written before the
naming, the update at E, the commit at c = E + 8,192, the probe to H), then the held-out stretch from H.

THE COMPARISON RULES, as the gate `comparison-rules` (docs/model/e3w.md): E3S's five under E3W's name, and
  6 every recording read is the committed one, its payload's SHA-256 blocks.json's
  7 the order is fixed before the run from the training stretch alone, order.json committed with its sum
  8 the prediction is committed before the run, its script importing nothing it predicts
    (tests/test_e3w_prediction.py)

THE SHORT FORM, in the gate (A7; rule.json's "short"): E3S's short plan, blocks of 16,384 frames (64 calibration, 32
training, 128 held-out), its noise the model's colour (model/colour.py) at E2K's law and start, the change at frame 1,
seed 2026121040; the amplitude by E3S's rule on its own calibration blocks, 118,120 / 65,536; the named model at the
law's own order, 2. ITS KNOWN ANSWER is the statistics' (stats/coloured.py, worked before any run, the ledger's 06:35
entry): at that amplitude the matched filter's d is 2.35147541 (P_D 0.510) and the whitened filter's 3.61748687 (P_D
0.902). A learner that whitens by the law's own order should reach the whitened filter, and v1.0's the matched filter.

STATE OF THIS FILE: what needs neither the definition of round 10 nor LRN-W's model is built (the short form's stream,
its amplitude and the injection sets by three implementations, rule 1 and its control, the known answer). The
learner's run, the order step, the parts, the judge, the curve beyond the bound and the commands `--order`, `--full`
and `--judge` wait for LRN-W's model to be merged, on the lead's word.

WHAT THIS DOES NOT SHOW: anything in fabric; another pulse, rate, profile or season; a reading at MPP that is not
blind. A reading is evidence about sensitivity, on these records, by the statistics' authority; not evidence that
any fabric is correct.
"""
import hashlib
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
E3DIR = os.path.join(ROOT, "docs", "studies", "e3")
for _p in (ROOT, HERE, E3DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from model import colour, records, source, weights  # noqa: E402
from model.refusal import Refusal  # noqa: E402
from stats import coloured as SC  # noqa: E402
from learn.errors import LearnRefusal  # noqa: E402
from viz.svg import worked  # noqa: E402
import e3prep  # noqa: E402
import e3sets  # noqa: E402
import test_lrn_a_e1 as E1  # noqa: E402  E1's rule functions and its independent digest
import test_e3s_experiment as E3S  # noqa: E402  E3S's experiment, whose layout, split and judge E3W keeps

from hw.e3w import cut as W  # noqa: E402
from hw.e3w.errors import E3WRefusal  # noqa: E402

RULE = W.rule()
SHORT_RULE = RULE["short"]
PROFILE = W.PROFILE
LAYOUT = W.e3s_rule()["layout"]
TAPS = E3S.TAPS
LEARNED_EPOCH = E3S.LEARNED_EPOCH
SETS_PATH = os.path.join(ROOT, "vectors", "e3w", "injection_sets.json")
SHORT_AMPLITUDE = (118120, 65536)
# The short form's known answer, the statistics' (stats.coloured.figure at the short form's injected samples and E2K's
# law), worked at 06:35 before any run, held at viz.svg.worked's nine digits (CLAUDE.md, trap 32).
SHORT_FIGURES = {"d_matched": 2.35147541, "pd_matched": 0.510023381, "d_whitened": 3.61748687,
                 "pd_whitened": 0.901672258}
# Every seed of the model's generator named by a stage before E3W's (E0, E1, E3S's short form and its loud stream,
# E2F, E1F, E2K, and EW's of round 10): the short form's noise must sit far from each on the generator's cycle.
KNOWN_SEEDS = [2026112500 + c for c in range(6)] + [2026112600] + [2026112300 + c for c in range(5)] + \
    [2026112400 + c for c in range(5)] + [2026112695, 2026112700, 2026112692, 2026113000, 2026113001, 2026120200,
                                          2026120201, 2026120700, 2026120701, 2026120703, 2026121000, 2026121001,
                                          2026121002, 2026121003]


def committed_sets():
    return W.read_json(SETS_PATH)


def committed_set(name):
    sets = committed_sets()
    return sets["short"] if name == "short" else sets["stations"].get(name)


def check_injection_set(name, schedule, committed=None):
    """Rule 1: refuse a schedule that is not the committed injection set of the part `name` (a station, or "short"),
    by the model's digest. Returns the digest."""
    want = committed_set(name) if committed is None else committed
    if not want or "sha256" not in want:
        raise LearnRefusal("INJECTION_SET", "no injection set is committed for the part %r" % (name,))
    got = records.digest("truth", schedule)
    if got != (want["sha256"], want["records"]):
        raise LearnRefusal("INJECTION_SET", "part %s: the schedule is %d records with digest %s; the committed set is "
                           "%d with %s" % (name, got[1], got[0], want["records"], want["sha256"]))
    return got[0]


def apart(seed, others):
    """The fewest words of the model's generator between `seed`'s stream and any of `others`'."""
    inverse = pow(source.GAMMA, -1, 1 << 64)
    return min(min((seed - y) * inverse % (1 << 64), (y - seed) * inverse % (1 << 64)) for y in others)


# ------------------------------------------------------------------ the short form's stream

_short = {}


def short_noise():
    """The short form's samples, every block's, in order: the model's colour, made once."""
    if "x" not in _short:
        n = SHORT_RULE["noise"]
        bf = SHORT_RULE["block_frames"]
        frames = bf * sum(SHORT_RULE["use"].values())
        drift = colour.Drift(PROFILE, n["seed"], n["white"][0], n["white"][1], tuple(n["law"]), tuple(n["start"]),
                             n["change"], frames)
        _short["x"] = np.fromiter((f[0] for f in drift), dtype=np.int64, count=frames)
    return _short["x"]


def short_blocks():
    """(used, figures): E3S's rule (e3prep.assign) on the short form's blocks: its roles and its amplitude."""
    if "used" not in _short:
        x = short_noise()
        bf = SHORT_RULE["block_frames"]
        entries = [{"day": "short", "block": i, "start": i * bf * e3prep.SAMPLE_US, "status": "kept",
                    "x": x[i * bf:(i + 1) * bf].astype(np.int32)} for i in range(len(x) // bf)]
        rule = dict(e3prep.load_rule(), block_frames=bf, use=dict(SHORT_RULE["use"]))
        _short["used"], _short["figures"] = e3prep.assign(entries, rule)
    return _short["used"], _short["figures"]


def short_schedule(num, den):
    return W.schedule(W.short_layout(), num, den)


# ------------------------------------------------------------------ rule 6: every recording read is the committed one

def replayed_checked(rows, data, hashes=None):
    """The frames of the listing's rows, in order, each recording replayed by the model's source and refused before
    any of its frames is handed on unless its payload, as e3prep.py's `payload` writes it, has the row's SHA-256 and
    the row's frames. The model's own parse refuses first a file whose payload is not its header's (REPLAY_HASH).
    `hashes`, when handed, gains each payload's SHA-256 as it is checked."""
    for row in rows:
        path = os.path.join(data, row["file"])
        block = source.Replay(PROFILE, path)
        got = hashlib.sha256(e3prep.payload([f[0] for f in block])).hexdigest()
        if got != row["payload_sha256"] or ("frames" in row and block.frames != row["frames"]):
            raise E3WRefusal("RECORDING_SET", "%s: payload SHA-256 %s and %d frames; blocks.json holds %s%s"
                             % (row["file"], got, block.frames, row["payload_sha256"],
                                " and %d frames" % row["frames"] if "frames" in row else ""))
        if hashes is not None:
            hashes.append(got)
        yield from block


# ------------------------------------------------------------------ the order step's rule (A2), on any sets

def order_plan(blocks, block_frames):
    """The stretch the order rule judges on, laid out as the held-out stretch is: its own indexes from 0."""
    trials = block_frames // LAYOUT["held_trial"]
    return {"name": "order", "station": None, "A": 0, "length": blocks * block_frames, "held_out": blocks,
            "block_frames": block_frames, "trials_per_block": trials, "reads_per_block": block_frames // TAPS,
            "n": blocks * trials, "m": 3 * blocks * trials}


def check_order_rows(rows):
    """Rule 2 for the order step: it reads training blocks 64 to 127 and nothing else. TRAINED_ON otherwise."""
    lo, hi = RULE["order"]["reads_training_blocks"]
    for r in rows:
        if r.get("role") != "training" or not lo <= r.get("n", -1) <= hi:
            raise LearnRefusal("TRAINED_ON", "the order step was handed %s block %r; it reads training blocks %d to %d "
                               "only" % (r.get("role"), r.get("n"), lo, hi))
    return len(rows)


def held_layout_injected(x, injected):
    """The samples with the pulse's injected integers added at frame held_first of every trial of held_trial frames,
    as the held-out stretch carries them. SAMPLE_RANGE for a sum outside 16 bits."""
    y = np.array(x, dtype=np.int64)
    starts = np.arange(LAYOUT["held_first"], len(y), LAYOUT["held_trial"])
    for k, v in enumerate(injected):
        y[starts + k] += int(v)
    if y.size and (int(y.min()) < -32768 or int(y.max()) > 32767):
        raise E3WRefusal("SAMPLE_RANGE", "an injected sample outside 16 bits on the order step's stretch")
    return y.astype(np.int16)


def found_on(p, y, coeffs):
    """(found, its threshold record): a set's injections found on the stretch `y` at its own threshold, by E1's
    functions on the statistics' exact scores, as the judge counts them."""
    scores = E1.stat_scores_at_reads(y, coeffs)
    free, at = E3S.split(p, E1.records_from(p, scores, LEARNED_EPOCH))
    e = E1.entry("candidate", free, at, p["A"])
    return int(e["hits"].sum()), e["threshold"]


def choose_order(found):
    """The rule's choice: the order whose set finds the most; a tie goes to the smaller order."""
    if not found or any(o not in RULE["order"]["candidates"] for o in found):
        raise LearnRefusal("NOT_THE_NAMED_MODEL", "orders %s are not the rule's candidates %s"
                           % (sorted(found), RULE["order"]["candidates"]))
    return max(sorted(found), key=lambda o: (found[o], -o))


# ------------------------------------------------------------------ the setup

def test_e3w_experiment_the_short_forms_noise_is_its_own_stream_far_from_every_known_seed():
    seed = SHORT_RULE["noise"]["seed"]
    assert len(set(KNOWN_SEEDS)) == len(KNOWN_SEEDS) == 31 and seed not in KNOWN_SEEDS
    print("E3W short form's noise seed %d: %d words of the generator from the nearest known seed's stream (2^57 = %d)"
          % (seed, apart(seed, KNOWN_SEEDS), 1 << 57))
    assert apart(seed, KNOWN_SEEDS) > 1 << 57
    lay = W.short_layout()
    assert (lay["E"], lay["c"], lay["H"], lay["L"]) == (524288, 532480, 540672, 2637824)
    assert SHORT_RULE["order"] == 2 and tuple(SHORT_RULE["noise"]["law"]) == (734, -361, 400, 167943, 1000)


# ------------------------------------------------------------------ rule 1

def test_gate_comparison_rules__e3w_rule_1_every_injection_set_is_the_committed_one_by_three_implementations():
    sets = committed_sets()
    for station in RULE["stations"]:
        st = W.stream(station)
        want = sets["stations"][station]
        sched = W.schedule(st, want["amplitude_num"], want["amplitude_den"])
        rows = [(t["index"], t["amplitude_num"], t["amplitude_den"]) for t in sched]
        three = (W.digest(sched), e3sets.digest(rows), E1.independent_digest(sched), records.digest("truth", sched))
        assert len(set(three)) == 1 and three[0] == (want["sha256"], want["records"]), station
        assert check_injection_set(station, sched) == want["sha256"]
    used, figures = short_blocks()
    print("E3W short form: E3S's rule on its own calibration blocks gives %d/%d, H %d; committed %d/%d"
          % (figures["amplitude_num"], figures["amplitude_den"], figures["H"], sets["short"]["amplitude_num"],
             sets["short"]["amplitude_den"]))
    assert figures["refused"] is None and {r: len(v) for r, v in used.items()} == SHORT_RULE["use"]
    assert (figures["amplitude_num"], figures["amplitude_den"]) == SHORT_AMPLITUDE == \
        (sets["short"]["amplitude_num"], sets["short"]["amplitude_den"])
    sched = short_schedule(*SHORT_AMPLITUDE)
    rows = [(t["index"], t["amplitude_num"], t["amplitude_den"]) for t in sched]
    assert W.digest(sched) == e3sets.digest(rows) == E1.independent_digest(sched) == records.digest("truth", sched) \
        == (sets["short"]["sha256"], sets["short"]["records"])
    assert check_injection_set("short", sched) == sets["short"]["sha256"]


def test_control_comparison_rules__e3w_rule_1_a_schedule_not_the_committed_set_is_refused():
    st = W.stream("HDH")
    want = committed_set("HDH")
    sched = W.schedule(st, want["amplitude_num"], want["amplitude_den"])
    planted = {
        "one amplitude moved by one": [dict(t, amplitude_num=t["amplitude_num"] + (1 if i == 5000 else 0))
                                       for i, t in enumerate(sched)],
        "one index moved by a frame": [dict(t, index=t["index"] + (1 if i == 20000 else 0)) for i, t in enumerate(sched)],
        "the last record dropped": sched[:-1],
        "E3S's own schedule on these blocks, at E3S's indexes": [dict(t, index=W.in_e3s(st, t["index"])) for t in sched],
        "another station's amplitude": W.schedule(st, committed_set("SRN")["amplitude_num"], want["amplitude_den"]),
    }
    seen = {}
    for name, s in planted.items():
        with pytest.raises(LearnRefusal) as e:
            check_injection_set("HDH", s)
        seen[name] = e.value.name
    with pytest.raises(LearnRefusal) as e:
        check_injection_set("PAS", sched)
    seen["a part with no committed set"] = e.value.name
    print("E3W rule 1's control: %s" % seen)
    assert set(seen.values()) == {"INJECTION_SET"} and len(seen) == 6


# ------------------------------------------------------------------ the short form's known answer

def test_e3w_experiment_the_short_forms_known_answer_is_the_statistics_figure():
    _used, figures = short_blocks()
    injected = [int(v) for v in figures["injected"]]
    fig = SC.figure(0.01, injected, [SC.NAMED.colour])
    got = {k: worked(fig[k]) for k in SHORT_FIGURES}
    print("E3W short form, the statistics at %d/%d in E2K's colour: %s" % (figures["amplitude_num"],
                                                                         figures["amplitude_den"], got))
    assert got == SHORT_FIGURES
    assert got["pd_whitened"] - got["pd_matched"] > 0.39, "the whitening has something to do in this colour"
    x = short_noise()
    print("E3W short form's samples: %d frames, min %d, max %d, sd %.1f" % (len(x), x.min(), x.max(), x.std()))
    assert abs(float(x.std()) - float(SC.marginal_variance(SC.NAMED.colour)) ** 0.5) < 15


# ------------------------------------------------------------------ the order step's rule

def test_e3w_experiment_the_order_rule_counts_as_the_judge_does_and_takes_the_set_that_finds_more():
    """The rule's machinery on the short form's 64 calibration blocks of colour, standing for blocks 64 to 95 (m 12,288,
    so that the threshold has its 100 crossings), with two sets whose order is known: the whitened filter (the
    colour's best) against the matched filter."""
    used, figures = short_blocks()
    bf = SHORT_RULE["block_frames"]
    p = order_plan(len(used["calibration"]), bf)
    y = held_layout_injected(np.concatenate([e["x"] for e in used["calibration"]]), figures["injected"])
    injected = [int(v) for v in figures["injected"]]
    sets = {"matched": e3prep.matched_coefficients(),
            "whitened": weights.quantise(SC.whitened_coefficients(injected, [SC.NAMED.colour], exact=True))}
    found = {}
    for name, h in sets.items():
        f, thr = found_on(p, y, h)
        w = y.astype(np.int64)
        ends = np.arange(TAPS - 1, len(w), TAPS)
        scores = np.stack([w[ends - (TAPS - 1) + k] for k in range(TAPS)], axis=1) @ np.array(h, dtype=np.int64)
        free, at = scores.reshape(-1, 4)[:, :3].ravel(), scores.reshape(-1, 4)[:, 3]
        assert int((free > thr["threshold"]).sum()) == thr["k"] == p["m"] // 100, "k of the m free reads above it"
        assert int((at > thr["threshold"]).sum()) == f, "the judge's count, in integers by other code"
        found[name] = f
    print("E3W order rule on %d coloured blocks (n %d, m %d): found %s" % (p["held_out"], p["n"], p["m"], found))
    assert found["whitened"] > found["matched"]
    assert choose_order({1: found["whitened"], 2: found["matched"]}) == 1
    assert choose_order({1: found["matched"], 2: found["whitened"]}) == 2
    assert choose_order({1: 300, 2: 300}) == 1, "a tie goes to the smaller order"


def test_control_comparison_rules__e3w_rule_2_the_order_step_handed_a_block_it_does_not_read_is_refused():
    blocks = W.read_json(W.BLOCKS_PATH)
    rows = [u for s in blocks["stations"] if s["station"] == "HDH" for u in s["blocks_used"]]
    allowed = [u for u in rows if u["role"] == "training" and 64 <= u["n"] <= 127]
    assert check_order_rows(allowed) == 64
    planted = {
        "a held-out block": [u for u in rows if u["role"] == "held_out" and u["n"] == 0],
        "training block 63": [u for u in rows if u["role"] == "training" and u["n"] == 63],
        "the gap's calibration block": [u for u in rows if u["role"] == "calibration" and u["n"] == 15],
    }
    seen = {}
    for name, extra in planted.items():
        assert len(extra) == 1
        with pytest.raises(LearnRefusal) as e:
            check_order_rows(allowed + extra)
        seen[name] = e.value.name
    for name, found in (("order 0, v1.0's learner", {0: 9, 1: 5}), ("order 3, above the bound", {1: 5, 3: 9})):
        with pytest.raises(LearnRefusal) as e:
            choose_order(found)
        seen[name] = e.value.name
    print("E3W order step's refusals: %s" % seen)
    assert seen == {"a held-out block": "TRAINED_ON", "training block 63": "TRAINED_ON",
                    "the gap's calibration block": "TRAINED_ON", "order 0, v1.0's learner": "NOT_THE_NAMED_MODEL",
                    "order 3, above the bound": "NOT_THE_NAMED_MODEL"}


# ------------------------------------------------------------------ rule 6, on recordings made here

RECORDING_FRAMES = 2048


def made_recordings(folder, count=3):
    """`count` recordings of the short form's colour, RECORDING_FRAMES frames each, written under `folder` as E3's
    recordings are (station/role-nnn.und), and their rows as blocks.json and the cut's listing hold them."""
    x = short_noise()
    rows = []
    os.makedirs(os.path.join(folder, "TST"), exist_ok=True)
    for i in range(count):
        samples = [int(v) for v in x[i * RECORDING_FRAMES:(i + 1) * RECORDING_FRAMES]]
        name = "TST/held_out-%03d.und" % i
        with open(os.path.join(folder, name), "wb") as f:
            f.write(source.recording(PROFILE, [(v,) for v in samples]))
        rows.append({"file": name, "payload_sha256": hashlib.sha256(e3prep.payload(samples)).hexdigest(),
                     "frames": RECORDING_FRAMES, "samples": samples})
    return rows


def rewrite(folder, row, samples, keep_header=False):
    """Write `samples` into `row`'s file: made again whole, or with the old header kept over the new payload."""
    path = os.path.join(folder, row["file"])
    data = source.recording(PROFILE, [(v,) for v in samples])
    if keep_header:
        with open(path, "rb") as f:
            data = f.read()[:source.HEADER_BYTES] + data[source.HEADER_BYTES:]
    with open(path, "wb") as f:
        f.write(data)


def test_gate_comparison_rules__e3w_rule_6_every_recording_read_is_blocks_jsons(tmp_path):
    rows = made_recordings(str(tmp_path))
    for r in rows:
        with open(os.path.join(str(tmp_path), r["file"]), "rb") as f:
            assert hashlib.sha256(f.read()[source.HEADER_BYTES:]).hexdigest() == r["payload_sha256"], \
                "the payload's hash, as blocks.json holds it, is the hash of the file's bytes after its header"
    hashes = []
    frames = list(replayed_checked(rows, str(tmp_path), hashes))
    assert [f[0] for f in frames] == [v for r in rows for v in r["samples"]]
    assert hashes == [r["payload_sha256"] for r in rows]
    for station in RULE["stations"]:
        listing = W.stream(station)["listing"]
        assert all(set(e) >= {"file", "payload_sha256", "frames"} and e["file"].startswith(station + "/")
                   for e in listing), "the reader takes the cut's listing as it is"
    print("E3W rule 6: %d recordings of %d frames read, each payload blocks.json's" % (len(rows), RECORDING_FRAMES))


def test_control_comparison_rules__e3w_rule_6_a_recording_not_blocks_jsons_is_refused_before_a_frame(tmp_path):
    seen, handed = {}, {}

    def plant(name, change):
        folder = str(tmp_path / ("p%d" % len(seen)))
        rows = made_recordings(folder)
        target = change(folder, rows)
        got = []
        with pytest.raises((E3WRefusal, Refusal)) as e:
            for f in replayed_checked(rows, folder):
                got.append(f)
        seen[name] = e.value.name
        handed[name] = len(got)
        assert target in str(e.value) or e.value.name == "REPLAY_HASH", "the refusal names the file"
        assert len(got) == RECORDING_FRAMES * rows.index([r for r in rows if r["file"] == target][0]), \
            "no frame of the refused recording, nor of any after it, is handed on"

    # C1: a training block's file carrying another committed block's payload.
    plant("C1, the file carries the next block's payload",
          lambda d, rows: rewrite(d, rows[1], rows[2]["samples"]) or rows[1]["file"])
    # C3 (a): one sample changed, the header's hash as it was.
    plant("C3 (a), one sample changed, the header as it was",
          lambda d, rows: rewrite(d, rows[0], rows[0]["samples"][:9] + [rows[0]["samples"][9] + 1] +
                                  rows[0]["samples"][10:], keep_header=True) or rows[0]["file"])
    # C3 (b): one sample changed, the recording made again.
    plant("C3 (b), one sample changed, made again",
          lambda d, rows: rewrite(d, rows[2], rows[2]["samples"][:1000] + [rows[2]["samples"][1000] - 1] +
                                  rows[2]["samples"][1001:]) or rows[2]["file"])
    plant("the recording one frame short, made again",
          lambda d, rows: rewrite(d, rows[1], rows[1]["samples"][:-1]) or rows[1]["file"])
    print("E3W rule 6's control: %s; frames handed on before each refusal %s" % (seen, handed))
    assert seen == {"C1, the file carries the next block's payload": "RECORDING_SET",
                    "C3 (a), one sample changed, the header as it was": "REPLAY_HASH",
                    "C3 (b), one sample changed, made again": "RECORDING_SET",
                    "the recording one frame short, made again": "RECORDING_SET"}
