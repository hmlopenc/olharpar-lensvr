#!/usr/bin/env bash
# Prepara o som do app em media/: narrações (voz_<lente>_v*.mp3, do ElevenLabs) e o ambiente em laço.
# Uso: tools/audio.sh <pasta com as vozes e o ambiente-livraria.wav>
# Volume: voz a -16 LUFS e ambiente a -34 LUFS (18 abaixo da voz). Para mudar o ambiente, mexa só em AMB.
set -euo pipefail
shopt -s nullglob
VOZ=-16 AMB=-34
DE=$(cd "$1" && pwd); PARA=$(cd "$(dirname "$0")/../media" && pwd)
medir() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128 -f null - 2>&1 | awk '/^ +I:/{v=$2} END{print v}'; }
nivelar() {  # entrada, saída, alvo, filtro extra: ganho único, sem mexer na dinâmica; o limitador só segura picos
  local g; g=$(awk "BEGIN{print $3 - ($(medir "$1"))}")
  ffmpeg -v error -y -i "$1" -af "${4:-}volume=${g}dB,alimiter=limit=0.84:level=disabled" -ar 44100 -b:a 128k "$2"
}
for f in "$DE"/voz_*.mp3; do
  n=$(basename "$f" .mp3); n=${n#voz_}; nivelar "$f" "$PARA/voz-${n%_v*}.mp3" $VOZ
done
if [ -f "$DE/ambiente-livraria.wav" ]; then  # laço de 30 s com 1 s de sobra em cada ponta (index.html: loopStart e loopEnd)
  nivelar "$DE/ambiente-livraria.wav" "$PARA/ambiente-livraria.mp3" $AMB "aresample=44100,aloop=loop=2:size=1323000,atrim=29:61,asetpts=N/SR/TB,"
fi
for f in "$PARA"/voz-*.mp3 "$PARA"/ambiente-*.mp3; do
  echo "$(basename "$f") $(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f") s, $(medir "$f") LUFS"
done
