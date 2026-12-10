"""v1.0's learner with the whitening absent (rtl/learn/learn_rtlw.sv, learn_small_o0), held to model/learner.py at
order_max 0 word for word (parcel RTL-W, round 10; docs/rtl/rtlw.md, section 7).

learn_small_o0 is learn_small line for line with the learner at B_ORDER_MAX = 0: no lag sums and no whitening are
built (the generate is off), and the order's two rows read 0. Its bounds are learn_small's: 6 taps at most,
count_bits 3, an update time of 16 frames, a frame every 20 clocks a channel. Each run is held whole through
`learn_host.small_case`, as bench_learn.py's are, against `model.learner.Learner(..., order_max=0)`.

THE CASES are LRN-B's and LRN-D's vectors (vectors/lrn-b, vectors/lrn-d), those of this profile, driven with their
frames, truth and scripts as written, at this build's bounds: the vectors' own update times and count_bits are
not this build's, so the expectation is the model's run at this build's, never the vector's figures. After the
script each case gains one commit, F + 4 frames after its last update, and an impulse a channel, so that a set
the learner makes is seen coefficient by coefficient; and one record far past the end, so that an update is made
at u itself (bench_learn.py's reason). A write_shadow of "start" writes the vectors' start set.

  lrn_b_cases          the profile's two LRN-B cases: ties, an unmade update, FULL at a small count
  lrn_d_case           the profile's LRN-D case: the reset's seam, or the reset at the edges
  the_order_rows_at_0  lrn_cap_order 0; lrn_order 0, a write of 1 and of 2 refused LEARN_ORDER, of 0 taken; an
                       update after them v1.0's

WHAT IT CANNOT SEE (rtlw.md's limits): the streams are the ones named, and v1.0's own rows (learn-*, rtle-*,
learn-chain-*, krnl-learn-*) hold the rest at order 0 on the order_max 2 build; a register check is an assertion.
"""
import json
import os
import random

import cocotb

from spec import constants as C

import learn_host as lh

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
CH = PROF["channels"]
SMAX = PROF["sample_max"]
TAPS = 6            # learn_small_o0's most taps
F = 16              # its update time
NB = 3              # its count_bits
ORDER_MAX = 0       # its order_max
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def cases(parcel):
    with open(os.path.join(ROOT, "vectors", parcel, "cases.json"), encoding="utf-8") as f:
        return [c for c in json.load(f)["cases"] if c["profile"] == PROFILE]


def zero_blob(taps):
    """The vectors' start set: every coefficient 0, head weight 1."""
    return lh.matched_blob(PROFILE, dict((c, [0] * taps) for c in range(CH)))


def stream_case(case):
    """A vector's case at this build's bounds (the module's docstring)."""
    taps = case["taps"]
    blob = zero_blob(taps)
    script = {}
    for index, op, argument in case["script"]:
        script.setdefault(index, []).append((op, blob if argument == "start" else argument))
    last_u = max([a for _i, op, a in case["script"] if op == "update"] + [0])
    commit = max(len(case["frames"]), max(script) + 1, last_u + F) + 4
    script.setdefault(commit, []).append(("commit", commit))
    frames = [tuple(f) for f in case["frames"]]
    frames = frames + lh.zeros(PROFILE, commit - len(frames)) + lh.impulses(PROFILE, taps)
    return {"name": case["name"], "taps": taps, "blob": blob, "script": script, "frames": frames,
            "records": case["truth_indexes"] + [len(frames) + 100]}


def stream_order_rows():
    rng = random.Random(2026121004 + CH)
    taps = 4
    frames = [tuple(rng.randint(-50, 50) for _ in range(CH)) for _ in range(40)]
    u, c = 20, 20 + F + 2
    frames = frames + lh.zeros(PROFILE, c - len(frames)) + lh.impulses(PROFILE, taps)
    script = {0: [("order", 1), ("order", 0), ("order", 2), ("order", -1)], 2: [("update", u)],
              4: [("order", 0)], c: [("commit", c)]}
    return {"name": "the order at order_max 0", "taps": taps, "blob": lh.start_blob(PROFILE, taps),
            "script": script, "frames": frames, "records": [6, 18]}


def model_of(s):
    return lh.model_run(s["blob"], s["records"], s["frames"], s["script"], F, NB, order_max=ORDER_MAX)


async def run(dut, test, s, **kw):
    bench = lh.Small(dut, PROFILE)
    return await lh.small_case(bench, test, s["name"], s["blob"], s["records"], s["frames"], s["script"],
                               update_frames=F, count_bits=NB, order_max=ORDER_MAX, model=model_of(s), **kw)


@cocotb.test()
async def lrn_b_cases(dut):
    for case in cases("lrn-b"):
        await run(dut, "lrn_b_cases", stream_case(case))


@cocotb.test()
async def lrn_d_case(dut):
    for case in cases("lrn-d"):
        await run(dut, "lrn_d_case", stream_case(case))


@cocotb.test()
async def the_order_rows_at_0(dut):
    s = stream_order_rows()

    async def read_rows(d):
        have = (await lh.read(d, "lrn_order"), await lh.read(d, "lrn_cap_order"))
        assert have == (0, ORDER_MAX), "lrn_order and lrn_cap_order %r, the model's %r" % (have, (0, ORDER_MAX))

    learner = await run(dut, "the_order_rows_at_0", s, probes={0: read_rows, 1: read_rows, 5: read_rows,
                                                                len(s["frames"]): read_rows})
    assert [(u["order"], u["name"]) for u in learner.updates] == [(0, None)]
