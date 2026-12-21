#!/bin/bash
# usage: build.sh <episode_dir> <voice_id> <model> <stability> <style> <output_name.mp3>
set -e
D="$1"; V="$2"; M="$3"; ST="$4"; SY="$5"; OUT="$6"; H="$(cd "$(dirname "$0")" && pwd)"; A="$H/dzingiel"
cd "$D"
python3 - <<'PY'
import re
t = open('scenariusz.txt', encoding='utf-8').read()
segs = [p.strip() for p in re.split(r'\[(?:DŻINGIEL OTWIERAJĄCY|PRZEJŚCIE|DŻINGIEL ZAMYKAJĄCY)\]', t) if p.strip()]
for i, s in enumerate(segs, 1):
    open(f'seg{i:02d}.txt', 'w', encoding='utf-8').write(s)
open('nseg', 'w').write(str(len(segs)))
PY
N=$(cat nseg); mkdir -p mix
TRIM="silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse"
for i in $(seq -f "%02g" 1 $N); do
  python3 "$H/tts.py" "$V" "$M" seg$i.txt seg$i.mp3 "$ST" "$SY"
  ffmpeg -loglevel error -y -i seg$i.mp3 -af "$TRIM,loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 1 mix/v$i.wav
done
for j in intro_k sting_k outro_k; do ffmpeg -loglevel error -y -i "$A/$j.wav" -af "loudnorm=I=-17:TP=-1.5:LRA=11" -ar 44100 -ac 1 mix/$j.wav; done
for d in 0.25 0.3 0.4 0.5; do ffmpeg -loglevel error -y -f lavfi -i anullsrc=r=44100:cl=mono -t $d mix/s$d.wav; done
{ echo "file 'intro_k.wav'"; echo "file 's0.25.wav'"; echo "file 'v01.wav'";
  for i in $(seq -f "%02g" 2 $N); do echo "file 's0.4.wav'"; echo "file 'sting_k.wav'"; echo "file 's0.3.wav'"; echo "file 'v$i.wav'"; done;
  echo "file 's0.5.wav'"; echo "file 'outro_k.wav'"; } > mix/lista.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i mix/lista.txt -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 1 -c:a libmp3lame -b:a 128k "$OUT"
printf "duration: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
