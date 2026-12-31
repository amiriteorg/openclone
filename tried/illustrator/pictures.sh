#!/bin/bash
# Makes the pictures of the article from what the programs saved. Needs ImageMagick and cwebp.
#   tried/illustrator/pictures.sh FOLDER     ~/work/out from the VM, after "check.py pictures" there
# Nothing is corrected, only made smaller. The badge, the card and the poster on top are put next to each other here.
set -euo pipefail
FROM=$(cd "$1" && pwd)
cd "$(dirname "$0")/../../site/public/blog/illustrator"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

web() { cwebp -quiet -q "${3:-82}" -m 6 "$1" -o "$2.webp"; }
picture() { # picture NAME FILE [what else ImageMagick does to it]
  local name=$1 file=$2; shift 2
  magick "$FROM/$file" "$@" -strip "$WORK/one.png"; web "$WORK/one.png" "$name"
}

magick -size 1619x1250 xc:'#e6dcc3' \( "$FROM/sizes/badge.png" -resize 640x \) -geometry +60+60 -composite \
  \( "$FROM/sizes/card.png" -resize 640x \) -geometry +60+776 -composite \
  \( "$FROM/sizes/poster.png" -resize x1130 \) -geometry +760+60 -composite -strip "$WORK/all.png"
web "$WORK/all.png" badge 88
magick -size 1200x630 xc:'#e6dcc3' \( "$FROM/sizes/badge.png" -resize 550x \) -geometry +50+40 -composite \
  \( "$FROM/sizes/card.png" -resize 500x \) -geometry +650+153 -composite -strip PNG24:card.png  # what a link to the page shows elsewhere

magick "$FROM/../in/sketch.jpg" -resize 1200x1200 -strip "$WORK/one.png"; web "$WORK/one.png" sketch-before
magick "$FROM/../in/sketch.jpg" -resize 1200x1200 \( "$FROM/sizes/badge.png" -resize 1200x1200 \) -composite -strip "$WORK/one.png"; web "$WORK/one.png" sketch-after
picture points-trace pictures/points-trace.png -resize 1200x
picture points-badge pictures/points-badge.png -resize 1200x
picture pattern-before pictures/pattern-before.png -resize 1400x -gravity center -crop 1400x880+0+0 +repage
picture pattern-after pictures/pattern-after.png -resize 1400x -gravity center -crop 1400x880+0+0 +repage
picture inkscape shots/poster.jpg
picture words-as-text shots/words-fell-off.jpg -crop 916x840+670+115 +repage
picture words-as-shapes shots/scribus.jpg -crop 916x840+670+115 +repage
magick \( "$FROM/pictures/plate-dark.png" "$FROM/pictures/plate-mint.png" +append \) \( "$FROM/pictures/plate-red.png" "$FROM/pictures/plate-all.png" +append \) -append -resize 1400x -strip "$WORK/one.png"
web "$WORK/one.png" plates
picture first pictures/first.png -resize 660x -background '#e6dcc3' -gravity center -extent 1400x740
cp "$FROM/print.pdf" "$FROM/sizes/poster.pdf" .  # for people who want to look inside
cp "$FROM/badge-shapes.svg" badge.svg        # looks the same everywhere, because its letters are shapes
cp "$FROM/badge.svg" badge-to-edit.svg       # with words that can be typed again. Browsers show it without them
ls -l
