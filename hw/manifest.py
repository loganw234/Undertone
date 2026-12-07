#!/usr/bin/env python3
"""Write a built image's manifest from the tools' own reports, and check an image against its manifest.

    python3 hw/manifest.py write --out DIR --target hw|hw_emu --mhz N --commit C --started T --platform P --part P
                                 [the build's options, each recorded] [--no-image] [--profile P]
    python3 hw/manifest.py check --xclbin FILE --manifest FILE [--commit C] [--profile P]
    python3 hw/manifest.py control --xclbin FILE --manifest FILE --scratch DIR
    python3 hw/manifest.py ooc --util FILE --timing FILE

ROUND 6 (parcel BLD; docs/rtl/build.md) added, after every field above and in this order, the fields of the
build's options and of the placement: mode, impl_options, floorplan and its SHA-256, strategy, the reference
checkpoint and its SHA-256, synth_jobs, watch, from_step, vpp_exit, xo_sha256, impl_run, the kernel clock asked
and achieved as "System Clocks" prints them, what that section holds (system_clocks: a --from-step image's was
blank), the HBM clock as "Scalable Clocks" prints it, v++'s clock line [v++ 60-1230], the judge's verdict read
again from the implementation log as hw/judge_place.py reads it (the link over), the watcher's events from
watch.log, from_step_replaced and from_step_reused (read in the log's last Vivado session), the placed checkpoints
and reports found, and the count of lines that name incremental implementation. Today's fields come first, unchanged in order
and value. --no-image writes a manifest with no image (a placement-only run, or a link the watcher stopped):
artifact, sha256, bytes and the kernel clock say none. A placement-only run's manifest is
undertone_<target>.place.manifest.txt. `ooc` prints what hw/ooc.sh's reports say: the utilisation's rows and the
design's timing summary, as printed.

The lead's (round 3, BUILD). `write` runs at the end of hw/build.sh, where the build ran. `check` and `control`
run wherever `xclbinutil` is, the card day's machine above all. Nothing here runs in the gate: there is no
image and no `xclbinutil` on the desktop. Its pure functions (the readers of the tools' text) are held by
tests/test_build_manifest.py on excerpts of real output. *Restated by the lead at round 8's merge (2026-12-02):*
since PROV, `write`, `check`, `control` and the command line do run in the gate, in tests/test_prov_manifest.py,
under a stand-in for xclbinutil on two real images' text; no image and no `xclbinutil` still run here.

THE MANIFEST is one `key: value` a line. Fields written from the tool's own output, each with where it came
from: the image's SHA-256 and size; the kernel clock the image carries (`xclbinutil --info`, its "Scalable
Clocks", DATA_CLK); for -t hw, the worst slack of the whole design and every clock's row of the routed
timing summary's Intra Clock Table, as printed, and the kernel's row of the per-kernel utilisation report, as
printed. Fields the build script hands in: the commit, the tree's hash, the clock asked for, the target, the
platform, the part, the times.

THE CHECK compares TWO fields with the image itself: its SHA-256, and its kernel clock as `xclbinutil` reads
it from the image. Either differing is REFUSED by name. Its control (the plan's row BUILD): the right image
with its own manifest must be accepted, and a copy of the manifest with its hash changed, and one with its
clock changed, must each be refused by name.

ROUND 8 (parcel PROV, on the lead's ruling of 2026-12-02 08:13; docs/rtl/prov.md): `check --commit C` also
refuses, MANIFEST-COMMIT, a manifest whose `commit` is not C, compared as the whole string, after the hash and
the clock. It is the day's statement of which build it wants: an image and its own manifest of another build agree
with each other, and without it are accepted. The commit is still the manifest's word and not the image's; this
compares the manifest with C and nothing more. Without --commit the check is what it was. `control` plants no
commit: the comparison's control is tests/test_prov_manifest.py's, a copy of this file with it taken out. That
file, the provenance gate's, also runs `write`, `check`, `control` and the command line in the gate, under a
stand-in for xclbinutil, on two real images' text, so the reader is held there on those two as well.

ROUND 9 (parcel S24B, on the lead's ruling of 2026-12-07 07:35; docs/rtl/s24b.md): `write --profile P`, which
hw/build.sh always gives, appends after every other field `profile`, `hdl_params` (the packaging log's lines that
begin "HDLPARAM: ", as NAME=value), `instance_files` and `instance_params` (what the link's IP instance wrapper,
ulp_undertone_krnl_1_0.sv, hands the top; unread when none is found, disagree when two differ). `check` then runs
`profile_check` after the hash, the clock and the commit: a manifest that names a profile is refused,
MANIFEST-PROFILE, unless the packaging's SAMPLE_BITS and CHANNELS are the definition's for that profile and the
instance's parameters are the packaging's, name for name; `check --profile P` also refuses a manifest of another
profile or of none. A manifest that names no profile (every one before round 9) is checked as before, and its OK
line and its control's lines are what they were. `control` plants two more faults in a manifest that names a
profile: the profile changed, and the packaging's values changed, each to the definition's other profile's.
The definition is spec/constants.py beside hw/; neither reading is the image's, which carries no HDL parameter (its
`cap_sample_bits` and `cap_channels`, read by the host at open, are the image's own word on its profile).

What it cannot see (stated limits): the commit, the tree's hash, the slack and the utilisation are the build
script's word and the reports' text, and nothing here checks them against the image; the image's identity
block carries the definition's hash, which the card day reads, and not the commit. A report's format is
Vitis 2022.2's as read on 2026-11-24; another version's may not be read, and then the field says "unread".
The check reads the image's clock with the same reader that wrote the manifest's field, so a reader of the wrong
clock writes it and checks it alike, and passes both the check and its control: the fault mended in 68989eb.
Only tests/test_build_manifest.py, on two images' text as printed, holds the reader itself (*restated at round
8's merge:* and, since PROV, tests/test_prov_manifest.py on l-r1's and e67967d's). And a field can say
"unread" under 2022.2 too: the third link's `kernel_util_report` does, since no file named `kernel_util_routed`
was found where this reader looks; why not is not known (the round's closing verifier, 2026-11-25).
Round 6's fields concede more: the HBM clock asked for is read nowhere (no option asks it; the platform's figure
is not in the image's info); the judge's lines are hw/judge_place.py's reading of the run's log after the link, not
the watcher's live verdict, which watch_event and judge.txt keep; the options are the build script's word; and
incremental_lines counts lines that name incremental implementation, which is evidence and no verdict.
Round 9's concede more: `hdl_params` and `instance_params` are the build's reading of its own logs and generated
files, never of the image; a manifest written by hand whose profile and two readings agree is accepted, as one
with a commit written by hand is; the wrapper's name and place are v++ 2022.2's as round 8's link left them, and
under another version `instance_params` may say unread, which the check refuses.
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree_hash(root):
    """SHA-256 over every file under rtl/, hw/ and spec/: its path, a zero byte, its bytes, a zero byte, sorted.
    Python's bytecode is left out, any folder named __pycache__ and any file ending .pyc: running the build's own
    Python writes it into the tree (round 6, the box, 2026-11-28: hw/__pycache__/judge_place.cpython-312.pyc made
    f437835's hash 7f90d5e9... where the clean tree's is 1c2e183a...). It is no file of the commit."""
    h = hashlib.sha256()
    names = []
    for top in ("rtl", "hw", "spec"):
        for base, dirs, files in os.walk(os.path.join(root, top)):
            dirs[:] = [d for d in dirs if d != "__pycache__"]
            for n in files:
                if not n.endswith(".pyc"):
                    names.append(os.path.relpath(os.path.join(base, n), root).replace(os.sep, "/"))
    for rel in sorted(names):
        with open(os.path.join(root, rel), "rb") as f:
            h.update(rel.encode() + b"\0" + f.read() + b"\0")
    return h.hexdigest()


# The kernel's clock is the scalable clock named DATA_CLK, of type DATA: on this platform it is
# ulp_ucs_aclk_kernel_00, the clock `--kernel_frequency` sets and v++ lowers when it does not close. The one
# named KERNEL_CLK, of type KERNEL, is ulp_ucs_aclk_kernel_01, at 500 MHz in every image of round 3's (read on
# 2026-11-25 with `xclbinutil --info` on the third link's image and the sweep's two). Until 2026-11-25 this read
# KERNEL_CLK, and the third link's manifest said 500 where its kernel runs at 100.
SCALABLE = re.compile(r"Name:\s+DATA_CLK\s*\n\s*Index:\s+\d+\s*\n\s*Type:\s+DATA\s*\n\s*Frequency:\s+(\d+)\s+MHz")


def kernel_clock_mhz(info):
    """The kernel's clock an image carries, in whole MHz as `xclbinutil --info`'s "Scalable Clocks" prints DATA_CLK.
    None when it is not there, or is there twice."""
    found = SCALABLE.findall(info)
    return int(found[0]) if len(found) == 1 else None


def design_wns(report):
    """The worst slack of the whole design: the first number under "Design Timing Summary". None if absent."""
    on = False
    for line in report.splitlines():
        if "Design Timing Summary" in line:
            on = True
        elif on:
            parts = line.split()
            if parts and re.match(r"^-?\d+\.\d+$", parts[0]):
                return parts[0]
    return None


def intra_clock_rows(report):
    """Every row of the Intra Clock Table whose WNS is a number, as printed, stripped."""
    rows, on = [], False
    for line in report.splitlines():
        if "Intra Clock Table" in line:
            on = True
        elif on and ("Inter Clock Table" in line or "Other Path Groups Table" in line):
            break
        elif on:
            parts = line.split()
            if len(parts) > 2 and re.match(r"^-?\d+\.\d+$", parts[1]):
                rows.append(" ".join(parts))
    return rows


def kernel_util_rows(report, kernel):
    """Every line of a utilisation report that names the kernel, as printed, stripped."""
    return [" ".join(line.split()) for line in report.splitlines() if kernel in line]


# Round 6 (BLD): the clocks an image carries besides DATA_CLK's whole MHz.
SYSTEM_KERNEL = re.compile(r"Name:\s+ulp_ucs_aclk_kernel_00\s*\n\s*Type:\s+\S+\s*\n\s*Default Freq:\s+[\d.]+ MHz\s*\n"
                           r"\s*Requested Freq:\s+([\d.]+) MHz\s*\n\s*Achieved Freq:\s+([\d.]+) MHz")
HBM = re.compile(r"Name:\s+hbm_aclk\s*\n\s*Index:\s+\d+\s*\n\s*Type:\s+SYSTEM\s*\n\s*Frequency:\s+(\d+)\s+MHz")


def kernel_clock_asked_achieved(info):
    """(requested, achieved) of the kernel's clock, ulp_ucs_aclk_kernel_00 in "System Clocks", as printed (e67967d's
    100 and 93.9). None when it is not there, or is there twice."""
    found = SYSTEM_KERNEL.findall(info)
    return found[0] if len(found) == 1 else None


def hbm_clock_mhz(info):
    """The HBM clock an image carries, hbm_aclk in "Scalable Clocks", whole MHz. None when absent or twice."""
    found = HBM.findall(info)
    return int(found[0]) if len(found) == 1 else None


def clocks_selected(link_log):
    """v++'s line that says which frequencies it selected, [v++ 60-1230], as printed; None unless exactly one."""
    found = [line.strip() for line in link_log.splitlines() if "[v++ 60-1230]" in line]
    return found[0] if len(found) == 1 else None


# The out-of-context check's readers (hw/ooc.sh): the rows of report_utilization it prints, and the timing summary.
UTIL_SITES = ("CLB LUTs", "LUT as Memory", "CLB Registers", "CARRY8", "F7 Muxes", "F8 Muxes", "Block RAM Tile",
              "URAM", "DSPs")


def util_rows(report):
    """{site: used} for each of UTIL_SITES, from the first row of the report whose first cell is that site (a
    trailing * dropped), as printed; a site with no row is absent."""
    out = {}
    for line in report.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not line.lstrip().startswith("|"):
            continue
        site = cells[0].rstrip("*").strip()
        if site in UTIL_SITES and site not in out and re.match(r"^\d+$", cells[1]):
            out[site] = int(cells[1])
    return out


def timing_summary(report):
    """The design's WNS, TNS, failing and total endpoints and WHS: the first row of numbers under "Design Timing
    Summary", as printed. None if absent."""
    on = False
    for line in report.splitlines():
        if "Design Timing Summary" in line:
            on = True
        elif on:
            parts = line.split()
            if len(parts) >= 5 and re.match(r"^-?\d+\.\d+$", parts[0]):
                return {"wns_ns": parts[0], "tns_ns": parts[1], "failing_endpoints": parts[2],
                        "total_endpoints": parts[3], "whs_ns": parts[4]}
    return None


def ooc(a):
    util = util_rows(read(a.util))
    timing = timing_summary(read(a.timing))
    lines = ["ooc_%s: %s" % (site.lower().replace(" ", "_"), util.get(site, "unread")) for site in UTIL_SITES]
    for k in ("wns_ns", "tns_ns", "failing_endpoints", "total_endpoints", "whs_ns"):
        lines.append("ooc_%s: %s" % (k, timing[k] if timing else "unread"))
    print("\n".join(lines))
    return 0 if timing and len(util) == len(UTIL_SITES) else 1


ROUND6 = ("mode", "impl_options", "floorplan", "strategy", "reference", "synth_jobs", "watch", "floor_mib",
          "end_after_min", "past_refusal", "threshold", "from_step", "vpp_exit")

WATCH_EVENTS = ("WATCH-SESSION", "GUARD-", "JUDGED", "STOPPING", "ALL-GONE", "STOP-INCOMPLETE", "PAST-REFUSAL",
                "JUDGE-ONLY", "WATCH-ENDED", "WATCH-GIVES-UP", "LEFT-AFTER", "WATCH-ERROR", "WATCH-EXIT")


def impl_dir(out, target):
    """The implementation run's folder: impl_1 if it is there (every link so far), else the one impl_* holding a
    runme.log, else impl_1."""
    runs = os.path.join(out, "_x_%s" % target, "link", "vivado", "vpl", "prj", "prj.runs")
    one = os.path.join(runs, "impl_1")
    if os.path.isdir(one):
        return one
    found = sorted(d for d in (os.path.join(runs, n) for n in (os.listdir(runs) if os.path.isdir(runs) else []))
                   if os.path.basename(d).startswith("impl_") and os.path.isfile(os.path.join(d, "runme.log")))
    return found[0] if len(found) == 1 else one


def round6_fields(a, out, root, put, info, image):
    """The fields round 6 added, after today's, in their order."""
    import judge_place
    put("mode", a.mode)
    put("impl_options", a.impl_options)
    plan = os.path.join(root, "hw", "floorplan_%s.tcl" % a.floorplan)
    put("floorplan", a.floorplan)
    put("floorplan_sha256", sha256_file(plan) if a.floorplan != "none" and os.path.isfile(plan) else "none")
    put("strategy", a.strategy)
    put("reference_dcp", a.reference)
    put("reference_sha256", sha256_file(a.reference) if a.reference != "none" and os.path.isfile(a.reference)
        else "none")
    put("synth_jobs", a.synth_jobs)
    put("watch", "off" if a.watch != "on" else "on floor %s MiB end-after %s past-refusal %s" % (
        a.floor_mib, a.end_after_min, a.past_refusal))
    put("from_step", a.from_step)
    put("vpp_exit", a.vpp_exit)
    xo = os.path.join(out, "undertone_krnl.xo")
    put("xo_sha256", sha256_file(xo) if os.path.isfile(xo) else "none")
    imp = impl_dir(out, a.target)
    put("impl_run", os.path.basename(imp) if os.path.isdir(imp) else "none")
    asked = kernel_clock_asked_achieved(info) if image else None
    put("kernel_clock_requested_mhz", asked[0] if asked else ("none" if not image else "unread"))
    put("kernel_clock_achieved_mhz", asked[1] if asked else ("none" if not image else "unread"))
    put("system_clocks", system_clocks(info) if image else "none")
    hbm = hbm_clock_mhz(info) if image else None
    put("hbm_clock_mhz", hbm if hbm is not None else ("none" if not image else "unread"))
    put("hbm_clock_asked", "the platform's, not read")
    link_log = os.path.join(out, "link_%s.log" % a.target)
    sel = clocks_selected(read(link_log)) if os.path.isfile(link_log) else None
    put("clocks_selected", sel or "unread")
    runme = os.path.join(imp, "runme.log")
    text = read(runme) if os.path.isfile(runme) else ""
    threshold = judge_place.RULED_THRESHOLD if a.threshold == "ruled" else int(a.threshold)
    for line in judge_place.lines_of(judge_place.judge(text, ended=True, threshold=threshold)):
        k, _sep, v = line.partition(": ")
        put(k, v)
    put("judge_source", "%s, read again after the link" % (runme if text else "no implementation log"))
    watch_log = os.path.join(out, "watch.log")
    if os.path.isfile(watch_log):
        for line in read(watch_log).splitlines():
            if line.startswith(WATCH_EVENTS):
                put("watch_event", line)
    if a.mode == "from-step":
        replaced, reused = from_step_reading(text)
        put("from_step_replaced", replaced)
        put("from_step_reused", reused)
    else:
        put("from_step_replaced", "n/a")
        put("from_step_reused", "n/a")
    placed = sorted(n for n in (os.listdir(imp) if os.path.isdir(imp) else []) if "_placed." in n)
    dcps = [n for n in placed if n.endswith(".dcp")]
    for n in dcps:
        p = os.path.join(imp, n)
        put("placed_dcp", "%s %d %s" % (n, os.path.getsize(p), sha256_file(p)))
    if not dcps:
        put("placed_dcp", "none found")
    for n in (n for n in placed if n.endswith(".rpt")):
        put("placed_report", "%s %s" % (n, sha256_file(os.path.join(imp, n))))
    put("incremental_lines", incremental_lines(text))


def last_session(text):
    """The lines of an implementation log's last Vivado session: after the last `Exiting Vivado` that a later line
    follows, or, when the log ends on its `Exiting Vivado`, after the one before that. A run carried on by
    --from-step keeps the placement-only run's session in the same runme.log, and starts a second (d-split, the box,
    2026-11-27: the first exits at line 1321, the second opens the placed checkpoint at 1334)."""
    lines = text.splitlines()
    exits = [i for i, line in enumerate(lines) if "Exiting Vivado" in line]
    ends = [i for i in exits if i < len(lines) - 1 and any(l.strip() for l in lines[i + 1:])]
    return lines[ends[-1] + 1:] if ends else lines


def from_step_reading(text):
    """(from_step_replaced, from_step_reused) of a run carried on by --from-step: whether its own session placed
    again (`Command: place_design` in it), and the `Command: open_checkpoint` of a placed checkpoint that shows the
    placement reused, or none. Both unread when there is no log."""
    if not text:
        return "unread", "unread"
    session = last_session(text)
    replaced = "yes" if any(line.startswith("Command: place_design") for line in session) else "no"
    reused = [line.strip() for line in session if line.startswith("Command: open_checkpoint") and "_placed.dcp" in line]
    return replaced, reused[0] if reused else "none"


def system_clocks(info):
    """What `xclbinutil --info`'s "System Clocks" section holds: `filled` (every entry has a name, as a full link's
    have), `blank` (every entry is nameless, as the image of the round's --from-step link's were: two of type
    CT_UNKNOWN, Default Freq 0 MHz), `mixed`, `empty` (a heading and no entry) or `absent` (no such section)."""
    lines = info.splitlines()
    at = [i for i, line in enumerate(lines) if line.strip() == "System Clocks"]
    if not at:
        return "absent"
    names = []
    for line in lines[at[0] + 1:]:
        if line and not line[0].isspace() and not line.startswith("-"):
            break                                                   # the next section's heading
        m = re.match(r"^\s+Name:(.*)$", line)
        if m:
            names.append(m.group(1).strip())
    if not names:
        return "empty"
    if all(names):
        return "filled"
    return "blank" if not any(names) else "mixed"


# The placer's own phase of that name is printed twice in every implementation log of ours, with or without a
# reference checkpoint (round 5's four links and track A3's placement, 2026-11-27): it is not counted.
PLACER_PHASE = "PBP: Discrete Incremental"


def incremental_lines(text):
    """How many lines of an implementation log name incremental implementation, the placer's own phase aside."""
    return sum(1 for line in text.splitlines() if "incremental" in line.lower() and PLACER_PHASE not in line)


def first(paths):
    for p in paths:
        if os.path.isfile(p):
            return p
    return None


def read(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def info_of(xclbin):
    r = subprocess.run(["xclbinutil", "--info", "--input", xclbin], capture_output=True, text=True, timeout=300)
    return r.stdout + r.stderr


# ---- Round 9 (parcel S24B; docs/rtl/s24b.md): the profile, and two readings of the parameters the build used ----
# The IP instance v++ makes of hw/link.cfg's compute unit undertone_krnl_1, in the block design `ulp`: its wrapper
# hands the top every parameter by value (round 8's l-r8a, prj.gen/my_rm/bd/ulp/ip/ulp_undertone_krnl_1_0/, its
# synth/ and sim/ copies, lines 238 to 250 of each, read on 2026-12-07).
INSTANCE_FILE = "ulp_undertone_krnl_1_0.sv"
HDLPARAM = "HDLPARAM: "
PARAM_LINE = re.compile(r"^([A-Z][A-Z0-9_]*) = (\S+)$")
INSTANCE = re.compile(r"undertone_krnl\s*#\s*\((.*?)\)\s*inst\s*\(", re.S)
INSTANCE_PARAM = re.compile(r"^\s*\.([A-Z][A-Z0-9_]*)\s*\(\s*([^()\s]+)\s*\)\s*$")
# The definition's profiles: spec/constants.py of the tree this file is in, read when a check needs them.
SPEC_CONSTANTS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "spec", "constants.py")


def hdl_params(text):
    """The packaging log's HDLPARAM lines, [(NAME, value)] in order; None when there is none, or one not of the form
    `HDLPARAM: NAME = value`. A line is one only when it BEGINS `HDLPARAM: `: Vivado's echo of the script's own puts
    begins with `#` (round 8's package.log, line 120) and is never read."""
    out = []
    for line in text.splitlines():
        if line.startswith(HDLPARAM):
            m = PARAM_LINE.match(line[len(HDLPARAM):])
            if m is None:
                return None
            out.append((m.group(1), m.group(2)))
    return out or None


def instance_params(text):
    """What an IP instance's wrapper hands the top, between `undertone_krnl #(` and `) inst (`: [(NAME, value)] in
    order; None unless there is exactly one such instance and each item of its list is `.NAME(value)`."""
    found = INSTANCE.findall(text)
    if len(found) != 1:
        return None
    out = []
    for item in found[0].split(","):
        if not item.strip():
            return None
        m = INSTANCE_PARAM.match(item)
        if m is None:
            return None
        out.append((m.group(1), m.group(2)))
    return out


def params_text(pairs):
    return " ".join("%s=%s" % p for p in pairs)


def parse_params(value):
    """A manifest's `NAME=value NAME=value` back into a dict; None for unread, disagree, a missing field, a malformed
    item or a name given twice."""
    if not value or value in ("unread", "disagree"):
        return None
    out = {}
    for item in value.split(" "):
        name, sep, v = item.partition("=")
        if not sep or not name or not v or name in out:
            return None
        out[name] = v
    return out


def instance_files(out, target):
    """Every file named INSTANCE_FILE under the link's generated project, sorted."""
    gen = os.path.join(out, "_x_%s" % target, "link", "vivado", "vpl", "prj", "prj.gen")
    found = []
    for base, _dirs, files in os.walk(gen):
        found += [os.path.join(base, n) for n in files if n == INSTANCE_FILE]
    return sorted(found)


def profile_fields(a, out, put):
    """Round 9's fields, after every other: the profile the build was asked for; the packaging's HDLPARAM lines; the
    instance's files read, and the parameters they hand the top (unread, or disagree when two files differ)."""
    put("profile", a.profile)
    log = os.path.join(out, "package.log")
    hp = hdl_params(read(log)) if os.path.isfile(log) else None
    put("hdl_params", params_text(hp) if hp else "unread")
    files = instance_files(out, a.target)
    put("instance_files", " ".join(os.path.relpath(f, out).replace(os.sep, "/") for f in files) or "none")
    readings = [instance_params(read(f)) for f in files]
    if not readings or any(r is None for r in readings):
        put("instance_params", "unread")
    elif any(r != readings[0] for r in readings):
        put("instance_params", "disagree")
    else:
        put("instance_params", params_text(readings[0]))


def definition_profiles():
    """The definition's PROFILES, from SPEC_CONSTANTS, run here without writing bytecode; None when it is not there."""
    if not os.path.isfile(SPEC_CONSTANTS):
        return None
    names = {}
    exec(compile(read(SPEC_CONSTANTS), SPEC_CONSTANTS, "exec"), names)
    return names.get("PROFILES")


def profile_check(manifest, asked=None):
    """Round 9: None when the manifest's profile is the packaging's and the link's (and the one asked for, if one
    is), else the refusal's text, MANIFEST-PROFILE. A manifest that names no profile, with none asked, is one of before
    round 9 and is checked as it was: None."""
    m = read_manifest(manifest)
    named = m.get("profile")
    if named is None and asked is None:
        return None
    if named is None:
        return "MANIFEST-PROFILE: the manifest names no profile; the profile asked for is %s" % asked
    if asked is not None and named != asked:
        return "MANIFEST-PROFILE: the manifest names the profile %s; the profile asked for is %s" % (named, asked)
    profiles = definition_profiles()
    if profiles is None:
        return "MANIFEST-PROFILE: no definition at %s to read the profile %s from" % (SPEC_CONSTANTS, named)
    if named not in profiles:
        return "MANIFEST-PROFILE: %s is no profile of the definition (%s)" % (named, ", ".join(sorted(profiles)))
    want = (str(profiles[named]["sample_bits"]), str(profiles[named]["channels"]))
    hdl = parse_params(m.get("hdl_params"))
    if hdl is None:
        return "MANIFEST-PROFILE: the packaging's parameters are %s" % m.get("hdl_params")
    got = (hdl.get("SAMPLE_BITS"), hdl.get("CHANNELS"))
    if got != want:
        return "MANIFEST-PROFILE: the packaging carries SAMPLE_BITS=%s CHANNELS=%s, not %s's %s and %s" % (
            got + (named,) + want)
    inst = parse_params(m.get("instance_params"))
    if inst is None:
        return "MANIFEST-PROFILE: the link's instance parameters are %s" % m.get("instance_params")
    if inst != hdl:
        return "MANIFEST-PROFILE: the link handed the top %s; the packaging carries %s" % (
            m.get("instance_params"), m.get("hdl_params"))
    return None


def profile_plants(named):
    """The control's plants for a manifest naming a profile: the profile changed to another of the definition's, and
    the packaging's SAMPLE_BITS and CHANNELS changed to that other's. Each must be refused MANIFEST-PROFILE."""
    profiles = definition_profiles() or {}
    others = [p for p in sorted(profiles) if p != named]
    if not others:
        return []
    o = profiles[others[0]]

    def other_values(v):
        pairs = [x.partition("=") for x in v.split(" ")]
        swap = {"SAMPLE_BITS": str(o["sample_bits"]), "CHANNELS": str(o["channels"])}
        return " ".join("%s=%s" % (k, swap.get(k, x)) for k, _s, x in pairs)

    return [("profile", "profile", lambda v: others[0], "MANIFEST-PROFILE"),
            ("hdl_params", "hdl_params", other_values, "MANIFEST-PROFILE")]


def write_manifest(a, info=None):
    """`info` is `xclbinutil --info`'s text for the image; read from the image when not given (a test gives it)."""
    out = os.path.abspath(a.out)
    xb = os.path.join(out, "undertone_%s.xclbin" % a.target)
    image = not getattr(a, "no_image", False)
    lines = []

    def put(key, value):
        lines.append("%s: %s" % (key, value))

    if image and info is None:
        info = info_of(xb)
    put("artifact", os.path.basename(xb) if image else "none")
    put("sha256", sha256_file(xb) if image else "none")
    put("bytes", os.path.getsize(xb) if image else "none")
    put("target", a.target)
    put("commit", a.commit)
    put("tree_sha256", tree_hash(os.getcwd()))
    put("platform", a.platform)
    put("part", a.part)
    put("clock_asked_mhz", a.mhz)
    clock = kernel_clock_mhz(info) if image else None
    put("kernel_clock_mhz", clock if clock is not None else ("unread" if image else "none"))
    put("started", a.started)
    if a.target == "hw":
        imp = impl_dir(out, a.target)
        rpt = first([os.path.join(imp, n) for n in ("hw_bb_locked_timing_summary_postroute_physopted.rpt",
                                                    "hw_bb_locked_timing_summary_routed.rpt",
                                                    "dr_timing_summary.rpt")])
        put("timing_report", os.path.basename(rpt) if rpt else "unread")
        if rpt:
            text = read(rpt)
            put("design_wns_ns", design_wns(text) or "unread")
            for row in intra_clock_rows(text):
                put("intra_clock", row)
        util = first(sorted(_glob(os.path.join(out, "_x_hw", "reports", "link", "imp"), "kernel_util_routed")))
        put("kernel_util_report", os.path.basename(util) if util else "unread")
        if util:
            for row in kernel_util_rows(read(util), "undertone_krnl"):
                put("kernel_util", row)
    if getattr(a, "mode", None) is not None:
        round6_fields(a, out, os.getcwd(), put, info or "", image)
    if getattr(a, "profile", None) is not None:
        profile_fields(a, out, put)
    name = "undertone_%s.%smanifest.txt" % (a.target, "place." if getattr(a, "mode", None) == "place-only" else "")
    with open(os.path.join(out, name), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 0


def _glob(folder, part):
    if not os.path.isdir(folder):
        return []
    return [os.path.join(folder, n) for n in os.listdir(folder) if part in n and n.endswith(".rpt")]


def read_manifest(path):
    fields = {}
    for line in read(path).splitlines():
        if ": " in line:
            k, v = line.split(": ", 1)
            fields.setdefault(k, v)
    return fields


def check(xclbin, manifest, info=None, commit=None):
    """Returns None when the image and its manifest agree on both fields, else the refusal's text. Given `commit`
    (round 8), the manifest must also name that commit, the whole string, or it is refused MANIFEST-COMMIT."""
    m = read_manifest(manifest)
    if m.get("sha256") != sha256_file(xclbin):
        return "MANIFEST-HASH: the image's SHA-256 is %s; the manifest says %s" % (sha256_file(xclbin), m.get("sha256"))
    clock = kernel_clock_mhz(info if info is not None else info_of(xclbin))
    if clock is None or m.get("kernel_clock_mhz") != str(clock):
        return "MANIFEST-CLOCK: the image carries a kernel clock of %s MHz; the manifest says %s" % (
            clock, m.get("kernel_clock_mhz"))
    if commit is not None and m.get("commit") != commit:
        return "MANIFEST-COMMIT: the manifest names the commit %s; the commit asked for is %s" % (m.get("commit"), commit)
    return None


def control(xclbin, manifest, scratch):
    """The right manifest accepted; one with its hash changed and one with its clock changed, each refused. Round 9:
    for a manifest that names a profile, also one with its profile changed and one with the packaging's values
    changed, each refused MANIFEST-PROFILE; for one that names none, what it was."""
    os.makedirs(scratch, exist_ok=True)
    info = info_of(xclbin)
    ok = (check(xclbin, manifest, info) or profile_check(manifest)) is None
    print("control: the image with its own manifest: %s" % ("accepted" if ok else "REFUSED, and it must not be"))
    text = read(manifest)
    plants = [("hash", "sha256", lambda v: ("0" if v[0] != "0" else "1") + v[1:], "MANIFEST-HASH"),
              ("clock", "kernel_clock_mhz", lambda v: str(int(v) + 1) if v.isdigit() else "1", "MANIFEST-CLOCK")]
    named = read_manifest(manifest).get("profile")
    if named is not None:
        more = profile_plants(named)
        ok = ok and len(more) == 2
        plants += more
    for name, key, change, refusal in plants:
        planted = []
        for line in text.splitlines():
            k, _sep, v = line.partition(": ")
            planted.append("%s: %s" % (k, change(v)) if k == key else line)
        p = os.path.join(scratch, "planted-%s.manifest.txt" % name)
        shutil.copyfile(manifest, p)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(planted) + "\n")
        said = check(xclbin, p, info) or profile_check(p)
        good = said is not None and said.startswith(refusal + ":")
        print("control: the manifest with its %s changed: %s" % (name, said or "accepted"))
        ok = ok and good
    print("CONTROL-DETECTED %s planted manifests refused by name, and the right one accepted" % (
        "both" if len(plants) == 2 else "all %d" % len(plants)) if ok else "CONTROL-FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    w = sub.add_parser("write")
    for k in ("--out", "--target", "--mhz", "--commit", "--started", "--platform", "--part"):
        w.add_argument(k, required=True)
    # Round 6 (BLD): the build's options, each recorded; given by hw/build.sh, all of them or none.
    for k in ("--mode", "--impl-options", "--floorplan", "--strategy", "--reference", "--synth-jobs", "--watch",
              "--floor-mib", "--end-after-min", "--past-refusal", "--threshold", "--from-step", "--vpp-exit"):
        w.add_argument(k, default=None)
    w.add_argument("--no-image", action="store_true")
    w.add_argument("--profile", default=None)   # round 9 (S24B): given by hw/build.sh always, after the rest
    o = sub.add_parser("ooc")
    o.add_argument("--util", required=True)
    o.add_argument("--timing", required=True)
    c = sub.add_parser("check")
    c.add_argument("--xclbin", required=True)
    c.add_argument("--manifest", required=True)
    c.add_argument("--commit", default=None)    # round 8 (PROV): the build the day wants, the whole commit
    c.add_argument("--profile", default=None)   # round 9 (S24B): the profile the day wants
    k = sub.add_parser("control")
    k.add_argument("--xclbin", required=True)
    k.add_argument("--manifest", required=True)
    k.add_argument("--scratch", required=True)
    a = ap.parse_args()
    if a.what == "write":
        given = [k for k in ROUND6 if getattr(a, k) is not None]
        if given and len(given) != len(ROUND6):
            ap.error("the build's options come all together or not at all; missing: %s"
                     % ", ".join("--" + k.replace("_", "-") for k in ROUND6 if getattr(a, k) is None))
        return write_manifest(a)
    if a.what == "ooc":
        return ooc(a)
    if a.what == "check":
        said = check(a.xclbin, a.manifest, commit=a.commit)
        if said is None:
            said = profile_check(a.manifest, a.profile)
        ok = "OK manifest: the image's SHA-256 and kernel clock are the manifest's"
        if a.commit is not None:
            ok += ", and it names the commit asked for, %s" % a.commit
        named = read_manifest(a.manifest).get("profile")
        if named is not None:
            ok += ", and its profile, %s, is the packaging's and the link's" % named
        print(ok if said is None else "REFUSED %s" % said)
        return 0 if said is None else 1
    return control(a.xclbin, a.manifest, a.scratch)


if __name__ == "__main__":
    sys.exit(main())
