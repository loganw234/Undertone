"""E3C: the host library's replay call, `replay` and `replay_report`, over the fake backend (host/library.py, round 8;
docs/host/e3c.md, section 6), under both profiles.

`host/fake.py` models no block: these tests hold the library's logic, its operations, its order and its reading of
what it is answered, and nothing about what the fabric does with them (that is RTL-R's benches', and the card's).

  - Its operations, written out: the four refusal registers read, one Allocate of the guard and the payloads rounded up
    to a slot, one Fill of the guard, the payloads in order and the pattern to the slot, one WriteMany of rpl_buffer
    (the payloads' first byte), rpl_size (the payloads' bytes rounded up to a slot), rpl_first 0 and last rpl_mode 1,
    and krn_refusal read back.
  - Each refusal before any write: a recording's own fault, the caller's hash, and a code already latched in any block.
  - krn_refusal answered after the rows' writes, REGISTER_ACCESS and KERNEL_BUSY: cleared by a write of 0 and raised.
  - start: a run of more frames than the replay holds, REPLAY_SIZE before any write; as many, or fewer, taken.
  - reset forgets the replay, and a run after it writes no replay row.
  - replay_report: the buffer read back, each recording's hash as memory holds it, the guard, and rpl_late.
"""
import hashlib

import pytest

from spec import constants as C
from model import source
from model.refusal import Refusal

from host import fake
from host import library as L
from host.drive import run_by_calls
from host.ops import EFFECTS, Allocate, Fetch, Fill, Read, Write, WriteMany

import test_e3c_library as T

PROFILES = sorted(C.PROFILES)


def recordings(profile, frames=(5, 37, 1)):
    return [T.recording(profile, n, 2026120250 + n) for n in frames]


def opened(profile, backend=None):
    b = backend if backend is not None else fake.Registers(fake.identity_words(profile))
    lib = L.Library()
    run_by_calls(lib.open(), b)
    return lib, b


def call(lib, b, name, *args):
    trace = []
    try:
        return run_by_calls(getattr(lib, name)(*args), b, trace, name), trace
    finally:
        call.trace = trace


def effects(trace):
    return [e.op for e in trace if isinstance(e.op, EFFECTS)]


def rows(name, value):
    return L.words_of(name, value)


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_the_replay_calls_operations_written_out(profile):
    lib, b = opened(profile)
    recs = recordings(profile)
    payload = b"".join(r[56:] for r in recs)
    declared = -(-len(payload) // 32) * 32
    got, trace = call(lib, b, "replay", recs, [hashlib.sha256(r[56:]).hexdigest() for r in recs])
    ops = [e.op for e in trace]
    assert [type(op) for op in ops] == [Read] * 4 + [Allocate, Fill, WriteMany, Read]
    assert [op.offset for op in ops[:4]] == [L.offset(r) for _b, r in L.CHAIN]
    buffer = trace[4].result
    assert ops[4] == Allocate(4096 + declared) and buffer.size == 4096 + declared
    assert ops[5].buffer == buffer and ops[5].offset == 0
    assert ops[5].data == bytes([0xA5]) * 4096 + payload + bytes([0xA5]) * (declared - len(payload))
    address = buffer.address + 4096
    assert ops[6].pairs == tuple(rows("rpl_buffer", address) + rows("rpl_size", declared) + rows("rpl_first", 0)
                                 + rows("rpl_mode", 1))
    assert ops[6].pairs[-1] == (C.REGISTERS["rpl_mode"][0], 1), "the replay armed last"
    assert ops[7] == Read(C.REGISTERS["krn_refusal"][0])
    assert got == {"recordings": 3, "frames": 43, "bytes": len(payload), "declared": declared, "address": address}
    assert address % 32 == 0 and declared % 32 == 0 and declared >= len(payload)
    assert bytes(b.memory[buffer.handle]) == ops[5].data


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_each_refusal_of_the_replay_call_is_before_any_write(profile):
    recs = recordings(profile)
    good = [hashlib.sha256(r[56:]).hexdigest() for r in recs]
    for what, (data, name) in T.faults(profile).items():
        lib, b = opened(profile)
        with pytest.raises(Refusal) as e:
            call(lib, b, "replay", [recs[0], data, recs[2]], None)
        assert e.value.name == name and effects(call.trace) == [] and lib.replay_state is None, what
    lib, b = opened(profile)
    with pytest.raises(Refusal) as e:
        call(lib, b, "replay", recs, good[:2] + [good[0]])
    assert e.value.name == "REPLAY_HASH" and effects(call.trace) == []
    with pytest.raises(ValueError):
        call(lib, b, "replay", recs, good[:2])
    assert effects(call.trace) == []
    for _block, register in L.CHAIN:
        lib, b = opened(profile)
        b.words[L.offset(register)] = C.REFUSAL_CODES["KERNEL_BUSY"]
        with pytest.raises(Refusal) as e:
            call(lib, b, "replay", recs, good)
        assert e.value.name == "KERNEL_BUSY" and "latched before this call" in e.value.detail, register
        assert effects(call.trace) == [] and lib.replay_state is None


@pytest.mark.parametrize("name", ("REGISTER_ACCESS", "KERNEL_BUSY"))
def test_e3c_a_refusal_answered_after_the_rows_is_cleared_and_raised_by_name(name):
    b = fake.Registers(fake.identity_words("s16x1"))
    b.on_write[C.REGISTERS["rpl_mode"][0]] = lambda be, w: be.words.__setitem__(C.REGISTERS["krn_refusal"][0],
                                                                               C.REFUSAL_CODES[name])
    lib, b = opened("s16x1", b)
    with pytest.raises(Refusal) as e:
        call(lib, b, "replay", recordings("s16x1"))
    assert e.value.name == name and "the replay's rows" in e.value.detail
    assert call.trace[-1].op == Write(C.REGISTERS["krn_refusal"][0], 0) and b.words[C.REGISTERS["krn_refusal"][0]] == 0
    assert lib.replay_state is None


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_start_refuses_a_run_longer_than_the_replay_before_any_write_and_reset_forgets_it(profile):
    b = fake.scripted_kernel(profile)
    lib, b = opened(profile, b)
    table = list(source.Noise(profile, 0, 1477, 1, 0).table)
    call(lib, b, "replay", recordings(profile))
    with pytest.raises(Refusal) as e:
        call(lib, b, "start", 1, table, 44, [])
    assert e.value.name == "REPLAY_SIZE" and effects(call.trace) == []
    for frames in (43, 42):
        call(lib, b, "start", 1, table, frames, [])
        assert lib.run_state.frames == frames
        call(lib, b, "finish", 50)
    call(lib, b, "reset")
    assert lib.replay_state is None
    call(lib, b, "start", 1, table, 44, [])
    replay_rows = set(C.REGISTERS[n][0] + 4 * k for n in ("rpl_mode", "rpl_buffer", "rpl_size", "rpl_first")
                      for k in range(C.REGISTERS[n][2]))
    written = [w for e in call.trace for w in (e.op.pairs if isinstance(e.op, WriteMany) else
                                               [(e.op.offset, e.op.word)] if isinstance(e.op, Write) else [])]
    assert not any(where in replay_rows for where, _w in written), "a run after the reset writes no replay row"
    with pytest.raises(ValueError):
        call(lib, b, "replay_report")


def test_e3c_a_noise_runs_start_is_todays_whether_or_not_a_replay_was_armed_and_reset_before():
    table = list(source.Noise("s16x1", 0, 1477, 1, 0).table)

    def start_trace(replayed):
        lib, b = opened("s16x1", fake.scripted_kernel("s16x1"))
        if replayed:
            call(lib, b, "replay", recordings("s16x1"))
            call(lib, b, "reset")
        call(lib, b, "start", 7, table, 300, [{"index": 64, "pulse_id": C.PULSE_IDS["e0"], "amplitude_num": 1,
                                                "amplitude_den": 1}])
        return [(type(e.op).__name__, getattr(e.op, "offset", None), len(getattr(e.op, "pairs", ())))
                for e in call.trace]

    assert start_trace(True) == start_trace(False)


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_replay_report_reads_the_buffer_back_recording_by_recording_its_guard_and_rpl_late(profile):
    lib, b = opened(profile)
    recs = recordings(profile)
    call(lib, b, "replay", recs)
    want = [hashlib.sha256(r[56:]).hexdigest() for r in recs]
    got, trace = call(lib, b, "replay_report")
    assert got == {"read_back_sha256": want, "guard_intact": True, "late": 0}
    assert type(trace[0].op) is Fetch and trace[0].op.offset == 0 and trace[0].op.size == 4096 + sum(len(r) - 56 for r in recs)
    assert [type(e.op) for e in trace[1:]] == [Read] * C.REGISTERS["rpl_late"][2]
    memory = b.memory[lib.replay_state.buffer.handle]
    at = 4096 + len(recs[0]) - 56
    memory[at] ^= 1
    got, _trace = call(lib, b, "replay_report")
    assert [i for i in range(3) if got["read_back_sha256"][i] != want[i]] == [1] and got["guard_intact"]
    memory[at] ^= 1
    memory[100] = 0
    b.words.update(fake.value_words("rpl_late", (1 << 33) + 7))
    got, _trace = call(lib, b, "replay_report")
    assert got == {"read_back_sha256": want, "guard_intact": False, "late": (1 << 33) + 7}
