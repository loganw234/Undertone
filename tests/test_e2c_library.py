"""E2C: the host library's reset of the learner's sums, `lrn_reset`, and `lrn_registers`' new read.

WHAT THIS HOLDS, against `host.fake.Registers` (words in a dict, hooks where a test latches a code), each written out
here by hand for one value:
  - `lrn_reset(r)`'s operations: lrn_refusal read, then lrn_reset_at's lower word and its upper word in one WriteMany,
    then lrn_refusal read back; nothing of the core read or written;
  - what it refuses BEFORE ANY WRITE: SWAP_INDEX for an r that is not an int 0..2^64 - 1 (a bool, a float, a str,
    None, -1, 2^64), and a code already latched in lrn_refusal, raised "latched before this call";
  - what it reads back after its writes, by name: the fabric's CORE_STOPPED, the learner's RESET_PENDING and
    SWAP_INDEX, each cleared by a write of 0 and raised;
  - a kernel with no learner: lrn_open's LEARN_BOUND, nothing written;
  - `lrn_registers` reads lrn_reset_at last, its lower word then its upper, and the bit reset_named from the word;
  - both drivers make the same operations and results for `lrn_reset`.
WHAT IT DOES NOT HOLD: anything a kernel does with the writes; the stand-in (tests/test_e2c_run_case.py) holds that
against the model, and the card's day against the fabric.
"""
import asyncio

import pytest

from spec import constants as C
from model import weights
from model.refusal import Refusal

from host import fake, library as L, ops
from host.drive import run_by_calls, run_by_coroutines

PROFILE = "s16x1"


def kernel(learner=True, **caps):
    words = fake.identity_words(PROFILE)
    if learner:
        words.update(fake.learner_words(**caps))
    return fake.Registers(words)


def call(lib, backend, name, *args):
    return run_by_calls(getattr(lib, name)(*args), backend)


def opened(backend):
    lib = L.Library()
    call(lib, backend, "open")
    call(lib, backend, "lrn_open")
    return lib


def latch_on(backend, where, register, name):
    def hook(b, word):
        b.words[where] = word
        b.words[L.offset(register)] = C.REFUSAL_CODES[name]
    backend.on_write[where] = hook


def effects(op_list):
    return [op for op in op_list if isinstance(op, ops.EFFECTS)]


def test_e2c_lrn_reset_is_the_learners_seventh_call_and_procedures_stays_at_fourteen():
    assert L.LEARNER_PROCEDURES[-1] == "lrn_reset" and len(L.LEARNER_PROCEDURES) == 7
    assert len(L.PROCEDURES) == 14 and "lrn_reset" not in L.PROCEDURES
    assert C.REGISTERS["lrn_reset_at"] == (0xD50, "rw", 2)


def test_e2c_lrn_reset_reads_the_latch_writes_the_lower_word_then_the_upper_and_reads_it_back():
    backend = kernel()
    lib = opened(backend)
    mark = len(backend.ops)
    assert call(lib, backend, "lrn_reset", (2 << 32) + 65536) == {"at": (2 << 32) + 65536}
    assert backend.ops[mark:] == [ops.Read(0xD0C), ops.WriteMany(((0xD50, 65536), (0xD54, 2))), ops.Read(0xD0C)]
    assert fake.value(backend, "lrn_reset_at") == (2 << 32) + 65536
    assert not any(getattr(op, "offset", None) == L.offset("refusal") for op in backend.ops[mark:]), \
        "the core's refusal is neither read nor written by a reset"


def test_e2c_lrn_reset_opens_the_learner_first_if_it_has_not_been_opened():
    backend = kernel()
    lib = L.Library()
    call(lib, backend, "open")
    mark = len(backend.ops)
    call(lib, backend, "lrn_reset", 7)
    assert backend.ops[mark:] == [ops.Read(0xD48), ops.Read(0xD4C), ops.Read(0xD0C),
                                  ops.WriteMany(((0xD50, 7), (0xD54, 0))), ops.Read(0xD0C)]


@pytest.mark.parametrize("at", ["5", True, False, -1, 1 << 64, 1.0, None, 65536.0])
def test_e2c_lrn_reset_refuses_an_index_that_is_not_one_before_any_operation(at):
    backend = kernel()
    lib = opened(backend)
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_reset", at)
    assert e.value.name == "SWAP_INDEX"
    assert backend.ops[mark:] == [], "nothing read or written, the latch's read among them"


def test_e2c_lrn_reset_takes_both_ends_of_the_index_field():
    for at in (0, (1 << 64) - 1):
        backend = kernel()
        lib = opened(backend)
        assert call(lib, backend, "lrn_reset", at) == {"at": at}
        assert fake.value(backend, "lrn_reset_at") == at


@pytest.mark.parametrize("name", ["QUANTISE_INPUT", "RESET_PENDING"])
def test_e2c_a_code_latched_before_lrn_reset_is_raised_with_nothing_written(name):
    backend = kernel()
    lib = opened(backend)
    backend.words[L.offset("lrn_refusal")] = C.REFUSAL_CODES[name]
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_reset", 65536)
    assert e.value.name == name and "latched before this call" in e.value.detail
    assert effects(backend.ops[mark:]) == [] and backend.ops[mark:] == [ops.Read(0xD0C)]
    assert backend.words[L.offset("lrn_refusal")] == C.REFUSAL_CODES[name], "the latch is left for the caller"


@pytest.mark.parametrize("name", ["RESET_PENDING", "SWAP_INDEX", "CORE_STOPPED"])
def test_e2c_lrn_reset_raises_what_the_learner_latched_by_its_name_and_clears_it(name):
    backend = kernel()
    latch_on(backend, L.offset("lrn_reset_at", 1), "lrn_refusal", name)
    lib = opened(backend)
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_reset", 196608)
    assert e.value.name == name and "the learner %s" % name in e.value.detail
    assert backend.ops[mark:][-2:] == [ops.Read(0xD0C), ops.Write(0xD0C, 0)]
    assert backend.words[0xD0C] == 0


def test_e2c_a_code_in_the_cores_refusal_is_not_lrn_resets_to_read():
    """The reset's row is the learner's own: a code the core holds is left to the call that reads the core."""
    backend = kernel()
    lib = opened(backend)
    backend.words[L.offset("refusal")] = C.REFUSAL_CODES["SWAP_INDEX"]
    assert call(lib, backend, "lrn_reset", 4096) == {"at": 4096}
    assert backend.words[L.offset("refusal")] == C.REFUSAL_CODES["SWAP_INDEX"]


def test_e2c_a_kernel_with_no_learner_refuses_lrn_reset_learn_bound_with_nothing_written():
    backend = kernel(learner=False)
    lib = L.Library()
    call(lib, backend, "open")
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_reset", 4096)
    assert e.value.name == "LEARN_BOUND" and "no learner answers" in e.value.detail
    assert effects(backend.ops[mark:]) == []


def test_e2c_lrn_registers_reads_lrn_reset_at_last_lower_word_then_upper_and_the_reset_named_bit():
    backend = kernel()
    backend.words.update(fake.value_words("lrn_reset_at", (5 << 32) + 196608))
    backend.words[0xD08] = 1 << C.REGISTER_BITS["lrn_status"]["reset_named"]
    lib = opened(backend)
    mark = len(backend.ops)
    got = call(lib, backend, "lrn_registers")
    assert got["lrn_reset_at"] == (5 << 32) + 196608
    assert got["lrn_status"]["reset_named"] == 1
    assert [b for b, v in got["lrn_status"].items() if v] == ["reset_named"]
    reads = [op.offset for op in backend.ops[mark:]]
    assert reads[-2:] == [0xD50, 0xD54] and reads.count(0xD50) == 1 and reads.count(0xD54) == 1
    backend.words[0xD08] = 0
    backend.words.update(fake.value_words("lrn_reset_at", 0))
    got = call(lib, backend, "lrn_registers")
    assert got["lrn_reset_at"] == 0 and got["lrn_status"]["reset_named"] == 0


def test_e2c_both_drivers_make_the_same_operations_and_results_for_lrn_reset():
    def sequence(lib_call):
        return [lib_call("open"), lib_call("load", weights.matched_filter(PROFILE, C.PULSES["e0"], (1,))),
                lib_call("lrn_open", 32, 256), lib_call("lrn_reset", (1 << 33) + 3), lib_call("lrn_registers")]
    sync_backend, async_backend = kernel(), kernel()
    sync_lib, async_lib = L.Library(), L.Library()
    sync_trace, async_trace = [], []
    got_sync = sequence(lambda name, *a: run_by_calls(getattr(sync_lib, name)(*a), sync_backend, sync_trace, name))

    async def go():
        backend = fake.AsyncRegisters(async_backend)
        out = []
        for name, args in (("open", ()), ("load", (weights.matched_filter(PROFILE, C.PULSES["e0"], (1,)),)),
                           ("lrn_open", (32, 256)), ("lrn_reset", ((1 << 33) + 3,)), ("lrn_registers", ())):
            out.append(await run_by_coroutines(getattr(async_lib, name)(*args), backend, async_trace, name))
        return out
    got_async = asyncio.run(go())
    keyed = lambda t: [(e.call, e.ordinal, ops.key(e.op), ops.result_key(e.result)) for e in t]
    assert keyed(sync_trace) == keyed(async_trace)
    assert got_sync == got_async and got_sync[3] == {"at": (1 << 33) + 3} and got_sync[4]["lrn_reset_at"] == (1 << 33) + 3
