"""The host library's learner calls over the simulated kernel under s24x3, held against the model: LRN-C's rich at
M = 1,024, its refusals through the library among them. Round 9, parcel S24C; docs/host/s24c.md, section 8 (the lead's
ruling of 2026-12-07 08:33: two rows from two modules, rich in a row of its own; its twin is bench_s24c_learn.py).

Everything bench_s24c_learn.py's docstring says of the kernel, the library's drive and the expectation holds here; the
test's body is the same, `s24c_host.learned`, on LRN-C's rich.

WHAT IT HOLDS
  rich_through_the_library   from e0's matched filter: an update made unmade (QUANTISE_INPUT, read by a clear);
                             UPDATE_UNFINISHED three times; SWAP_PENDING twice; SWAP_INDEX twice (the core's and the
                             learner's); two more updates and their commits, taken. 7,168 frames

THE MUTANT (rtl/tb/benches.toml, row s24c-rich-s24x3), read against the register its fault predicts, worked by the
model on the desktop before the run (docs/host/s24c.md, section 8):
  count0-reads-count1    lrn_registers' read of lrn_count0 answers lrn_count1: rich's end registers differ at
                         lrn_count0, 42 where the model's is 39 (flow's two counts are equal, 32, and do not show it)

WHAT IT CANNOT SEE: XRT, the shim and the card's timing; the clock an operation lands at inside its window; a fault
the model's run shares (the expectation is made by the model's code, as LRN-C's is).
"""
import os

import cocotb

import s24c_host as H

PROFILE = os.environ["UNDERTONE_PROFILE"]
M = 1024


@cocotb.test()
async def rich_through_the_library(dut):
    await H.learned(dut, "rich_through_the_library", PROFILE, "rich", M)
