"""The host library's learner calls over the simulated kernel under s24x3, held against the model: LRN-C's flow at
M = 1,024. Round 9, parcel S24C; docs/host/s24c.md, section 8 (the lead's rulings of 2026-12-07, 07:39 item 3, and
08:33: two rows from two modules; its twin is bench_s24c_rich.py, LRN-C's rich).

Until these benches, the library's lrn_open, lrn_update, lrn_commit, lrn_write_shadow, lrn_clear and lrn_registers
were held against the RTL under neither profile: the learner's registers by krnl-learn through the port directly, the
library's calls by the stand-in (which is the model) and by three s16x1 card days. Here the library runs as it will on
the s24x3 card day: its procedures through the coroutine driver (`host.drive.AsyncHost`) over `host_sim.Sim`, and its
learner calls in host/run_case.py's order and loop (`s24c_host.drive`). Nothing writes a register but the library,
except the reads of next_index that place each operation, as run_case's are.

The kernel is the packaged top, rtl/krnl/undertone_krnl.sv at its defaults (128 taps), with rtl/learn/learn.sv inside
it, under s24x3 (the row's one profile). The source's table is sigma 13/2's, a short one (krnl_host.SIGMA_SMALL): a
full table through the library is the card day's (its e0_1477 run first).

THE EXPECTATION IS THE MODEL'S: hw/lrnc's case at M = 1,024 under s24x3, run by hw/lrnc/windows.py's run_script at
each operation's "after", its windows by windows.rule, and the runs at every window's lo and hi the same run
(`s24c_host.lrnc_expectation`, which also holds the outcomes to the case's intended ones and the counts to LRN-C's by
hand). `s24c_host.hold` holds every record, each operation's outcome, the 20 end registers, and each operation's
bracket inside its window. The test's body is `s24c_host.learned`.

WHAT IT HOLDS
  flow_through_the_library   from E1's blank start: an update at M, taken; its commit at 2M, taken. 4,096 frames

THE MUTANT (rtl/tb/benches.toml, row s24c-learn-s24x3), read against the record its fault predicts, worked by the model
on the desktop before the run (docs/host/s24c.md, section 8):
  learner-line-rotated   the learner's delay line takes each frame's channels as (1, 2, 0): flow's records are the
                         model's to record 2,047, and record 2,048, the commit's, differs in its score (4,399,297,051
                         where the model's is 4,399,275,616); outcomes and counts are the model's. Under s16x1 there is
                         one channel and nothing to rotate: only this profile shows it

WHAT IT CANNOT SEE: XRT, the shim and the card's timing; the clock an operation lands at inside its window; a fault
the model's run shares (the expectation is made by the model's code, as LRN-C's is).
"""
import os

import cocotb

import s24c_host as H

PROFILE = os.environ["UNDERTONE_PROFILE"]
M = 1024


@cocotb.test()
async def flow_through_the_library(dut):
    await H.learned(dut, "flow_through_the_library", PROFILE, "flow", M)
