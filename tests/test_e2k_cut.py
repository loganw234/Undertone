"""E2K: the card's side of stage E2's noise-colour form, without a frame (docs/model/e2k.md, "The card's side").

THE STATED CUT, from each form's plan and its committed listing (vectors/e2k/recordings.json), no recording read:
  short   s-learner, frames 0 to 1,302,528, 33 recordings, its 6,048 truth records; s-frozen, s-whitened and the
          control s-changed, each H = 278,528 to L, 1,024,000 frames, 16 recordings, 4,000 truth records: 4,374,528
          frames in all;
  full    f-learner-p0, frames 0 to B = 6,678,528, 117 recordings, 2,048 truth records; f-named-p1 at epoch 16, and
          f-frozen and f-whitened at p0 (H to B, 100 recordings, no truth record) and p1 (B to L, 100 recordings, 50,000
          truth records), 6,400,000 frames each: 38,678,528 frames in all.
Each piece is under one segment's bound beside its replay, 7,894,923 frames under s16x1 (hw/e3c/cut.py's most_frames,
imported); each replay list tiles its piece; each pulse lies inside one piece, and the pieces' records put back are the
form's. Each refusal of the cut alone, on a small plan.

THE BOX'S SCRIPT (hw/e2k/box_e2k.sh), read, never run: no test may start that shell (CLAUDE.md, trap 13). It runs
hw/e0c/run_piece.py, hw/e3c/keep.py, hw/manifest.py and Python's -c with json and sys, nothing else of Python; every
flag it hands run_piece is one host.run_case declares; each run is under `timeout 900` with its stdin closed; the
first run keep does not find IDENTICAL stops the day; records.bin is removed only after keep's exit 0, only in the full
form and only for a host-loaded run; it reads the order file's six fields as hw/e2k/e2k.py writes them.
THE REFUSALS ARE HELD BY THEIR CONDITIONS (the lead's ruling of 11:10, after VE2K; S24C's 64ef4a2 the pattern). The
script's paths are the box's own (/data, /opt/xilinx, the card's BDF), and it is never run here. So each of its eleven
refusals is held by its condition's exact text (`REFUSALS`): the lines that work its operands and the line that tests
them, contiguous, in the script's order, each before the one line that starts a run; `refuse`, `field` and
`formfield` themselves (`HELPERS`); and the script refusing on as many lines as REFUSALS holds. What the definition
refusal reads of the host tree, spec/constants.py's SPEC_SHA256 line, is held here too. The control: a copy written
into tmp_path with one clause of one refusal taken out (each clause on its own where a condition has two: the
definition, the manifest's check and its control), or one helper weakened, for each; the holder names that one and
no other.
WHAT IT CANNOT SEE: what the box makes of the script. A change of its behaviour that keeps the lines read here passes;
so does a fault in a line held here exactly as written, which only a reading of the line finds.
"""
import os
import re

import pytest

import test_e0c_compare as T0
import test_e2k_drift as D
import test_lrn_c_box as LB

from hw.e2k import e2k
from hw.e2k.errors import E2KRefusal, NAMES
from hw.e3c import cut as E3CUT
from spec import constants as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "hw", "e2k", "box_e2k.sh")
SMALL = D.make_plan("small", 4, 96, 8, D.SHORT_SEED, held_block=512, delay=384, guard=32)


def stated(form):
    return e2k.layout(D.plan(form), form, D.committed_recordings(form))


def small(form="short"):
    """A small layout of the form: E2C's small plan (96 calibration blocks, 8 test trials) with E2K's colour and
    recordings of 512 frames. Its listing is the cut `test_e2k_drift.recording_blocks` makes; no file is read."""
    rows = [{"file": "e2k-small-%03d.rec" % k, "first": a, "frames": b - a, "payload_sha256": "%064x" % k}
            for k, (a, b) in enumerate(D.recording_blocks(SMALL))]
    return e2k.layout(SMALL, form, rows)


def refused(name, fn, *args, **kw):
    with pytest.raises(E2KRefusal) as e:
        fn(*args, **kw)
    assert e.value.name == name, e.value
    return e.value.detail


# ------------------------------------------------------------------ the stated cut

def test_e2k_cut_the_stated_short_form_is_one_learner_piece_and_three_held_runs_of_1024000_frames():
    lay = stated("short")
    assert (lay["H"], lay["B"], lay["L"], lay["changed_at"], lay["probe"], lay["named_epoch"]) == (
        278528, 790528, 1302528, 100017, [270336, 8192], 16)
    learner, held = e2k.pieces_of(lay)
    assert learner == [e2k.Piece("learner", 0, 1302528)] and held == [e2k.Piece("p0", 278528, 1024000)]
    e2k.check_schedules(lay, learner, held)
    assert [len(e2k.schedule_of(lay, pc)) for pc in learner + held] == [6048, 4000]
    reps = [e2k.replay_of(lay, pc) for pc in learner + held]
    assert [len(r["recordings"]) for r in reps] == [33, 16]
    assert [r["recordings"][0]["file"] for r in reps] == ["e2k-short-000.rec", "e2k-short-017.rec"]
    runs = e2k.runs_of(lay)
    assert [e2k.order_line(r) for r in runs] == [
        "s-learner short/learner frozen.blob 0 learn script-short.json", "s-frozen short/p0 frozen.blob 0 load -",
        "s-whitened short/p0 whitened.blob 0 load -", "s-changed short/changed whitened.blob 0 load -"]
    assert sum(e2k.case_piece(lay, r["case"]).frames for r in runs) == 4374528
    assert e2k.box_records(lay, runs) == (4374528 * 21, 0), "the short form keeps every records file"


def test_e2k_cut_the_stated_full_form_is_the_learner_to_b_and_five_held_runs_of_6400000_frames():
    lay = stated("full")
    assert (lay["H"], lay["B"], lay["L"]) == (278528, 6678528, 13078528)
    learner, held = e2k.pieces_of(lay)
    assert learner == [e2k.Piece("learner", 0, 6678528), e2k.Piece("p1", 6678528, 6400000)]
    assert held == [e2k.Piece("p0", 278528, 6400000), e2k.Piece("p1", 6678528, 6400000)]
    e2k.check_schedules(lay, learner, held)
    assert [len(e2k.schedule_of(lay, pc)) for pc in learner[:1] + held] == [2048, 0, 50000]
    assert [len(e2k.replay_of(lay, pc)["recordings"]) for pc in learner[:1] + held] == [117, 100, 100]
    runs = e2k.runs_of(lay)
    assert [e2k.order_line(r) for r in runs] == [
        "f-learner-p0 full/learner frozen.blob 0 learn script-full.json",
        "f-named-p1 full/p1 named-full.blob 16 load -",
        "f-frozen-p0 full/p0 frozen.blob 0 load -", "f-frozen-p1 full/p1 frozen.blob 0 load -",
        "f-whitened-p0 full/p0 whitened.blob 0 load -", "f-whitened-p1 full/p1 whitened.blob 0 load -"]
    assert sum(e2k.case_piece(lay, r["case"]).frames for r in runs) == 38678528
    assert e2k.box_records(lay, runs) == (6678528 * 21, 6400000 * 21), "the learner's kept, the largest load removed"


def test_e2k_cut_every_stated_piece_is_under_one_segments_bound_beside_its_replay():
    assert e2k.MOST == E3CUT.most_frames("s16x1") == 7894923
    for form in e2k.FORMS:
        learner, held = e2k.pieces_of(stated(form))
        assert max(pc.frames for pc in learner + held) <= e2k.MOST, form
    lay = stated("full")
    detail = refused("PIECE_LENGTH", e2k.pieces_of, lay, most=6678527)
    assert "piece learner holds 6678528 frames" in detail


# ------------------------------------------------------------------ the cut's refusals, each alone

def test_e2k_cut_a_bound_off_the_grid_not_a_recordings_first_frame_or_not_rising_is_refused():
    lay = small("full")
    assert e2k.pieces_of(lay)[1] == [e2k.Piece("p0", 8704, 6144), e2k.Piece("p1", 14848, 1024)]
    for bounds, what in (([8704, 14849], "off the grid"), ([8704, 14848 + 64], "not a recording's first frame"),
                         ([8704, 8704], "the bounds rise"), ([8768], "not H = 8704"), ([], "not H = 8704")):
        assert what in refused("PIECE_CUT", e2k.pieces_of, dict(lay, bounds=bounds)), bounds


def test_e2k_cut_a_pulse_split_by_a_pieces_edge_is_refused():
    lay = small("full")
    r = [x for x in lay["schedule"] if x["index"] >= lay["B"]][0]
    pc = e2k.Piece("cut", r["index"] + 1, lay["L"] - r["index"] - 1)
    assert "crosses piece cut's edge" in refused("PIECE_CUT", e2k.schedule_of, lay, pc)


def test_e2k_cut_a_replay_list_with_a_gap_a_repeat_a_stranger_or_a_short_end_is_refused():
    lay = small("short")
    pc = e2k.pieces_of(lay)[1][0]
    rep = e2k.replay_of(lay, pc)
    recs = rep["recordings"]
    other = dict(recs[2], payload_sha256="%064x" % 999)
    for bad, what in ((recs[:1] + recs[2:], "a gap"), (recs[:2] + recs[1:], "a repeat"),
                      (recs[:2] + [other] + recs[3:], "is not one of the listing's"), (recs[:-1], "not at its end")):
        assert what in refused("PIECE_SET", e2k.check_replay, lay, pc, dict(rep, recordings=bad))
    assert "a replay list of 7167 frames" in refused("PIECE_SET", e2k.check_replay, lay, pc, dict(rep, frames=7167))
    learner, held = e2k.pieces_of(lay)
    e2k.check_schedules(lay, learner, held)
    assert "the pieces' records put back are 0" in refused("PIECE_SET", e2k.check_schedules, lay, learner, [])


def test_e2k_cut_the_refusal_names_are_the_definitions_and_the_seven_of_this_folder():
    assert set(NAMES) >= {"RUN_LENGTH", "RECORD_ORDER", "REPLAY_HASH"}
    assert NAMES[-7:] == ("PIECE_CUT", "PIECE_LENGTH", "PIECE_SET", "CASE_SET", "NAMED_SET", "PIECE_READS",
                          "SCRIPT_WINDOW")
    with pytest.raises(ValueError):
        E2KRefusal("NOT_A_NAME")
    assert refused("CASE_SET", e2k.layout, SMALL, "medium", [])


# ------------------------------------------------------------------ the box's script, read

def text():
    with open(SCRIPT, encoding="utf-8") as f:
        return f.read()


def code(t=None):
    t = text() if t is None else t
    return [line for line in t.split("\n") if line.strip() and not line.lstrip().startswith("#")]


def test_e2k_box_nothing_the_box_runs_imports_from_tests_learn_stats_or_needs_numpy():
    files = [os.path.join(ROOT, *f.split("/")) for f in ("hw/e0c/run_piece.py", "hw/e3c/keep.py")]
    assert T0.box_findings(files) == []
    tree, _other = T0.reached(files)
    assert "host.library" in tree and "host.run_case" in tree
    assert not any(n.startswith(("learn", "stats", "hw.e1c", "hw.e2c", "hw.e2k", "tests", "numpy")) for n in tree)
    assert T0.box_findings([os.path.join(ROOT, "hw", "e2k", "errors.py")]) == [], "the box may import the refusals"
    runs = [line.split("python3", 1)[1].split()[0] for line in code() if "python3" in line]
    assert sorted(set(runs)) == ["-c", "hw/e0c/run_piece.py", "hw/e3c/keep.py", "hw/manifest.py"]
    for line in code():
        if "python3 -c" in line:
            assert T0.imported(line.split('"')[1]) == ["json", "sys"], line


def test_e2k_box_every_flag_it_hands_run_piece_is_one_run_case_takes():
    lines = code()
    at = [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line][0]
    handed = set(w for w in " ".join(lines[at:at + 4]).replace('"', " ").split() if w.startswith("--"))
    assert handed == {"--xclbin", "--shim", "--blob", "--epoch", "--table", "--seed", "--frames", "--schedule",
                      "--replay", "--recordings", "--out", "--polls"}
    learn = [line for line in lines if line.strip().startswith('learn="--learn')][0]
    handed |= set(w for w in learn.replace('"', " ").split() if w.startswith("--"))
    assert {"--learn", "--count-bits", "--update-frames"} <= handed <= LB.run_case_flags(), handed - LB.run_case_flags()


def test_e2k_box_each_run_is_bounded_and_the_day_stops_at_the_first_run_keep_does_not_find_identical():
    lines = code()
    runs = [line for line in lines if "python3 hw/e0c/run_piece.py" in line]
    assert len(runs) == 1 and '(cd "$H" && timeout 900 python3 hw/e0c/run_piece.py' in runs[0]
    tail = lines[lines.index(runs[0]) + 3]
    assert tail.strip().endswith('--out "$R/$name" --polls 2000000 $learn) > "$R/$name.log" 2>&1 < /dev/null'), tail
    assert "set -u" in lines and not any(line.strip().startswith("set -e") or "errexit" in line for line in lines)
    exits = [line.strip() for line in lines if re.search(r"\bexit\b", line.replace("exit $?", "").replace("exit $code", "")
                                                          .replace("exit $CHECK", "").replace("exit $CONTROL", ""))]
    assert exits == ['echo "REFUSED: $*"; exit 1'], exits
    keep = [i for i, line in enumerate(lines) if "python3 hw/e3c/keep.py" in line]
    assert len(keep) == 1 and '"$R/$name" "$R/$name.log" "$d" "$CASES/expect/$name.json"' in lines[keep[0]]
    assert lines[keep[0] - 1].strip() == '(cd "$R/$name" 2>/dev/null && sha256sum records.bin > records.sha256)'
    assert lines[keep[0] + 1].strip() == "code=$?"
    stop = lines.index('    if [ "$code" -ne 0 ]; then')
    assert lines[stop + 1:stop + 4] == ['        STOPPED="$name: keep exit $code"', "        return 1", "    fi"]
    loop = lines.index("while read -r name case blob epoch kind script; do")
    assert lines[loop + 5] == '    one "$name" "$case" "$blob" "$epoch" "$kind" "$script" || break'
    assert lines[loop + 6] == 'done < "$ORDER"'


def test_e2k_box_records_are_removed_only_after_keeps_exit_0_in_the_full_form_and_for_a_load_run():
    lines = code()
    removes = [i for i, line in enumerate(lines) if re.search(r"\brm\b", line)]
    assert len(removes) == 1 and lines[removes[0]].strip() == 'rm -f "$R/$name/records.bin" "$R/$name/trace.json"'
    stop = lines.index('    if [ "$code" -ne 0 ]; then')
    full = lines.index('    if [ "$FORM" = full ] && [ "$kind" = load ]; then')
    assert stop < full < removes[0] and lines[removes[0] + 1].strip() == "fi"
    sums = [line for line in lines if "> SHA256SUMS" in line][0]
    for what in ("*/records.bin", "*/records.sha256", "*/reads.bin", "*/head.bin", "*/hashes.json", "*/report.json",
                 "*/trace.json", "*.log", "*.txt"):
        assert what in sums, what


# The eleven refusals, in the script's order: each the exact code lines that work its operands and the line that tests
# them (the lead's ruling of 11:10, after VE2K; S24C's 64ef4a2 the pattern).
REFUSALS = (
    ("no order file", ('test -f "$ORDER" || refuse "no order file $ORDER"',)),
    ("the run folder there already", ('test ! -e "$R" || refuse "$R exists"',)),
    ("the image missing", ('test -f "$IMG" || refuse "no image at $IMG"',)),
    ("the image not the SHA-256 given", (
        '''GOT=$(sha256sum "$(readlink -f "$IMG")" | cut -d' ' -f1)''',
        '[ "$GOT" = "$WANT" ] || refuse "the image is $GOT, not $WANT"')),
    ("the tree's definition not the cases'", (
        '''TREE=$(grep -E '^SPEC_SHA256 = ' "$H/spec/constants.py" | cut -d'"' -f2)''',
        'CSPEC=$(field "$CASES/cases.json" spec_sha256)',
        '''[ -n "$TREE" ] && [ "$TREE" = "$CSPEC" ] || refuse "the tree's definition is ${TREE:-none}, the cases' '''
        '''${CSPEC:-none}"''')),
    ("/data with fewer bytes free than the form needs", (
        'NEED=$(formfield box_needs_bytes)',
        "FREE=$(df -B1 --output=avail /data | tail -1 | tr -d ' ')",
        '[ "$FREE" -ge "$NEED" ] || refuse "/data has $FREE bytes free; the $FORM form needs $NEED"')),
    ("a run named that is not in the order", (
        'for name in "$@"; do',
        '    grep -q "^$name " "$ORDER" || refuse "no run $name in $ORDER"',
        'done')),
    ("a recording not its SHA-256", (
        '(cd "$REC" && sha256sum -c --quiet "$CASES/recordings.sha256") || refuse "the recordings in $REC are not each '
        'their SHA-256 in $CASES/recordings.sha256"',)),
    ("the run folder not entered", ('mkdir -p "$R"; cd "$R" || refuse "cannot enter $R"',)),
    ("the manifest's check not passing", (
        '(cd "$H" && python3 hw/manifest.py check --commit "$COMMIT" --xclbin "$IMG" --manifest "$MAN") > '
        '"$R/manifest-check.txt" 2>&1',
        'CHECK=$?; cat "$R/manifest-check.txt"',
        '[ "$CHECK" -eq 0 ] && grep -q "^OK manifest" "$R/manifest-check.txt" || refuse "the manifest\'s check of $IMG '
        'against $MAN at $COMMIT did not pass (exit $CHECK)"')),
    ("the manifest's control not passing", (
        '(cd "$H" && python3 hw/manifest.py control --xclbin "$IMG" --manifest "$MAN" --scratch '
        '"$R/manifest-control") > "$R/manifest-control.txt" 2>&1',
        'CONTROL=$?; cat "$R/manifest-control.txt"',
        '[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED" "$R/manifest-control.txt" || refuse "the manifest\'s '
        'control did not pass (exit $CONTROL)"')),
)
# What every refusal rests on: the refusal itself, and the two readers of cases.json's fields.
HELPERS = (
    ("field() itself", ("field() {  # file key",
                        '    python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$1" "$2"',
                        "}")),
    ("formfield() itself", ("formfield() {  # key: a field of this form's entry in cases.json",
                            '''    python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['forms'][sys.argv[2]]'''
                            '''[sys.argv[3]])" "$CASES/cases.json" "$FORM" "$1"''',
                            "}")),
    ("refuse() itself", ("refuse() {", '    echo "REFUSED: $*"; exit 1', "}")),
)


def block_at(lines, block):
    """Where `block` stands in `lines` as a contiguous run, every place it does."""
    n = len(block)
    return [i for i in range(len(lines) - n + 1) if lines[i:i + n] == list(block)]


def refusal_findings(lines):
    """[] when each refusal's lines stand once, contiguous, in REFUSALS' order and before the one line that starts a
    run, the helpers are as HELPERS has them, and the script refuses on as many lines as REFUSALS holds; else the names
    of what is not."""
    wrong, at = [], -1
    runs = [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line]
    end = runs[0] if len(runs) == 1 else -1
    for name, block in HELPERS:
        if len(block_at(lines, block)) != 1:
            wrong.append(name)
    for name, block in REFUSALS:
        found = block_at(lines, block)
        if len(found) != 1 or found[0] <= at or found[0] + len(block) > end:
            wrong.append(name)
            continue
        at = found[0]
    if sum(1 for line in lines if "refuse " in line and "refuse()" not in line) != len(REFUSALS):
        wrong.append("a refusal REFUSALS does not hold")
    return wrong


def test_e2k_box_its_refusals_are_each_before_any_run_the_manifests_check_and_control_among_them():
    """Each of the eleven by its condition's exact lines (REFUSALS), in order, each before the line that starts a run,
    which is before the loop over the order; the helpers as HELPERS has them; and what the definition refusal reads of
    the host tree, spec/constants.py's one SPEC_SHA256 line, gives the definition's hash to the script's own
    `grep -E '^SPEC_SHA256 = ' | cut -d'"' -f2`, worked here on the file's lines."""
    lines = code()
    assert refusal_findings(lines) == []
    first = [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line][0]
    loop = lines.index("while read -r name case blob epoch kind script; do")
    refusals = [i for i, line in enumerate(lines) if "refuse " in line and "refuse()" not in line]
    assert len(refusals) == len(REFUSALS) == 11 and max(refusals) < first < loop
    with open(os.path.join(ROOT, "spec", "constants.py"), encoding="utf-8") as f:
        spec = [line for line in f.read().split("\n") if re.match(r"^SPEC_SHA256 = ", line)]
    assert len(spec) == 1 and spec[0].split('"')[1] == C.SPEC_SHA256


# One clause of each refusal taken out, each clause of a refusal of two on its own; and each helper weakened.
CLAUSES = {
    "no order file": [('test -f "$ORDER" || refuse', 'true || refuse')],
    "the run folder there already": [('test ! -e "$R" || refuse', 'true || refuse')],
    "the image missing": [('test -f "$IMG" || refuse', 'true || refuse')],
    "the image not the SHA-256 given": [('[ "$GOT" = "$WANT" ] || refuse', 'true || refuse')],
    "the tree's definition not the cases'": [('[ -n "$TREE" ] && [ "$TREE" = "$CSPEC" ] ||', '[ "$TREE" = "$CSPEC" ] ||'),
                                             ('[ -n "$TREE" ] && [ "$TREE" = "$CSPEC" ] ||', '[ -n "$TREE" ] ||')],
    "/data with fewer bytes free than the form needs": [('[ "$FREE" -ge "$NEED" ] || refuse', 'true || refuse')],
    "a run named that is not in the order": [('grep -q "^$name " "$ORDER" || refuse', 'true || refuse')],
    "a recording not its SHA-256": [('(cd "$REC" && sha256sum -c --quiet "$CASES/recordings.sha256") || refuse',
                                     'true || refuse')],
    "the run folder not entered": [('cd "$R" || refuse', 'cd "$R"; true || refuse')],
    "the manifest's check not passing": [
        ('[ "$CHECK" -eq 0 ] && grep -q "^OK manifest"', 'grep -q "^OK manifest"'),
        ('[ "$CHECK" -eq 0 ] && grep -q "^OK manifest" "$R/manifest-check.txt" ||', '[ "$CHECK" -eq 0 ] ||')],
    "the manifest's control not passing": [
        ('[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED"', 'grep -q "^CONTROL-DETECTED"'),
        ('[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED" "$R/manifest-control.txt" ||', '[ "$CONTROL" -eq 0 ] ||')],
    "field() itself": [('[sys.argv[2]])" "$1" "$2"', '.get(sys.argv[2], 0))" "$1" "$2"')],
    "formfield() itself": [("[sys.argv[3]])\"", ".get(sys.argv[3], 0))\"")],
    "refuse() itself": [('echo "REFUSED: $*"; exit 1', 'echo "REFUSED: $*"; exit 0')],
}
PLANTS = [(name, k) for name, _block in REFUSALS + HELPERS for k in range(len(CLAUSES[name]))]


def test_e2k_box_every_refusal_and_helper_has_its_clauses_taken_out():
    assert sorted(CLAUSES) == sorted(name for name, _block in REFUSALS + HELPERS)
    assert len(PLANTS) == 17 and [n for n, k in PLANTS if k] == ["the tree's definition not the cases'",
                                                                  "the manifest's check not passing",
                                                                  "the manifest's control not passing"]


@pytest.mark.parametrize("name,k", PLANTS, ids=["%s-%d" % (n, k) for n, k in PLANTS])
def test_e2k_box_control_a_copy_with_one_refusals_clause_taken_out_is_named_and_no_other(tmp_path, name, k):
    """The script copied into tmp_path with one clause of one refusal taken out, or one helper weakened (`CLAUSES`);
    the copy read back from there, and never started. The holder of the refusals names that refusal and no other; the
    tree's script it names none. A clause not found exactly once is PLANT-DOES-NOT-APPLY."""
    t = text()
    old, new = CLAUSES[name][k]
    if t.count(old) != 1:
        pytest.fail("PLANT-DOES-NOT-APPLY: %r is in hw/e2k/box_e2k.sh %d time(s)" % (old, t.count(old)))
    copy = tmp_path / "box_e2k.sh"
    with open(str(copy), "w", encoding="utf-8", newline="\n") as f:
        f.write(t.replace(old, new))
    with open(str(copy), encoding="utf-8") as f:
        planted = f.read()
    print("E2K box, %s, clause %d taken out (%r -> %r): %s" % (name, k, old, new, refusal_findings(code(planted))))
    assert refusal_findings(code(t)) == []
    assert refusal_findings(code(planted)) == [name]


def test_e2k_box_it_reads_the_order_files_six_fields_and_is_started_detached_under_round_9s_folder():
    r = e2k.runs_of(small("full"))[1]
    assert e2k.order_line(r).split(" ") == ["f-named-p1", "full/p1", "named-full.blob", "16", "load", "-"]
    t = text()
    head = [line for line in t.split("\n") if "nohup setsid " in line]
    assert len(head) == 1 and head[0].endswith(
        "<host tree>/hw/e2k/box_e2k.sh <host tree> <build folder> <cases> <recordings> <short|full> \\")
    assert "#       <image sha256> <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &" in t
    lines = code()
    assert 'H=$1; B=$2; CASES=$3; REC=$4; FORM=$5; WANT=$6; COMMIT=$7; MAN=$8; shift 8' in lines
    assert "K=/data/undertone-r9/e2k" in lines
    assert any('[ "$GOT" = "$WANT" ] || refuse' in line for line in lines)
    assert any("xclbinutil --info --input" in line and "DATA_CLK" in line for line in lines)
