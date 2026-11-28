#!/bin/bash
# The out-of-context check for a new block: synthesise one named module alone, for the U50's part, at a named clock
# and profile, and print its utilisation and its WNS. Parcel BLD, round 6; docs/rtl/build.md, section 8, and the
# rule for additions in docs/rtl/README.md. After the lead's runs of docs/studies/SYN-learn.md (round 5), by hand.
# The lead runs it on amd-arc-box, from the root of a tree exported by commit, at nice 19:
#
#   nice -n 19 bash hw/ooc.sh <module> <MHz> <s16x1|s24x3|none> <out folder> [--clock-port NAME] [--file F ...]
#
# THE PROFILE's SAMPLE_BITS and CHANNELS are read from spec/constants.py's PROFILES, never retyped; `none` passes
# no generic, for a module that takes neither (as learn_port is). THE SOURCES are the --file's given, in order, or
# else the kernel's own list, read from hw/package_kernel.tcl's `set sources {...}`. THE CLOCK is one port, `clk`
# unless --clock-port names another, constrained to 1000/MHz ns; the inputs and outputs are left unconstrained,
# so only paths from a register to a register are timed. hw/ooc.tcl does the synthesis, at most 4 threads, and
# stops by name unless the port and the clock are each one (OOC-NO-CLOCK-PORT, OOC-NO-CLOCK).
#
# What it prints: hw/manifest.py ooc's lines (the utilisation's rows and the timing summary, as printed) and one
# line OOC-RESULT with the module, the profile, the clock, the port, the tree's commit and the SHA-256 of the
# sources' own SHA-256 list. It refuses by name: OOC-MODULE, OOC-CLOCK, OOC-PROFILE, OOC-NO-FILE, OOC-NO-TREE,
# OPTION-UNKNOWN, OPTION-VALUE, OOC-FAILED.
#
# What it cannot see: the block in the kernel, where the tool may share, trim or duplicate its logic and where its
# ports are driven; placement and routing; any delay but synthesis's estimate. It measures, and decides nothing.
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1   # no bytecode in the tree, as hw/build.sh

M=${1:?usage: ooc.sh <module> <MHz> <s16x1|s24x3|none> <out> [--clock-port NAME] [--file F ...]}
F=${2:?the clock in MHz}
P=${3:?a profile of spec/constants.py, or none}
OUT=${4:?an out folder}
shift 4
refuse() { echo "REFUSED: $1" >&2; exit 2; }
case "$M" in ''|*[!A-Za-z0-9_]*) refuse "OOC-MODULE: '$M' is not a module's name";; esac
case "$F" in ''|*[!0-9]*) refuse "OOC-CLOCK: '$F' is not a whole number of MHz";; esac
[ "$F" -ge 50 ] || refuse "OOC-CLOCK: $F MHz is below 50; a clock that closes trivially says nothing"
PORT=clk
FILES=()
while [ $# -gt 0 ]; do
  case "$1" in
    --clock-port|--file)
      [ $# -ge 2 ] || refuse "OPTION-VALUE: $1 takes a value"
      if [ "$1" = --clock-port ]; then PORT=$2; else FILES+=("$2"); fi
      shift 2;;
    *) refuse "OPTION-UNKNOWN: '$1'";;
  esac
done
case "$PORT" in ''|*[!A-Za-z0-9_]*) refuse "OPTION-VALUE: '$PORT' is not a port's name";; esac
[ -f spec/constants.py ] && [ -f hw/package_kernel.tcl ] || refuse "OOC-NO-TREE: run it from the tree's root"
if [ "$P" = none ]; then
  GENERICS=none
else
  GENERICS=$(python3 -c 'import sys; sys.path.insert(0, "spec"); import constants as c; p = c.PROFILES.get(sys.argv[1]); p or sys.exit(3); print("SAMPLE_BITS=%d,CHANNELS=%d" % (p["sample_bits"], p["channels"]))' "$P") \
    || refuse "OOC-PROFILE: '$P' is no profile of spec/constants.py, nor none"
fi
if [ ${#FILES[@]} -eq 0 ]; then
  mapfile -t FILES < <(sed -n '/^set sources {/,/^}/p' hw/package_kernel.tcl | sed '1d;$d' | sed 's/^[[:space:]]*//;s/[[:space:]]*$//' | grep -v '^$')
  [ ${#FILES[@]} -gt 0 ] || refuse "OOC-NO-FILE: hw/package_kernel.tcl names no sources"
fi
for f in "${FILES[@]}"; do [ -f "$f" ] || refuse "OOC-NO-FILE: no source '$f'"; done
PERIOD=$(awk -v f="$F" 'BEGIN { printf "%.3f", 1000 / f }')
PART=xcu50-fsvh2104-2-e
NAME="${M}_${P}_${F}mhz"
mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
COMMIT=$(cat BUILD_COMMIT 2>/dev/null || echo none)

for vroot in /data/Xilinx /opt/Xilinx /tools/Xilinx; do
  if [ -f "$vroot/Vitis/2022.2/settings64.sh" ]; then . "$vroot/Vitis/2022.2/settings64.sh" >/dev/null 2>&1; break; fi
done
command -v vivado >/dev/null || refuse "OOC-FAILED: no vivado on the PATH"

sha256sum "${FILES[@]}" > "$OUT/$NAME.sources.sha256"
echo "== $(date '+%H:%M:%S') $NAME: $M, $P ($GENERICS), $F MHz ($PERIOD ns on $PORT), ${#FILES[@]} sources"
VRC=0
timeout 7200 vivado -mode batch -nojournal -log "$OUT/$NAME.log" -source hw/ooc.tcl \
    -tclargs "$NAME" "$M" "$PART" "$GENERICS" "$PERIOD" "$PORT" "$OUT" "${FILES[@]}" > "$OUT/$NAME.out" 2>&1 || VRC=$?
if ! grep -q "^OOC-DONE $NAME " "$OUT/$NAME.log" 2>/dev/null; then
  echo "REFUSED: OOC-FAILED: Vivado ended with $VRC and printed no OOC-DONE:" >&2
  grep -hE "^ERROR|OOC-NO-" "$OUT/$NAME.log" "$OUT/$NAME.out" 2>/dev/null | head -20 >&2 || true
  exit 1
fi
python3 hw/manifest.py ooc --util "$OUT/$NAME.util.rpt" --timing "$OUT/$NAME.timing.rpt" | tee "$OUT/$NAME.result.txt"
echo "OOC-RESULT module=$M profile=$P generics=$GENERICS clock_mhz=$F period_ns=$PERIOD port=$PORT commit=$COMMIT sources_sha256=$(sha256sum "$OUT/$NAME.sources.sha256" | cut -c1-64)" \
  | tee -a "$OUT/$NAME.result.txt"
echo "== $(date '+%H:%M:%S') end"
