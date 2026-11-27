# The kernel held in SLR0 and its learner placed in SLR1. The lead's, round 5, 2026-11-26; docs/rtl/krnl.md,
# section 7, rows K31 to K36.
#
# Brought in by parcel BLD, round 6 (docs/rtl/build.md), from commit 70e3956 on the branch lead/krnl-l-split, where
# it was hw/floorplan_learn.tcl: every line of this file but this paragraph is that file's, unchanged, and
# tests/test_krnl_floorplan.py holds them to a hash of that file's. It was never linked. hw/build.sh hands it to
# v++ only when asked, `--floorplan split`; its default is still hw/floorplan_learn.tcl, the learner alone in SLR1.
#
# v++ sources this before placement, in the implementation run's own Vivado with the whole design open:
# hw/build.sh hands it over for -t hw only, as --linkhook.do_first at vpl.impl.place_design. It adds two
# hierarchical cells to two of the platform's pblocks, in this order: the compute unit to the pblock for SLR0,
# where its memory and its control are, and then the learner's instance inside it (rtl/krnl/undertone_krnl.sv,
# u_learn) to the pblock for SLR1. The learner's own assignment is the more specific, and holds for its cells;
# the rest of the unit stays in SLR0. The platform's own hook (its preopt.tcl) adds its SLR hierarchies to these
# pblocks the same way. The netlist is unchanged: this says where the kernel sits, not what it computes.
#
# The first fallback (9bf71d7) moved the learner alone, and the placer, free to put the rest of the unit anywhere,
# put it all in SLR1 beside the learner (K35). Hence the unit's own assignment here.
#
# It stops the build by name unless each cell and each pblock is exactly one, unless each cell is in its pblock
# just after its assignment, and unless, after both, every primitive of the unit outside the learner is in the
# unit's pblock and every primitive of the learner in the learner's: FLOORPLAN-NO-CELL, FLOORPLAN-NO-PBLOCK,
# FLOORPLAN-NOT-ASSIGNED. It prints one line beginning UNDERTONE-FLOORPLAN for each assignment, and one at the end.
#
# The paths are the ones round 5's first link of f9477c5 printed after placement
# (level0_i/ulp/undertone_krnl_1/inst/u_learn/...). tests/test_krnl_floorplan.py holds the last names to the
# top's instance and the compute unit's name to hw/link.cfg's.
#
# What it cannot see: whether the placer finds room in each pblock, whether the design then routes, and whether
# the learner's paths across the SLR boundary meet the clock. Those are the link's record. And the read-back's
# stop was never reached in the lead's trials: a primitive of the unit put in another pblock beforehand was taken
# into the unit's when the unit was assigned (the fourth trial), so the read-back passed. Its passing case was run
# and placed as it said.

set unit_name        level0_i/ulp/undertone_krnl_1
set unit_pblock_name pblock_dynamic_SLR0
set cell_name        level0_i/ulp/undertone_krnl_1/inst/u_learn
set pblock_name      pblock_dynamic_SLR1

proc undertone_assign {name pblock_name} {
    set cells [get_cells -quiet $name]
    if {[llength $cells] != 1} {
        error "FLOORPLAN-NO-CELL: [llength $cells] cells are named $name; it must be one"
    }
    if {[get_property IS_PRIMITIVE $cells]} {
        error "FLOORPLAN-NO-CELL: $name is a primitive, not a hierarchy"
    }
    set pblocks [get_pblocks -quiet $pblock_name]
    if {[llength $pblocks] != 1} {
        error "FLOORPLAN-NO-PBLOCK: [llength $pblocks] pblocks are named $pblock_name"
    }
    set before [get_pblocks -quiet -of_objects $cells]
    add_cells_to_pblock $pblocks $cells
    set after [get_pblocks -quiet -of_objects $cells]
    if {[llength $after] != 1 || [get_property NAME $after] ne $pblock_name} {
        error "FLOORPLAN-NOT-ASSIGNED: $name is in '$after' after the assignment, not in $pblock_name"
    }
    set under [llength [get_cells -quiet -hierarchical -filter "IS_PRIMITIVE && NAME =~ $name/*"]]
    puts "UNDERTONE-FLOORPLAN: $name, in '$before' before, is in $after now, with $under primitives under it"
}

undertone_assign $unit_name $unit_pblock_name
undertone_assign $cell_name $pblock_name

# Read back by primitives. Once its learner has a pblock of its own, the unit reports none of its own (the lead's
# third trial, 2026-11-26), though its other cells are placed in its pblock; so each side is held by the pblocks
# of the primitives under it.
set rest [get_cells -quiet -hierarchical -filter "IS_PRIMITIVE && NAME =~ $unit_name/* && NAME !~ $cell_name/*"]
set rest_in [lsort -unique [get_property -quiet NAME [get_pblocks -quiet -of_objects $rest]]]
if {[llength $rest] == 0 || $rest_in ne $unit_pblock_name} {
    error "FLOORPLAN-NOT-ASSIGNED: the [llength $rest] other primitives of $unit_name are in '$rest_in', not in $unit_pblock_name alone"
}
set mine [get_cells -quiet -hierarchical -filter "IS_PRIMITIVE && NAME =~ $cell_name/*"]
set mine_in [lsort -unique [get_property -quiet NAME [get_pblocks -quiet -of_objects $mine]]]
if {[llength $mine] == 0 || $mine_in ne $pblock_name} {
    error "FLOORPLAN-NOT-ASSIGNED: the [llength $mine] primitives of $cell_name are in '$mine_in', not in $pblock_name alone"
}
puts "UNDERTONE-FLOORPLAN: [llength $rest] other primitives of the unit in $rest_in, [llength $mine] of its learner in $mine_in"
