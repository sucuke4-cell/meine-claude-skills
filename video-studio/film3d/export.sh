set -e
F="scale=1080:1920:flags=lanczos,unsharp=3:3:0.35,curves=all='0/0 0.08/0.105 0.2/0.275 0.45/0.55 0.75/0.81 1/1'"
X="-c:v libx264 -preset slow -b:v 6000k -maxrate 11000k -bufsize 16000k -pix_fmt yuv420p -passlogfile deliver/q"
ffmpeg -nostdin -v error -y -i out/full.mp4 -vf "$F" $X -pass 1 -an -f null /dev/null
ffmpeg -nostdin -v error -y -i out/full.mp4 -vf "$F" $X -pass 2 -af "volume=1.2dB,alimiter=limit=0.70:attack=3:release=60:level=0,aresample=48000" -c:a aac -b:a 256k -movflags +faststart deliver/new.mp4
mv deliver/new.mp4 deliver/voice1.mp4; rm -f deliver/ok.mp4 deliver/q* deliver/p*; echo ENC_OK
