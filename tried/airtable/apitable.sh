# The steps in APITable 1.10.0-beta.3, because newer images don't start: see ../airtable.toml. This is the image that its makers pack "for demo or testing purpose": https://github.com/apitable/apitable#installation
RESTLESS=1 # the server never stops working

server() {
  box apitable apitable -v apitable_data:/apitable
  answers 900 http://localhost/
}
bring() { click 197 141; sleep 3; click 800 540; sleep 2; pick "$1"; sleep 8; shot "$2"; key Return; sleep 2; } # bring book.csv offered: a file becomes a table, which stands at the top of the list
back() { click 180 180 3; sleep 2; click 300 364; sleep 1.5; click 480 408; sleep 8; mkdir -p ~/work/out/"$1"; mv ~/Downloads/*.csv ~/work/out/"$1"/apitable.csv; } # back offered: and out again
letters() { ls ~/work/letters | wc -l; }
change() { click "$1" "$2"; say "$3"; key Return; sleep "${4:-8}"; } # change 1140 452 "On the bench": write this in the table, and give APITable time to send a letter
sent() { mkdir -p ~/work/out/"$1"; mv ~/work/letters/*.eml ~/work/out/"$1"; grep -h '^Subject\|^X-Sent' ~/work/out/"$1"/*.eml; } # sent first: put the letters away, as out/first

# --- The steps ---
begin() {
  server; browser http://localhost/; sleep 15; steady 60
  click 790 336; say shop@example.org; click 780 426; say robots-2027; click 780 516; say robots-2027; shot sign-up; click 784 624; sleep 12; steady 60
}
offered() { bring ~/work/in/book.csv offered; back offered; } # nothing changed: there is nothing to choose
marked() { # the same file, and now it says in its first three bytes that it is UTF-8, as a file from Excel does
  { printf '\xef\xbb\xbf'; cat ~/work/in/book.csv; } > ~/work/in/marked.csv; bring ~/work/in/marked.csv marked; back marked
}
post() { # the table for the letters, and the box that catches them
  mkdir -p ~/work/letters; setsid -f python3 /opt/letters.py ~/work/letters > /dev/null 2>&1 < /dev/null
  bring ~/work/in/post.csv post; click 111 141; sleep 2; click 197 285; sleep 6; click 728 232; sleep 4; shot no-triggers
}
repair() { # its start script looks for the triggers in the wrong folder, so the list of them is empty: https://github.com/apitable/apitable/issues/1609. We load them from the right one
  podman exec apitable sh -c "cd /app/init-appdata; java -jar init-appdata.jar load" > /tmp/load.log 2>&1; key F5; sleep 10; steady 30
}
field() { click "$1" "$2"; sleep 1; click "$1" "$2"; sleep .5; key ctrl+a; say "$3"; sleep 1; } # the first click only ends the field before, because the form moves then
rule() { # when the status becomes Ready, write to the address in the same row
  click 728 232; sleep 4; shot triggers; click 660 356; sleep 4; click 1340 285; sleep 4; click 594 283; sleep 4; click 1246 428; sleep 3; click 1300 421; sleep 3; click 1296 588; sleep 2
  click 1422 421; sleep 3; click 1396 468; sleep 2; click 1510 421; sleep 1; say Ready; sleep 1; shot condition; click 1358 958; sleep 3; click 728 540; sleep 3; click 644 709; sleep 4
  field 1304 342 localhost; field 1512 342 2525; field 1340 470 shop@example.org; field 1260 599 letters
  click 1340 705; sleep 1; click 1340 705; sleep 1; key slash; sleep 3; click 1270 871; sleep 3; at 1212 508; sleep 1; click 1494 508; sleep 3 # "/" opens the list of what the row holds
  click 1340 815; sleep 1; click 1340 815; sleep 1; key slash; sleep 3; click 1270 746; sleep 3; at 1212 528; sleep 1; click 1494 528; sleep 1; wheel 1340 700 down 20; sleep 2
  click 1500 738; sleep 1; say ' is ready'; sleep 1; click 1340 864; sleep 1; click 1340 864; sleep 1; say 'Come and fetch your robot.'; sleep 2; click 1358 958; sleep 3; shot rule
  click 694 948; sleep 3; shot rule-live; click 136 220; sleep 5
}
first() { # a robot goes on the bench, one is ready, a name is corrected. Then two are ready at once
  change 1140 452 "On the bench"; echo "Duke goes on the bench: $(letters) letters"; change 1140 196 Ready 12; echo "Null is ready: $(letters) letters"
  change 500 770 "Olive II"; echo "Olive gets another name: $(letters) letters"; shot one-by-one; sent first
  drag 1140 770 1140 802; sleep 1; key ctrl+c; sleep 1; click 1140 706; sleep 1; key ctrl+v; sleep 14; shot two-at-once; echo "Moss and Nib are ready:"; sent both
}
