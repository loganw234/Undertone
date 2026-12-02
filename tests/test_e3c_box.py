"""E3C: what the box runs for stage E3 on the card (hw/e3c/box_e3.sh), read, never run: no test may start that shell
(CLAUDE.md, trap 13).

It holds that the script runs `hw/e0c/run_piece.py`, `hw/e3c/keep.py`, `hw/manifest.py` and Python's -c with json and
sys, nothing else of Python, and that what they reach imports nothing from tests/, learn/, stats/ or another hw/ folder
and needs no more than the standard library (E0C's own import check, imported); that every flag it hands run_piece is
one host.run_case declares; that each run sits under `timeout 900` with its stdin closed; that the first run keep does
not find IDENTICAL stops the day (the lead's ruling, Q2) and that records.bin is removed only after keep's exit 0 and
only in the full form; that its refusals, the manifest's check with the build commit and its control among them (the
lead's ruling, X2), are each before any run; that it reads the order file's four fields as `hw/e3c/e3c.py` writes
them; and that SHA256SUMS covers every file the run folder keeps.
WHAT IT CANNOT SEE: what the box makes of the script. A change of its behaviour that keeps the lines read here passes.
"""
import os
import re

import test_e0c_compare as T0
import test_lrn_c_box as LB

from hw.e3c import e3c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "hw", "e3c", "box_e3.sh")


def text():
    with open(SCRIPT, encoding="utf-8") as f:
        return f.read()


def code():
    return [line for line in text().split("\n") if line.strip() and not line.lstrip().startswith("#")]


def test_e3c_nothing_the_box_runs_imports_from_tests_learn_stats_or_other_hw_folders():
    files = [os.path.join(ROOT, *f.split("/")) for f in ("hw/e0c/run_piece.py", "hw/e3c/keep.py")]
    assert T0.box_findings(files) == []
    # hw/manifest.py, run as a script from hw/, imports hw/judge_place.py by its bare name (in `write` alone, which the
    # box script does not call); the host tree carries both, and both need the standard library alone
    manifest = [os.path.join(ROOT, "hw", n) for n in ("manifest.py", "judge_place.py")]
    assert T0.box_findings(manifest) == ["judge_place"], "the one name the check cannot follow from the root"
    assert T0.box_findings(manifest[1:]) == []
    tree, _other = T0.reached(files)
    assert "host.library" in tree and "host.run_case" in tree
    assert not any(n.startswith(("learn", "stats", "hw.e1c", "hw.e2c", "tests", "numpy")) for n in tree)
    runs = [line.split("python3", 1)[1].split()[0] for line in code() if "python3" in line]
    assert sorted(set(runs)) == ["-c", "hw/e0c/run_piece.py", "hw/e3c/keep.py", "hw/manifest.py"]
    for line in code():
        if "python3 -c" in line:
            assert T0.imported(line.split('"')[1]) == ["json", "sys"], line


def test_e3c_every_flag_the_box_script_hands_run_piece_is_one_run_case_takes():
    lines = code()
    at = [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line][0]
    handed = set(w for w in " ".join(lines[at:at + 4]).replace('"', " ").split() if w.startswith("--"))
    assert handed == {"--xclbin", "--shim", "--blob", "--epoch", "--table", "--seed", "--frames", "--schedule",
                      "--replay", "--recordings", "--out", "--polls"}
    assert handed <= LB.run_case_flags(), handed - LB.run_case_flags()
    others = set(w for i, line in enumerate(lines) if not at <= i < at + 4
                 for w in line.replace('"', " ").split() if w.startswith("--"))
    assert others == {"--quiet", "--commit", "--xclbin", "--manifest", "--scratch", "--info", "--input", "--output=avail"}


def test_e3c_the_box_script_bounds_each_run_and_stops_the_day_at_the_first_not_identical():
    lines = code()
    runs = [line for line in lines if "python3 hw/e0c/run_piece.py" in line]
    assert len(runs) == 1 and '(cd "$H" && timeout 900 python3 hw/e0c/run_piece.py' in runs[0]
    tail = lines[lines.index(runs[0]) + 3]
    assert tail.strip().endswith('--out "$R/$name" --polls 2000000) > "$R/$name.log" 2>&1 < /dev/null'), tail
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
    loop = lines.index("while read -r name case blob epoch; do")
    assert lines[loop + 5] == '    one "$name" "$case" "$blob" "$epoch" || break' and lines[loop + 6] == 'done < "$ORDER"'


def test_e3c_records_are_removed_only_after_keeps_exit_0_and_only_in_the_full_form():
    lines = code()
    removes = [i for i, line in enumerate(lines) if re.search(r"\brm\b", line)]
    assert len(removes) == 1 and lines[removes[0]].strip() == 'rm -f "$R/$name/records.bin" "$R/$name/trace.json"'
    stop = lines.index('    if [ "$code" -ne 0 ]; then')
    full = lines.index('    if [ "$FORM" = full ]; then')
    assert stop < full < removes[0] and lines[removes[0] + 1].strip() == "fi"
    sums = [line for line in lines if "> SHA256SUMS" in line][0]
    for what in ("*/records.bin", "*/records.sha256", "*/reads.bin", "*/head.bin", "*/hashes.json", "*/report.json",
                 "*/trace.json", "*.log", "*.txt"):
        assert what in sums, what


def test_e3c_the_box_scripts_refusals_are_each_before_any_run_the_manifests_check_and_control_among_them():
    lines = code()
    first_run = lines.index("while read -r name case blob epoch; do")
    refusals = [i for i, line in enumerate(lines) if "refuse " in line and "refuse()" not in line]
    assert len(refusals) == 11 and max(refusals) < first_run
    said = " ".join(lines[i] for i in refusals)
    for what in ("no order file", "exists", "no image at", "the image is", "the tree's definition",
                 "bytes free; the $FORM form needs", "no run $name in", "are not each their SHA-256",
                 "cannot enter", "the manifest's check of", "the manifest's control did not pass"):
        assert what in said, what
    check = [line for line in lines if "python3 hw/manifest.py check" in line]
    assert len(check) == 1 and 'check --commit "$COMMIT" --xclbin "$IMG" --manifest "$MAN")' in check[0]
    control = [line for line in lines if "python3 hw/manifest.py control" in line]
    assert len(control) == 1 and 'control --xclbin "$IMG" --manifest "$MAN" --scratch "$R/manifest-control")' in control[0]
    assert any(line.startswith('[ "$CHECK" -eq 0 ] && grep -q "^OK manifest"') for line in lines)
    assert any(line.startswith('[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED"') for line in lines)
    assert any("sha256sum -c --quiet \"$CASES/recordings.sha256\"" in line for line in lines)
    assert any("formfield box_needs_bytes" in line for line in lines)


def test_e3c_the_box_script_reads_the_order_files_four_fields_and_is_started_detached():
    r = {"name": "MPP-p0-learned", "case": "MPP/p0", "blob": "MPP/learned.blob", "epoch": 1}
    assert e3c.order_line(r).split(" ") == ["MPP-p0-learned", "MPP/p0", "MPP/learned.blob", "1"]
    t = text()
    head = [line for line in t.split("\n") if "nohup setsid " in line]
    assert len(head) == 1 and head[0].lstrip("# ").startswith("nohup setsid ") and \
        head[0].endswith("<host tree>/hw/e3c/box_e3.sh <host tree> <build folder> <cases> <recordings> <short|full> \\")
    assert "#       <image sha256> <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &" in t
    lines = code()
    assert 'H=$1; B=$2; CASES=$3; REC=$4; FORM=$5; WANT=$6; COMMIT=$7; MAN=$8; shift 8' in lines
    assert any('[ "$GOT" = "$WANT" ] || refuse' in line for line in lines)
    assert any("xclbinutil --info --input" in line and "DATA_CLK" in line for line in lines)
