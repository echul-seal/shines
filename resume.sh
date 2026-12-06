#!/bin/sh
# resumable render: 75 one-second segments, 8 workers, each skips segments already done.
# a keepalive loop holds the VM awake (vm402 sleeps on no network activity).
cd /home/sprite/shines
export PYTHONPATH=/home/sprite/.local/lib/python3.13/site-packages HOME=/home/sprite
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PATH=/.sprite/bin:/home/sprite/.local/bin:$PATH
FF=/home/sprite/.local/bin/ffmpeg
if [ -f shines.mp4 ] && [ -f DONE ]; then exec sleep 100000; fi
(while [ ! -f DONE ]; do curl -s -o /dev/null https://vm402.com/vms/c3c83209/meter; sleep 5; done) &
mkdir -p segs
for w in 0 1 2 3 4 5 6 7; do
  python3 - $w > segs/w$w.log 2>&1 <<'EOF' &
import sys, os, subprocess
sys.path.insert(0, '.')
import render as r
w = int(sys.argv[1])
for k in range(w, 75, 8):
    out = f'segs/s{k:03d}.mp4'
    if os.path.exists(out): continue
    tmp = f'segs/tmp{k:03d}.mp4'
    p = subprocess.Popen([r.ffmpeg(), '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    for f in range(k * 30, k * 30 + 30):
        p.stdin.write(r.render(f / 30, 1920, 1080).tobytes())
    p.stdin.close(); p.wait()
    os.rename(tmp, out); print('seg', k, flush=True)
EOF
done
[ -f shines.wav ] || python3 render.py audio shines.wav > audio.log 2>&1
wait_segs() { while [ "$(ls segs/s*.mp4 2>/dev/null | wc -l)" -lt 75 ]; do sleep 5; done; }
wait_segs
ls segs/s*.mp4 | sort | sed "s/^/file '/;s/$/'/" > list.txt
$FF -y -loglevel error -f concat -safe 0 -i list.txt -i shines.wav -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart shines.mp4
for t in 20 32 52 63 71; do python3 render.py still $t 1920 1080 still_$t.png; python3 -c "from PIL import Image;Image.open('still_$t.png').convert('RGB').save('still_$t.jpg',quality=92)"; done
stat -c '%n %s' shines.mp4 still_*.jpg > sizes.txt
touch DONE
exec sleep 100000
