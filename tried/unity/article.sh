#!/bin/bash
# Makes the film, the pictures and the card of blog/unity.md from what Godot saved. Needs ImageMagick, cwebp, img2webp and ffmpeg.
#   tried/unity/article.sh RUN FIRST ROOM
# RUN is what came out of the ten jobs, and FIRST what came out of godot-first.sh: ~/work/out in their VMs. ROOM is the picture of
# the room at the first try. Nothing is corrected, only cut out and made smaller. film.vtt is written by hand.
set -euo pipefail
RUN=$(cd "$1" && pwd) FIRST=$(cd "$2" && pwd) ROOM=$(cd "$(dirname "$3")" && pwd)/$(basename "$3")
cd "$(dirname "$0")/../../site/public/blog/unity"
WORK=$(mktemp -d); trap 'rm -r "$WORK"' EXIT

web() { # web FILE NAME SIZE [part of the picture, as ImageMagick writes it]
  magick "$1" ${4:+-crop "$4" +repage} -resize "$3" -strip "$WORK/one.png"; cwebp -quiet -q 84 -m 6 "$WORK/one.png" -o "$2.webp"
}

# The whole game with its sound, 24 pictures a second. ffmpeg looks at all of it before it saves, to spend the space where much moves
colours=(-colorspace bt709 -color_primaries bt709 -color_trc bt709)
encode() { # encode 1 …: the first or the second look
  ffmpeg -v error -y -framerate 24 -i "$RUN/game/all%08d.png" -i "$RUN/game/all.wav" -vf "scale=1080:720:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p" \
    -c:v libx264 -preset veryslow -profile:v high -b:v 960k -maxrate 2400k -bufsize 4800k "${colours[@]}" -passlogfile "$WORK/looks" -pass "$@"
}
[ -n "${NO_FILM:-}" ] || { encode 1 -an -f mp4 /dev/null; encode 2 -c:a aac -b:a 128k -ar 48000 -movflags +faststart film.mp4; }
web "$RUN/game/all00000000.png" film 1080x720

# What a link to the page shows elsewhere
magick "$RUN/game/all00001206.png" -crop 1440x756+0+24 +repage -resize '1200x630!' -strip PNG24:card.png

web "$RUN/shots/rules.jpg" score 860x 860x742+288+132     # the house, and the four boxes below it
web "$RUN/game/all00001182.png" rusty 1080x               # the antenna of the rusty robot, right in front of the camera
web "$ROOM" room-before 1080x720                          # one size, or the line between the two can't be dragged
web "$RUN/light/all00000039.png" room-after 1080x720

# The first job: how it looks before play is pressed, and what happens then, four seconds of it
web "$FIRST/shots/first.jpg" first-window 1500x
mkdir "$WORK/first"
for n in {0..95}; do name=$(printf 'all%08d.png' "$n"); echo "$FIRST/first/$name" "$WORK/first/$name"; done | xargs -P 8 -L 1 sh -c 'magick "$1" -resize 960x540 "$2"' _
img2webp -loop 0 -kmin 15 -kmax 20 -lossy -q 74 -m 6 -d 41 "$WORK"/first/*.png -o first.webp 2> /dev/null
web "$FIRST/first/all00000019.png" first-still 960x540
