#!/usr/bin/env bash
set -Eeuo pipefail

if command -v wemeet-wayland-repair-setup >/dev/null; then
    wemeet-wayland-repair-setup --restore || true
fi

data_home=${XDG_DATA_HOME:-"$HOME/.local/share"}
rm -rf -- "$data_home/wemeet-wayland-repair"

if pacman -Q wemeet-wayland-repair >/dev/null 2>&1; then
    paru -Rns wemeet-wayland-repair
fi

printf 'Removed the user patch and restored the previous portal configuration.\n'
