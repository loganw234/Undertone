"""The learner's order on the card's side, bound to no experiment (round 10, parcel EW; docs/host/ew.md, "The order's
code for other stages"): a script with the order first, the model's run of a script, and the stand-in cards that
answer the order's two rows.

Nothing here imports an experiment: every function takes its plan, its stream, its script and its expectations as
arguments, so another stage's card code (E3W's, the coordinator's word of 2026-12-10) imports it without taking EW's
E1W or E2W with it. EW's own experiment-bound code is hw/ew/ew.py, which imports this.

  with_order(script, windows, order, orders=None)   the script and its windows with ("order", order) first, at 0,
                                                    its window [0, the end of the first update's window]
  order_line(name, ops)                             a run's report: the order taken, its write before the update's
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
    """A script and its windows with ("order", `order`) first, placed at next index 0. Its window is [0, the first
    update's window's end]. The order an update whitens by is the one in force at its naming (`learner.order`), and
    nothing else the learner does reads it, so any index at which the write lands before the first update's gives
    the model's records. The host makes the script's operations in order, so the order's write precedes the
    update's (`order_line` holds it on a run's report), and the update's lands inside its own window.

    The window is NOT [0, the first update's placement]. EW's first form of this function had that, [0, 0] in each of
    EW's four layouts, whose first update is placed at 0. A card never meets it: host.run_case makes every learner
    operation after krn_start. On round 9's E2K card day an operation placed at 0 landed at next index 471 to 891.
    On the stand-in it lands at its stride, 37 by default (E3W's reading, the coordinator's message of 2026-12-10;
    `tests/test_ew_card.py` holds the windows against both).

    CASE_SET for an order that is not an int of `orders` (0 to the definition's LEARN_ORDER_MAX when None), or a
    script with no update."""
    orders = tuple(range(C.LEARN_ORDER_MAX + 1)) if orders is None else tuple(orders)
    if type(order) is not int or order not in orders:
        raise E2KRefusal("CASE_SET", "an order of %r: the run takes %s" % (order, " or ".join(map(str, orders))))
    first = next((k for k, op in enumerate(script) if op["op"] == "update"), None)
    if first is None:
        raise E2KRefusal("CASE_SET", "a script with no update: the order's window ends with the first update's")
    return [{"op": "order", "arg": order, "after": 0}] + [dict(op) for op in script], \
        [[0, windows[first][1]]] + [list(w) for w in windows]


def order_line(name, ops):
    """(line, the line again when it fails, else None) on a run's report's operations (`report["learner"]["ops"]`,
    host.run_case's): operation 0 is the order, taken, and its write landed no later than the first update's, its
    next_index_after at most that update's next_index_before. Every operation's bracket against its window, and the
    order's outcome against the model's, are E2C's `ops_lines`; this is the one condition they do not state."""
    if not isinstance(ops, list) or not ops or not isinstance(ops[0], dict) or ops[0].get("op") != "order":
        line = "%s: the learner's first operation in report.json is %r, not the order" % (
            name, ops[0] if isinstance(ops, list) and ops else None)
        return line, line
    first = next((o for o in ops[1:] if isinstance(o, dict) and o.get("op") == "update"), None)
    after = ops[0].get("next_index_after")
    before = None if first is None else first.get("next_index_before")
    if ops[0].get("outcome") is not None or type(after) is not int or type(before) is not int or after > before:
        line = "%s: the order(%r), %s, landed by next index %r; the first update's write began at %r: NOT before " \
               "its naming" % (name, ops[0].get("arg"), ops[0].get("outcome") or "taken", after, before)
        return line, line
    return ("%s: the order(%r) landed by next index %d, the first update's write began at %d: the order in force at "
            "its naming" % (name, ops[0]["arg"], after, before)), None


def order_registers_line(name, exp, report):
    """(line, the line again when it fails, else None): the order's two rows at the end of a run, lrn_order and
    lrn_cap_order as `lrn_registers` read them (`report["learner"]["end"]`, a case run with `--order-max`), against
    the model's (`exp["end"]`, the learner's `order_in_force` and `order_max`). E2C's `registers_lines` reads neither."""
    end = (report.get("learner") or {}).get("end")
    want = exp["end"]
    have = [None if not isinstance(end, dict) else end.get(k, "missing") for k in ("lrn_order", "lrn_cap_order")]
    mine = [want["lrn_order"], want["lrn_cap_order"]]
    if have != mine:
        line = "%s the order's rows at the end: lrn_order %r, lrn_cap_order %r where the model's are %d and %d: NOT " \
               "the model's" % (name, have[0], have[1], mine[0], mine[1])
        return line, line
    return "%s the order's rows at the end: lrn_order %d, lrn_cap_order %d, the model's" % (name, mine[0], mine[1]), None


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
