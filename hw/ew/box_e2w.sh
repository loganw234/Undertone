# E2W on the card, on the box, the lead's (round 10, parcel EW; docs/host/ew.md, "E2W's card day"): one form's runs of
# order-<form>.txt, in its order, or the named ones of it, in that order. E2K's hw/e2k/box_e2k.sh, line for line, but
# for the lines tests/test_ew_box.py names: this round's folder, the stage's name, this script's own hash, the order the
# cases make the learner with (cases.json's order_max, refused before any run when it is not one digit), and a learn
# run's `--order-max`, so that lrn_open reads lrn_cap_order and refuses, LEARN_BOUND, an image whose cap is not it, and
# lrn_registers reads the order's two rows (docs/host/ew.md, sections 2 and 5). Run detached, as one start in an ssh of
# its own with nothing else in it (CLAUDE.md, traps 19 and 26):
#   nohup setsid bash <host tree>/hw/ew/box_e2w.sh <host tree> <build folder> <cases> <recordings> <short|full> \
#       <image sha256> <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &
# <host tree>: a snapshot of EW's commit holding host/, model/, spec/, hw/e0c/, hw/e3c/, hw/ew/, hw/manifest.py with
#   hw/judge_place.py, and the shim built there (libundertone_xrt.so); nothing it runs imports tests/, learn/ or stats/,
#   or needs numpy.
# <build folder>: holding out/undertone_hw.xclbin, round 10's image of the learner that whitens. Its SHA-256 must be the
#   one given.
# <cases>: hw/ew/e2w.py cases' folder, with the expectations' JSON (expect/*.json) in it.
# <recordings>: the form's recordings (tests/test_ew_e2w.py --record <form>), with the short form's changed one that
#   `cases` wrote beside them, under the names the replay lists give them.
# <build commit>, <manifest>: the image's build commit and its build's manifest, for hw/manifest.py's check (PROV).
# Refused before any run, each by a line "REFUSED: ..." and exit 1: no order file for the form; the run folder there
# already; the image missing or not the SHA-256 given; the tree's definition not the cases'; /data with fewer bytes free
# than cases.json's box_needs_bytes for the form (5 GB, under which another project's card driver stops, and the records
# the form keeps, its largest removed run, every run's trace and the recordings, with a quarter more: trap 25); a run
# named that is not in the form's order; a recording not its SHA-256 in the cases' recordings.sha256; no order_max of
# one digit in cases.json for the form; the manifest's check (with the build commit) or its control not passing.
# Each run is one process (hw/e0c/run_piece.py: host.run_case with Python's cyclic collector off), under timeout 900
# with its stdin closed, replaying its case's recordings; a learn run adds the learner's script and the order it is
# made with. After it: coreutils' sha256sum of its records into records.sha256, then hw/e3c/keep.py, unchanged, which
# holds the run to the model's expectation and cuts its reads and head. THE FIRST RUN THAT KEEP DOES NOT FIND IDENTICAL
# STOPS THE DAY: nothing of it is removed, no further run starts, and the script goes to health after and SHA256SUMS.
# In the full form, a host-loaded run found IDENTICAL has its records.bin and trace.json removed, their sizes logged; a
# learn run keeps both (the probe and the training replay read its records, its trace times each operation), v1.0's
# learner's too; the short form keeps every file. Every file left under the run folder is the lead's to copy back
# whole; with the cases, the recordings and the host tree, which are the desktop's own copies, it is removed from the
# box once the copy is checked by SHA-256 (trap 25). Every output under /data/undertone-r10/ew/e2w/run-<form>-<time>.
# Nothing here resets or programs the card by hand.
set -u
H=$1; B=$2; CASES=$3; REC=$4; FORM=$5; WANT=$6; COMMIT=$7; MAN=$8; shift 8
K=/data/undertone-r10/ew/e2w
R=$K/run-$FORM-$(date '+%H%M%S')
ORDER=$CASES/order-$FORM.txt
IMG=$B/out/undertone_hw.xclbin
LIB=$H/libundertone_xrt.so
BDF=0000:02:00.1

field() {  # file key
    python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$1" "$2"
}
formfield() {  # key: a field of this form's entry in cases.json
    python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['forms'][sys.argv[2]][sys.argv[3]])" "$CASES/cases.json" "$FORM" "$1"
}
refuse() {
    echo "REFUSED: $*"; exit 1
}

echo "== $(date '+%H:%M:%S') E2W on the card, the $FORM form, at $R; host tree $H; image $IMG; cases $CASES; recordings $REC; runs: ${*:-all}"
test -f "$ORDER" || refuse "no order file $ORDER"
test ! -e "$R" || refuse "$R exists"
test -f "$IMG" || refuse "no image at $IMG"
GOT=$(sha256sum "$(readlink -f "$IMG")" | cut -d' ' -f1)
[ "$GOT" = "$WANT" ] || refuse "the image is $GOT, not $WANT"
TREE=$(grep -E '^SPEC_SHA256 = ' "$H/spec/constants.py" | cut -d'"' -f2)
CSPEC=$(field "$CASES/cases.json" spec_sha256)
[ -n "$TREE" ] && [ "$TREE" = "$CSPEC" ] || refuse "the tree's definition is ${TREE:-none}, the cases' ${CSPEC:-none}"
NEED=$(formfield box_needs_bytes)
FREE=$(df -B1 --output=avail /data | tail -1 | tr -d ' ')
[ "$FREE" -ge "$NEED" ] || refuse "/data has $FREE bytes free; the $FORM form needs $NEED"
for name in "$@"; do
    grep -q "^$name " "$ORDER" || refuse "no run $name in $ORDER"
done
(cd "$REC" && sha256sum -c --quiet "$CASES/recordings.sha256") || refuse "the recordings in $REC are not each their SHA-256 in $CASES/recordings.sha256"
RB=$(field "$CASES/cases.json" record_bytes)
OMAX=$(formfield order_max 2>/dev/null)
case "$OMAX" in [0-9]) ;; *) refuse "cases.json gives the $FORM form no order_max of one digit (${OMAX:-none})";; esac

mkdir -p "$R"; cd "$R" || refuse "cannot enter $R"
. /opt/xilinx/xrt/setup.sh >/dev/null 2>&1
(cd "$H" && python3 hw/manifest.py check --commit "$COMMIT" --xclbin "$IMG" --manifest "$MAN") > "$R/manifest-check.txt" 2>&1
CHECK=$?; cat "$R/manifest-check.txt"
[ "$CHECK" -eq 0 ] && grep -q "^OK manifest" "$R/manifest-check.txt" || refuse "the manifest's check of $IMG against $MAN at $COMMIT did not pass (exit $CHECK)"
(cd "$H" && python3 hw/manifest.py control --xclbin "$IMG" --manifest "$MAN" --scratch "$R/manifest-control") > "$R/manifest-control.txt" 2>&1
CONTROL=$?; cat "$R/manifest-control.txt"
[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED" "$R/manifest-control.txt" || refuse "the manifest's control did not pass (exit $CONTROL)"
echo "/data: $FREE bytes free; the form needs $NEED; a record is $RB bytes"
sha256sum "$(readlink -f "$IMG")" "$MAN" "$LIB" "$H/hw/e0c/run_piece.py" "$H/host/run_case.py" "$H/host/library.py" \
    "$H/hw/e3c/keep.py" "$H/hw/ew/box_e2w.sh" "$ORDER" "$CASES/cases.json"
echo "the image's clocks (trap 20: the kernel's is DATA_CLK):"
xclbinutil --info --input "$IMG" 2>&1 | grep -iE "DATA_CLK|KERNEL_CLK|Frequency" | head -8

health() {  # before | after
    for r in dynamic-regions electrical thermal; do
        xbutil examine -d "$BDF" -r $r > "$1_$r.txt" 2>&1; echo "$1 $r exit $?"
    done
    grep -E "Device Status|Xclbin UUID|undertone_krnl" "$1_dynamic-regions.txt"
    grep -E "^\s+Power\s+:" "$1_electrical.txt"
    grep -E "\|FPGA " "$1_thermal.txt"
}
echo "== $(date '+%H:%M:%S') health before"
health before

STOPPED=""
one() {   # name case blob epoch kind script: 1 when keep does not find the run IDENTICAL
    local name=$1 case=$2 blob=$3 epoch=$4 kind=$5 script=$6 d frames seed learn size code
    d=$CASES/$case
    frames=$(field "$d/piece.json" frames)
    seed=$(field "$d/piece.json" seed)
    learn=""
    if [ "$kind" = learn ]; then
        learn="--learn $CASES/$script --count-bits $(field "$d/piece.json" count_bits) --update-frames $(field "$d/piece.json" update_frames) --order-max $OMAX"
    fi
    echo "== $(date '+%H:%M:%S') $name: $case, $frames frames, blob $blob, epoch $epoch, replay $d/replay.json${learn:+, $learn}"
    # $learn is left unquoted on purpose: it is empty, or eight words with no space in any
    (cd "$H" && timeout 900 python3 hw/e0c/run_piece.py --xclbin "$IMG" --shim "$LIB" --blob "$CASES/$blob" \
        --epoch "$epoch" --table "$CASES/table.json" --seed "$seed" --frames "$frames" \
        --schedule "$d/schedule.json" --replay "$d/replay.json" --recordings "$REC" \
        --out "$R/$name" --polls 2000000 $learn) > "$R/$name.log" 2>&1 < /dev/null
    echo "$name run_piece exit $?"; tail -2 "$R/$name.log"
    (cd "$R/$name" 2>/dev/null && sha256sum records.bin > records.sha256)
    (cd "$H" && python3 hw/e3c/keep.py "$R/$name" "$R/$name.log" "$d" "$CASES/expect/$name.json")
    code=$?
    size=$(stat -c %s "$R/$name/records.bin" 2>/dev/null || echo 0)
    echo "$name keep exit $code; records.bin $size bytes for $frames records of $RB"
    if [ "$code" -ne 0 ]; then
        STOPPED="$name: keep exit $code"
        return 1
    fi
    if [ "$FORM" = full ] && [ "$kind" = load ]; then
        echo "$name records.bin and trace.json removed, $size and $(stat -c %s "$R/$name/trace.json" 2>/dev/null || echo 0) bytes"
        rm -f "$R/$name/records.bin" "$R/$name/trace.json"
    fi
    return 0
}

while read -r name case blob epoch kind script; do
    [ -n "$name" ] || continue
    if [ $# -gt 0 ]; then
        case " $* " in *" $name "*) ;; *) continue ;; esac
    fi
    one "$name" "$case" "$blob" "$epoch" "$kind" "$script" || break
done < "$ORDER"
[ -z "$STOPPED" ] || echo "== $(date '+%H:%M:%S') STOPPED at $STOPPED: no further run; every file of it kept"

echo "== $(date '+%H:%M:%S') health after"
health after
echo "processes holding the card's device files:"; (command -v fuser >/dev/null && fuser -v /dev/xfpga/* /dev/dri/renderD* 2>&1 | head -8) || echo "(fuser not found)"
(cd "$R" && sha256sum */records.bin */records.sha256 */reads.bin */head.bin */hashes.json */report.json */trace.json *.log *.txt > SHA256SUMS 2>/dev/null); echo "SHA256SUMS: $(wc -l < "$R/SHA256SUMS") files"
echo "the run folder: $(du -sb "$R" | cut -f1) bytes, every file of it to copy back; then remove it, $CASES, $REC and $H"
echo "/data after: $(df -B1 --output=avail /data | tail -1 | tr -d ' ') bytes free"
echo "== $(date '+%H:%M:%S') end${STOPPED:+, STOPPED at $STOPPED}"
