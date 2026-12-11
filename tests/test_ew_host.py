"""EW: the host's lines for the learner that whitens (round 10; docs/host/ew.md), against `host.fake.Registers`.

WHAT THIS HOLDS, each written out here by hand for one value:
  - the definition's rows as the host reads them: lrn_order (0xD58, rw, one word), lrn_cap_order (0xD5C, ro, one
    word), LEARN_ORDER 61, WHITEN_LAW 62, LEARN_ORDER_MAX 2;
  - `lrn_open` without `order_max` makes the operations it made before round 10, and answers the two caps; with it,
    lrn_cap_order is read third, and a cap outside 0..LEARN_ORDER_MAX, a cap that is not the case's, or an
    `order_max` that is not an int 0..LEARN_ORDER_MAX is LEARN_BOUND (the last before any read);
  - `lrn_set_order(p)`'s operations: lrn_refusal read, lrn_order written, lrn_refusal read back; nothing of the core;
    LEARN_ORDER before any operation for an order that is not an int 0..the build's cap (a bool is not); a code
    latched before it raised with nothing written; the fabric's LEARN_ORDER read back, cleared and raised;
  - `lrn_registers` reads lrn_order and lrn_cap_order after lrn_reset_at for a case that named its order, and
    neither otherwise;
  - both drivers make the same operations and results for the new call;
  - `host.run_case`'s script takes "order" with an int "arg", and LEARN_OPS names `lrn_set_order`.
WHAT IT DOES NOT HOLD: anything a kernel does with the writes. The stand-in day holds the calls against the model,
and the card's day against the fabric.
"""
import asyncio
import json
import os

import pytest

from spec import constants as C
from model import weights
from model.refusal import Refusal

from host import fake, library as L, ops, run_case
from host.drive import run_by_calls, run_by_coroutines

PROFILE = "s16x1"


def kernel(learner=True, **caps):
    words = fake.identity_words(PROFILE)
    if learner:
        words.update(fake.learner_words(**caps))
    return fake.Registers(words)


def call(lib, backend, name, *args):
    return run_by_calls(getattr(lib, name)(*args), backend)


def opened(backend, *args):
    lib = L.Library()
    call(lib, backend, "open")
    call(lib, backend, "lrn_open", *args)
    return lib


def effects(op_list):
    return [op for op in op_list if isinstance(op, ops.EFFECTS)]


def test_ew_the_definitions_rows_are_the_ones_the_host_writes_and_reads():
    assert C.REGISTERS["lrn_order"] == (0xD58, "rw", 1) and C.REGISTERS["lrn_cap_order"] == (0xD5C, "ro", 1)
    assert (C.REFUSAL_CODES["LEARN_ORDER"], C.REFUSAL_CODES["WHITEN_LAW"]) == (61, 62)
    assert (C.LEARN_ORDER_MAX, C.LEARN_LAW_FRAC_BITS) == (2, 24)
    assert L.WHITEN_PROCEDURES == ("lrn_set_order",) and "lrn_set_order" not in L.LEARNER_PROCEDURES
    assert len(L.LEARNER_PROCEDURES) == 7 and len(L.PROCEDURES) == 14
    assert fake.LEARNER_BUILD["lrn_cap_order"] == 2


# ------------------------------------------------------------------ lrn_open

def test_ew_lrn_open_without_an_order_reads_the_two_caps_as_before():
    backend = kernel()
    lib = L.Library()
    call(lib, backend, "open")
    mark = len(backend.ops)
    assert call(lib, backend, "lrn_open", 32, 256) == {"count_bits": 32, "update_frames": 256}
    assert backend.ops[mark:] == [ops.Read(0xD48), ops.Read(0xD4C)]


@pytest.mark.parametrize("cap", [0, 1, 2])
def test_ew_lrn_open_with_an_order_reads_the_cap_third_and_holds_it_to_the_cases(cap):
    backend = kernel(lrn_cap_order=cap)
    lib = L.Library()
    call(lib, backend, "open")
    mark = len(backend.ops)
    assert call(lib, backend, "lrn_open", 32, 256, cap) == {"count_bits": 32, "update_frames": 256, "order_max": cap}
    assert backend.ops[mark:] == [ops.Read(0xD48), ops.Read(0xD4C), ops.Read(0xD5C)]
    for other in sorted({0, 1, 2} - {cap}):
        with pytest.raises(Refusal) as e:
            call(L.Library(), kernel(lrn_cap_order=cap), "lrn_open", 32, 256, other)
        assert e.value.name == "LEARN_BOUND"
        assert e.value.detail == "the case's model run needs order_max %d; the build's is %d" % (other, cap)


@pytest.mark.parametrize("cap", [3, 0xFFFFFFFF])
def test_ew_lrn_open_refuses_a_cap_outside_the_definitions_bound_with_nothing_written(cap):
    backend = kernel(lrn_cap_order=cap)
    lib = L.Library()
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_open", 32, 256, 2)
    assert e.value.name == "LEARN_BOUND" and e.value.detail == "lrn_cap_order reads %d, outside 0..2" % cap
    assert effects(backend.ops) == [] and lib.learner_caps is None


@pytest.mark.parametrize("asked", [3, -1, True, 2.0, "2"])
def test_ew_lrn_open_refuses_an_order_max_that_is_not_one_before_any_operation(asked):
    backend = kernel()
    lib = L.Library()
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_open", 32, 256, asked)
    assert e.value.name == "LEARN_BOUND" and "needs order_max %r, outside 0..2" % (asked,) in e.value.detail
    assert backend.ops == []


def test_ew_a_kernel_with_no_learner_is_refused_with_its_order_asked():
    backend = kernel(learner=False)
    with pytest.raises(Refusal) as e:
        call(L.Library(), backend, "lrn_open", 32, 256, 2)
    assert e.value.name == "LEARN_BOUND" and "no learner answers at 0xD00 to 0xDFF" in e.value.detail
    assert effects(backend.ops) == []


# ------------------------------------------------------------------ lrn_set_order

@pytest.mark.parametrize("order", [0, 1, 2])
def test_ew_lrn_set_order_reads_the_latch_writes_the_order_and_reads_it_back(order):
    backend = kernel()
    lib = opened(backend, 32, 256, 2)
    mark = len(backend.ops)
    assert call(lib, backend, "lrn_set_order", order) == {"order": order}
    assert backend.ops[mark:] == [ops.Read(0xD0C), ops.Write(0xD58, order), ops.Read(0xD0C)]
    assert fake.value(backend, "lrn_order") == order
    assert not any(getattr(op, "offset", None) == L.offset("refusal") for op in backend.ops[mark:])


def test_ew_lrn_set_order_opens_the_learner_first_and_then_holds_the_definitions_bound():
    backend = kernel()
    lib = L.Library()
    call(lib, backend, "open")
    mark = len(backend.ops)
    call(lib, backend, "lrn_set_order", 2)
    assert backend.ops[mark:] == [ops.Read(0xD48), ops.Read(0xD4C), ops.Read(0xD0C), ops.Write(0xD58, 2),
                                  ops.Read(0xD0C)]
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_set_order", 3)
    assert e.value.name == "LEARN_ORDER" and e.value.detail == "an order of 3; this build's learner takes 0..2"


@pytest.mark.parametrize("cap, order", [(2, 3), (2, -1), (2, True), (2, False), (2, 1.0), (2, None), (2, "1"),
                                        (1, 2), (0, 1)])
def test_ew_lrn_set_order_refuses_an_order_outside_the_builds_before_any_operation(cap, order):
    backend = kernel(lrn_cap_order=cap)
    lib = opened(backend, 32, 256, cap)
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_set_order", order)
    assert e.value.name == "LEARN_ORDER" and e.value.detail == "an order of %r; this build's learner takes 0..%d" % (
        order, cap)
    assert backend.ops[mark:] == [], "nothing read or written, the latch's read among them"


@pytest.mark.parametrize("name", ["QUANTISE_INPUT", "WHITEN_LAW", "LEARN_ORDER"])
def test_ew_a_code_latched_before_lrn_set_order_is_raised_with_nothing_written(name):
    backend = kernel()
    lib = opened(backend, 32, 256, 2)
    backend.words[L.offset("lrn_refusal")] = C.REFUSAL_CODES[name]
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_set_order", 2)
    assert e.value.name == name and "latched before this call" in e.value.detail
    assert backend.ops[mark:] == [ops.Read(0xD0C)]
    assert backend.words[L.offset("lrn_refusal")] == C.REFUSAL_CODES[name], "the latch is left for the caller"


@pytest.mark.parametrize("name", ["LEARN_ORDER", "CORE_STOPPED"])
def test_ew_lrn_set_order_raises_what_the_learner_latched_by_its_name_and_clears_it(name):
    backend = kernel()

    def hook(b, word):
        b.words[0xD58] = word
        b.words[L.offset("lrn_refusal")] = C.REFUSAL_CODES[name]
    backend.on_write[0xD58] = hook
    lib = opened(backend, 32, 256, 2)
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        call(lib, backend, "lrn_set_order", 1)
    assert e.value.name == name and "the order 1 refused: the learner %s" % name in e.value.detail
    assert backend.ops[mark:] == [ops.Read(0xD0C), ops.Write(0xD58, 1), ops.Read(0xD0C), ops.Write(0xD0C, 0)]
    assert backend.words[0xD0C] == 0


# ------------------------------------------------------------------ lrn_registers

def test_ew_lrn_registers_reads_the_order_rows_last_only_for_a_case_that_named_its_order():
    backend = kernel()
    backend.words[0xD58] = 2
    lib = opened(backend, 32, 256)
    mark = len(backend.ops)
    got = call(lib, backend, "lrn_registers")
    reads = [op.offset for op in backend.ops[mark:]]
    assert reads[-2:] == [0xD50, 0xD54] and 0xD58 not in reads and 0xD5C not in reads
    assert "lrn_order" not in got and "lrn_cap_order" not in got
    lib = opened(backend, 32, 256, 2)
    mark = len(backend.ops)
    got = call(lib, backend, "lrn_registers")
    reads = [op.offset for op in backend.ops[mark:]]
    assert reads[-4:] == [0xD50, 0xD54, 0xD58, 0xD5C] and effects(backend.ops[mark:]) == []
    assert (got["lrn_order"], got["lrn_cap_order"]) == (2, 2)
    assert list(got)[-3:] == ["lrn_reset_at", "lrn_order", "lrn_cap_order"]


def test_ew_both_drivers_make_the_same_operations_and_results_for_lrn_set_order():
    blob = weights.matched_filter(PROFILE, C.PULSES["e0"], (1,))
    seq = (("open", ()), ("load", (blob,)), ("lrn_open", (32, 256, 2)), ("lrn_set_order", (2,)),
           ("lrn_set_order", (0,)), ("lrn_registers", ()))
    sync_backend, async_backend = kernel(), kernel()
    sync_lib, async_lib = L.Library(), L.Library()
    sync_trace, async_trace = [], []
    got_sync = [run_by_calls(getattr(sync_lib, name)(*a), sync_backend, sync_trace, name) for name, a in seq]

    async def go():
        backend = fake.AsyncRegisters(async_backend)
        return [await run_by_coroutines(getattr(async_lib, name)(*a), backend, async_trace, name) for name, a in seq]
    got_async = asyncio.run(go())
    keyed = lambda t: [(e.call, e.ordinal, ops.key(e.op), ops.result_key(e.result)) for e in t]
    assert keyed(sync_trace) == keyed(async_trace)
    assert got_sync == got_async and got_sync[3] == {"order": 2} and got_sync[5]["lrn_order"] == 0


# ------------------------------------------------------------------ host.run_case's script

def script_file(folder, ops_):
    path = os.path.join(str(folder), "script.json")
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ops_, f)
    return path


def test_ew_run_cases_script_takes_the_order_by_lrn_set_order(tmp_path):
    assert run_case.LEARN_OPS["order"] == "lrn_set_order"
    script = [{"op": "order", "after": 0, "arg": 2}, {"op": "update", "after": 0, "arg": 4096},
              {"op": "order", "after": 10, "arg": 0}]
    assert run_case.read_script(script_file(tmp_path, script), 100) == script


KEYS = r"operation 0 \(order\) has the keys "
NOT_INT = r"operation 0's arg is .*, not an int"


@pytest.mark.parametrize("op, why", [({"op": "order", "after": 0}, KEYS),
                                     ({"op": "order", "after": 0, "arg": True}, NOT_INT),
                                     ({"op": "order", "after": 0, "arg": 2.0}, NOT_INT),
                                     ({"op": "order", "after": 0, "arg": "2"}, NOT_INT),
                                     ({"op": "order", "after": 0, "arg": 2, "blob": "x"}, KEYS)])
def test_ew_run_cases_script_refuses_an_order_whose_form_is_not_one(op, why, tmp_path):
    """Each by its own reason: the order's keys, or its argument not an int (a bool, a float, a string)."""
    with pytest.raises(ValueError, match=why):
        run_case.read_script(script_file(tmp_path, [op]), 100)
