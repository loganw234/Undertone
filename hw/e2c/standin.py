"""The first size's stand-in for the card on E2C's runs: LRN-C's learner card taught the reset, and E1C's card model.

`ResetCard(...)` is `hw.lrnc.standin.LearnerCard`, imported, with the learner's reset (round 7):
  - THE WRITE of lrn_reset_at's upper word is `reset(r)` on the model's learner, at the next index where the write
    lands, r the register's two words. A refusal of it (RESET_PENDING, SWAP_INDEX) is latched in lrn_refusal, as the
    fabric latches the learner's own refusals; the core's `refusal` reads 0 for it (the row is the learner's own:
    RTL-E's design, the round's ledger, 10:31).
  - THE READS: lrn_reset_at reads r while a reset is named and not made, else 0 (`reset_at`); lrn_status carries the
    bit reset_named from `reset_status()`, beside LearnerCard's bits.
  - `learner_class` builds a fabric wrong in one place, a reset made a frame late among them, as LRN-C's does.
For a host-loaded run, E1C's `CardModel` (hw/e1c/standin.py), imported unchanged: the start epoch, and truth fed while
the run goes.

Each run goes through `hw/e0c/run_piece.py` and `host.run_case`, unchanged, the stand-in in place of XRT's backend, as
the box gives them their arguments (hw/e2c/box_e2.sh). So THE STAND-IN'S RECORDS ARE THE MODEL'S RUN WITH EACH
OPERATION AT THE INDEX WHERE THE HOST'S WRITE LANDED IN IT, and the judge holds them to the canonical run.

IT IS NOT A KERNEL and models no block. What it does not model, each a limit of docs/host/e2c.md: the fabric's
CORE_STOPPED; clocks, posted writes, the port the learner's shadow writes share with the host's reads; XRT, the box.

Desktop only: it imports the model.
"""
import contextlib
import io
import json
import os

from spec import constants as C
from model import learner as ML
from model.refusal import Refusal

from host import fake, run_case

from hw.e0c import run_piece
from hw.e0c.kernel_model import WORD_MASK, _at
from hw.e1c.standin import CardModel
from hw.lrnc.standin import LearnerCard

WORD_BITS = C.BUS["word_bits"]
STATUS_BITS = C.REGISTER_BITS["lrn_status"]


class ResetCard(LearnerCard):
    """See the module."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.on_write[_at("lrn_reset_at", 1)] = self._reset_named
        self.on_read.update({
            _at("lrn_status"): self._lrn_status_with_reset,
            _at("lrn_reset_at", 0): lambda b: self._reset_at() & WORD_MASK,
            _at("lrn_reset_at", 1): lambda b: self._reset_at() >> WORD_BITS,
        })

    def _reset_named(self, b, word):
        self._store(_at("lrn_reset_at", 1), word)
        if self.learner is None:
            raise AssertionError("ResetCard: a reset named before krn_start")
        n, name, r = self.learner.next_index, None, fake.value(self, "lrn_reset_at")
        try:
            self.learner.reset(r)
        except Refusal as e:
            name = e.name
            self.latch.append(name)
        self.landed.append((n, "reset", r, name))
        self._finishes()

    def _reset_at(self):
        if self.learner is None:
            return 0
        r = self.learner.reset_at
        return 0 if r is None else r

    def _lrn_status_with_reset(self, b):
        word = self._lrn_status(b)
        if self.learner is not None:
            word |= self.learner.reset_status()["reset_named"] << STATUS_BITS["reset_named"]
        return word


# --------------------------------------------------------------------- one run through host.run_case

def _with_backend(card, argv, out):
    """host.run_case through run_piece with `card` in place of XRT's backend; out.log is its stdout, as the box's."""
    kept = run_case.Backend
    run_case.Backend = lambda *a, **kw: card
    said = io.StringIO()
    try:
        with contextlib.redirect_stdout(said):
            code = run_piece.main(argv)
    finally:
        run_case.Backend = kept
    with open(out.rstrip("/\\") + ".log", "w", encoding="utf-8", newline="\n") as f:
        f.write(said.getvalue())
    return code


def argv_for(cases_dir, run, out, polls=1000000, seed=None, script=None):
    """host.run_case's arguments for one run of an order file, as hw/e2c/box_e2.sh gives them. `seed` and `script`
    are what a control changes: the seed handed over, the script read."""
    case_dir = os.path.join(cases_dir, run["case"])
    with open(os.path.join(case_dir, "piece.json"), encoding="utf-8") as f:
        piece = json.load(f)
    argv = ["--xclbin", "stand-in", "--shim", "stand-in", "--blob", os.path.join(cases_dir, run["blob"]),
            "--epoch", str(run["epoch"]), "--table", os.path.join(cases_dir, "table.json"),
            "--seed", str(piece["seed"] if seed is None else seed), "--frames", str(piece["frames"]),
            "--schedule", os.path.join(case_dir, "schedule.json"), "--out", out, "--polls", str(polls)]
    if run["learn"]:
        argv += ["--learn", script or os.path.join(cases_dir, run["script"]),
                 "--count-bits", str(piece["count_bits"]), "--update-frames", str(piece["update_frames"])]
    return argv


def run(cases_dir, run, out, stride=37, learner_class=ML.Learner, polls=1000000, seed=None, script=None, argv=None):
    """One run of an order file (`hw.e2c.e2c.read_order`'s dict) through run_piece and host.run_case, the card a
    ResetCard for a learner run and a CardModel for a host-loaded one. Writes `out` (records.bin, report.json,
    trace.json) and `out`.log. Returns (run_case's exit code, the stand-in)."""
    case_dir = os.path.join(cases_dir, run["case"])
    with open(os.path.join(case_dir, "piece.json"), encoding="utf-8") as f:
        piece = json.load(f)
    with open(os.path.join(case_dir, "schedule.json"), encoding="utf-8") as f:
        schedule = json.load(f)
    with open(os.path.join(cases_dir, run["blob"]), "rb") as f:
        blob = f.read()
    if run["learn"]:
        card = ResetCard(piece["profile"], blob, piece["sigma"], schedule, stride=stride,
                         count_bits=piece["count_bits"], update_frames=piece["update_frames"],
                         learner_class=learner_class)
    else:
        running = len(schedule) // C.MAX_INJECT_PENDING + 3     # status reads that say running: every record fed
        card = CardModel(piece["profile"], blob, tuple(piece["sigma"]), stride=max(1, piece["frames"] // 16),
                         polls_running=running)
    code = _with_backend(card, argv if argv is not None else argv_for(cases_dir, run, out, polls, seed, script), out)
    return code, card
