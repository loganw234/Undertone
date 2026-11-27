"""What the kernel's registered views lean on in rtl/learn/learn.sv, held by the file's text (parcel RTL-T, round 6;
docs/rtl/rtlt.md, section 1.4).

The kernel hands the learner the core's commit and commit index through registers on the learner's side
(`l_commit`, `lv_commit_at`), and these equal the core's at every edge but the one after a commit landed. That is
exact because the learner READS THEM ONLY IN `pend_n`, AND READS `pend_n` ONLY IN `x_pending`, which is gated by
the host's naming of an update (`w_uhi`), and a naming lands at least two clocks after the core took any host
operation. No simulation can show "only": a second reader would pass every bench whose streams never put it at
that edge. So the text is held here.

  test_rtl_t_commit_views_read_only_in_pend_n   every statement of learn.sv that names `core_commit` or
                                                `core_commit_at` is its port declaration or `pend_n`'s
                                                assignment; every one that names `pend_n` is its declaration,
                                                its assignment, or `x_pending`'s, and `x_pending`'s is gated by
                                                `w_uhi`
  test_rtl_t_control_a_second_reader_is_found   the same check on copies of the text with one more reader
                                                planted, of each name in turn, must report each

WHAT THIS CANNOT SEE: a reader through another name (an alias wire, a function argument); what the check holds is
the names as written. Comments are stripped before the check, so a name in a comment is not a reader.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEARN = os.path.join(ROOT, "rtl", "learn", "learn.sv")


def statements(text):
    """The file's statements with comments stripped, each as one line of text, split at semicolons."""
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    out = []
    for part in text.split(";"):
        line = " ".join(part.split())
        if line:
            out.append(line)
    return out


def readers(text, name):
    return [s for s in statements(text) if re.search(r"\b%s\b" % re.escape(name), s)]


def faults(text):
    """Every statement that reads a commit view or pend_n where section 1.4 says it may not; empty when none."""
    found = []
    for name in ("core_commit", "core_commit_at"):
        for s in readers(text, name):
            header = re.search(r"\bmodule\s+learn\b", s) is not None          # the port list declares them
            pend = re.match(r"^pend_n\s*=\s*core_commit\b", s) is not None
            if not (header or pend):
                found.append("%s read outside pend_n: %s" % (name, s))
    for s in readers(text, "pend_n"):
        declared = s.startswith("logic") and "=" not in s
        assigned = re.match(r"^pend_n\s*=\s*core_commit\b", s) is not None
        gated = re.match(r"^x_pending\s*=\s*w_uhi\s*&&\s*pend_n$", s) is not None
        if not (declared or assigned or gated):
            found.append("pend_n read outside x_pending, or x_pending not gated by w_uhi: %s" % s)
    return found


def read_learn():
    with open(LEARN, encoding="utf-8") as f:
        return f.read()


def test_rtl_t_commit_views_read_only_in_pend_n():
    text = read_learn()
    assert faults(text) == [], faults(text)
    # the statements the claim rests on are there, each once
    assert len(readers(text, "core_commit_at")) == 2, readers(text, "core_commit_at")
    assert sum(1 for s in readers(text, "pend_n") if "x_pending" in s) == 1


PLANTS = [
    ("core_commit", "            take  = in_valid && core_running;",
     "            take  = in_valid && core_running && !core_commit;"),
    ("core_commit_at", "            idx_n = core_next_index + (take ? 1 : 0);",
     "            idx_n = core_next_index + (take ? 1 : 0) + (core_commit_at == 0);"),
    ("pend_n", "            x_count      = w_uhi && core_partial;",
     "            x_count      = w_uhi && core_partial || pend_n;"),
    ("x_pending ungated", "            x_pending    = w_uhi && pend_n;",
     "            x_pending    = pend_n;"),
]


def test_rtl_t_control_a_second_reader_is_found():
    text = read_learn()
    for what, old, new in PLANTS:
        assert text.count(old) == 1, "the control's line for %s is not in learn.sv once: %r" % (what, old)
        planted = text.replace(old, new)
        found = faults(planted)
        assert found, "a planted reader (%s) was not reported" % what
