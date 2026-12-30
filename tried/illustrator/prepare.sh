# Runs once in the VM before the programs are used.
mkdir -p ~/work/in ~/work/out
python3 /opt/sketch.py ~/work/in/sketch.jpg
# Both programs come in the same kind of file and would unpack into one folder, so each gets a folder of its own.
cd ~; rm -rf squashfs-root
for name in Inkscape scribus; do
  cp /opt/programs/"$name"-*.AppImage app; chmod u+x app; ./app --appimage-extract > /dev/null; mv squashfs-root "$name"; rm app
done
