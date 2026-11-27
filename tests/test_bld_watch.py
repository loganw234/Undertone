"""The watcher of a link, hw/watch_link.py: the stop by session, the guard on memory, the judge's refusal, the loop.

This desktop has no POSIX session, no SIGSTOP and no SIGCONT, so the watcher's view of the processes is built here:
a folder laid out as /proc (`<pid>/stat`, `<pid>/status`, `meminfo`) for PROCESSES THIS TEST STARTS, real ones,
each put in the session the test says. A TERM or a KILL ends the real process (on Windows, os.kill and
Popen.terminate end it); a STOP or a CONT is recorded and changes the state the folder shows. So each test holds
which pids the watcher signals, with what and in what order, and that a process of another session, of another
uid, or the watcher itself is still running after.

What these tests cannot see: real sessions, setsid, SIGSTOP and SIGCONT. `python3 hw/watch_link.py selftest`, run
on the box by the lead before the first live run, holds them there with processes it starts in two new sessions.
"""
import ast
import os
import shutil
import subprocess
import sys
import types

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
import watch_link as wl  # noqa: E402

VEC = os.path.join(ROOT, "vectors", "bld")
UID, OTHER_UID = 1000, 1001
FLOOR = 8192


class FakeProc(wl.Procs):
    """A /proc of the test's own, over real processes the test starts."""

    def __init__(self, root):
        super().__init__(root=root)
        os.makedirs(root, exist_ok=True)
        self.real = {}
        self.ignores_term = set()
        self.pending = set()
        self.record = []
        self.mem_mib = 40000
        self.write_mem()

    def write_mem(self):
        with open(os.path.join(self.root, "meminfo"), "w", encoding="utf-8") as f:
            f.write("MemTotal:       48000000 kB\nMemFree:         1000000 kB\nMemAvailable:   %d kB\n"
                    % (self.mem_mib * 1024))

    def set_mem(self, mib):
        self.mem_mib = mib
        self.write_mem()

    def add(self, pid, sid, uid=UID, state="S", proc=None):
        d = os.path.join(self.root, str(pid))
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "stat"), "w", encoding="utf-8") as f:
            f.write("%d (python a b) %s 1 %d %d 0 -1 4194560 0 0 0 0\n" % (pid, state, sid, sid))
        with open(os.path.join(d, "status"), "w", encoding="utf-8") as f:
            f.write("Name:\tpython\nState:\t%s\nUid:\t%d\t%d\t%d\t%d\n" % (state, uid, uid, uid, uid))
        if proc is not None:
            self.real[pid] = proc

    def set_state(self, pid, state):
        p = os.path.join(self.root, str(pid), "stat")
        with open(p, encoding="utf-8") as f:
            text = f.read()
        head, rest = text[:text.rfind(")") + 1], text[text.rfind(")") + 1:].split()
        rest[0] = state
        with open(p, "w", encoding="utf-8") as f:
            f.write(head + " " + " ".join(rest) + "\n")

    def gone(self, pid):
        shutil.rmtree(os.path.join(self.root, str(pid)), ignore_errors=True)
        proc = self.real.get(pid)
        if proc is not None and proc.poll() is None:
            proc.kill()
            proc.wait(timeout=30)

    def stat(self, pid):
        proc = self.real.get(pid)
        if proc is not None and proc.poll() is not None:
            return None
        return super().stat(pid)

    def signal(self, pid, sig):
        """As POSIX has it: a TERM to a stopped process waits until a CONT; a KILL ends even a stopped one."""
        self.record.append((pid, wl.NAMES[sig]))
        st = super().stat(pid)
        if sig == wl.SIGTERM and pid not in self.ignores_term:
            if st and st[0] == "T":
                self.pending.add(pid)
            else:
                self.gone(pid)
        elif sig == wl.SIGKILL:
            self.gone(pid)
        elif sig == wl.SIGSTOP:
            self.set_state(pid, "T")
        elif sig == wl.SIGCONT and st:
            if pid in self.pending:
                self.gone(pid)
            else:
                self.set_state(pid, "S")


def sleeper():
    return subprocess.Popen([sys.executable, "-c", "import time; time.sleep(120)"])


@pytest.fixture
def box(tmp_path):
    """Session A: a1 (its leader, as setsid makes it) and a2; session B: b; in session A but of another uid: u;
    the watcher's own pid, in session A too. All four are real processes; the watcher's is this test's."""
    procs = FakeProc(str(tmp_path / "proc"))
    started = [sleeper() for _ in range(4)]
    a1, a2, b, u = started
    procs.add(a1.pid, a1.pid, proc=a1)
    procs.add(a2.pid, a1.pid, proc=a2)
    procs.add(b.pid, b.pid, proc=b)
    procs.add(u.pid, a1.pid, uid=OTHER_UID, proc=u)
    me = os.getpid()
    procs.add(me, a1.pid)
    ns = types.SimpleNamespace(procs=procs, a1=a1, a2=a2, b=b, u=u, me=me, sid=a1.pid, lines=[], tmp=tmp_path)
    yield ns
    for p in started:
        if p.poll() is None:
            p.kill()
            p.wait(timeout=30)


class Clock:
    def __init__(self, t=1_800_000_000.0):
        self.t = t
        self.slept = 0

    def __call__(self):
        return self.t

    def sleep(self, s):
        self.t += s
        self.slept += 1


def session(box):
    return wl.Session(box.procs, box.sid, box.me, UID, box.lines.append)


def signalled(box, pid):
    return [s for p, s in box.procs.record if p == pid]


def test_bld_watch_a_session_lists_only_its_own_processes_of_our_uid_and_never_the_watcher(box):
    s = session(box)
    assert sorted(s.pids()) == sorted([box.a1.pid, box.a2.pid])
    box.procs.add(99999991, box.sid, state="Z")                    # a zombie has ended
    assert sorted(s.pids()) == sorted([box.a1.pid, box.a2.pid])
    assert not s.send(box.b.pid, wl.SIGTERM) and not s.send(box.u.pid, wl.SIGTERM) and not s.send(box.me, wl.SIGTERM)
    assert box.procs.record == []


def test_bld_watch_control__the_stop_ends_the_session_and_signals_no_other(box):
    """The refusal's stop: TERM to each of the session's pids (then CONT to any still there), and every one gone.
    The other session's process, the other uid's and the watcher's own are never signalled, and run on after."""
    c = Clock()
    gone = session(box).stop(c(), c, c.sleep, bound=120, every=5)
    assert gone
    assert box.a1.poll() is not None and box.a2.poll() is not None
    assert box.b.poll() is None and box.u.poll() is None
    for pid in (box.a1.pid, box.a2.pid):
        assert signalled(box, pid) == ["TERM"], box.procs.record
    for pid in (box.b.pid, box.u.pid, box.me):
        assert signalled(box, pid) == []
    assert any(line.startswith("ALL-GONE") for line in box.lines), box.lines


def test_bld_watch_control__a_process_that_joins_the_session_during_the_stop_is_stopped_too(box):
    c = Clock()
    late = sleeper()
    try:
        first = c.sleep

        def sleep_and_spawn(s):
            if late.pid not in box.procs.real:
                box.procs.add(late.pid, box.sid, proc=late)
            first(s)

        box.procs.ignores_term.add(box.a2.pid)                      # keeps the loop going one round
        assert session(box).stop(c(), c, sleep_and_spawn, bound=20, every=5)
        assert signalled(box, late.pid)[:1] == ["TERM"] and late.poll() is not None
    finally:
        if late.poll() is None:
            late.kill()
            late.wait(timeout=30)


def test_bld_watch_control__a_process_that_ignores_term_is_killed_after_the_bound(box):
    c = Clock()
    box.procs.ignores_term.add(box.a2.pid)
    assert session(box).stop(c(), c, c.sleep, bound=120, every=5)
    assert signalled(box, box.a2.pid) == ["TERM", "CONT", "KILL"]
    assert c.t - 1_800_000_000.0 >= 120                               # it waited the bound before the KILL
    assert box.a2.poll() is not None and box.b.poll() is None


def test_bld_watch_the_stop_called_as_the_watcher_calls_it_waits_120_s_listing_every_5_s_before_any_kill(box):
    """Session.stop with its defaults, as the watcher's own stops call it. With a process that ignores TERM: the
    KILL comes at 120 s by the clock, after 24 listings 5 s apart. The refusal's stop is held through the watcher
    by the next test. The guard's, the finally's and the watcher's other stops call stop the same way, but no test
    holds them call by call: a bound given at one of those calls passes (VBLD's narrow pass, round 6; a known limit,
    restated by the lead at the merge)."""
    c = Clock()
    box.procs.ignores_term.add(box.a2.pid)
    assert session(box).stop(c(), c, c.sleep)
    assert c.t - 1_800_000_000.0 == 120 and c.slept == 24
    assert signalled(box, box.a2.pid) == ["TERM", "CONT", "KILL"]


def test_bld_watch_a_refusal_through_the_watcher_waits_the_default_bound_too(box):
    w, c = watcher(box)
    box.procs.ignores_term.add(box.a2.pid)
    put_impl_log(box, "5db05d9")
    w.sample(c(), False)
    assert w.outcome == "refused" and signalled(box, box.a2.pid) == ["TERM", "CONT", "KILL"]
    assert c.t - 1_800_000_000.0 == 120 and c.slept == 24


def test_bld_watch_a_stop_that_cannot_end_a_process_says_so(box):
    c = Clock()
    box.procs.ignores_term.add(box.a2.pid)
    real_signal = box.procs.signal

    def no_kill(pid, sig):
        if sig == wl.SIGKILL and pid == box.a2.pid:
            box.procs.record.append((pid, "KILL"))
            return
        real_signal(pid, sig)

    box.procs.signal = no_kill
    assert not session(box).stop(c(), c, c.sleep, bound=20, every=5)
    assert any(line.startswith("STOP-INCOMPLETE") and str(box.a2.pid) in line for line in box.lines)


def watcher(box, **kw):
    c = Clock()
    w = wl.Watcher(session(box), str(box.tmp), str(box.tmp / "_x_hw"), FLOOR, clock=c, sleep=c.sleep,
                   log=box.lines.append, **kw)
    return w, c


def test_bld_watch_control__the_guard_pauses_below_the_floor_and_only_the_session(box):
    w, c = watcher(box)
    box.procs.set_mem(FLOOR - 1)
    w.sample(c(), False)
    for pid in (box.a1.pid, box.a2.pid):
        assert signalled(box, pid) == ["STOP"]
        assert box.procs.stat(pid)[0] == "T"
    for pid in (box.b.pid, box.u.pid, box.me):
        assert signalled(box, pid) == []
    paused = [line for line in box.lines if line.startswith("GUARD-PAUSED ")]
    assert len(paused) == 1 and "floor 8192 MiB" in paused[0] and "MemAvailable 8191 MiB" in paused[0]
    assert "to resume: kill -CONT" in paused[0] and str(box.a1.pid) in paused[0] and str(box.a2.pid) in paused[0]


def test_bld_watch_control__the_guard_does_nothing_at_or_above_the_floor(box):
    w, c = watcher(box)
    for mib in (40000, FLOOR + 1, FLOOR):
        box.procs.set_mem(mib)
        w.sample(c(), False)
        c.sleep(30)
    assert box.procs.record == [] and w.paused is None
    assert not any(line.startswith("GUARD") for line in box.lines)


def test_bld_watch_control__the_guard_never_resumes(box):
    """Memory falls, stays low, rises well above the floor and stays there: one pause, and no CONT, ever."""
    w, c = watcher(box)
    for mib in [30000, FLOOR - 100, 5000, 4000, FLOOR + 5000, 40000, 40000, 40000]:
        box.procs.set_mem(mib)
        w.sample(c(), False)
        c.sleep(30)
    assert [s for _p, s in box.procs.record].count("CONT") == 0
    assert [s for _p, s in box.procs.record] == ["STOP", "STOP"]
    assert all(box.procs.stat(p)[0] == "T" for p in (box.a1.pid, box.a2.pid))
    assert w.outcome is None


def test_bld_watch_control__a_resume_by_the_lead_is_seen_and_the_next_low_sample_pauses_again(box):
    w, c = watcher(box)
    box.procs.set_mem(FLOOR - 1)
    w.sample(c(), False)
    for pid in (box.a1.pid, box.a2.pid):                               # the lead: kill -CONT <pids>
        box.procs.set_state(pid, "S")
    c.sleep(30)
    box.procs.set_mem(40000)
    w.sample(c(), False)
    assert any(line.startswith("GUARD-RESUMED-SEEN") for line in box.lines)
    assert w.paused is None
    c.sleep(30)
    box.procs.set_mem(FLOOR - 1)
    w.sample(c(), False)
    assert [s for _p, s in box.procs.record] == ["STOP", "STOP", "STOP", "STOP"]


def test_bld_watch_a_process_that_joins_a_paused_session_is_paused_at_the_next_low_sample(box):
    w, c = watcher(box)
    box.procs.set_mem(FLOOR - 1)
    w.sample(c(), False)
    late = sleeper()
    try:
        box.procs.add(late.pid, box.sid, proc=late)
        c.sleep(30)
        w.sample(c(), False)
        assert signalled(box, late.pid) == ["STOP"] and box.procs.stat(late.pid)[0] == "T"
        assert any(line.startswith("GUARD-PAUSED-MORE") and str(late.pid) in line for line in box.lines)
        assert late.pid in w.paused and signalled(box, box.b.pid) == []
    finally:
        if late.poll() is None:
            late.kill()
            late.wait(timeout=30)


def test_bld_watch_control__a_paused_build_is_ended_after_m_minutes_under_the_floor_only_when_asked(box):
    w, c = watcher(box, end_after_min=10)
    box.procs.set_mem(FLOOR - 1)
    for _ in range(25):                                                # every 30 s; ten minutes is 20 samples on
        w.sample(c(), False)
        c.sleep(30)
        if w.outcome:
            break
    assert w.outcome == "guard-ended"
    assert any(line.startswith("GUARD-ENDED") for line in box.lines)
    assert signalled(box, box.a1.pid) == ["STOP", "TERM", "CONT"]
    assert box.a1.poll() is not None and box.b.poll() is None and box.u.poll() is None
    ended_at = [line for line in box.lines if line.startswith("GUARD-ENDED")]
    assert ended_at and c.t - 1_800_000_000.0 >= 600


def test_bld_watch_control__memory_back_above_the_floor_restarts_the_minutes(box):
    w, c = watcher(box, end_after_min=10)
    box.procs.set_mem(FLOOR - 1)
    for k in range(40):
        box.procs.set_mem(FLOOR + 1 if k == 15 else FLOOR - 1)
        w.sample(c(), False)
        c.sleep(30)
        if w.outcome:
            break
    assert w.outcome == "guard-ended" and 1_800_000_000.0 + 16 * 30 + 600 <= c.t


def test_bld_watch_without_the_option_a_paused_build_is_never_ended(box):
    w, c = watcher(box)
    box.procs.set_mem(100)
    for _ in range(200):
        w.sample(c(), False)
        c.sleep(30)
    assert w.outcome is None and "TERM" not in [s for _p, s in box.procs.record]


def put_impl_log(box, name, run="impl_1"):
    d = box.tmp / "_x_hw" / "link" / "vivado" / "vpl" / "prj" / "prj.runs" / run
    d.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(os.path.join(VEC, name + ".log"), d / "runme.log")


def read_judge(box):
    with open(box.tmp / "judge.txt", encoding="utf-8") as f:
        return f.read()


def test_bld_watch_control__a_refused_placement_is_written_and_the_build_stopped(box):
    w, c = watcher(box)
    w.sample(c(), False)
    assert not (box.tmp / "judge.txt").exists()                        # no log yet: nothing judged
    put_impl_log(box, "f9477c5")
    w.sample(c(), False)
    text = read_judge(box)
    assert "judge_verdict: PLACE-CONGESTED" in text and "judge_threshold: 64x64" in text
    assert "place_estimate: east global 64x64" in text and "place_46_14: 1" in text
    assert w.outcome == "refused"
    assert signalled(box, box.a1.pid) == ["TERM"] and box.a1.poll() is not None
    assert box.b.poll() is None and signalled(box, box.b.pid) == []


def test_bld_watch_control__past_the_refusal_the_link_goes_on_for_the_record(box):
    w, c = watcher(box, past_refusal=True)
    put_impl_log(box, "5db05d9")
    w.sample(c(), False)
    assert "judge_verdict: PLACE-CONGESTED" in read_judge(box)
    assert box.procs.record == [] and w.outcome is None
    assert any(line.startswith("PAST-REFUSAL") for line in box.lines)


def test_bld_watch_a_placement_only_run_is_judged_and_nothing_stopped_for_its_refusal(box):
    """hw/build.sh --place-only --watch passes --judge-only: v++ ends at placement of itself, so a refusal is
    written and nothing is stopped for it; the guard still guards."""
    w, c = watcher(box, judge_only=True)
    put_impl_log(box, "f9477c5")
    w.sample(c(), False)
    assert "judge_verdict: PLACE-CONGESTED" in read_judge(box) and box.procs.record == [] and w.outcome is None
    assert any(line.startswith("JUDGE-ONLY") for line in box.lines)
    box.procs.set_mem(FLOOR - 1)
    w.sample(c(), False)
    assert [s for _p, s in box.procs.record] == ["STOP", "STOP"]


def test_bld_watch_a_passing_placement_is_written_and_nothing_stopped(box):
    w, c = watcher(box)
    put_impl_log(box, "e67967d")
    w.sample(c(), False)
    assert "judge_verdict: PASS" in read_judge(box) and box.procs.record == [] and w.outcome is None


def test_bld_watch_a_placement_not_ended_waits_and_at_the_build_end_is_unread(box):
    w, c = watcher(box)
    put_impl_log(box, "3fa9b2b")
    w.sample(c(), False)
    assert not (box.tmp / "judge.txt").exists()
    w.sample(c(), True)
    assert "judge_verdict: PLACE-UNREAD" in read_judge(box)
    assert box.procs.record == []                                     # the build is over: nothing to stop


def test_bld_watch_a_build_that_ends_with_no_implementation_log_is_unread(box):
    w, c = watcher(box)
    w.sample(c(), True)
    assert "judge_verdict: PLACE-UNREAD" in read_judge(box) and "no implementation log" in read_judge(box)


def test_bld_watch_the_threshold_given_is_the_one_used(box):
    w, c = watcher(box, threshold=8)
    put_impl_log(box, "e67967d")
    w.sample(c(), False)
    assert "judge_verdict: PLACE-CONGESTED" in read_judge(box) and "judge_threshold: 8x8" in read_judge(box)


class FakeChild:
    """v++ as the loop sees it: running for `runs` polls, then exited with `code`; its pid is session A's."""

    def __init__(self, box, runs, code=0, on_poll=None, leave=False):
        self.pid, self.box, self.runs, self.code, self.on_poll = box.sid, box, runs, code, on_poll
        self.leave = leave
        self.polls = 0
        self.returncode = None

    def poll(self):
        self.polls += 1
        if self.on_poll:
            self.on_poll(self.polls)
        if self.polls > self.runs and not self.leave:
            for p in (self.box.a1, self.box.a2):                      # v++ and its child end with it
                self.box.procs.gone(p.pid)
        if self.box.a1.poll() is not None or self.polls > self.runs:
            self.returncode = self.code
            return self.code
        return None

    def wait(self, timeout=None):
        self.returncode = self.code
        return self.code


def args_of(box, **kw):
    a = types.SimpleNamespace(out=str(box.tmp), temp_dir=str(box.tmp / "_x_hw"), vpp_log=str(box.tmp / "link.log"),
                              floor_mib=FLOOR, threshold=64, end_after_min=None, past_refusal=False, interval=30.0,
                              cmd=["v++", "-l"])
    for k, v in kw.items():
        setattr(a, k, v)
    return a


def run_loop(box, child, **kw):
    c = Clock()
    seen = {}

    def popen(cmd, **opts):
        seen.update(opts, cmd=cmd)
        return child

    code = wl.run(args_of(box, **kw), procs=box.procs, popen=popen, clock=c, sleep=c.sleep, me=box.me, uid=UID)
    with open(box.tmp / "watch.log", encoding="utf-8") as f:
        return code, seen, f.read().splitlines()


def test_bld_watch_the_loop_starts_v_plus_plus_in_a_session_of_its_own_and_ends_with_its_code(box):
    code, seen, log = run_loop(box, FakeChild(box, runs=3, code=0))
    assert seen["start_new_session"] is True and seen["cmd"] == ["v++", "-l"]
    assert log[0].startswith("WATCH-SESSION %d v++ pid %d floor 8192 MiB threshold 64x64" % (box.sid, box.sid))
    assert code == 0 and box.procs.record == []
    assert log[-1].startswith("WATCH-EXIT") and log[-1].endswith("code 0")
    assert any(line.startswith("JUDGED") and "PLACE-UNREAD" in line for line in log)   # v++ ended unplaced


def test_bld_watch_processes_left_in_the_session_after_v_plus_plus_are_stopped_and_written(box):
    code, _seen, log = run_loop(box, FakeChild(box, runs=2, code=3, leave=True))
    assert code == 3
    assert any(line.startswith("LEFT-AFTER-V++") and str(box.a2.pid) in line for line in log)
    assert box.a2.poll() is not None and box.b.poll() is None


def test_bld_watch_control__the_loop_stops_a_refused_link_and_exits_10(box):
    child = FakeChild(box, runs=50, on_poll=lambda n: n == 3 and put_impl_log(box, "5db05d9"))
    code, _seen, log = run_loop(box, child)
    assert code == wl.EXIT_REFUSED
    assert any(line.startswith("STOPPING") for line in log) and any(line.startswith("ALL-GONE") for line in log)
    assert box.a1.poll() is not None and box.b.poll() is None


def test_bld_watch_the_loop_exits_11_when_the_guard_ends_the_build(box):
    box.procs.set_mem(10)
    code, _seen, log = run_loop(box, FakeChild(box, runs=1000), end_after_min=10)
    assert code == wl.EXIT_GUARD_ENDED and any(line.startswith("GUARD-ENDED") for line in log)


def test_bld_watch_control__a_watcher_that_cannot_go_on_stops_the_build_first(box):
    """Ten samples in a row that fail: the build is stopped and the loop exits 12. And a watcher ended from outside
    (a SIGTERM to it arrives as SystemExit) stops the build in its `finally`."""
    orig = wl.Watcher.sample
    wl.Watcher.sample = lambda self, now, done: 1 / 0
    try:
        code, _seen, log = run_loop(box, FakeChild(box, runs=1000))
    finally:
        wl.Watcher.sample = orig
    assert code == wl.EXIT_WATCHER and sum(line.startswith("WATCH-ERROR") for line in log) == 10
    assert any(line.startswith("WATCH-GIVES-UP") for line in log) and box.a1.poll() is not None


def test_bld_watch_control__a_watcher_ended_from_outside_stops_the_build_in_its_finally(box):
    def ended(n):
        if n == 4:
            raise SystemExit(wl.EXIT_WATCHER)

    with pytest.raises(SystemExit):
        run_loop(box, FakeChild(box, runs=1000, on_poll=ended))
    with open(box.tmp / "watch.log", encoding="utf-8") as f:
        log = f.read()
    assert "WATCH-ENDED" in log and "ALL-GONE" in log and box.a1.poll() is not None and box.b.poll() is None


def test_bld_watch_the_command_line_refuses_without_proc_a_floor_or_a_command(capsys):
    with pytest.raises(SystemExit):
        wl.main(["run", "--out", "x", "--temp-dir", "x", "--vpp-log", "x", "--", "v++"])     # no floor
    with pytest.raises(SystemExit):
        wl.main(["run", "--out", "x", "--temp-dir", "x", "--vpp-log", "x", "--floor-mib", "8192"])   # no command
    for bad in (["--threshold", "0"], ["--end-after-min", "0"], ["--floor-mib", "-1"]):
        with pytest.raises(SystemExit):
            wl.main(["run", "--out", "x", "--temp-dir", "x", "--vpp-log", "x", "--floor-mib", "8192"] + bad
                    + ["--", "v++"])
    with pytest.raises(ValueError):
        wl.Watcher(None, "x", "x", None)
    if not os.path.isdir("/proc/self"):
        assert wl.main(["run", "--out", "x", "--temp-dir", "x", "--vpp-log", "x", "--floor-mib", "8192", "--",
                        "v++"]) == 2
        assert "WATCH-NO-PROC" in capsys.readouterr().out
        assert wl.selftest(out=lambda line: None) == 2


def test_bld_watch_the_guard_sends_cont_nowhere_but_right_after_a_term():
    """As text: SIGCONT is sent in one place, the line after a SIGTERM to the same pid in the stop."""
    with open(os.path.join(ROOT, "hw", "watch_link.py"), encoding="utf-8") as f:
        src = f.read()
    body = src[:src.index("def selftest(")]
    sends = [line.strip() for line in body.splitlines() if "send(" in line and "SIGCONT" in line]
    assert sends == ["self.send(p, SIGCONT)"], sends
    lines = [line.strip() for line in body.splitlines()]
    at = lines.index("self.send(p, SIGCONT)")
    assert lines[at - 1] == "if p not in touched and self.send(p, SIGTERM):"


def test_bld_watch_is_the_standard_library_alone_and_python_3_10():
    with open(os.path.join(ROOT, "hw", "watch_link.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read(), feature_version=(3, 10))
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    assert names <= {"argparse", "glob", "os", "signal", "subprocess", "sys", "time", "judge_place"}, names
