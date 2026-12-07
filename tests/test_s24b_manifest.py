"""hw/manifest.py's profile (parcel S24B, round 9; docs/rtl/s24b.md): the writer's four fields, `check`'s
MANIFEST-PROFILE with and without `--profile`, and `control`'s two more plants. Held without an image or a tool.

THE READINGS. A manifest of round 9 names the profile its build was asked for, and copies two readings: `hdl_params`,
the packaging's lines that begin `HDLPARAM: ` (hw/package_kernel.tcl prints one a parameter of the IP), and
`instance_params`, what the link's IP instance hands the top, read from each wrapper v++ writes,
`ulp_undertone_krnl_1_0.sv`, under the link's generated project. Their known answers here are worked by hand from
two vectors, never by the reader they judge:
  vectors/s24b/package-l-r8a-112-136.log  round 8's own packaging log, lines 112 to 136, cut: its echo of the
                                          print at lines 8 and 9 (a line that holds `HDLPARAM: ` and is not one)
                                          and its eleven HDLPARAM lines at 11 to 21
  vectors/s24b/instance-form-l-r8a.sv     a wrapper written by hand in the form of round 8's (sources.json)
An s24x3 packaging's log and wrapper are made here from those by changing SAMPLE_BITS's and CHANNELS's two lines
each, to the definition's s24x3 (spec/constants.py, never retyped): the lead's probe of 2026-12-07 on the box showed
that Vivado prints them so (docs/rtl/s24b.md); the wrapper under s24x3 is not yet seen (the box's placement shows it).

THE BUILDS are out folders as a link leaves them, each with a stand-in image (bytes of its own), a package.log, the
wrapper in synth/ and sim/ as v++ 2022.2 writes it (or none), and the manifest written by the writer under test,
run at a small tree's root with what hw/build.sh hands it, `--profile` last. xclbinutil is stood in for by round 7's
card image's real text (vectors/prov/info-l-r1.txt, DATA_CLK 100) for every image here: the profile is no part of
that text (round 8's image's info names no HDL parameter, docs/rtl/s24b.md).

THE FUNCTIONS r1 and p1 to p8 are each run on hw/manifest.py as it is (every one passes) and on copies of it broken
one way each, loaded under a module name of their own, with SPEC_CONSTANTS pointed at this tree's definition (a copy
in a temporary folder has no spec/ beside it). Each copy is caught by exactly the functions named for it.

WHAT THIS CANNOT SEE. Vivado and v++ (their logs and wrappers here are vectors and edits of them); the image, which
carries no profile; a manifest written by hand whose three fields agree with each other, which is accepted, as PROV
accepts a commit written by hand. tests/test_prov_manifest.py, unchanged, holds that a manifest naming no profile is
checked as before round 9.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
import sys
import types
from contextlib import redirect_stdout
from unittest import mock

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
sys.path.insert(0, os.path.join(ROOT, "spec"))
import constants  # noqa: E402  the definition's profiles
import manifest  # noqa: E402

S24B = os.path.join(ROOT, "vectors", "s24b")
SOURCE = os.path.join(ROOT, "hw", "manifest.py")
DEFINITION = os.path.join(ROOT, "spec", "constants.py")
LOG = "package-l-r8a-112-136.log"
FORM = "instance-form-l-r8a.sv"
WRAPPER = ("_x_hw", "link", "vivado", "vpl", "prj", "prj.gen", "my_rm", "bd", "ulp", "ip", "ulp_undertone_krnl_1_0")
WRAPPER_FILES = ("_x_hw/link/vivado/vpl/prj/prj.gen/my_rm/bd/ulp/ip/ulp_undertone_krnl_1_0/sim/"
                 "ulp_undertone_krnl_1_0.sv _x_hw/link/vivado/vpl/prj/prj.gen/my_rm/bd/ulp/ip/"
                 "ulp_undertone_krnl_1_0/synth/ulp_undertone_krnl_1_0.sv")

# Round 8's eleven, read by hand from the excerpt's lines 11 to 21 (its package.log, lines 122 to 132).
R8 = [("SAMPLE_BITS", "16"), ("CHANNELS", "1"), ("B_FILTERS", "4"), ("B_TAPS", "128"), ("B_ROWS", "4"),
      ("B_POOL", "65536"), ("B_SCORE_SHIFT", "31"), ("B_HIDDEN", "12"), ("B_HIDDEN_SHIFT", "31"),
      ("RECORD_QUEUE", "512"), ("REPLAY_QUEUE", "64")]
R8_TEXT = ("SAMPLE_BITS=16 CHANNELS=1 B_FILTERS=4 B_TAPS=128 B_ROWS=4 B_POOL=65536 B_SCORE_SHIFT=31 B_HIDDEN=12 "
           "B_HIDDEN_SHIFT=31 RECORD_QUEUE=512 REPLAY_QUEUE=64")
P24 = constants.PROFILES["s24x3"]
S24_TEXT = R8_TEXT.replace("SAMPLE_BITS=16 CHANNELS=1", "SAMPLE_BITS=%d CHANNELS=%d" % (P24["sample_bits"],
                                                                                         P24["channels"]))
OK = "OK manifest: the image's SHA-256 and kernel clock are the manifest's"


def vec(name, folder=S24B):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return f.read()


INFO = vec("info-l-r1.txt", os.path.join(ROOT, "vectors", "prov"))


def once(text, old, new):
    assert text.count(old) == 1, "%r is not once in the vector" % old
    return text.replace(old, new)


def log_of(sample_bits, channels):
    text = once(vec(LOG), "HDLPARAM: SAMPLE_BITS = 16\n", "HDLPARAM: SAMPLE_BITS = %s\n" % sample_bits)
    return once(text, "HDLPARAM: CHANNELS = 1\n", "HDLPARAM: CHANNELS = %s\n" % channels)


def wrapper_of(sample_bits, channels, pool="65536"):
    text = once(vec(FORM), ".SAMPLE_BITS(16),", ".SAMPLE_BITS(%s)," % sample_bits)
    text = once(text, ".CHANNELS(1),", ".CHANNELS(%s)," % channels)
    return once(text, ".B_POOL(65536),", ".B_POOL(%s)," % pool)


S16_LOG, S16_WRAP = vec(LOG), vec(FORM)
S24_LOG, S24_WRAP = log_of(P24["sample_bits"], P24["channels"]), wrapper_of(P24["sample_bits"], P24["channels"])
# name: (package.log, synth wrapper, sim wrapper, --profile)
BUILDS = {
    "s24": (S24_LOG, S24_WRAP, S24_WRAP, "s24x3"),
    "s16": (S16_LOG, S16_WRAP, S16_WRAP, "s16x1"),
    "s24-on-r8": (S16_LOG, S16_WRAP, S16_WRAP, "s24x3"),            # control 1b: round 8's own log and wrapper
    "s24-pool": (S24_LOG, wrapper_of(24, 3, "131072"), wrapper_of(24, 3, "131072"), "s24x3"),
    "s24-disagree": (S24_LOG, S24_WRAP, S16_WRAP, "s24x3"),
    "s24-nowrap": (S24_LOG, None, None, "s24x3"),
    "none": (S16_LOG, S16_WRAP, S16_WRAP, None),                    # a manifest as before round 9
}


def build_args(out, profile):
    """What hw/build.sh hands `hw/manifest.py write` for a link with no option but the profile (round 9)."""
    a = argparse.Namespace(out=out, target="hw", mhz="100", commit="c" * 40, started="2026-12-07T12:00:00-07:00",
                           platform="xilinx_u50_gen3x16_xdma_5_202210_1", part="xcu50-fsvh2104-2-e", mode="full",
                           impl_options="clock=100 floorplan=split strategy=default reference=none synth_jobs=default"
                           + ("" if profile in (None, "s16x1") else " profile=%s" % profile),
                           floorplan="split", strategy="default", reference="none", synth_jobs="default",
                           watch="off", floor_mib="none", end_after_min="none", past_refusal="no",
                           threshold="ruled", from_step="none", vpp_exit="0", no_image=False)
    if profile is not None:
        a.profile = profile
    return a


def copy_of_manifest(where, label, changes=()):
    """hw/manifest.py's text with each (old, new) made once, loaded under a name of its own, its SPEC_CONSTANTS this
    tree's definition. A change not found exactly once is refused, PLANT-DOES-NOT-APPLY."""
    with open(SOURCE, encoding="utf-8") as f:
        text = f.read()
    for old, new in changes:
        if text.count(old) != 1:
            pytest.fail("PLANT-DOES-NOT-APPLY: %r is in hw/manifest.py %d time(s), not once" % (old, text.count(old)))
        text = text.replace(old, new)
    path = os.path.join(str(where), "manifest_s24b_%s.py" % label)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    spec = importlib.util.spec_from_file_location("manifest_s24b_%s" % label, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.SPEC_CONSTANTS = DEFINITION
    return mod


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def make_builds(base, m):
    """Each build's out folder and its manifest, written by m's writer at a small tree's root."""
    here, builds = os.getcwd(), {}
    tree = os.path.join(base, "tree")
    for top in ("rtl", "hw", "spec"):
        write(os.path.join(tree, top, "a.txt"), "a tree of the profile's builds, %s/\n" % top)
    try:
        os.chdir(tree)
        for i, (name, (log, synth, sim, profile)) in enumerate(BUILDS.items()):
            out = os.path.join(base, name)
            os.makedirs(out)
            image = os.path.join(out, "undertone_hw.xclbin")
            with open(image, "wb") as f:
                f.write(("the stand-in image of the build %s\n" % name).encode() * (30 + 3 * i))
            write(os.path.join(out, "package.log"), log)
            if synth is not None:
                write(os.path.join(out, *WRAPPER, "synth", "ulp_undertone_krnl_1_0.sv"), synth)
                write(os.path.join(out, *WRAPPER, "sim", "ulp_undertone_krnl_1_0.sv"), sim)
            with redirect_stdout(io.StringIO()):
                m.write_manifest(build_args(out, profile), info=INFO)
            builds[name] = types.SimpleNamespace(image=image, manifest=os.path.join(out, "undertone_hw.manifest.txt"),
                                                 out=out)
    finally:
        os.chdir(here)
    return builds


def command(m, *args):
    """hw/manifest.py's command line, in process: (what main returns, what it printed)."""
    buf = io.StringIO()
    with mock.patch.object(sys, "argv", ["manifest.py"] + [str(a) for a in args]), redirect_stdout(buf):
        rc = m.main()
    return rc, buf.getvalue()


def checked(m, b, *more):
    return command(m, "check", "--xclbin", b.image, "--manifest", b.manifest, *more)


def fields(path):
    with open(path, encoding="utf-8") as f:
        return [tuple(line.split(": ", 1)) for line in f.read().splitlines() if ": " in line]


def edited(b, where, key, value):
    """A copy of b's manifest with its `key` line written by hand as `value`."""
    lines = ["%s: %s" % (k, value if k == key else v) for k, v in fields(b.manifest)]
    assert [k for k, _v in fields(b.manifest)].count(key) == 1
    write(where, "\n".join(lines) + "\n")
    return types.SimpleNamespace(image=b.image, manifest=where, out=b.out)


def refused(text):
    return 1, "REFUSED MANIFEST-PROFILE: %s\n" % text


# ---- the functions: each returns None when hw/manifest.py (m) does what it is for, else what it did ----

def r1_the_readers_known_answers(m, w):
    """Round 8's own lines, read by hand: eleven HDLPARAM lines, and the wrapper's eleven; the echo of the print,
    which holds `HDLPARAM: `, is not one."""
    if not [x for x in S16_LOG.splitlines() if "HDLPARAM: " in x and not x.startswith("HDLPARAM: ")]:
        return "the excerpt has no echo of the print"
    for what, got in (("hdl_params", m.hdl_params(S16_LOG)), ("instance_params", m.instance_params(S16_WRAP))):
        if got != R8:
            return "%s reads %r" % (what, got)
    if m.hdl_params(S16_LOG + "HDLPARAM: B_POOL 65536\n") is not None:
        return "a line not of the form is read"
    if m.hdl_params("no lines\n") is not None or m.instance_params(S16_WRAP + S16_WRAP) is not None:
        return "no line, or two instances, is read"
    return None


def p1_the_right_manifests_are_accepted_with_their_profile(m, w):
    for name, profile, text in (("s24", "s24x3", S24_TEXT), ("s16", "s16x1", R8_TEXT)):
        f = fields(w[name].manifest)
        tail = [("profile", profile), ("hdl_params", text), ("instance_files", WRAPPER_FILES),
                ("instance_params", text)]
        if f[-4:] != tail:
            return "%s's manifest ends %r" % (name, f[-4:])
        for more in ((), ("--profile", profile), ("--commit", "c" * 40, "--profile", profile)):
            want = OK + (", and it names the commit asked for, %s" % ("c" * 40) if "--commit" in more else "")
            want += ", and its profile, %s, is the packaging's and the link's\n" % profile
            if checked(m, w[name], *more) != (0, want):
                return "check %s %s: %r" % (name, " ".join(more), checked(m, w[name], *more))
    return None


def p2_a_profile_asked_that_is_not_the_manifests_is_refused(m, w):
    for name, named, asked in (("s24", "s24x3", "s16x1"), ("s16", "s16x1", "s24x3")):
        got = checked(m, w[name], "--profile", asked)
        if got != refused("the manifest names the profile %s; the profile asked for is %s" % (named, asked)):
            return "%s asked %s: %r" % (name, asked, got)
    return None


def p3_a_packaging_of_another_profile_is_refused(m, w):
    """Control 1b: written for s24x3 over round 8's own log and wrapper (s16x1's)."""
    want = refused("the packaging carries SAMPLE_BITS=16 CHANNELS=1, not s24x3's %d and %d" % (
        P24["sample_bits"], P24["channels"]))
    for more in ((), ("--profile", "s24x3")):
        if checked(m, w["s24-on-r8"], *more) != want:
            return "s24-on-r8 %s: %r" % (" ".join(more), checked(m, w["s24-on-r8"], *more))
    return None


def p4_a_profile_edited_by_hand_is_refused(m, w):
    """Control 2: an s24x3 manifest whose profile is rewritten s16x1, and one rewritten as no profile of the
    definition's."""
    b = edited(w["s24"], os.path.join(w["s24"].out, "edited-s16x1.txt"), "profile", "s16x1")
    want = refused("the packaging carries SAMPLE_BITS=%d CHANNELS=%d, not s16x1's 16 and 1" % (
        P24["sample_bits"], P24["channels"]))
    if checked(m, b) != want:
        return "rewritten s16x1: %r" % (checked(m, b),)
    b = edited(w["s24"], os.path.join(w["s24"].out, "edited-s99x9.txt"), "profile", "s99x9")
    if checked(m, b) != refused("s99x9 is no profile of the definition (%s)" % ", ".join(sorted(constants.PROFILES))):
        return "rewritten s99x9: %r" % (checked(m, b),)
    return None


def p5_an_instance_not_the_packagings_is_refused(m, w):
    """Control 4: the instance's B_POOL not the packaging's; two wrappers that disagree; none found."""
    pool = S24_TEXT.replace("B_POOL=65536", "B_POOL=131072")
    cases = (("s24-pool", "the link handed the top %s; the packaging carries %s" % (pool, S24_TEXT)),
             ("s24-disagree", "the link's instance parameters are disagree"),
             ("s24-nowrap", "the link's instance parameters are unread"))
    for name, text in cases:
        if checked(m, w[name]) != refused(text):
            return "%s: %r" % (name, checked(m, w[name]))
    return None


def p6_a_manifest_naming_none_is_as_before_unless_a_profile_is_asked(m, w):
    """Control 5: a manifest written with no --profile has none of the four fields, and is accepted with today's
    line exactly; asked for a profile, refused."""
    keys = [k for k, _v in fields(w["none"].manifest)]
    if set(keys) & {"profile", "hdl_params", "instance_files", "instance_params"}:
        return "a manifest written with no profile has %r" % keys[-4:]
    if checked(m, w["none"]) != (0, OK + "\n"):
        return "plain: %r" % (checked(m, w["none"]),)
    if checked(m, w["none"], "--profile", "s24x3") != refused(
            "the manifest names no profile; the profile asked for is s24x3"):
        return "asked s24x3: %r" % (checked(m, w["none"], "--profile", "s24x3"),)
    return None


def control_lines(m, b, scratch):
    rc, out = command(m, "control", "--xclbin", b.image, "--manifest", b.manifest, "--scratch", scratch)
    return rc, out.splitlines()


def p7_the_control_plants_the_profile_twice_and_refuses_each(m, w):
    """For an s24x3 manifest: four plants, each refused by its name; for control 1b's manifest, the right one is
    not accepted, and the control fails."""
    rc, lines = control_lines(m, w["s24"], os.path.join(w["s24"].out, "scratch"))
    prefixes = ["control: the image with its own manifest: accepted",
                "control: the manifest with its hash changed: MANIFEST-HASH: ",
                "control: the manifest with its clock changed: MANIFEST-CLOCK: ",
                "control: the manifest with its profile changed: MANIFEST-PROFILE: ",
                "control: the manifest with its hdl_params changed: MANIFEST-PROFILE: ",
                "CONTROL-DETECTED all 4 planted manifests refused by name, and the right one accepted"]
    if rc != 0 or len(lines) != len(prefixes) or not all(x.startswith(p) for x, p in zip(lines, prefixes)):
        return "s24's control: %d %r" % (rc, lines)
    rc, lines = control_lines(m, w["s24-on-r8"], os.path.join(w["s24-on-r8"].out, "scratch"))
    if rc != 1 or lines[0] != "control: the image with its own manifest: REFUSED, and it must not be" \
            or lines[-1] != "CONTROL-FAILED":
        return "s24-on-r8's control: %d %r" % (rc, lines)
    return None


def p8_a_manifest_naming_none_has_the_control_of_before(m, w):
    rc, lines = control_lines(m, w["none"], os.path.join(w["none"].out, "scratch"))
    prefixes = ["control: the image with its own manifest: accepted",
                "control: the manifest with its hash changed: MANIFEST-HASH: ",
                "control: the manifest with its clock changed: MANIFEST-CLOCK: ",
                "CONTROL-DETECTED both planted manifests refused by name, and the right one accepted"]
    if rc != 0 or len(lines) != 4 or not all(x.startswith(p) for x, p in zip(lines, prefixes)):
        return "none's control: %d %r" % (rc, lines)
    return None


FUNCTIONS = (r1_the_readers_known_answers, p1_the_right_manifests_are_accepted_with_their_profile,
             p2_a_profile_asked_that_is_not_the_manifests_is_refused, p3_a_packaging_of_another_profile_is_refused,
             p4_a_profile_edited_by_hand_is_refused, p5_an_instance_not_the_packagings_is_refused,
             p6_a_manifest_naming_none_is_as_before_unless_a_profile_is_asked,
             p7_the_control_plants_the_profile_twice_and_refuses_each,
             p8_a_manifest_naming_none_has_the_control_of_before)


def verdicts(m, base):
    """Every function's verdict on m, over builds written by m's own writer: {name: None or what it did}."""
    m.info_of = lambda xclbin: INFO
    w = make_builds(base, m)
    out = {}
    for f in FUNCTIONS:
        try:
            out[f.__name__.split("_")[0]] = f(m, w)
        except Exception as e:   # a copy may break in a way no function names: that is a catch too
            out[f.__name__.split("_")[0]] = "raised %r" % e
    return out


@pytest.fixture
def real(monkeypatch):
    monkeypatch.setattr(manifest, "info_of", lambda xclbin: INFO)
    return manifest


@pytest.mark.parametrize("f", FUNCTIONS, ids=lambda f: f.__name__)
def test_s24b_manifest_as_it_is_passes(real, tmp_path, f):
    w = make_builds(str(tmp_path / "b"), real)
    assert f(real, w) is None


def test_s24b_manifest_a_copy_unchanged_passes_every_function(tmp_path):
    """The copies' frame: an unchanged copy, loaded as the broken ones are, is caught by nothing."""
    m = copy_of_manifest(tmp_path, "same")
    assert {k: v for k, v in verdicts(m, str(tmp_path / "b")).items() if v is not None} == {}


# Each copy: (label, its changes, the functions that must catch it, and no other).
COPIES = [
    ("asked-out", [("    if asked is not None and named != asked:\n", "    if False:\n")], {"p2"}),
    ("definition-out", [("    if got != want:\n", "    if False:\n")], {"p3", "p4", "p7"}),
    ("instance-out", [("    if inst != hdl:\n", "    if False:\n")], {"p5"}),
    ("main-no-profile-check", [("        if said is None:\n            said = profile_check(a.manifest, a.profile)\n",
                                "")], {"p2", "p3", "p4", "p5", "p6"}),
    ("control-no-plants", [("    others = [p for p in sorted(profiles) if p != named]\n", "    others = []\n")],
     {"p7"}),
    ("control-plants-unchecked", [("        said = check(xclbin, p, info) or profile_check(p)\n",
                                   "        said = check(xclbin, p, info)\n")], {"p7"}),
    ("control-right-unchecked", [("    ok = (check(xclbin, manifest, info) or profile_check(manifest)) is None\n",
                                  "    ok = check(xclbin, manifest, info) is None\n")], {"p7"}),
    ("writer-no-profile", [("    if getattr(a, \"profile\", None) is not None:\n        profile_fields(a, out, put)\n",
                            "")], {"p1", "p2", "p3", "p4", "p5", "p7"}),
    ("reader-no-anchor", [("        if line.startswith(HDLPARAM):\n", "        if HDLPARAM in line:\n")],
     {"r1", "p1", "p3", "p4", "p5", "p7"}),
    ("reader-synth-alone", [("[os.path.join(base, n) for n in files if n == INSTANCE_FILE]",
                             "[os.path.join(base, n) for n in files if n == INSTANCE_FILE and \"synth\" in base]")],
     {"p1", "p5"}),
]


def parse_params_faults(m):
    """What m's parse_params gets wrong, by the cases its docstring names: None for unread, disagree, a missing
    field, a malformed item (no `=`, an empty name, an empty value) and a name given twice; a well-formed value read
    name for name. An empty list when it is right."""
    refused = [("a missing field (None)", None), ("a missing field (empty)", ""), ("unread", "unread"),
               ("disagree", "disagree"), ("an item with no =", "SAMPLE_BITS=24 CHANNELS"),
               ("an empty name", "SAMPLE_BITS=24 =3"), ("an empty value", "SAMPLE_BITS=24 CHANNELS="),
               ("a name given twice", "SAMPLE_BITS=24 CHANNELS=3 SAMPLE_BITS=16")]
    faults = ["%s read as %r" % (what, m.parse_params(v)) for what, v in refused if m.parse_params(v) is not None]
    for v, want in (("SAMPLE_BITS=24 CHANNELS=3", {"SAMPLE_BITS": "24", "CHANNELS": "3"}), (R8_TEXT, dict(R8))):
        if m.parse_params(v) != want:
            faults.append("%r read as %r" % (v, m.parse_params(v)))
    return faults


def test_s24b_manifest_parse_params_refuses_each_case_its_docstring_names_and_reads_a_well_formed_value():
    assert parse_params_faults(manifest) == []


PARSE_PLANTS = [
    ("twice-allowed", ("        if not sep or not name or not v or name in out:\n",
                       "        if not sep or not name or not v:\n"),
     ["a name given twice read as {'SAMPLE_BITS': '16', 'CHANNELS': '3'}"]),
    ("empty-name-allowed", ("        if not sep or not name or not v or name in out:\n",
                            "        if not sep or not v or name in out:\n"),
     ["an empty name read as {'SAMPLE_BITS': '24', '': '3'}"]),
    ("empty-value-allowed", ("        if not sep or not name or not v or name in out:\n",
                             "        if not sep or not name or name in out:\n"),
     ["an empty value read as {'SAMPLE_BITS': '24', 'CHANNELS': ''}"]),
]


@pytest.mark.parametrize("label, change, said", PARSE_PLANTS, ids=[p[0] for p in PARSE_PLANTS])
def test_s24b_manifest_control__parse_params_with_one_refusal_taken_out_is_caught(tmp_path, label, change, said):
    """The refusal of a name given twice (VS24B's fourth plant, `or name in out` dropped), and of an empty name and
    an empty value, each taken out of a copy alone: the test above then names exactly that case, and no other."""
    m = copy_of_manifest(tmp_path, label, [change])
    assert parse_params_faults(m) == said


@pytest.mark.parametrize("label, changes, catches", COPIES, ids=[c[0] for c in COPIES])
def test_s24b_manifest_control__a_copy_broken_one_way_is_caught_by_the_functions_named(tmp_path, label, changes,
                                                                                         catches):
    """Controls 1b, 2, 4, 5, 6 and 7: each condition of the profile's, taken out of a copy alone, is caught by the
    functions named for it, and by no other."""
    m = copy_of_manifest(tmp_path, label, changes)
    got = verdicts(m, str(tmp_path / "b"))
    assert {k for k, v in got.items() if v is not None} == catches, got


def test_s24b_manifest_the_vectors_are_named_and_their_sums_held():
    """Every file of vectors/s24b/ is named in sources.json; every file of it but SHA256SUMS is named in SHA256SUMS,
    once, and its SHA-256 (CR LF folded to LF, as tools/gen_sums.py folds it) is the one there; and each that is not
    written by hand is its source's lines as named (the excerpt's echo of the print and its eleven lines at 8, 9 and
    11 to 21). The gate's `generated` stage holds the same sums for every folder of vectors/, by gen_sums' own rule;
    this reads them by this file's own code."""
    with open(os.path.join(S24B, "sources.json"), encoding="utf-8") as f:
        named = set(json.load(f)["files"])
    here = set(os.listdir(S24B)) - {"sources.json", "SHA256SUMS"}
    assert here == named, (here, named)
    with open(os.path.join(S24B, "SHA256SUMS"), encoding="utf-8") as f:
        rows = [line.split("  ", 1) for line in f.read().splitlines()]
    assert all(len(r) == 2 and len(r[0]) == 64 for r in rows), rows
    listed = [name for _digest, name in rows]
    assert sorted(listed) == sorted(here | {"sources.json"}) and len(set(listed)) == len(listed), listed
    for digest, name in rows:
        with open(os.path.join(S24B, name), "rb") as f:
            assert hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest() == digest, name
    lines = S16_LOG.splitlines()
    assert len(lines) == 25
    assert lines[7].startswith("# foreach hp [ipx::get_hdl_parameters") and lines[8].startswith('#   puts "HDLPARAM: ')
    assert [x for x in lines if x.startswith("HDLPARAM: ")] == lines[10:21]
    with open(os.path.join(S24B, "package_kernel-d64af03.tcl"), "rb") as f:
        assert hashlib.sha256(f.read()).hexdigest() == \
            "4da74ac45f3154b2a4cfbde0a2240a2be2d82c206f5b24b8ca237e2fd4f638c7"
