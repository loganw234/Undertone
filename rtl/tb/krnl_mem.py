"""The memory model for the kernel's benches: an AXI4 write slave on m_axi_gmem, written for this parcel.

One coroutine, one look a clock. At each rising edge it reads what the kernel
put on the bus before that edge and what it itself drove, takes each handshake,
and drives its readies and its answer for the next edge. What it does that the
benches need:

  - every beat is logged with its address and its clock, in the order taken,
    so a record written twice, or one too many, is seen even when memory holds
    the right bytes (`beats`);
  - the address, the data and the answer channels can each be held: at random
    from a seed (`stall`, a hold begun with that chance a clock and lasting 1
    to `stall_len` clocks), or until a bench says (`hold_aw`, `hold_w`,
    `hold_b`), which is how a stall longer than the kernel's queue is made;
  - `renew` gives a fresh region and fresh logs for another run in one test;
  - every answer can be delayed (`answer_delay`), and the answer to the burst
    holding a named beat held for longer (`late_beat`, `late_clocks`), which is
    how a done raised before its last answer is caught;
  - one burst can be answered SLVERR (`error_burst`);
  - the buffer and a margin round it start as a pattern (`PATTERN`), so a slot
    never written shows;
  - every burst is checked against what the kernel must do (`faults`): size of
    one slot, INCR, at most 16 beats, no 4 KB page crossed, every strobe set,
    WLAST exactly on the last beat, every beat inside the region.

  - the two orders a slave may impose (AXI4, section A3.3.1, as remembered:
    BELIEVED, the specification not read): it always takes a beat of data
    only once its burst's address is taken (WREADY waits for the address),
    and with `aw_waits_for_w` it takes an address only at an edge where WVALID
    is high (AWREADY waits for WVALID). Under both at once, a master that
    waits for AWREADY before raising WVALID never gets either, and the bench's
    bound ends the test.

WHAT IT DOES NOT DO, each a stated limit of docs/rtl/krnl.md: it holds one
region of memory; it never reorders answers; it is this parcel's own reading
of AXI4, cross-checked once by `identity_on_axi_ram` against cocotbext-axi's
AxiRamWrite.
"""
import random

import cocotb
from cocotb.triggers import RisingEdge

from spec import constants as C

SLOT = C.MEMORY_SLOT_BYTES
PATTERN = 0xA5
PAGE = 4096
MAX_BEATS = 16


class Memory:
    def __init__(self, dut, base, size, margin=1024, seed=0, stall=0.0, stall_len=1, answer_delay=0, prefix="m_axi_gmem"):
        self.dut, self.p, self.clk = dut, prefix, dut.ap_clk
        self.rng = random.Random(seed)
        self.clock = 0
        self._drive = {"awready": 0, "wready": 0, "bvalid": 0}
        self._held = {"aw": 0, "w": 0, "b": 0}       # clocks left of a random hold on each channel
        self.renew(base, size, margin, stall, stall_len, answer_delay)
        self._sig("awready").value = 0
        self._sig("wready").value = 0
        self._sig("bvalid").value = 0
        self._sig("bresp").value = 0
        self._sig("bid").value = 0
        self.task = cocotb.start_soon(self._run())

    def renew(self, base, size, margin=1024, stall=0.0, stall_len=1, answer_delay=0):
        """A fresh region and fresh logs, for another run in the same test. Call it with nothing in flight."""
        self.lo, self.hi = base - margin, base + size + margin
        assert self.lo >= 0
        self.mem = bytearray([PATTERN]) * (self.hi - self.lo)
        self.stall, self.stall_len, self.answer_delay = stall, stall_len, answer_delay
        self.hold_aw = self.hold_w = self.hold_b = False
        self.aw_waits_for_w = False     # AWREADY only while WVALID is high, as a slave may (AXI4 A3.3.1, BELIEVED)
        self.late_beat, self.late_clocks = None, 0
        self.error_burst = None
        self.bursts = []        # (clock taken, address, beats, clock first offered)
        self._offered = None
        self.beats = []         # (clock, address, the 32 bytes)
        self.answers = []       # clock of each answer taken
        self.faults = []
        self._aw = []           # bursts whose address is taken: [address, beats, beats taken, burst number]
        self._b = []            # answers due: [clock due, resp]

    def _sig(self, name):
        return getattr(self.dut, "%s_%s" % (self.p, name))

    def _one(self, name):
        return str(self._sig(name).value) == "1"

    def read(self, address, length):
        assert self.lo <= address and address + length <= self.hi, "a read outside the model's region"
        return bytes(self.mem[address - self.lo:address - self.lo + length])

    def _stalled(self, channel):
        """A random hold: once begun (with probability `stall` a clock) it lasts 1 to `stall_len` clocks."""
        if self._held[channel] > 0:
            self._held[channel] -= 1
            return True
        if self.stall > 0 and self.rng.random() < self.stall:
            self._held[channel] = self.rng.randint(1, self.stall_len) - 1
            return True
        return False

    async def _run(self):
        while True:
            await RisingEdge(self.clk)
            self.clock += 1
            # ---- the handshakes at this edge ----
            awvalid = self._one("awvalid")
            if awvalid and self._offered is None:
                self._offered = self.clock              # the first edge this address was seen offered
            if self._drive["awready"] and awvalid:
                addr = self._sig("awaddr").value.to_unsigned()
                beats = self._sig("awlen").value.to_unsigned() + 1
                size = self._sig("awsize").value.to_unsigned()
                burst = self._sig("awburst").value.to_unsigned()
                n = len(self.bursts)
                self.bursts.append((self.clock, addr, beats, self._offered))
                self._offered = None
                if (1 << size) != SLOT or burst != 1 or beats > MAX_BEATS:
                    self.faults.append("burst %d: size %d, type %d, %d beats" % (n, size, burst, beats))
                if addr % SLOT or (addr % PAGE) + beats * SLOT > PAGE:
                    self.faults.append("burst %d at 0x%X of %d beats is unaligned or crosses a 4 KB page" % (n, addr, beats))
                self._aw.append([addr, beats, 0, n])
            if self._drive["wready"] and self._one("wvalid"):
                head = self._aw[0]
                at = head[0] + head[2] * SLOT
                data = self._sig("wdata").value.to_unsigned().to_bytes(SLOT, "little")
                strb = self._sig("wstrb").value.to_unsigned()
                last = self._one("wlast")
                if strb != (1 << SLOT) - 1:
                    self.faults.append("beat %d: strobes 0x%X" % (len(self.beats), strb))
                if last != (head[2] == head[1] - 1):
                    self.faults.append("beat %d: WLAST %d on beat %d of %d" % (len(self.beats), last, head[2], head[1]))
                if not (self.lo <= at and at + SLOT <= self.hi):
                    self.faults.append("beat %d at 0x%X is outside the region" % (len(self.beats), at))
                else:
                    self.mem[at - self.lo:at - self.lo + SLOT] = data
                self.beats.append((self.clock, at, data))
                head[2] += 1
                if head[2] == head[1]:
                    self._aw.pop(0)
                    delay = self.answer_delay and self.rng.randint(0, self.answer_delay)
                    if self.late_beat is not None and len(self.beats) - 1 >= self.late_beat \
                            and len(self.beats) - head[1] <= self.late_beat:
                        delay += self.late_clocks
                    self._b.append([self.clock + 1 + delay, 2 if head[3] == self.error_burst else 0])
            if self._drive["bvalid"] and self._one("bready"):
                self.answers.append(self.clock)
                self._b.pop(0)
                self._drive["bvalid"] = 0
            # ---- what to drive for the next edge ----
            wvalid_now = self._one("wvalid")
            self._drive["awready"] = int(not self._stalled("aw") and not self.hold_aw
                                         and (wvalid_now or not self.aw_waits_for_w))
            self._drive["wready"] = int(not self._stalled("w") and bool(self._aw) and not self.hold_w)
            due = not self._stalled("b") and bool(self._b) and self._b[0][0] <= self.clock and not self.hold_b
            if self._drive["bvalid"] and self._b:
                due = True                       # an answer offered stays offered until it is taken
            self._drive["bvalid"] = int(due)
            self._sig("awready").value = self._drive["awready"]
            self._sig("wready").value = self._drive["wready"]
            self._sig("bvalid").value = self._drive["bvalid"]
            self._sig("bresp").value = self._b[0][1] if due else 0

    def written(self):
        """The beats' first record-bytes, as words, in the order the memory took them."""
        return [int.from_bytes(d[:RECORD_BYTES], "little") for _c, _a, d in self.beats]


RECORD_BYTES = sum(f[1] for f in C.RECORDS["score"]) // 8


# ------------------------------------------------------------------------------------------------------------------
# THE READ SIDE, for the replay (round 8, parcel RTL-R; docs/rtl/rtlr.md). `Memory` above is unchanged.

POISON = 0xDE           # every byte of a beat answered with an error
FILL = 0x3C             # the replay buffer past the payload it was handed


class ReadMemory:
    """An AXI4 read slave on m_axi_gmem's AR and R channels, written for parcel RTL-R. One look a clock.

    It holds one buffer, [base, base + size): the bytes it is handed at its start and FILL after them. What the
    replay's benches need of it:

      - every burst checked against what the replay must do (`faults`): size of one slot, INCR, at most 16 beats,
        aligned to a beat, no 4 KB page crossed, wholly inside the buffer, ID 0;
      - answers in the order asked (AXI4 gives one ID's answers in order: BELIEVED, the specification not read),
        each burst's first beat at least `latency` clocks after its address is taken (drawn from a seed, per
        burst, from the pair given), and its last beat `late_last` clocks later still;
      - ARREADY and RVALID held at random from a seed (`stall`, a hold begun with that chance a clock and lasting
        1 to `stall_len` clocks), or until a bench says (`hold_ar`, `hold_r`). A beat once offered stays offered
        until taken, as AXI4 asks of a slave (BELIEVED);
      - the faults a bench plants: one beat answered SLVERR, its data POISON (`error_beat`, counted from 0 from
        `renew`); RLAST a beat early in one burst, every beat still sent (`rlast_early_burst`); one beat under
        ID 1 (`wrong_id_beat`); and one beat no one asked for, `unasked_after` clocks after every beat asked
        for has been answered;
      - logs: `bursts` (clock, address, beats), `beats` (clock, address, data, resp), and `ar_seen`, the clocks at
        which ARVALID was high, so that a bench can say no address was offered;
      - `outstanding()`: the beats asked for and not yet taken.

    WHAT IT DOES NOT DO, each a stated limit of docs/rtl/rtlr.md: it holds one buffer; it never answers out of
    order or interleaves bursts; it is this parcel's own reading of AXI4, cross-checked by `identity_on_axi_ram_read`
    against cocotbext-axi's AxiRamRead.
    """

    def __init__(self, dut, base, size, data, clk=None, seed=0, latency=(1, 1), stall=0.0, stall_len=1,
                 prefix="m_axi_gmem"):
        self.dut, self.p = dut, prefix
        self.clk = dut.ap_clk if clk is None else clk
        self.rng = random.Random(seed)
        self.clock = 0
        self._drive = {"arready": 0, "rvalid": 0}
        self._held = {"ar": 0, "r": 0}
        self.renew(base, size, data, latency, stall, stall_len)
        for name in ("arready", "rvalid", "rdata", "rresp", "rlast", "rid"):
            self._sig(name).value = 0
        self.task = cocotb.start_soon(self._run())

    def renew(self, base, size, data, latency=(1, 1), stall=0.0, stall_len=1):
        """A fresh buffer and fresh logs, for another run in the same test. Call it with nothing in flight."""
        assert len(data) <= size, "the payload is longer than the buffer"
        self.base, self.size = base, size
        self.mem = bytearray(data) + bytearray([FILL]) * (size - len(data))
        self.latency, self.stall, self.stall_len = latency, stall, stall_len
        self.hold_ar = self.hold_r = False
        self.late_last = 0
        self.error_beat = None
        self.rlast_early_burst = None
        self.wrong_id_beat = None
        self.unasked_after = None
        self.bursts = []
        self.beats = []
        self.faults = []
        self.ar_seen = 0
        self._pending = []              # [due clock, address, beats, beats made, burst number]
        self._beat = None               # the next beat, made and not yet taken: (address, data, resp, last, id)
        self._made = 0                  # beats made since renew, the unasked one not counted
        self._unasked_sent = False
        self._idle_since = None

    def _sig(self, name):
        return getattr(self.dut, "%s_%s" % (self.p, name))

    def _one(self, name):
        return str(self._sig(name).value) == "1"

    def _stalled(self, channel):
        if self._held[channel] > 0:
            self._held[channel] -= 1
            return True
        if self.stall > 0 and self.rng.random() < self.stall:
            self._held[channel] = self.rng.randint(1, self.stall_len) - 1
            return True
        return False

    def outstanding(self):
        """Beats asked for and not yet taken by the master."""
        return sum(p[2] - p[3] for p in self._pending) + (1 if self._beat is not None and self._beat[0] is not None else 0)

    def read(self, address, length):
        assert self.base <= address and address + length <= self.base + self.size, "a read outside the buffer"
        return bytes(self.mem[address - self.base:address - self.base + length])

    def _data(self, address):
        if self.base <= address and address + SLOT <= self.base + self.size:
            return bytes(self.mem[address - self.base:address - self.base + SLOT])
        return bytes([POISON]) * SLOT

    def _next(self):
        """The next beat to offer, or None: the oldest burst's next, once due; or the one no one asked for."""
        if self._pending:
            head = self._pending[0]
            due, address, beats, made, number = head
            if made == beats - 1:
                due += self.late_last
            if due > self.clock:
                return None
            at = address + made * SLOT
            g = self._made
            resp = 2 if g == self.error_beat else 0
            data = bytes([POISON]) * SLOT if resp else self._data(at)
            last = made == beats - 1
            if number == self.rlast_early_burst and beats >= 2:
                last = made == beats - 2
            rid = 1 if g == self.wrong_id_beat else 0
            head[3] += 1
            self._made += 1
            if head[3] == beats:
                self._pending.pop(0)
            return (at, data, resp, last, rid)
        if self.unasked_after is not None and not self._unasked_sent and self.bursts:
            if self._idle_since is None:
                self._idle_since = self.clock
            if self.clock >= self._idle_since + self.unasked_after:
                # OKAY, ID 0 and RLAST low: a beat whose only fault is that no one asked for it, so that the replay's
                # check of a burst outstanding is what must see it (not its check of RLAST)
                self._unasked_sent = True
                return (None, bytes([FILL]) * SLOT, 0, False, 0)
        return None

    async def _run(self):
        while True:
            await RisingEdge(self.clk)
            self.clock += 1
            # ---- the handshakes at this edge ----
            arvalid = self._one("arvalid")
            if arvalid:
                self.ar_seen += 1
            if self._drive["arready"] and arvalid:
                addr = self._sig("araddr").value.to_unsigned()
                beats = self._sig("arlen").value.to_unsigned() + 1
                size = self._sig("arsize").value.to_unsigned()
                burst = self._sig("arburst").value.to_unsigned()
                aid = 0 if str(self._sig("arid").value) == "0" else 1      # one bit: anything but 0 is a fault
                n = len(self.bursts)
                self.bursts.append((self.clock, addr, beats))
                if (1 << size) != SLOT or burst != 1 or beats > MAX_BEATS or aid != 0:
                    self.faults.append("read burst %d: size %d, type %d, %d beats, ID %d" % (n, size, burst, beats, aid))
                if addr % SLOT or (addr % PAGE) + beats * SLOT > PAGE:
                    self.faults.append("read burst %d at 0x%X of %d beats is unaligned or crosses a 4 KB page"
                                       % (n, addr, beats))
                if not (self.base <= addr and addr + beats * SLOT <= self.base + self.size):
                    self.faults.append("read burst %d at 0x%X of %d beats is outside the buffer" % (n, addr, beats))
                lo, hi = self.latency
                self._pending.append([self.clock + 1 + self.rng.randint(lo, hi), addr, beats, 0, n])
                self._idle_since = None
            if self._drive["rvalid"] and self._one("rready"):
                at, data, resp, _last, _rid = self._beat
                self.beats.append((self.clock, at, data, resp))
                self._beat = None
                self._drive["rvalid"] = 0
            # ---- what to drive for the next edge ----
            self._drive["arready"] = int(not self._stalled("ar") and not self.hold_ar)
            if not self._drive["rvalid"]:          # a beat once offered stays offered until taken
                if self._beat is None:
                    self._beat = self._next()
                if self._beat is not None and not self._stalled("r") and not self.hold_r:
                    self._drive["rvalid"] = 1
            self._sig("arready").value = self._drive["arready"]
            self._sig("rvalid").value = self._drive["rvalid"]
            if self._drive["rvalid"]:
                _at, data, resp, last, rid = self._beat
                self._sig("rdata").value = int.from_bytes(data, "little")
                self._sig("rresp").value = resp
                self._sig("rlast").value = int(last)
                self._sig("rid").value = rid
            else:
                self._sig("rlast").value = 0

    def taken(self):
        """The beats the master took, as (address, data), the one no one asked for with address None."""
        return [(a, d) for _c, a, d, _r in self.beats]
