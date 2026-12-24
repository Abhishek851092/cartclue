set -eu
for i in "$@"; do
 bash den raw$i clean$i
 convert clean$i.png raw$i.png -define compose:args=6 -compose blend -composite -depth 8 V11-0$i.png
done
