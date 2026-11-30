# Vertical TikTok/Shorts clips from the final 16:9 video. Usage: python3 shared/clips.py <ep> <final.mp4>
# Edit CLIPS in the episode's clips.json: [[start, dur, "LINE 1", "LINE 2"], ...]
import subprocess, json, sys, os
ep, src = sys.argv[1], sys.argv[2]; F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for i, (ss, d, l1, l2) in enumerate(json.load(open(os.path.join(ep, 'clips.json'))), 1):
    tf = []
    for k, t in enumerate([l1, l2, 'Full story on YouTube: Rook Survives', 'Day 1 - 60']):
        p = os.path.join(ep, f'.cl{k}.txt'); open(p, 'w').write(t); tf.append(p)
    vf = (f"[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.25[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2-60,"
          f"drawtext=fontfile={F}:textfile={tf[0]}:fontsize=86:fontcolor=white:borderw=8:bordercolor=black:x=(w-tw)/2:y=330,"
          f"drawtext=fontfile={F}:textfile={tf[1]}:fontsize=86:fontcolor=0xFFD23F:borderw=8:bordercolor=black:x=(w-tw)/2:y=440,"
          f"drawtext=fontfile={F}:textfile={tf[2]}:fontsize=44:fontcolor=white:borderw=5:bordercolor=black:x=(w-tw)/2:y=1500,"
          f"drawtext=fontfile={F}:textfile={tf[3]}:fontsize=36:fontcolor=0xDDDDDD:borderw=4:bordercolor=black:x=(w-tw)/2:y=1570[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(d), '-i', src, '-filter_complex', vf, '-map', '[v]', '-map', '0:a',
                    '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-c:a', 'aac', '-b:a', '160k', '-af', f'afade=t=in:d=0.3,afade=t=out:st={d-0.6}:d=0.6',
                    '-movflags', '+faststart', os.path.join(ep, f'TikTok_Clip_{i}.mp4')], check=True); print('clip', i)
