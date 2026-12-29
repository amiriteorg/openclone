#!/bin/bash
# Makes the pictures and the films of the page from what the program saved. Needs ImageMagick, cwebp and img2webp.
#   tried/maya/pictures.sh blender FOLDER        what came out of a program: ~/work/out in its VM
# Nothing is corrected, only cut out and made smaller. The pictures are in sRGB already, the colours of the web.
set -euo pipefail
WHO=$1 FROM=$(cd "$2" && pwd)
mkdir -p "$(dirname "$0")/../../site/public/maya"; cd "$(dirname "$0")/../../site/public/maya"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

web() { # web FILE NAME [part of the picture, as ImageMagick writes it]
  [ -f "$FROM/$1" ] || { echo "$WHO has no $1"; return; }
  magick "$FROM/$1" ${3:+-crop "$3" +repage} -resize '1500x1500>' -strip "$WORK/one.png"
  cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o "$2.webp"
}
picture() { web "$2" "$1-$WHO" "${3:-}"; }           # picture NAME FILE [part]
film() { # film NAME FOLDER STILL QUALITY: 24 pictures a second, again and again. And one picture for people who don't want things to move
  # Every picture is saved whole. Saving only what changed made squares in the smoke
  [ -d "$FROM/$2" ] || { echo "$WHO has no $2"; return; }
  img2webp -loop 0 -kmin 0 -kmax 1 -lossy -q "$4" -m 6 -d 42 "$FROM/$2"/0*.png -o "$1-$WHO.webp" 2> "$WORK/said" || { cat "$WORK/said"; exit 1; }
  web "$3" "$1-$WHO-still"
}

picture build-result build/0001.png
picture build-sharper build-sharper/0001.png
picture sculpt-result sculpt/0001.png
picture sculpt-clay sculpt-clay/0001.png
film cloth-result cloth cloth-still/0400.png 48
picture cloth-end cloth-still/0400.png
film water-result water water-still/0170.png 55
picture water-end water-still/0170.png
film fire-result fire fire-still/0100.png 82
picture fire-out fire-out/0100.png
picture fur-result fur/0001.png
picture fur-near fur-near/0001.png
film walk-result walk walk-still/0009.png 88
picture walk-near walk-still/0009.png
picture plants-result plants/0001.png
picture plants-above plants-above/0001.png
picture plants-moved plants-moved/0001.png
film fall-result fall fall-hit/0016.png 68
picture fall-end fall-still/0500.png
picture picture-result picture/0100.png
picture picture-near picture/0100.png 1200x800+120+380
picture picture-glass picture/0100.png 1200x800+1250+1000
for job in build sculpt cloth water fire fur walk plants fall picture; do picture $job-window shots/$job.jpg; done
