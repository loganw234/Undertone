"""hw/build.sh's options, run under stubs: what it hands to each tool, with and without each option.

The script runs under the gate's own shell, the first of that name on the PATH (`shutil.which`, the one form the
tree's guard spares; skipped, by name, if that is System32's WSL launcher), as the first element of an argument list,
with no `shell` keyword. Each run is in a tree of its own in a temporary folder, a copy of the five files of hw/ the
script reads, with a BUILD_COMMIT, a fake platform folder, and a bin/ of stubs at the head of PATH: `vivado` (writes
the .xo the package step looks for), `v++` (writes the image unless told not to, or stopped after placement),
`emconfigutil` and `python3`. Each stub appends its name and its arguments, one a line, to one record. Nothing of
Vitis runs, and the stub `python3` runs neither the manifest nor the watcher (as the watcher, it runs what follows
`--`, the stub v++).

EVERY RUN THIS FILE NEEDS IS DECLARED ONCE, in SCENARIOS, and all of them are run once, side by side, by the module's
fixture `ran`; each test then reads the runs it names. Each option set is run once, however many tests read it.
The paths of each run's own tree are written `<tree>` in what the tests compare.

What it holds: with no option the script hands each tool exactly what the script of 2ea88d1 handed it
(vectors/bld/build-2ea88d1.sh), and writes the same files; the manifest's call gains arguments at its end and
nothing else (the lead's ruling, lead.md 12:05, question 2). Each option's effect on the tools' arguments; each
option, removed alone from a copy of the script, fails its check (the controls); each refusal, by its name.
Restated by the lead in round 7, when the split became the default floorplan (the owner's word on the plan's
question 5): for -t hw it is `--floorplan learn` alone that hands each tool what 2ea88d1's script did, and with no
option the build differs from that run only in the hook's file and the manifest's floorplan, which are the
split's; -t hw_emu takes no option and is held with none, as before.
What it cannot see: v++ itself, which takes the arguments on the box; the shell there, which is the box's.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
import watch_link as wl  # noqa: E402  the watcher's exit codes, which hw/build.sh branches on as literals
VEC = os.path.join(ROOT, "vectors", "bld")
FROZEN = os.path.join(VEC, "build-2ea88d1.sh")
HW_FILES = ("build.sh", "floorplan_learn.tcl", "floorplan_split.tcl", "package_kernel.tcl", "link.cfg")
IMPL_DEFAULT = "clock=100 floorplan=split strategy=default reference=none synth_jobs=default"   # round 7: the split

# Each stub appends its name and its arguments, one a line, to one record: no program but the shell's own builtins,
# since every process the shell starts costs this desktop a fork.
STUB_HEAD = "#!/bin/sh\n{ printf '@@ %s\\n' '{name}'; for a in \"$@\"; do printf '%s\\n' \"$a\"; done; } >> \"$REC/calls\"\n"
STUBS = {
    "vivado": "for last in \"$@\"; do :; done\n[ -n \"$STUB_NO_XO\" ] || : > \"$last/undertone_krnl.xo\"\n"
              "echo 'HDLPARAM: SAMPLE_BITS = 16'\n",
    "v++": "o=; prev=; place=\nfor a in \"$@\"; do [ \"$prev\" = -o ] && o=$a; [ \"$a\" = --to_step ] && place=1; prev=$a; done\n"
           "[ -n \"$STUB_NO_IMAGE\" ] || [ -n \"$place\" ] || : > \"$o\"\nexit ${STUB_VPP_EXIT:-0}\n",
    "emconfigutil": "",
    # As the watcher: it writes its files and runs what comes after `--` (the stub v++), its output to --vpp-log.
    # Each call also writes, to a record of its own, whether it was asked to write no bytecode.
    "python3": "printf '%s\\n' \"${PYTHONDONTWRITEBYTECODE:-unset}\" >> \"$REC/pyenv\"\n"
               "case \"$1\" in hw/watch_link.py)\n"
               "  out=$4; log=; prev=\n"
               "  while [ $# -gt 0 ]; do [ \"$prev\" = --vpp-log ] && log=$1; if [ \"$1\" = -- ]; then shift; break; fi;"
               " prev=$1; shift; done\n"
               "  [ -z \"$STUB_JUDGE\" ] || printf 'judge_verdict: %s\\njudge_detail: global east 64x64 at or above 64x64\\n' "
               "\"$STUB_JUDGE\" > \"$out/judge.txt\"\n"
               "  printf 'WATCH-SESSION 4242 v++ pid 4242\\nSTOPPING x\\nALL-GONE x\\n' > \"$out/watch.log\"\n"
               "  [ -n \"$STUB_WATCH_EXIT\" ] || \"$@\" > \"$log\" 2>&1\n"
               "  exit ${STUB_WATCH_EXIT:-0};;\nesac\n",
}

WATCH = ["--watch", "--mem-floor-mib", "8192"]
ROUTE = ["--from-step", "vpl.impl.route_design"]

# The controls' plants: each option's own line taken out of a copy of the script, alone (or changed so that it does
# nothing), and the check it is for must then fail.
PLANTS = {
    "split": ('      HOOK=(--linkhook.do_first "vpl.impl.place_design,$(pwd)/hw/floorplan_split.tcl")\n', ""),
    "none": ('  case "$FLOORPLAN" in\n', '  case "learn" in\n'),
    "strategy": ('if [ -n "$STRATEGY" ]; then EXTRA+=(--vivado.impl.strategies "$STRATEGY"); fi\n', ""),
    "reference": ('if [ -n "$REFERENCE" ]; then EXTRA+=(--vivado.prop "run.impl_1.INCREMENTAL_CHECKPOINT=$REFERENCE"); fi\n',
                  ""),
    "synth-jobs": ('if [ -n "$SYNTH_JOBS" ]; then EXTRA+=(--vivado.synth.jobs "$SYNTH_JOBS"); fi\n', ""),
    "place-only": ('if [ "$MODE" = place-only ]; then EXTRA+=(--to_step vpl.impl.place_design); fi\n', ""),
    "threshold": ('  if [ -n "$THRESHOLD" ]; then WARGS+=(--threshold "$THRESHOLD"); fi\n', ""),
    "end-after-min": ('  if [ -n "$END_AFTER" ]; then WARGS+=(--end-after-min "$END_AFTER"); fi\n', ""),
    "past-refusal": ('  if [ -n "$PAST" ]; then WARGS+=(--past-refusal); fi\n', ""),
    "judge-only": ('  if [ "$MODE" = place-only ]; then WARGS+=(--judge-only); fi\n', ""),
    "watch": ('if [ -n "$WATCH" ]; then\n  WARGS=', 'if false; then\n  WARGS='),
    "manifest-order": ('--started "$STARTED" --platform', '--started "$STARTED" --mode x --platform'),
    # Round 7: the default put back to the learner's alone, for the default's own check.
    "default": ("FLOORPLAN=split; STRATEGY=", "FLOORPLAN=learn; STRATEGY="),
}

OPTION_SETS = {
    "split": ["--floorplan", "split"],
    "none": ["--floorplan", "none"],
    "strategy": ["--strategy", "Congestion_SSI_SpreadLogic_high"],
    "reference": ["--reference", "ref/routed.dcp"],
    "synth-jobs": ["--synth-jobs", "8"],
    "place-only": ["--place-only"],
}
WATCH_SETS = {
    "threshold": (["--threshold", "32"], ["--threshold", "32"]),
    "end-after-min": (["--end-after-min", "10"], ["--end-after-min", "10"]),
    "past-refusal": (["--past-refusal"], ["--past-refusal"]),
    "judge-only": (["--place-only"], ["--judge-only"]),
}
REFUSALS = [
    (["hw", "100", "out", "--colour", "blue"], "OPTION-UNKNOWN"),
    (["hw", "100", "out", "--floorplan", "west"], "OPTION-VALUE"),
    (["hw", "100", "out", "--floorplan"], "OPTION-VALUE"),
    (["hw", "100", "out", "--strategy", "A,B"], "STRATEGY-ONE"),
    (["hw", "100", "out", "--strategy", "A;rm"], "OPTION-VALUE"),
    (["hw", "100", "out", "--reference", "no/such.dcp"], "OPTION-VALUE"),
    (["hw", "100", "out", "--reference", "ref/routed.dcp", "--strategy", "Flow_Quick"], "REFERENCE-WITH-STRATEGY"),
    (["hw", "100", "out", "--watch"], "WATCH-NO-FLOOR"),
    (["hw", "100", "out", "--mem-floor-mib", "8192"], "OPTION-VALUE"),
    (["hw", "100", "out", "--watch", "--mem-floor-mib", "lots"], "OPTION-VALUE"),
    (["hw", "100", "out", "--end-after-min", "10"], "OPTION-VALUE"),
    (["hw", "100", "out", "--past-refusal"], "OPTION-VALUE"),
    (["hw", "100", "out", "--threshold", "0"], "OPTION-VALUE"),
    (["hw", "100", "out", "--watch", "--mem-floor-mib", "8192", "--end-after-min", "0"], "OPTION-VALUE"),
    (["hw", "100", "out", "--synth-jobs", "0"], "OPTION-VALUE"),
    (["hw", "100", "out", "--place-only", "--from-step", "vpl.impl.route_design"], "OPTION-VALUE"),
    (["hw", "100", "out", "--strategy", "Congestion_SSI_SpreadLogic_high", "--place-only"], "STRATEGY-WITH-STEP"),
    (["hw", "100", "out", "--place-only", "--strategy", "Flow_Quick"], "STRATEGY-WITH-STEP"),
    (["hw", "100", "out", "--strategy", "Flow_Quick", "--from-step", "vpl.impl.route_design"], "STRATEGY-WITH-STEP"),
    (["hw_emu", "100", "out", "--strategy", "Flow_Quick"], "OPTION-HW-ONLY"),
    (["hw_emu", "100", "out", "--floorplan", "none"], "OPTION-HW-ONLY"),
]
FROM_STEP_REFUSALS = [
    ("no placement", None, ROUTE, "FROM-STEP-NOT-PLACED"),
    ("other options", "PASS", ROUTE + ["--synth-jobs", "8"], "FROM-STEP-OPTIONS"),
    ("a refused placement", "PLACE-CONGESTED", ROUTE, "FROM-STEP-NOT-PLACED"),
    ("a step of no name", "PASS", ["--from-step", "vpl.impl.write_bitstream"], "OPTION-VALUE"),
    ("a kernel object not the placement's", "PASS-OTHER-XO", ROUTE, "FROM-STEP-OPTIONS"),
]


def hw(*opts, target="hw"):
    return [target, "100", "out"] + list(opts)


# key: (arguments, script: "new", "frozen" or a plant's name, stub environment, setup)
SCENARIOS = {
    "frozen-hw": (hw(), "frozen", {}, None),
    "new-hw": (hw(), "new", {}, None),
    "learn-hw": (hw("--floorplan", "learn"), "new", {}, None),     # round 7: what 2ea88d1's script did for -t hw
    "plant-default": (hw(), "default", {}, None),
    "frozen-emu": (hw(target="hw_emu"), "frozen", {}, None),
    "new-emu": (hw(target="hw_emu"), "new", {}, None),
    "watch": (hw(*WATCH), "new", {}, None),
    "plant-watch": (hw(*WATCH), "watch", {}, None),
    "plant-manifest-order": (hw(), "manifest-order", {}, None),
    # The stub watcher exits with watch_link.py's own constants, so build.sh's literals must be the same numbers.
    "refused-10": (hw(*WATCH), "new", {"STUB_WATCH_EXIT": str(wl.EXIT_REFUSED), "STUB_JUDGE": "PLACE-CONGESTED"}, None),
    "refused-11": (hw(*WATCH, "--end-after-min", "10"), "new", {"STUB_WATCH_EXIT": str(wl.EXIT_GUARD_ENDED)}, None),
    "refused-12": (hw(*WATCH), "new", {"STUB_WATCH_EXIT": str(wl.EXIT_WATCHER)}, None),
    "died": (hw(*WATCH), "new", {"STUB_WATCH_EXIT": "137"}, None),
    # The branch `WRC -ge 128` (a watcher killed by a signal: the shell reports 128 + its number), at its edge.
    "exit-127": (hw(*WATCH), "new", {"STUB_WATCH_EXIT": "127"}, None),
    "exit-128": (hw(*WATCH), "new", {"STUB_WATCH_EXIT": "128"}, None),
    "exit-129": (hw(*WATCH), "new", {"STUB_WATCH_EXIT": "129"}, None),
    "vpp-10": (hw(), "new", {"STUB_VPP_EXIT": "10", "STUB_NO_IMAGE": "1"}, None),
    "from-step": (hw(*ROUTE), "new", {}, "PASS"),
    "from-step-past": (hw(*ROUTE, "--past-refusal"), "new", {}, "PLACE-CONGESTED"),
    "no-learn": (hw("--floorplan", "learn"), "new", {}, "no-learn"),
    "no-split": (hw("--floorplan", "split"), "new", {}, "no-split"),
    "no-floorplans-none": (hw("--floorplan", "none"), "new", {}, "no-floorplans"),
}
for _k, _o in OPTION_SETS.items():
    SCENARIOS["opt-" + _k] = (hw(*_o), "new", {}, None)
    SCENARIOS["plant-" + _k] = (hw(*_o), _k, {}, None)
for _k, (_o, _w) in WATCH_SETS.items():
    SCENARIOS["w-" + _k] = (hw(*(WATCH + _o)), "new", {}, None)
    SCENARIOS["plant-w-" + _k] = (hw(*(WATCH + _o)), _k, {}, None)
for _i, (_a, _s) in enumerate(REFUSALS):
    SCENARIOS["refuse-%d" % _i] = (_a, "new", {}, None)
for _i, (_what, _setup, _o, _s) in enumerate(FROM_STEP_REFUSALS):
    SCENARIOS["fs-refuse-%d" % _i] = (hw(*_o), "new", {}, _setup)


def the_shell():
    path = shutil.which("bash")
    if path is None or "system32" in path.lower().replace("\\", "/").split("/"):
        pytest.skip("no shell on the PATH but the WSL launcher (%r); hw/build.sh's tests need the gate's own" % path)
    return path


def posix(p):
    return str(p).replace("\\", "/")


def place_manifest(t, verdict="PASS", other_xo=False):
    out = t / "out"
    out.mkdir(exist_ok=True)
    xo = out / "undertone_krnl.xo"
    xo.write_bytes(b"the placed run's kernel object")
    (out / "undertone_hw.place.manifest.txt").write_text(
        "artifact: none\nimpl_options: %s\nxo_sha256: %s\njudge_verdict: %s\n" % (
            IMPL_DEFAULT, hashlib.sha256(xo.read_bytes()).hexdigest(), verdict), encoding="utf-8")
    if other_xo:
        xo.write_bytes(b"another kernel object")


def make_tree(base, n, script, setup):
    """One run's tree: (tree, the script's path from it, or an error if a plant no longer applies)."""
    t = base / ("bldtree%d" % n)
    (t / "hw").mkdir(parents=True)
    for name in HW_FILES:
        shutil.copyfile(os.path.join(ROOT, "hw", name), t / "hw" / name)
    shutil.copyfile(FROZEN, t / "hw" / "build_2ea88d1.sh")
    (t / "BUILD_COMMIT").write_text("0123456789abcdef0123456789abcdef01234567\n", encoding="utf-8")
    (t / "ref").mkdir()
    (t / "ref" / "routed.dcp").write_bytes(b"a routed checkpoint")
    path = "hw/build.sh"
    if script == "frozen":
        path = "hw/build_2ea88d1.sh"
    elif script != "new":
        old, new = PLANTS[script]
        with open(t / "hw" / "build.sh", encoding="utf-8") as f:
            text = f.read()
        if text.count(old) != 1:
            return t, None, "the plant %r no longer applies" % script
        with open(t / "hw" / "build_planted.sh", "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace(old, new))
        path = "hw/build_planted.sh"
    if setup in ("PASS", "PLACE-CONGESTED"):
        place_manifest(t, setup)
    elif setup == "PASS-OTHER-XO":
        place_manifest(t, "PASS", other_xo=True)
    elif setup == "no-learn":
        (t / "hw" / "floorplan_learn.tcl").unlink()
    elif setup == "no-split":
        (t / "hw" / "floorplan_split.tcl").unlink()
    elif setup == "no-floorplans":
        (t / "hw" / "floorplan_learn.tcl").unlink()
        (t / "hw" / "floorplan_split.tcl").unlink()
    return t, path, None


TREE = re.compile(r"(?:/[^,=\s]*)?/bldtree\d+")


def normal(text):
    return TREE.sub("<tree>", text)


def run_one(shell, base, n, key):
    args, script, stub_env, setup = SCENARIOS[key]
    t, path, error = make_tree(base, n, script, setup)
    if error:
        return key, {"error": error}
    rec = base / ("bldrec%d" % n)
    rec.mkdir()
    env = dict(os.environ)
    env.pop("PYTHONDONTWRITEBYTECODE", None)            # what the script asks for, not what the gate's shell has
    env["PATH"] = str(base / "bin") + os.pathsep + env.get("PATH", "")
    env["REC"] = posix(rec)
    env["PLATFORM_REPO_PATHS"] = posix(base / "platforms")
    env.update(stub_env)
    r = subprocess.run([shell, path, *args], cwd=str(t), env=env, capture_output=True, text=True, timeout=300)
    calls = []
    if (rec / "calls").exists():
        with open(rec / "calls", encoding="utf-8") as f:
            for line in f.read().splitlines():
                if line.startswith("@@ "):
                    calls.append((line[3:], []))
                else:
                    calls[-1][1].append(normal(line))
    files = []
    for b, _dirs, names in os.walk(t / "out"):
        files += [os.path.relpath(os.path.join(b, x), t / "out").replace("\\", "/") for x in names]
    pyenv = (rec / "pyenv").read_text(encoding="utf-8").split() if (rec / "pyenv").exists() else []
    return key, {"code": r.returncode, "out": normal(r.stdout + r.stderr), "calls": calls, "files": sorted(files),
                 "pyenv": pyenv}


@pytest.fixture(scope="module")
def ran(tmp_path_factory):
    """Every scenario, each run once, eight at a time."""
    shell = the_shell()
    base = tmp_path_factory.mktemp("bld")
    (base / "platforms" / "xilinx_u50_gen3x16_xdma_5_202210_1").mkdir(parents=True)
    (base / "bin").mkdir()
    for name, body in STUBS.items():
        with open(base / "bin" / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(STUB_HEAD.replace("{name}", name) + body)
        # Executable for its owner: on Linux the shell will not start a stub without this bit (2026-12-01, a fresh
        # clone failed 46 tests here); Git Bash on Windows runs a file that begins "#!" without it.
        os.chmod(base / "bin" / name, 0o755)
    with ThreadPoolExecutor(max_workers=8) as pool:
        done = dict(pool.map(lambda kv: run_one(shell, base, *kv), enumerate(SCENARIOS)))
    return done


def result(ran, key):
    r = ran[key]
    assert "error" not in r, r.get("error")
    return r


def tool(calls, name):
    return [a for n, a in calls if n == name]


def masked(calls):
    """The records with the value of --started (the clock's time when the run began) put aside."""
    out = []
    for name, a in calls:
        a = list(a)
        if "--started" in a:
            a[a.index("--started") + 1] = "<started>"
        out.append((name, a))
    return out


def after_hook(vpp):
    """What v++ is given between the hook (or the clock, when there is no hook) and --save-temps."""
    at = vpp.index("--linkhook.do_first") + 2 if "--linkhook.do_first" in vpp else vpp.index("--kernel_frequency") + 2
    return vpp[at:vpp.index("--save-temps")]


def manifest_call(calls):
    m = [a for n, a in calls if n == "python3" and a[0] == "hw/manifest.py"]
    assert len(m) == 1, calls
    a = m[0]
    return {a[i][2:]: a[i + 1] for i in range(len(a)) if a[i].startswith("--") and i + 1 < len(a)
            and not a[i + 1].startswith("--")}, a


def watch_call(calls):
    w = [a for n, a in calls if n == "python3" and a[0] == "hw/watch_link.py"]
    return w[0] if len(w) == 1 else None


def test_bld_build_the_frozen_script_is_2ea88d1s():
    with open(FROZEN, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == \
            "3e239b0af6d3b109b2da63249d25bad6004f0ab6683ab46168080c46e6795802"


@pytest.mark.parametrize("target", ["hw", "emu"])
def test_bld_build_with_floorplan_learn_for_hw_and_no_option_for_hw_emu_hands_each_tool_what_2ea88d1_did(ran, target):
    """2ea88d1's script, given no option, against today's given `--floorplan learn` for -t hw (round 7: the split is
    the default) and no option for -t hw_emu, which takes none. The same tools, arguments and files, but for the
    manifest's arguments added at its end."""
    old, new = result(ran, "frozen-" + target), result(ran, "learn-hw" if target == "hw" else "new-emu")
    assert old["code"] == new["code"] == 0, (old["out"], new["out"])
    assert new["files"] == old["files"]
    o, n = masked(old["calls"]), masked(new["calls"])
    assert [x for x, _a in o] == [x for x, _a in n]
    for (name, a0), (_x, a1) in zip(o, n):
        if name == "python3":
            assert a1[:len(a0)] == a0, "the manifest's call changed before its end"
            added = a1[len(a0):]
            assert added[:2] == ["--mode", "full"]
        else:
            assert a1 == a0, name
    options = [line for line in new["out"].splitlines() if line.startswith("== options")]
    if target == "hw":
        vpp = tool(new["calls"], "v++")[0]
        assert vpp[vpp.index("--linkhook.do_first") + 1] == "vpl.impl.place_design,<tree>/hw/floorplan_learn.tcl"
        assert options == ["== options: --floorplan; to v++: nothing more"], options
    else:
        assert options == [], options


def as_learn(calls):
    """A run's records, --started put aside, with the split's two names put back to the learner's: the hook's file and
    the manifest's floorplan (its --floorplan and its impl-options)."""
    out = []
    for name, a in masked(calls):
        a = [x.replace("/hw/floorplan_split.tcl", "/hw/floorplan_learn.tcl").replace("floorplan=split", "floorplan=learn")
             for x in a]
        if name == "python3" and a and a[0] == "hw/manifest.py" and "--floorplan" in a:
            i = a.index("--floorplan") + 1
            if a[i] == "split":
                a[i] = "learn"
        out.append((name, a))
    return out


def test_bld_build_with_no_option_the_floorplan_is_the_split_and_nothing_else_differs_from_floorplan_learn(ran):
    """Round 7 (the lead's, the owner's word on the plan's question 5): the split is the default. With no option, -t hw
    hands v++ the split's hook and the manifest the split's floorplan; every other argument of every tool, and every
    file, is the `--floorplan learn` run's, which is 2ea88d1's (the test above). No options line is printed."""
    new, learn = result(ran, "new-hw"), result(ran, "learn-hw")
    assert new["code"] == learn["code"] == 0, (new["out"], learn["out"])
    assert checked(ran, "new-hw", "split") is None
    assert new["files"] == learn["files"]
    assert masked(new["calls"]) != masked(learn["calls"])
    assert as_learn(new["calls"]) == masked(learn["calls"])
    assert not [line for line in new["out"].splitlines() if line.startswith("== options")]


def test_bld_build_control__the_default_put_back_to_learn_fails_the_defaults_check(ran):
    """The default's own control: a copy whose FLOORPLAN starts as learn. Its run with no option hands v++ the
    learner's hook, so the check of the test above fails on it."""
    assert "error" not in ran["plant-default"], ran["plant-default"]["error"]
    assert checked(ran, "plant-default", "split") == "the hook is %r" % (
        "vpl.impl.place_design,<tree>/hw/floorplan_learn.tcl")


def test_bld_build_control__the_manifest_gaining_an_argument_before_its_end_is_caught(ran):
    """The two-script test's own control: a copy whose manifest call has an argument put before today's last."""
    old = [a for n, a in masked(result(ran, "frozen-hw")["calls"]) if n == "python3"][0]
    new = [a for n, a in masked(result(ran, "plant-manifest-order")["calls"]) if n == "python3"][0]
    assert new[:len(old)] != old


# Each check: a function of a run that returns None when the option did what it is for, else what it did.
def check_split(r):
    vpp = tool(r["calls"], "v++")[0]
    hook = vpp[vpp.index("--linkhook.do_first") + 1] if "--linkhook.do_first" in vpp else ""
    m, _a = manifest_call(r["calls"])
    if hook != "vpl.impl.place_design,<tree>/hw/floorplan_split.tcl":
        return "the hook is %r" % hook
    return None if m.get("floorplan") == "split" else "the manifest's floorplan is %r" % m.get("floorplan")


def check_none(r):
    m, _a = manifest_call(r["calls"])
    if "--linkhook.do_first" in tool(r["calls"], "v++")[0]:
        return "a hook is handed over"
    return None if m.get("floorplan") == "none" else "the manifest's floorplan is %r" % m.get("floorplan")


def check_given(r, want, key, value):
    m, _a = manifest_call(r["calls"])
    got = after_hook(tool(r["calls"], "v++")[0])
    if got != want:
        return "v++ is given %r" % got
    return None if m.get(key) == value else "the manifest's %s is %r" % (key, m.get(key))


def check_place_only(r):
    m, a = manifest_call(r["calls"])
    if after_hook(tool(r["calls"], "v++")[0]) != ["--to_step", "vpl.impl.place_design"]:
        return "v++ is given %r" % after_hook(tool(r["calls"], "v++")[0])
    if m.get("mode") != "place-only" or "--no-image" not in a:
        return "the manifest's call is %r" % a
    return "LINK-FAILED reported" if "LINK-FAILED" in r["out"] else None


CHECKS = {
    "split": check_split,
    "none": check_none,
    "strategy": lambda r: check_given(r, ["--vivado.impl.strategies", "Congestion_SSI_SpreadLogic_high"], "strategy",
                                      "Congestion_SSI_SpreadLogic_high"),
    "reference": lambda r: check_given(r, ["--vivado.prop", "run.impl_1.INCREMENTAL_CHECKPOINT=<tree>/ref/routed.dcp"],
                                       "reference", "<tree>/ref/routed.dcp"),
    "synth-jobs": lambda r: check_given(r, ["--vivado.synth.jobs", "8"], "synth-jobs", "8"),
    "place-only": check_place_only,
}


def checked(ran, key, name):
    r = ran[key]
    if "error" in r:
        return r["error"]
    if r["code"] != 0:
        return "exit %d: %s" % (r["code"], r["out"])
    if not tool(r["calls"], "v++"):
        return "no v++ call"
    return CHECKS[name](r)


@pytest.mark.parametrize("name", sorted(CHECKS))
def test_bld_build_each_option_does_what_it_is_for(ran, name):
    assert checked(ran, "opt-" + name, name) is None


@pytest.mark.parametrize("name", sorted(CHECKS))
def test_bld_build_control__each_option_taken_out_alone_fails_its_check(ran, name):
    assert "error" not in ran["plant-" + name], ran["plant-" + name]["error"]
    assert checked(ran, "plant-" + name, name) is not None, name


def check_watch(ran, key):
    """--watch: no v++ of its own; the watcher, given the floor and the out folder, runs exactly the v++ line that
    the script without --watch runs, after `--`."""
    r = ran[key]
    if "error" in r:
        return r["error"]
    if r["code"] != 0:
        return "exit %d: %s" % (r["code"], r["out"])
    w = watch_call(r["calls"])
    if w is None:
        return "no watcher"
    names = [n for n, _a in r["calls"]]
    if names.count("v++") != 1 or names[names.index("python3") + 1] != "v++":
        return "v++ ran outside the watcher: %r" % names
    plain = tool(result(ran, "new-hw")["calls"], "v++")[0]
    after = w[w.index("--") + 1:]                       # the program's name, then what it is given
    if w[1] != "run" or after[:1] != ["v++"] or after[1:] != plain or tool(r["calls"], "v++")[0] != plain:
        return "the watcher runs %r" % w
    head = w[:w.index("--")]

    def val(k):
        return head[head.index(k) + 1] if k in head and head.index(k) + 1 < len(head) else ""

    if val("--floor-mib") != "8192" or val("--out") != "<tree>/out" or val("--temp-dir") != "<tree>/out/_x_hw" \
            or val("--vpp-log") != "<tree>/out/link_hw.log":
        return "the watcher's arguments are %r" % head
    m, _a = manifest_call(r["calls"])
    if m.get("watch") != "on" or m.get("floor-mib") != "8192":
        return "the manifest's watch %r floor %r" % (m.get("watch"), m.get("floor-mib"))
    return None


def test_bld_build_watch_runs_the_same_v_plus_plus_under_the_watcher(ran):
    assert check_watch(ran, "watch") is None
    head = watch_call(ran["watch"]["calls"])
    head = head[:head.index("--")]
    assert "--threshold" not in head and "--end-after-min" not in head and "--past-refusal" not in head


def test_bld_build_control__the_watch_taken_out_fails_its_check(ran):
    assert "error" not in ran["plant-watch"] and check_watch(ran, "plant-watch") is not None


def check_watch_arg(ran, key, name):
    r = ran[key]
    if "error" in r:
        return r["error"]
    want = WATCH_SETS[name][1]
    w = watch_call(r["calls"])
    if r["code"] != 0 or w is None:
        return "exit %d, watcher %r: %s" % (r["code"], w, r["out"])
    head = w[:w.index("--")]
    if not any(head[i:i + len(want)] == want for i in range(len(head) - len(want) + 1)):
        return "the watcher is not given %r: %r" % (want, head)
    if name == "threshold" and manifest_call(r["calls"])[0].get("threshold") != "32":
        return "the manifest's threshold is %r" % manifest_call(r["calls"])[0].get("threshold")
    return None


@pytest.mark.parametrize("name", sorted(WATCH_SETS))
def test_bld_build_each_watch_option_reaches_the_watcher(ran, name):
    assert check_watch_arg(ran, "w-" + name, name) is None


@pytest.mark.parametrize("name", sorted(WATCH_SETS))
def test_bld_build_control__each_watch_option_taken_out_alone_fails_its_check(ran, name):
    assert "error" not in ran["plant-w-" + name], ran["plant-w-" + name]["error"]
    assert check_watch_arg(ran, "plant-w-" + name, name) is not None


def test_bld_build_the_threshold_is_named_ruled_unless_given(ran):
    m, _a = manifest_call(result(ran, "new-hw")["calls"])
    assert m["threshold"] == "ruled" and m["watch"] == "off" and m["floorplan"] == "split"     # round 7's default
    assert m["strategy"] == "default" and m["reference"] == "none" and m["synth-jobs"] == "default"
    assert m["impl-options"] == IMPL_DEFAULT


def test_bld_build_a_refusal_by_the_watcher_ends_the_build_refused_with_a_manifest_and_no_image(ran):
    r = result(ran, "refused-10")
    assert r["code"] == 1
    assert "REFUSED: PLACE-CONGESTED: global east 64x64 at or above 64x64" in r["out"], r["out"]
    _m, a = manifest_call(r["calls"])
    assert "--no-image" in a and a[a.index("--vpp-exit") + 1] == "10"
    r = result(ran, "refused-11")
    assert r["code"] == 1 and "REFUSED: GUARD-ENDED" in r["out"] and "--no-image" in manifest_call(r["calls"])[1]
    r = result(ran, "refused-12")
    assert r["code"] == 1 and "REFUSED: WATCH-STOPPED" in r["out"] and "--no-image" in manifest_call(r["calls"])[1]


def test_bld_build_the_watchers_exit_codes_are_the_numbers_build_sh_branches_on():
    """watch_link.py names them; hw/build.sh, a shell script, writes them as literals. They must be the same three,
    distinct, and under 128, which the shell keeps for a process killed by a signal."""
    codes = (wl.EXIT_REFUSED, wl.EXIT_GUARD_ENDED, wl.EXIT_WATCHER)
    assert len(set(codes)) == 3 and all(0 < c < 128 for c in codes), codes
    with open(os.path.join(ROOT, "hw", "build.sh"), encoding="utf-8") as f:
        text = f.read()
    branch = '[ "$WRC" -eq %d ] || [ "$WRC" -eq %d ] || [ "$WRC" -eq %d ]' % codes
    assert text.count(branch) == 1, "build.sh's branch on the watcher's exits is not %r" % branch
    arms = re.findall(r"^    (\d+)\) NAME=", text, re.M)
    assert arms == [str(wl.EXIT_REFUSED), str(wl.EXIT_GUARD_ENDED)], arms


def test_bld_build_a_watcher_killed_outright_is_said_and_no_manifest_written(ran):
    r = result(ran, "died")
    assert r["code"] == 1 and "WATCH-DIED" in r["out"] and "WATCH-SESSION 4242" in r["out"]
    assert not [a for n, a in r["calls"] if n == "python3" and a[0] == "hw/manifest.py"]


@pytest.mark.parametrize("code, died", [(127, False), (128, True), (129, True)])
def test_bld_build_an_exit_of_128_or_more_from_the_watcher_is_a_watcher_that_died(ran, code, died):
    """At 128 and above the watcher was killed by a signal and wrote no end: WATCH-DIED, no manifest. At 127 it is
    an ordinary failure: the build reads it as v++'s, finds no image, and says LINK-FAILED."""
    r = result(ran, "exit-%d" % code)
    assert r["code"] == 1
    assert ("WATCH-DIED" in r["out"]) == died and ("LINK-FAILED" in r["out"]) == (not died), r["out"]
    manifests = [a for n, a in r["calls"] if n == "python3" and a[0] == "hw/manifest.py"]
    assert manifests == []


def test_bld_build_without_watch_an_exit_of_v_plus_plus_is_not_read_as_the_watchers(ran):
    """v++ exiting 10 with no image, not watched: LINK-FAILED as before, not a refusal of the watcher's."""
    r = result(ran, "vpp-10")
    assert r["code"] == 1 and "LINK-FAILED" in r["out"] and "watcher" not in r["out"]


def test_bld_build_from_step_carries_a_passed_placement_on_without_packaging(ran):
    r = result(ran, "from-step")
    assert r["code"] == 0, r["out"]
    assert not tool(r["calls"], "vivado")                              # no packaging: the placement's .xo
    vpp = tool(r["calls"], "v++")[0]
    assert after_hook(vpp) == ["--from_step", "vpl.impl.route_design"]
    assert vpp[-1] == "<tree>/out/undertone_krnl.xo"
    assert manifest_call(r["calls"])[0]["mode"] == "from-step"


@pytest.mark.parametrize("n", range(len(FROM_STEP_REFUSALS)), ids=[x[0] for x in FROM_STEP_REFUSALS])
def test_bld_build_from_step_refuses_what_it_cannot_carry_on(ran, n):
    what, _setup, _opts, said = FROM_STEP_REFUSALS[n]
    r = result(ran, "fs-refuse-%d" % n)
    assert r["code"] == 2 and "REFUSED: %s" % said in r["out"], (what, r["out"])
    assert not tool(r["calls"], "v++")
    if what == "a kernel object not the placement's":
        assert "is not the placement's" in r["out"]


def test_bld_build_from_step_past_a_refusal_only_when_asked(ran):
    r = result(ran, "from-step-past")
    assert r["code"] == 0 and tool(r["calls"], "v++"), r["out"]


@pytest.mark.parametrize("n", range(len(REFUSALS)), ids=["%s-%d" % (s, i) for i, (_a, s) in enumerate(REFUSALS)])
def test_bld_build_refuses_each_malformed_option_by_its_name_before_any_tool_runs(ran, n):
    _args, said = REFUSALS[n]
    r = result(ran, "refuse-%d" % n)
    assert r["code"] == 2 and "REFUSED: %s" % said in r["out"], r["out"]
    assert r["calls"] == []


@pytest.mark.parametrize("key, name", [("no-learn", "floorplan_learn.tcl"), ("no-split", "floorplan_split.tcl")])
def test_bld_build_a_floorplan_missing_from_the_tree_is_refused_before_any_tool_runs(ran, key, name):
    r = result(ran, key)
    assert r["code"] == 2 and "REFUSED: no hw/%s in the tree" % name in r["out"] and r["calls"] == [], r["out"]
    r = result(ran, "no-floorplans-none")
    assert r["code"] == 0 and "--linkhook.do_first" not in tool(r["calls"], "v++")[0], r["out"]


def test_bld_build_a_strategy_is_refused_with_a_step_as_v_plus_plus_refused_it_on_the_box(ran):
    """v++ 2022.2 on the box, 2026-11-28 06:16 (vectors/bld/vpp-82-3861.txt, the second line of
    reports/d-none-strategy-link_hw.log): a strategy cannot go with --to_step or --from_step on vpl.impl steps. The
    build refuses the pair by its own name before any tool runs (the refusals above); a strategy in a full link
    still reaches v++ (opt-strategy)."""
    with open(os.path.join(VEC, "vpp-82-3861.txt"), encoding="utf-8") as f:
        said = f.read()
    assert "[v++ 82-3861]" in said and "--vivado.impl.strategies" in said and "--to_step" in said
    with open(os.path.join(ROOT, "hw", "build.sh"), encoding="utf-8") as f:
        assert "STRATEGY-WITH-STEP" in f.read()
    assert checked(ran, "opt-strategy", "strategy") is None


def test_bld_build_the_builds_python_writes_no_bytecode_into_the_tree(ran):
    """The box, 2026-11-28: the watcher's import of judge_place wrote hw/__pycache__ into the tree the manifest
    hashes. Every python3 the build starts (the manifest's, the watcher's) is asked to write none; 2ea88d1's script
    asked nothing of the kind."""
    for key in ("new-hw", "watch", "opt-place-only", "from-step"):
        env = result(ran, key)["pyenv"]
        assert env and all(v == "1" for v in env), (key, env)
    assert result(ran, "frozen-hw")["pyenv"] == ["unset"]


def test_bld_build_every_pointer_into_build_md_names_the_section_it_means():
    """Each "docs/rtl/build.md, section N" in BLD's files names a section that exists, and the OOC check's two files
    the section of the OOC check (VBLD found ooc.sh pointing at section 6). And every row of build.md's tables opens
    and closes with a pipe (VBLD found B9's without its closing one, which the claims stage does not see)."""
    with open(os.path.join(ROOT, "docs", "rtl", "build.md"), encoding="utf-8") as f:
        doc = f.read()
    heads = dict(re.findall(r"^## (\d+)\. (.+)$", doc, re.M))
    files = ["hw/%s" % n for n in ("ooc.sh", "ooc.tcl", "watch_link.py", "judge_place.py", "build.sh", "manifest.py")]
    files += ["tests/%s" % n for n in sorted(os.listdir(os.path.join(ROOT, "tests"))) if n.startswith("test_bld_")]
    seen = 0
    for rel in files:
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            text = f.read()
        for n in re.findall(r"docs/rtl/build\.md, section (\d+)", text):
            seen += 1
            assert n in heads, "%s points at section %s, which build.md has not" % (rel, n)
            if rel.startswith("hw/ooc."):
                assert "out-of-context" in heads[n], "%s points at section %s, %r" % (rel, n, heads[n])
    assert seen >= 3
    rows = [l for l in doc.splitlines() if l.startswith("|")]
    assert rows and all(l.rstrip().endswith("|") for l in rows), [l[:20] for l in rows if not l.rstrip().endswith("|")]


def test_bld_build_every_fixture_names_its_source():
    with open(os.path.join(VEC, "sources.json"), encoding="utf-8") as f:
        src = json.load(f)["files"]
    with open(os.path.join(VEC, "links.json"), encoding="utf-8") as f:
        links = json.load(f)["links"]
    for name in os.listdir(VEC):
        if name in ("SHA256SUMS", "links.json", "sources.json"):
            continue
        if name.endswith(".log") and name[:-4] in links:
            assert links[name[:-4]]["source_sha256"] and links[name[:-4]]["lines"], name
            continue
        assert name in src and src[name]["source"] and src[name]["source_sha256"], \
            "no source named for vectors/bld/%s" % name
