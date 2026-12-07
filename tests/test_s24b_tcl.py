"""hw/package_kernel.tcl's third argument (parcel S24B, round 9; docs/rtl/s24b.md), held as text.

The script is Vivado's, and no Vivado runs here. What is held: that with its round 9 lines taken out it is d64af03's
script byte for byte (a frozen copy, vectors/s24b/package_kernel-d64af03.tcl, its SHA-256 asserted), so that with
two arguments it does what it did; and that the round 9 block is the one written below, entered only when a third
argument sets `generics`, after the user parameters' removal and before the HDLPARAM print and the xgui, with its
three stops by name, PACKAGE-PROFILE, each an `error` (which ends Vivado's batch run and leaves no .xo) and not a
message, its `set_property value` and its read-back. Each of those, broken in a copy of the text alone, is caught by
the finding named for it (the controls, 3b and 9 of the design among them).

What it cannot see: whether Vivado takes the values. The lead's probe of 2026-12-07 on the box ran this block in
Vivado 2022.2 on round 8's tree: the HDLPARAM lines, the xgui and component.xml took 24 and 3, the packaging with
two arguments printed round 8's lines and xgui byte for byte, and a pair naming no HDL parameter stopped
PACKAGE-PROFILE with no .xo (docs/rtl/s24b.md, its claims register). The script's control flow is not run here.
"""
import hashlib
import os

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "hw", "package_kernel.tcl")
FROZEN = os.path.join(ROOT, "vectors", "s24b", "package_kernel-d64af03.tcl")
FROZEN_SHA256 = "4da74ac45f3154b2a4cfbde0a2240a2be2d82c206f5b24b8ca237e2fd4f638c7"

USAGE_OLD = "#   vivado -mode batch -source hw/package_kernel.tcl -tclargs <part> <build_dir>\n"
USAGE_NEW = "#   vivado -mode batch -source hw/package_kernel.tcl -tclargs <part> <build_dir> [<NAME=V,NAME=V>]\n"
HEADER = """\
#     Round 9 (parcel S24B; docs/rtl/s24b.md): that is the default, s16x1, and
#     with two arguments the script does what it did. A third argument,
#     NAME=V pairs joined by commas (hw/build.sh gives it for --profile s24x3
#     alone: SAMPLE_BITS=24,CHANNELS=3, read from spec/constants.py), sets each
#     named HDL parameter's value on the IP after the removal, before the print
#     and the xgui, and reads it back. It stops by name, PACKAGE-PROFILE, unless
#     each pair names exactly one HDL parameter and the value reads back. Still
#     no generic is left in the IP: it carries values, as it carries defaults.
"""
READ = """\
set generics  ""
if {$argc >= 3} { set generics  [lindex $argv 2] }
"""
BLOCK = """\
# Round 9 (S24B): a profile's values, set on the HDL parameters the IP carries, before the print and the xgui.
if {$generics ne ""} {
  foreach kv [split $generics ","] {
    set pair [split $kv "="]
    if {[llength $pair] != 2} {
      error "PACKAGE-PROFILE: '$kv' is not NAME=VALUE"
    }
    set gname  [lindex $pair 0]
    set gvalue [lindex $pair 1]
    set found  {}
    foreach hp [ipx::get_hdl_parameters -of_objects $core] {
      if {[get_property NAME $hp] eq $gname} { lappend found $hp }
    }
    if {[llength $found] != 1} {
      error "PACKAGE-PROFILE: [llength $found] HDL parameters of the core are named $gname, not one"
    }
    set_property value $gvalue [lindex $found 0]
    if {[get_property value [lindex $found 0]] ne $gvalue} {
      error "PACKAGE-PROFILE: $gname reads [get_property value [lindex $found 0]] after it was set to $gvalue"
    }
    puts "PACKAGE-GENERIC: $gname = $gvalue"
  }
}
"""
REMOVAL = "  ipx::remove_user_parameter [get_property NAME $up] $core"
PRINT = '  puts "HDLPARAM: [get_property NAME $hp] = [get_property value $hp]"'
XGUI = "ipx::create_xgui_files $core"


def text_of(path):
    with open(path, encoding="utf-8", newline="") as f:
        return f.read()


def undo(text):
    """The text with round 9's lines taken out, each found exactly once; None if one is not."""
    for old, new in ((USAGE_NEW, USAGE_OLD), (HEADER, ""), (READ, ""), (BLOCK, "")):
        if text.count(old) != 1:
            return None
        text = text.replace(old, new)
    return text


def code(text):
    return [x for x in text.splitlines() if x.strip() and not x.lstrip().startswith("#")]


def findings(text, frozen):
    """The faults found in the script's text: an empty set when it is as round 9 wrote it."""
    found = set()
    if undo(text) != frozen:
        found.add("UNDO")                     # today's lines changed, or round 9's not these
    c = code(text)
    joined = "\n".join(c)
    if (joined.count("set generics ") != 2 or c.count('set generics  ""') != 1
            or c.count("if {$argc >= 3} { set generics  [lindex $argv 2] }") != 1
            or joined.count("$generics") != 2 or c.count('if {$generics ne ""} {') != 1):
        found.add("THIRD-ONLY")               # the block entered other than by a third argument
    stops = [x for x in c if x.strip().startswith('error "PACKAGE-PROFILE:')]
    if len(stops) != 3 or "PACKAGE-PROFILE" in joined.replace('error "PACKAGE-PROFILE:', ""):
        found.add("STOPS")                    # a stop made a message, or taken out
    sets = [i for i, x in enumerate(c) if x.strip() == "set_property value $gvalue [lindex $found 0]"]
    if len(sets) != 1:
        found.add("SET")
    back = [i for i, x in enumerate(c) if x.strip() == "if {[get_property value [lindex $found 0]] ne $gvalue} {"]
    if len(back) != 1 or (sets and back[0] < sets[0]):
        found.add("READBACK")
    at = [c.index(x) if c.count(x) == 1 else -1 for x in (REMOVAL, 'if {$generics ne ""} {', PRINT, XGUI)]
    if -1 in at or at != sorted(at):
        found.add("ORDER")                    # not after the removal and before the print and the xgui
    return found


@pytest.fixture(scope="module")
def frozen():
    with open(FROZEN, "rb") as f:
        data = f.read()
    assert hashlib.sha256(data).hexdigest() == FROZEN_SHA256, "the frozen copy is not d64af03's script"
    return data.decode("utf-8")


def test_s24b_tcl_with_round_9s_lines_taken_out_is_d64af03s_script_byte_for_byte(frozen):
    assert undo(text_of(SCRIPT)) == frozen


def test_s24b_tcl_the_block_is_entered_by_a_third_argument_alone_in_its_place_with_its_stops(frozen):
    assert findings(text_of(SCRIPT), frozen) == set()


def test_s24b_tcl_writes_no_cr_and_sets_nothing_else(frozen):
    """No CR byte; the round 9 code is the two lines that read the argument and the block, and nothing more."""
    text = text_of(SCRIPT)
    assert text.count("\r") == 0
    new = [x for x in code(text) if x not in code(frozen)]
    assert new == [x for x in code(READ + BLOCK) if x not in code(frozen)]


def plant(text, old, new, count=1):
    assert text.count(old) == count, "PLANT-DOES-NOT-APPLY: %r is %d times in the script" % (old, text.count(old))
    return text.replace(old, new)


PLANTS = [
    # 3(b): the block entered with two arguments
    ("argc-2", lambda t: plant(t, "if {$argc >= 3} { set generics", "if {$argc >= 2} { set generics"),
     {"UNDO", "THIRD-ONLY"}),
    ("always-entered", lambda t: plant(t, 'if {$generics ne ""} {', "if {1} {"), {"UNDO", "THIRD-ONLY", "ORDER"}),
    # 9: the stops made messages
    ("error-puts", lambda t: plant(t, 'error "PACKAGE-PROFILE:', 'puts "PACKAGE-PROFILE:', 3), {"UNDO", "STOPS"}),
    ("no-set", lambda t: plant(t, "    set_property value $gvalue [lindex $found 0]\n", ""), {"UNDO", "SET"}),
    ("no-readback", lambda t: plant(t, "    if {[get_property value [lindex $found 0]] ne $gvalue} {\n      error "
                                       "\"PACKAGE-PROFILE: $gname reads [get_property value [lindex $found 0]] after it "
                                       "was set to $gvalue\"\n    }\n", ""), {"UNDO", "READBACK", "STOPS"}),
    # the block moved after the print: the undo takes it out wherever it is, so ORDER alone sees it
    ("after-print", lambda t: plant(plant(t, BLOCK, ""), "set_property sdx_kernel true $core\n",
                                    BLOCK + "set_property sdx_kernel true $core\n"), {"ORDER"}),
    ("today-changed", lambda t: plant(t, "set_property core_revision 1 $core", "set_property core_revision 2 $core"),
     {"UNDO"}),
]


@pytest.mark.parametrize("label, change, caught", PLANTS, ids=[p[0] for p in PLANTS])
def test_s24b_tcl_control__a_copy_broken_one_way_is_caught_by_its_findings(frozen, label, change, caught):
    assert findings(change(text_of(SCRIPT)), frozen) == caught
