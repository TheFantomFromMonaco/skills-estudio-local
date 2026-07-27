#!/bin/bash
# Verifica que una narración generada por TTS dice lo que dice el guion.
#
# Uso:  verificar_narracion.sh NARRACION.wav GUION.txt
#
# Re-transcribe el audio con Whisper y lo compara palabra por palabra con el guion.
#
# CÓMO LEER EL RESULTADO — importa, o te persigues la cola:
#   · Coincidencia >93% y las repeticiones existen de verdad en el guion -> el audio está bien.
#   · La comprobación de duración es el árbitro. En español la narración va a ~160
#     palabras/minuto. Si duración x 160 se parece a las palabras del guion, el audio
#     está completo y lo que falla es este verificador, no el audio.
#   · Whisper es fiable en tramos cortos y poco fiable en tramos largos: sus propios
#     bucles y los cortes entre tramos producen falsos positivos. Confirma cada
#     sospecha con una ventana de 40-60 s antes de regenerar nada.

set -e
AUDIO="$1"
GUION="$2"
MODEL="$HOME/.cache/whisper/ggml-large-v3-turbo.bin"
[ -f "$AUDIO" ] && [ -f "$GUION" ] || { sed -n '2,20p' "$0"; exit 1; }

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

ffmpeg -y -loglevel error -i "$AUDIO" -ar 16000 -ac 1 -c:a pcm_s16le "$TMP/full.wav"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TMP/full.wav")

# Tramos de 5 min: -mc 0 corta el arrastre de contexto, que es la causa de los bucles.
N=$(python3 -c "import math;print(math.ceil($DUR/300))")
for i in $(seq 0 $((N - 1))); do
  ffmpeg -y -loglevel error -i "$TMP/full.wav" -ss $((i * 300)) -t 302 \
    -ar 16000 -ac 1 -c:a pcm_s16le "$TMP/t$i.wav"
  whisper-cli -m "$MODEL" -f "$TMP/t$i.wav" -l es -mc 0 -nt -otxt -of "$TMP/t$i" \
    2>&1 | grep -i "^error" || true
done
cat "$TMP"/t*.txt > "$TMP/audio.txt"

GUION="$GUION" AUDIO_TXT="$TMP/audio.txt" DUR="$DUR" python3 - <<'PY'
import difflib, os, re, unicodedata

def palabras(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9ñ ]", " ", texto).split()

guion = palabras(open(os.environ["GUION"]).read())
audio = palabras(open(os.environ["AUDIO_TXT"]).read())
dur_min = float(os.environ["DUR"]) / 60

sm = difflib.SequenceMatcher(None, guion, audio, autojunk=False)
print(f"guion: {len(guion)} palabras · audio re-transcrito: {len(audio)} palabras")
print(f"coincidencia: {sm.ratio()*100:.2f}%")

# Árbitro: ¿la duración es coherente con un guion completo?
esperado = dur_min * 160
desvio = abs(esperado - len(guion)) / len(guion) * 100
print(f"duración: {dur_min:.1f} min -> ~{esperado:.0f} palabras a 160 ppm "
      f"(desvío {desvio:.0f}% frente al guion)")
print("VEREDICTO DE DURACIÓN:", "audio completo, desconfía de las discrepancias de abajo"
      if desvio < 15 else "el audio podría estar truncado de verdad — investiga")

grandes = [o for o in sm.get_opcodes() if o[0] != "equal" and max(o[2]-o[1], o[4]-o[3]) >= 4]
print(f"\ndiscrepancias de 4+ palabras: {len(grandes)} (las primeras 12)")
for tag, i1, i2, j1, j2 in grandes[:12]:
    print(f"  [{tag}] guion: {' '.join(guion[i1:i2])[:100]!r}")
    print(f"        audio: {' '.join(audio[j1:j2])[:100]!r}")

reps = set()
for n in (3, 4, 5):
    for k in range(len(audio) - 2*n):
        if audio[k:k+n] == audio[k+n:k+2*n]:
            reps.add(" ".join(audio[k:k+n]))
print("\nrepeticiones inmediatas:", sorted(reps) or "NINGUNA")
print("Comprueba cuáles existen ya en el guion antes de considerarlas defectos.")
PY
