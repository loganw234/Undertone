"""HOSTP: `start(keep=...)`, the buffer allocated once and filled again, keeps the library's refusals.

WHAT THIS HOLDS, over `host.fake`:
  - `keep=False`, the default, makes today's operations exactly: start's operations are vectors/host/writes.json's
    `start_v1`, worked by hand (as tests/test_host_writes.py holds them), with keep=False given and not given; and
    two such starts allocate twice. A first start with keep=True makes the same operations.
  - With keep=True a second start of the same size makes no Allocate and fills the same buffer again; `reset`
    keeps it; a start of another size allocates anew, and keeps that one.
  - A run that writes one slot fewer into the kept buffer is refused at that slot, RECORD_SLOT, by `packed` and by
    `records`: the earlier run's record there does not pass for this run's (docs/host/host.md, section 5).
  - A refusal already latched before a kept start is raised with nothing below the seam changed (no Allocate, no
    Fill, no write), and the last run's records still read (host.md, section 3).
  - `keep` is True or False: anything else is a ValueError, with nothing done.

ITS CONTROL. A library whose second start skips its Fill, made here by a wrapper: the earlier run's record passes
for the slot this run did not write, where RECORD_SLOT was due.
"""
import pytest

from spec import constants as C
from model.refusal import Refusal

from host import fake, library as L, ops
from host.drive import Host

import test_host_writes as W
import test_hostp_packed as P

SLOT = L.SLOT


def start_v1(keep=None, library=None, host_and_backend=None):
    """start_v1's operations as tests/test_host_writes.py's `calls_made` makes them (its load first), with `keep`
    given when it is not None; on a fresh host, or on `host_and_backend` for a second start."""
    case = W.VECTOR["start_v1"]
    first = W.VECTOR[case["after"]]
    if host_and_backend is None:
        host, backend = W.ready(first["blob"]["profile"], library)
        host.load(W.blob_of(first["blob"]), epoch=first["epoch"])
    else:
        host, backend = host_and_backend
    mark = len(backend.ops)
    kwargs = {} if keep is None else {"keep": keep}
    host.start(case["seed"], case["table"], case["frames"], case["schedule"], ahead=case["ahead"], **kwargs)
    return W.made(backend.ops[mark:]), W.expected(case["ops"]), (host, backend)


def test_hostp_keep_false_makes_todays_operations_exactly():
    for keep in (None, False, True):
        mine, worked, _hb = start_v1(keep)
        assert W.first_difference(mine, worked) is None, keep
    mine, worked, hb = start_v1(False)
    again, _w, _hb = start_v1(False, host_and_backend=hb)
    assert [k[0] for k in again].count("Allocate") == 1, "a second start with keep=False allocates again, as today"
    assert hb[0].library.kept is None


def test_hostp_keep_true_fills_the_same_buffer_again_and_reset_keeps_it():
    _m, worked, hb = start_v1(True)
    host, backend = hb
    kept = host.library.kept
    assert kept is not None
    again, _w, _hb = start_v1(True, host_and_backend=hb)
    assert [k for k in again if k[0] == "Allocate"] == []
    assert again == [k for k in worked if k[0] != "Allocate"], "the same operations but the Allocate"
    fills = [op for op in backend.ops if type(op) is ops.Fill]
    assert len(fills) == 2 and fills[0].buffer == fills[1].buffer == kept and fills[1].offset == 0
    assert fills[1].data == bytes([L.PATTERN]) * kept.size
    host.reset()
    third, _w, _hb = start_v1(True, host_and_backend=hb)
    assert [k for k in third if k[0] == "Allocate"] == [] and host.library.kept is kept


def test_hostp_keep_true_allocates_anew_for_another_size():
    host, backend = P.finished("s16x1", P.slots_of(P.seeded(40)), keep=True)
    first = host.library.kept
    host.reset()
    mark = len(backend.ops)
    host.start(1, P.TABLE, 41, [], keep=True)
    made = [op for op in backend.ops[mark:] if type(op) in (ops.Allocate, ops.Fill)]
    assert [type(op) for op in made] == [ops.Allocate, ops.Fill] and made[0].size == L.GUARD + 41 * SLOT
    assert host.library.kept is not first and host.library.kept.size == L.GUARD + 41 * SLOT


@pytest.mark.parametrize("profile", P.PROFILES)
def test_hostp_a_kept_buffer_refuses_the_slot_this_run_did_not_write(profile):
    full, fewer = P.seeded(60), P.seeded(59, seed=7)
    host, backend = P.finished(profile, P.slots_of(full), keep=True)
    assert host.records() == full
    backend.slots = P.slots_of(fewer)                 # this run's kernel writes 59 slots of 60 and says 60
    host.reset()
    host.start(2, P.TABLE, 60, [], keep=True)
    host.finish(50)
    allocates = [op for op in backend.ops if type(op) is ops.Allocate]
    assert len(allocates) == 1, "one buffer for both runs"
    for read in (host.records, lambda: P.packed_of(host)):
        with pytest.raises(Refusal) as e:
            read()
        assert e.value.name == "RECORD_SLOT" and e.value.detail.startswith("slot 59's"), e.value
    assert host.records(0, 59) == fewer


class NoRefill(L.Library):
    """The control: a library whose starts after the first skip their Fill."""

    started = 0

    def start(self, *args, **kwargs):
        inner = super().start(*args, **kwargs)
        result = None
        try:
            op = inner.send(None)
            while True:
                if type(op) is ops.Fill and self.started:
                    result = None
                else:
                    result = yield op
                op = inner.send(result)
        except StopIteration as stop:
            self.started += 1
            return stop.value


def test_hostp_control_a_kept_start_that_skips_its_fill_passes_the_earlier_runs_record():
    full, fewer = P.seeded(60), P.seeded(59, seed=7)
    host, backend = P.finished("s16x1", P.slots_of(full), keep=True, library=NoRefill())
    backend.slots = P.slots_of(fewer)
    host.reset()
    host.start(2, P.TABLE, 60, [], keep=True)
    host.finish(50)
    got = host.records()
    packed = P.packed_of(host)
    print("CONTROL no refill: slot 59 read as %r, run 1's record there %r" % (got[59], full[59]))
    assert got[59] == full[59] == packed.record(59), "the earlier run's record passes where RECORD_SLOT was due"


@pytest.mark.parametrize("register", ["src_refusal", "inj_refusal", "refusal", "krn_refusal"])
def test_hostp_a_refusal_latched_before_a_kept_start_changes_nothing(register):
    recs = P.seeded(30)
    host, backend = P.finished("s16x1", P.slots_of(recs), keep=True)
    backend.words[C.REGISTERS[register][0]] = C.REFUSAL_CODES["REGISTER_ACCESS"]
    mark = len(backend.ops)
    with pytest.raises(Refusal) as e:
        host.start(3, P.TABLE, 30, [], keep=True)
    assert e.value.name == "REGISTER_ACCESS" and "latched before this call" in e.value.detail
    assert [op for op in backend.ops[mark:] if isinstance(op, ops.EFFECTS)] == []
    assert host.records() == recs and [P.packed_of(host).record(i) for i in range(30)] == recs


def test_hostp_keep_is_true_or_false():
    backend = fake.Registers(fake.identity_words("s16x1"))
    host = Host(backend)
    for keep in (1, 0, "yes", None):
        with pytest.raises(ValueError):
            host.start(1, P.TABLE, 10, [], keep=keep)
    assert backend.ops == []
