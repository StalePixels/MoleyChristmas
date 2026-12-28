#!/bin/sh
# time.sh LOG [KEYS] [MUSIC]: how long the passes of the original take, room by room, in MAME's
# 128K Spectrum. MUSIC 0 is without the AY, as on a 48K. PINESY is the emulator, MOLEY_ROMS the
# folder of its ROM sets.
: "${PINESY:?the emulator}"
here=$(cd "$(dirname "$0")" && pwd); mkdir -p "$here/../../build/test"
w=$(mktemp -d "$here/../../build/test/run.XXXXXX")
MOLEY_LOG=$1 MOLEY_KEYS=${2:-0} MOLEY_MUSIC=${3:-1} MOLEY_TAP="$here/../../original/Moley Christmas.tap" SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy \
timeout -k 5 50 "$PINESY" -- spec128 ${MOLEY_ROMS:+-rompath "$MOLEY_ROMS"} -video none -sound none -nothrottle -seconds_to_run 40 \
 -skip_gameinfo -noplugins -autoboot_script "$here/time.lua" -autoboot_delay 0 -cfg_directory "$w" -nvram_directory "$w" \
 -snapshot_directory "$w" > "$w/out" 2>&1
tail -4 "$w/out"; rm -r "$w"
