#!/bin/bash
# Makes the film, the pictures and the card of blog/after-effects.md. Needs ImageMagick, cwebp, img2webp and ffmpeg.
#   tried/after_effects/article.sh WORK FIRST
# WORK is the folder of make.py, after stills.py drew "grade 58" and "hinge 276" in it. FIRST has what came out of blender-first.sh.
# Nothing is corrected, only cut out and made smaller.
set -euo pipefail
WORK=$(cd "$1" && pwd) FIRST=$(cd "$2" && pwd)
mkdir -p "$(dirname "$0")/../../site/public/blog/after-effects"; cd "$(dirname "$0")/../../site/public/blog/after-effects"
TEMP=$(mktemp -d); trap 'rm -r "$TEMP"' EXIT

web() { # web FILE NAME SIZE [part of the picture, as ImageMagick writes it]
  magick "$1" ${4:+-crop "$4" +repage} -resize "$3" -strip "$TEMP/one.png"; cwebp -quiet -q 84 -m 6 "$TEMP/one.png" -o "$2.webp"
}

# Blender's own film has 1920 x 1080 points and is five times as large. This one is made from it, so the words come along.
# ffmpeg looks at all of it before it saves, to spend the space where much moves
encode() { # encode 1 …: the first or the second look
  ffmpeg -v error -y -i "$WORK/film.mp4" -vf "scale=1600:900:flags=lanczos,format=yuv420p" -c:v libx264 -preset veryslow -profile:v high \
    -b:v 900k -maxrate 2600k -bufsize 5200k -passlogfile "$TEMP/looks" -pass "$@"
}
encode 1 -an -f mp4 /dev/null; encode 2 -c:a aac -b:a 96k -movflags +faststart film.mp4

still() { ffmpeg -v error -y -i "$WORK/film.mp4" -vf "select=eq(n\,$(($1 - 1)))" -frames:v 1 "$TEMP/$1.png"; } # one picture of the film
still 350; still 190
web "$TEMP/350.png" film 1600x900                        # what is there before somebody presses play
magick "$TEMP/350.png" -resize 1200x675 -gravity center -crop 1200x630+0+0 +repage -strip PNG24:card.png   # what a link shows elsewhere

web "$TEMP/190.png" drop 1500x
web "$WORK/label/label.png" label 1500x
web "$WORK/grade/0058.png" night-before 1280x720         # one size, or the line between the two can't be dragged
web "$WORK/frames/0058.png" night-after 1280x720
magick "$WORK/hinge/0276.png" -fill none -stroke '#ff4b3e' -strokewidth 7 -draw "circle 775,518 775,440" "$TEMP/arm.png"
web "$TEMP/arm.png" arm 1080x720 1080x720+330+130

# The first job: how it looks while it is made, and what comes out
web "$FIRST/moving.png" first-window 1500x
web "$FIRST/begin.png" first-dot 1024x640 256x160+1344+688
mkdir "$TEMP/first"; ffmpeg -v error -i "$FIRST/film.mp4" -t 4 -vf "scale=832:468" "$TEMP/first/%04d.png"
img2webp -loop 0 -kmin 15 -kmax 20 -lossy -q 68 -m 4 -d 41 "$TEMP"/first/*.png -o first.webp 2> /dev/null
web "$TEMP/first/0060.png" first-still 832x468
