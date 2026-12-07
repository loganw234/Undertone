"""The first size's stand-in for the card on E2K's runs: E2C's reset card taught round 8's replay, and E3C's replay card.

`ReplayResetCard(...)` is `hw.e2c.standin.ResetCard`, imported (LRN-C's learner card with round 7's reset), with the
kernel's replay rows as E3C's `ReplayCard` has them (hw/e3c/standin.py, after RTL-R's ruled design):
  - AT krn_START with rpl_mode 1, in the fabric's order: REPLAY_ALIGN, REPLAY_SIZE, REPLAY_OVERLAP, each latched in
    krn_refusal and nothing started, krn_status then saying refused. Otherwise the learner's frames are the replay
    buffer's, frame i the buffer's frame rpl_first + i, read from the stand-in's memory as the model lays a payload out
    (`hw.e3c.standin.payload_frames`), through the model's injector and the learner as LearnerCard runs them. The table
    the library writes is still held to the sigma's, as LearnerCard holds it.
  - krn_RESET clears every replay row, as it clears the refusals.
With rpl_mode 0 it is ResetCard exactly. For a host-loaded run, E3C's `ReplayCard`, imported unchanged.

Each run goes through `hw/e0c/run_piece.py` and `host.run_case`, unchanged, the stand-in in place of XRT's backend, with
the arguments hw/e2k/box_e2k.sh hands them; then keep.py (hw/e3c/keep.py, unchanged), and the box's removals. So THE
STAND-IN'S RECORDS ARE THE MODEL'S RUN ON THE FRAMES THE HOST WROTE INTO THE REPLAY BUFFER, EACH LEARNER OPERATION AT
THE INDEX WHERE THE HOST'S WRITE LANDED, and the judge holds them to the canonical run.

IT IS NOT A KERNEL and models no block: no AXI, no HBM bank, no MEMORY_READ, no rpl_late (it reads 0), no clock but its
count of krn_status reads. What ResetCard and ReplayCard do not model, this does not either (docs/model/e2k.md, the
card's side, its limits). Desktop only: it imports the model.
"""
import contextlib
import hashlib
import io
import json
import os

from spec import constants as C
from model import inject, source
from model import learner as ML

from host import fake, library

from hw.e0c.kernel_model import _at
from hw.e2c.standin import ResetCard, _with_backend
from hw.e3c import keep
from hw.e3c import standin as E3S

KRN = C.REGISTER_BITS["krn_status"]


class ReplayResetCard(ResetCard):
    """See the module."""

    def __init__(self, *args, base_read=False, **kwargs):
        self.base_read = base_read
        super().__init__(*args, **kwargs)

    def _reset(self, b, word):
        super()._reset(b, word)
        for name in E3S.REPLAY_ROWS:
            self.words.update(fake.value_words(name, 0))

    def _refuse(self, name):
        self.words[_at("krn_refusal")] = C.REFUSAL_CODES[name]

    def _replay_frames(self):
        """The frames the replay rows name, or None when a replay refusal was latched."""
        base, size, first = (fake.value(self, n) for n in ("rpl_buffer", "rpl_size", "rpl_first"))
        frames, records, records_size = (fake.value(self, n) for n in ("krn_frames", "krn_buffer", "krn_size"))
        prof = C.PROFILES[self.profile]
        fb = (prof["sample_bits"] + 7) // 8 * prof["channels"]
        slot = library.SLOT
        if base % slot:
            return self._refuse("REPLAY_ALIGN")
        if -(-((first + frames) * fb) // slot) * slot > size or base + size > 1 << 64:
            return self._refuse("REPLAY_SIZE")
        if base < records + records_size and records < base + size:
            return self._refuse("REPLAY_OVERLAP")
        handle = [h for h, at in self.addresses.items() if at <= base < at + len(self.memory[h])][0]
        at = 0 if self.base_read else base - self.addresses[handle]
        return E3S.payload_frames(self.profile, bytes(self.memory[handle][at + first * fb:at + (first + frames) * fb]))

    def _start(self, b, word):
        if fake.value(self, "rpl_mode") != 1:
            return super()._start(b, word)
        replay = self._replay_frames()
        if replay is None:
            return None
        self.frames, seed = fake.value(self, "krn_frames"), fake.value(self, "src_seed")
        noise = source.Noise(self.profile, seed, self.sigma[0], self.sigma[1], self.frames)
        if self.table_length != len(noise.table) - 1 or self.table != list(noise.table[:-1]):
            raise AssertionError("ReplayResetCard: the table written is not the sigma's")
        injected, truth = inject.inject(self.profile, iter(replay), self.schedule, self.frames)
        self.learner = self.learner_class(self.blob, truth, self.update_frames, self.count_bits, self.epoch)
        self.stream = iter(injected)
        self.started, self.done, self.out = True, False, bytearray()
        self.runs += 1
        return None

    def _status(self, b):
        if not self.started and self.words.get(_at("krn_refusal"), 0):
            return 1 << KRN["refused"]
        return super()._status(b)


def argv_for(cases_dir, r, out, data_dir, polls=1000000, script=None):
    """host.run_case's arguments for one run of an E2K order file (`hw.e2k.e2k.read_order`'s dict), as
    hw/e2k/box_e2k.sh gives them: every run replays its case's list; a learn run adds the script."""
    case_dir = os.path.join(cases_dir, r["case"])
    with open(os.path.join(case_dir, "piece.json"), encoding="utf-8") as f:
        piece = json.load(f)
    argv = ["--xclbin", "stand-in", "--shim", "stand-in", "--blob", os.path.join(cases_dir, r["blob"]),
            "--epoch", str(r["epoch"]), "--table", os.path.join(cases_dir, "table.json"),
            "--seed", str(piece["seed"]), "--frames", str(piece["frames"]),
            "--schedule", os.path.join(case_dir, "schedule.json"), "--replay", os.path.join(case_dir, "replay.json"),
            "--recordings", data_dir, "--out", out, "--polls", str(polls)]
    if r["kind"] == "learn":
        argv += ["--learn", script or os.path.join(cases_dir, r["script"]),
                 "--count-bits", str(piece["count_bits"]), "--update-frames", str(piece["update_frames"])]
    return argv


def run(cases_dir, r, out, data_dir, stride=37, learner_class=ML.Learner, polls=1000000, base_read=False, argv=None):
    """One run through run_piece and host.run_case, the card a ReplayResetCard for a learn run and E3C's ReplayCard for
    a host-loaded one. Writes `out` (records.bin, report.json, trace.json) and `out`.log. Returns run_case's exit
    code."""
    case_dir = os.path.join(cases_dir, r["case"])
    with open(os.path.join(case_dir, "piece.json"), encoding="utf-8") as f:
        piece = json.load(f)
    if r["kind"] != "learn":
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            code = E3S.run(cases_dir, r, out, data_dir, tuple(piece["sigma"]), base_read=base_read, polls=polls)
        with open(out.rstrip("/\\") + ".log", "w", encoding="utf-8", newline="\n") as f:
            f.write(said.getvalue())
        return code
    with open(os.path.join(case_dir, "schedule.json"), encoding="utf-8") as f:
        schedule = json.load(f)
    with open(os.path.join(cases_dir, r["blob"]), "rb") as f:
        blob = f.read()
    card = ReplayResetCard(piece["profile"], blob, piece["sigma"], schedule, stride=stride,
                           count_bits=piece["count_bits"], update_frames=piece["update_frames"],
                           learner_class=learner_class, base_read=base_read)
    return _with_backend(card, argv if argv is not None else argv_for(cases_dir, r, out, data_dir, polls), out)


def box_run(cases_dir, data_dir, runs_dir, r, form, **kw):
    """One run as hw/e2k/box_e2k.sh makes it: run_case through run_piece into the run's folder and log, coreutils'
    hash of records.bin stood in by hashlib, keep.py, and in the full form a host-loaded run's records.bin and
    trace.json removed after IDENTICAL (a learner run keeps both). Returns (run_case's exit code, keep's)."""
    out = os.path.join(runs_dir, r["name"])
    code = run(cases_dir, r, out, data_dir, **kw)
    path = os.path.join(out, "records.bin")
    if os.path.exists(path):
        with open(path, "rb") as f:
            whole = hashlib.sha256(f.read()).hexdigest()
        with open(os.path.join(out, "records.sha256"), "w", encoding="utf-8", newline="\n") as f:
            f.write("%s  records.bin\n" % whole)
    with contextlib.redirect_stdout(io.StringIO()):
        kept = keep.main([out, out + ".log", os.path.join(cases_dir, r["case"]),
                          os.path.join(cases_dir, "expect", r["name"] + ".json")])
    if form == "full" and kept == 0 and r["kind"] != "learn":
        for name in ("records.bin", "trace.json"):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    return code, kept
