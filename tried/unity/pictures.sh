#!/bin/bash
# Makes the pictures and the films of the page from what the program saved. Needs ImageMagick, cwebp and img2webp.
#   tried/unity/pictures.sh godot FOLDER        what came out of a program: ~/work/out in its VM
# Nothing is corrected, only cut out, cut shorter and made smaller. The pictures are in sRGB already, the colours of the web.
set -euo pipefail
WHO=$1 FROM=$(cd "$2" && pwd)
mkdir -p "$(dirname "$0")/../../site/public/unity"; cd "$(dirname "$0")/../../site/public/unity"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

web() { # web FILE NAME [part of the picture, as ImageMagick writes it]
  [ -f "$FROM/$1" ] || { echo "$WHO has no $1"; return; }
  magick "$FROM/$1" ${3:+-crop "$3" +repage} -resize '1500x1500>' -strip "$WORK/one.png"
  cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o "$2.webp"
}
picture() { web "$2" "$1-$WHO" "${3:-}"; }           # picture NAME FILE [part]
number() { printf 'all%08d.png' "$1"; }              # the names that Godot gives to the pictures of a film
film() { # film NAME FOLDER STILL QUALITY SIZE EACH FROM-TO …: these parts of a film, again and again. EACH 2 takes every second picture, so there are 12 in a second
  # And one picture for people who don't want things to move. Where the camera stands still (STILL_CAMERA=1), only what changed is saved, and a whole picture now and then
  local name=$1 folder=$2 still=$3 quality=$4 size=$5 each=$6 part n shown=0 keys="-kmin 0 -kmax 1"; shift 6
  [ -d "$FROM/$folder" ] || { echo "$WHO has no $folder"; return; }
  [ -z "${STILL_CAMERA:-}" ] || keys="-kmin 15 -kmax 20"
  mkdir "$WORK/$name"
  for part in "$@"; do for ((n = ${part%-*}; n <= ${part#*-}; n += each)); do
    printf '%s %s\n' "$FROM/$folder/$(number "$n")" "$WORK/$name/$(printf %04d "$shown").png"; shown=$((shown + 1))
  done; done | xargs -P 8 -L 1 sh -c 'magick "$1" -resize '"$size"' "$2"' _
  [ -z "${ROUND:-}" ] || round "$name" "$folder" "$size" "$each" "$ROUND" "${1#*-}"
  img2webp -loop 0 $keys -lossy -q "$quality" -m 6 -d $((1000 * each / 24)) "$WORK/$name"/*.png -o "$name-$WHO.webp" 2> "$WORK/said" || { cat "$WORK/said"; exit 1; }
  web "$folder/$(number "$still")" "$name-$WHO-still"
}
round() { # rain and flames don't come back to where they were. So the first pictures are mixed with the ones that come after the last, a little less each time
  local n after; for ((n = 0; n < $5; n++)); do
    after=$FROM/$2/$(number $(($6 + (n + 1) * $4)))
    magick "$WORK/$1/$(printf %04d "$n").png" \( "$after" -resize "$3" \) -define compose:args=$((100 - 100 * (n + 1) / ($5 + 1))) -compose blend -composite "$WORK/$1/$(printf %04d "$n").png"
  done
}

three() { # three NAME FOLDER NUMBER … : the same upright part of three pictures, side by side
  local name=$1 folder=$2 n parts=(); shift 2
  for n in "$@"; do parts+=("$FROM/$folder/$(number "$n")"); done
  magick "${parts[@]}" -crop "$PART" +repage +append -strip "$WORK/one.png"
  cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o "$name-$WHO.webp"
}

film robot-result robot 0 48 840x560 1 0-95
picture robot-near "robot/$(number 0)" 760x507+330+130
picture robot-window shots/robot.jpg

film moves-result moves 80 56 720x480 2 0-150
PART=480x960+506+0 three moves-near moves 4 46 84
picture moves-window shots/moves.jpg

STILL_CAMERA=1 film land-result land 128 82 900x600 2 0-168
picture land-search shots/land-search.jpg

film steer-result steer 130 42 720x480 2 90-232
picture steer-near "steer/$(number 180)"
picture steer-window shots/steer.jpg

STILL_CAMERA=1 film chase-result chase 112 78 900x600 2 0-320
picture chase-near "chase-eye/$(number 84)"
picture chase-window shots/chase.jpg

STILL_CAMERA=1 film bridge-result bridge 120 74 900x600 2 24-300
picture bridge-near "bridge/$(number 120)" 760x507+370+260
picture bridge-window shots/bridge.jpg

ROUND=8 film weather-result weather 60 56 840x560 2 8-112
picture weather-near "weather/$(number 60)" 900x600+330+250
picture weather-window shots/weather.jpg

picture light-result "light/$(number 39)"
picture light-before "light-before/$(number 39)"
picture light-window shots/light.jpg

STILL_CAMERA=1 film rules-result rules 150 74 900x600 2 0-190
picture rules-near "rules/$(number 150)" 840x560+560+140
picture rules-window shots/rules.jpg

# The whole game takes 55 seconds, so these are pieces of it
film game-result game 460 45 720x480 2 1-12 148-168 302-322 448-470 642-654 762-780 1204-1234 1236-1262
# After the last job we played the finished program and the finished web page by hand, in the same VM. web.png is a picture of the browser from then
picture game-web web.png 1410x940+45+0
picture game-window shots/game.jpg
