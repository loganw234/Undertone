"""The reset by its names, its moment, what it clears and what it leaves; each condition removed alone.

For every condition `model/learner.py`'s reset checks, a test here fails on a learner with that condition
alone removed (a subclass made inside the test):

  the refusals: SWAP_INDEX for an index below the next index, a bool, and past the index field's most;
                RESET_PENDING for a reset named and not made, and its order with SWAP_INDEX;
  not refused:  while an update is named and while it runs, under any running shape, while a commit is
                scheduled;
  the moment:   made in the step that takes frame r, not a frame either side; at one next index the reset
                made before the windows judged there, and they before an update there; a reset named at the
                next index itself not made at once; one named at the stream's length never made;
  the clear:    both sums and both counts, each alone removed; FULL lifted; nothing else touched: the core,
                an update's set and snapshot, the log, the six counters, the windows still due;
  the reads:    `reset_at`, `resets`, `reset_status()`; `counters()` and `status()` as they were;
  `learning`:   the operation "reset" declared, recorded refused or taken, the run going on.

Every expected figure is typed here, worked by hand on each stream.
"""
import pytest

from spec import constants as C
from model import run as run_
from model import weights
from model.learner import INDEX_MAX, Learner
from model.refusal import Refusal

import test_lrn_b_counts as BC
import test_lrn_b_support as B
import test_lrn_d_support as S

T = 4
refused, varied = BC.refused, BC.varied


def learner_at(profile, n, indexes=(), update_frames=3, count_bits=C.LEARN_COUNT_BITS, make=Learner, blob=None):
    """A learner of T = 4 that has taken frames 0 .. n - 1 of `varied`."""
    learner = make(blob or B.start_blob(profile, T), [B.rec(j) for j in indexes], update_frames, count_bits)
    for f in varied(profile, n):
        learner.step(f)
    return learner


# ------------------------------------------------------------ SWAP_INDEX, each part

@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_is_refused_swap_index_below_the_next_index_and_taken_at_it(profile):
    a = learner_at(profile, 7)
    assert refused(lambda: a.reset(6)) == "SWAP_INDEX" and a.reset_at is None
    assert refused(lambda: a.reset(0)) == "SWAP_INDEX"
    assert refused(lambda: a.reset(7)) is None and a.reset_at == 7


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_at_a_bool_or_not_an_int_is_refused_where_its_int_would_be_taken(profile):
    for bad, good in ((True, 1), (False, 0), (3.0, 3), ("3", 3), (None, 3)):
        a = learner_at(profile, 0)
        assert refused(lambda: a.reset(bad)) == "SWAP_INDEX", bad
        assert refused(lambda: a.reset(good)) is None, good


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_at_the_index_fields_most_is_taken_and_one_past_it_refused(profile):
    a = learner_at(profile, 3)
    assert refused(lambda: a.reset(INDEX_MAX + 1)) == "SWAP_INDEX"
    assert refused(lambda: a.reset(INDEX_MAX)) is None and a.reset_at == INDEX_MAX == (1 << 64) - 1


def lax_index(part):
    class LaxIndex(Learner):
        """`_reset_index` with one of its three parts removed."""

        def _reset_index(self, at):
            checks = {"an int": type(at) is not int,
                      "below the next index": not isinstance(at, int) or at < self.next_index,
                      "past the most": not isinstance(at, int) or at > INDEX_MAX}
            if any(v for k, v in checks.items() if k != part):
                raise Refusal("SWAP_INDEX", "lax")
    return LaxIndex


@pytest.mark.parametrize("profile", B.PROFILES)
@pytest.mark.parametrize("part, n, argument", [("an int", 0, True), ("below the next index", 5, 4),
                                               ("past the most", 5, INDEX_MAX + 1)])
def test_lrn_d_counts_control_each_part_of_swap_index_removed_alone_is_seen(profile, part, n, argument):
    assert refused(lambda: learner_at(profile, n).reset(argument)) == "SWAP_INDEX"
    broken = learner_at(profile, n, make=lax_index(part))
    got = refused(lambda: broken.reset(argument))
    print("CONTROL SWAP_INDEX without %s: %r, reset_at %r" % (part, got, broken.reset_at))
    assert got is None and broken.reset_at == argument


# ------------------------------------------------------------ RESET_PENDING, and its order with SWAP_INDEX

@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_second_reset_is_refused_reset_pending_whatever_its_index_until_the_first_is_made(profile):
    a = learner_at(profile, 2)
    assert refused(lambda: a.reset(10)) is None
    for r in (10, 11, 2, INDEX_MAX):
        assert refused(lambda: a.reset(r)) == "RESET_PENDING", r
    assert a.reset_at == 10                            # the refused ones moved nothing
    for f in varied(profile, 9):                       # to next index 11: the first made at 11
        a.step(f)
    assert a.next_index == 11 and a.reset_at is None and [r["made"] for r in a.resets] == [11]
    assert refused(lambda: a.reset(11)) is None and a.reset_at == 11


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_reset_pending_is_named_ahead_of_swap_index_when_both_hold(profile):
    a = learner_at(profile, 0)
    a.reset(10)
    for f in varied(profile, 5):
        a.step(f)
    assert refused(lambda: a.reset(3)) == "RESET_PENDING"      # pending, and 3 is below the next index 5

    class IndexFirst(Learner):
        def reset(self, at):
            self._reset_index(at)
            self._reset_pending()
            self._reset = {"r": at, "named": self.next_index, "made": None, "counts": None, "sums": None}
    b = learner_at(profile, 0, make=IndexFirst)
    b.reset(10)
    for f in varied(profile, 5):
        b.step(f)
    got = refused(lambda: b.reset(3))
    print("CONTROL SWAP_INDEX checked first: %r" % got)
    assert got == "SWAP_INDEX"


class NoPending(Learner):
    """A reset that replaces one named and not made."""

    def _reset_pending(self):
        pass


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_control_reset_pending_removed_is_seen(profile):
    broken = learner_at(profile, 2, make=NoPending)
    broken.reset(10)
    got = refused(lambda: broken.reset(12))
    print("CONTROL RESET_PENDING removed: %r, reset_at %r" % (got, broken.reset_at))
    assert got is None and broken.reset_at == 12


# ------------------------------------------------------------ not refused

@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_is_taken_while_an_update_is_named_and_while_it_runs(profile):
    a = learner_at(profile, 2, update_frames=5)
    a.update(6)                                        # named: next index 2, u 6
    assert a.status()["named"] == 1 and refused(lambda: a.reset(3)) is None
    b = learner_at(profile, 6, update_frames=5)
    b.update(6)                                        # made at once, running to 11
    assert b.status()["running"] == 1 and refused(lambda: b.reset(6)) is None and b.reset_at == 6
    assert refused(lambda: b.commit(11)) == "UPDATE_UNFINISHED"       # the update's own refusals are as they were


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_is_taken_under_any_running_shape_and_while_a_commit_is_scheduled(profile):
    for what, blob in BC.other_shapes(profile):
        a = learner_at(profile, 2, indexes=[4], blob=blob)
        assert refused(lambda: a.update(9)) == "SWAP_SHAPE", what
        assert refused(lambda: a.reset(9)) is None, what
        for f in varied(profile, 9):
            a.step(f)
        assert a.counts == [0, 0] and [r["counts"] for r in a.resets] == [(1, 1)], what
    c = learner_at(profile, 2)
    c.commit(5)
    assert refused(lambda: c.update(8)) == "SWAP_PENDING" and refused(lambda: c.reset(8)) is None


# ------------------------------------------------------------ the moment

def stepped(profile, r, make=Learner, named_at=0, indexes=(10, 20), until=30):
    """Name a reset at r when the next index is `named_at`; step to `until`, keeping, before each frame, the
    next index, the counts, reset_at and how many resets were made."""
    learner = make(B.start_blob(profile, T), [B.rec(j) for j in indexes], 3)
    seen = []
    frames = varied(profile, until)
    for i in range(until + 1):
        if i == named_at:
            learner.reset(r)
        seen.append((learner.next_index, tuple(learner.counts), learner.reset_at, len(learner.resets)))
        if i < until:
            learner.step(frames[i])
    return seen, learner


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_is_made_in_the_step_that_takes_frame_r_and_not_a_frame_either_side(profile):
    # records at 10 and 20, T = 4: windows judged at 10, 14 (record 10) and 20, 24 (record 20)
    seen, learner = stepped(profile, 14)
    assert seen[14] == (14, (1, 1), 14, 0)            # the window judged at 14 is in the sums the reset clears
    assert seen[15] == (15, (0, 0), None, 1)          # made in the step that took frame 14
    assert learner.resets[0]["made"] == 15 and learner.resets[0]["counts"] == (1, 1)
    assert learner.counts == [1, 1]                   # record 20's windows, into the new sums
    for by, made, cleared in ((-1, 14, (1, 0)), (1, 16, (1, 1))):
        broken_seen, broken = stepped(profile, 14, make=S_moved(by))
        print("CONTROL the reset at 14 made %+d: made at %d, clearing %s" % (by, broken.resets[0]["made"], broken.resets[0]["counts"]))
        assert broken.resets[0]["made"] == made and broken.resets[0]["counts"] == cleared


def S_moved(by):
    class MadeElsewhere(Learner):
        def _reset_due(self, n):
            return n == self._reset["r"] + 1 + by
    return MadeElsewhere


class ClearsAfterTheWindows(Learner):
    """At the next index r + 1: the windows judged there first, then the clear."""

    def _at(self, n):
        if self._reset is not None and self._reset_due(n):
            for j, p, q, label in self._due.pop(n, ()):
                self._judge(n, j, p, q, label)
            self._clear()                  # the reset is no longer named, so the learner's own _at clears nothing
        super()._at(n)


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_at_r_plus_1_the_reset_is_made_before_the_windows_judged_there_and_they_before_an_update(profile):
    # record 15: label 0 judged at 15 = r + 1 for a reset at 14; an update at 15 takes it alone
    def run(make):
        learner = make(B.start_blob(profile, T), [B.rec(5), B.rec(15)], 0)
        learner.reset(14)
        learner.update(15)
        for f in varied(profile, 16):
            learner.step(f)
        return learner
    right = run(Learner)
    assert right.resets[0]["counts"] == (1, 1) and S.update_at(right, 15)["counts"] == (1, 0)
    broken = run(ClearsAfterTheWindows)
    print("CONTROL cleared after the windows at r + 1: cleared %s, update at 15 %s"
          % (broken.resets[0]["counts"], S.update_at(broken, 15)["counts"]))
    assert broken.resets[0]["counts"] == (2, 1) and S.update_at(broken, 15)["counts"] == (0, 0)


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_named_at_the_next_index_itself_waits_for_that_frame(profile):
    seen, learner = stepped(profile, 14, named_at=14)
    assert seen[14] == (14, (1, 1), 14, 0) and seen[15] == (15, (0, 0), None, 1)
    assert learner.resets[0]["named"] == 14 and learner.resets[0]["made"] == 15


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_learning_takes_a_reset_records_a_refused_one_and_one_at_the_length_is_never_made(profile):
    """`model.run.learning` through the injector: records 64 apart; a reset taken at 100, one refused
    SWAP_INDEX, and one at the stream's length, after its last frame: taken and never made. The run equals
    the support's driver record for record."""
    length, start = 300, B.start_blob(profile, T)
    schedule = [B.rec(10, 3), B.rec(80, -2), B.rec(150, 5, 2), B.rec(220, 1)]
    script = {50: [("update", 100), ("reset", 100)], 120: [("reset", 110), ("commit", 120)], length: [("reset", length)]}
    frames, truth = B.noise_frames(profile, 2026113002, (700, 1), length, schedule)
    records, truth, outcomes, learner = run_.learning(iter(B.source.Noise(profile, 2026113002, 700, 1, length)),
                                                      schedule, length, start, script, 3)
    assert outcomes == [(50, "update", 100, None), (50, "reset", 100, None), (120, "reset", 110, "SWAP_INDEX"),
                        (120, "commit", 120, None), (length, "reset", length, None)]
    assert [(r["r"], r["made"], r["counts"]) for r in learner.resets] == [(100, 101, (2, 2))]
    assert learner.reset_at == length and learner.counts == [2, 2]
    driven, driven_outcomes, other = S.drive(start, frames, truth, script, 3)
    assert B.as_words(records) == B.as_words(driven) and outcomes == driven_outcomes
    assert [r["counts"] for r in other.resets] == [(2, 2)] and other.reset_at == length


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_control_learning_without_the_operation_declared_refuses_the_script(profile, monkeypatch):
    frames = varied(profile, 12)
    call = lambda: run_.learning(iter(frames), [], 12, B.start_blob(profile, T), {0: [("reset", 5)]}, 3)  # noqa: E731
    assert refused(call) is None and "reset" in run_.OPERATIONS
    monkeypatch.setattr(run_, "OPERATIONS", ("update", "commit", "write_shadow"))
    print("CONTROL learning without the reset declared: %r" % refused(call))
    assert refused(call) == "RECORD_FIELD"


# ------------------------------------------------------------ the clear

class ClearsOnlyTheSums(Learner):
    def _clear_counts(self):
        pass


class ClearsOnlyTheCounts(Learner):
    def _clear_sums(self):
        pass


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_the_reset_clears_both_sums_and_both_counts_and_each_half_removed_is_seen(profile):
    # records at 10 and 30, T = 4: record 10's windows judged at 10, 14; a reset at 20; record 30's at 30, 34
    frames = [tuple(f) for f in varied(profile, 40)]

    def run(make):
        return S.drive(B.start_blob(profile, T), frames, [B.rec(10), B.rec(30)], {0: [("reset", 20), ("update", 34)]},
                       0, make=make)[2]
    right = run(Learner)
    u = S.update_at(right, 34)
    want = S.worked(frames, [10, 30], T, 34, [20])
    assert (list(u["counts"]), [[list(r) for r in s] for s in u["sums"]]) == (want[0], want[1]) and want[0] == [1, 1]
    zero = [[0] * len(frames[0]) for _ in range(T)]
    for make, counts_kept, sums_kept in ((ClearsOnlyTheSums, True, False), (ClearsOnlyTheCounts, False, True)):
        b = S.update_at(run(make), 34)
        print("CONTROL %s: counts %s, sum of label 0 %s" % (make.__name__, b["counts"], b["sums"][0]))
        assert (b["counts"] == (2, 2)) == counts_kept and (b["counts"] == (1, 1)) == (not counts_kept)
        assert ([list(r) for r in b["sums"][0]] != [list(r) for r in u["sums"][0]]) == sums_kept
        assert u["sums"][0] != tuple(tuple(r) for r in zero)


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_a_reset_lifts_full_and_one_that_leaves_a_count_keeps_it(profile):
    # count_bits 2: a label takes 3 windows. Records 10, 20, 30, 40 (each 2T apart and more): the fourth's windows
    # are FULL unless a reset is made between; a reset at 35 is made before record 40's label 0 at 40
    indexes = [10, 20, 30, 40]
    frames = [tuple(f) for f in varied(profile, 50)]

    def run(make, script):
        return S.drive(B.start_blob(profile, T), frames, [B.rec(j) for j in indexes], script, 0, count_bits=2, make=make)[2]
    plain = run(Learner, {})
    assert plain.counters()["lrn_skip_full"] == 2 and plain.counts == [3, 3]
    right = run(Learner, {0: [("reset", 35)]})
    assert right.counters()["lrn_skip_full"] == 0 and right.counts == [1, 1]
    # and the reset leaves lrn_skip_full as it was: record 40's two windows FULL, then a reset at 45, then
    # record 50's taken (frames to 60)
    frames.extend(tuple(f) for f in varied(profile, 60)[50:])
    indexes.append(50)
    later = run(Learner, {0: [("reset", 45)]})
    assert later.counters()["lrn_skip_full"] == 2 and later.counts == [1, 1] and later.resets[0]["counts"] == (3, 3)
    indexes.pop()

    class LeavesLabel0sCount(Learner):
        def _clear_counts(self):
            self.counts = [self.counts[0], 0]
    broken = run(LeavesLabel0sCount, {0: [("reset", 35)]})
    print("CONTROL a reset that leaves label 0's count: FULL %d, counts %s" % (broken.counters()["lrn_skip_full"], broken.counts))
    assert broken.counters()["lrn_skip_full"] == 1 and broken.counts == [3, 1]


class TouchesTheShadow(Learner):
    """A reset that also writes the start set to the core's shadow."""

    def _clear(self):
        super()._clear()
        self.core.store.shadow = self.core.store.active


class EmptiesTheSnapshot(Learner):
    """A reset that also empties the last update's snapshot of the sums."""

    def _clear(self):
        super()._clear()
        if self.updates:
            self.updates[-1]["sums"] = None


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_the_reset_touches_nothing_but_the_sums_and_counts(profile):
    """A reset made while an update runs (named at u, finishing at u + 5): the core, the update's set and
    snapshot, the log, the six counters and the windows still due are each as a run with no reset leaves them,
    and the commit after the finish takes the learner's set. Before the reset the counters are not zero:
    record 2's label 0 is START, record 6's BUSY, the update at 8 (one window, label 1) is unmade, and a
    commit named at 16, while the update at 20 is named, is early."""
    frames = [tuple(f) for f in varied(profile, 40)]
    truth = [B.rec(j) for j in (2, 6, 16, 30)]
    base = {0: [("update", 8)], 14: [("update", 20)], 16: [("commit", 26)], 26: [("commit", 26)]}
    with_reset = dict(base)
    with_reset[20] = [("reset", 20)]

    def state(learner):
        store = learner.core.store
        return (store.active, store.shadow, store.epoch, store._at, learner.log, learner._counters,
                sorted(learner._due), [{k: v for k, v in u.items()} for u in learner.updates])

    def upto(script, make, n):
        return S.drive(B.start_blob(profile, T), frames[:n], truth, script, 5, make=make)

    for n in (21, 25, 26, 40):
        plain = upto(base, Learner, n)
        reset = upto(with_reset, Learner, n)
        assert state(reset[2]) == state(plain[2]), n
        assert B.as_words(reset[0]) == B.as_words(plain[0]), n
        if n == 21:
            assert {k: v for k, v in reset[2].counters().items() if v} == \
                {"lrn_skip_start": 1, "lrn_skip_busy": 1, "lrn_unmade": 1, "lrn_early": 1} and reset[2].counts == [0, 0]
    assert reset[2].resets[0]["made"] == 21 and reset[2].resets[0]["counts"] == (1, 3)
    assert [u["blob"] is not None for u in reset[2].updates] == [False, True]
    assert reset[0][26]["epoch"] == 1
    for make in (TouchesTheShadow, EmptiesTheSnapshot):
        broken = upto(with_reset, make, 40)
        print("CONTROL %s: the state differs: %s; the records first differ at %s"
              % (make.__name__, state(broken[2]) != state(reset[2]), B.first_difference(B.as_words(broken[0]), B.as_words(reset[0]))))
        assert state(broken[2]) != state(reset[2])
    assert B.first_difference(B.as_words(upto(with_reset, TouchesTheShadow, 40)[0]), B.as_words(reset[0])) == 26


# ------------------------------------------------------------ the reads

@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_counters_and_status_keep_their_keys_and_a_reset_changes_only_the_two_counts(profile):
    seen, learner = stepped(profile, 14)
    plain = stepped(profile, 10 ** 6)[1]               # a reset that is never made
    assert list(learner.counters()) == list(plain.counters()) == ["lrn_count0", "lrn_count1", "lrn_skip_start", "lrn_skip_busy", "lrn_skip_full",
                                        "lrn_made", "lrn_unmade", "lrn_early"]
    assert list(learner.status()) == ["named", "running", "made", "unmade"] and learner.status() == plain.status()
    diff = {k for k in learner.counters() if learner.counters()[k] != plain.counters()[k]}
    assert diff == {"lrn_count0", "lrn_count1"} and plain.counts == [2, 2] and learner.counts == [1, 1]
    assert learner.reset_at is None and plain.reset_at == 10 ** 6
    assert [sorted(r) for r in learner.resets] == [["counts", "made", "named", "r", "sums"]]
    assert learner.reset_status() == {"reset_named": 0} and plain.reset_status() == {"reset_named": 1}


def test_lrn_d_counts_the_learner_will_not_load_on_a_definition_without_the_resets_names(monkeypatch):
    """model/learner.py checks, when it is imported, the bit reset_named and the register lrn_reset_at; each
    taken out of the definition alone, a copy of the file loaded under another name refuses by that name."""
    import importlib.util
    import os

    def load():
        spec = importlib.util.spec_from_file_location("lrn_d_learner_copy", os.path.join(B.ROOT, "model", "learner.py"))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    assert load().RESET_BITS == ("reset_named",)
    bits = dict(C.REGISTER_BITS["lrn_status"])
    del bits["reset_named"]
    monkeypatch.setitem(C.REGISTER_BITS, "lrn_status", bits)
    with pytest.raises(ImportError, match="reset_named"):
        load()
    monkeypatch.undo()
    registers = dict(C.REGISTERS)
    del registers["lrn_reset_at"]
    monkeypatch.setattr(C, "REGISTERS", registers)
    with pytest.raises(ImportError, match="lrn_reset_at"):
        load()


class BitNeverUp(Learner):
    def reset_status(self):
        return {"reset_named": 0}


class BitStaysUp(Learner):
    def reset_status(self):
        return {"reset_named": int(self._reset is not None or bool(self.resets))}


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_reset_named_is_up_from_the_naming_to_the_step_that_makes_it_and_not_for_a_refusal(profile):
    def history(make):
        learner = make(B.start_blob(profile, T), [B.rec(10)], 3)
        seen = []
        for i, f in enumerate(varied(profile, 20)):
            if i == 3:
                refused(lambda: learner.reset(1))                  # refused SWAP_INDEX: no bit
                seen.append(("refused", learner.reset_status()["reset_named"]))
                learner.reset(12)
            if i == 6:
                seen.append(("pending", refused(lambda: learner.reset(15)), learner.reset_status()["reset_named"]))
            seen.append((learner.next_index, learner.reset_status()["reset_named"]))
            learner.step(f)
        return seen
    seen = history(Learner)
    bits = {n: b for n, b in [s for s in seen if type(s[0]) is int]}
    assert ("refused", 0) in seen and ("pending", "RESET_PENDING", 1) in seen
    assert [n for n, b in sorted(bits.items()) if b] == list(range(3, 13))     # named at 3, made in the step taking 12
    for make, want in ((BitNeverUp, []), (BitStaysUp, list(range(3, 20)))):
        broken = {n: b for n, b in [s for s in history(make) if type(s[0]) is int]}
        print("CONTROL %s: the bit is up at %s" % (make.__name__, [n for n, b in sorted(broken.items()) if b][:3]))
        assert [n for n, b in sorted(broken.items()) if b] == want


class BitDownAtIndex0(Learner):
    """The bit down while the next index is 0, as if nothing could be named before the first frame."""

    def reset_status(self):
        return {"reset_named": int(self._reset is not None and self.next_index > 0)}


class BitDownWhenNamedAt0(Learner):
    """The bit down for a reset named at next index 0, as if its naming index 0 meant none."""

    def reset_status(self):
        return {"reset_named": int(self._reset is not None and self._reset["named"] > 0)}


@pytest.mark.parametrize("profile", B.PROFILES)
def test_lrn_d_counts_reset_named_is_up_for_a_reset_named_at_next_index_0_from_that_moment(profile):
    """A reset at 5 named when the learner is made, before any frame: the bit is up at next indexes 0 to 5, read
    at once after the naming, and down from 6. Each fault below passes the test above, which names at 3."""
    def bits(make):
        learner = make(B.start_blob(profile, T), [B.rec(10)], 3)
        learner.reset(5)
        up = []
        for f in varied(profile, 12):
            if learner.reset_status()["reset_named"]:
                up.append(learner.next_index)
            learner.step(f)
        return up, learner
    up, learner = bits(Learner)
    assert up == [0, 1, 2, 3, 4, 5] and [(r["named"], r["made"]) for r in learner.resets] == [(0, 6)]
    for make, want in ((BitDownAtIndex0, [1, 2, 3, 4, 5]), (BitDownWhenNamedAt0, [])):
        got, _l = bits(make)
        print("CONTROL %s: the bit is up at %s" % (make.__name__, got))
        assert got == want
