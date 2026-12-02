"""E3C: the host library's check of a replay's recordings, its second reader of the recording format, and the replay
buffer's bytes (host/library.py, round 8; docs/host/e3c.md, section 5).

The library reads a recording with its own code, as host/blob.py reads a blob: the format of model/source.py's
docstring, written again. So the two readers are held to one answer, under both profiles: on recordings the model
writes, the payload, frames and SHA-256; and on each fault alone, the same refusal by the same name. Each fault: fewer
bytes than a header, the magic, version 2 (REPLAY_FORMAT); reserved 1 (RESERVED_BITS); another sample width, another
count of channels (REPLAY_PROFILE); a payload a byte short or over (REPLAY_FORMAT); the header's SHA-256 one bit off,
the payload one bit off (REPLAY_HASH); a str (REPLAY_FORMAT). Two faults together are refused under the earlier
name, so the order is held too. Then the list's own checks: the caller's hash for each payload (REPLAY_HASH), its form
(ValueError), a replay of no recording or of no frame (REPLAY_FORMAT); the replay buffer's bytes, a guard of the
pattern and then the payloads; and what a buffer read back says, recording by recording, guard and all.

The procedure that writes the buffer and the replay's registers waits on RTL-R's ruled design (the lead's ruling,
2026-12-02 08:17); these checks are what it makes before any write.
"""
import hashlib
import importlib.util
import os

import pytest

from spec import constants as C
from model import source
from model.refusal import Refusal

from host import library as L

PROFILES = sorted(C.PROFILES)


def recording(profile, frames=37, seed=2026120232):
    return source.recording(profile, list(source.Noise(profile, seed, 1477, 1, frames)))


def patch(data, at, raw):
    return data[:at] + raw + data[at + len(raw):]


def field_at(name):
    at = 0
    for n, size in source.HEADER:
        if n == name:
            return at, size
        at += size
    raise KeyError(name)


def with_field(data, name, value):
    at, size = field_at(name)
    return patch(data, at, value.to_bytes(size, "little"))


def faults(profile):
    good = recording(profile)
    prof = C.PROFILES[profile]
    other = [p for p in PROFILES if p != profile][0]
    h_at, _ = field_at("sha256")
    flip = lambda data, at: patch(data, at, bytes([data[at] ^ 1]))  # noqa: E731
    return {
        "fewer bytes than a header": (good[:source.HEADER_BYTES - 1], "REPLAY_FORMAT"),
        "the magic": (patch(good, 7, b"X"), "REPLAY_FORMAT"),
        "version 2": (with_field(good, "version", 2), "REPLAY_FORMAT"),
        "reserved 1": (with_field(good, "reserved", 1), "RESERVED_BITS"),
        "another sample width": (with_field(good, "sample_bits", C.PROFILES[other]["sample_bits"]), "REPLAY_PROFILE"),
        "another count of channels": (with_field(good, "channels", prof["channels"] + 1), "REPLAY_PROFILE"),
        "a payload a byte short": (good[:-1], "REPLAY_FORMAT"),
        "a payload a byte over": (good + b"\0", "REPLAY_FORMAT"),
        "the header's SHA-256 one bit off": (flip(good, h_at), "REPLAY_HASH"),
        "the payload one bit off": (flip(good, len(good) - 1), "REPLAY_HASH"),
        "a str": ("not bytes", "REPLAY_FORMAT"),
        "reserved 1 and the payload one bit off": (flip(with_field(good, "reserved", 1), len(good) - 1), "RESERVED_BITS"),
        "another width and a byte short": (with_field(good, "sample_bits", C.PROFILES[other]["sample_bits"])[:-1],
                                           "REPLAY_PROFILE"),
        "a byte short and the header's SHA-256 off": (flip(good, h_at)[:-1], "REPLAY_FORMAT"),
        "version 2 and reserved 1": (with_field(with_field(good, "version", 2), "reserved", 1), "REPLAY_FORMAT"),
    }


def test_e3c_the_librarys_recording_format_is_the_models():
    assert L.RECORDING_HEADER == source.HEADER and L.RECORDING_MAGIC == source.MAGIC
    assert L.RECORDING_VERSION == source.FORMAT_VERSION and L.RECORDING_HEADER_BYTES == source.HEADER_BYTES == 56
    assert L.REPLAY_GUARD == 4096 and L.PATTERN == 0xA5


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_the_two_readers_give_one_payload_for_the_models_recordings(profile):
    for frames in (1, 37, 512):
        data = recording(profile, frames)
        payload, n, digest = L.check_recording(data, profile)
        assert payload == data[56:] and n == frames == len(source.parse_recording(profile, data))
        assert digest == hashlib.sha256(payload).hexdigest() == data[24:56].hex()
        assert payload == source.stream_bytes(profile, source.parse_recording(profile, data))
    empty = source.recording(profile, [])
    assert L.check_recording(empty, profile)[:2] == (b"", 0) and source.parse_recording(profile, empty) == ()


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_each_fault_of_a_recording_alone_is_refused_by_both_readers_under_one_name(profile):
    for what, (data, name) in faults(profile).items():
        with pytest.raises(Refusal) as mine:
            L.check_recording(data, profile)
        with pytest.raises(Refusal) as model:
            source.parse_recording(profile, data)
        print("CONTROL e3c recording %s, %s: the library %s, the model %s" % (profile, what, mine.value.name, model.value.name))
        assert mine.value.name == model.value.name == name, (profile, what, mine.value.name, model.value.name)
    good = recording(profile)
    other = [p for p in PROFILES if p != profile][0]
    with pytest.raises(Refusal) as e:
        L.check_recording(good, other)
    assert e.value.name == "REPLAY_PROFILE", "a recording of one profile handed to a build of the other"


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_a_replays_list_is_checked_recording_by_recording_and_against_the_callers_hashes(profile):
    recs = [recording(profile, n, 2026120232 + n) for n in (5, 0, 64)]
    got = L.check_recordings(recs, profile)
    assert got["frames"] == [5, 0, 64] and got["total"] == 69
    assert got["payloads"] == [r[56:] for r in recs] and got["bytes"] == sum(len(r) - 56 for r in recs)
    assert got["sha256"] == [hashlib.sha256(r[56:]).hexdigest() for r in recs]
    assert L.check_recordings(recs, profile, got["sha256"])["total"] == 69, "the caller's own hashes pass"
    for i in range(3):
        wrong = list(got["sha256"])
        wrong[i] = hashlib.sha256(b"another block").hexdigest()
        with pytest.raises(Refusal) as e:
            L.check_recordings(recs, profile, wrong)
        assert e.value.name == "REPLAY_HASH" and ("recording %d's payload" % i) in e.value.detail
    for what, expected in (("one short", got["sha256"][:2]), ("one over", got["sha256"] + got["sha256"][:1]),
                           ("upper case", [h.upper() for h in got["sha256"]]), ("a str", "".join(got["sha256"])),
                           ("not hex", ["z" * 64] * 3), ("bytes", [bytes.fromhex(h) for h in got["sha256"]])):
        with pytest.raises(ValueError) as e:
            L.check_recordings(recs, profile, expected)
        assert not isinstance(e.value, Refusal), what
    for what, bad in (("no recording", []), ("not a list", recs[0]), ("no frame", [recs[1], recs[1]])):
        with pytest.raises(Refusal) as e:
            L.check_recordings(bad, profile)
        assert e.value.name == "REPLAY_FORMAT", what
    broken = faults(profile)["reserved 1"][0]
    with pytest.raises(Refusal) as e:
        L.check_recordings(recs[:2] + [broken], profile, got["sha256"])
    assert e.value.name == "RESERVED_BITS" and "recording 2" in e.value.detail, "a later recording's own fault, by name"


@pytest.mark.parametrize("profile", PROFILES)
def test_e3c_the_replay_buffer_is_a_guard_then_the_payloads_and_its_read_back_names_each_recording(profile):
    recs = [recording(profile, n, 2026120240 + n) for n in (3, 7, 2)]
    checked = L.check_recordings(recs, profile)
    data = L.replay_bytes(checked)
    assert data == bytes([0xA5]) * 4096 + b"".join(r[56:] for r in recs)
    assert L.replay_read_back(data, checked) == (checked["sha256"], True)
    for k in range(3):
        at = 4096 + sum(len(r) - 56 for r in recs[:k])
        changed = patch(data, at, bytes([data[at] ^ 0x80]))
        hashes, guard = L.replay_read_back(changed, checked)
        assert guard and [i for i in range(3) if hashes[i] != checked["sha256"][i]] == [k], "that recording's alone"
    for at in (0, 4095):
        assert L.replay_read_back(patch(data, at, b"\0"), checked) == (checked["sha256"], False), "the guard"
    for bad in (data[:-1], data + b"\0"):
        with pytest.raises(ValueError):
            L.replay_read_back(bad, checked)


def test_e3c_control_a_profile_whose_range_is_not_its_bytes_is_refused_at_the_librarys_import():
    """The library checks no sample of a payload because every value of each profile's bytes is in its range; a profile
    under which that is not so must stop the library at import, ImportError, not pass a sample model.source refuses."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "host", "library.py")
    kept = C.PROFILES["s16x1"]["sample_min"]
    try:
        C.PROFILES["s16x1"]["sample_min"] = -32767
        spec = importlib.util.spec_from_file_location("e3c_library_copy", path)
        with pytest.raises(ImportError) as e:
            spec.loader.exec_module(importlib.util.module_from_spec(spec))
        assert "s16x1" in str(e.value)
    finally:
        C.PROFILES["s16x1"]["sample_min"] = kept
    spec = importlib.util.spec_from_file_location("e3c_library_copy", path)
    spec.loader.exec_module(importlib.util.module_from_spec(spec))
