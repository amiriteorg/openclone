# Runs once in the VM before the program is used.
mkdir -p ~/work/in ~/work/out ~/.local/share
blender -b --factory-startup -P /opt/model.py -- ~/work/in > /tmp/model.log 2>&1
# The sign for the belly: our own mark, a solid o and the ring copied from it.
convert -size 1024x1024 xc:none -fill '#f0f0ee' -draw 'circle 330,512 330,262' -fill none -stroke '#f0f0ee' -strokewidth 34 -draw 'circle 694,512 694,279' ~/work/in/sign.png
