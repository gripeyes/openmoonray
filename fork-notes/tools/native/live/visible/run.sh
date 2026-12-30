#!/bin/bash
# WORK=/path/to/scratch run.sh <direct|arras> <mode> <staged-prefix> <project.hiplc>
set -eo pipefail

fail() { printf '%s\n' "$*" >&2; exit 1; }

[[ $# -eq 4 ]] || fail 'Usage: WORK=/path/to/scratch run.sh <direct|arras> <metal|scalar|vectorized|xpu> <staged-prefix> <project.hiplc>'
surface=$1
mode=$2
case "$surface" in direct|arras) ;; *) fail "Unknown renderer: $surface" ;; esac
case "$mode" in metal|scalar|vectorized|xpu) ;; *) fail "Unknown execution mode: $mode" ;; esac
: "${WORK:?set WORK to a scratch directory}"
[[ -n "$3" && -n "$4" ]] || fail 'Supply a staged prefix and project'
install=$(cd "$3" && pwd -P)
project_dir=$(cd "$(dirname "$4")" && pwd -P)
project="$project_dir/$(basename "$4")"
[[ "$project" = *.hiplc && -f "$project" && -r "$project" ]] || fail "Cannot read an Indie project at $project"
[[ -d "$project_dir/asset" ]] || fail "Missing project assets at $project_dir/asset"
[[ -r "$install/scripts/macOS/setupHoudini.sh" ]] || fail "Missing Houdini setup in $install"

here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
export INST="$install"
if [[ -n "${HOUDINI_INSTALL_DIR:-}" ]]; then
    HOUDINI_INSTALL_DIR=$(cd "$HOUDINI_INSTALL_DIR" && pwd -P)
    export HOUDINI_INSTALL_DIR
fi
export MIN_FREE_GIB=${MIN_FREE_GIB:-2}
source "$here/../../env.sh"
WORK=$(cd "$WORK" && pwd -P)
free_or_stop

apps=("$HOUDINI_INSTALL_DIR"/Houdini\ Indie\ *.app/Contents/MacOS/hindie)
[[ ${#apps[@]} -eq 1 && -x "${apps[0]}" ]] || fail "Expected one Houdini Indie app in $HOUDINI_INSTALL_DIR"
app=${apps[0]}
export VIS52_MAX=${VIS52_MAX:-330}
[[ "$VIS52_MAX" =~ ^[1-9][0-9]{0,5}$ ]] || fail 'VIS52_MAX must be an integer from 1 to 999999 seconds'
VIS52_RUN=$(mktemp -d "$WORK/$surface-$mode.XXXXXX")
export VIS52_RUN
export VIS52_DRIVER="$VIS52_RUN/hpath/python3.13libs"
mkdir -p "$VIS52_DRIVER" "$VIS52_RUN/prefs/houdini22.0" "$VIS52_RUN/tmp"
if [[ -d "$WORK/Icons" ]]; then
    mkdir -p "$VIS52_RUN/prefs/houdini22.0/config"
    cp -R "$WORK/Icons" "$VIS52_RUN/prefs/houdini22.0/config/"
fi
cp "$project" "$VIS52_RUN/veiled.hiplc"
# Houdini only reads the source assets through this link. Save scene edits in scratch.
ln -s "$project_dir/asset" "$VIS52_RUN/asset"
cp "$here/uiready.py" "$here/visible_test.py" "$here/edit_lop.py" "$VIS52_DRIVER/"

export VIS52_SURFACE="$surface" VIS52_EXEC="$mode"
export VIS52_TEXTURE="$VIS52_RUN/texture.tx"
oiiotool --threads 1 --pattern checker:width=32:height=32:color1=1,0,0.8:color2=0.1,0,0.2 128x128 3 -otex "$VIS52_TEXTURE"
export MOONRAY_NATIVE_PROFILE=1
export HOUDINI_MAXTHREADS=4 OIDN_NUM_THREADS=4 HDMOONRAY_INFO=1
export HDM_LOG_FILE="$VIS52_RUN/hydra.log"
export TMPDIR="$VIS52_RUN/tmp"
# Set the isolated preferences before setup's optional Houdini OCIO probe.
unset DYLD_LIBRARY_PATH DYLD_FALLBACK_LIBRARY_PATH HOUDINI_PATH PXR_PLUGINPATH_NAME PXR_PLUGIN_PATH PYTHONPATH
export HOUDINI_USER_PREF_DIR="$VIS52_RUN/prefs/houdini__HVER__"
export MOONRAY_INSTALL_DIR="$INST"
cd "$VIS52_RUN"
printf '%s\n' "$VIS52_RUN"
source "$INST/scripts/macOS/setupHoudini.sh" >setup.log 2>&1 || fail "Houdini setup failed. See $VIS52_RUN/setup.log"
export HDMOONRAY_EXEC_MODE="$mode" HDMOONRAY_THREADS=4 HDMOONRAY_LOCAL_RESERVED_CORES=4
export HOUDINI_PATH="$VIS52_RUN/hpath:$HOUDINI_PATH"

status=0
limit "$((VIS52_MAX + 45))" "$app" -foreground >console.log 2>&1 || status=$?
printf 'EXIT %s\n' "$status" | tee exit.txt
if [[ -r result.tsv ]]; then tail -40 result.tsv; fi

# A renderer can exit successfully after fallback or an incomplete edit cycle.
logs=(/dev/null)
for log in console.log hydra.log; do
    if [[ -r "$log" && -s "$log" ]]; then
        logs+=("$log")
    else
        printf 'Missing or empty renderer log %s\n' "$log"
        status=1
    fi
done
if ! awk -v mode="$mode" '
    {
        line = tolower($0)
        if (line ~ /segmentation fault|fatal error|abort trap/) fatal = 1
        if (line ~ /native metal (cannot draw|stopped)|error.*native metal:|falling back to cpu/) fallback = 1
        if (mode == "scalar" && index(line, "executing a scalar render since execution mode was set to scalar.")) explicitMode = 1
        if (mode == "vectorized" && index(line, "executing a vectorized render since execution mode was set to vector.")) explicitMode = 1
        if (mode == "xpu" && index(line, "executing an xpu render since execution mode was set to xpu.")) explicitMode = 1
        if (line ~ /native metal pass complete:/) pass = 1
        if (line ~ /native metal finished in/) frame = 1
    }
    END {
        if (fatal) print "FATAL RENDERER OR APPLICATION ERROR"
        if (mode == "metal") {
            if (fallback) print "METAL FALLBACK OR ERROR"
            print "NATIVE METAL IPR PASS " (pass ? "LOGGED" : "UNVERIFIED")
            print "NATIVE METAL FULL FRAME " (frame ? "LOGGED" : "UNVERIFIED")
        }
        if (mode != "metal" && !explicitMode) print "EXPLICIT EXECUTION MODE UNVERIFIED"
        if (mode == "xpu" && fallback) print "XPU FALLBACK"
        exit (fatal || (mode == "metal" ? (fallback || !frame) : (!explicitMode || (mode == "xpu" && fallback))))
    }
' "${logs[@]}"; then
    printf '%s\n' 'Renderer logs failed postflight. See console.log and hydra.log.'
    status=1
fi

if ! awk -F '\t' -v surface="$surface" '
    $2 == "FAIL" || $2 == "BLOCKED" { failed = 1 }
    $2 == "BEGIN" { pending[$3]++ }
    $2 == "PASS" {
        if (pending[$3] > 0) pending[$3]--
        passed[$3] = 1
    }
    $2 == "FINISHED" { finished++ }
    END {
        for (check in pending) {
            if (pending[check]) {
                print "INCOMPLETE EDIT " check
                failed = 1
            }
        }
        if (finished != 1 || $2 != "FINISHED" || $3 != "quit" ||
            !passed["visible-baseline"] || !passed["delegate_switch_back"]) failed = 1
        if (surface == "arras" && (!passed["arras-worker"] || !passed["arras_worker_shutdown"])) failed = 1
        exit failed
    }
' result.tsv; then
    printf '%s\n' 'Visible checks failed or the cycle was interrupted. See result.tsv.'
    status=1
fi

if [[ "$surface" = arras ]]; then
    workers_failed=0
    if [[ -s workers.txt && -r workers.txt ]]; then
        while IFS= read -r pid || [[ -n "$pid" ]]; do
            if [[ ! "$pid" =~ ^[1-9][0-9]*$ ]]; then
                workers_failed=1
                continue
            fi
            ps_status=0
            command_name=$(ps -p "$pid" -o comm= 2>&1) || ps_status=$?
            # macOS ps returns 1 with no output when a PID has exited.
            if [[ "$ps_status" != 0 && ( "$ps_status" != 1 || -n "$command_name" ) ]]; then
                printf 'ARRAS WORKER STATUS UNVERIFIED %s\n' "$pid"
                workers_failed=1
                continue
            fi
            if [[ "${command_name##*/}" = execComp ]]; then
                printf 'ARRAS WORKER STILL RUNNING %s\n' "$pid"
                workers_failed=1
            fi
        done <workers.txt
    else
        printf '%s\n' 'ARRAS WORKER SHUTDOWN UNVERIFIED'
        workers_failed=1
    fi
    if [[ "$workers_failed" = 0 ]]; then
        printf '%s\n' 'ARRAS WORKERS EXITED'
    else
        status=1
    fi
fi
printf 'POSTFLIGHT %s\n' "$status" | tee -a exit.txt
exit "$status"
