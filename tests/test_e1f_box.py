"""E1F: what the box runs for stage E1 with the fabric's learner on the card (hw/e1f/box_e1f.sh), read, never run: no
test may start that shell (CLAUDE.md, trap 13).

It holds that the script is E2C's hw/e2c/box_e2.sh, line for line, but for what E1F changes: its name and words, this
round's folder, two arguments more, the manifest's existence, and the image checked against its manifest by
hw/manifest.py's `check` with the build's commit and by its `control`, each refusing the day before any run (the lead's
ruling X2, 2026-12-02 08:13), and a relative path for the image or the manifest refused first (VE1F's finding 4: the
check and the control run from the host tree). So E2C's own checks of its script hold of this one too, and are made
again here: that the
script runs `hw/e0c/run_piece.py`, `hw/manifest.py` and Python's -c with json and sys, nothing else of Python; that what
run_piece reaches imports nothing from tests/, learn/, stats/ or hw/e1f/ and needs no more than the standard library;
that every flag it hands run_piece is one host.run_case declares and every flag it hands hw/manifest.py one that file
declares or PROV's `--commit`; that each run sits under `timeout 900` with its stdin closed; that nothing stops the
script after a run that ends refused (no `set -e`, and every exit is a refusal before the first run); that its refusals
are the ones docs/model/e1f.md names, each before any run; that it reads the order file's six fields as hw/e1f/e1f.py
writes them, and a form's free-space need from cases.json; that only a host-loaded run's trace is removed; that each
run's records are sized against its frames; and that SHA256SUMS covers every file the run folder keeps.

WHAT IT CANNOT SEE: what the box makes of the script. `--commit` is PROV's change to hw/manifest.py, not yet in this
tree: until it is, the check refuses on the box by argparse's exit 2, which refuses the day, as the text holds.
"""
import ast
import os
import re
import sys

import test_e0c_compare as T0
import test_lrn_c_box as LB

from hw.e1f import e1f

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "hw", "e1f", "box_e1f.sh")
E2C_SCRIPT = os.path.join(ROOT, "hw", "e2c", "box_e2.sh")


def text(path=SCRIPT):
    with open(path, encoding="utf-8") as f:
        return f.read()


def code(path=SCRIPT):
    return [line for line in text(path).split("\n") if line.strip() and not line.lstrip().startswith("#")]


ABSOLUTE_LINES = (   # VE1F's finding 4: the manifest's check and control run from the host tree, so no relative path
    'case "$IMG" in /*) ;; *) refuse "the image\'s path $IMG is not absolute: the build folder is given relative";; esac',
    'case "$MAN" in /*) ;; *) refuse "the manifest\'s path $MAN is not absolute";; esac',
)

MANIFEST_LINES = (
    'test -f "$MAN" || refuse "no manifest at $MAN"',
    'echo "the image against its manifest (the lead\'s ruling X2): hw/manifest.py\'s check, with the build\'s commit, '
    'then its control"',
    '(cd "$H" && python3 hw/manifest.py check --xclbin "$IMG" --manifest "$MAN" --commit "$COMMIT") < /dev/null || '
    'refuse "the manifest\'s check refused the image"',
    '(cd "$H" && python3 hw/manifest.py control --xclbin "$IMG" --manifest "$MAN" --scratch "$R/manifest-control") '
    '< /dev/null || refuse "the manifest\'s control did not detect its planted manifests"',
)


def test_e1f_the_box_script_is_e2cs_but_for_what_e1f_changes():
    mine, theirs = code(), code(E2C_SCRIPT)
    changed = {
        'H=$1; B=$2; CASES=$3; FORM=$4; WANT=$5; shift 5': 'H=$1; B=$2; CASES=$3; FORM=$4; WANT=$5; COMMIT=$6; MAN=$7; shift 7',
        'K=/data/undertone-r7/e2c': 'K=/data/undertone-r8/e1f',
    }
    want = []
    for line in theirs:
        if line.startswith('echo "== $(date \'+%H:%M:%S\') E2 on the card'):
            want.append('echo "== $(date \'+%H:%M:%S\') E1 with the fabric\'s learner on the card, the $FORM form, at $R; '
                        'host tree $H; image $IMG; commit $COMMIT; manifest $MAN; cases $CASES; runs: ${*:-all}"')
        elif line == 'test -f "$ORDER" || refuse "no order file $ORDER"':
            want += list(ABSOLUTE_LINES) + [line]
        elif line == '[ "$GOT" = "$WANT" ] || refuse "the image is $GOT, not $WANT"':
            want += [line, MANIFEST_LINES[0]]
        elif line.startswith('sha256sum "$(readlink -f "$IMG")" "$LIB"'):
            want.append('sha256sum "$(readlink -f "$IMG")" "$MAN" "$LIB" "$H/hw/e0c/run_piece.py" "$H/host/run_case.py" '
                        '"$H/host/library.py" \\')
        elif line.strip() == '"$H/hw/e2c/box_e2.sh" "$ORDER" "$CASES/cases.json"':
            want += ['    "$H/hw/manifest.py" "$H/hw/e1f/box_e1f.sh" "$ORDER" "$CASES/cases.json"'] + list(MANIFEST_LINES[1:])
        elif "> SHA256SUMS" in line:
            want.append(line.replace("*.txt > SHA256SUMS", "*.txt manifest-control/* > SHA256SUMS"))
        else:
            want.append(changed.get(line, line))
    assert mine == want, [(a, b) for a, b in zip(mine, want) if a != b][:3] or (len(mine), len(want))


def test_e1f_nothing_the_box_runs_imports_from_tests_learn_stats_or_hw_e1f_or_needs_more_than_the_standard_library():
    files = [os.path.join(ROOT, "hw", "e0c", "run_piece.py")]
    assert T0.box_findings(files) == []
    tree, _other = T0.reached(files)
    assert not any(n.startswith(("learn", "stats", "hw.e1f", "hw.e2c", "hw.lrnc", "hw.e1c", "tests")) for n in tree)
    runs = [line.split("python3", 1)[1].split()[0] for line in code() if "python3" in line]
    assert sorted(set(runs)) == ["-c", "hw/e0c/run_piece.py", "hw/manifest.py"]
    for line in code():
        if "python3 -c" in line:
            assert T0.imported(line.split('"')[1]) == ["json", "sys"], line
    # hw/manifest.py: the standard library, and hw/judge_place.py inside `write` alone, which the box does not call
    with open(os.path.join(ROOT, "hw", "manifest.py"), encoding="utf-8") as f:
        source = f.read()
    names = T0.imported(source)
    assert sorted(n for n in names if n not in sys.stdlib_module_names) == ["judge_place"]
    holder = [node.name for node in ast.walk(ast.parse(source)) if isinstance(node, ast.FunctionDef)
              and any(isinstance(x, ast.Import) and any(a.name == "judge_place" for a in x.names) for x in ast.walk(node))]
    assert holder and all(name != "check" and name != "control" for name in holder), holder
    subcommands = [line.split("hw/manifest.py", 1)[1].split()[0] for line in code() if "python3 hw/manifest.py" in line]
    assert subcommands == ["check", "control"]


def manifest_flags():
    """The flags hw/manifest.py declares, read from its source."""
    with open(os.path.join(ROOT, "hw", "manifest.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read())
    return set(node.args[0].value for node in ast.walk(tree) if isinstance(node, ast.Call)
               and getattr(node.func, "attr", None) == "add_argument" and node.args
               and isinstance(node.args[0], ast.Constant))


def test_e1f_every_flag_the_box_script_hands_run_piece_and_the_manifest_is_one_they_take():
    lines = code()
    at = [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line][0]
    handed_lines = lines[at:at + 3] + [line for line in lines if line.strip().startswith('learn="--learn')]
    handed = set(w for w in " ".join(handed_lines).replace('"', " ").split() if w.startswith("--"))
    manifest_lines = [line for line in lines if "python3 hw/manifest.py" in line]
    to_manifest = set(w for w in " ".join(manifest_lines).replace('"', " ").split() if w.startswith("--"))
    others = set(w for line in lines if line not in handed_lines and line not in manifest_lines
                 for w in line.replace('"', " ").split() if w.startswith("--"))
    assert others == {"--info", "--input", "--output=avail"}, "flags of xclbinutil and df alone elsewhere"
    assert handed == {"--xclbin", "--shim", "--blob", "--epoch", "--table", "--seed", "--frames", "--schedule", "--out",
                      "--polls", "--learn", "--count-bits", "--update-frames"}
    assert handed <= LB.run_case_flags(), handed - LB.run_case_flags()
    assert to_manifest == {"--xclbin", "--manifest", "--commit", "--scratch"}
    assert to_manifest - {"--commit"} <= manifest_flags(), "the flags hw/manifest.py declares today"
    print("E1F the box script: --commit %s in hw/manifest.py's flags in this tree (PROV's change, the lead's X1)"
          % ("is" if "--commit" in manifest_flags() else "is NOT yet"))


def test_e1f_the_box_script_bounds_each_run_and_goes_on_after_a_refused_one():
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


def test_e1f_the_box_scripts_refusals_are_each_before_any_run_the_manifests_among_them():
    lines = code()
    health = lines.index("health before")
    first_one = lines.index('    one "$name" "$case" "$blob" "$epoch" "$kind" "$script"')
    refusals = [i for i, line in enumerate(lines) if "refuse " in line and "refuse()" not in line]
    assert len(refusals) == 13 and max(refusals) < health < first_one
    said = " ".join(lines[i] for i in refusals)
    for what in ("the image's path $IMG is not absolute", "the manifest's path $MAN is not absolute", "no order file",
                 "exists", "no image at", "the image is", "no manifest at", "the tree's definition",
                 "bytes free; the $FORM form needs", "no run $name in", "cannot enter",
                 "the manifest's check refused the image", "the manifest's control did not detect"):
        assert what in said, what
    # the two paths the manifest's check and control are handed from the host tree are refused relative, first
    absolute = [lines.index(line) for line in ABSOLUTE_LINES]
    assert absolute == sorted(absolute) and refusals[:2] == absolute, "the paths' refusals are the first two"
    assert lines.index('IMG=$B/out/undertone_hw.xclbin') < absolute[0] and lines.index('H=$1; B=$2; CASES=$3; FORM=$4; '
                                                                                         'WANT=$5; COMMIT=$6; MAN=$7; '
                                                                                         'shift 7') < absolute[1]
    for line in MANIFEST_LINES:
        assert line in lines, line
    check = lines.index(MANIFEST_LINES[2])
    assert lines.index(MANIFEST_LINES[3]) == check + 1, "the control right after the check"
    assert lines.index(". /opt/xilinx/xrt/setup.sh >/dev/null 2>&1") < check, "xclbinutil is on the PATH for both"
    assert any("formfield box_needs_bytes" in line for line in lines)
    assert any("df -B1 --output=avail /data" in line for line in lines)


def test_e1f_the_box_script_reads_the_order_files_six_fields_as_cases_writes_them():
    r = {"name": "f-learner-p0", "case": "full/learner", "blob": "blank.blob", "epoch": 0, "learn": True,
         "script": "script-full.json"}
    assert e1f.X.order_line(r).split(" ") == ["f-learner-p0", "full/learner", "blank.blob", "0", "learn",
                                              "script-full.json"]
    r = dict(r, name="f-matched-p2", case="full/held-p2", blob="matched.blob", learn=False, script="-")
    assert e1f.X.order_line(r).split(" ") == ["f-matched-p2", "full/held-p2", "matched.blob", "0", "load", "-"]
    lines = code()
    assert any('if [ "$kind" = learn ]; then' in line for line in lines)
    learn = [line for line in lines if line.strip().startswith('learn="--learn')][0]
    assert '--learn $CASES/$script --count-bits $(field "$d/piece.json" count_bits)' in learn
    assert '--update-frames $(field "$d/piece.json" update_frames)' in learn


def test_e1f_the_box_script_sizes_each_runs_records_removes_only_a_host_loaded_runs_trace_and_sums_the_rest():
    lines = code()
    assert any('if [ "$size" -eq $((frames * RB)) ]; then' in line for line in lines)
    assert any('RB=$(field "$CASES/cases.json" record_bytes)' in line for line in lines)
    removes = [line for line in lines if re.search(r"\brm\b", line)]
    assert len(removes) == 1 and 'rm -f "$R/$name/trace.json"' in removes[0]
    guard = lines[lines.index(removes[0]) - 1]
    assert guard.strip() == 'if [ "$kind" = load ] && [ -f "$R/$name/trace.json" ]; then'
    sums = [line for line in lines if "> SHA256SUMS" in line][0]
    for what in ("*/records.bin", "*/report.json", "*/trace.json", "*.log", "*.txt", "manifest-control/*"):
        assert what in sums, what


def test_e1f_the_box_script_is_started_detached_in_this_rounds_folder_and_checks_the_image_by_its_sha256():
    t = text()
    head = [line for line in t.split("\n") if "nohup setsid " in line]
    assert len(head) == 1 and head[0].lstrip("# ").startswith("nohup setsid ") and \
        head[0].endswith("<host tree>/hw/e1f/box_e1f.sh <host tree> <build folder> <cases> <short|full> <image sha256> \\")
    assert "#       <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &" in t
    lines = code()
    assert "K=/data/undertone-r8/e1f" in lines and not any("undertone-r7" in line for line in lines)
    assert any('GOT=$(sha256sum "$(readlink -f "$IMG")" | cut -d\' \' -f1)' in line for line in lines)
    assert any('[ "$GOT" = "$WANT" ] || refuse' in line for line in lines)
    assert any("xclbinutil --info --input" in line and "DATA_CLK" in line for line in lines)
