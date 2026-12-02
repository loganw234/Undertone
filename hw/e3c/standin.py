"""The first size's stand-in for the card on E3C's runs: E1C's CardModel taught round 8's replay.

`ReplayCard(profile, blob, sigma, base_read=False)` is `hw.e1c.standin.CardModel`, imported, with the kernel's replay
rows as RTL-R's ruled design has them (the lead's ruling, 2026-12-02 08:28):
  - AT krn_START with rpl_mode 1, in the fabric's order: rpl_buffer not a multiple of a slot, REPLAY_ALIGN; rpl_size
    short of (rpl_first + krn_frames) frames rounded up to a slot, REPLAY_SIZE; the replay buffer and the records buffer
    sharing a byte, REPLAY_OVERLAP. Each is latched in krn_refusal and nothing starts; krn_status then says refused.
    Otherwise the run's frames are the buffer's, frame i the buffer's frame rpl_first + i, read from the bytes at
    rpl_buffer in the stand-in's memory as the model lays a payload out; the run's records are the model's injector and
    core on those frames (`model.inject.inject`, `model.detector.Core`) with the truth records written.
  - krn_RESET clears every replay row (the ruling's A8), as it clears the refusals.
  - rpl_late reads 0: the stand-in has no clock to be late against.
With rpl_mode 0 it is CardModel exactly: the model's noise. `base_read=True` is the guard's control: a card that reads
the frames from the replay buffer's first byte, the guard, in place of rpl_buffer's address. `refuse=<name>` latches
that name at every replay start, for a test of how the library raises a refusal it did not see coming.

It is NOT a kernel and models no block: no AXI, no HBM bank, no queue, no MEMORY_READ, no memory late. It holds what
the host library, run_case, keep and the judge do with a replay the model ran. Desktop only: it imports the model.
"""
import contextlib
import hashlib
import io
import json
import os

from spec import constants as C
from model import inject
from model.detector import Core

from host import fake, library, run_case

from hw.e0c import run_piece
from hw.e0c.kernel_model import _at
from hw.e1c.standin import CardModel
from hw.e3c import keep

REPLAY_ROWS = ("rpl_mode", "rpl_buffer", "rpl_size", "rpl_first", "rpl_late")


def payload_frames(profile, data):
    """The frames of a payload's bytes, as model.source lays a recording's payload out: frame by frame, channel by
    channel, each sample two's complement, little-endian, in its bits rounded up to whole bytes."""
    prof = C.PROFILES[profile]
    size, channels = (prof["sample_bits"] + 7) // 8, prof["channels"]
    step = size * channels
    return [tuple(int.from_bytes(data[at + c * size:at + (c + 1) * size], "little", signed=True) for c in range(channels))
            for at in range(0, len(data) - len(data) % step, step)]


class ReplayCard(CardModel):
    """See the module."""

    def __init__(self, profile, blob, sigma, base_read=False, refuse=None, **kw):
        self.base_read, self.refuse = base_read, refuse
        super().__init__(profile, blob, sigma, **kw)
        self.on_read[_at("krn_status")] = self._status

    def _clear(self):
        super()._clear()
        self.replay = None

    def _reset(self, b, word):
        super()._reset(b, word)
        for name in REPLAY_ROWS:
            self.words.update(fake.value_words(name, 0))

    def _refuse(self, name):
        self.words[_at("krn_refusal")] = C.REFUSAL_CODES[name]

    def _start(self, b, word):
        self.replay = None
        if fake.value(self, "rpl_mode") == 1:
            base, size, first = (fake.value(self, n) for n in ("rpl_buffer", "rpl_size", "rpl_first"))
            frames, records, records_size = (fake.value(self, n) for n in ("krn_frames", "krn_buffer", "krn_size"))
            fb = (C.PROFILES[self.profile]["sample_bits"] + 7) // 8 * C.PROFILES[self.profile]["channels"]
            slot = library.SLOT
            if self.refuse is not None:
                return self._refuse(self.refuse)
            if base % slot:
                return self._refuse("REPLAY_ALIGN")
            if -(-((first + frames) * fb) // slot) * slot > size or base + size > 1 << 64:
                return self._refuse("REPLAY_SIZE")
            if base < records + records_size and records < base + size:
                return self._refuse("REPLAY_OVERLAP")
            handle = [h for h, at in self.addresses.items() if at <= base < at + len(self.memory[h])][0]
            at = 0 if self.base_read else base - self.addresses[handle]
            data = bytes(self.memory[handle][at + first * fb:at + (first + frames) * fb])
            self.replay = payload_frames(self.profile, data)
        super()._start(b, word)

    def _fill(self):
        if self.replay is None:
            return super()._fill()
        injected, _truth = inject.inject(self.profile, iter(self.replay), self.truth, self.frames)
        core = Core(self.blob, self.epoch)
        pad = bytes(library.SLOT - library.RECORD_BYTES)
        out = bytearray()
        for frame in injected:
            r = core.step(frame)
            out += library.SLOT_FORMAT.pack(*[r[name] for name, _b, _s in library.SCORE], pad)
        self.memory[self.handle][self.base_at:self.base_at + len(out)] = out

    def _status(self, b):
        if self.left is None and self.words.get(_at("krn_refusal"), 0):
            return 1 << C.REGISTER_BITS["krn_status"]["refused"]
        return super()._status(b)


def box_run(folder, data_dir, runs, r, form, sigma):
    """One run as hw/e3c/box_e3.sh makes it, the card a ReplayCard: run_piece's output into the run's log, coreutils'
    hash of records.bin stood in by hashlib, keep.py, and records.bin and trace.json removed after IDENTICAL in the full
    form. Returns (run_case's exit code, keep's)."""
    out = os.path.join(runs, r["name"])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = run(folder, r, out, data_dir, sigma)
    log = os.path.join(runs, r["name"] + ".log")
    with open(log, "w", encoding="utf-8", newline="\n") as f:
        f.write(buf.getvalue())
    path = os.path.join(out, "records.bin")
    if os.path.exists(path):
        with open(path, "rb") as f:
            whole = hashlib.sha256(f.read()).hexdigest()
        with open(os.path.join(out, "records.sha256"), "w", encoding="utf-8", newline="\n") as f:
            f.write("%s  records.bin\n" % whole)
    with contextlib.redirect_stdout(io.StringIO()):
        kept = keep.main([out, log, os.path.join(folder, r["case"]), os.path.join(folder, "expect", r["name"] + ".json")])
    if form == "full" and kept == 0:
        for name in ("records.bin", "trace.json"):
            if os.path.exists(os.path.join(out, name)):
                os.remove(os.path.join(out, name))
    return code, kept


def run(folder, r, out, data_dir, sigma, blob=None, epoch=None, base_read=False, refuse=None, polls=100, extra=()):
    """One run of an E3C order file (`r`, as `hw.e3c.e3c.read_order` gives it) through the box's path,
    `hw/e0c/run_piece.py` and `host.run_case`, unchanged, with its replay list, the card a ReplayCard: run_case's exit
    code. `blob`, `epoch` and `base_read` are what a test changes; `extra` is more of run_case's arguments."""
    case = os.path.join(folder, r["case"])
    with open(os.path.join(case, "piece.json"), encoding="utf-8") as f:
        info = json.load(f)
    blob_path = os.path.join(folder, blob or r["blob"])
    argv = ["--xclbin", "stand-in", "--shim", "stand-in", "--blob", blob_path,
            "--epoch", str(r["epoch"] if epoch is None else epoch), "--table", os.path.join(folder, "table.json"),
            "--seed", str(info["seed"]), "--frames", str(info["frames"]),
            "--schedule", os.path.join(case, "schedule.json"), "--replay", os.path.join(case, "replay.json"),
            "--recordings", data_dir, "--out", out, "--polls", str(polls)] + list(extra)
    with open(blob_path, "rb") as f:
        kernel_blob = f.read()
    running = info["truth"] // C.MAX_INJECT_PENDING + 3     # status reads that say running: every record fed
    made = []

    def backend(*_a, **_kw):
        card = ReplayCard(info["profile"], kernel_blob, sigma, base_read=base_read, refuse=refuse,
                          stride=max(1, info["frames"] // 16), polls_running=running)
        made.append(card)
        return card

    kept = run_case.Backend
    run_case.Backend = backend
    run.made = made                  # every backend this call makes; none when run_case stops before it opens one
    try:
        return run_piece.main(argv)
    finally:
        run_case.Backend = kept
