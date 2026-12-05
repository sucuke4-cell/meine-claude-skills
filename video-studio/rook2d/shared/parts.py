# Whole episode as vertical TikTok parts (Part 1/3 …), cut at cliffhangers.
# Usage: python3 shared/parts.py <ep> <final.mp4>   (reads <ep>/parts.json: {"title":[l1,l2],"cuts":[t1,t2,...]})
import subprocess, json, sys, os
ep, src = sys.argv[1], sys.argv[2]; F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
cfg = json.load(open(os.path.join(ep, 'parts.json')))
dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
pts = [0.0]+cfg['cuts']+[dur]; n = len(pts)-1
for i in range(n):
    ss, d = pts[i], pts[i+1]-pts[i]; last = i == n-1
    texts = [cfg['title'][0], cfg['title'][1], f'PART {i+1}/{n}',
             'Full video on YouTube: Rook Survives' if last else f'FOLLOW FOR PART {i+2}']
    tf = []
    for k, t in enumerate(texts):
        p = os.path.join(ep, f'.pt{k}.txt'); open(p, 'w').write(t); tf.append(p)
    fs = [min(b, int(980/(0.72*max(1, len(t))))) for b, t in zip([80, 80, 54, 60], texts)]  # fit long title lines into 1080 px (ep.3 'ON A LIGHTHOUSE ISLAND' was cut off)
    end_on = f"gte(t\\,{d-5:.2f})"
    vf = (f"[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.25[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2-40,"
          f"drawtext=fontfile={F}:textfile={tf[0]}:fontsize={fs[0]}:fontcolor=white:borderw=8:bordercolor=black:x=(w-tw)/2:y=300,"
          f"drawtext=fontfile={F}:textfile={tf[1]}:fontsize={fs[1]}:fontcolor=0xFFD23F:borderw=8:bordercolor=black:x=(w-tw)/2:y=400,"
          f"drawtext=fontfile={F}:textfile={tf[2]}:fontsize=54:fontcolor=white:box=1:boxcolor=0xD6231C:boxborderw=18:x=(w-tw)/2:y=540,"
          f"drawtext=fontfile={F}:textfile={tf[3]}:fontsize={fs[3]}:fontcolor=white:borderw=7:bordercolor=black:x=(w-tw)/2:y=1480:enable='{end_on if not last else 1}'[v]")
    out = os.path.join(ep, f'TikTok_Part_{i+1}_von_{n}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{ss:.2f}', '-t', f'{d:.2f}', '-i', src, '-filter_complex', vf, '-map', '[v]', '-map', '0:a',
                    '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-af', f'afade=t=in:d=0.3,afade=t=out:st={d-0.5:.2f}:d=0.5',
                    '-movflags', '+faststart', out], check=True)
    print(out, round(d, 1), 's')
