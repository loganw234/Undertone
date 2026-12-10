"""The replay's rows of the bench manifest, its mutants, and the rule that no earlier mutant moved. Parcel RTL-R.

The second size runs the benches; this, in the first size, holds what can be held without a simulator:
  - the replay's rows as the ruled design draws them (lead.md, 2026-12-02 08:28): the five rows of the kernel's
    block, the hole at 0xE38 kept, the four names at their codes;
  - its six bench rows: the replay alone under each profile, through krnl_small under each, the packaged top under
    both, and the host library's replay call over the packaged top under both (E3C's Q10), each built from the
    packaged kernel's own sources;
  - its twenty-one mutants by name, the brief's seven faults among them, each naming tests its module has;
  - EVERY mutant of the manifest on the two files the replay changed (rtl/krnl/undertone_krnl.sv and
    rtl/krnl/krnl_small.sv) applies to the tree: each `old` of its edits occurs exactly once when its turn comes.
    That is the rule of the brief held early: no existing mutant needed re-expressing (the gate's second size says
    MUTANT-DOES-NOT-APPLY otherwise, after twenty minutes).

WHAT THIS CANNOT SEE: whether any bench passes, or any mutant fails as named. Those are the second size's.
"""
import ast
import os
import tomllib

from spec import constants as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, "rtl", "tb", "benches.toml")
KERNEL = "rtl/krnl/undertone_krnl.sv"
SMALL = "rtl/krnl/krnl_small.sv"

ROWS = {"rtlr-replay-s16x1": ("krnl_replay", "bench_rtlr_replay", ["s16x1"]),
        "rtlr-replay-s24x3": ("krnl_replay", "bench_rtlr_replay", ["s24x3"]),
        "rtlr-krnl-s16x1": ("krnl_small", "bench_rtlr_krnl", ["s16x1"]),
        "rtlr-krnl-s24x3": ("krnl_small", "bench_rtlr_krnl", ["s24x3"]),
        "rtlr-first": ("undertone_krnl", "bench_rtlr_first", ["s16x1", "s24x3"]),
        "rtlr-host": ("undertone_krnl", "bench_rtlr_host", ["s16x1", "s24x3"])}
MUTANTS = {
    "rtlr-replay-s16x1": ["a-frame-skipped", "a-beat-read-twice-at-a-burst-edge", "samples-big-endian",
                          "first-frame-ignored", "read-error-taken", "page-rule-dropped", "credit-ignored"],
    "rtlr-replay-s24x3": ["channels-0-and-1-swapped", "a-frame-offered-twice", "late-not-counted", "rlast-not-checked",
                          "stops-never", "replay-alignment-checked-above-bit-0", "size-not-rounded-to-a-beat"],
    "rtlr-krnl-s16x1": ["replay-start-runs-the-noise", "read-fault-not-latched", "done-before-the-reads",
                        "replay-buffer-taken-while-running"],
    "rtlr-krnl-s24x3": ["noise-start-reads-memory", "stopped-ignored-by-the-kernel", "krn-reset-keeps-the-replay"],
    "rtlr-first": [],
    "rtlr-host": []}
# The brief's seven faults, each a mutant: a frame skipped; a frame repeated at a burst's edge; samples in the wrong
# byte order; a read from the wrong address; a read error not refused; the noise table's frames offered in replay's
# place; under s24x3, two channels swapped.
BRIEFS_SEVEN = {"a-frame-skipped": "rtlr-replay-s16x1", "a-beat-read-twice-at-a-burst-edge": "rtlr-replay-s16x1",
                "samples-big-endian": "rtlr-replay-s16x1", "first-frame-ignored": "rtlr-replay-s16x1",
                "read-error-taken": "rtlr-replay-s16x1", "replay-start-runs-the-noise": "rtlr-krnl-s16x1",
                "channels-0-and-1-swapped": "rtlr-replay-s24x3"}


def manifest():
    with open(MANIFEST, "rb") as f:
        return tomllib.load(f)["bench"]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def cocotb_tests(module):
    """The functions under @cocotb.test() in rtl/tb/<module>.py, read from its source."""
    tree = ast.parse(read("rtl/tb/%s.py" % module))
    out = []
    for node in tree.body:
        if isinstance(node, ast.AsyncFunctionDef) and any(
                isinstance(d, ast.Call) and getattr(d.func, "attr", None) == "test" for d in node.decorator_list):
            out.append(node.name)
    return out


def applies(text, edits):
    """None when every edit's `old` occurs exactly once at its turn; else the first that does not."""
    for old, new in edits:
        if text.count(old) != 1:
            return old
        text = text.replace(old, new)
    return None


def test_rtl_r_the_rows_are_the_ruled_designs():
    assert C.REGISTERS["rpl_mode"] == (0xE3C, "rw", 1)
    assert C.REGISTERS["rpl_buffer"] == (0xE40, "rw", 2)
    assert C.REGISTERS["rpl_size"] == (0xE48, "rw", 2)
    assert C.REGISTERS["rpl_first"] == (0xE50, "rw", 2)
    assert C.REGISTERS["rpl_late"] == (0xE58, "ro", 2)
    assert [C.REFUSAL_CODES[n] for n in ("REPLAY_ALIGN", "REPLAY_SIZE", "REPLAY_OVERLAP", "MEMORY_READ")] == [57, 58, 59, 60]
    # The hole an earlier bench holds (bench_krnl_small's refused_at_the_edge, cap_record_queue + 4): no row there.
    hole = C.REGISTERS["cap_record_queue"][0] + 4
    assert hole == 0xE38
    assert not any(o <= hole < o + 4 * w for o, _a, w in C.REGISTERS.values())
    # The replay's rows are the kernel's, inside its block, and none of them a capability.
    first, end = C.BLOCKS["kernel"]
    for name in ("rpl_mode", "rpl_buffer", "rpl_size", "rpl_first", "rpl_late"):
        o, _a, w = C.REGISTERS[name]
        assert first <= o and o + 4 * w <= end and not name.startswith("cap_")


def test_rtl_r_its_bench_rows():
    benches = dict((b["name"], b) for b in manifest())
    packaged = benches["krnl-first"]["sources"]
    for name, (top, module, profiles) in ROWS.items():
        b = benches[name]
        assert (b["toplevel"], b["module"], b["profiles"]) == (top, module, profiles), name
        want = packaged + ([SMALL] if top == "krnl_small" else [])
        assert b["sources"] == want, "%s builds %s, not the packaged kernel's sources" % (name, b["sources"])
        tests = cocotb_tests(module)
        assert b["identity"] and set(b["identity"]) <= set(tests), (name, b["identity"], tests)
        assert [m["name"] for m in b.get("mutant", [])] == MUTANTS[name], name
        for m in b.get("mutant", []):
            assert m["file"] == KERNEL, (name, m["name"])
            assert m["must_fail"] and set(m["must_fail"]) <= set(tests), (name, m["name"], m["must_fail"])
            assert m["kind"] in ("", "WORD"), (name, m["name"])
    assert sum(len(v) for v in MUTANTS.values()) == 21
    for mutant, row in BRIEFS_SEVEN.items():
        assert mutant in MUTANTS[row], mutant
    assert "s24x3" in ROWS[BRIEFS_SEVEN["channels-0-and-1-swapped"]][2]


def test_rtl_r_every_mutant_on_the_two_files_applies():
    """Each `old` of every mutant on the kernel's file and krnl_small.sv, the replay's and every earlier parcel's,
    occurs exactly once in this tree when its turn comes."""
    texts = {KERNEL: read(KERNEL), SMALL: read(SMALL)}
    earlier = [b["name"] for b in manifest() if KERNEL in b["sources"] and b["name"] not in ROWS]
    # 11 until round 9; 14 with S24C's s24c-learn-s24x3, s24c-rich-s24x3 and s24c-learn-replay-s16x1, whose top is the
    # packaged kernel (the lead's ruling to S24C, 2026-12-07 08:48: a new row on the kernel's sources is noticed here,
    # and the count kept exact; 13 at S24C's first commit, 14 with its replay row); 16 with RTL-W's rtlw-krnl-s16x1
    # and rtlw-krnl-s24x3 (round 10, the lead's ruling 2026-12-10 11:05). Their one mutant, M13, edits
    # rtl/learn/learn.sv, so the count of mutants on these two files below is unchanged
    assert len(earlier) == 16, earlier
    count = 0
    for b in manifest():
        for m in b.get("mutant", []):
            if m["file"] in texts:
                bad = applies(texts[m["file"]], m["edits"])
                assert bad is None, "%s / %s: %r does not occur exactly once" % (b["name"], m["name"], bad[:80])
                count += 1
    # 31 + 21 until round 9; + 2 with S24C's learner-line-is-the-sources and replay-slot-without-its-frame, each on
    # rtl/krnl/undertone_krnl.sv (row s24c-learn-replay-s16x1; the lead's word to S24C, 2026-12-07 10:20: a new mutant
    # on these two files is a conscious step, and the count kept exact)
    assert count == 31 + 21 + 2, count


def test_rtl_r_the_apply_check_sees_a_mutant_that_no_longer_applies():
    """The check above, handed a kernel in which one earlier mutant's text occurs twice, and one in which it is
    gone, must report each."""
    kernel = read(KERNEL)
    old = "issued <= issued + len;"
    assert applies(kernel, [[old, "x"]]) is None
    assert applies(kernel + "\n// " + old + "\n", [[old, "x"]]) == old
    assert applies(kernel.replace(old, "issued <= len + issued;"), [[old, "x"]]) == old
