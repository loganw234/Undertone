"""The first size's stand-ins for the s24x3 card day: the card each of the day's runs meets on the desktop, and a card
for its raw shapes. Round 9, parcel S24C; docs/host/s24c.md.

THE DAY'S RUNS go through the box's own path, `hw/e0c/run_piece.py` and `host.run_case`, unchanged, with
run_case's backend replaced by the stand-in of the run's kind, each imported and not changed:
  first    `hw.e1c.standin.CardModel`: the model's noise, the truth records written, a swap while the run goes;
  replay   `hw.e3c.standin.ReplayCard`: the frames read from the replay buffer the library filled;
  lrnc     `hw.lrnc.standin.LearnerCard`: the model's learner under the library's lrn_ writes, at the index each lands.
`card_for(folder, case_dir)` makes the one a case asks for, as `hw/e1c/standin.py`, `hw/e3c/standin.py` and
`hw/lrnc/standin.py` make them for their own days.

THE RAW SHAPES (`ShapesCard`) are host.fake.Registers with the identity of a build of the caps it is handed, the
learner's two caps, and a `configure` that latches in the core's refusal register the name the definition gives a
shape past a capability: PROFILE_UNKNOWN for sample bits or channels not the build's, then SHAPE_FILTERS,
SHAPE_TAPS, SHAPE_POOL, SHAPE_SHIFT, SHAPE_HIDDEN, SHAPE_HIDDEN_SHIFT and SHAPE_ROWS, each against its cap. krn_reset
clears it. It holds what `hw/s24c/shapes.py` does with the image's answers, and NOTHING about the core's own
`configure`: that is held in simulation (rtl/tb/bench_core_control.py) and on the card.

Desktop only: it imports the model.
"""
import json
import os

from spec import constants as C

from host import fake

from hw.e0c.kernel_model import _at
from hw.e1c.standin import CardModel
from hw.e3c.standin import ReplayCard
from hw.lrnc.standin import LearnerCard, read_case


def _read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


CAPS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "caps-s24x3.json")


def build_caps(path=CAPS_FILE):
    """The identity block's caps of the build the caps file names, as the stand-ins take them (host.fake's names,
    without the profile's two, which identity_words makes from the profile, and without the learner's two)."""
    caps = _read_json(path)["caps"]
    return dict((k, v) for k, v in caps.items()
                if not k.startswith("lrn_") and k not in ("cap_sample_bits", "cap_channels"))


def card_for(folder, case_dir, stride=None, caps=None):
    """The stand-in for one run of the case at <folder>/<case_dir>, by the case's kind, a build of the caps file's
    caps (`caps` over them)."""
    d = os.path.join(folder, case_dir)
    case = _read_json(os.path.join(d, "case.json"))
    built = dict(build_caps(), **(caps or {}))
    if case["kind"] == "lrnc":
        info, schedule, blobs = read_case(d)
        return LearnerCard(info["profile"], blobs[info["blob"]], info["sigma"], schedule,
                           shadow_blobs=blobs.values(), stride=stride or 37, count_bits=info["count_bits"],
                           update_frames=info["update_frames"], **built)
    with open(os.path.join(d, "case.blob"), "rb") as f:
        blob = f.read()
    truth = len(_read_json(os.path.join(d, "schedule.json")))
    kw = dict(built, stride=stride or max(1, case["frames"] // 16), polls_running=truth // C.MAX_INJECT_PENDING + 3)
    if case["kind"] == "replay":
        return ReplayCard(case["profile"], blob, tuple(case["sigma"]), **kw)
    swap = None
    if "swap_at" in case:
        with open(os.path.join(d, "swap.blob"), "rb") as f:
            swap = f.read()
    return CardModel(case["profile"], blob, tuple(case["sigma"]), swap, **kw)


class ShapesCard(fake.Registers):
    """See the module. `caps` are the capability registers' values (a caps file's "caps")."""

    BOUNDS = (("shape_filters", "cap_filters", "SHAPE_FILTERS"), ("shape_taps", "cap_taps", "SHAPE_TAPS"),
              ("shape_pool", "cap_pool", "SHAPE_POOL"), ("shape_score_shift", "cap_score_shift", "SHAPE_SHIFT"),
              ("shape_hidden", "cap_hidden", "SHAPE_HIDDEN"),
              ("shape_hidden_shift", "cap_hidden_shift", "SHAPE_HIDDEN_SHIFT"))

    def __init__(self, profile, caps):
        ident = dict((k, v) for k, v in caps.items() if not k.startswith("lrn_"))
        for name in ("cap_sample_bits", "cap_channels"):
            ident.pop(name, None)
        words = fake.identity_words(profile, **ident)
        words.update(fake.learner_words(**dict((k, v) for k, v in caps.items() if k.startswith("lrn_"))))
        super().__init__(words)
        self.caps = dict(caps)
        self.on_write[_at("configure")] = self._configure
        self.on_write[_at("krn_reset")] = self._reset

    def value(self, name):
        return fake.value(self, name)

    def refusal_of(self):
        """The name the definition gives the shape the registers hold, or None."""
        caps = self.caps
        if (self.value("shape_sample_bits"), self.value("shape_channels")) != (caps["cap_sample_bits"],
                                                                                caps["cap_channels"]):
            return "PROFILE_UNKNOWN"
        filters = self.value("shape_filters")
        for reg, cap, name in self.BOUNDS:
            if self.value(reg) > caps[cap]:
                return name
        masks = range(min(filters, C.REGISTERS["shape_masks"][2]))
        rows = sum(bin(self.words.get(_at("shape_masks", k), 0)).count("1") for k in masks)
        if rows > caps["cap_rows"]:
            return "SHAPE_ROWS"
        return None

    def _configure(self, b, word):
        self.words[_at("configure")] = word
        name = self.refusal_of()
        self.words[_at("refusal")] = 0 if name is None else C.REFUSAL_CODES[name]

    def _reset(self, b, word):
        for name in ("src_refusal", "inj_refusal", "refusal", "krn_refusal"):
            self.words[_at(name)] = 0
