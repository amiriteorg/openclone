#!/bin/bash
# Makes the pictures of the page from what the programs saved. Needs ImageMagick and cwebp.
#   tried/photoshop/pictures.sh before FOLDER      the test pictures, as desk.py keeps them and prepare.sh made them
#   tried/photoshop/pictures.sh gimp FOLDER        what came out of a program: ~/work/out in its VM
# Every program is cut at the same place, except where its fox stands somewhere else. Nothing is corrected, only made
# smaller and turned into sRGB, the colours of the web. On other systems than a Mac, SRGB names the profile file.
set -euo pipefail
WHO=$1 FROM=$(cd "$2" && pwd) SRGB=${SRGB:-/System/Library/ColorSync/Profiles/sRGB Profile.icc}
cd "$(dirname "$0")/../../site/public/photoshop"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

picture() { # picture NAME FILE [part of the picture, as ImageMagick writes it]
  [ -f "$FROM/${2%\[0\]}" ] || { echo "$WHO has no $2"; return; }
  magick "$FROM/$2" -auto-orient ${3:+-crop "$3" +repage} -profile "$SRGB" -resize '1400x1400>' -strip "$WORK/one.png"
  cwebp -quiet -q 82 -m 6 "$WORK/one.png" -o "$1-$WHO.webp"
}

FUR=1200x800+800+300 FEET=2550x1700+100+2000 SPOT=1500x1000+950+1800 HEAD=2700x1800+300+300
[ "$WHO" = krita ] && FEET=2550x1700+3150+2150
if [ "$WHO" = before ]; then
  picture psd-result layer-comps-by-photoshop.png
  picture psd-types layer-types-by-photoshop.png
  picture cut-out-result fox.jpg
  picture cut-out-near fox.jpg $FUR
  picture combine-result plain.jpg
  picture remove-result snow-fox.jpg
  picture remove-near snow-fox.jpg $SPOT
  picture light-result three-horses.jpg
  picture raw-result camera.jpg
  picture web-result crooked.jpg
  picture print-result fox.jpg
  exit
fi
picture psd-result layer-comps.png
picture psd-types layer-types.png
picture cut-out-result cut-out-on-green.jpg
picture cut-out-near cut-out-on-green.jpg $FUR
picture combine-result combine.png
picture combine-near combine.png $FEET
picture remove-result remove.png
picture remove-near remove.png $SPOT
picture light-result light-1.png
picture light-later light-2.png
picture raw-result raw-canon-5d-mark-4.jpg
picture paint-result paint.png
picture paint-stroke paint-pressure.png
picture text-result text-2.png
picture text-near text-2.png $HEAD
picture web-result web.jpg
for job in psd cut-out combine remove light raw paint text web print; do picture $job-window shots/$job.jpg; done
