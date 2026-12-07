"""The s24x3 card day's first step, on the box: the image's identity and every capability register held to the
build's, then a raw shape at and past each capability. Round 9, parcel S24C; docs/host/s24c.md.

    python3 hw/s24c/shapes.py --xclbin <image> --shim <libundertone_xrt.so> [--device N] [--cu NAME]
                              [--caps hw/s24c/caps-s24x3.json]

Run from the host tree's root. It is round 3's `hw/card/card.py shapes`, written again for any profile: card.py fixes
s16x1 (`PROFILE`), and is not edited. What it does, in order:
  1. opens the device through the host library and reads the identity block (the library refuses another
     definition's hash);
  2. REFUSED, exit 2, when the image's profile (its cap_sample_bits and cap_channels) is not the caps file's: the
     day's cases are of that profile and would each be refused;
  3. each of the caps file's 17 capability registers against the image's own: the 15 of the identity block, and the
     learner's two (lrn_cap_count_bits, lrn_cap_update_frames), read raw;
  4. for each capability the image advertises, a shape exactly at it and one just past it (`at_and_past`), written
     raw to the core's registers after a reset, then `configure`: the first must leave the core's refusal register 0,
     the second must hold that bound's name. The refusal latch is read and cleared after each. The pairs are
     `rtl/tb/bench_core_control.py`'s at_and_past, as card.py copied them, with the profile a parameter; under s24x3
     the pair for cap_rows is reachable (two filters of three and two rows), as under s16x1 it is not;
  5. a reset, and ONE LINE LAST: "PASS s24c.shapes: ..." and exit 0, or "FAIL s24c.shapes: N wrong" and exit 1.
A failure to open, or a refusal by the library at open, raises: a traceback and no PASS line, which stops the day.

It imports host/, spec/ and the standard library alone: it runs on the box (tests/test_s24c_box.py holds that).
`run(backend, want)` is the steps above over any backend; tests/test_s24c_shapes.py hands it the desktop's stand-in
(`hw/s24c/standin.py`, ShapesCard).

WHAT IT CANNOT SEE: what a shape does past `configure` (no stream runs here); a capability register that reads right
while the logic behind it takes another bound, except at the pairs tried; cap_rectifiers' and cap_blob_versions'
codes beyond their equality to the file's.
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from spec import constants as C          # noqa: E402

CAPS_FILE = os.path.join(ROOT, "hw", "s24c", "caps-s24x3.json")
SHAPE_SCALARS = ("shape_sample_bits", "shape_channels", "shape_filters", "shape_taps", "shape_rectifier",
                 "shape_score_shift", "shape_pool", "shape_hidden", "shape_hidden_shift", "shape_between")
LEARNER_CAPS = ("lrn_cap_count_bits", "lrn_cap_update_frames")


def plain_shape(profile, **over):
    prof = C.PROFILES[profile]
    shape = {"shape_sample_bits": prof["sample_bits"], "shape_channels": prof["channels"], "shape_filters": 1,
             "shape_taps": 1, "shape_rectifier": C.RECTIFIERS["pass"], "shape_score_shift": 0, "shape_pool": 1,
             "shape_hidden": 0, "shape_hidden_shift": 0, "shape_between": 0, "masks": None}
    shape.update(over)
    if shape["masks"] is None:
        shape["masks"] = [1] * min(shape["shape_filters"], C.REGISTERS["shape_masks"][2])
    return shape


def words_in(shape):
    rows = sum(bin(m).count("1") for m in shape["masks"][:shape["shape_filters"]])
    k, h = shape["shape_filters"], shape["shape_hidden"]
    return rows * shape["shape_taps"] + (h * k + h if h else k)


def masks_for_rows(channels, rows):
    masks, left = [], rows
    while left > 0:
        n = min(channels, left)
        masks.append((1 << n) - 1)
        left -= n
    return masks


def at_and_past(profile, caps):
    """(capability, the shape at it, the shape past it, the refusal's name) for each capability a shape can reach."""
    def p(**over):
        return plain_shape(profile, **over)
    out = [
        ("cap_filters", p(shape_filters=caps["cap_filters"]), p(shape_filters=caps["cap_filters"] + 1), "SHAPE_FILTERS"),
        ("cap_taps", p(shape_taps=caps["cap_taps"]), p(shape_taps=caps["cap_taps"] + 1), "SHAPE_TAPS"),
        ("cap_pool", p(shape_pool=caps["cap_pool"]), p(shape_pool=caps["cap_pool"] + 1), "SHAPE_POOL"),
        ("cap_score_shift", p(shape_score_shift=caps["cap_score_shift"]),
         p(shape_score_shift=caps["cap_score_shift"] + 1), "SHAPE_SHIFT"),
        ("cap_hidden", p(shape_hidden=caps["cap_hidden"]), p(shape_hidden=caps["cap_hidden"] + 1), "SHAPE_HIDDEN"),
        ("cap_hidden_shift", p(shape_hidden=1, shape_hidden_shift=caps["cap_hidden_shift"]),
         p(shape_hidden=1, shape_hidden_shift=caps["cap_hidden_shift"] + 1), "SHAPE_HIDDEN_SHIFT"),
        ("cap_sample_bits", p(shape_sample_bits=caps["cap_sample_bits"]),
         p(shape_sample_bits=caps["cap_sample_bits"] + 1), "PROFILE_UNKNOWN"),
        ("cap_channels", p(shape_channels=caps["cap_channels"]),
         p(shape_channels=caps["cap_channels"] + 1), "PROFILE_UNKNOWN"),
    ]
    channels = C.PROFILES[profile]["channels"]
    at, past = masks_for_rows(channels, caps["cap_rows"]), masks_for_rows(channels, caps["cap_rows"] + 1)
    if len(past) <= caps["cap_filters"]:
        out.append(("cap_rows", p(shape_filters=len(at), masks=at), p(shape_filters=len(past), masks=past), "SHAPE_ROWS"))
    return out


def read_caps(path=CAPS_FILE):
    with open(path, encoding="utf-8") as f:
        want = json.load(f)
    prof = C.PROFILES[want["profile"]]
    if (want["caps"]["cap_sample_bits"], want["caps"]["cap_channels"]) != (prof["sample_bits"], prof["channels"]):
        raise ValueError("the caps file's sample bits and channels are not its profile's, %s" % want["profile"])
    return want


def run(backend, want, say=print):
    """The steps of the module over `backend`: 0 PASS, 1 FAIL, 2 REFUSED (the image's profile not the file's)."""
    from host import library as L
    from host.drive import Host
    lib = Host(backend, trace=[])
    ident = lib.open()
    caps = ident["caps"]
    say("identity: id 0x%08X, spec_version %d, spec_hash %064x, profile %s"
        % (ident["id"], ident["spec_version"], ident["spec_hash"], ident["profile"]))
    say("caps: %s" % json.dumps(caps, sort_keys=True))
    if ident["profile"] != want["profile"]:
        say("REFUSED s24c.shapes PROFILE: the image is %s; the day's cases are %s" % (ident["profile"], want["profile"]))
        return 2
    seen = dict(caps)
    for name in LEARNER_CAPS:
        seen[name] = lib.raw_read(L.offset(name))
    bad = 0
    for name in sorted(want["caps"]):
        ok = seen.get(name) == want["caps"][name]
        bad += not ok
        say("%-4s %-22s the image says %s, the build's file %s" % ("ok" if ok else "BAD", name, seen.get(name),
                                                                    want["caps"][name]))
    for cap, at, past, name in at_and_past(ident["profile"], caps):
        for which, shape, code in (("at", at, 0), ("past", past, C.REFUSAL_CODES[name])):
            lib.reset()
            for reg in SHAPE_SCALARS:
                lib.raw_write(L.offset(reg), shape[reg])
            for k, mask in enumerate(shape["masks"]):
                lib.raw_write(L.offset("shape_masks", k), mask)
            lib.raw_write(L.offset("configure"), words_in(shape))
            got = lib.raw_read(L.offset("refusal"))
            lib.raw_write(L.offset("refusal"), 0)
            ok = got == code
            bad += not ok
            say("%-4s %-16s %-6s refusal %2d %-20s %s" % ("ok" if ok else "BAD", cap, which, got,
                L.NAME_OF.get(got, "none" if got == 0 else "?"), "" if ok else "wanted %d" % code))
    lib.reset()
    if bad:
        say("FAIL s24c.shapes: %d wrong" % bad)
        return 1
    say("PASS s24c.shapes: the image is %s, its %d capability registers the build's, every shape at a capability "
        "taken and every one past it refused by its name" % (ident["profile"], len(want["caps"])))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="the s24x3 card day's raw shapes")
    ap.add_argument("--xclbin", required=True)
    ap.add_argument("--shim", required=True)
    ap.add_argument("--device", type=int, default=0)
    ap.add_argument("--cu", default="undertone_krnl")
    ap.add_argument("--caps", default=CAPS_FILE)
    a = ap.parse_args(argv)
    want = read_caps(a.caps)
    from host.backend_xrt import Backend
    with Backend(a.xclbin, device=a.device, cu_name=a.cu, shim_path=a.shim) as backend:
        code = run(backend, want, say=lambda line: print(line, flush=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
