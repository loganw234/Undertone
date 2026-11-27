"""The detector core's two registers in its checks (parcel RTL-T, round 6; docs/rtl/rtlt.md), each at the edge
it could move, under each profile, on the small top.

  configure_after_each_shape_write   CONFIGURE'S VIEW OF THE SHAPE IS MADE ONE CLOCK AHEAD (the block `pre`). For
                                     each shape register and mask word, written back to back into `configure`:
                                     its fault as the last write (its name), and the fault then the right value
                                     as the last write (taken); the right shape with the count one off each way
                                     (WEIGHT_COUNT); the narrow count at each operand's bound, with and without a
                                     hidden layer (taken, and WEIGHT_COUNT one off); and a configured core reset for
                                     one clock, then `configure` at the very next edge and at the one after (the
                                     shape is zero: PROFILE_UNKNOWN). Each case's latched number is held against the
                                     name stated here by hand, through `harness.hold`
  stream_then_start_at_once          A SHADOW WORD IS STORED ONE CLOCK AFTER IT IS TAKEN (wb_*). The set's last
                                     word, `start` at the next clock, and a frame at every clock from the next:
                                     every record against the model's
  stream_then_commit_at_once         on a running stream with a frame at every clock: the commit's lower word, the
                                     shadow's words, and the commit's upper word at the clock after the last word,
                                     naming the frame after it, so the swap's first frame reads the new set at the
                                     first edge it can: every record against the model's
  reset_with_a_word_in_flight        the first word of a 6-tap set taken (it goes to delay-line position 5), reset
                                     at the very next edge, then a 2-tap set: a word that outlived the reset shows
                                     at record 5
  writes_at_the_swaps_edge           at a swap's own edge on an unbroken stream: a shadow word is refused,
                                     SWAP_PENDING (core.md, limit 4); and under a pool of 1 a commit is taken there,
                                     back to the old set at an index past the stream (the same lower word, so one
                                     write makes it), with every record the model's

Every test whose comparisons are meant to pass also counts the design's records over the whole test
(`core_host.Watch`), as bench_core's do.

WHAT THIS BENCH CANNOT SEE: a shape register written by any route but the port (no bench writes one by name);
a word at a swap's edge on a sparse stream (it is refused there too, WEIGHT_COUNT, but this bench drives only
the unbroken stream); placement and timing, which are a link's. The names expected are this file's, by hand,
from the definition's bounds and the build's capabilities, as bench_core_control states its own.
"""
import os
import random

import cocotb
from cocotb.triggers import FallingEdge

from spec import constants as C
from model import weights
from model.detector import Core

import harness
import core_host as host

PROFILE = os.environ["UNDERTONE_PROFILE"]
PROF = C.PROFILES[PROFILE]
CHANNELS = PROF["channels"]
PASS, ABS = C.RECTIFIERS["pass"], C.RECTIFIERS["abs"]
UNDECLARED = max(C.RECTIFIERS.values()) + 1
SEED = 2026112706
SETTLE = 36


async def begin(dut):
    harness.start_clock(dut)
    host.idle(dut)
    host.watch(dut)
    await harness.reset(dut)
    return await host.capabilities(dut)


async def write_then(dut, pairs, at_last=None, after=None):
    """Write (offset, value) pairs one a clock, as core_host.write_many does. `at_last()` is called at the falling
    edge that sets the last pair, so a task it starts acts first at the falling edge after: one clock after the
    last write is taken. `after()` is called at the falling edge after the last write is taken, port idle."""
    for i, (where, value) in enumerate(pairs):
        await FallingEdge(dut.clk)
        dut.reg_valid.value = 1
        dut.reg_we.value = 1
        dut.reg_addr.value = where
        dut.reg_wdata.value = value & host.WORD_MASK
        if i == len(pairs) - 1 and at_last is not None:
            at_last()
    await FallingEdge(dut.clk)
    dut.reg_valid.value = 0
    dut.reg_we.value = 0
    if after is not None:
        after()


def shape_writes(shape):
    """A shape's writes in core_host.try_configure's order: the ten scalars, then the masks."""
    pairs = [(host.offset(name), shape[name]) for name in host.SHAPE_SCALARS]
    pairs += [(host.offset("shape_masks", k), mask) for k, mask in enumerate(shape["masks"])]
    return pairs


# ------------------------------------------------------------------ configure, one clock after each shape write

def base_shape(caps):
    """Every term of the count nonzero: two filters, three taps, two hidden units with a shift and between abs."""
    masks = [(1 << CHANNELS) - 1, (1 << max(1, CHANNELS - 1)) - 1]
    shape = host.plain_shape(PROFILE, shape_filters=2, shape_taps=3, shape_rectifier=ABS, shape_score_shift=1,
                             shape_pool=2, shape_hidden=2, shape_hidden_shift=1, shape_between=ABS, masks=masks)
    assert host.rows_of(shape) <= caps["cap_rows"] and 3 <= caps["cap_taps"] and 2 <= caps["cap_hidden"]
    return shape


def bound_shape(caps, hidden):
    """The narrow count's every operand at its bound: the build's taps, filters, units, and rows."""
    masks, left = [], caps["cap_rows"]
    for k in range(caps["cap_filters"]):
        n = max(1, min(CHANNELS, left - (caps["cap_filters"] - 1 - k)))
        masks.append((1 << n) - 1)
        left -= n
    shape = host.plain_shape(PROFILE, shape_filters=caps["cap_filters"], shape_taps=caps["cap_taps"],
                             shape_hidden=caps["cap_hidden"] if hidden else 0, masks=masks)
    assert host.rows_of(shape) <= caps["cap_rows"]
    return shape


def configure_cases(caps):
    """[(label, shape, writes after the shape's own, the stated count or None for the shape's, the name)]."""
    base = base_shape(caps)
    count = host.words_in(base)
    faults = [
        ("shape_sample_bits", PROF["sample_bits"] + 1, "PROFILE_UNKNOWN"),
        ("shape_channels", CHANNELS + 1, "PROFILE_UNKNOWN"),
        ("shape_filters", 0, "SHAPE_FILTERS"),
        ("shape_filters", caps["cap_filters"] + 1, "SHAPE_FILTERS"),
        ("shape_taps", 0, "SHAPE_TAPS"),
        ("shape_taps", caps["cap_taps"] + 1, "SHAPE_TAPS"),
        ("shape_rectifier", UNDECLARED, "SHAPE_RECTIFIER"),
        ("shape_score_shift", caps["cap_score_shift"] + 1, "SHAPE_SHIFT"),
        ("shape_pool", 0, "SHAPE_POOL"),
        ("shape_pool", caps["cap_pool"] + 1, "SHAPE_POOL"),
        ("shape_hidden", caps["cap_hidden"] + 1, "SHAPE_HIDDEN"),
        ("shape_hidden", 0, "SHAPE_HIDDEN"),                  # no hidden layer, with the base's shift and between
        ("shape_hidden_shift", caps["cap_hidden_shift"] + 1, "SHAPE_HIDDEN_SHIFT"),
        ("shape_between", UNDECLARED, "SHAPE_BETWEEN"),
    ]
    cases = []
    for name, bad, refusal in faults:
        good = base[name]
        cases.append(("%s %d written last" % (name, bad), base, [(host.offset(name), bad)], count, refusal))
        cases.append(("%s %d then %d written last" % (name, bad, good), base,
                      [(host.offset(name), bad), (host.offset(name), good)], count, None))
    for k, bad in ((0, 0), (0, 1 | (1 << CHANNELS)), (1, 0)):
        good = base["masks"][k]
        cases.append(("mask %d = 0x%X written last" % (k, bad), base, [(host.offset("shape_masks", k), bad)], count,
                      "SHAPE_CHANNEL"))
        cases.append(("mask %d = 0x%X then 0x%X written last" % (k, bad, good), base,
                      [(host.offset("shape_masks", k), bad), (host.offset("shape_masks", k), good)], count, None))
    if CHANNELS > 1:                                           # mod-b.md's L17: a row past the build only where a filter has two
        past = (1 << CHANNELS) - 1
        assert host.rows_of(dict(base, masks=[base["masks"][0], past])) > caps["cap_rows"]
        cases.append(("mask 1 = 0x%X, a row past the build's, written last" % past, base,
                      [(host.offset("shape_masks", 1), past)], count, "SHAPE_ROWS"))
        cases.append(("mask 1 past the build's then back, written last", base,
                      [(host.offset("shape_masks", 1), past), (host.offset("shape_masks", 1), base["masks"][1])],
                      count, None))
    cases.append(("the base shape, its own count", base, [], count, None))
    cases.append(("the base shape, one word more", base, [], count + 1, "WEIGHT_COUNT"))
    cases.append(("the base shape, one word fewer", base, [], count - 1, "WEIGHT_COUNT"))
    for hidden in (True, False):
        b = bound_shape(caps, hidden)
        n = host.words_in(b)
        what = "every operand at its bound, %s" % ("with the build's units" if hidden else "no hidden layer")
        cases.append((what + ", its own count %d" % n, b, [], n, None))
        cases.append((what + ", one word more", b, [], n + 1, "WEIGHT_COUNT"))
        cases.append((what + ", one word fewer", b, [], n - 1, "WEIGHT_COUNT"))
        cases.append((what + ", taps written last at the bound", b, [(host.offset("shape_taps"), caps["cap_taps"])],
                      n, None))
        cases.append((what + ", taps one past the bound written last", b,
                      [(host.offset("shape_taps"), caps["cap_taps"] + 1)], n, "SHAPE_TAPS"))
    return cases


@cocotb.test()
async def configure_after_each_shape_write(dut):
    test = "configure_after_each_shape_write"
    caps = await begin(dut)
    seen, want, labels = [], [], []
    for label, shape, extra, count, name in configure_cases(caps):
        await harness.reset(dut)
        await host.write_many(dut, shape_writes(shape) + extra + [(host.offset("configure"), count)])
        seen.append(await host.take_refusal(dut))
        want.append(host.code(name))
        labels.append(label)
    # A reset of one clock, and a `configure` at the very next edge or the one after: the shape is zero after the
    # reset, so the configure is refused PROFILE_UNKNOWN (sample bits 0 are not the profile's). `pre` must be made
    # from zero at the reset's own edge, since the reset is too short for it to be made again from the cleared shape.
    base = base_shape(caps)
    for later in (0, 1):
        await harness.reset(dut)
        await host.write_many(dut, shape_writes(base) + [(host.offset("configure"), host.words_in(base))])
        seen.append(await host.take_refusal(dut))           # the base shape's own configure, before the reset: taken
        want.append(0)
        labels.append("the base shape's configure, before a one-clock reset")
        await FallingEdge(dut.clk)
        dut.rst.value = 1                                   # high for one rising edge
        await FallingEdge(dut.clk)
        dut.rst.value = 0
        for _ in range(later):
            await FallingEdge(dut.clk)
        dut.reg_valid.value = 1                             # the configure, at the edge after the reset's (or the next)
        dut.reg_we.value = 1
        dut.reg_addr.value = host.offset("configure")
        dut.reg_wdata.value = host.words_in(base)
        await FallingEdge(dut.clk)
        dut.reg_valid.value = 0
        dut.reg_we.value = 0
        seen.append(await host.take_refusal(dut))
        want.append(host.code("PROFILE_UNKNOWN"))
        labels.append("a one-clock reset of a configured core, configure %s" % (
            "at the very next edge" if later == 0 else "two edges after the reset"))
    assert len(seen) >= 30, len(seen)
    try:
        host.hold_words(test, "%d configures, each one clock after its last shape write" % len(seen), seen, want)
    except harness.Mismatch as e:
        raise AssertionError("%s: case %d (%s): latched %s where %s" % (
            e, e.at, labels[e.at], host.NAME_OF.get(seen[e.at], seen[e.at]), host.NAME_OF.get(want[e.at], want[e.at])))
    await host.all_seen()


# ------------------------------------------------------------------ a shadow word, one clock after it is taken

def every_word_blob(rng, caps, hidden):
    """Every coefficient nonzero and drawn over the whole range; pass, a pool of 1, no shift. With no hidden layer the
    head weights are 1, so every coefficient reaches the score alone; with the build's units they are drawn too."""
    sets = [list(range(CHANNELS)), [0]]
    taps = caps["cap_taps"]
    filters = [dict((c, [host.weight(rng) or 1 for _ in range(taps)]) for c in s) for s in sets]
    if not hidden:
        return weights.pack(PROFILE, filters, [1, 1], PASS, 1, 0)
    units = [[host.weight(rng) or 1 for _ in sets] for _ in range(caps["cap_hidden"])]
    head = [host.weight(rng) or 1 for _ in range(caps["cap_hidden"])]
    return weights.pack(PROFILE, filters, head, PASS, 1, min(12, caps["cap_score_shift"]), units, 0, PASS)


@cocotb.test()
async def stream_then_start_at_once(dut):
    test = "stream_then_start_at_once"
    caps = await begin(dut)
    rng = random.Random(SEED + 1)
    total = 0
    for n, hidden in enumerate((False, True)):
        blob = every_word_blob(rng, caps, hidden)
        config = weights.unpack(blob)
        words = host.words_of(config)
        frames = host.random_frames(rng, PROFILE, 3 * caps["cap_taps"] + 20)
        await harness.reset(dut)
        tasks = []
        pairs = (host.shape_pairs(config) + [(host.offset("configure"), len(words))] + host.stream_pairs(words)
                 + [(host.offset("start"), 5 + n)])

        def frames_now():
            tasks.append(cocotb.start_soon(host.compare(
                dut, Core(blob, 5 + n), frames, test=test, settle=SETTLE, max_gap=0,
                label="the last word, start at the next clock, a frame at every clock from the next (%s)"
                      % ("the build's units" if hidden else "no hidden layer"))))

        await write_then(dut, pairs, at_last=frames_now)
        total += (await tasks[0]).count
        assert await host.take_refusal(dut) == 0, "a refusal latched in the run"
    assert total == 2 * (3 * caps["cap_taps"] + 20), total
    await host.all_seen()


def one_filter_blob(rng, caps, hidden):
    """One filter over every channel, the build's taps, every coefficient nonzero. With no hidden layer the head is
    one word, so the last coefficient (delay-line position 0, read at the swap's first frame's own s2) is the set's
    last word but one."""
    taps = caps["cap_taps"]
    filters = [dict((c, [host.weight(rng) or 1 for _ in range(taps)]) for c in range(CHANNELS))]
    if not hidden:
        return weights.pack(PROFILE, filters, [host.weight(rng) or 1], PASS, 1, 0)
    units = [[host.weight(rng) or 1] for _ in range(caps["cap_hidden"])]
    head = [host.weight(rng) or 1 for _ in range(caps["cap_hidden"])]
    return weights.pack(PROFILE, filters, head, PASS, 1, min(12, caps["cap_score_shift"]), units, 0, PASS)


@cocotb.test()
async def stream_then_commit_at_once(dut):
    test = "stream_then_commit_at_once"
    caps = await begin(dut)
    rng = random.Random(SEED + 2)
    total = 0
    for n, hidden in enumerate((False, True)):
        blob = one_filter_blob(rng, caps, hidden)
        while True:
            other = host.reweighted(rng, blob)
            a, b = weights.unpack(blob), weights.unpack(other)
            last_a, last_b = host.words_of(a), host.words_of(b)
            if all(x != y for x, y in zip(last_a, last_b)):
                break                                          # every word of the new set differs from the old
        words = host.words_of(weights.unpack(other))
        await harness.reset(dut)
        await host.load(dut, blob, 9 + n)
        core = Core(blob, 9 + n)
        lead = 5                                               # the writes begin with frame `lead` of this stream
        m = core.next_index + lead + len(words) + 2            # the frame whose edge takes the commit's upper word
        at = m + 1                                             # the frame after it: the first a commit can name there
        frames = host.random_frames(rng, PROFILE, (m - core.next_index) + 1 + 3 * caps["cap_taps"] + 20)
        scripted = host.Scripted(core, {at - core.next_index: [("write_shadow", other), ("commit", at)]})

        async def writer():
            await host.taken(dut, lead)                        # the edge that took frame lead - 1 has passed
            await host.write_many(dut, [(host.offset("commit_at", 0), at & host.WORD_MASK),
                                        (host.offset("shadow_begin"), len(words))]
                                  + host.stream_pairs(words) + [(host.offset("commit_at", 1), at >> host.WORD_BITS)])

        task = cocotb.start_soon(writer())
        result = await host.compare(dut, scripted, frames, test=test, settle=SETTLE, max_gap=0,
                                    label="the commit at the clock after the last word, naming %d (%s)"
                                          % (at, "the build's units" if hidden else "no hidden layer"))
        await task
        assert await host.take_refusal(dut) == 0, "the shadow or the commit was refused"
        total += result.count
    await host.all_seen()
    assert total > 0


@cocotb.test()
async def reset_with_a_word_in_flight(dut):
    test = "reset_with_a_word_in_flight"
    caps = await begin(dut)
    rng = random.Random(SEED + 3)
    taps = caps["cap_taps"]
    assert taps >= 3, "the test needs a delay line past the second set's taps"
    wide = host.plain_shape(PROFILE, shape_taps=taps, masks=[(1 << CHANNELS) - 1])
    first = C.COEFF_MAX                                        # row 0's coefficient 0: delay-line position taps - 1

    def hold_reset():
        dut.rst.value = 1                                      # high for the edge after the word's

    total = 0
    for n in range(2):
        await harness.reset(dut)
        await write_then(dut, shape_writes(wide) + [(host.offset("configure"), host.words_in(wide)),
                                                    (host.offset("shadow_data"), first)], after=hold_reset)
        await harness.reset(dut)
        filters = [dict((c, [host.weight(rng) or 1 for _ in range(2)]) for c in range(CHANNELS))]
        blob = weights.pack(PROFILE, filters, [1], PASS, 1, 0)
        await host.load(dut, blob, n)
        frames = [tuple(PROF["sample_max"] for _ in range(CHANNELS))] + host.random_frames(rng, PROFILE, 2 * taps + 10)
        total += (await host.compare(dut, Core(blob, n), frames, test=test, settle=SETTLE, max_gap=0,
                                     label="a 2-tap set after a reset that caught a %d-tap set's first word, %d"
                                           % (taps, n))).count
    assert total == 2 * (2 * taps + 11), total
    await host.all_seen()


@cocotb.test()
async def writes_at_the_swaps_edge(dut):
    test = "writes_at_the_swaps_edge"
    caps = await begin(dut)
    rng = random.Random(SEED + 4)
    total = 0
    for case, what in enumerate(("a shadow word", "a commit back")):
        blob = host.random_blob(rng, PROFILE, caps, hidden=case, pool=1)
        other = host.reweighted(rng, blob)
        core = Core(blob, 20 + case)
        await harness.reset(dut)
        await host.load(dut, blob, 20 + case)
        await host.write_shadow(dut, other)
        core.write_shadow(other)
        assert await host.take_refusal(dut) == 0
        n = 24                                                  # the swap's index: the commit lands at frame n - 1's edge
        back = n + (1 << host.WORD_BITS)                        # the same lower word as n's, so one write commits it

        async def writer():
            await host.taken(dut, n - 2)                        # the lower word at frame n - 2's edge, the upper at n - 1's,
            if case == 0:                                       # and one more write at frame n's edge: the swap's own
                await host.write_many(dut, host.commit_pairs(n) + [(host.offset("shadow_data"), 1)])
            else:
                await host.write_many(dut, host.commit_pairs(n) + [(host.offset("commit_at", 1), back >> host.WORD_BITS)])

        script = {n: [("commit", n)]}
        if case == 1:
            script[n + 1] = [("commit", back)]                   # after the swap's frame: the core's order at one edge
        task = cocotb.start_soon(writer())
        result = await host.compare(dut, host.Scripted(core, script), host.random_frames(rng, PROFILE, 60), test=test,
                                    settle=SETTLE, max_gap=0, label="%s at the swap's own edge, index %d" % (what, n))
        await task
        latched = await host.take_refusal(dut)
        expected = host.code("SWAP_PENDING") if case == 0 else 0
        # the latch's word is not a record: held under a name of its own, so the stage does not count it as one
        host.hold_words(test + ": the latch", "%s at the swap's own edge" % what, [latched], [expected])
        total += result.count
    assert total == 2 * 60, total
    await host.all_seen()
