#!/usr/bin/env bash
# Layered CLI surface: the renamed `layered` command (pyproject [project.scripts]).
set -u
step() { echo; echo "\$ $*"; "$@"; echo "[exit $?]"; }
export PEDIT_HOME="$(dirname "$0")/out/home"
step layered --version
step layered --help
step layered doctor
step layered new "$(dirname "$0")/out/cli.json" --width 640 --height 400 --background "#0B0B0F"
step layered add "$(dirname "$0")/out/cli.json" "$(dirname "$0")/input.png"
step layered info "$(dirname "$0")/out/cli.json"
