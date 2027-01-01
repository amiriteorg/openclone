# The steps in Baserow 3.0.3, started as its makers say: https://github.com/baserow/baserow/blob/3.0.3/docs/installation/install-with-docker.md
RESTLESS=1 # the server never stops working

server() {
  box baserow baserow -e BASEROW_PUBLIC_URL=http://localhost -v baserow_data:/baserow/data
  answers 900 http://localhost/api/_health/
}
inside() { # inside offered: what stands in Baserow's own database, as out/offered/baserow-inside.csv. Its export changes some values, so we look behind it
  local table columns; table=$(ours)
  columns=$(ask "select string_agg(format('field_%s as %I', id, name), ', ' order by id) from database_field where table_id = $table and not trashed")
  ask "copy (select $columns from database_table_$table where not trashed order by \"order\", id) to stdout with csv header" > ~/work/out/"$1"/baserow-inside.csv
}
ours() { ask "select max(table_id) from database_field where name = 'Firmware' and not trashed"; } # the number of our book. Baserow's templates have tables with tickets too
ask() { podman exec -u postgres baserow psql baserow -Atc "$1"; }
add() { # add 920 585 router: press the plus at this place, look for a step by its name, and take the first one that it finds
  local y=$(($2 - 365)); [ "$2" -gt 500 ] || y=$(($2 + 89)); click "$1" "$2"; sleep 2; say "$3"; sleep 2; click $(($1 + 44)) "$y"; sleep 4
}
fit() { click 322 966; sleep 2; } # show all steps of the workflow, in the middle
letters() { ls ~/work/letters | wc -l; }
change() { click "$1" "$2"; say "$3"; key Return; sleep "${4:-8}"; } # change 1012 417 "On the bench": write this in the table, and give Baserow time to send a letter
two() { drag 1012 747 1012 780; sleep 1; key ctrl+c; sleep 1; click 1012 "$1"; sleep 1; key ctrl+v; sleep 14; } # two 681: copy "Ready" from two rows, and paste it into the two rows from here
sent() { mkdir -p ~/work/out/"$1"; mv ~/work/letters/*.eml ~/work/out/"$1"; grep -h '^Subject\|^X-Sent' ~/work/out/"$1"/*.eml; } # sent first: put the letters away, as out/first

# --- The steps ---
begin() { # an account, and the book with nothing changed in the window
  server; browser http://localhost; sleep 15; steady 30
  click 800 491; say shop@example.org; click 800 582; say shop; click 800 673; say only-for-this-desk; click 800 749; sleep 12
  click 343 308; sleep 3; click 400 852; sleep 4; click 254 680; sleep 2; pick ~/work/in/book.csv; sleep 4; click 392 969; sleep 10; click 400 943
  for _ in $(seq 600); do windows | grep -q "^Grid" && break; sleep 1; done; sleep 6; steady 60 # a new server is busy with its own templates first
}
tour() { # its tour of nine steps covers the page, and has no way out
  shot tour; click 712 581; sleep 3; key Escape; sleep 2; click 531 304; sleep 2; click 531 909; sleep 2; click 659 279; sleep 2; click 1452 301; sleep 2
  click 527 259; sleep 2; click 531 438; sleep 2; click 613 239; sleep 2; click 521 421; sleep 2
}
bring() {
  shot offered; click 355 45; sleep 2; click 410 156; sleep 3; click 1002 610; sleep 6; click 1002 610; sleep 4
  mkdir -p ~/work/out/offered; mv ~/Downloads/*.csv ~/work/out/offered/baserow.csv; click 1090 82; sleep 1; inside offered
}
post() { # the table for the letters, and the box that catches them. Nan gets another status, so that it can become ready again
  mkdir -p ~/work/letters; setsid -f python3 /opt/letters.py ~/work/letters > /dev/null 2>&1 < /dev/null
  click 93 442; sleep 3; click 900 214; sleep 2; click 793 627; key ctrl+a; say post; click 588 767; sleep 2; pick ~/work/in/post.csv; sleep 3
  wheel 790 800 down 30; sleep 2; click 1002 901; sleep 5; change 1012 187 Waiting 2
}
ready() { # a workflow that begins when somebody changes the field Status in the table post. Nan shows it once what such a change looks like
  say "$1"; key Return; sleep 6
  [ "$2" = first ] && { shot tour2; for p in "684 581" "1035 606" "628 279" "1444 261" "1528 261" "1410 251" "720 259"; do click $p; sleep 2; done; } # another tour
  click 738 467; sleep 1; click 990 555; sleep 3; click 1418 457; sleep 1; click 1288 561; sleep 2; click 1418 532; sleep 1; click 1312 677; sleep 1; key Escape; sleep 1
  click 1418 669; sleep 3; click 54 441; sleep 3; change 1012 187 "$3" 3; click 68 "$4"; sleep 4
}
route() { # only go on when the new status is Ready. From here: the field for the condition is open, and the list of what came before too
  key ctrl+Home; say '"Ready" = '; sleep 1; key Escape; sleep 1; wheel 1410 700 down 20; sleep 1; click 1410 816; sleep 4
}
letter() { # letter 549: who gets it, and what it says. The step that read the row stands here in the list of what came before
  wheel 1410 160 up 20; sleep 1; click 1410 445; sleep 2; click 938 "$1"; sleep 2; click 902 $(($1 + 96)); sleep 2
  click 1410 673; sleep 2; click 938 $(($1 + 228)); sleep 2; click 904 $(($1 + 276)); sleep 2; click 1552 673; sleep 1; say ' is ready'; sleep 1
  click 1410 824; sleep 1; say 'Come and fetch your robot.'; sleep 1; click 1410 320; sleep 1; click 1264 380; sleep 3; click 1410 520; sleep 1; say shop@example.org; sleep 1
  click 1410 320; sleep 1; click 1410 445; sleep 2
}
server_for_post() { # where the letters go: the box on this machine
  click 1350 543; sleep 3; click 790 277; say localhost; click 790 352; key ctrl+a; say 2525; click 790 427; sleep 2; click 534 497; sleep 1; click 1040 647; sleep 4
}
publish() { shot "$1"; click 1538 45; sleep 6; shot "$1-live"; click 54 441; sleep 4; }
begun() { click 217 619; sleep 3; ready "Robot ready" first Ready 678; } # the workflow that its own screens lead to
simple() { # if it is Ready, read the whole row, and write to the address in it
  add 920 585 router; fit; wheel 1410 700 down 20; sleep 1; click 1448 514; sleep 2; click 1000 611; sleep 2; click 960 615; sleep 1.5; click 960 663; sleep 1.5; click 960 711; sleep 1.5; route
  add 532 703 "single row"; fit; click 1410 457; sleep 1; click 1288 561; sleep 2; wheel 1410 700 down 20; sleep 1
  click 1410 495; sleep 2; click 910 551; sleep 1.5; click 900 599; sleep 1.5; click 905 623; sleep 1.5; key Escape; sleep 1; click 1410 816; sleep 5
  add 532 787 "send an email"; fit; letter 549; server_for_post; publish simple
}
first() { # a robot goes on the bench, one is ready, a name is corrected. Then two are ready at once
  change 1012 417 "On the bench"; echo "Duke goes on the bench: $(letters) letters"; change 1012 153 Ready 12; echo "Null is ready: $(letters) letters"
  change 400 747 "Olive II"; echo "Olive gets another name: $(letters) letters"; shot one-by-one; sent first; two 681; shot two-at-once; echo "Moss and Nib are ready:"; sent simple
}
loop() { # the same once more, and now for each of the rows that changed
  click 68 678; sleep 4; click 1058 45; sleep 2; shot off; click 105 708; sleep 2; ready "Every robot" again Waiting 708
  add 920 585 Iterate; click 1410 390; sleep 2; click 1214 446; sleep 2; click 1410 240; sleep 2; click 1410 488; sleep 4
  add 980 755 "single row"; click 1410 457; sleep 1; click 1288 561; sleep 2; wheel 1410 700 down 20; sleep 1
  click 1410 495; sleep 2; click 928 551; sleep 1.5; click 900 575; sleep 1.5; click 906 599; sleep 1.5; key Escape; sleep 1; click 1410 816; sleep 5
  add 980 923 router; fit; wheel 1410 700 down 20; sleep 1; click 1448 514; sleep 2; click 960 690; sleep 2; click 1022 695; sleep 1.5; click 992 815; sleep 1.5; route
  add 532 823 "send an email"; fit; letter 581; click 1330 492; sleep 3; publish loop
}
each() { change 1012 615 "On the bench"; echo "Kit goes on the bench: $(letters) letters"; two 813; shot two-again; echo "Queenie and Tock are ready:"; sent loop; }
