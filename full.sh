#!/bin/sh
# full render: 8 chunks in parallel, audio from the same sim, then concat + mux
cd ~/shines
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
FF=~/.local/bin/ffmpeg
mkdir -p chunks
i=0
for a in 0 9.4 18.8 28.2 37.6 47 56.4 65.8; do
  b=$(python3 -c "print(min($a+9.4,75))")
  python3 render.py video $a $b 1920 1080 chunks/c$i.mp4 > chunks/c$i.log 2>&1 &
  i=$((i+1))
done
python3 render.py audio shines.wav > audio.log 2>&1 &
wait
ls chunks/*.mp4 | sort -V | sed "s/^/file '/;s/$/'/" > list.txt
$FF -y -loglevel error -f concat -safe 0 -i list.txt -i shines.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart shines.mp4
$FF -y -loglevel error -i shines.mp4 -vf scale=960:540 -c:v libx264 -crf 24 -c:a aac -b:a 128k -movflags +faststart shines_540.mp4
for t in 20 52 63 71; do python3 render.py still $t 1920 1080 still_$t.png; python3 -c "from PIL import Image;Image.open('still_$t.png').convert('RGB').save('still_$t.jpg',quality=92)"; done
stat -c '%n %s' shines.mp4 shines_540.mp4 still_*.jpg
echo ALL_DONE
