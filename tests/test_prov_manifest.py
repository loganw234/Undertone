"""D0's gate "provenance", part A: what a build's manifest carries, and the check of an image against it
(hw/manifest.py), held without an image or a tool.

D0's row (section 9), in its own words. What it holds: "a bitstream carries its commit, its clock as applied and
its timing result". Its negative control: "a bitstream from another build must be refused, and the right one
accepted". The way it could pass while testing nothing: "a manifest written by hand; a checker that refuses
everything". Part B, tests/test_prov_tree.py, holds a recorded manifest's commit against the tree its build hashed.

THE BUILDS are made here as hw/build.sh makes them. Each is a tree (rtl/, hw/, spec/ and BUILD_COMMIT) and an out
folder as a link leaves it: a stand-in image (bytes of this file's own, a length of its own for each build), the
build's real routed timing summary as cut in vectors/prov/, and the manifest written by hw/manifest.py's own writer,
run at the tree's root with the arguments hw/build.sh hands it and no `info`, so that the writer asks xclbinutil for
the image's text as on the box. xclbinutil is stood in for by StandIn: for an image file it answers the real
`xclbinutil --info` text of the build whose bytes the file holds, looked up by the file's SHA-256, and an error line
for any other bytes. The writer and the check reach the image only through it.
  l-r1     round 7's card image, the full link of 9bd2915: asked 100, DATA_CLK 100 (vectors/prov/info-l-r1.txt)
  e67967d  round 5's learner image, loaded on round 5's and round 6's card days: asked 100, DATA_CLK 93, achieved
           93.9, the clock v++ lowered (vectors/bld/info-e67967d.txt), its kernel clock's slack -0.649 ns
  noclk    a stand-in whose text has no kernel clock: l-r1's text with DATA_CLK and KERNEL_CLK renamed, made here
Every figure in FACTS was read by hand from the frozen text named beside it, not by the code it judges.

THE GATE'S FUNCTIONS g1 to g6 and g8 are each called by a test_gate_ with hw/manifest.py as it is, and by the
controls with copies of it broken one way each: a wrapper, or the file's text with one change, loaded under a
module name of its own. docs/rtl/prov.md has the table of what each catches that no other does.

WHAT THIS CANNOT SEE. No image and no xclbinutil run here: the bytes are stand-ins, and the text is real images'
text paired with them by this file, not read from them. The commit and the slack are the build's word, checked
against nothing in the image, so `check` accepts a manifest with either written by hand, given the right hash and
clock: the first control pins that. An image and its own manifest of another build agree, and are accepted unless
the day names its commit (`check --commit`, g8). The check of a real image is hw/manifest.py check and control,
run on the box.
"""
import argparse
import hashlib
import importlib.util
import io
import os
import shutil
import sys
import types
from contextlib import redirect_stdout
from unittest import mock

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
import manifest  # noqa: E402

PROV = os.path.join(ROOT, "vectors", "prov")
BLD = os.path.join(ROOT, "vectors", "bld")
SOURCE = os.path.join(ROOT, "hw", "manifest.py")
ROUTED = "hw_bb_locked_timing_summary_routed.rpt"
IMPL = ("_x_hw", "link", "vivado", "vpl", "prj", "prj.runs", "impl_1")
ASKED = "100"
PLATFORM = "xilinx_u50_gen3x16_xdma_5_202210_1"        # hw/build.sh's PLATFORM and PART
PART = "xcu50-fsvh2104-2-e"
KERNEL = "clk_kernel_00_unbuffered_net"                # the kernel clock's name in the timing reports (trap 20)

FACTS = {
    "l-r1": dict(
        commit="9bd291595a77864f527943eabd9cbc1eebd15ae2",
        info=(PROV, "info-l-r1.txt"),                  # DATA_CLK "Frequency: 100 MHz"
        timing="timing-l-r1.txt",
        recorded="manifest-l-r1.txt",
        applied="100",
        design_wns="0.055",                            # the first row under "Design Timing Summary"
        kernel_row=KERNEL + " 0.169 0.000 0 285968 0.010 0.000 0 285968 4.300 0.000 0 73147"),
    "e67967d": dict(
        commit="e67967d7ae7974eb785c598418613d4722dad29c",
        info=(BLD, "info-e67967d.txt"),                # DATA_CLK "Frequency: 93 MHz"; "Achieved Freq:  93.9 MHz"
        timing="timing-e67967d.txt",
        recorded="manifest-e67967d.txt",
        applied="93",
        design_wns="-0.649",
        kernel_row=KERNEL + " -0.649 -2974.292 10494 283488 0.005 0.000 0 283488 4.300 0.000 0 72878"),
}
REAL = ("l-r1", "e67967d")
OK_LINE = "OK manifest: the image's SHA-256 and kernel clock are the manifest's"
# The fields of the manifest that say where an image came from, written in every manifest since round 3; and the
# clocks round 6 added, compared where the box's manifest has them.
PROVENANCE = ("target", "commit", "platform", "part", "clock_asked_mhz", "kernel_clock_mhz", "timing_report",
              "design_wns_ns")
CLOCKS = ("kernel_clock_requested_mhz", "kernel_clock_achieved_mhz", "system_clocks", "hbm_clock_mhz")


def vec(folder, name):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return f.read()


# noclk's text: l-r1's with both scalable kernel clocks renamed, so that no reader of either name reads a clock.
NOCLK_TEXT = vec(PROV, "info-l-r1.txt").replace("DATA_CLK", "OTHER_CLK").replace("KERNEL_CLK", "ANOTHER_CLK")

# The check's refusals as hw/manifest.py check prints them, each naming its two values.
REFUSALS = {"MANIFEST-HASH": "MANIFEST-HASH: the image's SHA-256 is %s; the manifest says %s",
            "MANIFEST-CLOCK": "MANIFEST-CLOCK: the image carries a kernel clock of %s MHz; the manifest says %s",
            "MANIFEST-COMMIT": "MANIFEST-COMMIT: the manifest names the commit %s; the commit asked for is %s"}


def refused(name, *values):
    """What `hw/manifest.py check` returns and prints for that refusal: (1, its line)."""
    return 1, "REFUSED %s\n" % (REFUSALS[name] % values)


def sha_of(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class StandIn:
    """`xclbinutil --info --input FILE`, stood in for: the text of the build whose bytes the file holds."""

    def __init__(self):
        self.texts = {}

    def know(self, data, text):
        self.texts[hashlib.sha256(data).hexdigest()] = text

    def __call__(self, xclbin):
        return self.texts.get(sha_of(xclbin), "ERROR: [XCLBINUTIL] %s is not an image this stand-in knows\n" % xclbin)


def copy_of_manifest(where, label, changes=()):
    """hw/manifest.py's text with each (old, new) made once, loaded under a module name of its own. A change whose
    text is not found exactly once is refused by name, PLANT-DOES-NOT-APPLY: the copy would not be the fault named."""
    with open(SOURCE, encoding="utf-8") as f:
        text = f.read()
    for old, new in changes:
        if text.count(old) != 1:
            pytest.fail("PLANT-DOES-NOT-APPLY: %r is in hw/manifest.py %d time(s), not once" % (old, text.count(old)))
        text = text.replace(old, new)
    path = os.path.join(str(where), "manifest_%s.py" % label)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("manifest_%s" % label, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build_args(out, commit):
    """What hw/build.sh hands `hw/manifest.py write` for a link with no option (since round 7, the split)."""
    return argparse.Namespace(out=out, target="hw", mhz=ASKED, commit=commit, started="2026-12-02T12:00:00-07:00",
                              platform=PLATFORM, part=PART, mode="full",
                              impl_options="clock=100 floorplan=split strategy=default reference=none "
                                           "synth_jobs=default",
                              floorplan="split", strategy="default", reference="none", synth_jobs="default",
                              watch="off", floor_mib="none", end_after_min="none", past_refusal="no",
                              threshold="ruled", from_step="none", vpp_exit="0", no_image=False)


def make_builds(base, writer, stand_in):
    """Each build's tree and out folder, and its manifest written by `writer`'s write_manifest at the tree's root,
    as the last step of hw/build.sh writes it. l-r1's build also gets `changed`: its image with one byte changed,
    of the same length, whose text the stand-in gives as l-r1's (a byte of the bitstream is in no header)."""
    builds, here = {}, os.getcwd()
    try:
        for i, name in enumerate(REAL + ("noclk",)):
            tree, out = os.path.join(base, name, "tree"), os.path.join(base, name, "out")
            for top in ("rtl", "hw", "spec"):
                os.makedirs(os.path.join(tree, top))
                with open(os.path.join(tree, top, "a.txt"), "w", encoding="utf-8", newline="\n") as f:
                    f.write("the tree of build %s, %s/\n" % (name, top))
            commit = FACTS[name]["commit"] if name in FACTS else "c" * 40
            with open(os.path.join(tree, "BUILD_COMMIT"), "w", encoding="utf-8", newline="\n") as f:
                f.write(commit + "\n")
            impl = os.path.join(out, *IMPL)
            os.makedirs(impl)
            data = ("the stand-in image of build %s\n" % name).encode() * (40 + 7 * i)
            image = os.path.join(out, "undertone_hw.xclbin")
            with open(image, "wb") as f:
                f.write(data)
            if name in FACTS:
                stand_in.know(data, vec(*FACTS[name]["info"]))
                shutil.copyfile(os.path.join(PROV, FACTS[name]["timing"]), os.path.join(impl, ROUTED))
            else:
                stand_in.know(data, NOCLK_TEXT)
            os.chdir(tree)                                         # hw/build.sh runs from the tree's root
            with open("BUILD_COMMIT", encoding="utf-8") as f:
                given = f.read().strip()                           # COMMIT=$(cat BUILD_COMMIT)
            with redirect_stdout(io.StringIO()):
                writer.write_manifest(build_args(out, given))
            builds[name] = types.SimpleNamespace(image=image, manifest=os.path.join(out, "undertone_hw.manifest.txt"),
                                                 commit=commit, tree=tree, out=out, changed=None,
                                                 recorded=os.path.join(PROV, FACTS[name]["recorded"])
                                                 if name in FACTS else None)
    finally:
        os.chdir(here)
    x = builds["l-r1"]
    with open(x.image, "rb") as f:
        data = bytearray(f.read())
    data[len(data) // 2] ^= 0x01
    x.changed = os.path.join(base, "l-r1", "one-byte-changed.xclbin")
    with open(x.changed, "wb") as f:
        f.write(bytes(data))
    stand_in.know(bytes(data), vec(*FACTS["l-r1"]["info"]))
    return builds


@pytest.fixture
def stand_in(monkeypatch):
    s = StandIn()
    monkeypatch.setattr(manifest, "info_of", s)
    return s


@pytest.fixture
def builds(tmp_path, stand_in):
    return make_builds(str(tmp_path / "builds"), manifest, stand_in)


def command(m, *args):
    """hw/manifest.py's command line, in process: (what main returns, what it printed)."""
    buf = io.StringIO()
    with mock.patch.object(sys, "argv", ["manifest.py"] + [str(a) for a in args]), redirect_stdout(buf):
        rc = m.main()
    return rc, buf.getvalue()


def fields(path):
    """Every `key: value` line of a manifest, in order, read by this file's own code."""
    with open(path, encoding="utf-8") as f:
        return [tuple(line.split(": ", 1)) for line in f.read().splitlines() if ": " in line]


def first(path, key):
    for k, v in fields(path):
        if k == key:
            return v
    return None


def rows(path):
    return [v for k, v in fields(path) if k == "intra_clock"]


def rewritten(path, where, prefix, line):
    """A copy of a manifest with its first line that starts with `prefix` written by hand as `line`, or taken out
    when `line` is None. A prefix found on no line is refused by name."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    at = [i for i, text in enumerate(lines) if text.startswith(prefix)]
    if not at:
        pytest.fail("PLANT-DOES-NOT-APPLY: no line of %s starts with %r" % (path, prefix))
    lines = lines[:at[0]] + ([line] if line is not None else []) + lines[at[0] + 1:]
    with open(where, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return where


def with_field(path, where, key, value):
    """A copy of a manifest whose first `key` line says `value`, written there, or added at the end if it has none."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    at = [i for i, text in enumerate(lines) if text.startswith(key + ": ")]
    if at:
        lines[at[0]] = "%s: %s" % (key, value)
    else:
        lines.append("%s: %s" % (key, value))
    with open(where, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return where


def checked(m, image, manifest_path, commit=None):
    """`hw/manifest.py check` on the command line, as the box runs it: (what it returns, what it printed)."""
    return command(m, "check", "--xclbin", image, "--manifest", manifest_path,
                   *(["--commit", commit] if commit is not None else []))


def tree_rule(root):
    """The rule of hw/manifest.py's tree_hash, written here: SHA-256 over every file under rtl/, hw/ and spec/, its
    path, a zero byte, its bytes, a zero byte, sorted by path; __pycache__ and .pyc left out."""
    found = []
    for top in ("rtl", "hw", "spec"):
        for base, _dirs, files in os.walk(os.path.join(root, top)):
            for n in files:
                p = os.path.relpath(os.path.join(base, n), root).replace(os.sep, "/")
                if "__pycache__" not in p.split("/") and not p.endswith(".pyc"):
                    found.append(p)
    h = hashlib.sha256()
    for p in sorted(found):
        with open(os.path.join(root, p), "rb") as f:
            h.update(p.encode() + b"\0" + f.read() + b"\0")
    return h.hexdigest()


# ---------------------------------------------------------------- the gate's functions

def g1_the_right_image_is_accepted(m, b, where):
    """Each build's image against the manifest its build wrote, as the box runs it: the command prints its OK line
    and returns 0, which it does only when `check` gives None."""
    assert [checked(m, b[n].image, b[n].manifest) for n in REAL] == [(0, OK_LINE + "\n")] * len(REAL)


def g2_an_image_from_another_build_is_refused(m, b, where):
    """Each build's image against the other's manifest, and l-r1's image with one byte changed (the same length)
    against its own: each refused MANIFEST-HASH, naming the image's SHA-256 and the manifest's, with exit 1."""
    x = b["l-r1"]
    cases = [(b[other].image, b[this].manifest) for this, other in (REAL, REAL[::-1])] + [(x.changed, x.manifest)]
    assert [checked(m, image, mf) for image, mf in cases] == [
        refused("MANIFEST-HASH", sha_of(image), first(mf, "sha256")) for image, mf in cases]


def g3_a_clock_that_is_not_the_images_is_refused(m, b, where):
    """e67967d's image against its manifest with the clock written as the clock asked, 100, where the image carries
    93; and noclk's image, whose clock no reader can read, against the manifest its build wrote and against one
    saying None: each refused MANIFEST-CLOCK, naming the image's clock and the manifest's, with exit 1."""
    x, n = b["e67967d"], b["noclk"]
    hand = with_field(x.manifest, os.path.join(where, "g3-clock-asked.txt"), "kernel_clock_mhz", ASKED)
    none = with_field(n.manifest, os.path.join(where, "g3-none.txt"), "kernel_clock_mhz", "None")
    assert [checked(m, x.image, hand), checked(m, n.image, n.manifest), checked(m, n.image, none)] == [
        refused("MANIFEST-CLOCK", 93, 100), refused("MANIFEST-CLOCK", None, "unread"),
        refused("MANIFEST-CLOCK", None, "None")]


def g4_the_manifest_carries_its_builds_provenance(m, b, where):
    for name in REAL:
        x, f = b[name], FACTS[name]
        assert first(x.manifest, "commit") == f["commit"], name
        assert first(x.manifest, "tree_sha256") == tree_rule(x.tree), name
        assert first(x.manifest, "clock_asked_mhz") == ASKED, name
        assert first(x.manifest, "kernel_clock_mhz") == f["applied"], name         # as applied, not as asked
        assert first(x.manifest, "timing_report") == ROUTED, name
        assert first(x.manifest, "design_wns_ns") == f["design_wns"], name
        assert [r for r in rows(x.manifest) if r.split()[0] == KERNEL] == [f["kernel_row"]], name


def g5_the_manifest_made_here_is_the_one_the_box_wrote(m, b, where):
    for name in REAL:
        here, there = b[name].manifest, b[name].recorded
        for key in PROVENANCE:
            assert first(here, key) == first(there, key) is not None, (name, key)
        for key in CLOCKS:
            if first(there, key) is not None:
                assert first(here, key) == first(there, key), (name, key)
        assert rows(here) == rows(there) != [], name


CONTROL_LINES = ("control: the image with its own manifest: accepted",
                 "control: the manifest with its hash changed: MANIFEST-HASH: ",
                 "control: the manifest with its clock changed: MANIFEST-CLOCK: ",
                 "CONTROL-DETECTED both planted manifests refused by name, and the right one accepted")


def g6_the_boxs_own_control(m, b, where):
    """hw/manifest.py control, run here on each build's image and manifest with the stand-in: the right image
    accepted, the manifest with its hash changed refused MANIFEST-HASH, the one with its clock changed refused
    MANIFEST-CLOCK, CONTROL-DETECTED, and 0 returned. The planted lines are compared to their refusal's name."""
    got = []
    for name in REAL:
        x, buf = b[name], io.StringIO()
        with redirect_stdout(buf):
            rc = m.control(x.image, x.manifest, os.path.join(where, "g6-control-" + name))
        lines = buf.getvalue().splitlines()
        got.append((rc, lines[:1], [t[:len(CONTROL_LINES[1])] for t in lines[1:2]],
                    [t[:len(CONTROL_LINES[2])] for t in lines[2:3]], lines[3:]))
    assert got == [(0, [CONTROL_LINES[0]], [CONTROL_LINES[1]], [CONTROL_LINES[2]], [CONTROL_LINES[3]])] * len(REAL)


def g8_given_the_days_commit_another_builds_image_and_manifest_are_refused(m, b, where):
    """`check --commit C` (round 8): l-r1's image and manifest with l-r1's commit accepted, the command saying so;
    e67967d's image with its own manifest accepted without a commit (they agree) and refused MANIFEST-COMMIT with
    l-r1's; l-r1's own refused for any C but its whole commit as written (seven characters, one short, none, upper
    case, a space after); and another build's image against l-r1's manifest refused MANIFEST-HASH first."""
    day, x, y = FACTS["l-r1"]["commit"], b["l-r1"], b["e67967d"]
    cases = [((x.image, x.manifest, day), (0, "%s, and it names the commit asked for, %s\n" % (OK_LINE, day))),
             ((y.image, y.manifest, None), (0, OK_LINE + "\n")),
             ((y.image, y.manifest, day), refused("MANIFEST-COMMIT", first(y.manifest, "commit"), day))]
    cases += [((x.image, x.manifest, asked), refused("MANIFEST-COMMIT", first(x.manifest, "commit"), asked))
              for asked in (day[:7], day[:-1], "", day.upper(), day + " ")]
    cases.append(((y.image, x.manifest, day), refused("MANIFEST-HASH", sha_of(y.image), first(x.manifest, "sha256"))))
    assert [checked(m, *args) for args, _want in cases] == [want for _args, want in cases]


GATE = (("G1", g1_the_right_image_is_accepted), ("G2", g2_an_image_from_another_build_is_refused),
        ("G3", g3_a_clock_that_is_not_the_images_is_refused), ("G4", g4_the_manifest_carries_its_builds_provenance),
        ("G5", g5_the_manifest_made_here_is_the_one_the_box_wrote), ("G6", g6_the_boxs_own_control),
        ("G8", g8_given_the_days_commit_another_builds_image_and_manifest_are_refused))
ALL_PASS = {name: "pass" for name, _fn in GATE}


def verdicts(m, b, where):
    """Each of the gate's functions on (m, b): "pass", or "caught" when it fails an assertion. Anything else raised
    is not a catch, and propagates."""
    out = {}
    for name, fn in GATE:
        folder = os.path.join(str(where), name)
        os.makedirs(folder, exist_ok=True)
        try:
            fn(m, b, folder)
            out[name] = "pass"
        except AssertionError:
            out[name] = "caught"
    print("verdicts: %s" % " ".join("%s=%s" % kv for kv in sorted(out.items())))
    return out


def caught(*names):
    return dict(ALL_PASS, **{n: "caught" for n in names})


# ---------------------------------------------------------------- the gate

def test_gate_provenance__the_right_image_is_accepted_against_the_manifest_its_build_wrote(builds, tmp_path):
    g1_the_right_image_is_accepted(manifest, builds, str(tmp_path))


def test_gate_provenance__an_image_from_another_build_is_refused_by_name(builds, tmp_path):
    g2_an_image_from_another_build_is_refused(manifest, builds, str(tmp_path))


def test_gate_provenance__a_clock_that_is_not_the_one_the_image_carries_is_refused_by_name(builds, tmp_path):
    g3_a_clock_that_is_not_the_images_is_refused(manifest, builds, str(tmp_path))


def test_gate_provenance__the_manifest_carries_its_builds_commit_clock_as_applied_and_timing_result(builds, tmp_path):
    g4_the_manifest_carries_its_builds_provenance(manifest, builds, str(tmp_path))


def test_gate_provenance__the_manifest_made_here_is_the_one_the_box_wrote_for_that_build(builds, tmp_path):
    g5_the_manifest_made_here_is_the_one_the_box_wrote(manifest, builds, str(tmp_path))


def test_gate_provenance__the_boxs_own_control_accepts_the_right_image_and_refuses_both_plants(builds, tmp_path):
    g6_the_boxs_own_control(manifest, builds, str(tmp_path))


def test_gate_provenance__given_the_days_commit_another_builds_image_and_manifest_are_refused(builds, tmp_path):
    g8_given_the_days_commit_another_builds_image_and_manifest_are_refused(manifest, builds, str(tmp_path))


def test_gate_provenance__the_check_as_it_is_passes_every_function_and_a_copy_of_it_does_too(builds, stand_in,
                                                                                               tmp_path):
    """The controls below judge broken copies of hw/manifest.py by `verdicts`; an unchanged copy must give what the
    file itself gives (the tests above), every function passing, or a control's verdict would be the copying's."""
    m = copy_of_manifest(tmp_path, "unchanged")
    m.info_of = stand_in
    assert verdicts(m, builds, tmp_path / "copy") == ALL_PASS


# ---------------------------------------------------------------- the controls

# (what is written by hand; the prefix of the line written; the line, from the build and the other build, or None
# to take the line out; the gate's functions that must catch it; whether `check` on the box accepts the manifest)
HAND = (
    ("sha256: another build's", "sha256: ",
     lambda x, y: "sha256: " + first(y.manifest, "sha256"), {"G1"}, False),
    ("sha256: taken out", "sha256: ", None, {"G1"}, False),
    ("kernel_clock_mhz: one more than the image's", "kernel_clock_mhz: ",
     lambda x, y: "kernel_clock_mhz: %d" % (int(first(x.manifest, "kernel_clock_mhz")) + 1), {"G1", "G4", "G5"}, False),
    ("kernel_clock_mhz: taken out", "kernel_clock_mhz: ", None, {"G1", "G4", "G5"}, False),
    ("commit: the other build's", "commit: ", lambda x, y: "commit: " + y.commit, {"G4", "G5"}, True),
    ("commit: taken out", "commit: ", None, {"G4", "G5"}, True),
    ("design_wns_ns: written by hand", "design_wns_ns: ", lambda x, y: "design_wns_ns: 1.000", {"G4", "G5"}, True),
    ("design_wns_ns: taken out", "design_wns_ns: ", None, {"G4", "G5"}, True),
    ("the kernel clock's row: its slack written by hand", "intra_clock: %s " % KERNEL,
     lambda x, y: "intra_clock: %s 9.999 %s" % (KERNEL, " ".join(
         [r for r in rows(x.manifest) if r.split()[0] == KERNEL][0].split()[2:])), {"G4", "G5"}, True),
    ("the kernel clock's row: taken out", "intra_clock: %s " % KERNEL, None, {"G4", "G5"}, True),
)


def test_control_provenance__a_manifest_with_one_field_written_by_hand_is_caught(builds, tmp_path):
    """D0's "a manifest written by hand": each build's manifest, one field at a time written by hand or taken out.
    The hash and the clock are caught by the check itself (g1). The commit and the slack are caught only by the
    gate's reading of what the build gave (g4, g5): `check`, as on the box, ACCEPTS such a manifest, which this
    asserts, so that the stated limit is held by a test."""
    for name in REAL:
        x, y = builds[name], builds[REAL[1] if name == REAL[0] else REAL[0]]
        for i, (what, prefix, line, must, accepted) in enumerate(HAND):
            hand = rewritten(x.manifest, str(tmp_path / ("hand-%s-%d.txt" % (name, i))), prefix,
                             line(x, y) if line else None)
            b = dict(builds, **{name: types.SimpleNamespace(**dict(vars(x), manifest=hand))})
            v = verdicts(manifest, b, tmp_path / ("v-%s-%d" % (name, i)))
            assert {n for n in ("G1", "G4", "G5") if v[n] == "caught"} == must, (name, what, v)
            said = manifest.check(x.image, hand)
            assert (said is None) == accepted, (name, what, said)
            if not accepted:
                want = "MANIFEST-HASH: " if prefix == "sha256: " else "MANIFEST-CLOCK: "
                assert said.startswith(want), (name, what, said)


def test_control_provenance__a_box_record_with_a_field_written_by_hand_is_caught_by_the_writer_here(builds, tmp_path):
    """g5's half of the gate: a manifest the box wrote, with one field of where its image came from (or the kernel
    clock's row, or a round 6 clock) written by hand. The writer here, on that build's own text, does not give it.
    Only g5 reads the box's records, so only g5 catches it. A round 6 clock taken out of a record is not seen: round
    5's records have none, and g5 compares them where the record has them."""
    for name in REAL:
        x = builds[name]
        plants = [(key + ": ", key + ": written by hand") for key in PROVENANCE]
        plants.append(("intra_clock: %s " % KERNEL, "intra_clock: %s written by hand" % KERNEL))
        plants += [(key + ": ", key + ": written by hand") for key in CLOCKS if first(x.recorded, key) is not None]
        assert len(plants) == (13 if name == "l-r1" else 9), (name, len(plants))
        for i, (prefix, line) in enumerate(plants):
            record = rewritten(x.recorded, str(tmp_path / ("record-%s-%d.txt" % (name, i))), prefix, line)
            b = dict(builds, **{name: types.SimpleNamespace(**dict(vars(x), recorded=record))})
            assert verdicts(manifest, b, tmp_path / ("v-%s-%d" % (name, i))) == caught("G5"), (name, prefix)


def test_control_provenance__a_checker_that_refuses_everything_is_caught_by_the_acceptance(builds, stand_in,
                                                                                            tmp_path):
    """D0's "a checker that refuses everything": every image refused, those the check refuses under the check's own
    words and the right one as MANIFEST-HASH. Only the acceptances see it (g1; g6's and g8's first steps)."""
    m = copy_of_manifest(tmp_path, "refuses_everything")
    m.info_of = stand_in
    real = m.check

    def refuses_everything(xclbin, manifest_path, info=None, commit=None):
        return real(xclbin, manifest_path, info, commit) or (
            "MANIFEST-HASH: the image's SHA-256 is %s; the manifest says %s" % (m.sha256_file(xclbin), "0" * 64))

    m.check = refuses_everything
    assert verdicts(m, builds, tmp_path / "v") == caught("G1", "G6", "G8")


def test_control_provenance__a_checker_that_accepts_everything_is_caught_by_the_refusals(builds, stand_in, tmp_path):
    m = copy_of_manifest(tmp_path, "accepts_everything")
    m.info_of = stand_in
    m.check = lambda xclbin, manifest_path, info=None, commit=None: None
    assert verdicts(m, builds, tmp_path / "v") == caught("G2", "G3", "G6", "G8")


# Each (label, a text of hw/manifest.py, what it is made, the gate's functions that must catch it, and no other).
PLANTS = (
    # the check's comparisons, each taken out alone, or made another way
    ("hash_out", '    if m.get("sha256") != sha256_file(xclbin):\n', "    if False:\n", ("G2", "G6", "G8")),
    ("clock_out", '    if clock is None or m.get("kernel_clock_mhz") != str(clock):\n', "    if False:\n",
     ("G3", "G6")),
    ("none_out", 'if clock is None or m.get("kernel_clock_mhz")', 'if m.get("kernel_clock_mhz")', ("G3",)),
    ("by_size", 'if m.get("sha256") != sha256_file(xclbin):', 'if m.get("bytes") != str(os.path.getsize(xclbin)):',
     ("G2", "G6")),
    # its refusal naming the two hashes the wrong way round; its command exiting 0 on a refusal
    ("hash_named_swapped", '% (sha256_file(xclbin), m.get("sha256"))', '% (m.get("sha256"), sha256_file(xclbin))',
     ("G2", "G8")),
    ("exits_0", "        return 0 if said is None else 1\n", "        return 0\n", ("G2", "G3", "G8")),
    # the box's control returning 1 when it has detected both plants
    ("control_exits_1", "    return 0 if ok else 1\n", "    return 1\n", ("G6",)),
    # the writer: the tree hashed without spec/; the clock applied written as the clock asked; no timing report named
    ("tree_without_spec", '    for top in ("rtl", "hw", "spec"):\n', '    for top in ("rtl", "hw"):\n', ("G4",)),
    ("asked_written_as_applied", '    put("clock_asked_mhz", a.mhz)\n',
     '    put("clock_asked_mhz", kernel_clock_mhz(info) if image else None)\n', ("G4", "G5")),
    ("timing_report_unread", '        put("timing_report", os.path.basename(rpt) if rpt else "unread")\n',
     '        put("timing_report", "unread")\n', ("G4", "G5")),
)


@pytest.mark.parametrize("label,old,new,want", PLANTS, ids=[p[0] for p in PLANTS])
def test_control_provenance__a_copy_of_the_tool_broken_one_way_is_caught_by_the_functions_named(
        stand_in, tmp_path, label, old, new, want):
    """A copy of hw/manifest.py with one change, which writes the builds' manifests and checks them, as the one file
    does both on the box: the functions named catch it, and every other passes."""
    m = copy_of_manifest(tmp_path, label, [(old, new)])
    m.info_of = stand_in
    b = make_builds(str(tmp_path / "builds"), m, stand_in)
    assert verdicts(m, b, tmp_path / "v") == caught(*want)


def test_control_provenance__a_reader_of_the_wrong_clock_is_caught_by_the_clock_carried_and_not_by_the_hash(
        stand_in, tmp_path):
    """The writer and the check share one reader (hw/manifest.py's stated limit). The reader of KERNEL_CLK, the fault
    mended in 68989eb, writes 500 and checks 500: the acceptance and the hash's refusal pass, and only the gate's
    reading of the clock against the image's text by hand catches it (g3's named clock, g4, g5). A writer that writes
    the clock asked as the clock applied is caught by the acceptance on e67967d as well."""
    reader = copy_of_manifest(tmp_path, "kernel_clk", [(
        r'r"Name:\s+DATA_CLK\s*\n\s*Index:\s+\d+\s*\n\s*Type:\s+DATA\s*\n',
        r'r"Name:\s+KERNEL_CLK\s*\n\s*Index:\s+\d+\s*\n\s*Type:\s+KERNEL\s*\n')])
    reader.info_of = stand_in
    b = make_builds(str(tmp_path / "kernel_clk_builds"), reader, stand_in)
    assert first(b["e67967d"].manifest, "kernel_clock_mhz") == "500"
    assert verdicts(reader, b, tmp_path / "v1") == caught("G3", "G4", "G5")
    # Had the box's records been written by the same reader, as round 3's third link's was (kernel_clock_mhz: 500),
    # the comparison with them would agree: only the figures read by hand (g3's named clock, g4) are left to see it.
    for name in REAL:
        b[name].recorded = rewritten(b[name].recorded, str(tmp_path / ("record-500-%s.txt" % name)),
                                     "kernel_clock_mhz: ", "kernel_clock_mhz: 500")
    assert verdicts(reader, b, tmp_path / "v1r") == caught("G3", "G4")
    asked = copy_of_manifest(tmp_path, "clock_asked", [(
        '    put("kernel_clock_mhz", clock if clock is not None else ("unread" if image else "none"))\n',
        '    put("kernel_clock_mhz", a.mhz)\n')])
    asked.info_of = stand_in
    b = make_builds(str(tmp_path / "clock_asked_builds"), asked, stand_in)
    assert first(b["e67967d"].manifest, "kernel_clock_mhz") == "100"
    assert verdicts(asked, b, tmp_path / "v2") == caught("G1", "G3", "G4", "G5", "G6", "G8")


PREFIX = 'm.get("commit") != commit'
DAYS = (
    ("commit_out", '    if commit is not None and %s:\n' % PREFIX, "    if False:\n"),
    ("commit_by_prefix", PREFIX, 'not str(m.get("commit")).startswith(commit)'),
)


@pytest.mark.parametrize("label,old,new", DAYS, ids=[d[0] for d in DAYS])
def test_control_provenance__check_commit_with_its_comparison_taken_out_or_loosened_is_caught(builds, stand_in,
                                                                                               tmp_path, label, old,
                                                                                               new):
    """X1's control (the lead's ruling, 2026-12-02 08:13): `check --commit` with its comparison taken out accepts
    another build's image and manifest; compared by prefix, it accepts seven characters, or none. Only g8 sees
    either; every other function passes."""
    m = copy_of_manifest(tmp_path, label, [(old, new)])
    m.info_of = stand_in
    assert verdicts(m, builds, tmp_path / "v") == caught("G8")
