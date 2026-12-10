"""What the gate's run folder keeps of how it was run, and which interpreter the runner takes.

Round 10's P0-10 and P0-11 (2026-12-10). Two things were missing:
- **The flags a run ran under were not kept** (the plan's L17; VALIDATION.md, VV10's section). Only the console
  said which size a run was, and a resumed run could add stages under other flags with nothing on record.
  The run folder now keeps `invocations`, one entry for each invocation that ran in it: its time, its flags as
  given, and the interpreter it ran under.
- **An interpreter that does not run was taken** (the plan's L18). Since 2026-12-09 this desktop's `python3`
  is the Store's alias, which prints "Python was not found" and exits 49; the runner took `python3` before
  `python` when PYTHON was unset, and every stage refused. A candidate is now taken only if it runs a one-line
  program, one passed over is named, and a PYTHON that does not run is refused by name before a run folder is
  made.

Each test runs A COPY of the runner whose stages print what they print when they pass (test_runner_verdict's
stand-in), so what is held is the runner's own text around them. The interpreters are stand-ins too: a folder put
first on the PATH holds a `python3` that behaves as the Store's alias does and a `python` that hands its arguments
to the interpreter running these tests, so the result is the same on Windows and on Linux.

What this cannot see: an interpreter that runs a one-line program and then fails a real stage (the stage fails,
as before); an alias that runs but is another Python than the one meant (its version is printed and kept, and
that is all); flags given through the environment, which are not flags (STATEROOT, PYTHON itself, whose choice
the python line records).

This file is the lead's.
"""
import os
import subprocess
import sys

from test_p0_rtl_gate import the_gates_own_bash
from test_runner_verdict import stand_in_runner

NOT_FOUND = 49   # what the Store's alias exits with, read on this desktop on 2026-12-10 (the plan, L18)


def stand_in_interpreters(tmp_path, python3_runs):
    """A folder with `python3` (the Store's alias unless python3_runs) and `python` (the tests' own interpreter)."""
    folder = tmp_path / "interpreters"
    folder.mkdir()
    real = sys.executable.replace("\\", "/")
    if python3_runs:
        three = '#!/bin/sh\nexec "%s" "$@"\n' % real
    else:
        three = '#!/bin/sh\necho "Python was not found; run without arguments to install from the Microsoft Store" >&2\nexit %d\n' % NOT_FOUND
    for name, text in (("python3", three), ("python", '#!/bin/sh\nexec "%s" "$@"\n' % real)):
        path = folder / name
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        os.chmod(path, 0o755)   # Linux starts no script without it; Git Bash does (CLAUDE.md, trap 32)
    return folder


def run(tree, state, folder, *args, python=None):
    """(exit code, stdout, stderr) of one run of the copy, with the stand-in interpreters first on the PATH."""
    env = dict(os.environ, STATEROOT=state.as_posix(), PATH=str(folder) + os.pathsep + os.environ.get("PATH", ""))
    env.pop("PYTHON", None)
    if python is not None:
        env["PYTHON"] = python
    r = subprocess.run([the_gates_own_bash(), "verify/run.sh"] + list(args), cwd=tree, capture_output=True,
                       text=True, env=env, timeout=300)
    return r.returncode, r.stdout, r.stderr


def the_one_run_folder(state):
    runs = sorted(os.listdir(state)) if os.path.isdir(state) else []
    assert len(runs) == 1, runs
    return os.path.join(state, runs[0])


def python_line(stdout):
    lines = [line.strip() for line in stdout.split("\n") if line.strip().startswith("python: ")]
    assert len(lines) == 1, stdout
    return lines[0]


def test_runner_a_python3_that_does_not_run_is_passed_over_and_named(tmp_path):
    tree, _n, _n_rtl = stand_in_runner(tmp_path)
    folder = stand_in_interpreters(tmp_path, python3_runs=False)
    code, out, err = run(tree, tmp_path / "state", folder, "--only", "links")
    assert code == 0, out + err
    line = python_line(out)
    assert line.startswith("python: python (Python %d.%d." % sys.version_info[:2]), line
    assert line.endswith("; passed over, since it does not run: python3"), line
    assert "links             ok" in out, out


def test_runner_a_python3_that_runs_is_taken_first_and_nothing_is_passed_over(tmp_path):
    tree, _n, _n_rtl = stand_in_runner(tmp_path)
    folder = stand_in_interpreters(tmp_path, python3_runs=True)
    code, out, err = run(tree, tmp_path / "state", folder, "--only", "links")
    assert code == 0, out + err
    assert python_line(out) == "python: python3 (Python %d.%d.%d)" % sys.version_info[:3], out


def test_runner_a_python_named_that_does_not_run_is_refused_by_name_and_makes_no_run_folder(tmp_path):
    tree, _n, _n_rtl = stand_in_runner(tmp_path)
    folder = stand_in_interpreters(tmp_path, python3_runs=False)
    state = tmp_path / "state"
    code, out, err = run(tree, state, folder, "--only", "links", python="python3")
    assert code == 2, out + err
    assert "REFUSED: PYTHON-DOES-NOT-RUN: PYTHON=python3" in err, err
    assert "== VERDICT" not in out, out
    assert not state.exists() or os.listdir(state) == [], os.listdir(state)


def test_runner_a_python_named_that_runs_is_taken_even_when_python3_would_be(tmp_path):
    tree, _n, _n_rtl = stand_in_runner(tmp_path)
    folder = stand_in_interpreters(tmp_path, python3_runs=True)
    code, out, err = run(tree, tmp_path / "state", folder, "--only", "links", python="python")
    assert code == 0, out + err
    assert python_line(out) == "python: python (Python %d.%d.%d)" % sys.version_info[:3], out


def test_runner_the_run_folder_keeps_each_invocations_flags_and_interpreter_a_resume_adding_its_own(tmp_path):
    tree, _n, _n_rtl = stand_in_runner(tmp_path)
    folder = stand_in_interpreters(tmp_path, python3_runs=False)
    # --resume needs a committed, clean tree: the copy is made one, with no configuration changed.
    git = ["git", "-c", "user.name=stand-in", "-c", "user.email=stand-in@invalid", "-c", "commit.gpgsign=false"]
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "stand-in"]):
        subprocess.run(git + args, cwd=tree, check=True, capture_output=True)
    state = tmp_path / "state"
    code, out, err = run(tree, state, folder, "--only", "links")
    assert code == 0, out + err
    code, out, err = run(tree, state, folder, "--resume", "--only", "links,paths", "--require-all")
    assert code == 0, out + err
    with open(os.path.join(the_one_run_folder(state), "invocations"), encoding="utf-8") as f:
        lines = f.read().split("\n")
    assert lines[-1] == "" and len(lines) == 5, lines
    first, first_py, second, second_py = lines[:4]
    assert first.endswith(" verify/run.sh --only links"), first
    assert second.endswith(" verify/run.sh --resume --only links,paths --require-all"), second
    for line in (first, second):
        assert line[:4].isdigit() and line[19:20] == " ", line   # its time, from `date`
    pass_over = "; passed over, since it does not run: python3"
    want = "  python: python (Python %d.%d.%d)%s" % (sys.version_info[:3] + (pass_over,))
    assert (first_py, second_py) == (want, want), lines


def test_runner_a_run_with_no_flags_says_so_in_its_record(tmp_path):
    tree, _n, _n_rtl = stand_in_runner(tmp_path)
    folder = stand_in_interpreters(tmp_path, python3_runs=True)
    state = tmp_path / "state"
    code, out, err = run(tree, state, folder)
    assert code == 0, out + err
    with open(os.path.join(the_one_run_folder(state), "invocations"), encoding="utf-8") as f:
        first = f.read().split("\n")[0]
    assert first.endswith(" verify/run.sh"), first
