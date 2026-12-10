"""Stage E2's noise-colour form on the card, its committed record, held: the committed files are still those the day
left, the tree's judges say of the record what their committed outputs say, and the record says what those outputs say.

The card day was the lead's, on 2026-12-08 on the box's U50 (docs/studies/CARD-e2k.md; the experiment is parcel E2K's,
docs/model/e2k.md, "The card's side"), from the host tree exported at b43d5ea, under the definition 7f0620d6..., on one
image: round 8's l-r8a, the full link of 174246a, DATA_CLK 100 MHz. Two steps, one after the other, each run on the box
by hw/e2k/box_e2k.sh, copied back to the desktop, checked there against the box's SHA256SUMS, and judged there by
`python hw/e2k/e2k.py compare <cases> <runs> --form <form> --data <recordings>`:
  - C1, 14:00:21 to 14:00:40: E2K's short form, 4 runs (s-learner, s-frozen, s-whitened and the control s-changed);
  - C2, 14:01:31 to 14:03:40: E2K's full form, 6 runs in the order file's order (f-learner-p0, f-named-p1,
    f-frozen-p0, f-frozen-p1, f-whitened-p0, f-whitened-p1).
Both judges printed `== E2K VERDICT <form>: PASS`. The gate cannot run the day again: it needs the card, and the runs'
records and the recordings are not committed. What a reader has is under docs/studies/e2k-card/:
  - cases/: the model's side, made on the desktop from b43d5ea and hashed before the card ran: each form's list of
    SHA-256 as made then (short.sha256, full.sha256; paths `./...`), and the files of each cases folder that the
    judges' lines and this file read: cases.json, the run order, recordings.sha256, the learner's script, the software
    part, the three blobs (frozen, named-<form>, whitened), the premise (expect/<form>.json) and each run's
    expectation (expect/<run>.json). cases/full/software-full.json is docs/studies/e2k/e2k-part.json, E2K's committed
    full run, byte for byte;
  - short/, full/: what the judge printed (compare-output.txt, the day's own output with its CR LF made LF) and wrote
    (card-e2k-<form>.json); the box's SHA256SUMS of the run folder (records-sha256.txt); the box's log of the step
    (day.log); the image's manifest check and its control as the box wrote them; and for each run its log, its
    report.json and the box's records.sha256, coreutils' hash of its records.bin taken before keep ran.
Left out, with no hash here: every records.bin (C1's four and f-learner-p0's came back; the box removed C2's other
five after keep found them IDENTICAL), every kept read and head (reads.bin, head.bin) and the box's hashes.json, whose
block hashes and flags they hold; every trace.json; each step's six xbutil reports, which the box's sums name and whose
lines that matter the step's log holds; the planted manifests of the manifest's control; the recordings; and the
cases' .reads, .head and .records, stats-*.bin, train-*.bin, each case's piece.json, schedule.json and replay.json,
and table.json, which the cases' lists name and hash.

So this file holds, test by test:
  - the files: each file has the SHA-256 it had when it was put in the tree; the folder holds nothing else; no file
    holds a CR byte; no file is a `.bin`;
  - E2K's runs, by the tree's E2K judge (skips by name, E2K-CARD-STALE, once the tree's definition is not the
    record's): for each form, the layout the cases hold (`e2k.layout_of_folder`) gives again, by `e2k.runs_of`, the
    committed order (`e2k.read_order`) line for line, the box's records budget and the learner's end counts in
    cases.json, and each run's piece (`e2k.case_piece`) the expectation's first frame and frames; its replay list made
    again (`e2k.replay_of`, and for s-changed the held piece's list with the changed recording in its place, tiled by
    `e2k.check_replay`) is the expectation's and the card's read back; each run's model is `e2k.model_of`'s; what
    `e2k.check_run` reads that the record carries holds (`e2k.run_end` of its report "pass", every record, its log's
    PASS line, the replay's guard, the records' hash the box took the expectation's, its kept reads and head by the
    sums' hashes the expectation's), and `e2k.run_line` of it is the printed RUN line, in the order's order; for each
    learner run, E2C's `ops_lines` and `registers_lines`, which E2K's judge calls, given the committed report and
    expectation, print the lines that follow its RUN line word for word, failing nothing; then its PROBE line, whose 64
    tap lines' model coefficients are `e2k.coefficients` of the named set and the card's the same; the named set is
    the one `e2k.named_of` packs from the software part, its `e2k.blob_hash` the cases'; the frozen and whitened blobs
    are the experiment's (`test_e2k_drift.facts`);
  - the experiment's judge (skips by name as above): `e2k.verdict_of` of each form's software part is PASS with no
    reason; the experiment's judge (`tests/test_e2k_judge.py`, through `e2k.judge_output`) run here on the software
    part prints the lines the card's JUDGE line quotes, byte for byte (`e2k.judge_differs` finds no clause), with the
    line count and exit code the JUDGE line gives, and returns 0; for the full form that output is
    docs/studies/e2k/judge-output.txt byte for byte (`e2k.against_output` finds no line);
  - the model's side, reading no definition and no judge: each committed file under cases/<form>/ has the SHA-256
    its form's list, made before the card ran, gives it; the list names, beside the committed files, exactly the
    left-out files above; the expectations committed are each run's of the order and the premise, and nothing else;
    each expectation is its order row's run, its kept reads, head and (s-whitened, s-changed) records the files the
    list hashed; each run's replay list is the listing's recordings that tile its piece, in order, with the changed
    one in s-changed's; the listing is the experiment's committed recordings (vectors/e2k/recordings.json), and
    recordings.sha256 names each of them and the changed one; the software part is this layout's (its name, seed,
    sizes and recordings) and names the cases' named set; the learner's expectation, the model's run of the card's
    piece, makes the software part's updates, resets, outcomes and every judged set, the last the named one, and ends
    with cases.json's counts; the premise EQUAL, (L - H) / 64 reads a model; the full form's software part is E2K's
    committed part byte for byte;
  - the record and printed outputs agree, reading no definition and no judge. For each form: every hash of a
    definition the record carries, the cards' among them, is the record's; the box's sums name each run's kept
    files and log, (short form) every run's records and trace, (full form) the learner's records and trace, the six
    xbutil reports and the manifest's two files, and nothing else; the committed reports, logs, records.sha256 and
    manifest files are the bytes the sums name; each records.sha256 is one line naming records.bin with the
    expectation's hash, the model's, and where records.bin came back the sums give it the same; the sums' hashes of
    the kept reads and head are the expectation's; each report has every record, its replay read back the
    expectation's list, its guard intact and `late` 0; each learner run's operations are the script's, each taken,
    and its registers at the end the expectation's. The step's log: the image and its manifest by their SHA-256, the
    order file and cases.json the committed ones by theirs, the manifest's check OK and its control CONTROL-DETECTED
    as the two manifest files say, the bytes the form needs cases.json's, DATA_CLK 100 MHz read from the image, the
    card HEALTHY before and after with l-r8a's UUID loaded, each run's start line from its order row and piece, its
    run_piece and keep exit 0, its log's PASS line, its KEEP line IDENTICAL with its reads and head kept, (full
    form) each host-loaded run's records removed, no process holding the card's device files at the end, the sums'
    count, nothing STOPPED or REFUSED. The judge JSON PASS with its lines the printed output's. The printed output,
    line for line: each RUN line IDENTICAL in the order's order; the learner's 34 operations each taken, its bracket
    the report's and inside the expectation's window; 20 of 20 registers; the PROBE line at the cases' probe records,
    rank 64 and all 64 taps, each tap's card coefficient the model's and the software part's named set's; each
    model's READS at the premise's count (16,000 short, 200,000 full) at its epoch, flags 0; the short form's CONTROL
    s-changed SEEN at the cases' changed record (100,017) with two values that differ, the box's records of s-changed
    not s-whitened's; the PART line's counts the software part's; the JUDGE line and its 22 quoted lines, which end
    with the software verdict PASS and say the parts as stated (for the full form, docs/studies/e2k/judge-output.txt
    line for line); the VERDICT PASS; no line of a failure;
  - the control: one comment line of the definition changed makes each of the two judges' tests skip by that name,
    naming the other hash.

This file is the record's and is NOT named test_p0_* or test_gate_*.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The round's ledger, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the model's
    expectation, and the kept reads and heads only by the sums' SHA-256 against the expectation's and the cases'
    lists'. Each run's block hashes and its flags are in the box's hashes.json and in records.bin, left out: the
    card's flags are not held at all, and the READS lines' "flags 0" is held as printed;
  - what needs the card's records, its kept reads or the recordings: `e2k.check_run` itself (its block comparison,
    the reads and head field by field, the flags), the probe's solve (its card column is held as printed), every read
    against the statistics' (stats-*.bin left out), the control's first difference (held as printed, at the cases'
    record), and the experiment's part made from the card's reads (`e2k.card_part`, which the PART and JUDGE lines
    rest on). That part is not committed: the PART line's counts are held against the software part's, and the
    JUDGE line's quoted output against the experiment's judge run here on the software part, which is what the
    card's part prints when it is the software part, as the PART line says it is;
  - the premise's own work: the statistics' reads are not committed, and expect/<form>.json's EQUAL is held as
    written;
  - the pieces, schedules and replay lists as the box read them: they are held only by the cases' lists; the replay
    lists are made again here from cases.json, and the truth records each piece injected are not held at all;
  - the recordings: held by their payloads' SHA-256 in the listing against the experiment's committed listing, and
    by the card's read back; recordings.sha256's whole-file hashes are held against no file;
  - the host tree on the box: the step's log names its files by their SHA-256, held here only as the log's bytes, not
    against b43d5ea's files;
  - what is held only by a file's hash: each report's queue peak, least slack and the times of each operation; the
    steps' times; the card's power and temperatures; the box's free space. The bookings are not held at all;
  - the image itself: the step's logs name it and its manifest by their SHA-256, and its clock as the image declares
    it; no clock was read on the card;
  - docs/studies/CARD-e2k.md: no test reads the study, so a figure miscopied there from the record is seen only by
    reading the two side by side;
  - a change to the experiment's code (tests/test_e2k_drift.py, tests/test_e2k_judge.py, E2F's script, the
    statistics) or to E2K's or E2C's judge that changes what they print: the judges' tests then fail, not skip; only
    the definition's hash names the record stale;
  - whether the judges are right: their own gates are E2K's, in tests/test_e2k_card.py, tests/test_e2k_refusals.py,
    tests/test_e2k_judge.py and tests/test_e2k_drift.py, and E2C's, in tests/test_e2c_*.py. The short form's finding
    T4 NOT HELD is the experiment's finding, not a failure: the verdict is the instruments' alone.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.e2c import e2c as C2
from hw.e2k import e2k

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "e2k-card")
E2K_PART = os.path.join(ROOT, "docs", "studies", "e2k", "e2k-part.json")
E2K_OUTPUT = os.path.join(ROOT, "docs", "studies", "e2k", "judge-output.txt")
RECORDINGS = os.path.join(ROOT, "vectors", "e2k", "recordings.json")
# SHA-256 of the committed files, taken with hashlib when they were put in the tree, 2026-12-08. The two lists under
# cases/ are those the study cites as made before the card ran (CARD-e2k.md, CK9): 57398f74... and 5f95b334...
SHA256 = {
    "cases/full.sha256": "5f95b33418a0bff2a66413a8591cc29fc4bf579ea32737cb5c3ec637be78119b",
    "cases/full/cases.json": "2910207b82a2d9443a313980c87c877861ad27ea528c21a04b68fdd280739f33",
    "cases/full/expect/f-frozen-p0.json": "ce75b3ebba62f8843330666923d0bcf183a7c657f4b88b7720283ac0469c5ca1",
    "cases/full/expect/f-frozen-p1.json": "c3f45401f916a65b9c3fdee2f23cd6a9a19a8c26ec0e4ac0f1d8f6c73b316869",
    "cases/full/expect/f-learner-p0.json": "1e3ac8c5f4c4da3766cbf16e670acbcfe32ca8a8b1516787d3bbb482e249cacc",
    "cases/full/expect/f-named-p1.json": "51f2061a5827f8d8f63bad69fa2a776d3042a919750d6e6d7e5e95898c632e1b",
    "cases/full/expect/f-whitened-p0.json": "1a18a30a207f6ebdb7a47b0cfbfe16af2db3b715e142a7d427aa5853d900cb43",
    "cases/full/expect/f-whitened-p1.json": "0884da94998b11ba61c59f93a6072631775f0b873258e1f81da89742fd0c3add",
    "cases/full/expect/full.json": "87a938c1d5d64f76ae084753cb8ae42510edba03478ff02a1bcb9ac0ef4ba89f",
    "cases/full/frozen.blob": "1030a47af4a4de4054b6260fe1740651ec34f3b82a71b2a61ce79cf0b575e2d8",
    "cases/full/named-full.blob": "8da40bf10b4002282fedf304d264234c7f1f5334caa7779ff3aeee2260eecd01",
    "cases/full/order-full.txt": "4e6af2436139e12c5d7e052a134fd603b064b7e84e7b4e8e82f64bfc636b7741",
    "cases/full/recordings.sha256": "1713e30fb7942eca724337b18ebf0f9d0463fc8be5238142c72f79615b337f3e",
    "cases/full/script-full.json": "6d850c3a847bc0f86a8ee134483b79908ba66c57db568a780c11eb93a9e60515",
    "cases/full/software-full.json": "1bbaa26f62d045cfbefbfe3be5705f3aafa902e167c8c8372a7859fe64ef8860",
    "cases/full/whitened.blob": "724c2b46cb1b24c06c399babba882a29fb9cdff4693ad202c848065b7f7acfaa",
    "cases/short.sha256": "57398f746ba411ec78946586c2e5cb46eae9cb1329309da5643b7a101b3a666a",
    "cases/short/cases.json": "6fc4c8b2467a79057f44af0a33e69088275baf290a04bcea7c5723d6dab46e18",
    "cases/short/expect/s-changed.json": "c41a9354d5781229f260c235936605473f8e7e9a3ab274557567d792d030ecae",
    "cases/short/expect/s-frozen.json": "5003d6b3e5206d4b3bfd86a3f3c30a268cd5d61f11c5261ac0cb00a4a6659d54",
    "cases/short/expect/s-learner.json": "4530f3913b676b039ba50db102256ea9e0f08e5a93ff53d794080856603b0425",
    "cases/short/expect/s-whitened.json": "0667ba64b626b1c39fe7a0c3150847915d90dcd83b141df5322cfde651a5585c",
    "cases/short/expect/short.json": "d59c289d146e9a31114fdf1f44c3102c252e6229bd66faeaa671e7d5f8a5eb8a",
    "cases/short/frozen.blob": "1030a47af4a4de4054b6260fe1740651ec34f3b82a71b2a61ce79cf0b575e2d8",
    "cases/short/named-short.blob": "28df532cdf849be0f3afe26946d6f5361d02135ff03b0db53599d274bd10337d",
    "cases/short/order-short.txt": "d923367c2a74217fc96156a2ebdb6ca1d3d6953ad81b44f4b596675f5c245190",
    "cases/short/recordings.sha256": "29b821c524da326c72297ad9bfde116d745bb6d6f4ab946a302e7eebf388a68d",
    "cases/short/script-short.json": "6d850c3a847bc0f86a8ee134483b79908ba66c57db568a780c11eb93a9e60515",
    "cases/short/software-short.json": "fb149fc85cc8881a35b34d6f6700842b43f70fcc2b6061fdecbeda563a3deb94",
    "cases/short/whitened.blob": "724c2b46cb1b24c06c399babba882a29fb9cdff4693ad202c848065b7f7acfaa",
    "full/card-e2k-full.json": "e019e7105376fbf51a4a054a7f6e9577a473a528a6c4f94670f157849b04e72b",
    "full/compare-output.txt": "537d0b83b61fa5bba8b79bea2746fef65096ec3c0c0cac6d211f8baeb9fbabe4",
    "full/day.log": "d720fe5f0315d07d220a7e19c0f497738a70dc6b18afd5b18bfeb6a8578dc727",
    "full/manifest-check.txt": "0663f7b3117a5691d040976685b4f459fd373975d1c867d0e65953c3b81980cb",
    "full/manifest-control.txt": "6d3862854ac4400c1536040113dcc91ab005b286beea6c3adeb3653bf5f8e47f",
    "full/records-sha256.txt": "77875a8da612b2c36796123b4b92fcd931b5c1f83bb9b58ab7dcc6e932c31e2f",
    "full/runs/f-frozen-p0.log": "7731f18805e2a4d28b56475c4d4a41d16f7cbaaf2659447347b014d5129fc848",
    "full/runs/f-frozen-p0/records.sha256": "534c006f3755c8ab25d6acb848b01cb2e007e755a901fd88816a18135f503b82",
    "full/runs/f-frozen-p0/report.json": "2b887360ad95ad34b2edc1d514ff59e42d9faa0382f6d8ff1e83d3db9c8a725c",
    "full/runs/f-frozen-p1.log": "77dfe5f7195de0930bc5459168d20ea8d83e1feed36861cd11a9b31f5f1eb120",
    "full/runs/f-frozen-p1/records.sha256": "9ba75e101b47b6f0d9ebb0cd7678c79514be84c029c0e5721580ac764e209b5b",
    "full/runs/f-frozen-p1/report.json": "a685afb6117afba71b4498b9820fcbff6923841a2a14de60bfb66ff59530e814",
    "full/runs/f-learner-p0.log": "59ea2197e5a295f9f7c828d4e2c6038225adecf1f021695811052fd4695455c3",
    "full/runs/f-learner-p0/records.sha256": "fbfb1764a257e06ee2fb75a30c6f3a9ef7c223c28e8be2dbe1cedbefee17ba0f",
    "full/runs/f-learner-p0/report.json": "4c934e635b0456f4eab4c826ca8c180c8d8dd645ae837163cecfa563ed5ced95",
    "full/runs/f-named-p1.log": "2c790054e57d55ef589d9c78eb91db9c2f8f7bdae54ee0e6cf99deac7f6244b3",
    "full/runs/f-named-p1/records.sha256": "e63c0615d7a253063e72048b05d9c3d70425b75288fcedd7afd49a0e2c96a90d",
    "full/runs/f-named-p1/report.json": "37d67051f5ac7afb0dc6acb007e14f286eab5bab7d10ec4e6ca1b775329530bd",
    "full/runs/f-whitened-p0.log": "b45ac76bc9c0a6eadaec60b424902e803f4a2c50726177404e523b1b8de94e8a",
    "full/runs/f-whitened-p0/records.sha256": "7d91028a669c8cb8b15687ac232d08754135fe49f5156e8af53f14f97de96814",
    "full/runs/f-whitened-p0/report.json": "2b887360ad95ad34b2edc1d514ff59e42d9faa0382f6d8ff1e83d3db9c8a725c",
    "full/runs/f-whitened-p1.log": "e07c00fa04527f7a1078782261351c22e570890d31d7253dcbd9e080cf313e99",
    "full/runs/f-whitened-p1/records.sha256": "17f4fca0b75b7c0e7ca617d2ddc61048e99743d3a946047b843fc14263e0e341",
    "full/runs/f-whitened-p1/report.json": "7ed81a00ff5a47d48a42ea94a76a0e2f59da18ceb47f27c8ddf3e2a5474326dc",
    "short/card-e2k-short.json": "fe6f6c90c80daf05a9abc1f577583eaf3904b6cef00ff20557bf6a6516eee0a2",
    "short/compare-output.txt": "d98df63f01258d11531d0ac5167b3cd4bb0bac942aeb200d479a3abeba0ce48c",
    "short/day.log": "3bb20a1fb316092937f24e9139139b0526bab1f1932fa8bbb80d1a2d66d04f03",
    "short/manifest-check.txt": "0663f7b3117a5691d040976685b4f459fd373975d1c867d0e65953c3b81980cb",
    "short/manifest-control.txt": "6d3862854ac4400c1536040113dcc91ab005b286beea6c3adeb3653bf5f8e47f",
    "short/records-sha256.txt": "48c10d79520e1bcae2f2ff19988aef90a3a73900db5bc3485f30f4dd33c3aede",
    "short/runs/s-changed.log": "40e74bd6bdee86ac0b654fbcdd5fce3bc5dbb62a2e1fc04ba5fb54ba100c31d5",
    "short/runs/s-changed/records.sha256": "8086498c17752a406145ac3498dfae3a9e60fe51630b386870c1e6a6e79d6497",
    "short/runs/s-changed/report.json": "89358a3d338d9b327db1332fe723bcd9ed4e0e1d206be4f0703de88542893183",
    "short/runs/s-frozen.log": "d45124b3433eaf4692bb5589a30612033443e6ca308b1f1e673d4a74d6f9ec98",
    "short/runs/s-frozen/records.sha256": "99a65e5eaa00b69264930d3e7c6858baf7270e8f98de850a9a1cfef90545f842",
    "short/runs/s-frozen/report.json": "41963d332bbabb50797d4f8c4bb737ca5978ea28b394ac96a9c1fbde7b5cde16",
    "short/runs/s-learner.log": "d7f02d9c5f820ac74ab5ac899b3e3e9782a317fa91052c02a5e4041c4c5e491f",
    "short/runs/s-learner/records.sha256": "edf2173314194c9eb4b1ee8b67b7b56d11a875731dd4faa2718175c789443e28",
    "short/runs/s-learner/report.json": "775a4ba349f9344a5c378c278f8b4864bb0c3373c3ea48360d8ff2a95d9bf362",
    "short/runs/s-whitened.log": "3030d3f3e502f3b3b340e00cdc52eeb2bcf1ff5edf9c81fcb9e1e199a380c19c",
    "short/runs/s-whitened/records.sha256": "f68434ad87820c5d15a3ed712a142d89c5b3cb4ba9158dd5e5a3841ee133bd99",
    "short/runs/s-whitened/report.json": "a98847966ef816b8bdb9d3ebc4c4997ba3edb0fa3af57b507027c30c105b0b02",
}
# The definition the record was made under, the image and its manifest by their SHA-256, the commit the manifest names
# and the image's xclbin UUID, which the card held before and after each step (CARD-e2k.md, CK8 and CK9).
DEFINITION = "7f0620d66862ff9721f96a32e5035f30da723874182d28bb9ba14803f10eee85"
IMAGE = "cd0a60785ec4e69c0787179b2dfac5605fa107afac05834664760b39dea10f04"
MANIFEST = "5a3dfe3977477a543b6bc506f075f265955cc8455a178d9d0a72ae5d4689e609"
COMMIT = "174246a8e2be0f0e2e92477385e252b427c45c6e"
UUID = "A267C36F-9BB0-A846-B781-F0F43010B48C"
LINK = "/data/undertone-r9/image-l-r8a/undertone_hw.xclbin"
LINK_MANIFEST = "/data/undertone-r9/image-l-r8a/undertone_hw.manifest.txt"
HOST = "/data/undertone-r9/host-b43d5ea"
FORMS = ("short", "full")
MODELS = ("named", "frozen", "whitened")
XBUTIL = ["%s_%s.txt" % (when, report) for when in ("before", "after")
          for report in ("dynamic-regions", "electrical", "thermal")]
MANIFEST_FILES = ["manifest-check.txt", "manifest-control.txt"]
KEPT = ("records.sha256", "reads.bin", "head.bin", "hashes.json", "report.json")
GRID, HEAD, TAPS, REGISTERS, OPERATIONS = 64, 64, 64, 20, 34
OK_MANIFEST = ("OK manifest: the image's SHA-256 and kernel clock are the manifest's, and it names the commit asked "
               "for, %s" % COMMIT)
CONTROL_DETECTED = "CONTROL-DETECTED both planted manifests refused by name, and the right one accepted"
RUN = ("== E2K RUN %s: IDENTICAL, every record the model's; its kept reads and head the model's; its replay read back "
       "its list's")
OP = "   %s op %d %s(%d): taken, the model's taken; bracket [%d, %d] inside [%d, %d]; margin left %d"
PROBE = ("== E2K PROBE %s: records %d to %d: the windows rank 64; the set solved from the card's own score words is "
         "the model's named set at all 64 taps; it gives the card's score at all %d records")
TAP = r"^   tap +(\d+): card (-?\d+), model (-?\d+)$"
READS = "== E2K READS %s: %d reads, each the continuous stream's, epoch %d, flags 0"
CONTROL = (r"^== E2K CONTROL s-changed: SEEN: one sample of %s changed \(stream index %d\) gives records the same as "
           r"s-whitened's to record %d, and different there, score (-?\d+) where s-whitened's is (-?\d+), as "
           r"predicted$")
PART = ("== E2K PART: the experiment's part on the card's reads is the software part's, entry by entry and check by "
        "check; the instruments' verdict PASS, the software's; found of %d: %s")
JUDGE = (r"^== E2K JUDGE: the experiment's judge \(tests/test_e2k_judge\.py\) on the card's part printed its output on "
         r"the software part byte for byte, (\d+) lines, and returned (\d+), as it did there:$")
QUOTED = "   "
SOFTWARE_VERDICT = "== E2K SOFTWARE VERDICT: PASS"
AS_STATED = "  the parts against the experiment as stated: as stated"
# Each phrase a line of E2K's judge, E2C's lines it calls, or the experiment's judge prints only when something failed.
# "OUTSIDE" alone is not one: the experiment's finding T2 says "the named model OUTSIDE" when it holds; nor is
# "NOT HELD", a finding that is not in the verdict.
FAILED_WORDS = ("NOT AS IT", "NOT the model's", "NOT the software's", "NOT RUN", "NOT SEEN", "NOT AS STATED", "DIFFER",
                "OUTSIDE its", "se OUTSIDE", "report.json has no", "no learner registers", "no set solved",
                "does not give", "condition not met", "REFUSED", "could not", "not every model", "FAIL")
STALE = "E2K-CARD-STALE"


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
    """A SHA256SUMS (`sha256sum` in text mode, "<hash>  <path>") as {path: hash}."""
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
    out = [tuple(line.split(" ")) for line in lines("cases/%s/order-%s.txt" % (form, form))]
    assert out and all(len(r) == 6 and r[4] in ("learn", "load") for r in out), form
    return out


def info_of(form):
    return loaded("cases/%s/cases.json" % form)["forms"][form]


def expected(form, name):
    return loaded("cases/%s/expect/%s.json" % (form, name))


def software_of(form):
    return loaded("cases/%s/software-%s.json" % (form, form))


def entry(part, model, g=None):
    found = [e for e in part["entries"] if e["model"] == model and e["g"] == g]
    assert len(found) == 1, (model, g)
    return found[0]


def named_entry(part):
    (model, g), = part["named"].items()
    return entry(part, model, g)


def found_clause(part):
    """The PART line's counts, each entry's found as the part holds it."""
    return ", ".join("%s%s %d" % (e["model"], "" if e["g"] is None else " g=%d" % e["g"], e["found"])
                     for e in part["entries"])


def judged_files():
    """Every committed file that names the definition it was made under: what the judges' tests read."""
    out = []
    for form in FORMS:
        out += ["cases/%s/cases.json" % form, "cases/%s/software-%s.json" % (form, form),
                "cases/%s/expect/%s.json" % (form, form), "%s/card-e2k-%s.json" % (form, form)]
        out += ["cases/%s/expect/%s.json" % (form, r[0]) for r in rows(form)]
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


def check_day(form, count):
    """A step's log: its first line, the form's, from the host tree at b43d5ea, every run; the image and its manifest
    named by their SHA-256 and paths, and the order file and cases.json the committed ones by theirs; the manifest's
    check OK and its control CONTROL-DETECTED, each refusal by its name; the bytes the form needs cases.json's; DATA_CLK
    100 MHz read from the image; each xbutil report exit 0, the card HEALTHY before and after with l-r8a's UUID loaded;
    no process holding the card's device files at the end; the box's sums of the run folder `count` files; nothing
    STOPPED or REFUSED; the log's last line its end."""
    info = info_of(form)
    day = lines(form + "/day.log")
    assert re.match(r"^== \d\d:\d\d:\d\d E2K on the card, the %s form, at /data/undertone-r9/e2k/run-%s-\d{6}; host "
                    r"tree %s; image \S+; cases \S+; recordings \S+; runs: all$" % (form, form, re.escape(HOST)),
                    day[0]), day[0]
    box = hashed(day)
    assert box.get(LINK) == IMAGE and box.get(LINK_MANIFEST) == MANIFEST, form
    for name in ("order-%s.txt" % form, "cases.json"):
        assert [h for path, h in box.items() if path.endswith("/" + name)] == \
            [digest("cases/%s/%s" % (form, name))], "%s: the box's %s is not the committed one" % (form, name)
    assert OK_MANIFEST in day and CONTROL_DETECTED in day, form
    assert [line for line in day if line.startswith("control: ")] == [
        "control: the image with its own manifest: accepted",
        "control: the manifest with its hash changed: MANIFEST-HASH: the image's SHA-256 is %s; the manifest says "
        "0%s" % (IMAGE, IMAGE[1:]),
        "control: the manifest with its clock changed: MANIFEST-CLOCK: the image carries a kernel clock of 100 MHz; "
        "the manifest says 101"], form
    free = [line for line in day if line.startswith("/data: ")]
    assert len(free) == 1 and re.match(r"^/data: \d+ bytes free; the form needs %d; a record is %d bytes$" % (
        info["box_needs_bytes"], loaded("cases/%s/cases.json" % form)["record_bytes"]), free[0]), free
    clocks = [re.sub(r"\s+", " ", line.strip()) for line in day]
    assert clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz", form
    for name in XBUTIL:
        assert "%s %s exit 0" % tuple(name[:-len(".txt")].split("_", 1)) in day, (form, name)
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, form
    assert [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")] == ["Xclbin UUID: " + UUID] * 2
    at = day.index("processes holding the card's device files:")
    assert day[at + 1] == "SHA256SUMS: %d files" % count, form
    assert not [line for line in day if "STOPPED" in line or "REFUSED" in line], form
    assert re.match(r"^== \d\d:\d\d:\d\d end$", day[-1]), form
    return day


def test_e2k_card_record_the_files_are_the_ones_the_card_day_left():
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


def test_e2k_card_record_the_trees_e2k_judge_says_of_each_run_what_its_committed_output_says():
    """For each form: the layout the committed cases hold (`e2k.layout_of_folder`) gives again, by `e2k.runs_of`, the
    committed order (`e2k.read_order`) line for line, the box's records budget (`e2k.box_records`), the frames of all
    runs, and the learner's end counts (E2C's `end_counts`) cases.json gives. For each run: its model `e2k.model_of`'s;
    its piece (`e2k.case_piece`) the expectation's first frame and frames; its replay list made again (`e2k.replay_of`,
    and for s-changed the held piece's list with the changed recording in its place, tiled by `e2k.check_replay`) the
    expectation's and the card's read back; what `e2k.check_run` reads that the record carries: `e2k.run_end` of its
    report "pass", every record, its log's PASS line, the replay's guard intact, the records' hash the box took the
    expectation's, the kept reads and head by the sums' hashes the expectation's; and `e2k.run_line` of it the printed
    RUN line, the RUN lines in the order's order. For each learner run, E2C's `ops_lines` and `registers_lines`, given
    the committed report and expectation, print the lines after its RUN line word for word, failing nothing; then its
    PROBE line at the cases' probe records, its 64 taps' model coefficients `e2k.coefficients` of the named set, the
    card's the same. The named set is the one `e2k.named_of` packs from the software part, its `e2k.blob_hash` the
    cases'; the frozen and whitened blobs are the experiment's (`test_e2k_drift.facts`). Skips by name, E2K-CARD-STALE,
    once the definition is not the record's. It cannot see `check_run`'s own work (the records block by block, the
    kept reads and head field by field, the flags), the probe's solve, the reads against the statistics', or the
    control's first difference: those need the card's records, kept reads or the recordings, which are not committed.
    """
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    for form in FORMS:
        cases = os.path.join(FOLDER, "cases", form)
        lay, info = e2k.layout_of_folder(cases, form)
        order = e2k.read_order(cases, form)
        made = e2k.runs_of(lay)
        assert [e2k.order_line(r) for r in order] == [e2k.order_line(r) for r in made] == \
            lines("cases/%s/order-%s.txt" % (form, form)), "the judge no longer makes %s's order" % form
        assert e2k.box_records(lay, made) == (info["box_kept_records_bytes"], info["box_largest_removed_bytes"])
        assert sum(e2k.case_piece(lay, r["case"]).frames for r in made) == info["frames"], form
        learner, held = e2k.pieces_of(lay)
        assert C2.end_counts(lay["plan"], learner[0].frames) == info["end_counts"], form
        named = data("cases/%s/named-%s.blob" % (form, form))
        assert e2k.named_of(software_of(form)) == named and e2k.blob_hash(named) == info["named_sha256"], form
        facts = e2k.D.facts()
        assert data("cases/%s/frozen.blob" % form) == facts["frozen_blob"], form
        assert data("cases/%s/whitened.blob" % form) == facts["whitened_blob"], form
        box = sums(form + "/records-sha256.txt")
        out = lines(form + "/compare-output.txt")
        printed = []
        for r in order:
            name = r["name"]
            exp = expected(form, name)
            report = loaded("%s/runs/%s/report.json" % (form, name))
            log = [x for x in lines("%s/runs/%s.log" % (form, name)) if x.strip()]
            assert e2k.model_of(r) == exp["model"], name
            pc = e2k.case_piece(lay, r["case"])
            assert (pc.first, pc.frames) == (exp["first"], exp["frames"]), name
            rep = e2k.replay_of(lay, held[0] if r["case"].endswith("/changed") else pc)
            if r["case"].endswith("/changed"):
                ch = info["changed"]
                row = [e for e in lay["listing"] if e["file"] == ch["replaces"]]
                assert len(row) == 1 and ch["replaces"] in [x["file"] for x in rep["recordings"]], name
                rep = {"frames": rep["frames"], "recordings": [
                    {"file": ch["file"], "payload_sha256": ch["payload_sha256"]} if x["file"] == ch["replaces"] else x
                    for x in rep["recordings"]]}
                e2k.check_replay(lay, pc, rep, lay["listing"] + [dict(row[0], file=ch["file"],
                                                                      payload_sha256=ch["payload_sha256"])])
            assert report["replay"]["read_back_sha256"] == exp["replay_sha256"] == \
                [x["payload_sha256"] for x in rep["recordings"]], "%s: not its replay list" % name
            assert e2k.run_end(report) == "pass", name
            assert report["records"] == report["run"]["records"] == exp["frames"], name
            assert log and log[-1].startswith("PASS host.run_case"), name
            assert report["replay"]["guard_intact"] is True, name
            assert data("%s/runs/%s/records.sha256" % (form, name)) == ("%s  records.bin\n" % exp["sha256"]).encode()
            assert box.get(name + "/records.bin", exp["sha256"]) == exp["sha256"], name
            assert (box[name + "/reads.bin"], box[name + "/head.bin"]) == (exp["reads_sha256"], exp["head_sha256"])
            line = e2k.run_line({"name": name, "ok": True, "why": []})
            printed.append(line)
            if r["kind"] == "learn":
                op_lines, ops_bad = C2.ops_lines(name, exp, report)
                reg_lines, regs_bad = C2.registers_lines(name, exp, report)
                assert ops_bad is None, ops_bad
                assert regs_bad is None, regs_bad
                mine = [QUOTED + x for x in op_lines + reg_lines]
                assert out.count(line) == 1, "the judge no longer prints %s's RUN line as it did" % name
                at = out.index(line) + 1
                assert out[at:at + len(mine)] == mine, "the judge no longer says of %s's report what it printed" % name
                first, count = info["probe"]
                assert out[at + len(mine)].startswith("== E2K PROBE %s: records %d to %d: " % (
                    name, first, first + count - 1)), out[at + len(mine)]
                taps = tap_lines(out, at + len(mine) + 1)
                want = e2k.coefficients(named)
                assert [t[0] for t in taps] == list(range(len(want))) == list(range(TAPS)), form
                assert [t[2] for t in taps] == want == [t[1] for t in taps], form
        assert [line for line in out if line.startswith("== E2K RUN ")] == printed, \
            "the judge no longer says of %s's runs what its committed output says" % form


def test_e2k_card_record_the_experiments_judge_on_the_software_part_prints_what_the_card_part_printed():
    """For each form: `e2k.verdict_of` of the committed software part is PASS with no reason; the experiment's judge,
    `tests/test_e2k_judge.py` through `e2k.judge_output`, run here on the software part, prints the lines the card's
    JUDGE line quotes, byte for byte (`e2k.judge_differs`, given the quoted output and the code the JUDGE line gives,
    finds no clause), as many lines as the JUDGE line says, and returns 0; for the full form that output is
    docs/studies/e2k/judge-output.txt byte for byte (`e2k.against_output` finds no line). Skips by name,
    E2K-CARD-STALE, as above. It cannot see the card's part: `e2k.card_part` made it from the card's records and reads
    and the recordings, none committed, and the card's JSON keeps only the judge's lines. The quoted output is held to
    what the software part prints, which is what the card's part prints when it is the software part's, entry by
    entry, as its PART line says (the next test holds that line's counts to the software part's)."""
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    for form in FORMS:
        software = software_of(form)
        assert e2k.verdict_of(software) == ("PASS", []), form
        text, code = e2k.judge_output([software], form)
        out = lines(form + "/compare-output.txt")
        at = [i for i, line in enumerate(out) if line.startswith("== E2K JUDGE: ")]
        assert len(at) == 1, form
        m = re.match(JUDGE, out[at[0]])
        assert m, out[at[0]]
        quoted = out[at[0] + 1:-1]
        assert all(x.startswith(QUOTED) for x in quoted) and len(quoted) == int(m.group(1)), form
        card = "".join(x[len(QUOTED):] + "\n" for x in quoted)
        assert e2k.judge_differs(card, int(m.group(2)), text, code) == [], \
            "the experiment's judge no longer prints on %s's software part what the card's part printed" % form
        assert code == 0 and len(text.rstrip("\n").split("\n")) == int(m.group(1)), form
        if form == "full":
            with open(E2K_OUTPUT, "rb") as f:
                committed = f.read()
            assert text.encode("utf-8") == committed and e2k.against_output(text, committed.decode("utf-8")) is None


def test_e2k_card_record_the_models_side_is_what_was_hashed_before_the_card():
    """Reads no definition and no judge. For each form: each committed file under cases/<form>/ has the SHA-256 its
    form's list, made from b43d5ea before the card ran, gives it, and the list names beside them exactly the files the
    record leaves out (each run's .reads and .head, the short form's two .records, the statistics' reads and the
    training frames, each case's piece, schedule and replay list, and the noise table); the expectations committed
    are each run's of the order and the premise, and nothing else; each expectation is its order row's run, its kept
    reads, head and records the files the list hashed, its flags 0 and its blocks its records'; each run's replay list
    is the listing's recordings that tile its piece, in order, the changed one in s-changed's at the cases' record;
    the listing is vectors/e2k/recordings.json's, and recordings.sha256 names each recording and the changed one; the
    software part is this layout's and names the cases' named set; the learner's expectation, the model's run of the
    card's piece, makes the software part's updates, resets, outcomes and every judged set, the last the named one,
    and ends with cases.json's counts; s-changed's expectation is not s-whitened's, its first 64 records the same; the
    premise EQUAL, (L - H) / 64 reads a model. The full form's software part is docs/studies/e2k/e2k-part.json byte
    for byte; once E2K's record is made again under a later definition (round 10's), the same in every key but
    spec_sha256, its own the card day's. It cannot see that the lists are the ones made before the card: their hashes are held only by SHA256,
    as the study gives them (57398f74..., 5f95b334...), and the files that are not committed only by those lists."""
    with open(RECORDINGS, encoding="utf-8") as f:
        recordings = json.load(f)["forms"]
    for form in FORMS:
        prefix = "cases/%s/" % form
        names_listed = listed("cases/%s.sha256" % form)
        mine = sorted(n[len(prefix):] for n in SHA256 if n.startswith(prefix))
        for name in mine:
            assert names_listed.get(name) == SHA256[prefix + name], "%s%s is not what was hashed" % (prefix, name)
        order = rows(form)
        names = [r[0] for r in order]
        assert sorted(n for n in mine if n.startswith("expect/")) == \
            sorted("expect/%s.json" % n for n in names + [form]), form
        left = {"table.json", "expect/train-%s.bin" % form} | {"expect/stats-%s-%s.bin" % (form, m) for m in MODELS}
        left |= {"expect/%s.%s" % (n, kind) for n in names for kind in ("reads", "head")}
        left |= {"%s/%s" % (r[1], f) for r in order for f in ("piece.json", "schedule.json", "replay.json")}
        if form == "short":
            left |= {"expect/s-whitened.records", "expect/s-changed.records"}
        assert sorted(names_listed) == sorted(set(mine) | left), form
        info = info_of(form)
        changed = info["changed"]
        assert info["runs"] == names and info["listing"] == recordings[form], form
        files = sums(prefix + "recordings.sha256")
        assert sorted(files) == sorted([e["file"] for e in info["listing"]] + ([changed["file"]] if changed else []))
        assert info["recordings"] == len(files) and (changed is None) == (form == "full"), form
        software = software_of(form)
        assert (software["name"], software["seed"], software["length"], software["A"], software["B"]) == \
            (form, info["seed"], info["L"], info["H"], info["B"]), form
        assert [{k: e[k] for k in ("file", "first", "frames", "payload_sha256")} for e in software["recordings"]] \
            == info["listing"], "the software part is not this layout's"
        assert named_entry(software)["blob_sha256"] == info["named_sha256"], form
        premise = expected(form, form)
        assert premise == {"form": form, "premise": "EQUAL", "spec_sha256": DEFINITION,
                           "reads": dict((m, (info["L"] - info["H"]) // GRID) for m in MODELS)}, premise
        script = loaded(prefix + "script-%s.json" % form)
        for name, case, blob, epoch, kind, script_name in order:
            exp = expected(form, name)
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"], exp["kind"]) == \
                (name, case, blob, int(epoch), kind), name
            assert (names_listed["expect/%s.reads" % name], names_listed["expect/%s.head" % name]) == \
                (exp["reads_sha256"], exp["head_sha256"]), "%s: its kept reads or head are not what was hashed" % name
            assert names_listed.get("expect/%s.records" % name, exp["sha256"]) == exp["sha256"], name
            assert exp["records"] == exp["frames"] and exp["flags"] == 0, name
            assert len(exp["blocks"]) == -(-exp["records"] // exp["block"]), name
            tiles = [e for e in info["listing"] if exp["first"] <= e["first"] < exp["first"] + exp["frames"]]
            at = exp["first"]
            for e in tiles:
                assert e["first"] == at, name
                at += e["frames"]
            assert at == exp["first"] + exp["frames"], "%s: its recordings do not tile its piece" % name
            want = [e["payload_sha256"] for e in tiles]
            if case.endswith("/changed"):
                assert changed["file"] in files and changed["record"] == changed["stream_index"] - exp["first"]
                want = [changed["payload_sha256"] if e["file"] == changed["replaces"] else e["payload_sha256"]
                        for e in tiles]
                assert want != [e["payload_sha256"] for e in tiles], name
            assert exp["replay_sha256"] == want, "%s: not the recordings that tile its piece" % name
            if kind == "learn":
                assert exp["first"] == 0 and script_name == "script-%s.json" % form, name
                assert exp["script"] == script and len(script) == OPERATIONS and exp["windows"] == info["windows"]
                assert exp["outcomes"] == [None] * OPERATIONS, name
                assert [(u["u"], u["counts"][0], u["counts"][1], u["outcome"]) for u in exp["updates"]] == \
                    [tuple(u) for u in software["updates"]], name
                assert [(x["r"], x["made"]) for x in exp["resets"]] == [tuple(x) for x in software["resets_made"]]
                assert [(o["after"], o["op"], o["arg"], w) for o, w in zip(exp["script"], exp["outcomes"])] == \
                    [tuple(o) for o in software["outcomes"]], name
                sets = dict((u["u"], u["blob_sha256"]) for u in exp["updates"])
                judged = [e for e in software["entries"] if e["model"] == named_entry(software)["model"]]
                assert judged and all(sets[e["u"]] == e["blob_sha256"] for e in judged), name
                assert exp["updates"][-1]["blob_sha256"] == info["named_sha256"], name
                assert exp["end"]["counts"] == info["end_counts"], name
        if form == "short":
            whitened, control = expected(form, "s-whitened"), expected(form, "s-changed")
            assert (changed["against"], changed["field"], changed["replaces"] in files) == ("s-whitened", "score", True)
            assert control["sha256"] != whitened["sha256"] and control["head_sha256"] == whitened["head_sha256"]
            assert HEAD <= changed["record"] < control["records"], changed
    with open(E2K_PART, "rb") as f:
        e2k = f.read()
    card = data("cases/full/software-full.json")
    if card != e2k:
        # Restated by the lead in round 10 (2026-12-10): E2K's record was made again under round 10's definition, and
        # put_records_r10.py wrote it only after holding every key but spec_sha256 to the one it replaced. The card's
        # copy keeps the card day's definition; the rest is E2K's record, key for key.
        mine, theirs = json.loads(card), json.loads(e2k)
        assert mine["spec_sha256"] == DEFINITION and theirs["spec_sha256"] != DEFINITION, \
            "the full form's software part is not E2K's record"
        del mine["spec_sha256"], theirs["spec_sha256"]
        assert mine == theirs, "the full form's software part is not E2K's record in every key but the definition's"


def test_e2k_card_record_the_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. For each form: every hash of a definition the record carries is the record's,
    the card's identity in each report among them; the box's sums name each run's kept files and log, (short form)
    every run's records and trace, (full form) the learner's records and trace, the six xbutil reports and the
    manifest's two files, and nothing else; the committed reports, logs, records.sha256 and manifest files are the
    bytes the sums name; each records.sha256 is one line naming records.bin with the expectation's hash, the model's,
    and where records.bin came back the sums give it the same; the sums' hashes of the kept reads and head are the
    expectation's; each report has every record, its replay read back the expectation's list, its guard intact and
    `late` 0; each learner run's operations are the expectation's script and the committed script's, each outcome the
    model's, and its registers at the end the expectation's. The step's log (`check_day`, and each run's start line
    from its order row, piece and learner's sizes, run_piece and keep exit 0, its log's PASS line, KEEP IDENTICAL with
    its reads and head kept, the full form's host-loaded records removed); the manifest files' lines in it; the judge
    JSON PASS, its lines the printed output's. The printed output, line for line: RUN lines IDENTICAL in the order's
    order; each learner operation taken, its bracket the report's and inside its window; 20 of 20 registers; the
    PROBE line at the cases' probe, rank 64, all 64 taps and its records, the software part's probe the same, each
    tap's card coefficient the model's and the software part's named set's; each model's READS at the premise's count
    and its epoch, flags 0; the short form's CONTROL SEEN at the cases' record with two values that differ, the box's
    records of s-changed not s-whitened's; the PART line's counts the software part's; the JUDGE line and its quoted
    lines, the software verdict PASS and the parts as stated (for the full form, E2K's committed judge output line for
    line); the VERDICT PASS; no line of a failure. It cannot see the records themselves, the flags, the control's two
    values against the model's runs, the times, power and temperatures of the log, nor the image beyond its SHA-256."""
    for form in FORMS:
        info = info_of(form)
        order = rows(form)
        names = [r[0] for r in order]
        learn = [r[0] for r in order if r[4] == "learn"]
        assert len(learn) == 1, form
        software = software_of(form)
        premise = expected(form, form)
        record = loaded("%s/card-e2k-%s.json" % (form, form))
        out = lines(form + "/compare-output.txt")
        specs = [loaded("cases/%s/cases.json" % form)["spec_sha256"], software["spec_sha256"], premise["spec_sha256"],
                 record["spec_sha256"]] + [expected(form, n)["spec_sha256"] for n in names] + \
            [loaded("%s/runs/%s/report.json" % (form, n))["identity"]["spec_hash"] for n in names]
        assert specs == [DEFINITION] * len(specs), "%s: the record names another definition" % form
        box = sums(form + "/records-sha256.txt")
        whole = names if form == "short" else learn
        assert sorted(box) == sorted(["%s/%s" % (n, k) for n in names for k in KEPT] + [n + ".log" for n in names]
                                     + ["%s/%s" % (n, k) for n in whole for k in ("records.bin", "trace.json")]
                                     + XBUTIL + MANIFEST_FILES), form
        day = check_day(form, len(box))
        for name in MANIFEST_FILES:
            assert digest("%s/%s" % (form, name)) == box[name], name
            assert all(line in day for line in lines("%s/%s" % (form, name))), name
        assert [m.group(1) for m in (re.match(r"^== \d\d:\d\d:\d\d ([\w-]+): ", line) for line in day) if m] == names
        assert record == {"form": form, "verdict": "PASS", "lines": out, "failed": [], "spec_sha256": DEFINITION}
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], form
        i = 0
        for name, case, blob, epoch, kind, script in order:
            exp = expected(form, name)
            report = loaded("%s/runs/%s/report.json" % (form, name))
            for kept in ("report.json", "records.sha256"):
                assert digest("%s/runs/%s/%s" % (form, name, kept)) == box["%s/%s" % (name, kept)], (name, kept)
            assert digest("%s/runs/%s.log" % (form, name)) == box[name + ".log"], name
            assert data("%s/runs/%s/records.sha256" % (form, name)) == \
                ("%s  records.bin\n" % exp["sha256"]).encode("ascii"), "%s: not the model's records" % name
            if name in whole:
                assert box[name + "/records.bin"] == exp["sha256"], name
            assert (box[name + "/reads.bin"], box[name + "/head.bin"]) == (exp["reads_sha256"], exp["head_sha256"]), \
                "%s: its kept reads or head are not the model's" % name
            assert report["records"] == report["run"]["records"] == report["run"]["frames"] == exp["records"], name
            rep = report["replay"]
            assert (rep["read_back_sha256"], rep["recordings"], rep["frames"]) == \
                (exp["replay_sha256"], len(exp["replay_sha256"]), exp["frames"]), name
            assert rep["guard_intact"] is True and rep["late"] == 0 and rep["bytes"] == rep["declared"], name
            run_log = lines("%s/runs/%s.log" % (form, name))
            tail = "; %d learner operation(s), 0 refused by name" % OPERATIONS if kind == "learn" else ""
            assert len(run_log) == 1 and re.match(r"^PASS host\.run_case: %d records of %d frames written to \S+/%s%s$"
                                                  % (exp["frames"], exp["frames"], re.escape(name), re.escape(tail)),
                                                  run_log[0]), run_log
            at = [k for k, line in enumerate(day) if re.match(r"^== \d\d:\d\d:\d\d %s: " % re.escape(name), line)]
            assert len(at) == 1, name
            at = at[0]
            head = r"^== \d\d:\d\d:\d\d %s: %s, %d frames, blob %s, epoch %d, replay \S+/%s/replay\.json" % (
                re.escape(name), re.escape(case), exp["frames"], re.escape(blob), int(epoch), re.escape(case))
            if kind == "learn":
                caps = report["learner"]["caps"]
                assert caps["update_frames"] == info["plan"]["update_frames"], name
                head += r", --learn \S+/%s --count-bits %d --update-frames %d" % (
                    re.escape(script), caps["count_bits"], caps["update_frames"])
            assert re.match(head + "$", day[at]), day[at]
            rb = loaded("cases/%s/cases.json" % form)["record_bytes"]
            assert day[at + 1:at + 5] == [
                "%s run_piece exit 0" % name, run_log[0],
                "KEEP %s: IDENTICAL, %d records, every block the model's; %d reads and %d head records kept"
                % (name, exp["records"], exp["frames"] // GRID, HEAD),
                "%s keep exit 0; records.bin %d bytes for %d records of %d" % (name, rb * exp["records"],
                                                                                exp["records"], rb)], name
            if name in whole:
                assert day[at + 5].startswith("== "), day[at + 5]
            else:
                assert re.match(r"^%s records\.bin and trace\.json removed, %d and \d+ bytes$" % (
                    re.escape(name), rb * exp["records"]), day[at + 5]), day[at + 5]
            assert out[i] == RUN % name, out[i]
            i += 1
            if kind != "learn":
                continue
            ops = report["learner"]["ops"]
            assert [(o["k"], o["op"], o["arg"], o["after"]) for o in ops] == \
                [(k, o["op"], o["arg"], o["after"]) for k, o in enumerate(exp["script"])] == \
                [(k, o["op"], o["arg"], o["after"]) for k, o in enumerate(loaded("cases/%s/%s" % (form, script)))]
            assert [o["outcome"] for o in ops] == exp["outcomes"] == [None] * OPERATIONS, name
            for k, (o, (lo, hi)) in enumerate(zip(ops, exp["windows"])):
                before, after = o["next_index_before"], o["next_index_after"]
                assert lo <= before <= after <= hi, (name, k)
                assert out[i] == OP % (name, k, o["op"], o["arg"], before, after, lo, hi, hi - after), out[i]
                i += 1
            end = report["learner"]["end"]
            assert all(end[key] == value for key, value in exp["end"].items()), "%s: not the model's registers" % name
            assert out[i] == "   %s registers at the end: %d of %d the model's" % (name, REGISTERS, REGISTERS), out[i]
            first, count = info["probe"]
            assert software["probe"] == {"records": count, "rank": TAPS, "exact": True, "equals_named": True}
            assert software["probe_stretch"] == [first, first + count], form
            assert out[i + 1] == PROBE % (name, first, first + count - 1, count), out[i + 1]
            taps = tap_lines(out, i + 2)
            assert [t[0] for t in taps] == list(range(TAPS)), form
            assert [t[1] for t in taps] == [t[2] for t in taps] == named_entry(software)["coefficients"], form
            i += 2 + TAPS
        assert out[i:i + len(MODELS)] == [READS % (m, premise["reads"][m], info["named_epoch"] if m == "named" else 0)
                                          for m in MODELS], form
        i += len(MODELS)
        if form == "short":
            ch = info["changed"]
            m = re.match(CONTROL % (re.escape(ch["replaces"]), ch["stream_index"], ch["record"] - 1), out[i])
            assert m and m.group(1) != m.group(2), out[i]
            assert box["s-changed/records.bin"] != box["s-whitened/records.bin"], form
            i += 1
        assert out[i] == PART % (software["n"], found_clause(software)), out[i]
        m = re.match(JUDGE, out[i + 1])
        assert m and int(m.group(2)) == 0, out[i + 1]
        quoted = out[i + 2:i + 2 + int(m.group(1))]
        assert len(quoted) == int(m.group(1)) == 22 and all(x.startswith(QUOTED) for x in quoted), form
        assert quoted[1].startswith("%s  part %s, seed %d: %d held-out injections of e0 from %d, " % (
            QUOTED, form, info["seed"], software["n"], info["H"])), quoted[1]
        assert QUOTED + AS_STATED in quoted and quoted[-1] == QUOTED + SOFTWARE_VERDICT, form
        if form == "full":
            with open(E2K_OUTPUT, encoding="utf-8", newline="") as f:
                assert [x[len(QUOTED):] for x in quoted] == f.read().rstrip("\n").split("\n"), form
        i += 2 + len(quoted)
        assert out[i:] == ["== E2K VERDICT %s: PASS" % form], out[i:]


def test_e2k_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the two skips above. The definition's hash is taken over its bytes, so one comment line changed
    is another definition. Under that hash each judge's test, called as it is, must skip by the name E2K-CARD-STALE,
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
    for test in (test_e2k_card_record_the_trees_e2k_judge_says_of_each_run_what_its_committed_output_says,
                 test_e2k_card_record_the_experiments_judge_on_the_software_part_prints_what_the_card_part_printed):
        with pytest.raises(pytest.skip.Exception) as skipped:
            test()
        reason = str(skipped.value)
        # Round 10: the reason names the definition its record file holds. While the record is current that is the
        # tree's; once the definition has moved past it, it is the record's own, so it is read from the file named.
        named = reason[len(STALE) + 2:].split(" names the definition ")[0]
        recorded = str(loaded(named).get("spec_sha256"))[:12]
        assert reason.startswith(STALE + ":") and other[:12] in reason and recorded in reason, reason
        print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
