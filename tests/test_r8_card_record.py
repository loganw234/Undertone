"""Round 8's card day, its committed record, held: the committed files are still those the day left, the tree's
judges say of the record what their committed outputs say, and the record says what those outputs say.

The card day was the lead's, on 2026-12-03, 08:15:05 to 08:31:08 on the box's U50 (docs/studies/CARD-r8.md), from
r8's host tree as exported at f209bd0, on one image: l-r8a, the full link of 174246a, the split floorplan by default,
DATA_CLK 100 MHz. Four steps, one after another on the box, each copied back to the desktop and judged there (C3
and C4 began while C2's judge ran):
  - C1: stage E3's short form, 3 runs on recorded noise replayed from the card's HBM (`hw/e3c/e3c.py compare
    --form short`);
  - C2: E3's full form, 32 runs, four stations of four pieces, each piece under the learned set and the matched
    filter (`--form full`);
  - C3: stage E1 with the fabric's learner, E1F's short form, 3 runs (`hw/e1f/e1f.py compare --form short`);
  - C4: E1F's full form, 8 runs (`--form full`).
The gate cannot run it again: it needs the card, and the runs' records are not committed. What a reader has is
under docs/studies/r8-card/:
  - cases/: the model's side, made on the desktop from an export of f209bd0 and hashed before the card ran (the
    round's ledger, 2026-12-02 14:34 and 14:36): each cases folder's list of SHA-256 as made then (e3c.sha256,
    e1f.sha256), and the files of it the judges' lines and this file read: E3's two run orders and each run's
    expectation, s-ordered's among them (the short form's control is held against it); E1F's two run orders, each
    run's expectation and each form's premise, cases.json, the three scripts, the two named sets, and E1F's two
    software parts, which E1F's judge holds the card's part to;
  - e3-short/, e3-full/, e1f-short/, e1f-full/: what the judge printed (compare-output.txt) and wrote
    (card-e3-short.json, card-e3.json, card-e1f-short.json, card-e1f-full.json); the box's SHA256SUMS of the run folder
    (records-sha256.txt); each run's report.json and log, and for E3 the box's records.sha256, its hash of the run's
    records before the box removed them; for E3, the image's manifest check and its control as the box wrote them;
    the box's log of the step (day.log).
The full forms' printed outputs are the day's own, `card/logs/compare-e3c-full.log` and `compare-e1f-full.log` in the
round's folder, whose CRLF line ends are made LF here. The short forms' were not kept on the day: they are the judges
run again on 2026-12-03, 18:48:54 to 18:49:23, in that export, on the copied-back folders and the cases the day used,
each a redirect whose bytes are the run's with each line end made a line feed. Each JSON a judge wrote again was the
day's, byte for byte.
Left out, with no hash here: every records.bin (E3's short form's three and E1F's eleven came back; the box removed
E3's full form's 32 after hashing them); every kept read and head of E3's (reads.bin, head.bin) and the box's
hashes.json, whose block hashes and flags they hold; every trace.json; each step's six xbutil reports, which the box's
sums name and whose lines that matter the step's log holds; the planted manifests of the manifest's control; every
`.bin`, `.reads`, `.head`, `.records`, piece and schedule of the cases, their noise tables and other blobs, E1F's
stream files, and E3's cases.json, replay lists, stations' files, list of recordings, training and premise files; and
the four card parts E3's judge read, judge/e3-<S>.json, which are card-e3.json's parts
written by `e3c.write_json`, and which the test below writes again and holds to E3's committed parts byte for byte.

So this file holds, test by test:
  - the files: each file has the SHA-256 it had when it was put in the tree; the folder holds nothing else; no file
    holds a CR byte; no file is a `.bin`;
  - E3's runs, by the tree's E3C judge (skips by name, R8-CARD-STALE, once the definition has moved past the
    record's): for each form, the order is the committed order file's, read by `e3c.read_order`; each run's end,
    by `e3c.run_end` on its committed report, is "pass" and is the judge JSON's; its replay read back, in the
    report and in the JSON, is its expectation's replay list and its guard intact; the JSON says it ok, with no
    why, no first difference, IDENTICAL with the expectation's record count and its flags; `e3c.run_line` of it is
    the committed output's line for that run, the run lines in the order's order; the short form's control line
    is the one the expectation's prediction and the JSON's first difference give;
  - E3's own judge on the card's parts (skips by name as above): the four card parts card-e3.json holds, in the
    order's station order, given to `e3c.judge_output`, print docs/studies/e3/run/judge-output.txt byte for byte
    (`e3c.against_output` finds no line) and return 0; each part written so is docs/studies/e3/run/e3-<S>.json byte
    for byte, and `e3c.differing` finds no key in which it is not E3's committed part; the JSON says each part made
    and the card's core the baseline's, and its judge record code 0 and equal; the committed output's station lines,
    judge line and E3's own last line are those these give;
  - E1F's runs, by the tree's E1F judge (skips by name as above): for each form, every run in the order's (read by
    `e1f.X.read_order`), its model the one `e1f.model_of` gives; its head line, the one its records' hash in the
    box's sums against the expectation's, its report's record count and its log's PASS line give; for each learner
    run, `e1f.X.ops_lines` and `e1f.X.registers_lines` (E2C's, which E1F's judge calls), given the committed report
    and expectation, print that run's lines word for word, failing nothing; the BLANK line follows them; every
    probe line's model coefficient is `e1f.coefficients` of the committed named set, and the card's equals it; the
    named set's own hash, by `e1f.blob_hash`, is the cases' and the software part's; `e1f.e1f_verdict` of each
    software part is PASS with no reason; the full form's software part is docs/studies/e1f/e1f-part.json byte for
    byte; the verdict line is PASS;
  - the model's side, reading no definition and no judge: each committed file under cases/ has the SHA-256 its
    cases folder's list, made before the card ran, gives it; the expectations committed are each run's of both
    orders, with s-ordered for E3 and the two premises for E1F, and nothing else;
  - E3's record and printed outputs agree, reading no definition and no judge. For each form: the box's sums name
    each run's kept files, log and (short form) records and trace, the six xbutil reports and the manifest's two
    files, and nothing else; the committed reports, logs, records.sha256 and manifest files are the bytes the sums
    name; each records.sha256 is one line naming records.bin, its hash the expectation's, the model's (and the sums'
    hash of records.bin the same, where it came back); the sums' hashes of the kept reads and head are the
    expectation's; each expectation is its order row's run; each report has every record of its frames; the step's
    log names the image and its manifest by their SHA-256, the manifest's check OK and its control CONTROL-DETECTED
    as the two manifest files say, DATA_CLK 100 MHz read from the image, the card HEALTHY before and after with the
    image's UUID loaded after (C1 began on another image), each run's start line with its order row's case, blob
    and epoch, its run_piece and keep exit 0, its log's PASS line and its KEEP line IDENTICAL with every record and
    its reads and head kept, and no process holding the card's device files at the end; the judge JSON says PASS;
    the printed output is, line for line, the premise EQUAL, IDENTICAL run lines and each station EQUAL to E3's
    committed part for the full form, with E3's judge's output byte for byte and its PASS line; the short form's
    control SEEN at the expectation's predicted record, field and both values, the card's s-swapped records its own
    expectation's and not s-ordered's; no line of a failure;
  - E1F's record and printed outputs agree, reading no definition and no judge. For each form: the order's runs are
    the committed cases.json's, and the form's premise EQUAL; the box's sums name each run's records, report and
    log, each learner run's trace, the six xbutil reports and the two planted manifests, and nothing else; the
    committed reports and logs are the bytes the sums name; each run's records hash is its expectation's, the
    model's; the step's log names the image as above, and each run's start line, its
    run_piece exit 0, its log's PASS line and its records IDENTICAL by that hash; each expectation is its order
    row's run; each report has every record; each learner run's two operations are the expectation's script and
    the committed script file's, each outcome the model's, none refused; the judge JSON says each run IDENTICAL by
    that hash, ended, with no failure; the printed output's registers lines say 20 of 20 for each learner run; the
    BLANK line runs to the commit's record less one; the probe line names the cases' probe records, rank 64 and all
    64 taps, and each of its 64 tap lines has the card's coefficient the model's; each model's reads are as many as
    the premise's, at the cases' epochs; the short form's control is SEEN at the cases' predicted record and field,
    with two values that differ, the card's s-moved records not s-learner's; E1F's judge line and the PASS verdict
    close it; no line of a failure;
  - the control: one comment line of the definition changed makes each of the three judges' tests skip by that
    name, naming the other hash.

This file is the record's and is NOT named test_p0_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The round's ledger, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the model's
    expectation. E3's kept reads and heads are held only by the sums' SHA-256 against the expectation's. Each E3
    run's 100 block hashes and its flags are in the box's hashes.json, left out;
  - what needs the records or the kept reads: E3's check of every kept read and head field by field, the making of
    each station's card part from the card's reads (the parts are held as card-e3.json carries them, and E3's judge
    is run on those), E3's short control's first difference; E1F's blank stretch, the probe's solve, each read
    against the statistics', E1F's control and E1F's judge on the card's reads. Their lines are held as printed, in
    their shape;
  - E3's premise at each station: its files (expect/<S>.json and the statistics' reads) are not committed, and the
    PREMISE lines are held as printed;
  - the flags of the card's records: E3's are in hashes.json, E1F's in records.bin. A run line of E1F's without a
    flags clause, and the E3 judge JSON's flags, are held as printed;
  - that the short forms' outputs are the day's text: they were printed again, and are held to the day by their JSON
    written again byte for byte and by the verdict and control lines the ledger quotes. The judges are
    deterministic on these files (BELIEVED);
  - what is held only by a file's hash: each report's queue peak and least slack; the steps' times; the card's power
    and temperatures; the box's free space. The bookings are not held at all;
  - the image itself: the day logs name it by its SHA-256 and its manifest by theirs. The manifest and the routed
    timing summary are in the round's folder, not here;
  - docs/studies/CARD-r8.md itself: no test reads the study, so a figure miscopied there from the record is seen only
    by reading the two side by side;
  - whether the judges are right: their own gates are E3C's and E1F's, in tests/test_e3c_*.py and
    tests/test_e1f_*.py, and E3's judge's, in tests/test_e3s_experiment.py.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.e1f import e1f
from hw.e3c import e3c

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "r8-card")
E1F_PART = os.path.join(ROOT, "docs", "studies", "e1f", "e1f-part.json")
E3_PARTS = os.path.join(ROOT, "docs", "studies", "e3", "run")
# `sha256sum` of the committed files, taken when they were put in the tree, 2026-12-03. The two lists under cases/
# are the ones the round's ledger names before the card ran (2026-12-02 14:36): 680dead7... and d77f0c9f...
SHA256 = {
    "cases/e1f.sha256": "d77f0c9fb73205184ae795995ed879bd0f86f3002aaa9de286aab09e8651cca7",
    "cases/e1f/cases.json": "d5b9f47871816026c31d17df646e2aeccbe3e29157820c478db318b5afbf8bfc",
    "cases/e1f/expect/f-learner-p0.json": "d80b52d58f21f33ffdff72237b95c269c4d4f95e4e119f73a4f720a37d37e612",
    "cases/e1f/expect/f-learner-p1.json": "c8c6f5d5a95f97e33f5d993df327e7bff66c6d208075392ba2ac58919c94e20b",
    "cases/e1f/expect/f-learner-p2.json": "d28d354366f6f6ac9a4f478f7e9264efddbf450313593c501dbf8485310a162a",
    "cases/e1f/expect/f-learner-p3.json": "7a0bf0e8e2909a6fc53dd26c4eaa4498d4fecce228d64770e93c6bc71079e6b2",
    "cases/e1f/expect/f-matched-p0.json": "77cf397b900ded0a6573f414022119ccf33b9338d25f4ba8e43c5b887e033f6d",
    "cases/e1f/expect/f-matched-p1.json": "8bf4f41be8afb015fa2ced232ca679071148db1e73a7649aeaaa571127c3659f",
    "cases/e1f/expect/f-matched-p2.json": "cafaa4d7c0b6241a7f5a2abef75952035f3f21c34556a45f90dcfa07610e72c9",
    "cases/e1f/expect/f-matched-p3.json": "b166efcde9f71a52e604b940a19141293cc15522e2fd28ce9d38c9591d8a3b2c",
    "cases/e1f/expect/full.json": "107d3eba78d82064d67401dc04368e65650be53063d9c51036df6caa52c55eb4",
    "cases/e1f/expect/s-learner.json": "b53919ce5eb9b032b10f38522316bfc969aaf6a6fb31ca039a35158fbd7ff05c",
    "cases/e1f/expect/s-matched.json": "773965432f9d82938dd7f28a697934ef7283d7f6b9a917c96337165cedc3ee5d",
    "cases/e1f/expect/s-moved.json": "410f43dd7396f35a6e702105405e5b27a283957fee82fddfe25a09ce486b8500",
    "cases/e1f/expect/short.json": "dcd14dac1596d0a3885e892bf22e51fe080397c2d3db7b94aa4dce722c177e54",
    "cases/e1f/named-full.blob": "4c8da6e88e2ded85113d9400da2213da9de48f345e7def26c0e6d42814debf91",
    "cases/e1f/named-short.blob": "54ce70059f1d41546e85dd15ea25b2f0f9e68f3e8116bed08e867985a8da8e04",
    "cases/e1f/order-full.txt": "f82c5ec8c2281c6697e98f56f5a0518cab5e5267b1c0913de34011de1f522c80",
    "cases/e1f/order-short.txt": "2a096cd2194dbbf70a04e16d25187c6a5f67003620d1680ac82b940608930c56",
    "cases/e1f/script-full.json": "af6985a8bc5ad8007718ee3f9ba8b2e8d09de1a0de1b10d1e2797efca38d32af",
    "cases/e1f/script-short-moved.json": "b6f19104dd7d15a0c06dd83c7223cde9d7ec6707ab1bdb17a00863ecd559cf1f",
    "cases/e1f/script-short.json": "cec0f66554aeceb84e1cc4f23662099f828c0a7206c924334a5aabf44c2b46b7",
    "cases/e1f/software-full.json": "69ac9d6f3992865c682e48b0ef24ea54329d8a4680a5b9ebd0089850e9c7d42f",
    "cases/e1f/software-short.json": "f2e2dd72b57e9f4040b26f5e5a175276adc5529ba693be590a396861ecf77292",
    "cases/e3c.sha256": "680dead7d258e29bc6597283dbdefe3ba8710ba4ffd04b0ec1f8ea8c4dc75891",
    "cases/e3c/expect/CDM-p0-learned.json": "e7d6e412ea832bd88d7094839e66873fd0aca5cb543137b6d74c6ab5e7ee6867",
    "cases/e3c/expect/CDM-p0-matched.json": "347e1d7e30bedbd8f1fdc85f81184395894543302d42bca82fd8fdbb78390cce",
    "cases/e3c/expect/CDM-p1-learned.json": "58c95c8f8b43d96a7dc5201761f5a18adf8d9b6a82267795db303f231dc67ee7",
    "cases/e3c/expect/CDM-p1-matched.json": "53866181a010057d7f5ec04a110e330326e7693ede376314fd84eb83e0ad55c8",
    "cases/e3c/expect/CDM-p2-learned.json": "e189a94b698c22f95ce5843de7beadd4a8e021a603d46c0a801a1f56f3e00b21",
    "cases/e3c/expect/CDM-p2-matched.json": "c2ca678b27bb448cf4845dd22acd7e7340d0f7ecffdb6ea2006aa9f5fd400959",
    "cases/e3c/expect/CDM-p3-learned.json": "35984a2b6b786d75184f67a7417098087362e7a376d39b2c08f67be12a55a737",
    "cases/e3c/expect/CDM-p3-matched.json": "636b03faa660293f90695dcbec25e858a5dced501568fbe7e617bdd1b8416d53",
    "cases/e3c/expect/HDH-p0-learned.json": "08b4c622f64f1684d4af37c1911d040b82f4628c81f84f9ec18305278c55ba9d",
    "cases/e3c/expect/HDH-p0-matched.json": "e2637082be5141d8682db958bb5b9bd1663bf34848d652d036f11cedc0109f53",
    "cases/e3c/expect/HDH-p1-learned.json": "6e80ef0b937319859d1b5fcc546ce1b979b55430192691773653515bba317fc8",
    "cases/e3c/expect/HDH-p1-matched.json": "830c684e70650e017a74dddbf96270dab961f1ce20547776fa24fa736fd8aa0e",
    "cases/e3c/expect/HDH-p2-learned.json": "1802cd2dfd6429a19f2e8b31d597318cb7c7529bb2270da67d0bd49d49974e74",
    "cases/e3c/expect/HDH-p2-matched.json": "e0d65c30f56939095af16deec9997206bcc837c4ef8e447cd7eec5041d8a37e3",
    "cases/e3c/expect/HDH-p3-learned.json": "a7e3880e5904a35e7409c8a0bd088ea0de6b2d549c2b9363f6ebafe56db60981",
    "cases/e3c/expect/HDH-p3-matched.json": "0eda4aef1224ed5e01f6765f228029a405d2002faef6ab06be7eae9e50f443da",
    "cases/e3c/expect/MPP-p0-learned.json": "db0fa759fef043e190daccb7622fa5dd5a1049152c66dd73053fd1cdbfe34b3f",
    "cases/e3c/expect/MPP-p0-matched.json": "7e6c4a6ae9ee7d5dcaa3b6fc4823b8cf30d0d575af1bce8bce66472563aa8000",
    "cases/e3c/expect/MPP-p1-learned.json": "0ef0e13714c983995c609664076ff3c11a3da0aff2c0447eff8caa4a97f9f214",
    "cases/e3c/expect/MPP-p1-matched.json": "296a3eb70889621f2a2043b5333b03a9568e952ead9e40b4dd337b8bff40f27e",
    "cases/e3c/expect/MPP-p2-learned.json": "a41a3756bf3934b10be1118584ae17bf5d073d142d5563d4acb0ce9912f952c3",
    "cases/e3c/expect/MPP-p2-matched.json": "9033fc2ba376797fb48022c2e35190a476c87488888f99ff393fb60f981caf32",
    "cases/e3c/expect/MPP-p3-learned.json": "337c29dd78c8076636a27c22849b7bc2bb7afc601316e86116a5474c2d4de8bf",
    "cases/e3c/expect/MPP-p3-matched.json": "f6cf1c3085f444cf923bdb1c8e1d0c3dd1ecafaf09a55bd057b0a33f30e3b6eb",
    "cases/e3c/expect/SRN-p0-learned.json": "43bbce8597f278dc90cfce874d43c9ee625476b0e62ca52c61eea37c7eb27e12",
    "cases/e3c/expect/SRN-p0-matched.json": "e695de7485dc13ffb0e5d8268691889cecade4f78787edb73cda8fcbf40fceaa",
    "cases/e3c/expect/SRN-p1-learned.json": "d828758337b493c3a9d0c748dbdfac1e39c8a83ca7cbe021dc6d1e04e7559e28",
    "cases/e3c/expect/SRN-p1-matched.json": "8353f2ae1f01da6985353790c9fd84e5057666d1b2b13a979b9c503294c2b263",
    "cases/e3c/expect/SRN-p2-learned.json": "bdd8c3f110332bbb6cec67f94315b1e60406dcc61ab12c453fa9861111406895",
    "cases/e3c/expect/SRN-p2-matched.json": "f434fcff6a249dd7f31bfc80cb848abc9c5bbc8ece1ceb156290ba915c51688d",
    "cases/e3c/expect/SRN-p3-learned.json": "4714ac80a6e02e1a0cb4579509f90774b215edb419913beba72bbf6e9ddbd270",
    "cases/e3c/expect/SRN-p3-matched.json": "fa8f2363d6dfc7e930b76b1d80409eacc92b94a6509537ae22d31f15894f5f13",
    "cases/e3c/expect/s-learned.json": "cc0ed0ca9eb4ea0aba3285df78c5e697d23aaf1b17443d44758857303ce047fc",
    "cases/e3c/expect/s-matched.json": "f70fc5343cbf602b02a8dacca61b256a2763e028c85ee2a408a094d98005fc17",
    "cases/e3c/expect/s-ordered.json": "7e18687096151cd30235a6a5bab157e3841dd70b35f9918b8ed8ea84e4fcc543",
    "cases/e3c/expect/s-swapped.json": "f7d9d3cda540289ee60c2ffa5906c43cc4453f347a71ae1107182a6c42bc8055",
    "cases/e3c/order-full.txt": "76d6791b0a12d7e29989b2f2f7e9dcb311aa52f7c20ff133b0ea6c3e743f57b7",
    "cases/e3c/order-short.txt": "417965392372ec9d4b971df281261973eb9e52c1d8802409d9f238636f9ec51f",
    "e1f-full/card-e1f-full.json": "af7c65cb90d8fcf70567ddd675ded2998cc41430d44caf76b20ba7a29bb2f0c6",
    "e1f-full/compare-output.txt": "6863eec71a78225f84b363e3acb3057199ca6b2f8b0915356a46b51eb758b22a",
    "e1f-full/day.log": "af5a31d75a5724b15a26e798bfda4c7c3b29e756e459bca1d007a0fb6488f7ea",
    "e1f-full/records-sha256.txt": "b9bf1b7e0e7a112b5bbbad246aafc74632e3c7bab51fa02efc63f739d687f210",
    "e1f-full/runs/f-learner-p0.log": "f0de4b0d4de08496e86d4d4453efba1ca6fdc1bfe84fc6a8e478d91f904a97fb",
    "e1f-full/runs/f-learner-p0/report.json": "5e5ff5914c11e4f6cbc6e5e90093c1a1e1386443ec54eb6b238cfa3fdbfc318a",
    "e1f-full/runs/f-learner-p1.log": "5d8d844c45d8631b73ec69b1851fdc15200f611a9465006d3248f746d3277b14",
    "e1f-full/runs/f-learner-p1/report.json": "44d4beab71f647bea17405ac1a9771af9e869318522211cee3cfc4e18cc8e5c2",
    "e1f-full/runs/f-learner-p2.log": "df7dbc61fcbb4513aeb98a417eab518df373470c7c13b6d0c1f0322328d605fe",
    "e1f-full/runs/f-learner-p2/report.json": "180d6f85147a52b3e39ed3c8c2a6506e80ad170fb6b8ed372b1eb90707ef458c",
    "e1f-full/runs/f-learner-p3.log": "00ddfe66b04940ff9b13ca511b026a70f405fd2feb784d7a699e9ab85f6274d0",
    "e1f-full/runs/f-learner-p3/report.json": "c85388a08e165a89db36eee9b3b49c135be35c34c8d16cf2e822f3b205de3236",
    "e1f-full/runs/f-matched-p0.log": "0ae2f7ef879868e1b83faa5d4dd143e14900f7d2d828e55964ab8506eec335fd",
    "e1f-full/runs/f-matched-p0/report.json": "2ee7c52931d0fc4548c222f31aedb4ca297b8d2dff8ff6dbb587ae3040bdae79",
    "e1f-full/runs/f-matched-p1.log": "cafe71c73c38725132ba4e452a623e91da4f2371665d8ce49d537d5d66b5fc11",
    "e1f-full/runs/f-matched-p1/report.json": "44d4beab71f647bea17405ac1a9771af9e869318522211cee3cfc4e18cc8e5c2",
    "e1f-full/runs/f-matched-p2.log": "caf7894b34f9e5c0d535d5a8fbccc25e7a8f1d35f517be3da9be91f98c9af1f8",
    "e1f-full/runs/f-matched-p2/report.json": "57ea0c2a2e36255c73c46e34ef93bbf6da4fb3d4492d75ff39056e951e5fb1ab",
    "e1f-full/runs/f-matched-p3.log": "fdee767cfb509ed3a732db410383a777336d72811ffdeed49dfa42f3dae5bc22",
    "e1f-full/runs/f-matched-p3/report.json": "849af42a789e47c1ad2d390d04afbaaebaa2cde451f495c7f318460d555c1659",
    "e1f-short/card-e1f-short.json": "dff276e57774c583d419e2febfe0fbb14277741f7e0b2a4e6c8f1e751118fa98",
    "e1f-short/compare-output.txt": "ddc6f54438e2ce1b27f9b474338092bf29c8f298ac696b624aad3616cc411b4f",
    "e1f-short/day.log": "5ace87feaf51c29b86e1903f6a8d6d522ffdd6296521d2e62ac66fec506e26fe",
    "e1f-short/records-sha256.txt": "9b611eb63d30f4628a3406a9cc946a464e66bf6f7709552037d5aaa082c126bb",
    "e1f-short/runs/s-learner.log": "d08d1db4e47fd3e13ea4d1afc838ac2781e8f1da64074aea9104713cfbf3c4a8",
    "e1f-short/runs/s-learner/report.json": "81b87e13461b67206f1d23df71550fdd00be8ed58ecb7469fe92986855f57b23",
    "e1f-short/runs/s-matched.log": "6492cd517c095a668c92e17722cc4040122605304074ad925dc2278a803968da",
    "e1f-short/runs/s-matched/report.json": "4a765530e647b95d60b9e93f3ebb5f190e11d9bef3f6f0c969caf408c83192a2",
    "e1f-short/runs/s-moved.log": "d9d9e71b487b7fe6afb31f5c180a0ab0377256da75c2fad196c2a6a71c2c2579",
    "e1f-short/runs/s-moved/report.json": "e6171c4bf52fd7aeca2c3cf6603d068710cd7645d04f8d4e4eb12aa00a88b2ad",
    "e3-full/card-e3.json": "99ac4b10fca06d31443b2aa406906d5d8048cbf64c2082228f856c1a1c9abf0e",
    "e3-full/compare-output.txt": "7d940a953d16d259a65c49ccc02bcbc7a2046850ddc43ca010c1b17ca57d5a52",
    "e3-full/day.log": "8bcdf9241531c5d93453931f2c914d4389e7c2e50c6a39d75e772acbf8844ff4",
    "e3-full/manifest-check.txt": "0663f7b3117a5691d040976685b4f459fd373975d1c867d0e65953c3b81980cb",
    "e3-full/manifest-control.txt": "6d3862854ac4400c1536040113dcc91ab005b286beea6c3adeb3653bf5f8e47f",
    "e3-full/records-sha256.txt": "93033fb09d3093d2d669d586c3e9451132c945371a519578d0f85f6fa96a87c6",
    "e3-full/runs/CDM-p0-learned.log": "5297d233bb09288f366331277841dd81030d88a8102735a8f9e220c4613b0431",
    "e3-full/runs/CDM-p0-learned/records.sha256": "393461ae0b737385ef3cf028857e8623147bb7271479b9a303cdf5cb8b1a3a7f",
    "e3-full/runs/CDM-p0-learned/report.json": "429010f1353fc8c839d378173110c92e5dad91c86c30bed2469185b61adedfa4",
    "e3-full/runs/CDM-p0-matched.log": "bd0864940f9d2ab12e2b94b532711e21c7a7391fbc68f4206cab2d83bf866cda",
    "e3-full/runs/CDM-p0-matched/records.sha256": "0b5ea5ddb0cba4dd57c0dda319000bfed59681d33cf757833d1a3ea5e37b5e51",
    "e3-full/runs/CDM-p0-matched/report.json": "c592ddb73f2a53942c916d8113fc234219b64a5a3e959f7828c81656304a4bf0",
    "e3-full/runs/CDM-p1-learned.log": "48b524085cc2c5ae29c2e72104d045d59cd8516e5561f4ed533ba716c19d5fd8",
    "e3-full/runs/CDM-p1-learned/records.sha256": "535b48db0a37a63b6955086fa5f4e4709844e3717fbceedc0ecb51fa6aece8e3",
    "e3-full/runs/CDM-p1-learned/report.json": "73a9e2c735c2f9bb478a17c546a0b88f0b27a82c63941d50131f9351d78dd5a2",
    "e3-full/runs/CDM-p1-matched.log": "f989537b99e2b9969f6b314a9cbd9ec8cfa93a5454e6b25474f1256e5a128cb7",
    "e3-full/runs/CDM-p1-matched/records.sha256": "babd025c712cb7ed3f1cb70ced6365c5630ada44f997c6587046976402eedde8",
    "e3-full/runs/CDM-p1-matched/report.json": "15975dac99156389db05d1adb17cc216bae5e056e036c0413b6eee36ec2f93f2",
    "e3-full/runs/CDM-p2-learned.log": "aceb79168ca372f4f6ad0edf6ad13a6370f78a8ef265f7dbb0d5670b9d459e12",
    "e3-full/runs/CDM-p2-learned/records.sha256": "cd0c9ba944fae8c158b88493c9d4758775068ce9e55fc4cca62074a0b49e282d",
    "e3-full/runs/CDM-p2-learned/report.json": "cc5dc3a16207ee06acc48344fabf5c28964672758f2745223b1ad5f8f72d34e3",
    "e3-full/runs/CDM-p2-matched.log": "4ec4aecf422ba87765eeb996430ccde2828f517bb76e5b2d6b83bd84a26ff080",
    "e3-full/runs/CDM-p2-matched/records.sha256": "0c43ec862e1cb3d44991687100f685f4ab274718dd16b5072836a032598bc7a9",
    "e3-full/runs/CDM-p2-matched/report.json": "6160706488851f8c034367301fcefed151c693761b395e02e7af097d79132685",
    "e3-full/runs/CDM-p3-learned.log": "bad3ae5423053eff6466dfb5e3983bc7003eeb694808f4c5d74fcd623915f6e3",
    "e3-full/runs/CDM-p3-learned/records.sha256": "1f78888785f12d31cb11f8d2c961f32a65cc2340b8db9bd73892e9e9dba66a01",
    "e3-full/runs/CDM-p3-learned/report.json": "8bc30044cddc6e954d542507cc608d4a10c90b256e44dbb1da8950654767a57c",
    "e3-full/runs/CDM-p3-matched.log": "09fd5175f145dec6bf3198b79cc0c757fc9d159f4c519db2d775bdbbc58e5c1b",
    "e3-full/runs/CDM-p3-matched/records.sha256": "a734e632ac78d1db21692642a2cfe5c260b37a25e53beb9bb6888baf7f124895",
    "e3-full/runs/CDM-p3-matched/report.json": "23ae1d902d2f18365c5cc3a26b34a567018e4304292b997c224742a8cc54c2b8",
    "e3-full/runs/HDH-p0-learned.log": "af81bdd1e443454d743a246b9ce645d0e177992aaf23c5708a99d9470e8f3bc1",
    "e3-full/runs/HDH-p0-learned/records.sha256": "805f64dea62e6f0de140fce3edf69d396163ef5a8b401cf3b75cd8fab41153c5",
    "e3-full/runs/HDH-p0-learned/report.json": "46006a51dc2e1fc352f46e402f0f0c8418f28d489ab74f3dc0924b6f906fe06f",
    "e3-full/runs/HDH-p0-matched.log": "1eebeea03315635abcdfa1b116f48e037c644d81f97ec7c926a6278bf3a63aaa",
    "e3-full/runs/HDH-p0-matched/records.sha256": "12f9e37f9aff8829bb205619679a9882a3cf2ddf7211b21262b2f208c8b0c26d",
    "e3-full/runs/HDH-p0-matched/report.json": "43f90d54685a6580f959ecbcd0fde71cb4b185e115e693392d9be062fbaafd07",
    "e3-full/runs/HDH-p1-learned.log": "4441a01d04ba9f190d8907b751fb1dc643ea7429024ce2a7f8b78c89d5e1d6e7",
    "e3-full/runs/HDH-p1-learned/records.sha256": "31e06cbd7501a8dbed818bd412a11ea96619194f6bc4a49ffba508503b12bd98",
    "e3-full/runs/HDH-p1-learned/report.json": "7060740ad344984592fcea267638ad0e62fc2869723b47fdf9ce6ae1ee906334",
    "e3-full/runs/HDH-p1-matched.log": "46b1936f505de27eeeb8ed79ed9d7f39332494f253fdb38286f672691220aafc",
    "e3-full/runs/HDH-p1-matched/records.sha256": "5fc8cc0082e7fe28a6219eb73f7f2e92716219cd4a41bd7f8d82de9be1794757",
    "e3-full/runs/HDH-p1-matched/report.json": "ce2df2f4b691c93b83ffaea03d2afb2194103f1db42dfd6b91a310a6afa537b7",
    "e3-full/runs/HDH-p2-learned.log": "dae5a293d560c3ddb81a5254910d845d73367597dfa66d245c70fb347ae1df82",
    "e3-full/runs/HDH-p2-learned/records.sha256": "3b020a34a8f687160de8aafbfb99eae336c01674c8366da065b7c7e52234992b",
    "e3-full/runs/HDH-p2-learned/report.json": "1ea25efc6ee4d0cf8528f026882b5af9d426929c86be17f1fa75fb1f86705391",
    "e3-full/runs/HDH-p2-matched.log": "84cf6ea88a48642ef03c5fc95c0379367ff40e8edf0cb7082c6a8c7b74ff3179",
    "e3-full/runs/HDH-p2-matched/records.sha256": "57ee10f939c3fb5dc32826d54f069f34b76d0ad58e61be37e344ac9a20d36fb0",
    "e3-full/runs/HDH-p2-matched/report.json": "3147832d6b0419ae358d528ce0d9b4286143e6cea4b257a41488ea1706ec41d2",
    "e3-full/runs/HDH-p3-learned.log": "cfd5089f4286066f711c59b4c37de912990c67d4095a0227775812d59d30b471",
    "e3-full/runs/HDH-p3-learned/records.sha256": "76265be8d1f77bcb6c7833f91a3bf49028281d4441f6673e22784b2e9ac70bb7",
    "e3-full/runs/HDH-p3-learned/report.json": "f73204aabe33fd5649f2893a36900d27f2e2b75e35ac733379c222a75fba37a9",
    "e3-full/runs/HDH-p3-matched.log": "f43dcb86d6b59b7100fae1a2c2a0796ad6c15a891d0ac503598dfd09354acfb3",
    "e3-full/runs/HDH-p3-matched/records.sha256": "d362e278003ff1cc988d3fb5d19866354b310296763c9ed7cf88eb6be64969a0",
    "e3-full/runs/HDH-p3-matched/report.json": "ae3ea85ae11cf3f64f476d764e8725b7bb64f5811bdd5304a77c543d4ad45b30",
    "e3-full/runs/MPP-p0-learned.log": "90fb0959eff17f99c1bc4c47ad9553961fad419c989a7240f53f5e846922ebf7",
    "e3-full/runs/MPP-p0-learned/records.sha256": "3f8144ececbea192dcf3d1dc7cd0d02d554b0784f6f38125146181956dfea0cd",
    "e3-full/runs/MPP-p0-learned/report.json": "5f6bad0df0255110197020d3bdb9afb346e5e3088f6564445cd06677088ed423",
    "e3-full/runs/MPP-p0-matched.log": "80069694340eab15f40b592b29914857d8e1c26edfcc3e9250e5598e49409a70",
    "e3-full/runs/MPP-p0-matched/records.sha256": "a2657ef741010e69247d373b376dabf7e66aa0970f2d7047bc4d4b9b514708ef",
    "e3-full/runs/MPP-p0-matched/report.json": "f68159a2adb787b59bb03e7effc2ffacdfd3a5df13f6edab9310164ae99c97c2",
    "e3-full/runs/MPP-p1-learned.log": "f6d403a6816c9d94a86c7e29848b525b83c76f6daa1526e0086da6199c8d291d",
    "e3-full/runs/MPP-p1-learned/records.sha256": "a1cafb4724be561e03417687e5498cb7c8a518d17dcd8ac0e905fd07c5f6baeb",
    "e3-full/runs/MPP-p1-learned/report.json": "2483969a6f020c70f97491059080d1cbecd773fd330e0f517a35b8b6cf665d7a",
    "e3-full/runs/MPP-p1-matched.log": "021f4577d1fdc83bda2310ed8b572f6b39cd32020dbbb54de7d57f62a2aa75e3",
    "e3-full/runs/MPP-p1-matched/records.sha256": "8e3054ee6a254d88d7628fc81f1689e1e11da86879c7598cf451dde8345f7bfb",
    "e3-full/runs/MPP-p1-matched/report.json": "2483969a6f020c70f97491059080d1cbecd773fd330e0f517a35b8b6cf665d7a",
    "e3-full/runs/MPP-p2-learned.log": "bd221320476d3d23df9e03219ed98e475bd0b8fdf144a72b6c7dec0aeae14811",
    "e3-full/runs/MPP-p2-learned/records.sha256": "1609cfbad5a517ceee88c84352eae715f9c806d249cfafcae565caa3d974247f",
    "e3-full/runs/MPP-p2-learned/report.json": "b82ff91c9331e1a8de5e9e45b73c5e5695aca1646747dc5540a0146f8082974b",
    "e3-full/runs/MPP-p2-matched.log": "466f01bad8a75051094fe1c332e09614a10e3824a91f5eb4effe36fb57ede895",
    "e3-full/runs/MPP-p2-matched/records.sha256": "2bf8815a68d1f775babf6f1d94f4f800d3d017d8739e5f1969abf3631f488379",
    "e3-full/runs/MPP-p2-matched/report.json": "15957a92539d59bf3735ee5ab4d3db276b6672ad1c29a38a9189c52348f739fa",
    "e3-full/runs/MPP-p3-learned.log": "d64cf2c3479160d3601a966c2c1a7828fc7fe259f74f49ba01733be81c7fde35",
    "e3-full/runs/MPP-p3-learned/records.sha256": "91a6c1ba1af9c2b1f601652ff407661713eed0f679e12ece6762537a40cad166",
    "e3-full/runs/MPP-p3-learned/report.json": "af5767b220a928d209385a3ed7d1cc4c76c3a1786d06a02e4585dc933c5d988b",
    "e3-full/runs/MPP-p3-matched.log": "647ec6d7fe7e21e262c918796b1c6b3730e1af3240a33d341ab748a95e22e4c1",
    "e3-full/runs/MPP-p3-matched/records.sha256": "590da13a9f904ee14c916579b279d0708042a169c94ca6f2ee3789dbdc2605f7",
    "e3-full/runs/MPP-p3-matched/report.json": "7d544df7325e8ff4477a07f084a20fcd68990e8d39c2da485e0f5d8d647a806b",
    "e3-full/runs/SRN-p0-learned.log": "4815ecc45db5c1da213d35257ac372292a772333d26779d31afe6bb008e5916a",
    "e3-full/runs/SRN-p0-learned/records.sha256": "478ecfe77b6510ab406848afcc4b281d3ba96e529ded53fa07f22e04c8f2a5b9",
    "e3-full/runs/SRN-p0-learned/report.json": "7e6c3d106da64bd52bcd53a531e7b32e7043af0d3e59dded2112efc5a80e59df",
    "e3-full/runs/SRN-p0-matched.log": "9e27bdfef23440031ac301a243a3214f49b30429c0b0805217600a1e51d584b7",
    "e3-full/runs/SRN-p0-matched/records.sha256": "2811bbd31cad23fd37ab79d29970ea95953ca46fa40fa4a3a45820e910f604e9",
    "e3-full/runs/SRN-p0-matched/report.json": "7ea5649afde0435cc9ca2f1e8a783aed19eea1158b0c94c12830666cbf23b641",
    "e3-full/runs/SRN-p1-learned.log": "a13b0f29ce31ee7d25955bea8c7c26186eb9858e225c0fb81c7bb7d0277e20f1",
    "e3-full/runs/SRN-p1-learned/records.sha256": "1fefef28f977a91ca49dd9196fac2918f351760f8d65bd3021b0e1c0542038c9",
    "e3-full/runs/SRN-p1-learned/report.json": "29a3e02986dd74b1a986581f380966e46be2e5a8aad87aab2b92839b1d6a626d",
    "e3-full/runs/SRN-p1-matched.log": "d510f46750c82b479cac4f8da626930cf046803d1f72534ae6f325524379766b",
    "e3-full/runs/SRN-p1-matched/records.sha256": "121bee6ae790001f39340f0ab844f1e4fc59bad275130ea1a151866e5a6ad806",
    "e3-full/runs/SRN-p1-matched/report.json": "c81a85a2c62fa6a8abffd94301a26b1969653ff1487adcaf447e876c69140270",
    "e3-full/runs/SRN-p2-learned.log": "ec3b0e28818a8291dd2172c64165c08eb37e0ec77f33f341eb224e601c7517db",
    "e3-full/runs/SRN-p2-learned/records.sha256": "fd86a4307b30bd3ce3ba73fb7fe6281c1939759e673452ba575bb5e9414a335c",
    "e3-full/runs/SRN-p2-learned/report.json": "68e32bca81267c51ffad62e9367dbbcca53ea3681029a730c20c36262ac93c93",
    "e3-full/runs/SRN-p2-matched.log": "6d38036ef0d4ce9822577bdbb1a00ae5b0323522130cd79694b8d9d699538462",
    "e3-full/runs/SRN-p2-matched/records.sha256": "3817329ae808f2495f40dff2bac40f5e77f59a80595df4c8a9ce1e8c135a9d86",
    "e3-full/runs/SRN-p2-matched/report.json": "3872ac906545a3bd4937c8c77cac3097a320a128b6753f32cf992d2a8a97e415",
    "e3-full/runs/SRN-p3-learned.log": "f77f3f0c957554bc646bd7cdabba8864b0549f42d9dbf5d5b0f4981a1ebce3bc",
    "e3-full/runs/SRN-p3-learned/records.sha256": "e03b52e8c82e2d59098a63fcacb3204b79020b110493603ff580e06331e3bfb1",
    "e3-full/runs/SRN-p3-learned/report.json": "4944131c4d12f974efc1d871504504ecb5e5619d9f8e820f45a0f3cfbf064ee4",
    "e3-full/runs/SRN-p3-matched.log": "c049beeb415c4a6f2c34e710c166f669f5cc0f47c50a64af7035b41025da0ab4",
    "e3-full/runs/SRN-p3-matched/records.sha256": "b0c8fd0e4661d95b79697e08a97349074efee6183a4c21c58a5a5a59ef1ffcc8",
    "e3-full/runs/SRN-p3-matched/report.json": "8b333ba455d27a4884bde72b1dc9b574eed66a35c4b2ba840e55150063dfef66",
    "e3-short/card-e3-short.json": "2abde292158f50264195c95c07114722c3600cae5a75dfd174985ff86854d1f5",
    "e3-short/compare-output.txt": "4f182dc16f7b3b37ba2213f4b3dd0b4bd6209be02794c3a6ec5f294fdb6c52a9",
    "e3-short/day.log": "f7a013fb839f10ce9cf4df2980597c28660c64ce1b0617af6067fc5f3104f15c",
    "e3-short/manifest-check.txt": "0663f7b3117a5691d040976685b4f459fd373975d1c867d0e65953c3b81980cb",
    "e3-short/manifest-control.txt": "6d3862854ac4400c1536040113dcc91ab005b286beea6c3adeb3653bf5f8e47f",
    "e3-short/records-sha256.txt": "d76a14764ea8ed58a4ac319f1c9f9da3c149af635bead6258b336d90aed8e407",
    "e3-short/runs/s-learned.log": "3b179cc3d8c445f024f5937bc0d68a0ee4794f6e00f06e3670c237fb50e74ec0",
    "e3-short/runs/s-learned/records.sha256": "b8d7417e28dc4365a82b8f5f24e9d062b7022ce7dd2cb5f4cf41b2cf7c0624f1",
    "e3-short/runs/s-learned/report.json": "784f150d24dddcda020f1ac8b71fbb2e440bc8c1f2021b51f78d1be62241bc15",
    "e3-short/runs/s-matched.log": "bd119d31406b9a80b55e79a00df7d9e86e44b40f21585453b7cde2b26c6f7c7c",
    "e3-short/runs/s-matched/records.sha256": "4c6b56b5c0a438751e8ef1ed0321b7bb63438cadc280e3584461a781fd45cca3",
    "e3-short/runs/s-matched/report.json": "784f150d24dddcda020f1ac8b71fbb2e440bc8c1f2021b51f78d1be62241bc15",
    "e3-short/runs/s-swapped.log": "f379d78425f2e7284b9998574bbbceaaa33045727539c42ca0876426cb8078a2",
    "e3-short/runs/s-swapped/records.sha256": "b05116e2b7f45b24ed7da6680fe8621a3b0b68687f478b92f23bf789cbe36b4f",
    "e3-short/runs/s-swapped/report.json": "b4416b9922a82b5c99d036ba6af12bf8b9b622a6d986c9c44539dca838836396",
}
# The image and its manifest by their SHA-256, the commit the manifest names, the image's xclbin UUID, and the UUID the
# card held before C1 loaded it (the round's ledger, 2026-12-02 17:56 and 2026-12-03 08:10 and 08:16).
IMAGE = "cd0a60785ec4e69c0787179b2dfac5605fa107afac05834664760b39dea10f04"
MANIFEST = "5a3dfe3977477a543b6bc506f075f265955cc8455a178d9d0a72ae5d4689e609"
COMMIT = "174246a8e2be0f0e2e92477385e252b427c45c6e"
UUID = "A267C36F-9BB0-A846-B781-F0F43010B48C"
EARLIER = "16658FE4-F5E9-1E70-F20C-041145575AC8"
LINK = "/data/undertone-r8/l-r8a/out/undertone_hw.xclbin"
LINK_MANIFEST = "/data/undertone-r8/l-r8a/out/undertone_hw.manifest.txt"
FIRST_STEP = "e3-short"
XBUTIL = ["%s_%s.txt" % (when, report) for when in ("before", "after")
          for report in ("dynamic-regions", "electrical", "thermal")]
MANIFEST_FILES = ["manifest-check.txt", "manifest-control.txt"]
PLANTED = ["manifest-control/planted-clock.manifest.txt", "manifest-control/planted-hash.manifest.txt"]
FORMS = ("short", "full")
E3_KEPT = ("records.sha256", "reads.bin", "head.bin", "hashes.json", "report.json")
OK_MANIFEST = ("OK manifest: the image's SHA-256 and kernel clock are the manifest's, and it names the commit asked "
               "for, %s" % COMMIT)
CONTROL_DETECTED = "CONTROL-DETECTED both planted manifests refused by name, and the right one accepted"
E3_PREMISE = "== E3C PREMISE %s: EQUAL: every model read the statistics', the model in pieces E3's part key for key"
E3_STATION = ("  %s: EQUAL to E3's committed part, key for key; the card's baseline reads the statistics' at every "
              "read; the card's core equal to the baseline on the first %d trials: True")
E3_JUDGE = ("  E3's own judge on the four card parts: its output EQUAL to docs/studies/e3/run/judge-output.txt, byte "
            "for byte; it returned 0")
E3_SOFTWARE = "  == E3 SOFTWARE: the experiment held at every station"
E3_VERDICT = {"short": "== E3 CARD VERDICT short: PASS",
              "full": "== E3 CARD VERDICT full: PASS, every record of every run the model's, every part E3's key for "
                      "key, E3's judge's output byte for byte"}
E1F_JUDGE = "== E1F JUDGE: every field of the part the software part's; E1F's verdict PASS, the software's"
FAILED_WORDS = ("DIFFERENT", "DIFFERS", "DIFFER:", "OUTSIDE", "NOT the model's", "NOT the software's", "NOT AS IT",
                "NOT RUN", "NOT SEEN", "NOT MADE", "NOT EQUAL", "FAIL")
STALE = "R8-CARD-STALE"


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


def e3_order(form):
    """E3's order-<form>.txt, as the tree's judge reads it: dicts of name, case, blob, epoch."""
    return e3c.read_order(os.path.join(FOLDER, "cases", "e3c"), form)


def e3_rows(form):
    """E3's order-<form>.txt read here, reading no judge: (name, case, blob, epoch) a run."""
    out = [tuple(line.split(" ")) for line in lines("cases/e3c/order-%s.txt" % form)]
    assert out and all(len(r) == 4 for r in out), form
    return out


def e1f_rows(form):
    """E1F's order-<form>.txt read here: (name, case, blob, epoch, learn or load, script) a run."""
    out = [tuple(line.split(" ")) for line in lines("cases/e1f/order-%s.txt" % form)]
    assert out and all(len(r) == 6 and r[4] in ("learn", "load") for r in out), form
    return out


def stations():
    """The full form's stations, in the order's order."""
    out = []
    for name, *_rest in e3_rows("full"):
        if name.split("-")[0] not in out:
            out.append(name.split("-")[0])
    return out


def e3_files():
    return (["e3-short/card-e3-short.json", "e3-full/card-e3.json"]
            + ["cases/e3c/expect/%s.json" % r[0] for form in FORMS for r in e3_rows(form)]
            + ["cases/e3c/expect/s-ordered.json"])


def e1f_files():
    return (["cases/e1f/cases.json"] + ["e1f-%s/card-e1f-%s.json" % (form, form) for form in FORMS]
            + ["cases/e1f/expect/%s.json" % r[0] for form in FORMS for r in e1f_rows(form)]
            + ["cases/e1f/expect/%s.json" % form for form in FORMS])


def passed(log):
    return any(line.startswith("PASS host.run_case") for line in log.splitlines())


def check_day(step, count):
    """A step's log: the image and its manifest named by their SHA-256 and paths; the manifest's check OK and its
    control CONTROL-DETECTED, each refusal by its name; DATA_CLK 100 MHz read from the image; the card HEALTHY before
    and after, the image's UUID loaded after, and before (the first step began on another image); no process holding
    the card's device files at the end; the box's sums of the run folder `count` files; the log's last line its end."""
    day = lines(step + "/day.log")
    assert "%s  %s" % (IMAGE, LINK) in day and "%s  %s" % (MANIFEST, LINK_MANIFEST) in day, step
    assert OK_MANIFEST in day and CONTROL_DETECTED in day, step
    assert [line for line in day if line.startswith("control: ")] == [
        "control: the image with its own manifest: accepted",
        "control: the manifest with its hash changed: MANIFEST-HASH: the image's SHA-256 is %s; the manifest says "
        "0%s" % (IMAGE, IMAGE[1:]),
        "control: the manifest with its clock changed: MANIFEST-CLOCK: the image carries a kernel clock of 100 MHz; "
        "the manifest says 101"], step
    clocks = [re.sub(r"\s+", " ", line.strip()) for line in day]
    assert clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz", step
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, step
    uuids = [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")]
    assert len(uuids) == 2 and uuids[1] == "Xclbin UUID: " + UUID, (step, uuids)
    assert uuids[0] == "Xclbin UUID: " + (EARLIER if step == FIRST_STEP else UUID), (step, uuids)
    at = day.index("processes holding the card's device files:")
    assert day[at + 1] == "SHA256SUMS: %d files" % count, step
    assert re.match(r"^== \d\d:\d\d:\d\d end$", day[-1]), step
    return day


def test_r8_card_record_the_files_are_the_ones_the_card_day_left():
    """Each committed file has the SHA-256 SHA256 gives it, the folder holds no file SHA256 does not name, no file
    holds a CR byte, and none is a `.bin`. It cannot see a file changed with its hash changed in step here, nor
    whether a hash here is the one the file had on the day: the box's sums and the cases' lists, which the tests below
    hold, are that evidence for the files they name."""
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


def test_r8_card_record_the_trees_e3c_judge_says_of_each_run_what_its_committed_output_says():
    """For each form, every run of the committed order, as `e3c.read_order` reads it: its end, by `e3c.run_end` on
    the committed report, "pass" and the judge JSON's; its replay read back, in the report and the JSON, its
    expectation's replay list, the guard intact; the JSON's run ok, with no why and no first difference, IDENTICAL
    with the expectation's records and flags; `e3c.run_line` of it the committed output's line, the run lines in the
    order's order. The short form's control line is the one the committed prediction and the JSON's first difference
    give. Skips by name, R8-CARD-STALE, once the definition has moved past the record's. It cannot see the judge's
    work that needs the records and kept reads (`check_run`'s block and field comparisons, the control's first
    difference): it holds the JSON the judge wrote from them, and the JSON's flags as written."""
    reason = stale_reason(e3_files())
    if reason is not None:
        pytest.skip(reason)
    for form, step, record_name in (("short", "e3-short", "card-e3-short.json"), ("full", "e3-full", "card-e3.json")):
        record = loaded("%s/%s" % (step, record_name))
        printed = []
        for r in e3_order(form):
            name = r["name"]
            exp = loaded("cases/e3c/expect/%s.json" % name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            got = record["runs"][name]
            assert e3c.run_end(report) == got["end"] == "pass", name
            assert report["replay"]["read_back_sha256"] == got["read_back_sha256"] == exp["replay_sha256"], name
            assert report["replay"]["guard_intact"] is True, name
            assert got["ok"] is True and got["why"] == [] and got["first"] is None, name
            assert got["identity"]["identical"] is True and got["identity"]["records"] == exp["records"], name
            assert got["flags"] == exp["flags"], name
            printed.append(e3c.run_line(got))
        out = lines(step + "/compare-output.txt")
        assert [line for line in out if line.startswith("== E3C RUN ")] == printed, \
            "the judge no longer says of %s's runs what its committed output says" % form
        if form == "short":
            pred = loaded("cases/e3c/expect/s-swapped.json")["predicted"]
            assert out[-2] == "== E3C CONTROL s-swapped: SEEN; predicted %s, the card against the ordered model run: " \
                              "%s" % (json.dumps(pred), json.dumps(record["control"]["first"])), out[-2]


def test_r8_card_record_e3s_own_judge_on_the_card_parts_prints_e3s_committed_output_byte_for_byte(tmp_path):
    """The four card parts card-e3.json holds, in the order's station order, handed to the tree's `e3c.judge_output`
    (E3's own `judge_parts`): its output is docs/studies/e3/run/judge-output.txt byte for byte, `e3c.against_output`
    finds no line, and it returns 0; each part as written is docs/studies/e3/run/e3-<S>.json byte for byte, and
    `e3c.differing` finds no key in which it is not E3's committed part. The JSON says each part made, its core the
    baseline's, and its judge record code 0 and equal; the committed output's station lines, judge line and E3's own
    last line are those these give. Skips by name, R8-CARD-STALE, as above. It cannot see that the parts are the
    card's: `card_part` made them from the card's kept reads, which are not committed, so a part is held as the
    judge's JSON carries it."""
    reason = stale_reason(e3_files())
    if reason is not None:
        pytest.skip(reason)
    record = loaded("e3-full/card-e3.json")
    names = stations()
    assert list(record["parts"]) == names == list(record["checks"])
    printed, code = e3c.judge_output([record["parts"][s] for s in names], str(tmp_path))
    with open(e3c.E3_OUTPUT, "rb") as f:
        committed = f.read()
    assert e3c.against_output(printed, committed) is None and printed.encode("utf-8") == committed
    assert code == 0
    out = lines("e3-full/compare-output.txt")
    for s in names:
        with open(os.path.join(str(tmp_path), "e3-%s.json" % s), "rb") as f:
            written = f.read()
        with open(os.path.join(E3_PARTS, "e3-%s.json" % s), "rb") as f:
            assert written == f.read(), "%s: the card's part is not E3's committed part byte for byte" % s
        assert e3c.differing(record["parts"][s], e3c.committed_part(s)) == [], s
        check = record["checks"][s]
        assert check["made"] is True and check["why"] is None and check["core_equals_baseline"] is True, s
        assert out.count(E3_STATION % (s, e3c.E3.CORE_CHECK)) == 1, s
    assert record["judge"] == {"code": 0, "equal": True, "first_difference": None}
    assert out[-3:-1] == [E3_JUDGE, "  " + printed.rstrip("\n").split("\n")[-1]]


def test_r8_card_record_the_trees_e1f_judge_says_of_each_report_what_its_committed_output_says():
    """For each form, every run in the order's (`e1f.X.read_order`), its model `e1f.model_of`'s: its head line, the
    one its records' hash in the box's sums against its expectation's, its report's record count and its log's PASS
    line give; for each learner run, `e1f.X.ops_lines` and `e1f.X.registers_lines`, given the committed report and
    expectation, print that run's lines of the committed output, word for word, each failing nothing; the BLANK line
    next. Every probe tap line's model coefficient is `e1f.coefficients` of the committed named set, the card's the
    same; the set's own hash (`e1f.blob_hash`) is the cases' and the software part's; `e1f.e1f_verdict` of each
    software part is PASS with no reason, and the full form's is docs/studies/e1f/e1f-part.json byte for byte; the
    verdict line is PASS. Skips by name, R8-CARD-STALE, as above. It cannot see what needs the card's records: the
    flags a head line would name, the blank stretch, the probe's solve (its card column is held as printed), the
    reads, the control and E1F's judge on the card's reads."""
    reason = stale_reason(e1f_files())
    if reason is not None:
        pytest.skip(reason)
    cases = os.path.join(FOLDER, "cases", "e1f")
    for form in FORMS:
        step = "e1f-" + form
        box = sums(step + "/records-sha256.txt")
        info = e1f.X.form_info(cases, form)
        order = e1f.X.read_order(cases, form)
        printed = []
        for r in order:
            name = r["name"]
            exp = loaded("cases/e1f/expect/%s.json" % name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            log = data("%s/runs/%s.log" % (step, name)).decode("utf-8")
            assert e1f.model_of(r) == exp["model"], name
            identical = box[name + "/records.bin"] == exp["sha256"]
            ended = report["run"]["records"] == exp["records"] and passed(log)
            assert identical and ended, "%s is not the model's run on the card" % name
            printed.append("== E1F RUN %s: IDENTICAL, %d records" % (name, exp["records"]))
            if r["learn"]:
                op_lines, ops_bad = e1f.X.ops_lines(name, exp, report)
                reg_lines, regs_bad = e1f.X.registers_lines(name, exp, report)
                assert ops_bad is None, ops_bad
                assert regs_bad is None, regs_bad
                printed += ["   " + x for x in op_lines + reg_lines]
        out = lines(step + "/compare-output.txt")
        assert out[:len(printed)] == printed, "the judge no longer says of %s's reports what its output says" % form
        assert out[len(printed)].startswith("== E1F BLANK %s:" % order[0]["name"]), form
        blob = data("cases/e1f/named-%s.blob" % form)
        want = e1f.coefficients(blob)
        taps = [re.match(r"^   tap +(\d+): card (-?\d+), model (-?\d+)$", line) for line in out]
        taps = [t for t in taps if t]
        assert [int(t.group(1)) for t in taps] == list(range(len(want))) == list(range(64)), form
        assert [int(t.group(3)) for t in taps] == want == [int(t.group(2)) for t in taps], form
        software = loaded("cases/e1f/software-%s.json" % form)
        assert e1f.blob_hash(blob) == info["named_sha256"] == software["blob_sha256"], form
        assert e1f.e1f_verdict(software) == ("PASS", []), form
        assert out[-1] == "== E1F CARD VERDICT %s: PASS" % form
    with open(E1F_PART, "rb") as f:
        assert data("cases/e1f/software-full.json") == f.read(), "the full form's software part is not E1F's record"


def test_r8_card_record_the_models_side_is_what_was_hashed_before_the_card():
    """Reads no definition and no judge. Each committed file under cases/ has the SHA-256 that its cases folder's
    list, made from f209bd0 before the card ran, gives it; the expectations committed are each run's of both orders,
    with s-ordered for E3 and the two premises for E1F, and nothing else is. It cannot see that the lists are the
    ones made before the card: their hashes are held only by SHA256, as the ledger gave them (680dead7...,
    d77f0c9f...), and the cases' files that are not committed only by those lists."""
    for kind in ("e3c", "e1f"):
        names = listed("cases/%s.sha256" % kind)
        mine = [n for n in SHA256 if n.startswith("cases/%s/" % kind)]
        assert mine, kind
        for name in mine:
            assert names.get(name[len("cases/%s/" % kind):]) == SHA256[name], "%s is not what was hashed" % name
    e3 = [r[0] for form in FORMS for r in e3_rows(form)] + ["s-ordered"]
    assert sorted("cases/e3c/expect/%s.json" % r for r in e3) == \
        sorted(n for n in SHA256 if n.startswith("cases/e3c/expect/"))
    e1 = [r[0] for form in FORMS for r in e1f_rows(form)] + list(FORMS)
    assert sorted("cases/e1f/expect/%s.json" % r for r in e1) == \
        sorted(n for n in SHA256 if n.startswith("cases/e1f/expect/"))


def test_r8_card_record_e3s_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. For each form: the box's sums name each run's kept files and log, the short
    form's records and traces, the six xbutil reports and the manifest's two files, and nothing else; the committed
    reports, logs, records.sha256 and manifest files are the bytes the sums name; each records.sha256 is one line
    naming records.bin with the expectation's hash, the model's, and where records.bin came back the sums give it the
    same; the sums' hashes of the kept reads and head are the expectation's; each expectation is its order row's run
    and each report has every record of its frames, its replay's `late` 0 and its guard intact (added at the closing
    verifier VCLOSE8's point: the documents claim `rpl_late` 0 in all 35 runs). The step's log (check_day, and each run's start line, run_piece
    and keep exit 0, PASS line and KEEP line IDENTICAL with its reads and head kept); the manifest files' lines in it;
    the judge JSON PASS; the printed output line for line: the full form's premises EQUAL, run lines IDENTICAL,
    stations EQUAL to E3's committed part, E3's judge's output byte for byte and its PASS line; the short form's
    control SEEN at the expectation's predicted record, field and both values, s-swapped's records its own and not
    s-ordered's; no line of a failure. It cannot see each run's 100 block hashes or its flags (hashes.json, left out),
    the premise's files (not committed), the times, power and temperatures of the log, nor the image beyond its
    SHA-256."""
    for form, step, record_name in (("short", "e3-short", "card-e3-short.json"), ("full", "e3-full", "card-e3.json")):
        rows = e3_rows(form)
        names = [r[0] for r in rows]
        box = sums(step + "/records-sha256.txt")
        kept = E3_KEPT + (("records.bin", "trace.json") if form == "short" else ())
        assert sorted(box) == sorted(["%s/%s" % (n, k) for n in names for k in kept] + [n + ".log" for n in names]
                                     + XBUTIL + MANIFEST_FILES), form
        day = check_day(step, len(box))
        for name in MANIFEST_FILES:
            assert digest("%s/%s" % (step, name)) == box[name], name
            assert all(line in day for line in lines("%s/%s" % (step, name))), name
        record = loaded("%s/%s" % (step, record_name))
        assert record["form"] == form and record["verdict"] == "PASS", step
        assert list(record["runs"]) == names, step
        for name, case, blob, epoch in rows:
            exp = loaded("cases/e3c/expect/%s.json" % name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            assert digest("%s/runs/%s/report.json" % (step, name)) == box[name + "/report.json"], name
            assert digest("%s/runs/%s.log" % (step, name)) == box[name + ".log"], name
            assert digest("%s/runs/%s/records.sha256" % (step, name)) == box[name + "/records.sha256"], name
            assert data("%s/runs/%s/records.sha256" % (step, name)) == \
                ("%s  records.bin\n" % exp["sha256"]).encode("ascii"), "%s: not the model's records" % name
            if form == "short":
                assert box[name + "/records.bin"] == exp["sha256"], name
            assert box[name + "/reads.bin"] == exp["reads_sha256"] and box[name + "/head.bin"] == exp["head_sha256"], \
                "%s: its kept reads or head are not the model's" % name
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"]) == (name, case, blob, int(epoch)), name
            assert report["records"] == report["run"]["records"] == exp["records"] == exp["frames"], name
            assert report["replay"]["late"] == 0 and report["replay"]["guard_intact"] is True, \
                "%s: the replay late or its guard not intact" % name
            run_log = lines("%s/runs/%s.log" % (step, name))
            assert len(run_log) == 1 and run_log[0].startswith("PASS host.run_case: %d records of %d frames "
                                                               % (exp["frames"], exp["frames"])), name
            at = [i for i, line in enumerate(day) if re.match(r"^== \d\d:\d\d:\d\d %s: " % re.escape(name), line)]
            assert len(at) == 1, name
            assert re.match(r"^== \d\d:\d\d:\d\d %s: %s, %d frames, blob %s, epoch %d, replay \S+/%s/replay\.json$"
                            % (re.escape(name), re.escape(case), exp["frames"], re.escape(blob), int(epoch),
                               re.escape(case)), day[at[0]]), day[at[0]]
            assert day[at[0] + 1:at[0] + 5] == [
                "%s run_piece exit 0" % name, run_log[0],
                "KEEP %s: IDENTICAL, %d records, every block the model's; %d reads and 64 head records kept"
                % (name, exp["records"], exp["frames"] // 64),
                "%s keep exit 0; records.bin %d bytes for %d records of 21" % (name, 21 * exp["records"],
                                                                                exp["records"])], name
        out = lines(step + "/compare-output.txt")
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], step
        assert out[-1] == E3_VERDICT[form], step
        run_lines = ["== E3C RUN %s: IDENTICAL, %d records, every kept record the model's, its replay read back "
                     "blocks.json's" % (n, loaded("cases/e3c/expect/%s.json" % n)["records"]) for n in names]
        if form == "short":
            assert out[0] == "E3 on the card, the short form: profile s16x1"
            assert out[1:4] == run_lines and len(out) == 6, out
            pred = loaded("cases/e3c/expect/s-swapped.json")["predicted"]
            m = re.match(r"^== E3C CONTROL s-swapped: SEEN; predicted (\{.*\}), the card against the ordered model "
                         r"run: (\{.*\})$", out[4])
            assert m and json.loads(m.group(1)) == pred, out[4]
            assert json.loads(m.group(2)) == {"record": pred["record"], "field": pred["field"],
                                              "card": pred["swapped"], "model": pred["ordered"]}, out[4]
            assert pred["swapped"] != pred["ordered"] and record["control"]["seen"] is True
            assert box["s-swapped/records.bin"] != loaded("cases/e3c/expect/s-ordered.json")["sha256"]
        else:
            names_of = stations()
            assert out[0] == "E3 on the card: profile s16x1; stations %s" % ", ".join(names_of)
            assert out[1] == "  bit identity, run by run (the model's authority), and each station's part from the " \
                             "card's own reads:"
            want = []
            for s in names_of:
                want.append(E3_PREMISE % s)
                want += [line for n, line in zip(names, run_lines) if n.startswith(s + "-")]
                assert len(want) % 10 == 9, s
                want.append(E3_STATION % (s, 256))
            assert out[2:-3] == want, step
            assert out[-3:-1] == [E3_JUDGE, E3_SOFTWARE], step
            assert record["judge"] == {"code": 0, "equal": True, "first_difference": None}


def test_r8_card_record_e1fs_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. For each form: the order's runs are the committed cases.json's and the
    form's premise EQUAL; the box's sums name each run's records, report and log, each
    learner run's trace, the six xbutil reports and the two planted manifests, and nothing else; the committed reports
    and logs are the bytes the sums name; each run's records hash is its expectation's, the model's; the step's log
    (check_day, and each run's start line, run_piece exit 0, PASS line and IDENTICAL by that hash); each expectation
    its order row's run; each report every record; each learner run's two operations the expectation's script and
    the committed script file's, each outcome the model's, the log's "2 learner operation(s), 0 refused by name";
    the judge JSON each run IDENTICAL by that hash, ended, no failure, PASS. The printed output: 20 of 20 registers
    for each learner run; the BLANK line to the commit's record less one; the probe line at the cases' probe records,
    rank 64, all 64 taps, and 64 tap lines each the card's coefficient the model's; each model's reads the premise's
    count, at the cases' epochs; the short form's control SEEN at the cases' predicted record and field with two
    values that differ, s-moved's records not s-learner's; E1F's judge line and the PASS verdict last; no line of a
    failure. It cannot see the records themselves, the control's two values against the model's runs (the kept
    records are not committed), the tap values against any set (the judge test above holds the model column), the
    times, power and temperatures of the log, nor the image beyond its SHA-256."""
    cases = loaded("cases/e1f/cases.json")
    for form in FORMS:
        step = "e1f-" + form
        info = cases["forms"][form]
        rows = e1f_rows(form)
        names = [r[0] for r in rows]
        learn = [r[0] for r in rows if r[4] == "learn"]
        assert names == info["runs"], form
        box = sums(step + "/records-sha256.txt")
        assert sorted(box) == sorted([n + "/records.bin" for n in names] + [n + "/report.json" for n in names]
                                     + [n + ".log" for n in names] + [n + "/trace.json" for n in learn]
                                     + XBUTIL + PLANTED), form
        day = check_day(step, len(box))
        record = loaded("%s/card-e1f-%s.json" % (step, form))
        assert record["form"] == form and record["verdict"] == "PASS" and record["failed"] == [], step
        assert list(record["runs"]) == names, step
        premise = loaded("cases/e1f/expect/%s.json" % form)
        assert premise["form"] == form and premise["premise"] == "EQUAL", form
        for name, case, blob, epoch, kind, script in rows:
            exp = loaded("cases/e1f/expect/%s.json" % name)
            report = loaded("%s/runs/%s/report.json" % (step, name))
            assert digest("%s/runs/%s/report.json" % (step, name)) == box[name + "/report.json"], name
            assert digest("%s/runs/%s.log" % (step, name)) == box[name + ".log"], name
            assert box[name + "/records.bin"] == exp["sha256"], "%s: not the model's records" % name
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"], exp["learn"]) == \
                (name, case, blob, int(epoch), kind == "learn"), name
            assert report["run"]["records"] == report["run"]["frames"] == exp["records"] == exp["frames"], name
            assert record["runs"][name] == {"identical": True, "first": None, "ended": True, "sha256": exp["sha256"]}
            run_log = lines("%s/runs/%s.log" % (step, name))
            assert len(run_log) == 1 and run_log[0].startswith("PASS host.run_case: %d records of %d frames "
                                                               % (exp["frames"], exp["frames"])), name
            at = [i for i, line in enumerate(day) if re.match(r"^== \d\d:\d\d:\d\d %s: " % re.escape(name), line)]
            assert len(at) == 1, name
            head = r"^== \d\d:\d\d:\d\d %s: %s, %d frames, seed \d+, blob %s, epoch %d" % (
                re.escape(name), re.escape(case), exp["frames"], re.escape(blob), int(epoch))
            if kind == "learn":
                head += r", --learn \S+/%s --count-bits 32 --update-frames 256" % re.escape(script)
            assert re.match(head + "$", day[at[0]]), day[at[0]]
            assert day[at[0] + 1:at[0] + 4] == ["%s run_piece exit 0" % name, run_log[0],
                                                "%s IDENTICAL by its SHA-256 %s" % (name, exp["sha256"])], name
            if kind == "learn":
                assert run_log[0].endswith("; 2 learner operation(s), 0 refused by name"), name
                ops = report["learner"]["ops"]
                assert len(ops) == len(exp["script"]) == 2, name
                assert [(o["op"], o["arg"], o["after"]) for o in ops] == \
                    [(o["op"], o["arg"], o["after"]) for o in exp["script"]] == \
                    [(o["op"], o["arg"], o["after"]) for o in loaded("cases/e1f/" + script)], name
                assert [o["outcome"] for o in ops] == exp["outcomes"], name
        out = lines(step + "/compare-output.txt")
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], step
        assert out[-2:] == [E1F_JUDGE, "== E1F CARD VERDICT %s: PASS" % form], step
        assert [line for line in out if "registers at the end" in line] == \
            ["   %s registers at the end: 20 of 20 the model's" % n for n in learn], step
        blank = [i for i, line in enumerate(out) if line.startswith("== E1F BLANK ")]
        assert len(blank) == 1, step
        b = blank[0]
        assert out[b] == "== E1F BLANK %s: records 0 to %d each epoch 0, flags 0, score 0: the blank set's" % (
            names[0], info["plan"]["commit"] - 1), out[b]
        first, count = info["probe"]
        assert out[b + 1] == ("== E1F PROBE %s: records %d to %d: the windows rank 64; the set solved from the card's "
                              "own score words is the model's named set at all 64 taps; it gives the card's score at "
                              "all %d records" % (names[0], first, first + count - 1, count)), out[b + 1]
        taps = [re.match(r"^   tap +(\d+): card (-?\d+), model (-?\d+)$", line) for line in out[b + 2:b + 66]]
        assert all(taps) and [int(t.group(1)) for t in taps] == list(range(64)), step
        assert all(t.group(2) == t.group(3) for t in taps), step
        assert out[b + 66:b + 68] == ["== E1F READS %s: %d reads, each the continuous stream's, epoch %d, flags 0"
                                      % (model, premise["reads"][model], info["named_epoch"] if model == "named" else 0)
                                      for model in ("named", "matched")], step
        control = out[b + 68:-2]
        if form == "short":
            pred = info["moved"]["predicted"]
            assert len(control) == 1, control
            m = re.match(r"^== E1F CONTROL s-moved: SEEN: different from s-learner's model first at record (\d+), "
                         r"(\w+), (-?\d+) where s-learner's is (-?\d+), as predicted$", control[0])
            assert m and int(m.group(1)) == pred["record"] and m.group(2) == pred["field"], control[0]
            assert m.group(3) != m.group(4), control[0]
            assert box["s-moved/records.bin"] != box["s-learner/records.bin"]
        else:
            assert control == [] and info["moved"] is None, control


def test_r8_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch,
                                                                                                tmp_path):
    """The control of the three skips above. The definition's hash is taken over its bytes, so one comment line
    changed is another definition. Under that hash each judge's test, called as it is, must skip by the name
    R8-CARD-STALE, naming both hashes. It cannot see a skip that a definition with the same hash would need, nor
    the three tests' behaviour under a definition that is truly another: the hash alone is changed."""
    with open(os.path.join(ROOT, "spec", "undertone.toml"), "rb") as f:
        raw = f.read().replace(b"\r\n", b"\n")
    rows = raw.split(b"\n")
    at = next(i for i, row in enumerate(rows) if row.startswith(b"#"))
    rows[at] = rows[at] + b" (a comment changed by this test's control)"
    other = hashlib.sha256(b"\n".join(rows)).hexdigest()
    real = C.SPEC_SHA256
    assert hashlib.sha256(raw).hexdigest() == real, "the hash is not taken as this control takes it"
    assert other != real
    monkeypatch.setattr(C, "SPEC_SHA256", other)
    for test, args in (
            (test_r8_card_record_the_trees_e3c_judge_says_of_each_run_what_its_committed_output_says, ()),
            (test_r8_card_record_e3s_own_judge_on_the_card_parts_prints_e3s_committed_output_byte_for_byte,
             (tmp_path,)),
            (test_r8_card_record_the_trees_e1f_judge_says_of_each_report_what_its_committed_output_says, ())):
        with pytest.raises(pytest.skip.Exception) as skipped:
            test(*args)
        reason = str(skipped.value)
        # Round 10: the reason names the definition its record file holds. While the record is current that is the
        # tree's; once the definition has moved past it, it is the record's own, so it is read from the file named.
        named = reason[len(STALE) + 2:].split(" names the definition ")[0]
        recorded = str(loaded(named).get("spec_sha256"))[:12]
        assert reason.startswith(STALE + ":") and other[:12] in reason and recorded in reason, reason
        print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
