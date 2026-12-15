"""Round 7's card day, its committed records, held: the committed files are still those each day left, the tree's
judges say of the record made under the tree's definition what its committed outputs say, and each record says what
its own outputs say.

Three records, each of one card day of four steps, one after another, each copied back to the desktop and judged there
before the next:
  - C1: stage E2's short form, 4 runs (`hw/e2c/e2c.py compare --form short`);
  - C2: E2's full form, 12 runs (`--form full`);
  - C3: LRN-C's four runs (`hw/lrnc/lrnc.py compare`);
  - C4: E0's ten timed generations, the device opened each generation, then kept open (`hw/e0c/e0c.py timed-judge`).
The first card day was the lead's, on 2026-12-01, 14:55:07 to 15:07:36 on the box's U50 (docs/studies/CARD-r7.md), the
afternoon before the window then booked for it, from r7's host tree at 7e14a59, on one image: l-r1, the full link of
9bd2915 (the learner's reset with its clear a clock late, R1), `--floorplan split`, DATA_CLK 100 MHz, under round 7's
definition. Round 9 made the day again, the lead's, on 2026-12-08 (docs/studies/CARD-r9-records.md, its D3): C1
09:35:35 to 09:35:53, C2 09:36:34 to 09:40:37, C3 09:44:46 to 09:45:49, C4 09:46:39 to 09:46:56, from the host tree at
8c074f6, on round 8's image l-r8a, the full link of 174246a, the split floorplan, DATA_CLK 100 MHz, under round 8's
definition, the tree's then (7f0620d6...). Its record is under docs/studies/r9-records/r7/, in the first's layout.
Round 10 made the day again, the
lead's, on 2026-12-15 (docs/studies/CARD-v11.md, its D3): C1 08:04:57 to 08:05:15, C2 08:05:54 to 08:09:57, C3
08:13:00 to 08:14:02, C4 08:14:44 to 08:15:00 by the box's logs, from the host tree at 4f2a80f, on v1.1's image
img-v11a, the s16x1 link of d12f8e5, the split floorplan, DATA_CLK 100 MHz, under the tree's definition (2f704b5f...).
Its record is under docs/studies/r10-records/r7/, in round 9's layout, file for file. The first record and round 9's
are held by their files' hashes and by the agreement of each record and its outputs; the tree's judges do not judge
them under another definition. Round 10's is the record judged. Every records hash the box took on round 10's day is
the one it took on round 9's, and every one of round 9's the one it took on the first's (read from the days' sums, not
held here: each test below holds a day's hashes to that day's own expectations).
The gate cannot run any day again: it needs the card, and the runs' records are not committed. What a reader has is,
for each day, under its folder (docs/studies/r7-card/ for the first, docs/studies/r9-records/r7/ for round 9's,
docs/studies/r10-records/r7/ for round 10's):
  - cases/: the model's side, made on the desktop and hashed before the card ran, the first's at e900748 (the round's
    ledger, 2026-11-30 13:57), round 9's at 8c074f6 (the round's ledger, 2026-12-07 07:32), round 10's at 4f2a80f
    (the round's ledger, 2026-12-14 16:15, the cases made and packed): each cases folder's list of SHA-256 as made
    then (e2.sha256, lrnc.sha256 and E0's), and the files of it the judges' lines read: E2's two run orders and every
    run's expectation, with each form's premise (cases/e2/); LRN-C's order and its three cases' expectations
    (cases/lrnc/); the ten timed sets'. The first's LRN-C expectations are round 7's own: they differ from round 5's,
    under docs/studies/learn-card/expect/, in their definition's hash and in a twentieth register, lrn_status's bit
    reset_named. Each of round 9's expectations differs from the first's in its definition's hash alone, and each of
    round 10's from round 9's the same way; the run orders are the same bytes in all three;
  - e2-short/, e2-full/, lrnc/: what the judge printed (compare-output.txt) and wrote (card-e2c-<form>.json,
    card-lrnc.json); the box's SHA256SUMS of the run folder (records-sha256.txt); each run's report.json and log;
    the box's log of the step (day.log);
  - timed/: for each way, `timed` (opened each generation) and `timed-kept`, what hw/e0c/timed.py wrote
    (<way>/timed.json) and printed (<way>.log) on the box, and what the timed judge printed on the desktop
    (<way>-judge-output.txt); the box's SHA256SUMS of the run folder; the step's log.
The first day's cases differ from the later two's in two ways. E0's are e0t/ in the first, a cases folder of the timed
sets alone (e0t.sha256, cases/e0t/timed/expected.json), and e0/ in round 9's and round 10's, E0's whole cases folder,
whose list names its timed/ among the rest (e0.sha256, cases/e0/timed/expected.json). And round 9's and round 10's
cases/e2/expect/ also hold E2C's two stream expectations, stream-short.json and stream-full.json, which every day's
list names and only the later two records commit. Round 10's cases lists name the same files as round 9's.
The first's printed outputs are the judges run again on the desktop on 2026-12-01, 15:21:56 to 15:24:27, at 7e14a59, on
the copied-back folders and cases the lead judged, from the repository's root with relative paths, each a Windows
redirect whose committed bytes are the run's with each line end made a line feed. The lead's own printed outputs of
that day were not kept. Each verdict line is the one the round's ledger gives, and each JSON a judge wrote again was
byte for byte the one it wrote on the day. Round 9's printed outputs are the day's own: what the judges printed on the
desktop on 2026-12-08, from a clean worktree at 8c074f6, whose judges are the tree's (CARD-r9-records.md, RD9), with
each CR LF made LF. Round 9's e2-full/ is the second copy back of its run folder, run-full-093634, which its day.log
names: the first copy, under a wrong name, failed, and is not in the record (CARD-r9-records.md). Round 10's printed
outputs are the day's own too: what the judges printed on the desktop on 2026-12-15 from a clean worktree at 4f2a80f
(Data/worktrees/card10-4f2a80f), C1's 08:05:33 to 08:05:45, C2's 08:11:36 to 08:12:48, C3's 08:14:34 to 08:14:36 and
C4's two 08:15:34 to 08:15:36 (the round's ledger, 2026-12-15 08:15), each after its copy back was CHECKED against the
box's sums, with each CR LF made LF. Those judges are the tree's: `git diff --name-only 4f2a80f 1ae3248` touches no
file under hw/, host/, model/, learn/, spec/, stats/, tools/ or verify/. They differ from round 9's printed outputs
only in each learner operation's bracket and margin and in the timed generations' sums, mean and rates, which are the
card's timing; every other line is round 9's. Round 10's day logs name the image by one path for all four steps,
/data/undertone-r10/img-v11a/out/undertone_hw.xclbin.
Left out, with no hash here, from each record: every records.bin, 2,672,398,848 bytes of the card's on the first day;
every trace.json the desktop holds (the first's seven, 87,716,203 bytes: E2's s-learner, s-moved and f-learner-p0,
which the box's sums name, and LRN-C's four, which its sums do not; the later days' the same seven); each step's six
xbutil reports, which the box's sums name and whose lines that matter the step's log holds; and every .bin of the
cases (the model's kept records, its reads, the statistics' reads, the frames before H).

So this file holds five things:
  - each file of each record has the SHA-256 it had when it was put in the tree, and each folder holds nothing else;
  - the first record and round 9's name earlier definitions than round 10's, and each is stale by name under the
    tree's: why the judges read round 10's;
  - the tree's judges, given only round 10's committed files, print its committed outputs: `e0c.timed_judge` each
    way's, byte for byte, returning 0; LRN-C's `_ops_lines` and `_registers_lines` each run's lines of its output,
    word for word; and E2's own `ops_lines` and `registers_lines`, from each learner run's report.json, its lines of
    each form's output, word for word, every run's head line before them. Each skips by name, R7-CARD-STALE, once the
    definition has moved past round 10's record's, until the day is made again. They read the first record until
    round 9, and skipped by that name from round 8's definition on; they read round 9's until round 10, and skipped by
    that name from round 10's definition (4c21eeb) until round 10's record;
  - for each record, the record and its printed outputs agree on what each verdict rests on, reading no definition and
    no judge: the committed cases are the bytes their lists named before the card; the committed reports, logs and
    timed.json are the bytes the box's sums name, and the sums name nothing else; every records hash the box took is
    the model's; each step's log names its day's image by its SHA-256, the card HEALTHY before and after, the image's
    UUID loaded after, and before every step but round 7's first, which loaded it (round 9's first found it loaded by
    the morning's two earlier days, round 10's by its D1 and D2), and each run IDENTICAL by that hash; each verdict is
    PASS;
  - the control: one comment line of the definition changed makes each judge's test skip by that name.

This file is the record's and is NOT named test_p0_*.

What it cannot see:
  - whether a record is what the card gave: no card runs here. A record with every file and its hash changed in step
    passes. The rounds' ledgers, the box's logs and the box's sums are the evidence of the records;
  - bit identity itself, block by block: the records are held only by their SHA-256, the box's against the model's
    expectation;
  - what needs the records themselves: E2's probe and its 64 taps, each model's reads against the statistics', E2F's
    judge on the card's reads, E2's control and LRN-C's control. They need the card's records, the model's kept
    records and the statistics' reads, none of them committed. Their lines are held as printed, in their shape;
  - the flags of E2's card records: the judge reads them from records.bin, and a head line without its flags clause
    is held as printed. The control's record, 221,184, is E2C's stated prediction (docs/host/e2c.md), not read from
    the cases, whose cases.json is not committed;
  - that the first's outputs are the day's text: they were printed again, and are held to the day by their verdicts,
    the lines the ledger quotes and the JSONs written again. The judges are deterministic on these files (BELIEVED);
  - the slip at round 9's C2: the failed first copy is not in the record. That e2-full/ is the second copy's rests on
    its day.log naming run-full-093634 and on the lead's word;
  - the times: each part is as timed.py measured it on the box, held for each card day; nothing here measures again,
    and the rates are the judge's COMPUTED lines;
  - what is held only by a file's hash: each report's truth records, least slack and queue peak, each timed
    generation's parts and its truth records; the steps' times, the card's power and temperatures. The bookings are
    not held at all;
  - docs/studies/CARD-r7.md, CARD-r9-records.md and CARD-v11.md themselves: no test reads the studies, so a figure
    miscopied there from a record is seen only by reading the two side by side;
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
FIRST = "r7-card"          # round 7's card day, 2026-12-01, round 7's definition, the image l-r1
ROUND9 = "r9-records/r7"   # round 9's, 2026-12-08, round 8's definition (7f0620d6...), round 8's image l-r8a
AGAIN = "r10-records/r7"   # round 10's, 2026-12-15, the tree's definition, v1.1's image img-v11a: the record judged
RECORDS = (FIRST, ROUND9, AGAIN)
EARLIER = (FIRST, ROUND9)
# The SHA-256 of the committed files. The first's: `sha256sum`, taken when they were put in the tree, 2026-12-01; the
# three lists under its cases/ are the ones the round's ledger names before the card ran (2026-11-30 13:57):
# 65685819..., a1d5a0c3..., b0a3e049... Round 9's: Python's hashlib over each file's bytes as the lead put them in the
# tree, 2026-12-08. Round 10's: `sha256sum` of each file's bytes as put in the tree, 2026-12-15; its three lists are
# the ones made at 4f2a80f before the card ran, beside the cases in the round's folder (card/v11-4f2a80f/).
SHA256 = {
    FIRST: {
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
    },
    ROUND9: {
        "cases/e0.sha256": "57d7156c841cfcc12ea9b2f34d8cc5af6a4399ce6f0364a4d7523b147dbf1215",
        "cases/e0/timed/expected.json": "01ecb78a584599f8cd519c48c3fc832014afa5e35fc72b642e1ed0784c576693",
        "cases/e2.sha256": "5744cb6ea0ab2626ed325a4109c76bdf3474257e66b94264dc4fb9166b070c66",
        "cases/e2/expect/f-e1-p0.json": "2e3b0b46ed72a490fba92d8fe088a1cf1232627e492829798a63c58dd9655caa",
        "cases/e2/expect/f-e1-p1.json": "b52f686131b073e9316297f22d4abad4e87d16be9013e387acc451297d1ffd6f",
        "cases/e2/expect/f-e1-p2.json": "f72ac7d51f8512670bc20eaa485d39c5dd2da27ecc2da1b03b3dfc354949e722",
        "cases/e2/expect/f-e1-p3.json": "39de712c7aae2ec45f48885ed56fdf772d66cebf7d78702e1e6c80c7f9cc39f4",
        "cases/e2/expect/f-frozen-p0.json": "0b46be1927fd9a90ce8833589010b34ab7aab6062b0cb111ec6c20c310ed802d",
        "cases/e2/expect/f-frozen-p1.json": "0d4a2b9baa309cbe76b76cb9757a22de36a75d671c3dd3f5ac2cceafa280a526",
        "cases/e2/expect/f-frozen-p2.json": "2308813d7b4da299becc4d12b3b5408929b0cc4a0f589be4af60d6f483470633",
        "cases/e2/expect/f-frozen-p3.json": "88bf6ceb09a4eb09358a45fc49e7a79b6b62db1ab7736b6398caccc94741ca37",
        "cases/e2/expect/f-learner-p0.json": "e3e281fe1906de1e73c060a30c94a910b6e3ab40b7fb924138b6105ae4b375b3",
        "cases/e2/expect/f-learner-p1.json": "810654d77384e707315bf9803d296e03127b31a1c232664d77c2337c2d54f6b3",
        "cases/e2/expect/f-learner-p2.json": "7acf6501f5ab11051301034fa00cb7d9f72b2911a858cfba7408369ef93dbcf2",
        "cases/e2/expect/f-learner-p3.json": "36827d24bd56cb747909ba613723ff3e4ae3a8d658b7cf1358ce09b8e81b3ce9",
        "cases/e2/expect/full.json": "ae6291d951e182d7ba20ce9df1173ecd129c64c847b96d7a4c017fcbb918d281",
        "cases/e2/expect/s-e1.json": "bc7c9e234c2b5fea1c7edb5477bd44512307c66b2f78608f8e9b8efabed06045",
        "cases/e2/expect/s-frozen.json": "384cd372bf2e958471f87e3c4a6d8ccf8c58b2c119297dd30b8b6607a6a0eab0",
        "cases/e2/expect/s-learner.json": "855e3c2db90c2df20303575eb3515c214743fc3a3b3abeb76709e2f0dae345a6",
        "cases/e2/expect/s-moved.json": "45bef914239da8f142da97b7e74250bc21e9a1cda227bc83bec1aaedc9dbbc73",
        "cases/e2/expect/short.json": "4d3e3cacf5bcc40d9b516a26475b218dea01e51c0da4c3fad0ca6bf5ff2bc266",
        "cases/e2/expect/stream-full.json": "5dcbfbf7ef1812bb9353b6beb8294945fcebb15b61543c4ad5d83e1ccba558b2",
        "cases/e2/expect/stream-short.json": "ccef0c335462db2687dc43c9bc956632c705fbb2ac95296c61c3ff57bf8a3d2a",
        "cases/e2/order-full.txt": "a039003e0ed62976ba1f4bca032e952e608f7424752dd9ecbf7a0bd6d5c5653d",
        "cases/e2/order-short.txt": "aac029cb0c3e9c523a8179a44a4add8d3b58f85ffc73a935059df6547da3d800",
        "cases/lrnc.sha256": "38fd38c93c3d2d066b2f5b2a01686343503da7fa6bd64e8dc1978590abb057a9",
        "cases/lrnc/expect/flow/expected.json": "98cbdb64c23d69ad741d6b4562d5da9eb2df7e23e5c0e08b016023e01e77d750",
        "cases/lrnc/expect/moved/expected.json": "9fe27c80d58fcef59347b878a5a95db0b08d1c9b936a7c7c30d327a4fcba2cf3",
        "cases/lrnc/expect/rich/expected.json": "19974ad991f7e2965981b749f2a5740346bfc17a358b55defecf805eb2744e22",
        "cases/lrnc/order.txt": "0089a003647c591ba1cf277d473f61affc8ac771db4706f35edd807dad64cb44",
        "e2-short/card-e2c-short.json": "cbb9e3512f77fecd081834a679dad5b921422bbd40a9b4e3dd129aba9e8423c1",
        "e2-short/compare-output.txt": "d921c10cc0c8e961b7d406b98ebdc2f50cb3b085475069aedccead658aa0bf1d",
        "e2-short/day.log": "4a0458046d602422b8ac4a15a9fc53dd66a4535d6eef6ed1c56446fabb56c06e",
        "e2-short/records-sha256.txt": "95468420495eb057c3a24c9da404b57ceb9b7a0e896ccbea6a65a4b60476338b",
        "e2-short/runs/s-e1.log": "eb99c5619ac308c60e3e20793c05f3d5cd60b89e3682cf37b7186f753df335e3",
        "e2-short/runs/s-e1/report.json": "79401ff1366a76e3ddccb2c6ac0e0e491ce656dd8d65d086f8cd7ca33c4355a1",
        "e2-short/runs/s-frozen.log": "5339e156d9efda303fd41edc8b87bc47db7ebfe99d928d1685582e2e9fc96371",
        "e2-short/runs/s-frozen/report.json": "2243d5c04fdc1dae29adb23108da5c662e8d66dbbea8859c2a7ba714a1ba51d4",
        "e2-short/runs/s-learner.log": "f9f7e6cc96a631caabba1ea6e3b42526751cf8d995e125eca1202db5c4f28052",
        "e2-short/runs/s-learner/report.json": "aa695836aeaceda0f5fbe3edd1498b662d5090a27c92d278a9603c43dee900b9",
        "e2-short/runs/s-moved.log": "4e7ce74e24563870b39a72ab7af9b6fd4a8f030dfadfe5e01b3e5f9bf6b807d3",
        "e2-short/runs/s-moved/report.json": "527f78cbe400f1f7ba5522b8db6b1cd15d643657d8627206f0e5c428a9537153",
        "e2-full/card-e2c-full.json": "2b18d78d4e053d8067bbcb9a8e20072eb8f466ed0485b7d18382e9463057afc0",
        "e2-full/compare-output.txt": "5f5b9f0eb5a6ee54638c5aa61a194265ed0bea2d214962e1c3343ba8bb193ad0",
        "e2-full/day.log": "06194e70c34b9855140a9150123f40a294d53274864261ba3feda71cc4ff4e3e",
        "e2-full/records-sha256.txt": "77b02cd965823d9a8a1244bd25499a345515bca70dbb3e11249802db7639bbd1",
        "e2-full/runs/f-e1-p0.log": "4491cd1dfa8920fbf046da91f80666ebb227cdc1889ff52248e645328a5c4c32",
        "e2-full/runs/f-e1-p0/report.json": "abbfda5925045d36bd608712a0536e16bd201b341b11492dd5ab2bedd3bfaee1",
        "e2-full/runs/f-e1-p1.log": "f7a93a8d1eacc8fe6c6debb75b3749a15e8890c50c1a4bac9738b53ee2795ac9",
        "e2-full/runs/f-e1-p1/report.json": "abbfda5925045d36bd608712a0536e16bd201b341b11492dd5ab2bedd3bfaee1",
        "e2-full/runs/f-e1-p2.log": "6bd9600c4b411f6c1042acfccd5c89e7f82440f4a0aa0cbc5a571f0bcfec55d4",
        "e2-full/runs/f-e1-p2/report.json": "9ec42f908d30b672b63f07247d685c5b1d655a65b40181b9d21e694dbde45e88",
        "e2-full/runs/f-e1-p3.log": "bed4f11615e71941d06b30ecbb0b8cdf22dd96de3bfdc14314664e2366ddf0d7",
        "e2-full/runs/f-e1-p3/report.json": "788a619b1e79a9d72ed4cecc3a9ba7e5a9fbce51adc1787316cf379e7de5e590",
        "e2-full/runs/f-frozen-p0.log": "a3320942fffdf09f2ab34352efdbaae9cd49a92cf0ac141f057ddbfcee48fd0f",
        "e2-full/runs/f-frozen-p0/report.json": "abbfda5925045d36bd608712a0536e16bd201b341b11492dd5ab2bedd3bfaee1",
        "e2-full/runs/f-frozen-p1.log": "e65378ad4361fbb245d7addf4ffd35ef5905c58f20c2a186538286baf317b030",
        "e2-full/runs/f-frozen-p1/report.json": "abbfda5925045d36bd608712a0536e16bd201b341b11492dd5ab2bedd3bfaee1",
        "e2-full/runs/f-frozen-p2.log": "8bace601b0b525b2d0a7a90b3b7eb21387d9353e9541fd02980c010c4f233625",
        "e2-full/runs/f-frozen-p2/report.json": "d095e54f3d252b6ddb51f5792912654c369825cd68eba6e7ef66f0a4b28e2fe1",
        "e2-full/runs/f-frozen-p3.log": "624b7f4c614f820f4d2360dfce9bcc36c95519986bef00d116e5c223203c339b",
        "e2-full/runs/f-frozen-p3/report.json": "34513546c528826a0dd364af9e9dd9bf5e147afba9264d045378113820203945",
        "e2-full/runs/f-learner-p0.log": "bf4db50ea794e1d54bd562064fcaa9fa2f4050ee8863c71448c8b7f960364405",
        "e2-full/runs/f-learner-p0/report.json": "b0eef608bef3b32b7d7d634db524421f353f44be2f447e7b398380dcc4febac7",
        "e2-full/runs/f-learner-p1.log": "e43c37f9c5c1aae516534c23f880068a1c7fd7347f3be4d48887f65384b27241",
        "e2-full/runs/f-learner-p1/report.json": "abbfda5925045d36bd608712a0536e16bd201b341b11492dd5ab2bedd3bfaee1",
        "e2-full/runs/f-learner-p2.log": "ec08114f98842170022fba95f01cf383a13a3d6536f36092712aedc16fc8ade7",
        "e2-full/runs/f-learner-p2/report.json": "6fc53f60f8b0c566ed0d65ffd4a24c964a94077a49b4d68b894a32317e64f488",
        "e2-full/runs/f-learner-p3.log": "1c7532e499003855c30c0f3b6b1c29086df6d8a3312c4021a4856d9e42f39bc7",
        "e2-full/runs/f-learner-p3/report.json": "7e0e7e058ac90f151e4bf1a0ae518b0d6c4e69b9471460533451b8cc095d4cbf",
        "lrnc/card-lrnc.json": "3d9a734082fc57d78e3e8a3cdc9282162873a95cc1ab7cdeffa7edae97e2f730",
        "lrnc/compare-output.txt": "92faa12c837aa018138fe7874655501a4d666ecc661036512683768d4059f443",
        "lrnc/day.log": "3257744570fc48f856b14ea4f8282acfee1f612b038d3de8d3e4eae77d009d73",
        "lrnc/records-sha256.txt": "1cb0dcd36a5d81d834629754295f8075239b536661bb12a14cfc36f6a8abcb9e",
        "lrnc/runs/flow-again.log": "f214f2df1eeffb59096ce27ec1d1c1279601853ae16e9147c9b02e054b20e07b",
        "lrnc/runs/flow-again/report.json": "b5d41c1274e811be5dc675c84f70d14829fa5f62220f1f747e4e194f376b1d8c",
        "lrnc/runs/flow.log": "022c7f0a35391288bd377a7ec8820f4f64e9789e855d86df736724039d902ffe",
        "lrnc/runs/flow/report.json": "a4ba1511c36e930720e02366f46e5b399625a9fc42ffab4faccc227b2fe42c1a",
        "lrnc/runs/moved.log": "8004e911858e558d4350ac12eafe0e4861ed9b38fa83d20117eef9a58bdbc45b",
        "lrnc/runs/moved/report.json": "661ba12fd173b0ef0fc3f83bbd69fadb49b8c7f11565fc493f030e160d600cd1",
        "lrnc/runs/rich.log": "8b77e869530a1743fe75b4435f0f6aa29ee8ebbdb213bac5cb7014bc57378060",
        "lrnc/runs/rich/report.json": "2cb2731130740056fef9d2d9fc4032d9f354e886ac180d2fcfdfebe27465dcfa",
        "timed/day.log": "256f7692c41bfe1c7ed98c50b770f55f63f195e2e8f5f7aea20a89db485ee6b6",
        "timed/records-sha256.txt": "d8e04c241c2babc60462cc4c69d665d9dd22ebf85079d29e25933d6b45baee6c",
        "timed/timed-judge-output.txt": "0603b192e4a483998274f7c35865b48ad10e389d8d13a56cd0c6606b67cf4647",
        "timed/timed-kept-judge-output.txt": "758245f047fefb056023cf4b24364ee52732b62669712689e1584ef3da54bdf0",
        "timed/timed-kept.log": "6fef0bc4ee894ce0938b06c0da945b78b95dffb6674d31ac5127ab505dfc4add",
        "timed/timed-kept/timed.json": "c1f978cdd3b1b86f9bc9f302cd3a5578a81ffca53a28b01034b38fd1d0f7a577",
        "timed/timed.log": "ffffb24f1798ab5cb0b3ae0208d243d26730f0427d0ed571b45f003d403c198c",
        "timed/timed/timed.json": "dd3ac7501aa47a3e7bc15214a4ee92bc92306df470acf9791045749a5a75d4f4",
    },
    AGAIN: {
        "cases/e0.sha256": "bd4c24d15ed250fb9cd07a7471d48aee8cd5d86e1c726e3c30e06d121f952c78",
        "cases/e0/timed/expected.json": "26db2913985177fa7bc6edc98915c56c8b5d45d364d3f26675528eb101e312a2",
        "cases/e2.sha256": "10c04d7514d781a477149c3811dbbd55622d2489fe12c3bdbf7cbe5db8ce5003",
        "cases/e2/expect/f-e1-p0.json": "6d0ec8e2cb8ef92f32fcb38c934864d7bb772c30db8b4c0709f487277b514d11",
        "cases/e2/expect/f-e1-p1.json": "8cd9d18d21baf86258f247a92f52383d3faa67e97fbb16794d6eb5b72a4e6624",
        "cases/e2/expect/f-e1-p2.json": "30dcb8ad48f491216ebb0d0d42db6c7a72013de757263831c68c5d69738d7379",
        "cases/e2/expect/f-e1-p3.json": "28b688b981d255ab82fdf394b5b28d018297f44cd6138f09eaa59dcb47ac2f57",
        "cases/e2/expect/f-frozen-p0.json": "32983bef07bd0c8fe4c46be92c756c67382ccf2120e2c59a8af3e0655525a5f8",
        "cases/e2/expect/f-frozen-p1.json": "f9e05cea2e97e690cec41c773052a324f20f90e5d61c1e054ab6e7e0ef3de2e1",
        "cases/e2/expect/f-frozen-p2.json": "611c5fe50fddc6b521bccc22e29f1cbf21a4cbda2c61f3f0603c06eec68d25c9",
        "cases/e2/expect/f-frozen-p3.json": "8e338340e3ab3748a2f4e25353c3743bbd9dde6999aee2d2ed61da29c4366c64",
        "cases/e2/expect/f-learner-p0.json": "fe2f6d5176dfb2fe810aaa8c8605ae52fb7d57f5493f92115fc967e816f0fe43",
        "cases/e2/expect/f-learner-p1.json": "70d915f55edf8a072c8be44fcf1a6f27d5f95a1a86d2009de1219c122e6b01bf",
        "cases/e2/expect/f-learner-p2.json": "0eeddf545c97ca529ee844809a239205dcd4ca7e7f0061484bb10916626c01f0",
        "cases/e2/expect/f-learner-p3.json": "b1a9b6c9219d656572503d77e686890e0aac708332c0f32a34bdec7badf0ab40",
        "cases/e2/expect/full.json": "66eb3c83859a5c3b9fbd6e1f74b436e7b800bf57da3d3db281cbe86d3ba776d7",
        "cases/e2/expect/s-e1.json": "c9b953eea5518824cae61cafa28095af1622c94af392f0ca62dd2e57be970f0c",
        "cases/e2/expect/s-frozen.json": "3e182cad3eb2f9e8900417ee1a944420c7f491cf5c3f4a860385d018f0777359",
        "cases/e2/expect/s-learner.json": "ac8fdf2a790b196a22cfca80dc4f907d03540ff53900191b43bfb5d1166c56f2",
        "cases/e2/expect/s-moved.json": "25013c3389d071d7bb7f130b93650fdecd70daf13a771fbf36b13c5d56a93ddc",
        "cases/e2/expect/short.json": "fe31128636b2b76b83dc7e63303c7cba4a9722bb500dd926b83dfa9c4fdcf895",
        "cases/e2/expect/stream-full.json": "830bfa1c34ae856df94d4366cc1d0d2b1afec7c68ff0823a00bf2a8e9cba5d44",
        "cases/e2/expect/stream-short.json": "8ead1e61577c521fcd3041f20d668d4c773217a064344692ec7f3ddddfab6bab",
        "cases/e2/order-full.txt": "a039003e0ed62976ba1f4bca032e952e608f7424752dd9ecbf7a0bd6d5c5653d",
        "cases/e2/order-short.txt": "aac029cb0c3e9c523a8179a44a4add8d3b58f85ffc73a935059df6547da3d800",
        "cases/lrnc.sha256": "20c4961a1aa280bb3e0c116557460b5b835b152e4e1a8da781195af2c16b3185",
        "cases/lrnc/expect/flow/expected.json": "cb64f71594b823f5608050a01a1fdfdd445e962e2ef9b990409738d670abfe40",
        "cases/lrnc/expect/moved/expected.json": "7b545d7ba1aedd3e8f54ae0c66a905372613325917ec5393f7cd6df949ef4110",
        "cases/lrnc/expect/rich/expected.json": "0ed77313202d3bb72cb8af53e210e5ad6dc494ea455236dd52ba27b436315a90",
        "cases/lrnc/order.txt": "0089a003647c591ba1cf277d473f61affc8ac771db4706f35edd807dad64cb44",
        "e2-short/card-e2c-short.json": "2070aedf29f019fb53a35b1d1e7a32045e7ac6089d433d1e60318916fb5e37fb",
        "e2-short/compare-output.txt": "74de41b946fa34a1bb4727c3414d808006ebd1756c86ecc5f6a58a7a24ed735a",
        "e2-short/day.log": "51e679e5891ba1202390699e073dc563a5b278f9b3fd25e7391b31d5345118ad",
        "e2-short/records-sha256.txt": "2ff2a477d732599df2ee8e01b0134e20824d1cac0e57dde986add1a460e86169",
        "e2-short/runs/s-e1.log": "95653ac9dd7af5fdf8c6d25aa12775c5a4609a6627ad774d4159f6dc60e791d6",
        "e2-short/runs/s-e1/report.json": "0bad99a90d2ccc914ecf0869979d5055b2b3c4818f08f4912ab44d0fcd299dde",
        "e2-short/runs/s-frozen.log": "35c2c957ff587f85d66f001afb38485df5abffa0c20883b9fc4da37917dfe8fd",
        "e2-short/runs/s-frozen/report.json": "e9fcfcf474ac99a927186cec4ccd1d777d69258328a4e75368035a05548c9f6e",
        "e2-short/runs/s-learner.log": "c48c7d632c0badb3b7e3f5af395b536cf5c987fefd07e48542466c9fe080f3b4",
        "e2-short/runs/s-learner/report.json": "a1fe955c0df712513a1959847c5e51e37c4c328348b3edebb7c923d2a9ccc32f",
        "e2-short/runs/s-moved.log": "1454e5f02edd8ec4c1074853e32f4a29df02753bb0350731d4c327eed23797e2",
        "e2-short/runs/s-moved/report.json": "4ecad728e6ee2296a1defdcd4d2532aaa10baed0d310f947a3300e09ae23cf00",
        "e2-full/card-e2c-full.json": "5a2707deb41ea2aa3d387e573928c171ab372ddaa69a64c97d5950babd3282ec",
        "e2-full/compare-output.txt": "545bff4be727010d5945c4ffbb5362ecedb676261f219c9296922dec91afa41d",
        "e2-full/day.log": "2baae0e0c29b3dc456bc4a80ce7b188f5ace1e39b6193c605d1a08269f849afe",
        "e2-full/records-sha256.txt": "8ed39d538c70dbd41cb1633412d67a3b43e54a7d8dc85088c1dfaf9e7a870686",
        "e2-full/runs/f-e1-p0.log": "a071f2dfaf8de71250237725f62690bc3ad53350ebc21b1290f6828dd7c09d5a",
        "e2-full/runs/f-e1-p0/report.json": "633f394f9eea343d7261bd84a4331ef71b4d1b0f69572b863c232bebd1d0427f",
        "e2-full/runs/f-e1-p1.log": "f92d1ebcd442d7f4165d4a8915323251c03ece88b90bdbf0d9824f13bc976699",
        "e2-full/runs/f-e1-p1/report.json": "633f394f9eea343d7261bd84a4331ef71b4d1b0f69572b863c232bebd1d0427f",
        "e2-full/runs/f-e1-p2.log": "3b5e5c72cbd7402f07f96030c74ccab8ea37d02ff280dcb2b0e79c78f59fd244",
        "e2-full/runs/f-e1-p2/report.json": "1842375c811826e7ca5378fac7b7df8977f1fcc426e63a1d0be01b1b2b5a1d5f",
        "e2-full/runs/f-e1-p3.log": "289ca236133a855e3ed90e878b893aa164c8ef0d64fd230d19ed57e29458afb4",
        "e2-full/runs/f-e1-p3/report.json": "13510c8a03378508120bcbbaa309c572b45c10f94bbb7e13d81db850f0b4b9af",
        "e2-full/runs/f-frozen-p0.log": "75b4b96fedbd42804e8977fed9a7cb264f08d13fbe74d6f6a47ca108807d1415",
        "e2-full/runs/f-frozen-p0/report.json": "633f394f9eea343d7261bd84a4331ef71b4d1b0f69572b863c232bebd1d0427f",
        "e2-full/runs/f-frozen-p1.log": "5c980fc2c8039c7a6dcc2566e3a04fbcb66d1d9a06259722b7add83afdf56718",
        "e2-full/runs/f-frozen-p1/report.json": "633f394f9eea343d7261bd84a4331ef71b4d1b0f69572b863c232bebd1d0427f",
        "e2-full/runs/f-frozen-p2.log": "d03d54e2dfe624c046e233d5d4960173b2f050fd53e5e6f48e84209afedbaf7e",
        "e2-full/runs/f-frozen-p2/report.json": "89e8fe9b9e80ab13fad168d984f98cada55609e8360ca8743864897295753d78",
        "e2-full/runs/f-frozen-p3.log": "79e3961f3c06aebd8044a64e43e137dfceab97812a1d8056c70624bab165bb58",
        "e2-full/runs/f-frozen-p3/report.json": "08272506e6c15c781c83491934550719439cdbf48a044d13f4144fdaa1d3eabd",
        "e2-full/runs/f-learner-p0.log": "d38c76472398aaced7f54b8903af006d05c1627cf65e370e839569b0b4607501",
        "e2-full/runs/f-learner-p0/report.json": "b1ad8e0e0d4638f2dac7f69ea1c5114102a38f2f2ad954fe41d594c7a3909efa",
        "e2-full/runs/f-learner-p1.log": "6d819da1d18c32202bc7156486df91b9c25b5e42016c63180a618425fa1ce7f7",
        "e2-full/runs/f-learner-p1/report.json": "633f394f9eea343d7261bd84a4331ef71b4d1b0f69572b863c232bebd1d0427f",
        "e2-full/runs/f-learner-p2.log": "6a36784d7b2678e6a06e72eb51163d091a2d979ff362d365948f6704b037b399",
        "e2-full/runs/f-learner-p2/report.json": "e14c6acb2d64bf7536b8663215a57fb20261faa88c7e3f89479df52f20440558",
        "e2-full/runs/f-learner-p3.log": "5d1e41fffce7191e290aaa69f6a1131d1b341d37319f0ecc96eca942a46a4230",
        "e2-full/runs/f-learner-p3/report.json": "0920a9fa6e6d82b431d0923f6cea637d266df59f4db763df40c58e1b99363c51",
        "lrnc/card-lrnc.json": "07bae97222fb899bc30d495577d6677789b4b8673e4fdc11395cc7d6b58103a5",
        "lrnc/compare-output.txt": "fbc0040f5af53cb17131b8dccb99a4a318453c3f1c82f29a41de406738350558",
        "lrnc/day.log": "af21f8410de5be7fc39e333b036c74930a08786f1db12edfaeefe5208efbc60a",
        "lrnc/records-sha256.txt": "52ae9a76935d7a0cf9f7dc72a4fbe435f33d70c086b68eac34266f57848d33ba",
        "lrnc/runs/flow-again.log": "9172dd9b64f0dc19788d17e9d94bce9c069a0f8b59f8ca0d9c80e1eb90964df1",
        "lrnc/runs/flow-again/report.json": "f4afa3f898c3eacd27579121dec1a0c13111ca470781e52c8606cab85d859fc1",
        "lrnc/runs/flow.log": "3c907e0c65f3d56bfb1a77275a529278ccbb914833b49bbc7fc80ebcc996d887",
        "lrnc/runs/flow/report.json": "09c2f9b5c3e14e9f29da33b3235f6d340ba10712f1ad4d63140f660234eebfa3",
        "lrnc/runs/moved.log": "77e2d048ea85206d0a33058e69162ac270fad6707cbd9d8e69af36227f63acf5",
        "lrnc/runs/moved/report.json": "7514b6c6eff917eae760479686ec322392cbd6c5f2dbd474ffc65443e2f5ffb1",
        "lrnc/runs/rich.log": "4bf74f4616b05cc9a68386aa6f8eab93754f9a58db0f20b185d6be5b3da0c46b",
        "lrnc/runs/rich/report.json": "b5cc13bb8c5d6cf925ee280fbfe31eacd67c4a094d6c65d89493326b44e74861",
        "timed/day.log": "87f61e7dccdc99d74e55a3b1787d60a56017fa07c4dcc0003e21aedfd156b721",
        "timed/records-sha256.txt": "f62d8b97a9c01dafc06d71b36799229624572fac6061d6d4e76ea03e96185d2e",
        "timed/timed-judge-output.txt": "2026270b66d72ec6f11ad0d01861641e11b53117b8f3a8d64181ecd39af4bd24",
        "timed/timed-kept-judge-output.txt": "5184b3eb1476e94c615f907c3481f8a08852555b8dfb4ee2435d49109a08aec9",
        "timed/timed-kept.log": "a0a3aa471ee197827a7a424025b433bfdcdeedbad121b45884442cb2d85e82ea",
        "timed/timed-kept/timed.json": "883c84e54926ef6dd3c241ebed125eba0b0de37247452e6c6eb4ea5675be57ea",
        "timed/timed.log": "cd0b6e1166d32c6819441889c7cdff884efe9302f8272454f87e70229b122160",
        "timed/timed/timed.json": "448a922ebfd8d76a25fce5aac7d1449bf8b613ca05abe1189d83dcf41f5c0981",
    },
}
# Each day's image by its SHA-256 and its xclbin UUID, and the paths each step's log names it by. The first's: the
# round's ledger, 2026-12-01 14:32 and 14:43, img-r7's path the box's link to l-r1's image. Round 9's: l-r8a, the image
# of 174246a8's link (CARD-r9-records.md, RD2), named by image-l-r8a's path and, in C3's log, by img-r9's, which C4's
# log names beside image-l-r8a's. Round 10's: img-v11a, the s16x1 link l-v11a of d12f8e58 (its manifest in the round's
# folder, box/v11a-back/l-v11a/out/), named by one path in all four steps' logs.
IMAGE = {FIRST: "bff244050b062e53b25e51bda8a26a957e1699f6720a351dfa7df4276f5ff0ff",
         ROUND9: "cd0a60785ec4e69c0787179b2dfac5605fa107afac05834664760b39dea10f04",
         AGAIN: "4d33a6c9b45587dca10bdf979eae3967eb8713345d3979150c9bdd872483f4f8"}
UUID = {FIRST: "A77E85B7-9B5C-36C6-F6AE-1A8C4ED3EFF1", ROUND9: "A267C36F-9BB0-A846-B781-F0F43010B48C",
        AGAIN: "2A187041-3298-81E0-ADAE-2FF84F532955"}
LINK = {FIRST: "/data/undertone-r7/l-r1/out/undertone_hw.xclbin",
        ROUND9: "/data/undertone-r9/image-l-r8a/undertone_hw.xclbin",
        AGAIN: "/data/undertone-r10/img-v11a/out/undertone_hw.xclbin"}
IMG = {FIRST: "/data/undertone-r7/img-r7/out/undertone_hw.xclbin",
       ROUND9: "/data/undertone-r9/img-r9/out/undertone_hw.xclbin",
       AGAIN: "/data/undertone-r10/img-v11a/out/undertone_hw.xclbin"}
DAYS = {which: {"e2-short": LINK[which], "e2-full": LINK[which], "lrnc": IMG[which], "timed": LINK[which]}
        for which in RECORDS}
# Whether the day's image was loaded before its first step. Round 7's C1 began on another image and loaded l-r1. Round
# 9's began on l-r8a: the morning's two earlier days, LRN-C's from 09:30:18 (which loaded it) and round 6's, left it
# loaded (CARD-r9-records.md, RD10), so every step of round 9's found the image's own UUID before it. Round 10's began
# on img-v11a: D1's first run, LRN-C's from 08:00:09, loaded it (its log, F9F4E83A-... before and 2A187041-... after),
# and D2 left it loaded, so every step of round 10's D3 found the image's own UUID before it.
LOADED_BEFORE = {FIRST: False, ROUND9: True, AGAIN: True}
FIRST_STEP = "e2-short"
# E0's cases folder: the timed sets alone in the first, E0's whole cases folder in round 9's and round 10's.
E0_CASES = {FIRST: "e0t", ROUND9: "e0", AGAIN: "e0"}
# E2C's stream expectations, which every day's cases lists name and only the later two records commit.
STREAMS = {FIRST: (), ROUND9: ("stream-short", "stream-full"), AGAIN: ("stream-short", "stream-full")}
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


def e2_order(form, which=AGAIN):
    """order-<form>.txt: (name, case, blob, epoch, learn or load, script) a run, in the day's order."""
    out = [tuple(line.split(" ")) for line in lines("cases/e2/order-%s.txt" % form, which)]
    assert out and all(len(r) == 6 and r[4] in ("learn", "load") for r in out), form
    return out


def e2_files(form, which=AGAIN):
    return (["e2-%s/card-e2c-%s.json" % (form, form), "cases/e2/expect/%s.json" % form]
            + ["cases/e2/expect/%s.json" % r[0] for r in e2_order(form, which)])


def lrnc_files():
    return ["lrnc/card-lrnc.json"] + ["cases/lrnc/expect/%s/expected.json" % c for c in ("flow", "rich", "moved")]


def timed_files(which=AGAIN):
    return ["cases/%s/timed/expected.json" % E0_CASES[which]] + ["timed/%s/timed.json" % w for w in WAYS]


def judged_files(which):
    """Every file of a record the three judges' tests read a definition from."""
    return timed_files(which) + lrnc_files() + e2_files("short", which) + e2_files("full", which)


def passed(log):
    return any(line.startswith("PASS host.run_case") for line in log.splitlines())


def check_day(step, count, which):
    """A step's log: its day's image named by its SHA-256 and path; the card HEALTHY before and after, the image's
    UUID loaded after, and before (past round 7's first step, which loaded it; round 9's and round 10's found it loaded
    before every step); no process holding the card's device files at the end; the box's sums of the run folder
    `count` files; the log's last line its end."""
    day = lines(step + "/day.log", which)
    assert "%s  %s" % (IMAGE[which], DAYS[which][step]) in day, (which, step)
    assert [line.strip() for line in day if "Device Status:" in line] == ["Device Status: HEALTHY"] * 2, (which, step)
    uuids = [line.strip() for line in day if line.strip().startswith("Xclbin UUID:")]
    assert len(uuids) == 2 and uuids[1] == "Xclbin UUID: " + UUID[which], (which, step, uuids)
    assert (uuids[0] == uuids[1]) is (LOADED_BEFORE[which] or step != FIRST_STEP), (which, step, uuids)
    at = day.index("processes holding the card's device files:")
    assert day[at + 1] == "SHA256SUMS: %d files" % count, (which, step)
    assert re.match(r"^== \d\d:\d\d:\d\d end$", day[-1]), (which, step)
    return day


@pytest.mark.parametrize("which", RECORDS)
def test_r7_card_record_the_files_are_the_ones_each_card_day_left(which):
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


def test_r7_card_record_the_earlier_records_are_earlier_definitions_than_round_10s():
    """Why the judges' tests below read round 10's record and not the first or round 9's: every file of each that the
    judges' tests read a definition from names one, the same for the whole record; the three are three definitions,
    the first's and round 9's each another than round 10's; and each earlier record is stale by name under the tree's.
    Reads no judge."""
    named = {}
    for which in RECORDS:
        named[which] = set(loaded(name, which)["spec_sha256"] for name in judged_files(which))
        assert len(named[which]) == 1 and all(len(h) == 64 for h in named[which]), (which, named[which])
    assert len(set.union(*named.values())) == len(RECORDS), named
    for which in EARLIER:
        reason = stale_reason(judged_files(which), which)
        assert reason is not None and reason.startswith(STALE + ":"), (which, reason)


def test_r7_card_record_the_trees_timed_judge_says_of_each_way_what_its_committed_output_says():
    """Round 10's record. Each way's committed timed.json against the model's committed expectation of the ten sets: the
    tree's timed judge prints that way's committed output, byte for byte, and returns 0. Skips by name, R7-CARD-STALE,
    once the definition has moved past the record's."""
    reason = stale_reason(timed_files())
    if reason is not None:
        pytest.skip(reason)
    for way in WAYS:
        printed = []
        code = e0c.timed_judge(os.path.join(folder(AGAIN), "cases", E0_CASES[AGAIN]),
                               os.path.join(folder(AGAIN), "timed", way), out=printed.append)
        assert printed == lines("timed/%s-judge-output.txt" % way), \
            "the timed judge no longer says of the %s run what its committed output says" % way
        assert code == 0, way


def test_r7_card_record_the_trees_lrnc_judge_says_of_each_report_what_its_committed_output_says():
    """Round 10's record. LRN-C's own checks of each run's operations and of the learner's registers at the end, given
    the committed report and the committed expectation of its case, print the committed output's lines for that run,
    word for word, and pass. Each run's head line is the one its records' hash against the model's, its report's
    record count and its log's PASS line give. Skips by name, R7-CARD-STALE, as above."""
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
    """Round 10's record. For each form, every run in the order's: its head line, the one its records' hash against the
    model's, its report's record count and its log's PASS line give; and for each learner run, E2's own `ops_lines`
    and `registers_lines`, given the committed report and expectation, print that run's lines of the committed output,
    word for word, each failing nothing. The rest of the output, from the probe to the verdict, needs the records and
    is held as printed by the test below. Skips by name, R7-CARD-STALE, as above."""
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


@pytest.mark.parametrize("which", RECORDS)
def test_r7_card_record_the_models_side_is_what_was_hashed_before_the_card(which):
    """Each record. Reads no definition and no judge. Each committed file under cases/ has the SHA-256 that its cases
    folder's list, made before the card ran (the first's on e900748, round 9's on 8c074f6, round 10's on 4f2a80f),
    gives it; every E2 run of each order has its expectation committed, with each form's premise and, in round 9's and
    round 10's, the two stream expectations, and nothing else is."""
    for kind in ("e2", "lrnc", E0_CASES[which]):
        names = listed("cases/%s.sha256" % kind, which)
        mine = [n for n in SHA256[which] if n.startswith("cases/%s/" % kind)]
        assert mine, kind
        for name in mine:
            assert names.get(name[len("cases/%s/" % kind):]) == SHA256[which][name], "%s is not what was hashed" % name
    runs = [r[0] for form in FORMS for r in e2_order(form, which)] + list(FORMS) + list(STREAMS[which])
    assert sorted("cases/e2/expect/%s.json" % r for r in runs) == \
        sorted(n for n in SHA256[which] if n.startswith("cases/e2/expect/"))


@pytest.mark.parametrize("which", RECORDS)
def test_r7_card_record_e2s_record_and_printed_outputs_agree_on_what_each_verdict_rests_on(which):
    """Each record. Reads no definition and no judge. For each form: the box's sums name each run's records, report
    and log, each learner run's trace and the six xbutil reports, and nothing else; the committed reports and logs are
    the bytes the sums name; each run's records hash is its expectation's, the model's; each report has every record,
    and each learner run's 34 operations are the expectation's, each outcome the model's; the judge's JSON says each
    IDENTICAL by that hash with no failure; the step's log names the day's image, read DATA_CLK 100 MHz from it, and
    names each run IDENTICAL by that hash. The printed output from the probe on: the probe's set the model's at all
    64 taps over the records to H - 1; each model's reads as many as the premise's, EQUAL; the short form's control
    SEEN at E2F's predicted record; E2F's judge the software's; the verdict PASS; no line of a failure."""
    for form in FORMS:
        step = "e2-" + form
        order = e2_order(form, which)
        names = [r[0] for r in order]
        learn = [r[0] for r in order if r[4] == "learn"]
        box = sums(step + "/records-sha256.txt", which)
        assert sorted(box) == sorted([n + "/records.bin" for n in names] + [n + "/report.json" for n in names]
                                     + [n + ".log" for n in names] + [n + "/trace.json" for n in learn] + XBUTIL)
        day = check_day(step, len(box), which)
        clocks = [re.sub(r"\s+", " ", line.strip()) for line in day]
        assert clocks[clocks.index("Name: DATA_CLK") + 1] == "Frequency: 100 MHz", step
        record = loaded("%s/card-e2c-%s.json" % (step, form), which)
        assert record["form"] == form and record["verdict"] == "PASS" and record["failed"] == [], step
        assert sorted(record["runs"]) == sorted(names), step
        premise = loaded("cases/e2/expect/%s.json" % form, which)
        assert premise["form"] == form and premise["premise"] == "EQUAL", form
        for name, case, blob, epoch, kind, _script in order:
            exp = loaded("cases/e2/expect/%s.json" % name, which)
            report = loaded("%s/runs/%s/report.json" % (step, name), which)
            assert digest("%s/runs/%s/report.json" % (step, name), which) == box[name + "/report.json"], name
            assert digest("%s/runs/%s.log" % (step, name), which) == box[name + ".log"], name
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
        out = lines(step + "/compare-output.txt", which)
        assert not [line for line in out if any(word in line for word in FAILED_WORDS)], step
        assert out[-1] == "== E2C CARD VERDICT %s: PASS" % form and out[-2] == E2F_LINE, step
        at = [i for i, line in enumerate(out) if line.startswith("== E2C PROBE ")]
        assert len(at) == 1, step
        p = at[0]
        m = re.match(r"^== E2C PROBE %s: records (\d+) to (\d+): the windows rank 64; the set solved from the card's "
                     r"own score words is the model's named set at all 64 taps; it gives the card's score at all "
                     r"(\d+) records$" % re.escape(names[0]), out[p])
        h = loaded("cases/e2/expect/%s.json" % next(r[0] for r in order if r[1].endswith("/held-p0")), which)["first"]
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


@pytest.mark.parametrize("which", RECORDS)
def test_r7_card_record_lrncs_record_and_printed_output_agree_on_what_the_verdict_rests_on(which):
    """Each record. Reads no definition and no judge. The committed reports and logs are the bytes the box's sums
    name, and the sums name each run's records, report and log once and nothing else; each run's records hash is its
    case's expectation's, so flow again's is flow's and moved's is not; the judge's JSON says the same with no
    failure; the step's log names the day's image and each run IDENTICAL by that hash; the control is SEEN at moved's
    commit; the verdict is PASS."""
    want = {case: loaded("cases/lrnc/expect/%s/expected.json" % case, which)["sha256"]
            for case in ("flow", "rich", "moved")}
    commit = [op["arg"] for op in loaded("cases/lrnc/expect/moved/expected.json", which)["script"]
              if op["op"] == "commit"]
    names = [run for run, _ in LRNC_ORDER]
    box = sums("lrnc/records-sha256.txt", which)
    assert sorted(box) == sorted([r + "/records.bin" for r in names] + [r + "/report.json" for r in names]
                                 + [r + ".log" for r in names])
    day = check_day("lrnc", len(box), which)
    for run in names:
        assert digest("lrnc/runs/%s/report.json" % run, which) == box[run + "/report.json"], run
        assert digest("lrnc/runs/%s.log" % run, which) == box[run + ".log"], run
    record = loaded("lrnc/card-lrnc.json", which)
    assert record["verdict"] == "PASS" and record["failed"] == []
    for run, case in LRNC_ORDER:
        assert box[run + "/records.bin"] == want[case], "%s: not its case's expectation" % run
        assert record["runs"][run] == {"identical": True, "first": None, "ended": True, "operations": True,
                                       "registers": True, "sha256": want[case]}, run
        assert "%s IDENTICAL by its SHA-256 %s" % (run, want[case]) in day, run
    assert box["flow-again/records.bin"] == box["flow/records.bin"] != box["moved/records.bin"]
    out = lines("lrnc/compare-output.txt", which)
    assert out[-1] == LRNC_VERDICT
    m = re.match(r"^== LRN-C CONTROL moved: SEEN: its own model run's, and different from flow's first at record "
                 r"(\d+), score, (\d+) where flow's is (\d+), as predicted$", out[-2])
    assert m and commit == [int(m.group(1))] and m.group(2) != m.group(3), out[-2]
    assert not [line for line in out if any(word in line for word in FAILED_WORDS)]
    assert [line for line in out if "registers at the end" in line] == \
        ["   %s registers at the end: 20 of 20 the model's" % run for run in names]


@pytest.mark.parametrize("which", RECORDS)
def test_r7_card_record_the_timed_record_and_printed_outputs_agree_on_what_each_verdict_rests_on(which):
    """Each record. Reads no definition and no judge. For each way: timed.json and the way's log are the bytes the
    box's sums name; each generation's records hash is the one the box took and the model's of its set; every
    generation ended done, read by the shim's C++ parse, the kept way in one buffer allocated once and then kept, the
    other allocating each; the found and noise counts are the model's; the judge's last line is the PASS verdict. The
    step's log names the day's image and the card HEALTHY before and after."""
    model = loaded("cases/%s/timed/expected.json" % E0_CASES[which], which)["sets"]
    box = sums("timed/records-sha256.txt", which)
    assert sorted(box) == sorted(["%s/gen%d/records.bin" % (w, g) for w in WAYS for g in range(10)]
                                 + ["%s/timed.json" % w for w in WAYS] + ["%s.log" % w for w in WAYS] + XBUTIL)
    check_day("timed", len(box), which)
    for way in WAYS:
        t = loaded("timed/%s/timed.json" % way, which)
        assert box[way + "/timed.json"] == SHA256[which]["timed/%s/timed.json" % way], way
        assert box[way + ".log"] == SHA256[which]["timed/%s.log" % way], way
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
        assert lines("timed/%s-judge-output.txt" % way, which)[-1] == TIMED_VERDICT, way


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
