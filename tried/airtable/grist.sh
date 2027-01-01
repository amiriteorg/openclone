# The steps in Grist Desktop 0.3.19, as it is downloaded. It needs no server and no account.
RESTLESS=1 # it never stops working

start() { app ~/squashfs-root/grist-desktop "$@"; big; steady 60; }
book() { click 67 197; sleep 3; } # the page with the book
kind() { # kind 768 reference: the column with its first cell here becomes a link. Grist proposes the table and the column
  click "$1" 184; sleep 1; click 1479 407; sleep 1; say "$2"; sleep 1; key Return; sleep 3
}
grouped() { # grouped 738,258 … : a new page that adds up the book for each value of these columns. "down" scrolls in the list of columns
  local place; click 120 138; sleep 1; click 92 184; sleep 2; click 644 162; sleep 1
  for place; do if [ "$place" = down ]; then wheel 738 300 down 10; else click "${place%,*}" "${place#*,}"; fi; sleep .5; done
  click 819 459; sleep 4
}
