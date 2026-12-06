cd /home/sprite/shines
export PATH=/.sprite/bin:/home/sprite/.local/bin:$PATH
FF=ffmpeg
date -u +%H:%M:%SZ > post.start
curl -fsSL -o v5.mp4 https://renders.heyseal.ai/deliverables/3af6dff4-961b-47d5-840c-77eaf506f998/0aaf11c8-592e-4054-8fcc-9ab4bd826dcb.mp4
# side by side 55-75s, v5 left, v6 right, labelled via PIL overlay pngs
python3 - <<'EOF'
from PIL import Image, ImageDraw, ImageFont
for lab in ('v5','v6'):
    im = Image.new('RGBA', (960, 540), (0,0,0,0)); d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype('DejaVuSans.ttf', 28)
    except Exception: f = ImageFont.load_default()
    d.text((20, 16), lab, fill=(255,255,255,220), font=f); im.save(f'lab_{lab}.png')
EOF
$FF -y -loglevel error -ss 55 -t 20 -i v5.mp4 -ss 55 -t 20 -i shines.mp4 -i lab_v5.png -i lab_v6.png -filter_complex "[0:v]scale=960:540[a0];[a0][2:v]overlay[a];[1:v]scale=960:540[b0];[b0][3:v]overlay[b];[a][b]hstack[v]" -map "[v]" -map 1:a -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart sbs_55_75.mp4
# strip: v5 row over v6 row
for t in 55 58 61 64 66 67 68 69 70 71 73 75; do
  tt=$t; [ $t = 75 ] && tt=74.95
  $FF -y -loglevel error -ss $tt -i v5.mp4 -frames:v 1 f5_$t.png
  $FF -y -loglevel error -ss $tt -i shines.mp4 -frames:v 1 f6_$t.png
done
python3 - <<'EOF'
from PIL import Image, ImageDraw, ImageFont
ts=[55,58,61,64,66,67,68,69,70,71,73,75]; w,h=480,270
try: f = ImageFont.truetype('DejaVuSans.ttf', 18)
except Exception: f = ImageFont.load_default()
S = Image.new('RGB',(w*6, h*4),(0,0,0))
for i,t in enumerate(ts):
    for r,v in enumerate(('5','6')):
        im = Image.open(f'f{v}_{t}.png').convert('RGB').resize((w,h)); d=ImageDraw.Draw(im)
        d.text((8,6), f'v{v}  {t}s', fill=(255,255,255), font=f)
        S.paste(im, ((i%6)*w, ((i//6)*2 + r)*h))
S.save('strip_v5_v6_55_75.jpg', quality=88)
EOF
stat -c '%n %s' sbs_55_75.mp4 strip_v5_v6_55_75.jpg shines.mp4 still_68.5.jpg > post_sizes.txt
date -u +%H:%M:%SZ >> post.start
touch POSTDONE
