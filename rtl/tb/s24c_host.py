"""What S24C's benches share: the host library's learner calls driven over the simulated kernel as host/run_case.py
drives them on the card, and every record, outcome and end register held against the model. Round 9, parcel S24C;
docs/host/s24c.md, section 8. Not a bench: no test is here (benches are bench_*.py, CLAUDE.md trap 11).

THE DRIVE (`drive`) is run_case's order and its learner loop, written again for the coroutine driver (run_case calls
the library by calls, which a simulation cannot): lrn_open, reset, load, the replay if one is given, start; then each
operation of the script in order: the run stepped until a read of next_index is at least the operation's "after",
next_index read, the library's call (a refusal is its outcome, and the run goes on), next_index read again; then
finish, lrn_registers and the records. Between two steps the backend pauses `pause` clocks, where run_case's loop on
the card pauses for nothing but its reads: an operation lands later inside its window here, and the window is where
the model's outcome is the same, which `hold` holds.

THE HOLDS (`hold`), each through harness.hold, so each leaves evidence and a fault is the harness's mismatch:
  records     every score record the library read back, against the model's (WORD at the first that differs)
  outcomes    each operation's outcome as a refusal code (0 for taken; for a clear, the code it read)
  registers   the 20 end registers LRN-C's judge holds: lrn_update_at, lrn_status's word and its seven bits,
              lrn_refusal, the eight counts and the two caps, in lrn_registers' order (`END_NAMES`)
then each operation's bracket, the two reads of next_index around it, inside its window, by assertion.

THE MODEL'S SIDE for LRN-C's cases (`lrnc_info`, `lrnc_expectation`) is hw/lrnc's, imported and not changed: the case
at M from `lrnc.case`, its profile and sigma set, LRN-C's two blobs made for the profile; the model's run by
`windows.run_script` at every operation's "after", the windows by `windows.rule`, and the run at every window's lo and
hi held to be the same run, as `lrnc.expect` holds them. It imports neither cocotb nor a bench helper, so the desktop
can work it (the parcel's predictions of its mutants were worked so).

WHAT IT CANNOT SEE: the clock an operation lands at inside its window; XRT, the shim, the card's timing.
"""
import hashlib

from spec import constants as C
from model import learner as ML, weights
from model.refusal import Refusal
from learn import handover

from hw.lrnc import lrnc
from hw.lrnc import windows as W

LEARN_OPS = {"update": "lrn_update", "commit": "lrn_commit", "write_shadow": "lrn_write_shadow", "clear": "lrn_clear",
             "reset": "lrn_reset"}                   # host/run_case.py's, as it calls them
SIGMA = {"s16x1": (6, 1), "s24x3": (13, 2)}          # krnl_host.SIGMA_SMALL: a short table, most of a load otherwise
GAINS = {"s16x1": (1,), "s24x3": (3, -2, 1)}
COUNTS = ("lrn_count0", "lrn_count1", "lrn_skip_start", "lrn_skip_busy", "lrn_skip_full", "lrn_made", "lrn_unmade",
          "lrn_early")
CAPS = ("lrn_cap_count_bits", "lrn_cap_update_frames")
BITS = tuple(sorted(C.REGISTER_BITS["lrn_status"], key=C.REGISTER_BITS["lrn_status"].get))
END_NAMES = ("lrn_update_at", "lrn_status_word") + tuple("lrn_status." + b for b in BITS) + ("lrn_refusal",) + \
    COUNTS + CAPS                                    # lrn_registers' order of reading
OUTCOME_PREFIX = b"UNDERTONE-S24C-OUTCOMES\x00"
REGISTER_PREFIX = b"UNDERTONE-S24C-REGISTERS\x00"


def code(name):
    """A refusal's code, 0 for none."""
    return 0 if name is None else C.REFUSAL_CODES[name]


def end_words(end):
    """The 20 end registers as words, in END_NAMES' order, from W.end_registers' dict or lrn_registers' answer. The
    model's dict has no status word: it is made from its bits, as the fabric's word is laid out."""
    bits = C.REGISTER_BITS["lrn_status"]
    word = end["lrn_status_word"] if "lrn_status_word" in end else sum(end["lrn_status"][b] << bits[b] for b in BITS)
    out = [end["lrn_update_at"], word] + [end["lrn_status"][b] for b in BITS] + [code(end["lrn_refusal"])]
    out += [end["counts"][n] for n in COUNTS]
    out += [end["caps"][n] for n in CAPS]
    return out


def record_word(packed):
    """A record's canonical bytes as harness.record_word makes the number: little-endian."""
    return int.from_bytes(packed, "little")


# ------------------------------------------------------------------------------------------------ the model's side

def lrnc_info(profile, name, m, sigma=None):
    """LRN-C's case `name` at M = m under `profile`, as hw/lrnc/lrnc.py's load_case gives a case: its info with its
    schedule, script and two blobs ("blank.blob", the start E1 begins from, at LRN-C's 64 taps; "matched.blob", e0's
    matched filter at the profile's gains)."""
    info = lrnc.case(name, m, "blank")
    info.update(profile=profile, sigma=list(sigma or SIGMA[profile]))
    info["blobs"] = {"blank.blob": handover.blank_blob(profile, lrnc.TAPS),
                     "matched.blob": weights.matched_filter(profile, C.PULSES["e0"], GAINS[profile])}
    return info


def _run(info, placed, learner_class):
    words = []
    got = W.run_script(info["profile"], info["seed"], tuple(info["sigma"]), info["frames"], info["schedule"],
                       info["blobs"][info["blob"]], info["script"], placed, info["update_frames"], info["count_bits"],
                       info["epoch"], blobs=info["blobs"], learner_class=learner_class,
                       sink=lambda b: words.append(record_word(b)))
    end = W.end_registers(got["learner"], got["latch"], info["update_frames"], info["count_bits"])
    return words, got, end


def lrnc_expectation(info, learner_class=ML.Learner, check=True):
    """The model's run of the case: {"words", "outcomes", "end", "windows", "updates"}. With `check`, refused unless
    every outcome is the case's intended one, its counts are LRN-C's by hand, and the runs with every operation at its
    window's lo and at its hi are this run (lrnc.expect's three checks, made here on the case in memory)."""
    canonical = [op["after"] for op in info["script"]]
    words, got, end = _run(info, canonical, learner_class)
    updates = [(u["u"], u["counts"][0], u["counts"][1], u["outcome"]) for u in got["learner"].updates]
    wins = W.rule(info["script"], got["outcomes"], got["learner"].updates, info["frames"], info["update_frames"])
    if check:
        if got["outcomes"] != info["intended"]:
            raise AssertionError("%s: the model's outcomes %r, not the case's %r" % (info["name"], got["outcomes"],
                                                                                    info["intended"]))
        hand = lrnc.by_hand(info["name"], info["M"])
        if [u[:3] for u in updates] != [tuple(x) for x in hand["updates"]] or end["counts"] != hand["end"]:
            raise AssertionError("%s: the model's counts %r and %r; by hand %r and %r" % (
                info["name"], updates, end["counts"], hand["updates"], hand["end"]))
        W.check_canonical(info["script"], wins, info["frames"])
        for edge in W.edge_placements(info["script"], wins, info["frames"]):
            other, got_e, end_e = _run(info, edge, learner_class)
            if other != words or got_e["outcomes"] != got["outcomes"] or end_e != end:
                raise AssertionError("%s: the run with every operation at %r is not the canonical run"
                                     % (info["name"], edge))
    return {"words": words, "outcomes": got["outcomes"], "end": end, "windows": wins, "updates": updates,
            "sha256": hashlib.sha256(b"".join(w.to_bytes(21, "little") for w in words)).hexdigest()}


def first_difference(a, b):
    """The first position at which two lists differ, or None."""
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return None if len(a) == len(b) else min(len(a), len(b))


# ------------------------------------------------------------------------------------------------ the drive

async def next_index(lib):
    """next_index, its two words read lower first, as run_case reads it."""
    from host import library as L
    low = await lib.raw_read(L.offset("next_index", 0))
    return low | ((await lib.raw_read(L.offset("next_index", 1))) << L.WORD_BITS)


async def call(lib, name, *args):
    """One of the library's calls outside PROCEDURES (the learner's, the replay's), through the coroutine driver."""
    from host.drive import run_by_coroutines
    return await run_by_coroutines(getattr(lib.library, name)(*args), lib.backend, lib.trace, name)


async def drive(lib, sim, info, period, replay=None, before_start=None):
    """run_case's order and learner loop over the simulated kernel (see the module). `info` holds the case's seed,
    sigma, frames, schedule, epoch, count_bits, update_frames, script, blobs and blob; `replay` is the recordings'
    bytes, armed by the library's replay call before the start; `before_start(lib)` is awaited just before it.
    Returns {"caps", "made", "report", "end", "records", "armed", "back"}."""
    from host.ops import Pause
    from model import source
    out = {"caps": await call(lib, "lrn_open", info["count_bits"], info["update_frames"])}
    await lib.reset()
    await lib.load(info["blobs"][info["blob"]], epoch=info["epoch"])
    if replay is not None:
        out["armed"] = await call(lib, "replay", replay, None)
    if before_start is not None:
        await before_start(lib)
    table = list(source.Noise(info["profile"], info["seed"], info["sigma"][0], info["sigma"][1], 0).table)
    await lib.start(info["seed"], table, info["frames"], info["schedule"])
    most = (info["frames"] * period) // sim.pause + 200          # rounds a wait may take: the whole run and room
    made = []
    for k, op in enumerate(info["script"]):
        rounds = 0
        while await next_index(lib) < op["after"]:
            assert rounds < most, "operation %d (%s) waited %d rounds for next index %d" % (k, op["op"], rounds,
                                                                                           op["after"])
            await lib.step()
            await sim.do(Pause())
            rounds += 1
        entry = {"k": k, "op": op["op"], "after": op["after"], "next_index_before": await next_index(lib)}
        argument = () if op["op"] == "clear" else (info["blobs"][op["blob"]],) if op["op"] == "write_shadow" \
            else (op["arg"],)
        entry["outcome"], entry["read"] = None, None
        try:
            got = await call(lib, LEARN_OPS[op["op"]], *argument)
            if op["op"] == "clear":
                entry["read"] = got
        except Refusal as e:
            entry["outcome"] = e.name
        entry["next_index_after"] = await next_index(lib)
        made.append(entry)
    out["made"] = made
    out["report"] = await lib.finish((info["frames"] * period + 2400) // sim.pause + 50)
    out["end"] = await call(lib, "lrn_registers")
    if replay is not None:
        out["back"] = await call(lib, "replay_report")
    out["records"] = await lib.records()
    return out


async def learned(dut, test, profile, name, m, pause_frames=4):
    """One LRN-C case through the library over the packaged top, held whole: the model's expectation; the kernel
    begun; the library opened (its profile the row's); `drive`; `hold`; then the learner's caps the case's, every
    frame reported, no memory fault, and no refusal left latched in any block. The body of each test of
    bench_s24c_learn.py and bench_s24c_rich.py."""
    import seam_host as seam
    import krnl_host
    import host_sim
    from host.drive import AsyncHost
    period = seam.period(profile)
    info = lrnc_info(profile, name, m)
    expect = lrnc_expectation(info)
    axil, memory = await krnl_host.begin(dut, base=host_sim.BASE, size=4096, margin=host_sim.MARGIN)
    sim = host_sim.Sim(dut, axil, memory, pause=pause_frames * period)
    lib = AsyncHost(sim, trace=[])
    identity = await lib.open()
    assert identity["profile"] == profile, identity
    out = await drive(lib, sim, info, period)
    hold(test, "LRN-C's %s at M = %d through the library" % (name, m), out, expect, info["script"])
    assert out["caps"] == {"count_bits": info["count_bits"], "update_frames": info["update_frames"]}, out["caps"]
    assert out["report"]["records"] == info["frames"], out["report"]
    assert memory.faults == [], memory.faults[:3]
    said = await lib.refusals()
    assert said == {"source": None, "injector": None, "core": None, "kernel": None}, said


def outcome_words(made, script):
    """Each operation's outcome as a code: for a clear, the code it read (its own refusal, if it had one, first)."""
    return [code(m["read"] if op["op"] == "clear" and m["outcome"] is None else m["outcome"])
            for m, op in zip(made, script)]


def hold(test, label, out, expect, script):
    """The holds of the module, in order: records, outcomes, registers, then the brackets."""
    import harness
    import seam_host as seam
    seam.hold_records(test, label + ": records", [harness.record_word(r) for r in out["records"]], expect["words"],
                      None)
    harness.hold(test, label + ": outcomes", outcome_words(out["made"], script),
                 [code(o) for o in expect["outcomes"]], width_bytes=8, prefix=OUTCOME_PREFIX)
    harness.hold(test, label + ": registers", end_words(out["end"]), end_words(expect["end"]), width_bytes=8,
                 prefix=REGISTER_PREFIX)
    for m, (lo, hi) in zip(out["made"], expect["windows"]):
        inside = (lo is None or m["next_index_before"] >= lo) and (hi is None or m["next_index_after"] <= hi)
        assert inside, "%s: operation %d (%s) landed in [%d, %d], outside its window [%s, %s]" % (
            label, m["k"], m["op"], m["next_index_before"], m["next_index_after"], lo, hi)
