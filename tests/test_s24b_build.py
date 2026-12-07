"""hw/build.sh's --profile, run under stubs (parcel S24B, round 9; docs/rtl/s24b.md).

As tests/test_bld_build.py does: the script runs under the gate's own shell (`shutil.which`, the one form the tree's
guard spares; skipped by name if that is System32's WSL launcher), in a tree of its own in a temporary folder, with
a bin/ of stubs at the head of PATH that each append their name and arguments to one record. The stubs are this
file's own:
  vivado        writes the .xo (unless STUB_NO_XO) and prints, as the packaging log, the echo of the script's
                HDLPARAM print and eleven HDLPARAM lines: round 8's values (its package.log, lines 122 to 132), with
                SAMPLE_BITS and CHANNELS the third argument's when there is one (unless STUB_HDL_DEFAULTS: then
                16 and 1, a packaging that did not take the profile); STUB_HDL_SUFFIX is appended to SAMPLE_BITS's
                value, STUB_HDL_TWICE prints SAMPLE_BITS's line twice
  v++           writes the image unless stopped after placement
  emconfigutil  nothing
  python3       hands `-c ...` and `hw/manifest.py write ... --no-image` to this interpreter, so that the profile is
                read from the definition's own spec/constants.py and a placement's manifest is the real writer's;
                anything else (the full link's manifest, which would ask xclbinutil) it records and does not run
Every run is declared once in SCENARIOS and run once, side by side; each run's own tree is written `<tree>`.

What it holds: the default build and `--profile s16x1` hand vivado two arguments and nothing more, and every tool
what each other hands it; `--profile s24x3` differs from the default in vivado's third argument (the definition's
values, read as hw/ooc.sh reads them), in impl_options' " profile=s24x3" and in the manifest's profile, and in
nothing else; a packaging that does not carry the profile's values once each, as whole lines, is refused
PACKAGE-PROFILE before v++; the manifest's call names the profile, last but --no-image; a placement's manifest,
written by the real writer, names the profile and the packaging's values; a --from-step across profiles is refused;
each malformed --profile is refused by name before any tool runs. Each condition, taken out of a copy of the script
alone, fails the check meant for it (the controls). tests/test_bld_build.py, unchanged, holds the rest: that the
default build is 2ea88d1's but for the split's names and the manifest's arguments added at its end.
What it cannot see: Vivado and v++ themselves (the lead's probe of 2026-12-07 showed Vivado takes the values:
docs/rtl/s24b.md); the box's shell.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "spec"))
import constants  # noqa: E402  the definition's profiles, never retyped

HW_FILES = ("build.sh", "floorplan_learn.tcl", "floorplan_split.tcl", "package_kernel.tcl", "link.cfg", "manifest.py",
            "judge_place.py")
PART = "xcu50-fsvh2104-2-e"
IMPL_DEFAULT = "clock=100 floorplan=split strategy=default reference=none synth_jobs=default"
VIVADO_DEFAULT = ["-mode", "batch", "-nolog", "-nojournal", "-source", "hw/package_kernel.tcl", "-tclargs", PART,
                  "<tree>/out"]
# Round 8's packaging printed these nine after SAMPLE_BITS and CHANNELS (its package.log, lines 124 to 132).
NINE = ("B_FILTERS = 4", "B_TAPS = 128", "B_ROWS = 4", "B_POOL = 65536", "B_SCORE_SHIFT = 31", "B_HIDDEN = 12",
        "B_HIDDEN_SHIFT = 31", "RECORD_QUEUE = 512", "REPLAY_QUEUE = 64")


def generics(profile):
    p = constants.PROFILES[profile]
    return "SAMPLE_BITS=%d,CHANNELS=%d" % (p["sample_bits"], p["channels"])


STUB_HEAD = "#!/bin/sh\n{ printf '@@ %s\\n' '{name}'; for a in \"$@\"; do printf '%s\\n' \"$a\"; done; } >> \"$REC/calls\"\n"
STUBS = {
    "vivado": "part=; out=; gen=; seen=\n"
              "for a in \"$@\"; do if [ -n \"$seen\" ]; then if [ -z \"$part\" ]; then part=$a; elif [ -z \"$out\" ];"
              " then out=$a; else gen=$a; fi; fi; [ \"$a\" = -tclargs ] && seen=1; done\n"
              "[ -n \"$STUB_NO_XO\" ] || : > \"$out/undertone_krnl.xo\"\n"
              "sb=16; ch=1\n"
              "if [ -n \"$gen\" ] && [ -z \"$STUB_HDL_DEFAULTS\" ]; then sb=${gen#SAMPLE_BITS=}; sb=${sb%%,*};"
              " ch=${gen##*CHANNELS=}; fi\n"
              "echo '#   puts \"HDLPARAM: [get_property NAME $hp] = [get_property value $hp]\"'\n"
              "echo \"HDLPARAM: SAMPLE_BITS = $sb$STUB_HDL_SUFFIX\"\n"
              "[ -z \"$STUB_HDL_TWICE\" ] || echo \"HDLPARAM: SAMPLE_BITS = $sb\"\n"
              "echo \"HDLPARAM: CHANNELS = $ch\"\n"
              + "".join("echo 'HDLPARAM: %s'\n" % x for x in NINE),
    "v++": "o=; prev=; place=\nfor a in \"$@\"; do [ \"$prev\" = -o ] && o=$a; [ \"$a\" = --to_step ] && place=1; prev=$a; done\n"
           "[ -n \"$place\" ] || : > \"$o\"\n",
    "emconfigutil": "",
    "python3": "case \"$1\" in\n"
               "  -c) exec \"$REAL_PY\" \"$@\";;\n"
               "  hw/manifest.py) for a in \"$@\"; do [ \"$a\" = --no-image ] && exec \"$REAL_PY\" \"$@\"; done;;\n"
               "esac\n"
               "exit 0\n",
}

ROUTE = ["--from-step", "vpl.impl.route_design"]
PLANTS = {
    # the default's packaging handed the generics too (control 3a)
    "generics-always": ('if [ "$PROFILE" != s16x1 ] && [ "$MODE" != from-step ]; then\n  GENERICS=',
                        'if [ "$MODE" != from-step ]; then\n  GENERICS='),
    # the HDLPARAM check's refusal taken out (control 1a)
    "no-hdl-check": ('  if [ "$n" != 1 ]; then\n', '  if false; then\n'),
    # the HDLPARAM check matching a part of a line, not a whole line
    "hdl-not-whole-line": ('n=$(grep -cxF "HDLPARAM:', 'n=$(grep -cF "HDLPARAM:'),
    # the profile kept out of impl_options (control 8)
    "impl-no-profile": ('if [ "$PROFILE" != s16x1 ]; then IMPL_OPTS="$IMPL_OPTS profile=$PROFILE"; fi\n', ""),
    # the manifest's call without the profile (control 10)
    "no-manifest-profile": (' --vpp-exit "$WRC" --profile "$PROFILE")', ' --vpp-exit "$WRC")'),
    # the profile's values not handed to the packaging
    "no-third": ('if [ -n "$GENERICS" ]; then PKG+=("$GENERICS"); fi\n', ""),
    # a malformed --profile let through
    "no-profile-case": ('case "$PROFILE" in s16x1|s24x3) ;;', 'case "$PROFILE" in *) ;;'),
}


def hw(*opts, target="hw"):
    return [target, "100", "out"] + list(opts)


S24 = ["--profile", "s24x3"]
# key: (arguments, script: "new" or a plant's name, stub environment, setup)
SCENARIOS = {
    "default": (hw(), "new", {}, None),
    "s16x1": (hw("--profile", "s16x1"), "new", {}, None),
    "s24x3": (hw(*S24), "new", {}, None),
    "default-place": (hw("--place-only"), "new", {}, None),
    "s24x3-place": (hw(*S24, "--place-only"), "new", {}, None),
    "s24x3-hdl16": (hw(*S24), "new", {"STUB_HDL_DEFAULTS": "1"}, None),
    "s24x3-hdl240": (hw(*S24), "new", {"STUB_HDL_SUFFIX": "0"}, None),
    "s24x3-hdl-twice": (hw(*S24), "new", {"STUB_HDL_TWICE": "1"}, None),
    "s24x3-no-xo": (hw(*S24), "new", {"STUB_NO_XO": "1"}, None),
    "s24x3-unread": (hw(*S24), "new", {}, "no-s24x3"),
    "fs-s24x3-on-s24x3": (hw(*S24, *ROUTE), "new", {}, "placed-s24x3"),
    "fs-default-on-s24x3": (hw(*ROUTE), "new", {}, "placed-s24x3"),
    "fs-s24x3-on-default": (hw(*S24, *ROUTE), "new", {}, "placed-default"),
    "refuse-value": (hw("--profile", "s32x2"), "new", {}, None),
    "refuse-empty": (hw("--profile"), "new", {}, None),
    "refuse-emu": (hw(*S24, target="hw_emu"), "new", {}, None),
    "plant-generics-always": (hw(), "generics-always", {}, None),
    "plant-no-hdl-check": (hw(*S24), "no-hdl-check", {"STUB_HDL_DEFAULTS": "1"}, None),
    "plant-hdl-not-whole-line": (hw(*S24), "hdl-not-whole-line", {"STUB_HDL_SUFFIX": "0"}, None),
    "plant-impl-no-profile": (hw(*S24, *ROUTE), "impl-no-profile", {}, "placed-default"),
    "plant-no-manifest-profile": (hw(*S24), "no-manifest-profile", {}, None),
    "plant-no-third": (hw(*S24), "no-third", {}, None),
    "plant-no-profile-case": (hw("--profile", "s32x2"), "no-profile-case", {}, None),
}


def the_shell():
    path = shutil.which("bash")
    if path is None or "system32" in path.lower().replace("\\", "/").split("/"):
        pytest.skip("no shell on the PATH but the WSL launcher (%r); hw/build.sh's tests need the gate's own" % path)
    return path


def posix(p):
    return str(p).replace("\\", "/")


def place_manifest(t, impl):
    out = t / "out"
    out.mkdir(exist_ok=True)
    xo = out / "undertone_krnl.xo"
    xo.write_bytes(b"the placed run's kernel object")
    (out / "undertone_hw.place.manifest.txt").write_text(
        "artifact: none\nimpl_options: %s\nxo_sha256: %s\njudge_verdict: PASS\n" % (
            impl, hashlib.sha256(xo.read_bytes()).hexdigest()), encoding="utf-8")


def make_tree(base, n, script, setup):
    t = base / ("s24tree%d" % n)
    (t / "hw").mkdir(parents=True)
    (t / "spec").mkdir()
    (t / "rtl").mkdir()
    for name in HW_FILES:
        shutil.copyfile(os.path.join(ROOT, "hw", name), t / "hw" / name)
    shutil.copyfile(os.path.join(ROOT, "spec", "constants.py"), t / "spec" / "constants.py")
    (t / "BUILD_COMMIT").write_text("0123456789abcdef0123456789abcdef01234567\n", encoding="utf-8")
    path = "hw/build.sh"
    if script != "new":
        old, new = PLANTS[script]
        with open(t / "hw" / "build.sh", encoding="utf-8") as f:
            text = f.read()
        if text.count(old) != 1:
            return t, None, "the plant %r no longer applies" % script
        with open(t / "hw" / "build_planted.sh", "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace(old, new))
        path = "hw/build_planted.sh"
    if setup == "placed-s24x3":
        place_manifest(t, IMPL_DEFAULT + " profile=s24x3")
    elif setup == "placed-default":
        place_manifest(t, IMPL_DEFAULT)
    elif setup == "no-s24x3":
        with open(t / "spec" / "constants.py", encoding="utf-8") as f:
            text = f.read()
        line = [x for x in text.splitlines(True) if x.lstrip().startswith('"s24x3":')]
        assert len(line) == 1, "the definition's s24x3 line is not one line"
        with open(t / "spec" / "constants.py", "w", encoding="utf-8", newline="\n") as f:
            f.write(text.replace(line[0], ""))
    return t, path, None


TREE = re.compile(r"(?:/[^,=\s]*)?/s24tree\d+")


def normal(text):
    return TREE.sub("<tree>", text.replace("\\", "/"))


def run_one(shell, base, n, key):
    args, script, stub_env, setup = SCENARIOS[key]
    t, path, error = make_tree(base, n, script, setup)
    if error:
        return key, {"error": error}
    rec = base / ("s24rec%d" % n)
    rec.mkdir()
    env = dict(os.environ)
    env.pop("PYTHONDONTWRITEBYTECODE", None)
    env["PATH"] = str(base / "bin") + os.pathsep + env.get("PATH", "")
    env["REC"] = posix(rec)
    env["REAL_PY"] = posix(sys.executable)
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
    place = t / "out" / "undertone_hw.place.manifest.txt"
    fields = {}
    if place.exists() and setup is None:
        with open(place, encoding="utf-8") as f:
            for line in f.read().splitlines():
                k, _s, v = line.partition(": ")
                fields.setdefault(k, normal(v))
    bytecode = [p for p in ("hw/__pycache__", "spec/__pycache__") if (t / p).exists()]
    return key, {"code": r.returncode, "out": normal(r.stdout + r.stderr), "calls": calls, "files": sorted(files),
                 "place": fields, "bytecode": bytecode}


@pytest.fixture(scope="module")
def ran(tmp_path_factory):
    shell = the_shell()
    base = tmp_path_factory.mktemp("s24b")
    (base / "platforms" / "xilinx_u50_gen3x16_xdma_5_202210_1").mkdir(parents=True)
    (base / "bin").mkdir()
    for name, body in STUBS.items():
        with open(base / "bin" / name, "w", encoding="utf-8", newline="\n") as f:
            f.write(STUB_HEAD.replace("{name}", name) + body)
        os.chmod(base / "bin" / name, 0o755)     # Linux starts no script without it (CLAUDE.md, trap 32)
    with ThreadPoolExecutor(max_workers=8) as pool:
        return dict(pool.map(lambda kv: run_one(shell, base, *kv), enumerate(SCENARIOS)))


def result(ran, key):
    r = ran[key]
    assert "error" not in r, r["error"]
    return r


def tool(calls, name):
    return [a for n, a in calls if n == name]


def masked(calls):
    """The records with --started's value put aside and the python3 that reads the profile (`-c`) left out."""
    out = []
    for name, a in calls:
        if name == "python3" and a[:1] == ["-c"]:
            continue
        a = list(a)
        if "--started" in a:
            a[a.index("--started") + 1] = "<started>"
        out.append((name, a))
    return out


def manifest_call(calls):
    m = [a for n, a in calls if n == "python3" and a[:1] == ["hw/manifest.py"]]
    assert len(m) == 1, calls
    a = m[0]
    return {a[i][2:]: a[i + 1] for i in range(len(a)) if a[i].startswith("--") and i + 1 < len(a)
            and not a[i + 1].startswith("--")}, a


# ---- the checks: each returns None when the run did what it is for, else what it did ----

def check_default_two_arguments(r):
    """The packaging is handed two arguments and nothing more, and the manifest is told s16x1, its last argument."""
    if r["code"] != 0:
        return "exit %d: %s" % (r["code"], r["out"])
    viv = tool(r["calls"], "vivado")
    if viv != [VIVADO_DEFAULT]:
        return "vivado is given %r" % viv
    m, a = manifest_call(r["calls"])
    if a[-2:] != ["--profile", "s16x1"]:
        return "the manifest's call ends %r" % a[-2:]
    if m.get("impl-options") != IMPL_DEFAULT:
        return "impl_options are %r" % m.get("impl-options")
    return None


def check_s24x3(r):
    """vivado's third argument is the definition's s24x3; impl_options gain the profile; the manifest is told it."""
    if r["code"] != 0:
        return "exit %d: %s" % (r["code"], r["out"])
    viv = tool(r["calls"], "vivado")
    if viv != [VIVADO_DEFAULT + [generics("s24x3")]]:
        return "vivado is given %r" % viv
    m, a = manifest_call(r["calls"])
    if a[-2:] != ["--profile", "s24x3"]:
        return "the manifest's call ends %r" % a[-2:]
    if m.get("impl-options") != IMPL_DEFAULT + " profile=s24x3":
        return "impl_options are %r" % m.get("impl-options")
    return None


def check_refused_before_vpp(r, name):
    if r["code"] != 1 or ("REFUSED: %s" % name) not in r["out"]:
        return "exit %d, not refused %s: %s" % (r["code"], name, r["out"])
    if tool(r["calls"], "v++"):
        return "v++ was called"
    return None


def check_refused_by_name(r, name, code=2):
    """Refused by name; with code 2, before any tool runs (the profile's own python3 aside, when named)."""
    if r["code"] != code or ("REFUSED: %s" % name) not in r["out"]:
        return "exit %d, not refused %s: %s" % (r["code"], name, r["out"])
    others = [n for n, a in r["calls"] if not (n == "python3" and a[:1] == ["-c"])]
    return "a tool ran: %r" % others if others else None


def test_s24b_build_the_default_hands_the_packaging_two_arguments_and_the_manifest_s16x1(ran):
    assert check_default_two_arguments(result(ran, "default")) is None


def test_s24b_build_profile_s16x1_given_is_the_default_to_every_tool_and_file(ran):
    """--profile s16x1 given: every tool's arguments and every file are the default run's; only the options line is
    printed, as for any option given."""
    d, s = result(ran, "default"), result(ran, "s16x1")
    assert check_default_two_arguments(s) is None
    assert masked(s["calls"]) == masked(d["calls"])
    assert s["files"] == d["files"]
    assert not [x for x in d["calls"] if x[0] == "python3" and x[1][:1] == ["-c"]]   # the default reads nothing
    assert "== options: --profile; to v++: nothing more" in s["out"]


def test_s24b_build_s24x3_differs_from_the_default_in_its_three_places_and_nothing_else(ran):
    """vivado's third argument, impl_options' " profile=s24x3" and the manifest's profile; every other argument of
    every tool, and every file, is the default run's."""
    d, s = result(ran, "default"), result(ran, "s24x3")
    assert check_s24x3(s) is None
    assert "HDLPARAM: SAMPLE_BITS = 24" in s["out"] and "HDLPARAM: CHANNELS = 3" in s["out"]

    def back(calls):
        out = []
        for name, a in masked(calls):
            a = list(a)
            if name == "vivado" and a[-1] == generics("s24x3"):
                a = a[:-1]
            if name == "python3":
                a = [x.replace(" profile=s24x3", "") for x in a]
                a = ["s16x1" if x == "s24x3" and i and a[i - 1] == "--profile" else x for i, x in enumerate(a)]
            out.append((name, a))
        return out

    assert masked(s["calls"]) != masked(d["calls"])
    assert back(s["calls"]) == masked(d["calls"])
    assert s["files"] == d["files"]


def test_s24b_build_reads_the_profile_as_hw_ooc_sh_does_never_retyped(ran):
    """The profile's values are read by the same Python line as hw/ooc.sh's, from spec/constants.py, once."""
    s = result(ran, "s24x3")
    reads = [a for n, a in s["calls"] if n == "python3" and a[:1] == ["-c"]]
    assert len(reads) == 1 and reads[0][-1] == "s24x3", reads
    with open(os.path.join(ROOT, "hw", "ooc.sh"), encoding="utf-8") as f:
        ooc = f.read()
    assert reads[0][1] in ooc, "the line is not hw/ooc.sh's"
    with open(os.path.join(ROOT, "hw", "build.sh"), encoding="utf-8") as f:
        code = [x for x in f.read().splitlines() if not x.lstrip().startswith("#")]   # its header names them
    assert not [x for x in code if re.search(r"SAMPLE_BITS=2\d|CHANNELS=3", x)], "build.sh writes a profile's value"


@pytest.mark.parametrize("key, name", [("s24x3-hdl16", "PACKAGE-PROFILE"), ("s24x3-hdl240", "PACKAGE-PROFILE"),
                                       ("s24x3-hdl-twice", "PACKAGE-PROFILE"), ("s24x3-no-xo", "PACKAGE-FAILED")])
def test_s24b_build_a_packaging_without_the_profile_once_as_whole_lines_is_refused_before_v_plus_plus(ran, key, name):
    """Control 1a: an s24x3 build whose packaging carries s16x1's values; and one whose SAMPLE_BITS line is 240 (a
    part of a line is not the line), and one that prints it twice; each refused PACKAGE-PROFILE, and no v++.
    An .xo not written is PACKAGE-FAILED, as before (the box's probe: Vivado's stop leaves no .xo)."""
    assert check_refused_before_vpp(result(ran, key), name) is None


def test_s24b_build_a_placements_manifest_names_the_profile_and_the_packagings_values(ran):
    """The real writer (hw/manifest.py write ... --no-image), run by the build: profile, hdl_params, and no instance
    here (no link ran), so instance_files none and instance_params unread."""
    for key, profile in (("s24x3-place", "s24x3"), ("default-place", "s16x1")):
        r = result(ran, key)
        assert r["code"] == 0, r["out"]
        p = constants.PROFILES[profile]
        f = r["place"]
        assert f.get("profile") == profile, f
        assert f.get("hdl_params") == "SAMPLE_BITS=%d CHANNELS=%d %s" % (
            p["sample_bits"], p["channels"], " ".join(x.replace(" = ", "=") for x in NINE)), f
        assert f.get("instance_files") == "none" and f.get("instance_params") == "unread", f
        assert f.get("impl_options") == IMPL_DEFAULT + ("" if profile == "s16x1" else " profile=s24x3"), f
        assert r["bytecode"] == [], r["bytecode"]


def test_s24b_build_from_step_carries_on_only_a_placement_of_its_own_profile(ran):
    """Control 8: an s24x3 placement carried on as s24x3 reaches v++; carried on with no --profile, or a default
    placement carried on as s24x3, is refused FROM-STEP-OPTIONS before v++."""
    ok = result(ran, "fs-s24x3-on-s24x3")
    assert ok["code"] == 0 and tool(ok["calls"], "v++") and not tool(ok["calls"], "vivado"), ok["out"]
    for key in ("fs-default-on-s24x3", "fs-s24x3-on-default"):
        assert check_refused_by_name(result(ran, key), "FROM-STEP-OPTIONS") is None, key


@pytest.mark.parametrize("key, name", [("refuse-value", "OPTION-VALUE"), ("refuse-empty", "OPTION-VALUE"),
                                       ("refuse-emu", "OPTION-HW-ONLY")])
def test_s24b_build_refuses_a_malformed_profile_by_its_name_before_any_tool_runs(ran, key, name):
    assert check_refused_by_name(result(ran, key), name) is None


def test_s24b_build_a_profile_the_definition_does_not_give_is_refused_by_name(ran):
    """A tree whose spec/constants.py has no s24x3: PROFILE-UNREAD, and no tool but the reader ran."""
    assert check_refused_by_name(result(ran, "s24x3-unread"), "PROFILE-UNREAD") is None


# ---- the controls: each condition of the script's, taken out of a copy alone, fails the check meant for it ----

def test_s24b_build_control__the_default_handed_the_generics_fails_the_two_arguments_check(ran):
    """Control 3a: a copy whose default reads the profile and hands vivado a third argument."""
    said = check_default_two_arguments(result(ran, "plant-generics-always"))
    assert said == "vivado is given %r" % [VIVADO_DEFAULT + [generics("s16x1")]], said


def test_s24b_build_control__the_hdlparam_check_taken_out_lets_an_s16x1_packaging_through(ran):
    said = check_refused_before_vpp(result(ran, "plant-no-hdl-check"), "PACKAGE-PROFILE")
    assert said is not None and said.startswith("exit 0, not refused PACKAGE-PROFILE"), said


def test_s24b_build_control__the_hdlparam_check_on_a_part_of_a_line_lets_240_through(ran):
    said = check_refused_before_vpp(result(ran, "plant-hdl-not-whole-line"), "PACKAGE-PROFILE")
    assert said is not None and said.startswith("exit 0, not refused PACKAGE-PROFILE"), said


def test_s24b_build_control__impl_options_without_the_profile_carries_an_s16x1_placement_on_as_s24x3(ran):
    """Control 8's plant: impl_options without the profile; a default placement carried on under --profile s24x3
    then reaches v++."""
    said = check_refused_by_name(result(ran, "plant-impl-no-profile"), "FROM-STEP-OPTIONS")
    assert said is not None and said.startswith("exit 0, not refused FROM-STEP-OPTIONS"), said


def test_s24b_build_control__the_manifest_not_told_the_profile_fails_the_s24x3_check(ran):
    assert check_s24x3(result(ran, "plant-no-manifest-profile")) == "the manifest's call ends %r" % (
        ["--vpp-exit", "0"])


def test_s24b_build_control__the_third_argument_not_handed_fails_the_s24x3_check(ran):
    """Vivado given two arguments under s24x3 packages s16x1 (the stub, as the box's probe showed of the default);
    the build's own HDLPARAM check then stops it, and the s24x3 check fails on that exit."""
    r = result(ran, "plant-no-third")
    said = check_s24x3(r)
    assert said is not None and said.startswith("exit 1: ") and "REFUSED: PACKAGE-PROFILE" in said, said
    assert tool(r["calls"], "vivado") == [VIVADO_DEFAULT] and not tool(r["calls"], "v++")


def test_s24b_build_control__a_malformed_profile_let_through_is_not_refused_option_value(ran):
    """The profile's case taken out: --profile s32x2 is then not refused OPTION-VALUE; the definition's reader is a
    second stop, PROFILE-UNREAD, and no tool but the reader runs."""
    r = result(ran, "plant-no-profile-case")
    said = check_refused_by_name(r, "OPTION-VALUE")
    assert said is not None and said.startswith("exit 2, not refused OPTION-VALUE"), said
    assert check_refused_by_name(r, "PROFILE-UNREAD") is None
