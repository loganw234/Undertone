"""Stage E2 with the learner that whitens, E2W, on the card, its committed record, held: the committed files are still
those the day left, the tree's judges say of the record what their committed outputs say, and the record says what
those outputs say.

The card day was the lead's, on 2026-12-15 on the box's U50 (docs/studies/CARD-v11.md, day D10; the experiment is
parcel EW's, docs/model/ew.md), from the host tree exported at 4f2a80f, under the definition 2f704b5f..., round 10's,
on one image: img-v11a, s16x1, the full link of d12f8e5, DATA_CLK 100 MHz. Two steps, one after the other, each run on
the box by hw/ew/box_e2w.sh on recordings replayed from the card's HBM, copied back to the desktop, checked there
against the box's SHA256SUMS, and judged there by
`python hw/ew/e2w.py compare <cases> <runs> --form <form> --data <recordings>`:
  - 09:26:34 to 09:26:54: E2W's short form, 4 runs (s-learner, s-frozen, s-whitened and the control s-changed);
  - 09:27:50 to 09:30:23: E2W's full form, 7 runs in the order file's order (f-learner-p0, f-named-p1, f-frozen-p0,
    f-frozen-p1, f-whitened-p0, f-whitened-p1, and v1.0's learner at order 0, f-learner0-p0).
Both judges printed `== E2W VERDICT <form>: PASS`. The gate cannot run the day again: it needs the card, and the runs'
records and the recordings are not committed.

What the card's part rests on: bit identity, the model's authority (D0 section 2). Every record of every run the
model's, by its SHA-256 against the model's expectation, and its kept reads and head the model's; each learner's 91
operations taken at the model's records, its order in force before its first update's naming, its registers at the end
the model's; the set solved from each learner's own score words the model's (the named set; v1.0's at the named t).
The sensitivity readings, E2W's gain (the named set over the frozen model, +0.22302 in the full form, z +50.03, V3
GAINS) and its V4 REACHES, are E2W's software result (docs/studies/e2w/, its full run of 2026-12-14) given again by the
card's records word for word: the experiment's part made from the card's reads was the software part's entry by entry,
and E2W's judge on it printed its output on the software part byte for byte. They are not new evidence about
sensitivity.

What a reader has is under docs/studies/r10-records/e2w/:
  - cases/: the model's side, made on the desktop from 4f2a80f and hashed before the card ran: each form's list of
    SHA-256 as made then (short.sha256, full.sha256; paths `./...`), and the files of each cases folder that the
    judges' lines and this file read: cases.json, the run order, recordings.sha256, the learner's script (and in the
    full form v1.0's, script0-full.json), the software part, the blobs (frozen, whitened, named-<form>, and in the full
    form v1.0's set at the named t, named0-full.blob), the premise (expect/<form>.json) and each run's expectation
    (expect/<run>.json). cases/full/software-full.json is docs/studies/e2w/ew-e2w-part.json, E2W's committed full run,
    byte for byte;
  - short/, full/: what the judge printed (compare-output.txt, the day's own redirect with its CR LF made LF) and
    wrote (card-e2w-<form>.json); the box's SHA256SUMS of the run folder (records-sha256.txt); the box's log of the
    step (day.log); the image's manifest check and its control as the box wrote them; and for each run its log, its
    report.json and the box's records.sha256, its hash of the run's records.bin taken before keep ran.
Left out, with no hash here: every records.bin (the short form's four and the full form's two learners' came back; the
box removed the full form's five others after keep found them IDENTICAL), every kept read and head (reads.bin,
head.bin) and the box's hashes.json, whose block hashes and flags they hold; every trace.json; each step's six xbutil
reports, which the box's sums name and whose lines that matter the step's log holds; the planted manifests of the
manifest's control; the recordings; and the cases' .reads, .head and .records, stats-*.bin, train-*.bin, each case's
piece.json, schedule.json and replay.json, and table.json, which the cases' lists name and hash.

So this file holds, test by test:
  - the files: each file has the SHA-256 it had when it was put in the tree; the folder holds nothing else; no text
    file holds a CR byte (a blob is binary: it holds a NUL byte, which the eol stage skips); no file is a `.bin`;
  - E2W's runs, by the tree's E2W judge (skips by name, E2W-CARD-STALE, once the tree's definition is not the
    record's): for each form, the layout the cases hold (`e2w.layout_of_folder`, EW's layout of its plan and listing
    held to its windows) gives again, by `ew.runs_e2w`, the committed order (E2K's `read_order`) line for line, the
    box's records budget (E2K's `box_records`), the frames of all runs, and the learner's end counts
    (`e2w.end_counts`) cases.json gives; its scripts the committed ones. For each run: its model `e2w.model_of`'s; its
    piece (E2K's `case_piece`) the expectation's first frame and frames; its replay list made again (E2K's
    `replay_of`, and for s-changed the held piece's list with the changed recording in its place, tiled by E2K's
    `check_replay`) the expectation's and the card's read back; what `e2w.check_run` reads that the record carries:
    E2K's `run_end` of its report "pass", every record, its log's last line PASS, the replay's guard intact, the
    records' hash the box took the expectation's, the kept reads and head by the sums' hashes the expectation's; and
    `e2w.run_line` of it the printed RUN line, the RUN lines in the order's order. For each learner run, E2C's
    `ops_lines` and `registers_lines` and EW's `order_line` and `order_registers_line`, which E2W's judge calls, given
    the committed report and expectation, print the lines after its RUN line word for word, failing nothing; then its
    PROBE line at the cases' probe records naming its set's blob, its 64 taps' model coefficients E2K's
    `coefficients` of that set, the card's the same. The named set is the one `e2w.named_of` packs from the software
    part (v1.0's, for f-learner0-p0, `named_of(part, "reset")`), its hash the cases'; the frozen and whitened blobs are
    the experiment's (`test_e2k_drift.facts`, through `test_ew_e2w`);
  - E2W's judge on the software part (skips by name as above): `e2w.verdict_of` of each form's software part is PASS
    with no reason; E2W's judge (tests/test_ew_judge.py, through `e2w.judge_output`) run here on the software part
    prints the lines the card's JUDGE line quotes, byte for byte (E2K's `judge_differs` finds no clause), with the
    line count and exit code the JUDGE line gives, and returns 0; for the full form that output is
    docs/studies/e2w/judge-output.txt byte for byte;
  - the model's side, reading no definition and no judge: each committed file under cases/<form>/ has the SHA-256 its
    form's list, made before the card ran, gives it; the list names, beside the committed files, exactly the left-out
    files above; the expectations committed are each run's of the order and the premise, and nothing else; each
    expectation is its order row's run, its model by EW's rule, its kept reads, head and (s-whitened, s-changed)
    records the files the list hashed, every record, flags 0, its blocks its records'; each run's replay list is the
    listing's recordings that tile its piece, in order, with the changed one in s-changed's; the listing is the
    experiment's committed recordings (vectors/ew/recordings.json), and recordings.sha256 names each of them and the
    changed one; the software part is this layout's (its stage, name, seed, sizes and recordings) and names the cases'
    named set; each learner's expectation, the model's run of the card's piece, has the committed script, every
    outcome taken, its windows cases.json's, the order's two rows at the end, makes the software part's updates,
    resets, outcomes and every judged set of its model, the last the cases' set, and ends with cases.json's counts;
    s-changed's expectation is not s-whitened's, its first 64 records the same; the premise EQUAL, (L - H) / 64 reads
    a model; the full form's software part is E2W's committed part byte for byte;
  - the record and printed outputs agree, reading no definition and no judge. For each form: every hash of a
    definition the record carries is the record's, the card's identity in each report among them; the box's sums
    name each run's kept files and log, (short form) every run's records and trace, (full form) the two learners'
    records and traces, the six xbutil reports and the manifest's two files, and nothing else; the committed reports,
    logs, records.sha256 and manifest files are the bytes the sums name; each records.sha256 is one line naming
    records.bin with the expectation's hash, the model's, and where records.bin came back the sums give it the same;
    the sums' hashes of the kept reads and head are the expectation's; each report has every record, its replay read
    back the expectation's list, its guard intact and `late` 0; each learner run's operations are the script's, each
    taken, and its registers at the end the expectation's. The step's log: the image and its manifest by their
    SHA-256, the order file and cases.json the committed ones by theirs, the manifest's check OK and its control
    CONTROL-DETECTED with its four refusals by name as the two manifest files say, the bytes the form needs
    cases.json's, DATA_CLK 100 MHz read from the image, the card HEALTHY before and after with img-v11a's UUID loaded,
    each run's start line from its order row and piece, its run_piece and keep exit 0, its log's PASS line, its KEEP
    line IDENTICAL with its reads and head kept, (full form) each host-loaded run's records removed, no process
    holding the card's device files at the end, the sums' count, nothing STOPPED or REFUSED. The judge JSON PASS with
    its lines the printed output's. The printed output, line for line: each RUN line IDENTICAL in the order's order;
    each learner's 91 operations each taken, its bracket the report's and inside the expectation's window; 20 of 20
    registers; the order landed before the first update's write, by the report's indexes; lrn_order and lrn_cap_order
    the expectation's; the PROBE line at the cases' probe records, rank 64 and all 64 taps, naming the learner's set,
    each tap's card coefficient the model's and the software part's set's; each model's READS at the premise's count
    (16,000 short, 200,000 full) at its epoch, flags 0; the short form's CONTROL s-changed SEEN at the cases' changed
    record with two values that differ, the box's records of s-changed not s-whitened's; the PART line's counts the
    software part's; the JUDGE line and its 32 quoted lines, which end with the software verdict PASS and say the
    parts as stated (for the full form, docs/studies/e2w/judge-output.txt line for line); the VERDICT PASS; no line of
    a failure;
  - the control: one comment line of the definition changed makes each of the two judges' tests skip by that name,
    naming the other hash.

This file is the lead's and is NOT named test_p0_*. It is the record's, and is not named test_gate_* either: it adds
no row to tests/gates.toml.

What it cannot see:
  - whether the record is what the card gave: no card runs here. A record with every file and its hash changed in
    step passes. The round's ledger, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the model's
    expectation, and the kept reads and heads only by the sums' SHA-256 against the expectation's and the cases'
    lists'. Each run's block hashes and its flags are in the box's hashes.json and in records.bin, left out: the
    card's flags are not held at all, and the READS lines' "flags 0" is held as printed;
  - what needs the card's records, its kept reads or the recordings: `e2w.check_run` itself (its block comparison,
    the reads and head field by field, the flags), the probe's solve (its card column is held as printed), every read
    against the statistics' (stats-*.bin left out), the control's first difference (held as printed, at the cases'
    record), and the experiment's part made from the card's reads (`e2w.card_part`, which the PART and JUDGE lines
    rest on). That part is not committed: the PART line's counts are held against the software part's, and the
    JUDGE line's quoted output against E2W's judge run here on the software part, which is what the card's part
    prints when it is the software part, as the PART line says it is;
  - the premise's own work: the statistics' reads are not committed, and expect/<form>.json's EQUAL is held as
    written;
  - the pieces, schedules and replay lists as the box read them: they are held only by the cases' lists; the replay
    lists are made again here from cases.json, and the truth records each piece injected are not held at all;
  - the recordings: held by their payloads' SHA-256 in the listing against the experiment's committed listing, and
    by the card's read back; recordings.sha256's whole-file hashes are held against no file;
  - the host tree on the box: the step's log names its files by their SHA-256, held here only as the log's bytes, not
    against 4f2a80f's files;
  - what is held only by a file's hash: each report's queue peak, least slack and the times of each operation; the
    steps' times; the card's power and temperatures; the box's free space. The bookings are not held at all;
  - the image itself: the step's logs name it and its manifest by their SHA-256, and its clock as the image declares
    it; no clock was read on the card;
  - docs/studies/CARD-v11.md: no test reads the study, so a figure miscopied there from the record is seen only by
    reading the two side by side;
  - a change to the experiment's code (tests/test_ew_e2w.py, tests/test_ew_judge.py, E2F's probe, the statistics) or
    to E2W's, E2K's or E2C's judge that changes what they print: the judges' tests then fail, not skip; only the
    definition's hash names the record stale;
  - whether the judges are right: their own gates are EW's, in tests/test_ew_e2w_card.py and tests/test_ew_*.py.
"""
import hashlib
import json
import os
import re

import pytest

from spec import constants as C

from hw.ew import e2w
from hw.ew import ew as EW

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = os.path.join(ROOT, "docs", "studies", "r10-records", "e2w")
E2W_PART = os.path.join(ROOT, "docs", "studies", "e2w", "ew-e2w-part.json")
E2W_OUTPUT = os.path.join(ROOT, "docs", "studies", "e2w", "judge-output.txt")
RECORDINGS = os.path.join(ROOT, "vectors", "ew", "recordings.json")
# SHA-256 of the committed files, taken with hashlib when they were put in the tree, 2026-12-15. The two lists under
# cases/ are those hashed with the cases before the card ran (card/v11-4f2a80f/e2w-cases-<form>.sha256 in the round's
# folder).
SHA256 = {
    "cases/full.sha256": "67c9d1a841f9db80df533fae365b8c7e5f41649c53231bf7243fd45853297b00",
    "cases/full/cases.json": "b2e1a8cdd6df9a45a6f2c74c362897f144b023d8ca68860c7c3567e74c177aa8",
    "cases/full/expect/f-frozen-p0.json": "146273b601925e2eaee27a390959fb06c7ece3087e5361eab12e7741265976a2",
    "cases/full/expect/f-frozen-p1.json": "a9ac6003441238b2b8394212671bc2df11ecbdf3743ccca34b1d64acd983ffeb",
    "cases/full/expect/f-learner-p0.json": "a560f075f357f45f798b1364cfc684bfe47d6d673497c7e3b430b5cf05dd7e2b",
    "cases/full/expect/f-learner0-p0.json": "02d0e1e35767773880f0f3bbfbc10ccd935942d78d741212a8c09d87e86144a0",
    "cases/full/expect/f-named-p1.json": "52585ead70043de3f3abe090709687ce63b3fb2e914147866ac91371636bca5d",
    "cases/full/expect/f-whitened-p0.json": "e3c73e062db4442b7554c2070bd5ad83f3b87359fc056ee129c5c37952f82712",
    "cases/full/expect/f-whitened-p1.json": "493121f7e0503bfcebaadea94ffcf13abc1c0dc2f991e1c9f49c3b3e6a6b5cef",
    "cases/full/expect/full.json": "7c141496942554831574638649413cf5cc5f9bfce06fbbe679d1c2ccc34c596e",
    "cases/full/frozen.blob": "1030a47af4a4de4054b6260fe1740651ec34f3b82a71b2a61ce79cf0b575e2d8",
    "cases/full/named-full.blob": "753b8a1b839b83c98800c6f2076411a274763f368468cfcd0fcdcf2de557a946",
    "cases/full/named0-full.blob": "c28151539f08cfa13f14dd9a46c49ddf9bc4b8b0dfbaab8b6232b73b33f8b67b",
    "cases/full/order-full.txt": "f6ed7b9951b4935799f1762f80df4ccef3fbc3817e8cddf1757161f27a7d903f",
    "cases/full/recordings.sha256": "f9e42d161d7c8b7c0ad5d39bc910d9d09c81defb6f9428d39db26d9e605d89ab",
    "cases/full/script-full.json": "3a13480e5f2039075e71ebc07357ee3fcb46f505c8fa0ad83c1946370952b1b2",
    "cases/full/script0-full.json": "148744dce69a2fa66adc55b9b8621a0c9f9a89943cea88cb61c8faa07d0ac83e",
    "cases/full/software-full.json": "e07dd496f32726b56470e1193849a5f953ab6baac3578aea833033ef18b9d4f3",
    "cases/full/whitened.blob": "724c2b46cb1b24c06c399babba882a29fb9cdff4693ad202c848065b7f7acfaa",
    "cases/short.sha256": "1c26010bcb8e0976ff31c783d77de667e2ed6f0f5509fe59b4a5f26db7348fbb",
    "cases/short/cases.json": "c789a725db2c1531b4884e4f83be00cb285bdb796b8f7f467e742bdac82b71dc",
    "cases/short/expect/s-changed.json": "0cd85ca93fd305090505aefeaf46067b0001c165e5a2e42bc4b39b21b88bdfbc",
    "cases/short/expect/s-frozen.json": "2cf2ea6f4a5c1745078d72c0fc073ef64e6c91668117853bd137a0904f9c7c64",
    "cases/short/expect/s-learner.json": "065c3e659d2df163f3f262b9e48c96181ccee7bffa57ad148f9e8a7ab26d7629",
    "cases/short/expect/s-whitened.json": "901e9ab34f9ed2b851973e0cb2b045c75f1ed8d144e3edba73bf1e562ed18c78",
    "cases/short/expect/short.json": "a22580ee61a1c930583dc6b42c670d07147894acabe15e7e82abe062d72ba81b",
    "cases/short/frozen.blob": "1030a47af4a4de4054b6260fe1740651ec34f3b82a71b2a61ce79cf0b575e2d8",
    "cases/short/named-short.blob": "a153442e7dcc13f6cbcbbda08a03af9567353c1b0064ae6da98b00b9169ce872",
    "cases/short/order-short.txt": "d923367c2a74217fc96156a2ebdb6ca1d3d6953ad81b44f4b596675f5c245190",
    "cases/short/recordings.sha256": "6b110bbc08a1e3ad85ecf95479b9cea25a0b9b2f1d9060ac69f4a72c01797548",
    "cases/short/script-short.json": "3a13480e5f2039075e71ebc07357ee3fcb46f505c8fa0ad83c1946370952b1b2",
    "cases/short/software-short.json": "dc642960fbf3e46760f4ea10b3854a21f15ff58291550b111bf58ce4cd052558",
    "cases/short/whitened.blob": "724c2b46cb1b24c06c399babba882a29fb9cdff4693ad202c848065b7f7acfaa",
    "full/card-e2w-full.json": "c3186aa41fe38cefb10b43d9d0686204355b7e11f04286f9e9732683c80b6018",
    "full/compare-output.txt": "83e6de909e29f4d05076a82df4ac81778d3f450ee93e422ebe1f0cb1d1f79693",
    "full/day.log": "21a2b542fc7e086ac2f29dcdb44903a706e6e2ca6d7673485f8e4b2f06fa37b8",
    "full/manifest-check.txt": "0e3430f27d54e0653063b6ae39e85edf82110cce1e4c3d6758668fb7a734c828",
    "full/manifest-control.txt": "bdbf751d93c2dec729bef5f45eee24a20f076d47d6686cda04564b43599fed02",
    "full/records-sha256.txt": "e899e6eeb2acdde7955c3c28ad29b038fb818377d7466d52d46228c2c16fd569",
    "full/runs/f-frozen-p0.log": "7d85fd22052192f6864f94ac3a756d198cad03007a00acea613f1fd2f97d866e",
    "full/runs/f-frozen-p0/records.sha256": "ae6534d3d0b80709e2bdbf0e90c80b55f5a2cc211b814f33fb8dd565b463d407",
    "full/runs/f-frozen-p0/report.json": "3e1e4a0686ca2b3b24279ec4ea5077453be439ff0406e4c3ffc25be8a1c7ebeb",
    "full/runs/f-frozen-p1.log": "429075c8394801f8bf718d9ceef703273f22e398b7847a411edf71886c8544dd",
    "full/runs/f-frozen-p1/records.sha256": "103b8402e105b63b2e0b783d1a523504e025320cc7470de58f4506243e98ab22",
    "full/runs/f-frozen-p1/report.json": "fa2870e9cbf834d41ab822493c27dd09dd384340b7a3d98f27b8793fbe40a523",
    "full/runs/f-learner-p0.log": "e3875693947fc0c4bca0ce1fe20cfc358fa807a5f2e733564aa8fda8dfee3e59",
    "full/runs/f-learner-p0/records.sha256": "602905bc9d933532c7e64f5a5c6c964832044075fd954ed71b05befbe5d9bfc0",
    "full/runs/f-learner-p0/report.json": "40421868d1205456ac14e0fc02f80ef5d4d8c3f4e0820304300179dfd973ee7d",
    "full/runs/f-learner0-p0.log": "0df2a400beaf88879cf56c58729c622d7c099146d768f0f9c0e707411f1694d1",
    "full/runs/f-learner0-p0/records.sha256": "51d1e84ad816be745357155c3a2d53e8311f1a13a50f1f7161ad574d0bed7194",
    "full/runs/f-learner0-p0/report.json": "e676f05625fc295186c520f48ccd654cd6f5f1b84fbae53997b96fa317407f98",
    "full/runs/f-named-p1.log": "5b9771ab01097f4baea5de8b3b9604615cbf11784721f5fca647a9ae0c03f87b",
    "full/runs/f-named-p1/records.sha256": "b110d84534fa9cc474d06e4e173b92bc248d73bf6c87229cbc9f9d12fa1c4c19",
    "full/runs/f-named-p1/report.json": "226c5152cbbe5454722e85733c7060e98e1e3213216c0fec62e56eeabc7b9a8e",
    "full/runs/f-whitened-p0.log": "8e4f1568a196119a2894929c35b6d655efff5b7c0562797a3d5b83a8e9f7987d",
    "full/runs/f-whitened-p0/records.sha256": "b2ce833ccb487db509b1486ad91adaa5a254c49c0235122771c9dc967767fd02",
    "full/runs/f-whitened-p0/report.json": "3e1e4a0686ca2b3b24279ec4ea5077453be439ff0406e4c3ffc25be8a1c7ebeb",
    "full/runs/f-whitened-p1.log": "40cb68a7f4f44c2ca4054fc3bb1f13becf8b20425efd2778ef616ec672c96a6e",
    "full/runs/f-whitened-p1/records.sha256": "d654b68d26719ccd9cc10565115edb1b14cd85d54e6e503459ebc10cb74d1be2",
    "full/runs/f-whitened-p1/report.json": "44c6704efd6e8998c3e39586b65dcdf6411e9b2441755215680c760e841d72c5",
    "short/card-e2w-short.json": "509ca2f3eeb84c235073ed73e07112d593d472b68dc30954cbf74af914277d6f",
    "short/compare-output.txt": "e24108db101f178af3b8323914e834751d904f7d1b5051fb6a3522789da28963",
    "short/day.log": "d1ad870c49661220a2d33dfd4f64cc4b3fd63ee6c1026b90fb25b198354f0c5a",
    "short/manifest-check.txt": "0e3430f27d54e0653063b6ae39e85edf82110cce1e4c3d6758668fb7a734c828",
    "short/manifest-control.txt": "bdbf751d93c2dec729bef5f45eee24a20f076d47d6686cda04564b43599fed02",
    "short/records-sha256.txt": "0adfc61ba6a9048b5e62c72f604d951264cbed12f9f81c4bd258cabc97ebeb2e",
    "short/runs/s-changed.log": "a7e14a22669b12a1e88b30593ced8d9665c774fa8fe09288f1c83b6bc5a0abaf",
    "short/runs/s-changed/records.sha256": "4acc3f5e453f5f499c64678457c57838c05a5a50678765478a7e6ce27c9aa9e4",
    "short/runs/s-changed/report.json": "4062b546bc43b54d2bfdff0e5aac35d5f9efa6018e2c3e6f80c5185691072b6a",
    "short/runs/s-frozen.log": "7ed4c89fcaca0c3129839305a3ff613e4e6db75bdda84e2eb4b32dafa2c80b9c",
    "short/runs/s-frozen/records.sha256": "584a631a9fd094995bb3c120f50a330d6a8a7012e74a44f0e1e61f15352fcd1c",
    "short/runs/s-frozen/report.json": "55ccdf60fba2b40cd043fce9312988d52bae57c2edf1ccefcc217dd3c13835b4",
    "short/runs/s-learner.log": "4d29f7514da68a5dc13ebda7b5296fca3bf1cf99d775dc159d3efa5519fcce02",
    "short/runs/s-learner/records.sha256": "94e7eaf64a5e2df63ed3f491d60348f3c072381c465856c7e022900029011865",
    "short/runs/s-learner/report.json": "59d1bef52152777fdffdb8ec3950cb06359a538843202058bf083529ff9090d4",
    "short/runs/s-whitened.log": "d5c91f06bdc0fbec4e9caa08f9fd4854805ec026a5e4d2aa918fa8067592c09c",
    "short/runs/s-whitened/records.sha256": "4f9cbacd54392b1dddcf24477d9d5260619641223645a2e587a69cb706892015",
    "short/runs/s-whitened/report.json": "88a79bbb64013ec979f4cfc40102b43b255f47b7fce81226810c422f524cfa6c",
}
# The definition the record was made under, the image and its manifest by their SHA-256, the commit the manifest names
# and the image's xclbin UUID, which the card held before and after each step (each step's own log).
DEFINITION = "2f704b5f82811ab009d8ae3b4849bfe8a266f893e01756f6c35133bb76d93fa1"
IMAGE = "4d33a6c9b45587dca10bdf979eae3967eb8713345d3979150c9bdd872483f4f8"
MANIFEST = "9d10e82b07b3f07f46985026f8057d133f6dcf7c0a9bcdd04399dd5ab3a7d784"
COMMIT = "d12f8e58b5f78c4a3d052579f1b462a5e985ae66"
UUID = "2A187041-3298-81E0-ADAE-2FF84F532955"
LINK = "/data/undertone-r10/img-v11a/out/undertone_hw.xclbin"
LINK_MANIFEST = "/data/undertone-r10/img-v11a/out/undertone_hw.manifest.txt"
HOST = "/data/undertone-r10/v11/host-4f2a80f"
FORMS = ("short", "full")
MODELS = ("named", "frozen", "whitened")
XBUTIL = ["%s_%s.txt" % (when, report) for when in ("before", "after")
          for report in ("dynamic-regions", "electrical", "thermal")]
MANIFEST_FILES = ["manifest-check.txt", "manifest-control.txt"]
KEPT = ("records.sha256", "reads.bin", "head.bin", "hashes.json", "report.json")
GRID, HEAD, TAPS, REGISTERS, OPERATIONS, ORDER, ORDER_MAX, QUOTES = 64, 64, 64, 20, 91, 2, 2, 32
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
RUN = ("== E2W RUN %s: IDENTICAL, every record the model's; its kept reads and head the model's; its replay read back "
       "its list's")
OP = "   %s op %d %s(%d): taken, the model's taken; bracket [%d, %d] inside [%d, %d]; margin left %d"
ORDER_LINE = ("   %s: the order(%d) landed by next index %d, the first update's write began at %d: the order in force "
              "at its naming")
ORDER_ROWS = "   %s the order's rows at the end: lrn_order %d, lrn_cap_order %d, the model's"
PROBE = ("== E2W PROBE %s: records %d to %d: the windows rank 64; the set solved from the card's own score words is "
         "%s at all 64 taps; it gives the card's score at all %d records")
TAP = r"^   tap +(\d+): card (-?\d+), model (-?\d+)$"
READS = "== E2W READS %s: %d reads, each the continuous stream's, epoch %d, flags 0"
CONTROL = (r"^== E2W CONTROL s-changed: SEEN: one sample of %s changed \(stream index %d\) gives records the same as "
           r"s-whitened's to record %d, and different there, score (-?\d+) where s-whitened's is (-?\d+), as "
           r"predicted$")
PART = ("== E2W PART: the experiment's part on the card's reads is the software part's, entry by entry and check by "
        "check; the instruments' verdict PASS, the software's; found of %d: %s")
JUDGE = (r"^== E2W JUDGE: E2W's judge \(tests/test_ew_judge\.py\) on the card's part printed its output on the software "
         r"part byte for byte, (\d+) lines, and returned (\d+), as it did there:$")
QUOTED = "   "
SOFTWARE_VERDICT = "== E2W SOFTWARE VERDICT: PASS"
AS_STATED = "  the parts against the experiment as stated: as stated"
# Each phrase a line of E2W's judge, of E2K's and E2C's lines it calls, or of E2W's own judge prints only when
# something failed. "OUTSIDE" alone is not one: V5 POWER says v1.0's set is "OUTSIDE" V4's check when it holds; nor is
# "NOT HELD", a finding that is not in the verdict.
FAILED_WORDS = ("NOT AS IT", "NOT the model's", "NOT the software's", "NOT RUN", "NOT SEEN", "NOT AS STATED", "DIFFER",
                "NOT before", "OUTSIDE its", "report.json has no", "no learner registers", "no set solved",
                "does not give", "condition not met", "REFUSED", "could not", "not every model", "FAIL")
STALE = "E2W-CARD-STALE"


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


def model_by_rule(case, blob, kind, script):
    """A run's model by EW's rule, read here: the named learner and a load of the named set "named", v1.0's learner (its
    script the order 0's) "reset", a fixed set by its blob, the s-changed control none."""
    if kind == "learn":
        return "reset" if script.startswith("script0-") else "named"
    if blob.startswith("named-"):
        return "named"
    return None if case.endswith("/changed") else blob[:-len(".blob")]


def set_of(form, model):
    """(the blob file of a learner's set, the cases.json key of its hash, the software part's entry model)."""
    return {"named": ("named-%s.blob" % form, "named_sha256", "whitening"),
            "reset": ("named0-%s.blob" % form, "reset_named_sha256", "reset")}[model]


def entry(part, model, g):
    found = [e for e in part["entries"] if e["model"] == model and e["g"] == g]
    assert len(found) == 1, (model, g)
    return found[0]


def named_entry(part, model="whitening"):
    (_m, g), = part["named"].items()
    return entry(part, model, g)


def found_clause(part):
    """The PART line's counts, each entry's found as the part holds it."""
    return ", ".join("%s%s %s" % (e["model"], "" if e["g"] is None else " g=%d" % e["g"],
                                  "no set, %s" % e["unmade"] if e.get("unmade") else e["found"])
                     for e in part["entries"])


def judged_files():
    """Every committed file that names the definition it was made under: what the judges' tests read."""
    out = []
    for form in FORMS:
        out += ["cases/%s/cases.json" % form, "cases/%s/software-%s.json" % (form, form),
                "cases/%s/expect/%s.json" % (form, form), "%s/card-e2w-%s.json" % (form, form)]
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
    """A step's log: its first line, the form's, from the host tree at 4f2a80f, img-v11a, every run; the image and its
    manifest named by their SHA-256 and paths, and the order file and cases.json the committed ones by theirs; the
    manifest's check OK and its control CONTROL-DETECTED, each of its four refusals by its name; the bytes the form
    needs cases.json's; DATA_CLK 100 MHz read from the image; each xbutil report exit 0, the card HEALTHY before and
    after with img-v11a's UUID loaded; no process holding the card's device files at the end; the box's sums of the
    run folder `count` files; nothing STOPPED or REFUSED; the log's last line its end."""
    info = info_of(form)
    day = lines(form + "/day.log")
    assert re.match(r"^== \d\d:\d\d:\d\d E2W on the card, the %s form, at /data/undertone-r10/ew/e2w/run-%s-\d{6}; "
                    r"host tree %s; image %s; cases \S+; recordings \S+; runs: all$"
                    % (form, form, re.escape(HOST), re.escape(LINK)), day[0]), day[0]
    box = hashed(day)
    assert box.get(LINK) == IMAGE and box.get(LINK_MANIFEST) == MANIFEST, form
    for name in ("order-%s.txt" % form, "cases.json"):
        assert [h for path, h in box.items() if path.endswith("/" + name)] == \
            [digest("cases/%s/%s" % (form, name))], "%s: the box's %s is not the committed one" % (form, name)
    assert OK_MANIFEST in day and CONTROL_DETECTED in day, form
    assert [line for line in day if line.startswith("control: ")] == CONTROLS, form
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


def test_e2w_card_record_the_files_are_the_ones_the_card_day_left():
    """Each committed file has the SHA-256 SHA256 gives it, the folder holds no file SHA256 does not name, no text file
    holds a CR byte (a blob is binary, and holds a NUL byte, which the eol stage skips), and none is a `.bin`. It
    cannot see a file changed with its hash changed in step here, nor whether a hash here is the one the file had on
    the day: the box's sums and the cases' lists, which the tests below hold, are that evidence for the files they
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


def test_e2w_card_record_the_trees_e2w_judge_says_of_each_run_what_its_committed_output_says():
    """For each form: the layout the committed cases hold (`e2w.layout_of_folder`) gives again, by `ew.runs_e2w`, the
    committed order (E2K's `read_order`) line for line, its scripts the committed ones, the box's records budget (E2K's
    `box_records`), the frames of all runs, and the learner's end counts (`e2w.end_counts`) cases.json gives. For each
    run: its model `e2w.model_of`'s; its piece (E2K's `case_piece`) the expectation's first frame and frames; its
    replay list made again (E2K's `replay_of`, and for s-changed the held piece's list with the changed recording in
    its place, tiled by E2K's `check_replay`) the expectation's and the card's read back; what `e2w.check_run` reads
    that the record carries: E2K's `run_end` of its report "pass", every record, its log's last line PASS, the
    replay's guard intact, the records' hash the box took the expectation's, the kept reads and head by the sums'
    hashes the expectation's; and `e2w.run_line` of it the printed RUN line, the RUN lines in the order's order. For
    each learner run, E2C's `ops_lines` and `registers_lines` and EW's `order_line` and `order_registers_line`, given
    the committed report and expectation, print the lines after its RUN line word for word, failing nothing; then its
    PROBE line at the cases' probe records naming its set's blob, its 64 taps' model coefficients E2K's `coefficients`
    of that set, the card's the same. Each set is the one `e2w.named_of` packs from the software part, its hash the
    cases'; the frozen and whitened blobs are the experiment's. Skips by name, E2W-CARD-STALE, once the definition is
    not the record's. It cannot see `check_run`'s own work (the records block by block, the kept reads and head field
    by field, the flags), the probe's solve, the reads against the statistics', or the control's first difference:
    those need the card's records, kept reads or the recordings, which are not committed."""
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    K2 = e2w.K2
    for form in FORMS:
        cases = os.path.join(FOLDER, "cases", form)
        lay, info = e2w.layout_of_folder(cases, form)
        order = K2.read_order(cases, form)
        made = EW.runs_e2w(lay)
        assert [K2.order_line(r) for r in order] == [K2.order_line(r) for r in made] == \
            lines("cases/%s/order-%s.txt" % (form, form)), "the judge no longer makes %s's order" % form
        assert lay["script"] == loaded("cases/%s/script-%s.json" % (form, form)), form
        if form == "full":
            assert lay["script0"] == loaded("cases/full/script0-full.json"), form
        assert K2.box_records(lay, made) == (info["box_kept_records_bytes"], info["box_largest_removed_bytes"])
        assert sum(K2.case_piece(lay, r["case"]).frames for r in made) == info["frames"], form
        learner, held = EW.pieces_e2w(lay)
        assert e2w.end_counts(lay["plan"], learner[0].frames) == info["end_counts"], form
        software = software_of(form)
        sets = {"named": data("cases/%s/named-%s.blob" % (form, form))}
        assert e2w.named_of(software) == sets["named"] and K2.blob_hash(sets["named"]) == info["named_sha256"], form
        if form == "full":
            sets["reset"] = data("cases/full/named0-full.blob")
            assert e2w.named_of(software, "reset") == sets["reset"], form
            assert K2.blob_hash(sets["reset"]) == info["reset_named_sha256"], form
        else:
            assert info["reset_named_sha256"] is None, form
        facts = e2w.W2.K.facts()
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
            model = e2w.model_of(r)
            assert model == exp["model"], name
            pc = K2.case_piece(lay, r["case"])
            assert (pc.first, pc.frames) == (exp["first"], exp["frames"]), name
            rep = K2.replay_of(lay, held[0] if r["case"].endswith("/changed") else pc)
            if r["case"].endswith("/changed"):
                ch = info["changed"]
                row = [e for e in lay["listing"] if e["file"] == ch["replaces"]]
                assert len(row) == 1 and ch["replaces"] in [x["file"] for x in rep["recordings"]], name
                rep = {"frames": rep["frames"], "recordings": [
                    {"file": ch["file"], "payload_sha256": ch["payload_sha256"]} if x["file"] == ch["replaces"] else x
                    for x in rep["recordings"]]}
                K2.check_replay(lay, pc, rep, lay["listing"] + [dict(row[0], file=ch["file"],
                                                                     payload_sha256=ch["payload_sha256"])])
            assert report["replay"]["read_back_sha256"] == exp["replay_sha256"] == \
                [x["payload_sha256"] for x in rep["recordings"]], "%s: not its replay list" % name
            assert K2.run_end(report) == "pass", name
            assert report["records"] == report["run"]["records"] == exp["frames"], name
            assert log and log[-1].startswith("PASS host.run_case"), name
            assert report["replay"]["guard_intact"] is True, name
            assert data("%s/runs/%s/records.sha256" % (form, name)) == ("%s  records.bin\n" % exp["sha256"]).encode()
            assert box.get(name + "/records.bin", exp["sha256"]) == exp["sha256"], name
            assert (box[name + "/reads.bin"], box[name + "/head.bin"]) == (exp["reads_sha256"], exp["head_sha256"])
            line = e2w.run_line({"name": name, "ok": True, "why": []})
            printed.append(line)
            if r["kind"] != "learn":
                continue
            ops = (report.get("learner") or {}).get("ops")
            op_lines, ops_bad = e2w.C2.ops_lines(name, exp, report)
            reg_lines, regs_bad = e2w.C2.registers_lines(name, exp, report)
            o1, o1_bad = e2w.O.order_line(name, ops)
            o2, o2_bad = e2w.O.order_registers_line(name, exp, report)
            assert (ops_bad, regs_bad, o1_bad, o2_bad) == (None, None, None, None), (name, ops_bad, regs_bad, o1_bad,
                                                                                     o2_bad)
            mine = [QUOTED + x for x in op_lines + reg_lines + [o1, o2]]
            assert out.count(line) == 1, "the judge no longer prints %s's RUN line as it did" % name
            at = out.index(line) + 1
            assert out[at:at + len(mine)] == mine, "the judge no longer says of %s's report what it printed" % name
            first, count = info["probe"]
            blob_name = set_of(form, model)[0]
            assert out[at + len(mine)].startswith("== E2W PROBE %s: records %d to %d: " % (
                name, first, first + count - 1)) and (" is %s at all " % blob_name) in out[at + len(mine)], name
            taps = tap_lines(out, at + len(mine) + 1)
            want = K2.coefficients(sets[model])
            assert [t[0] for t in taps] == list(range(len(want))) == list(range(TAPS)), name
            assert [t[2] for t in taps] == want == [t[1] for t in taps], name
        assert [line for line in out if line.startswith("== E2W RUN ")] == printed, \
            "the judge no longer says of %s's runs what its committed output says" % form


def test_e2w_card_record_e2ws_judge_on_the_software_part_prints_what_the_card_part_printed():
    """For each form: `e2w.verdict_of` of the committed software part is PASS with no reason; E2W's judge,
    `tests/test_ew_judge.py` through `e2w.judge_output`, run here on the software part, prints the lines the card's
    JUDGE line quotes, byte for byte (E2K's `judge_differs`, given the quoted output and the code the JUDGE line gives,
    finds no clause), as many lines as the JUDGE line says, and returns 0; for the full form that output is
    docs/studies/e2w/judge-output.txt byte for byte (E2K's `against_output` finds no line). Skips by name,
    E2W-CARD-STALE, as above. It cannot see the card's part: `e2w.card_part` made it from the card's records and reads
    and the recordings, none committed, and the card's JSON keeps only the judge's lines. The quoted output is held to
    what the software part prints, which is what the card's part prints when it is the software part's, entry by
    entry, as its PART line says (the last test holds that line's counts to the software part's)."""
    reason = stale_reason(judged_files())
    if reason is not None:
        pytest.skip(reason)
    for form in FORMS:
        software = software_of(form)
        assert e2w.verdict_of(software) == ("PASS", []), form
        text, code = e2w.judge_output([software], form)
        out = lines(form + "/compare-output.txt")
        at = [i for i, line in enumerate(out) if line.startswith("== E2W JUDGE: ")]
        assert len(at) == 1, form
        m = re.match(JUDGE, out[at[0]])
        assert m, out[at[0]]
        quoted = out[at[0] + 1:-1]
        assert all(x.startswith(QUOTED) for x in quoted) and len(quoted) == int(m.group(1)), form
        card = "".join(x[len(QUOTED):] + "\n" for x in quoted)
        assert e2w.K2.judge_differs(card, int(m.group(2)), text, code) == [], \
            "E2W's judge no longer prints on %s's software part what the card's part printed" % form
        assert code == 0 and len(text.rstrip("\n").split("\n")) == int(m.group(1)), form
        if form == "full":
            with open(E2W_OUTPUT, "rb") as f:
                committed = f.read()
            assert text.encode("utf-8") == committed and e2w.K2.against_output(text, committed.decode("utf-8")) is None


def test_e2w_card_record_the_models_side_is_what_was_hashed_before_the_card():
    """Reads no definition and no judge. For each form: each committed file under cases/<form>/ has the SHA-256 its
    form's list, made from 4f2a80f before the card ran, gives it, and the list names beside them exactly the files the
    record leaves out (each run's .reads and .head, the short form's two .records, the statistics' reads and the
    training frames, each case's piece, schedule and replay list, and the noise table); the expectations committed
    are each run's of the order and the premise, and nothing else; each expectation is its order row's run, its model
    by EW's rule, its kept reads, head and records the files the list hashed, every record, flags 0 and its blocks
    its records'; each run's replay list is the listing's recordings that tile its piece, in order, the changed one in
    s-changed's at the cases' record; the listing is vectors/ew/recordings.json's, and recordings.sha256 names each
    recording and the changed one; the software part is this layout's and names the cases' named set; each learner's
    expectation, the model's run of the card's piece, has the committed script, every outcome taken, its windows
    cases.json's (v1.0's learner's the order 0's), the order's two rows at the end, makes the software part's updates,
    resets, outcomes and every judged set of its model, the last the cases' set, and ends with cases.json's counts;
    s-changed's expectation is not s-whitened's, its first 64 records the same; the premise EQUAL, (L - H) / 64 reads
    a model. The full form's software part is docs/studies/e2w/ew-e2w-part.json byte for byte. It cannot see that the
    lists are the ones made before the card: their hashes are held only by SHA256, and the files that are not
    committed only by those lists."""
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
        assert (info["order"], info["order_max"]) == (ORDER, ORDER_MAX), form
        files = sums(prefix + "recordings.sha256")
        assert sorted(files) == sorted([e["file"] for e in info["listing"]] + ([changed["file"]] if changed else []))
        assert info["recordings"] == len(files) and (changed is None) == (form == "full"), form
        software = software_of(form)
        assert (software["stage"], software["name"], software["seed"], software["length"], software["A"],
                software["B"]) == ("e2w", form, info["seed"], info["L"], info["H"], info["B"]), form
        assert [{k: e[k] for k in ("file", "first", "frames", "payload_sha256")} for e in software["recordings"]] \
            == info["listing"], "the software part is not this layout's"
        assert named_entry(software)["blob_sha256"] == info["named_sha256"], form
        first, count = info["probe"]
        assert software["probe_stretch"] == [first, first + count], form
        assert software["probe"] == {"records": count, "rank": TAPS, "exact": True, "equals_named": True}, form
        premise = expected(form, form)
        assert premise == {"form": form, "premise": "EQUAL", "spec_sha256": DEFINITION,
                           "reads": dict((m, (info["L"] - info["H"]) // GRID) for m in MODELS)}, premise
        for name, case, blob, epoch, kind, script_name in order:
            exp = expected(form, name)
            assert (exp["name"], exp["case"], exp["blob"], exp["epoch"], exp["kind"]) == \
                (name, case, blob, int(epoch), kind), name
            model = model_by_rule(case, blob, kind, script_name)
            assert exp["model"] == model, name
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
            if kind != "learn":
                continue
            reset = model == "reset"
            mine_part = software["order0"] if reset else software
            _blob, key, entry_model = set_of(form, model)
            assert exp["first"] == 0 and exp["script"] == loaded(prefix + script_name), name
            assert len(exp["script"]) == OPERATIONS and exp["script"][0] == {"op": "order", "arg": 0 if reset else ORDER,
                                                                             "after": 0}, name
            assert exp["outcomes"] == [None] * OPERATIONS, name
            assert exp["windows"] == (info["windows0"] if reset else info["windows"]), name
            assert (exp["end"]["lrn_order"], exp["end"]["lrn_cap_order"]) == (0 if reset else ORDER, ORDER_MAX), name
            assert [(u["u"], u["counts"][0], u["counts"][1], u["outcome"], u["order"], u["name"])
                    for u in exp["updates"]] == [tuple(u) for u in mine_part["updates"]], name
            assert [(o["after"], o["op"], o["arg"], w) for o, w in zip(exp["script"], exp["outcomes"])] == \
                [tuple(o) for o in mine_part["outcomes"]], name
            if not reset:
                assert [(x["r"], x["made"]) for x in exp["resets"]] == [tuple(x) for x in software["resets_made"]]
            made = dict((u["u"], u["blob_sha256"]) for u in exp["updates"])
            judged = [e for e in software["entries"] if e["model"] == entry_model and not e.get("unmade")]
            assert judged and all(made[e["u"]] == e["blob_sha256"] for e in judged), name
            assert exp["updates"][-1]["blob_sha256"] == info[key], name
            assert exp["end"]["counts"] == info["end_counts"], name
        if form == "short":
            whitened, control = expected(form, "s-whitened"), expected(form, "s-changed")
            assert (changed["against"], changed["field"], changed["replaces"] in files) == ("s-whitened", "score", True)
            assert control["sha256"] != whitened["sha256"] and control["head_sha256"] == whitened["head_sha256"]
            assert HEAD <= changed["record"] < control["records"], changed
    with open(E2W_PART, "rb") as f:
        assert data("cases/full/software-full.json") == f.read(), "the full form's software part is not E2W's record"


def test_e2w_card_record_the_record_and_printed_outputs_agree_on_what_each_verdict_rests_on():
    """Reads no definition and no judge. For each form: every hash of a definition the record carries is the record's,
    the card's identity in each report among them; the box's sums name each run's kept files and log, (short form)
    every run's records and trace, (full form) the two learners' records and traces, the six xbutil reports and the
    manifest's two files, and nothing else; the committed reports, logs, records.sha256 and manifest files are the
    bytes the sums name; each records.sha256 is one line naming records.bin with the expectation's hash, the model's,
    and where records.bin came back the sums give it the same; the sums' hashes of the kept reads and head are the
    expectation's; each report has every record, its replay read back the expectation's list, its guard intact and
    `late` 0; each learner run's operations are the expectation's script and the committed script's, each outcome the
    model's, and its registers at the end the expectation's. The step's log (`check_day`, and each run's start line
    from its order row and piece, run_piece and keep exit 0, its log's PASS line, KEEP IDENTICAL with its reads and
    head kept, the full form's host-loaded records removed); the manifest files' lines in it; the judge JSON PASS, its
    lines the printed output's. The printed output, line for line: RUN lines IDENTICAL in the order's order; each
    learner operation taken, its bracket the report's and inside its window; 20 of 20 registers; the order landed
    before the first update's write, by the report's indexes; the order's two rows the expectation's; the PROBE line
    at the cases' probe, naming the learner's set, rank 64, all 64 taps and its records, each tap's card coefficient
    the model's and the software part's set's; each model's READS at the premise's count and its epoch, flags 0; the
    short form's CONTROL SEEN at the cases' record with two values that differ, the box's records of s-changed not
    s-whitened's; the PART line's counts the software part's; the JUDGE line and its 32 quoted lines, the software
    verdict PASS and the parts as stated (for the full form, E2W's committed judge output line for line); the VERDICT
    PASS; no line of a failure. It cannot see the records themselves, the flags, the control's two values against the
    model's runs, the times, power and temperatures of the log, nor the image beyond its SHA-256."""
    for form in FORMS:
        info = info_of(form)
        order = rows(form)
        names = [r[0] for r in order]
        learn = [r[0] for r in order if r[4] == "learn"]
        assert len(learn) == (1 if form == "short" else 2), form
        software = software_of(form)
        premise = expected(form, form)
        record = loaded("%s/card-e2w-%s.json" % (form, form))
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
            assert all(line in day for line in lines("%s/%s" % (form, name)) if line), name
        assert [m.group(1) for m in (re.match(r"^== \d\d:\d\d:\d\d ([\w-]+): ", line) for line in day) if m] == names
        assert record == {"form": form, "verdict": "PASS", "lines": out, "failed": [], "spec_sha256": DEFINITION}
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], form
        rb = loaded("cases/%s/cases.json" % form)["record_bytes"]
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
                assert (caps["update_frames"], caps["order_max"]) == (info["plan"]["update_frames"], ORDER_MAX), name
                head += r", --learn \S+/%s --count-bits %d --update-frames %d --order-max %d" % (
                    re.escape(script), caps["count_bits"], caps["update_frames"], caps["order_max"])
            assert re.match(head + "$", day[at]), day[at]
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
            model = model_by_rule(case, blob, kind, script)
            reset = model == "reset"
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
            assert ops[0]["op"] == "order" and ops[1]["op"] == "update", name
            assert ops[0]["next_index_after"] <= ops[1]["next_index_before"], name
            assert out[i + 1] == ORDER_LINE % (name, ops[0]["arg"], ops[0]["next_index_after"],
                                               ops[1]["next_index_before"]), out[i + 1]
            assert (end["lrn_order"], end["lrn_cap_order"]) == (exp["end"]["lrn_order"], exp["end"]["lrn_cap_order"])
            assert out[i + 2] == ORDER_ROWS % (name, end["lrn_order"], end["lrn_cap_order"]), out[i + 2]
            first, count = info["probe"]
            assert software["probe_stretch"] == [first, first + count], form
            blob_name, _key, entry_model = set_of(form, model)
            assert out[i + 3] == PROBE % (name, first, first + count - 1, blob_name, count), out[i + 3]
            taps = tap_lines(out, i + 4)
            assert [t[0] for t in taps] == list(range(TAPS)), form
            assert [t[1] for t in taps] == [t[2] for t in taps] == named_entry(software, entry_model)["coefficients"]
            i += 4 + TAPS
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
        assert len(quoted) == int(m.group(1)) == QUOTES and all(x.startswith(QUOTED) for x in quoted), form
        assert quoted[1].startswith("%s  part %s, seed %d: %d held-out injections of e0 from %d, " % (
            QUOTED, form, info["seed"], software["n"], info["H"])), quoted[1]
        assert QUOTED + AS_STATED in quoted and quoted[-1] == QUOTED + SOFTWARE_VERDICT, form
        if form == "full":
            with open(E2W_OUTPUT, encoding="utf-8", newline="") as f:
                assert [x[len(QUOTED):] for x in quoted] == f.read().rstrip("\n").split("\n"), form
        i += 2 + len(quoted)
        assert out[i:] == ["== E2W VERDICT %s: PASS" % form], out[i:]


def test_e2w_card_record_a_definition_changed_by_one_comment_line_makes_the_record_stale_by_name(monkeypatch):
    """The control of the two skips above. The definition's hash is taken over its bytes, so one comment line changed
    is another definition. Under that hash each judge's test, called as it is, must skip by the name E2W-CARD-STALE,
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
    for test in (test_e2w_card_record_the_trees_e2w_judge_says_of_each_run_what_its_committed_output_says,
                 test_e2w_card_record_e2ws_judge_on_the_software_part_prints_what_the_card_part_printed):
        with pytest.raises(pytest.skip.Exception) as skipped:
            test()
        reason = str(skipped.value)
        # The reason names the definition its record file holds: the tree's while the record is current, the record's
        # own once the definition has moved past it, so it is read from the file named.
        named = reason[len(STALE) + 2:].split(" names the definition ")[0]
        recorded = str(loaded(named).get("spec_sha256"))[:12]
        assert reason.startswith(STALE + ":") and other[:12] in reason and recorded in reason, reason
        print("CONTROL the card day's record under a definition with one comment line changed: %s" % reason[:120])
