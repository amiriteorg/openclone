# What a person does at the desk. Every command that desk.py runs can use these. Points are screen points, 1600 by 1000.
key() { xdotool key --clearmodifiers --delay 40 "$@"; sleep 0.3; }            # key ctrl+o Return
say() { xdotool type --clearmodifiers --delay 20 -- "$1"; sleep 0.3; }        # say "some words"
at() { xdotool mousemove "$1" "$2"; sleep 0.15; }
click() { at "$1" "$2"; xdotool click "${3:-1}"; sleep 0.4; }                 # click 100 200, or click 100 200 3 for the right button
twice() { at "$1" "$2"; xdotool click --repeat 2 --delay 80 1; sleep 0.4; }
drag() { # drag 100 200 300 400, slowly enough for the program to follow
  at "$1" "$2"; xdotool mousedown 1; sleep 0.15
  local i; for i in 1 2 3 4 5 6 7 8 9 10; do
    xdotool mousemove $(($1 + ($3 - $1) * i / 10)) $(($2 + ($4 - $2) * i / 10)); sleep 0.03
  done
  sleep 0.15; xdotool mouseup 1; sleep 0.4
}
wheel() { at "$1" "$2"; xdotool click --repeat "$4" --delay 60 "$([ "$3" = up ] && echo 4 || echo 5)"; sleep 0.3; } # wheel 500 500 up 3
pen() { cat > /run/desk/pen; sleep 0.5; }                                     # lines of "x y pressure" come in, an empty one lifts the pen
big() { wmctrl -r :ACTIVE: -b add,maximized_vert,maximized_horz; sleep 0.8; } # fill the screen with the window in front
windows() { wmctrl -l | cut -d' ' -f5-; }
front() { wmctrl -a "$1"; sleep 0.4; }                                        # front "part of a title"
worked() { awk '/^cpu / { print $2 + $3 + $4 + $7 + $8 }' /proc/stat; }        # what all processors did until now, in hundredths of a second
steady() { # wait until the screen stops changing and the program stops working, for at most so many seconds
  # Only looking isn't enough: on a busy machine a progress bar can stand still for a while. A program that works all the time, even
  # when nobody touches it, sets RESTLESS in its steps. Then only the screen counts.
  local a b before after end=$((SECONDS + ${1:-30})); a=$(import -window root rgb:- | md5sum)
  while [ $SECONDS -lt $end ]; do
    before=$(worked); sleep 1; after=$(worked); b=$(import -window root rgb:- | md5sum)
    [ "$a" != "$b" ] || { [ -z "${RESTLESS:-}" ] && [ $((after - before)) -gt 50 ]; } || return 0
    a=$b
  done
  echo "It still changes or works after ${1:-30} seconds."
}
made() { # made ~/work/out/sign/tin_ …: end the job if no file begins like this, after a minute. A click that got lost says nothing by itself
  local start missing now before="" end=$((SECONDS + 60))
  while :; do
    missing="" now=""
    for start in "$@"; do
      now+=$(wc -c "$start"* 2>/dev/null)$'\n' || missing+="$start* " # it can't be read, or it isn't there
    done
    if [ -n "$missing" ]; then
      [ $SECONDS -lt $end ] || { echo "${missing}wasn't made."; exit 1; }
    elif [ "$now" = "$before" ] && ! grep -q '^ *0 ' <<< "$now"; then return 0 # nothing is empty, and nothing grows any more
    elif [ $SECONDS -ge $((end + 240)) ]; then echo "It is still writing, or a file is empty."; exit 1
    fi
    before=$now; sleep 1
  done
}
app() { # app /path/to/program file …: start it, wait for its first window, and leave it running. End the job if none comes in two minutes
  # A screen where nothing moves can also mean that the program is still being read from the disk.
  local before i; before=$(opened)
  (setsid "$@" > /tmp/app.log 2>&1 &)
  for i in $(seq 240); do opened | grep -qvxF "${before:-none}" && { sleep 1; return; }; sleep 0.5; done
  echo "No new window in two minutes."; exit 1
}
opened() { xprop -root _NET_CLIENT_LIST | grep -o '0x[0-9a-f]*'; }             # the numbers of all windows. wmctrl crashes on ArmorPaint's
drawn() { python3 -I /opt/drawn.py "$@"; }                                    # drawn 4: wait until the program has drawn four more pictures
shot() { mkdir -p ~/work/out/shots; import -window root -quality 92 ~/work/out/shots/"$1".jpg; } # shot cut-out: a picture of the screen, to show
box() { # box name image [options for podman …] [-- command …]: start the server in /opt/programs/image.oci. All share this machine's network, which reaches nobody
  local name=$1 file=/opt/programs/$2.oci image more=(); shift 2
  image=$(podman load -q -i "$file" 2> /dev/null | sed 's/.*sha256://'); [ -n "$image" ] || { echo "Can't load $file."; exit 1; }
  while [ $# -gt 0 ] && [ "$1" != -- ]; do more+=("$1"); shift; done
  [ $# = 0 ] || shift
  podman run -d --name "$name" --network=host --cgroups=disabled "${more[@]}" "$image" "$@" > /dev/null || exit 1
}
answers() { # answers 300 http://localhost:3000/health: wait until a server answers, for at most so many seconds. End the job if it doesn't
  local end=$((SECONDS + $1)); while [ $SECONDS -lt $end ]; do curl -fsS -m 5 -o /dev/null "$2" 2> /dev/null && return; sleep 1; done
  echo "$2 didn't answer in $1 seconds."; exit 1
}
browser() { # browser http://localhost:3000 [name]: Debian's Chromium, as large as the screen. Each name is another person, who isn't signed in anywhere
  local own=$HOME/browser-${2:-me}; mkdir -p "$own/Default"
  [ -e "$own/Default/Preferences" ] || echo '{"credentials_enable_service": false, "profile": {"password_manager_enabled": false}}' > "$own/Default/Preferences"
  app chromium --user-data-dir="$own" --no-first-run --no-default-browser-check --password-store=basic --disable-gpu --disable-features=Translate \
    --window-position=0,0 --window-size=1600,1000 --app="$1"
}
path() { say "${1:0:1}"; sleep 0.7; say "${1:1}"; }                             # path /home/person/…: a window for files opens its field at the first letter, and can miss the second one
pick() { # pick /home/person/work/in/book.csv: choose a file in the window that Chromium has open for it. Its button "Open" has the same place every time
  local before i; [ -f "$1" ] || { echo "There is no $1."; exit 1; }
  before=$(opened | wc -l); path "$1"; sleep 1; click 1312 894
  for i in 1 2 3 4 5 6 7 8; do [ "$(opened | wc -l)" -ge "$before" ] || return 0; sleep .5; done
  echo "The window for files is still open."; exit 1
}
