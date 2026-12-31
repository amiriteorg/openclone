# Runs once in the VM before the programs are used.
mkdir -p ~/work/in ~/work/out
mv ~/squashfs-root ~/freecad
tar xf /opt/programs/blender-*.tar.xz -C ~ && mv ~/blender-*-linux-x64 ~/blender
