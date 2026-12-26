# Runs once in the VM before the program is used.
M=/opt/material
mkdir -p ~/work/in ~/work/out
cp $M/* ~/work/in/
# A photo that hangs exactly 3 degrees to the left, without empty corners.
convert $M/horse.jpg -auto-orient -distort SRT -3 -gravity center -crop 90%x90%+0+0 +repage -quality 95 ~/work/in/crooked.jpg
rm ~/work/in/horse.jpg
# The picture that Photoshop saved inside its own file, to compare with.
convert "$M/layer-types.psd[0]" ~/work/in/layer-types-by-photoshop.png
convert "$M/layer-comps.psd[0]" ~/work/in/layer-comps-by-photoshop.png
cp /usr/share/color/icc/colord/FOGRA39L_coated.icc ~/work/in/print-shop.icc
