#!/bin/bash
set -euo pipefail
probe=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
final=/Applications/MoonRay/installs/openmoonray
candidate="$probe/candidate"
backup="/Applications/MoonRay/installs/openmoonray-before-veiled-$(date '+%Y%m%d-%H%M%S')"
[[ -d "$final" && -d "$candidate" && ! -e "$backup" ]]
[[ $(stat -f %d "$candidate") == $(stat -f %d "$final") ]]
grep -q 'No build-folder paths' "$probe/prefix-audit.log"
free=$(df -Pk "$final" | awk 'NR==2 {print $4}')
(( free >= 10 * 1024 * 1024 ))
if lsof -nP +D "$final" >"$probe/installed-in-use.txt" 2>/dev/null; then
    echo 'The installed MoonRay is still in use.' >&2
    exit 3
fi
if ps -axo %cpu=,command= | awk '$1>=5 && tolower($0) ~ /spektrasynthetic|painterly-ofx/ {found=1} END{exit !found}'; then
    echo 'Shared Mac is active.' >&2
    exit 4
fi
printf '%s\n' "$backup" >"$probe/backup-path"
shasum "$candidate/plugin/hd_moonray.dylib" "$candidate/lib/libmessage_impl.dylib" >"$probe/candidate-checksums"
old_moved=0
new_moved=0
rollback() {
    rc=$?
    if (( rc != 0 && old_moved )); then
        if (( new_moved )); then mv "$final" "$probe/failed-candidate"; fi
        mv "$backup" "$final"
        echo 'Restored the original installation.' >&2
    fi
}
trap rollback EXIT
trap 'exit 130' INT TERM
mv "$final" "$backup"
old_moved=1
mv "$candidate" "$final"
new_moved=1
shasum "$final/plugin/hd_moonray.dylib" "$final/lib/libmessage_impl.dylib" >"$probe/installed-checksums"
diff <(awk '{print $1}' "$probe/candidate-checksums") <(awk '{print $1}' "$probe/installed-checksums")
python3 "$probe/verify-normal.py"
printf 'Installed and verified. Backup: %s\n' "$backup"
