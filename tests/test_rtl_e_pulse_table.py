"""The injector's pulses are the generated package's, never retyped, and read by the record's own pulse: held by
rtl/inject/inject.sv's text (parcel RTL-E, round 7; docs/rtl/rtle.md, section 1).

A bench holds every sample a stream reaches against the model, but it cannot tell a sample written as the
package's name from one written as its number, nor a length read from the other pulse while both lengths are 64
(rtle.md, limit 2). So the text is held here, as test_rtl_t_learn_reads.py holds learn.sv's:

  test_rtl_e_the_table_and_its_uses_are_the_packages
      - `pulse_sample` has one case line for each sample j of the definition's pulses, exactly
        `8'dJ: pulse_sample = is_e1 ? PULSE_E1_SAMPLE_J : PULSE_E0_SAMPLE_J;`, and a default of '0, and no
        other line;
      - `pulse_length` chooses between PULSE_E1_LENGTH and PULSE_E0_LENGTH, and no other line of the file
        names a pulse's length;
      - its three uses are the head's pulse (when a sample is active, and when the record leaves) and the
        offered record's (where the next record may start);
      - the table is read by the head's pulse;
      - the store is written with the offered record's pulse, compared with the package's id;
      - PULSE_UNKNOWN's check names the two ids by the package's names;
      - the definition declares e0 and e1 alone, each as long as the table, at most 255 (the 8 bits of j).
  test_rtl_e_control_each_planted_fault_is_found
      the same check on copies of the text, each with one fault planted, and on a definition with a third
      pulse or another length: each must be reported, by what it names.

WHAT THIS CANNOT SEE: what the lines do when simulated (the benches hold that); a fault written in a form the
patterns do not name, outside the lines they read. Comments are stripped before any check but the table's,
whose lines carry none.
"""
import os
import re

import pytest

from spec import constants as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INJECT = os.path.join(ROOT, "rtl", "inject", "inject.sv")
HEADER = "function automatic logic signed [PULSE_SAMPLE_BITS-1:0] pulse_sample(input logic is_e1, input logic [7:0] j);"
LENGTH_LINE = "function automatic int pulse_length(input logic is_e1); " \
              "pulse_length = is_e1 ? PULSE_E1_LENGTH : PULSE_E0_LENGTH; endfunction"
USES = {
    "the head's pulse, while a sample is active": "(diff < pulse_length(head_e1))",
    "the head's pulse, when its record leaves": "diff == pulse_length(head_e1) - 1",
    "the offered record's pulse, where the next may start": "free_from <= {1'b0, t_index} + pulse_length(t_pulse == PULSE_E1_ID);",
    "the table read by the head's pulse": "pulse_sample(head_e1, diff[7:0])",
    "the store written with the offered record's pulse": "st_e1[wr_ptr[PTR_BITS-1:0]]    <= (t_pulse == PULSE_E1_ID);",
    "PULSE_UNKNOWN's check by the package's ids": "end else if (t_pulse != PULSE_E0_ID && t_pulse != PULSE_E1_ID) begin",
}


def read():
    with open(INJECT, encoding="utf-8", newline="") as f:
        return f.read()


def code(text):
    """The text with // comments stripped, line by line."""
    return "\n".join(re.sub(r"//.*", "", line) for line in text.split("\n"))


def faults(text, pulse_ids=None, pulses=None):
    """Every way the text or the definition breaks the docstring's list; empty when none."""
    pulse_ids = C.PULSE_IDS if pulse_ids is None else pulse_ids
    pulses = C.PULSES if pulses is None else pulses
    found = []
    if sorted(pulse_ids) != ["e0", "e1"]:
        found.append("PULSES: the definition declares %s, not e0 and e1 alone" % sorted(pulse_ids))
    lengths = {name: len(pulses[name]) for name in ("e0", "e1") if name in pulses}
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if line.strip() == HEADER]
    if len(starts) != 1:
        return found + ["TABLE: the header of pulse_sample is there %d time(s), not once" % len(starts)]
    body = []
    for line in lines[starts[0] + 1:]:
        if line.strip() == "endfunction":
            break
        body.append(line.strip())
    if not body or body[0] != "case (j)" or body[-1] != "endcase" or body[-2] != "default: pulse_sample = '0;":
        found.append("TABLE: the function is not `case (j)`, its lines, `default: pulse_sample = '0;`, `endcase`")
    cases = body[1:-2]
    want = len(pulses.get("e0", ()))
    for name, n in lengths.items():
        if n != want:
            found.append("LENGTH: %s has %d samples where e0 has %d" % (name, n, want))
        if n > 255:
            found.append("LENGTH: %s has %d samples, past the 8 bits of j" % (name, n))
    if len(cases) != want:
        found.append("TABLE: %d case line(s) for %d samples" % (len(cases), want))
    for j in range(want):
        line = "8'd%d: pulse_sample = is_e1 ? PULSE_E1_SAMPLE_%d : PULSE_E0_SAMPLE_%d;" % (j, j, j)
        n = sum(1 for c in cases if " ".join(c.split()) == line)
        if n != 1:
            found.append("TABLE: sample %d's line is there %d time(s), not once as `%s`" % (j, n, line))
    stripped = code(text)
    if stripped.count(LENGTH_LINE) != 1:
        found.append("LENGTH: pulse_length is not the one line `%s`" % LENGTH_LINE)
    for name in ("PULSE_E0_LENGTH", "PULSE_E1_LENGTH"):
        if len(re.findall(r"\b%s\b" % name, stripped)) != 1:
            found.append("LENGTH: %s is named %d time(s); only pulse_length may name it"
                         % (name, len(re.findall(r"\b%s\b" % name, stripped))))
    if len(re.findall(r"\bpulse_length\(", stripped)) != 4:
        found.append("LENGTH: pulse_length is called %d time(s), not its three uses"
                     % (len(re.findall(r"\bpulse_length\(", stripped)) - 1))
    if len(re.findall(r"\bpulse_sample\(", stripped)) != 2:
        found.append("TABLE: pulse_sample is called %d time(s), not once" % (len(re.findall(r"\bpulse_sample\(", stripped)) - 1))
    for what, line in USES.items():
        if stripped.count(line) != 1:
            found.append("USE: %s is not `%s` once (%d)" % (what, line, stripped.count(line)))
    unknown = [i for i, line in enumerate(lines) if USES["PULSE_UNKNOWN's check by the package's ids"] in line]
    if len(unknown) == 1 and lines[unknown[0] + 1].strip() != "wr_code        = CODE_PULSE_UNKNOWN;":
        found.append("USE: the check named for PULSE_UNKNOWN does not latch it")
    return found


def test_rtl_e_the_table_and_its_uses_are_the_packages():
    """Expected: no fault. The file holds 64 case lines, e0's and e1's sample j on line j."""
    text = read()
    assert faults(text) == []
    assert len(C.PULSES["e0"]) == len(C.PULSES["e1"]) == 64


def plant(text, old, new):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


PLANTS = [
    ("a sample written as its number",
     lambda t: plant(t, "PULSE_E1_SAMPLE_45 :", "-657 :"), "sample 45's line"),
    ("two samples' names swapped",
     lambda t: plant(plant(t, "PULSE_E1_SAMPLE_10 :", "PULSE_E1_SAMPLE_X :"), "PULSE_E1_SAMPLE_11 :", "PULSE_E1_SAMPLE_10 :")
     .replace("PULSE_E1_SAMPLE_X :", "PULSE_E1_SAMPLE_11 :"), "sample 10's line"),
    ("a line missing",
     lambda t: plant(t, "            8'd63: pulse_sample = is_e1 ? PULSE_E1_SAMPLE_63 : PULSE_E0_SAMPLE_63;\n", ""),
     "63 case line(s) for 64 samples"),
    ("a line twice",
     lambda t: plant(t, "            8'd5:  pulse_sample = is_e1 ? PULSE_E1_SAMPLE_5  : PULSE_E0_SAMPLE_5;\n",
                     "            8'd5:  pulse_sample = is_e1 ? PULSE_E1_SAMPLE_5  : PULSE_E0_SAMPLE_5;\n" * 2),
     "sample 5's line is there 2 time(s)"),
    ("e0 and e1 reversed on one line",
     lambda t: plant(t, "is_e1 ? PULSE_E1_SAMPLE_7  : PULSE_E0_SAMPLE_7;", "is_e1 ? PULSE_E0_SAMPLE_7  : PULSE_E1_SAMPLE_7;"),
     "sample 7's line"),
    ("a number in PULSE_UNKNOWN's check",
     lambda t: plant(t, "t_pulse != PULSE_E0_ID && t_pulse != PULSE_E1_ID", "t_pulse != PULSE_E0_ID && t_pulse != 1"),
     "PULSE_UNKNOWN's check"),
    ("the check not followed by PULSE_UNKNOWN",
     lambda t: plant(t, "wr_code        = CODE_PULSE_UNKNOWN;", "wr_code        = CODE_INJECT_OVERLAP;"),
     "does not latch it"),
    ("e0's length where the next record may start",
     lambda t: plant(t, "+ pulse_length(t_pulse == PULSE_E1_ID);", "+ PULSE_E0_LENGTH;"),
     "where the next may start"),
    ("e0's length while a sample is active",
     lambda t: plant(t, "(diff < pulse_length(head_e1))", "(diff < PULSE_E0_LENGTH)"),
     "while a sample is active"),
    ("the lengths swapped in pulse_length",
     lambda t: plant(t, "is_e1 ? PULSE_E1_LENGTH : PULSE_E0_LENGTH", "is_e1 ? PULSE_E0_LENGTH : PULSE_E1_LENGTH"),
     "pulse_length is not the one line"),
    ("the table read for e1 always",
     lambda t: plant(t, "pulse_sample(head_e1, diff[7:0])", "pulse_sample(1'b1, diff[7:0])"),
     "the table read by the head's pulse"),
    ("the store written with a number",
     lambda t: plant(t, "<= (t_pulse == PULSE_E1_ID);", "<= (t_pulse == 1);"),
     "the store written"),
    ("a second reader of the table",
     lambda t: plant(t, "            r_delta <= delta;", "            r_delta <= delta + pulse_sample(1'b0, 8'd1);"),
     "pulse_sample is called 2 time(s)"),
    ("the table's function renamed",
     lambda t: plant(t, "pulse_sample(input logic is_e1", "pulse_sample2(input logic is_e1"),
     "the header of pulse_sample is there 0 time(s)"),
    ("a default that is not 0",
     lambda t: plant(t, "default: pulse_sample = '0;", "default: pulse_sample = 16'sd1;"),
     "the function is not"),
    ("e1's length named outside pulse_length",
     lambda t: plant(t, "            r_delta <= delta;", "            r_delta <= delta + PULSE_E1_LENGTH - PULSE_E1_LENGTH;"),
     "PULSE_E1_LENGTH is named 3 time(s)"),
    ("pulse_length called a fourth time",
     lambda t: plant(t, "            r_delta <= delta;", "            r_delta <= delta + pulse_length(1'b0) - pulse_length(1'b0);"),
     "pulse_length is called 5 time(s)"),
    ("e0's length when the record leaves",
     lambda t: plant(t, "diff == pulse_length(head_e1) - 1", "diff == PULSE_E0_LENGTH - 1"),
     "when its record leaves"),
]


@pytest.mark.parametrize("label, planted, names", PLANTS, ids=[p[0] for p in PLANTS])
def test_rtl_e_control_each_planted_fault_is_found(label, planted, names):
    """Expected: each planted copy of the text gives a fault whose words name the planted place."""
    found = faults(planted(read()))
    assert found and any(names in f for f in found), (label, found)


@pytest.mark.parametrize("label, ids, pulses, names", [
    ("a third pulse declared", dict(C.PULSE_IDS, e2=2), dict(C.PULSES, e2=C.PULSES["e1"]), "PULSES"),
    ("e1 one sample longer", C.PULSE_IDS, dict(C.PULSES, e1=C.PULSES["e1"] + (0,)), "e1 has 65 samples"),
    ("both past the 8 bits of j", C.PULSE_IDS, {"e0": (0,) * 256, "e1": (0,) * 256}, "past the 8 bits of j"),
], ids=["third-pulse", "e1-longer", "past-255"])
def test_rtl_e_control_a_definition_the_table_does_not_fit_is_found(label, ids, pulses, names):
    """Expected: a definition with a third pulse, or a length the table does not hold, is reported by name."""
    found = faults(read(), ids, pulses)
    assert any(names in f for f in found), (label, found)
