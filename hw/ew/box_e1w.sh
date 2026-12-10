# E1W on the card, on the box, the lead's (round 10, parcel EW; docs/host/ew.md, "E1W's card day"): one form's runs of
# order-<form>.txt, in its order, or the named ones of it, in that order. E1F's hw/e1f/box_e1f.sh, line for line, but
# for the lines tests/test_ew_box.py names: this round's folder, the stage's name, this script's own hash, the order the
# cases make the learner with (cases.json's order_max, refused before any run when it is not one digit), and a learner
# run's `--order-max`, so that lrn_open reads lrn_cap_order and refuses, LEARN_BOUND, an image whose cap is not it, and
# lrn_registers reads the order's two rows (docs/host/ew.md, sections 2 and 5). Run detached, as one start in an ssh of
# its own with nothing else in it (CLAUDE.md, traps 19 and 26):
#   nohup setsid bash <host tree>/hw/ew/box_e1w.sh <host tree> <build folder> <cases> <short|full> <image sha256> \
#       <build commit> <manifest> [run ...] > <log> 2>&1 < /dev/null &
# <host tree>: a snapshot of EW's commit holding host/, model/, spec/, hw/e0c/, hw/ew/ and hw/manifest.py, and the
#   shim built there (libundertone_xrt.so); nothing it runs imports tests/, learn/ or stats/, or needs numpy.
# <build folder>: holding out/undertone_hw.xclbin, round 10's image of the learner that whitens. Its SHA-256 must be the
#   one given.
# <build commit>, <manifest>: the commit the image was built from, and its build's manifest. Before any run the image is
#   checked against its manifest by hw/manifest.py's check, with the commit, and its control: either refusing refuses
#   the day.
# <cases>: hw/ew/e1w.py cases' folder, with the lead's expect/ in it for the SHA-256 lines.
# Refused before any run, each by a line "REFUSED: ..." and exit 1: the image's path (the build folder's) or the
# manifest's not absolute, since the manifest's check and control run from the host tree (VE1F's finding 4), and every
# path is best given absolute; no order file for the form; the run folder there
# already; the image missing or not the SHA-256 given; no manifest; the tree's definition not the cases'; /data with
# fewer bytes free than cases.json's box_needs_bytes for the form (5 GB, under which another project's card driver
# stops, and the form's records with a quarter more: trap 25); a run named that is not in the form's order; no
# order_max of one digit in cases.json for the form; the manifest's check refusing the image or the commit; the
# manifest's control not detecting its planted manifests.
# Each run is one process (hw/e0c/run_piece.py: host.run_case, unchanged, with Python's cyclic collector off), under
# timeout 900 with its stdin closed; a learner run adds the script and the order it is made with. A run that ends
# refused is logged and the next run goes on. After each: its exit and last lines, its records' SHA-256 against the
# expectation's (a look; the judging is the desktop's, hw/ew/e1w.py compare), and its records' size against its frames.
# A host-loaded run's trace.json is removed, its size logged: its report.json holds all the judge reads. A learner
# run's is kept: it times each operation. Everything left under the run folder is the lead's to copy back whole; with
# the cases and the host tree, which are the desktop's own copies, it is removed from the box once the copy is checked
# by SHA-256 (trap 25). Every output under /data/undertone-r10/ew/e1w/run-<form>-<time>. Nothing here resets or
# programs the card by hand.
set -u
H=$1; B=$2; CASES=$3; FORM=$4; WANT=$5; COMMIT=$6; MAN=$7; shift 7
K=/data/undertone-r10/ew/e1w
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

echo "== $(date '+%H:%M:%S') E1W, the learner that whitens, on the card, the $FORM form, at $R; host tree $H; image $IMG; commit $COMMIT; manifest $MAN; cases $CASES; runs: ${*:-all}"
case "$IMG" in /*) ;; *) refuse "the image's path $IMG is not absolute: the build folder is given relative";; esac
case "$MAN" in /*) ;; *) refuse "the manifest's path $MAN is not absolute";; esac
test -f "$ORDER" || refuse "no order file $ORDER"
test ! -e "$R" || refuse "$R exists"
test -f "$IMG" || refuse "no image at $IMG"
GOT=$(sha256sum "$(readlink -f "$IMG")" | cut -d' ' -f1)
[ "$GOT" = "$WANT" ] || refuse "the image is $GOT, not $WANT"
test -f "$MAN" || refuse "no manifest at $MAN"
TREE=$(grep -E '^SPEC_SHA256 = ' "$H/spec/constants.py" | cut -d'"' -f2)
CSPEC=$(field "$CASES/cases.json" spec_sha256)
[ -n "$TREE" ] && [ "$TREE" = "$CSPEC" ] || refuse "the tree's definition is ${TREE:-none}, the cases' ${CSPEC:-none}"
NEED=$(formfield box_needs_bytes)
FREE=$(df -B1 --output=avail /data | tail -1 | tr -d ' ')
[ "$FREE" -ge "$NEED" ] || refuse "/data has $FREE bytes free; the $FORM form needs $NEED"
for name in "$@"; do
    grep -q "^$name " "$ORDER" || refuse "no run $name in $ORDER"
done
RB=$(field "$CASES/cases.json" record_bytes)
OMAX=$(formfield order_max 2>/dev/null)
case "$OMAX" in [0-9]) ;; *) refuse "cases.json gives the $FORM form no order_max of one digit (${OMAX:-none})";; esac

mkdir -p "$R"; cd "$R" || refuse "cannot enter $R"
. /opt/xilinx/xrt/setup.sh >/dev/null 2>&1
echo "/data: $FREE bytes free; the form needs $NEED; a record is $RB bytes"
sha256sum "$(readlink -f "$IMG")" "$MAN" "$LIB" "$H/hw/e0c/run_piece.py" "$H/host/run_case.py" "$H/host/library.py" \
    "$H/hw/manifest.py" "$H/hw/ew/box_e1w.sh" "$ORDER" "$CASES/cases.json"
echo "the image against its manifest (the lead's ruling X2): hw/manifest.py's check, with the build's commit, then its control"
(cd "$H" && python3 hw/manifest.py check --xclbin "$IMG" --manifest "$MAN" --commit "$COMMIT") < /dev/null || refuse "the manifest's check refused the image"
(cd "$H" && python3 hw/manifest.py control --xclbin "$IMG" --manifest "$MAN" --scratch "$R/manifest-control") < /dev/null || refuse "the manifest's control did not detect its planted manifests"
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

one() {   # name case blob epoch kind script
    local name=$1 case=$2 blob=$3 epoch=$4 kind=$5 script=$6 d frames seed learn want got size
    d=$CASES/$case
    frames=$(field "$d/piece.json" frames)
    seed=$(field "$d/piece.json" seed)
    learn=""
    if [ "$kind" = learn ]; then
        learn="--learn $CASES/$script --count-bits $(field "$d/piece.json" count_bits) --update-frames $(field "$d/piece.json" update_frames) --order-max $OMAX"
    fi
    echo "== $(date '+%H:%M:%S') $name: $case, $frames frames, seed $seed, blob $blob, epoch $epoch${learn:+, $learn}"
    # $learn is left unquoted on purpose: it is empty, or eight words with no space in any
    (cd "$H" && timeout 900 python3 hw/e0c/run_piece.py --xclbin "$IMG" --shim "$LIB" --blob "$CASES/$blob" \
        --epoch "$epoch" --table "$CASES/table.json" --seed "$seed" --frames "$frames" \
        --schedule "$d/schedule.json" --out "$R/$name" --polls 2000000 $learn) > "$R/$name.log" 2>&1 < /dev/null
    echo "$name run_piece exit $?"; tail -2 "$R/$name.log"
    got=$(sha256sum "$R/$name/records.bin" 2>/dev/null | cut -d' ' -f1)
    want=$(field "$CASES/expect/$name.json" sha256 2>/dev/null)
    if [ -z "$want" ]; then echo "$name records ${got:-missing}; no expectation beside its case"
    elif [ "$got" = "$want" ]; then echo "$name IDENTICAL by its SHA-256 $got"
    else echo "$name DIFFERENT: ${got:-no records}, the model's $want"; fi
    size=$(stat -c %s "$R/$name/records.bin" 2>/dev/null || echo 0)
    if [ "$size" -eq $((frames * RB)) ]; then echo "$name SIZE $size bytes, $frames records"
    else echo "$name SIZE WRONG: $size bytes for $frames records of $RB"; fi
    if [ "$kind" = load ] && [ -f "$R/$name/trace.json" ]; then
        echo "$name trace.json removed, $(stat -c %s "$R/$name/trace.json") bytes"; rm -f "$R/$name/trace.json"
    fi
}

while read -r name case blob epoch kind script; do
    [ -n "$name" ] || continue
    if [ $# -gt 0 ]; then
        case " $* " in *" $name "*) ;; *) continue ;; esac
    fi
    one "$name" "$case" "$blob" "$epoch" "$kind" "$script"
done < "$ORDER"

echo "== $(date '+%H:%M:%S') health after"
health after
echo "processes holding the card's device files:"; (command -v fuser >/dev/null && fuser -v /dev/xfpga/* /dev/dri/renderD* 2>&1 | head -8) || echo "(fuser not found)"
(cd "$R" && sha256sum */records.bin */report.json */trace.json *.log *.txt manifest-control/* > SHA256SUMS 2>/dev/null); echo "SHA256SUMS: $(wc -l < "$R/SHA256SUMS") files"
echo "the run folder: $(du -sb "$R" | cut -f1) bytes, every file of it to copy back; then remove it, $CASES and $H"
echo "/data after: $(df -B1 --output=avail /data | tail -1 | tr -d ' ') bytes free"
echo "== $(date '+%H:%M:%S') end"
