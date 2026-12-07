"""S24C: what the box runs for the s24x3 card day (hw/s24c/box_s24c.sh and hw/s24c/shapes.py), read, never run: no
test may start that shell (CLAUDE.md, trap 13). Round 9, parcel S24C; docs/host/s24c.md, section 6.

It holds: the script runs `hw/s24c/shapes.py`, `hw/e0c/run_piece.py`, `hw/manifest.py` and Python's -c with json and
sys, nothing else of Python, and what they reach imports nothing from tests/, learn/, stats/ or another hw/ folder and
needs no more than the standard library (E0C's own import check, imported); every flag it hands run_piece itself is
one host.run_case declares (the case's own flags, from argv.txt, are held by tests/test_s24c_day.py); the shapes and
each run sit under `timeout 900` with their stdin closed; no run starts without the shapes' PASS line, and the first
run whose records are not the order's SHA-256, or an empty want, stops the day; nothing is removed; its twelve
refusals, the manifest's check with the profile and the build commit and its control among them (the lead's ruling to
S24C, 2026-12-07 07:39, item 7), are each before any run; it reads the order file's three fields as `seal` writes
them; the SHA-256 line names every Python file it starts and the host's three that run_piece reaches by name; and
SHA256SUMS covers every file the run folder keeps.

THE REFUSALS ARE HELD BY THEIR CONDITIONS (the lead's ruling of 09:58, point 5, after VS24C). The script's paths are
the box's own (/data, /opt/xilinx, the card's BDF), so it cannot run against a stand-in without changing those lines,
and it is never run by the parcel. So each refusal's condition is held by its exact text (`REFUSALS`): the lines that
work its operands and the line that tests them, contiguous, in the script's order, each before the shapes; `refuse`
and `field` themselves; and the script refusing on as many lines as `REFUSALS` holds, twelve. What the conditions read is held where it is
made: the definition's line in spec/constants.py here, cases.json's fields and the sealed order's wants by
tests/test_s24c_day.py.

C12 (the doc's section 7): copies of the script's text with the timeout, the stop rule or the manifest's check taken
out, each found by the reading functions here. C13: a copy written into tmp_path with one clause of one refusal taken
out, the comparison of the definition refusal among them, for each of the twelve: the holder names that refusal and no
other. S24B's new check (`--profile`) is on its branch: this file reads the script's call of it and never runs it, and
nothing here imports or calls S24B's code.

WHAT IT CANNOT SEE: what the box makes of the script. A change of its behaviour that keeps the lines read here passes;
so does a fault in a line held here exactly as written, which only a reading of the line finds.
"""
import os
import re

import pytest

from spec import constants as C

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
    want = [i for i, line in enumerate(lines) if line.strip() == 'if [ -n "$want" ] && [ "$got" = "$want" ]; then']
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


# The twelve refusals, in the script's order: each the exact code lines that work its operands and test them.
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
    ("a run named that is not in the order", (
        'for name in "$@"; do',
        '    grep -q "^$name " "$ORDER" || refuse "no run $name in $ORDER"',
        'done')),
    ("a line of the order without a SHA-256 of 64 hex digits", (
        'while read -r name case want; do',
        '    [ -n "$name" ] || continue',
        '    [[ "$want" =~ ^[0-9a-f]{64}$ ]] || refuse "run $name in $ORDER has no SHA-256 of 64 hex digits for its '
        'records"',
        'done < "$ORDER"')),
    ("a file of the cases not its SHA-256", (
        '(cd "$CASES" && sha256sum -c --quiet box.sha256) || refuse "the files in $CASES are not each their SHA-256 '
        'in box.sha256"',)),
    ("/data with fewer bytes free than the day needs", (
        'NEED=$(field "$CASES/cases.json" box_needs_bytes)',
        "FREE=$(df -B1 --output=avail /data | tail -1 | tr -d ' ')",
        '[ "$FREE" -ge "$NEED" ] || refuse "/data has $FREE bytes free; the day needs $NEED"')),
    ("the run folder not entered", ('mkdir -p "$R"; cd "$R" || refuse "cannot enter $R"',)),
    ("the manifest's check not passing", (
        '(cd "$H" && python3 hw/manifest.py check --xclbin "$IMG" --manifest "$MAN" --profile "$PROFILE" --commit '
        '"$COMMIT") > "$R/manifest-check.txt" 2>&1',
        'CHECK=$?; cat "$R/manifest-check.txt"',
        '[ "$CHECK" -eq 0 ] && grep -q "^OK manifest" "$R/manifest-check.txt" || refuse "the manifest\'s check of $IMG '
        'against $MAN for $PROFILE at $COMMIT did not pass (exit $CHECK)"')),
    ("the manifest's control not passing", (
        '(cd "$H" && python3 hw/manifest.py control --xclbin "$IMG" --manifest "$MAN" --scratch '
        '"$R/manifest-control") > "$R/manifest-control.txt" 2>&1',
        'CONTROL=$?; cat "$R/manifest-control.txt"',
        '[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED" "$R/manifest-control.txt" || refuse "the manifest\'s '
        'control did not pass (exit $CONTROL)"')),
)
# What every refusal rests on: the refusal itself, and the reader of cases.json's fields.
HELPERS = (
    ("refuse() itself", ("refuse() {", '    echo "REFUSED: $*"; exit 1', "}")),
    ("field() itself", ("field() {  # file key",
                        '    python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$1" "$2"',
                        "}")),
)


def block_at(lines, block):
    """Where `block` stands in `lines` as a contiguous run, every place it does."""
    n = len(block)
    return [i for i in range(len(lines) - n + 1) if lines[i:i + n] == list(block)]


def refusal_findings(lines):
    """[] when each refusal's lines stand once, contiguous, in REFUSALS' order and before the shapes, `refuse` and
    `field` are as HELPERS has them, and the script refuses on as many lines as REFUSALS holds; else the names of what
    is not."""
    wrong, at = [], -1
    shapes = [i for i, line in enumerate(lines) if "python3 hw/s24c/shapes.py" in line]
    end = shapes[0] if len(shapes) == 1 else -1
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


def hashed(lines):
    """The host tree's files the SHA-256 line names, as paths from the tree's root."""
    at = [i for i, line in enumerate(lines) if line.startswith('sha256sum "$(readlink -f "$IMG")"')]
    assert len(at) == 1, at
    words, i = [], at[0]
    while True:
        words += lines[i].replace("\\", " ").split()
        if not lines[i].rstrip().endswith("\\"):
            break
        i += 1
    return set(w.strip('"')[len("$H/"):] for w in words if w.startswith('"$H/'))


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
    """Each of the twelve by its condition's exact lines (REFUSALS), in order, each before the shapes; and what the
    definition refusal reads of the host tree, spec/constants.py's one SPEC_SHA256 line, gives the definition's hash
    to the script's own `grep -E '^SPEC_SHA256 = ' | cut -d'"' -f2`, worked here on the file's lines."""
    lines = code()
    assert checked(lines) == []
    assert refusal_findings(lines) == []
    first = [i for i, line in enumerate(lines) if "python3 hw/s24c/shapes.py" in line][0]
    refusals = [i for i, line in enumerate(lines) if "refuse " in line and "refuse()" not in line]
    assert len(refusals) == len(REFUSALS) == 12 and max(refusals) < first
    with open(os.path.join(ROOT, "spec", "constants.py"), encoding="utf-8") as f:
        spec = [line for line in f.read().split("\n") if re.match(r"^SPEC_SHA256 = ", line)]
    assert len(spec) == 1 and spec[0].split('"')[1] == C.SPEC_SHA256
    assert re.fullmatch(r"[0-9a-f]{64}", C.SPEC_SHA256)


def test_s24c_the_box_scripts_sha256_line_names_every_python_file_it_starts():
    """The image, the manifest, the shim, the caps file, the script, the order, cases.json and box.sha256; and of the
    host tree every Python file a `python3` of the script starts, with host/run_case.py, host/library.py and
    host/backend_xrt.py, which run_piece's run reaches by name (VS24C's point, the lead's ruling of 09:58, point 2)."""
    lines = code()
    started = set(line.split("python3", 1)[1].split()[0] for line in lines if "python3" in line) - {"-c"}
    assert started == {"hw/e0c/run_piece.py", "hw/manifest.py", "hw/s24c/shapes.py"}
    assert hashed(lines) == started | {"host/run_case.py", "host/library.py", "host/backend_xrt.py",
                                       "hw/s24c/box_s24c.sh"}
    at = [i for i, line in enumerate(lines) if line.startswith('sha256sum "$(readlink -f "$IMG")"')][0]
    named = " ".join(lines[at:at + 3])
    for what in ('"$MAN"', '"$LIB"', '"$CAPS"', '"$ORDER"', '"$CASES/cases.json"', '"$CASES/box.sha256"'):
        assert what in named, what
    tree, _other = T0.reached([os.path.join(ROOT, "hw", "e0c", "run_piece.py")])
    assert "host.backend_xrt" in tree and "host.run_case" in tree and "host.library" in tree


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


# C13: one clause of each refusal taken out, or weakened to pass what it is there to refuse.
CLAUSES = {
    "no order file": ('test -f "$ORDER" || refuse', 'true || refuse'),
    "the run folder there already": ('test ! -e "$R" || refuse', 'true || refuse'),
    "the image missing": ('test -f "$IMG" || refuse', 'true || refuse'),
    "the image not the SHA-256 given": ('[ "$GOT" = "$WANT" ] || refuse', '[ -n "$GOT" ] || refuse'),
    "the tree's definition not the cases'": (' && [ "$TREE" = "$CSPEC" ]', ''),
    "a run named that is not in the order": ('grep -q "^$name " "$ORDER"', 'grep -q "$name" "$ORDER"'),
    "a line of the order without a SHA-256 of 64 hex digits": ('=~ ^[0-9a-f]{64}$ ]]', '=~ ^[0-9a-f]*$ ]]'),
    "a file of the cases not its SHA-256": ('sha256sum -c --quiet box.sha256)', 'sha256sum -c --quiet --ignore-missing '
                                                                              'box.sha256)'),
    "/data with fewer bytes free than the day needs": ('[ "$FREE" -ge "$NEED" ] || refuse', '[ -n "$FREE" ] || refuse'),
    "the run folder not entered": ('cd "$R" || refuse', 'cd "$R"; true || refuse'),
    "the manifest's check not passing": ('[ "$CHECK" -eq 0 ] && grep -q "^OK manifest"', 'grep -q "^OK manifest"'),
    "the manifest's control not passing": ('[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED"',
                                           'grep -q "^CONTROL-DETECTED"'),
}


@pytest.mark.parametrize("name", [n for n, _block in REFUSALS])
def test_s24c_control_c13_a_copy_with_one_refusals_clause_taken_out_is_named_and_no_other(tmp_path, name):
    """The script copied into tmp_path with one clause of one refusal taken out or weakened (`CLAUSES`); the copy
    read back from there. The holder of the refusals names that refusal and no other; the tree's script it names
    none. A clause not found exactly once is PLANT-DOES-NOT-APPLY."""
    t = text()
    old, new = CLAUSES[name]
    if t.count(old) != 1:
        pytest.fail("PLANT-DOES-NOT-APPLY: %r is in hw/s24c/box_s24c.sh %d time(s)" % (old, t.count(old)))
    copy = tmp_path / "box_s24c.sh"
    with open(str(copy), "w", encoding="utf-8", newline="\n") as f:
        f.write(t.replace(old, new))
    with open(str(copy), encoding="utf-8") as f:
        planted = f.read()
    assert refusal_findings(code(t)) == []
    assert refusal_findings(code(planted)) == [name]
