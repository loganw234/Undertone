#!/usr/bin/env python3
"""The judge after placement: read an implementation run's runme.log, or its text so far, and say whether the
link should go on to routing. Parcel BLD, round 6; docs/rtl/build.md.

    python3 hw/judge_place.py <runme.log> [--ended] [--threshold N]

It prints its verdict and what it read, and exits 0 for PASS, 1 for a refusal and 2 for NOT-YET. Pure Python, the
standard library only: the box runs it under python3 3.12 with nothing else.

THE VERDICT is one of:
  NOT-YET          placement has not ended in the text read, and the caller has not said the build is over;
  PASS             placement has ended and the placer's table of estimated congestion is read, with no global
                   region at or above the threshold in any direction;
  PLACE-CONGESTED  placement has ended and a global region is at or above the threshold in some direction;
  PLACE-UNREAD     placement has ended, or the build is over, and no table can be read.
The two refusals are the build's own names, as hw/manifest.py's MANIFEST-HASH is, not the definition's.

THE RULE, ruled by the lead (the round's ledger, lead.md, 2026-11-27 11:48): refuse on a global estimate of 64x64
or more in any direction. Of nine links of ours, every one that routed had at most 32x32 global in every direction,
and each of the two that did not route had 64x64 in two directions or more. The long and short estimates are
reported and refuse nothing. Place 46-14 (the placer's warning that the design is highly congested) is counted and
reported and refuses nothing: round 3's third link had it and routed. Place 30-746's estimated WNS is reported.

THE THRESHOLD ENTERS AS A PARAMETER: `threshold` of `judge`, `--threshold N` here, in hw/watch_link.py and in
hw/build.sh, N meaning a region of NxN. RULED_THRESHOLD is its default. Every verdict names the threshold it used.

WHAT IS READ. The placement is the text after the log's last `Command: place_design`, or the whole text if there is
none (an excerpt). It has ended when that text holds `place_design completed successfully`, `place_design failed`, a
line beginning `place_design: Time`, `ERROR: [Common 17-69] Command failed`, `ERROR: [Common 17-39]`, a later
`Command: ` line, or `Exiting Vivado`; or when the caller says the build is over (`ended`). The table is the line
holding `[Place 30-612]` and the lines after it that begin with `|` or ` _`. Its columns are found by the header
line's names (Global, Long, Short), so another order is read by name; its rows by their first cell (North, South,
East, West, any case), in any order. Each cell must be NxN with the two numbers equal. The table is read only if
there is exactly one in the placement and each of the four directions is there exactly once with all three cells.

WHAT IT CANNOT SEE: whether the rule holds for links unlike the nine it was fitted on; a layout of another Vivado
than 2022.2's, which it calls unread rather than read; a table that is laid out as this one but means something
else; anything after placement. It reads text and decides nothing about the design itself.
"""
import argparse
import re
import sys

# The lead's ruling, the round's ledger (lead.md), 2026-11-27 11:48: refuse on a global estimate of 64x64 or more.
RULED_THRESHOLD = 64

REFUSALS = ("PLACE-CONGESTED", "PLACE-UNREAD")
NOT_YET, PASS = "NOT-YET", "PASS"
DIRECTIONS = ("north", "south", "east", "west")
KINDS = ("global", "long", "short")

ENDS = (
    re.compile(r"place_design completed successfully"),
    re.compile(r"^place_design failed"),
    re.compile(r"^place_design: Time"),
    re.compile(r"^ERROR: \[Common 17-69\] Command failed"),
    re.compile(r"^ERROR: \[Common 17-39\]"),
    re.compile(r"Exiting Vivado"),
)
# A later command ends the placement only when there is a placement to end: before `Command: place_design` the
# log's earlier commands (link_design, opt_design) end nothing.
LATER = re.compile(r"^Command: ")
SIZE = re.compile(r"^(\d+)x(\d+)$")
WNS = re.compile(r"\[Place 30-746\] Post Placement Timing Summary WNS=(-?\d+(?:\.\d+)?)")


def placement_text(text):
    """The lines after the last `Command: place_design`, or every line if there is none, and whether one was found."""
    lines = text.split("\n")
    starts = [i for i, line in enumerate(lines) if line.startswith("Command: place_design")]
    if starts:
        return lines[starts[-1] + 1:], True
    return lines, False


def has_ended(lines, complete, found):
    """Whether placement has ended in these lines. A last line without its newline is not read as an end. A later
    `Command: ` line ends it only after a `Command: place_design` (found)."""
    body = lines if complete else lines[:-1]
    ends = ENDS + ((LATER,) if found else ())
    return any(p.search(line) for line in body for p in ends)


def read_table(lines):
    """The placer's table: (estimate, reason). The estimate is {direction: {kind: N}} or None, with the reason."""
    at = [i for i, line in enumerate(lines) if "[Place 30-612]" in line]
    if not at:
        return None, "no Place 30-612 in the placement"
    if len(at) > 1:
        return None, "%d tables of Place 30-612 in the placement; one is read, never two" % len(at)
    rows = []
    for line in lines[at[0] + 1:]:
        if line.startswith("|") or line.startswith(" _"):
            rows.append(line)
        else:
            break
    columns = None
    estimate = {}
    for row in rows:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        named = [next((k for k in KINDS if c.lower().startswith(k + " ")), None) for c in cells]
        if columns is None and sum(1 for n in named if n) == len(KINDS):
            columns = named
            continue
        if not cells or cells[0].lower() not in DIRECTIONS:
            continue
        if columns is None:
            return None, "a row before the header that names the columns"
        direction = cells[0].lower()
        if direction in estimate:
            return None, "the direction %s is in the table twice" % direction
        if len(cells) != len(columns):
            return None, "the row for %s has %d cells, not %d" % (direction, len(cells), len(columns))
        sizes = {}
        for kind, cell in zip(columns, cells):
            if kind is None:
                continue
            m = SIZE.match(cell)
            if not m or m.group(1) != m.group(2):
                return None, "the %s cell for %s is %r, not NxN" % (kind, direction, cell)
            sizes[kind] = int(m.group(1))
        estimate[direction] = sizes
    if columns is None:
        return None, "the table has no header naming Global, Long and Short"
    missing = [d for d in DIRECTIONS if d not in estimate]
    if missing:
        return None, "the table is cut off or incomplete: no row for %s" % ", ".join(missing)
    return estimate, None


def judge(text, ended=False, threshold=RULED_THRESHOLD):
    """The verdict on an implementation log's text so far: a dict with `verdict`, `detail`, `estimate` (or None),
    `place_46_14`, `wns_estimate` (a string, or None), `threshold`, `ended` (placement ended or the build over)."""
    if not isinstance(threshold, int) or threshold < 1:
        raise ValueError("the threshold is a whole number of tiles, N for NxN, not %r" % (threshold,))
    complete = text.endswith("\n") or text == ""
    lines, found = placement_text(text)
    body = lines if complete else lines[:-1]
    over = has_ended(lines, complete, found)
    wns = [m.group(1) for line in body for m in [WNS.search(line)] if m]
    out = {"threshold": threshold, "place_46_14": sum(1 for line in body if "[Place 46-14]" in line),
           "wns_estimate": wns[-1] if wns else None, "estimate": None, "ended": over or ended}
    if not over and not ended:
        out.update(verdict=NOT_YET, detail="placement has not ended in the text read")
        return out
    estimate, reason = read_table(body)
    if estimate is None:
        if not found:
            reason = "no placement in the log (%s)" % reason
        elif not over:
            reason = "the build ended before placement ended (%s)" % reason
        out.update(verdict="PLACE-UNREAD", detail=reason)
        return out
    out["estimate"] = estimate
    high = [d for d in DIRECTIONS if estimate[d]["global"] >= threshold]
    if high:
        out.update(verdict="PLACE-CONGESTED", detail="global %s at or above %dx%d" % (
            ", ".join("%s %dx%d" % (d, estimate[d]["global"], estimate[d]["global"]) for d in high),
            threshold, threshold))
    else:
        out.update(verdict=PASS, detail="no global region at or above %dx%d" % (threshold, threshold))
    return out


def lines_of(result):
    """The verdict as `key: value` lines, the form the watcher and the manifest copy."""
    out = ["judge_verdict: %s" % result["verdict"], "judge_detail: %s" % result["detail"],
           "judge_threshold: %dx%d" % (result["threshold"], result["threshold"])]
    est = result["estimate"]
    for d in DIRECTIONS:
        if est:
            out.append("place_estimate: %s global %dx%d long %dx%d short %dx%d" % (
                d, est[d]["global"], est[d]["global"], est[d]["long"], est[d]["long"], est[d]["short"],
                est[d]["short"]))
    if not est:
        out.append("place_estimate: unread")
    out.append("place_46_14: %d" % result["place_46_14"])
    out.append("place_wns_estimate_ns: %s" % (result["wns_estimate"] if result["wns_estimate"] is not None
                                              else "unread"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("log")
    ap.add_argument("--ended", action="store_true", help="the build is over: no more text will come")
    ap.add_argument("--threshold", type=int, default=RULED_THRESHOLD, help="N, for a global region of NxN")
    a = ap.parse_args(argv)
    if a.threshold < 1:
        ap.error("the threshold is a whole number of tiles, at least 1")
    with open(a.log, encoding="utf-8", errors="replace") as f:
        result = judge(f.read(), ended=a.ended, threshold=a.threshold)
    print("\n".join(lines_of(result)))
    return {PASS: 0, NOT_YET: 2}.get(result["verdict"], 1)


if __name__ == "__main__":
    sys.exit(main())
