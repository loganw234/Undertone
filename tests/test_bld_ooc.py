"""The out-of-context check for a new block, hw/ooc.sh and hw/ooc.tcl, run under a stub Vivado.

hw/ooc.sh runs under the gate's own shell (found as tests/test_bld_build.py finds it), in a tree of its own: a copy
of spec/constants.py, the scripts it runs and the kernel's sources, with a stub `vivado` at the head of PATH that
records what it is given and writes, as the reports, the lead's own out-of-context run of learn under s16x1 at
10 ns (vectors/bld/ooc-*; SYN-learn, SL10), and a `python3` that is this interpreter. EVERY RUN IS DECLARED ONCE in
SCENARIOS and run once, side by side, by the module's fixture; each test reads the runs it names, and each run's own
tree is written `<tree>`. So it holds: the generics read from spec/constants.py's PROFILES, never retyped; the period
from the clock; the sources, given or read from hw/package_kernel.tcl; each refusal by its name; the figures printed
from the reports. ooc.tcl is held as text. What it cannot see: Vivado itself, which the lead runs on the box
(docs/rtl/build.md, section 9), and so whether the synthesis takes the generics and the clock.
"""
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VEC = os.path.join(ROOT, "vectors", "bld")
SOURCES = ["spec/undertone_pkg.sv", "rtl/source/source_mulc.sv", "rtl/source/source.sv", "rtl/inject/inject.sv",
           "rtl/core/core_head.sv", "rtl/core/core.sv", "rtl/learn/learn.sv", "rtl/learn/learn_port.sv",
           "rtl/krnl/undertone_krnl.sv"]

VIVADO = """#!/bin/sh
{ printf '@@ vivado\\n'; for a in "$@"; do printf '%s\\n' "$a"; done; } >> "$REC/calls"
log=; prev=; for a in "$@"; do [ "$prev" = -log ] && log=$a; prev=$a; done
shift 8
name=$1; out=$7
[ -n "$STUB_FAIL" ] || {
  cp "$FIX/ooc-learn_s16x1_t.util.txt" "$out/$name.util.rpt"
  cp "$FIX/ooc-learn_s16x1_t.timing.txt" "$out/$name.timing.rpt"
  printf 'OOC-DONE %s x\\n' "$name" > "$log"
}
"""

PROFILE_LINE = '"s16x1": {"sample_bits": 16, "channels": 1,'
REFUSALS = [
    (["le-arn", "100", "s16x1", "out"], "OOC-MODULE"),
    (["learn", "fast", "s16x1", "out"], "OOC-CLOCK"),
    (["learn", "10", "s16x1", "out"], "OOC-CLOCK"),
    (["learn", "100", "s32x9", "out"], "OOC-PROFILE"),
    (["learn", "100", "s16x1", "out", "--file", "rtl/no/such.sv"], "OOC-NO-FILE"),
    (["learn", "100", "s16x1", "out", "--fast"], "OPTION-UNKNOWN"),
    (["learn", "100", "s16x1", "out", "--clock-port"], "OPTION-VALUE"),
    (["learn", "100", "s16x1", "out", "--clock-port", "a b"], "OPTION-VALUE"),
]
PERIODS = [("100", "10.000"), ("125", "8.000"), ("300", "3.333"), ("93", "10.753")]

# key: (arguments, stub environment, setup)
SCENARIOS = {
    "s16x1": (["learn", "100", "s16x1", "out"], {}, None),
    "s24x3": (["learn", "100", "s24x3", "out"], {}, None),
    "none": (["learn", "100", "none", "out"], {}, None),
    "profile-changed": (["learn", "100", "s16x1", "out"], {}, "profile-changed"),
    "given": (["learn", "100", "s16x1", "out", "--file", "spec/undertone_pkg.sv", "--file", "rtl/learn/learn.sv",
               "--clock-port", "ap_clk"], {}, None),
    "list-dropped": (["learn", "100", "s16x1", "out"], {}, "list-dropped"),
    "no-tree": (["learn", "100", "none", "out"], {}, "no-tree"),
    "fail": (["learn", "100", "s16x1", "out"], {"STUB_FAIL": "1"}, None),
}
for _m, _p in PERIODS:
    SCENARIOS["period-" + _m] = (["learn_port", _m, "none", "out"], {}, None)
for _i, (_a, _s) in enumerate(REFUSALS):
    SCENARIOS["refuse-%d" % _i] = (_a, {}, None)


def the_shell():
    path = shutil.which("bash")
    if path is None or "system32" in path.lower().replace("\\", "/").split("/"):
        pytest.skip("no shell on the PATH but the WSL launcher (%r); hw/ooc.sh's tests need the gate's own" % path)
    return path


def posix(p):
    return str(p).replace("\\", "/")


TREE = re.compile(r"(?:/[^,=\s]*)?/ooctree\d+")


def run_one(shell, base, n, key):
    args, stub_env, setup = SCENARIOS[key]
    t = base / ("ooctree%d" % n)
    for rel in ["spec/constants.py", "hw/ooc.sh", "hw/ooc.tcl", "hw/manifest.py", "hw/judge_place.py",
                "hw/package_kernel.tcl"] + SOURCES:
        (t / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(os.path.join(ROOT, rel), t / rel)
    (t / "BUILD_COMMIT").write_text("0123456789abcdef0123456789abcdef01234567\n", encoding="utf-8")
    if setup == "profile-changed":
        p = t / "spec" / "constants.py"
        text = p.read_text(encoding="utf-8")
        if text.count(PROFILE_LINE) != 1:
            return key, {"error": "the profile's line no longer applies"}
        p.write_text(text.replace(PROFILE_LINE, '"s16x1": {"sample_bits": 20, "channels": 1,'), encoding="utf-8")
    elif setup == "list-dropped":
        p = t / "hw" / "package_kernel.tcl"
        p.write_text(p.read_text(encoding="utf-8").replace("  rtl/learn/learn_port.sv\n", ""), encoding="utf-8")
    elif setup == "no-tree":
        (t / "spec" / "constants.py").unlink()
    rec = base / ("oocrec%d" % n)
    rec.mkdir()
    env = dict(os.environ)
    env.pop("PYTHONDONTWRITEBYTECODE", None)            # what the script asks for, not what the gate's shell has
    env.update(PATH=str(base / "bin") + os.pathsep + env.get("PATH", ""), REC=posix(rec), FIX=posix(VEC))
    env.update(stub_env)
    r = subprocess.run([shell, "hw/ooc.sh", *args], cwd=str(t), env=env, capture_output=True, text=True,
                       timeout=300)
    calls = []
    if (rec / "calls").exists():
        for line in (rec / "calls").read_text(encoding="utf-8").splitlines():
            if line.startswith("@@ "):
                calls.append([])
            else:
                calls[-1].append(TREE.sub("<tree>", line))
    shas = t / "out" / ("%s_%s_%smhz.sources.sha256" % (args[0], args[2], args[1]))
    pyenv = (rec / "pyenv").read_text(encoding="utf-8").split() if (rec / "pyenv").exists() else []
    pycache = sorted(str(p.relative_to(t)) for p in t.rglob("__pycache__"))
    return key, {"code": r.returncode, "out": TREE.sub("<tree>", r.stdout + r.stderr), "calls": calls,
                 "sources_listed": shas.read_text(encoding="utf-8").count("\n") if shas.exists() else None,
                 "pyenv": pyenv, "pycache": pycache}


@pytest.fixture(scope="module")
def ran(tmp_path_factory):
    """Every scenario, each run once, eight at a time."""
    shell = the_shell()
    base = tmp_path_factory.mktemp("ooc")
    b = base / "bin"
    b.mkdir()
    with open(b / "vivado", "w", encoding="utf-8", newline="\n") as f:
        f.write(VIVADO)
    with open(b / "python3", "w", encoding="utf-8", newline="\n") as f:
        f.write("#!/bin/sh\nprintf '%%s\\n' \"${PYTHONDONTWRITEBYTECODE:-unset}\" >> \"$REC/pyenv\"\nexec '%s' \"$@\"\n"
                % posix(sys.executable))
    # Executable for its owner: on Linux the shell will not start a stub without this bit (2026-12-01, a fresh
    # clone failed every test here); Git Bash on Windows runs a file that begins "#!" without it.
    for stub in ("vivado", "python3"):
        os.chmod(b / stub, 0o755)
    with ThreadPoolExecutor(max_workers=8) as pool:
        return dict(pool.map(lambda kv: run_one(shell, base, *kv), enumerate(SCENARIOS)))


def result(ran, key):
    r = ran[key]
    assert "error" not in r, r.get("error")
    return r


def tclargs(call):
    return call[call.index("-tclargs") + 1:]


def test_bld_ooc_hands_vivado_the_module_part_profile_period_port_and_the_kernels_sources(ran):
    r = result(ran, "s16x1")
    assert r["code"] == 0, r["out"]
    assert len(r["calls"]) == 1
    c = r["calls"][0]
    assert c[:7] == ["-mode", "batch", "-nojournal", "-log", "<tree>/out/learn_s16x1_100mhz.log", "-source",
                     "hw/ooc.tcl"]
    assert tclargs(c) == ["learn_s16x1_100mhz", "learn", "xcu50-fsvh2104-2-e", "SAMPLE_BITS=16,CHANNELS=1", "10.000",
                          "clk", "<tree>/out"] + SOURCES


@pytest.mark.parametrize("profile, generics", [("s16x1", "SAMPLE_BITS=16,CHANNELS=1"),
                                               ("s24x3", "SAMPLE_BITS=24,CHANNELS=3"), ("none", "none")])
def test_bld_ooc_reads_each_profile_from_the_definition(ran, profile, generics):
    r = result(ran, profile)
    assert r["code"] == 0 and tclargs(r["calls"][0])[3] == generics, r["out"]


def test_bld_ooc_control__a_profile_changed_in_the_definition_changes_what_vivado_is_given(ran):
    """Read, never retyped: the copy's s16x1 made 20 bits wide reaches Vivado as 20."""
    r = result(ran, "profile-changed")
    assert r["code"] == 0 and tclargs(r["calls"][0])[3] == "SAMPLE_BITS=20,CHANNELS=1"


@pytest.mark.parametrize("mhz, period", PERIODS)
def test_bld_ooc_the_period_is_the_clocks(ran, mhz, period):
    r = result(ran, "period-" + mhz)
    a = tclargs(r["calls"][0])
    assert r["code"] == 0 and a[4] == period and a[0] == "learn_port_none_%smhz" % mhz


def test_bld_ooc_the_sources_and_the_port_given_replace_the_kernels(ran):
    r = result(ran, "given")
    assert r["code"] == 0, r["out"]
    a = tclargs(r["calls"][0])
    assert a[5] == "ap_clk" and a[7:] == ["spec/undertone_pkg.sv", "rtl/learn/learn.sv"]


def test_bld_ooc_control__the_kernels_list_is_the_one_package_kernel_tcl_holds(ran):
    r = result(ran, "list-dropped")
    assert r["code"] == 0 and tclargs(r["calls"][0])[7:] == [s for s in SOURCES if s != "rtl/learn/learn_port.sv"]


def test_bld_ooc_prints_the_reports_figures_and_its_result_line(ran):
    """The lead's run of SL10: 19,668 LUTs, 3,814 as memory, 26,557 registers, 12 DSP slices, WNS +5.747 ns."""
    r = result(ran, "s16x1")
    for line in ("ooc_clb_luts: 19668", "ooc_lut_as_memory: 3814", "ooc_clb_registers: 26557", "ooc_dsps: 12",
                 "ooc_uram: 0", "ooc_block_ram_tile: 0", "ooc_wns_ns: 5.747", "ooc_failing_endpoints: 0",
                 "ooc_total_endpoints: 79706"):
        assert line in r["out"], line
    found = [l for l in r["out"].splitlines() if l.startswith("OOC-RESULT ")]
    assert len(found) == 1
    assert "module=learn profile=s16x1 generics=SAMPLE_BITS=16,CHANNELS=1 clock_mhz=100 period_ns=10.000 port=clk" \
           " commit=0123456789abcdef0123456789abcdef01234567 sources_sha256=" in found[0]
    assert r["sources_listed"] == 9


@pytest.mark.parametrize("n", range(len(REFUSALS)), ids=["%s-%d" % (s, i) for i, (_a, s) in enumerate(REFUSALS)])
def test_bld_ooc_refuses_by_name_before_vivado_runs(ran, n):
    r = result(ran, "refuse-%d" % n)
    assert r["code"] == 2 and "REFUSED: %s" % REFUSALS[n][1] in r["out"] and r["calls"] == [], r["out"]


def test_bld_ooc_its_python_writes_no_bytecode_into_the_tree(ran):
    """The profile is read by importing spec/constants.py, and the reports by hw/manifest.py, which imports
    hw/judge_place.py: each would leave a __pycache__ in the tree the manifest hashes. Neither does."""
    r = result(ran, "s16x1")
    assert len(r["pyenv"]) == 2 and all(v == "1" for v in r["pyenv"]), r["pyenv"]
    assert r["pycache"] == []


def test_bld_ooc_refuses_outside_a_trees_root(ran):
    r = result(ran, "no-tree")
    assert r["code"] == 2 and "REFUSED: OOC-NO-TREE" in r["out"] and r["calls"] == [], r["out"]


def test_bld_ooc_a_synthesis_that_prints_no_done_line_is_refused(ran):
    r = result(ran, "fail")
    assert r["code"] == 1 and "REFUSED: OOC-FAILED" in r["out"] and len(r["calls"]) == 1


def test_bld_ooc_the_tcl_constrains_the_one_clock_before_synthesis_and_stops_by_name():
    with open(os.path.join(ROOT, "hw", "ooc.tcl"), encoding="utf-8") as f:
        text = f.read()
    lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    order = ["set_param general.maxThreads 4", "foreach f [lrange $argv 7 end] { read_verilog -sv $f }",
             'puts $fh "create_clock -period $period -name clk \\[get_ports $port\\]"', "read_xdc $xdc",
             "synth_design -top $top -part $part -mode out_of_context {*}$g",
             "if {[llength [get_ports -quiet $port]] != 1} {", "if {[llength [get_clocks -quiet clk]] != 1} {",
             "report_utilization -file [file join $out ${name}.util.rpt]",
             "report_timing_summary -max_paths 20 -file [file join $out ${name}.timing.rpt]",
             'puts "OOC-DONE $name $top $part $gens $period $port"']
    at = [lines.index(l) if l in lines else -1 for l in order]
    assert -1 not in at and at == sorted(at), list(zip(order, at))
    stops = [lines[i + 1] for i, l in enumerate(lines) if l.startswith("if {") and lines[i + 1].startswith("error")]
    assert [re.match(r'error "([A-Z-]+):', s).group(1) for s in stops] == ["OOC-NO-CLOCK-PORT", "OOC-NO-CLOCK"]
    names = [int(m) for m in re.findall(r"lindex \$argv (\d+)", text)]
    assert names == list(range(7))
