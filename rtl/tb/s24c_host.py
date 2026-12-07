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

THE MODEL'S SIDE for the replay row (`replay_info`, `replay_expectation`; the lead's ruling of 07:55, the replay row):
four recordings of 350 frames whose every sample differs from every other (rtlr_plan.distinct_frames), made by
model.source.recording; the frames are those model.source.parse_recording reads back from them, the run is
model.run.learning on those frames with the schedule and the script (REPLAY_SCRIPT: a reset named at 400, an update
at 900, its commit at 1,250), the windows by `windows.rule` for the update and the commit and [by order, r] for the
reset, and the run at every window's edges held to be the same run. The case requires every outcome taken and the
update made. It imports rtlr_plan, RTL-R's plan, which imports only spec: the desktop works this side too.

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


# The replay row's case (bench_s24c_replay.py; the lead's ruling to S24C of 2026-12-07 07:55): four recordings of 350
# frames whose every sample differs from every other, replayed as one run of 1,400 frames; e0's matched filter at 64
# taps to start; five truth records, two of them before the reset; the reset named at 400, an update at 900 made at
# its finish, 1,156, and its commit at 1,250, each inside the replayed stretch. Under s16x1 a beat holds 16 frames, so
# beat 32 holds frames 512 to 527: the bench holds that beat back until frame 512's slot has passed, and frame 512,
# between the reset and the update, is the run's one late frame.
REPLAY_BLOCKS = (350, 350, 350, 350)
REPLAY_SALT = 11
REPLAY_TRUTH = ((150, 3), (300, -5), (450, 7), (600, -2), (750, 5))      # (index, amplitude in halves) of e0
REPLAY_SCRIPT = ({"op": "reset", "arg": 400, "after": 200},
                 {"op": "update", "arg": 900, "after": 820},
                 {"op": "commit", "arg": 1250, "after": 1180})
REPLAY_LATE_FRAME = 512


def replay_info(profile="s16x1"):
    """The replay row's case: its info in `drive`'s form, its recordings' bytes (model.source.recording's, header and
    payload), and the frames model.source.parse_recording reads back from them, in order."""
    import rtlr_plan as plan
    from model import source
    n = sum(REPLAY_BLOCKS)
    made = plan.distinct_frames(profile, n, bits=14, salt=REPLAY_SALT)
    recordings, at = [], 0
    for k in REPLAY_BLOCKS:
        recordings.append(source.recording(profile, made[at:at + k]))
        at += k
    frames = []
    for rec in recordings:
        frames += [tuple(f) for f in source.parse_recording(profile, rec)]
    info = {"name": "replay", "profile": profile, "seed": 20261207, "sigma": list(SIGMA[profile]), "epoch": 0,
            "count_bits": C.LEARN_COUNT_BITS, "update_frames": C.LEARN_UPDATE_FRAMES, "frames": n,
            "schedule": [{"index": j, "pulse_id": C.PULSE_IDS["e0"], "amplitude_num": a, "amplitude_den": 2}
                         for j, a in REPLAY_TRUTH],
            "script": [dict(op) for op in REPLAY_SCRIPT], "blob": "matched.blob",
            "blobs": {"matched.blob": weights.matched_filter(profile, C.PULSES["e0"], GAINS[profile])}}
    return info, recordings, tuple(frames)


def _script_at(script, placed):
    out = {}
    for op, at in zip(script, placed):
        out.setdefault(at, []).append((op["op"], op["arg"]))
    return out


def _replay_run(info, frames, placed):
    from model import records as MR, run as R
    records, _truth, outcomes, learner = R.learning(frames, info["schedule"], len(frames), info["blobs"][info["blob"]],
                                                    _script_at(info["script"], placed), info["update_frames"],
                                                    info["count_bits"], info["epoch"])
    words = [record_word(MR.pack("score", r)) for r in records]
    return words, [o[3] for o in outcomes], learner, W.end_registers(learner, [], info["update_frames"],
                                                                      info["count_bits"])


def replay_expectation(info, frames):
    """The model's run of the replay row's case, `model.run.learning` on the replay's frames (the lead's ruling of
    07:55, item 4): {"words", "outcomes", "end", "windows", "updates"}. Refused unless every operation is taken and the
    update made (so the fabric's latch holds nothing between operations, and learning's outcomes are the library's),
    each operation's canonical place is inside its window, and the runs with every operation at its window's lo and at
    its hi are this run. The windows of the update and the commit are `windows.rule`'s; the reset's is [by order, r]:
    a reset named at any next index up to r is made when frame r is taken (model/learner.py, `reset`)."""
    canonical = [op["after"] for op in info["script"]]
    words, outcomes, learner, end = _replay_run(info, frames, canonical)
    if outcomes != [None] * len(info["script"]) or [u["outcome"] for u in learner.updates] != ["made"]:
        raise AssertionError("the replay case's operations %r and updates %r are not all taken and made"
                             % (outcomes, learner.updates))
    rest = [op for op in info["script"] if op["op"] != "reset"]
    ruled = iter(W.rule(rest, [None] * len(rest), learner.updates, info["frames"], info["update_frames"]))
    wins = [(None, op["arg"]) if op["op"] == "reset" else next(ruled) for op in info["script"]]
    W.check_canonical(info["script"], wins, info["frames"])
    for edge in W.edge_placements(info["script"], wins, info["frames"]):
        other = _replay_run(info, frames, edge)
        if other[0] != words or other[1] != outcomes or other[3] != end:
            raise AssertionError("the replay case's run with every operation at %r is not the canonical run" % (edge,))
    updates = [(u["u"], u["counts"][0], u["counts"][1], u["outcome"]) for u in learner.updates]
    return {"words": words, "outcomes": outcomes, "end": end, "windows": wins, "updates": updates}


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


async def drive(lib, sim, info, period, replay=None, before_start=None, before_replay=None):
    """run_case's order and learner loop over the simulated kernel (see the module). `info` holds the case's seed,
    sigma, frames, schedule, epoch, count_bits, update_frames, script, blobs and blob; `replay` is the recordings'
    bytes, armed by the library's replay call before the start; `before_replay(lib)` is awaited just before that call,
    and `before_start(lib)` just before the start. Returns {"caps", "made", "report", "end", "records", "armed",
    "back"}."""
    from host.ops import Pause
    from model import source
    out = {"caps": await call(lib, "lrn_open", info["count_bits"], info["update_frames"])}
    await lib.reset()
    await lib.load(info["blobs"][info["blob"]], epoch=info["epoch"])
    if replay is not None:
        if before_replay is not None:
            await before_replay(lib)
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
