"""S24C: the s24x3 card day's first step (hw/s24c/shapes.py) over the desktop's stand-in (hw/s24c/standin.py,
ShapesCard). Round 9, parcel S24C; docs/host/s24c.md, section 5.

It holds: a card of the caps file's build passes, its last line "PASS s24c.shapes", with 17 caps read and every
shape at a capability taken and every one past it refused by its name, cap_rows's pair among them under s24x3; the
pairs are hw/card/card.py's own under s16x1 (round 3's, which ran on the card); and the controls (C11 of the doc's
section 7): a card that takes the shape past cap_rows, a card whose cap_hidden is not the file's, and a card of s16x1,
each stopping the day by name.

WHAT IT CANNOT SEE: the core's own `configure` (rtl/tb/bench_core_control.py holds it, and the card); ShapesCard holds
what shapes.py does with the answers.
"""
import json

from host import fake

from hw.card import card
from hw.s24c import shapes
from hw.s24c.standin import ShapesCard


def want():
    return shapes.read_caps()


def run(card_, w=None):
    said = []
    code = shapes.run(card_, w or want(), say=said.append)
    return code, said


def test_s24c_shapes_a_card_of_the_caps_files_build_passes():
    w = want()
    code, said = run(ShapesCard(w["profile"], w["caps"]))
    assert code == 0, said
    assert said[-1].startswith("PASS s24c.shapes: the image is s24x3, its 17 capability registers the build's")
    assert sum(1 for line in said if line.startswith("ok ") and "the image says" in line) == 17
    pairs = [line.split() for line in said if line.startswith("ok ") and line.split()[2] in ("at", "past")]
    assert len(pairs) == 2 * 9
    assert ["ok", "cap_rows", "past", "refusal", "12", "SHAPE_ROWS"] in pairs
    assert all(p[4] == "0" for p in pairs if p[2] == "at")


def test_s24c_shapes_the_pairs_are_first_lights_own_under_s16x1():
    caps = dict(fake.FIRST_BUILD, cap_sample_bits=16, cap_channels=1)
    mine = shapes.at_and_past("s16x1", caps)
    assert [m[0] for m in mine] == [c[0] for c in card.at_and_past(caps)]       # no cap_rows pair under s16x1
    assert mine == card.at_and_past(caps)
    assert [m[0] for m in shapes.at_and_past("s24x3", dict(caps, cap_channels=3))][-1] == "cap_rows"


class TakesPastRows(ShapesCard):
    """C11: a core that does not count rows against cap_rows."""

    def refusal_of(self):
        name = super().refusal_of()
        return None if name == "SHAPE_ROWS" else name


def test_s24c_shapes_control_a_card_that_takes_a_shape_past_cap_rows_fails():
    w = want()
    code, said = run(TakesPastRows(w["profile"], w["caps"]))
    assert code == 1 and said[-1] == "FAIL s24c.shapes: 1 wrong", said[-3:]
    bad = [line for line in said if line.startswith("BAD")]
    assert len(bad) == 1 and bad[0].split()[1:4] == ["cap_rows", "past", "refusal"] and "wanted 12" in bad[0]


def test_s24c_shapes_control_a_card_whose_cap_is_not_the_files_fails():
    w = want()
    code, said = run(ShapesCard(w["profile"], dict(w["caps"], cap_hidden=8)))
    assert code == 1
    bad = [line for line in said if line.startswith("BAD")]
    assert bad[0].split()[:2] == ["BAD", "cap_hidden"] and "the image says 8, the build's file 12" in bad[0]


def test_s24c_shapes_control_a_card_of_s16x1_is_refused_by_its_profile():
    caps = dict(fake.FIRST_BUILD, cap_sample_bits=16, cap_channels=1, lrn_cap_count_bits=32,
                lrn_cap_update_frames=256)
    code, said = run(ShapesCard("s16x1", caps))
    assert code == 2
    assert said[-1] == "REFUSED s24c.shapes PROFILE: the image is s16x1; the day's cases are s24x3"


def test_s24c_shapes_the_caps_file_names_the_hdl_parameters_it_was_ruled_from():
    with open(shapes.CAPS_FILE, encoding="utf-8") as f:
        w = json.load(f)
    hdl, caps = w["hdl"], w["caps"]
    for p, c in (("SAMPLE_BITS", "cap_sample_bits"), ("CHANNELS", "cap_channels"), ("B_FILTERS", "cap_filters"),
                 ("B_TAPS", "cap_taps"), ("B_ROWS", "cap_rows"), ("B_POOL", "cap_pool"),
                 ("B_SCORE_SHIFT", "cap_score_shift"), ("B_HIDDEN", "cap_hidden"),
                 ("B_HIDDEN_SHIFT", "cap_hidden_shift"), ("RECORD_QUEUE", "cap_record_queue")):
        assert hdl[p] == caps[c], p
    assert len(caps) == 17 and hdl["REPLAY_QUEUE"] == 64
