#!/usr/bin/env python3
"""The watcher of a link on the box: start v++ in a session of its own, judge its placement when placement ends,
stop it on a refusal, and pause it when the box's memory runs low. Parcel BLD, round 6; docs/rtl/build.md.

    python3 hw/watch_link.py run --out DIR --temp-dir DIR --vpp-log FILE --floor-mib F [--threshold N]
                                 [--end-after-min M] [--past-refusal] [--judge-only] [--interval S] -- v++ <args>

--judge-only is for a placement-only run (hw/build.sh --place-only), which ends at placement of itself: the
verdict is written and nothing is stopped for it; the guard still guards.
    python3 hw/watch_link.py selftest

hw/build.sh runs `run` in place of its v++ line when it is given --watch. Linux only: it reads /proc.

THE SESSION. v++ is started with start_new_session, so it calls setsid before it runs: its session's id is its own
pid, known without a search, and the session holds v++ and every process it starts, and nothing else (not
build.sh, not this watcher, not the shell that started the build). Every signal goes to one pid at a time, and only
after that pid's /proc/<pid>/stat is read again and shows that session, /proc/<pid>/status shows the watcher's own
uid, and the pid is not the watcher's own. A process of another session is never signalled.

ITS LOOP, every --interval seconds (30): read MemAvailable from /proc/meminfo; the guard; find
<temp-dir>/link/vivado/vpl/prj/prj.runs/impl_*/runme.log and judge it (hw/judge_place.py). The first verdict that
is not NOT-YET is written to <out>/judge.txt. On a refusal, unless --past-refusal, the build is stopped: SIGTERM then
SIGCONT to each pid of the session (so a paused process takes the TERM), the session listed again every 5 s for
120 s and any new pid signalled the same, then SIGKILL to any left, and each pid checked gone. With --past-refusal
the refusal is written and the link goes on, for the record. When v++ exits the log is judged once more as ended,
if no verdict was written.

THE GUARD. Below the floor (MiB of MemAvailable, required, no default) every pid of the session is sent SIGSTOP and
checked in state T, and the pids and the command that resumes them are written. The guard never sends SIGCONT: the
lead resumes, `kill -CONT <pids>`. Above the floor it does nothing. A resume it sees (a paused pid out of state T)
is written, and the next sample under the floor pauses again. With --end-after-min M, a build paused by the guard
that has stayed under the floor for M minutes since its pause is ended, by the stop above (DEBRIS-M's term of
2026-11-27: ten minutes). Without it a paused build is never ended.

WHAT IT WRITES: <out>/watch.log, appended (first WATCH-SESSION <sid>, then a line a sample and each action with
its pids and time); <out>/judge.txt; v++'s own output to --vpp-log. Its exit code: v++'s own; 10 when it stopped the
build on a refusal; 11 when the guard ended it; 12 when the watcher itself ended the build because it could not go
on (an error in ten samples running, or a SIGTERM to the watcher). If the watcher ends in Python any other way than
v++'s exit, its `finally` stops the build first: a build is never left unwatched by a watcher that ended in Python.

WHAT IT CANNOT SEE: a process that leaves the session (calls setsid itself; none of Vitis's did in round 5, BELIEVED
from the lead's stops by session, trap 24); memory between samples; other users' memory but as MemAvailable shows
it. A watcher killed outright (SIGKILL, the OOM killer) leaves v++ running unwatched in its session, whose id is
the first line of watch.log. The packaging step before v++ is not watched. On the desktop, which has no POSIX
session, its tests build a /proc of their own; `selftest`, on the box, is what holds it with real sessions and
signals.
"""
import argparse
import glob
import os
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge_place  # noqa: E402

# Linux's numbers, for a platform whose signal module lacks a name (this desktop has no SIGSTOP or SIGCONT).
SIGTERM = int(getattr(signal, "SIGTERM", 15))
SIGKILL = int(getattr(signal, "SIGKILL", 9))
SIGSTOP = int(getattr(signal, "SIGSTOP", 19))
SIGCONT = int(getattr(signal, "SIGCONT", 18))
NAMES = {SIGTERM: "TERM", SIGKILL: "KILL", SIGSTOP: "STOP", SIGCONT: "CONT"}

EXIT_REFUSED, EXIT_GUARD_ENDED, EXIT_WATCHER = 10, 11, 12
IMPL_LOGS = os.path.join("link", "vivado", "vpl", "prj", "prj.runs", "impl_*", "runme.log")


class Procs:
    """The box's processes and memory, read from a /proc folder; signals sent through `kill`."""

    def __init__(self, root="/proc", kill=os.kill):
        self.root = root
        self.kill = kill

    def pids(self):
        try:
            names = os.listdir(self.root)
        except OSError:
            return []
        return sorted(int(n) for n in names if n.isdigit())

    def stat(self, pid):
        """(state, session) of a pid, or None if it is gone."""
        try:
            with open(os.path.join(self.root, str(pid), "stat"), encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            return None
        rest = text[text.rfind(")") + 1:].split()
        if len(rest) < 4:
            return None
        return rest[0], int(rest[3])

    def uid(self, pid):
        try:
            with open(os.path.join(self.root, str(pid), "status"), encoding="utf-8", errors="replace") as f:
                for line in f:
                    if line.startswith("Uid:"):
                        return int(line.split()[1])
        except (OSError, ValueError, IndexError):
            return None
        return None

    def mem_available_mib(self):
        try:
            with open(os.path.join(self.root, "meminfo"), encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemAvailable:"):
                        return int(line.split()[1]) // 1024
        except (OSError, ValueError, IndexError):
            return None
        return None

    def signal(self, pid, sig):
        self.kill(pid, sig)


class Session:
    """One session's processes, as the watcher may touch them: the session's own, of its own uid, never itself."""

    def __init__(self, procs, sid, me, uid, log):
        self.procs, self.sid, self.me, self.uid, self.log = procs, sid, me, uid, log
        self.sent = []                                   # (pid, signal) in the order sent

    def ours(self, pid):
        """A live process of the session, of our uid, not the watcher. A zombie (Z, X) is gone: it has ended, and
        only its parent's wait remains (v++ itself, the watcher's child, is one until the watcher waits)."""
        st = self.procs.stat(pid)
        return st is not None and st[0] not in ("Z", "X") and st[1] == self.sid and pid != self.me \
            and self.procs.uid(pid) == self.uid

    def pids(self):
        return [p for p in self.procs.pids() if self.ours(p)]

    def send(self, pid, sig):
        """Signal one pid, after reading again that it is ours. Returns whether it was sent."""
        if not self.ours(pid):
            return False
        try:
            self.procs.signal(pid, sig)
        except (OSError, ProcessLookupError):
            return False
        self.sent.append((pid, sig))
        return True

    def pause(self, now):
        """SIGSTOP to each pid, then each checked in state T. Never SIGCONT. Returns the pids stopped."""
        pids = [p for p in self.pids() if self.send(p, SIGSTOP)]
        late = [p for p in pids if (self.procs.stat(p) or ("gone", 0))[0] not in ("T", "gone")]
        self.log("GUARD-PAUSE-SENT %s pids %s%s" % (stamp(now), " ".join(map(str, pids)) or "none",
                                                     (" not yet in T: %s" % " ".join(map(str, late))) if late else ""))
        return pids

    def stop(self, now, clock, sleep, bound=120.0, every=5.0):
        """End the session: TERM then CONT to each pid, the session listed again every `every` seconds for `bound`
        seconds with any new pid signalled the same, then KILL to any left. Returns whether every pid is gone."""
        touched = set()
        deadline = clock() + bound
        while True:
            for p in self.pids():
                if p not in touched and self.send(p, SIGTERM):
                    self.send(p, SIGCONT)
                    touched.add(p)
            alive = [p for p in touched if self.ours(p)]
            fresh = [p for p in self.pids() if p not in touched]
            if not alive and not fresh:
                break
            if clock() >= deadline:
                break
            sleep(every)
        for p in self.pids():
            self.send(p, SIGKILL)
            touched.add(p)
        if self.pids():
            sleep(every)
        left = self.pids()
        self.log("%s %s pids %s" % ("ALL-GONE" if not left else "STOP-INCOMPLETE", stamp(now),
                                    " ".join(map(str, sorted(touched))) or "none")
                 + ((" left %s" % " ".join(map(str, left))) if left else ""))
        return not left


def stamp(t):
    return time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(t))


class Watcher:
    """The loop's state, one sample at a time: `sample(now, done)`."""

    def __init__(self, session, out, temp_dir, floor_mib, threshold=judge_place.RULED_THRESHOLD, end_after_min=None,
                 past_refusal=False, clock=time.time, sleep=time.sleep, log=None, judge_only=False):
        if floor_mib is None or floor_mib < 0:
            raise ValueError("the guard's floor is required, in MiB")
        self.judge_only = judge_only
        self.s, self.out, self.temp_dir = session, out, temp_dir
        self.floor, self.threshold, self.end_after = floor_mib, threshold, end_after_min
        self.past_refusal, self.clock, self.sleep = past_refusal, clock, sleep
        self.log = log or session.log
        self.paused = None          # the pids the guard stopped, while it holds them paused
        self.paused_at = None
        self.under_since = None
        self.verdict = None
        self.outcome = None         # None while the build runs; "refused", "guard-ended" when the watcher ended it

    def sample(self, now, done):
        mem = self.s.procs.mem_available_mib()
        n = len(self.s.pids())
        self.log("SAMPLE %s MemAvailable_MiB %s session_pids %d verdict %s%s" % (
            stamp(now), mem if mem is not None else "unread", n,
            self.verdict["verdict"] if self.verdict else "NOT-YET", " paused" if self.paused else ""))
        if not done:
            self.guard(now, mem)
        if self.outcome is None:
            self.judge(now, done)

    def guard(self, now, mem):
        if self.paused is not None:
            back = [p for p in self.paused if (self.s.procs.stat(p) or ("gone", 0))[0] not in ("T", "gone")]
            if back:
                self.log("GUARD-RESUMED-SEEN %s pids %s" % (stamp(now), " ".join(map(str, back))))
                self.paused, self.paused_at = None, None
        if mem is None:
            self.log("GUARD-UNREAD %s: no MemAvailable in meminfo; nothing done" % stamp(now))
            return
        if mem >= self.floor:
            self.under_since = None
            return
        if self.under_since is None:
            self.under_since = now
        if self.paused is not None:
            stray = [p for p in self.s.pids() if p not in self.paused
                     and (self.s.procs.stat(p) or ("gone", 0))[0] != "T"]
            more = [p for p in stray if self.s.send(p, SIGSTOP)]
            if more:
                self.paused.extend(more)
                self.log("GUARD-PAUSED-MORE %s pids %s; to resume: kill -CONT %s" % (
                    stamp(now), " ".join(map(str, more)), " ".join(map(str, self.paused))))
        if self.paused is None:
            pids = self.s.pause(now)
            self.paused, self.paused_at = pids, now
            self.log("GUARD-PAUSED %s MemAvailable %d MiB floor %d MiB pids %s; to resume: kill -CONT %s" % (
                stamp(now), mem, self.floor, " ".join(map(str, pids)) or "none", " ".join(map(str, pids))))
            return
        since = max(self.paused_at, self.under_since)
        if self.end_after is not None and now - since >= self.end_after * 60:
            self.log("GUARD-ENDED %s: paused and under the floor for %d min; the build is ended" % (
                stamp(now), self.end_after))
            self.s.stop(now, self.clock, self.sleep)
            self.outcome = "guard-ended"

    def judge(self, now, done):
        if self.verdict is not None:
            return
        logs = sorted(glob.glob(os.path.join(self.temp_dir, IMPL_LOGS)))
        results = []
        for path in logs:
            with open(path, encoding="utf-8", errors="replace") as f:
                results.append((path, judge_place.judge(f.read(), ended=done, threshold=self.threshold)))
        if not results:
            if not done:
                return
            results = [("none", judge_place.judge("", ended=True, threshold=self.threshold))]
            results[0][1]["detail"] = "no implementation log under %s (%s)" % (self.temp_dir, results[0][1]["detail"])
        refused = [r for r in results if r[1]["verdict"] in judge_place.REFUSALS]
        if refused:
            path, result = refused[0]
        elif all(r[1]["verdict"] == judge_place.PASS for r in results):
            path, result = results[0]
        else:
            return
        self.verdict = result
        with open(os.path.join(self.out, "judge.txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(judge_place.lines_of(result) + ["judge_log: %s" % path, "judge_time: %s" % stamp(now)])
                    + "\n")
        self.log("JUDGED %s %s: %s (%s)" % (stamp(now), result["verdict"], result["detail"], path))
        if result["verdict"] in judge_place.REFUSALS:
            if self.judge_only:
                self.log("JUDGE-ONLY %s: a placement-only run ends at placement; nothing is stopped for it" % stamp(now))
            elif self.past_refusal:
                self.log("PAST-REFUSAL %s: the lead's flag; the link goes on, for the record" % stamp(now))
            elif not done:
                self.log("STOPPING %s %s" % (stamp(now), result["verdict"]))
                self.s.stop(now, self.clock, self.sleep)
                self.outcome = "refused"


def run(a, procs=None, popen=subprocess.Popen, clock=time.time, sleep=time.sleep, me=None, uid=None):
    """Start v++ in its own session and watch it to its end. Returns the exit code. `me` and `uid` are the
    watcher's own pid and uid unless a test gives others."""
    os.makedirs(a.out, exist_ok=True)
    watch_log = open(os.path.join(a.out, "watch.log"), "a", encoding="utf-8", newline="\n")

    def log(line):
        watch_log.write(line + "\n")
        watch_log.flush()
        print(line, flush=True)

    procs = procs or Procs()
    uid = getattr(os, "getuid", lambda: None)() if uid is None else uid
    me = os.getpid() if me is None else me
    vpp_log = open(a.vpp_log, "w", encoding="utf-8", newline="\n")
    child = popen(a.cmd, stdout=vpp_log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
    sid = child.pid
    s = Session(procs, sid, me, uid, log)
    judge_only = getattr(a, "judge_only", False)
    w = Watcher(s, a.out, a.temp_dir, a.floor_mib, a.threshold, a.end_after_min, a.past_refusal, clock, sleep, log,
                judge_only=judge_only)
    log("WATCH-SESSION %d v++ pid %d floor %d MiB threshold %dx%d end-after %s past-refusal %s judge-only %s "
        "started %s" % (sid, child.pid, a.floor_mib, a.threshold, a.threshold,
                        "%d min" % a.end_after_min if a.end_after_min is not None else "never",
                        "yes" if a.past_refusal else "no", "yes" if judge_only else "no", stamp(clock())))

    def on_term(_signum, _frame):
        raise SystemExit(EXIT_WATCHER)

    before = None
    try:
        before = signal.signal(signal.SIGTERM, on_term)
    except (ValueError, AttributeError):
        pass
    clean = False
    errors = 0
    code = None
    try:
        while True:
            done = child.poll() is not None
            try:
                w.sample(clock(), done)
                errors = 0
            except Exception as e:  # the loop goes on; ten in a row end the build
                errors += 1
                log("WATCH-ERROR %s %r" % (stamp(clock()), e))
                if errors >= 10:
                    log("WATCH-GIVES-UP %s: ten samples in a row failed; the build is stopped" % stamp(clock()))
                    s.stop(clock(), clock, sleep)
                    code = EXIT_WATCHER
                    clean = True
                    break
            if w.outcome is not None:
                try:
                    child.wait(timeout=60)
                except subprocess.TimeoutExpired:
                    log("V++-STILL-THERE %s pid %d after the stop" % (stamp(clock()), child.pid))
                code = EXIT_REFUSED if w.outcome == "refused" else EXIT_GUARD_ENDED
                clean = True
                break
            if done:
                left = s.pids()
                if left:
                    log("LEFT-AFTER-V++ %s pids %s; stopped" % (stamp(clock()), " ".join(map(str, left))))
                    s.stop(clock(), clock, sleep)
                code = child.returncode
                clean = True
                break
            sleep(a.interval)
    finally:
        if not clean:
            log("WATCH-ENDED %s: the watcher ended before v++; the build stopped with it" % stamp(clock()))
            s.stop(clock(), clock, sleep)
            code = EXIT_WATCHER
        log("WATCH-EXIT %s code %s" % (stamp(clock()), code))
        vpp_log.close()
        watch_log.close()
        if before is not None:
            signal.signal(signal.SIGTERM, before)
    return code


def selftest(out=print):
    """The real thing, on the box: two sessions of sleeping processes this test starts, the guard's pause and the
    stop by session, with real setsid, SIGSTOP, SIGCONT and SIGTERM. Returns 0 when all of it holds."""
    if not os.path.isdir("/proc/self") or not hasattr(os, "setsid"):
        out("SELFTEST-REFUSED: no /proc and no POSIX sessions here; run it on the box")
        return 2
    sleeper = "import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(300)']);" \
              " time.sleep(300)"
    a1 = subprocess.Popen([sys.executable, "-c", sleeper], start_new_session=True)
    b = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(300)"], start_new_session=True)
    failures = []
    lines = []
    procs = Procs()
    try:
        time.sleep(2)
        sa = Session(procs, a1.pid, os.getpid(), os.getuid(), lines.append)
        in_a = sa.pids()
        if len(in_a) != 2 or a1.pid not in in_a:
            failures.append("session A holds %r, not the two processes started in it" % in_a)
        if b.pid in in_a or os.getpid() in in_a:
            failures.append("session A's list holds another session's pid or the test's own")

        class Mem(Procs):
            level = 10 ** 6

            def mem_available_mib(self):
                return self.level

        mem = Mem()
        sm = Session(mem, a1.pid, os.getpid(), os.getuid(), lines.append)
        w = Watcher(sm, "/nonexistent", "/nonexistent", 1000, log=lines.append, sleep=time.sleep)
        w.guard(time.time(), mem.mem_available_mib())
        if sm.sent:
            failures.append("above the floor the guard sent %r" % sm.sent)
        mem.level = 10
        w.guard(time.time(), mem.mem_available_mib())
        time.sleep(1)
        states = {p: (procs.stat(p) or ("gone",))[0] for p in in_a + [b.pid]}
        if any(states[p] != "T" for p in in_a):
            failures.append("below the floor session A is not all stopped: %r" % states)
        if states[b.pid] == "T":
            failures.append("session B was stopped")
        for _ in range(3):
            w.guard(time.time(), mem.mem_available_mib())
        mem.level = 10 ** 6
        w.guard(time.time(), mem.mem_available_mib())
        time.sleep(1)
        if any(sig == SIGCONT for _p, sig in sm.sent):
            failures.append("the guard sent SIGCONT")
        if any((procs.stat(p) or ("gone",))[0] != "T" for p in in_a):
            failures.append("session A was resumed by something but the lead")
        if any(p == b.pid for p, _sig in sm.sent):
            failures.append("a signal went to session B")
        gone = sa.stop(time.time(), time.time, time.sleep, bound=20, every=1)
        a1.wait(timeout=30)
        if not gone or sa.pids():
            failures.append("session A was not all gone after the stop: %r" % sa.pids())
        if b.poll() is not None:
            failures.append("session B ended with session A")
        if any(p == b.pid for p, _sig in sa.sent):
            failures.append("the stop signalled session B")
    finally:
        for p in (a1, b):
            if p.poll() is None:
                p.kill()
                p.wait(timeout=30)
    for line in lines:
        out("  " + line)
    for f in failures:
        out("SELFTEST-FAILED: " + f)
    out("SELFTEST-PASS: two sessions, the guard's pause and the stop each held by session" if not failures
        else "SELFTEST-FAILED: %d" % len(failures))
    return 0 if not failures else 1


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = []
    if "--" in argv:
        at = argv.index("--")
        argv, cmd = argv[:at], argv[at + 1:]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="what", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out", required=True)
    r.add_argument("--temp-dir", required=True)
    r.add_argument("--vpp-log", required=True)
    r.add_argument("--floor-mib", type=int, required=True)
    r.add_argument("--threshold", type=int, default=judge_place.RULED_THRESHOLD)
    r.add_argument("--end-after-min", type=int, default=None)
    r.add_argument("--past-refusal", action="store_true")
    r.add_argument("--judge-only", action="store_true", help="a placement-only run: judge and write, stop nothing")
    r.add_argument("--interval", type=float, default=30.0)
    sub.add_parser("selftest")
    a = ap.parse_args(argv)
    if a.what == "selftest":
        return selftest()
    if not cmd:
        ap.error("the command to watch comes after --")
    if a.floor_mib < 0 or a.threshold < 1 or (a.end_after_min is not None and a.end_after_min < 1):
        ap.error("the floor is MiB, at least 0; the threshold at least 1; the minutes at least 1")
    if not os.path.isdir("/proc/self"):
        print("REFUSED: WATCH-NO-PROC: the watcher reads /proc, which this machine has not")
        return 2
    a.cmd = cmd
    return run(a)


if __name__ == "__main__":
    sys.exit(main())
