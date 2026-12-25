#!/usr/bin/env bash
# Uso: monta.sh clip.mp4 "Testo 1" "Testo 2" output.mp4 [genere]
# La durata viene letta dalla clip (10 o 20 s): testi e banner blu finale si adattano.
set -e; D=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d)
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" | awk '{printf "%.2f",$1}')
PS=$(awk -v d="$DUR" 'BEGIN{ if (d>12) print d-4; else print 7.3 }')      # inizio banner blu finale
T1E=$(awk -v p="$PS" 'BEGIN{printf "%.2f", p*0.65}'); T2S=$(awk -v p="$PS" 'BEGIN{printf "%.2f", p*0.68}'); T2E=$(awk -v p="$PS" 'BEGIN{printf "%.2f", p-0.1}')
python3 "$D/render_overlay.py" "$2" "$3" "$W"; python3 "$D/music.py" "$W/m.wav" "${5:-lofi}" "$DUR"
ffmpeg -y -loglevel error -i "$1" -i "$W/m.wav" -loop 1 -t "$DUR" -i "$W/testo1.png" -loop 1 -t "$DUR" -i "$W/testo2.png" -loop 1 -t "$DUR" -i "$W/logo.png" -loop 1 -t "$DUR" -i "$W/panel.png" -filter_complex \
"[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1[v];\
[v][2:v]overlay=0:0:enable='between(t,0.3,$T1E)'[a];[a][3:v]overlay=0:0:enable='between(t,$T2S,$T2E)'[b];[b][4:v]overlay=0:0:enable='lt(t,$PS)'[d];[d][5:v]overlay=0:y='1920-min(900,max(0,t-$PS)*1800)'[c];\
[0:a][1:a]amix=inputs=2:weights='0.6 0.5':duration=first[au]" -map "[c]" -map "[au]" -t "$DUR" -c:v libx264 -crf ${CRF:-21} -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 128k "$4"
