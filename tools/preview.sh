#!/usr/bin/env bash
# Pictures of every page, from a throwaway profile with a pretend save and pretend pictures.
# Usage: tools/preview.sh [output-folder] [WxH]
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="$(realpath -m "${1:-$root/dist/preview}")"
size="${2:-2560x720}"
underdeck="${UNDERDECK_BIN:-$HOME/.local/lib/underdeck/current/bin/underdeck}"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
export XDG_DATA_HOME="$work/data" XDG_CONFIG_HOME="$work/config"
state="$XDG_DATA_HOME/underdeck"
plugin="$state/plugins/valley"
mkdir -p "$out" "$plugin" "$state/plugin-settings" "$state/valley/wiki" "$work/save" "$work/shots" "$XDG_CONFIG_HOME/underdeck"
cp -r "$root"/valley/. "$plugin/"
[[ -z "${WIKI_SEED:-}" ]] || cp "$WIKI_SEED"/*.json "$state/valley/wiki/"
echo "pretend" >"$work/save/profile.json"
for colour in '#3b2a6b-#ffcf6e' '#14506b-#8fe3a8' '#6b2a4a-#ffb0c0' '#2a4a2a-#e8f0a0'; do
  magick -size 1600x900 "gradient:${colour%-*}-${colour#*-}" "$work/shots/pretend-${colour:1:6}.png"
done
printf '[General]\nenabled=valley\n' >"$state/plugins.conf"
for shown in home today critters photos backups wiki viewer:photos background:home; do
  name="${shown%:*}" page="${shown#*:}"
  printf '{"savefolder":"%s","backupfolder":"%s","shotfolder":"%s"}' "$work/save" "$work/backups" "$work/shots" \
    >"$state/plugin-settings/valley.json"
  # Two extra pictures: one of hers opened large, and one lying behind the pages.
  cp "$root/valley/Photos.qml" "$plugin/Photos.qml"
  [[ $name != viewer ]] || sed -i 's/property int open: -1/property int open: 1/' "$plugin/Photos.qml"
  [[ $name != background ]] || sed -i "s|}\$|,\"background\":\"file://$work/shots/pretend-3b2a6b.png\"}|" \
    "$state/plugin-settings/valley.json"
  echo '{"villagers":["Elsa","Goofy","Mickey Mouse","Moana","Remy"]}' >"$state/valley/today.json"
  # The copy's backend takes the screen and turns to the page wanted.
  cp "$root/valley/backend.py" "$plugin/backend.py"
  sed -i "s/^plugin.run()\$/threading.Timer(0.3, lambda: (plugin.game(True), plugin.page('$page'), jobs.put((do_backup, None)), lookups.put(('open', 'Ratatouille')))).start()\nplugin.run()/" "$plugin/backend.py"
  QT_QPA_PLATFORM=offscreen timeout 40 "$underdeck" --preview "$size" --grab "$out/$name-$size.png" >"$out/$name-$size.log" 2>&1 || echo "failed: $name"
  grep -iE 'qml|error|traceback' "$out/$name-$size.log" | head -8 || true
done
