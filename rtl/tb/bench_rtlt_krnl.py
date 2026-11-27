"""The kernel's boundary between the learner and the core, registered both ways (parcel RTL-T, round 6;
docs/rtl/rtlt.md), on the packaged top under each profile.

  write_then_read_at_once   THE CORE'S PORT IS REGISTERED AFTER learn_port, AND A READ WAITS ONE CLOCK MORE.
                            Through the AXI4-Lite port alone: each shape register and mask word of the stopped
                            core written, and read back straight after its write; a write the core refuses, and
                            `refusal` read straight after, then cleared and read again; the same for the
                            learner's `lrn_refusal`; a load, a commit's lower word, its upper word, and
                            `commit_at`'s two words read straight after each. Every word against the one written
                            or the name stated here, through `harness.hold`
  boundary_at_every_clock   A WHITE-BOX HOLD, AT EVERY FALLING EDGE, of what docs/rtl/rtlt.md section 1 claims, over
                            a short run, `krn_reset`, and the main run of bench_krnl_learn (an update named, made
                            and finished, two writes held back, a commit and its swap), each run held whole
                            against the model as krnl_learn_host holds it:
                              - the core's port (c_*) is learn_port's choice (p_*) of the edge before, or 0 after a
                                reset;
                              - the learner's copy of the bus (lb_*) is the bus (bus_*);
                              - the learner's next index (l_next) is the core's next_index;
                              - the learner's commit, commit index and shape views are the core's, at every edge
                                but the one after the core took a commit's upper word or a configure;
                              - at every edge whose naming of an update the learner takes, all of them are the
                                core's, with no exception.
                            Signals are read by name, as bench_poolram's s4_old_at_every_edge reads its own.

WHAT THIS BENCH CANNOT SEE: placement and timing; the clock a host operation lands at (a host cannot choose it,
so a fault that shows only at a clock no AXI4-Lite write reaches is not driven here); the views' exceptions on
any stream but these two runs; the order of the learner's last word and a commit at the clock, which the kernel
never makes adjacent (docs/rtl/rtlt.md, section 3).
"""
import os

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C
from model import weights

import harness
import core_host
import seam_host as seam
import learn_host as lh
import krnl_host as kh
import krnl_learn_host as kl

PROFILE = os.environ["UNDERTONE_PROFILE"]
CH = C.PROFILES[PROFILE]["channels"]
SLOT = C.MEMORY_SLOT_BYTES
PERIOD = seam.period(PROFILE)
SIGMA = kh.SIGMA_SMALL[PROFILE]
SEED = 20261127
F = C.LEARN_UPDATE_FRAMES
T = C.MAX_TAPS                       # the packaged top's B_TAPS, read back through cap_taps below
WORD_BITS = C.BUS["word_bits"]
WORD_MASK = (1 << WORD_BITS) - 1
BOUNDARY_PREFIX = b"undertone-rtlt-boundary\x00"

# A short first run, with one record and no operation; then krn_reset; then bench_krnl_learn's main run, worked by
# hand there at T = 128 (docs/rtl/krnl-learn.md, section 4).
PRE_FRAMES, PRE_BASE = 120, 0x10000
PRE_RECORDS = [kh.rec(40, 3, 1)]
FRAMES, BASE = 1080, 0x40000
RECORDS = [kh.rec(64, 3, 1), kh.rec(384, 0, 1), kh.rec(640, 3, 1), kh.rec(720, 5, 2)]
U = 760
FINISH = U + F
EARLY_AT, COMMIT_AT = 1030, 1040


def other_set(profile, taps):
    return lh.matched_blob(profile, dict((c, [0] * (taps - 1) + [-(c + 3)]) for c in range(CH)))


def main_ops():
    return [kl.Op(10, "update", U, 10, U - 1),
            kl.Op(770, "commit", EARLY_AT, 770, FINISH - 1),
            kl.Op(780, "write_shadow", other_set(PROFILE, T), 780, FINISH - 1),
            kl.Op(1020, "commit", COMMIT_AT, FINISH, COMMIT_AT - 2)]


def mem_kw():
    return dict(stall=0.02, stall_len=20, answer_delay=8)


def u(signal):
    """A signal's value as an unsigned integer; an X or a Z fails the test by the signal's name."""
    value = signal.value
    text = str(value)
    assert set(text) <= {"0", "1"}, "%s = %s" % (getattr(signal, "_name", signal), text)
    return int(text, 2)


# ------------------------------------------------------------------ a write, and the read straight after it

@cocotb.test()
async def write_then_read_at_once(dut):
    test = "write_then_read_at_once"
    host, _mem = await kh.begin(dut, base=PRE_BASE, size=4096, seed=SEED)
    seen, want, what = [], [], []
    ops = []                                                    # (clock, a write?) of each operation on the bus
    watching = [True]

    async def watch_bus():
        clock = 0
        while watching[0]:
            await FallingEdge(dut.ap_clk)
            clock += 1
            if str(dut.bus_valid.value) == "1":
                ops.append((clock, str(dut.bus_we.value) == "1"))

    spy = cocotb.start_soon(watch_bus())

    def note(label, have, expected):
        seen.append(have)
        want.append(expected)
        what.append(label)

    def hold(part):
        try:
            core_host.hold_words(test, "%s: %d words, each read straight after a write" % (part, len(seen)), seen, want)
        except harness.Mismatch as e:
            raise AssertionError("%s: word %d (%s): 0x%X where 0x%X" % (e, e.at, what[e.at], seen[e.at], want[e.at]))
        del seen[:], want[:], what[:]

    for k, name in enumerate(core_host.SHAPE_SCALARS):          # the core is stopped: each is taken
        value = 0x5A00 + 17 * k
        await host.write(kh.off(name), value)
        note(name, await host.get(name), value)
    for k in range(C.REGISTERS["shape_masks"][2]):
        value = 0x300 + k
        await host.write(kh.off("shape_masks", k), value)
        note("shape_masks word %d" % k, await host.get("shape_masks", k), value)
    await host.write(kh.off("status"), 0)                       # a read-only row: REGISTER_ACCESS
    note("refusal after a write to status", await host.get("refusal"), kh.code("REGISTER_ACCESS"))
    await host.write(kh.off("refusal"), 0)
    note("refusal after it is cleared", await host.get("refusal"), 0)
    await host.write(kh.off("lrn_status"), 1)                   # the learner's read-only row: REGISTER_ACCESS
    note("lrn_refusal after a write to lrn_status", await host.get("lrn_refusal"), kh.code("REGISTER_ACCESS"))
    await host.write(kh.off("lrn_refusal"), 0)
    note("lrn_refusal after it is cleared", await host.get("lrn_refusal"), 0)
    hold("the stopped core")

    blob = lh.start_blob(PROFILE, 4)
    await kh.load_core(host, blob, 3)                           # no frame comes: the source is not started
    at = (1 << WORD_BITS) + 77
    await host.write(kh.off("commit_at", 0), at & WORD_MASK)
    note("commit_at's lower word before the commit", await host.get("commit_at", 0), 0)
    await host.write(kh.off("commit_at", 1), at >> WORD_BITS)
    note("commit_at's upper word after the commit", await host.get("commit_at", 1), at >> WORD_BITS)
    note("commit_at's lower word after the commit", await host.get("commit_at", 0), at & WORD_MASK)
    note("refusal after the commit", await host.get("refusal"), 0)
    await host.write(kh.off("commit_at", 1), 0)                 # a second commit: SWAP_PENDING
    note("refusal after a second commit", await host.get("refusal"), kh.code("SWAP_PENDING"))
    hold("the running core")
    watching[0] = False
    await spy
    gaps = [b[0] - a[0] for a, b in zip(ops, ops[1:]) if a[1]]
    assert gaps, "no operation followed a write on the bus"
    dut._log.warning("RTLT-SPACING %d operations on the bus; a write to the next operation: %d to %d clocks",
                     len(ops), min(gaps), max(gaps))
    assert min(gaps) >= 3, "an operation reached the bus %d clock(s) after a write" % min(gaps)


# ------------------------------------------------------------------ the boundary, at every clock

class Boundary:
    """Samples the kernel at every falling edge and keeps, for each claim, the words seen and the words the claim
    says they must be. `hold` leaves one evidence line a claim."""

    VIEWS = (("l_commit", "commit_valid"), ("lv_commit_at", "commit_at"), ("lv_taps", "cfg_taps"),
             ("lv_filters", "cfg_filters"), ("lv_rows", "cfg_rows"), ("lv_pool", "cfg_pool"),
             ("lv_shift", "cfg_score_shift"), ("lv_rect_abs", "cfg_rect_abs"), ("lv_no_hidden", "cfg_no_hidden"))
    WIDTHS = (1, 64, 32, 32, 32, 32, 32, 1, 1)
    HI = C.REGISTERS["commit_at"][0] + WORD_BITS // 8
    CFG = C.REGISTERS["configure"][0]
    NAMING = C.REGISTERS["lrn_update_at"][0] + WORD_BITS // 8

    def __init__(self, dut):
        self.dut, self.on = dut, True
        self.claims = dict((name, ([], [])) for name in ("port", "bus", "next", "views", "naming"))
        self.edges = self.excepted = self.namings = self.frames = 0

    def port(self, prefix):
        d = self.dut
        return ((u(getattr(d, prefix + "valid")) << 45) | (u(getattr(d, prefix + "we")) << 44)
                | (u(getattr(d, prefix + "addr")) << 32) | u(getattr(d, prefix + "wdata")))

    def bus(self, prefix):
        d = self.dut
        return ((u(getattr(d, prefix + "_valid")) << 45) | (u(getattr(d, prefix + "_we")) << 44)
                | (u(getattr(d, prefix + "_addr")) << 32) | u(getattr(d, prefix + "_wdata")))

    def views(self):
        mine, core = 0, 0
        for (lname, cname), width in zip(self.VIEWS, self.WIDTHS):
            mine = (mine << width) | u(getattr(self.dut, lname))
            core = (core << width) | u(getattr(self.dut.u_core, cname))
        return mine, core

    def add(self, claim, have, expected):
        self.claims[claim][0].append(have)
        self.claims[claim][1].append(expected)

    async def run(self):
        d = self.dut
        prev_p, prev_rst, prev_landing = None, 1, False
        last_next = None
        while self.on:
            await FallingEdge(d.ap_clk)
            if str(d.ap_rst_n.value) != "1":
                prev_p, prev_rst, prev_landing = None, 1, False
                continue
            self.edges += 1
            rst = u(d.chain_rst)
            p, c = self.port("p_"), self.port("c_")
            if prev_p is not None:
                self.add("port", c, 0 if prev_rst else prev_p)
            self.add("bus", self.bus("lb"), self.bus("bus"))
            ln, cn = u(d.l_next), u(d.u_core.next_index)
            self.add("next", ln, cn)
            if last_next is not None and cn == last_next + 1:
                self.frames += 1
            last_next = cn
            mine, core = self.views()
            if prev_landing:
                self.excepted += 1                    # the edge after the core took a commit or a configure
            else:
                self.add("views", mine, core)
            lb_naming = (u(d.lb_valid) and u(d.lb_we) and u(d.lb_addr) == self.NAMING)
            if lb_naming:                             # the learner takes a naming at the next edge: no exception
                self.namings += 1
                self.add("naming", mine, core)
            c_valid, c_we, c_addr = (c >> 45) & 1, (c >> 44) & 1, (c >> 32) & 0xFFF
            prev_landing = bool(c_valid and c_we and c_addr in (self.HI, self.CFG))
            prev_p, prev_rst = p, rst

    WIDTH = {"port": 6, "bus": 6, "next": 8, "views": 29, "naming": 29}
    WHAT = {"port": "c_* against p_* one edge before", "bus": "lb_* against bus_*",
            "next": "l_next against u_core.next_index",
            "views": "the learner's commit, commit index and shape views against the core's, but after a commit or "
                     "a configure landed",
            "naming": "the same views at each edge whose naming the learner takes"}

    def hold(self, test, label):
        """Hold every claim sampled since the last hold, then forget them. Each claim's samples are held through the
        harness under the name "<test>: the boundary", so that they are not counted among the test's records, which
        are score records. A claim that fails is then held once more under the test's own name, one word, so that
        the harness's MISMATCH is the test's (the stage reads a mutant's kind there)."""
        held = 0
        for claim in ("port", "bus", "next", "views", "naming"):
            seen, expected = self.claims[claim]
            self.claims[claim] = ([], [])
            if not seen:
                continue
            what = "%s, every falling edge: %s" % (label, self.WHAT[claim])
            try:
                harness.hold(test + ": the boundary", what, seen, expected, width_bytes=self.WIDTH[claim],
                             prefix=BOUNDARY_PREFIX)
            except harness.Mismatch as e:
                self.dut._log.warning("RTLT-BOUNDARY-FAILS %s: sample %d of %d, 0x%X where 0x%X", what, e.at,
                                      len(seen), seen[e.at] if e.at < len(seen) else -1,
                                      expected[e.at] if e.at < len(expected) else -1)
                harness.hold(test, "%s: first fails at sample %d of %d" % (what, e.at, len(seen)), [1], [0],
                             width_bytes=1, prefix=BOUNDARY_PREFIX)
            held += len(seen)
        return held


@cocotb.test()
async def boundary_at_every_clock(dut):
    test = "boundary_at_every_clock"
    start = lh.start_blob(PROFILE, T)
    case = seam.Case(PROFILE, SEED, SIGMA, FRAMES, RECORDS, start, 3)
    ops = main_ops()
    host, mem = await kh.begin(dut, base=PRE_BASE, size=PRE_FRAMES * SLOT, seed=SEED, **mem_kw())
    boundary = Boundary(dut)
    task = cocotb.start_soon(boundary.run())

    # Before any run: a write and a read, and the claims held over them, so that a fault of the bus's copy or the
    # core's port shows here, by the harness, before any check of a run's own can fail on it.
    await host.write(kh.off("refusal"), 0)
    taps = await host.get("cap_taps")
    await kh.clocks(host, 4)
    assert boundary.hold(test, "a write and a read") > 0
    assert taps == T, "the packaged top advertises %d taps, not the %d this test is worked at" % (taps, T)

    pre = seam.Case(PROFILE, SEED + 1, SIGMA, PRE_FRAMES, PRE_RECORDS, start, 1)
    _l, _r, _o, pre_held = await kl.learning_run(test, "a short run, no operation", host, mem, pre, PRE_BASE, [],
                                                 PERIOD, close=False)
    boundary.hold(test, "a short run")
    await kh.again(host, mem, BASE, FRAMES * SLOT, **mem_kw())
    _l, _r, _o, main_held = await kl.learning_run(test, "four records at 128 taps, the update at %d, the commit at %d"
                                                  % (U, COMMIT_AT), host, mem, case, BASE, ops, PERIOD, close=False)
    boundary.on = False
    await task
    dut._log.warning("RTLT-BOUNDARY %d falling edges sampled, %d frames, %d naming edge(s), %d edge(s) excepted",
                     boundary.edges, boundary.frames, boundary.namings, boundary.excepted)
    boundary.hold(test, "krn_reset and the main run")
    main_held.close()
    pre_held.close()
    assert boundary.namings >= 1 and boundary.frames >= FRAMES and boundary.excepted >= 2, (
        boundary.namings, boundary.frames, boundary.excepted)
