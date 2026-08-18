#!/usr/bin/env bash
set -Eeuo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"

if ! command -v paru >/dev/null; then
    printf 'error: paru is required\n' >&2
    exit 1
fi

printf 'Building and installing wemeet-wayland-repair with paru...\n'
paru -Bi --needed .

printf '\nConfiguring the user portal route...\n'
wemeet-wayland-repair-setup

printf '\nDone. Launch “腾讯会议（Wayland 修复）” from the application menu.\n'
