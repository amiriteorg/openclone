# The steps in Teable, the open part of 31 December 2026. It is a server with two helpers, started as its makers' own list says:
# https://github.com/teableio/teable/tree/develop/dockers/examples/standalone
RESTLESS=1 # the server never stops working

server() {
  box db postgres -e POSTGRES_DB=shop -e POSTGRES_USER=shop -e POSTGRES_PASSWORD=robots
  box cache redis -- redis-server --requirepass robots
  for _ in $(seq 60); do podman exec db pg_isready -q -h localhost -U shop -d shop && break; sleep 1; done
  box teable teable -e SECRET_KEY=only-for-this-desk-and-thrown-away-with-it -e PUBLIC_ORIGIN=http://localhost:3000 -e BACKEND_CACHE_PROVIDER=redis \
    -e PRISMA_DATABASE_URL=postgresql://shop:robots@localhost:5432/shop -e BACKEND_CACHE_REDIS_URI=redis://default:robots@localhost:6379/0
  answers 300 http://localhost:3000/health
}

file() { click 144 207; sleep 1; click 83 337; sleep 2; click 800 538; sleep 2; pick ~/work/in/"$1"; sleep 4; } # file book.csv: Create, CSV file, and choose it
type_of() { click 954 "$1"; sleep 0.6; say "$2"; sleep 0.6; key Return; sleep 0.6; } # type_of 316 "single line": the type of the column at this height
take() { click 1141 826; sleep 2; [ -z "${1:-}" ] || { click 577 548; click 943 590; }; sleep 12; } # Import. The first time it warns, and "take first" switches that off
down() { click 1577 44; sleep 1; click 1518 156; sleep 4; mkdir -p ~/work/out/"$1"; mv ~/Downloads/*.csv ~/work/out/"$1"/"$2".csv; } # down chosen teable: download the table that is open
change() { click "$1" 132; sleep 1; click $(($1 - 57)) 175; sleep 2; click 1399 247; sleep 1; say "$2"; sleep 1; key Return; sleep 1; } # change 1405 date: another type for the column with its arrow here
save() { click 1554 962; confirm; } # save the column
confirm() { # press the dark button in the window that asks. It stands higher or lower, because the window says how many cells will change
  local y i; for i in $(seq 20); do
    y=$(import -window root -crop 1x200+962+560 +repage txt:- | grep -m1 -o '^0,[0-9]*: .*#111118182727' | cut -d, -f2 | cut -d: -f1)
    [ -z "$y" ] || { click 992 $((560 + y + 12)); sleep 4; return; }
    sleep .5
  done
  echo "No window asked."; exit 1
}
call() { click 1399 131; key ctrl+a; say "$1"; } # call Serial: the name of the column that is being changed
table() { # table robots Robot Serial Firmware: a new table with these three columns of text. It comes with three columns that can't be deleted
  click 144 207; sleep 1; click 75 245; sleep 4; twice 367 37; sleep 1; key ctrl+a; say "$1"; key Return; sleep 2
  click 505 132; sleep 1; click 448 175; sleep 2; call "$2"; save
  change 655 "single line"; call "$3"; save
  change 805 "single line"; call "$4"; save
}
leads() { # leads 955 owners: the column with its arrow here becomes a link to that table. "several" after it: to more than one of its rows
  change "$1" link; click 1399 461; sleep 1; say "$2"; sleep 1; key Return; sleep 2; [ "${3:-}" != several ] || click 1234 612; sleep 1; save
}
people() { # type the twelve owners into the table that is open. It has three empty rows, and the plus under the last one makes more
  local y=165 name phone mail; while IFS='|' read -r name phone mail; do
    [ $y -lt 261 ] || { click 334 $y; sleep 1.5; }
    click 440 $y; case $name in *Å*) say "${name%%Å*}"; key shift+Aring; say "${name#*Å}" ;; *) say "$name" ;; esac; key Tab; # xdotool would write å
    say "$phone"; key Tab; say "$mail"; key Return; sleep 1; y=$((y + 32))
  done <<'P'
Ada Kettle|01632960017|ada@example.org
Zoë Ångström|+441632960018|zoe@example.org
Łucja Nowak|01632960023|lucja@example.org
Seán O'Brien|01632960031|sean@example.org
Smith, Jones & Co.|01632960040|smith@example.org
Ivy Marsh|01632960052|ivy@example.org
Tom Reed|01632960066|tom@example.org
Museum of Moving Things|01632960071|museum@example.org
Noor Haddad|01632960078|noor@example.org
Per Lind|01632960085|per@example.org
Grace Poole|01632960090|grace@example.org
Bo Winter|01632960099|bo@example.org
P
  click 900 700; sleep 3 # a new row is only kept after a click somewhere else
}
more() { click "$1" 132; sleep 2; say "$2"; click 1399 247; sleep 1; say "$3"; sleep 1; key Return; sleep 2; } # more 1449 Material rollup: another column, behind the plus at this place
rolls() { # rolls 1449 Material Parts Costs: a column that adds up what the linked rows say, or counts them if "countall" comes last
  more "$1" "$2" rollup; click 1399 368; sleep 1; say "$3"; sleep 1; key Return; sleep 2; click 1399 448; sleep 1; say "$4"; sleep 1; key Return; sleep 2
  click 1399 589; sleep 1; say "${5:-sum}"; sleep 1; key Return; sleep 1; click 1554 962; sleep 5
}
counts() { # counts 1449 Bill "{Hours} * 40 + {Material}": a column with a formula
  more "$1" "$2" formula; click 1399 368; sleep 3; click 800 303; sleep 1; say "$3"; sleep 1; click 1104 390; sleep 2; click 1554 962; sleep 5
}
picture() { # picture 164 bolt: put robots/bolt.jpg in the column Picture of the row at this height. The window for it opens below the row, or above it near the end of the screen
  local y; click 1494 "$1"; sleep 1; key Return; sleep 1.5; y=$(($1 + 94))
  import -window root -crop 1x1+1170+$y +repage txt:- | grep -qi '#F[34]F[34]F[45]F[45]F[67]F[67]' || y=$(($1 - 93))
  click 1256 "$y"; sleep 1.5; pick ~/work/in/robots/"$2".jpg; sleep 3; key Escape; sleep .7
}
carry() { # carry board 708 575 988 300: drag from one place to another in 26 steps, with a picture of each, for a short film. They land in out/board
  local n=0 i x y; mkdir -p ~/work/out/"$1"; frame() { import -window root -quality 92 ~/work/out/"$film"/"$(printf %02d $n)".jpg; n=$((n + 1)); }; film=$1
  at "$2" "$3"; sleep 1; frame; xdotool mousedown 1; sleep .3; frame
  for i in $(seq 26); do # slowly at first and at the end, as a hand does
    read -r x y < <(awk -v i="$i" -v a="$2" -v b="$3" -v c="$4" -v d="$5" 'BEGIN { t = i / 26; t = t * t * (3 - 2 * t); printf "%d %d\n", a + (c - a) * t, b + (d - b) * t }')
    at "$x" "$y"; sleep .12; frame
  done
  sleep .5; frame; xdotool mouseup 1; for i in 1 2 3 4; do sleep .15; frame; done; sleep 2; frame
}
