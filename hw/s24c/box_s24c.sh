# s24x3 on the card, on the box, the lead's (round 9, parcel S24C; docs/host/s24c.md, section 6): the raw shapes, then
# the runs of the cases' order.txt, in its order, or the named ones of it, in that order. Modelled on
# hw/e3c/box_e3.sh. Run detached, as one start in an ssh of its own with nothing else in it (CLAUDE.md, traps 19, 26):
#   nohup setsid bash <host tree>/hw/s24c/box_s24c.sh <host tree> <build folder> <cases> <image sha256> \
#       <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &
# <host tree>: a snapshot of the round's commit holding host/, model/, spec/, hw/e0c/, hw/s24c/, hw/manifest.py with
#   what it imports, and the shim built there (libundertone_xrt.so); nothing it runs imports tests/, learn/ or stats/,
#   or needs numpy.
# <build folder>: holding out/undertone_hw.xclbin, the s24x3 image. Its SHA-256 must be the one given.
# <cases>: hw/s24c/s24c.py's cases, sealed and packed (`seal`, then `pack`): order.txt names each run, its case's folder
#   and the SHA-256 its records must have, the model's, made on the desktop. Nothing of the model's records is here.
# <build commit>, <manifest>: the image's build commit and its build's manifest, for hw/manifest.py's check with the
#   profile (S24B's, the lead's ruling to S24C of 2026-12-07 07:39, item 7).
# Refused before any run, each by a line "REFUSED: ..." and exit 1: no order file; the run folder there already; the
# image missing or not the SHA-256 given; the tree's definition not the cases'; a run named that is not in the order; a
# line of the order whose third field is not a SHA-256 of 64 hex digits (an empty one among them, which would otherwise
# equal a missing records.sha256); a file of the cases not its SHA-256 in box.sha256; /data with fewer bytes free than
# cases.json's box_needs_bytes (the lead's floor of 12 x 2^30 and 2 x 10^9 for the day's files: trap 25); the run folder
# not entered; the manifest's check (with the profile and the build commit) or its control not passing. Twelve in all.
# The SHA-256 line names the image, the manifest, the shim, the caps file, this script, the order, cases.json,
# box.sha256, and each Python file the script starts or that run_piece's run reaches by name: run_piece.py, shapes.py,
# hw/manifest.py, host/run_case.py, host/library.py and host/backend_xrt.py. What those import (host/, model/, spec/)
# is the host tree's snapshot and is not hashed file by file.
# THE SHAPES FIRST: hw/s24c/shapes.py, under timeout 900 with its stdin closed. Its last line must be "PASS
# s24c.shapes": else no run starts. Then each run is one process (hw/e0c/run_piece.py: host.run_case with Python's
# cyclic collector off), under timeout 900 with its stdin closed, its arguments the case's argv.txt with @C@ the cases'
# folder. After it: coreutils' sha256sum of its records into records.sha256, set against the order's. THE FIRST RUN
# WHOSE RECORDS ARE NOT THE ORDER'S SHA-256 STOPS THE DAY (hw/e3c/box_e3.sh's rule, the lead's of round 8): no
# further run starts, and the script goes to health after and SHA256SUMS. Every file is kept: the judging is the
# desktop's (hw/s24c/s24c.py judge), and the run folder is the lead's to copy back whole, then to remove from the box
# with the cases and the host tree once the copy is checked by SHA-256 (trap 25). Every output under
# /data/undertone-r9/s24c/run-<time>. Nothing here resets or programs the card by hand.
set -u
H=$1; B=$2; CASES=$3; WANT=$4; COMMIT=$5; MAN=$6; shift 6
K=/data/undertone-r9/s24c
R=$K/run-$(date '+%H%M%S')
ORDER=$CASES/order.txt
IMG=$B/out/undertone_hw.xclbin
LIB=$H/libundertone_xrt.so
CAPS=$H/hw/s24c/caps-s24x3.json
PROFILE=s24x3
BDF=0000:02:00.1

field() {  # file key
    python3 -c "import json,sys; print(json.load(open(sys.argv[1]))[sys.argv[2]])" "$1" "$2"
}
refuse() {
    echo "REFUSED: $*"; exit 1
}

echo "== $(date '+%H:%M:%S') $PROFILE on the card at $R; host tree $H; image $IMG; cases $CASES; runs: ${*:-all}"
test -f "$ORDER" || refuse "no order file $ORDER"
test ! -e "$R" || refuse "$R exists"
test -f "$IMG" || refuse "no image at $IMG"
GOT=$(sha256sum "$(readlink -f "$IMG")" | cut -d' ' -f1)
[ "$GOT" = "$WANT" ] || refuse "the image is $GOT, not $WANT"
TREE=$(grep -E '^SPEC_SHA256 = ' "$H/spec/constants.py" | cut -d'"' -f2)
CSPEC=$(field "$CASES/cases.json" spec_sha256)
[ -n "$TREE" ] && [ "$TREE" = "$CSPEC" ] || refuse "the tree's definition is ${TREE:-none}, the cases' ${CSPEC:-none}"
for name in "$@"; do
    grep -q "^$name " "$ORDER" || refuse "no run $name in $ORDER"
done
while read -r name case want; do
    [ -n "$name" ] || continue
    [[ "$want" =~ ^[0-9a-f]{64}$ ]] || refuse "run $name in $ORDER has no SHA-256 of 64 hex digits for its records"
done < "$ORDER"
(cd "$CASES" && sha256sum -c --quiet box.sha256) || refuse "the files in $CASES are not each their SHA-256 in box.sha256"
NEED=$(field "$CASES/cases.json" box_needs_bytes)
FREE=$(df -B1 --output=avail /data | tail -1 | tr -d ' ')
[ "$FREE" -ge "$NEED" ] || refuse "/data has $FREE bytes free; the day needs $NEED"
RB=$(field "$CASES/cases.json" record_bytes)

mkdir -p "$R"; cd "$R" || refuse "cannot enter $R"
. /opt/xilinx/xrt/setup.sh >/dev/null 2>&1
(cd "$H" && python3 hw/manifest.py check --xclbin "$IMG" --manifest "$MAN" --profile "$PROFILE" --commit "$COMMIT") > "$R/manifest-check.txt" 2>&1
CHECK=$?; cat "$R/manifest-check.txt"
[ "$CHECK" -eq 0 ] && grep -q "^OK manifest" "$R/manifest-check.txt" || refuse "the manifest's check of $IMG against $MAN for $PROFILE at $COMMIT did not pass (exit $CHECK)"
(cd "$H" && python3 hw/manifest.py control --xclbin "$IMG" --manifest "$MAN" --scratch "$R/manifest-control") > "$R/manifest-control.txt" 2>&1
CONTROL=$?; cat "$R/manifest-control.txt"
[ "$CONTROL" -eq 0 ] && grep -q "^CONTROL-DETECTED" "$R/manifest-control.txt" || refuse "the manifest's control did not pass (exit $CONTROL)"
echo "/data: $FREE bytes free; the day needs $NEED; a record is $RB bytes"
sha256sum "$(readlink -f "$IMG")" "$MAN" "$LIB" "$H/hw/e0c/run_piece.py" "$H/host/run_case.py" "$H/host/library.py" \
    "$H/host/backend_xrt.py" "$H/hw/s24c/shapes.py" "$H/hw/manifest.py" "$CAPS" "$H/hw/s24c/box_s24c.sh" "$ORDER" \
    "$CASES/cases.json" "$CASES/box.sha256"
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
echo "== $(date '+%H:%M:%S') shapes: the identity, the 17 caps against $CAPS, a shape at and past each capability"
(cd "$H" && timeout 900 python3 hw/s24c/shapes.py --xclbin "$IMG" --shim "$LIB" --caps "$CAPS") > "$R/shapes.log" 2>&1 < /dev/null
echo "shapes exit $?"; tail -1 "$R/shapes.log"
tail -1 "$R/shapes.log" | grep -q "^PASS s24c.shapes" || STOPPED="shapes: no PASS line"

one() {   # name case want: 1 when the run's records are not the order's SHA-256
    local name=$1 case=$2 want=$3 d line got size
    local -a args=()
    d=$CASES/$case
    while IFS= read -r line; do
        [ -n "$line" ] && args+=("${line//@C@/$CASES}")
    done < "$d/argv.txt"
    echo "== $(date '+%H:%M:%S') $name: $case, ${#args[@]} arguments from its argv.txt"
    (cd "$H" && timeout 900 python3 hw/e0c/run_piece.py --xclbin "$IMG" --shim "$LIB" "${args[@]}" \
        --out "$R/$name" --polls 2000000) > "$R/$name.log" 2>&1 < /dev/null
    echo "$name run_piece exit $?"; tail -2 "$R/$name.log"
    (cd "$R/$name" 2>/dev/null && sha256sum records.bin > records.sha256)
    got=$(cut -d' ' -f1 "$R/$name/records.sha256" 2>/dev/null)
    size=$(stat -c %s "$R/$name/records.bin" 2>/dev/null || echo 0)
    if [ -n "$want" ] && [ "$got" = "$want" ]; then
        echo "$name records the order's SHA-256, $size bytes of records of $RB"
        return 0
    fi
    echo "$name records ${got:-missing}, not the order's $want; $size bytes"
    STOPPED="$name: its records not the order's SHA-256"
    return 1
}

if [ -z "$STOPPED" ]; then
    while read -r name case want; do
        [ -n "$name" ] || continue
        if [ $# -gt 0 ]; then
            case " $* " in *" $name "*) ;; *) continue ;; esac
        fi
        one "$name" "$case" "$want" || break
    done < "$ORDER"
fi
[ -z "$STOPPED" ] || echo "== $(date '+%H:%M:%S') STOPPED at $STOPPED: no further run; every file kept"

echo "== $(date '+%H:%M:%S') health after"
health after
echo "processes holding the card's device files:"; (command -v fuser >/dev/null && fuser -v /dev/xfpga/* /dev/dri/renderD* 2>&1 | head -8) || echo "(fuser not found)"
(cd "$R" && sha256sum */records.bin */records.sha256 */report.json */trace.json *.log *.txt > SHA256SUMS 2>/dev/null); echo "SHA256SUMS: $(wc -l < "$R/SHA256SUMS") files"
echo "the run folder: $(du -sb "$R" | cut -f1) bytes, every file of it to copy back; then remove it, $CASES and $H"
echo "/data after: $(df -B1 --output=avail /data | tail -1 | tr -d ' ') bytes free"
echo "== $(date '+%H:%M:%S') end${STOPPED:+, STOPPED at $STOPPED}"
