#!/usr/bin/env bash
# Puts the plugin where Underdeck looks for it, for your user. Run it again to update.
# Usage: ./install.sh [uninstall]
set -euo pipefail
cd "$(dirname "$0")"
target="${XDG_DATA_HOME:-$HOME/.local/share}/underdeck/plugins/valley"
if [[ ${1-} == uninstall ]]; then
    rm -rf "$target"
    echo "Removed $target (your backups and pictures are left where they are)"
    exit 0
fi
rm -rf "$target"
mkdir -p "$target"
cp -r valley/. "$target/"
find "$target" -name __pycache__ -prune -exec rm -rf {} +
echo "Installed in $target"
echo "Restart Underdeck, then turn Valley Companion on under Customise, Plugins."
