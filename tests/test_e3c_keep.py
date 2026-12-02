"""E3C: what the box keeps of a run, and whether it lets the day go on (hw/e3c/keep.py).

On the tiny day (tests/test_e3c_support.py): a run of the full form, written as host.run_case writes it, is IDENTICAL
to the model's expectation, and keep cuts its reads and head and exits 0. Then each fault alone, each NOT IDENTICAL and
exit 1, named: one word changed in each field of a record (at a read place and at a record no read takes, in the first
block and in the last), a read carrying another index (RECORD_ORDER), a file a record short, a record long or a byte
over (RUN_LENGTH), a replay read back one hash off, its guard not intact, a log without run_case's PASS line, a report
that ends refused, coreutils' hash not the model's, no records.bin; and an expectation that cannot be read, UNREAD,
exit 2. Only exit 0 lets the box remove records.bin (the lead's ruling, Q2).
"""
import json
import os

from hw.e0c import pieces as P0
from hw.e3c import e3c
from hw.e3c import keep as KEEP

import test_e3c_support as S

RUN = "TA-p1-learned"
FIELDS = P0.SCORE_FIELDS


def the_run():
    d = S.day()
    return [r for r in e3c.read_order(d["folder"], "full") if r["name"] == RUN][0]


def run(tmp_path, **kw):
    d = S.day()
    runs = os.path.join(str(tmp_path), "runs")
    code = S.card_run(d["folder"], d["data"], runs, the_run(), "short", **kw)
    with open(os.path.join(runs, RUN, "hashes.json"), encoding="utf-8") as f:
        return code, json.load(f), runs


def changed(at, field):
    def change(data):
        rec = list(P0.RECORD.unpack_from(data, at * P0.RECORD_BYTES))
        i = FIELDS.index(field)
        rec[i] = rec[i] ^ 1 if field != "flags" else rec[i] | 0x2
        return data[:at * P0.RECORD_BYTES] + P0.RECORD.pack(*rec) + data[(at + 1) * P0.RECORD_BYTES:]
    return change


def test_e3c_keep_finds_a_runs_records_the_models_and_cuts_its_reads_and_head(tmp_path):
    code, found, runs = run(tmp_path)
    assert code == 0 and found["verdict"] == "IDENTICAL" and found["why"] == []
    assert found["records"] == 16384 and found["reads"] == 256 and len(found["blocks"]) == 16 and found["flags"] == 0
    exp = json.load(open(os.path.join(S.day()["folder"], "expect", RUN + ".json"), encoding="utf-8"))
    with open(os.path.join(runs, RUN, "reads.bin"), "rb") as f:
        reads = f.read()
    with open(os.path.join(S.day()["folder"], "expect", RUN + ".reads"), "rb") as f:
        assert reads == f.read() and found["reads_sha256"] == exp["reads_sha256"]
    with open(os.path.join(runs, RUN, "head.bin"), "rb") as f:
        assert len(f.read()) == 64 * 21
    assert found["sha256"] == found["sha256_coreutils"] == exp["sha256"] and found["read_back_sha256"] == exp["replay_sha256"]


def test_e3c_keep_one_word_changed_in_any_field_anywhere_is_not_identical_and_names_its_block(tmp_path):
    for at, block in ((63, 0), (5, 0), (16384 - 1, 15), (16384 - 64 + 3, 15)):
        for field in FIELDS:
            code, found, _runs = run(tmp_path, change=changed(at, field))
            assert code == 1 and found["verdict"] == "NOT IDENTICAL", (at, field)
            said = " ".join(found["why"])
            print("CONTROL e3c keep, %s changed at record %d: exit %d, %s" % (field, at, code, "; ".join(found["why"])))
            assert "block(s) [%d]" % block in said, (at, field, said)
            if field == "flags":
                assert "flags 0x2 seen" in said
            if field == "index" and at % 64 == 63:
                assert "RECORD_ORDER" in said and "the reads cut here are not the model's" in said
            if at < 64:
                assert "the head cut here is not the model's head" in said


def test_e3c_keep_a_file_of_the_wrong_length_is_run_length(tmp_path):
    for what, change in (("a record short", lambda d: d[:-21]), ("a record long", lambda d: d + d[-21:]),
                         ("a byte over", lambda d: d + b"\0")):
        code, found, _runs = run(tmp_path, change=change)
        print("CONTROL e3c keep, %s: exit %d, %s" % (what, code, "; ".join(found["why"])))
        assert code == 1 and any(w.startswith("RUN_LENGTH") for w in found["why"]), what


def test_e3c_keep_each_other_fault_alone(tmp_path):
    def back(r):
        r["replay"]["read_back_sha256"][3] = "0" * 64

    def guard(r):
        r["replay"]["guard_intact"] = False

    def refused(r):
        r["refused"] = {"name": "SWAP_INDEX", "detail": "a planted end"}

    for what, kw, phrase in (("a read back one hash off", {"report_change": back}, "the replay read back is not"),
                             ("the guard not intact", {"report_change": guard}, "guard is not intact"),
                             ("refused", {"report_change": refused}, "report.json ends refused"),
                             ("no PASS line", {"log_line": "REFUSED host.run_case SWAP_INDEX: planted"},
                              "not run_case's PASS line")):
        code, found, _runs = run(tmp_path, **kw)
        print("CONTROL e3c keep, %s: exit %d, %s" % (what, code, "; ".join(found["why"])))
        assert code == 1 and any(phrase in w for w in found["why"]) and len(found["why"]) == 1, (what, found["why"])
    code, found, runs = run(tmp_path)
    assert code == 0
    out = os.path.join(runs, RUN)
    d = S.day()
    argv = [out, os.path.join(runs, RUN + ".log"), os.path.join(d["folder"], "p1-missing"), "x"]
    with open(os.path.join(out, "records.sha256"), "w", encoding="utf-8") as f:
        f.write("%s  records.bin\n" % ("0" * 64))
    case = os.path.join(d["folder"], "TA", "p1")
    expect = os.path.join(d["folder"], "expect", RUN + ".json")
    assert KEEP.main([out, argv[1], case, expect]) == 1, "coreutils' hash not the model's"
    code, found = KEEP.keep(out, argv[1], case, expect)
    assert found["why"] == ["coreutils' SHA-256 %r is not the model's" % ("0" * 64)]
    assert KEEP.main(argv) == 2, "no case folder: UNREAD"
    assert KEEP.main([out, argv[1], case, expect + ".missing"]) == 2, "no expectation: UNREAD"
    os.remove(os.path.join(out, "records.bin"))
    code, found = KEEP.keep(out, argv[1], case, expect)
    assert code == 1 and "no records.bin" in found["why"]
