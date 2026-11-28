"""The build's manifest tool, hw/manifest.py, as far as it can be held without an image or a tool.

The manifest's readers are plain Python over the text the tools print. These tests hold them on excerpts:
`xclbinutil --info`'s "Scalable Clocks" as it printed on 2026-11-25 for round 3's third link, the card day's
image, and for the sweep's link asked at 150 MHz, each whole down to "System Clocks" and cut there; and a routed
timing summary's two tables in the form Vivado 2022.2 prints them, written here from the
sibling project's reader of the same reports. And the check: an image and a manifest that agree are accepted, and
a manifest with its hash or its clock changed is refused by name.

What they cannot see: a real routed timing summary or utilisation report of this project's own (none exists before
the first build; the build's own record says what the readers made of them), and `xclbinutil` itself, which the
check runs on the machine that has it. The check's control, on a real image, is `hw/manifest.py control`, run where
the image is; the round's ledger records each run.
"""
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
import manifest  # noqa: E402

# The third link's image, built at 100 MHz: its kernel runs at 100, and KERNEL_CLK, another clock, is 500.
INFO = """Scalable Clocks
---------------
   Name:      hbm_aclk
   Index:     0
   Type:      SYSTEM
   Frequency: 450 MHz

   Name:      KERNEL_CLK
   Index:     1
   Type:      KERNEL
   Frequency: 500 MHz

   Name:      DATA_CLK
   Index:     2
   Type:      DATA
   Frequency: 100 MHz

System Clocks
"""

# The sweep's link asked at 150 MHz, which v++ lowered: "Requested Freq: 150 MHz", "Achieved Freq: 127.4 MHz".
INFO_F150 = """Scalable Clocks
---------------
   Name:      hbm_aclk
   Index:     0
   Type:      SYSTEM
   Frequency: 433 MHz

   Name:      KERNEL_CLK
   Index:     1
   Type:      KERNEL
   Frequency: 500 MHz

   Name:      DATA_CLK
   Index:     2
   Type:      DATA
   Frequency: 127 MHz

System Clocks
"""

# The reader as it was until 2026-11-25: the scalable clock named KERNEL_CLK.
KERNEL_CLK_READER = r"Name:\s+KERNEL_CLK\s*\n\s*Index:\s+\d+\s*\n\s*Type:\s+KERNEL\s*\n\s*Frequency:\s+(\d+)\s+MHz"

TIMING = """------------------------------------------------------------------------------------------------
| Design Timing Summary
| ---------------------
------------------------------------------------------------------------------------------------

    WNS(ns)      TNS(ns)  TNS Failing Endpoints  TNS Total Endpoints      WHS(ns)
    -------      -------  ---------------------  -------------------      -------
      0.123        0.000                      0               512000        0.010


------------------------------------------------------------------------------------------------
| Intra Clock Table
| -----------------
------------------------------------------------------------------------------------------------

Clock                       WNS(ns)      TNS(ns)  TNS Failing Endpoints  TNS Total Endpoints
-----                       -------      -------  ---------------------  -------------------
clk_kernel_00_unbuffered_net   1.234        0.000                      0               300000
hbm_aclk                      -0.002       -0.004                      2                 9000


------------------------------------------------------------------------------------------------
| Inter Clock Table
| -----------------
------------------------------------------------------------------------------------------------
clk_a  clk_b  -1.000  -1.000  1  1
"""


def the_kernel_clock_is_read():
    assert manifest.kernel_clock_mhz(INFO) == 100                  # the card day's image
    assert manifest.kernel_clock_mhz(INFO_F150) == 127             # an image whose clock v++ lowered
    assert manifest.kernel_clock_mhz(INFO.replace("Frequency: 100 MHz\n\nSystem", "Frequency: 135 MHz\n\nSystem")) == 135
    assert manifest.kernel_clock_mhz(INFO.replace("DATA_CLK", "OTHER_CLK")) is None
    assert manifest.kernel_clock_mhz(INFO + INFO) is None          # two answers is no answer


def test_build_manifest_reads_the_kernel_clock_an_image_carries():
    the_kernel_clock_is_read()


def test_build_manifest_control__the_reader_of_KERNEL_CLK_is_caught(monkeypatch):
    """The defect of 2026-11-24, planted: a reader of the scalable clock named KERNEL_CLK. The test above must fail on
    it, and it reads 500 from both images, as it wrote into the third link's manifest."""
    monkeypatch.setattr(manifest, "SCALABLE", re.compile(KERNEL_CLK_READER))
    with pytest.raises(AssertionError):
        the_kernel_clock_is_read()
    assert manifest.kernel_clock_mhz(INFO) == 500
    assert manifest.kernel_clock_mhz(INFO_F150) == 500


def test_build_manifest_reads_the_designs_slack_and_every_clocks_row_and_no_other_table():
    assert manifest.design_wns(TIMING) == "0.123"
    rows = manifest.intra_clock_rows(TIMING)
    assert rows == ["clk_kernel_00_unbuffered_net 1.234 0.000 0 300000", "hbm_aclk -0.002 -0.004 2 9000"]
    assert manifest.design_wns("no table here") is None


def test_build_manifest_names_the_kernel_in_a_utilisation_report():
    text = "| Name | LUT | DSP |\n| undertone_krnl_1 | 12345 | 724 |\n| other | 1 | 0 |\n"
    assert manifest.kernel_util_rows(text, "undertone_krnl") == ["| undertone_krnl_1 | 12345 | 724 |"]


def test_build_manifest_check_accepts_agreement_and_refuses_a_changed_hash_or_clock_by_name(tmp_path):
    image = tmp_path / "undertone_hw.xclbin"
    image.write_bytes(b"not an image, but bytes with a hash")
    good = tmp_path / "good.txt"
    good.write_text("sha256: %s\nkernel_clock_mhz: 100\n" % manifest.sha256_file(str(image)), encoding="utf-8")
    assert manifest.check(str(image), str(good), info=INFO) is None
    bad_hash = tmp_path / "hash.txt"
    bad_hash.write_text("sha256: %s\nkernel_clock_mhz: 100\n" % ("0" * 64), encoding="utf-8")
    assert manifest.check(str(image), str(bad_hash), info=INFO).startswith("MANIFEST-HASH:")
    bad_clock = tmp_path / "clock.txt"
    bad_clock.write_text("sha256: %s\nkernel_clock_mhz: 101\n" % manifest.sha256_file(str(image)), encoding="utf-8")
    assert manifest.check(str(image), str(bad_clock), info=INFO).startswith("MANIFEST-CLOCK:")
    assert manifest.check(str(image), str(good), info="no clock here").startswith("MANIFEST-CLOCK:")


def test_build_manifest_tree_hash_moves_with_one_byte_of_rtl_hw_or_spec(tmp_path):
    for top in ("rtl", "hw", "spec"):
        (tmp_path / top).mkdir()
        (tmp_path / top / "a.txt").write_text("x\n", encoding="utf-8")
    first = manifest.tree_hash(str(tmp_path))
    assert first == manifest.tree_hash(str(tmp_path))
    for top in ("rtl", "hw", "spec"):
        (tmp_path / top / "a.txt").write_text("y\n", encoding="utf-8")
        assert manifest.tree_hash(str(tmp_path)) != first
        (tmp_path / top / "a.txt").write_text("x\n", encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "b.txt").write_text("z\n", encoding="utf-8")
    assert manifest.tree_hash(str(tmp_path)) == first             # only rtl/, hw/ and spec/


def test_build_manifest_tree_hash_leaves_out_pythons_bytecode(tmp_path):
    """The box, 2026-11-28: running the watcher wrote hw/__pycache__/judge_place.cpython-312.pyc into the tree, and
    the manifest's tree_sha256 took it in. A tree with bytecode in it hashes as the clean tree does; a source file
    in it still moves the hash."""
    for top in ("rtl", "hw", "spec"):
        (tmp_path / top).mkdir()
        (tmp_path / top / "a.txt").write_text("x\n", encoding="utf-8")
    clean = manifest.tree_hash(str(tmp_path))
    (tmp_path / "hw" / "__pycache__").mkdir()
    (tmp_path / "hw" / "__pycache__" / "judge_place.cpython-312.pyc").write_bytes(b"\x00bytecode")
    (tmp_path / "spec" / "constants.cpython-312.pyc").write_bytes(b"\x00bytecode")
    (tmp_path / "rtl" / "__pycache__").mkdir()
    (tmp_path / "rtl" / "__pycache__" / "notes.txt").write_bytes(b"anything in such a folder")
    assert manifest.tree_hash(str(tmp_path)) == clean
    (tmp_path / "hw" / "judge_place.py").write_text("x = 1\n", encoding="utf-8")
    assert manifest.tree_hash(str(tmp_path)) != clean


# ---- Round 6, parcel BLD: the fields of the build's options, the clocks and the placement (docs/rtl/build.md) ----
#
# Held on our own links' text (vectors/bld/, sources.json and links.json say where each was cut): the clock sections
# of two images' `xclbinutil --info` as v++ saved them (undertone_hw.xclbin.info), v++'s [v++ 60-1230] line from
# each link's log, and e67967d's placement as the judge reads it. What these cannot see: a manifest written on the
# box by the build itself, which the lead's first run under round 6 makes; the HBM clock asked for, which no option
# asks and nothing here reads.

import argparse  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402

VEC = os.path.join(ROOT, "vectors", "bld")


def vec(name):
    with open(os.path.join(VEC, name), encoding="utf-8") as f:
        return f.read()


def test_build_manifest_reads_the_kernel_clock_asked_and_achieved_and_the_hbm_clock():
    """e67967d: asked 100, achieved 93.9, HBM 382 (the plan, L5); 9bf71d7: 100, 100 and 450 (L4)."""
    assert manifest.kernel_clock_asked_achieved(vec("info-e67967d.txt")) == ("100", "93.9")
    assert manifest.kernel_clock_asked_achieved(vec("info-9bf71d7.txt")) == ("100", "100")
    assert manifest.hbm_clock_mhz(vec("info-e67967d.txt")) == 382
    assert manifest.hbm_clock_mhz(vec("info-9bf71d7.txt")) == 450
    assert manifest.kernel_clock_mhz(vec("info-e67967d.txt")) == 93          # today's field, DATA_CLK, unchanged
    two = vec("info-e67967d.txt") * 2
    assert manifest.kernel_clock_asked_achieved(two) is None and manifest.hbm_clock_mhz(two) is None
    assert manifest.kernel_clock_asked_achieved(INFO) is None                # no System Clocks in that excerpt
    line = vec("clocks-e67967d.txt")
    assert manifest.clocks_selected(line).endswith("ulp_ucs/aclk_kernel_00 = 93")
    assert "hbm_aclk = 382" in manifest.clocks_selected(line) and "hbm_aclk = 450" in manifest.clocks_selected(
        vec("clocks-9bf71d7.txt"))
    assert manifest.clocks_selected(line + line) is None and manifest.clocks_selected("nothing") is None


def build_args(out, **kw):
    a = argparse.Namespace(out=str(out), target="hw", mhz="100", commit="c" * 40, started="2026-11-27T12:00:00-07:00",
                           platform="xilinx_u50_gen3x16_xdma_5_202210_1", part="xcu50-fsvh2104-2-e", mode="full",
                           impl_options="clock=100 floorplan=learn strategy=default reference=none synth_jobs=default",
                           floorplan="learn", strategy="default", reference="none", synth_jobs="default", watch="off",
                           floor_mib="none", end_after_min="none", past_refusal="no", threshold="ruled",
                           from_step="none", vpp_exit="0", no_image=False)
    for k, v in kw.items():
        setattr(a, k, v)
    return a


@pytest.fixture
def built(tmp_path, monkeypatch):
    """A tree (rtl/, hw/ with both floorplans, spec/) and an out folder as a link leaves it, from fixtures."""
    root = tmp_path / "root"
    for top in ("rtl", "spec"):
        (root / top).mkdir(parents=True)
        (root / top / "a.txt").write_text("x\n", encoding="utf-8")
    (root / "hw").mkdir()
    for n in ("floorplan_learn.tcl", "floorplan_split.tcl"):
        shutil.copyfile(os.path.join(ROOT, "hw", n), root / "hw" / n)
    out = tmp_path / "out"
    imp = out / "_x_hw" / "link" / "vivado" / "vpl" / "prj" / "prj.runs" / "impl_1"
    imp.mkdir(parents=True)
    shutil.copyfile(os.path.join(VEC, "e67967d.log"), imp / "runme.log")
    (imp / "full_util_placed.rpt").write_bytes(b"a placed report\n")
    (out / "undertone_hw.xclbin").write_bytes(b"an image's bytes")
    (out / "undertone_krnl.xo").write_bytes(b"a kernel object")
    shutil.copyfile(os.path.join(VEC, "clocks-e67967d.txt"), out / "link_hw.log")
    (out / "watch.log").write_text("WATCH-SESSION 4242 v++ pid 4242 floor 8192 MiB\nSAMPLE x\nGUARD-PAUSED x pids 1 2\n"
                                   "GUARD-RESUMED-SEEN x\nJUDGED x PASS\nWATCH-EXIT x code 0\n", encoding="utf-8")
    monkeypatch.chdir(root)
    return root, out


def written(out, a, info):
    manifest.write_manifest(a, info=info)
    name = "undertone_hw.place.manifest.txt" if a.mode == "place-only" else "undertone_hw.manifest.txt"
    with open(out / name, encoding="utf-8") as f:
        return f.read().splitlines()


TODAYS = ["artifact", "sha256", "bytes", "target", "commit", "tree_sha256", "platform", "part", "clock_asked_mhz",
          "kernel_clock_mhz", "started", "timing_report", "kernel_util_report"]
NEW = ["mode", "impl_options", "floorplan", "floorplan_sha256", "strategy", "reference_dcp", "reference_sha256",
       "synth_jobs", "watch", "from_step", "vpp_exit", "xo_sha256", "impl_run", "kernel_clock_requested_mhz",
       "kernel_clock_achieved_mhz", "system_clocks", "hbm_clock_mhz", "hbm_clock_asked", "clocks_selected",
       "judge_verdict", "judge_detail", "judge_threshold", "place_estimate", "place_46_14", "place_wns_estimate_ns",
       "judge_source", "watch_event", "from_step_replaced", "from_step_reused", "placed_dcp", "placed_report",
       "incremental_lines"]


def keys(lines):
    return [line.split(": ", 1)[0] for line in lines]


def missing(lines):
    """The check the control runs: each field the manifest must carry and does not, and today's out of order."""
    ks = keys(lines)
    first_new = min([ks.index(k) for k in NEW if k in ks] or [len(ks)])
    out = [k for k in TODAYS + NEW if k not in ks]
    if [k for k in ks[:first_new] if k in TODAYS] != [k for k in TODAYS if k in ks[:first_new]]:
        out.append("today's fields out of order")
    if any(k in TODAYS for k in ks[first_new:]):
        out.append("today's field after the new ones")
    return out


def test_build_manifest_carries_every_new_field_after_todays_with_its_value(built):
    import hashlib
    root, out = built
    lines = written(out, build_args(out), vec("info-e67967d.txt"))
    assert missing(lines) == []
    f = manifest.read_manifest(str(out / "undertone_hw.manifest.txt"))
    assert f["artifact"] == "undertone_hw.xclbin" and f["kernel_clock_mhz"] == "93"
    assert f["mode"] == "full" and f["floorplan"] == "learn" and f["strategy"] == "default"
    with open(os.path.join(ROOT, "hw", "floorplan_learn.tcl"), "rb") as fh:
        assert f["floorplan_sha256"] == hashlib.sha256(fh.read()).hexdigest()
    assert f["reference_dcp"] == "none" and f["reference_sha256"] == "none" and f["synth_jobs"] == "default"
    assert f["watch"] == "off" and f["from_step"] == "none" and f["vpp_exit"] == "0"
    assert f["xo_sha256"] == hashlib.sha256(b"a kernel object").hexdigest() and f["impl_run"] == "impl_1"
    assert f["kernel_clock_requested_mhz"] == "100" and f["kernel_clock_achieved_mhz"] == "93.9"
    assert f["hbm_clock_mhz"] == "382" and f["hbm_clock_asked"] == "the platform's, not read"
    assert f["clocks_selected"].startswith("INFO: [v++ 60-1230]")
    assert f["judge_verdict"] == "PASS" and f["judge_threshold"] == "64x64" and f["place_46_14"] == "0"
    assert f["place_wns_estimate_ns"] == "-0.733" and f["from_step_replaced"] == "n/a"
    assert "place_estimate: north global 16x16 long 16x16 short 32x32" in lines
    assert [line for line in lines if line.startswith("watch_event: ")] == [
        "watch_event: WATCH-SESSION 4242 v++ pid 4242 floor 8192 MiB", "watch_event: GUARD-PAUSED x pids 1 2",
        "watch_event: GUARD-RESUMED-SEEN x", "watch_event: JUDGED x PASS", "watch_event: WATCH-EXIT x code 0"]
    assert f["placed_dcp"] == "none found"
    assert f["placed_report"] == "full_util_placed.rpt %s" % hashlib.sha256(b"a placed report\n").hexdigest()
    assert f["incremental_lines"] == "0"


def test_build_manifest_control__each_new_field_taken_out_alone_is_reported(built):
    root, out = built
    lines = written(out, build_args(out), vec("info-e67967d.txt"))
    for k in NEW + TODAYS:
        cut = [line for line in lines if keys([line])[0] != k]
        assert k in missing(cut), k
    moved = [lines[1], lines[0]] + lines[2:]
    assert "today's fields out of order" in missing(moved)
    late = [line for line in lines if not line.startswith("commit: ")] + ["commit: x"]
    assert "today's field after the new ones" in missing(late)


def test_build_manifest_records_the_options_given(built):
    root, out = built
    dcp = root / "routed.dcp"
    dcp.write_bytes(b"a reference")
    a = build_args(out, floorplan="split", strategy="Congestion_SSI_SpreadLogic_high", reference=str(dcp),
                   synth_jobs="8", watch="on", floor_mib="8192", end_after_min="10", past_refusal="yes",
                   threshold="32")
    lines = written(out, a, vec("info-e67967d.txt"))
    f = dict(line.split(": ", 1) for line in lines if not line.startswith(("intra_clock", "kernel_util:",
                                                                             "place_estimate", "watch_event")))
    import hashlib
    with open(os.path.join(ROOT, "hw", "floorplan_split.tcl"), "rb") as fh:
        assert f["floorplan"] == "split" and f["floorplan_sha256"] == hashlib.sha256(fh.read()).hexdigest()
    assert f["strategy"] == "Congestion_SSI_SpreadLogic_high" and f["synth_jobs"] == "8"
    assert f["reference_dcp"] == str(dcp) and f["reference_sha256"] == hashlib.sha256(b"a reference").hexdigest()
    assert f["watch"] == "on floor 8192 MiB end-after 10 past-refusal yes"
    assert f["judge_threshold"] == "32x32" and f["judge_verdict"] == "PASS"     # e67967d's 16x16 under 32
    a = build_args(out, floorplan="none")
    lines = written(out, a, vec("info-e67967d.txt"))
    assert "floorplan: none" in lines and "floorplan_sha256: none" in lines


def test_build_manifest_with_no_image_says_none_and_a_placement_has_its_own_manifest(built):
    root, out = built
    (out / "undertone_hw.xclbin").unlink()
    imp = out / "_x_hw" / "link" / "vivado" / "vpl" / "prj" / "prj.runs" / "impl_1"
    (imp / "level0_wrapper_placed.dcp").write_bytes(b"a placed checkpoint")
    lines = written(out, build_args(out, mode="place-only", no_image=True), None)
    f = dict(line.split(": ", 1) for line in lines if line.count(": ") >= 1)
    assert f["artifact"] == "none" and f["sha256"] == "none" and f["bytes"] == "none"
    assert f["kernel_clock_mhz"] == "none" and f["kernel_clock_achieved_mhz"] == "none" and f["hbm_clock_mhz"] == "none"
    assert f["mode"] == "place-only" and f["judge_verdict"] == "PASS"
    import hashlib
    assert f["placed_dcp"] == "level0_wrapper_placed.dcp 19 %s" % hashlib.sha256(b"a placed checkpoint").hexdigest()
    assert not (out / "undertone_hw.manifest.txt").exists()


def test_build_manifest_says_whether_a_from_step_run_placed_again(built):
    root, out = built
    imp = out / "_x_hw" / "link" / "vivado" / "vpl" / "prj" / "prj.runs" / "impl_1"
    lines = written(out, build_args(out, mode="from-step", from_step="vpl.impl.route_design"), vec("info-e67967d.txt"))
    assert "from_step_replaced: yes" in lines                      # e67967d's log, one session, places
    assert "from_step_reused: none" in lines
    (imp / "runme.log").write_text("Command: route_design\nINFO: [Common 17-206] Exiting Vivado\n", encoding="utf-8")
    lines = written(out, build_args(out, mode="from-step", from_step="vpl.impl.route_design"), vec("info-e67967d.txt"))
    assert "from_step_replaced: no" in lines
    (imp / "runme.log").unlink()
    lines = written(out, build_args(out, mode="from-step", from_step="vpl.impl.route_design"), vec("info-e67967d.txt"))
    assert "from_step_replaced: unread" in lines and "judge_verdict: PLACE-UNREAD" in lines
    assert "from_step_reused: unread" in lines


def test_build_manifest_reads_the_box_s_from_step_run_as_a_placement_reused(built):
    """The round's split, carried on by --from-step on the box (d-split, 2026-11-27): its runme.log holds the
    placement-only session, which placed and exited (line 1321), and the resumed one, which opened
    level0_wrapper_placed.dcp (line 1334) and placed nothing. Its manifest then said yes; the answer is no, and
    the judge's verdict is the placement-only session's, PASS."""
    root, out = built
    imp = out / "_x_hw" / "link" / "vivado" / "vpl" / "prj" / "prj.runs" / "impl_1"
    shutil.copyfile(os.path.join(VEC, "d-split-from-step.txt"), imp / "runme.log")
    lines = written(out, build_args(out, mode="from-step", from_step="vpl.impl.route_design"), vec("info-d-split.txt"))
    assert "from_step_replaced: no" in lines
    assert "from_step_reused: Command: open_checkpoint level0_wrapper_placed.dcp" in lines
    assert "judge_verdict: PASS" in lines and "place_estimate: north global 16x16 long 16x16 short 32x32" in lines


def test_build_manifest_control__a_second_session_that_places_again_is_a_placement_paid_twice():
    text = vec("d-split-from-step.txt")
    assert manifest.from_step_reading(text) == ("no", "Command: open_checkpoint level0_wrapper_placed.dcp")
    again = text.replace("Command: open_checkpoint level0_wrapper_placed.dcp\n",
                         "Command: opt_design\nCommand: place_design\n")
    assert manifest.from_step_reading(again) == ("yes", "none")
    running = text[:text.index("Command: route_design")]                       # the resumed session still going
    assert manifest.from_step_reading(running) == ("no", "Command: open_checkpoint level0_wrapper_placed.dcp")
    assert manifest.from_step_reading("") == ("unread", "unread")


def test_build_manifest_records_a_blank_system_clocks_and_leaves_the_kernels_asked_and_achieved_unread(built):
    """The from-step image (d-split): its System Clocks is two nameless CT_UNKNOWN entries, Default Freq 0 MHz; the
    full link of the same tree (d-split-full) fills it: 100 asked, 100 achieved. DATA_CLK is 100 in both."""
    assert manifest.system_clocks(vec("info-d-split.txt")) == "blank"
    assert manifest.system_clocks(vec("info-d-split-full.txt")) == "filled"
    assert manifest.system_clocks(vec("info-e67967d.txt")) == "filled"
    assert manifest.system_clocks(INFO) == "empty"                         # cut at the heading, as its docstring says
    assert manifest.system_clocks(INFO.replace("System Clocks\n", "")) == "absent"
    assert manifest.system_clocks("System Clocks\n------\n\nMemory Configuration\n") == "empty"
    mixed = vec("info-d-split-full.txt").replace("Name:           ulp_ucs_aclk_kernel_01 ", "Name:            ")
    assert manifest.system_clocks(mixed) == "mixed"
    assert manifest.kernel_clock_asked_achieved(vec("info-d-split.txt")) is None
    assert manifest.kernel_clock_asked_achieved(vec("info-d-split-full.txt")) == ("100", "100")
    assert manifest.kernel_clock_mhz(vec("info-d-split.txt")) == 100 == manifest.kernel_clock_mhz(
        vec("info-d-split-full.txt"))
    root, out = built
    lines = written(out, build_args(out, mode="from-step", from_step="vpl.impl.route_design"), vec("info-d-split.txt"))
    assert "system_clocks: blank" in lines and "kernel_clock_mhz: 100" in lines
    assert "kernel_clock_requested_mhz: unread" in lines and "kernel_clock_achieved_mhz: unread" in lines
    lines = written(out, build_args(out), vec("info-d-split-full.txt"))
    assert "system_clocks: filled" in lines and "kernel_clock_requested_mhz: 100" in lines
    assert "kernel_clock_achieved_mhz: 100" in lines


def test_build_manifest_reads_a_refused_placement_and_counts_lines_of_incremental_implementation(built):
    root, out = built
    imp = out / "_x_hw" / "link" / "vivado" / "vpl" / "prj" / "prj.runs" / "impl_1"
    shutil.copyfile(os.path.join(VEC, "5db05d9.log"), imp / "runme.log")
    with open(imp / "runme.log", "a", encoding="utf-8") as fh:
        fh.write("INFO: [Project 1-1] Incremental Implementation\nread_checkpoint -incremental x.dcp\n")
    lines = written(out, build_args(out), vec("info-e67967d.txt"))
    assert "judge_verdict: PLACE-CONGESTED" in lines and "place_46_14: 1" in lines and "incremental_lines: 2" in lines


def test_build_manifest_does_not_count_the_placers_own_phase_as_incremental_implementation():
    """Every implementation log of ours prints "Phase 2.1.1.3 PBP: Discrete Incremental" twice, with no reference
    checkpoint (round 5's four links, lines 993 to 1000; track A3's, lines 1000 and 1001): not evidence of one."""
    phase = "Phase 2.1.1.3 PBP: Discrete Incremental\nPhase 2.1.1.3 PBP: Discrete Incremental | Checksum: 10abff912\n"
    assert manifest.incremental_lines(phase) == 0
    assert manifest.incremental_lines(phase + "read_checkpoint -incremental ref.dcp\n") == 1
    assert manifest.incremental_lines("INFO: Incremental Implementation\n") == 1


def test_build_manifest_reads_the_one_implementation_run_when_it_is_not_impl_1(built):
    root, out = built
    runs = out / "_x_hw" / "link" / "vivado" / "vpl" / "prj" / "prj.runs"
    (runs / "impl_1").rename(runs / "impl_Performance_Explore")
    lines = written(out, build_args(out), vec("info-e67967d.txt"))
    assert "impl_run: impl_Performance_Explore" in lines and "judge_verdict: PASS" in lines


def test_build_manifest_refuses_some_of_the_builds_options_without_the_rest(tmp_path):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "hw", "manifest.py"), "write", "--out", str(tmp_path),
                        "--target", "hw", "--mhz", "100", "--commit", "c", "--started", "s", "--platform", "p",
                        "--part", "q", "--mode", "full"], capture_output=True, text=True, timeout=60)
    assert r.returncode == 2 and "all together or not at all" in r.stderr


def test_build_manifest_ooc_reads_the_utilisation_and_timing_as_printed():
    """The lead's out-of-context synthesis of learn under s16x1 with a 10 ns clock (docs/studies/SYN-learn.md, SL10):
    19,668 LUTs (3,814 as memory), 26,557 registers, 12 DSP slices, WNS +5.747 ns, 0 of 79,706 endpoints failing."""
    u = manifest.util_rows(vec("ooc-learn_s16x1_t.util.txt"))
    assert u == {"CLB LUTs": 19668, "LUT as Memory": 3814, "CLB Registers": 26557, "CARRY8": 391, "F7 Muxes": 4652,
                 "F8 Muxes": 2213, "Block RAM Tile": 0, "URAM": 0, "DSPs": 12}
    t = manifest.timing_summary(vec("ooc-learn_s16x1_t.timing.txt"))
    assert t == {"wns_ns": "5.747", "tns_ns": "0.000", "failing_endpoints": "0", "total_endpoints": "79706",
                 "whs_ns": "0.029"}
    assert manifest.timing_summary("no table") is None
    assert "URAM" not in manifest.util_rows(vec("ooc-learn_s16x1_t.util.txt").replace("| URAM ", "| UXAM "))
