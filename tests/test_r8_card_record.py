"""Round 8's card day, its committed records, held: the committed files are still those each day left, the tree's
judges say of the record made under the tree's definition what its committed outputs say, and each record says what
its own outputs say.

Two records, each of one card day of four steps, one after another on the box, each copied back to the desktop and
judged there:
  - C1: stage E3's short form, 3 runs on recorded noise replayed from the card's HBM (`hw/e3c/e3c.py compare
    --form short`);
  - C2: E3's full form, 32 runs, four stations of four pieces, each piece under the learned set and the matched
    filter (`--form full`);
  - C3: stage E1 with the fabric's learner, E1F's short form, 3 runs (`hw/e1f/e1f.py compare --form short`);
  - C4: E1F's full form, 8 runs (`--form full`).
The first card day was the lead's, on 2026-12-03, 08:15:05 to 08:31:08 on the box's U50 (docs/studies/CARD-r8.md),
from r8's host tree as exported at f209bd0, on one image: l-r8a, the full link of 174246a, the split floorplan by
default, DATA_CLK 100 MHz, under round 8's definition (7f0620d6...). C3 and C4 began while C2's judge ran. Its record is
under docs/studies/r8-card/. Round 10 made the day again, the lead's, on 2026-12-15 (docs/studies/CARD-v11.md, its
D6): C1 08:51:58 to 08:52:04, C2 08:52:22 to 09:03:31, C3 09:06:34 to 09:06:50, C4 09:07:17 to 09:10:07 by the box's
logs, each step started once the one before was copied back, CHECKED, judged and removed, from the host tree at
4f2a80f, on v1.1's image img-v11a, the s16x1 link of d12f8e5, the split floorplan, DATA_CLK 100 MHz, under the tree's
definition (2f704b5f...). E3's recordings were replayed from the round's copy of them, the same files the first day
used (the cases' list of recordings). Its record is under docs/studies/r10-records/r8/, in the first's layout, file
for file. The first record is held by its files' hashes and by the agreement of its record and its outputs; the
tree's judges do not judge it under another definition. Round 10's is the record judged. Every records hash the box
took on round 10's day, and every hash of E3's kept reads and heads, is the one it took on the first's (read from the
two days' sums, not held here: each test below holds a day's hashes to that day's own expectations).
The gate cannot run either day again: it needs the card, and the runs' records are not committed. What a reader has
is, for each day, under its folder (docs/studies/r8-card/ for the first, docs/studies/r10-records/r8/ for round 10's):
  - cases/: the model's side, made on the desktop and hashed before the card ran, the first's from an export of
    f209bd0 (the round's ledger, 2026-12-02 14:34 and 14:36), round 10's at 4f2a80f (the round's ledger, 2026-12-14
    16:15, the cases made and packed): each cases folder's list of SHA-256 as made then (e3c.sha256, e1f.sha256), and
    the files of it the judges' lines and this file read: E3's two run orders and each run's expectation, s-ordered's
    among them (the short form's control is held against it); E1F's two run orders, each run's expectation and each
    form's premise, cases.json, the three scripts, the two named sets, and E1F's two software parts, which E1F's judge
    holds the card's part to. Each JSON of round 10's cases differs from the first's in its definition's hash alone;
    the orders, the scripts and the named sets are the same bytes. Round 10's e3c.sha256 names 76 files the first's
    does not, the model's kept reads, heads and short-form records under expect/ (each run's .reads and .head, and
    s-*.records); it names every file the first's names;
  - e3-short/, e3-full/, e1f-short/, e1f-full/: what the judge printed (compare-output.txt) and wrote
    (card-e3-short.json, card-e3.json, card-e1f-short.json, card-e1f-full.json); the box's SHA256SUMS of the run folder
    (records-sha256.txt); each run's report.json and log, and for E3 the box's records.sha256, its hash of the run's
    records before the box removed them; for E3, the image's manifest check and its control as the box wrote them;
    the box's log of the step (day.log).
The first's full forms' printed outputs are the day's own, `card/logs/compare-e3c-full.log` and `compare-e1f-full.log`
in the round's folder, whose CRLF line ends are made LF here. Its short forms' were not kept on the day: they are the
judges run again on 2026-12-03, 18:48:54 to 18:49:23, in that export, on the copied-back folders and the cases the day
used, each a redirect whose bytes are the run's with each line end made a line feed. Each JSON a judge wrote again was
the day's, byte for byte. Round 10's printed outputs are all the day's own: what the judges printed on the desktop on
2026-12-15 from a clean worktree at 4f2a80f (Data/worktrees/card10-4f2a80f), C1's 08:52:13 to 08:52:14, C2's 09:03:58
to 09:06:23, C3's 09:07:04 to 09:07:10, C4's 09:11:39 to 09:12:59 (the round's ledger, 2026-12-15 09:14), each after
its copy back was CHECKED against the box's sums, with each CR LF made LF. Those judges are the tree's: `git diff
--name-only 4f2a80f 1ae3248` touches no file under hw/, host/, model/, learn/, spec/, stats/, tools/ or verify/. E3's
two printed outputs are the first's byte for byte; E1F's differ from the first's only in each learner operation's
bracket and margin, which are the card's timing.
Round 10's record differs from the first's in what the box's manifest check had grown since round 8: the check names
the image's profile (s16x1, the packaging's and the link's), and its control plants four manifests, not two (the
hash, the clock, the profile and the HDL parameters, `hw/manifest.py`), so E1F's sums name four planted manifests,
and each step's log the five control lines; and every step of round 10's found img-v11a loaded before it (D1's first
run loaded it at 08:00), where the first's C1 began on another image.
Left out, with no hash here: every records.bin (E3's short form's three and E1F's eleven came back; the box removed
E3's full form's 32 after hashing them); every kept read and head of E3's (reads.bin, head.bin) and the box's
hashes.json, whose block hashes and flags they hold; every trace.json; each step's six xbutil reports, which the box's
sums name and whose lines that matter the step's log holds; the planted manifests of the manifest's control; every
`.bin`, `.reads`, `.head`, `.records`, piece and schedule of the cases, their noise tables and other blobs, E1F's
stream files, and E3's cases.json, replay lists, stations' files, list of recordings, training and premise files; and
the four card parts E3's judge read, judge/e3-<S>.json, which are card-e3.json's parts
written by `e3c.write_json`, and which the test below writes again and holds to E3's committed parts byte for byte.

So this file holds, test by test:
  - the files, for each record: each file has the SHA-256 it had when it was put in the tree; the folder holds nothing
    else; no file holds a CR byte; no file is a `.bin`;
  - the first record names an earlier definition than round 10's, and is stale by name under the tree's: why the
    judges read round 10's;
  - the three judges' tests below read round 10's record alone. They read the first until round 10, and skipped by
    the name below from round 10's definition (4c21eeb) until round 10's record;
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
  - the model's side, for each record, reading no definition and no judge: each committed file under cases/ has the
    SHA-256 its cases folder's list, made before the card ran, gives it; the expectations committed are each run's of
    both orders, with s-ordered for E3 and the two premises for E1F, and nothing else;
  - E3's record and printed outputs agree, for each record, reading no definition and no judge. For each form: the
    box's sums name each run's kept files, log and (short form) records and trace, the six xbutil reports and the
    manifest's two files, and nothing else; the committed reports, logs, records.sha256 and manifest files are the
    bytes the sums name; each records.sha256 is one line naming records.bin, its hash the expectation's, the model's
    (and the sums' hash of records.bin the same, where it came back); the sums' hashes of the kept reads and head are
    the expectation's; each expectation is its order row's run; each report has every record of its frames; the
    step's log names the day's image and its manifest by their SHA-256, the manifest's check OK and its control's
    lines and CONTROL-DETECTED, each as that day's check printed it and as the two manifest files say, DATA_CLK 100
    MHz read from the image, the card HEALTHY before and after with the image's UUID loaded after, and before every
    step but the first's C1, which began on another image, each run's start line with its order row's case, blob
    and epoch, its run_piece and keep exit 0, its log's PASS line and its KEEP line IDENTICAL with every record and
    its reads and head kept, and no process holding the card's device files at the end; the judge JSON says PASS;
    the printed output is, line for line, the premise EQUAL, IDENTICAL run lines and each station EQUAL to E3's
    committed part for the full form, with E3's judge's output byte for byte and its PASS line; the short form's
    control SEEN at the expectation's predicted record, field and both values, the card's s-swapped records its own
    expectation's and not s-ordered's; no line of a failure;
  - E1F's record and printed outputs agree, for each record, reading no definition and no judge. For each form: the
    order's runs are the committed cases.json's, and the form's premise EQUAL; the box's sums name each run's records,
    report and log, each learner run's trace, the six xbutil reports and the day's planted manifests (two on the
    first's, four on round 10's), and nothing else; the committed reports and logs are the bytes the sums name; each
    run's records hash is its expectation's, the model's; the step's log names the image as above, and each run's
    start line, its run_piece exit 0, its log's PASS line and its records IDENTICAL by that hash; each expectation is
    its order row's run; each report has every record; each learner run's two operations are the expectation's
    script and the committed script file's, each outcome the model's, none refused; the judge JSON says each run
    IDENTICAL by that hash, ended, with no failure; the printed output's registers lines say 20 of 20 for each learner
    run; the BLANK line runs to the commit's record less one; the probe line names the cases' probe records, rank 64
    and all 64 taps, and each of its 64 tap lines has the card's coefficient the model's; each model's reads are as
    many as the premise's, at the cases' epochs; the short form's control is SEEN at the cases' predicted record and
    field, with two values that differ, the card's s-moved records not s-learner's; E1F's judge line and the PASS
    verdict close it; no line of a failure;
  - the control: one comment line of the definition changed makes each of the three judges' tests skip by that
    name, naming the other hash.

This file is the record's and is NOT named test_p0_*.

What it cannot see:
  - whether a record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The rounds' ledgers, the box's logs and the box's sums are the evidence of the records;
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
  - that the first's short forms' outputs are the day's text: they were printed again, and are held to the day by
    their JSON written again byte for byte and by the verdict and control lines the ledger quotes. The judges are
    deterministic on these files (BELIEVED);
  - what is held only by a file's hash: each report's queue peak and least slack; the steps' times; the card's power
    and temperatures; the box's free space. The bookings are not held at all;
  - each image itself: the day logs name it by its SHA-256 and its manifest by theirs. The manifests and the routed
    timing summaries are in the rounds' folders, not here;
  - docs/studies/CARD-r8.md and CARD-v11.md themselves: no test reads the studies, so a figure miscopied there from a
    record is seen only by reading the two side by side;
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
FIRST = "r8-card"          # round 8's card day, 2026-12-03, round 8's definition, the image l-r8a
AGAIN = "r10-records/r8"   # round 10's, 2026-12-15, the tree's definition, v1.1's image img-v11a: the record judged
RECORDS = (FIRST, AGAIN)
E1F_PART = os.path.join(ROOT, "docs", "studies", "e1f", "e1f-part.json")
E3_PARTS = os.path.join(ROOT, "docs", "studies", "e3", "run")
# The first's: `sha256sum` of the committed files, taken when they were put in the tree, 2026-12-03. The two lists
# under cases/ are the ones the round's ledger names before the card ran (2026-12-02 14:36): 680dead7... and
# d77f0c9f...
SHA256_FIRST = {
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
# Round 10's: `sha256sum` of each file's bytes as put in the tree, 2026-12-15. Its two lists under cases/ are the ones
# made at 4f2a80f before the card ran, beside the cases in the round's folder (card/v11-4f2a80f/): 4946bd8c... and
# cbc545fa...
SHA256_AGAIN = {
    "cases/e1f.sha256": "cbc545fa312b64c6dddb9e116804fc065dc3484aa6faff653ac67c37d3357bfa",
    "cases/e1f/cases.json": "21ea70dc86aa180b6b5244f8395eb41d1a32016e4dcdd472cf430fe9cede8285",
    "cases/e1f/expect/f-learner-p0.json": "daafd40196bee2c65e7922248bf1e36020adc95755b59d0622449528ae92d745",
    "cases/e1f/expect/f-learner-p1.json": "815959d3f84d78ec6e17af3286306f67ef2ae5ac6e7c3b15fedf96cf24e5fd8c",
    "cases/e1f/expect/f-learner-p2.json": "740e755857e294af353e53786d45884f8a1bf3a180647921d76e6701a3bfb29c",
    "cases/e1f/expect/f-learner-p3.json": "efcb1c1bd483b5a8745b26987dffee89c5df50bb11abb4cff5fa10eb6ba8cd39",
    "cases/e1f/expect/f-matched-p0.json": "7bf033e40bb326862fffa2ada4862152234b402c264883b14f418d2e5913df2f",
    "cases/e1f/expect/f-matched-p1.json": "8f5f3c0d53385fc08946a827794f8ed96e5cd463a3eea9fa070a56dde9ee74d7",
    "cases/e1f/expect/f-matched-p2.json": "95f7fcb92bddb4caf0b99829ccbedf169587d10ef7ed1f5a2ca822e1ab4f4060",
    "cases/e1f/expect/f-matched-p3.json": "ac7e69fcd018b991825078087c842fdbd46784844fac6a10904db3a280993dae",
    "cases/e1f/expect/full.json": "6cded6131f76faecfe0390800a8ecf69b7fa2337cca3be17cd687e664ea4d236",
    "cases/e1f/expect/s-learner.json": "b6bc5fa4cf3bc39e1f8b20f3da3520c47fa35f9962651d68fa9d12ec2b292ef4",
    "cases/e1f/expect/s-matched.json": "defc5f65633ff8a9e0ea873a1863d311bb287c2743a674e9bdc2f1d8a71a5512",
    "cases/e1f/expect/s-moved.json": "6b72f8457e11b696421607e2747ec81afbc635b2f2d63b9e7f0f2141e9b8b610",
    "cases/e1f/expect/short.json": "0d919920e55f8917ab037d3cf0f8bacbf60a7f08901ec27a477c639875063a76",
    "cases/e1f/named-full.blob": "4c8da6e88e2ded85113d9400da2213da9de48f345e7def26c0e6d42814debf91",
    "cases/e1f/named-short.blob": "54ce70059f1d41546e85dd15ea25b2f0f9e68f3e8116bed08e867985a8da8e04",
    "cases/e1f/order-full.txt": "f82c5ec8c2281c6697e98f56f5a0518cab5e5267b1c0913de34011de1f522c80",
    "cases/e1f/order-short.txt": "2a096cd2194dbbf70a04e16d25187c6a5f67003620d1680ac82b940608930c56",
    "cases/e1f/script-full.json": "af6985a8bc5ad8007718ee3f9ba8b2e8d09de1a0de1b10d1e2797efca38d32af",
    "cases/e1f/script-short-moved.json": "b6f19104dd7d15a0c06dd83c7223cde9d7ec6707ab1bdb17a00863ecd559cf1f",
    "cases/e1f/script-short.json": "cec0f66554aeceb84e1cc4f23662099f828c0a7206c924334a5aabf44c2b46b7",
    "cases/e1f/software-full.json": "198c0060ec2a209066ec0aec53abf41b3c4ecf29e4f3e20087cc681565c12c5a",
    "cases/e1f/software-short.json": "dd91346d71477836a779b03615a3c0d17c476b79945ecb151c940df3e2674b40",
    "cases/e3c.sha256": "4946bd8cd25f06052bfd1593255872dbc1a554f0285df8a6fad01a038961a281",
    "cases/e3c/expect/CDM-p0-learned.json": "a3740841c41843977e0e744961cf67daed900cbc914b9a2cbc540a8445271ec0",
    "cases/e3c/expect/CDM-p0-matched.json": "033254420212ef35f46a534051adf8a6afb9676964ea01184b316025b72466a3",
    "cases/e3c/expect/CDM-p1-learned.json": "dd7fa16be9f61772eab1ded6c0fcd6f780544dd488dcadd9bdfe754bc3409b99",
    "cases/e3c/expect/CDM-p1-matched.json": "29048144518e122faa3dc1988f5dfa21992e457d3bb0f21c814e630dde380f0d",
    "cases/e3c/expect/CDM-p2-learned.json": "98185397ae0faf6bfbe6b7b71546109c49095b8a3d6725626e594e75b7f93bab",
    "cases/e3c/expect/CDM-p2-matched.json": "943876946076fb401232371a0dcecdf4b54e155f4cbb4bfea2c7dea40bca3012",
    "cases/e3c/expect/CDM-p3-learned.json": "44c62ea3fee3b18fa64b6010a5dda066cbe8b896a162cb0042b665333ff2c10d",
    "cases/e3c/expect/CDM-p3-matched.json": "8ed2e310753c4a66e238dba164f8adb88554312f9f27aa92f23c0c1599f8e39b",
    "cases/e3c/expect/HDH-p0-learned.json": "6b03fbfbc281f906e5fc1232a7f07084707cc1e2f41741c6ee7417fff2fcdcc7",
    "cases/e3c/expect/HDH-p0-matched.json": "3513c9c3bffc0929c9300e653ccfc04703874954dc8f07057298a179d43e82c9",
    "cases/e3c/expect/HDH-p1-learned.json": "98b939cc27756ec1087023ea702491c749c5fd5abc899bdc30ceb2e59b57e3b2",
    "cases/e3c/expect/HDH-p1-matched.json": "6d25b70a3cbe9372b0b8a65b054915a6e2c78fd822f4c7d46762fdd6b5df2d02",
    "cases/e3c/expect/HDH-p2-learned.json": "1a711ac3ca164648752fb76cfe83d7ff82a57fc7b3ebaa10de23c10abbfe68cc",
    "cases/e3c/expect/HDH-p2-matched.json": "1abeec9c968ba99bbb59a5ab694ef0a5f0d5e74145b6b811f269d61dba1d788b",
    "cases/e3c/expect/HDH-p3-learned.json": "4c8d0f7e51efc54a4c6c0a32df70bfd6aba401f4622f12ec6d3ed76ec7544163",
    "cases/e3c/expect/HDH-p3-matched.json": "821997f096d2c44a26e0f18713cede05c971943371f7d2f529f23b336ccef2da",
    "cases/e3c/expect/MPP-p0-learned.json": "92f3cb94625abf022000bf0b7cf700a00feb20ac8f74b75b35ccd29cd241f376",
    "cases/e3c/expect/MPP-p0-matched.json": "53e72fee84bf9d022c1432b9af6658cd8d6777d47b1002e3c7012e2cb9cb9879",
    "cases/e3c/expect/MPP-p1-learned.json": "ccc82c0bf63e7a5d974447a9cce5936568e2dcbb55bf28267a64489649d4f204",
    "cases/e3c/expect/MPP-p1-matched.json": "36a820e456e1a9fd27ed150a23aec418e911b3ed80785aa892c7b82fc83120bf",
    "cases/e3c/expect/MPP-p2-learned.json": "ab4abbef48a08e70e20a986cf53bc98a369344ded6b1539104295c5850d9f062",
    "cases/e3c/expect/MPP-p2-matched.json": "8a154614b13c86dd6d1a2d8d811377194454a00a48ef9989e51fcff2ec806e17",
    "cases/e3c/expect/MPP-p3-learned.json": "996552a919289262d8e5a420c9ef848bb6857e124c9ff29d7737c8f6212f79d8",
    "cases/e3c/expect/MPP-p3-matched.json": "7bf7a1ebb5d349fedbbe85a5058a75b843db87c544d7ee63403cc565692a36dc",
    "cases/e3c/expect/SRN-p0-learned.json": "6ec072818cf4a392f5226a82db40974f90f6247895e98dc84b696e7bbfcec020",
    "cases/e3c/expect/SRN-p0-matched.json": "54952376ec916ca7049c6d80351091b4940135985028353ba2467f00c9e97e1b",
    "cases/e3c/expect/SRN-p1-learned.json": "a0cf286a876214c1d3b704d15d70e0c9582be2d9c04f665bfae4f510a9dc27ac",
    "cases/e3c/expect/SRN-p1-matched.json": "d5f6c85f5042224e12127f91e967f81806c934e7dce03e776c492aa0d8fd3da8",
    "cases/e3c/expect/SRN-p2-learned.json": "6b7489095ba63336413a1c469fb07bbb712cf14b902a292ca74d99e5462e22d6",
    "cases/e3c/expect/SRN-p2-matched.json": "9791ed8f920a83765c68a7f4c8e2d7568bc34663abb91c02f3a395367b8c0b56",
    "cases/e3c/expect/SRN-p3-learned.json": "510bb44769bb886ebcd059e177b687224924435bd3aeeb368eee11471d1155e6",
    "cases/e3c/expect/SRN-p3-matched.json": "2614d3a26c8960b5be31fd210ce07aa68b4f27a49a40ddd4276f9fb1aa04dc15",
    "cases/e3c/expect/s-learned.json": "8a74af918aed69000354f958670260e604f91640be7c4d6062e3c34c23ea8a1d",
    "cases/e3c/expect/s-matched.json": "861c7285263d79255af75411e54c06795b11861daff17ffd7d382ccdaa8e7789",
    "cases/e3c/expect/s-ordered.json": "02913e168686d8ff7222a439eb7855ba020841a89dfa8acb1384545068983ed3",
    "cases/e3c/expect/s-swapped.json": "b282e74a9df22d4fd2fdd24cae13cd0a257645d58cad6107b1f35c11ae47868e",
    "cases/e3c/order-full.txt": "76d6791b0a12d7e29989b2f2f7e9dcb311aa52f7c20ff133b0ea6c3e743f57b7",
    "cases/e3c/order-short.txt": "417965392372ec9d4b971df281261973eb9e52c1d8802409d9f238636f9ec51f",
    "e1f-full/card-e1f-full.json": "00f9632a6078d16d9d7428c950f0131ce8f147c827a6a78ca68bf6ab77d90091",
    "e1f-full/compare-output.txt": "ea6a502549f3ada68d66429259f4a5b4b52571cf330c7dda2ef16e0a40850f57",
    "e1f-full/day.log": "0e4435da188bc681e31bb620f257199c129419fd521587d9c7485a412cc6bcf9",
    "e1f-full/records-sha256.txt": "ec355216f02edcaa6d743ede3d25c9af999103f0a446a0d3c2555e2c39e756f8",
    "e1f-full/runs/f-learner-p0.log": "6f49855143f52e28bd4f0588908c8fb58b82c3c3e004d2ab38e2266191087c99",
    "e1f-full/runs/f-learner-p0/report.json": "109217a60634cd32e8415ed071c45ff63e030c8f0fd5431019f8a57e0f55d67f",
    "e1f-full/runs/f-learner-p1.log": "85291bdc66207ba10782f217b273cb446aa0a0b77a4481b216c3778ad7562b12",
    "e1f-full/runs/f-learner-p1/report.json": "f96cfb4e0f7934d2fc286a677d9b9bf95abe9662020652694421f478f00a6cc8",
    "e1f-full/runs/f-learner-p2.log": "42813dbe19c97e15fc755ffaf919bb273a00c2e33f0f7affe56f433ceb71f183",
    "e1f-full/runs/f-learner-p2/report.json": "b831cc875862bedb25eac571413be818ee534777e4c5d9ed85515f1e7bee88af",
    "e1f-full/runs/f-learner-p3.log": "33b7be7b873c0502c5d542cc6c0f368e162f751b32b53a769d50baa08cfcbab3",
    "e1f-full/runs/f-learner-p3/report.json": "6d36db76343a51656dd80afca6a8e41e6ead069ce9bd5f27ed7d94028abd8eec",
    "e1f-full/runs/f-matched-p0.log": "dec7f3f2c8daed094b08ab0d897f610a26e93394897f57e544db049c2221a27f",
    "e1f-full/runs/f-matched-p0/report.json": "42195fb3a23f1b57e7991940ccc3161a90078c7666f87a4482b63325d4bf76f8",
    "e1f-full/runs/f-matched-p1.log": "531d40a8797083cd9e6283ae502869e3fb1da2b10eef3c36b684ef0360fd6359",
    "e1f-full/runs/f-matched-p1/report.json": "f96cfb4e0f7934d2fc286a677d9b9bf95abe9662020652694421f478f00a6cc8",
    "e1f-full/runs/f-matched-p2.log": "2cd006b76499ebbdf1a3eb1e57e65b9d8e262f25719a861ceb4295ad59267820",
    "e1f-full/runs/f-matched-p2/report.json": "41ab43838b37595ebe1d26ebf1de49344ffd48136e83d90d20b881f814523aec",
    "e1f-full/runs/f-matched-p3.log": "8085d0d28479e7cc7c35e0bde9157a359238c82a5104e163706a1a6551a89502",
    "e1f-full/runs/f-matched-p3/report.json": "1b51014e119877dfddb058e61397ce6021c44fe747ecfd3f2f747c0809a132cb",
    "e1f-short/card-e1f-short.json": "69c13dd12c0b7ea7c6ff3e902ff6e76652ccf2e929289384251366adf104178d",
    "e1f-short/compare-output.txt": "7e14d19a68efd904cd44a5df62aa0ccb6e2999b64b07755df4447dac3b24b8e2",
    "e1f-short/day.log": "af8a8786c7306998f756a7b268483376887fa80fb8a31a34d5cbffc2d95d75b9",
    "e1f-short/records-sha256.txt": "ba835eab4bde1c0cd195fa25d3c328fa0a49b831492b184c9c470a275fcdfce6",
    "e1f-short/runs/s-learner.log": "15ff73ad1ed5cb386e45fc0d1ea00843aca0d3872bf00b74aa977481ff86c3fc",
    "e1f-short/runs/s-learner/report.json": "9bde9ec8945b83aa7f582f046f9c6c70f410d1f1b1e131a9a8f22eaefd469026",
    "e1f-short/runs/s-matched.log": "863d0cc72d8cc398aad54fb03025ba2b834377dca33bf5b3dc3e2a5291dc5d4b",
    "e1f-short/runs/s-matched/report.json": "8ab40e578f91e66f2421f646cb62427bccb89cf6ab84a7ec6ed01c1f1142eeee",
    "e1f-short/runs/s-moved.log": "25ebe2c02a28d2650a264b20ce1c630a53942864cf7ddc7f0d3e005ed9997268",
    "e1f-short/runs/s-moved/report.json": "c168ae8b413fdb4fbd5d76553b4303ed73867b8301aea9387d159daeba1304c8",
    "e3-full/card-e3.json": "efed79a319eb9ebb663d73b0d7725fa44855889edc552f5995de48c310875192",
    "e3-full/compare-output.txt": "7d940a953d16d259a65c49ccc02bcbc7a2046850ddc43ca010c1b17ca57d5a52",
    "e3-full/day.log": "365213d3d1c2c278092d871b68499affdfb49a0d19b74c9477714bf488fae935",
    "e3-full/manifest-check.txt": "0e3430f27d54e0653063b6ae39e85edf82110cce1e4c3d6758668fb7a734c828",
    "e3-full/manifest-control.txt": "bdbf751d93c2dec729bef5f45eee24a20f076d47d6686cda04564b43599fed02",
    "e3-full/records-sha256.txt": "8ac1381590e359c6d3f2c872bdbd9d993ae4ccbcd65cb757b564f6da79f95d32",
    "e3-full/runs/CDM-p0-learned.log": "976714f879a9d247f02701200416aba66af60f28d5cd8aa755d63e41919124d4",
    "e3-full/runs/CDM-p0-learned/records.sha256": "393461ae0b737385ef3cf028857e8623147bb7271479b9a303cdf5cb8b1a3a7f",
    "e3-full/runs/CDM-p0-learned/report.json": "e2cd42ed1693ced6c1427380c77326df69a24f4021c799969443b0764cb5ae45",
    "e3-full/runs/CDM-p0-matched.log": "c51038256cb829d437a2de7ac0873f74733fbdcbf7b5a35b850b31161e1e9181",
    "e3-full/runs/CDM-p0-matched/records.sha256": "0b5ea5ddb0cba4dd57c0dda319000bfed59681d33cf757833d1a3ea5e37b5e51",
    "e3-full/runs/CDM-p0-matched/report.json": "a7a19e458b4fad18588ed3f2a43589ad83f7e25c6b8ac95ad6a91bfeefb5d93c",
    "e3-full/runs/CDM-p1-learned.log": "a3f1c25d652d3edf0b2e52f9c08c0181f4dcd2249fb5e23e22a9d5ff1b01158d",
    "e3-full/runs/CDM-p1-learned/records.sha256": "535b48db0a37a63b6955086fa5f4e4709844e3717fbceedc0ecb51fa6aece8e3",
    "e3-full/runs/CDM-p1-learned/report.json": "d0f1498da7d5f1674001eaca71030ef3891fe355aea912a88fba7055d9ec30b6",
    "e3-full/runs/CDM-p1-matched.log": "05e14befb06cd4ff3fd57360b82674ca4d148abf5ab02e45e69ecbd1536fccb7",
    "e3-full/runs/CDM-p1-matched/records.sha256": "babd025c712cb7ed3f1cb70ced6365c5630ada44f997c6587046976402eedde8",
    "e3-full/runs/CDM-p1-matched/report.json": "799405171f463491fc7f5b8b7099cc12c39ba4c539a7ac783239307654050974",
    "e3-full/runs/CDM-p2-learned.log": "5906ad253b224b6d9e72b802afc8df296de56a8dd80100029fe5c5185cd767c3",
    "e3-full/runs/CDM-p2-learned/records.sha256": "cd0c9ba944fae8c158b88493c9d4758775068ce9e55fc4cca62074a0b49e282d",
    "e3-full/runs/CDM-p2-learned/report.json": "2690733b15a9f53bae3b06cd3534591866f990ea5fd875d91786eec2e29cc71f",
    "e3-full/runs/CDM-p2-matched.log": "0f99511f1781b424004db22e74132e4148ce502898ba030a45f8e4ca24dadf1a",
    "e3-full/runs/CDM-p2-matched/records.sha256": "0c43ec862e1cb3d44991687100f685f4ab274718dd16b5072836a032598bc7a9",
    "e3-full/runs/CDM-p2-matched/report.json": "c7679ab53973c7e1cdf78593f7d8d8eb343679fb730c29ea0e1f0d12779fdfc7",
    "e3-full/runs/CDM-p3-learned.log": "82bdc5d74bf31640bc4c7b12956b592abf01466230eae4c57f1433904cdae5c6",
    "e3-full/runs/CDM-p3-learned/records.sha256": "1f78888785f12d31cb11f8d2c961f32a65cc2340b8db9bd73892e9e9dba66a01",
    "e3-full/runs/CDM-p3-learned/report.json": "a3e108a1c2576a8d67b9de22fc188c07afef3b9a1bb1b13a483b6c470a220d80",
    "e3-full/runs/CDM-p3-matched.log": "53fbf14351b52be5f931cf1b9095aacc75779f968cb12c3181d8fca09e439808",
    "e3-full/runs/CDM-p3-matched/records.sha256": "a734e632ac78d1db21692642a2cfe5c260b37a25e53beb9bb6888baf7f124895",
    "e3-full/runs/CDM-p3-matched/report.json": "778d3b27d4155b34e2c825092d0b7393b87de31c12deab9ef58bbbab61494f3d",
    "e3-full/runs/HDH-p0-learned.log": "cbab350d9a62ebc68d57835d606add3ef0d0076d95adcc25495b0057534beb11",
    "e3-full/runs/HDH-p0-learned/records.sha256": "805f64dea62e6f0de140fce3edf69d396163ef5a8b401cf3b75cd8fab41153c5",
    "e3-full/runs/HDH-p0-learned/report.json": "f1f547a289dbed63dfe369eed54143d628c5b3f9ad2554b1dc4a39a1edc0c0bd",
    "e3-full/runs/HDH-p0-matched.log": "8bde27800a5a5eaf6f7f6472d8aec29104921f763d9d9b0a1b8a8c3f422db16e",
    "e3-full/runs/HDH-p0-matched/records.sha256": "12f9e37f9aff8829bb205619679a9882a3cf2ddf7211b21262b2f208c8b0c26d",
    "e3-full/runs/HDH-p0-matched/report.json": "3eeb1e530b129d5b71e30789037a8e272c2d7234debe63291042422d8928c0fe",
    "e3-full/runs/HDH-p1-learned.log": "4b76da0c77cc1fe856a29347db0ce5957e23de08432210a9ed3ded037ecb719c",
    "e3-full/runs/HDH-p1-learned/records.sha256": "31e06cbd7501a8dbed818bd412a11ea96619194f6bc4a49ffba508503b12bd98",
    "e3-full/runs/HDH-p1-learned/report.json": "13aa436e8b4c616fcc8ca6f5700337ec19b27b3b34c50bbf0c03e73090155cc6",
    "e3-full/runs/HDH-p1-matched.log": "35d7692ee2f8c2f3e5a305c9ae155756c141ac965ae17b8bddb994c0b7875a49",
    "e3-full/runs/HDH-p1-matched/records.sha256": "5fc8cc0082e7fe28a6219eb73f7f2e92716219cd4a41bd7f8d82de9be1794757",
    "e3-full/runs/HDH-p1-matched/report.json": "ebaf7745859c92d284ae4f64d4fb880b7bbd891ee825e3cd9a0f97e17b9e30aa",
    "e3-full/runs/HDH-p2-learned.log": "da01457a215feaaa501da71f456929257d125050ef472d2c05bfb8c5663aab51",
    "e3-full/runs/HDH-p2-learned/records.sha256": "3b020a34a8f687160de8aafbfb99eae336c01674c8366da065b7c7e52234992b",
    "e3-full/runs/HDH-p2-learned/report.json": "f07766eb0e2afb5818dc67daa4996ddd3cc9b865e3763b139dbda69ef5dcb6ae",
    "e3-full/runs/HDH-p2-matched.log": "3f0adb666db3182119d86cf6636471b0d8357b651ab967a8b8c865f883d19c7a",
    "e3-full/runs/HDH-p2-matched/records.sha256": "57ee10f939c3fb5dc32826d54f069f34b76d0ad58e61be37e344ac9a20d36fb0",
    "e3-full/runs/HDH-p2-matched/report.json": "9860c9183e974993fe70f11ea305883bc16bbce598b67544b42da09a79223363",
    "e3-full/runs/HDH-p3-learned.log": "d79a83ebe40b3e8fde1a904b1db22fe4e0dc8c5dcd82068503ac9640c7ef85db",
    "e3-full/runs/HDH-p3-learned/records.sha256": "76265be8d1f77bcb6c7833f91a3bf49028281d4441f6673e22784b2e9ac70bb7",
    "e3-full/runs/HDH-p3-learned/report.json": "5ba33ba1fe38ac09ede8951e1e0394fab5250ba2eb2ae9bc9f1e7a920e714e7f",
    "e3-full/runs/HDH-p3-matched.log": "8de88eb70d72c84c708e822d2869a8bed4d3ad6a83e72263ec66f55bfdb39b16",
    "e3-full/runs/HDH-p3-matched/records.sha256": "d362e278003ff1cc988d3fb5d19866354b310296763c9ed7cf88eb6be64969a0",
    "e3-full/runs/HDH-p3-matched/report.json": "68a191d25c3f7b2e71b935bbe97d6181abf247eab091dee8b4c8709fa80aea82",
    "e3-full/runs/MPP-p0-learned.log": "2b45c1cc05edf367c0279c864bd1af79ed18f30f0b993a169fc934ac3e8c13e5",
    "e3-full/runs/MPP-p0-learned/records.sha256": "3f8144ececbea192dcf3d1dc7cd0d02d554b0784f6f38125146181956dfea0cd",
    "e3-full/runs/MPP-p0-learned/report.json": "8f53c0e37ef38101195e49baf7dfcfb5f15333dfaf7520f78d7a01ae006b40b0",
    "e3-full/runs/MPP-p0-matched.log": "6eb302554b7c14bc6d2111def3bb2cf1fbba54a8bfa531faa826f05501e72b61",
    "e3-full/runs/MPP-p0-matched/records.sha256": "a2657ef741010e69247d373b376dabf7e66aa0970f2d7047bc4d4b9b514708ef",
    "e3-full/runs/MPP-p0-matched/report.json": "69c7fdf3c94565dc78c72ad2aa4d660dd8885be3cf2792d8dbf97401218326ae",
    "e3-full/runs/MPP-p1-learned.log": "ba933cc9eb354f6ed9ec9c9d56fd3a28061554ee1b7f044b1b6352cb70c99ea4",
    "e3-full/runs/MPP-p1-learned/records.sha256": "a1cafb4724be561e03417687e5498cb7c8a518d17dcd8ac0e905fd07c5f6baeb",
    "e3-full/runs/MPP-p1-learned/report.json": "544d05257d4f722c5ec0dfd59f0b470cf3cb4c77ead23a9f25405e055484a7fd",
    "e3-full/runs/MPP-p1-matched.log": "d53ae146b55b781a1d566d4010faa920dc6ef808b12c626c6d445ed6ce2950e2",
    "e3-full/runs/MPP-p1-matched/records.sha256": "8e3054ee6a254d88d7628fc81f1689e1e11da86879c7598cf451dde8345f7bfb",
    "e3-full/runs/MPP-p1-matched/report.json": "cd7db43f023cfb6825ae872d2f6e1ed0284d5807fa63a280dc86653096bd154b",
    "e3-full/runs/MPP-p2-learned.log": "573c6d108f840445ae7c126b9aca3a992fa311ebaed14d35a5bc3a6050c9fb77",
    "e3-full/runs/MPP-p2-learned/records.sha256": "1609cfbad5a517ceee88c84352eae715f9c806d249cfafcae565caa3d974247f",
    "e3-full/runs/MPP-p2-learned/report.json": "48ce1c3bfde9b37bb7eda3335a6a2dedba548bed95db53f34bb06b8014a9191c",
    "e3-full/runs/MPP-p2-matched.log": "10ba52915ca9ec9c97700084e6ce0cf7cc546961ba200ace9360b4ddb0621d64",
    "e3-full/runs/MPP-p2-matched/records.sha256": "2bf8815a68d1f775babf6f1d94f4f800d3d017d8739e5f1969abf3631f488379",
    "e3-full/runs/MPP-p2-matched/report.json": "1cb826723e1e1ae112856c3d57c4e73f1e7bb48f57572d3c75b300f9901e7413",
    "e3-full/runs/MPP-p3-learned.log": "1c1d8de1fbbc551cf29ba97d4e0ef06a3d0d735165ec1cfc9b537663c507fb67",
    "e3-full/runs/MPP-p3-learned/records.sha256": "91a6c1ba1af9c2b1f601652ff407661713eed0f679e12ece6762537a40cad166",
    "e3-full/runs/MPP-p3-learned/report.json": "9b50af98df3ff37ae02cb3ef25c2333f69b86604628a48676b27797a8e4cea58",
    "e3-full/runs/MPP-p3-matched.log": "c186b65d593a231a223e8688aa32b406f699fdb938cb6367fd7fb1fd2e10fe73",
    "e3-full/runs/MPP-p3-matched/records.sha256": "590da13a9f904ee14c916579b279d0708042a169c94ca6f2ee3789dbdc2605f7",
    "e3-full/runs/MPP-p3-matched/report.json": "60ff9863a37e3991ec3b9485a90be9e286f059147c5a6f18d16f02498cc1c364",
    "e3-full/runs/SRN-p0-learned.log": "6f32533e9907f52c82d5a9df5544b4ea5031cca1d0729eb31caffbea963e7b5e",
    "e3-full/runs/SRN-p0-learned/records.sha256": "478ecfe77b6510ab406848afcc4b281d3ba96e529ded53fa07f22e04c8f2a5b9",
    "e3-full/runs/SRN-p0-learned/report.json": "e607184ebdb6964d2a5ba61b8696d939eb9fe94618b48bed7479d0f561d6ffe6",
    "e3-full/runs/SRN-p0-matched.log": "fa313e0e38863df46ab645c00618636234500cfa66e5971382b0259447498f9b",
    "e3-full/runs/SRN-p0-matched/records.sha256": "2811bbd31cad23fd37ab79d29970ea95953ca46fa40fa4a3a45820e910f604e9",
    "e3-full/runs/SRN-p0-matched/report.json": "73e986dca05fd4aefd2365000b5dd09cac884cb0576b78f230ac482c71677032",
    "e3-full/runs/SRN-p1-learned.log": "ba39f845c9863d41563666f489fa1107829634d23d4b4c53bd5438ac22e43b73",
    "e3-full/runs/SRN-p1-learned/records.sha256": "1fefef28f977a91ca49dd9196fac2918f351760f8d65bd3021b0e1c0542038c9",
    "e3-full/runs/SRN-p1-learned/report.json": "48b394e9436acaed8ce674cccc74859f47422060fbb78ad15dde38e5b8871ec2",
    "e3-full/runs/SRN-p1-matched.log": "3afff5a3c93e647629cdbaaa9658e4345b54d73ea974e15b245056c3b305457d",
    "e3-full/runs/SRN-p1-matched/records.sha256": "121bee6ae790001f39340f0ab844f1e4fc59bad275130ea1a151866e5a6ad806",
    "e3-full/runs/SRN-p1-matched/report.json": "cead13d5daca42bbbda1ce8161ec8c521ef0b0489f0a7aab260117d431d15455",
    "e3-full/runs/SRN-p2-learned.log": "9f0ad501d06465d085aa12868ba493f8b04b0ead2410d5be2d9bfacbb552812b",
    "e3-full/runs/SRN-p2-learned/records.sha256": "fd86a4307b30bd3ce3ba73fb7fe6281c1939759e673452ba575bb5e9414a335c",
    "e3-full/runs/SRN-p2-learned/report.json": "01b0a9265e6e7b67eb134c14dfda477b70a4f892f6ebd071be7e8b7b929a7e35",
    "e3-full/runs/SRN-p2-matched.log": "6a5be3ebf0fb5e815565ff7a57bf84d0a0515720469effa36e99e38ee6553817",
    "e3-full/runs/SRN-p2-matched/records.sha256": "3817329ae808f2495f40dff2bac40f5e77f59a80595df4c8a9ce1e8c135a9d86",
    "e3-full/runs/SRN-p2-matched/report.json": "005b007152596cf6d0a98916f189c1bcaa404254d4a7d1912d5c7309ac823275",
    "e3-full/runs/SRN-p3-learned.log": "b16f440166dbc56424f21c59ef11696c74ac2b017acbaa05a76e1fb9bc661ef0",
    "e3-full/runs/SRN-p3-learned/records.sha256": "e03b52e8c82e2d59098a63fcacb3204b79020b110493603ff580e06331e3bfb1",
    "e3-full/runs/SRN-p3-learned/report.json": "5315be3c63fad1e07e9be637155c15d8a1ee75bfd48bfbe9c278d36d88c21a5f",
    "e3-full/runs/SRN-p3-matched.log": "ff01ec8faafcc6c6ac75e5c24359aca7e7def35eca3d37101454fd6d930527e7",
    "e3-full/runs/SRN-p3-matched/records.sha256": "b0c8fd0e4661d95b79697e08a97349074efee6183a4c21c58a5a5a59ef1ffcc8",
    "e3-full/runs/SRN-p3-matched/report.json": "2f64a58bc0d4d519f6cbb88b7d21151bd26769ed7d465e0102725967f3d99a49",
    "e3-short/card-e3-short.json": "f0aa885d19d937f8e5234b931afb4cf0d4ee85ce9cf3b92d8cf5a12c32a2b5c4",
    "e3-short/compare-output.txt": "4f182dc16f7b3b37ba2213f4b3dd0b4bd6209be02794c3a6ec5f294fdb6c52a9",
    "e3-short/day.log": "26bf08af955b1bf9cd857db7f53bf704c5609ce7eabd70022abd1e28db80c844",
    "e3-short/manifest-check.txt": "0e3430f27d54e0653063b6ae39e85edf82110cce1e4c3d6758668fb7a734c828",
    "e3-short/manifest-control.txt": "bdbf751d93c2dec729bef5f45eee24a20f076d47d6686cda04564b43599fed02",
    "e3-short/records-sha256.txt": "997e2d57e8588f3a55936e39c7bef67206be24f804c28fd2fd08a8fd4b44b4c5",
    "e3-short/runs/s-learned.log": "d165be5b2fb8b75ba8c1b7a76920cb2e7347b008939cfad5fa28ac15c6309e4c",
    "e3-short/runs/s-learned/records.sha256": "b8d7417e28dc4365a82b8f5f24e9d062b7022ce7dd2cb5f4cf41b2cf7c0624f1",
    "e3-short/runs/s-learned/report.json": "81da003e52df2aebf1a9ff1b17b32e9c816a9927c63ef260cec49c243a007979",
    "e3-short/runs/s-matched.log": "bc32797e86f733994c5fd33bfc06305cb84106d39c328611c1a1bfdd773c4c65",
    "e3-short/runs/s-matched/records.sha256": "4c6b56b5c0a438751e8ef1ed0321b7bb63438cadc280e3584461a781fd45cca3",
    "e3-short/runs/s-matched/report.json": "81da003e52df2aebf1a9ff1b17b32e9c816a9927c63ef260cec49c243a007979",
    "e3-short/runs/s-swapped.log": "26ee361ef499cc8c2be97397800bbf3bb51a07317916aa162414baf3ccb64c01",
    "e3-short/runs/s-swapped/records.sha256": "b05116e2b7f45b24ed7da6680fe8621a3b0b68687f478b92f23bf789cbe36b4f",
    "e3-short/runs/s-swapped/report.json": "c31e4b61fcfd5e95dd45024ad29834b79a07dd7e734e73e188b6e61f12ea3164",
}
SHA256 = {FIRST: SHA256_FIRST, AGAIN: SHA256_AGAIN}
# Each day's image and its manifest by their SHA-256, the commit the manifest names, the image's xclbin UUID, the UUID
# the card held before the day's first step, and the paths each step's log names them by. The first's: the round's
# ledger, 2026-12-02 17:56 and 2026-12-03 08:10 and 08:16; C1 loaded l-r8a over another image. Round 10's: img-v11a,
# the s16x1 link l-v11a of d12f8e58, its manifest in the round's folder (box/v11a-back/l-v11a/out/); D1's first run
# loaded it at 08:00 (its log, F9F4E83A-... before and 2A187041-... after), and every step of D6 found it loaded.
IMAGE = {FIRST: "cd0a60785ec4e69c0787179b2dfac5605fa107afac05834664760b39dea10f04",
         AGAIN: "4d33a6c9b45587dca10bdf979eae3967eb8713345d3979150c9bdd872483f4f8"}
MANIFEST = {FIRST: "5a3dfe3977477a543b6bc506f075f265955cc8455a178d9d0a72ae5d4689e609",
            AGAIN: "9d10e82b07b3f07f46985026f8057d133f6dcf7c0a9bcdd04399dd5ab3a7d784"}
COMMIT = {FIRST: "174246a8e2be0f0e2e92477385e252b427c45c6e", AGAIN: "d12f8e58b5f78c4a3d052579f1b462a5e985ae66"}
UUID = {FIRST: "A267C36F-9BB0-A846-B781-F0F43010B48C", AGAIN: "2A187041-3298-81E0-ADAE-2FF84F532955"}
BEFORE_FIRST = {FIRST: "16658FE4-F5E9-1E70-F20C-041145575AC8", AGAIN: UUID[AGAIN]}
LINK = {FIRST: "/data/undertone-r8/l-r8a/out/undertone_hw.xclbin",
        AGAIN: "/data/undertone-r10/img-v11a/out/undertone_hw.xclbin"}
LINK_MANIFEST = {FIRST: "/data/undertone-r8/l-r8a/out/undertone_hw.manifest.txt",
                 AGAIN: "/data/undertone-r10/img-v11a/out/undertone_hw.manifest.txt"}
FIRST_STEP = "e3-short"
XBUTIL = ["%s_%s.txt" % (when, report) for when in ("before", "after")
          for report in ("dynamic-regions", "electrical", "thermal")]
MANIFEST_FILES = ["manifest-check.txt", "manifest-control.txt"]
# The manifests the control plants: the hash and the clock on round 8's day; since round 9's s24b (`hw/manifest.py`)
# the profile and the HDL parameters as well. E1F's sums name them; E3's do not.
PLANTED = {FIRST: ["manifest-control/planted-clock.manifest.txt", "manifest-control/planted-hash.manifest.txt"],
           AGAIN: ["manifest-control/planted-clock.manifest.txt", "manifest-control/planted-hash.manifest.txt",
                   "manifest-control/planted-hdl_params.manifest.txt",
                   "manifest-control/planted-profile.manifest.txt"]}
FORMS = ("short", "full")
E3_KEPT = ("records.sha256", "reads.bin", "head.bin", "hashes.json", "report.json")
# The manifest's check and its control as each day's `hw/manifest.py` printed them.
OK_MANIFEST = {
    FIRST: "OK manifest: the image's SHA-256 and kernel clock are the manifest's, and it names the commit asked for, "
           "%s" % COMMIT[FIRST],
    AGAIN: "OK manifest: the image's SHA-256 and kernel clock are the manifest's, and it names the commit asked for, "
           "%s, and its profile, s16x1, is the packaging's and the link's" % COMMIT[AGAIN]}
CONTROL_LINES = {which: [
    "control: the image with its own manifest: accepted",
    "control: the manifest with its hash changed: MANIFEST-HASH: the image's SHA-256 is %s; the manifest says "
    "0%s" % (IMAGE[which], IMAGE[which][1:]),
    "control: the manifest with its clock changed: MANIFEST-CLOCK: the image carries a kernel clock of 100 MHz; "
    "the manifest says 101"] for which in RECORDS}
CONTROL_LINES[AGAIN] += [
    "control: the manifest with its profile changed: MANIFEST-PROFILE: the packaging carries SAMPLE_BITS=16 "
    "CHANNELS=1, not s24x3's 24 and 3",
    "control: the manifest with its hdl_params changed: MANIFEST-PROFILE: the packaging carries SAMPLE_BITS=24 "
    "CHANNELS=3, not s16x1's 16 and 1"]
CONTROL_DETECTED = {
    FIRST: "CONTROL-DETECTED both planted manifests refused by name, and the right one accepted",
    AGAIN: "CONTROL-DETECTED all 4 planted manifests refused by name, and the right one accepted"}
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


def folder(which):
    return os.path.join(ROOT, "docs", "studies", *which.split("/"))


def data(name, which=AGAIN):
    with open(os.path.join(folder(which), *name.split("/")), "rb") as f:
        return f.read()


def lines(name, which=AGAIN):
    return data(name, which).decode("utf-8").rstrip("\n").split("\n")


def loaded(name, which=AGAIN):
    return json.loads(data(name, which))


def digest(name, which=AGAIN):
    return hashlib.sha256(data(name, which)).hexdigest()


def sums(name, which=AGAIN):
    """A box's SHA256SUMS as {path: hash}."""
    out = {}
    for line in lines(name, which):
        value, path = line.split("  ", 1)
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = value
    return out


def listed(name, which=AGAIN):
    """A cases folder's list, `sha256sum -b` from inside it, as {path: hash}, its "./" taken off."""
    out = {}
    for line in lines(name, which):
        value, path = line.split(" *", 1)
        path = path[2:] if path.startswith("./") else path
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = value
    return out


def stale_reason(names, which=AGAIN):
    """None when every named file was made under the tree's definition, else the skip's reason, by name."""
    for name in names:
        got = loaded(name, which).get("spec_sha256")
        if got != C.SPEC_SHA256:
            return "%s: %s names the definition %s..., the tree's is %s...; the record is not judged under " \
                   "another" % (STALE, name, str(got)[:12], C.SPEC_SHA256[:12])
    return None


def e3_order(form, which=AGAIN):
    """E3's order-<form>.txt, as the tree's judge reads it: dicts of name, case, blob, epoch."""
    return e3c.read_order(os.path.join(folder(which), "cases", "e3c"), form)


def e3_rows(form, which=AGAIN):
    """E3's order-<form>.txt read here, reading no judge: (name, case, blob, epoch) a run."""
    out = [tuple(line.split(" ")) for line in lines("cases/e3c/order-%s.txt" % form, which)]
    assert out and all(len(r) == 4 for r in out), form
    return out


def e1f_rows(form, which=AGAIN):
    """E1F's order-<form>.txt read here: (name, case, blob, epoch, learn or load, script) a run."""
    out = [tuple(line.split(" ")) for line in lines("cases/e1f/order-%s.txt" % form, which)]
    assert out and all(len(r) == 6 and r[4] in ("learn", "load") for r in out), form
    return out


def stations(which=AGAIN):
    """The full form's stations, in the order's order."""
    out = []
    for name, *_rest in e3_rows("full", which):
        if name.split("-")[0] not in out:
            out.append(name.split("-")[0])
    return out


def e3_files(which=AGAIN):
    return (["e3-short/card-e3-short.json", "e3-full/card-e3.json"]
            + ["cases/e3c/expect/%s.json" % r[0] for form in FORMS for r in e3_rows(form, which)]
            + ["cases/e3c/expect/s-ordered.json"])


def e1f_files(which=AGAIN):
    return (["cases/e1f/cases.json"] + ["e1f-%s/card-e1f-%s.json" % (form, form) for form in FORMS]
            + ["cases/e1f/expect/%s.json" % r[0] for form in FORMS for r in e1f_rows(form, which)]
            + ["cases/e1f/expect/%s.json" % form for form in FORMS])


def passed(log):
    return any(line.startswith("PASS host.run_case") for line in log.splitlines())


def check_day(step, count, which):
    """A step's log: the day's image and its manifest named by their SHA-256 and paths; the manifest's check OK and
    its control's lines and CONTROL-DETECTED as that day's check printed them, each refusal by its name; DATA_CLK 100
    MHz read from the image; the card HEALTHY before and after, the image's UUID loaded after, and before (but the
    first's first step, which began on another image); no process holding the card's device files at the end; the
    box's sums of the run folder `count` files; the log's last line its end."""
    day = lines(step + "/day.log", which)
    assert "%s  %s" % (IMAGE[which], LINK[which]) in day, (which, step)
    assert "%s  %s" % (MANIFEST[which], LINK_MANIFEST[which]) in day, (which, step)
    assert OK_MANIFEST[which] in day and CONTROL_DETECTED[which] in day, (which, step)
    assert [line for line in day if line.startswith("control: ")] == CONTROL_LINES[which], (which, step)
    clocks = [re.sub(r"\s+", " ", line.strip()) for line in day]
    assert clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz", (which, step)
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, (which, step)
    uuids = [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")]
    assert len(uuids) == 2 and uuids[1] == "Xclbin UUID: " + UUID[which], (which, step, uuids)
    assert uuids[0] == "Xclbin UUID: " + (BEFORE_FIRST[which] if step == FIRST_STEP else UUID[which]), \
        (which, step, uuids)
    at = day.index("processes holding the card's device files:")
    assert day[at + 1] == "SHA256SUMS: %d files" % count, (which, step)
    assert re.match(r"^== \d\d:\d\d:\d\d end$", day[-1]), (which, step)
    return day


@pytest.mark.parametrize("which", RECORDS)
def test_r8_card_record_the_files_are_the_ones_each_card_day_left(which):
    """Each record. Each committed file has the SHA-256 SHA256 gives it, the folder holds no file SHA256 does not name,
    no file holds a CR byte, and none is a `.bin`. It cannot see a file changed with its hash changed in step here,
    nor whether a hash here is the one the file had on the day: the box's sums and the cases' lists, which the tests
    below hold, are that evidence for the files they name."""
    for name, want in SHA256[which].items():
        assert digest(name, which) == want, "%s is not the file the card day left" % name
    found = []
    for at, _, files in os.walk(folder(which)):
        found += [os.path.relpath(os.path.join(at, f), folder(which)).replace(os.sep, "/") for f in files
                  if not f.startswith(".")]
    assert sorted(found) == sorted(SHA256[which])
    for name in SHA256[which]:
        assert bytes([13]) not in data(name, which), name
        assert not name.endswith(".bin"), name


def test_r8_card_record_the_first_record_is_an_earlier_definitions_than_round_10s():
    """Why the judges' tests below read round 10's record and not the first: every file of each that the judges'
    tests read a definition from names one, the same for the whole record; the first's is another than round 10's;
    and the first is stale by name under the tree's. Reads no judge."""
    named = {}
    for which in RECORDS:
        names = e3_files(which) + e1f_files(which)
        named[which] = set(loaded(name, which)["spec_sha256"] for name in names)
        assert len(named[which]) == 1 and all(len(h) == 64 for h in named[which]), (which, named[which])
    assert named[FIRST] != named[AGAIN]
    reason = stale_reason(e3_files(FIRST) + e1f_files(FIRST), FIRST)
    assert reason is not None and reason.startswith(STALE + ":"), reason


def test_r8_card_record_the_trees_e3c_judge_says_of_each_run_what_its_committed_output_says():
    """Round 10's record. For each form, every run of the committed order, as `e3c.read_order` reads it: its end, by
    `e3c.run_end` on the committed report, "pass" and the judge JSON's; its replay read back, in the report and the
    JSON, its expectation's replay list, the guard intact; the JSON's run ok, with no why and no first difference,
    IDENTICAL with the expectation's records and flags; `e3c.run_line` of it the committed output's line, the run lines
    in the order's order. The short form's control line is the one the committed prediction and the JSON's first
    difference give. Skips by name, R8-CARD-STALE, once the definition has moved past the record's. It cannot see the
    judge's work that needs the records and kept reads (`check_run`'s block and field comparisons, the control's
    first difference): it holds the JSON the judge wrote from them, and the JSON's flags as written."""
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
    """Round 10's record. The four card parts card-e3.json holds, in the order's station order, handed to the tree's
    `e3c.judge_output` (E3's own `judge_parts`): its output is docs/studies/e3/run/judge-output.txt byte for byte,
    `e3c.against_output` finds no line, and it returns 0; each part as written is docs/studies/e3/run/e3-<S>.json byte
    for byte, and `e3c.differing` finds no key in which it is not E3's committed part. The JSON says each part made,
    its core the baseline's, and its judge record code 0 and equal; the committed output's station lines, judge line
    and E3's own last line are those these give. Skips by name, R8-CARD-STALE, as above. It cannot see that the parts
    are the card's: `card_part` made them from the card's kept reads, which are not committed, so a part is held as
    the judge's JSON carries it."""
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
    """Round 10's record. For each form, every run in the order's (`e1f.X.read_order`), its model `e1f.model_of`'s:
    its head line, the one its records' hash in the box's sums against its expectation's, its report's record count
    and its log's PASS line give; for each learner run, `e1f.X.ops_lines` and `e1f.X.registers_lines`, given the
    committed report and expectation, print that run's lines of the committed output, word for word, each failing
    nothing; the BLANK line next. Every probe tap line's model coefficient is `e1f.coefficients` of the committed
    named set, the card's the same; the set's own hash (`e1f.blob_hash`) is the cases' and the software part's;
    `e1f.e1f_verdict` of each software part is PASS with no reason, and the full form's is
    docs/studies/e1f/e1f-part.json byte for byte; the verdict line is PASS. Skips by name, R8-CARD-STALE, as above. It
    cannot see what needs the card's records: the flags a head line would name, the blank stretch, the probe's solve
    (its card column is held as printed), the reads, the control and E1F's judge on the card's reads."""
    reason = stale_reason(e1f_files())
    if reason is not None:
        pytest.skip(reason)
    cases = os.path.join(folder(AGAIN), "cases", "e1f")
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


@pytest.mark.parametrize("which", RECORDS)
def test_r8_card_record_the_models_side_is_what_was_hashed_before_the_card(which):
    """Each record. Reads no definition and no judge. Each committed file under cases/ has the SHA-256 that its cases
    folder's list, made before the card ran (the first's from f209bd0, round 10's from 4f2a80f), gives it; the
    expectations committed are each run's of both orders, with s-ordered for E3 and the two premises for E1F, and
    nothing else is. It cannot see that the lists are the ones made before the card: their hashes are held only by
    SHA256, as the ledgers gave them (the first's 680dead7... and d77f0c9f..., round 10's 4946bd8c... and
    cbc545fa...), and the cases' files that are not committed only by those lists."""
    sha = SHA256[which]
    for kind in ("e3c", "e1f"):
        names = listed("cases/%s.sha256" % kind, which)
        mine = [n for n in sha if n.startswith("cases/%s/" % kind)]
        assert mine, kind
        for name in mine:
            assert names.get(name[len("cases/%s/" % kind):]) == sha[name], "%s is not what was hashed" % name
    e3 = [r[0] for form in FORMS for r in e3_rows(form, which)] + ["s-ordered"]
    assert sorted("cases/e3c/expect/%s.json" % r for r in e3) == \
        sorted(n for n in sha if n.startswith("cases/e3c/expect/"))
    e1 = [r[0] for form in FORMS for r in e1f_rows(form, which)] + list(FORMS)
    assert sorted("cases/e1f/expect/%s.json" % r for r in e1) == \
        sorted(n for n in sha if n.startswith("cases/e1f/expect/"))


@pytest.mark.parametrize("which", RECORDS)
def test_r8_card_record_e3s_record_and_printed_outputs_agree_on_what_each_verdict_rests_on(which):
    """Each record. Reads no definition and no judge. For each form: the box's sums name each run's kept files and
    log, the short form's records and traces, the six xbutil reports and the manifest's two files, and nothing else;
    the committed reports, logs, records.sha256 and manifest files are the bytes the sums name; each records.sha256 is
    one line naming records.bin with the expectation's hash, the model's, and where records.bin came back the sums
    give it the same; the sums' hashes of the kept reads and head are the expectation's; each expectation is its
    order row's run and each report has every record of its frames, its replay's `late` 0 and its guard intact (added
    at the closing verifier VCLOSE8's point: the documents claim `rpl_late` 0 in all 35 runs). The step's log
    (check_day, and each run's start line, run_piece and keep exit 0, PASS line and KEEP line IDENTICAL with its
    reads and head kept); the manifest files' lines in it; the judge JSON PASS; the printed output line for line: the
    full form's premises EQUAL, run lines IDENTICAL, stations EQUAL to E3's committed part, E3's judge's output byte
    for byte and its PASS line; the short form's control SEEN at the expectation's predicted record, field and both
    values, s-swapped's records its own and not s-ordered's; no line of a failure. It cannot see each run's 100 block
    hashes or its flags (hashes.json, left out), the premise's files (not committed), the times, power and
    temperatures of the log, nor the image beyond its SHA-256."""
    for form, step, record_name in (("short", "e3-short", "card-e3-short.json"), ("full", "e3-full", "card-e3.json")):
        rows = e3_rows(form, which)
        names = [r[0] for r in rows]
        box = sums(step + "/records-sha256.txt", which)
        kept = E3_KEPT + (("records.bin", "trace.json") if form == "short" else ())
        assert sorted(box) == sorted(["%s/%s" % (n, k) for n in names for k in kept] + [n + ".log" for n in names]
                                     + XBUTIL + MANIFEST_FILES), form
        day = check_day(step, len(box), which)
        for name in MANIFEST_FILES:
            assert digest("%s/%s" % (step, name), which) == box[name], name
            assert all(line in day for line in lines("%s/%s" % (step, name), which)), name
        record = loaded("%s/%s" % (step, record_name), which)
        assert record["form"] == form and record["verdict"] == "PASS", step
        assert list(record["runs"]) == names, step
        for name, case, blob, epoch in rows:
            exp = loaded("cases/e3c/expect/%s.json" % name, which)
            report = loaded("%s/runs/%s/report.json" % (step, name), which)
            assert digest("%s/runs/%s/report.json" % (step, name), which) == box[name + "/report.json"], name
            assert digest("%s/runs/%s.log" % (step, name), which) == box[name + ".log"], name
            assert digest("%s/runs/%s/records.sha256" % (step, name), which) == box[name + "/records.sha256"], name
            assert data("%s/runs/%s/records.sha256" % (step, name), which) == \
                ("%s  records.bin\n" % exp["sha256"]).encode("ascii"), "%s: not the model's records" % name
            if form == "short":
                assert box[name + "/records.bin"] == exp["sha256"], name
            assert box[name + "/reads.bin"] == exp["reads_sha256"] and box[name + "/head.bin"] == exp["head_sha256"], \
                "%s: its kept reads or head are not the model's" % name
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"]) == (name, case, blob, int(epoch)), name
            assert report["records"] == report["run"]["records"] == exp["records"] == exp["frames"], name
            assert report["replay"]["late"] == 0 and report["replay"]["guard_intact"] is True, \
                "%s: the replay late or its guard not intact" % name
            run_log = lines("%s/runs/%s.log" % (step, name), which)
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
        out = lines(step + "/compare-output.txt", which)
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], step
        assert out[-1] == E3_VERDICT[form], step
        run_lines = ["== E3C RUN %s: IDENTICAL, %d records, every kept record the model's, its replay read back "
                     "blocks.json's" % (n, loaded("cases/e3c/expect/%s.json" % n, which)["records"]) for n in names]
        if form == "short":
            assert out[0] == "E3 on the card, the short form: profile s16x1"
            assert out[1:4] == run_lines and len(out) == 6, out
            pred = loaded("cases/e3c/expect/s-swapped.json", which)["predicted"]
            m = re.match(r"^== E3C CONTROL s-swapped: SEEN; predicted (\{.*\}), the card against the ordered model "
                         r"run: (\{.*\})$", out[4])
            assert m and json.loads(m.group(1)) == pred, out[4]
            assert json.loads(m.group(2)) == {"record": pred["record"], "field": pred["field"],
                                              "card": pred["swapped"], "model": pred["ordered"]}, out[4]
            assert pred["swapped"] != pred["ordered"] and record["control"]["seen"] is True
            assert box["s-swapped/records.bin"] != loaded("cases/e3c/expect/s-ordered.json", which)["sha256"]
        else:
            names_of = stations(which)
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


@pytest.mark.parametrize("which", RECORDS)
def test_r8_card_record_e1fs_record_and_printed_outputs_agree_on_what_each_verdict_rests_on(which):
    """Each record. Reads no definition and no judge. For each form: the order's runs are the committed cases.json's
    and the form's premise EQUAL; the box's sums name each run's records, report and log, each learner run's trace,
    the six xbutil reports and the day's planted manifests (PLANTED), and nothing else; the committed reports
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
    cases = loaded("cases/e1f/cases.json", which)
    for form in FORMS:
        step = "e1f-" + form
        info = cases["forms"][form]
        rows = e1f_rows(form, which)
        names = [r[0] for r in rows]
        learn = [r[0] for r in rows if r[4] == "learn"]
        assert names == info["runs"], form
        box = sums(step + "/records-sha256.txt", which)
        assert sorted(box) == sorted([n + "/records.bin" for n in names] + [n + "/report.json" for n in names]
                                     + [n + ".log" for n in names] + [n + "/trace.json" for n in learn]
                                     + XBUTIL + PLANTED[which]), form
        day = check_day(step, len(box), which)
        record = loaded("%s/card-e1f-%s.json" % (step, form), which)
        assert record["form"] == form and record["verdict"] == "PASS" and record["failed"] == [], step
        assert list(record["runs"]) == names, step
        premise = loaded("cases/e1f/expect/%s.json" % form, which)
        assert premise["form"] == form and premise["premise"] == "EQUAL", form
        for name, case, blob, epoch, kind, script in rows:
            exp = loaded("cases/e1f/expect/%s.json" % name, which)
            report = loaded("%s/runs/%s/report.json" % (step, name), which)
            assert digest("%s/runs/%s/report.json" % (step, name), which) == box[name + "/report.json"], name
            assert digest("%s/runs/%s.log" % (step, name), which) == box[name + ".log"], name
            assert box[name + "/records.bin"] == exp["sha256"], "%s: not the model's records" % name
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"], exp["learn"]) == \
                (name, case, blob, int(epoch), kind == "learn"), name
            assert report["run"]["records"] == report["run"]["frames"] == exp["records"] == exp["frames"], name
            assert record["runs"][name] == {"identical": True, "first": None, "ended": True, "sha256": exp["sha256"]}
            run_log = lines("%s/runs/%s.log" % (step, name), which)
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
                    [(o["op"], o["arg"], o["after"]) for o in loaded("cases/e1f/" + script, which)], name
                assert [o["outcome"] for o in ops] == exp["outcomes"], name
        out = lines(step + "/compare-output.txt", which)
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
