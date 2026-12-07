#!/bin/bash
# Undertone's image build: package the kernel, link it, write the manifest from the tool's own reports.
# The lead's (round 3, BUILD). It runs on amd-arc-box for -t hw and in cft2204 for -t hw_emu, from the root of a
# tree exported by commit (git archive), never in a checkout that may move while a link runs.
#
#   bash hw/build.sh hw     <freq in MHz> <out folder> [option ...]
#   bash hw/build.sh hw_emu <freq in MHz> <out folder>
#
# THE CLOCK IS ASKED FOR EXPLICITLY, in MHz, and has no default: the sibling project's build script defaults to
# 10 MHz, which closes timing trivially and says nothing (the plan's L25).
#
# PROVENANCE: the commit is the file BUILD_COMMIT the export wrote at the tree's root, and hw/manifest.py takes the
# tree's own hash, a SHA-256 over every file of rtl/, hw/ and spec/. A tree with no BUILD_COMMIT is refused.
#
# THE OPTIONS, for -t hw only (parcel BLD, round 6; docs/rtl/build.md). WITH --floorplan learn ALONE THE BUILD DOES
# WHAT IT DID BEFORE THEM: the same package, v++ and emconfigutil command lines, the same hook, the same files;
# tests/test_bld_build.py holds that against the script as it stood at 2ea88d1 (vectors/bld/build-2ea88d1.sh).
# Round 7 (the lead's, on the owner's word on its plan's question 5) made the split the default: with no option the
# build differs from that only in its hook, hw/floorplan_split.tcl, and the manifest's floorplan. -t hw_emu takes no
# option and does what it did. Each is refused by name if malformed, and each is written into the manifest.
#   --floorplan learn|split|none  the hook before placement: hw/floorplan_learn.tcl, hw/floorplan_split.tcl (the
#                                 default since round 7), or none
#   --strategy NAME               one implementation strategy, passed as --vivado.impl.strategies NAME
#   --reference DCP               a reference checkpoint for incremental implementation, passed as the run property
#                                 run.impl_1.INCREMENTAL_CHECKPOINT (BELIEVED to pass until a trial shows it)
#   --synth-jobs N                passed as --vivado.synth.jobs N
#   --place-only                  v++ stops after placement (--to_step vpl.impl.place_design); no image; the
#                                 placement's own manifest, undertone_hw.place.manifest.txt
#   --from-step STEP              carry a placement-only run of the same out folder and options on, from STEP
#                                 (vpl.impl.phys_opt_design or vpl.impl.route_design), with --from_step
#   --watch                       v++ is run by hw/watch_link.py, in a session of its own: the judge after placement,
#                                 the stop on a refusal, the guard on memory. Needs --mem-floor-mib F (MiB, no default)
#   --threshold N                 the judge's threshold, N for NxN (its default is hw/judge_place.py's ruled one)
#   --end-after-min M             with --watch: a build the guard paused that stays under the floor M minutes is ended
#   --past-refusal                with --watch: a refusal is written and the link goes on, for the record; with
#                                 --from-step: a refused placement may be carried on
#   --profile s16x1|s24x3         the sample format the kernel is packaged at (round 9, parcel S24B; docs/rtl/s24b.md).
#                                 s16x1, the default, hands every tool what it did before the option: the packaging
#                                 is given no third argument, and the IP carries the top's defaults. s24x3 hands
#                                 the packaging SAMPLE_BITS=24,CHANNELS=3, read from spec/constants.py, never retyped;
#                                 the build is refused PACKAGE-PROFILE, before v++, unless the packaging's HDLPARAM:
#                                 lines carry each, and impl_options gain " profile=s24x3". The manifest names the
#                                 profile either way, its last argument but --no-image's
#
# What it cannot see: whether the exported tree is the commit it names (the export writes both; nothing here
# checks the one against the other); whether the build's reports are complete; anything about the card.
set -euo pipefail
# The build's own Python writes no bytecode into the tree it hashes (round 6, the box, 2026-11-28; hw/manifest.py's
# tree_hash also leaves __pycache__ out). An environment variable, so that no command line changes.
export PYTHONDONTWRITEBYTECODE=1

T=${1:?usage: build.sh <hw|hw_emu> <MHz> <out> [option ...]}
F=${2:?the kernel clock in MHz, asked for explicitly}
OUT=${3:?an out folder}
shift 3
case "$T" in hw|hw_emu) ;; *) echo "REFUSED: target '$T' is neither hw nor hw_emu" >&2; exit 2;; esac
case "$F" in ''|*[!0-9]*) echo "REFUSED: '$F' is not a whole number of MHz" >&2; exit 2;; esac
[ "$F" -ge 50 ] || { echo "REFUSED: $F MHz is below 50; a clock that closes trivially says nothing" >&2; exit 2; }
[ -f BUILD_COMMIT ] || { echo "REFUSED: no BUILD_COMMIT at the tree's root: export the tree by commit" >&2; exit 2; }

refuse() { echo "REFUSED: $1" >&2; exit 2; }
whole() { case "$2" in ''|*[!0-9]*) refuse "OPTION-VALUE: $1 takes a whole number, not '$2'";; esac; }
FLOORPLAN=split; STRATEGY=; REFERENCE=; MODE=full; FROM_STEP=; WATCH=; FLOOR=; THRESHOLD=; END_AFTER=; PAST=
SYNTH_JOBS=; GIVEN=; PROFILE=s16x1
while [ $# -gt 0 ]; do
  GIVEN="$GIVEN $1"
  case "$1" in
    --floorplan|--strategy|--reference|--from-step|--mem-floor-mib|--threshold|--end-after-min|--synth-jobs|--profile)
      [ $# -ge 2 ] || refuse "OPTION-VALUE: $1 takes a value"
      case "$1" in
        --floorplan) FLOORPLAN=$2;;
        --profile) PROFILE=$2;;
        --strategy) STRATEGY=$2;;
        --reference) REFERENCE=$2;;
        --from-step) FROM_STEP=$2; [ "$MODE" = full ] || refuse "OPTION-VALUE: one of --place-only and --from-step"; MODE=from-step;;
        --mem-floor-mib) whole "$1" "$2"; FLOOR=$2;;
        --threshold) whole "$1" "$2"; THRESHOLD=$2;;
        --end-after-min) whole "$1" "$2"; END_AFTER=$2;;
        --synth-jobs) whole "$1" "$2"; SYNTH_JOBS=$2;;
      esac
      shift 2;;
    --place-only) [ "$MODE" = full ] || refuse "OPTION-VALUE: one of --place-only and --from-step"; MODE=place-only; shift;;
    --watch) WATCH=on; shift;;
    --past-refusal) PAST=yes; shift;;
    *) refuse "OPTION-UNKNOWN: '$1'";;
  esac
done
if [ -n "$GIVEN" ] && [ "$T" != hw ]; then refuse "OPTION-HW-ONLY:$GIVEN: the options are for -t hw alone"; fi
case "$FLOORPLAN" in learn|split|none) ;; *) refuse "OPTION-VALUE: --floorplan takes learn, split or none, not '$FLOORPLAN'";; esac
case "$PROFILE" in s16x1|s24x3) ;; *) refuse "OPTION-VALUE: --profile takes s16x1 or s24x3, not '$PROFILE'";; esac
case "$STRATEGY" in *,*) refuse "STRATEGY-ONE: one strategy, not the list '$STRATEGY'";; *[!A-Za-z0-9_]*) refuse "OPTION-VALUE: '$STRATEGY' is not a strategy's name";; esac
if [ -n "$REFERENCE" ]; then
  [ -f "$REFERENCE" ] || refuse "OPTION-VALUE: no reference checkpoint '$REFERENCE'"
  [ -z "$STRATEGY" ] || refuse "REFERENCE-WITH-STRATEGY: under a strategy the run may not be impl_1"
  REFERENCE="$(cd "$(dirname "$REFERENCE")" && pwd)/$(basename "$REFERENCE")"
fi
# v++ 2022.2 takes no strategy with a step of vpl.impl: "[v++ 82-3861] --vivado.impl.strategies cannot be used with
# --from_step/--to_step vpl.impl.* steps" (the box, 2026-11-28 06:16). Refused here first, before any tool runs.
if [ -n "$STRATEGY" ] && [ "$MODE" != full ]; then refuse "STRATEGY-WITH-STEP: v++ takes no --strategy with --place-only or --from-step (its 82-3861); a strategy goes in a full link"; fi
case "$FROM_STEP" in ''|vpl.impl.phys_opt_design|vpl.impl.route_design) ;; *) refuse "OPTION-VALUE: --from-step takes vpl.impl.phys_opt_design or vpl.impl.route_design, not '$FROM_STEP'";; esac
if [ -n "$WATCH" ] && [ -z "$FLOOR" ]; then refuse "WATCH-NO-FLOOR: --watch needs --mem-floor-mib, which has no default"; fi
if [ -z "$WATCH" ] && { [ -n "$FLOOR" ] || [ -n "$END_AFTER" ]; }; then refuse "OPTION-VALUE: --mem-floor-mib and --end-after-min go with --watch"; fi
if [ -n "$PAST" ] && [ -z "$WATCH" ] && [ "$MODE" != from-step ]; then refuse "OPTION-VALUE: --past-refusal goes with --watch or --from-step"; fi
if [ -n "$THRESHOLD" ] && [ "$THRESHOLD" -lt 1 ]; then refuse "OPTION-VALUE: --threshold is at least 1"; fi
if [ -n "$END_AFTER" ] && [ "$END_AFTER" -lt 1 ]; then refuse "OPTION-VALUE: --end-after-min is at least 1"; fi
if [ -n "$SYNTH_JOBS" ] && [ "$SYNTH_JOBS" -lt 1 ]; then refuse "OPTION-VALUE: --synth-jobs is at least 1"; fi
# What the implementation is made with: a --from-step run must be given the same as the placement it carries on.
IMPL_OPTS="clock=$F floorplan=$FLOORPLAN strategy=${STRATEGY:-default} reference=${REFERENCE:-none} synth_jobs=${SYNTH_JOBS:-default}"
# Round 9 (S24B): a profile but the default's is part of what the implementation is made with; the default's adds
# nothing, so that a default build's impl_options are what they were.
if [ "$PROFILE" != s16x1 ]; then IMPL_OPTS="$IMPL_OPTS profile=$PROFILE"; fi
GENERICS=
if [ "$PROFILE" != s16x1 ] && [ "$MODE" != from-step ]; then
  GENERICS=$(python3 -c 'import sys; sys.path.insert(0, "spec"); import constants as c; p = c.PROFILES.get(sys.argv[1]); p or sys.exit(3); print("SAMPLE_BITS=%d,CHANNELS=%d" % (p["sample_bits"], p["channels"]))' "$PROFILE") \
    || refuse "PROFILE-UNREAD: spec/constants.py gives no SAMPLE_BITS and CHANNELS for '$PROFILE'"
  case "$GENERICS" in SAMPLE_BITS=[0-9]*,CHANNELS=[0-9]*) ;; *) refuse "PROFILE-UNREAD: '$GENERICS' is not SAMPLE_BITS=N,CHANNELS=N";; esac
fi

mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd)
COMMIT=$(cat BUILD_COMMIT)
STARTED=$(date -Iseconds)

for vroot in /data/Xilinx /opt/Xilinx /tools/Xilinx; do
  if [ -f "$vroot/Vitis/2022.2/settings64.sh" ]; then . "$vroot/Vitis/2022.2/settings64.sh" >/dev/null 2>&1; break; fi
done
command -v v++ >/dev/null || { echo "REFUSED: Vitis 2022.2 not found" >&2; exit 2; }
PLATFORM=xilinx_u50_gen3x16_xdma_5_202210_1
export PLATFORM_REPO_PATHS=${PLATFORM_REPO_PATHS:-$HOME/platforms-root/opt/xilinx/platforms}
[ -d "$PLATFORM_REPO_PATHS/$PLATFORM" ] || { echo "REFUSED: platform $PLATFORM not under $PLATFORM_REPO_PATHS" >&2; exit 2; }
PART=xcu50-fsvh2104-2-e

# THE LEARNER'S FLOORPLAN (the lead's, round 5, 2026-11-26; docs/rtl/krnl.md, section 7): for -t hw the learner
# is placed in SLR1 by hw/floorplan_learn.tcl, which v++ sources before placement. An absolute path, so that
# nothing rests on what v++ calls its build directory. hw_emu places nothing, and gets no hook. Round 6 (BLD):
# --floorplan split hands over hw/floorplan_split.tcl in its place, and --floorplan none no hook. Round 7: the split
# is the default, the round 6 image's floorplan (docs/rtl/krnl.md, K42); the learner's alone is --floorplan learn.
HOOK=()
if [ "$T" = hw ]; then
  case "$FLOORPLAN" in
    learn)
      [ -f hw/floorplan_learn.tcl ] || { echo "REFUSED: no hw/floorplan_learn.tcl in the tree" >&2; exit 2; }
      HOOK=(--linkhook.do_first "vpl.impl.place_design,$(pwd)/hw/floorplan_learn.tcl")
      ;;
    split)
      [ -f hw/floorplan_split.tcl ] || { echo "REFUSED: no hw/floorplan_split.tcl in the tree" >&2; exit 2; }
      HOOK=(--linkhook.do_first "vpl.impl.place_design,$(pwd)/hw/floorplan_split.tcl")
      ;;
  esac
fi
EXTRA=()
if [ -n "$STRATEGY" ]; then EXTRA+=(--vivado.impl.strategies "$STRATEGY"); fi
if [ -n "$REFERENCE" ]; then EXTRA+=(--vivado.prop "run.impl_1.INCREMENTAL_CHECKPOINT=$REFERENCE"); fi
if [ -n "$SYNTH_JOBS" ]; then EXTRA+=(--vivado.synth.jobs "$SYNTH_JOBS"); fi
if [ "$MODE" = place-only ]; then EXTRA+=(--to_step vpl.impl.place_design); fi
if [ "$MODE" = from-step ]; then EXTRA+=(--from_step "$FROM_STEP"); fi

if [ "$MODE" = from-step ]; then
  PM="$OUT/undertone_$T.place.manifest.txt"
  XO="$OUT/undertone_krnl.xo"
  [ -f "$PM" ] && [ -f "$XO" ] || refuse "FROM-STEP-NOT-PLACED: no placement-only run's manifest and .xo in $OUT"
  grep -qxF "impl_options: $IMPL_OPTS" "$PM" || refuse "FROM-STEP-OPTIONS: $PM was not placed with: $IMPL_OPTS"
  grep -qxF "xo_sha256: $(sha256sum "$XO" | cut -d' ' -f1)" "$PM" || refuse "FROM-STEP-OPTIONS: $XO is not the placement's"
  [ -n "$PAST" ] || grep -qxF "judge_verdict: PASS" "$PM" || refuse "FROM-STEP-NOT-PLACED: the placement's verdict is not PASS (--past-refusal carries it on)"
  echo "== $(date '+%H:%M:%S') from $FROM_STEP, on the placement of $PM"
else
echo "== $(date '+%H:%M:%S') package (KRNL's script)"
# Round 9 (S24B): the default's packaging is given its two arguments and nothing more; another profile's, a third.
PKG=("$PART" "$OUT")
if [ -n "$GENERICS" ]; then PKG+=("$GENERICS"); fi
vivado -mode batch -nolog -nojournal -source hw/package_kernel.tcl -tclargs "${PKG[@]}" > "$OUT/package.log" 2>&1 || true
if grep -qE "^ERROR" "$OUT/package.log" || [ ! -f "$OUT/undertone_krnl.xo" ]; then
  echo "REFUSED: PACKAGE-FAILED: Vivado's packaging printed errors or wrote no undertone_krnl.xo:" >&2
  grep -E "^ERROR|^CRITICAL WARNING|^[^#]*PACKAGE-PROFILE" "$OUT/package.log" | head -20 >&2
  exit 1
fi
XO="$OUT/undertone_krnl.xo"
grep -E "^HDLPARAM" "$OUT/package.log" || true
# Round 9 (S24B): another profile's values must each be one whole HDLPARAM: line of the packaging's, before v++.
for kv in ${GENERICS//,/ }; do
  n=$(grep -cxF "HDLPARAM: ${kv%%=*} = ${kv#*=}" "$OUT/package.log" || true)
  if [ "$n" != 1 ]; then
    echo "REFUSED: PACKAGE-PROFILE: the packaging's HDLPARAM: lines carry '${kv%%=*} = ${kv#*=}' $n times, not once; $PROFILE is not packaged" >&2
    exit 1
  fi
done
fi

VPP=(v++ -l -t "$T" --platform "$PLATFORM" --config hw/link.cfg --kernel_frequency "$F" "${HOOK[@]}" "${EXTRA[@]}" \
    --save-temps --temp_dir "$OUT/_x_$T" -o "$OUT/undertone_$T.xclbin" "$XO")
echo "== $(date '+%H:%M:%S') link -t $T at $F MHz ${HOOK[*]:+with the hook ${HOOK[*]}}"
if [ -n "$GIVEN" ]; then echo "== options:$GIVEN; to v++: ${EXTRA[*]:-nothing more}"; fi
WRC=0
if [ -n "$WATCH" ]; then
  WARGS=(--out "$OUT" --temp-dir "$OUT/_x_$T" --vpp-log "$OUT/link_$T.log" --floor-mib "$FLOOR")
  if [ -n "$THRESHOLD" ]; then WARGS+=(--threshold "$THRESHOLD"); fi
  if [ -n "$END_AFTER" ]; then WARGS+=(--end-after-min "$END_AFTER"); fi
  if [ -n "$PAST" ]; then WARGS+=(--past-refusal); fi
  if [ "$MODE" = place-only ]; then WARGS+=(--judge-only); fi
  : > "$OUT/link_$T.log"   # there even if the watcher never starts v++ (an exit of 127: no python3), for LINK-FAILED's grep
  python3 hw/watch_link.py run "${WARGS[@]}" -- "${VPP[@]}" || WRC=$?
  if [ "$WRC" -ge 128 ]; then
    echo "WATCH-DIED: the watcher ended with $WRC and wrote no end; the build may go on unwatched: $(head -1 "$OUT/watch.log" 2>/dev/null)" >&2
    exit 1
  fi
else
  "${VPP[@]}" > "$OUT/link_$T.log" 2>&1 || WRC=$?
fi

MANIFEST=(python3 hw/manifest.py write --out "$OUT" --target "$T" --mhz "$F" --commit "$COMMIT" \
    --started "$STARTED" --platform "$PLATFORM" --part "$PART" --mode "$MODE" --impl-options "$IMPL_OPTS" \
    --floorplan "$FLOORPLAN" --strategy "${STRATEGY:-default}" --reference "${REFERENCE:-none}" \
    --synth-jobs "${SYNTH_JOBS:-default}" --watch "${WATCH:-off}" --floor-mib "${FLOOR:-none}" \
    --end-after-min "${END_AFTER:-none}" --past-refusal "${PAST:-no}" --threshold "${THRESHOLD:-ruled}" \
    --from-step "${FROM_STEP:-none}" --vpp-exit "$WRC" --profile "$PROFILE")
if [ "$MODE" = place-only ]; then
  echo "== $(date '+%H:%M:%S') manifest of the placement (no image)"
  "${MANIFEST[@]}" --no-image
  echo "== $(date '+%H:%M:%S') end"
  [ "$WRC" -eq 0 ] || { echo "REFUSED: PLACE-ONLY-FAILED: v++ ended with $WRC" >&2; exit 1; }
  exit 0
fi
if [ -n "$WATCH" ] && { [ "$WRC" -eq 10 ] || [ "$WRC" -eq 11 ] || [ "$WRC" -eq 12 ]; }; then
  case "$WRC" in
    10) NAME="$(sed -n 's/^judge_verdict: //p' "$OUT/judge.txt" 2>/dev/null): $(sed -n 's/^judge_detail: //p' "$OUT/judge.txt" 2>/dev/null)";;
    11) NAME="GUARD-ENDED: paused by the guard and under the floor $END_AFTER min";;
    *) NAME="WATCH-STOPPED: the watcher could not go on, and stopped the build";;
  esac
  echo "REFUSED: $NAME (the watcher's record: $OUT/watch.log)" >&2
  grep -hE '^(STOPPING|GUARD-ENDED|WATCH-GIVES-UP|WATCH-ENDED|ALL-GONE|STOP-INCOMPLETE)' "$OUT/watch.log" >&2 || true
  "${MANIFEST[@]}" --no-image
  exit 1
fi
if [ ! -f "$OUT/undertone_$T.xclbin" ]; then
  echo "REFUSED: LINK-FAILED: v++ wrote no image:" >&2
  grep -E "^ERROR" "$OUT/link_$T.log" | head -20 >&2
  exit 1
fi
if [ "$T" = hw_emu ]; then emconfigutil --platform "$PLATFORM" --od "$OUT" > "$OUT/emconfig.log" 2>&1; fi

echo "== $(date '+%H:%M:%S') manifest"
"${MANIFEST[@]}"
echo "== $(date '+%H:%M:%S') end"
