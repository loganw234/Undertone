"""EW: what the box runs for E1W and E2W on the card (hw/ew/box_e1w.sh, hw/ew/box_e2w.sh), read, never run: no test
may start that shell (CLAUDE.md, trap 13).

Each is its parent's script, E1F's hw/e1f/box_e1f.sh and E2K's hw/e2k/box_e2k.sh, LINE FOR LINE BUT FOR THE LINES
NAMED HERE (`CHANGED`): this round's folder, the stage's name on the first line, the script's own hash among the files
it hashes, the order the cases make the learner with (cases.json's order_max, read and refused before any run when it
is not one digit), and `--order-max` on a learn run. So every refusal, bound and removal the parents' tests hold
(tests/test_e1f_box.py, tests/test_e2k_cut.py) is this script's too, the same lines; what this file holds is that the
difference is those lines and nothing else, and that the flag added is one host.run_case takes. Its control plants each
of the parents' refusal clauses taken out (E2K's `CLAUSES`) in a copy of the script, and finds each as a difference not
named. The comment lines are not compared: each script's header is its own.
"""
import difflib
import os

import pytest

import test_e2k_cut as KC
import test_lrn_c_box as LB

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = {"e2w": ("hw/e2k/box_e2k.sh", "hw/ew/box_e2w.sh"), "e1w": ("hw/e1f/box_e1f.sh", "hw/ew/box_e1w.sh")}

OMAX = ['OMAX=$(formfield order_max 2>/dev/null)',
        'case "$OMAX" in [0-9]) ;; *) refuse "cases.json gives the $FORM form no order_max of one digit '
        '(${OMAX:-none})";; esac']
LEARN = '        learn="--learn $CASES/$script --count-bits $(field "$d/piece.json" count_bits) --update-frames ' \
        '$(field "$d/piece.json" update_frames)%s"'

# Each script's differences from its parent, as difflib's opcodes over the code lines: (the parent's lines, the
# script's lines), in order.
CHANGED = {
    "e2w": [
        (["K=/data/undertone-r9/e2k"], ["K=/data/undertone-r10/ew/e2w"]),
        (["echo \"== $(date '+%H:%M:%S') E2K on the card, the $FORM form, at $R; host tree $H; image $IMG; cases "
          "$CASES; recordings $REC; runs: ${*:-all}\""],
         ["echo \"== $(date '+%H:%M:%S') E2W on the card, the $FORM form, at $R; host tree $H; image $IMG; cases "
          "$CASES; recordings $REC; runs: ${*:-all}\""]),
        ([], OMAX),
        (['    "$H/hw/e3c/keep.py" "$H/hw/e2k/box_e2k.sh" "$ORDER" "$CASES/cases.json"'],
         ['    "$H/hw/e3c/keep.py" "$H/hw/ew/box_e2w.sh" "$ORDER" "$CASES/cases.json"']),
        ([LEARN % ""], [LEARN % " --order-max $OMAX"]),
    ],
    "e1w": [
        (["K=/data/undertone-r8/e1f"], ["K=/data/undertone-r10/ew/e1w"]),
        (["echo \"== $(date '+%H:%M:%S') E1 with the fabric's learner on the card, the $FORM form, at $R; host tree $H; "
          "image $IMG; commit $COMMIT; manifest $MAN; cases $CASES; runs: ${*:-all}\""],
         ["echo \"== $(date '+%H:%M:%S') E1W, the learner that whitens, on the card, the $FORM form, at $R; host tree "
          "$H; image $IMG; commit $COMMIT; manifest $MAN; cases $CASES; runs: ${*:-all}\""]),
        ([], OMAX),
        (['    "$H/hw/manifest.py" "$H/hw/e1f/box_e1f.sh" "$ORDER" "$CASES/cases.json"'],
         ['    "$H/hw/manifest.py" "$H/hw/ew/box_e1w.sh" "$ORDER" "$CASES/cases.json"']),
        ([LEARN % ""], [LEARN % " --order-max $OMAX"]),
    ],
}


def text(rel):
    with open(os.path.join(ROOT, *rel.split("/")), encoding="utf-8") as f:
        return f.read()


def code(t):
    return [line for line in t.split("\n") if line.strip() and not line.lstrip().startswith("#")]


def differences(parent, mine):
    """difflib's opcodes over two scripts' code lines, the equal ones left out: [(the parent's lines, mine)]."""
    a, b = code(parent), code(mine)
    return [(a[i1:i2], b[j1:j2]) for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False)
            .get_opcodes() if tag != "equal"]


@pytest.mark.parametrize("stage", sorted(SCRIPTS))
def test_ew_box_each_script_is_its_parents_line_for_line_but_for_the_lines_named(stage):
    parent, mine = SCRIPTS[stage]
    got = differences(text(parent), text(mine))
    print("EW box %s: %s against %s, %d code lines, %d differences" % (stage, mine, parent, len(code(text(mine))),
                                                                       len(got)))
    for old, new in got:
        print("   - %r\n   + %r" % (old, new))
    assert got == CHANGED[stage]


@pytest.mark.parametrize("stage", sorted(SCRIPTS))
def test_ew_box_the_order_is_read_and_refused_before_any_run_and_handed_only_to_a_learn_run(stage):
    lines = code(text(SCRIPTS[stage][1]))
    first = [i for i, line in enumerate(lines) if "python3 hw/e0c/run_piece.py" in line]
    made = lines.index("mkdir -p \"$R\"; cd \"$R\" || refuse \"cannot enter $R\"")
    at = lines.index(OMAX[0])
    assert len(first) == 1 and lines[at + 1] == OMAX[1] and at < made < first[0]
    uses = [line for line in lines if "$OMAX" in line]
    assert uses == [OMAX[1], LEARN % " --order-max $OMAX"], uses
    learn = [line for line in lines if line.strip().startswith('learn="--learn')]
    assert len(learn) == 1 and lines[lines.index(learn[0]) - 1] == '    if [ "$kind" = learn ]; then'


@pytest.mark.parametrize("stage", sorted(SCRIPTS))
def test_ew_box_every_flag_it_hands_run_piece_is_one_run_case_takes(stage):
    lines = code(text(SCRIPTS[stage][1]))
    learn = [line for line in lines if line.strip().startswith('learn="--learn')][0]
    handed = set(w for w in learn.replace('"', " ").split() if w.startswith("--"))
    assert handed == {"--learn", "--count-bits", "--update-frames", "--order-max"}
    assert handed <= LB.run_case_flags(), handed - LB.run_case_flags()


@pytest.mark.parametrize("stage", sorted(SCRIPTS))
def test_ew_box_it_is_started_detached_under_round_10s_folder(stage):
    t = text(SCRIPTS[stage][1])
    head = [line for line in t.split("\n") if "nohup setsid " in line]
    tail = {"e2w": "<host tree>/hw/ew/box_e2w.sh <host tree> <build folder> <cases> <recordings> <short|full> \\",
            "e1w": "<host tree>/hw/ew/box_e1w.sh <host tree> <build folder> <cases> <short|full> <image sha256> \\"}
    assert len(head) == 1 and head[0].endswith(tail[stage]), head
    assert "> <log> 2>&1 < /dev/null &" in t
    assert "K=/data/undertone-r10/ew/%s" % stage in code(t)


def held_once(rel, name, k):
    return text(rel).count(KC.CLAUSES[name][k][0]) == 1


# E2K's plants (`CLAUSES`), each in each script that holds its clause once.
PLANTS = [(stage, name, k) for stage in sorted(SCRIPTS) for name, k in KC.PLANTS
          if held_once(SCRIPTS[stage][1], name, k)]


def test_ew_box_every_plant_of_e2ks_applies_to_e2w_and_to_e1w_where_e1fs_script_holds_its_clause():
    """No plant is dropped unseen: E2W's script holds every one of E2K's seventeen clauses once, and E1W's each one
    E1F's script holds once (E1F checks the manifest in other lines, and has no recordings)."""
    e2w = [(n, k) for s, n, k in PLANTS if s == "e2w"]
    e1w = [(n, k) for s, n, k in PLANTS if s == "e1w"]
    e1f = [(n, k) for n, k in KC.PLANTS if held_once(SCRIPTS["e1w"][0], n, k)]
    print("EW box: %d plants in E2W's script, %d in E1W's: %r" % (len(e2w), len(e1w), e1w))
    assert e2w == list(KC.PLANTS) and len(e2w) == 17
    assert e1w == e1f and len(e1w) == 12


@pytest.mark.parametrize("stage,name,k", PLANTS, ids=["%s-%s-%d" % p for p in PLANTS])
def test_ew_box_control_a_copy_with_one_parents_clause_taken_out_is_a_difference_not_named(tmp_path, stage, name, k):
    """The script copied into tmp_path with one clause of one of E2K's refusals or helpers taken out (E2K's
    `CLAUSES`), read back from there and never started: its differences from the parent are not only the ones named,
    and one not named holds the planted text."""
    t = text(SCRIPTS[stage][1])
    old, new = KC.CLAUSES[name][k]
    copy = tmp_path / os.path.basename(SCRIPTS[stage][1])
    with open(str(copy), "w", encoding="utf-8", newline="\n") as f:
        f.write(t.replace(old, new))
    with open(str(copy), encoding="utf-8") as f:
        planted = f.read()
    got = differences(text(SCRIPTS[stage][0]), planted)
    extra = [d for d in got if d not in CHANGED[stage]]
    print("EW box %s, %s, clause %d taken out: the differences not named: %r" % (stage, name, k, extra))
    assert differences(text(SCRIPTS[stage][0]), t) == CHANGED[stage]
    assert extra and any(new.split("\n")[0].strip() in " ".join(n) for _o, n in extra), extra
