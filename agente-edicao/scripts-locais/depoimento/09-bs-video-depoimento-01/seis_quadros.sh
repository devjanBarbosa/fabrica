#!/bin/zsh
# uso: seis_quadros.sh <video> <saida.jpg>  (6 quadros espalhados, 3x2)
v=$1; o=$2
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v")
n=$(python3 -c "print(round(6/${d},4))")
ffmpeg -loglevel error -y -i "$v" -vf "fps=${n},scale=360:640,tile=6x1" -frames:v 1 "$o"
