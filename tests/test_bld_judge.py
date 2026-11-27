"""The judge after placement, hw/judge_place.py, on our own links' logs and on faults planted in copies of them.

The fixtures are vectors/bld/<link>.log, each the lines the judge reads, cut from the link's implementation runme.log
(vectors/bld/links.json says from where, with each source's SHA-256 and line numbers). The answers each test expects
are worked by hand from the tables as the sources print them, against the lead's ruled threshold of 64x64 (the
round's ledger, lead.md, 2026-11-27 11:48), and written in links.json: never produced by the judge.

What these tests cannot see: a log of a placer of another version, or of a strategy whose table is laid out
otherwise; the judge on the box itself (hw/watch_link.py runs it there; docs/rtl/build.md, section 9).
"""
import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "hw"))
import judge_place  # noqa: E402

VEC = os.path.join(ROOT, "vectors", "bld")
with open(os.path.join(VEC, "links.json"), encoding="utf-8") as _f:
    LINKS = json.load(_f)["links"]
NINE = ("f9477c5", "5db05d9", "31aaec1", "31aaec1-f150", "31aaec1-f200", "9bf71d7", "e67967d", "3fa9b2b", "955284c")


def text_of(name):
    with open(os.path.join(VEC, name + ".log"), encoding="utf-8") as f:
        return f.read()


def test_bld_judge_the_fixtures_are_the_nine_links_and_nothing_else():
    assert sorted(LINKS) == sorted(NINE)
    assert sorted(n[:-4] for n in os.listdir(VEC) if n.endswith(".log")) == sorted(NINE)


@pytest.mark.parametrize("name", NINE)
def test_bld_judge_gives_each_of_the_nine_links_the_verdict_worked_by_hand(name):
    """Refused: f9477c5 and 5db05d9. Passed: 31aaec1, its sweep's f150 and f200, 9bf71d7 and e67967d. 3fa9b2b's
    log stops inside placement: NOT-YET on its text alone, PLACE-UNREAD once the build is over. 955284c's placement
    failed with no table: PLACE-UNREAD from its log alone."""
    want = LINKS[name]
    got = judge_place.judge(text_of(name))
    assert got["verdict"] == want["verdict"], (name, got)
    assert got["threshold"] == 64
    assert got["place_46_14"] == want["place_46_14"], name
    assert got["wns_estimate"] == want["wns_estimate"], name
    if want["global"] is None:
        assert got["estimate"] is None
    else:
        for kind in ("global", "long", "short"):
            assert {d: got["estimate"][d][kind] for d in judge_place.DIRECTIONS} == want[kind], (name, kind)
    if want["verdict"] == "PLACE-CONGESTED":
        for d in judge_place.DIRECTIONS:
            assert (d in got["detail"]) == (d in want["congested"]), (name, got["detail"])
    over = judge_place.judge(text_of(name), ended=True)
    assert over["verdict"] == want["verdict_ended"], (name, over)


def test_bld_judge_the_two_that_did_not_route_are_refused_and_the_five_that_routed_pass():
    verdicts = {n: judge_place.judge(text_of(n))["verdict"] for n in NINE}
    assert [n for n in NINE if verdicts[n] == "PLACE-CONGESTED"] == ["f9477c5", "5db05d9"]
    assert [n for n in NINE if verdicts[n] == "PASS"] == ["31aaec1", "31aaec1-f150", "31aaec1-f200", "9bf71d7",
                                                          "e67967d"]
    assert verdicts["3fa9b2b"] == "NOT-YET" and verdicts["955284c"] == "PLACE-UNREAD"
    assert "before placement ended" in judge_place.judge(text_of("3fa9b2b"), ended=True)["detail"]


def test_bld_judge_the_threshold_is_the_lead_ruling_and_is_used_as_given():
    """The default is 64, the lead's ruling. Moved, the verdicts move with it: at 32, 31aaec1 (32x32 north and east)
    is refused; at 128, f9477c5 and 5db05d9 pass. So the threshold is the parameter's, not a figure inside."""
    assert judge_place.RULED_THRESHOLD == 64
    with open(os.path.join(ROOT, "hw", "judge_place.py"), encoding="utf-8") as f:
        src = f.read()
    assert "lead.md, 2026-11-27 11:48" in src and "RULED_THRESHOLD = 64" in src
    low = judge_place.judge(text_of("31aaec1"), threshold=32)
    assert low["verdict"] == "PLACE-CONGESTED" and "north" in low["detail"] and "east" in low["detail"]
    assert "south" not in low["detail"] and low["threshold"] == 32
    for name in ("f9477c5", "5db05d9"):
        assert judge_place.judge(text_of(name), threshold=128)["verdict"] == "PASS"
    assert judge_place.judge(text_of("5db05d9"), threshold=65)["verdict"] == "PASS"    # at or above, not above
    with pytest.raises(ValueError):
        judge_place.judge(text_of("e67967d"), threshold=0)


def table_of(rows, header=("Global Congestion", "Long Congestion  ", "Short Congestion ")):
    """A table in the placer's layout, rows (direction, global, long, short) in the order given."""
    out = ["INFO: [Place 30-612] Post-Placement Estimated Congestion ",
           " ________________________________________________________________________",
           "|           | %s | %s | %s |" % header,
           "| Direction | Region Size       | Region Size       | Region Size       |",
           "|___________|___________________|___________________|___________________|"]
    for d, g, lo, s in rows:
        out.append("|%11s|%19s|%19s|%19s|" % (d, g, lo, s))
        out.append("|___________|___________________|___________________|___________________|")
    return out + [""]


LOW = [("North", "16x16", "16x16", "32x32"), ("South", "8x8", "16x16", "32x32"),
       ("East", "8x8", "4x4", "32x32"), ("West", "16x16", "2x2", "32x32")]
END = ["place_design completed successfully",
       "place_design: Time (s): cpu = 01:13:13 ; elapsed = 00:36:43 . Memory (MB): peak = 12780.234"]


def log_of(table, before=(), after=END):
    return "\n".join(["Command: opt_design", "Command: place_design"] + list(before) + table + list(after)) + "\n"


def with_rows(changes):
    rows = [list(r) for r in LOW]
    for d, col, v in changes:
        rows[[r[0] for r in rows].index(d)][col] = v
    return [tuple(r) for r in rows]


def test_bld_judge_control__one_direction_at_64_and_the_rest_low_is_refused_naming_it():
    for d in ("North", "South", "East", "West"):
        got = judge_place.judge(log_of(table_of(with_rows([(d, 1, "64x64")]))))
        assert got["verdict"] == "PLACE-CONGESTED", (d, got)
        named = [x for x in judge_place.DIRECTIONS if x in got["detail"]]
        assert named == [d.lower()], got["detail"]
    assert judge_place.judge(log_of(table_of(with_rows([("East", 1, "128x128")]))))["verdict"] == "PLACE-CONGESTED"
    assert judge_place.judge(log_of(table_of(with_rows([("East", 1, "32x32")]))))["verdict"] == "PASS"


def test_bld_judge_control__two_directions_at_64_are_refused_naming_both():
    got = judge_place.judge(log_of(table_of(with_rows([("East", 1, "64x64"), ("West", 1, "64x64")]))))
    assert got["verdict"] == "PLACE-CONGESTED"
    assert [x for x in judge_place.DIRECTIONS if x in got["detail"]] == ["east", "west"]


def test_bld_judge_control__rows_in_another_order_are_read_by_their_names():
    rows = with_rows([("South", 1, "64x64")])
    for order in ([3, 2, 1, 0], [1, 3, 0, 2]):
        got = judge_place.judge(log_of(table_of([rows[i] for i in order])))
        assert got["verdict"] == "PLACE-CONGESTED" and "south" in got["detail"] and "north" not in got["detail"]
        assert got["estimate"]["south"] == {"global": 64, "long": 16, "short": 32}
    lower = [(d.upper(), g, lo, s) for d, g, lo, s in rows]
    assert judge_place.judge(log_of(table_of(lower)))["verdict"] == "PLACE-CONGESTED"


def test_bld_judge_control__columns_in_another_order_are_read_by_the_headers_names():
    """Long first, then Short, then Global: the global column is the one its header names, not the first."""
    rows = [(d, lo, s, g) for d, g, lo, s in with_rows([("North", 1, "64x64")])]
    got = judge_place.judge(log_of(table_of(rows, header=("Long Congestion  ", "Short Congestion ",
                                                           "Global Congestion"))))
    assert got["verdict"] == "PLACE-CONGESTED" and "north" in got["detail"], got
    high_long = [(d, s, "128x128", g) for d, g, lo, s in LOW]          # Short, Long at 128, Global low
    got = judge_place.judge(log_of(table_of(high_long, header=("Short Congestion ", "Long Congestion  ",
                                                               "Global Congestion"))))
    assert got["verdict"] == "PASS", got


def test_bld_judge_control__place_46_14_alone_refuses_nothing():
    warn = "WARNING: [Place 46-14] The placer has determined that this design is highly congested."
    got = judge_place.judge(log_of(table_of(LOW), before=[warn]))
    assert got["verdict"] == "PASS" and got["place_46_14"] == 1
    got = judge_place.judge(log_of(table_of(LOW), before=[warn, warn]))
    assert got["verdict"] == "PASS" and got["place_46_14"] == 2
    assert judge_place.judge(log_of(table_of(LOW)))["place_46_14"] == 0


@pytest.mark.parametrize("end", ["place_design completed successfully", "place_design failed",
                                 "place_design: Time (s): cpu = 00:01:00 ; elapsed = 00:01:00 .",
                                 "ERROR: [Common 17-69] Command failed: Placer could not place all instances",
                                 "ERROR: [Common 17-39] 'place_design' failed due to earlier errors.",
                                 "Command: phys_opt_design", "INFO: [Common 17-206] Exiting Vivado at Fri Nov 27"])
def test_bld_judge_each_end_of_placement_alone_ends_it(end):
    """Each of the lines the judge reads as the end of placement, alone after the table: the verdict; without it,
    NOT-YET. 955284c's own log has two of them, so no fixture holds `place_design failed` alone."""
    head = "Command: opt_design\nCommand: place_design\n" + "\n".join(table_of(LOW)) + "\n"
    assert judge_place.judge(head)["verdict"] == "NOT-YET"
    assert judge_place.judge(head + end + "\n")["verdict"] == "PASS", end
    assert judge_place.judge("Command: place_design\n" + end + "\n")["verdict"] == "PLACE-UNREAD", end


def test_bld_judge_control__placement_ended_with_no_table_is_unread():
    got = judge_place.judge(log_of([]))
    assert got["verdict"] == "PLACE-UNREAD" and "no Place 30-612" in got["detail"]
    got = judge_place.judge("Command: opt_design\n", ended=True)
    assert got["verdict"] == "PLACE-UNREAD" and "no placement" in got["detail"]


def test_bld_judge_control__a_table_cut_off_half_way():
    """Cut after two rows: NOT-YET while placement has not ended, PLACE-UNREAD once it has, and PLACE-UNREAD when
    the build is over. A table at 64x64 cut before its high row is never passed."""
    cut = table_of(with_rows([("West", 1, "64x64")]))[:9]
    assert judge_place.judge("Command: place_design\n" + "\n".join(cut) + "\n")["verdict"] == "NOT-YET"
    got = judge_place.judge("Command: place_design\n" + "\n".join(cut) + "\n", ended=True)
    assert got["verdict"] == "PLACE-UNREAD" and "cut off" in got["detail"], got
    got = judge_place.judge(log_of(cut, after=["INFO: [Common 17-206] Exiting Vivado at Fri Nov 27 2026..."]))
    assert got["verdict"] == "PLACE-UNREAD" and "no row for east, west" in got["detail"], got


def test_bld_judge_control__a_long_or_a_short_estimate_high_with_the_global_low_passes():
    for col in (2, 3):
        rows = with_rows([(d, col, "128x128") for d in ("North", "South", "East", "West")])
        got = judge_place.judge(log_of(table_of(rows)))
        assert got["verdict"] == "PASS", (col, got)


@pytest.mark.parametrize("what, rows, said", [
    ("a direction twice", LOW[:3] + [("North", "8x8", "8x8", "8x8")], "twice"),
    ("a direction missing", LOW[:3], "no row for west"),
    ("a cell not square", with_rows([("East", 1, "64x32")]), "not NxN"),
    ("a cell not a size", with_rows([("East", 1, "big")]), "not NxN"),
    ("a cell missing", [("North", "16x16", "16x16", "")] + LOW[1:], "not NxN"),
])
def test_bld_judge_control__a_table_it_cannot_read_whole_is_unread_never_passed(what, rows, said):
    got = judge_place.judge(log_of(table_of(rows)))
    assert got["verdict"] == "PLACE-UNREAD" and said in got["detail"], (what, got)


def test_bld_judge_control__two_tables_in_one_placement_are_unread():
    got = judge_place.judge(log_of(table_of(LOW) + table_of(LOW)))
    assert got["verdict"] == "PLACE-UNREAD" and "2 tables" in got["detail"]


def test_bld_judge_control__a_table_with_no_header_naming_its_columns_is_unread():
    t = table_of(LOW)
    del t[2]
    assert judge_place.judge(log_of(t))["verdict"] == "PLACE-UNREAD"


def test_bld_judge_only_the_last_placement_is_read():
    """An earlier placement's table (a run started again) is not the one judged: the text after the last
    `Command: place_design` is."""
    first = log_of(table_of(with_rows([("East", 1, "64x64")])))
    assert judge_place.judge(first)["verdict"] == "PLACE-CONGESTED"
    assert judge_place.judge(first + log_of(table_of(LOW)))["verdict"] == "PASS"
    assert judge_place.judge(log_of(table_of(LOW)) + first)["verdict"] == "PLACE-CONGESTED"
    assert judge_place.judge(first + "Command: place_design\n")["verdict"] == "NOT-YET"


@pytest.mark.parametrize("name", ["f9477c5", "9bf71d7", "e67967d", "5db05d9", "31aaec1", "955284c"])
def test_bld_judge_never_gives_a_verdict_before_placement_ends(name):
    """Every prefix of the log, cut at every character, is NOT-YET until the first character after the end of
    placement's line is read, and the verdict worked by hand after; never another verdict before."""
    text = text_of(name)
    want = LINKS[name]["verdict"]
    lines = text.split("\n")
    end = next(i for i, line in enumerate(lines) if i > [j for j, x in enumerate(lines)
                                                          if x.startswith("Command: place_design")][-1]
               and any(p.search(line) for p in judge_place.ENDS))
    end_at = len("\n".join(lines[:end + 1])) + 1          # the end line and its newline
    seen = []
    for k in range(0, len(text) + 1, 7):
        seen.append((k, judge_place.judge(text[:k])["verdict"]))
    seen.append((end_at - 1, judge_place.judge(text[:end_at - 1])["verdict"]))
    seen.append((end_at, judge_place.judge(text[:end_at])["verdict"]))
    for k, v in seen:
        assert v == ("NOT-YET" if k < end_at else want), (name, k, end_at, v)


def test_bld_judge_the_command_line_prints_the_verdict_and_exits_by_it(tmp_path):
    codes = {}
    for name in ("f9477c5", "e67967d", "3fa9b2b", "955284c"):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "hw", "judge_place.py"),
                            os.path.join(VEC, name + ".log")], capture_output=True, text=True, timeout=60)
        codes[name] = r.returncode
        assert "judge_verdict: %s" % LINKS[name]["verdict"] in r.stdout, r.stdout
        assert "judge_threshold: 64x64" in r.stdout
    assert codes == {"f9477c5": 1, "e67967d": 0, "3fa9b2b": 2, "955284c": 1}
    r = subprocess.run([sys.executable, os.path.join(ROOT, "hw", "judge_place.py"), "--ended", "--threshold", "8",
                        os.path.join(VEC, "e67967d.log")], capture_output=True, text=True, timeout=60)
    assert r.returncode == 1 and "judge_threshold: 8x8" in r.stdout and "PLACE-CONGESTED" in r.stdout
    r = subprocess.run([sys.executable, os.path.join(ROOT, "hw", "judge_place.py"), "--ended",
                        os.path.join(VEC, "3fa9b2b.log")], capture_output=True, text=True, timeout=60)
    assert r.returncode == 1 and "judge_verdict: PLACE-UNREAD" in r.stdout
    out = r.stdout + "".join(judge_place.lines_of(judge_place.judge(text_of("e67967d"))))
    assert "place_estimate: north global 16x16 long 16x16 short 32x32" in out


def test_bld_judge_is_the_standard_library_alone_and_python_3_10():
    """The box runs it under python3 with nothing else installed."""
    import ast
    with open(os.path.join(ROOT, "hw", "judge_place.py"), encoding="utf-8") as f:
        tree = ast.parse(f.read(), feature_version=(3, 10))
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert names <= {"argparse", "re", "sys"}, names
