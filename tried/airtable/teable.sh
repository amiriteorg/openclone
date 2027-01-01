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

# --- The steps ---
begin() { # an account, a space for the shop and a project in it
  server; browser http://localhost:3000; sleep 8; steady 40
  click 1298 510; say shop@example.org; click 1298 580; say Robots-24-tin; click 1298 630; sleep 8
  click 1222 315; click 1031 292; click 1011 36; sleep 2; click 943 400; sleep 3; say "Tin robots"; click 992 548; sleep 6; click 943 717; sleep 6
}
offered() { file book.csv; take first; shot offered; down offered teable; } # nothing changed in the window, only the button
chosen() { # every choice that the window has for this book, and one of them is wrong: there is no choice for the order of day and month
  file book.csv; for y in 316 428 484 596; do type_of $y "single line"; done; type_of 652 date; shot choices; wheel 620 600 down 20; sleep 1
  type_of 326 "single select"; type_of 438 multiple; type_of 606 number; type_of 718 long; take; click 448 559; sleep 1; shot warning
  click 1145 617; sleep 2; key Escape; sleep 1; click 59 281; sleep 5; shot chosen; down chosen teable
}
plain() { # one switch, under Import options: Auto-select field types. Without it, everything comes in as text
  file book.csv; click 448 772; sleep 1.5; click 452 700; sleep 2; shot guessing-off; take; shot plain; down plain teable
}
bring() { # the way that loses nothing: the day comes in as text, and becomes a day afterwards, where Teable asks for the order
  file book.csv; for y in 316 428 484 596; do type_of $y "single line"; done; wheel 620 600 down 20; sleep 1; type_of 606 number; type_of 718 long; take first
  change 1405 date; click 1399 517; sleep 1; click 1349 728; sleep 1; save
  drag 660 989 1100 989; sleep 1; change 769 "single select"; click 1399 455; sleep 1; say Waiting
  local y=495 name; for name in "On the bench" Ready Collected; do click 1399 $y; sleep .7; say "$name"; y=$((y + 40)); done; sleep 1; save
  down brought teable; shot brought
}
link() {
  file parts.csv; take; click 59 249; sleep 4; drag 660 989 1100 989; sleep 1; leads 1069 parts several; click 60 281; sleep 4; shot parts-linked
  table robots Robot Serial Firmware
  # Each robot that stands in the shop has one line in the book that isn't collected yet, so copy those 24
  click 59 249; sleep 4; drag 660 989 1100 989; click 769 132; sleep 1; click 722 337; sleep 3; click 728 180; sleep 2; click 745 301; sleep 1
  click 848 180; sleep 1; say Collected; sleep 1; key Return; sleep 2; key Escape; sleep 1; drag 1100 989 600 989; sleep 1
  click 595 132; xdotool keydown shift; click 1180 132; xdotool keyup shift; sleep 1; key ctrl+c; sleep 2
  click 64 313; sleep 4; click 440 165; sleep 1; key ctrl+v; sleep 6; click 1001 548; sleep 8
  table owners Owner Phone Email; people
  click 64 313; sleep 4; leads 955 owners; shot robots-linked; click 59 249; sleep 4; leads 655 robots; sleep 2
  click 562 92; sleep 2; click 947 180; sleep 1; key Escape; sleep 2; shot book-linked
}
sum() {
  drag 660 989 1550 989; sleep 2; rolls 1449 Material Parts Costs; drag 1250 989 1590 989; sleep 1; counts 1449 Bill "{Hours} * 40 + {Material}"
  drag 1250 989 1590 989; sleep 1; counts 1449 Owed 'IF({Paid} = "no", {Price}, 0)'
  click 64 313; sleep 4; rolls 1319 Owed book Owed; click 67 345; sleep 4; rolls 1019 Owed robots Owed; shot smith-lost; down lost owners
  click 890 293; sleep 1; key Return; sleep 3; click 817 451; sleep 1; click 817 483; sleep 1; key Escape; sleep 3; shot owners-owed # the company with a comma in its name lost its two robots
  click 60 281; sleep 4; rolls 1019 Used book Ticket countall; counts 1169 Left "{Bought} - {Used}"; sleep 1; shot parts-left
}
gallery() {
  local y=164 name; click 64 313; sleep 4; more 1469 Picture attachment; click 1554 962; sleep 5
  for name in bolt null nan true rusty pepper mabel otto biscuit duke fig gus hazel ivo juno kit lottie moss nib olive pip queenie tock echo; do picture $y $name; y=$((y + 32)); done
  shot pictures-in; click 1553 952; sleep 1; click 573 44; sleep 2; click 634 111; sleep 5; shot gallery-first; click 486 92; sleep 2
  click 628 462; sleep 1; click 448 289; sleep 1; click 671 602; sleep 1; key Escape; sleep 3
  at 290 560; sleep 1; shot gallery-1; wheel 940 560 down 12; sleep 3; at 290 560; sleep 1; shot gallery-2
}
board() {
  click 58 249; sleep 5; click 542 44; sleep 1; click 604 141; sleep 5; wheel 760 520 down 2; sleep 1; click 654 449; sleep 1; click 583 635; sleep 1; click 1004 679; sleep 4
  click 492 44; sleep 4; drag 620 989 1500 989; sleep 2; more 1449 Picture lookup; click 1399 368; sleep 1; say Robot; sleep 1; key Return; sleep 2
  click 1399 448; sleep 1; say Picture; sleep 1; key Return; sleep 2; click 1554 962; sleep 6
  click 566 44; sleep 4; click 631 92; sleep 2; click 775 462; sleep 1; click 595 217; sleep 1; click 818 602; sleep 1; click 708 549; sleep 2; click 620 590; sleep 1
  key Escape; sleep 3; at 1480 600; sleep 1; shot board; carry board 708 600 988 320; shot board-after
}
calendar() {
  click 627 44; sleep 1; click 692 171; sleep 5; click 484 92; sleep 2; click 557 167; sleep 1; say Collect; sleep .7; key Return; sleep 1.5
  click 557 311; sleep 1; say Robot; sleep .7; key Return; sleep 1.5; click 557 383; sleep 1.5; click 510 456; sleep 2; key Escape; sleep 1
  at 1540 930; sleep .5; shot calendar; carry tock 560 758 742 790; at 1540 930; sleep 1; shot calendar-after
}
form() {
  click 492 44; sleep 4; drag 620 989 1560 989; sleep 2; more 1449 Photo attachment; click 1554 962; sleep 5; click 721 44; sleep 1.5; click 774 201; sleep 5; shot form-first
  local y link; click 497 142; sleep 3; for y in 820 540 380 340; do click 417 $y; sleep 1.5; done # first no field, and then these four
  click 1072 378; sleep 1; key ctrl+a; say "Send us your robot"; key Return; sleep 1; click 1072 465; say "Tell us what is wrong, and add a picture. We will call you."; sleep 1
  click 650 900; sleep 2; click 1548 92; sleep 2; click 619 531; sleep 3; shot form-shared; click 903 466; sleep 1; link=$(xclip -o -selection clipboard)
  browser "$link" customer; sleep 8; steady 20 # somebody who isn't signed in
  click 800 397; say "Ada Kettle"; click 800 501; say 01632960017; click 800 605; say "Bolt again. The arm is off. I said sorry to it."
  click 690 769; sleep 2; pick ~/work/in/robots/bolt.jpg; sleep 4; shot form-filled; click 800 987; sleep 4; shot form-sent
}
out() { # all four tables, and the picture as Teable keeps it
  front "book: Untitled"; sleep 1; click 999 374; sleep 1; click 492 44; sleep 4; wheel 900 700 down 30; sleep 2; shot form-arrived; down end book
  click 60 281; sleep 4; down end parts; click 64 313; sleep 4; click 508 44; sleep 3; down end robots; click 67 345; sleep 4; down end owners
  podman exec teable sh -c 'find / -type f -size +1k -newer /tmp -not -path "/proc/*" -not -path "/sys/*" 2>/dev/null | xargs -r sha256sum' | grep "$(sha256sum < ~/work/in/robots/bolt.jpg | cut -d' ' -f1)" | tee ~/work/out/end/same-picture.txt
}
