# The out-of-context synthesis of one module, for hw/ooc.sh. Parcel BLD, round 6; docs/rtl/build.md, section 8.
# After the lead's ooc5t.tcl of round 5 (docs/studies/SYN-learn.md, "A timing estimate, made after"):
#
#   vivado -mode batch -nojournal -log <name>.log -source hw/ooc.tcl \
#       -tclargs <name> <top> <part> <generics|none> <period ns> <clock port> <out folder> <source> ...
#
# The clock is the one port named, at the period given; the inputs and outputs are left unconstrained, so only paths
# from a register to a register are timed, with synthesis's delays. No implementation, no bitstream, nothing on the
# card. It stops by name unless the port and the clock are each one after synthesis: OOC-NO-CLOCK-PORT,
# OOC-NO-CLOCK. When it has written its four reports it prints one line beginning OOC-DONE.
#
# What it cannot see: the module in the kernel; any path into or out of it; placement and routing.

set name   [lindex $argv 0]
set top    [lindex $argv 1]
set part   [lindex $argv 2]
set gens   [lindex $argv 3]
set period [lindex $argv 4]
set port   [lindex $argv 5]
set out    [lindex $argv 6]
set_param general.maxThreads 4
foreach f [lrange $argv 7 end] { read_verilog -sv $f }
set xdc [file join $out ${name}.clk.xdc]
set fh [open $xdc w]
puts $fh "create_clock -period $period -name clk \[get_ports $port\]"
close $fh
read_xdc $xdc
set g {}
if {$gens ne "none"} { foreach kv [split $gens ","] { lappend g -generic $kv } }
synth_design -top $top -part $part -mode out_of_context {*}$g
if {[llength [get_ports -quiet $port]] != 1} {
    error "OOC-NO-CLOCK-PORT: [llength [get_ports -quiet $port]] ports of $top are named $port"
}
if {[llength [get_clocks -quiet clk]] != 1} {
    error "OOC-NO-CLOCK: the clock clk on $port is not one clock after synthesis"
}
report_utilization -file [file join $out ${name}.util.rpt]
report_utilization -hierarchical -file [file join $out ${name}.hier.rpt]
report_timing_summary -max_paths 20 -file [file join $out ${name}.timing.rpt]
report_timing -max_paths 40 -nworst 1 -unique_pins -sort_by slack -file [file join $out ${name}.paths.rpt]
puts "OOC-DONE $name $top $part $gens $period $port"
