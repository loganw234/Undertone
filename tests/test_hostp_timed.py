"""HOSTP: E0C's timed run on the packed path, both ways; its score from the packed fields; the box's two scripts.

WHAT THIS HOLDS, on tests/test_e0c_timed.py's short case (150 trials) over a stand-in for the card that runs the
model (hw/e0c/kernel_model.py), as that file does for the default mode, which it holds unchanged:
  - `--keep-open`: ONE backend opened and closed once for the ten, ONE buffer allocated and kept, every generation's
    records and counts the model's own run of its set (`e0c.py timed-judge` PASS); each sum its parts', "open" 0
    after generation 0 and "close" 0 before the last; each generation's records.bin equal byte for byte to the
    default mode's; timed.json saying "kept_open", "parse" "shim" when the backend carries a parse (handed to
    `packed` in each generation) and "python" when it carries none, and each generation's buffer "allocated" then
    "kept";
  - a generation that does not end done under --keep-open stops the ten, with the one backend closed;
  - `score_packed` gives `score`'s counts, refuses a record read at another index (RECORD_ORDER), and counts a
    crossing strictly above the threshold, at both reads;
  - hw/e0c/routes.py reaches the standard library, host/, spec/ and model.refusal alone (tests/test_e0c_compare.py's
    own box check), and a short run of it ends "ROUTES:" with every route EQUAL and the same as parse_slot on every
    plant, the C++ route said NOT RUN; hw/e0c/box_e0.sh runs timed.py a second time, --keep-open, into its own folder.

ITS CONTROL. Under --keep-open, sets 3 and 4 exchanged in the cases folder: timed-judge reports generations 3 and 4
DIFFERENT.
"""
import contextlib
import io
import json
import os
import shutil

import pytest

from model.refusal import Refusal

from host import library as L
from hw.e0c import e0c, routes, timed
from hw.e0c.kernel_model import ModelKernel

import test_e0c_compare as EC
import test_e0c_timed as T
import test_hostp_packed as P

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def one_kernel_for_the_ten(tdir, polls_running=2):
    """The stand-in for --keep-open: one ModelKernel, which takes the next set's blob at each krn_reset (timed.py
    resets before each generation's load) and holds the words written against it, as ModelKernel does."""
    case = json.load(open(os.path.join(tdir, "timed.json"), encoding="utf-8"))
    blobs = iter([open(os.path.join(tdir, s["blob"]), "rb").read() for s in case["sets"]])
    made = []

    class Kept(ModelKernel):
        def _reset(self, b, word):
            super()._reset(b, word)
            self.blob = next(blobs, self.blob)

    def factory():
        made.append(Kept(case["profile"], b"", tuple(case["sigma"]), polls_running=polls_running))
        return made[-1]
    return factory, made


def run_kept(folder, out, polls="50", polls_running=2, parse=None):
    tdir = os.path.join(folder, "timed")
    factory, made = one_kernel_for_the_ten(tdir, polls_running)
    if parse is not None:
        inner = factory

        def factory():
            k = inner()
            k.parse_slots = parse                  # a backend that carries a parse, as the XRT backend's shim may
            return k
    with contextlib.redirect_stdout(io.StringIO()) as printed:
        code = timed.main(["--cases", tdir, "--out", out, "--polls", polls, "--keep-open"], factory=factory)
    return code, made, printed.getvalue()


def test_hostp_timed_keep_open_runs_the_ten_on_one_device_and_one_buffer(tmp_path_factory, tmp_path):
    """--keep-open, its backend carrying a parse (the library's own, counted): timed.py hands it to `packed` in
    every generation and says "shim"; the default mode's run, whose stand-in carries none, says "python"."""
    m = T.run_once(tmp_path_factory)                       # the default mode's run, as test_e0c_timed makes it
    out = str(tmp_path / "kept")
    used = []

    def counted(data, count):
        used.append(count)
        return L.parse_packed(data, count)
    code, made, printed = run_kept(m["folder"], out, parse=counted)
    assert code == 0 and printed.rstrip().split("\n")[-1].startswith("PASS e0c.timed: 10 generations")
    (k,) = made
    assert k.closed and k.runs == 10
    t = json.load(open(os.path.join(out, "timed.json"), encoding="utf-8"))
    d = json.load(open(os.path.join(m["out"], "timed.json"), encoding="utf-8"))
    assert t["kept_open"] is True and d["kept_open"] is False and (t["parse"], d["parse"]) == ("shim", "python")
    assert all(x["parse"] == "shim" for x in t["generations"]) and len(used) == 10
    allocations = [k_ for k_ in k.ops if type(k_).__name__ == "Allocate"]
    assert len(allocations) == 1
    for g, (x, y) in enumerate(zip(t["generations"], d["generations"])):
        assert x["end"] == "done" and x["sum_ns"] == sum(x["parts_ns"][p] for p in timed.SUM)
        if g > 0:
            assert x["parts_ns"]["open"] == 0
        if g < 9:
            assert x["parts_ns"]["close"] == 0
        assert x["buffer"] == ("allocated" if g == 0 else "kept") and y["buffer"] == "allocated"
        assert ("allocate" in x["trace_ns"]) == (g == 0) and {"fill", "run", "fetch"} <= set(x["trace_ns"])
        assert (x["records_sha256"], x["found"], x["noise_crossings"]) == (y["records_sha256"], y["found"],
                                                                            y["noise_crossings"])
        mine = open(os.path.join(out, "gen%d" % g, "records.bin"), "rb").read()
        theirs = open(os.path.join(m["out"], "gen%d" % g, "records.bin"), "rb").read()
        assert mine == theirs
    lines = []
    assert e0c.timed_judge(m["folder"], out, out=lines.append) == 0
    assert sum(1 for x in lines if "IDENTICAL" in x and "EQUAL" in x) == 10
    print("\n".join(lines))


def test_hostp_control_keep_open_with_sets_3_and_4_exchanged_is_reported(tmp_path_factory, tmp_path):
    m = T.made(tmp_path_factory)
    folder = str(tmp_path / "cases")
    shutil.copytree(m["folder"], folder)
    tdir = os.path.join(folder, "timed")
    a, b = os.path.join(tdir, "gen3.blob"), os.path.join(tdir, "gen4.blob")
    os.rename(a, a + ".x")
    os.rename(b, a)
    os.rename(a + ".x", b)
    out = str(tmp_path / "out")
    code, _made, _p = run_kept(folder, out)
    assert code == 0
    lines = []
    assert e0c.timed_judge(folder, out, out=lines.append) == 1
    named = [x for x in lines if "DIFFERENT" in x]
    print("CONTROL e0c timed --keep-open, sets 3 and 4 exchanged:\n" + "\n".join(named))
    assert [x.split()[1] for x in named] == ["3", "4"] and lines[-1] == "== E0C TIMED VERDICT: FAIL"


def test_hostp_timed_keep_open_stops_the_ten_at_an_end_not_done(tmp_path_factory, tmp_path):
    m = T.made(tmp_path_factory)
    out = str(tmp_path / "out")
    code, made, printed = run_kept(m["folder"], out, polls="5", polls_running=10 ** 6)
    assert code == 1 and printed.rstrip().split("\n")[-1] == "STOPPED e0c.timed: generation 0 ended deadline; 1 of 10 ran"
    (k,) = made
    t = json.load(open(os.path.join(out, "timed.json"), encoding="utf-8"))
    (x,) = t["generations"]
    assert k.closed and x["end"] == "deadline" and "reset" in x and x["parts_ns"]["close"] >= 0


def packed_of(recs):
    slots = P.slots_of(recs)
    columns, place = L.parse_packed(slots, len(recs))
    assert place is None
    return L.Packed(0, len(recs), columns)


def test_hostp_score_packed_is_score():
    case = {"trials": 40, "first_index": 64, "spacing": 128, "offsets": {"at": 63, "noise": -1}}
    recs = [dict(r, index=i) for i, r in enumerate(P.seeded(41 * 128, seed=11))]
    for threshold in (-(1 << 62), 0, 1 << 62):
        assert timed.score_packed(packed_of(recs), case, threshold) == timed.score(recs, case, threshold)
    assert timed.score(recs, case, 0)[0] not in (0, 40), "the counts are neither none nor all at threshold 0"


def test_hostp_score_packed_refuses_a_record_read_at_another_index():
    case = {"trials": 2, "first_index": 64, "spacing": 128, "offsets": {"at": 63, "noise": -1}}
    recs = [{"index": i, "epoch": 0, "flags": 0, "score": 0} for i in range(3 * 128)]
    assert timed.score_packed(packed_of(recs), case, 10) == (0, 0)
    recs[64 + 128 + 63] = dict(recs[64 + 128 + 63], index=64 + 128 + 64)
    with pytest.raises(Refusal) as e:
        timed.score_packed(packed_of(recs), case, 10)
    assert e.value.name == "RECORD_ORDER" and e.value.detail == "the record at place 255 carries index 256"


def test_hostp_score_packed_counts_a_crossing_strictly_above_at_both_reads():
    case = {"trials": 3, "first_index": 64, "spacing": 128, "offsets": {"at": 63, "noise": -1}}
    recs = [{"index": i, "epoch": 0, "flags": 0, "score": 0} for i in range(4 * 128)]

    def put(trial, name, score):
        i = case["first_index"] + case["spacing"] * trial + case["offsets"][name]
        recs[i] = dict(recs[i], score=score)

    put(0, "at", 10)
    put(0, "noise", 10)
    assert timed.score_packed(packed_of(recs), case, 10) == (0, 0)
    put(1, "at", 11)
    assert timed.score_packed(packed_of(recs), case, 10) == (1, 0)
    put(2, "noise", 11)
    assert timed.score_packed(packed_of(recs), case, 10) == (1, 1)


def test_hostp_routes_script_needs_the_standard_library_alone():
    files = [os.path.join(ROOT, "hw", "e0c", "routes.py")]
    assert EC.box_findings(files) == []
    tree, other = EC.reached(files)
    assert "host.library" in tree and "host.backend_xrt" in tree and "multiprocessing" in other
    assert not any(n.startswith("hw.e0c.e0c") or "kernel_model" in n for n in tree)


def test_hostp_routes_script_short_run_holds_every_route_to_parse_slot():
    lines = []
    assert routes.main(["--slots", "3000", "--reps", "1", "--workers", "2"], out=lines.append) == 0
    last = lines[-1]
    assert last.startswith("ROUTES: ") and "DIFFERS" not in last and last.endswith("c++ NOT RUN (no --parse)")
    for name in ("parse_slot", "iter_unpack", "python", "pool-pickled-2", "pool-shared-2"):
        assert "%s " % name in last
        assert "PLANTS %-16s 27 of 27 the same as parse_slot's" % name in lines
    assert sum(1 for x in lines if x.startswith("PLANT ")) == 27


def test_hostp_routes_script_reads_a_runs_records(tmp_path):
    recs = P.seeded(500)
    path = tmp_path / "records.bin"
    path.write_bytes(timed.canonical(recs))
    lines = []
    assert routes.main(["--records", str(path), "--slots", "400", "--reps", "1", "--workers", "none"],
                       out=lines.append) == 0
    assert lines[1].startswith("slots: the first 400 records of ") and lines[-1].startswith("ROUTES: ")
    assert routes.slots_from_records(timed.canonical(recs), 400) == P.slots_of(recs[:400])
    with pytest.raises(SystemExit):
        routes.slots_from_records(timed.canonical(recs), 501)


def test_hostp_control_routes_script_says_differ_for_a_route_that_misses_a_flag(monkeypatch):
    """A route that holds no flags, planted in the script's own table of routes: it is EQUAL on clean slots and not
    the same on the reserved-flag plants, and the last line says ROUTES-DIFFER, exit 1."""
    import test_hostp_refusals as R
    monkeypatch.setattr(routes, "route_python", R.padding_only)
    lines = []
    assert routes.main(["--slots", "600", "--reps", "1", "--workers", "none"], out=lines.append) == 1
    print("CONTROL routes, a python route that holds no flags:\n" + "\n".join(
        x for x in lines if x.startswith("PLANTS python") or x.startswith("ROUTES")))
    assert lines[-1].startswith("ROUTES-DIFFER: ") and "python " in lines[-1] and "DIFFERS" in lines[-1]
    assert "PLANTS python           19 of 27 the same as parse_slot's" in lines, "the 8 whose first bad slot is a flag"


# ------------------------------------------------------------------ routes.py's cleanup (the box's run of 2026-11-27 19:04)
#
# On the box, Linux and fork, a shared-memory segment was already unlinked when routes.py's cleanup came to it, and
# the run ended in a traceback with no ROUTES line (the lead's entry of 2026-11-28 08:24; reports/s1.log). Windows
# has no unlink of its own (SharedMemory.unlink does nothing there) and starts its workers by spawn, so neither the
# trackers nor that FileNotFoundError can happen here: these tests plant the failures in the parent's objects.

class Events:
    def __init__(self):
        self.seen = []


def planted_memory(monkeypatch, events, unlink_raises=None, close_raises_first=None):
    """multiprocessing.shared_memory.SharedMemory in the parent (the workers, spawned, have their own) replaced by a
    subclass that records each creation, close and unlink in `events`, and raises after the real step: on unlink
    `unlink_raises`, and on the first segment's close `close_raises_first`."""
    from multiprocessing import shared_memory
    real = shared_memory.SharedMemory

    class Planted(real):
        made = 0

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            Planted.made += 1
            self.number = Planted.made
            events.seen.append("segment")

        def close(self):
            super().close()
            events.seen.append("close %d" % self.number)
            if close_raises_first is not None and self.number == 1 and events.seen.count("close 1") == 1:
                raise close_raises_first          # once: the object's own __del__ closes it again, quietly

        def unlink(self):
            super().unlink()
            events.seen.append("unlink %d" % self.number)
            if unlink_raises is not None:
                raise unlink_raises
    monkeypatch.setattr(shared_memory, "SharedMemory", Planted)
    return Planted


def planted_pools(monkeypatch, events):
    import multiprocessing
    real = multiprocessing.Pool

    def pool(k):
        events.seen.append("pool")
        return real(k)
    monkeypatch.setattr(multiprocessing, "Pool", pool)


def test_hostp_routes_script_prints_its_result_before_its_cleanup(monkeypatch):
    lines = []
    real = routes.release

    def recorded(pools, shms, err=None):
        lines.append("RELEASE %d pools %d segments" % (len(pools), len(shms)))
        return real(pools, shms, err)
    monkeypatch.setattr(routes, "release", recorded)
    assert routes.main(["--slots", "600", "--reps", "1", "--workers", "2"], out=lines.append) == 0
    assert lines[-1] == "RELEASE 1 pools 2 segments" and lines[-2].startswith("ROUTES: "), lines[-2:]


def test_hostp_routes_script_keeps_its_result_when_a_segment_is_already_gone(monkeypatch, capsys):
    """The box's fault, planted: every unlink raises FileNotFoundError, as a segment a tracker had already unlinked
    did. The ROUTES line is still the last of stdout, the exit 0, each failure a CLEANUP line on stderr, and both
    segments closed and unlinked; the segments were made before any pool."""
    events = Events()
    planted_memory(monkeypatch, events, unlink_raises=FileNotFoundError(2, "No such file or directory", "/psm_planted"))
    planted_pools(monkeypatch, events)
    lines = []
    assert routes.main(["--slots", "600", "--reps", "1", "--workers", "2,3"], out=lines.append) == 0
    assert lines[-1].startswith("ROUTES: ") and "DIFFERS" not in lines[-1]
    err = [x for x in capsys.readouterr().err.split("\n") if x.startswith("CLEANUP: ")]
    assert len(err) == 2 and all(" unlink: FileNotFoundError: " in x for x in err), err
    assert events.seen[:4] == ["segment", "segment", "pool", "pool"], "every segment before any pool"
    assert sorted(events.seen[4:]) == ["close 1", "close 2", "unlink 1", "unlink 2"]


def test_hostp_routes_script_goes_on_past_a_close_that_fails(monkeypatch, capsys):
    """The first segment's close raises BufferError, as Windows' close does while a view of its buffer is held: the
    other segment is still closed, both are still unlinked, and the result stands."""
    events = Events()
    planted_memory(monkeypatch, events, close_raises_first=BufferError("cannot close exported pointers exist"))
    lines = []
    assert routes.main(["--slots", "600", "--reps", "1", "--workers", "2"], out=lines.append) == 0
    assert lines[-1].startswith("ROUTES: ")
    err = [x for x in capsys.readouterr().err.split("\n") if x.startswith("CLEANUP: ")]
    assert len(err) == 1 and " close: BufferError: cannot close exported pointers exist" in err[0]
    assert sorted(events.seen[2:]) == ["close 1", "close 2", "unlink 1", "unlink 2"]


def test_hostp_routes_release_tries_every_step_and_raises_nothing():
    import io
    done = []

    class Thing:
        def __init__(self, name, fails):
            self.name, self.fails = name, fails

        def __getattr__(self, step):
            def call():
                done.append("%s %s" % (self.name, step))
                if step in self.fails:
                    raise self.fails[step]
            return call
    pools = [Thing("p1", {"terminate": RuntimeError("gone")}), Thing("p2", {})]
    shms = [Thing("s1", {"unlink": FileNotFoundError(2, "No such file or directory")}),
            Thing("s2", {"close": BufferError("held"), "unlink": OSError("busy")})]
    err = io.StringIO()
    said = routes.release(pools, shms, err)
    assert done == ["p1 terminate", "p2 terminate", "p1 join", "p2 join", "s1 close", "s1 unlink", "s2 close",
                    "s2 unlink"]
    assert said == ["CLEANUP: pool terminate: RuntimeError: gone",
                    "CLEANUP: shared memory s1 unlink: FileNotFoundError: [Errno 2] No such file or directory",
                    "CLEANUP: shared memory s2 close: BufferError: held",
                    "CLEANUP: shared memory s2 unlink: OSError: busy"]
    assert err.getvalue() == "".join(x + "\n" for x in said)
    assert routes.release([], []) == []


def test_hostp_control_routes_with_its_old_cleanup_loses_its_exit_to_a_segment_already_gone(monkeypatch):
    """The control: the cleanup as it was on the box (each pool ended, each segment closed and unlinked, nothing
    caught), with the box's fault planted, ends the run in FileNotFoundError: the exit is lost."""
    events = Events()
    planted_memory(monkeypatch, events, unlink_raises=FileNotFoundError(2, "No such file or directory", "/psm_planted"))

    def as_it_was(pools, shms, err=None):
        for pool in pools:
            pool.terminate()
            pool.join()
        for shm in shms:
            shm.close()
            shm.unlink()
    monkeypatch.setattr(routes, "release", as_it_was)
    lines = []
    with pytest.raises(FileNotFoundError) as e:
        routes.main(["--slots", "600", "--reps", "1", "--workers", "2"], out=lines.append)
    print("CONTROL routes, the old cleanup: %s: %s; the last line printed %r" % (type(e.value).__name__, e.value,
                                                                               lines[-1][:30]))
    assert events.seen.count("unlink 1") == 1 and "unlink 2" not in events.seen, "it stopped at the first"


def test_hostp_box_e0_runs_the_timed_ten_twice_the_second_kept_open():
    text = open(os.path.join(ROOT, "hw", "e0c", "box_e0.sh"), encoding="utf-8").read()
    lines = text.split("\n")
    runs = [i for i, line in enumerate(lines) if "python3 hw/e0c/timed.py" in line and not line.lstrip().startswith("#")]
    assert len(runs) == 2
    first, second = lines[runs[0] + 1], lines[runs[1] + 1]
    assert '--out "$R/timed-kept"' in second and "--keep-open" in second and '"$R/timed-kept.log"' in second
    assert '--out "$R/timed"' in first and "--keep-open" not in first
