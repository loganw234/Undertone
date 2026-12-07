"""S24C: what the box runs for the s24x3 card day (hw/s24c/box_s24c.sh and hw/s24c/shapes.py), read, never run: no
test may start that shell (CLAUDE.md, trap 13). Round 9, parcel S24C; docs/host/s24c.md, section 6.

It holds: the script runs `hw/s24c/shapes.py`, `hw/e0c/run_piece.py`, `hw/manifest.py` and Python's -c with json and
sys, nothing else of Python, and what they reach imports nothing from tests/, learn/, stats/ or another hw/ folder and
needs no more than the standard library (E0C's own import check, imported); every flag it hands run_piece itself is
one host.run_case declares (the case's own flags, from argv.txt, are held by tests/test_s24c_day.py); the shapes and
each run sit under `timeout 900` with their stdin closed; no run starts without the shapes' PASS line, and the first
run whose records are not the order's SHA-256 stops the day; nothing is removed; its refusals, the manifest's check
with the profile and the build commit and its control among them (the lead's ruling to S24C, 2026-12-07 07:39, item 7),
are each before any run; it reads the order file's three fields as `seal` writes them; and SHA256SUMS covers every
file the run folder keeps.

C12 (the doc's section 7): copies of the script's text with the timeout, the stop rule or the manifest's check taken
out, each found by the reading functions here. S24B's new check (`--profile`) is on its branch: this file reads the
script's call of it and never runs it, and nothing here imports or calls S24B's code.

WHAT IT CANNOT SEE: what the box makes of the script. A change of its behaviour that keeps the lines read here passes.
"""
import os
import re

import test_e0c_compare as T0
import test_lrn_c_box as LB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "hw", "s24c", "box_s24c.sh")


def text():
    with open(SCRIPT, encoding="utf-8") as f:
        return f.read()


def code(t=None):
    return [line for line in (t or text()).split("\n") if line.strip() and not line.lstrip().startswith("#")]


def run_lines(lines):
    return [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line]


def bounded(lines):
    """[] when the shapes and each run sit under timeout 900 with their stdin closed; else what is wrong."""
    wrong = []
    shapes = [line for line in lines if "python3 hw/s24c/shapes.py" in line]
    if len(shapes) != 1 or "timeout 900 python3 hw/s24c/shapes.py" not in shapes[0] or \
            not shapes[0].rstrip().endswith('> "$R/shapes.log" 2>&1 < /dev/null'):
        wrong.append("shapes not bounded")
    runs = run_lines(lines)
    if len(runs) != 1 or "timeout 900 python3 hw/e0c/run_piece.py" not in lines[runs[0]]:
        wrong.append("run_piece not bounded")
    elif not lines[runs[0] + 1].strip().endswith('--out "$R/$name" --polls 2000000) > "$R/$name.log" 2>&1 < /dev/null'):
        wrong.append("run_piece's stdin not closed")
    return wrong


def stops(lines):
    """[] when no run starts without the shapes' PASS line and the first run not its want stops the day."""
    wrong = []
    if 'tail -1 "$R/shapes.log" | grep -q "^PASS s24c.shapes" || STOPPED="shapes: no PASS line"' not in \
            [line.strip() for line in lines]:
        wrong.append("the shapes' PASS line not required")
    try:
        gate = lines.index('if [ -z "$STOPPED" ]; then')
        loop = lines.index("    while read -r name case want; do")
    except ValueError:
        return wrong + ["the runs not behind the shapes"]
    if not gate < loop or lines[loop + 5] != '        one "$name" "$case" "$want" || break' or \
            lines[loop + 6] != '    done < "$ORDER"':
        wrong.append("the loop does not stop at the first run not its want")
    want = [i for i, line in enumerate(lines) if line.strip() == 'if [ "$got" = "$want" ]; then']
    if len(want) != 1 or lines[want[0] + 2].strip() != "return 0" or \
            lines[want[0] + 5:want[0] + 7] != ['    STOPPED="$name: its records not the order\'s SHA-256"',
                                               "    return 1"]:
        wrong.append("a run not its want does not return 1")
    return wrong


def checked(lines):
    """[] when the manifest's check (with the profile and the build commit) and its control each pass before any run."""
    wrong = []
    first = [i for i, line in enumerate(lines) if "python3 hw/s24c/shapes.py" in line]
    check = [i for i, line in enumerate(lines) if "python3 hw/manifest.py check" in line]
    if len(check) != 1 or 'check --xclbin "$IMG" --manifest "$MAN" --profile "$PROFILE" --commit "$COMMIT")' \
            not in lines[check[0]]:
        wrong.append("the manifest's check not called with the profile and the commit")
    if not any(line.startswith('[ "$CHECK" -eq 0 ] && grep -q "^OK manifest"') and "|| refuse" in line for line in lines):
        wrong.append("the check's OK line not required")
    control = [i for i, line in enumerate(lines) if "python3 hw/manifest.py control" in line]
    if len(control) != 1 or 'control --xclbin "$IMG" --manifest "$MAN" --scratch "$R/manifest-control")' \
            not in lines[control[0]]:
        wrong.append("the manifest's control not called")
    if not any(line.startswith('[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED"') and "|| refuse" in line
               for line in lines):
        wrong.append("the control's line not required")
    if check and control and first and not max(check[0], control[0]) < first[0]:
        wrong.append("the manifest's check after a run")
    return wrong


def test_s24c_nothing_the_box_runs_imports_from_tests_learn_stats_or_other_hw_folders():
    files = [os.path.join(ROOT, *f.split("/")) for f in ("hw/e0c/run_piece.py", "hw/s24c/shapes.py")]
    assert T0.box_findings(files) == []
    tree, _other = T0.reached(files)
    assert "host.library" in tree and "host.run_case" in tree and "host.backend_xrt" in tree
    assert not any(n.startswith(("learn", "stats", "hw.e1c", "hw.e3c", "hw.lrnc", "hw.s24c", "tests", "numpy"))
                   for n in tree)
    runs = [line.split("python3", 1)[1].split()[0] for line in code() if "python3" in line]
    assert sorted(set(runs)) == ["-c", "hw/e0c/run_piece.py", "hw/manifest.py", "hw/s24c/shapes.py"]
    for line in code():
        if "python3 -c" in line:
            assert T0.imported(line.split('"')[1]) == ["json", "sys"], line


def test_s24c_every_flag_the_box_script_hands_run_piece_is_one_run_case_takes():
    lines = code()
    at = run_lines(lines)[0]
    handed = set(w for w in " ".join(lines[at:at + 2]).replace('"', " ").split() if w.startswith("--"))
    assert handed == {"--xclbin", "--shim", "--out", "--polls"}
    assert handed <= LB.run_case_flags(), handed - LB.run_case_flags()
    assert '"${args[@]}"' in lines[at]
    assert "args+=(\"${line//@C@/$CASES}\")" in " ".join(lines)


def test_s24c_the_box_script_bounds_the_shapes_and_each_run_and_stops_at_the_first_not_its_want():
    lines = code()
    assert bounded(lines) == [] and stops(lines) == []
    assert "set -u" in lines and not any(line.strip().startswith("set -e") or "errexit" in line for line in lines)
    exits = [line.strip() for line in lines if re.search(r"\bexit\b", line.replace("exit $?", "")
                                                          .replace("exit $CHECK", "").replace("exit $CONTROL", ""))]
    assert exits == ['echo "REFUSED: $*"; exit 1'], exits
    assert not any(re.search(r"\brm\b", line) for line in lines)
    sums = [line for line in lines if "> SHA256SUMS" in line][0]
    for what in ("*/records.bin", "*/records.sha256", "*/report.json", "*/trace.json", "*.log", "*.txt"):
        assert what in sums, what


def test_s24c_the_box_scripts_refusals_are_each_before_any_run_the_manifests_check_and_control_among_them():
    lines = code()
    assert checked(lines) == []
    first = [i for i, line in enumerate(lines) if "python3 hw/s24c/shapes.py" in line][0]
    refusals = [i for i, line in enumerate(lines) if "refuse " in line and "refuse()" not in line]
    assert len(refusals) == 11 and max(refusals) < first
    said = " ".join(lines[i] for i in refusals)
    for what in ("no order file", "exists", "no image at", "the image is", "the tree's definition", "no run $name in",
                 "are not each their SHA-256 in box.sha256", "bytes free; the day needs", "cannot enter",
                 "the manifest's check of", "the manifest's control did not pass"):
        assert what in said, what
    assert any('(cd "$CASES" && sha256sum -c --quiet box.sha256)' in line for line in lines)
    assert any('NEED=$(field "$CASES/cases.json" box_needs_bytes)' in line for line in lines)


def test_s24c_the_box_script_reads_the_order_files_three_fields_and_is_started_detached():
    t = text()
    head = [line for line in t.split("\n") if "nohup setsid " in line]
    assert len(head) == 1 and head[0].lstrip("# ").startswith("nohup setsid ") and \
        head[0].endswith("<host tree>/hw/s24c/box_s24c.sh <host tree> <build folder> <cases> <image sha256> \\")
    assert "#       <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &" in t
    lines = code()
    assert "H=$1; B=$2; CASES=$3; WANT=$4; COMMIT=$5; MAN=$6; shift 6" in lines
    assert "PROFILE=s24x3" in lines and "K=/data/undertone-r9/s24c" in lines
    assert any('[ "$GOT" = "$WANT" ] || refuse' in line for line in lines)
    assert any("xclbinutil --info --input" in line and "DATA_CLK" in line for line in lines)


def test_s24c_control_c12_a_copy_without_the_timeout_the_stop_rule_or_the_manifests_check_is_found():
    t = text()
    plants = {
        "the shapes' timeout": ("timeout 900 python3 hw/s24c/shapes.py", "python3 hw/s24c/shapes.py", bounded),
        "a run's timeout": ("timeout 900 python3 hw/e0c/run_piece.py", "python3 hw/e0c/run_piece.py", bounded),
        "a run's stdin left open": ('> "$R/$name.log" 2>&1 < /dev/null', '> "$R/$name.log" 2>&1', bounded),
        "the stop at the first run not its want": ('one "$name" "$case" "$want" || break', 'one "$name" "$case" "$want"',
                                                   stops),
        "the shapes' PASS line": ('|| STOPPED="shapes: no PASS line"', "|| true", stops),
        "the manifest's profile": ('--profile "$PROFILE" ', "", checked),
        "the manifest's OK line": ('grep -q "^OK manifest" "$R/manifest-check.txt" || refuse',
                                   'grep -q "^OK manifest" "$R/manifest-check.txt" || true', checked),
        "the manifest's control": ('grep -q "^CONTROL-DETECTED"', 'grep -q "^CONTROL"', checked),
    }
    for what, (old, new, reader) in plants.items():
        assert t.count(old) == 1, what
        assert reader(code(t)) == [], what
        assert reader(code(t.replace(old, new))) != [], what
