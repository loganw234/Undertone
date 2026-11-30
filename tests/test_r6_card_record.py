"""Round 6's card day, its committed record, held: the committed files are still those the day left, the tree's
judges say of the record what they printed on the day, and the record says what the day's printed outputs say.

The card day was the lead's, on 2026-11-30, 07:50:16 to 07:56:37 on the box's U50 (docs/studies/CARD-r6.md), from
r6's host tree at e0177a9 (HOSTP's host: the C++ parse in the shim). Three images:
  - e67967d's (round 5's learner image, DATA_CLK 93.9 MHz): E0's ten timed generations, the device opened each
    generation, then kept open (F1);
  - 2ceb1ff0, the split's full link at 100 MHz: LRN-C's four runs, then the ten timed both ways (F2);
  - e9493a6c, the split's from-step image (its System Clocks blank): the ten timed both ways, then LRN-C's four.
The gate cannot run it again: it needs the card, and the runs' records are not committed. What a reader has is
under docs/studies/r6-card/:
  - lrnc/<image>/: what `hw/lrnc/lrnc.py compare` printed (compare-output.txt, a Windows redirect whose committed
    bytes are the run's with each line end made a line feed) and wrote (card-lrnc.json); the box's SHA256SUMS of
    the run folder (records-sha256.txt); each run's report.json and log; the box's log of the run (day.log). The
    model's expectations are round 5's, committed under docs/studies/learn-card/expect/ and held there by
    tests/test_lrn_c_card_record.py: the cases are round 5's cases-17a0d93, and nothing in model/, learn/,
    hw/lrnc/ or spec/ has changed since LRN-C's 39c2061 (the round's ledger, 2026-11-30 06:48);
  - timed/expected.json: the model's run of the ten timed sets, `e0c.py expect --timed` on e0177a9, made on the
    desktop before the card ran (the round's ledger, 2026-11-30 06:48);
  - timed/<image>/: for each way, `timed` (opened each generation) and `timed-kept`, what `hw/e0c/timed.py` wrote
    (<way>/timed.json) and printed (<way>.log) on the box, and what `e0c.py timed-judge` printed on the desktop
    (<way>-judge-output.txt, line ends made line feeds); the box's SHA256SUMS of the run folder; the day's log.

So this file holds four things:
  - each file has the SHA-256 it had when it was put in the tree, and the folder holds nothing else;
  - the tree's judges, given only the committed files, print the committed outputs: `e0c.timed_judge` each of the
    six timed outputs, byte for byte, returning 0; and LRN-C's own checks of each run's operations and registers,
    each run's lines of the committed compare output, word for word. Both skip by name, R6-CARD-STALE, once the
    definition has moved past the record's;
  - the record and the printed outputs agree on what each verdict rests on, reading no definition and no judge:
    the committed reports, logs and timed.json are the bytes the box's sums name; every records hash the box
    took is the model's; each day's log names its image by its SHA-256 and the card HEALTHY before and after;
    the timed runs were read by the shim's C++ parse, the kept way in one buffer kept after its first; each
    verdict is PASS;
  - the control: one comment line of the definition changed makes both judges' tests skip by that name.

This file is the lead's and is NOT named test_p0_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The round's ledger, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the
    model's;
  - the LRN-C control's first difference: it needs both models' records. Its line is held as printed;
  - the times: each part is as timed.py measured it on a box held quiet (B0496); nothing here measures again, and
    the rates are the judge's COMPUTED lines;
  - what is held only by a file's hash (the closing verifier, VCLOSE6, changed each with its hashes in step and
    the tests passed): each LRN-C report's truth records, least slack and queue peak, and each timed generation's
    parts and its truth records; the day's times (CR1) and the bookings (CR10);
  - docs/studies/CARD-r6.md itself: no test reads the study, so a figure miscopied there from the record is seen
    only by reading the two side by side;
  - whether the judges are right: their own gates are E0C's and LRN-C's, in tests/test_e0c_*.py and
    tests/test_lrn_c_*.py.
"""
import hashlib
import json
import os
import re
import shutil

import pytest

from spec import constants as C

from hw.e0c import e0c
from hw.lrnc import lrnc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "r6-card")
EXPECT = os.path.join(ROOT, "docs", "studies", "learn-card")      # round 5's LRN-C expectations, the same cases
# `sha256sum` of the committed files, taken by the lead when they were put in the tree, 2026-11-30.
SHA256 = {
    "lrnc/split-full/compare-output.txt": "0f3dc2d7a8b7f2d9fe0e00a0831db1c6ddb4bedcb5ced6b716db9622301181e8",
    "lrnc/split-full/card-lrnc.json": "09612258cd204c7b116dce51a3e45fb0077438a09da4b3d8357f1e4b821823b7",
    "lrnc/split-full/records-sha256.txt": "90ecd9538fb029e71be66f49a3780e4c5ae2406c317b11c98ca032cbbf9fb928",
    "lrnc/split-full/day.log": "8eb1c5f0dff81da6a5adbf06e7b31feb28fac56e9d781a34600eb7537ba84868",
    "lrnc/split-full/runs/flow/report.json": "d3ea133e682f149164fb966a75c4240d73ff9fd0253dccc953081f7fa88798db",
    "lrnc/split-full/runs/flow.log": "b7db82bb49b6931baf7aebe425249d79193d03aef97c4ac54025187c841a0768",
    "lrnc/split-full/runs/rich/report.json": "ca57dee34f97c034523560c1f5e387ef3e28a82ead708091af336e24b768ece2",
    "lrnc/split-full/runs/rich.log": "df9e2e9f7cb8d8cc2deb4065f31a674b409610e3f89b884a647133b503513f6d",
    "lrnc/split-full/runs/moved/report.json": "026ada1d80f76e36c5f3f1b628a829daf783097f1678469f00ab3651ae5840cd",
    "lrnc/split-full/runs/moved.log": "4099211477fa23b76453789c17582d6b12ad8a9f4e83871dea13dcc254e3b061",
    "lrnc/split-full/runs/flow-again/report.json": "9d3d5f4c9f1617cec7ac09cfaa5f413e1426edc595c512b4ccf1d28b323ba9bf",
    "lrnc/split-full/runs/flow-again.log": "d768c8c6f06d92baebb46eb17597eb8b5c3beafda8a4e85f1f35245f75464b83",
    "lrnc/split-fromstep/compare-output.txt": "9043626b1142c4bda4c5d30c2ff62cc2122d6ff4efa531d029b943c5e75f54c0",
    "lrnc/split-fromstep/card-lrnc.json": "09612258cd204c7b116dce51a3e45fb0077438a09da4b3d8357f1e4b821823b7",
    "lrnc/split-fromstep/records-sha256.txt": "dd72bf51063c71a3c8e8ee70012396d81e96db55816b605444f9f3b57a3953be",
    "lrnc/split-fromstep/day.log": "ef13345b38d7da230591f83e343890b83b0d2de1163b0ff1c327a96897cb2c9b",
    "lrnc/split-fromstep/runs/flow/report.json": "3dfac53164fb733d9010558252ed7fb31b5ab14cd206fa68def69c08f3cb8e03",
    "lrnc/split-fromstep/runs/flow.log": "b132193ff02d9e7923431467e0edb1ce8009c4e689c2e0dd7d15a823f88115fe",
    "lrnc/split-fromstep/runs/rich/report.json": "cd33dafcbbe10808629282939f40db9cf71accf362c00d296239b6bde6f9769a",
    "lrnc/split-fromstep/runs/rich.log": "94e84167b8ce87415b618840913c1e5082524f24879375139f36ce2d526cc593",
    "lrnc/split-fromstep/runs/moved/report.json": "f9594f5883c4d718bf698fa6d5ba9799fcdc59e62f53d96abc0fe4b26a98e7af",
    "lrnc/split-fromstep/runs/moved.log": "2784262135ba9e6ca52be57949acf19768bb290bd7657659e89c5e1cb058463a",
    "lrnc/split-fromstep/runs/flow-again/report.json": "93bb8f31914cec4e6b85a7885d4b0e1b84161b2d7c72fea7c6b047dd99bf3474",
    "lrnc/split-fromstep/runs/flow-again.log": "79bd1469de614292c613e33ca3fcee5caa3f8a676e5a891974031e4ad45e8c8f",
    "timed/expected.json": "96368e1f06e1d9b776b58a2ff75c3520d3a15b945bf2351122ec2c3c72a23290",
    "timed/e67967d/records-sha256.txt": "ac2a0b9c9491fb53aeb25902b39fdcf36c86e6b3a0fdc85966b49532fe53899d",
    "timed/e67967d/day.log": "50c7ece539675497eabd8ca8fb98b3a4f7a1e9d752e7ed2a38eb041fb3c447d6",
    "timed/e67967d/timed/timed.json": "0774ec5f11ba68bc34f90411e0b218dfdde60d1505b3166baa948e0b427ede4b",
    "timed/e67967d/timed.log": "dfc1857d21c3a5f8b7d5bad504d8f5e7397ee869117c7e2aa657db58d2fb59b1",
    "timed/e67967d/timed-judge-output.txt": "a6af73a3875cd4acfabdc32ba5fb86aae23ba2f825df2db3a4993672c98df0f8",
    "timed/e67967d/timed-kept/timed.json": "8d21b9b932e5cb6bae5a25d42285c48680aab8d68e13955fb984ff3c97bc7f8d",
    "timed/e67967d/timed-kept.log": "17ab0d7ee82437cc42c7663241a44a395e9c34269828cbfba1473c3bcf5acdc3",
    "timed/e67967d/timed-kept-judge-output.txt": "72ba9d2b2e0a7b0a1330ff00fa4c3456023d6251d4056ecfa354d065c2ff4f74",
    "timed/split-full/records-sha256.txt": "90e9baa85a8b0c7fd0125a57814cca0226938a0856f888bcac2ae568bfe2a834",
    "timed/split-full/day.log": "cca6a2dd75efb62c74ceb06466c0b5a2aa2bceda19025c3abec8f64df4e4f15e",
    "timed/split-full/timed/timed.json": "575b87cf2d64b2c1d36d1f098d572816e309dfb980c13c80522a1fd85f767fc5",
    "timed/split-full/timed.log": "5f51eb5746a8fb96953ffaa6753076e535320b78c214cde5632180404adf72c1",
    "timed/split-full/timed-judge-output.txt": "c6945d14d4fc1f74fa7ee4d3b15cc7ec4697f858b574853e4096a04e466320f5",
    "timed/split-full/timed-kept/timed.json": "6ebd0da22f312d09e6beb5331df58c14581a6896cc8f323b4adf6aa796e0b284",
    "timed/split-full/timed-kept.log": "fe008e158ecb498ad79a65cbf42d697b040b90ecb9e02e44d6cf7a50d4a1d3b7",
    "timed/split-full/timed-kept-judge-output.txt": "3b1a07d37aebc41e8d19dc362ed0ca2b6678af1ea97c248b6d22d91ab83e945a",
    "timed/split-fromstep/records-sha256.txt": "b94c60e4166239e68cd0975dafee6ed06168c2d73745cc6185ad89a71c2229db",
    "timed/split-fromstep/day.log": "923327ca9cd6f9da0f04200e9ccd0733fda1007578d9a2d3695b14467e7ccc48",
    "timed/split-fromstep/timed/timed.json": "073119c8a11c08935ed4e354c8d37f3718dd28f52d16f55a2c2bc5ebaa188ba5",
    "timed/split-fromstep/timed.log": "e7cbcea7fc51e38be8465f9bcb5d66bdc9dcd464d5d87118e196b152dc28c773",
    "timed/split-fromstep/timed-judge-output.txt": "fc127543c2603db3b63adeb36a531a5e0efe90a52715a119fa1df3354b2dafc3",
    "timed/split-fromstep/timed-kept/timed.json": "24756a001228632d410a21729ae60feebb5d14c02b9e0f8587ac45a70d18b527",
    "timed/split-fromstep/timed-kept.log": "6a70eb599254c567174dbc2451408c538b7196c9a96c9171f13a6a42c6e9bc4f",
    "timed/split-fromstep/timed-kept-judge-output.txt": "b5ca294e833634377ba087dbbf9cc7aa041a422a9b7282d4bf27c96714f16eca",
}
# Each image by its SHA-256 (the round's ledger, 2026-11-30 07:58), and the path its day's logs name it by.
IMAGES = {
    "e67967d": ("0af21036a760ba40e1c9f73135c8a6b6cd5e38f1f6c8a07b0f09f56826f5a31b",
                "/data/undertone-r5/build-e67967d/out/undertone_hw.xclbin"),
    "split-full": ("2ceb1ff0c4bd19942e49b9155489826c11f387e75920465a917df97d57df007b",
                   "/data/undertone-r6/keep-split-full/undertone_hw.xclbin"),
    "split-fromstep": ("e9493a6c43b221fc7d49b1dcd1a4eccd479ad715a45ae43661dba85cd61d8ba4",
                       "/data/undertone-r6/keep-split/undertone_hw.xclbin"),
}
LRNC_IMAGES = ("split-full", "split-fromstep")
LINKS = {"split-full": "/data/undertone-r6/img-split-full/out/undertone_hw.xclbin",
         "split-fromstep": "/data/undertone-r6/img-split-fromstep/out/undertone_hw.xclbin"}
WAYS = ("timed", "timed-kept")
ORDER = [("flow", "flow"), ("rich", "rich"), ("moved", "moved"), ("flow-again", "flow")]
LRNC_VERDICT = "== LRN-C CARD VERDICT: PASS"
TIMED_VERDICT = "== E0C TIMED VERDICT: PASS, every generation's records and counts the model's"
STALE = "R6-CARD-STALE"


def data(name, folder=FOLDER):
    with open(os.path.join(folder, *name.split("/")), "rb") as f:
        return f.read()


def lines(name, folder=FOLDER):
    return data(name, folder).decode("utf-8").rstrip("\n").split("\n")


def loaded(name, folder=FOLDER):
    return json.loads(data(name, folder))


def sums(name):
    """A box's SHA256SUMS as {path: hash}."""
    out = {}
    for line in lines(name):
        digest, path = line.split("  ", 1)
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = digest
    return out


def stale_reason(names):
    """None when every named file was made under the tree's definition, else the skip's reason, by name."""
    for name in names:
        got = loaded(name).get("spec_sha256")
        if got != C.SPEC_SHA256:
            return "%s: %s names the definition %s..., the tree's is %s...; the record is not judged under " \
                   "another" % (STALE, name, str(got)[:12], C.SPEC_SHA256[:12])
    return None


def timed_files():
    return ["timed/expected.json"] + ["timed/%s/%s/timed.json" % (i, w) for i in IMAGES for w in WAYS]


def lrnc_files():
    return ["lrnc/%s/card-lrnc.json" % i for i in LRNC_IMAGES]


def test_r6_card_record_the_files_are_the_ones_the_card_day_left():
    for name, want in SHA256.items():
        assert hashlib.sha256(data(name)).hexdigest() == want, "%s is not the file the card day left" % name
    found = []
    for at, _, files in os.walk(FOLDER):
        found += [os.path.relpath(os.path.join(at, f), FOLDER).replace(os.sep, "/") for f in files
                  if not f.startswith(".")]
    assert sorted(found) == sorted(SHA256)
    for name in SHA256:
        assert bytes([13]) not in data(name), name


def test_r6_card_record_the_trees_timed_judge_says_of_each_committed_run_what_it_printed_on_the_day(tmp_path):
    """Each of the six timed runs' committed timed.json against the model's committed expectation: the tree's
    timed judge prints that run's committed output, byte for byte, and returns 0. Skips by name, R6-CARD-STALE,
    once the definition has moved past the record's."""
    reason = stale_reason(timed_files())
    if reason is not None:
        pytest.skip(reason)
    cases = tmp_path / "cases" / "timed"
    cases.mkdir(parents=True)
    shutil.copyfile(os.path.join(FOLDER, "timed", "expected.json"), str(cases / "expected.json"))
    for image in IMAGES:
        for way in WAYS:
            run = tmp_path / image / way
            run.mkdir(parents=True)
            shutil.copyfile(os.path.join(FOLDER, "timed", image, way, "timed.json"), str(run / "timed.json"))
            printed = []
            code = e0c.timed_judge(str(tmp_path / "cases"), str(run), out=printed.append)
            assert printed == lines("timed/%s/%s-judge-output.txt" % (image, way)), \
                "the timed judge no longer says of %s's %s run what it printed on the day" % (image, way)
            assert code == 0, (image, way)


def test_r6_card_record_the_trees_lrnc_judge_says_of_each_images_reports_what_it_printed_on_the_day():
    """LRN-C's own checks of each run's operations and of the learner's registers at the end, given the committed
    report and round 5's committed expectation of its case, print the committed output's lines for that run, word
    for word, and pass; on each of the two images. Each run's head line is the one its records' hash against the
    model's, its report's record count and its log's PASS line give. Skips by name, R6-CARD-STALE, as above."""
    reason = stale_reason(lrnc_files())
    if reason is not None:
        pytest.skip(reason)
    assert [line.split() for line in lines("order.txt", EXPECT)] == [list(p) for p in ORDER]
    for image in LRNC_IMAGES:
        box = sums("lrnc/%s/records-sha256.txt" % image)
        printed = []
        for run, case in ORDER:
            expected = loaded("expect/%s/expected.json" % case, EXPECT)
            assert expected["spec_sha256"] == C.SPEC_SHA256, "%s's expectation is another definition's" % case
            report = loaded("lrnc/%s/runs/%s/report.json" % (image, run))
            log = data("lrnc/%s/runs/%s.log" % (image, run)).decode("utf-8")
            identical = box[run + "/records.bin"] == expected["sha256"]
            ended = report["run"]["records"] == expected["frames"] and any(
                line.startswith("PASS host.run_case") for line in log.splitlines())
            assert identical and ended, "%s on %s is not the model's run on the card" % (run, image)
            printed.append("== LRN-C RUN %s: IDENTICAL, %d records" % (run, expected["records"]))
            op_lines, ops_ok, ops_bad = lrnc._ops_lines(run, expected, report)
            reg_lines, regs_ok, regs_bad = lrnc._registers_lines(run, expected, report)
            assert ops_ok, (image, ops_bad)
            assert regs_ok, (image, regs_bad)
            printed += ["   " + x for x in op_lines + reg_lines]
        out = lines("lrnc/%s/compare-output.txt" % image)
        assert out[:len(printed)] == printed, "the judge no longer says of %s's reports what it printed" % image
        assert out[len(printed):] == [out[-2], LRNC_VERDICT] and out[-2].startswith("== LRN-C CONTROL moved: SEEN:")


def test_r6_card_record_the_record_and_the_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge of the tree.
    Timed, for each image and way: timed.json and the way's log are the bytes the box's sums name; each
    generation's records hash is the one the box took and the model's of its set; every generation ended done,
    read by the shim's C++ parse, the kept way in one buffer allocated once and then kept, the other allocating
    each; the found and noise counts are the model's; the day's log names the image by its SHA-256 and the card
    HEALTHY before and after; the judge's last line is the PASS verdict.
    LRN-C, for each image: the committed reports and logs are the bytes the box's sums name, and the sums name each
    run's records, report and log once and nothing else; each run's records hash is its case's expectation's, so
    flow again's is flow's and moved's is not; the judge's JSON says the same with no failure; the day's log names
    the image and each run IDENTICAL by that hash, the card HEALTHY before and after; the control is SEEN at
    moved's commit; the verdict is PASS."""
    model = loaded("timed/expected.json")["sets"]
    for image, (digest, path) in IMAGES.items():
        box = sums("timed/%s/records-sha256.txt" % image)
        day = lines("timed/%s/day.log" % image)
        assert "%s  %s" % (digest, path) in day, image
        assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, image
        for way in WAYS:
            t = loaded("timed/%s/%s/timed.json" % (image, way))
            assert box[way + "/timed.json"] == SHA256["timed/%s/%s/timed.json" % (image, way)], (image, way)
            assert box[way + ".log"] == SHA256["timed/%s/%s.log" % (image, way)], (image, way)
            assert t["kept_open"] is (way == "timed-kept") and t["parse"] == "shim", (image, way)
            gens = t["generations"]
            assert [g["generation"] for g in gens] == list(range(10)) == list(range(len(model)))
            for g, want in zip(gens, model):
                at = "%s %s gen %d" % (image, way, g["generation"])
                assert g["end"] == "done" and g["parse"] == "shim", at
                assert g["blob"] == want["blob"], at
                assert g["records_sha256"] == box["%s/gen%d/records.bin" % (way, g["generation"])] == want["sha256"], at
                assert (g["found"], g["noise_crossings"]) == (want["found"], want["noise_crossings"]), at
            buffers = [g["buffer"] for g in gens]
            assert buffers == (["allocated"] + ["kept"] * 9 if way == "timed-kept" else ["allocated"] * 10), (image, way)
            assert lines("timed/%s/%s-judge-output.txt" % (image, way))[-1] == TIMED_VERDICT, (image, way)
    want = {case: loaded("expect/%s/expected.json" % case, EXPECT)["sha256"] for case in ("flow", "rich", "moved")}
    commit = [op["arg"] for op in loaded("expect/moved/expected.json", EXPECT)["script"] if op["op"] == "commit"]
    names = [run for run, _ in ORDER]
    for image in LRNC_IMAGES:
        box = sums("lrnc/%s/records-sha256.txt" % image)
        assert sorted(box) == sorted([r + "/records.bin" for r in names] + [r + "/report.json" for r in names]
                                     + [r + ".log" for r in names]), image
        for run in names:
            assert hashlib.sha256(data("lrnc/%s/runs/%s/report.json" % (image, run))).hexdigest() == \
                box[run + "/report.json"], (image, run)
            assert hashlib.sha256(data("lrnc/%s/runs/%s.log" % (image, run))).hexdigest() == box[run + ".log"], \
                (image, run)
        record = loaded("lrnc/%s/card-lrnc.json" % image)
        assert record["verdict"] == "PASS" and record["failed"] == [], image
        day = lines("lrnc/%s/day.log" % image)
        assert "%s  %s" % (IMAGES[image][0], LINKS[image]) in day, image
        assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, image
        for run, case in ORDER:
            assert box[run + "/records.bin"] == want[case], "%s on %s: not its case's expectation" % (run, image)
            assert record["runs"][run] == {"identical": True, "first": None, "ended": True, "operations": True,
                                           "registers": True, "sha256": want[case]}, (image, run)
            assert "%s IDENTICAL by its SHA-256 %s" % (run, want[case]) in day, (image, run)
        assert box["flow-again/records.bin"] == box["flow/records.bin"] != box["moved/records.bin"], image
        out = lines("lrnc/%s/compare-output.txt" % image)
        assert out[-1] == LRNC_VERDICT, image
        m = re.match(r"^== LRN-C CONTROL moved: SEEN: its own model run's, and different from flow's first at record "
                     r"(\d+), score, (\d+) where flow's is (\d+), as predicted$", out[-2])
        assert m and commit == [int(m.group(1))] and m.group(2) != m.group(3), (image, out[-2])
        assert not [line for line in out if "DIFFERENT" in line or "OUTSIDE" in line or "NOT the model's" in line]


def test_r6_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch, tmp_path):
    """The control of the two skips above. The definition's hash is taken over its bytes, so one comment line
    changed is another definition. Under that hash each judge's test, called as it is, must skip by the name
    R6-CARD-STALE, naming both hashes."""
    with open(os.path.join(ROOT, "spec", "undertone.toml"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    rows = raw.split(b"\n")
    at = next(i for i, row in enumerate(rows) if row.startswith(b"#"))
    rows[at] = rows[at] + b" (a comment changed by this test's control)"
    other = hashlib.sha256(b"\n".join(rows)).hexdigest()
    assert hashlib.sha256(raw).hexdigest() == C.SPEC_SHA256, "the hash is not taken as this control takes it"
    assert other != C.SPEC_SHA256
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    for test, args in ((test_r6_card_record_the_trees_timed_judge_says_of_each_committed_run_what_it_printed_on_the_day,
                        (tmp_path,)),
                       (test_r6_card_record_the_trees_lrnc_judge_says_of_each_images_reports_what_it_printed_on_the_day,
                        ())):
        with pytest.raises(pytest.skip.Exception) as skipped:
            test(*args)
        reason = str(skipped.value)
        assert reason.startswith(STALE + ":") and other[:12] in reason, reason
        print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
