#!/bin/zsh
# seis.sh <saida.jpg> <video1> [video2...]: 6 quadros por vídeo, uma linha por vídeo
out=$1; shift; tmp=$(mktemp -d); i=0
for v in "$@"; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $v); ffmpeg -loglevel error -y -i $v -vf "fps=6/$d,scale=200:-2,tile=6x1" -frames:v 1 $tmp/$(printf %03d $i).png; i=$((i+1)); done
ffmpeg -loglevel error -y -pattern_type glob -i "$tmp/*.png" -vf tile=1x$i $out 2>/dev/null || ffmpeg -loglevel error -y -i $tmp/000.png $out
rm -rf $tmp
