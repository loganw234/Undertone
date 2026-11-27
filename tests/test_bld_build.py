"""hw/build.sh's options, run under stubs: what it hands to each tool, with and without each option.

The script runs under the gate's own shell, the first of that name on the PATH (`shutil.which`, the one form the
tree's guard spares; skipped, by name, if that is System32's WSL launcher), as the first element of an argument list,
with no `shell` keyword. It runs in a copy of the tree's hw/ in a temporary folder, with a BUILD_COMMIT, a fake
platform folder, and a bin/ of stubs at the head of PATH: `vivado` (writes the .xo the package step looks for),
`v++` (writes the image unless it is told not to, or is stopped after placement), `emconfigutil` and `python3`. Each
stub writes the arguments it was given, one a line, into a record of its own, numbered in the order the tools ran.
Nothing of Vitis runs, and the stub `python3` runs neither the manifest nor the watcher.

What it holds: with no option the script hands each tool exactly what the script of 2ea88d1 handed it
(vectors/bld/build-2ea88d1.sh), and writes the same files; the manifest's call gains arguments at its end and
nothing else (the lead's ruling, lead.md 12:05, question 2). Each option's effect on the tools' arguments; each
option, removed alone from a copy of the script, fails its check (the controls); each refusal, by its name.
What it cannot see: v++ itself, which takes the arguments on the box; the shell there, which is the box's.
"""
import hashlib
import json
import os
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VEC = os.path.join(ROOT, "vectors", "bld")
FROZEN = os.path.join(VEC, "build-2ea88d1.sh")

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
    "python3": "case \"$1\" in hw/watch_link.py)\n"
               "  out=$4; log=; prev=\n"
               "  while [ $# -gt 0 ]; do [ \"$prev\" = --vpp-log ] && log=$1; if [ \"$1\" = -- ]; then shift; break; fi;"
               " prev=$1; shift; done\n"
               "  [ -z \"$STUB_JUDGE\" ] || printf 'judge_verdict: %s\\njudge_detail: global east 64x64 at or above 64x64\\n' "
               "\"$STUB_JUDGE\" > \"$out/judge.txt\"\n"
               "  printf 'WATCH-SESSION 4242 v++ pid 4242\\nSTOPPING x\\nALL-GONE x\\n' > \"$out/watch.log\"\n"
               "  [ -n \"$STUB_WATCH_EXIT\" ] || \"$@\" > \"$log\" 2>&1\n"
               "  exit ${STUB_WATCH_EXIT:-0};;\nesac\n",
}


def the_shell():
    path = shutil.which("bash")
    if path is None or "system32" in path.lower().replace("\\", "/").split("/"):
        pytest.skip("no shell on the PATH but the WSL launcher (%r); hw/build.sh's tests need the gate's own" % path)
    return path


def posix(p):
    return str(p).replace("\\", "/")


@pytest.fixture
def tree(tmp_path):
    t = tmp_path / "tree"
    (t / "hw").mkdir(parents=True)
    for name in ("build.sh", "floorplan_learn.tcl", "floorplan_split.tcl", "package_kernel.tcl", "link.cfg"):
        shutil.copyfile(os.path.join(ROOT, "hw", name), t / "hw" / name)
    shutil.copyfile(FROZEN, t / "hw" / "build_2ea88d1.sh")
    (t / "BUILD_COMMIT").write_text("0123456789abcdef0123456789abcdef01234567\n", encoding="utf-8")
    plat = tmp_path / "platforms" / "xilinx_u50_gen3x16_xdma_5_202210_1"
    plat.mkdir(parents=True)
    bin_ = tmp_path / "bin"
    bin_.mkdir()
    for name, body in STUBS.items():
        with open(bin_ / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(STUB_HEAD.replace("{name}", name) + body)
    return t


def run(tree, *args, script="hw/build.sh", out="out", **stub_env):
    """Run the script with the stubs: (exit code, its output, [(tool, [arguments])] in the order the tools ran)."""
    rec = tree.parent / "rec"
    if rec.exists():
        shutil.rmtree(rec)
    rec.mkdir()
    if (tree / out).exists() and not stub_env.pop("keep_out", False):
        shutil.rmtree(tree / out)
    stub_env.pop("keep_out", None)
    env = dict(os.environ)
    env["PATH"] = str(tree.parent / "bin") + os.pathsep + env.get("PATH", "")
    env["REC"] = posix(rec)
    env["PLATFORM_REPO_PATHS"] = posix(tree.parent / "platforms")
    for k, v in stub_env.items():
        env[k] = v
    r = subprocess.run([the_shell(), script, *args], cwd=str(tree), env=env, capture_output=True, text=True,
                       timeout=120)
    calls = []
    if (rec / "calls").exists():
        with open(rec / "calls", encoding="utf-8") as f:
            for line in f.read().splitlines():
                if line.startswith("@@ "):
                    calls.append((line[3:], []))
                else:
                    calls[-1][1].append(line)
    return r.returncode, r.stdout + r.stderr, calls


def tool(calls, name):
    got = [a for n, a in calls if n == name]
    return got


def masked(calls):
    """The records with the value of --started (the clock's time when the run began) put aside."""
    out = []
    for name, a in calls:
        a = list(a)
        if "--started" in a:
            a[a.index("--started") + 1] = "<started>"
        out.append((name, a))
    return out


def files(tree, out="out"):
    found = []
    for base, _dirs, names in os.walk(tree / out):
        found += [os.path.relpath(os.path.join(base, n), tree / out).replace("\\", "/") for n in names]
    return sorted(found)


def test_bld_build_the_frozen_script_is_2ea88d1s():
    with open(FROZEN, "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == \
            "3e239b0af6d3b109b2da63249d25bad6004f0ab6683ab46168080c46e6795802"


@pytest.mark.parametrize("target", ["hw", "hw_emu"])
def test_bld_build_with_no_option_hands_each_tool_what_2ea88d1_did_and_writes_the_same_files(tree, target):
    code0, out0, before = run(tree, target, "100", "out", script="hw/build_2ea88d1.sh")
    files0 = files(tree)
    code1, out1, after = run(tree, target, "100", "out")
    assert code0 == code1 == 0, (out0, out1)
    assert files(tree) == files0
    old, new = masked(before), masked(after)
    assert [n for n, _a in old] == [n for n, _a in new]
    for (name, a0), (_n, a1) in zip(old, new):
        if name == "python3":
            assert a1[:len(a0)] == a0, "the manifest's call changed before its end"
            added = a1[len(a0):]
            assert added and added[0] == "--mode" and "full" == added[1]
        else:
            assert a1 == a0, name
    if target == "hw":
        vpp = tool(after, "v++")[0]
        assert "--linkhook.do_first" in vpp and vpp[vpp.index("--linkhook.do_first") + 1].endswith(
            "/hw/floorplan_learn.tcl")
    assert "== options" not in out1


def vpp_of(tree, *opts, **env):
    code, out, calls = run(tree, "hw", "100", "out", *opts, **env)
    assert code == 0, out
    return tool(calls, "v++")[0], calls, out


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


# Each check: the options, and a function of the run that returns None when the option did what it is for.
def check_split(vpp, calls, out):
    hook = vpp[vpp.index("--linkhook.do_first") + 1] if "--linkhook.do_first" in vpp else ""
    m, _a = manifest_call(calls)
    if not hook.endswith("/hw/floorplan_split.tcl") or not hook.startswith("vpl.impl.place_design,/"):
        return "the hook is %r" % hook
    return None if m.get("floorplan") == "split" else "the manifest's floorplan is %r" % m.get("floorplan")


def check_none(vpp, calls, out):
    m, _a = manifest_call(calls)
    if "--linkhook.do_first" in vpp:
        return "a hook is handed over"
    return None if m.get("floorplan") == "none" else "the manifest's floorplan is %r" % m.get("floorplan")


def check_strategy(vpp, calls, out):
    m, _a = manifest_call(calls)
    if after_hook(vpp) != ["--vivado.impl.strategies", "Congestion_SSI_SpreadLogic_high"]:
        return "v++ is given %r" % after_hook(vpp)
    return None if m.get("strategy") == "Congestion_SSI_SpreadLogic_high" else "manifest %r" % m.get("strategy")


def check_reference(vpp, calls, out):
    m, _a = manifest_call(calls)
    got = after_hook(vpp)
    if len(got) != 2 or got[0] != "--vivado.prop" or not got[1].startswith("run.impl_1.INCREMENTAL_CHECKPOINT=/") \
            or not got[1].endswith("/ref/routed.dcp"):
        return "v++ is given %r" % got
    return None if m.get("reference", "").endswith("/ref/routed.dcp") else "manifest %r" % m.get("reference")


def check_synth_jobs(vpp, calls, out):
    m, _a = manifest_call(calls)
    if after_hook(vpp) != ["--vivado.synth.jobs", "8"]:
        return "v++ is given %r" % after_hook(vpp)
    return None if m.get("synth-jobs") == "8" else "manifest %r" % m.get("synth-jobs")


def check_place_only(vpp, calls, out):
    m, a = manifest_call(calls)
    if after_hook(vpp) != ["--to_step", "vpl.impl.place_design"]:
        return "v++ is given %r" % after_hook(vpp)
    if m.get("mode") != "place-only" or "--no-image" not in a:
        return "the manifest's call is %r" % a
    return "LINK-FAILED reported" if "LINK-FAILED" in out else None


CHECKS = {
    "split": (["--floorplan", "split"], check_split),
    "none": (["--floorplan", "none"], check_none),
    "strategy": (["--strategy", "Congestion_SSI_SpreadLogic_high"], check_strategy),
    "reference": (["--reference", "ref/routed.dcp"], check_reference),
    "synth-jobs": (["--synth-jobs", "8"], check_synth_jobs),
    "place-only": (["--place-only"], check_place_only),
}


def checked(tree, name, script="hw/build.sh"):
    opts, fn = CHECKS[name]
    (tree / "ref").mkdir(exist_ok=True)
    (tree / "ref" / "routed.dcp").write_bytes(b"a routed checkpoint")
    code, out, calls = run(tree, "hw", "100", "out", *opts, script=script)
    if code != 0:
        return "exit %d: %s" % (code, out)
    vpp = tool(calls, "v++")
    return fn(vpp[0], calls, out) if vpp else "no v++ call"


@pytest.mark.parametrize("name", sorted(CHECKS))
def test_bld_build_each_option_does_what_it_is_for(tree, name):
    assert checked(tree, name) is None


def watch_call(calls):
    w = [a for n, a in calls if n == "python3" and a[0] == "hw/watch_link.py"]
    return w[0] if len(w) == 1 else None


def check_watch(tree, script="hw/build.sh", extra=()):
    """--watch: no v++ of its own; the watcher, given the floor and the out folder, runs exactly the v++ line that
    the script without --watch runs, after `--`."""
    code, out, calls = run(tree, "hw", "100", "out", "--watch", "--mem-floor-mib", "8192", *extra, script=script)
    if code != 0:
        return "exit %d: %s" % (code, out), None
    w = watch_call(calls)
    if w is None:
        return "no watcher", None
    names = [n for n, _a in calls]
    at = names.index("python3")
    if names.count("v++") != 1 or names[at + 1] != "v++":
        return "v++ ran outside the watcher: %r" % names, None
    plain = tool(run(tree, "hw", "100", "out")[2], "v++")[0]
    after = w[w.index("--") + 1:]                       # the program's name, then what it is given
    if w[1] != "run" or after[:1] != ["v++"] or after[1:] != plain or tool(calls, "v++")[0] != plain:
        return "the watcher runs %r" % w, None
    head = w[:w.index("--")]

    def val(k):
        return head[head.index(k) + 1] if k in head and head.index(k) + 1 < len(head) else ""

    if val("--floor-mib") != "8192" or not val("--out").endswith("/tree/out") \
            or val("--temp-dir") != val("--out") + "/_x_hw" or val("--vpp-log") != val("--out") + "/link_hw.log":
        return "the watcher's arguments are %r" % head, None
    m, _a = manifest_call(calls)
    if m.get("watch") != "on" or m.get("floor-mib") != "8192":
        return "the manifest's watch %r floor %r" % (m.get("watch"), m.get("floor-mib")), None
    return None, head


def test_bld_build_watch_runs_the_same_v_plus_plus_under_the_watcher(tree):
    said, head = check_watch(tree)
    assert said is None, said
    assert head[head.index("--floor-mib") + 1] == "8192" and head[head.index("--vpp-log") + 1].endswith("/link_hw.log")
    assert "--threshold" not in head and "--end-after-min" not in head and "--past-refusal" not in head


WATCH_ARGS = {
    "threshold": (["--threshold", "32"], ["--threshold", "32"]),
    "end-after-min": (["--end-after-min", "10"], ["--end-after-min", "10"]),
    "past-refusal": (["--past-refusal"], ["--past-refusal"]),
    "judge-only": (["--place-only"], ["--judge-only"]),
}


def check_watch_arg(tree, name, script="hw/build.sh"):
    opts, want = WATCH_ARGS[name]
    code, out, calls = run(tree, "hw", "100", "out", "--watch", "--mem-floor-mib", "8192", *opts, script=script)
    w = watch_call(calls)
    if code != 0 or w is None:
        return "exit %d, watcher %r: %s" % (code, w, out)
    head = w[:w.index("--")]
    for i in range(len(head) - len(want) + 1):
        if head[i:i + len(want)] == want:
            break
    else:
        return "the watcher is not given %r: %r" % (want, head)
    m, _a = manifest_call(calls)
    if name == "threshold" and m.get("threshold") != "32":
        return "the manifest's threshold is %r" % m.get("threshold")
    return None


@pytest.mark.parametrize("name", sorted(WATCH_ARGS))
def test_bld_build_each_watch_option_reaches_the_watcher(tree, name):
    assert check_watch_arg(tree, name) is None


def test_bld_build_the_threshold_is_named_ruled_unless_given(tree):
    code, out, calls = run(tree, "hw", "100", "out")
    m, _a = manifest_call(calls)
    assert m["threshold"] == "ruled" and m["watch"] == "off" and m["floorplan"] == "learn"
    assert m["strategy"] == "default" and m["reference"] == "none" and m["synth-jobs"] == "default"
    assert m["impl-options"] == "clock=100 floorplan=learn strategy=default reference=none synth_jobs=default"


def test_bld_build_a_refusal_by_the_watcher_ends_the_build_refused_with_a_manifest_and_no_image(tree):
    code, out, calls = run(tree, "hw", "100", "out", "--watch", "--mem-floor-mib", "8192",
                           STUB_WATCH_EXIT="10", STUB_JUDGE="PLACE-CONGESTED")
    assert code == 1
    assert "REFUSED: PLACE-CONGESTED: global east 64x64 at or above 64x64" in out, out
    _m, a = manifest_call(calls)
    assert "--no-image" in a and a[a.index("--vpp-exit") + 1] == "10"
    code, out, calls = run(tree, "hw", "100", "out", "--watch", "--mem-floor-mib", "8192", "--end-after-min", "10",
                           STUB_WATCH_EXIT="11")
    assert code == 1 and "REFUSED: GUARD-ENDED" in out and "--no-image" in manifest_call(calls)[1]


def test_bld_build_a_watcher_killed_outright_is_said_and_no_manifest_written(tree):
    code, out, calls = run(tree, "hw", "100", "out", "--watch", "--mem-floor-mib", "8192", STUB_WATCH_EXIT="137")
    assert code == 1 and "WATCH-DIED" in out and "WATCH-SESSION 4242" in out
    assert not [a for n, a in calls if n == "python3" and a[0] == "hw/manifest.py"]


def test_bld_build_without_watch_an_exit_of_v_plus_plus_is_not_read_as_the_watchers(tree):
    """v++ exiting 10 with no image, not watched: LINK-FAILED as before, not a refusal of the watcher's."""
    code, out, calls = run(tree, "hw", "100", "out", STUB_VPP_EXIT="10", STUB_NO_IMAGE="1")
    assert code == 1 and "LINK-FAILED" in out and "watcher" not in out


def place_manifest(tree, verdict="PASS", options="clock=100 floorplan=learn strategy=default reference=none "
                                                  "synth_jobs=default"):
    out = tree / "out"
    out.mkdir(exist_ok=True)
    xo = out / "undertone_krnl.xo"
    xo.write_bytes(b"the placed run's kernel object")
    (out / "undertone_hw.place.manifest.txt").write_text(
        "artifact: none\nimpl_options: %s\nxo_sha256: %s\njudge_verdict: %s\n" % (
            options, hashlib.sha256(xo.read_bytes()).hexdigest(), verdict), encoding="utf-8")


def test_bld_build_from_step_carries_a_passed_placement_on_without_packaging(tree):
    place_manifest(tree)
    code, out, calls = run(tree, "hw", "100", "out", "--from-step", "vpl.impl.route_design", keep_out=True)
    assert code == 0, out
    assert not tool(calls, "vivado")                                  # no packaging: the placement's .xo
    vpp = tool(calls, "v++")[0]
    assert after_hook(vpp) == ["--from_step", "vpl.impl.route_design"]
    assert vpp[-1].endswith("/out/undertone_krnl.xo")
    assert manifest_call(calls)[0]["mode"] == "from-step"


@pytest.mark.parametrize("what, setup, opts, said", [
    ("no placement", None, [], "FROM-STEP-NOT-PLACED"),
    ("other options", "PASS", ["--strategy", "Performance_Explore"], "FROM-STEP-OPTIONS"),
    ("a refused placement", "PLACE-CONGESTED", [], "FROM-STEP-NOT-PLACED"),
    ("a step of no name", "PASS", ["--from-step", "vpl.impl.write_bitstream"], "OPTION-VALUE"),
])
def test_bld_build_from_step_refuses_what_it_cannot_carry_on(tree, what, setup, opts, said):
    if setup:
        place_manifest(tree, verdict=setup)
    step = [] if "--from-step" in opts else ["--from-step", "vpl.impl.route_design"]
    code, out, calls = run(tree, "hw", "100", "out", *step, *opts, keep_out=True)
    assert code == 2 and "REFUSED: %s" % said in out, (what, out)
    assert not tool(calls, "v++")


def test_bld_build_from_step_past_a_refusal_only_when_asked(tree):
    place_manifest(tree, verdict="PLACE-CONGESTED")
    code, out, calls = run(tree, "hw", "100", "out", "--from-step", "vpl.impl.route_design", "--past-refusal",
                           keep_out=True)
    assert code == 0 and tool(calls, "v++"), out


def test_bld_build_from_step_refuses_a_kernel_object_that_is_not_the_placements(tree):
    place_manifest(tree)
    (tree / "out" / "undertone_krnl.xo").write_bytes(b"another kernel object")
    code, out, _calls = run(tree, "hw", "100", "out", "--from-step", "vpl.impl.route_design", keep_out=True)
    assert code == 2 and "FROM-STEP-OPTIONS" in out and "is not the placement's" in out


@pytest.mark.parametrize("args, said", [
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
    (["hw", "100", "out", "--synth-jobs", "0"], "OPTION-VALUE"),
    (["hw", "100", "out", "--place-only", "--from-step", "vpl.impl.route_design"], "OPTION-VALUE"),
    (["hw_emu", "100", "out", "--strategy", "Flow_Quick"], "OPTION-HW-ONLY"),
    (["hw_emu", "100", "out", "--floorplan", "none"], "OPTION-HW-ONLY"),
])
def test_bld_build_refuses_each_malformed_option_by_its_name_before_any_tool_runs(tree, args, said):
    (tree / "ref").mkdir(exist_ok=True)
    (tree / "ref" / "routed.dcp").write_bytes(b"x")
    code, out, calls = run(tree, *args)
    assert code == 2 and "REFUSED: %s" % said in out, out
    assert calls == []


# The controls: each option's own lines taken out of a copy of the script, one at a time; its check must fail.
PLANTS = {
    "split": ('      HOOK=(--linkhook.do_first "vpl.impl.place_design,$(pwd)/hw/floorplan_split.tcl")\n', ""),
    "none": ('  case "$FLOORPLAN" in\n', '  case "learn" in\n'),
    "strategy": ('if [ -n "$STRATEGY" ]; then EXTRA+=(--vivado.impl.strategies "$STRATEGY"); fi\n', ""),
    "reference": ('if [ -n "$REFERENCE" ]; then EXTRA+=(--vivado.prop "run.impl_1.INCREMENTAL_CHECKPOINT=$REFERENCE"); fi\n',
                  ""),
    "synth-jobs": ('if [ -n "$SYNTH_JOBS" ]; then EXTRA+=(--vivado.synth.jobs "$SYNTH_JOBS"); fi\n', ""),
    "place-only": ('if [ "$MODE" = place-only ]; then EXTRA+=(--to_step vpl.impl.place_design); fi\n', ""),
}
WATCH_PLANTS = {
    "threshold": ('  if [ -n "$THRESHOLD" ]; then WARGS+=(--threshold "$THRESHOLD"); fi\n', ""),
    "end-after-min": ('  if [ -n "$END_AFTER" ]; then WARGS+=(--end-after-min "$END_AFTER"); fi\n', ""),
    "past-refusal": ('  if [ -n "$PAST" ]; then WARGS+=(--past-refusal); fi\n', ""),
    "judge-only": ('  if [ "$MODE" = place-only ]; then WARGS+=(--judge-only); fi\n', ""),
}


def planted(tree, old, new):
    with open(tree / "hw" / "build.sh", encoding="utf-8") as f:
        text = f.read()
    assert text.count(old) == 1, "the plant %r no longer applies" % old
    with open(tree / "hw" / "build_planted.sh", "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace(old, new))
    return "hw/build_planted.sh"


@pytest.mark.parametrize("name", sorted(PLANTS))
def test_bld_build_control__each_option_taken_out_alone_fails_its_check(tree, name):
    said = checked(tree, name, script=planted(tree, *PLANTS[name]))
    assert said is not None, name


@pytest.mark.parametrize("name", sorted(WATCH_PLANTS))
def test_bld_build_control__each_watch_option_taken_out_alone_fails_its_check(tree, name):
    assert check_watch_arg(tree, name, script=planted(tree, *WATCH_PLANTS[name])) is not None


def test_bld_build_control__the_watch_taken_out_fails_its_check(tree):
    said, _head = check_watch(tree, script=planted(tree, 'if [ -n "$WATCH" ]; then\n  WARGS=', 'if false; then\n  WARGS='))
    assert said is not None


def test_bld_build_control__the_manifest_gaining_an_argument_before_its_end_is_caught(tree):
    """The two-script test's own control: a copy whose manifest call has an argument put before today's last."""
    script = planted(tree, '--started "$STARTED" --platform', '--started "$STARTED" --mode x --platform')
    _c, _o, before = run(tree, "hw", "100", "out", script="hw/build_2ea88d1.sh")
    _c, _o, after = run(tree, "hw", "100", "out", script=script)
    old = [a for n, a in masked(before) if n == "python3"][0]
    new = [a for n, a in masked(after) if n == "python3"][0]
    assert new[:len(old)] != old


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
