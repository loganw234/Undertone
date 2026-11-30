"""E2C: the stand-in's reset, `hw/e2c/standin.py`'s ResetCard, read as the fabric's registers would read.

WHAT THIS HOLDS, the host library driving the stand-in over the small layout's learner piece (tests/test_e2c_support.py):
  - while a reset is named and not made, lrn_reset_at reads r (its lower word, then 0 for its upper) and lrn_status's
    bit reset_named reads 1; once the step that takes frame r is made, both read 0, and the model's learner has made
    the reset at r + 1;
  - a reset written while one is named latches RESET_PENDING in lrn_refusal and nothing in the core's refusal; a
    second latch sets refused_again, as LearnerCard's latch does for the learner's other refusals;
  - the run is the model's at any stride: every record of the learner's run, landed by the stand-in at strides 1 and
    37, is the expectation's.
WHAT IT CANNOT SEE: anything of the fabric's own (CORE_STOPPED, clocks, the shared port): docs/host/e2c.md, limits.
"""
import os

import pytest

from spec import constants as C
from host import library as L
from host.drive import run_by_calls

from hw.e0c import pieces as P0
from hw.e2c import e2c, standin

import test_e2c_support as S

BIT = C.REGISTER_BITS["lrn_status"]


@pytest.fixture(scope="module")
def cases(tmp_path_factory):
    folder = str(tmp_path_factory.mktemp("e2c-standin"))
    lay = S.small("short", moved=False)
    S.cases(folder, {"short": lay})
    e2c.expect(folder, "short", part="learner", out=lambda line: None)
    return folder, lay


def started(folder, lay):
    piece = e2c.read_json(os.path.join(folder, "short", "learner", "piece.json"))
    sched = e2c.read_json(os.path.join(folder, "short", "learner", "schedule.json"))
    card = standin.ResetCard("s16x1", e2c.frozen_blob(), [1477, 1], sched, stride=37)
    lib = L.Library()

    def call(name, *args):
        return run_by_calls(getattr(lib, name)(*args), card)
    call("open")
    call("lrn_open", 32, 256)
    call("reset")
    call("load", e2c.frozen_blob(), 0)
    call("start", piece["seed"], e2c.table(), piece["frames"], sched)
    return card, call


def test_e2c_the_stand_ins_reset_reads_named_until_the_step_that_takes_frame_r(cases):
    folder, lay = cases
    card, call = started(folder, lay)
    call("lrn_reset", 2048)
    assert call("raw_read", L.offset("lrn_reset_at", 0)) == 2048 and call("raw_read", L.offset("lrn_reset_at", 1)) == 0
    assert call("raw_read", L.offset("lrn_status")) >> BIT["reset_named"] & 1 == 1
    assert call("lrn_registers")["lrn_reset_at"] == 2048
    while card.learner.next_index <= 2048:
        call("step")
    assert call("raw_read", L.offset("lrn_reset_at", 0)) == 0 and call("raw_read", L.offset("lrn_reset_at", 1)) == 0
    assert call("raw_read", L.offset("lrn_status")) >> BIT["reset_named"] & 1 == 0
    assert [(r["r"], r["made"]) for r in card.learner.resets] == [(2048, 2049)]
    assert ("reset" in [x[1] for x in card.landed]) and card.landed[-1][3] is None


def test_e2c_a_reset_written_while_one_is_named_latches_reset_pending_in_the_learner_alone(cases):
    folder, lay = cases
    card, call = started(folder, lay)
    call("lrn_reset", 2048)
    for r in (6144, 6656):                                          # written past the library: two refusals latched
        call("raw_write", L.offset("lrn_reset_at", 0), r)
        call("raw_write", L.offset("lrn_reset_at", 1), 0)
    assert call("raw_read", L.offset("lrn_refusal")) == C.REFUSAL_CODES["RESET_PENDING"]
    assert call("raw_read", L.offset("refusal")) == 0, "the core's refusal says nothing of the learner's reset"
    word = call("raw_read", L.offset("lrn_status"))
    assert word >> BIT["refused"] & 1 == 1 and word >> BIT["refused_again"] & 1 == 1
    assert card.learner.reset_at == 2048 and [x[3] for x in card.landed if x[1] == "reset"] == \
        [None, "RESET_PENDING", "RESET_PENDING"]


@pytest.mark.parametrize("stride", [1, 37])
def test_e2c_the_stand_ins_learner_run_is_the_expectations_at_any_stride(cases, tmp_path, stride):
    folder, _lay = cases
    r = [x for x in e2c.read_order(folder, "short") if x["learn"]][0]
    code, card = standin.run(folder, r, str(tmp_path / "s-learner"), stride=stride)
    exp = e2c.read_json(os.path.join(folder, "expect", "s-learner.json"))
    got = P0.compare_blocks(e2c.read_bytes(str(tmp_path / "s-learner" / "records.bin")), exp)
    assert code == 0 and got["identical"], got["first"]
    landed = [n for n, kind, _a, _name in card.landed]
    assert len(landed) == 34 and all(lo <= n <= hi for n, (lo, hi) in zip(landed, exp["windows"]))
