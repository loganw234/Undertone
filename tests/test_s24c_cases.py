"""S24C: the s24x3 card day's cases (hw/s24c/s24c.py), each figure they rest on worked here by other code than the
case maker's. Round 9, parcel S24C; docs/host/s24c.md, section 2.

It holds: sigma 3579/1's table is the largest integer sigma's that the build's noise table holds (the library's own
bound, len(table) - 1); the amplitude cycle's largest sums, worked with fractions and rounding half to even, are the
figures the doc gives and inside the profile, and the next half-integers are not; every case at the card's scale fits
one memory segment, first light's truth fits the injector before the start, and the recordings' joins fall at every
byte of a beat; the fabric's pulses never overlap the pulses written into the recordings; the flip changes one bit of
one coefficient and nothing else; under s16x1, the case maker's stream, swap account and flip are hw/card/card.py's,
byte for byte (the copy held to its original); the hidden case's blob is at the build's maxima and taken by its caps;
and the case maker's refusals, each clause alone: TOP_BYTE (recordings too short for every top byte); CAPS (a caps
file of another profile, a blob the build would refuse, and the hidden case's three clauses, too few rows, a pool under
3, no hidden unit); SEGMENT (first light's frames past a segment, its truth past the injector's 1,024 pending records,
and a replay past what a segment holds beside it); NOT_SEALED (an expectation not made, so seal writes nothing; no
order.txt); and CASES_EXIST. The clauses VS24C found no test fired are among them (the lead's ruling of 09:58, point 4).

WHAT IT CANNOT SEE: whether the card takes these cases (tests/test_s24c_day.py runs them through the stand-ins; the card
day is the lead's); the model's own rounding, which the expectation uses and this file does not.
"""
import json
import os
import random
from fractions import Fraction

import pytest

from spec import constants as C
from model import source, weights
from model.refusal import Refusal

from host import blob as HB
from host import library as L

from hw.e0c import pieces
from hw.lrnc import lrnc
from hw.s24c import s24c
from hw.s24c.errors import S24CRefusal

PROF = C.PROFILES["s24x3"]
CARD = s24c.SCALES["card"]


def caps():
    return s24c.read_caps()


def test_s24c_sigma_3579_is_the_largest_integer_sigma_whose_table_the_build_holds():
    most = caps()["cap_noise_table"]
    assert most == C.MAX_NOISE_TABLE == 32767
    table = s24c.table_of(s24c.SIGMA)
    L.check_table(table, most)                        # the library's own bound: refused NOISE_RANGE past it
    assert len(table) - 1 == most                     # its largest magnitude is the cap itself
    with pytest.raises(Refusal) as e:
        source.gaussian_table(s24c.SIGMA[0] + 1, s24c.SIGMA[1], largest=most)
    assert e.value.name == "NOISE_RANGE"
    earlier = s24c.table_of(s24c.SIGMA_EARLIER)
    assert len(earlier) - 1 < most                    # every earlier card day's table is shorter


def largest_sum(pulse, num, den, noise):
    """The largest magnitude a pulse at num/den reaches on the table's largest noise: each sample rounded half to even,
    as Python's round() of a Fraction rounds."""
    return max(abs(round(Fraction(num * p, den))) for p in C.PULSES[pulse]) + noise


def test_s24c_the_amplitude_cycle_stays_inside_the_profile_and_the_next_half_integers_do_not():
    noise = len(s24c.table_of(s24c.SIGMA)) - 1
    top = PROF["sample_max"]
    got = [largest_sum(p, n, d, noise) for p, n, d in s24c.CYCLE]
    assert all(g <= top for g in got), got
    assert largest_sum("e0", s24c.LARGEST_NUM, 2, noise) == 8387862
    assert largest_sum("e1", 13777, 2, noise) == 8388517
    assert largest_sum("e0", s24c.LARGEST_NUM + 2, 2, noise) > top
    assert largest_sum("e1", 13777 + 2, 2, noise) > top
    # the cycle carries the stream past 16 bits; the source's own samples never pass them
    assert max(got) > 1 << 16 > noise


def test_s24c_every_case_at_the_cards_scale_fits_a_segment_and_the_joins_fall_at_every_byte_of_a_beat():
    assert pieces.MOST_FRAMES == 8388484
    fb = (PROF["sample_bits"] + 7) // 8 * PROF["channels"]
    assert fb == s24c.FRAME_BYTES == 9
    beside = (pieces.SEGMENT_BYTES - pieces.GUARD - L.REPLAY_GUARD) // (pieces.SLOT + fb)
    assert beside == s24c.MOST_BESIDE_REPLAY == 6547009
    assert CARD["first"] <= pieces.MOST_FRAMES and CARD["earlier"] <= pieces.MOST_FRAMES
    assert len(s24c.cycle_schedule(CARD["first"])) == 1023 <= C.MAX_INJECT_PENDING
    total = CARD["recordings"] * CARD["each"]
    assert total == 1048640 <= beside
    for name in lrnc.CASES:
        assert s24c.lrnc_case(name, CARD["m"])["frames"] <= pieces.MOST_FRAMES
    beat = pieces.SLOT
    for scale in s24c.SCALES.values():
        assert scale["each"] * fb % beat == fb, scale        # each recording ends 9 bytes past a beat
    assert len(set(k * CARD["each"] * fb % beat for k in range(CARD["recordings"]))) == beat


@pytest.mark.parametrize("scale", sorted(s24c.SCALES))
def test_s24c_the_fabrics_pulses_never_overlap_the_pulses_written_into_the_recordings(scale):
    total = s24c.SCALES[scale]["recordings"] * s24c.SCALES[scale]["each"]
    width = {p: len(C.PULSES[p]) for p in C.PULSE_IDS}
    name = dict((v, k) for k, v in C.PULSE_IDS.items())
    spans = sorted((r["index"], r["index"] + width[name[r["pulse_id"]]])
                   for r in s24c.baked_schedule(total) + s24c.fabric_schedule(total))
    assert all(a[1] <= b[0] for a, b in zip(spans, spans[1:]))
    assert spans[-1][1] <= total
    assert all(r["amplitude_num"] != 0 for r in s24c.baked_schedule(total))
    nums = [r["amplitude_num"] for r in s24c.baked_schedule(total)]
    assert nums[0] == -s24c.LARGEST_NUM and nums[-1] == s24c.LARGEST_NUM


def test_s24c_the_flip_changes_one_bit_of_one_coefficient_and_nothing_else():
    e0 = s24c.matched()
    flip, where = s24c.flipped(e0)
    a, b = weights.unpack(e0), weights.unpack(flip)
    assert (where["filter"], where["channel"], where["bit"]) == s24c.FLIP == (0, 2, 12)
    changed = [(k, c, t) for k, f in enumerate(a["filters"]) for c, row in f.items() for t, v in enumerate(row)
               if b["filters"][k][c][t] != v]
    assert changed == [(0, 2, where["tap"])]
    mask = (1 << C.COEFF_BITS) - 1
    assert (where["before"] & mask) ^ (where["after"] & mask) == 1 << 12
    row = a["filters"][0][2]
    assert abs(where["before"]) == max(abs(v) for v in row)
    rest = ("filters", "sha256")
    assert {k: v for k, v in a.items() if k not in rest} == {k: v for k, v in b.items() if k not in rest}


def test_s24c_under_s16x1_the_case_makers_stream_swap_and_flip_are_card_pys(monkeypatch):
    """The copy held to its original (the design's section 7): with the profile set to s16x1, the case maker's records
    for e0 and for e0_swap's account (a shadow write and a commit before the first frame), and its flip on channel 0,
    are hw/card/card.py's own, byte for byte, at 4,096 frames. card.py ran on the card in round 3."""
    from hw.card import card
    monkeypatch.setattr(s24c, "PROFILE", "s16x1")
    frames = 4096
    e0 = weights.matched_filter("s16x1", tuple(C.PULSES["e0"]), (1,))
    back = weights.matched_filter("s16x1", tuple(reversed(C.PULSES["e0"])), (1,))
    assert s24c.plain_schedule(frames) == card.schedule(frames)
    mine = s24c.packed(s24c.scored(e0, s24c.noise(card.SEED, card.SIGMA, frames), s24c.plain_schedule(frames), frames))
    assert mine == card.packed(card.model_records(e0, frames, card.schedule(frames)))
    at = 65536 * frames // (1 << 17)
    mine_swap = s24c.packed(s24c.scored(e0, s24c.noise(card.SEED, card.SIGMA, frames), s24c.plain_schedule(frames),
                                        frames, swap=(back, at)))
    theirs = card.packed(card.model_records(e0, frames, card.schedule(frames),
                                            before=[("write_shadow", back), ("commit", at)]))
    assert mine_swap == theirs and mine_swap != mine
    flip, where = s24c.flipped(e0, (0, 0, card.FLIP_BIT))
    assert flip == card.flipped(e0)[0]
    assert (where["tap"], where["before"], where["after"]) == card.flipped(e0)[1][2:3] + card.flipped(e0)[1][4:6]


def test_s24c_the_hidden_case_is_at_the_builds_maxima_and_its_caps_take_it():
    c = caps()
    parts = s24c.hidden_parts(random.Random(s24c.SHAPE_SEED), c)
    blob = s24c.hidden_blob(parts, 0, 16)
    config = weights.unpack(blob)
    assert len(config["filters"]) == c["cap_filters"] == 4
    assert [sorted(f) for f in config["filters"]] == [[2], [0], [1], [2]]
    assert all(len(row) == c["cap_taps"] == 128 for f in config["filters"] for row in f.values())
    assert len(config["hidden"]) == c["cap_hidden"] == 12
    HB.against(HB.read(blob), s24c.identity_of(c))
    with pytest.raises(S24CRefusal) as e:
        s24c.fits(blob, dict(c, cap_taps=64), "the hidden case")
    assert e.value.name == "CAPS"


@pytest.mark.parametrize("clause", ["rows", "pool", "hidden"])
def test_s24c_each_clause_of_the_hidden_cases_caps_refusal_alone(clause):
    """hidden_parts' CAPS refusal by each of its three clauses alone, the other two held by the caps file: a build with
    fewer rows than filters, a pool under 3, no hidden unit (the pool and hidden-unit clauses after VS24C, the lead's
    ruling of 09:58, point 4)."""
    c = caps()
    assert c["cap_filters"] <= c["cap_rows"] and c["cap_pool"] >= s24c.POOL_HIDDEN == 3 and c["cap_hidden"] >= 1
    s24c.hidden_parts(random.Random(1), c)
    change = {"rows": {"cap_rows": c["cap_filters"] - 1}, "pool": {"cap_pool": s24c.POOL_HIDDEN - 1},
              "hidden": {"cap_hidden": 0}}[clause]
    with pytest.raises(S24CRefusal) as e:
        s24c.hidden_parts(random.Random(1), dict(c, **change))
    assert e.value.name == "CAPS" and "the hidden case wants" in e.value.detail


def test_s24c_first_light_past_a_segment_or_past_the_injectors_pending_records_is_refused_segment(tmp_path):
    """first_cases' SEGMENT by each clause alone, before anything is written: the short case's frames past one segment
    (first light's own 16,384 frames, 127 truth records, under the pending bound); and first light's truth past the
    1,024 records the injector holds before the start, at 131,328 frames, which fit a segment. The card's 2^17 frames
    give 1,023 records, and 131,200 would give 1,024."""
    assert len(s24c.cycle_schedule(1 << 17)) == 1023 and len(s24c.cycle_schedule(131200)) == C.MAX_INJECT_PENDING == 1024
    assert len(s24c.cycle_schedule(131328)) == 1025 and 131328 <= s24c.MOST_FRAMES
    assert len(s24c.cycle_schedule(1 << 14)) == 127
    for scale, said in (({"first": 1 << 14, "earlier": s24c.MOST_FRAMES + 1}, "frames; one segment holds"),
                        ({"first": 131328, "earlier": 1 << 14}, "truth records are each written before the start")):
        with pytest.raises(S24CRefusal) as e:
            s24c.first_cases(str(tmp_path), scale, caps())
        assert e.value.name == "SEGMENT" and said in e.value.detail, e.value.detail
        assert os.listdir(str(tmp_path)) == []


def test_s24c_a_replay_past_what_a_segment_holds_beside_it_is_refused_segment(tmp_path):
    """replay_cases' SEGMENT alone: one frame more than a segment holds beside its replay (6,547,009 frames, S7),
    refused before any recording is made or folder written."""
    each = s24c.MOST_BESIDE_REPLAY // 2 + 1
    assert s24c.MOST_BESIDE_REPLAY == 6547009 and 2 * each == s24c.MOST_BESIDE_REPLAY + 1
    with pytest.raises(S24CRefusal) as e:
        s24c.replay_cases(str(tmp_path), {"recordings": 2, "each": each}, caps())
    assert e.value.name == "SEGMENT" and "beside its replay one segment holds 6547009" in e.value.detail
    assert os.listdir(str(tmp_path)) == []


def test_s24c_a_folder_not_sealed_is_refused_by_seal_and_by_the_orders_reader(tmp_path):
    """NOT_SEALED from each of its two places: an expectation not yet made (want_of, for a first-light run and an
    LRN-C run, and so seal, which writes nothing); and a folder with no order.txt (read_order)."""
    folder = str(tmp_path)
    for rel in ("first/e0", "lrnc/flow"):
        with pytest.raises(S24CRefusal) as e:
            s24c.want_of(folder, rel)
        assert e.value.name == "NOT_SEALED" and "%s has no expectation yet" % rel in e.value.detail
    with pytest.raises(S24CRefusal) as e:
        s24c.seal(folder)
    assert e.value.name == "NOT_SEALED" and os.listdir(folder) == []
    with pytest.raises(S24CRefusal) as e:
        s24c.read_order(folder)
    assert e.value.name == "NOT_SEALED" and "has no order.txt" in e.value.detail


def test_s24c_a_caps_file_of_another_profile_is_refused(tmp_path):
    with open(s24c.CAPS_FILE, encoding="utf-8") as f:
        want = json.load(f)
    for change in ({"profile": "s16x1"}, {"caps": dict(want["caps"], cap_channels=1)}):
        path = tmp_path / "caps.json"
        path.write_text(json.dumps(dict(want, **change)), encoding="utf-8")
        with pytest.raises(S24CRefusal) as e:
            s24c.read_caps(str(path))
        assert e.value.name == "CAPS"


def test_s24c_control_recordings_too_short_for_every_top_byte_are_refused(tmp_path):
    with pytest.raises(S24CRefusal) as e:
        s24c.replay_cases(str(tmp_path), {"recordings": 16, "each": 1025}, caps())
    assert e.value.name == "TOP_BYTE"
    assert "of the 256 values of their top byte" in e.value.detail


def test_s24c_cases_are_written_once_into_an_empty_folder(tmp_path):
    (tmp_path / "x").write_text("held", encoding="utf-8")
    with pytest.raises(S24CRefusal) as e:
        s24c.cases(str(tmp_path), "short")
    assert e.value.name == "CASES_EXIST"
    assert os.listdir(str(tmp_path)) == ["x"]
