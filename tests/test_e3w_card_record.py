"""Stage E3 with the learner that whitens, E3W, on the card, its committed record, held: the committed files are still
those the day left, the tree's judges say of the record what their committed outputs say, and the record says what
those outputs say.

The card day was the lead's, on 2026-12-15 on the box's U50 (docs/studies/CARD-v11.md, day D11; the experiment is
parcel E3W's, docs/model/e3w.md), from the host tree exported at 4f2a80f, under the definition 2f704b5f..., round 10's,
on one image: img-v11a, s16x1, the full link of d12f8e5, DATA_CLK 100 MHz. One step, E3W's full form, run on the box
from 09:32:14 to 09:49:58 by hw/e3w/box_e3w.sh on E3's recordings replayed from the card's HBM: 48 runs, twelve at each
of four stations (MPP, CDM, HDH, SRN), in the order file's order. At each station: the learner that whitens (`-w-`,
the station's committed order) and v1.0's learner (`-v-`, order 0), each from the blank set over the learner's piece,
named at the update and committed, its records kept; the named set and v1.0's set loaded at the learned epoch over the
pieces p1 to p3; the matched filter of e0 over p0 to p3. The run folder was copied back to the desktop, checked there
against the box's SHA256SUMS, and judged there, from 11:02:12 to 11:17:27, by
`python hw/e3w/e3w.py compare <cases> <runs> --form full --data <recordings>`, which printed
`== E3W VERDICT full: PASS`. The gate cannot run the day again: it needs the card, and the runs' records and the
recordings are not committed.

What the card's part rests on: bit identity, the model's authority (D0 section 2). Every record of every run the
model's, by its SHA-256 against the model's expectation, and its kept reads and head the model's; each learner's three
operations taken at the model's records, its order in force before the update's naming, its registers at the end the
model's; the set solved from each learner's own score words the set the software part names; each model's card reads
the statistics' reads of the continuous held-out stretch at every station. The sensitivity readings, E3W's stations,
MPP REACHES, CDM AHEAD, HDH SHORT and SRN SHORT (the named model against the matched filter), are E3W's software result
(docs/studies/e3w/, its full run of 2026-12-14) given again by the card's records word for word: the experiment's part
made from the card's reads was each station's software part key for key, and the experiment's judge on the four
printed its output on the software parts byte for byte. They are not new evidence about sensitivity.

What a reader has is under docs/studies/r10-records/e3w/:
  - cases/: the model's side, made on the desktop from 4f2a80f and hashed before the card ran: the list of SHA-256 as
    made then (e3w.sha256; paths `./...`), and the files of the cases folder that the judges' lines and this file
    read: cases.json, the run order, each station's two learner scripts and its two sets (named.blob, v1.blob), each
    run's expectation (expect/<run>.json) and each station's premise (expect/<S>.json);
  - e3w-full/: what the judge printed (compare-output.txt, the day's own redirect with its CR LF made LF) and wrote
    (card-e3w-full.json); the box's SHA256SUMS of the run folder (records-sha256.txt); the box's log of the step
    (day.log); the image's manifest check and its control as the box wrote them; and for each run its log, its
    report.json and the box's records.sha256, its hash of the run's records.bin taken before keep ran.
Left out, with no hash here: every records.bin (the eight learners' came back; the box removed the 40 host-loaded
runs' after keep found them IDENTICAL), every kept read and head (reads.bin, head.bin) and the box's hashes.json, whose
block hashes and flags they hold; every trace.json; the six xbutil reports, which the box's sums name and whose lines
that matter the step's log holds; the planted manifests of the manifest's control; the recordings; and, of the cases,
each station's software part (software.json, the committed docs/studies/e3w/e3w-<S>-part.json by the list's hash), its
two windows files, each piece's piece.json, schedule.json and replay.json, the blank and matched sets, the noise table,
the list of recordings, and each run's .reads and .head, which the cases' list names and hashes. The training frames
and the statistics' reads (expect/train-<S>.bin, expect/stats-<S>-<model>.bin), which the judge read, are not in the
list and are held by nothing here.

So this file holds, test by test:
  - the files: each file has the SHA-256 it had when it was put in the tree; the folder holds nothing else; no text
    file holds a CR byte (a blob is binary: it holds a NUL byte, which the eol stage skips); no file is a `.bin`;
  - E3W's runs, by the tree's E3W judge (skips by name, E3W-CARD-STALE, once the tree's definition is not the
    record's): the layouts the cases hold (`e3w.layouts_of_folder`, each station's layout made again from the
    committed rule and order and held to the cases' windows) give again, by `e3w.runs_of`, the committed order
    (`e3w.read_order`) line for line, each station's order, plan, probe, listing and pieces as cases.json holds them,
    its two scripts the committed ones and its two windows files the list's, the box's records budget
    (`e3w.box_records`) and the frames of all runs cases.json gives; the named and v1.0 sets `e3w.sets_of` packs from
    each station's committed software part are the committed blobs, their hashes cases.json's; the blank and matched
    sets and the noise table the experiment's, by the list's hashes; each piece's replay list and schedule the ones
    `hw.e3w.cut` makes, by the list's hashes. For each run: its model `e3w.model_of`'s; its piece (`e3w.case_piece`)
    the expectation's first frame and frames; its replay list the expectation's and the card's read back; what
    `e3w.check_run` reads that the record carries: E2K's `run_end` of its report "pass", every record, its log's last
    line PASS, the replay's guard intact, the records' hash the box took the expectation's, the kept reads and head by
    the sums' hashes the expectation's; and `e3w.run_line` of it the printed RUN line, the RUN lines in the order's
    order. For each learner run, E2C's `ops_lines` and `registers_lines` and `e3w.order_lines`, which E3W's judge
    calls, given the committed report and expectation, print the lines after its RUN line word for word, failing
    nothing; then its PROBE line at the cases' probe records, and the set `probe_line` holds the card's to is the
    software part's for that learner, tap by tap;
  - the experiment's judge on the software parts (skips by name as above): the experiment's judge
    (tests/test_e3w_experiment.py, through `e3w.judge_text`) run here on the four committed software parts prints the
    lines the card's JUDGE line quotes, byte for byte (E2K's `judge_differs` finds no clause), with the line count and
    exit code the JUDGE line gives, and returns 0; that output is docs/studies/e3w/judge-output.txt byte for byte;
  - the model's side, reading no definition and no judge: each committed file under cases/e3w/ has the SHA-256 the
    list, made before the card ran, gives it; the list names, beside the committed files, exactly the left-out files
    above, and its hash of each station's software.json is that of E3W's committed part; the expectations committed
    are each run's of the order and each station's premise, and nothing else; cases.json's runs are the order's, its
    stations the four, each station's order, plan and probe its software part's, its two sets' hashes the software
    part's models' and its learner runs', its listing tiling the stream from 0 to L; each expectation is its order
    row's run, its model by the run's name, its kept reads and head the files the list hashed, every record, flags 0,
    its blocks its records', its piece cases.json's, its replay list the listing's recordings that tile its piece, in
    order; each learner's expectation, the model's run of the card's piece, has the committed script, every outcome
    taken, its windows cases.json's, the order's two rows at the end, makes the software part's outcomes and update,
    and names the cases' set; the premise EQUAL, (L - H) / 64 reads a model;
  - the record and printed outputs agree, reading no definition and no judge: every hash of a definition the record
    and the software parts carry is the record's, the card's identity in each report among them; the box's sums name
    each run's kept files and log, the eight learners' records and traces, the six xbutil reports and the manifest's
    two files, and nothing else; the committed reports, logs, records.sha256 and manifest files are the bytes the sums
    name; each records.sha256 is one line naming records.bin with the expectation's hash, the model's, and for a
    learner the sums give it the same; the sums' hashes of the kept reads and head are the expectation's; each report
    has every record, its replay read back the expectation's list, its guard intact and `late` 0; each learner's
    operations are the expectation's script and the committed script's, each taken, and its registers at the end the
    expectation's. The step's log: the image and its manifest by their SHA-256, the order file and cases.json the
    committed ones by theirs, the manifest's check OK and its control CONTROL-DETECTED with its four refusals by name
    as the two manifest files say, the bytes the form needs cases.json's, DATA_CLK 100 MHz read from the image, the
    card HEALTHY before and after with img-v11a's UUID loaded, each run's start line from its order row and piece, its
    run_piece and keep exit 0, its log's PASS line, its KEEP line IDENTICAL with its reads and head kept, each
    host-loaded run's records removed, no process holding the card's device files at the end, the sums' count, nothing
    STOPPED or REFUSED. The judge JSON PASS with its lines the printed output's. The printed output, line for line:
    each RUN line IDENTICAL in the order's order; each learner's three operations each taken, its bracket the report's
    and inside the expectation's window; 20 of 20 registers; the order written before the update's naming, by the
    report's indexes, and lrn_order and lrn_cap_order the expectation's; the PROBE line at the cases' probe records,
    rank 64 and all 64 taps, as the software part's probe; each station's READS of each model at the premise's count,
    at its runs' epoch, flags 0; each station's PART line, its counts the software part's; the JUDGE line and its 115
    quoted lines, docs/studies/e3w/judge-output.txt line for line, each station's line in it with the PART line's
    counts, the readings MPP REACHES, CDM AHEAD, HDH SHORT, SRN SHORT, and the software's last line; the VERDICT PASS;
    no line of a failure;
  - the control: one comment line of the definition changed makes each of the two judges' tests skip by that name,
    naming the other hash.

This file is the lead's and is NOT named test_p0_*. It is the record's, and is not named test_gate_* either: it adds
no row to tests/gates.toml.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The round's ledger, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the model's
    expectation, and the kept reads and heads only by the sums' SHA-256 against the expectation's and the list's.
    Each run's block hashes and its flags are in the box's hashes.json and in records.bin, left out: the card's flags
    are not held at all, and the READS lines' "flags 0" is held as printed;
  - what needs the card's records, its kept reads or the recordings: `e3w.check_run` itself (its block comparison,
    the reads and head field by field, the flags), the probe's solve (the PROBE line is held as printed), each card
    read against the statistics' (`reads_lines`; the statistics' reads are not committed), and the experiment's part
    made from the card's reads (`e3w.card_part`, which the PART and JUDGE lines rest on). That part is not committed:
    the PART lines' counts are held against the software parts', and the JUDGE line's quoted output against the
    experiment's judge run here on the software parts, which is what the card's parts print when they are the
    software parts, as the PART lines say they are;
  - the premise's own work: the statistics' reads and the training frames are not committed and not in the list, and
    expect/<S>.json's EQUAL is held as written;
  - the pieces as the box read them: piece.json is held only by the list's hash, and the schedule and replay lists by
    that hash against the ones the tree's cut makes; the truth records each piece injected are not held at all;
  - the recordings: held by their payloads' SHA-256 in the listing and by the card's read back; their whole-file
    hashes (recordings.sha256) are left out;
  - the host tree on the box: the step's log names its files by their SHA-256, held here only as the log's bytes, not
    against 4f2a80f's files;
  - what is held only by a file's hash: each report's queue peak, least slack and the times of each operation; the
    step's times; the card's power and temperatures; the box's free space. The bookings, and the judge's 15 minutes on
    the desktop, are not held at all;
  - the image itself: the step's log names it and its manifest by their SHA-256, and its clock as the image declares
    it; no clock was read on the card;
  - docs/studies/CARD-v11.md: no test reads the study, so a figure miscopied there from the record is seen only by
    reading the two side by side;
  - a change to the experiment's code (tests/test_e3w_experiment.py, E3S's, E1F's probe, the statistics) or to E3W's,
    E2K's or E2C's judge that changes what they print: the judges' tests then fail, not skip; only the definition's
    hash names the record stale;
  - whether the judges are right: their own gates are E3W's, in tests/test_e3w_*.py.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.e3w import e3w

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "r10-records", "e3w")
PARTS = os.path.join(ROOT, "docs", "studies", "e3w")
E3W_OUTPUT = os.path.join(PARTS, "judge-output.txt")
CASES = "cases/e3w"
STEP = "e3w-full"
# SHA-256 of the committed files, taken with hashlib when they were put in the tree, 2026-12-15. cases/e3w.sha256 is
# the list hashed with the cases before the card ran (card/v11-4f2a80f/e3w-cases.sha256 in the round's folder).
SHA256 = {
    "cases/e3w.sha256": "912820b7273267c5437d4b77db0f931e7d065e7c872d4ef0f4edd35fb55311b6",
    "cases/e3w/CDM/named.blob": "c6e7812d84b6ec3a1befc646d65efa5dda2022d0508c17b65c60147391cf15f7",
    "cases/e3w/CDM/script-v.json": "3bda1f4c894f90624e7a63c07c0094928c535e16b21f3f804734aad8d30bba8f",
    "cases/e3w/CDM/script-w.json": "6f99d7b6f1f9e7fc681852311c5e5e279aef9252c6f45575f56bbc70d7431eae",
    "cases/e3w/CDM/v1.blob": "d86bf45d79b94dc02ac7e1e83d6b7b77a498c9e1b95875dec49f1693ca5c7875",
    "cases/e3w/HDH/named.blob": "35920718f0e0ce6619c7897f8f18e08f398a9a4dddfc659cd482cae6de4e6dbb",
    "cases/e3w/HDH/script-v.json": "3bda1f4c894f90624e7a63c07c0094928c535e16b21f3f804734aad8d30bba8f",
    "cases/e3w/HDH/script-w.json": "6f99d7b6f1f9e7fc681852311c5e5e279aef9252c6f45575f56bbc70d7431eae",
    "cases/e3w/HDH/v1.blob": "97b4a5c974854c815e7a88aded2b8a343a7f819f27366008add1f0e90faa8755",
    "cases/e3w/MPP/named.blob": "1daab9c34b8b06cc256a4eda2c44071a51f0b90516aa52f91241ead2304ef28b",
    "cases/e3w/MPP/script-v.json": "3bda1f4c894f90624e7a63c07c0094928c535e16b21f3f804734aad8d30bba8f",
    "cases/e3w/MPP/script-w.json": "2a08208a397148dd1abec79e19306cd3de1f11e3908276d813c9932b2d8b0a26",
    "cases/e3w/MPP/v1.blob": "d9d7d8079b0570f9633ddb029c50c68c1b93d4c34f9e9525ed1787beae791dcb",
    "cases/e3w/SRN/named.blob": "5f83b00f6950540b4e92bbeda2acd57da7c4ad5613f9ffab3eeaaf4ce3537381",
    "cases/e3w/SRN/script-v.json": "3bda1f4c894f90624e7a63c07c0094928c535e16b21f3f804734aad8d30bba8f",
    "cases/e3w/SRN/script-w.json": "6f99d7b6f1f9e7fc681852311c5e5e279aef9252c6f45575f56bbc70d7431eae",
    "cases/e3w/SRN/v1.blob": "a7c9fda75ad0682d4d0d3e683d0ce61650eee5183844415e299a7d77fe095ad2",
    "cases/e3w/cases.json": "2bb876c7f468430e0f5f0347bd5f1d3d8b95adce8c7f6a3c267ef2c3f33875ab",
    "cases/e3w/expect/CDM.json": "d42654d9e1438d54cbbe25307915b102fabe2e03adf22a0a9351d93fc62d223f",
    "cases/e3w/expect/HDH.json": "d7e2cc2b589180d2b62a8b7395d9f2dc9bbdef85299d442aa1fee0b2ea07e7df",
    "cases/e3w/expect/MPP.json": "10f08e5047c9096095249894dfea154270bc665e7adc6ff1a253b06dc0cfb85f",
    "cases/e3w/expect/SRN.json": "e3e5aaeb76791297bfb9b67e330343907ed35fd3c31f9b71f600c597f7638dfa",
    "cases/e3w/expect/CDM-m-p0.json": "ca15ff787d710a0c45bdcda446c5267988264fb71d6a5435ee9818b2e43d32ce",
    "cases/e3w/expect/CDM-m-p1.json": "6c125b857ebfb3ac5d2f12bd15f126cc2b23b4632eac2aa05b13cb2f684a1905",
    "cases/e3w/expect/CDM-m-p2.json": "aa91f4ac8e164ff1ec4129f5409e8052428d25f206f9438060d44368117829f6",
    "cases/e3w/expect/CDM-m-p3.json": "2815dff162bf410b76674b12b44bbd96656b5b091e4f253bc853d253db611caf",
    "cases/e3w/expect/CDM-v-learner.json": "e1234b7dbede38fcf50d805bff9cc14554c2844bad19836c98a1678ff06ca0f8",
    "cases/e3w/expect/CDM-v-p1.json": "4de437e9ed71b647ee98d9841d4e0232b2b74ad9128eb39bdcb1d65d41ee0542",
    "cases/e3w/expect/CDM-v-p2.json": "449d129ced00fe392f32a5e318f446e0cb58ecd0e908b032f785a0f4933930b0",
    "cases/e3w/expect/CDM-v-p3.json": "679ae2c566d6f44d7d4a5dfdd81d54e1b1075944c1de9e73e79c75787c9f41e7",
    "cases/e3w/expect/CDM-w-learner.json": "da2eb672cc64687a29d8e729fe34be793752539d9312ed9c3fef00e72ef80103",
    "cases/e3w/expect/CDM-w-p1.json": "0fbd84a1ec30ca44a17a4354d3d1cb0bf28bcf362f2ceb4c9cead499bd19dd36",
    "cases/e3w/expect/CDM-w-p2.json": "5769a9173e58594f2c36331062a593bb85541274dc67d927a3bc0db3bc79dfd3",
    "cases/e3w/expect/CDM-w-p3.json": "98937ab54bde61164e335b6b33c1e1178adac2583f953f82a668a2a17cba0954",
    "cases/e3w/expect/HDH-m-p0.json": "5d452eeded384d2035f2ff55677a66fc4f1950ff2e8d9ef4664078e3d2d0e47a",
    "cases/e3w/expect/HDH-m-p1.json": "d5885564f30a573c8d9db711226a6db73fcab2da81ac6f5b17469a865d731d75",
    "cases/e3w/expect/HDH-m-p2.json": "8b3795495233d00869b185fd3c3f0f51ff55b65a2ce68cebfc424ab5a118d0a9",
    "cases/e3w/expect/HDH-m-p3.json": "84e75b59b6cb359366544b6848b7f80ab6e2252e9f4bcfb3244dd5ce5dfd961b",
    "cases/e3w/expect/HDH-v-learner.json": "f3228cbe3e7318ffc69ce8ef37528b02b7e709a4d29e51dea8f28fed7fdcac49",
    "cases/e3w/expect/HDH-v-p1.json": "1cc541baccb32a7d1ba04a687dad2c8d652ec2a236720ab1638c8f3e05f1ee37",
    "cases/e3w/expect/HDH-v-p2.json": "ba63075a29e58295f6ccaa4328620c91de2cfe6000929d04a4f21d2eb6128fcc",
    "cases/e3w/expect/HDH-v-p3.json": "35ca585d817c4dddc54aa3dc41a40325dac5e1ad9fe1df0f387468f7d8753d6a",
    "cases/e3w/expect/HDH-w-learner.json": "056bf85dd052f4d8b468b17e3bd627a3a65aa0bdf0365378538762eb6e5b0c93",
    "cases/e3w/expect/HDH-w-p1.json": "3cdab2116b472c71f0a7597f6fed83e3b4f5b6d2977d3a0b8db280316806669c",
    "cases/e3w/expect/HDH-w-p2.json": "12df76e063db1e6b8babae8536249b9cd73124bbd081acb243c506a85c532e10",
    "cases/e3w/expect/HDH-w-p3.json": "755987114e831968221122bfe0c2ee3c912938ed91ed4c428d08212e52e73ca4",
    "cases/e3w/expect/MPP-m-p0.json": "c45a059e9be89dd8cd44aadc47df892cecd744b450378765ed91caae316293bd",
    "cases/e3w/expect/MPP-m-p1.json": "0a3638623efef95c76fd1ec0cc9991c8e123f52f17f666e432f781e97db14b01",
    "cases/e3w/expect/MPP-m-p2.json": "0d725c69f0607a9984dad41be2f7c92dacf65227e6a3921b4f64bce2532c179d",
    "cases/e3w/expect/MPP-m-p3.json": "60bc11e186455fc5e3d9af7dbfd0e4391fc350b42d787ee370710585f64cce76",
    "cases/e3w/expect/MPP-v-learner.json": "6b0f603f2645d5c960578067bc9a56dbed90d330f47d0a595ab4b017d1425f1e",
    "cases/e3w/expect/MPP-v-p1.json": "dac2f58154148a142101a21b1f5746113f0d4e0094554247385d8c211927f391",
    "cases/e3w/expect/MPP-v-p2.json": "f193cca896e7ccc2f6026864b5e7cf8d519d779228145672864e58a6fa7d27aa",
    "cases/e3w/expect/MPP-v-p3.json": "782b84e415d82ac1e4d0b101fafb4863c025a0355821ebe484358af2f67dd31b",
    "cases/e3w/expect/MPP-w-learner.json": "4ed27908dd2cf5ee21c28761e3601eaabb3abacf0b3160e9546bcf4f3c6515f7",
    "cases/e3w/expect/MPP-w-p1.json": "425d0996d5d94a0257ad9a14f1e0dff2ce05e6acb943a11a8bb5c16e974a746a",
    "cases/e3w/expect/MPP-w-p2.json": "784cba02990639f8b08b4cfd532113f758a785ed8a4a94a0b9b2a0b0c18e282a",
    "cases/e3w/expect/MPP-w-p3.json": "f6ebc1c1015951c5aae979c8fc10e29230e5b331a5724b599a9f97745d845cb9",
    "cases/e3w/expect/SRN-m-p0.json": "dc7dfea5ce5cd61798e8a258399b311b7b615fa1753c0c1592e8f6c86e00b2bb",
    "cases/e3w/expect/SRN-m-p1.json": "1257527ddd96bee552b5e627cd45df858df49c661d046df5cf5e209dbd9d9447",
    "cases/e3w/expect/SRN-m-p2.json": "cea2125611294f61566813f30e6c54b4d97aa8eea38ca13f77a2ee9c3970bde0",
    "cases/e3w/expect/SRN-m-p3.json": "fb3ccc0889f34d5f447e9ddf9315e00f8359b8f313966810f46c535f3df17be6",
    "cases/e3w/expect/SRN-v-learner.json": "7970d04d0e10e0dd7fda270ed1f8534d8aae6647bc6abc37e1d25f4aeddb4e08",
    "cases/e3w/expect/SRN-v-p1.json": "f091499e17b84d04eadb5f57548e8cba583882940b23ad1180f5d05bd8401620",
    "cases/e3w/expect/SRN-v-p2.json": "fd133bde5dcf0fe09e21ec28339735b5c21781a4ee5f15290af85a6f05cd5928",
    "cases/e3w/expect/SRN-v-p3.json": "6b57e7b0ec54764d602f0485f023c1997358d8b4e5fc490e9c9e3aabcbc9c7d0",
    "cases/e3w/expect/SRN-w-learner.json": "909277516489b658334e8cabc54a1d58905f784aaa83679dbba8adf998bc493e",
    "cases/e3w/expect/SRN-w-p1.json": "4bc01b6bdbd2a0bb86ed0157423e60b5dd34f38b7cebb9dd6e09ca16b52ffda9",
    "cases/e3w/expect/SRN-w-p2.json": "58fff280b28d1ab155766df8f9112beb3794987830f3fe6ba8ef9a2fde829777",
    "cases/e3w/expect/SRN-w-p3.json": "804157dd4c352a0bd8b924c1d04e5512cc497b9b78a2f97339bec8267a8c5790",
    "cases/e3w/order-full.txt": "98fe0da2b9c7f29bdeb60e800103a5046788f6a735584725a6b0e8a82630a3f6",
    "e3w-full/card-e3w-full.json": "9d85355a4b216150eb223bf00d2d0169b681296d55f17bbc64e13d1fc2ef17d8",
    "e3w-full/compare-output.txt": "ddc0f54e714fdbae3084271a69d375e9ed4d57e18baf1ccb811d231dc141717e",
    "e3w-full/day.log": "112319f7a8de9d4cadb5010ac7e6e81f9e84867dc76e92ebb1ad2aa834c5f0ef",
    "e3w-full/manifest-check.txt": "0e3430f27d54e0653063b6ae39e85edf82110cce1e4c3d6758668fb7a734c828",
    "e3w-full/manifest-control.txt": "bdbf751d93c2dec729bef5f45eee24a20f076d47d6686cda04564b43599fed02",
    "e3w-full/records-sha256.txt": "60d1d7cee048042ee10ad31b830ede0cb031b1f2ffce3b777bbd253fc748dc61",
    "e3w-full/runs/CDM-m-p0.log": "868325c3cea20efae66ec6621cdba0913f932426caf82555f8f98c817e8300fa",
    "e3w-full/runs/CDM-m-p0/records.sha256": "df62cfe8b36a6d64556219d29cd96b9aa5445a4ebc545e181709253b5b1684d2",
    "e3w-full/runs/CDM-m-p0/report.json": "0682f5edf79dd61397df33d5bbf1193af5d062cf523cdd8ba0a7ec41e1d78500",
    "e3w-full/runs/CDM-m-p1.log": "5bb07a1cd065d1867c4ad57606eb19b4b8c5dd6df90ccd4c1d26994f6eb8bb9d",
    "e3w-full/runs/CDM-m-p1/records.sha256": "5852db13592cf59b7da047f010d1035acce47b2dbebbb8e08c1ed494c792a0e9",
    "e3w-full/runs/CDM-m-p1/report.json": "fdcd1cb40c81e86a39dbf74b3fc24238094b6230262ce15ddbe5b59a9abacc07",
    "e3w-full/runs/CDM-m-p2.log": "e84bbb8cd9eb85fd7f63a37441e3618f69ed1606da795eb3f62874782838fb20",
    "e3w-full/runs/CDM-m-p2/records.sha256": "cb1bfa57d4a1f762f62d486d3157d5485a7790b3c31d6052a2b472ea7ceeaaf1",
    "e3w-full/runs/CDM-m-p2/report.json": "00a74787c8fcb753dd566dc44e9d41109cc068db3beb7c51fdc4a11e89ac89d8",
    "e3w-full/runs/CDM-m-p3.log": "cbafa7c6bcb5d9b678e4b973809a5f36356a7cb7cf8e960ae00ccd237b8364a0",
    "e3w-full/runs/CDM-m-p3/records.sha256": "a542e4461dadab99edc9c9ad2872b2567aa8e5e0179959570e9e43379fc67e6c",
    "e3w-full/runs/CDM-m-p3/report.json": "eb36b30a2ff0d200cb82875468e8290f891258b46df3b831d0e067ee2fecb6fa",
    "e3w-full/runs/CDM-v-learner.log": "d0e7d37c555601ef55d52fc7d9e21419051125f1e26253f346a7d99cb1040a5a",
    "e3w-full/runs/CDM-v-learner/records.sha256": "f0f51b00e4ebb256f3d9eb1c45231c5b8d00678db57f2324682430dc19048bf8",
    "e3w-full/runs/CDM-v-learner/report.json": "3163fcdd1ae62c9088fe018cc0e152e831d50da9622ea31972716dfdd008052f",
    "e3w-full/runs/CDM-v-p1.log": "4de483e3dd6d40e2696d69088f2296e2662fb01c04a86574f0dd53fd3d94cee5",
    "e3w-full/runs/CDM-v-p1/records.sha256": "a0cd6b100d623f204197c35bf6ec3ea297b007a977111bedb7284d4853223f66",
    "e3w-full/runs/CDM-v-p1/report.json": "38b96c6934665fcbc9e12be8a415a4233da2654b0a69a42437c7fd197ae2faf9",
    "e3w-full/runs/CDM-v-p2.log": "7921d2a84019170e8ab7c76e3531354dd68b27ea33cc7decc1da3ea26e37f6ca",
    "e3w-full/runs/CDM-v-p2/records.sha256": "6853898ea6b499a02d69e02f8cc629e0e32dd033b42a7e722752da32dbbc95e3",
    "e3w-full/runs/CDM-v-p2/report.json": "57ee5616655b7ee32cc74a745e4ea4235f338104ff85272cb5c8e4449308c6ee",
    "e3w-full/runs/CDM-v-p3.log": "f2d3a39bc33cd1a9288061ff5ac091eb9da86ab674bd683b6cc8b33f9b89d328",
    "e3w-full/runs/CDM-v-p3/records.sha256": "3746cde089629748cb52bc9634a0d58070bcb9752fe206c6be472f264b7adae9",
    "e3w-full/runs/CDM-v-p3/report.json": "02a6891671611936f3437cdd863c40fb3d989840b3f1b5936ccadd59eded158e",
    "e3w-full/runs/CDM-w-learner.log": "171d6c257f8a4b12ea4700362f569e74bfbf836028433c58403d1238d1388742",
    "e3w-full/runs/CDM-w-learner/records.sha256": "2fc9b6ab98acea812dbfa956adb7d145ec62f5fb93a14517db71a0d9f314fcea",
    "e3w-full/runs/CDM-w-learner/report.json": "5c161b0d5d3f7eebcfe9d7c9c18c6d7d258d1970fe6e919390237b76459647f4",
    "e3w-full/runs/CDM-w-p1.log": "f9e53b582bd2ac79bc9f708677175779fdcaa3223a6ceef836260680f9635047",
    "e3w-full/runs/CDM-w-p1/records.sha256": "1de3975d2b64a22469dc4c0954358a65252e6d679ec764da1fcaba7850af539f",
    "e3w-full/runs/CDM-w-p1/report.json": "25a8597a64864789dba56b0bf4bb002a60d73e06371095cb3789d6202e0132fb",
    "e3w-full/runs/CDM-w-p2.log": "61c19569bd80190b570d850a9b0ca3529bc0bcb063ef6945e6c496e9a64d1c1e",
    "e3w-full/runs/CDM-w-p2/records.sha256": "2fe177e434700d9848eef74ddd77d132d76090ba014813fdc1ef95bca590a5c6",
    "e3w-full/runs/CDM-w-p2/report.json": "fb399484ace265ed7571b6a6879bdad27caf89af897c63de662f7df088d89ac3",
    "e3w-full/runs/CDM-w-p3.log": "0eaae57cd49bec259fc6e30cdf778dbefb2884b4815bc715697a4cfd684cad78",
    "e3w-full/runs/CDM-w-p3/records.sha256": "604bf9235164f978205e33dd279755dbbca3dae6cc3b77e7691c120d8c991906",
    "e3w-full/runs/CDM-w-p3/report.json": "4609d58d2160ab31b75091877e05d0806eabbd3ec8017939bb17d78b7baf05a0",
    "e3w-full/runs/HDH-m-p0.log": "c4834dca57ad21e9109a30f58af7ce1ddc5332f6d45343bd7d62a6b128dcbc15",
    "e3w-full/runs/HDH-m-p0/records.sha256": "83ac20a4d27a954b2295fef1b9df0373dc42c7f08f47a2a13e52aeae827e666f",
    "e3w-full/runs/HDH-m-p0/report.json": "37b5655d5cdcd4de083db93036910bd165a8fdc0b8cee9ba633c5a0b98b7f93c",
    "e3w-full/runs/HDH-m-p1.log": "d625b61a696862897851da473865cf0ce5c05360818409ec074cfa91c377419e",
    "e3w-full/runs/HDH-m-p1/records.sha256": "e165116d8fa4fcde3295895f97889c9fdf0d5fa6ec401f94d7320d2ba2ac2563",
    "e3w-full/runs/HDH-m-p1/report.json": "bf2d128265a932a94df94a1b4f8d236db2b282a2bfedac14eb03231a53ae41a1",
    "e3w-full/runs/HDH-m-p2.log": "99e50df19a7f67821cb31070dd530bd004cb4e1ca08abc5015a89a528185bbda",
    "e3w-full/runs/HDH-m-p2/records.sha256": "cba11de75e859d8e19c7eed35a554043df871f4c4bfd760415e136708a25a47f",
    "e3w-full/runs/HDH-m-p2/report.json": "7585e8af07d6ef9609cbde3f43d385821c6131a9b477fcdcd16dc8d47fd346bb",
    "e3w-full/runs/HDH-m-p3.log": "6d5122a70165e4da51ddec9a3fa3c498704d784ea24cf194647086d0039301f5",
    "e3w-full/runs/HDH-m-p3/records.sha256": "4a5edfa8c1b94b5e0c07484a4c4e89cb620b6f882b51e7c3eb90114f82f7bb92",
    "e3w-full/runs/HDH-m-p3/report.json": "68fd89149fbcd98313005c166a6e400f0b58343340a0e44049fde2829137eac3",
    "e3w-full/runs/HDH-v-learner.log": "8a63e0836252047f16da791f8290ff3ca69d61be5ed0430b579cef9521369c38",
    "e3w-full/runs/HDH-v-learner/records.sha256": "5b775d223405aa73f90ec4084235135a9b6059e326db34b3b00602c900f0e6c2",
    "e3w-full/runs/HDH-v-learner/report.json": "dac45c97886b6776f601bbd34a0f24036e3d3f82b708bb8c8f30be9360c917f5",
    "e3w-full/runs/HDH-v-p1.log": "f59b07e4558e08d17da965ff0ba3b53cbf36821d44fba7150488c9bbfd88eaba",
    "e3w-full/runs/HDH-v-p1/records.sha256": "cf04152c39a81c5b8dd7b3d1f86be8dcb54f71d4a7de965102f81d291db03bfc",
    "e3w-full/runs/HDH-v-p1/report.json": "44f2e518b41aa84b657651220a5b55ea907cbea376fbb59b7989206fb9e295e5",
    "e3w-full/runs/HDH-v-p2.log": "a7aa2a228c9170ff623e6e83ade8580bf021d4837cca7aae8e1077ebb2304414",
    "e3w-full/runs/HDH-v-p2/records.sha256": "41d0e6673f168999f44f33f0e5a757017621815915017a2d8f8ae1490be7213e",
    "e3w-full/runs/HDH-v-p2/report.json": "63abaa4472dbe2b0147dd3da6fa33e0b384a5a70c664160c056a3281211fa033",
    "e3w-full/runs/HDH-v-p3.log": "127bd389f4453476ddd69b7caffb97b017aa2f961740228d02fdaf609adae7e4",
    "e3w-full/runs/HDH-v-p3/records.sha256": "939394cc9c1fde0ebf3d6dc921a30d43df6cf4436fc00259bfd882506eddae2c",
    "e3w-full/runs/HDH-v-p3/report.json": "b843dd7e23ae022a371b5c83976eef1849fe8fae6f0616d36d2423d9b45b511b",
    "e3w-full/runs/HDH-w-learner.log": "584c50c60afcd4052d59d85140e6313278da781f722070a6d1b07399d0703261",
    "e3w-full/runs/HDH-w-learner/records.sha256": "54fbc8e2496adc19ab93a8f293bc59090158b9a25b4174240fb395cd545035a7",
    "e3w-full/runs/HDH-w-learner/report.json": "4d6647867596d7d28201825209a642a75bda612979b43ea40b36d66fa66ac000",
    "e3w-full/runs/HDH-w-p1.log": "cd797c12c09fcfc47eedeb69e42215e3eff203ca867340a68ec5a43d2e5f76c3",
    "e3w-full/runs/HDH-w-p1/records.sha256": "7171eabc11f64dbca3d3971cb298813518a6766d8a989b8e139d0e2b9f2617b0",
    "e3w-full/runs/HDH-w-p1/report.json": "4c7b7b8fe2c7078c1efdc04efe028d361b71f439d24828a529637969e4047aa9",
    "e3w-full/runs/HDH-w-p2.log": "243b608d11a6dbc9ae6128b9819f33050d399addcab3ebdcca9e7c0d5e3e1ac9",
    "e3w-full/runs/HDH-w-p2/records.sha256": "da73fff751abc32e57ce7a9e929fb7bb79582c3b4fd5faec4a0b5b822544e39a",
    "e3w-full/runs/HDH-w-p2/report.json": "d5a83175c230d2c3dfdf9c92129050d50a2f2203ce1afc30d9ed2d6ba8b99a2e",
    "e3w-full/runs/HDH-w-p3.log": "361639c0ccbed25ca058e935f52becc999c11fc879ee7704bf50b7c107d451bb",
    "e3w-full/runs/HDH-w-p3/records.sha256": "a0b190ecc7514e4f7b04949192690d8ee0e01abd9a7e62d741f335a0db4b0d58",
    "e3w-full/runs/HDH-w-p3/report.json": "6cb90db77feecac75752f7b25cbfe2199fa155fb6689361f23070df3e0a38a99",
    "e3w-full/runs/MPP-m-p0.log": "7744745d35a105d736ae75fee521e6f6c0964eb2ca5b8521711e94fd9233b933",
    "e3w-full/runs/MPP-m-p0/records.sha256": "20df94397f949e9746f40b9da02d289ec572e4bbed9e3ed424d6456ee7d02c41",
    "e3w-full/runs/MPP-m-p0/report.json": "1c16a8f6b9bc8ca7e9d721cda06984e6c3ced2117ab22a84eefd8f115f385149",
    "e3w-full/runs/MPP-m-p1.log": "4294692c826b5359aa28131bd54b4c1ce62c0f2746a299e7f69cfa699b2f4557",
    "e3w-full/runs/MPP-m-p1/records.sha256": "06165eba8130f86faa1c51e120a3fb680308b5b2856a85b9700f648d01c34728",
    "e3w-full/runs/MPP-m-p1/report.json": "3aba847e8dddb26fce075548c3d30ca26248ce65c89b8b6cc0057a3bbb4897d7",
    "e3w-full/runs/MPP-m-p2.log": "2e73e62cee438a8b3c160ab3abe4775aeb24075f620a99d233af0fab42987937",
    "e3w-full/runs/MPP-m-p2/records.sha256": "fdb333ae15e8eb89ed9800364023685569e8e491b0c563f0eb2f7629dffc95f5",
    "e3w-full/runs/MPP-m-p2/report.json": "a13343bf65cb29375e60e15a590eba7861c7dcb50a0e5d4023ae7a20bcedd4cc",
    "e3w-full/runs/MPP-m-p3.log": "1a01ec81d2ac92c5c565cf26af684c497cf4787115a9469ab6159aea070f621c",
    "e3w-full/runs/MPP-m-p3/records.sha256": "81a2710c75caa1bea109cffd4e1144d9cbfeb93941901ea02ac4d2630c11275a",
    "e3w-full/runs/MPP-m-p3/report.json": "64a1039e9ed9b948f36b6a5606dd1cce137e530a66d5ce8c4cda27d6753d5dc1",
    "e3w-full/runs/MPP-v-learner.log": "eacc293d49427c2ffcfcc8001ca56dac8f5ebcfc25a7c9249c249b7c57ee83cd",
    "e3w-full/runs/MPP-v-learner/records.sha256": "e0beac3d6bbacad79062e44f54815ded1ffb3a42a8073f8d65016f7d9511d911",
    "e3w-full/runs/MPP-v-learner/report.json": "9a38a3fbdff4edf673c8702430451b791227f3a9dca96a53d7a93c420b293698",
    "e3w-full/runs/MPP-v-p1.log": "6beaff063b949c73e9f022394d98b2bf57c0c494bc4c7f6e1162b949d86774ad",
    "e3w-full/runs/MPP-v-p1/records.sha256": "bb4529bd25dfab84b5bc8885e1b4c71ae4fcd0209ccdf4cef23e4f9897c8fc4c",
    "e3w-full/runs/MPP-v-p1/report.json": "4fecbdf576951b1d9bd4c9a0d1bd20f83da14d67356f59094ec32610b0ca211a",
    "e3w-full/runs/MPP-v-p2.log": "abd08a20a39be5739c1f4ce853fbb619d6674644683fb009974e8e7eeecf3b64",
    "e3w-full/runs/MPP-v-p2/records.sha256": "d9a68a228ec601c18a7c7154bb514e3d1f8ba681e8dfdf76eb54ec3133243e97",
    "e3w-full/runs/MPP-v-p2/report.json": "3b4434953b02957f621b83685a602da75c3fecf149582f22683d1f5e1cfd92e3",
    "e3w-full/runs/MPP-v-p3.log": "ab3361a7c45d8dc1054ecda35d94bec2049ce6e53ba2e71dccd2a8ad6ad44cad",
    "e3w-full/runs/MPP-v-p3/records.sha256": "473300f9559eb0f2503630787ae8268226dc7fd9e357a53cc6a5a0f68c5832f1",
    "e3w-full/runs/MPP-v-p3/report.json": "dd0ef82f1e7c84db604ea1e8ab8a1e109b60a48af8a6bf4070fdfdd5b36cec04",
    "e3w-full/runs/MPP-w-learner.log": "8629bdf6584930a241139e37af3fbd28588034ef0eed289b4426b0e138e15e15",
    "e3w-full/runs/MPP-w-learner/records.sha256": "fe4abfa3bc1ce12b1c37cc6178763e3a8ab8bde7c057f9ad176dcf80c6a44caf",
    "e3w-full/runs/MPP-w-learner/report.json": "d5712ca370e8123011b4c9cdecb6232391b9e47987c08ca90a65471aa4767246",
    "e3w-full/runs/MPP-w-p1.log": "017ad0d7b17cdf94551cf2e91f2b6a6a4866a6a3887ee935e540622abac1c028",
    "e3w-full/runs/MPP-w-p1/records.sha256": "c975b50d91b60dcd05390bb5dea2ca6a61360652b1a242e77156f2c42bffaf54",
    "e3w-full/runs/MPP-w-p1/report.json": "2bf29ef0fdf097975e63fee5d2300eca0814a083443d826a02fc3450dd513f55",
    "e3w-full/runs/MPP-w-p2.log": "6a1f4c7e1d6408f240d76201f3003ae3e992a135e1cf82c6f321a89e1e64988b",
    "e3w-full/runs/MPP-w-p2/records.sha256": "dbe80bcca880dfe95e070e47f60bda2df5d77d78eaf10ed7e58b0e2a744b34a0",
    "e3w-full/runs/MPP-w-p2/report.json": "e55688f833c7c5a652d23971ca689bb1039f75ea5fdacc6b364a19c307d8c485",
    "e3w-full/runs/MPP-w-p3.log": "aa0383b2a4ce8c989060f9a2c126c1d79ad6513bff0eba07ee59c69c7219b515",
    "e3w-full/runs/MPP-w-p3/records.sha256": "c3ce7674d79273e7eba841afcefab55140e889b16a54e358a20f9bfe009a77d2",
    "e3w-full/runs/MPP-w-p3/report.json": "3e7a9bca2cf9e02daa5bad79a2ebda58bdf1e4bbec96eafa54db79142aad991f",
    "e3w-full/runs/SRN-m-p0.log": "f07d577b3323894c8bcf06f156f1c6c6cba02967c958f9b04524e1ce1a15b730",
    "e3w-full/runs/SRN-m-p0/records.sha256": "1dfc5ad68c2fe62fad3b41800893607be216980c09245f2ca299c721db268375",
    "e3w-full/runs/SRN-m-p0/report.json": "7a7fa34514c1f7b8d31532c5bf27c930e0a5fdaa5783c819038a53af22e5fb84",
    "e3w-full/runs/SRN-m-p1.log": "21efab39a73d52e82abf9a1e131a2696bb47b50114dfc118077f8e59ee805897",
    "e3w-full/runs/SRN-m-p1/records.sha256": "c0dd3300ee7f056d237cc08f8ee787e0e498668cc5a37e6ccfe2a998db466df1",
    "e3w-full/runs/SRN-m-p1/report.json": "88ecd5443118b1c2d77bc56683d314c0930717c1315e64f305423a9d07333674",
    "e3w-full/runs/SRN-m-p2.log": "0655ec94f677afa4142715e70a6a9910dd7489e8b5bc2e37bf9cd423196a208d",
    "e3w-full/runs/SRN-m-p2/records.sha256": "09e48c97e64b70844bc6dbb7ad5f470580f7f901fadd48ac953ef910b28e8d46",
    "e3w-full/runs/SRN-m-p2/report.json": "94f569a786be88376fa864ae3a852f4b0c262375a81f0c25bbcda870410f64c3",
    "e3w-full/runs/SRN-m-p3.log": "b52bb526102161b302f3e55a946468b8f994d414da8345a07467b99a1f2e7164",
    "e3w-full/runs/SRN-m-p3/records.sha256": "5ed14afd93be44c8f5e351f88aec1b1c2316db2fb1bd90bc16c6f341d1a48cce",
    "e3w-full/runs/SRN-m-p3/report.json": "b5ea50ef5d0d54a7220d0a8b7ab2d07bdbe7bc102b8c307968cf6c99b8c9def6",
    "e3w-full/runs/SRN-v-learner.log": "cfd82315a4732e55f3830dc47e082126f09f3d687f6bc6923eb7901c24ad3db3",
    "e3w-full/runs/SRN-v-learner/records.sha256": "5a6a80cfe69d6cb68e4700a47818c149c47fde46d42edc0c69ac127b580e29e1",
    "e3w-full/runs/SRN-v-learner/report.json": "d020c185b7aa8dae3ff7e0daaaf8f3a5c70c2685666e3dde88374b92c6207a2a",
    "e3w-full/runs/SRN-v-p1.log": "a2f2ced45169c6b50f75db055c55a6bcc01317e5283baa8de75b690be9e79645",
    "e3w-full/runs/SRN-v-p1/records.sha256": "d5d6d1985f6383a597d61c9e6b1a37fe5400fdc0170b59ec1b05b8b692b45deb",
    "e3w-full/runs/SRN-v-p1/report.json": "f88355ea12600311672756e8ebc7c0f1dda593aeb97e4769853299ad1259e888",
    "e3w-full/runs/SRN-v-p2.log": "e8bcf4213891c7c191e45d37fb6ffeb0eba0f484dbd75cb02db763bfc18fde8c",
    "e3w-full/runs/SRN-v-p2/records.sha256": "f6fc63f355ef4887d96e1501ce077601c3051b1b0e28212eb167d7a67ceb6e67",
    "e3w-full/runs/SRN-v-p2/report.json": "36c050d6ea3b52fe1c82e2c5914815e92f6f9fdfaaba04e53f4d24c5d3987d3f",
    "e3w-full/runs/SRN-v-p3.log": "6d62960358081c86dec396f9ee70668245eb05b5e97c21e1cada9bdbe74f0223",
    "e3w-full/runs/SRN-v-p3/records.sha256": "5c0f2ef71c019f2fbf541a3a74f455e66fb523c2242e1b31e823959f9c4e93cc",
    "e3w-full/runs/SRN-v-p3/report.json": "39ff8e6516b8345d5c6665104d74c865e96ab991b6ccc2b073e7dfd2f4e186df",
    "e3w-full/runs/SRN-w-learner.log": "a3cb53ac08a7a5aeca1f359808075ed504fc298c72a6a8371fcb0e6076743131",
    "e3w-full/runs/SRN-w-learner/records.sha256": "435b4fa799ac4e41073cbdeca6e8e98e6b96cc7ff31274630ae38bf6d2e8c45a",
    "e3w-full/runs/SRN-w-learner/report.json": "f9bc078dffa8d20a0eac3117772531a3551a3c65bee258d37eaf73f2e003ae49",
    "e3w-full/runs/SRN-w-p1.log": "9c37bfe62a7ed61b27a66f478586f7ac675a2d1330cfec9d272938608639d621",
    "e3w-full/runs/SRN-w-p1/records.sha256": "d214c5393f348d30dd125ab4eb30dba5b02056717148978b257e11ecae5b5f35",
    "e3w-full/runs/SRN-w-p1/report.json": "7f5812d272b8139a56756d88b6ef0aa1fefb063d7d453a2258d2589aaff56369",
    "e3w-full/runs/SRN-w-p2.log": "ff1ec0b967eb903f5382cc2f27af63052356af290a209d75f0628ab41b1f7a89",
    "e3w-full/runs/SRN-w-p2/records.sha256": "b304510490ed30c687eda724cf7f7d33a32c2f54e4937787ccbb5d7e3dcfc97a",
    "e3w-full/runs/SRN-w-p2/report.json": "32642aae2f9f08aa09fe45a6432b6eb30f1583ed578bb1a568a3616c7f1274e5",
    "e3w-full/runs/SRN-w-p3.log": "e45eef93b33512cefd2c26b971d22646d914fa284fa42056e8ae6bdac1ccf7aa",
    "e3w-full/runs/SRN-w-p3/records.sha256": "83516a57de73cb2ce937004480ee9e0b0427b555ee07ecc6a0e9dda74b77abf2",
    "e3w-full/runs/SRN-w-p3/report.json": "97ff65a2613d87e54a2b2606ef63e5c7b6e8641298aa4a0080ff9ded335871ee",
}
# The definition the record was made under, the image and its manifest by their SHA-256, the commit the manifest names
# and the image's xclbin UUID, which the card held before and after the step (the step's own log).
DEFINITION = "2f704b5f82811ab009d8ae3b4849bfe8a266f893e01756f6c35133bb76d93fa1"
IMAGE = "4d33a6c9b45587dca10bdf979eae3967eb8713345d3979150c9bdd872483f4f8"
MANIFEST = "9d10e82b07b3f07f46985026f8057d133f6dcf7c0a9bcdd04399dd5ab3a7d784"
COMMIT = "d12f8e58b5f78c4a3d052579f1b462a5e985ae66"
UUID = "2A187041-3298-81E0-ADAE-2FF84F532955"
LINK = "/data/undertone-r10/img-v11a/out/undertone_hw.xclbin"
LINK_MANIFEST = "/data/undertone-r10/img-v11a/out/undertone_hw.manifest.txt"
HOST = "/data/undertone-r10/v11/host-4f2a80f"
STATIONS = ("MPP", "CDM", "HDH", "SRN")
MODELS = ("matched", "v1", "named")          # the order of each station's READS lines
MODEL_OF = {"w": "named", "v": "v1", "m": "matched"}
SET_OF = {"named": "named.blob", "v1": "v1.blob"}
PIECES = ("learner", "p0", "p1", "p2", "p3")
XBUTIL = ["%s_%s.txt" % (when, report) for when in ("before", "after")
          for report in ("dynamic-regions", "electrical", "thermal")]
MANIFEST_FILES = ["manifest-check.txt", "manifest-control.txt"]
KEPT = ("records.sha256", "reads.bin", "head.bin", "hashes.json", "report.json")
GRID, HEAD, TAPS, REGISTERS, OPERATIONS, ORDER_MAX, RUNS, QUOTES = 64, 64, 64, 20, 3, 2, 48, 115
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
RUN = ("== E3W RUN %s: IDENTICAL, every record the model's; its kept reads and head the model's; its replay read back "
       "its list's")
OP = "   %s op %d %s(%d): taken, the model's taken; bracket [%d, %d] inside [%d, %d]; margin left %d"
ORDER_LINE = ("   %s the order: %d written before the update's naming; lrn_order %d and lrn_cap_order %d at the end, "
              "the model's")
PROBE = ("== E3W PROBE %s: records %d to %d: rank %d, exact on every record, the set the software part names at all %d "
         "taps")
READS = "== E3W READS %s %s: %d reads, each the continuous stream's, epoch %d, flags 0"
PART = ("== E3W PART %s: the experiment's part on the card's reads is the software part's, key for key; found of %d: "
        "the matched filter %d, v1.0 %d, the named model %d")
JUDGE = (r"^== E3W JUDGE: the experiment's judge \(tests/test_e3w_experiment\.py\) on the card's parts printed its "
         r"output on the software parts byte for byte, (\d+) lines, and returned (\d+), as it did there:$")
QUOTED = "   "
STATION = "  %s, order %d: found of %d, the matched filter %d, v1.0 %d, the named model %d; held: yes"
READINGS = ("  THE REPORTED READINGS, the named model against the matched filter at every station: MPP REACHES, CDM "
            "AHEAD, HDH SHORT, SRN SHORT")
SOFTWARE = "== E3W SOFTWARE: the experiment held at every station"
VERDICT = "== E3W VERDICT full: PASS"
# Each phrase a line of E3W's judge, or of E2K's and E2C's lines it calls, prints only when something failed. "NOT"
# alone is not one: the experiment's judge says a model "DOES NOT CARRY" when the carry holds as stated.
FAILED_WORDS = ("NOT AS IT", "NOT the model's", "NOT the software's", "NOT RUN", "NOT SEEN", "DIFFER", "NOT before",
                "OUTSIDE its", "report.json has no", "no learner registers", "no set solved", "REFUSED",
                "could not", "FAIL")
STALE = "E3W-CARD-STALE"


def data(name):
    with open(os.path.join(FOLDER, *name.split("/")), "rb") as f:
        return f.read()


def lines(name):
    return data(name).decode("utf-8").rstrip("\n").split("\n")


def loaded(name):
    return json.loads(data(name))


def digest(name):
    return hashlib.sha256(data(name)).hexdigest()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def as_written(value):
    """A JSON file's bytes as the cases' writer (E2K's `write_json`) writes them."""
    return (json.dumps(value, indent=1) + "\n").encode("utf-8")


def sums(name):
    """A SHA256SUMS (`sha256sum` in text mode, "<hash>  <path>") as {path: hash}."""
    out = {}
    for line in lines(name):
        value, path = line.split("  ", 1)
        assert path not in out, "%s twice in %s" % (path, name)
        out[path] = value
    return out


def listed(name):
    """The cases folder's list, `sha256sum -b` from inside it, as {path: hash}, its "./" taken off."""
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


def rows():
    """order-full.txt read here, reading no judge: (name, case, blob, epoch, learn or load, script) a run."""
    out = [tuple(line.split(" ")) for line in lines(CASES + "/order-full.txt")]
    assert out and all(len(r) == 6 and r[4] in ("learn", "load") for r in out)
    return out


def info_of():
    return loaded(CASES + "/cases.json")["forms"]["full"]


def expected(name):
    return loaded("%s/expect/%s.json" % (CASES, name))


def part_of(station):
    """E3W's committed software part of a station, docs/studies/e3w/e3w-<S>-part.json."""
    with open(os.path.join(PARTS, "e3w-%s-part.json" % station), "rb") as f:
        return json.loads(f.read())


def part_bytes(station):
    with open(os.path.join(PARTS, "e3w-%s-part.json" % station), "rb") as f:
        return f.read()


def model_by_name(name):
    """A run's model by its name, read here: `-w-` the named model, `-v-` v1.0's, `-m-` the matched filter."""
    return MODEL_OF[name.split("-")[1]]


def judged_files():
    """Every committed file that names the definition it was made under: what the judges' tests read."""
    return [CASES + "/cases.json", STEP + "/card-e3w-full.json"] + \
        ["%s/expect/%s.json" % (CASES, s) for s in STATIONS] + ["%s/expect/%s.json" % (CASES, r[0]) for r in rows()]


def stale_reason(names):
    """None when every named file was made under the tree's definition, else the skip's reason, by name."""
    for name in names:
        got = loaded(name).get("spec_sha256")
        if got != C.SPEC_SHA256:
            return "%s: %s names the definition %s..., the tree's is %s...; the record is not judged under " \
                   "another" % (STALE, name, str(got)[:12], C.SPEC_SHA256[:12])
    return None


def check_day(count):
    """The step's log: its first line, the full form's, from the host tree at 4f2a80f, img-v11a, every run; the image
    and its manifest named by their SHA-256 and paths, and the order file and cases.json the committed ones by theirs;
    the manifest's check OK and its control CONTROL-DETECTED, each of its four refusals by its name; the bytes the form
    needs cases.json's; DATA_CLK 100 MHz read from the image; each xbutil report exit 0, the card HEALTHY before and
    after with img-v11a's UUID loaded; no process holding the card's device files at the end; the box's sums of the
    run folder `count` files; nothing STOPPED or REFUSED; the log's last line its end."""
    day = lines(STEP + "/day.log")
    assert re.match(r"^== \d\d:\d\d:\d\d E3W on the card, the full form, at /data/undertone-r10/e3w/run-full-\d{6}; "
                    r"host tree %s; image %s; cases \S+; recordings \S+; runs: all$"
                    % (re.escape(HOST), re.escape(LINK)), day[0]), day[0]
    box = hashed(day)
    assert box.get(LINK) == IMAGE and box.get(LINK_MANIFEST) == MANIFEST
    for name in ("order-full.txt", "cases.json"):
        assert [h for path, h in box.items() if path.endswith("/" + name)] == \
            [digest("%s/%s" % (CASES, name))], "the box's %s is not the committed one" % name
    assert OK_MANIFEST in day and CONTROL_DETECTED in day
    assert [line for line in day if line.startswith("control: ")] == CONTROLS
    free = [line for line in day if line.startswith("/data: ")]
    assert len(free) == 1 and re.match(r"^/data: \d+ bytes free; the form needs %d; a record is %d bytes$" % (
        info_of()["box_needs_bytes"], loaded(CASES + "/cases.json")["record_bytes"]), free[0]), free
    clocks = [re.sub(r"\s+", " ", line.strip()) for line in day]
    assert clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz"
    for name in XBUTIL:
        assert "%s %s exit 0" % tuple(name[:-len(".txt")].split("_", 1)) in day, name
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2
    assert [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")] == ["Xclbin UUID: " + UUID] * 2
    at = day.index("processes holding the card's device files:")
    assert day[at + 1] == "SHA256SUMS: %d files" % count
    assert not [line for line in day if "STOPPED" in line or "REFUSED" in line]
    assert re.match(r"^== \d\d:\d\d:\d\d end$", day[-1]), day[-1]
    return day


def test_e3w_card_record_the_files_are_the_ones_the_card_day_left():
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


def test_e3w_card_record_the_trees_e3w_judge_says_of_each_run_what_its_committed_output_says():
    """The layouts the committed cases hold (`e3w.layouts_of_folder`) give again, by `e3w.runs_of`, the committed order
    (`e3w.read_order`) line for line; each station's order, plan, probe, listing and pieces cases.json's, its two
    scripts the committed ones and its windows files the list's; the box's records budget (`e3w.box_records`) and the
    frames of all runs cases.json's; the sets `e3w.sets_of` packs from each software part the committed blobs, their
    hashes cases.json's; the blank and matched sets and the noise table, and each piece's replay list and schedule, the
    list's by its hashes. For each run: its model `e3w.model_of`'s; its piece (`e3w.case_piece`) the expectation's; its
    replay list the expectation's and the card's read back; what `e3w.check_run` reads that the record carries: E2K's
    `run_end` "pass", every record, the log's PASS, the guard intact, the records' hash the box took the expectation's,
    the kept reads and head by the sums' hashes the expectation's; and `e3w.run_line` of it the printed RUN line, the
    RUN lines in the order's order. For each learner, E2C's `ops_lines` and `registers_lines` and `e3w.order_lines`,
    given the committed report and expectation, print the lines after its RUN line word for word, failing nothing; then
    its PROBE line at the cases' probe records, and the set `probe_line` holds the card's to is the software part's,
    tap by tap. Skips by name, E3W-CARD-STALE, once the definition is not the record's. It cannot see
    `check_run`'s own work (the records block by block, the kept reads and head field by field, the flags), the probe's
    solve or the reads against the statistics': those need the card's records, kept reads or the recordings, which are
    not committed."""
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    K2, C2, W, X = e3w.K2, e3w.C2, e3w.W, e3w.X
    cases = os.path.join(FOLDER, *CASES.split("/"))
    lays, info = e3w.layouts_of_folder(cases, "full")
    assert tuple(lays) == STATIONS
    order = e3w.read_order(cases, "full")
    made = [r for lay in lays.values() for r in lay["runs"]]
    assert [e3w.order_line(r) for r in order] == [e3w.order_line(r) for r in made] == \
        lines(CASES + "/order-full.txt"), "the judge no longer makes the full form's order"
    assert e3w.box_records(list(lays.values())) == (info["box_kept_records_bytes"], info["box_largest_removed_bytes"])
    assert sum(e3w.case_piece(lays[e3w.station_of(r)], r["case"]).frames for r in made) == info["frames"]
    names_listed = listed(CASES + ".sha256")
    assert names_listed["blank.blob"] == sha(X.blank_blob()), "the blank set is not the experiment's"
    assert names_listed["matched.blob"] == sha(X.E3S.matched_blob()), "the matched set is not the experiment's"
    assert names_listed["table.json"] == sha(as_written(C2.table())), "the noise table is not E2C's"
    for s, lay in lays.items():
        st = info["stations"][s]
        assert lay["order"] == st["order"] and json.loads(json.dumps(lay["plan"])) == st["plan"], s
        assert list(lay["plan"]["probe"]) == st["probe"], s
        assert json.loads(json.dumps(lay["stream"]["listing"])) == st["listing"], s
        assert dict((n, [pc.first, pc.frames]) for n, pc in lay["pieces"].items()) == st["pieces"], s
        for k in ("w", "v"):
            ops, windows = lay["scripts"][k]
            assert ops == loaded("%s/%s/script-%s.json" % (CASES, s, k)), (s, k)
            assert names_listed["%s/windows-%s.json" % (s, k)] == sha(as_written(windows)), (s, k)
        sets = e3w.sets_of(lay, part_of(s))
        for k, key in (("named", "named_sha256"), ("v1", "v1_sha256")):
            assert sets[k] == data("%s/%s/%s" % (CASES, s, SET_OF[k])), (s, k)
            assert e3w.blob_hash(sets[k]) == st[key], (s, k)
        for n, pc in lay["pieces"].items():
            rep = W.replay_of(lay["stream"], pc)
            assert names_listed["%s/%s/replay.json" % (s, n)] == sha(as_written(rep)), (s, n)
            sched = W.schedule_of(pc, lay["schedule"])
            assert names_listed["%s/%s/schedule.json" % (s, n)] == sha(as_written(sched)), (s, n)
    box = sums(STEP + "/records-sha256.txt")
    out = lines(STEP + "/compare-output.txt")
    printed = []
    for r in order:
        name = r["name"]
        s = e3w.station_of(r)
        lay, st = lays[s], info["stations"][s]
        exp = expected(name)
        report = loaded("%s/runs/%s/report.json" % (STEP, name))
        log = [x for x in lines("%s/runs/%s.log" % (STEP, name)) if x.strip()]
        model = e3w.model_of(r)
        assert model == exp["model"], name
        pc = e3w.case_piece(lay, r["case"])
        assert (pc.first, pc.frames) == (exp["first"], exp["frames"]), name
        rep = W.replay_of(lay["stream"], pc)
        assert report["replay"]["read_back_sha256"] == exp["replay_sha256"] == \
            [x["payload_sha256"] for x in rep["recordings"]], "%s: not its replay list" % name
        assert K2.run_end(report) == "pass", name
        assert report["records"] == report["run"]["records"] == exp["frames"], name
        assert log and log[-1].startswith("PASS host.run_case"), name
        assert report["replay"]["guard_intact"] is True, name
        assert data("%s/runs/%s/records.sha256" % (STEP, name)) == ("%s  records.bin\n" % exp["sha256"]).encode()
        assert box.get(name + "/records.bin", exp["sha256"]) == exp["sha256"], name
        assert (box[name + "/reads.bin"], box[name + "/head.bin"]) == (exp["reads_sha256"], exp["head_sha256"])
        line = e3w.run_line({"name": name, "ok": True, "why": []})
        printed.append(line)
        if r["kind"] != "learn":
            continue
        mine = []
        for fn in (C2.ops_lines, C2.registers_lines, e3w.order_lines):
            got, bad = fn(name, exp, report)
            assert bad is None, (name, bad)
            mine += [QUOTED + x for x in got]
        assert out.count(line) == 1, "the judge no longer prints %s's RUN line as it did" % name
        at = out.index(line) + 1
        assert out[at:at + len(mine)] == mine, "the judge no longer says of %s's report what it printed" % name
        first, end = st["probe"]
        assert out[at + len(mine)] == PROBE % (name, first, end - 1, TAPS, TAPS), out[at + len(mine)]
        want = list(X.coefficients_of(data("%s/%s/%s" % (CASES, s, SET_OF[model]))))
        assert len(want) == TAPS and want == part_of(s)["models"][model]["coefficients"], name
    assert [line for line in out if line.startswith("== E3W RUN ")] == printed, \
        "the judge no longer says of the runs what its committed output says"


def test_e3w_card_record_the_experiments_judge_on_the_software_parts_prints_what_the_card_parts_printed():
    """The experiment's judge, `tests/test_e3w_experiment.py` through `e3w.judge_text`, run here on the four committed
    software parts in the stations' order, prints the lines the card's JUDGE line quotes, byte for byte (E2K's
    `judge_differs`, given the quoted output and the code the JUDGE line gives, finds no clause), as many lines as the
    JUDGE line says, and returns 0; that output is docs/studies/e3w/judge-output.txt byte for byte (E2K's
    `against_output` finds no line). Skips by name, E3W-CARD-STALE, as above. It cannot see the card's parts:
    `e3w.card_part` made them from the card's records and reads and the recordings, none committed, and the card's
    JSON keeps only the judge's lines. The quoted output is held to what the software parts print, which is what the
    card's parts print when each is its station's software part, key for key, as its PART line says (the last test
    holds those lines' counts to the software parts')."""
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    text, code = e3w.judge_text([part_of(s) for s in STATIONS])
    out = lines(STEP + "/compare-output.txt")
    at = [i for i, line in enumerate(out) if line.startswith("== E3W JUDGE: ")]
    assert len(at) == 1
    m = re.match(JUDGE, out[at[0]])
    assert m, out[at[0]]
    quoted = out[at[0] + 1:-1]
    assert all(x.startswith(QUOTED) for x in quoted) and len(quoted) == int(m.group(1))
    card = "".join(x[len(QUOTED):] + "\n" for x in quoted)
    assert e3w.K2.judge_differs(card, int(m.group(2)), text, code) == [], \
        "the experiment's judge no longer prints on the software parts what the card's parts printed"
    assert code == 0 and len(text.rstrip("\n").split("\n")) == int(m.group(1))
    with open(E3W_OUTPUT, "rb") as f:
        committed = f.read()
    assert text.encode("utf-8") == committed and e3w.K2.against_output(text, committed.decode("utf-8")) is None


def test_e3w_card_record_the_models_side_is_what_was_hashed_before_the_card():
    """Reads no definition and no judge. Each committed file under cases/e3w/ has the SHA-256 the list, made from
    4f2a80f before the card ran, gives it, and the list names beside them exactly the files the record leaves out (the
    noise table, the blank and matched sets, the list of recordings, each station's software part and windows files,
    each piece's piece, schedule and replay list, and each run's .reads and .head); the list's hash of each station's
    software.json is that of docs/studies/e3w/e3w-<S>-part.json; the expectations committed are each run's of the
    order and each station's premise, and nothing else. cases.json's runs are the order's and its stations the four,
    no control in the full form; each station's order, plan and probe its software part's, the hashes of its two sets
    the software part's models' and its learner runs' updates', its listing tiling the stream from 0 to L, its pieces
    the learner's and p0 to p3. Each expectation is its order row's run, its model by the run's name, its kept reads
    and head the files the list hashed, every record, flags 0 and its blocks its records', its piece cases.json's, its
    replay list the listing's recordings that tile its piece, in order. Each learner's expectation has the committed
    script, the order first, every outcome taken, its windows cases.json's, the order's two rows at the end, makes the
    software part's outcomes and update and names the cases' set. The premise EQUAL, (L - H) / 64 reads a model. It
    cannot see that the list is the one made before the card: its hash is held only by SHA256, and the files that are
    not committed only by the list."""
    names_listed = listed(CASES + ".sha256")
    prefix = CASES + "/"
    mine = sorted(n[len(prefix):] for n in SHA256 if n.startswith(prefix))
    for name in mine:
        assert names_listed.get(name) == SHA256[prefix + name], "%s%s is not what was hashed" % (prefix, name)
    order = rows()
    names = [r[0] for r in order]
    assert len(names) == RUNS and len(set(names)) == RUNS
    assert sorted(n for n in mine if n.startswith("expect/")) == \
        sorted("expect/%s.json" % n for n in names + list(STATIONS))
    left = {"table.json", "blank.blob", "matched.blob", "recordings.sha256"}
    left |= {"%s/%s" % (s, f) for s in STATIONS for f in ("software.json", "windows-w.json", "windows-v.json")}
    left |= {"%s/%s/%s" % (s, p, f) for s in STATIONS for p in PIECES
             for f in ("piece.json", "schedule.json", "replay.json")}
    left |= {"expect/%s.%s" % (n, kind) for n in names for kind in ("reads", "head")}
    assert sorted(names_listed) == sorted(set(mine) | left)
    for s in STATIONS:
        assert names_listed["%s/software.json" % s] == sha(part_bytes(s)), "%s: not E3W's committed part" % s
    info = info_of()
    assert info["runs"] == names and tuple(info["stations"]) == STATIONS and info["changed"] is None
    assert info["frames"] == sum(expected(n)["frames"] for n in names)
    assert info["records_bytes"] == info["frames"] * loaded(CASES + "/cases.json")["record_bytes"]
    for s in STATIONS:
        st, part = info["stations"][s], part_of(s)
        assert (part["station"], part["order"], part["plan"]) == (s, st["order"], st["plan"]), s
        assert st["probe"] == part["plan"]["probe"] and (st["H"], st["L"]) == (part["plan"]["H"],
                                                                                part["plan"]["length"]), s
        for k, key in (("named", "named_sha256"), ("v1", "v1_sha256")):
            assert st[key] == part["models"][k]["blob_sha256"] == part["runs"][k]["update"]["blob_sha256"], (s, k)
        at = 0
        for e in st["listing"]:
            assert e["first"] == at, (s, e["file"])
            at += e["frames"]
        assert at == st["L"], "%s: its listing does not tile the stream" % s
        assert sorted(st["pieces"]) == sorted(PIECES) and st["pieces"]["learner"][0] == 0, s
        premise = expected(s)
        assert premise == {"station": s, "premise": "EQUAL", "spec_sha256": DEFINITION,
                           "reads": dict((m, (st["L"] - st["H"]) // GRID) for m in MODELS)}, premise
    for name, case, blob, epoch, kind, script_name in order:
        s, piece = case.split("/")
        st, part = info["stations"][s], part_of(s)
        exp = expected(name)
        assert (exp["name"], exp["case"], exp["blob"], exp["epoch"], exp["kind"]) == \
            (name, case, blob, int(epoch), kind), name
        model = model_by_name(name)
        assert exp["model"] == model and name.startswith(s + "-"), name
        assert (names_listed["expect/%s.reads" % name], names_listed["expect/%s.head" % name]) == \
            (exp["reads_sha256"], exp["head_sha256"]), "%s: its kept reads or head are not what was hashed" % name
        assert exp["records"] == exp["frames"] and exp["flags"] == 0, name
        assert len(exp["blocks"]) == -(-exp["records"] // exp["block"]), name
        assert [exp["first"], exp["frames"]] == st["pieces"][piece], name
        tiles = [e for e in st["listing"] if exp["first"] <= e["first"] < exp["first"] + exp["frames"]]
        at = exp["first"]
        for e in tiles:
            assert e["first"] == at, name
            at += e["frames"]
        assert at == exp["first"] + exp["frames"], "%s: its recordings do not tile its piece" % name
        assert exp["replay_sha256"] == [e["payload_sha256"] for e in tiles], "%s: not its recordings" % name
        if kind != "learn":
            assert blob == ("matched.blob" if model == "matched" else "%s/%s" % (s, SET_OF[model])), name
            continue
        k = name.split("-")[1]
        facts = part["runs"][model]["facts"]
        assert (piece, blob, script_name) == ("learner", "blank.blob", "%s/script-%s.json" % (s, k)), name
        assert exp["script"] == loaded("%s/%s" % (CASES, script_name)), name
        order_of = st["order"] if k == "w" else 0
        assert part["runs"][model]["order"] == order_of, name
        assert len(exp["script"]) == OPERATIONS and exp["script"][0] == {"op": "order", "arg": order_of, "after": 0}
        assert exp["outcomes"] == [None] * OPERATIONS and exp["windows"] == st["windows"][k], name
        assert (exp["end"]["lrn_order"], exp["end"]["lrn_cap_order"]) == (order_of, ORDER_MAX), name
        assert [(o["after"], o["op"], o["arg"], w) for o, w in zip(exp["script"], exp["outcomes"])] == \
            [tuple(o) for o in facts["outcomes"]], name
        assert [(u["u"], u["counts"][0], u["counts"][1], u["order"], u["outcome"], u["name"])
                for u in exp["updates"]] == [tuple(u) for u in facts["updates"]], name
        assert [u["blob_sha256"] for u in exp["updates"]] == [st["%s_sha256" % model]], name


def test_e3w_card_record_the_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. Every hash of a definition the record and the software parts carry is the
    record's, the card's identity in each report among them; the box's sums name each run's kept files and log, the
    eight learners' records and traces, the six xbutil reports and the manifest's two files, and nothing else; the
    committed reports, logs, records.sha256 and manifest files are the bytes the sums name; each records.sha256 is one
    line naming records.bin with the expectation's hash, the model's, and for a learner the sums give it the same; the
    sums' hashes of the kept reads and head are the expectation's; each report has every record, its replay read back
    the expectation's list, its guard intact and `late` 0; each learner's operations are the expectation's script and
    the committed script's, each outcome the model's, and its registers at the end the expectation's. The step's log
    (`check_day`, and each run's start line from its order row and piece, run_piece and keep exit 0, its log's PASS
    line, KEEP IDENTICAL with its reads and head kept, each host-loaded run's records removed); the manifest files'
    lines in it; the judge JSON PASS, its lines the printed output's. The printed output, line for line: RUN lines
    IDENTICAL in the order's order; each learner operation taken, its bracket the report's and inside its window; 20
    of 20 registers; the order written before the update's naming, by the report's indexes, and the order's two rows
    the expectation's; the PROBE line at the cases' probe, rank 64 and all 64 taps, as the software part's probe; each
    station's READS of each model at the premise's count and its runs' epoch, flags 0; each station's PART line, its
    counts the software part's; the JUDGE line and its 115 quoted lines, E3W's committed judge output line for line,
    each station's line in it with the PART line's counts, the readings, and the software's last line; the VERDICT
    PASS; no line of a failure. It cannot see the records themselves, the flags, the times, power and temperatures of
    the log, nor the image beyond its SHA-256."""
    info = info_of()
    order = rows()
    names = [r[0] for r in order]
    learn = [r[0] for r in order if r[4] == "learn"]
    assert len(learn) == 2 * len(STATIONS)
    record = loaded(STEP + "/card-e3w-full.json")
    out = lines(STEP + "/compare-output.txt")
    specs = [loaded(CASES + "/cases.json")["spec_sha256"], record["spec_sha256"]] + \
        [part_of(s)["spec_sha256"] for s in STATIONS] + [expected(s)["spec_sha256"] for s in STATIONS] + \
        [expected(n)["spec_sha256"] for n in names] + \
        [loaded("%s/runs/%s/report.json" % (STEP, n))["identity"]["spec_hash"] for n in names]
    assert specs == [DEFINITION] * len(specs), "the record names another definition"
    box = sums(STEP + "/records-sha256.txt")
    assert sorted(box) == sorted(["%s/%s" % (n, k) for n in names for k in KEPT] + [n + ".log" for n in names]
                                 + ["%s/%s" % (n, k) for n in learn for k in ("records.bin", "trace.json")]
                                 + XBUTIL + MANIFEST_FILES)
    day = check_day(len(box))
    for name in MANIFEST_FILES:
        assert digest("%s/%s" % (STEP, name)) == box[name], name
        assert all(line in day for line in lines("%s/%s" % (STEP, name)) if line), name
    assert [m.group(1) for m in (re.match(r"^== \d\d:\d\d:\d\d ([\w-]+): ", line) for line in day) if m] == names
    assert record == {"form": "full", "verdict": "PASS", "lines": out, "failed": [], "spec_sha256": DEFINITION}
    assert not [line for line in out if any(word in line for word in FAILED_WORDS)]
    rb = loaded(CASES + "/cases.json")["record_bytes"]
    epochs = {}
    i = 0
    for name, case, blob, epoch, kind, script in order:
        s = case.split("/")[0]
        st, part = info["stations"][s], part_of(s)
        exp = expected(name)
        report = loaded("%s/runs/%s/report.json" % (STEP, name))
        model = model_by_name(name)
        for kept in ("report.json", "records.sha256"):
            assert digest("%s/runs/%s/%s" % (STEP, name, kept)) == box["%s/%s" % (name, kept)], (name, kept)
        assert digest("%s/runs/%s.log" % (STEP, name)) == box[name + ".log"], name
        assert data("%s/runs/%s/records.sha256" % (STEP, name)) == \
            ("%s  records.bin\n" % exp["sha256"]).encode("ascii"), "%s: not the model's records" % name
        if name in learn:
            assert box[name + "/records.bin"] == exp["sha256"], name
        assert (box[name + "/reads.bin"], box[name + "/head.bin"]) == (exp["reads_sha256"], exp["head_sha256"]), \
            "%s: its kept reads or head are not the model's" % name
        assert report["records"] == report["run"]["records"] == report["run"]["frames"] == exp["records"], name
        rep = report["replay"]
        assert (rep["read_back_sha256"], rep["recordings"], rep["frames"]) == \
            (exp["replay_sha256"], len(exp["replay_sha256"]), exp["frames"]), name
        assert rep["guard_intact"] is True and rep["late"] == 0 and rep["bytes"] == rep["declared"], name
        if kind == "load":
            epochs.setdefault(model, set()).add(int(epoch))
        run_log = lines("%s/runs/%s.log" % (STEP, name))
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
            assert (caps["update_frames"], caps["order_max"]) == (st["plan"]["update_frames"], ORDER_MAX), name
            head += r", --learn \S+/%s --count-bits %d --update-frames %d --order-max %d" % (
                re.escape(script), caps["count_bits"], caps["update_frames"], caps["order_max"])
        assert re.match(head + "$", day[at]), day[at]
        assert day[at + 1:at + 5] == [
            "%s run_piece exit 0" % name, run_log[0],
            "KEEP %s: IDENTICAL, %d records, every block the model's; %d reads and %d head records kept"
            % (name, exp["records"], exp["frames"] // GRID, HEAD),
            "%s keep exit 0; records.bin %d bytes for %d records of %d" % (name, rb * exp["records"],
                                                                            exp["records"], rb)], name
        if name in learn:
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
            [(k, o["op"], o["arg"], o["after"]) for k, o in enumerate(loaded("%s/%s" % (CASES, script)))], name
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
        assert (end["lrn_order"], end["lrn_cap_order"]) == (exp["end"]["lrn_order"], exp["end"]["lrn_cap_order"])
        assert out[i + 1] == ORDER_LINE % (name, ops[0]["arg"], end["lrn_order"], end["lrn_cap_order"]), out[i + 1]
        first, end_ = st["probe"]
        probe = part["runs"][model]["probe"]
        assert probe == {"records": end_ - first, "rank": TAPS, "exact": True, "equals_named": True}, name
        assert out[i + 2] == PROBE % (name, first, end_ - 1, probe["rank"], TAPS), out[i + 2]
        i += 3
    assert epochs == {"named": {1}, "v1": {1}, "matched": {0}}, epochs
    for s in STATIONS:
        premise = expected(s)
        assert out[i:i + len(MODELS)] == [READS % (s, m, premise["reads"][m], min(epochs[m])) for m in MODELS], s
        i += len(MODELS)
    for s in STATIONS:
        part = part_of(s)
        ms = part["models"]
        assert out[i] == PART % (s, part["n"], ms["matched"]["found"], ms["v1"]["found"], ms["named"]["found"]), out[i]
        i += 1
    m = re.match(JUDGE, out[i])
    assert m and int(m.group(2)) == 0, out[i]
    quoted = out[i + 1:i + 1 + int(m.group(1))]
    assert len(quoted) == int(m.group(1)) == QUOTES and all(x.startswith(QUOTED) for x in quoted)
    with open(E3W_OUTPUT, encoding="utf-8", newline="") as f:
        assert [x[len(QUOTED):] for x in quoted] == f.read().rstrip("\n").split("\n")
    for s in STATIONS:
        part = part_of(s)
        ms = part["models"]
        assert quoted.count(QUOTED + STATION % (s, part["order"], part["n"], ms["matched"]["found"],
                                                ms["v1"]["found"], ms["named"]["found"])) == 1, s
    assert quoted[-2:] == [QUOTED + READINGS, QUOTED + SOFTWARE]
    i += 1 + len(quoted)
    assert out[i:] == [VERDICT], out[i:]


def test_e3w_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the two skips above. The definition's hash is taken over its bytes, so one comment line changed
    is another definition. Under that hash each judge's test, called as it is, must skip by the name E3W-CARD-STALE,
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
    for test in (test_e3w_card_record_the_trees_e3w_judge_says_of_each_run_what_its_committed_output_says,
                 test_e3w_card_record_the_experiments_judge_on_the_software_parts_prints_what_the_card_parts_printed):
        with pytest.raises(pytest.skip.Exception) as skipped:
            test()
        reason = str(skipped.value)
        # The reason names the definition its record file holds: the tree's while the record is current, the record's
        # own once the definition has moved past it, so it is read from the file named.
        named = reason[len(STALE) + 2:].split(" names the definition ")[0]
        recorded = str(loaded(named).get("spec_sha256"))[:12]
        assert reason.startswith(STALE + ":") and other[:12] in reason and recorded in reason, reason
        print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
