# The book of the shop, and the pictures of its robots, as somebody would have them in a folder.
mkdir -p ~/work/in ~/work/out
python3 -I /opt/plan.py ~/work/in
[ ! -f /opt/robots.tar.xz ] || tar xf /opt/robots.tar.xz -C ~/work/in
