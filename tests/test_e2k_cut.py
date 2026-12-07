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
flag it hands run_piece is one host.run_case declares; each run is under `timeout 900` with its stdin closed; its
refusals are each before any run; the first run keep does not find IDENTICAL stops the day; records.bin is removed only
after keep's exit 0, only in the full form and only for a host-loaded run; it reads the order file's six fields as
hw/e2k/e2k.py writes them.
WHAT IT CANNOT SEE: what the box makes of the script; a change of its behaviour that keeps the lines read here passes.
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


def code():
    return [line for line in text().split("\n") if line.strip() and not line.lstrip().startswith("#")]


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


def test_e2k_box_its_refusals_are_each_before_any_run_the_manifests_check_and_control_among_them():
    lines = code()
    first_run = lines.index("while read -r name case blob epoch kind script; do")
    refusals = [i for i, line in enumerate(lines) if "refuse " in line and "refuse()" not in line]
    assert len(refusals) == 11 and max(refusals) < first_run
    said = " ".join(lines[i] for i in refusals)
    for what in ("no order file", "exists", "no image at", "the image is", "the tree's definition",
                 "bytes free; the $FORM form needs", "no run $name in", "are not each their SHA-256",
                 "cannot enter", "the manifest's check of", "the manifest's control did not pass"):
        assert what in said, what
    assert any('check --commit "$COMMIT" --xclbin "$IMG" --manifest "$MAN")' in line for line in lines)
    assert any('control --xclbin "$IMG" --manifest "$MAN" --scratch "$R/manifest-control")' in line for line in lines)
    assert any("formfield box_needs_bytes" in line for line in lines)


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
