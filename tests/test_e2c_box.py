"""E2C: what the box runs for stage E2 on the card (hw/e2c/box_e2.sh), read, never run: no test may start that shell
(CLAUDE.md, trap 13).

It holds that the script runs `hw/e0c/run_piece.py` and Python's -c with json and sys, nothing else of Python, and that
what run_piece reaches imports nothing from tests/, learn/, stats/ or hw/e2c/ and needs no more than the standard
library (E0C's own import check, imported); that every flag it hands run_piece is one host.run_case declares; that
each run sits under `timeout 900` with its stdin closed; that nothing stops the script after a run that ends refused
(no `set -e`, and every exit is a refusal before the first run); that its refusals are the ones docs/host/e2c.md
names, each before any run; that it reads the order file's six fields as `hw/e2c/e2c.py` writes them, and a form's
free-space need from cases.json, as `cases` writes it; that only a host-loaded run's trace is removed; that each
run's records are sized against its frames; and that SHA256SUMS covers every file the run folder keeps.
WHAT IT CANNOT SEE: what the box makes of the script. `bash -n` was run on it by hand (the ledger), and a change of its
behaviour that keeps the lines read here passes.
"""
import os
import re

import test_e0c_compare as T0
import test_lrn_c_box as LB

from hw.e2c import e2c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "hw", "e2c", "box_e2.sh")


def text():
    with open(SCRIPT, encoding="utf-8") as f:
        return f.read()


def code():
    return [line for line in text().split("\n") if line.strip() and not line.lstrip().startswith("#")]


def test_e2c_nothing_the_box_runs_imports_from_tests_learn_stats_or_hw_e2c_or_needs_more_than_the_standard_library():
    files = [os.path.join(ROOT, "hw", "e0c", "run_piece.py")]
    assert T0.box_findings(files) == []
    tree, _other = T0.reached(files)
    assert not any(n.startswith(("learn", "stats", "hw.e2c", "hw.lrnc", "hw.e1c", "tests")) for n in tree)
    runs = [line.split("python3", 1)[1].split()[0] for line in code() if "python3" in line]
    assert sorted(set(runs)) == ["-c", "hw/e0c/run_piece.py"]
    for line in code():
        if "python3 -c" in line:
            assert T0.imported(line.split('"')[1]) == ["json", "sys"], line


def test_e2c_every_flag_the_box_script_hands_run_piece_is_one_run_case_takes():
    lines = code()
    at = [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line][0]
    handed_lines = lines[at:at + 3] + [line for line in lines if line.strip().startswith('learn="--learn')]
    handed = set(w for w in " ".join(handed_lines).replace('"', " ").split() if w.startswith("--"))
    others = set(w for line in lines if line not in handed_lines for w in line.replace('"', " ").split()
                 if w.startswith("--"))
    assert others == {"--info", "--input", "--output=avail"}, "flags of xclbinutil and df alone elsewhere"
    assert handed == {"--xclbin", "--shim", "--blob", "--epoch", "--table", "--seed", "--frames", "--schedule", "--out",
                      "--polls", "--learn", "--count-bits", "--update-frames"}
    assert handed <= LB.run_case_flags(), handed - LB.run_case_flags()


def test_e2c_the_box_script_bounds_each_run_and_goes_on_after_a_refused_one():
    lines = code()
    runs = [line for line in lines if "python3 hw/e0c/run_piece.py" in line]
    assert len(runs) == 1 and '(cd "$H" && timeout 900 python3 hw/e0c/run_piece.py' in runs[0]
    tail = lines[lines.index(runs[0]) + 2]
    assert tail.strip().endswith('> "$R/$name.log" 2>&1 < /dev/null'), tail
    assert "set -u" in lines and not any(line.strip().startswith("set -e") or "errexit" in line for line in lines)
    exits = [line.strip() for line in lines if "exit" in line.replace("exit $?", "")]
    assert exits == ['echo "REFUSED: $*"; exit 1'], exits
    loop = lines.index("while read -r name case blob epoch kind script; do")
    assert lines[loop + 5] == '    one "$name" "$case" "$blob" "$epoch" "$kind" "$script"'
    assert lines[loop + 6] == 'done < "$ORDER"'


def test_e2c_the_box_scripts_refusals_are_each_before_any_run():
    lines = code()
    first_run = lines.index("mkdir -p \"$R\"; cd \"$R\" || refuse \"cannot enter $R\"")
    refusals = [i for i, line in enumerate(lines) if "refuse " in line and "refuse()" not in line]
    assert len(refusals) == 8 and max(refusals) <= first_run
    said = " ".join(lines[i] for i in refusals)
    for what in ("no order file", "exists", "no image at", "the image is", "the tree's definition",
                 "bytes free; the $FORM form needs", "no run $name in", "cannot enter"):
        assert what in said, what
    assert any("formfield box_needs_bytes" in line for line in lines)
    assert any("df -B1 --output=avail /data" in line for line in lines)


def test_e2c_the_box_script_reads_the_order_files_six_fields_as_cases_writes_them():
    r = {"name": "f-learner-p0", "case": "full/learner", "blob": "frozen.blob", "epoch": 0, "learn": True,
         "script": "script-full.json"}
    assert e2c.order_line(r).split(" ") == ["f-learner-p0", "full/learner", "frozen.blob", "0", "learn",
                                            "script-full.json"]
    r = dict(r, name="f-e1-p2", case="full/held-p2", blob="e1.blob", learn=False, script="-")
    assert e2c.order_line(r).split(" ") == ["f-e1-p2", "full/held-p2", "e1.blob", "0", "load", "-"]
    lines = code()
    assert any('if [ "$kind" = learn ]; then' in line for line in lines)
    learn = [line for line in lines if line.strip().startswith('learn="--learn')][0]
    assert '--learn $CASES/$script --count-bits $(field "$d/piece.json" count_bits)' in learn
    assert '--update-frames $(field "$d/piece.json" update_frames)' in learn


def test_e2c_the_box_script_sizes_each_runs_records_removes_only_a_host_loaded_runs_trace_and_sums_the_rest():
    lines = code()
    assert any('if [ "$size" -eq $((frames * RB)) ]; then' in line for line in lines)
    assert any('RB=$(field "$CASES/cases.json" record_bytes)' in line for line in lines)
    removes = [line for line in lines if re.search(r"\brm\b", line)]
    assert len(removes) == 1 and 'rm -f "$R/$name/trace.json"' in removes[0]
    guard = lines[lines.index(removes[0]) - 1]
    assert guard.strip() == 'if [ "$kind" = load ] && [ -f "$R/$name/trace.json" ]; then'
    sums = [line for line in lines if "> SHA256SUMS" in line][0]
    for what in ("*/records.bin", "*/report.json", "*/trace.json", "*.log", "*.txt"):
        assert what in sums, what


def test_e2c_the_box_script_is_started_detached_and_checks_the_image_by_its_sha256():
    t = text()
    head = [line for line in t.split("\n") if "nohup setsid " in line]
    assert len(head) == 1 and head[0].lstrip("# ").startswith("nohup setsid ") and \
        head[0].endswith("<host tree>/hw/e2c/box_e2.sh <host tree> <build folder> <cases> <short|full> <image sha256> \\")
    assert "#       [run ...] > <log> 2>&1 < /dev/null &" in t
    lines = code()
    assert 'H=$1; B=$2; CASES=$3; FORM=$4; WANT=$5; shift 5' in lines
    assert any('GOT=$(sha256sum "$(readlink -f "$IMG")" | cut -d\' \' -f1)' in line for line in lines)
    assert any('[ "$GOT" = "$WANT" ] || refuse' in line for line in lines)
    assert any("xclbinutil --info --input" in line and "DATA_CLK" in line for line in lines)
