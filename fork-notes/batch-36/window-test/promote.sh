#!/bin/bash
# replaces the main install with ./candidate; puts the old one back if the check afterwards fails
set -euo pipefail
q=$(cd "$(dirname "$0")" && pwd -P); final=/Applications/MoonRay/installs/openmoonray
backup=/Applications/MoonRay/installs/openmoonray-before-live-$(date +%Y%m%d-%H%M%S)
[[ -d $final && -d $q/candidate && ! -e $backup && $(stat -f %d "$q/candidate") == $(stat -f %d "$final") ]]
python3 "$q/audit-prefix.py" "$q/candidate" "$HOME/coding/moonray-build" | tee "$q/audit.log"
if pgrep -x houdinifx execComp hython husk >/dev/null || [[ -n $(lsof -nP +D "$final" 2>/dev/null) ]]; then echo 'MoonRay or Houdini in use'; exit 3; fi
moved=0; new=0
rollback(){ rc=$?; if ((rc && moved)); then ((new)) && mv "$final" "$q/failed-candidate"; mv "$backup" "$final"; echo 'FAILED, old install is back'; fi; }
trap rollback EXIT; trap 'exit 130' INT TERM
want=$(shasum <"$q/candidate/plugin/hd_moonray.dylib")
mv "$final" "$backup"; moved=1; mv "$q/candidate" "$final"; new=1
[[ $(shasum <"$final/plugin/hd_moonray.dylib") == "$want" ]]
python3 "$q/verify-normal.py"; cat "$q/normal-houdini.log"
echo "$backup" >"$q/backup-path"; echo "INSTALLED, backup: $backup"
