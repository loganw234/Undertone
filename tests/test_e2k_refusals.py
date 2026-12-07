"""E2K: every refusal of hw/e2k/e2k.py, each place alone, and each clause of its condition taken out (the lead's
message after 10:36, ledgered at 10:38; STW's cba8628 and S24C's C13 the pattern).

THE PLACES. hw/e2k/e2k.py raises E2KRefusal at 32 places under nine names, so a name alone does not say which place
refused. PLACES keys each place by a piece of the text of the detail it prints. A test reads e2k.py's own syntax tree
and holds four things: every `raise E2KRefusal` ends the body of an `if` whose body holds no other raise, `if` or
`return` (one, PIECE_READS's "the first at odds", works its detail's index first); every place is one key's and every key
one place's; each place carries the name the table gives it; and CLAUSES has one row for each term of each place's
condition (one row for a plain condition, one for each term of an `or` or an `and`).

EACH ALONE. Each row of CLAUSES has a case, on a small short form: E2C's small plan with E2K's colour and recordings of
512 frames, through `cases` and `expect`. The tree's e2k.py refuses the case with its place's name, and the detail holds
the text the row expects, worked from the case. The row's own term is true, and no place before it refuses.

EACH CLAUSE TAKEN OUT. For each row, e2k.py is copied into tmp_path with that one term of that one condition made False,
so that it no longer sees its fault. The copy differs from the tree's (both as `ast.unparse` writes them) in that line.
The copy is run as a module of its own, its `__file__` the tree's so that its paths are, and is given the same case. It
does not refuse the case at that place, and what it does instead is the row's `then`, asserted:
  returns         the case passes unrefused: the clause is the only thing between the fault and a result;
  raises X        the case fails another way, X not a refusal: the clause turns a crash into a refusal by name;
  refused at K    another place, keyed K, refuses it by its own detail: the fault has a second guard further on.
ONE ROW IS THE OTHER WAY ROUND: SCRIPT_WINDOW's term `stop is None` is the scope of its place (a run that `remake`
stops early is not judged by it). Its case is a stopped run: the tree returns, and the copy, the term made True,
refuses it at that place.

SHIMS. Three places guard against a fault that the experiment's own inputs do not make, and each is reached by one
function of the module shimmed, in the tree's module and in the copy alike:
  RUN_LENGTH, "records of"            the model's injector one frame short (it refuses a short stream itself,
                                      STREAM_LENGTH, so no input makes it);
  PIECE_SET, "replayed"               the replay dropping the last hash it saw (it refuses another hash itself,
                                      REPLAY_HASH);
  PIECE_READS, "is not exact for the" the statistics' exactness answering no.
The six places of `expect` are given the learner's case as the fixture ran it (`case_run` answering with that run, its
summary changed for the two SCRIPT_WINDOW rows), the order cut to the learner's run and the premise left out, so that
none runs the learner again; the other four are reached by a fault in the copied case folder. `short`'s place is given
`write_recordings` answering an empty listing, and the copy's `software_part` raises Reached: the copy has passed the
place there, before the software part is measured.

WHAT IT CANNOT SEE: a refusal raised other than as `raise E2KRefusal(...)` at the end of an `if`'s body; a fault that
meets no place; a term taken out by any other edit than False (True would refuse more, and is seen only by the cases of
the places that must pass); a case of a row that no longer reaches its place because an earlier change moved it (the
row then fails, by its detail, and is to be read again); whether each place's case is the only input it refuses.
"""
import ast
import contextlib
import copy as copymod
import io
import itertools
import os
import shutil
import types

import pytest

from model import inject as MI

import test_e2c_support as S2
import test_e2k_drift as D

from hw.e0c import pieces as P0
from hw.e2k import e2k
from hw.e2k.errors import E2KRefusal

SOURCE = e2k.__file__
CHANGED = ("s-whitened", "s-changed")


def small_plan():
    return D.make_plan("small", 4, 96, 8, D.SHORT_SEED, held_block=512, delay=384, guard=32)


@pytest.fixture(scope="module", autouse=True)
def floor():
    with S2.floor():
        yield


@pytest.fixture(scope="module")
def day(tmp_path_factory):
    """The small short form through `cases` and `expect`; the learner's case run once, and the continuous stream."""
    folder = str(tmp_path_factory.mktemp("e2k-refusals"))
    p = small_plan()
    data = os.path.join(folder, "data")
    os.makedirs(data, exist_ok=True)
    listing = D.small_listing(data, p)
    part = D.evaluate(p, D.measure(p, data, listing, committed=D.E2.own_digest(p, D.schedule_for(p))))
    lay = e2k.layout(p, "short", listing)
    cases = os.path.join(folder, "cases")
    e2k.cases(cases, lay, data, part)
    with contextlib.redirect_stdout(io.StringIO()):
        e2k.expect(cases, "short", data)
    order = e2k.read_order(cases, "short")
    for r in order:
        r["model"] = e2k.model_of(r)
    learn = [r for r in order if r["kind"] == "learn"]
    kept, summary, seen = e2k.case_run(cases, lay, data, learn[0]["case"], learn, CHANGED)
    for k in kept.values():
        k.done()
    return {"p": p, "data": data, "listing": listing, "part": part, "lay": lay, "cases": cases, "order": order,
            "learner": (kept, summary, seen), "stream": e2k.continuous(lay, data),
            "info": e2k.read_json(os.path.join(cases, "cases.json"))["forms"]["short"]}


@pytest.fixture
def env(day, tmp_path):
    """The day with its cases and recordings copied for one test, for a fault planted in them."""
    out = dict(day, tmp=str(tmp_path))
    for name in ("cases", "data"):
        out[name] = str(tmp_path / name)
        shutil.copytree(day[name], out[name])
    return out


# ------------------------------------------------------------------ the cases' helpers

def held0(env):
    return e2k.pieces_of(env["lay"])[1][0]


def next_start(env):
    return min(e["first"] for e in env["listing"] if e["first"] > env["lay"]["H"])


def row(env, name):
    return dict([r for r in env["order"] if r["name"] == name][0])


def first_held_pulse(env):
    return [r for r in env["lay"]["schedule"] if r["index"] >= env["lay"]["H"]][0]


def replay0(env):
    pc = held0(env)
    return pc, e2k.replay_of(env["lay"], pc)


def by_file(env):
    return dict((e["file"], e) for e in env["listing"])


def cases_json(env, change):
    path = os.path.join(env["cases"], "cases.json")
    got = e2k.read_json(path)
    change(got, got["forms"]["short"])
    e2k.write_json(path, got)
    return path


def expect_learner(m, env, mp, summary_change=None):
    """`expect` on the copy's cases, the learner's case answered by the fixture's run (its summary changed by
    `summary_change`), the order cut to the learner's run and the premise left out."""
    kept, summary, seen = env["learner"]

    def case_run(folder, lay, data, case, runs, whole=(), train=None):
        s = copymod.deepcopy(summary)
        if summary_change is not None:
            summary_change(s)
        return kept, s, list(seen)
    mp.setattr(m, "case_run", case_run)
    mp.setattr(m, "read_order", lambda folder, form: [row(env, "s-learner")])
    mp.setattr(m, "premise", lambda *a, **kw: None)
    return m.expect(env["cases"], "short", env["data"], out=lambda x: None)


def premise(m, env, mp, order=None):
    mp.setattr(m, "continuous", lambda lay, data: env["stream"])
    order = [dict(r) for r in env["order"]] if order is None else order
    return m.premise(env["cases"], env["lay"], env["data"], order, out=lambda x: None)


def learner_alone(m, env, stop=None):
    script = [dict(e2k.read_json(os.path.join(env["cases"], "script-short.json"))[0], after=5)]
    blob = e2k.read_bytes(os.path.join(env["cases"], "frozen.blob"))
    return m.learner_run([], (), blob, script, env["p"]["update_frames"], D.COUNT_BITS, lambda rec: None, stop=stop)


class Reached(Exception):
    """The copy of `short` has passed its place and reached `software_part`."""


# ------------------------------------------------------------------ each case: (a call on a module, the detail's text)

def c_no_form(env, mp):
    return (lambda m: m.layout(env["p"], "medium", env["listing"])), "there is no form 'medium': short or full"


def c_no_bound(env, mp):
    return ((lambda m: m.pieces_of(dict(env["lay"], bounds=[]))),
            "the cut's first bound is [], not H = %d" % env["lay"]["H"])


def c_first_bound(env, mp):
    x = next_start(env)
    return ((lambda m: m.pieces_of(dict(env["lay"], bounds=[x]))),
            "the cut's first bound is [%d], not H = %d" % (x, env["lay"]["H"]))


def c_rise(env, mp):
    h = env["lay"]["H"]
    return ((lambda m: m.pieces_of(dict(env["lay"], bounds=[h, h]))),
            "a bound at %d and the next at %d: the bounds rise inside [H, L)" % (h, h))


def c_grid(env, mp):
    h = env["lay"]["H"]
    x = h + 65
    listing = env["listing"] + [{"file": "off.rec", "first": x, "frames": 1, "payload_sha256": "0" * 64}]
    return ((lambda m: m.pieces_of(dict(env["lay"], bounds=[h, x], listing=listing))),
            "a bound at %d is off the grid of 64 from H = %d" % (x, h))


def c_not_first(env, mp):
    x = next_start(env) + 64
    return ((lambda m: m.pieces_of(dict(env["lay"], bounds=[env["lay"]["H"], x]))),
            "a bound at %d is not a recording's first frame" % x)


def c_length(env, mp):
    return ((lambda m: m.pieces_of(env["lay"], most=1000)),
            "piece learner holds %d frames; one segment holds 1000 beside its replay" % env["lay"]["L"])


def c_pulse_before(env, mp):
    r, end = first_held_pulse(env), env["lay"]["L"]
    pc = e2k.Piece("cut", r["index"] + 1, end - r["index"] - 1)
    return ((lambda m: m.schedule_of(env["lay"], pc)),
            "the pulse at %d crosses piece cut's edge, [%d, %d)" % (r["index"], r["index"] + 1, end))


def c_pulse_after(env, mp):
    r = first_held_pulse(env)
    pc = e2k.Piece("cut", r["index"], 1)
    return ((lambda m: m.schedule_of(env["lay"], pc)),
            "the pulse at %d crosses piece cut's edge, [%d, %d)" % (r["index"], r["index"], r["index"] + 1))


def c_put_back(env, mp):
    learner, _held = e2k.pieces_of(env["lay"])
    n = len([r for r in env["lay"]["schedule"] if r["index"] >= env["lay"]["H"]])
    return ((lambda m: m.check_schedules(env["lay"], learner, [])),
            "the pieces' records put back are 0, not the form's %d" % n)


def c_list_frames(env, mp):
    pc, rep = replay0(env)
    bad = dict(rep, frames=pc.frames - 1)
    return ((lambda m: m.check_replay(env["lay"], pc, bad)),
            "piece p0: a replay list of %d frames and %d recordings; the piece is %d frames"
            % (pc.frames - 1, len(rep["recordings"]), pc.frames))


def c_list_empty(env, mp):
    pc = e2k.Piece("z", env["lay"]["H"], 0)
    return ((lambda m: m.check_replay(env["lay"], pc, {"frames": 0, "recordings": []})),
            "piece z: a replay list of 0 frames and 0 recordings; the piece is 0 frames")


def c_stranger(env, mp):
    pc, rep = replay0(env)
    recs = [dict(r) for r in rep["recordings"]]
    recs[2]["file"] = "nope.rec"
    return ((lambda m: m.check_replay(env["lay"], pc, dict(rep, recordings=recs))),
            "piece p0: recording 2, 'nope.rec', is not one of the listing's")


def c_other_payload(env, mp):
    pc, rep = replay0(env)
    recs = [dict(r) for r in rep["recordings"]]
    recs[2]["payload_sha256"] = "0" * 64
    return ((lambda m: m.check_replay(env["lay"], pc, dict(rep, recordings=recs))),
            "piece p0: recording 2, %r, is not one of the listing's" % recs[2]["file"])


def c_order(env, mp):
    pc, rep = replay0(env)
    recs = list(rep["recordings"])
    recs[1], recs[2] = recs[2], recs[1]
    f = by_file(env)
    return ((lambda m: m.check_replay(env["lay"], pc, dict(rep, recordings=recs))),
            "piece p0: recording 1, %s, starts at frame %d where the list has reached %d: a gap"
            % (recs[1]["file"], f[recs[1]["file"]]["first"], f[recs[2]["file"]]["first"]))


def c_short_end(env, mp):
    pc, rep = replay0(env)
    recs = rep["recordings"][:-1]
    end = pc.first + pc.frames
    return ((lambda m: m.check_replay(env["lay"], pc, dict(rep, recordings=recs))),
            "piece p0: its recordings end at frame %d, not at its end %d"
            % (end - by_file(env)[rep["recordings"][-1]["file"]]["frames"], end))


def order_file(env, text):
    folder = os.path.join(env["tmp"], "order")
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "order-short.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text + "\n")
    return folder


def c_seven_fields(env, mp):
    folder = order_file(env, "a b c 0 load x y")
    return ((lambda m: m.read_order(folder, "short")),
            "order-short.txt's line 'a b c 0 load x y' is not six fields, its fifth learn or load")


def c_kind(env, mp):
    folder = order_file(env, "a b c 0 keep x")
    return ((lambda m: m.read_order(folder, "short")),
            "order-short.txt's line 'a b c 0 keep x' is not six fields, its fifth learn or load")


def c_no_named(env, mp):
    return (lambda m: m.named_of({})), "the software part has no named entry"


def c_named_hash(env, mp):
    part = copymod.deepcopy(env["part"])
    D.find(part, D.MODEL, D.NAMED[D.MODEL])["blob_sha256"] = "0" * 64
    return (lambda m: m.named_of(part)), "the software part's named coefficients do not pack to its blob hash"


def part_moved(env, change):
    part = copymod.deepcopy(env["part"])
    change(part)
    target = os.path.join(env["tmp"], "out")
    return ((lambda m: m.cases(target, env["lay"], env["data"], part)),
            "the software part is not this layout's: its name, seed, length or recordings")


def c_part_name(env, mp):
    return part_moved(env, lambda part: part.__setitem__("name", "other"))


def c_part_seed(env, mp):
    return part_moved(env, lambda part: part.__setitem__("seed", part["seed"] + 1))


def c_part_length(env, mp):
    return part_moved(env, lambda part: part.__setitem__("length", part["length"] + 1))


def c_part_recordings(env, mp):
    return part_moved(env, lambda part: part["recordings"][0].__setitem__("payload_sha256", "0" * 64))


def c_definition(env, mp):
    target = os.path.join(env["tmp"], "out")
    path = os.path.join(target, "cases.json")
    e2k.write_json(path, {"forms": {}, "spec_sha256": "0" * 64})
    return ((lambda m: m.cases(target, env["lay"], env["data"], env["part"])),
            "%s holds cases of another definition" % path)


def c_folder_definition(env, mp):
    cases_json(env, lambda got, info: got.__setitem__("spec_sha256", "0" * 64))
    return ((lambda m: m.layout_of_folder(env["cases"], "short")),
            "%s holds no short form of this definition" % env["cases"])


def c_folder_form(env, mp):
    return ((lambda m: m.layout_of_folder(env["cases"], "full")),
            "%s holds no full form of this definition" % env["cases"])


def c_windows(env, mp):
    w = copymod.deepcopy(env["info"]["windows"])
    w[0][0] += 1
    cases_json(env, lambda got, info: info.__setitem__("windows", w))
    return (lambda m: m.layout_of_folder(env["cases"], "short")), "the cases' windows are not E2F's for this plan"


def c_stopped(env, mp):
    return (lambda m: learner_alone(m, env, stop=0)), "operation 0 is placed at 5, which the stream never reached"


def c_unreached(env, mp):
    return (lambda m: learner_alone(m, env)), "operation 0 is placed at 5, which the stream never reached"


def c_shared(env, mp):
    runs = [row(env, "s-learner"), dict(row(env, "s-frozen"), case="short/learner")]
    return ((lambda m: m.case_run(env["cases"], env["lay"], env["data"], "short/learner", runs)),
            "a learn run shares no case: ['s-learner', 's-frozen']")


def c_replayed(env, mp):
    def call(m):
        real = m.replayed

        def dropping(data, rep, seen):
            mine = []
            yield from real(data, rep, mine)
            seen.extend(mine[:-1])
        mp.setattr(m, "replayed", dropping)
        return m.case_run(env["cases"], env["lay"], env["data"], "short/p0", [row(env, "s-frozen")])
    return call, "case short/p0: the recordings replayed are not its list's"


def c_run_length(env, mp):
    frames = held0(env).frames

    class OneShort:
        """The model's injector, its stream one frame short of the piece."""
        @staticmethod
        def inject(prof, source_, sched, length):
            got, truth = MI.inject(prof, source_, sched, length)
            return itertools.islice(got, length - 1), truth

    def call(m):
        mp.setattr(m, "inject", OneShort)
        return m.case_run(env["cases"], env["lay"], env["data"], "short/p0", [row(env, "s-frozen")])
    return call, "case short/p0: %d records of %d frames" % (frames - 1, frames)


def c_outcome(env, mp):
    outcomes = list(env["learner"][1]["outcomes"])
    outcomes[3] = "SWAP_PENDING"

    def change(s):
        s["outcomes"][3] = "SWAP_PENDING"
    return ((lambda m: expect_learner(m, env, mp, change)),
            "s-learner: the model's outcomes at the canonical placements are %r" % (outcomes,))


def c_latched(env, mp):
    def change(s):
        s["end"]["lrn_refusal"] = "SWAP_PENDING"
    return ((lambda m: expect_learner(m, env, mp, change)),
            "s-learner: the model's outcomes at the canonical placements are %r" % (env["learner"][1]["outcomes"],))


def c_last_set(env, mp):
    cases_json(env, lambda got, info: info.__setitem__("named_sha256", "0" * 64))
    last = env["learner"][1]["updates"][-1]["blob_sha256"]
    return ((lambda m: expect_learner(m, env, mp)),
            "s-learner: the learner's last set is %s, not the software part's %s" % (last, "0" * 64))


def c_end_counts(env, mp):
    cases_json(env, lambda got, info: info.__setitem__("end_counts", None))
    return ((lambda m: expect_learner(m, env, mp)),
            "s-learner: the learner's counts at the end %r; by the window rules None"
            % (env["learner"][1]["end"]["counts"],))


def c_changed_same(env, mp):
    folder = os.path.join(env["cases"], "expect")
    shutil.copyfile(os.path.join(folder, "s-whitened.records"), os.path.join(folder, "s-changed.records"))
    return ((lambda m: expect_learner(m, env, mp)),
            "the model's s-changed run differs from its s-whitened run first at None, not at the changed sample's "
            "record %d" % env["info"]["changed"]["record"])


def c_changed_elsewhere(env, mp):
    at = env["info"]["changed"]["record"] + 1
    cases_json(env, lambda got, info: info["changed"].__setitem__("record", at))
    folder = os.path.join(env["cases"], "expect")
    got = e2k.first_difference(e2k.read_bytes(os.path.join(folder, "s-changed.records")),
                               e2k.read_bytes(os.path.join(folder, "s-whitened.records")))
    return ((lambda m: expect_learner(m, env, mp)),
            "the model's s-changed run differs from its s-whitened run first at %r, not at the changed sample's record "
            "%d" % (got, at))


def c_inexact(env, mp):
    def call(m):
        mp.setattr(m, "stat_matched", types.SimpleNamespace(scores_are_exact=lambda prof, coeffs: False))
        return premise(m, env, mp)
    return call, "the statistics' filter is not exact for the named set"


def c_two_runs(env, mp):
    order = [dict(r) for r in env["order"]] + [row(env, "s-frozen")]
    return (lambda m: premise(m, env, mp, order)), "frozen: two runs read stream index %d" % (env["lay"]["H"] + 63)


def c_at_odds(env, mp):
    path = os.path.join(env["cases"], "expect", "s-frozen.reads")
    raw = bytearray(e2k.read_bytes(path))
    fields = list(P0.RECORD.unpack_from(raw, 5 * P0.RECORD_BYTES))
    fields[3] += 1
    P0.RECORD.pack_into(raw, 5 * P0.RECORD_BYTES, *fields)
    e2k.write_bytes(path, bytes(raw))
    return ((lambda m: premise(m, env, mp)),
            "; the first at odds is stream index %d" % (env["lay"]["H"] + 63 + 64 * 5))


def c_record_order(env, mp):
    data = P0.RECORD.pack(63, 0, 0, 0) + P0.RECORD.pack(128, 0, 0, 0)
    return (lambda m: m.model_reads(data, 0)), "the read 1 carries index 128"


def c_listing(env, mp):
    mp.setattr(D, "write_recordings", lambda p, data: [])

    def call(m):
        def reached(*args, **kw):
            raise Reached()
        mp.setattr(m, "software_part", reached)
        return m.short(os.path.join(env["tmp"], "short"), out=lambda x: None)
    return call, "the short form's recordings written are not the committed listing"


# ------------------------------------------------------------------ the table

# key: a piece of the place's detail's text -> its refusal's name
PLACES = {
    "there is no form": "CASE_SET",
    "the cut's first bound": "PIECE_CUT",
    "the bounds rise": "PIECE_CUT",
    "is off the grid": "PIECE_CUT",
    "is not a recording's first frame": "PIECE_CUT",
    "one segment holds": "PIECE_LENGTH",
    "crosses piece": "PIECE_CUT",
    "records put back are": "PIECE_SET",
    "a replay list of": "PIECE_SET",
    "is not one of the listing's": "PIECE_SET",
    "where the list has reached": "PIECE_SET",
    "its recordings end at frame": "PIECE_SET",
    "is not six fields": "CASE_SET",
    "has no named entry": "NAMED_SET",
    "do not pack to its blob hash": "NAMED_SET",
    "is not this layout's": "CASE_SET",
    "holds cases of another definition": "CASE_SET",
    "form of this definition": "CASE_SET",
    "windows are not E2F's": "CASE_SET",
    "which the stream never reached": "SCRIPT_WINDOW",
    "a learn run shares no case": "CASE_SET",
    "the recordings replayed are not its list's": "PIECE_SET",
    "records of": "RUN_LENGTH",
    "outcomes at the canonical placements": "SCRIPT_WINDOW",
    "the learner's last set": "NAMED_SET",
    "by the window rules": "CASE_SET",
    "differs from its s-whitened run first": "CASE_SET",
    "is not exact for the": "PIECE_READS",
    "two runs read stream index": "PIECE_READS",
    "the first at odds": "PIECE_READS",
    "carries index": "RECORD_ORDER",
    "not the committed listing": "CASE_SET",
}

RETURNS = "returns"
INVERSE = "the other way round"

# (key, the term of its condition or None, the row's name, its case, what the copy without it does)
CLAUSES = [
    ("there is no form", None, "no-form", c_no_form, RETURNS),
    ("the cut's first bound", 0, "no-bound", c_no_bound, "raises IndexError"),
    ("the cut's first bound", 1, "first-bound", c_first_bound, RETURNS),
    ("the bounds rise", None, "rise", c_rise, RETURNS),
    ("is off the grid", None, "grid", c_grid, RETURNS),
    ("is not a recording's first frame", None, "not-first", c_not_first, RETURNS),
    ("one segment holds", None, "length", c_length, RETURNS),
    ("crosses piece", 0, "pulse-before", c_pulse_before, RETURNS),
    ("crosses piece", 1, "pulse-after", c_pulse_after, RETURNS),
    ("records put back are", None, "put-back", c_put_back, RETURNS),
    ("a replay list of", 0, "list-frames", c_list_frames, RETURNS),
    ("a replay list of", 1, "list-empty", c_list_empty, RETURNS),
    ("is not one of the listing's", 0, "stranger", c_stranger, "raises TypeError"),
    ("is not one of the listing's", 1, "other-payload", c_other_payload, RETURNS),
    ("where the list has reached", None, "order", c_order, RETURNS),
    ("its recordings end at frame", None, "short-end", c_short_end, RETURNS),
    ("is not six fields", 0, "seven-fields", c_seven_fields, RETURNS),
    ("is not six fields", 1, "kind", c_kind, RETURNS),
    ("has no named entry", None, "no-named", c_no_named, "raises TypeError"),
    ("do not pack to its blob hash", None, "named-hash", c_named_hash, RETURNS),
    ("is not this layout's", 0, "part-name", c_part_name, RETURNS),
    ("is not this layout's", 1, "part-seed", c_part_seed, RETURNS),
    ("is not this layout's", 2, "part-length", c_part_length, RETURNS),
    ("is not this layout's", 3, "part-recordings", c_part_recordings, RETURNS),
    ("holds cases of another definition", None, "definition", c_definition, RETURNS),
    ("form of this definition", 0, "folder-definition", c_folder_definition, RETURNS),
    ("form of this definition", 1, "folder-form", c_folder_form, "raises KeyError"),
    ("windows are not E2F's", None, "windows", c_windows, RETURNS),
    ("which the stream never reached", 0, "stopped", c_stopped, INVERSE),
    ("which the stream never reached", 1, "unreached", c_unreached, RETURNS),
    ("a learn run shares no case", None, "shared", c_shared, "refused at records of"),
    ("the recordings replayed are not its list's", None, "replayed", c_replayed, RETURNS),
    ("records of", None, "run-length", c_run_length, RETURNS),
    ("outcomes at the canonical placements", 0, "outcome", c_outcome, RETURNS),
    ("outcomes at the canonical placements", 1, "latched", c_latched, RETURNS),
    ("the learner's last set", None, "last-set", c_last_set, RETURNS),
    ("by the window rules", None, "end-counts", c_end_counts, RETURNS),
    ("differs from its s-whitened run first", 0, "changed-same", c_changed_same, "raises TypeError"),
    ("differs from its s-whitened run first", 1, "changed-elsewhere", c_changed_elsewhere, RETURNS),
    ("is not exact for the", None, "inexact", c_inexact, RETURNS),
    ("two runs read stream index", None, "two-runs", c_two_runs, RETURNS),
    ("the first at odds", None, "at-odds", c_at_odds, RETURNS),
    ("carries index", None, "record-order", c_record_order, RETURNS),
    ("not the committed listing", None, "listing", c_listing, "raises Reached"),
]


# ------------------------------------------------------------------ e2k.py's own places

def refusal_format(node):
    """The text of a `raise E2KRefusal(name, detail)`'s detail (its format string), or None for another statement."""
    if not (isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and
            getattr(node.exc.func, "id", None) == "E2KRefusal"):
        return None
    detail = node.exc.args[1]
    detail = detail.left if isinstance(detail, ast.BinOp) else detail
    return detail.value


def places(tree):
    """{key: (the place's `if`, its name)} of e2k.py's syntax tree, each place found by its key."""
    raises = [n for n in ast.walk(tree) if refusal_format(n) is not None]
    found = []
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and refusal_format(node.body[-1]) is not None:
            assert all(refusal_format(n) is None and not isinstance(n, (ast.If, ast.Return)) for n in node.body[:-1])
            found.append((refusal_format(node.body[-1]), node, node.body[-1].exc.args[0].value))
    assert len(found) == len(raises), "every raise of E2KRefusal ends the body of an if, which holds no other"
    out = {}
    for key in PLACES:
        mine = [(node, name) for text, node, name in found if key in text]
        assert len(mine) == 1, (key, len(mine))
        out[key] = mine[0]
    assert len(out) == len(found), "every place is one key's"
    return out


def terms(node):
    return len(node.test.values) if isinstance(node.test, ast.BoolOp) else 1


def without(key, term, folder, value=False):
    """e2k.py copied into `folder` with one term of one place's condition taken out (made `value`: False, so that the
    term no longer sees its fault; True for the scope of an `and`), run as a module of its own. Returns (the module,
    the one line by which the copy differs from the tree's)."""
    with open(SOURCE, encoding="utf-8") as fh:
        text = fh.read()
    tree = ast.parse(text)
    node, _name = places(tree)[key]
    if term is None:
        node.test = ast.Constant(value)
    else:
        node.test.values[term] = ast.Constant(value)
    ast.fix_missing_locations(tree)
    new, old = ast.unparse(tree).split("\n"), ast.unparse(ast.parse(text)).split("\n")
    differ = [(a, b) for a, b in zip(old, new) if a != b]
    assert len(new) == len(old) and len(differ) == 1, differ
    path = os.path.join(folder, "e2k_without.py")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(new) + "\n")
    mod = types.ModuleType("e2k_without")
    mod.__file__ = SOURCE
    with open(path, encoding="utf-8") as fh:
        exec(compile(fh.read(), path, "exec"), mod.__dict__)
    return mod, differ[0]


def outcome(call, m):
    """What a call does: ("returns", None), ("refused", the refusal) or ("raises", the exception)."""
    try:
        call(m)
    except E2KRefusal as e:
        return "refused", e
    except Exception as e:  # noqa: BLE001  a crash is what some clauses are there to name
        return "raises", e
    return "returns", None


def said(what, got):
    if what == "returns":
        return RETURNS
    if what == "raises":
        return "raises %s" % type(got).__name__
    keys = [k for k in PLACES if k in got.detail]
    assert len(keys) == 1, (got, keys)
    return "refused at %s" % keys[0]


# ------------------------------------------------------------------ the tests

def test_e2k_refusals_every_place_of_e2k_py_is_a_key_of_the_table_and_every_term_a_row():
    with open(SOURCE, encoding="utf-8") as fh:
        got = places(ast.parse(fh.read()))
    rows = {}
    for key, term, _label, _case, _then in CLAUSES:
        rows.setdefault(key, []).append(term)
    print("E2K refusals: %d places of e2k.py, %d names, %d rows" % (len(got), len(set(PLACES.values())), len(CLAUSES)))
    assert len(got) == 32 and len(set(PLACES.values())) == 9 and len(CLAUSES) == 44 and sorted(rows) == sorted(PLACES)
    for key, (node, name) in got.items():
        assert name == PLACES[key], (key, name)
        want = [None] if terms(node) == 1 else list(range(terms(node)))
        assert sorted(rows[key], key=str) == sorted(want, key=str), (key, rows[key], terms(node))
    labels = [label for _k, _t, label, _c, _w in CLAUSES]
    assert len(set(labels)) == len(labels)


@pytest.mark.parametrize("key,term,label,case,then", CLAUSES, ids=[c[2] for c in CLAUSES])
def test_e2k_refusals_control_each_place_alone_by_its_detail_and_with_its_term_taken_out(key, term, label, case, then,
                                                                                         env, monkeypatch, tmp_path):
    call, want = case(env, monkeypatch)
    name = PLACES[key]
    mod, (old, new) = without(key, term, str(tmp_path), value=then == INVERSE)
    if then == INVERSE:
        assert outcome(call, e2k) == ("returns", None), "the tree's returns: the run was stopped"
        what, got = outcome(call, mod)
        print("E2K refusals, %s: the tree's returns; the copy without its term (%s) refuses: %s" % (label, new, got))
        assert what == "refused" and got.name == name and want in got.detail, (what, got)
        return
    what, got = outcome(call, e2k)
    print("E2K refusals, %s alone: %s" % (label, got))
    assert what == "refused" and got.name == name and want in got.detail and key in got.detail, (what, got)
    what2, got2 = outcome(call, mod)
    print("E2K refusals, %s with its term taken out (%s -> %s): %s %s" % (label, old.strip(), new.strip(), what2,
                                                                          got2 if got2 is not None else ""))
    assert not (what2 == "refused" and key in got2.detail), "its own place no longer refuses it"
    assert said(what2, got2) == then, (what2, got2)
