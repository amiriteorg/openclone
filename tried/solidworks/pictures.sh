#!/bin/bash
# Makes the pictures of the article from what the programs saved. Needs ImageMagick, cwebp, webpmux and pdftoppm.
#   tried/solidworks/pictures.sh FOLDER     ~/work/out from the VM, after the steps, "first", "headless" and "check.py cuts" there
# Nothing is corrected, only cut out and made smaller.
set -euo pipefail
FROM=$(cd "$1" && pwd)
mkdir -p "$(dirname "$0")/../../site/public/blog/solidworks"; cd "$(dirname "$0")/../../site/public/blog/solidworks"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

picture() { # picture NAME FILE [what else ImageMagick does to it]
  local name=$1 file=$2; shift 2
  magick "$FROM/$file" "$@" -strip "$WORK/one.png"; cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o "$name.webp"
}
moving() { # moving NAME MILLISECONDS QUALITY FILE…: one picture after the other, and then from the start again. Each is a whole picture: with only the
  # differences, which is what img2webp keeps, the brass got square spots
  local name=$1 each=$2 quality=$3 file n=0 all=(); shift 3
  for file; do n=$((n + 1)); cwebp -quiet -q "$quality" -m 6 "$file" -o "$WORK/$name-$n.webp"; all+=(-frame "$WORK/$name-$n.webp" "+$each+0+0+0-b"); done
  webpmux "${all[@]}" -loop 0 -o "$name.webp" 2> /dev/null
}

mkdir "$WORK/turn"
magick mogrify -path "$WORK/turn" -strip "$FROM/turn/0*.png"
moving engine 42 88 "$WORK"/turn/0*.png             # 72 pictures in three seconds
picture engine-still still/0014.png -resize 1000x750

picture clash-before pictures/clash-before.png -resize 1400x
picture clash-after pictures/clash-after.png -resize 1400x
picture numbers shots/crank-10.jpg
picture bent shots/strength.jpg -crop 1330x770+270+165 +repage
mkdir "$WORK/mill"
for n in $(seq -w 1 104); do magick "$FROM/shots/cut-$n.jpg" -crop 948x670+456+125 +repage -strip "$WORK/mill/$n.png"; done
moving milling 90 70 "$WORK"/mill/*.png
picture milling-still shots/cut-060.jpg -crop 948x670+456+125 +repage
picture head-preview shots/head-there.jpg -crop 560x620+540+250 +repage
picture head-ok shots/head-gone.jpg -crop 560x620+540+250 +repage
picture first shots/first-2.jpg
pdftoppm -r 150 -png -singlefile "$FROM/frame.pdf" "$WORK/sheet"; magick "$WORK/sheet.png" -resize 1400x -strip "$WORK/one.png"; cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o sheet.webp
# What a link to the page shows elsewhere: the engine, and next to it the drawing of its frame
magick -size 1200x630 xc:white \( "$FROM/still/0014.png" -resize 900x -crop 800x630+30+30 +repage \) -geometry +0+0 -composite \
  \( "$WORK/sheet.png" -crop 640x745+555+145 +repage -resize 380x \) -geometry +810+92 -composite -strip PNG24:card.png
cp "$FROM/frame.pdf" .                                 # for people who want to look inside
cp "$FROM/right.FCStd" engine.FCStd
ls -l
