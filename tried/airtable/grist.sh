# The steps in Grist Desktop 0.3.19, as it is downloaded. It needs no server and no account.
RESTLESS=1 # it never stops working

start() { app ~/squashfs-root/grist-desktop "$@"; big; steady 60; }
detach() { # detach robots 399 286: make a real table of these sums, with this name. Grist gives it a page of its own, so the page of the sums can go
  click 1569 125; sleep 1; click 1544 "$2"; sleep 3; click 285 131; sleep 1.5; say "$1"; sleep .5; click 300 390; sleep 2
  at 82 "$3"; sleep .5; click 207 "$3"; sleep 1; click 245 $(($3 + 68)); sleep 3
}
apply() { click 1558 592; sleep 3; }
book() { click 67 197; sleep 3; } # the page with the book
kind() { # kind 768 reference: the column with its first cell here becomes a link. Grist proposes the table and the column
  click "$1" 184; sleep 1; click 1479 407; sleep 1; say "$2"; sleep 1; key Return; sleep 3
}
grouped() { # grouped 738,258 … : a new page that adds up the book for each value of these columns. "down" scrolls in the list of columns
  local place; click 120 138; sleep 1; click 92 184; sleep 2; click 644 162; sleep 1
  for place; do if [ "$place" = down ]; then wheel 738 300 down 10; else click "${place%,*}" "${place#*,}"; fi; sleep .5; done
  click 819 459; sleep 4
}
wipe() { click "$1" 160; sleep .7; local i; for i in $(seq "$2"); do key alt+minus; sleep 2; done; } # wipe 768 3: delete this column, and the two to the left of it

# --- The steps ---
begin() { # open the spreadsheet with nothing changed in the window, and keep it as Robots.grist
  mkdir -p ~/work/grist ~/work/out/offered; start; sleep 8; steady 20; shot first; click 440 331; sleep 3; path "$HOME/work/in/book.csv"; sleep 1; click 1312 894; sleep 8
  path "$HOME/work/grist/Robots.grist"; sleep 1; click 1312 894; sleep 12; steady 30; shot offered
}
bring() { # out again, as it came in. And the list of parts
  click 1441 70; sleep 2; click 1305 331; sleep 2; click 1105 341; sleep 4; key ctrl+a; path "$HOME/work/out/offered/grist.csv"; sleep 1; click 1312 894; sleep 3
  click 120 138; sleep 2; click 102 296; sleep 1; click 300 296; sleep 3; pick ~/work/in/parts.csv; sleep 4; click 155 892; sleep 5; shot parts
}
year() { # Grist takes the tickets for years. So 42 isn't a ticket, until the column is text
  book; click 368 184; sleep .5; key ctrl+Down; sleep 1; key Down; sleep .5; say 42; key Return; sleep 1; key Up; sleep .5; click 1583 70; sleep 2; click 1540 70; sleep 2; shot ticket-is-a-year
  key ctrl+z; sleep 1.5; key ctrl+Up; sleep 1; kind 368 text; click 1558 455; sleep 3; shot ticket-is-text
}
link() {
  grouped 738,258 738,290; click 1423 70; sleep 1; click 1569 125; sleep 1; shot summed; detach owners 318 256; click 62 256; sleep 3; wipe 768 3
  grouped 738,162 738,194 738,226 738,258 738,290; detach robots 399 286; click 62 286; sleep 3; wipe 1068 4
  click 1540 70; sleep 2; kind 668 reference; shot guessed; apply; shot robots
  book; kind 468 reference; apply; kind 768 reference; apply; click 768 184; sleep .5; for _ in 1 2 3 4 5 6; do key Tab; sleep .3; done
  click 1479 407; sleep 1; say "reference list"; sleep 1; key Return; sleep 3; shot parts-list; apply; shot book
}
sum() { # what each owner owes, and what is left of each part: a page that adds up the book for each of them. And the price of each repair
  grouped 738,258 down 732,359; shot owed
  grouped down 735,231; click 732 160; sleep 1; click 811 269; sleep 2; say '$Parts.Bought - $count'; sleep 1; click 1223 864; sleep 3; shot left
  book; click 368 184; sleep 1; key End; sleep 1; key alt+equal; sleep 2; say Bill; key Return; sleep 1.5; say '=($Hours or 0) * 40 + SUM($Parts.Costs)'; sleep 1; key Return; sleep 3; shot bill # a repair that isn't done has no hours
}
tonight() { grouped 738,258 down 732,359; shot tonight; } # the first thing to try: who owes what, from the spreadsheet as it is
out() { mkdir -p ~/work/out/end; cp ~/work/grist/Robots.grist ~/work/out/end/; } # one file, which is an SQLite database
