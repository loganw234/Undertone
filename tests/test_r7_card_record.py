"""Round 7's card day, its committed record, held: the committed files are still those the day left, the tree's
judges say of the record what their committed outputs say, and the record says what those outputs say.

The card day was the lead's, on 2026-12-01, 14:55:07 to 15:07:36 on the box's U50 (docs/studies/CARD-r7.md), the
afternoon before the window then booked for it, from r7's host tree at 7e14a59, on one image: l-r1, the full link of
9bd2915 (the learner's reset with its clear a clock late, R1), `--floorplan split`, DATA_CLK 100 MHz. Four steps, one
after another, each copied back to the desktop and judged there before the next:
  - C1: stage E2's short form, 4 runs (`hw/e2c/e2c.py compare --form short`);
  - C2: E2's full form, 12 runs (`--form full`);
  - C3: LRN-C's four runs (`hw/lrnc/lrnc.py compare`);
  - C4: E0's ten timed generations, the device opened each generation, then kept open (`hw/e0c/e0c.py timed-judge`).
The gate cannot run it again: it needs the card, and the runs' records are not committed. What a reader has is
under docs/studies/r7-card/:
  - cases/: the model's side, made on the desktop at e900748 and hashed before the card ran (the round's ledger,
    2026-11-30 13:57): each cases folder's list of SHA-256 as made then (e2.sha256, lrnc.sha256, e0t.sha256), and
    the files of it the judges' lines read: E2's two run orders and every run's expectation, with each form's
    premise (cases/e2/); LRN-C's order and its three cases' expectations (cases/lrnc/); the ten timed sets'
    (cases/e0t/timed/expected.json). LRN-C's are round 7's own: they differ from round 5's, under
    docs/studies/learn-card/expect/, in their definition's hash and in a twentieth register, lrn_status's bit
    reset_named;
  - e2-short/, e2-full/, lrnc/: what the judge printed (compare-output.txt) and wrote (card-e2c-<form>.json,
    card-lrnc.json); the box's SHA256SUMS of the run folder (records-sha256.txt); each run's report.json and log;
    the box's log of the step (day.log);
  - timed/: for each way, `timed` (opened each generation) and `timed-kept`, what hw/e0c/timed.py wrote
    (<way>/timed.json) and printed (<way>.log) on the box, and what the timed judge printed on the desktop
    (<way>-judge-output.txt); the box's SHA256SUMS of the run folder; the step's log.
The printed outputs are the judges run again on the desktop on 2026-12-01, 15:21:56 to 15:24:27, at 7e14a59, on the
copied-back folders and cases the lead judged, from the repository's root with relative paths, each a Windows
redirect whose committed bytes are the run's with each line end made a line feed. The lead's own printed outputs of
the day were not kept. Each verdict line is the one the round's ledger gives, and each JSON a judge wrote again was
byte for byte the one it wrote on the day.
Left out, with no hash here: every records.bin, 2,672,398,848 bytes of the card's; the seven trace.json the desktop
holds, 87,716,203 bytes (E2's s-learner, s-moved and f-learner-p0, which the box's sums name, and LRN-C's four, which
its sums do not); each step's six xbutil reports, which the box's sums name and whose lines that matter the step's log
holds; and every .bin of the cases (the model's kept records, its reads, the statistics' reads, the frames before H).

So this file holds four things:
  - each file has the SHA-256 it had when it was put in the tree, and the folder holds nothing else;
  - the tree's judges, given only the committed files, print the committed outputs: `e0c.timed_judge` each way's,
    byte for byte, returning 0; LRN-C's `_ops_lines` and `_registers_lines` each run's lines of its output, word for
    word; and E2's own `ops_lines` and `registers_lines`, from each learner run's report.json, its lines of each
    form's output, word for word, every run's head line before them. Each skips by name, R7-CARD-STALE, once the
    definition has moved past the record's;
  - the record and the printed outputs agree on what each verdict rests on, reading no definition and no judge:
    the committed cases are the bytes their lists named before the card; the committed reports, logs and timed.json
    are the bytes the box's sums name, and the sums name nothing else; every records hash the box took is the
    model's; each step's log names the image by its SHA-256, the card HEALTHY before and after with the image's
    UUID loaded, and each run IDENTICAL by that hash; each verdict is PASS;
  - the control: one comment line of the definition changed makes each judge's test skip by that name.

This file is the record's and is NOT named test_p0_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The round's ledger, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the
    model's expectation;
  - what needs the records themselves: E2's probe and its 64 taps, each model's reads against the statistics', E2F's
    judge on the card's reads, E2's control and LRN-C's control. They need the card's records, the model's kept
    records and the statistics' reads, none of them committed. Their lines are held as printed, in their shape;
  - the flags of E2's card records: the judge reads them from records.bin, and a head line without its flags clause
    is held as printed. The control's record, 221,184, is E2C's stated prediction (docs/host/e2c.md), not read from
    the cases, whose cases.json is not committed;
  - that the outputs are the day's text: they were printed again, and are held to the day by their verdicts, the
    lines the ledger quotes and the JSONs written again. The judges are deterministic on these files (BELIEVED);
  - the times: each part is as timed.py measured it on the box, held for the card day (B0568); nothing here measures
    again, and the rates are the judge's COMPUTED lines;
  - what is held only by a file's hash: each report's truth records, least slack and queue peak, each timed
    generation's parts and its truth records; the steps' times, the card's power and temperatures; the bookings;
  - docs/studies/CARD-r7.md itself: no test reads the study, so a figure miscopied there from the record is seen
    only by reading the two side by side;
  - whether the judges are right: their own gates are E0C's, LRN-C's and E2C's, in tests/test_e0c_*.py,
    tests/test_lrn_c_*.py and tests/test_e2c_*.py.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.e0c import e0c
from hw.e2c import e2c
from hw.lrnc import lrnc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "r7-card")
# `sha256sum` of the committed files, taken when they were put in the tree, 2026-12-01. The three lists under cases/
# are the ones the round's ledger names before the card ran (2026-11-30 13:57): 65685819..., a1d5a0c3..., b0a3e049...
SHA256 = {
    "cases/e0t.sha256": "b0a3e0494abff3f8c68ce4c3b92db19963d838dbaa4cdba1620de9b5db1fd0d1",
    "cases/e0t/timed/expected.json": "8623ffd9e53f4c6787cea5b89e09ce4408f574c3194bfac1b84aa0943a1e623e",
    "cases/e2.sha256": "65685819e9eb869474d9592531e3e2f63a1890d5454974361beaeb13125c40cc",
    "cases/e2/expect/f-e1-p0.json": "19f667e0ea47b31652eb51ea3410a27e5ab085f159620a06fad16a3a2e9b7f0a",
    "cases/e2/expect/f-e1-p1.json": "9dd27986e81fe287beec3f38edd882ba92559906d31b04864c182b71e9d895f9",
    "cases/e2/expect/f-e1-p2.json": "7981d316e5153b6e09e0de7d0e95fa1358916b980612bbba70805a69ae08a555",
    "cases/e2/expect/f-e1-p3.json": "4f1e30318c750478735a06ea5130021ca6a93e7382f33faff2bb245b734e5270",
    "cases/e2/expect/f-frozen-p0.json": "18b86c2444ffe7b2b0e25907efdee0aa6fa4beb96873185a7d34f17329c30f9e",
    "cases/e2/expect/f-frozen-p1.json": "047deb6c25418814a0cced62069df0735b85fd7e25b3dcd5e7017452fd04aae8",
    "cases/e2/expect/f-frozen-p2.json": "46a31adad563dac9dece7c5f5bf4f88502bafc82ae2348181aba26d1393d1bbd",
    "cases/e2/expect/f-frozen-p3.json": "fb9f2496038bf25a12539f9b099f5c2e0ac6d9bae1f59e280e0a674437e4849e",
    "cases/e2/expect/f-learner-p0.json": "019a382fbc30a355df7b5cb2e6e30cf8a5308936462f68bd73873cb64678489f",
    "cases/e2/expect/f-learner-p1.json": "6bcb5c0b88803c465aec810c310f617bad3ec6673d5c9652def933987d2e33e7",
    "cases/e2/expect/f-learner-p2.json": "d6631421ea77e3b3b64e12677f5f8b322f333893d83793ca856d52ec38577f63",
    "cases/e2/expect/f-learner-p3.json": "634fe91e0ab709dfaf3e0a96794b740a92b93ea67e51f583a4f9b198e8281e04",
    "cases/e2/expect/full.json": "d3cee55eaa64f237b0cfe9096d65feae79094d7c47c8a47f60ca9268001042ca",
    "cases/e2/expect/s-e1.json": "6e0a21e047115ed87439e4437780195d8f9ca60788f4d347ac95a7eaefebb304",
    "cases/e2/expect/s-frozen.json": "946049e110aebb60bc8b27bc65916d4169dbdb03ffa237ce910344598cbb6531",
    "cases/e2/expect/s-learner.json": "d2387c3ea0bc40c08726e4f04cb2f71704a7980f085add9d13a9f4a2a7020832",
    "cases/e2/expect/s-moved.json": "4db8f7c090380371b51038fb98f0c6c00ce01c0946e3f0fcdd83193efb7d3536",
    "cases/e2/expect/short.json": "b35f17c3918c0e4aa9a09fc269c1fe739a382bf130467081d9188a572dcb6f85",
    "cases/e2/order-full.txt": "a039003e0ed62976ba1f4bca032e952e608f7424752dd9ecbf7a0bd6d5c5653d",
    "cases/e2/order-short.txt": "aac029cb0c3e9c523a8179a44a4add8d3b58f85ffc73a935059df6547da3d800",
    "cases/lrnc.sha256": "a1d5a0c375743ce01194aefa060ec220454c44ece8b56f0548289f390ca28fb1",
    "cases/lrnc/expect/flow/expected.json": "65d3048d616196210a438d4b7ad7e1c05f1a3f3779d08d243a19d17166c0349d",
    "cases/lrnc/expect/moved/expected.json": "06cbdbe6978ea7947ec33649bc5aba6158a306830dfc0250af0f501770db8575",
    "cases/lrnc/expect/rich/expected.json": "a0e5494671b31acd9ff7bc39036426234c34d07c13dec5fc96a42d5c77f84e2b",
    "cases/lrnc/order.txt": "0089a003647c591ba1cf277d473f61affc8ac771db4706f35edd807dad64cb44",
    "e2-short/card-e2c-short.json": "7dc87998c78bc7f14f6468a1ef40c23dc3202938814e38c031affba72a233768",
    "e2-short/compare-output.txt": "8731e054d5bcae75f3e6d0ec5a1d8948b4e667fcdddb068534ebea6c552997a9",
    "e2-short/day.log": "acdae0ea74f039dda91ea20d5ff6eb6e8996d22b8acda40ecb35441dc7d5b797",
    "e2-short/records-sha256.txt": "cf3cedb1c3e1d066074d4c9936a1740e1fd442b248efbc59f03269a45475b211",
    "e2-short/runs/s-e1.log": "64db44905c732abb1174480c643ca0c1c252bba01aed3118a5e20c15ec49dd60",
    "e2-short/runs/s-e1/report.json": "a806c331bd72c4a6cc0f683e26283e692b6cfaa162eea0a7a825c1d4bb170916",
    "e2-short/runs/s-frozen.log": "ee9a43301727d17ac2f80c75091ae030fbd69f8585d6f790a3b51c37c2943744",
    "e2-short/runs/s-frozen/report.json": "05ef1195b6bffc7a3a6d051cd58f1e3def77e1caf463df4817327a70c780de83",
    "e2-short/runs/s-learner.log": "0e8640ddc265c5ba3cce952501799c8ebbcc9ba076a099f82d1e697d44ab6bdf",
    "e2-short/runs/s-learner/report.json": "dbc9b2dde3686f549d877caf0a5e6b10a7ef745c93df51708ca5567501a8c281",
    "e2-short/runs/s-moved.log": "5173386ab102bc8d91e8300eb6f23c999ec656c6d4c3c0cedbbb26def90196ee",
    "e2-short/runs/s-moved/report.json": "cc76f8afe98e2262e3d4db4f9aa71a4e677f8db40564f0e23a2749d77d271d83",
    "e2-full/card-e2c-full.json": "f880bc46e7dd9bdda033abfe843afec23ba3d517807e67549309f291940c26b7",
    "e2-full/compare-output.txt": "732a99ab5a07bc2813b023b6e6a797026a744f62d69b6c2428940f841f5f1b96",
    "e2-full/day.log": "fe4dc06975852c152437a0e4ab1099d22e5845f6b129a55833918c478f8bf3bb",
    "e2-full/records-sha256.txt": "09d4ad5ab1434b347892077f6e8868521542165bfa0760dd87c97d5ca1406541",
    "e2-full/runs/f-e1-p0.log": "fdf417598755956172db4274c37e147b027a9a1793aca8f9769c87e812a877ed",
    "e2-full/runs/f-e1-p0/report.json": "2b276bf43577e9d50fafdcb3e8d8c41b129303a24504a2edf20afe470069d660",
    "e2-full/runs/f-e1-p1.log": "1d91bef7796398d1f313ba6ba9d88208d19ef7e1c366afbeda7c986c3477fc5c",
    "e2-full/runs/f-e1-p1/report.json": "2b276bf43577e9d50fafdcb3e8d8c41b129303a24504a2edf20afe470069d660",
    "e2-full/runs/f-e1-p2.log": "190a7403e0536517cedaa2dee16dcd4d5629d7630c584583267ac757a5d59a13",
    "e2-full/runs/f-e1-p2/report.json": "2fae6daa6a44dc37bc5395365c737ba5b8a5bac24d786c0987df00bcb613b976",
    "e2-full/runs/f-e1-p3.log": "43b11c206e5ad5c16aec04ce72e633db8c9a4f2b04615643d7770cfa9b4e1e47",
    "e2-full/runs/f-e1-p3/report.json": "76352e04b166267a39479281f31679f6d8685ee12190422790023bd89fa05d76",
    "e2-full/runs/f-frozen-p0.log": "8c87b56d5e2e87fbd51d057e9ce1729533b7ce015718889ca9a5dc539342f9f8",
    "e2-full/runs/f-frozen-p0/report.json": "2b276bf43577e9d50fafdcb3e8d8c41b129303a24504a2edf20afe470069d660",
    "e2-full/runs/f-frozen-p1.log": "709e5a12cc456d9bda7140bd2351b8eb97fc2996532d0fc52fb3ddc1f3c2725f",
    "e2-full/runs/f-frozen-p1/report.json": "2b276bf43577e9d50fafdcb3e8d8c41b129303a24504a2edf20afe470069d660",
    "e2-full/runs/f-frozen-p2.log": "d0e4433d2fc8dbdb728b3c82a3f65a592b15b6ff7354fcb5ae7aa765e23876ad",
    "e2-full/runs/f-frozen-p2/report.json": "b0716a04f9e3a3bc6996cf570fa342cbfaeb96571bbd49594400569129581843",
    "e2-full/runs/f-frozen-p3.log": "762e16b3a84f67f8fdd8be27b7ac45974e26b278782c2cd916c092c186f0d538",
    "e2-full/runs/f-frozen-p3/report.json": "a290dc0e96390779923c0c2796437acfa7274b52f96c46f3473bd1a607e6ae79",
    "e2-full/runs/f-learner-p0.log": "0c9546e4fa6cea835d2c277614baeec20b79230c2604306bc49b2f3cb7e26c3e",
    "e2-full/runs/f-learner-p0/report.json": "bda1406db79d901c1c7bb40ab19c5afef22f8744fcd70824b00f2c15ad8350cf",
    "e2-full/runs/f-learner-p1.log": "f308f0fe65e03bb46bda3ef061c4ed735210944f0fca40874a160987e6943160",
    "e2-full/runs/f-learner-p1/report.json": "2b276bf43577e9d50fafdcb3e8d8c41b129303a24504a2edf20afe470069d660",
    "e2-full/runs/f-learner-p2.log": "fcf93bb616c3656cf84b0828f70a06939228e581f40d67eb95532ba208132d32",
    "e2-full/runs/f-learner-p2/report.json": "2425416eb423018a5bcd1e9098c5a969b71735bdddb10ab0cf18f9b30093ebae",
    "e2-full/runs/f-learner-p3.log": "a8ffe20cb8e759bb75cf3c079a375c767df10fbf0c5ea55c75adf4b582b1442b",
    "e2-full/runs/f-learner-p3/report.json": "c195c14075e24f0e492c53d49518d5540d5f779cce7b8f25c8099f152908cd62",
    "lrnc/card-lrnc.json": "bee304f9e988773fb52f998340f4b3fe7c4331d6cbeeb85b97aae29b30e3ce69",
    "lrnc/compare-output.txt": "944b5d2cc7b978a7474440265858886f415f7a82224802b68e6dcc43203aee14",
    "lrnc/day.log": "9d53cba0eb1274d548cc493ecab664ac22fb94362ed0852a993ece38a8681346",
    "lrnc/records-sha256.txt": "ec86021c5bd3778d422ef981ef749992a429a7ca31ef8834fba9728cb01ce9d3",
    "lrnc/runs/flow-again.log": "3a82969e3e89477f4955374cfcb9a01488d990f3acaf165fc252bc4d5bf03125",
    "lrnc/runs/flow-again/report.json": "689c23ae5130a253522218fc0d49ceb824d3383aaedc52393acdf638506d93a0",
    "lrnc/runs/flow.log": "785ca728320a44401a1fccf73865bc5ef190a410c83d03910ba134b054d8279d",
    "lrnc/runs/flow/report.json": "b701f61c10b4998b5d1236f33684cc9db26953a8abb1bcbc15ca078c470684b0",
    "lrnc/runs/moved.log": "d683a967fbf3f264451218c16bdde28e70d13c327467463f668edcf7341103a2",
    "lrnc/runs/moved/report.json": "5ec66d70da4413b6f161115fc43b5e8e87b35d4cd40afb3fad41228be5c3f808",
    "lrnc/runs/rich.log": "254ba21f126adb092a7c594e10bbceecb7dd99aa8830094fb274e82c2dc26da6",
    "lrnc/runs/rich/report.json": "d1aea2276c129e8ec31554f14b9e90e4b0daa3f3c87493ea1302924c58483fd3",
    "timed/day.log": "6cbc8ef37f233a591ac4d84ae1d6d150ca2f5f302247fc14dcd74680299dfb27",
    "timed/records-sha256.txt": "899cd370e9a85063c695afe2069d61b4b3ced85994d61f02fba61c937b5a0dab",
    "timed/timed-judge-output.txt": "bb07a1fa0ac3914849ba3dd9ccbb8298c8c07210d515acf3aa10a08dc752a7f8",
    "timed/timed-kept-judge-output.txt": "80a637bf9e368a0a030c9d02cba207b4be7a82ef29b6d0bad933946150fd4603",
    "timed/timed-kept.log": "32641d3b0d6f462197d8cca7e4db787999da4a76f3eb9950c09ba8fe57a4a7ec",
    "timed/timed-kept/timed.json": "3bfc6410fae080e0edb3098f7417730c02e7a9581ed5a3784755d3dff1be843f",
    "timed/timed.log": "ad1ce93d2d09987f834aacb492f5ba22d069b873a3d4be71d04098ac13f2ff82",
    "timed/timed/timed.json": "9967e96746e2c098adbcacab6bfe618a13252a5f044695197cd598cd222d2311",
}
# The image by its SHA-256 and its xclbin UUID, and the paths each step's log names it by (the round's ledger,
# 2026-12-01 14:32 and 14:43: img-r7's path is the box's link to l-r1's image).
IMAGE = "bff244050b062e53b25e51bda8a26a957e1699f6720a351dfa7df4276f5ff0ff"
UUID = "A77E85B7-9B5C-36C6-F6AE-1A8C4ED3EFF1"
LINK = "/data/undertone-r7/l-r1/out/undertone_hw.xclbin"
DAYS = {"e2-short": LINK, "e2-full": LINK, "lrnc": "/data/undertone-r7/img-r7/out/undertone_hw.xclbin", "timed": LINK}
XBUTIL = ["%s_%s.txt" % (when, report) for when in ("before", "after")
          for report in ("dynamic-regions", "electrical", "thermal")]
FORMS = ("short", "full")
WAYS = ("timed", "timed-kept")
LRNC_ORDER = [("flow", "flow"), ("rich", "rich"), ("moved", "moved"), ("flow-again", "flow")]
NAMED_EPOCH = 16    # the named set's epoch in E2F's layout (docs/host/e2c.md, section 4)
MOVED_AT = 221184   # E2F's predicted first record of the short form's control (docs/host/e2c.md, section 6)
E2F_LINE = ("== E2C E2F JUDGE: every entry's counts and the part's checks the software part's; E2F's verdict PASS, "
            "the software's")
LRNC_VERDICT = "== LRN-C CARD VERDICT: PASS"
TIMED_VERDICT = "== E0C TIMED VERDICT: PASS, every generation's records and counts the model's"
FAILED_WORDS = ("DIFFERENT", "OUTSIDE", "NOT the model's", "NOT RUN", "NOT SEEN", "DIFFER:", "NOT EQUAL", "FAIL")
STALE = "R7-CARD-STALE"


def data(name):
    with open(os.path.join(FOLDER, *name.split("/")), "rb") as f:
        return f.read()


def lines(name):
    return data(name).decode("utf-8").rstrip("\n").split("\n")


def loaded(name):
    return json.loads(data(name))


def digest(name):
    return hashlib.sha256(data(name)).hexdigest()


def sums(name):
    """A box's SHA256SUMS as {path: hash}."""
    out = {}
    for line in lines(name):
        value, path = line.split("  ", 1)
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = value
    return out


def listed(name):
    """A cases folder's list, `sha256sum -b` from inside it, as {path: hash}, its "./" taken off."""
    out = {}
    for line in lines(name):
        value, path = line.split(" *", 1)
        path = path[2:] if path.startswith("./") else path
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = value
    return out


def stale_reason(names):
    """None when every named file was made under the tree's definition, else the skip's reason, by name."""
    for name in names:
        got = loaded(name).get("spec_sha256")
        if got != C.SPEC_SHA256:
            return "%s: %s names the definition %s..., the tree's is %s...; the record is not judged under " \
                   "another" % (STALE, name, str(got)[:12], C.SPEC_SHA256[:12])
    return None


def e2_order(form):
    """order-<form>.txt: (name, case, blob, epoch, learn or load, script) a run, in the day's order."""
    out = [tuple(line.split(" ")) for line in lines("cases/e2/order-%s.txt" % form)]
    assert out and all(len(r) == 6 and r[4] in ("learn", "load") for r in out), form
    return out


def e2_files(form):
    return (["e2-%s/card-e2c-%s.json" % (form, form), "cases/e2/expect/%s.json" % form]
            + ["cases/e2/expect/%s.json" % r[0] for r in e2_order(form)])


def lrnc_files():
    return ["lrnc/card-lrnc.json"] + ["cases/lrnc/expect/%s/expected.json" % c for c in ("flow", "rich", "moved")]


def timed_files():
    return ["cases/e0t/timed/expected.json"] + ["timed/%s/timed.json" % w for w in WAYS]


def passed(log):
    return any(line.startswith("PASS host.run_case") for line in log.splitlines())


def check_day(step, count):
    """A step's log: the image named by its SHA-256 and path; the card HEALTHY before and after, the image's UUID
    loaded after (and before, past the first step, which loaded it); no process holding the card's device files at
    the end; the box's sums of the run folder `count` files; the log's last line its end."""
    day = lines(step + "/day.log")
    assert "%s  %s" % (IMAGE, DAYS[step]) in day, step
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, step
    uuids = [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")]
    assert len(uuids) == 2 and uuids[1] == "Xclbin UUID: " + UUID, (step, uuids)
    assert (uuids[0] == uuids[1]) is (step != "e2-short"), (step, uuids)
    at = day.index("processes holding the card's device files:")
    assert day[at + 1] == "SHA256SUMS: %d files" % count, step
    assert re.match(r"^== \d\d:\d\d:\d\d end$", day[-1]), step
    return day


def test_r7_card_record_the_files_are_the_ones_the_card_day_left():
    for name, want in SHA256.items():
        assert digest(name) == want, "%s is not the file the card day left" % name
    found = []
    for at, _, files in os.walk(FOLDER):
        found += [os.path.relpath(os.path.join(at, f), FOLDER).replace(os.sep, "/") for f in files
                  if not f.startswith(".")]
    assert sorted(found) == sorted(SHA256)
    for name in SHA256:
        assert bytes([13]) not in data(name), name
        assert not name.endswith(".bin"), name


def test_r7_card_record_the_trees_timed_judge_says_of_each_way_what_its_committed_output_says():
    """Each way's committed timed.json against the model's committed expectation of the ten sets: the tree's timed
    judge prints that way's committed output, byte for byte, and returns 0. Skips by name, R7-CARD-STALE, once the
    definition has moved past the record's."""
    reason = stale_reason(timed_files())
    if reason is not None:
        pytest.skip(reason)
    for way in WAYS:
        printed = []
        code = e0c.timed_judge(os.path.join(FOLDER, "cases", "e0t"), os.path.join(FOLDER, "timed", way),
                               out=printed.append)
        assert printed == lines("timed/%s-judge-output.txt" % way), \
            "the timed judge no longer says of the %s run what its committed output says" % way
        assert code == 0, way


def test_r7_card_record_the_trees_lrnc_judge_says_of_each_report_what_its_committed_output_says():
    """LRN-C's own checks of each run's operations and of the learner's registers at the end, given the committed
    report and round 7's committed expectation of its case, print the committed output's lines for that run, word
    for word, and pass. Each run's head line is the one its records' hash against the model's, its report's record
    count and its log's PASS line give. Skips by name, R7-CARD-STALE, as above."""
    reason = stale_reason(lrnc_files())
    if reason is not None:
        pytest.skip(reason)
    assert [tuple(line.split()) for line in lines("cases/lrnc/order.txt")] == LRNC_ORDER
    box = sums("lrnc/records-sha256.txt")
    printed = []
    for run, case in LRNC_ORDER:
        expected = loaded("cases/lrnc/expect/%s/expected.json" % case)
        report = loaded("lrnc/runs/%s/report.json" % run)
        log = data("lrnc/runs/%s.log" % run).decode("utf-8")
        identical = box[run + "/records.bin"] == expected["sha256"]
        ended = report["run"]["records"] == expected["frames"] and passed(log)
        assert identical and ended, "%s is not the model's run on the card" % run
        printed.append("== LRN-C RUN %s: IDENTICAL, %d records" % (run, expected["records"]))
        op_lines, ops_ok, ops_bad = lrnc._ops_lines(run, expected, report)
        reg_lines, regs_ok, regs_bad = lrnc._registers_lines(run, expected, report)
        assert ops_ok, ops_bad
        assert regs_ok, regs_bad
        printed += ["   " + x for x in op_lines + reg_lines]
    out = lines("lrnc/compare-output.txt")
    assert out[:len(printed)] == printed, "the judge no longer says of the reports what its committed output says"
    assert out[len(printed):] == [out[-2], LRNC_VERDICT] and out[-2].startswith("== LRN-C CONTROL moved: SEEN:")


def test_r7_card_record_the_trees_e2_judge_says_of_each_learner_report_what_its_committed_output_says():
    """For each form, every run in the order's: its head line, the one its records' hash against the model's, its
    report's record count and its log's PASS line give; and for each learner run, E2's own `ops_lines` and
    `registers_lines`, given the committed report and expectation, print that run's lines of the committed output,
    word for word, each failing nothing. The rest of the output, from the probe to the verdict, needs the records
    and is held as printed by the test below. Skips by name, R7-CARD-STALE, as above."""
    reason = stale_reason(e2_files("short") + e2_files("full"))
    if reason is not None:
        pytest.skip(reason)
    for form in FORMS:
        step = "e2-" + form
        box = sums(step + "/records-sha256.txt")
        order = e2_order(form)
        printed = []
        for name, _case, _blob, _epoch, kind, _script in order:
            exp = loaded("cases/e2/expect/%s.json" % name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            log = data("%s/runs/%s.log" % (step, name)).decode("utf-8")
            identical = box[name + "/records.bin"] == exp["sha256"]
            ended = report["run"]["records"] == exp["records"] and passed(log)
            assert identical and ended, "%s is not the model's run on the card" % name
            assert exp["learn"] is (kind == "learn"), name
            printed.append("== E2C RUN %s: IDENTICAL, %d records" % (name, exp["records"]))
            if kind == "learn":
                op_lines, ops_bad = e2c.ops_lines(name, exp, report)
                reg_lines, regs_bad = e2c.registers_lines(name, exp, report)
                assert ops_bad is None, ops_bad
                assert regs_bad is None, regs_bad
                printed += ["   " + x for x in op_lines + reg_lines]
        out = lines(step + "/compare-output.txt")
        assert out[:len(printed)] == printed, "the judge no longer says of %s's reports what its output says" % form
        rest = out[len(printed):]
        assert rest[0].startswith("== E2C PROBE %s:" % order[0][0]), form
        assert rest[-1] == "== E2C CARD VERDICT %s: PASS" % form


def test_r7_card_record_the_models_side_is_what_was_hashed_before_the_card():
    """Reads no definition and no judge. Each committed file under cases/ has the SHA-256 that its cases folder's
    list, made on e900748 before the card ran, gives it; every E2 run of each order has its expectation committed,
    and nothing else is."""
    for kind in ("e2", "lrnc", "e0t"):
        names = listed("cases/%s.sha256" % kind)
        mine = [n for n in SHA256 if n.startswith("cases/%s/" % kind)]
        assert mine, kind
        for name in mine:
            assert names.get(name[len("cases/%s/" % kind):]) == SHA256[name], "%s is not what was hashed" % name
    runs = [r[0] for form in FORMS for r in e2_order(form)] + list(FORMS)
    assert sorted("cases/e2/expect/%s.json" % r for r in runs) == \
        sorted(n for n in SHA256 if n.startswith("cases/e2/expect/"))


def test_r7_card_record_e2s_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. For each form: the box's sums name each run's records, report and log, each
    learner run's trace and the six xbutil reports, and nothing else; the committed reports and logs are the bytes
    the sums name; each run's records hash is its expectation's, the model's; each report has every record, and
    each learner run's 34 operations are the expectation's, each outcome the model's; the judge's JSON says each
    IDENTICAL by that hash with no failure; the step's log names the image, read DATA_CLK 100 MHz from it, and
    names each run IDENTICAL by that hash. The printed output from the probe on: the probe's set the model's at all
    64 taps over the records to H - 1; each model's reads as many as the premise's, EQUAL; the short form's control
    SEEN at E2F's predicted record; E2F's judge the software's; the verdict PASS; no line of a failure."""
    for form in FORMS:
        step = "e2-" + form
        order = e2_order(form)
        names = [r[0] for r in order]
        learn = [r[0] for r in order if r[4] == "learn"]
        box = sums(step + "/records-sha256.txt")
        assert sorted(box) == sorted([n + "/records.bin" for n in names] + [n + "/report.json" for n in names]
                                     + [n + ".log" for n in names] + [n + "/trace.json" for n in learn] + XBUTIL)
        day = check_day(step, len(box))
        clocks = [re.sub(r"\s+", " ", line.strip()) for line in day]
        assert clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz", step
        record = loaded("%s/card-e2c-%s.json" % (step, form))
        assert record["form"] == form and record["verdict"] == "PASS" and record["failed"] == [], step
        assert sorted(record["runs"]) == sorted(names), step
        premise = loaded("cases/e2/expect/%s.json" % form)
        assert premise["form"] == form and premise["premise"] == "EQUAL", form
        for name, case, blob, epoch, kind, _script in order:
            exp = loaded("cases/e2/expect/%s.json" % name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            assert digest("%s/runs/%s/report.json" % (step, name)) == box[name + "/report.json"], name
            assert digest("%s/runs/%s.log" % (step, name)) == box[name + ".log"], name
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"]) == (name, case, blob, int(epoch)), name
            assert box[name + "/records.bin"] == exp["sha256"], "%s: not the model's records" % name
            assert record["runs"][name] == {"identical": True, "first": None, "ended": True,
                                            "sha256": exp["sha256"]}, name
            assert "%s IDENTICAL by its SHA-256 %s" % (name, exp["sha256"]) in day, name
            assert report["run"]["records"] == report["run"]["frames"] == exp["records"] == exp["frames"], name
            if kind == "learn":
                ops = report["learner"]["ops"]
                assert len(ops) == len(exp["script"]) == 34, name
                assert [(o["op"], o["arg"], o["after"]) for o in ops] == \
                    [(o["op"], o["arg"], o["after"]) for o in exp["script"]], name
                assert [o["outcome"] for o in ops] == exp["outcomes"], name
        out = lines(step + "/compare-output.txt")
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], step
        assert out[-1] == "== E2C CARD VERDICT %s: PASS" % form and out[-2] == E2F_LINE, step
        at = [i for i, line in enumerate(out) if line.startswith("== E2C PROBE ")]
        assert len(at) == 1, step
        p = at[0]
        m = re.match(r"^== E2C PROBE %s: records (\d+) to (\d+): the windows rank 64; the set solved from the card's "
                     r"own score words is the model's named set at all 64 taps; it gives the card's score at all "
                     r"(\d+) records$" % re.escape(names[0]), out[p])
        h = loaded("cases/e2/expect/%s.json" % next(r[0] for r in order if r[1].endswith("/held-p0")))["first"]
        assert m and int(m.group(2)) == h - 1 and int(m.group(3)) == int(m.group(2)) - int(m.group(1)) + 1, out[p]
        taps = [re.match(r"^   tap +(\d+): card (-?\d+), model (-?\d+)$", line) for line in out[p + 1:p + 65]]
        assert all(taps) and [int(t.group(1)) for t in taps] == list(range(64)), step
        assert all(t.group(2) == t.group(3) for t in taps), step
        assert out[p + 65:p + 68] == ["== E2C READS %s: %d reads, each the continuous stream's, epoch %d, flags 0"
                                      % (model, premise["reads"][model], NAMED_EPOCH if model == "named" else 0)
                                      for model in ("named", "frozen", "e1")], step
        control = out[p + 68:-2]
        if form == "short":
            assert len(control) == 1, control
            m = re.match(r"^== E2C CONTROL s-moved: SEEN: different from s-learner's model first at record (\d+), "
                         r"score, (-?\d+) where s-learner's is (-?\d+), as predicted$", control[0])
            assert m and int(m.group(1)) == MOVED_AT and m.group(2) != m.group(3), control[0]
            assert box["s-moved/records.bin"] != box["s-learner/records.bin"]
        else:
            assert control == [], control


def test_r7_card_record_lrncs_record_and_printed_output_agree_on_what_the_verdict_rests_on():
    """Reads no definition and no judge. The committed reports and logs are the bytes the box's sums name, and the
    sums name each run's records, report and log once and nothing else; each run's records hash is its case's
    expectation's, so flow again's is flow's and moved's is not; the judge's JSON says the same with no failure;
    the step's log names the image and each run IDENTICAL by that hash; the control is SEEN at moved's commit; the
    verdict is PASS."""
    want = {case: loaded("cases/lrnc/expect/%s/expected.json" % case)["sha256"] for case in ("flow", "rich", "moved")}
    commit = [op["arg"] for op in loaded("cases/lrnc/expect/moved/expected.json")["script"] if op["op"] == "commit"]
    names = [run for run, _ in LRNC_ORDER]
    box = sums("lrnc/records-sha256.txt")
    assert sorted(box) == sorted([r + "/records.bin" for r in names] + [r + "/report.json" for r in names]
                                 + [r + ".log" for r in names])
    day = check_day("lrnc", len(box))
    for run in names:
        assert digest("lrnc/runs/%s/report.json" % run) == box[run + "/report.json"], run
        assert digest("lrnc/runs/%s.log" % run) == box[run + ".log"], run
    record = loaded("lrnc/card-lrnc.json")
    assert record["verdict"] == "PASS" and record["failed"] == []
    for run, case in LRNC_ORDER:
        assert box[run + "/records.bin"] == want[case], "%s: not its case's expectation" % run
        assert record["runs"][run] == {"identical": True, "first": None, "ended": True, "operations": True,
                                       "registers": True, "sha256": want[case]}, run
        assert "%s IDENTICAL by its SHA-256 %s" % (run, want[case]) in day, run
    assert box["flow-again/records.bin"] == box["flow/records.bin"] != box["moved/records.bin"]
    out = lines("lrnc/compare-output.txt")
    assert out[-1] == LRNC_VERDICT
    m = re.match(r"^== LRN-C CONTROL moved: SEEN: its own model run's, and different from flow's first at record "
                 r"(\d+), score, (\d+) where flow's is (\d+), as predicted$", out[-2])
    assert m and commit == [int(m.group(1))] and m.group(2) != m.group(3), out[-2]
    assert not [line for line in out if any(word in line for word in FAILED_WORDS)]
    assert [line for line in out if "registers at the end" in line] == \
        ["   %s registers at the end: 20 of 20 the model's" % run for run in names]


def test_r7_card_record_the_timed_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. For each way: timed.json and the way's log are the bytes the box's sums
    name; each generation's records hash is the one the box took and the model's of its set; every generation ended
    done, read by the shim's C++ parse, the kept way in one buffer allocated once and then kept, the other
    allocating each; the found and noise counts are the model's; the judge's last line is the PASS verdict. The
    step's log names the image and the card HEALTHY before and after."""
    model = loaded("cases/e0t/timed/expected.json")["sets"]
    box = sums("timed/records-sha256.txt")
    assert sorted(box) == sorted(["%s/gen%d/records.bin" % (w, g) for w in WAYS for g in range(10)]
                                 + ["%s/timed.json" % w for w in WAYS] + ["%s.log" % w for w in WAYS] + XBUTIL)
    check_day("timed", len(box))
    for way in WAYS:
        t = loaded("timed/%s/timed.json" % way)
        assert box[way + "/timed.json"] == SHA256["timed/%s/timed.json" % way], way
        assert box[way + ".log"] == SHA256["timed/%s.log" % way], way
        assert t["kept_open"] is (way == "timed-kept") and t["parse"] == "shim", way
        gens = t["generations"]
        assert [g["generation"] for g in gens] == list(range(10)) == list(range(len(model)))
        for g, want in zip(gens, model):
            at = "%s gen %d" % (way, g["generation"])
            assert g["end"] == "done" and g["parse"] == "shim", at
            assert g["blob"] == want["blob"], at
            assert g["records_sha256"] == box["%s/gen%d/records.bin" % (way, g["generation"])] == want["sha256"], at
            assert (g["found"], g["noise_crossings"]) == (want["found"], want["noise_crossings"]), at
        buffers = [g["buffer"] for g in gens]
        assert buffers == (["allocated"] + ["kept"] * 9 if way == "timed-kept" else ["allocated"] * 10), way
        assert lines("timed/%s-judge-output.txt" % way)[-1] == TIMED_VERDICT, way


def test_r7_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the three skips above. The definition's hash is taken over its bytes, so one comment line
    changed is another definition. Under that hash each judge's test, called as it is, must skip by the name
    R7-CARD-STALE, naming both hashes."""
    with open(os.path.join(ROOT, "spec", "undertone.toml"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    rows = raw.split(b"\n")
    at = next(i for i, row in enumerate(rows) if row.startswith(b"#"))
    rows[at] = rows[at] + b" (a comment changed by this test's control)"
    other = hashlib.sha256(b"\n".join(rows)).hexdigest()
    assert hashlib.sha256(raw).hexdigest() == C.SPEC_SHA256, "the hash is not taken as this control takes it"
    assert other != C.SPEC_SHA256
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    for test in (test_r7_card_record_the_trees_timed_judge_says_of_each_way_what_its_committed_output_says,
                 test_r7_card_record_the_trees_lrnc_judge_says_of_each_report_what_its_committed_output_says,
                 test_r7_card_record_the_trees_e2_judge_says_of_each_learner_report_what_its_committed_output_says):
        with pytest.raises(pytest.skip.Exception) as skipped:
            test()
        reason = str(skipped.value)
        assert reason.startswith(STALE + ":") and other[:12] in reason, reason
        print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
