"""Stage E1 with the learner that whitens, E1W, on the card, its committed record, held: the committed files are still
those the day left, the tree's judges say of the record what their committed outputs say, and the record says what
those outputs say.

The card day was the lead's, on 2026-12-15 on the box's U50 (docs/studies/CARD-v11.md, day D9; the experiment is
parcel EW's, docs/model/ew.md), from the host tree exported at 4f2a80f, under the definition 2f704b5f..., round 10's,
on one image: img-v11a, s16x1, the full link of d12f8e5, DATA_CLK 100 MHz. Two steps, one after the other, each run on
the box by hw/ew/box_e1w.sh, copied back to the desktop, checked there against the box's SHA256SUMS, and judged there
by `python hw/ew/e1w.py compare <cases> <runs> --form <form>`:
  - 09:19:53 to 09:20:12: E1W's short form, 3 runs (s-learner, s-matched and the control s-moved). The card held
    img-v11b, D8's image, before it; the step loaded img-v11a;
  - 09:20:36 to 09:23:26: E1W's full form, 8 runs in the order file's order (f-learner-p0 to -p3, f-matched-p0 to -p3).
Both judges printed `== E1W CARD VERDICT <form>: PASS`. The gate cannot run the day again: it needs the card, and the
runs' records are not committed.

What the card's part rests on: bit identity, the model's authority (D0 section 2). Every record of every run the
model's, by its SHA-256 against the model's expectation; the learner's three operations each taken at the model's
records, its order in force before the update's naming, and its registers at the end the model's; the set solved from
the card's own score words the model's named set at all 64 taps. The sensitivity reading, E1W's PASS (the named set
found 50,241 of 100,000, inside E0's efficiency, V2 REACHES), is E1W's software result (docs/studies/e1w/, its full
run of 2026-12-14) given again by the card's records word for word: E1W's judge on the card's part printed its output
on the software part byte for byte. It is not new evidence about sensitivity.

What a reader has is under docs/studies/r10-records/e1w/:
  - cases/: the model's side, made on the desktop from 4f2a80f and hashed before the card ran: the cases folder's
    list of SHA-256 as made then (e1w.sha256; paths `./...`), and the files of it the judges' lines and this file
    read: cases.json, the two run orders, the three scripts (the short form's, its moved control's, the full form's),
    the two named sets, each run's expectation and each form's premise, and the two software parts.
    cases/e1w/software-full.json is docs/studies/e1w/ew-e1w-part.json, E1W's committed full run, byte for byte;
  - e1w-short/, e1w-full/: what the judge printed (compare-output.txt, the day's own redirect with its CR LF made LF)
    and wrote (card-e1w-<form>.json); the box's SHA256SUMS of the run folder (records-sha256.txt); the box's log of
    the step (day.log); and for each run its log and its report.json.
Left out, with no hash here: every records.bin (all eleven came back; the box's sums and the step's log name each by
its SHA-256), every trace.json, each step's six xbutil reports and the four planted manifests of the manifest's
control (the box's sums name them; the step's log holds the lines that matter), and of the cases the blank and
matched blobs, the noise table, each case's piece and schedule, and the stream files (expect/stream-<form>.json),
which the cases' list names and hashes, and the statistics' and training files beside it, which it does not.

So this file holds, test by test:
  - the files: each file has the SHA-256 it had when it was put in the tree; the folder holds nothing else; no text
    file holds a CR byte (a blob is binary: it holds a NUL byte, which the eol stage skips); no file is a `.bin`;
  - E1W's runs, by the tree's E1W judge (skips by name, E1W-CARD-STALE, once the tree's definition is not the
    record's): for each form, the layout EW states (`ew.layout_e1w` of `test_ew_e1w.plan`) is cases.json's plan,
    windows, probe and H, and its runs (`ew.runs_e1w`) give the committed order (E2C's `read_order`, `order_line`)
    line for line, its script the committed one; every run's model is `e1f.model_of`'s; its RUN line the one its
    records' hash in the box's sums against its expectation's, its report's record count and its log's last PASS line
    give; for each learner run, E2C's `ops_lines` and `registers_lines` and EW's `order_line` and
    `order_registers_line`, which E1W's judge calls, given the committed report and expectation, print that run's
    lines word for word, failing nothing; the BLANK line next. Every probe tap line's model coefficient is
    `e1f.coefficients` of the committed named set, the card's the same; the set's hash (`e1w.blob_hash`) is the
    cases' and the software part's;
  - E1W's judge on the software part (skips by name as above): `e1w.e1w_verdict` of each software part is PASS with
    no reason; E1W's judge (tests/test_ew_judge.py, through `e1w.judge_output`) run here on the software part prints
    the lines the card's JUDGE OUTPUT line quotes, byte for byte (`e2k.judge_differs` finds no clause), as many as
    that line says, and returns 0; for the full form that output is docs/studies/e1w/judge-output.txt byte for byte;
  - the model's side, reading no definition and no judge: each committed file under cases/ has the SHA-256 the
    cases' list, made before the card ran, gives it; the list names, beside them, exactly the left-out files above;
    the expectations committed are each run's of both orders and the two premises, and nothing else; each
    expectation is its order row's run, its model the row's, every record, flags 0, its blocks its records'; each
    learner run's expectation has the committed script, every outcome taken, its windows cases.json's (the moved
    control's its own) and the order's two rows at the end, and the form's learner's ends with cases.json's counts
    and makes the cases' named set; each premise EQUAL, (L - H) / 64 reads a model; the software parts are this
    layout's (name, seed, order, named set) and the full form's is E1W's committed part byte for byte;
  - the record and printed outputs agree, reading no definition and no judge. For each form: every hash of a
    definition the record carries is the record's, the card's identity in each report among them; the box's sums
    name each run's records, report and log, each learner run's trace, the six xbutil reports and the four planted
    manifests, and nothing else; the committed reports and logs are the bytes the sums name; each run's records hash
    is its expectation's, the model's; the step's log (the image, its manifest, the order file and cases.json by
    their SHA-256, the manifest's check OK and its control CONTROL-DETECTED with each of its four refusals by name,
    the bytes the form needs cases.json's, DATA_CLK 100 MHz read from the image, the card HEALTHY before and after
    with img-v11a's UUID loaded after, and before but for the first step; each run's start line from its order row,
    piece and seed, its run_piece exit 0, its log's PASS line, IDENTICAL by its SHA-256, its size, each host-loaded
    run's trace removed; no process holding the card's device files at the end; the sums' count; nothing STOPPED or
    REFUSED); each report every record; each learner run's three operations the expectation's script and the
    committed script file's, each outcome the model's, the log's "3 learner operation(s), 0 refused by name"; the
    judge JSON each run IDENTICAL by that hash, ended, no failure, PASS. The printed output, line for line: RUN lines
    IDENTICAL in the order's order; each learner operation taken, its bracket the report's and inside its window;
    20 of 20 registers; the order(2) landed before the first update's write; lrn_order 2 and lrn_cap_order 2; the
    BLANK line to the commit's record less one; the PROBE line at the cases' probe records, rank 64, all 64 taps, the
    software part's probe the same, each tap's card coefficient the model's and the software part's named set's;
    each model's READS at the premise's count and its epoch, flags 0; the short form's CONTROL SEEN at the cases'
    predicted record and field with two values that differ, s-moved's records not s-learner's; the JUDGE line, the
    JUDGE OUTPUT line and its 8 quoted lines, which end with the software verdict PASS and say the parts as stated
    (for the full form, docs/studies/e1w/judge-output.txt line for line); the CARD VERDICT PASS; no line of a
    failure;
  - the control: one comment line of the definition changed makes each of the two judges' tests skip by that name,
    naming the other hash.

This file is the lead's and is NOT named test_p0_*. It is the record's, and is not named test_gate_* either: it adds
no row to tests/gates.toml.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The round's ledger, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the model's
    expectation; the records are not committed, and the card's flags are held only as printed;
  - what needs the card's records: the blank stretch, the probe's solve (its card column is held as printed), every
    read against the statistics' reads (not committed), the control's first difference (held as printed, at the
    cases' predicted record), and E1W's part made from the card's reads (`e1w.card_part`), which the JUDGE lines rest
    on. That part is not committed: the JUDGE OUTPUT's quoted output is held against E1W's judge run here on the
    software part, which is what the card's part prints when it is the software part's in every field, as the
    JUDGE line says it is;
  - the premise's own work: the statistics' reads are not committed, and expect/<form>.json's EQUAL is held as
    written;
  - the pieces and schedules as the box read them: they are held only by the cases' list;
  - the host tree on the box: the step's log names its files by their SHA-256, held here only as the log's bytes, not
    against 4f2a80f's files;
  - what is held only by a file's hash: each report's queue peak, least slack and the times of each operation; the
    steps' times; the card's power and temperatures; the box's free space. The bookings are not held at all;
  - the image itself: the step's logs name it and its manifest by their SHA-256, and its clock as the image declares
    it; no clock was read on the card;
  - docs/studies/CARD-v11.md: no test reads the study, so a figure miscopied there from the record is seen only by
    reading the two side by side;
  - a change to the experiment's code (tests/test_ew_e1w.py, tests/test_ew_judge.py) or to E1W's, E1F's or E2C's
    judge that changes what they print: the judges' tests then fail, not skip; only the definition's hash names the
    record stale;
  - whether the judges are right: their own gates are EW's, in tests/test_ew_e1w_card.py and tests/test_ew_*.py.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.ew import e1w
from hw.ew import ew as EW

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "r10-records", "e1w")
E1W_PART = os.path.join(ROOT, "docs", "studies", "e1w", "ew-e1w-part.json")
E1W_OUTPUT = os.path.join(ROOT, "docs", "studies", "e1w", "judge-output.txt")
# SHA-256 of the committed files, taken with hashlib when they were put in the tree, 2026-12-15. The list under cases/
# is the one hashed with the cases before the card ran (card/v11-4f2a80f/cases-e1w.sha256 in the round's folder).
SHA256 = {
    "cases/e1w.sha256": "372016935f53dadb6af46062443544369859d8802853baf43854e6f97e0a2243",
    "cases/e1w/cases.json": "55e6e2319e08a32276516e226476850ba931d84677a7ad5998054876cf165c6a",
    "cases/e1w/expect/f-learner-p0.json": "fd42f9279f3a59af6ba5a888767c3a2375165106cd7136fc5dc0eb7942d3be9e",
    "cases/e1w/expect/f-learner-p1.json": "0fc1fff624c50765306e9dacb2e89414973bc16c673e9de23c7e9b2c99ec8545",
    "cases/e1w/expect/f-learner-p2.json": "e0c684e46bed7de48a7dc3a6f21cba130fd89fe222d876552e8e3433ee83a0b4",
    "cases/e1w/expect/f-learner-p3.json": "3d96d264d5d776cb4df60805304ffb20f07e3531906b0efac0bef144da3b51a3",
    "cases/e1w/expect/f-matched-p0.json": "b82c7860578fa55dd8228b58f03a439c25c2ee412f2ae5936a41c4b2d3aebe9a",
    "cases/e1w/expect/f-matched-p1.json": "8cca30351276b768d44cdab0b7493789776bf4d67b738f48d19adc57380f3742",
    "cases/e1w/expect/f-matched-p2.json": "670e45aee3799ece59822e01c49a6aa9ab3a47818acf77fe54628cdbb34d8b35",
    "cases/e1w/expect/f-matched-p3.json": "0d495a0c0679ee2c93113d142bd3503ba9c72345f500a7b0f4bf99ae94341903",
    "cases/e1w/expect/full.json": "6cded6131f76faecfe0390800a8ecf69b7fa2337cca3be17cd687e664ea4d236",
    "cases/e1w/expect/s-learner.json": "06b4b78a36d5905cd804308d408fd428e08ee4be09ac8282b2f715e049824cd9",
    "cases/e1w/expect/s-matched.json": "e7baaf7682f03af2996298fad03f25a73195e9c27b7856bec1b8a4b250800f46",
    "cases/e1w/expect/s-moved.json": "c1725c145e955325ed65844befc365bcd927a08ba6f38c014947b071a859baf7",
    "cases/e1w/expect/short.json": "0d919920e55f8917ab037d3cf0f8bacbf60a7f08901ec27a477c639875063a76",
    "cases/e1w/named-full.blob": "a6a40fdc0d932f50968fb2458764a449a2f2f56cacb4ceda1ae84ac71210f76d",
    "cases/e1w/named-short.blob": "6436a1f4b2483c00abab3df05b2c26f2799ee4d23aa29983b60c7857cca51d79",
    "cases/e1w/order-full.txt": "f82c5ec8c2281c6697e98f56f5a0518cab5e5267b1c0913de34011de1f522c80",
    "cases/e1w/order-short.txt": "2a096cd2194dbbf70a04e16d25187c6a5f67003620d1680ac82b940608930c56",
    "cases/e1w/script-full.json": "2a08208a397148dd1abec79e19306cd3de1f11e3908276d813c9932b2d8b0a26",
    "cases/e1w/script-short-moved.json": "54aa05fa05e61f469e31dadaae9c6fe1e9f0a2a6ca6a3889df3b38057f128204",
    "cases/e1w/script-short.json": "18cb1cbf5a91fa12173cd1328737074f72f898d149d3bd4497316249b56ad27d",
    "cases/e1w/software-full.json": "51ce0421f2697eb34d3f17bc53d2237f8d2a7425c4b3df2ecbcd25388b12965d",
    "cases/e1w/software-short.json": "74b75fbec0fe070e4c835ccbeb6f67bb19c7d33684f349f2d85352300f09da75",
    "e1w-full/card-e1w-full.json": "e999064abcf7aa9a58f3b058c1c66d118096c3cfa0d3a426e4dae127a2a2120d",
    "e1w-full/compare-output.txt": "d9991782d7b19f486e624d613ae20b85c01f9764c601b95a44b12e16d41920b7",
    "e1w-full/day.log": "32cd3bf5a63113d1656835f7a7a4526391fb4e56c60acde8a4ef1f5fe0900718",
    "e1w-full/records-sha256.txt": "b31678258a857430ec2d8f33737b46635752d0ed13f5b1dbe9bac15adada9faf",
    "e1w-full/runs/f-learner-p0.log": "18201516809ba1121a3bd236b6ecb291a8e556201f21d66928e483df55d949a2",
    "e1w-full/runs/f-learner-p0/report.json": "067b7a2513f20eb637a2b0928dd617c90a45ff357557f9c23b0af23b821b1c36",
    "e1w-full/runs/f-learner-p1.log": "4136585d3bfd4c19c1dde2e569de620b53568760952364958e94d6f6c5c30d93",
    "e1w-full/runs/f-learner-p1/report.json": "f96cfb4e0f7934d2fc286a677d9b9bf95abe9662020652694421f478f00a6cc8",
    "e1w-full/runs/f-learner-p2.log": "bfb21e468a098f0917b39533bd4747dd807a47553e7369fe05ef7e287013786c",
    "e1w-full/runs/f-learner-p2/report.json": "1842375c811826e7ca5378fac7b7df8977f1fcc426e63a1d0be01b1b2b5a1d5f",
    "e1w-full/runs/f-learner-p3.log": "4ba18a28eaad7050054167b7efe7ff33f7e2747e3d6023dac38afbd1ba7e0d4d",
    "e1w-full/runs/f-learner-p3/report.json": "cf5e231a9496d00581b48d8f9796bb362960d2aebf196b94874cc5625625ac66",
    "e1w-full/runs/f-matched-p0.log": "aa854e321e16e0eaaff4cf5dfa7ceeb46dffb9b58a3ab7c71e3242497f5e8b84",
    "e1w-full/runs/f-matched-p0/report.json": "42195fb3a23f1b57e7991940ccc3161a90078c7666f87a4482b63325d4bf76f8",
    "e1w-full/runs/f-matched-p1.log": "65f34a089a9ea10b8f721b729960ba7ae61112df283a2dfe8a85a35501861d5a",
    "e1w-full/runs/f-matched-p1/report.json": "f96cfb4e0f7934d2fc286a677d9b9bf95abe9662020652694421f478f00a6cc8",
    "e1w-full/runs/f-matched-p2.log": "07871029b668a4898f606c86cf703de0a6598e0aab671d71a399d806fe93a445",
    "e1w-full/runs/f-matched-p2/report.json": "1842375c811826e7ca5378fac7b7df8977f1fcc426e63a1d0be01b1b2b5a1d5f",
    "e1w-full/runs/f-matched-p3.log": "e88ebfd667a6bb981c2328d583cf6906cc891a58d8e63f86db52cacca946dd83",
    "e1w-full/runs/f-matched-p3/report.json": "09fe3eb2a4be4b35552fd20216fe5ffc0e7cfef5952e8019f84624c2008bd87b",
    "e1w-short/card-e1w-short.json": "f904e0b83bacba23ad141980bdb9f96e632f59971b0acb92dc192fe66acd87eb",
    "e1w-short/compare-output.txt": "5997adea23e90199feed78e946227da22805c75248a5782c2cf6243b1becf427",
    "e1w-short/day.log": "8f416b44fc275320e3cdb4cc76a18ec442be82370255e083c404f9d80a699303",
    "e1w-short/records-sha256.txt": "01305f012894dd6e5698ab6ce0b2022ba75aac30a912d79bb5e5aff66c5e01e5",
    "e1w-short/runs/s-learner.log": "8b8bdd1b9155aa30dd5b0310e17b164ee859ddeff728ae2dbb3222b74d11b244",
    "e1w-short/runs/s-learner/report.json": "181f718a851510aaab78360b65a824420b0e313789c71ff86d8fddc87a399397",
    "e1w-short/runs/s-matched.log": "62bbdd6912a7c70fcd94515ac62caeed859dabea27cabd796d04ac21f4b77bb7",
    "e1w-short/runs/s-matched/report.json": "64d1eb128d8c20313988f78585bacfa279b92d5039fe9e3b09e7cc7ec799f86d",
    "e1w-short/runs/s-moved.log": "964f3c5a83b0dba61ae273f0db2811e352c5213edae06c8997b898ec7bc072af",
    "e1w-short/runs/s-moved/report.json": "fc2dc3b22077b3bdae94c8a2727c7944b8457cf1d525eda20ce106dbba2d1421",
}
# The definition the record was made under, the image and its manifest by their SHA-256, the commit the manifest names,
# the image's xclbin UUID, and the UUID the card held before the short form's step loaded it: img-v11b's, D8's image
# (the step's own log, "health before").
DEFINITION = "2f704b5f82811ab009d8ae3b4849bfe8a266f893e01756f6c35133bb76d93fa1"
IMAGE = "4d33a6c9b45587dca10bdf979eae3967eb8713345d3979150c9bdd872483f4f8"
MANIFEST = "9d10e82b07b3f07f46985026f8057d133f6dcf7c0a9bcdd04399dd5ab3a7d784"
COMMIT = "d12f8e58b5f78c4a3d052579f1b462a5e985ae66"
UUID = "2A187041-3298-81E0-ADAE-2FF84F532955"
EARLIER = "2EE9478E-38B3-99D3-E48C-94BA9080AFA9"
LINK = "/data/undertone-r10/img-v11a/out/undertone_hw.xclbin"
LINK_MANIFEST = "/data/undertone-r10/img-v11a/out/undertone_hw.manifest.txt"
HOST = "/data/undertone-r10/v11/host-4f2a80f"
FIRST_STEP = "e1w-short"
FORMS = ("short", "full")
MODELS = ("named", "matched")
XBUTIL = ["%s_%s.txt" % (when, report) for when in ("before", "after")
          for report in ("dynamic-regions", "electrical", "thermal")]
PLANTED = ["manifest-control/planted-%s.manifest.txt" % k for k in ("clock", "hash", "hdl_params", "profile")]
GRID, TAPS, REGISTERS, OPERATIONS, ORDER, ORDER_MAX, RECORD = 64, 64, 20, 3, 2, 2, 21
QUOTED = "   "
OK_MANIFEST = ("OK manifest: the image's SHA-256 and kernel clock are the manifest's, and it names the commit asked "
               "for, %s, and its profile, s16x1, is the packaging's and the link's" % COMMIT)
CONTROLS = [
    "control: the image with its own manifest: accepted",
    "control: the manifest with its hash changed: MANIFEST-HASH: the image's SHA-256 is %s; the manifest says 0%s"
    % (IMAGE, IMAGE[1:]),
    "control: the manifest with its clock changed: MANIFEST-CLOCK: the image carries a kernel clock of 100 MHz; the "
    "manifest says 101",
    "control: the manifest with its profile changed: MANIFEST-PROFILE: the packaging carries SAMPLE_BITS=16 "
    "CHANNELS=1, not s24x3's 24 and 3",
    "control: the manifest with its hdl_params changed: MANIFEST-PROFILE: the packaging carries SAMPLE_BITS=24 "
    "CHANNELS=3, not s16x1's 16 and 1"]
CONTROL_DETECTED = "CONTROL-DETECTED all 4 planted manifests refused by name, and the right one accepted"
RUN = "== E1W RUN %s: IDENTICAL, %d records"
OP = "   %s op %d %s(%d): taken, the model's taken; bracket [%d, %d] inside [%d, %d]; margin left %d"
ORDER_LINE = ("   %s: the order(%d) landed by next index %d, the first update's write began at %d: the order in force "
              "at its naming")
ORDER_ROWS = "   %s the order's rows at the end: lrn_order %d, lrn_cap_order %d, the model's"
BLANK = "== E1W BLANK %s: records 0 to %d each epoch 0, flags 0, score 0: the blank set's"
PROBE = ("== E1W PROBE %s: records %d to %d: the windows rank 64; the set solved from the card's own score words is "
         "the model's named set at all 64 taps; it gives the card's score at all %d records")
TAP = r"^   tap +(\d+): card (-?\d+), model (-?\d+)$"
READS = "== E1W READS %s: %d reads, each the continuous stream's, epoch %d, flags 0"
CONTROL = (r"^== E1W CONTROL s-moved: SEEN: different from s-learner's model first at record (\d+), (\w+), (-?\d+) "
           r"where s-learner's is (-?\d+), as predicted$")
JUDGE = "== E1W JUDGE: every field of the part the software part's; E1W's verdict PASS, the software's"
JUDGE_OUTPUT = (r"^== E1W JUDGE OUTPUT: E1W's judge \(tests/test_ew_judge\.py\) on the card's part printed its output "
                r"on the software part byte for byte, (\d+) lines, and returned (\d+), as it did there:$")
SOFTWARE_VERDICT = "== E1W SOFTWARE VERDICT: PASS"
AS_STATED = "  the parts against the experiment as stated: as stated"
# Each phrase a line of E1W's judge, or of E1F's and E2C's lines it calls, prints only when something failed. "INSIDE"
# is no such word: the experiment's REACHES says "INSIDE" when it holds.
FAILED_WORDS = ("DIFFERENT", "DIFFERS", "DIFFER:", "OUTSIDE", "NOT the model's", "NOT the software's", "NOT AS IT",
                "NOT RUN", "NOT SEEN", "NOT EQUAL", "NOT before", "did not end", "flags 0x", "no set solved",
                "does not give", "REFUSED", "could not", "FAIL")
STALE = "E1W-CARD-STALE"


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
    """A box's SHA256SUMS (`sha256sum` in text mode, "<hash>  <path>") as {path: hash}."""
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


def hashed(day):
    """The `sha256sum` lines a step's log holds, as {path: hash}."""
    out = {}
    for line in day:
        m = re.match(r"^([0-9a-f]{64})  (/\S+)$", line)
        if m:
            out[m.group(2)] = m.group(1)
    return out


def rows(form):
    """order-<form>.txt read here, reading no judge: (name, case, blob, epoch, learn or load, script) a run."""
    out = [tuple(line.split(" ")) for line in lines("cases/e1w/order-%s.txt" % form)]
    assert out and all(len(r) == 6 and r[4] in ("learn", "load") for r in out), form
    return out


def cases_of():
    return loaded("cases/e1w/cases.json")


def info_of(form):
    return cases_of()["forms"][form]


def expected(name):
    return loaded("cases/e1w/expect/%s.json" % name)


def software_of(form):
    return loaded("cases/e1w/software-%s.json" % form)


def model_by_rule(name, blob, kind, script):
    """A run's model by EW's rule, read here: the form's learner and a load of the named set the named model's, the
    matched filter's blob its own, the moved control none."""
    if kind == "learn":
        return None if script.endswith("-moved.json") else "named"
    return "named" if blob.startswith("named-") else ("matched" if blob == "matched.blob" else "?")


def judged_files():
    """Every committed file that names the definition it was made under: what the judges' tests read."""
    out = ["cases/e1w/cases.json"]
    for form in FORMS:
        out += ["cases/e1w/software-%s.json" % form, "cases/e1w/expect/%s.json" % form,
                "e1w-%s/card-e1w-%s.json" % (form, form)]
        out += ["cases/e1w/expect/%s.json" % r[0] for r in rows(form)]
    return out


def stale_reason(names):
    """None when every named file was made under the tree's definition, else the skip's reason, by name."""
    for name in names:
        got = loaded(name).get("spec_sha256")
        if got != C.SPEC_SHA256:
            return "%s: %s names the definition %s..., the tree's is %s...; the record is not judged under " \
                   "another" % (STALE, name, str(got)[:12], C.SPEC_SHA256[:12])
    return None


def tap_lines(out, at):
    """The 64 tap lines from `at`, as (tap, card, model) each."""
    taps = [re.match(TAP, line) for line in out[at:at + TAPS]]
    assert all(taps), out[at:at + TAPS]
    return [(int(t.group(1)), int(t.group(2)), int(t.group(3))) for t in taps]


def quoted_of(out):
    """(the JUDGE OUTPUT line's match, its quoted lines, where they start) in a printed output."""
    at = [i for i, line in enumerate(out) if line.startswith("== E1W JUDGE OUTPUT: ")]
    assert len(at) == 1, at
    m = re.match(JUDGE_OUTPUT, out[at[0]])
    assert m, out[at[0]]
    quoted = out[at[0] + 1:at[0] + 1 + int(m.group(1))]
    return m, quoted, at[0] + 1


def check_day(form, count):
    """A step's log: its first line, the form's, from the host tree at 4f2a80f, img-v11a and its manifest, every run;
    the image and its manifest named by their SHA-256 and paths, and the order file and cases.json the committed ones
    by theirs; the manifest's check OK and its control CONTROL-DETECTED, each of its four refusals by its name; the
    bytes the form needs cases.json's; DATA_CLK 100 MHz read from the image; each xbutil report exit 0; the card
    HEALTHY before and after, img-v11a's UUID loaded after, and before but for the first step (D8's img-v11b); no
    process holding the card's device files at the end; the box's sums of the run folder `count` files; nothing
    STOPPED or REFUSED; the log's last line its end."""
    step = "e1w-" + form
    day = lines(step + "/day.log")
    assert re.match(r"^== \d\d:\d\d:\d\d E1W, the learner that whitens, on the card, the %s form, at "
                    r"/data/undertone-r10/ew/e1w/run-%s-\d{6}; host tree %s; image %s; commit %s; manifest %s; "
                    r"cases \S+; runs: all$" % (form, form, re.escape(HOST), re.escape(LINK), COMMIT,
                                                re.escape(LINK_MANIFEST)), day[0]), day[0]
    box = hashed(day)
    assert box.get(LINK) == IMAGE and box.get(LINK_MANIFEST) == MANIFEST, form
    for name in ("order-%s.txt" % form, "cases.json"):
        assert [h for path, h in box.items() if path.endswith("/" + name)] == \
            [digest("cases/e1w/" + name)], "%s: the box's %s is not the committed one" % (form, name)
    assert OK_MANIFEST in day and CONTROL_DETECTED in day, form
    assert [line for line in day if line.startswith("control: ")] == CONTROLS, form
    free = [line for line in day if line.startswith("/data: ")]
    assert len(free) == 1 and re.match(r"^/data: \d+ bytes free; the form needs %d; a record is %d bytes$" % (
        info_of(form)["box_needs_bytes"], cases_of()["record_bytes"]), free[0]), free
    clocks = [re.sub(r"\s+", " ", line.strip()) for line in day]
    assert clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz", form
    for name in XBUTIL:
        assert "%s %s exit 0" % tuple(name[:-len(".txt")].split("_", 1)) in day, (form, name)
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, form
    uuids = [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")]
    assert uuids == ["Xclbin UUID: " + (EARLIER if step == FIRST_STEP else UUID), "Xclbin UUID: " + UUID], uuids
    at = day.index("processes holding the card's device files:")
    assert day[at + 1] == "SHA256SUMS: %d files" % count, form
    assert not [line for line in day if "STOPPED" in line or "REFUSED" in line], form
    assert re.match(r"^== \d\d:\d\d:\d\d end$", day[-1]), form
    return day


def test_e1w_card_record_the_files_are_the_ones_the_card_day_left():
    """Each committed file has the SHA-256 SHA256 gives it, the folder holds no file SHA256 does not name, no text file
    holds a CR byte (a blob is binary, and holds a NUL byte, which the eol stage skips), and none is a `.bin`. It
    cannot see a file changed with its hash changed in step here, nor whether a hash here is the one the file had on
    the day: the box's sums and the cases' list, which the tests below hold, are that evidence for the files they
    name."""
    for name, want in SHA256.items():
        assert digest(name) == want, "%s is not the file the card day left" % name
    found = []
    for at, _, files in os.walk(FOLDER):
        found += [os.path.relpath(os.path.join(at, f), FOLDER).replace(os.sep, "/") for f in files
                  if not f.startswith(".")]
    assert sorted(found) == sorted(SHA256)
    for name in SHA256:
        if name.endswith(".blob"):
            assert bytes([0]) in data(name), name
        else:
            assert bytes([13]) not in data(name), name
        assert not name.endswith(".bin"), name


def test_e1w_card_record_the_trees_e1w_judge_says_of_each_report_what_its_committed_output_says():
    """For each form: the layout EW states (`ew.layout_e1w` of `test_ew_e1w.plan`, checked by `ew.check_layout_e1w`)
    is cases.json's plan, windows, probe and H (and the moved control's windows), its script the committed one, and
    its runs (`ew.runs_e1w`) give the committed order (E2C's `read_order` and `order_line`) line for line. Every run in
    the order's: its model `e1f.model_of`'s; its RUN line the one its records' hash in the box's sums against its
    expectation's, its report's record count and its log's last line PASS give; for each learner run, E2C's
    `ops_lines` and `registers_lines` and EW's `order_line` and `order_registers_line`, which E1W's judge calls, given
    the committed report and expectation, print that run's lines of the committed output word for word, each failing
    nothing; the BLANK line next. Every probe tap line's model coefficient is `e1f.coefficients` of the committed
    named set, the card's the same; the set's own hash (`e1w.blob_hash`) is the cases' and the software part's, and
    its coefficients the software part's. Skips by name, E1W-CARD-STALE, once the definition is not the record's. It
    cannot see what needs the card's records: the flags a RUN line would name, the blank stretch, the probe's solve
    (its card column is held as printed), the reads and the control."""
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    cases = os.path.join(FOLDER, "cases", "e1w")
    for form in FORMS:
        step = "e1w-" + form
        info = e1w.X.form_info(cases, form)
        lay = EW.check_layout_e1w(EW.layout_e1w(EW.W1.plan(form), form))
        assert lay["plan"] == info["plan"] and [list(w) for w in lay["windows"]] == info["windows"], form
        assert (list(lay["probe"]), lay["H"]) == (info["probe"], info["H"]), form
        assert ("moved" in lay) == (info["moved"] is not None), form
        if info["moved"] is not None:
            assert [list(w) for w in lay["moved"]["windows"]] == info["moved"]["windows"], form
            assert lay["moved"]["script"] == loaded("cases/e1w/script-%s-moved.json" % form), form
        assert lay["script"] == loaded("cases/e1w/script-%s.json" % form), form
        order = e1w.X.read_order(cases, form)
        assert [e1w.X.order_line(r) for r in EW.runs_e1w(lay)] == [e1w.X.order_line(r) for r in order] == \
            lines("cases/e1w/order-%s.txt" % form), "the judge no longer makes %s's order" % form
        box = sums(step + "/records-sha256.txt")
        printed = []
        for r in order:
            name = r["name"]
            exp = expected(name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            log = [x for x in lines("%s/runs/%s.log" % (step, name)) if x.strip()]
            assert e1w.K1.model_of(r) == exp["model"], name
            identical = box[name + "/records.bin"] == exp["sha256"]
            ended = report["run"]["records"] == exp["records"] and bool(log) and \
                log[-1].startswith("PASS host.run_case")
            assert identical and ended, "%s is not the model's run on the card" % name
            printed.append(RUN % (name, exp["records"]))
            if r["learn"]:
                ops = (report.get("learner") or {}).get("ops")
                op_lines, ops_bad = e1w.X.ops_lines(name, exp, report)
                reg_lines, regs_bad = e1w.X.registers_lines(name, exp, report)
                o1, o1_bad = e1w.O.order_line(name, ops)
                o2, o2_bad = e1w.O.order_registers_line(name, exp, report)
                assert (ops_bad, regs_bad, o1_bad, o2_bad) == (None, None, None, None), (name, ops_bad, regs_bad,
                                                                                         o1_bad, o2_bad)
                printed += [QUOTED + x for x in op_lines + reg_lines + [o1, o2]]
        out = lines(step + "/compare-output.txt")
        assert out[:len(printed)] == printed, "the judge no longer says of %s's reports what its output says" % form
        assert out[len(printed)].startswith("== E1W BLANK %s:" % order[0]["name"]), form
        blob = data("cases/e1w/named-%s.blob" % form)
        want = e1w.K1.coefficients(blob)
        taps = tap_lines(out, len(printed) + 2)
        assert [t[0] for t in taps] == list(range(len(want))) == list(range(TAPS)), form
        assert [t[2] for t in taps] == want == [t[1] for t in taps], form
        software = software_of(form)
        assert e1w.blob_hash(blob) == info["named_sha256"] == software["blob_sha256"], form
        assert list(software["coefficients"]) == want, form


def test_e1w_card_record_e1ws_judge_on_the_software_part_prints_what_the_card_part_printed():
    """For each form: `e1w.e1w_verdict` of the committed software part is PASS with no reason; E1W's judge,
    `tests/test_ew_judge.py` through `e1w.judge_output`, run here on the software part, prints the lines the card's
    JUDGE OUTPUT line quotes, byte for byte (`e2k.judge_differs`, given the quoted output and the code that line gives,
    finds no clause), as many lines as that line says, and returns 0; for the full form that output is
    docs/studies/e1w/judge-output.txt byte for byte (`e2k.against_output` finds no line). Skips by name,
    E1W-CARD-STALE, as above. It cannot see the card's part: `e1w.card_part` made it from the card's records and reads,
    not committed, and the card's JSON keeps only the judge's verdict. The quoted output is held to what the software
    part prints, which is what the card's part prints when it is the software part's in every field, as its JUDGE
    line says (the last test holds that line as printed)."""
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    for form in FORMS:
        software = software_of(form)
        assert e1w.e1w_verdict(software) == ("PASS", []), form
        text, code = e1w.judge_output([software], form)
        m, quoted, _at = quoted_of(lines("e1w-%s/compare-output.txt" % form))
        assert all(x.startswith(QUOTED) for x in quoted) and len(quoted) == int(m.group(1)), form
        card = "".join(x[len(QUOTED):] + "\n" for x in quoted)
        assert e1w.K2.judge_differs(card, int(m.group(2)), text, code) == [], \
            "E1W's judge no longer prints on %s's software part what the card's part printed" % form
        assert code == 0 and len(text.rstrip("\n").split("\n")) == int(m.group(1)), form
        if form == "full":
            with open(E1W_OUTPUT, "rb") as f:
                committed = f.read()
            assert text.encode("utf-8") == committed and e1w.K2.against_output(text, committed.decode("utf-8")) is None


def test_e1w_card_record_the_models_side_is_what_was_hashed_before_the_card():
    """Reads no definition and no judge. Each committed file under cases/e1w/ has the SHA-256 the cases' list, made
    from 4f2a80f before the card ran, gives it, and the list names beside them exactly the files the record leaves
    out (the blank and matched blobs, the noise table, the two stream files, each case's piece and schedule); the
    expectations committed are each run's of both orders and the two premises, and nothing else; each expectation is
    its order row's run, its model by EW's rule, every record of its frames, flags 0, its blocks its records'; each
    learner run's expectation begins at 0 with the committed script, every outcome taken, its windows cases.json's
    (the moved control's its own), the order's two rows at the end cases.json's order and order_max; the form's
    learner ends with cases.json's counts and its last update is the cases' named set, the moved control's is not;
    each premise EQUAL, (L - H) / 64 reads a model; each software part is this layout's (its name, seed, order and
    named set, its probe the cases'), and the full form's is docs/studies/e1w/ew-e1w-part.json byte for byte. It
    cannot see that the list is the one made before the card: its hash is held only by SHA256, and the files that are
    not committed only by that list."""
    names_listed = listed("cases/e1w.sha256")
    prefix = "cases/e1w/"
    mine = sorted(n[len(prefix):] for n in SHA256 if n.startswith(prefix))
    for name in mine:
        assert names_listed.get(name) == SHA256[prefix + name], "%s%s is not what was hashed" % (prefix, name)
    left = {"blank.blob", "matched.blob", "table.json"} | {"expect/stream-%s.json" % form for form in FORMS}
    left |= {"%s/%s" % (r[1], f) for form in FORMS for r in rows(form) for f in ("piece.json", "schedule.json")}
    assert sorted(names_listed) == sorted(set(mine) | left)
    every = [r[0] for form in FORMS for r in rows(form)]
    assert sorted(n for n in mine if n.startswith("expect/")) == sorted("expect/%s.json" % n
                                                                       for n in every + list(FORMS))
    cases = cases_of()
    assert cases["stage"] == "e1w" and cases["record_bytes"] == RECORD
    for form in FORMS:
        info = info_of(form)
        order = rows(form)
        assert [r[0] for r in order] == info["runs"], form
        assert (info["order"], info["order_max"]) == (ORDER, ORDER_MAX), form
        premise = expected(form)
        assert premise == {"form": form, "premise": "EQUAL", "spec_sha256": DEFINITION,
                           "reads": dict((m, (info["L"] - info["H"]) // GRID) for m in MODELS)}, premise
        for name, case, blob, epoch, kind, script_name in order:
            exp = expected(name)
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"], exp["learn"]) == \
                (name, case, blob, int(epoch), kind == "learn"), name
            assert exp["model"] == model_by_rule(name, blob, kind, script_name), name
            assert exp["records"] == exp["frames"] and exp["flags"] == 0, name
            assert len(exp["blocks"]) == -(-exp["records"] // exp["block"]), name
            if kind != "learn":
                continue
            moved = script_name.endswith("-moved.json")
            assert exp["first"] == 0 and exp["script"] == loaded(prefix + script_name), name
            assert len(exp["script"]) == OPERATIONS and exp["script"][0] == {"op": "order", "arg": ORDER, "after": 0}
            assert exp["outcomes"] == [None] * OPERATIONS, name
            assert exp["windows"] == (info["moved"]["windows"] if moved else info["windows"]), name
            assert (exp["end"]["lrn_order"], exp["end"]["lrn_cap_order"]) == (info["order"], info["order_max"]), name
            if not moved:
                assert exp["end"]["counts"] == info["end_counts"], name
            assert (exp["updates"][-1]["blob_sha256"] == info["named_sha256"]) == (not moved), name
        software = software_of(form)
        assert (software["name"], software["seed"], software["order"], software["blob_sha256"]) == \
            (form, info["seed"], info["order"], info["named_sha256"]), form
        first, count = info["probe"]
        assert software["probe_stretch"] == [first, first + count], form
        assert software["probe"] == {"records": count, "rank": TAPS, "exact": True, "equals_named": True}, form
    with open(E1W_PART, "rb") as f:
        assert data(prefix + "software-full.json") == f.read(), "the full form's software part is not E1W's record"


def test_e1w_card_record_the_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. For each form: every hash of a definition the record carries is the record's,
    the card's identity in each report among them; the order's runs are cases.json's; the box's sums name each run's
    records, report and log, each learner run's trace, the six xbutil reports and the four planted manifests, and
    nothing else; the committed reports and logs are the bytes the sums name; each run's records hash is its
    expectation's, the model's; the step's log (`check_day`, and each run's start line from its order row, piece and
    seed, its run_piece exit 0, its log's PASS line, IDENTICAL by that hash, its size, each host-loaded run's trace
    removed); each report every record; each learner run's three operations the expectation's script and the
    committed script file's, each outcome the model's, the log's "3 learner operation(s), 0 refused by name"; the
    judge JSON each run IDENTICAL by that hash, ended, no failure, PASS. The printed output, line for line: RUN lines
    IDENTICAL in the order's order; each learner operation taken, its bracket the report's and inside its window; 20
    of 20 registers; the order(2) landed before the first update's write, by the report's indexes; lrn_order 2 and
    lrn_cap_order 2; the BLANK line to the commit's record less one; the PROBE line at the cases' probe records, each
    tap's card coefficient the model's and the software part's; each model's READS at the premise's count and its
    epoch, flags 0; the short form's CONTROL SEEN at the cases' predicted record and field with two values that
    differ, s-moved's records not s-learner's; the JUDGE line, the JUDGE OUTPUT line and its 8 quoted lines (for the
    full form, E1W's committed judge output line for line), the software verdict PASS and the parts as stated; the
    CARD VERDICT PASS; no line of a failure. It cannot see the records themselves, the flags, the control's two values
    against the model's runs, the times, power and temperatures of the log, nor the image beyond its SHA-256."""
    cases = cases_of()
    for form in FORMS:
        step = "e1w-" + form
        info = cases["forms"][form]
        order = rows(form)
        names = [r[0] for r in order]
        learn = [r[0] for r in order if r[4] == "learn"]
        assert names == info["runs"], form
        software = software_of(form)
        premise = expected(form)
        record = loaded("%s/card-e1w-%s.json" % (step, form))
        out = lines(step + "/compare-output.txt")
        specs = [cases["spec_sha256"], software["spec_sha256"], premise["spec_sha256"], record["spec_sha256"]] + \
            [expected(n)["spec_sha256"] for n in names] + \
            [loaded("%s/runs/%s/report.json" % (step, n))["identity"]["spec_hash"] for n in names]
        assert specs == [DEFINITION] * len(specs), "%s: the record names another definition" % form
        box = sums(step + "/records-sha256.txt")
        assert sorted(box) == sorted(["%s/%s" % (n, k) for n in names for k in ("records.bin", "report.json")]
                                     + [n + ".log" for n in names] + [n + "/trace.json" for n in learn]
                                     + XBUTIL + PLANTED), form
        day = check_day(form, len(box))
        assert [m.group(1) for m in (re.match(r"^== \d\d:\d\d:\d\d ([\w-]+): ", line) for line in day) if m] == names
        assert record["form"] == form and record["verdict"] == "PASS" and record["failed"] == [], step
        assert list(record["runs"]) == names, step
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], step
        i = 0
        for name, case, blob, epoch, kind, script in order:
            exp = expected(name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            assert digest("%s/runs/%s/report.json" % (step, name)) == box[name + "/report.json"], name
            assert digest("%s/runs/%s.log" % (step, name)) == box[name + ".log"], name
            assert box[name + "/records.bin"] == exp["sha256"], "%s: not the model's records" % name
            assert report["records"] == report["run"]["records"] == report["run"]["frames"] == exp["records"], name
            assert record["runs"][name] == {"identical": True, "first": None, "ended": True, "sha256": exp["sha256"]}
            run_log = lines("%s/runs/%s.log" % (step, name))
            tail = "; %d learner operation(s), 0 refused by name" % OPERATIONS if kind == "learn" else ""
            assert len(run_log) == 1 and re.match(r"^PASS host\.run_case: %d records of %d frames written to \S+/%s%s$"
                                                  % (exp["frames"], exp["frames"], re.escape(name), re.escape(tail)),
                                                  run_log[0]), run_log
            at = [k for k, line in enumerate(day) if re.match(r"^== \d\d:\d\d:\d\d %s: " % re.escape(name), line)]
            assert len(at) == 1, name
            at = at[0]
            head = r"^== \d\d:\d\d:\d\d %s: %s, %d frames, seed \d+, blob %s, epoch %d" % (
                re.escape(name), re.escape(case), exp["frames"], re.escape(blob), int(epoch))
            if kind == "learn":
                head += r", --learn \S+/%s --count-bits 32 --update-frames 256 --order-max %d" % (re.escape(script),
                                                                                                  ORDER_MAX)
            assert re.match(head + "$", day[at]), day[at]
            assert day[at + 1:at + 5] == ["%s run_piece exit 0" % name, run_log[0],
                                          "%s IDENTICAL by its SHA-256 %s" % (name, exp["sha256"]),
                                          "%s SIZE %d bytes, %d records" % (name, RECORD * exp["records"],
                                                                           exp["records"])], name
            if kind == "learn":
                assert day[at + 5].startswith("== "), day[at + 5]
            else:
                assert re.match(r"^%s trace\.json removed, \d+ bytes$" % re.escape(name), day[at + 5]), day[at + 5]
            assert out[i] == RUN % (name, exp["records"]), out[i]
            i += 1
            if kind != "learn":
                continue
            ops = report["learner"]["ops"]
            assert [(o["k"], o["op"], o["arg"], o["after"]) for o in ops] == \
                [(k, o["op"], o["arg"], o["after"]) for k, o in enumerate(exp["script"])] == \
                [(k, o["op"], o["arg"], o["after"]) for k, o in enumerate(loaded("cases/e1w/" + script))], name
            assert [o["outcome"] for o in ops] == exp["outcomes"] == [None] * OPERATIONS, name
            for k, (o, (lo, hi)) in enumerate(zip(ops, exp["windows"])):
                before, after = o["next_index_before"], o["next_index_after"]
                assert lo <= before <= after <= hi, (name, k)
                assert out[i] == OP % (name, k, o["op"], o["arg"], before, after, lo, hi, hi - after), out[i]
                i += 1
            end = report["learner"]["end"]
            assert all(end[key] == value for key, value in exp["end"].items()), "%s: not the model's registers" % name
            assert out[i] == "   %s registers at the end: %d of %d the model's" % (name, REGISTERS, REGISTERS), out[i]
            assert ops[0]["op"] == "order" and ops[1]["op"] == "update", name
            assert ops[0]["next_index_after"] <= ops[1]["next_index_before"], name
            assert out[i + 1] == ORDER_LINE % (name, ORDER, ops[0]["next_index_after"], ops[1]["next_index_before"])
            assert (end["lrn_order"], end["lrn_cap_order"]) == (ORDER, ORDER_MAX), name
            assert out[i + 2] == ORDER_ROWS % (name, ORDER, ORDER_MAX), out[i + 2]
            i += 3
        assert out[i] == BLANK % (names[0], info["plan"]["commit"] - 1), out[i]
        first, count = info["probe"]
        assert out[i + 1] == PROBE % (names[0], first, first + count - 1, count), out[i + 1]
        taps = tap_lines(out, i + 2)
        assert [t[0] for t in taps] == list(range(TAPS)), form
        assert [t[1] for t in taps] == [t[2] for t in taps] == list(software["coefficients"]), form
        i += 2 + TAPS
        assert out[i:i + len(MODELS)] == [READS % (m, premise["reads"][m], info["named_epoch"] if m == "named" else 0)
                                          for m in MODELS], form
        i += len(MODELS)
        if form == "short":
            pred = info["moved"]["predicted"]
            m = re.match(CONTROL, out[i])
            assert m and int(m.group(1)) == pred["record"] and m.group(2) == pred["field"], out[i]
            assert m.group(3) != m.group(4), out[i]
            assert box["s-moved/records.bin"] != box["s-learner/records.bin"], form
            i += 1
        else:
            assert info["moved"] is None, form
        assert out[i] == JUDGE, out[i]
        m, quoted, at = quoted_of(out)
        assert at == i + 2 and int(m.group(2)) == 0, (at, i)
        assert len(quoted) == int(m.group(1)) == 8 and all(x.startswith(QUOTED) for x in quoted), form
        assert quoted[1].startswith("%s  part %s, seed %d: " % (QUOTED, form, info["seed"])), quoted[1]
        assert QUOTED + AS_STATED in quoted and quoted[-1] == QUOTED + SOFTWARE_VERDICT, form
        if form == "full":
            with open(E1W_OUTPUT, encoding="utf-8", newline="") as f:
                assert [x[len(QUOTED):] for x in quoted] == f.read().rstrip("\n").split("\n"), form
        i += 2 + len(quoted)
        assert out[i:] == ["== E1W CARD VERDICT %s: PASS" % form], out[i:]


def test_e1w_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the two skips above. The definition's hash is taken over its bytes, so one comment line changed
    is another definition. Under that hash each judge's test, called as it is, must skip by the name E1W-CARD-STALE,
    naming both hashes. It cannot see a skip that a definition with the same hash would need, nor the two tests'
    behaviour under a definition that is truly another: the hash alone is changed."""
    with open(os.path.join(ROOT, "spec", "undertone.toml"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    rows_ = raw.split(b"\n")
    at = next(i for i, row in enumerate(rows_) if row.startswith(b"#"))
    rows_[at] = rows_[at] + b" (a comment changed by this test's control)"
    other = hashlib.sha256(b"\n".join(rows_)).hexdigest()
    real = C.SPEC_SHA256
    assert hashlib.sha256(raw).hexdigest() == real, "the hash is not taken as this control takes it"
    assert other != real
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    for test in (test_e1w_card_record_the_trees_e1w_judge_says_of_each_report_what_its_committed_output_says,
                 test_e1w_card_record_e1ws_judge_on_the_software_part_prints_what_the_card_part_printed):
        with pytest.raises(pytest.skip.Exception) as skipped:
            test()
        reason = str(skipped.value)
        # The reason names the definition its record file holds: the tree's while the record is current, the record's
        # own once the definition has moved past it, so it is read from the file named.
        named = reason[len(STALE) + 2:].split(" names the definition ")[0]
        recorded = str(loaded(named).get("spec_sha256"))[:12]
        assert reason.startswith(STALE + ":") and other[:12] in reason and recorded in reason, reason
        print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
