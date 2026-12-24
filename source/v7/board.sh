set -e
cd /mnt/data
convert -size 1800x590 xc:'#101719' -fill '#f4efe3' -font DejaVu-Sans-Bold -pointsize 36 -annotate +42+64 'LAST HUMAN ON EARTH' -fill '#93bbc0' -font DejaVu-Sans-Mono -pointsize 21 -gravity NorthEast -annotate +43+43 'V7    /    FACIAL PERFORMANCE     +     3D STORYBOARD' -gravity NorthWest \
 \( V7-Face-01.png -resize 560x315 \) -geometry +40+108 -composite \
 \( V7-Face-02.png -resize 560x315 \) -geometry +620+108 -composite \
 \( V7-Face-03.png -resize 560x315 \) -geometry +1200+108 -composite \
 -font DejaVu-Sans-Bold -pointsize 25 -fill '#e2b98a' -annotate +40+474 '01   Recognition' -annotate +620+474 '02   Listening' -annotate +1200+474 '03   The loop' \
 -fill '#d7dfdd' -font DejaVu-Sans -pointsize 21 -annotate +40+517 'He hears his own voice behind the door.' -annotate +620+517 'He turns to catch the next sound.' -annotate +1200+517 'His mouth lifts as he understands.' V7-Face-Board.png
