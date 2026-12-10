"""E3W's prediction and its rule, as committed before any run (round 10, parcel E3W; docs/model/e3w.md, "The
prediction" and "The rules").

What is held here, in the gate, without the recordings (they are not in the tree):
  - rule 8: vectors/e3w/predict.py imports the standard library, numpy and spec.constants, and nothing of model/,
    learn/ or stats/; prediction.json is that file's output (its script_sha256 is the file's), and it read E3S's 128
    training blocks of each station and no other;
  - the committed table, under the ruled order_max = 2: each station's order, forecast, costs, standard errors and
    readings at the table's four digits, as the lead ruled them (lead.md 06:14), and each reading the 4-se rule's of its
    own cost and se; E3S's held-out figures as E3S's judge output gives them;
  - vectors/e3w/rule.json: E3S's vectors it keeps, by their SHA-256; the learner run's arithmetic; the card's 48 runs;
  - the seeds: the ruling's, distinct, and held by no other file of the tree.

`python vectors/e3w/predict.py --data <recordings> --check` works the prediction again from the recordings and holds
the table's figures to prediction.json's; that is a run of about ten seconds, and not in the gate.

WHAT THIS CANNOT SEE: an import made by a name put together at run time, or a module loaded by path (the check refuses
`__import__`, importlib and a relative import, and nothing else of that kind); whether the forecasts are right (they
are ESTIMATEs, and the run judges, not this); whether prediction.json was written before the run that it predicts
(the commit order says that, and the ledger).
"""
import ast
import hashlib
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "vectors", "e3w")
PREDICT = os.path.join(HERE, "predict.py")
PREDICTION = os.path.join(HERE, "prediction.json")
RULE = os.path.join(HERE, "rule.json")
E3S = os.path.join(ROOT, "vectors", "e3s")
JUDGE_OUTPUT = os.path.join(ROOT, "docs", "studies", "e3", "run", "judge-output.txt")
STATIONS = ("MPP", "CDM", "HDH", "SRN")

# THE COMMITTED TABLE, as the lead ruled it (lead.md, 06:14) from E3W's design (E3W.md, 06:13, item 2): order,
# forecast (anchor the matched filter), forecast anchored to v1.0, then against the matched filter and against v1.0
# each (cost, se, reading). The table's digits: four.
RULED = {
    "MPP": (2, 0.0125, 0.0130, 0.0005, 0.0057, "REACHES", 0.0001, 0.0061, "REACHES"),
    "CDM": (1, 0.7017, 0.7805, -0.0377, 0.0508, "REACHES", -0.0517, 0.0508, "REACHES"),
    "HDH": (1, 0.1355, 0.1283, 0.2778, 0.0284, "SHORT", -0.0161, 0.0054, "REACHES"),
    "SRN": (1, 0.1369, 0.1373, 0.0169, 0.0069, "REACHES", 0.0168, 0.0068, "REACHES"),
}
# The forecasts by order, beyond the bound for the record (item 2's table): orders 1, 2, 3, 4, 6, 8, 12, 16.
BY_ORDER = {
    "MPP": (0.0121, 0.0125, 0.0128, 0.0128, 0.0129, 0.0126, 0.0127, 0.0130),
    "CDM": (0.7017, 0.7045, 0.7012, 0.7026, 0.7081, 0.7029, 0.7282, 0.7781),
    "HDH": (0.1355, 0.0681, 0.3877, 0.4790, 0.5264, 0.5500, 0.5791, 0.0526),
    "SRN": (0.1369, 0.1338, 0.1414, 0.1427, 0.1439, 0.1493, 0.1514, 0.1561),
}
SEEDS = {"against_matched": 2026121010, "against_v1": 2026121020, "carry": 2026121030}
PREDICTION_SEED = 20261210
SHORT_NOISE_SEED = 2026121040     # the short form's colour (rule.json "short"); its own seeds are the bases + 4
Z_READ = 4.0
OWN = ("vectors/e3w/", "tests/test_e3w_", "hw/e3w/", "docs/model/e3w.md", "docs/host/e3w.md")
SEED_PATTERN = re.compile(r"(?<![\w.-])(2026\d{4}(?:\d{2})?)(?![\w.-])")
SEED_TOPS = ("tests", "vectors", "hw", "model", "learn", "stats", "host", "docs", "tools")
# The one holder of an E3W seed elsewhere in the tree, by the lead's ruling of 2026-12-10 (the round's ledger, E3W.md,
# the entry headed 07:59): that file and that seed only, and only where every occurrence of the seed in it is inside
# the phrase given. Any other holder of any E3W seed fails.
EXEMPT = {
    ("vectors/lrn-w/cases.json", 2026121010): {
        "phrase": "drawn coloured, seed 2026121010",
        "why": "LRN-W's hand-worked vector names the seed in its 'worked' text: its channels 1 and 2 were drawn by "
               "Python's Mersenne Twister, `rng = random.Random(2026121010)` (LRN-W's make_vector.py, line 247, in the "
               "round's scratch; READ 2026-12-10). E3W's against_matched seed at MPP feeds numpy's PCG64, which "
               "resamples MPP's held-out blocks (stats/empirical.py, `_resample_index`). The two share no generator, "
               "frame, read or index, and nothing E3W measures reads that vector.",
    },
}


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def foreign_imports(text):
    """Every import of a Python text that is not the standard library, numpy or spec.constants, and every dynamic
    import the text writes by name (`__import__`, importlib) or relative import. An empty list is rule 8's pass."""
    std = set(sys.stdlib_module_names) - {"importlib"}
    bad = []
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            for a in node.names:
                top = a.name.split(".")[0]
                if not (top in std or top == "numpy" or a.name == "spec.constants"):
                    bad.append(a.name)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            top = mod.split(".")[0]
            if node.level:
                bad.append("." * node.level + mod)
            elif mod == "spec":
                bad.extend("spec." + a.name for a in node.names if a.name != "constants")
            elif not (top in std or top == "numpy"):
                bad.append(mod)
        elif isinstance(node, ast.Name) and node.id == "__import__":
            bad.append("__import__")
        elif isinstance(node, ast.Attribute) and node.attr in ("import_module", "__import__"):
            bad.append(node.attr)
    return bad


def committed_row(c):
    return (c["order"], round(c["forecast"], 4), round(c["forecast_anchored_to_v1"], 4),
            round(c["against_matched"]["cost"], 4), round(c["against_matched"]["se"], 4),
            c["against_matched"]["reading"], round(c["against_v1"]["cost"], 4), round(c["against_v1"]["se"], 4),
            c["against_v1"]["reading"])


def reading(cost, se):
    """E3S's reading at 4 paired standard errors."""
    if cost > Z_READ * se:
        return "SHORT"
    if cost < -Z_READ * se:
        return "AHEAD"
    return "REACHES"


def e3s_held():
    """E3S's held-out figures from its committed judge output, by this file's own parse."""
    pat = re.compile(r"^\s*(MPP|CDM|HDH|SRN): the matched filter (\d+) of (\d+), the learner (\d+) of (\d+); "
                     r"cost [+-][0-9.]+, se ([0-9.]+), ")
    out = {}
    with open(JUDGE_OUTPUT, encoding="utf-8") as f:
        for line in f:
            m = pat.match(line)
            if m:
                out[m.group(1)] = (int(m.group(2)) / int(m.group(3)), int(m.group(4)) / int(m.group(5)),
                                   float(m.group(6)))
    return out


# ------------------------------------------------------------------ rule 8

def test_gate_comparison_rules__e3w_rule_8_the_prediction_is_committed_and_imports_nothing_it_predicts():
    with open(PREDICT, encoding="utf-8") as f:
        text = f.read()
    bad = foreign_imports(text)
    pred = read_json(PREDICTION)
    print("E3W rule 8: predict.py's foreign imports %s; prediction.json's script %s..., the file's %s..."
          % (bad, pred["script_sha256"][:16], file_sha256(PREDICT)[:16]))
    assert bad == []
    assert pred["script_sha256"] == file_sha256(PREDICT)


def test_control_comparison_rules__e3w_rule_8_a_prediction_that_imports_what_it_predicts_or_is_not_its_scripts_is_refused():
    with open(PREDICT, encoding="utf-8") as f:
        text = f.read()
    anchor = "from spec import constants as C  # noqa: E402\n"
    assert anchor in text
    planted = {
        "the model": "from model import weights\n",
        "the statistics": "import stats.empirical as SE\n",
        "learn/": "from learn import trainer\n",
        "spec beyond constants": "from spec import undertone_pkg\n",
        "a relative import": "from . import sibling\n",
        "a name made at run time": "W = __import__('mo' + 'del')\n",
        "importlib": "import importlib\n",
    }
    seen = {}
    for name, line in planted.items():
        seen[name] = foreign_imports(text.replace(anchor, anchor + line, 1))
    print("E3W rule 8's control: %s" % seen)
    assert all(seen.values()), "a planted import the check passed: %s" % [k for k, v in seen.items() if not v]
    pred = read_json(PREDICTION)
    assert pred["script_sha256"] != hashlib.sha256((text + "# one more line\n").encode()).hexdigest()


# ------------------------------------------------------------------ the committed table

def test_e3w_prediction_the_committed_table_is_the_rulings_and_each_reading_its_own_cost_and_se():
    pred = read_json(PREDICTION)
    got = {st: committed_row(pred["stations"][st]["committed"]) for st in STATIONS}
    for st in STATIONS:
        print("E3W prediction %s: %s; ruled %s" % (st, got[st], RULED[st]))
    assert got == RULED
    for st in STATIONS:
        c = pred["stations"][st]["committed"]
        for side in ("against_matched", "against_v1"):
            assert c[side]["reading"] == reading(c[side]["cost"], c[side]["se"]), (st, side)
    assert pred["candidates"] == [1, 2] and pred["z_reading"] == Z_READ


def test_e3w_prediction_its_order_rule_and_its_forecasts_by_order_are_the_designs():
    pred = read_json(PREDICTION)
    for st in STATIONS:
        r = pred["stations"][st]
        f = r["forecast"]
        row = tuple(round(f["w%d" % p]["matched, named"], 4) for p in pred["orders"])
        print("E3W prediction %s by order %s: %s; found on blocks 64-95 at orders 1 and 2: %.4f %.4f"
              % (st, pred["orders"], row, r["found_64_95"]["w1"], r["found_64_95"]["w2"]))
        assert row == BY_ORDER[st]
        f1, f2 = r["found_64_95"]["w1"], r["found_64_95"]["w2"]
        assert r["committed"]["order"] == (1 if f1 >= f2 else 2), "the most found, ties to the smaller order"
        assert r["v1_named_equals_e3s_part"] is True


def test_e3w_prediction_held_out_figures_are_e3s_own_and_only_training_blocks_were_read():
    pred = read_json(PREDICTION)
    held = e3s_held()
    blocks = read_json(os.path.join(E3S, "blocks.json"))
    assert sorted(held) == sorted(STATIONS)
    for st in STATIONS:
        r = pred["stations"][st]
        matched, v1, se = held[st]
        assert (r["held_read"]["matched"], r["held_read"]["v1"], r["held_read"]["se_v1_against_matched"]) == \
            (matched, v1, se)
        rows = [u for s in blocks["stations"] if s["station"] == st for u in s["blocks_used"] if u["role"] == "training"]
        want = hashlib.sha256("\n".join(u["payload_sha256"] for u in rows).encode()).hexdigest()
        assert len(rows) == 128 and r["training_blocks_read"] == 128 and r["training_blocks_sha256"] == want
        if st in pred["se_from_e3s"]:
            assert r["committed"]["against_matched"]["se"] == se == r["committed"]["against_v1"]["se"]
    assert pred["se_from_e3s"] == ["CDM"] and pred["blind"] == ["MPP"]


# ------------------------------------------------------------------ the rule

def test_e3w_rule_keeps_e3s_vectors_by_their_hashes_and_its_arithmetic_holds():
    r = read_json(RULE)
    e3s = read_json(os.path.join(E3S, "rule.json"))
    for key, name in (("rule_sha256", "rule.json"), ("blocks_sha256", "blocks.json"),
                      ("injection_sets_sha256", "injection_sets.json")):
        assert r["e3s"][key] == file_sha256(os.path.join(E3S, name)), name
    bf = e3s["block_frames"]
    run = r["learner_run"]
    t0, t1 = run["training_blocks"]
    assert (t0, t1) == tuple(r["named_training"]["training_blocks"]) == (96, 127)
    assert run["E"] == (t1 - t0 + 1) * bf == r["named_training"]["frames"]
    assert r["named_training"]["records"] == run["E"] // e3s["layout"]["training_trial"] == \
        e3s["named_model"]["records"]
    assert run["c"] == run["E"] + run["commit_after"] and run["H"] == run["E"] + bf
    assert run["probe_records"] == run["H"] - run["c"]
    assert 0 <= run["gap"]["calibration_block"] < e3s["use"]["calibration"]
    o = r["order"]
    assert o["candidates"] == [1, 2] and o["order_max"] == max(o["candidates"])
    assert o["judged_on_training_blocks"] == [64, 95] and o["reads_training_blocks"] == [64, 127]
    card = r["card"]
    tiles = [b for a, z in card["matched_pieces"] for b in range(a, z + 1)]
    assert tiles == list(range(e3s["use"]["held_out"])) and card["matched_pieces"][1:] == card["pieces"]
    held0 = card["matched_pieces"][0][1] + 1
    assert card["learner_runs"]["frames"] == run["H"] + held0 * bf
    assert card["runs_a_station"] == 2 * (1 + len(card["pieces"])) + len(card["matched_pieces"]) == 12
    assert card["runs"] == card["runs_a_station"] * len(r["stations"]) == 48
    assert r["stations"] == e3s["stations"]


def test_e3w_seeds_are_the_rulings_and_no_other_file_of_the_tree_holds_them():
    r = read_json(RULE)
    pred = read_json(PREDICTION)
    assert {k: r["seeds"][k] for k in SEEDS} == SEEDS and pred["seed"] == PREDICTION_SEED
    assert r["short"]["seeds"] == {k: v + len(r["stations"]) for k, v in SEEDS.items()}
    assert r["short"]["noise"]["seed"] == SHORT_NOISE_SEED
    ours = {SEEDS[k] + i for k in SEEDS for i in range(len(r["stations"]) + 1)} | {PREDICTION_SEED, SHORT_NOISE_SEED}
    assert len(ours) == 3 * (len(r["stations"]) + 1) + 2
    found, exempted = holders(ROOT, ours)
    print("E3W's seeds %s; held elsewhere in the tree: %s; exempted by the lead's ruling: %s" % (sorted(ours), found,
                                                                                               sorted(exempted)))
    assert found == {}


def holders(root, ours, exempt=EXEMPT):
    """({file: E3W seeds it holds}, the exemptions met): every .py, .json and .toml under the tree's tops but E3W's own
    files. An exempt (file, seed) is left out only where every occurrence of the seed's digits in that file is inside
    its phrase."""
    found, exempted = {}, set()
    for top in SEED_TOPS:
        for dirpath, _dirs, files in os.walk(os.path.join(root, top)):
            for f in files:
                if not f.endswith((".py", ".json", ".toml")):
                    continue
                full = os.path.join(dirpath, f)
                rel = os.path.relpath(full, root).replace("\\", "/")
                if rel.startswith(OWN):
                    continue
                with open(full, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
                for m in SEED_PATTERN.finditer(text):
                    seed = int(m.group(1))
                    if seed not in ours:
                        continue
                    e = exempt.get((rel, seed))
                    if e is not None and text.count(str(seed)) == text.count(e["phrase"]):
                        exempted.add((rel, seed))
                        continue
                    found.setdefault(rel, set()).add(seed)
    return found, exempted


@pytest.mark.parametrize("seed", sorted(SEEDS.values()))
def test_e3w_seed_check_finds_a_seed_planted_elsewhere_and_passes_a_run_id(seed):
    planted = "SEED = %d\nRUN = '20261210-063000-cb17547'\n" % (seed + 2)
    got = {int(m.group(1)) for m in SEED_PATTERN.finditer(planted)}
    assert seed + 2 in got and 20261210 not in got


def test_e3w_seed_check_the_exemption_is_that_file_that_seed_and_that_phrase_alone(tmp_path):
    """The control of the lead's exemption: in a tree of its own, the exempt file holding the seed in its phrase alone
    is passed; another file with the same phrase, the exempt file holding the seed once more outside its phrase, and
    the exempt file holding another E3W seed, each fail by name."""
    ours = {SEEDS[k] + i for k in SEEDS for i in range(5)} | {PREDICTION_SEED, SHORT_NOISE_SEED}
    (path, seed), = EXEMPT
    phrase = EXEMPT[(path, seed)]["phrase"]
    worked = '{"worked": "channels 1 and 2 %s, attempt 0"}\n' % phrase

    def tree(name, files):
        root = tmp_path / name
        for rel, text in files.items():
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            (root / rel).write_text(text, encoding="utf-8")
        return str(root)

    got = {"alone": holders(tree("alone", {path: worked}), ours),
           "elsewhere": holders(tree("elsewhere", {path: worked, "vectors/other/cases.json": worked}), ours),
           "a field": holders(tree("field", {path: worked + '{"seed": %d}\n' % seed}), ours),
           "another seed": holders(tree("another", {path: worked + '{"seed": %d}\n' % (seed + 10)}), ours)}
    print("E3W seed exemption's control: %s" % got)
    assert got["alone"] == ({}, {(path, seed)})
    assert got["elsewhere"] == ({"vectors/other/cases.json": {seed}}, {(path, seed)})
    assert got["a field"] == ({path: {seed}}, set())
    assert got["another seed"] == ({path: {seed + 10}}, {(path, seed)})
