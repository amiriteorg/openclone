#!/bin/bash
# Makes the pictures of the article from what the programs saved. Needs ImageMagick, cwebp, img2webp and pdftoppm.
#   tried/solidworks/pictures.sh FOLDER     ~/work/out from the VM, after "check.py cuts" there
# Nothing is corrected, only cut out and made smaller.
set -euo pipefail
FROM=$(cd "$1" && pwd)
mkdir -p "$(dirname "$0")/../../site/public/blog/solidworks"; cd "$(dirname "$0")/../../site/public/blog/solidworks"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

picture() { # picture NAME FILE [what else ImageMagick does to it]
  local name=$1 file=$2; shift 2
  magick "$FROM/$file" "$@" -strip "$WORK/one.png"; cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o "$name.webp"
}
moving() { # moving NAME MILLISECONDS QUALITY FILE…: one picture after the other, and then from the start again
  local name=$1 each=$2 quality=$3; shift 3
  img2webp -loop 0 -lossy -q "$quality" -m 6 -d "$each" "$@" -o "$name.webp" >/dev/null
}

mkdir "$WORK/turn" "$WORK/cut"
magick mogrify -path "$WORK/turn" -strip "$FROM/turn/0*.png"
moving engine 42 74 "$WORK"/turn/0*.png             # 72 pictures in three seconds
picture engine-still still/0014.png -resize 1000x750
magick "$FROM/still/0014.png" -resize 1200x -gravity center -crop 1200x630+0+20 +repage -strip PNG24:card.png     # what a link to the page shows elsewhere

picture clash-before pictures/clash-before.png -resize 1400x
picture clash-after pictures/clash-after.png -resize 1400x
picture numbers shots/crank-10.jpg
picture bent shots/strength.jpg -crop 1330x800+270+165 +repage
pdftoppm -r 150 -png -singlefile "$FROM/frame.pdf" "$WORK/sheet"; magick "$WORK/sheet.png" -resize 1400x -strip "$WORK/one.png"; cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o sheet.webp
cp "$FROM/frame.pdf" "$FROM/right.nc" .                # for people who want to look inside
ls -l
