#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
mkdir -p baumwerk/entwurf
config="$PWD/.baumwerk/color/config.ocio"
options=()
if [[ -f "$config" ]]; then options+=("--env=OCIO=$config"); fi
blender_batch() {
 flatpak run --filesystem="$PWD" "${options[@]}" org.blender.Blender -b --factory-startup --python-exit-code 1 -P "$1" -- "${@:2}"
}
blender_batch baumwerk/bauen.py "$@"
blender_batch baumwerk/pruefen.py "$@"
