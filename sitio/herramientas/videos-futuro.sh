#!/bin/zsh
# Videos futuristas (22-nov): toma lo que Max dejó en ~/Downloads/optimizo-videos/ y lo deja listo para la web en
# recursos/video/futuro/<nombre>.mp4 + .jpg (1920 de ancho, sin audio, loop con fundido de 0,6 s, faststart).
# Después: python3 sitio/construir.py (usa cada video si existe; si no, deja el actual).
set -e
ORIG=~/Downloads/optimizo-videos; DEST=${0:A:h:h:h}/recursos/video/futuro; mkdir -p $DEST
for f in $ORIG/*.(mp4|mov|webm)(N); do
  n=${f:t:r}; n=${n:l}; n=${n// /-}
  vert=""; [[ $n == *9x16* || $n == *vertical* ]] && vert=1
  esc=$([[ -n $vert ]] && echo "scale=1080:-2" || echo "scale=1920:-2")
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f"); fd=0.6; st=$(echo "$d - $fd" | bc -l)
  # loop sin costura: el final se funde con el principio
  ffmpeg -v error -y -i "$f" -filter_complex "[0:v]$esc,fps=30,split[a][b];[b]trim=0:$fd,setpts=PTS-STARTPTS[ini];[a]trim=$fd:$d,setpts=PTS-STARTPTS[cuerpo];[cuerpo][ini]xfade=transition=fade:duration=$fd:offset=$(echo "$d - 2*$fd" | bc -l)[v]" \
    -map "[v]" -an -c:v libx264 -preset slow -crf 25 -pix_fmt yuv420p -movflags +faststart "$DEST/$n.mp4"
  ffmpeg -v error -y -ss 1 -i "$DEST/$n.mp4" -frames:v 1 -q:v 4 "$DEST/$n.jpg"
  echo "listo $n ($(du -h "$DEST/$n.mp4" | cut -f1))"
done
