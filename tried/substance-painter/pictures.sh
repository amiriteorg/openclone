#!/bin/bash
# Makes the pictures of the page from what the programs saved. Needs ImageMagick and cwebp.
#   tried/substance-painter/pictures.sh before FOLDER        the robot before any program had it, as look.py shows it
#   tried/substance-painter/pictures.sh texturecraft FOLDER  what came out of a program: ~/work/out in its VM
# look.py took the same picture of every robot, in Blender. Here they are only made smaller, or cut at the same place.
set -euo pipefail
WHO=$1 FROM=$(cd "$2" && pwd)
mkdir -p "$(dirname "$0")/../../site/public/substance-painter"
cd "$(dirname "$0")/../../site/public/substance-painter"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

picture() { # picture NAME FILE [part of the picture, as ImageMagick writes it]
  [ -f "$FROM/$2" ] || { echo "$WHO has no $2"; return; }
  magick "$FROM/$2" ${3:+-crop "$3" +repage} -resize '1400x1400>' -strip "$WORK/one.png"
  cwebp -quiet -q 82 -m 6 "$WORK/one.png" -o "$1-$WHO.webp"
}

if [ "$WHO" = before ]; then
  picture open-result open.png
  picture bake-result bake.png
  picture mend-result mend.png
  exit
fi
SIGN=sign.png; [ ! -f "$FROM/sign-whole.png" ] || SIGN=sign-whole.png # the near picture cuts the belly off
ROBOT=shots/export-robot.jpg; [ -f "$FROM/$ROBOT" ] || ROBOT=shots/export-view-4096.jpg # the robot as the program showed it
picture open-window shots/open.jpg
picture open-bare shots/open-bare.jpg
picture bake-result bake.png
picture material-result material.png
picture wear-result wear.png
picture wear-more wear-more.png
picture wear-near wear.png 720x480+370+280
picture paint-result paint.png
picture paint-stroke shots/paint-pressure.jpg
picture paint-seam shots/paint-seam.jpg
picture sign-result $SIGN
picture sign-near $SIGN 420x280+490+580
picture line-result line.png
picture mend-result mend.png
picture mend-opened shots/mend-opened.jpg
picture later-result later-4096.png
picture export-result export.png
picture export-window $ROBOT
for job in bake material wear paint sign line mend later; do picture $job-window shots/$job.jpg; done
