"""The learner's order on the card's side, bound to no experiment (round 10, parcel EW; docs/host/ew.md, "The order's
code for other stages"): a script with the order first, the model's run of a script, and the stand-in cards that
answer the order's two rows.

Nothing here imports an experiment: every function takes its plan, its stream, its script and its expectations as
arguments, so another stage's card code (E3W's, the coordinator's word of 2026-12-10) imports it without taking EW's
E1W or E2W with it. EW's own experiment-bound code is hw/ew/ew.py, which imports this.

  with_order(script, windows, order, orders=None)   the script and its windows with ("order", order) first, at 0
  model_script(script)                              a script as `model.run.learning` takes it
  learner_run(injected, truth, blob, script, update_frames, count_bits, sink, epoch=0, stop=None,
              learner_class=model.learner.Learner)  the model's learner run as the host's operations land
  OrderResetCard(...)    E2C's `ResetCard` (LRN-C's learner card with round 7's reset), the order's rows answered
  OrderReplayCard(...)   E2K's `ReplayResetCard` (the reset card with round 8's replay), the order's rows answered
  run_with(card, argv, out)   host.run_case through hw/e0c/run_piece.py with `card` in XRT's place (E2C's helper)

THE ORDER'S ROWS ON THE STAND-IN (`OrderCard`, the mixin both cards take first):
  - a write of lrn_order is the model learner's `order(word)` at its next index then, as the update's write is its
    `update`; a refusal (LEARN_ORDER) is latched in lrn_refusal, as an update's is; each lands in `landed` as
    (next index, "order", word, the name latched or None). A write before krn_start is an AssertionError, the card's
    own check: host.run_case makes every learner operation after the start;
  - lrn_order reads the order in force (`order_in_force`), 0 before krn_start and after krn_reset, as the definition
    has it; the learner's own reset leaves it;
  - lrn_cap_order reads `host.fake.learner_words`'s, the definition's LEARN_ORDER_MAX;
  - an unmade update latches its own name (`updates[i]["name"]`, QUANTISE_INPUT or WHITEN_LAW) at its finish, where
    LRN-C's card latches QUANTISE_INPUT for any.
WHAT IT DOES NOT MODEL, beyond its two cards' limits (docs/host/lrn-c.md, docs/model/e2k.md): a write of lrn_order
before krn_start (the register would hold it into the run; here it is refused by the card's own check), and any
timing of the order's latch in the fabric: the write lands at once, at the next index the host's write reaches.

Desktop only: it imports the model.
"""
from spec import constants as C
from model import learner as ML
from model.refusal import Refusal

from hw.e0c.kernel_model import _at
from hw.e2c.standin import ResetCard, _with_backend
from hw.e2k.errors import E2KRefusal
from hw.e2k.standin import ReplayResetCard


# ------------------------------------------------------------------ the script with the order

def with_order(script, windows, order, orders=None):
    """A script and its windows with ("order", `order`) first. Its window is [0, the first update's placement]: the
    order an update whitens by is the one in force at its naming, so the write lands before the first naming, and in
    the host's order before it at the same index. CASE_SET for an order that is not an int of `orders` (0 to the
    definition's LEARN_ORDER_MAX when None), or a script with no update."""
    orders = tuple(range(C.LEARN_ORDER_MAX + 1)) if orders is None else tuple(orders)
    if type(order) is not int or order not in orders:
        raise E2KRefusal("CASE_SET", "an order of %r: the run takes %s" % (order, " or ".join(map(str, orders))))
    first = next((op["after"] for op in script if op["op"] == "update"), None)
    if first is None:
        raise E2KRefusal("CASE_SET", "a script with no update: the order's window ends at the first update")
    return [{"op": "order", "arg": order, "after": 0}] + [dict(op) for op in script], \
        [[0, first]] + [list(w) for w in windows]


def model_script(script):
    """A layout's script as `model.run.learning` takes it: {next index: [(op, arg), ...]} in the host's order."""
    out = {}
    for op in script:
        out.setdefault(op["after"], []).append((op["op"], op["arg"]))
    return out


# ------------------------------------------------------------------ the model's run of a script

def learner_run(injected, truth, blob, script, update_frames, count_bits, sink, epoch=0, stop=None,
                learner_class=ML.Learner):
    """E2K's `learner_run` (hw/e2k/e2k.py) with the learner's order: operation k made when the learner's next index is
    script[k]["after"]; ("order", p) made by `learner.order`; an operation that lands on a latched name not made and
    given it; each record handed to `sink`. The latch is an unmade update's own name (`updates[i]["name"]`,
    QUANTISE_INPUT or WHITEN_LAW); a learner whose updates carry no name is v1.0's, whose one unmade update is
    QUANTISE_INPUT. With `stop`, the run ends when the next index reaches it. Returns {"learner", "outcomes",
    "latch"}. CASE_SET for an operation the learner does not make; SCRIPT_WINDOW for one the stream never reached."""
    learner = learner_class(blob, truth, update_frames, count_bits, epoch)
    do = {"update": learner.update, "commit": learner.commit, "reset": learner.reset}
    if hasattr(learner, "order"):
        do["order"] = learner.order
    outcomes, latch, state, k = [], [], {"seen": 0}, 0
    stream = iter(injected)

    def finishes():
        while state["seen"] < len(learner.updates) and learner.updates[state["seen"]]["outcome"] is not None:
            u = learner.updates[state["seen"]]
            if u["outcome"] == "unmade":
                latch.append(u.get("name") or "QUANTISE_INPUT")
            state["seen"] += 1

    while True:
        index = learner.next_index
        if stop is not None and index >= stop:
            break
        finishes()
        while k < len(script) and script[k]["after"] == index:
            op = script[k]
            if op["op"] not in do:
                raise E2KRefusal("CASE_SET", "operation %d is %r, which this learner does not make" % (k, op["op"]))
            if latch:
                outcomes.append(latch[0])
            else:
                try:
                    do[op["op"]](op["arg"])
                    outcomes.append(None)
                except Refusal as e:
                    outcomes.append(e.name)
                finishes()
            k += 1
        try:
            frame = next(stream)
        except StopIteration:
            break
        sink(learner.step(frame))
    if stop is None and k != len(script):
        raise E2KRefusal("SCRIPT_WINDOW", "operation %d is placed at %d, which the stream never reached"
                         % (k, script[k]["after"]))
    return {"learner": learner, "outcomes": outcomes, "latch": latch}


# ------------------------------------------------------------------ the stand-in cards

class OrderCard:
    """The order's rows over the model's learner; see the module. Taken first, before a learner card: its `__init__`
    adds the hooks once the card is made, and its `_finishes` latches an unmade update's own name."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.on_write[_at("lrn_order")] = self._order
        self.on_read[_at("lrn_order")] = self._order_in_force

    def _order(self, b, word):
        self._store(_at("lrn_order"), word)
        if self.learner is None:
            raise AssertionError("%s: an order written before krn_start" % type(self).__name__)
        n, name = self.learner.next_index, None
        try:
            self.learner.order(word)
        except Refusal as e:
            name = e.name
            self.latch.append(name)
        self.landed.append((n, "order", word, name))
        self._finishes()

    def _order_in_force(self, b):
        return 0 if self.learner is None else self.learner.order_in_force

    def _finishes(self):
        updates = self.learner.updates
        while self.seen < len(updates) and updates[self.seen]["outcome"] is not None:
            if updates[self.seen]["outcome"] == "unmade":
                self.latch.append(updates[self.seen].get("name") or "QUANTISE_INPUT")
            self.seen += 1


class OrderResetCard(OrderCard, ResetCard):
    """E2C's `ResetCard` with the order's rows: a run of noise (E1W's)."""


class OrderReplayCard(OrderCard, ReplayResetCard):
    """E2K's `ReplayResetCard` with the order's rows: a run of replayed frames (E2W's; E3W's)."""


def run_with(card, argv, out):
    """host.run_case through hw/e0c/run_piece.py with `card` in place of XRT's backend; `out`.log is its stdout, as the
    box's (E2C's helper). `argv` is run_case's, as the stage's box script gives it: with `--order-max` for a case that
    reads the order's rows. Returns run_case's exit code."""
    return _with_backend(card, argv, out)
