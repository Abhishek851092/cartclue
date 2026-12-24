set -e
export WIDTH=1280 SAMPLES=28
for i in 0 1 2; do
 SHOT=$i blender -b -t 8 --python-exit-code 1 -P build.py
done
ACCENT=1 SHOT=2 SAMPLES=32 blender -b -t 8 --python-exit-code 1 -P build.py
