set -e
for i in 0 1 2; do
 bash den try$i clean$i
 composite -blend 10 try$i.png clean$i.png -depth 8 V9-0$((i+1)).png
done
bash den try3 clean3
composite -blend 9 try3.png clean3.png -depth 8 V9-04.png
