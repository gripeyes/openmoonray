#!/bin/bash
# Build the configured snapshot. Yield to active SpektraSynthetic work.
set -eu

MOONRAY_WORK_ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
HOUDINI_INSTALL_DIR=/Applications/Houdini/Houdini22.0.508
ISPC=/Applications/MoonRay/installs/bin/ispc
export MOONRAY_WORK_ROOT HOUDINI_INSTALL_DIR ISPC

build_dir="$MOONRAY_WORK_ROOT/obj"
log="$MOONRAY_WORK_ROOT/build.log"
min_free_gib=${MIN_FREE_GIB:-10}
min_free_kib=$((min_free_gib * 1024 * 1024))
check_interval=5
quiet_interval=30

require_disk() {
    local disk free_kib
    disk=$(df -Pk "$MOONRAY_WORK_ROOT") || return 3
    free_kib=$(awk 'NR == 2 { print $4 }' <<< "$disk")
    if [[ ! "$free_kib" =~ ^[0-9]+$ ]] || (( free_kib < min_free_kib )); then
        printf 'Build stopped. At least %s GiB of free disk space is required.\n' "$min_free_gib" >&2
        return 3
    fi
}

busy() {
    if [[ -n "${BUSY_FILE:-}" && -e "$BUSY_FILE" ]]; then
        return 0
    fi

    local processes
    processes=$(LC_ALL=C ps -axo pid=,ppid=,%cpu=,command=) || return 0
    awk '
        {
            parent[$1] = $2
            cpu[$1] = $3
            if (tolower($0) ~ /spektrasynthetic|painterly-ofx|moonray-dev\/batch/)
                watched[$1] = 1
        }
        END {
            for (pid in cpu) {
                if (cpu[pid] < 5)
                    continue
                for (p = pid; p in parent && p > 1; p = parent[p]) {
                    if (p in watched)
                        exit 0
                }
            }
            exit 1
        }
    ' <<< "$processes"
}

stop_build() {
    kill -TERM -- "-$build_pid" 2>/dev/null || true
    kill -CONT -- "-$build_pid" 2>/dev/null || true
    wait "$build_pid" 2>/dev/null || true
}

for target in "$@"; do
    if [[ "$target" == -* ]]; then
        printf 'Pass Makefile target names only.\n' >&2
        exit 2
    fi
done

require_disk
if [[ ! -f "$build_dir/Makefile" ]]; then
    printf 'Configure the Makefile build before running build.sh.\n' >&2
    exit 2
fi
SDKROOT=$(xcrun --show-sdk-path)
export SDKROOT

quiet_since=$((SECONDS - quiet_interval))
while true; do
    require_disk
    if busy; then
        if (( SECONDS - quiet_since >= quiet_interval )); then
            printf '%s Waiting for SpektraSynthetic activity to subside.\n' "$(date +%T)"
        fi
        quiet_since=$SECONDS
    elif (( SECONDS - quiet_since >= quiet_interval )); then
        break
    fi
    sleep "$check_interval"
done

printf '\n[%s] Starting Makefile build with three jobs\n' "$(date '+%Y-%m-%d %H:%M:%S')" >> "$log"
set -m
MAKEFLAGS= MFLAGS= GNUMAKEFLAGS= nice -n 10 make -C "$build_dir" -k -j3 "$@" >> "$log" 2>&1 &
build_pid=$!
trap 'stop_build; exit 130' INT TERM HUP

paused=0
while kill -0 "$build_pid" 2>/dev/null; do
    if ! require_disk; then
        stop_build
        exit 3
    fi

    if busy; then
        quiet_since=$SECONDS
        if (( ! paused )) && kill -STOP -- "-$build_pid" 2>/dev/null; then
            paused=1
            printf '%s Build paused for SpektraSynthetic activity.\n' "$(date +%T)"
        fi
    elif (( paused && SECONDS - quiet_since >= quiet_interval )); then
        if kill -CONT -- "-$build_pid" 2>/dev/null; then
            paused=0
            printf '%s Build resumed.\n' "$(date +%T)"
        fi
    fi
    sleep "$check_interval"
done

status=0
wait "$build_pid" || status=$?
trap - INT TERM HUP
require_disk
printf 'Makefile build exited with status %d. See %s\n' "$status" "$log"
if (( status != 0 )); then
    tail -25 "$log"
fi
exit "$status"
