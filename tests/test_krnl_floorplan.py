"""The learner's floorplan, held to the kernel's top and the link's configuration. The lead's, round 5, 2026-11-26.

hw/floorplan_learn.tcl adds the learner's instance to the platform's pblock for SLR1 before placement, and
hw/build.sh hands it to v++ for -t hw (docs/rtl/krnl.md, section 7, rows K31 to K34). Both are read by Vitis,
which this project's gate cannot run. What this file holds is that the names in them are the tree's own:

  the Tcl       the cell it moves is level0_i/ulp/<the compute unit>/inst/<the learner's instance>, where the
                compute unit is hw/link.cfg's nk name and the instance is the one rtl/krnl/undertone_krnl.sv
                gives the module learn; the pblock is the platform's pblock_dynamic_SLR1; it stops the build
                by each of its three names, each behind the test written for it (GUARDS, as text), and in no
                other place; and it assigns once, between its reads of the cell's pblock before and after.
                Since VSLR1 (2026-11-26) found that the file held the names and not the tests
  build.sh      it hands the Tcl to v++ as --linkhook.do_first at vpl.impl.place_design, by an absolute path,
                inside the branch for -t hw alone, and the v++ line carries it

`findings` is the check; the tests run it on the tree, and on copies with one fault planted each, which it must
report.

WHAT THIS CANNOT SEE: what each test does in Vivado (it holds their text; the lead's trials ran each refusal and
the passing case, outside the tree), whether v++ sources the hook where its help says, whether the cell exists under that
name in the implemented netlist (round 5's first link printed it so after placement: the Tcl's header), whether
the pblock has room, and whether the design routes or meets its clock. Those are the link's record.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TCL, BUILD, CFG, TOP = "hw/floorplan_learn.tcl", "hw/build.sh", "hw/link.cfg", "rtl/krnl/undertone_krnl.sv"
PBLOCK, STEP = "pblock_dynamic_SLR1", "vpl.impl.place_design"
REFUSALS = ("FLOORPLAN-NO-CELL", "FLOORPLAN-NO-PBLOCK", "FLOORPLAN-NOT-ASSIGNED")
# Each refusal and the test on the line before it, in order, as text. What each test does in Vivado is the lead's
# two trials' (the round's ledger, 2026-11-26 12:35 and the trial after VSLR1's report), not this file's.
GUARDS = (
    ("FLOORPLAN-NO-CELL", "if {[llength $cells] != 1} {"),
    ("FLOORPLAN-NO-CELL", "if {[get_property IS_PRIMITIVE $cells]} {"),
    ("FLOORPLAN-NO-PBLOCK", "if {[llength $pblocks] != 1} {"),
    ("FLOORPLAN-NOT-ASSIGNED", "if {[llength $after] != 1 || [get_property NAME $after] ne $pblock_name} {"),
)
ASSIGNMENT = ("set before [get_pblocks -quiet -of_objects $cells]", "add_cells_to_pblock $pblocks $cells",
              "set after [get_pblocks -quiet -of_objects $cells]")


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def findings(tcl_text, build_text, cfg_text, top_text):
    """Each way the four texts disagree with one another, as a list of sentences."""
    out = []
    nk = re.search(r"^nk=(\w+):1:(\w+)\s*$", cfg_text, re.M)
    unit = nk.group(2) if nk else None
    inst = re.search(r"^\s*learn\s*#\s*\(.*?\)\s*(\w+)\s*\(", top_text, re.M | re.S)
    instance = inst.group(1) if inst else None
    cell = re.search(r"^set\s+cell_name\s+(\S+)\s*$", tcl_text, re.M)
    if not cell:
        out.append("the Tcl sets no cell_name")
    elif cell.group(1) != "level0_i/ulp/%s/inst/%s" % (unit, instance):
        out.append("the Tcl moves %s; the compute unit is %s and the top's learner instance is %s"
                   % (cell.group(1), unit, instance))
    pb = re.search(r"^set\s+pblock_name\s+(\S+)\s*$", tcl_text, re.M)
    if not pb or pb.group(1) != PBLOCK:
        out.append("the Tcl's pblock is %s, not %s" % (pb.group(1) if pb else None, PBLOCK))
    for name in REFUSALS:
        if not re.search(r'^\s*error\s+"%s:' % re.escape(name), tcl_text, re.M):
            out.append("the Tcl does not stop the build by the name %s" % name)
    lines = [l.strip() for l in tcl_text.splitlines() if l.strip() and not l.strip().startswith("#")]
    guards = []
    for i, line in enumerate(lines):
        stop = re.match(r'error\s+"(FLOORPLAN-[A-Z-]+):', line)
        if stop:
            guards.append((stop.group(1), lines[i - 1] if i else None))
    for want, got in zip(GUARDS, guards + [(None, None)] * (len(GUARDS) - len(guards))):
        if want != got:
            out.append("the test before %s is %r, not %r" % (want[0], got[1], want[1]))
    if len(guards) > len(GUARDS):
        out.append("the Tcl stops the build in %d places, not %d" % (len(guards), len(GUARDS)))
    at = [lines.index(l) if l in lines else -1 for l in ASSIGNMENT]
    if -1 in at or at != sorted(at) or lines.count(ASSIGNMENT[1]) != 1:
        out.append("the Tcl's assignment is not once, between its reads of the cell's pblock before and after")
    hook = re.search(r'^\s*HOOK=\(--linkhook\.do_first\s+"([\w.]+),\$\(pwd\)/hw/floorplan_learn\.tcl"\)\s*$',
                     build_text, re.M)
    if not hook:
        out.append("build.sh does not hand hw/floorplan_learn.tcl to v++ by --linkhook.do_first and an absolute path")
    elif hook.group(1) != STEP:
        out.append("build.sh hands the Tcl over at %s, not %s" % (hook.group(1), STEP))
    else:
        before = build_text[:hook.start()]
        branch = before.rfind("if [")
        if branch < 0 or not re.match(r'if \[ "\$T" = hw \]; then', before[branch:]) or "fi" in before[branch:].split():
            out.append("build.sh's hook is not inside the branch for -t hw alone")
    # Since round 6 (BLD) the v++ line is the array VPP=(v++ -l ...), run directly or by the watcher.
    link = re.search(r"^(?:VPP=\()?v\+\+ -l .*$", build_text, re.M)
    if not link or '"${HOOK[@]}"' not in link.group(0):
        out.append("build.sh's v++ line does not carry the hook")
    return out


def the_texts():
    return read(TCL), read(BUILD), read(CFG), read(TOP)


def test_krnl_floorplan_names_the_trees_own_cell_pblock_and_step():
    """The answer expected: no finding."""
    assert findings(*the_texts()) == []


PLANTED = (
    ("the learner's instance renamed in the top", 3, ") u_learn (", ") u_learner (", "instance is u_learner"),
    ("the compute unit renamed in link.cfg", 2, "nk=undertone_krnl:1:undertone_krnl_1",
     "nk=undertone_krnl:1:undertone_krnl_2", "compute unit is undertone_krnl_2"),
    ("the pblock of SLR0", 0, "set pblock_name pblock_dynamic_SLR1", "set pblock_name pblock_dynamic_SLR0",
     "pblock is pblock_dynamic_SLR0"),
    ("a refusal made a message", 0, 'error "FLOORPLAN-NOT-ASSIGNED:', 'puts "FLOORPLAN-NOT-ASSIGNED:',
     "by the name FLOORPLAN-NOT-ASSIGNED"),
    # VSLR1's two (2026-11-26): a test that passes the case it exists for, as text.
    ("&& for || in the assignment's test", 0, "!= 1 || [get_property NAME $after]", "!= 1 && [get_property NAME $after]",
     "the test before FLOORPLAN-NOT-ASSIGNED"),
    ("no cell taken for one", 0, "if {[llength $cells] != 1} {", "if {[llength $cells] != 0} {",
     "the test before FLOORPLAN-NO-CELL"),
    ("the assignment dropped", 0, "add_cells_to_pblock $pblocks $cells\n", "", "the Tcl's assignment is not once"),
    ("the hook at routing", 1, '"vpl.impl.place_design,$(pwd)/hw/floorplan_learn.tcl"',
     '"vpl.impl.route_design,$(pwd)/hw/floorplan_learn.tcl"', "at vpl.impl.route_design"),
    # Round 6 (BLD): build.sh's hook is chosen inside the branch for -t hw by a case on --floorplan, and the v++ line
    # carries the options' arguments after the hook; the same two faults, planted in the text as it now stands.
    ("the hook for every target", 1, 'if [ "$T" = hw ]; then\n  case "$FLOORPLAN" in',
     'if true; then\n  case "$FLOORPLAN" in', "not inside the branch"),
    ("the hook left off the v++ line", 1, '--kernel_frequency "$F" "${HOOK[@]}" "${EXTRA[@]}" \\',
     '--kernel_frequency "$F" "${EXTRA[@]}" \\', "does not carry the hook"),
)


def test_krnl_floorplan_sees_each_planted_fault():
    """Each fault planted in a copy of one text must be reported, by the finding named for it."""
    for what, which, old, new, said in PLANTED:
        texts = list(the_texts())
        assert texts[which].count(old) == 1, "the plant %r no longer applies" % what
        texts[which] = texts[which].replace(old, new)
        got = findings(*texts)
        assert any(said in f for f in got), "%s: not reported (%r)" % (what, got)


# ---- Round 6, parcel BLD: the split, hw/floorplan_split.tcl, and build.sh's --floorplan ----
#
# hw/floorplan_split.tcl is commit 70e3956's hw/floorplan_learn.tcl (branch lead/krnl-l-split), brought in with one
# paragraph added to its header (docs/rtl/build.md). It is held here as 70e3956's own test held it: the unit and the
# cell it assigns are the tree's, their pblocks the platform's SLR0 and SLR1, the unit first and its learner second,
# each side's primitives read back after, the three refusals each behind its test; and build.sh hands it over by an
# absolute path, inside the branch for -t hw alone, when asked by --floorplan split. Its code is held to 70e3956's
# file by hash. What it cannot see is what that commit's test could not: what Vivado does with any of it. The split
# was never linked.

SPLIT_TCL = "hw/floorplan_split.tcl"
SPLIT_SHA256 = "7cb315dfb3cccb33bc50a9af8be8976773d40340ac98999058518513a1862ca5"   # git show 70e3956:hw/floorplan_learn.tcl
SPLIT_PARAGRAPH = "# Brought in by parcel BLD, round 6"
UNIT_PBLOCK = "pblock_dynamic_SLR0"
SPLIT_GUARDS = GUARDS + (
    ("FLOORPLAN-NOT-ASSIGNED", "if {[llength $rest] == 0 || $rest_in ne $unit_pblock_name} {"),
    ("FLOORPLAN-NOT-ASSIGNED", "if {[llength $mine] == 0 || $mine_in ne $pblock_name} {"),
)
SPLIT_ORDER = ("proc undertone_assign {name pblock_name} {", "undertone_assign $unit_name $unit_pblock_name",
               "undertone_assign $cell_name $pblock_name",
               'set rest [get_cells -quiet -hierarchical -filter "IS_PRIMITIVE && NAME =~ $unit_name/* && NAME !~ $cell_name/*"]',
               'set mine [get_cells -quiet -hierarchical -filter "IS_PRIMITIVE && NAME =~ $cell_name/*"]')


def setting(tcl_text, name):
    m = re.search(r"^set\s+%s\s+(\S+)\s*$" % name, tcl_text, re.M)
    return m.group(1) if m else None


def without_paragraph(tcl_text):
    """The split's text with BLD's paragraph (its lines from SPLIT_PARAGRAPH through the next bare `#`) taken out."""
    lines = tcl_text.split("\n")
    if SPLIT_PARAGRAPH not in tcl_text:
        return tcl_text
    at = next(i for i, l in enumerate(lines) if l.startswith(SPLIT_PARAGRAPH))
    end = next(i for i in range(at, len(lines)) if lines[i] == "#")
    return "\n".join(lines[:at] + lines[end + 1:])


def split_findings(tcl_text, build_text, cfg_text, top_text):
    """70e3956's checks, on hw/floorplan_split.tcl, and build.sh's --floorplan split and none."""
    import hashlib
    out = []
    if hashlib.sha256(without_paragraph(tcl_text).encode("utf-8")).hexdigest() != SPLIT_SHA256:
        out.append("the split's code is not 70e3956's")
    nk = re.search(r"^nk=(\w+):1:(\w+)\s*$", cfg_text, re.M)
    unit = nk.group(2) if nk else None
    inst = re.search(r"^\s*learn\s*#\s*\(.*?\)\s*(\w+)\s*\(", top_text, re.M | re.S)
    instance = inst.group(1) if inst else None
    if setting(tcl_text, "unit_name") != "level0_i/ulp/%s" % unit:
        out.append("the Tcl's unit is %s; the compute unit is %s" % (setting(tcl_text, "unit_name"), unit))
    cell = setting(tcl_text, "cell_name")
    if cell != "level0_i/ulp/%s/inst/%s" % (unit, instance):
        out.append("the Tcl moves %s; the compute unit is %s and the top's learner instance is %s"
                   % (cell, unit, instance))
    if setting(tcl_text, "unit_pblock_name") != UNIT_PBLOCK:
        out.append("the unit's pblock is %s, not %s" % (setting(tcl_text, "unit_pblock_name"), UNIT_PBLOCK))
    if setting(tcl_text, "pblock_name") != PBLOCK:
        out.append("the Tcl's pblock is %s, not %s" % (setting(tcl_text, "pblock_name"), PBLOCK))
    for name in REFUSALS:
        if not re.search(r'^\s*error\s+"%s:' % re.escape(name), tcl_text, re.M):
            out.append("the Tcl does not stop the build by the name %s" % name)
    lines = [l.strip() for l in tcl_text.splitlines() if l.strip() and not l.strip().startswith("#")]
    guards = []
    for i, line in enumerate(lines):
        stop = re.match(r'error\s+"(FLOORPLAN-[A-Z-]+):', line)
        if stop:
            guards.append((stop.group(1), lines[i - 1] if i else None))
    for want, got in zip(SPLIT_GUARDS, guards + [(None, None)] * (len(SPLIT_GUARDS) - len(guards))):
        if want != got:
            out.append("the test before %s is %r, not %r" % (want[0], got[1], want[1]))
    if len(guards) > len(SPLIT_GUARDS):
        out.append("the Tcl stops the build in %d places, not %d" % (len(guards), len(SPLIT_GUARDS)))
    at = [lines.index(l) if l in lines else -1 for l in ASSIGNMENT]
    if -1 in at or at != sorted(at) or lines.count(ASSIGNMENT[1]) != 1:
        out.append("the Tcl's assignment is not once, between its reads of the cell's pblock before and after")
    at = [lines.index(l) if l in lines else -1 for l in SPLIT_ORDER]
    if -1 in at or at != sorted(at) or any(lines.count(l) != 1 for l in SPLIT_ORDER) \
            or sum(l.startswith("undertone_assign ") for l in lines) != 2:
        out.append("the Tcl does not assign the unit and then its learner, once each, and read back each side's "
                   "primitives after")
    hook = re.search(r'^\s*HOOK=\(--linkhook\.do_first\s+"([\w.]+),\$\(pwd\)/hw/floorplan_split\.tcl"\)\s*$',
                     build_text, re.M)
    if not hook:
        out.append("build.sh does not hand hw/floorplan_split.tcl to v++ by --linkhook.do_first and an absolute path")
    elif hook.group(1) != STEP:
        out.append("build.sh hands the split over at %s, not %s" % (hook.group(1), STEP))
    else:
        before = build_text[:hook.start()]
        branch = before.rfind("if [")
        if branch < 0 or not re.match(r'if \[ "\$T" = hw \]; then', before[branch:]) or "fi" in before[branch:].split():
            out.append("build.sh's split is not inside the branch for -t hw alone")
    if re.search(r"^\s*none\)", build_text, re.M) or "floorplan_none" in build_text:
        out.append("build.sh gives --floorplan none a hook of its own")
    if not re.search(r"^\s*case \"\$FLOORPLAN\" in\s*$", build_text, re.M):
        out.append("build.sh's hook is not chosen by --floorplan")
    return out


def split_texts():
    return read(SPLIT_TCL), read(BUILD), read(CFG), read(TOP)


def test_krnl_floorplan_the_split_is_70e3956s_and_names_the_trees_own_cells_pblocks_and_step():
    """The answer expected: no finding."""
    assert split_findings(*split_texts()) == []


SPLIT_PLANTED = (
    ("the learner's instance renamed in the top", 3, ") u_learn (", ") u_learner (", "instance is u_learner"),
    ("the compute unit renamed in link.cfg", 2, "nk=undertone_krnl:1:undertone_krnl_1",
     "nk=undertone_krnl:1:undertone_krnl_2", "compute unit is undertone_krnl_2"),
    ("another unit in the Tcl", 0, "set unit_name        level0_i/ulp/undertone_krnl_1\n",
     "set unit_name        level0_i/ulp/undertone_krnl_2\n", "the Tcl's unit is level0_i/ulp/undertone_krnl_2"),
    ("the learner's pblock of SLR0", 0, "set pblock_name      pblock_dynamic_SLR1",
     "set pblock_name      pblock_dynamic_SLR0", "pblock is pblock_dynamic_SLR0, not pblock_dynamic_SLR1"),
    ("the unit's pblock of SLR1", 0, "set unit_pblock_name pblock_dynamic_SLR0",
     "set unit_pblock_name pblock_dynamic_SLR1", "the unit's pblock is pblock_dynamic_SLR1"),
    ("a refusal made a message", 0, 'error "FLOORPLAN-NO-PBLOCK:', 'puts "FLOORPLAN-NO-PBLOCK:',
     "by the name FLOORPLAN-NO-PBLOCK"),
    ("&& for || in the assignment's test", 0, "!= 1 || [get_property NAME $after]", "!= 1 && [get_property NAME $after]",
     "the test before FLOORPLAN-NOT-ASSIGNED"),
    ("no cell taken for one", 0, "if {[llength $cells] != 1} {", "if {[llength $cells] != 0} {",
     "the test before FLOORPLAN-NO-CELL"),
    ("&& for || in the unit's read-back", 0, "== 0 || $rest_in ne", "== 0 && $rest_in ne",
     "the test before FLOORPLAN-NOT-ASSIGNED"),
    ("the learner's read-back from the unit's primitives", 0,
     'set mine [get_cells -quiet -hierarchical -filter "IS_PRIMITIVE && NAME =~ $cell_name/*"]',
     'set mine [get_cells -quiet -hierarchical -filter "IS_PRIMITIVE && NAME =~ $unit_name/*"]',
     "read back each side's primitives after"),
    ("the assignment dropped", 0, "add_cells_to_pblock $pblocks $cells\n", "", "the Tcl's assignment is not once"),
    ("the learner assigned before the unit", 0,
     "undertone_assign $unit_name $unit_pblock_name\nundertone_assign $cell_name $pblock_name\n",
     "undertone_assign $cell_name $pblock_name\nundertone_assign $unit_name $unit_pblock_name\n",
     "assign the unit and then its learner"),
    ("the unit's assignment dropped", 0, "undertone_assign $unit_name $unit_pblock_name\n", "",
     "assign the unit and then its learner"),
    ("a line of the code changed, comments aside", 0, "set under [llength", "set under  [llength",
     "the split's code is not 70e3956's"),
    ("the split's hook at routing", 1, '"vpl.impl.place_design,$(pwd)/hw/floorplan_split.tcl"',
     '"vpl.impl.route_design,$(pwd)/hw/floorplan_split.tcl"', "at vpl.impl.route_design"),
    ("the split's hook for every target", 1, 'if [ "$T" = hw ]; then\n  case "$FLOORPLAN" in',
     'if true; then\n  case "$FLOORPLAN" in', "not inside the branch"),
    ("the split's hook dropped", 1,
     '      HOOK=(--linkhook.do_first "vpl.impl.place_design,$(pwd)/hw/floorplan_split.tcl")\n', "",
     "does not hand hw/floorplan_split.tcl"),
    ("none given a hook", 1, "      ;;\n  esac\nfi\nEXTRA=()",
     "      ;;\n    none)\n      HOOK=(--linkhook.do_first \"vpl.impl.place_design,$(pwd)/hw/floorplan_none.tcl\")\n"
     "      ;;\n  esac\nfi\nEXTRA=()", "gives --floorplan none a hook"),
    ("the hook not chosen by --floorplan", 1, '  case "$FLOORPLAN" in\n', '  case "learn" in\n',
     "not chosen by --floorplan"),
)


def test_krnl_floorplan_sees_each_fault_planted_in_the_split_or_its_hook():
    for what, which, old, new, said in SPLIT_PLANTED:
        texts = list(split_texts())
        assert texts[which].count(old) == 1, "the plant %r no longer applies" % what
        texts[which] = texts[which].replace(old, new)
        got = split_findings(*texts)
        assert any(said in f for f in got), "%s: not reported (%r)" % (what, got)
