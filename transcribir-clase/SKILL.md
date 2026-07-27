---
name: transcribir-clase
description: Use when the user wants to transcribe a recorded class, lecture, meeting, or voice memo (.m4a, .mp3, .wav, .aac) and turn it into an organized study summary or PDF. Triggers include "transcribe esta clase", "resumen de estudio", "grabación", "clase grabada", "convierte el audio a resumen/PDF".
---

# Transcribir clase y crear resumen de estudio

## Overview

Flujo completo, **100% local**, para convertir la grabación de una clase en un **resumen de estudio bien organizado** (Markdown + PDF con diseño). Transcribe con whisper.cpp acelerado por Metal (Apple Silicon), luego destila el contenido académico en un documento estructurado, resaltando lo que el profesor marca como pregunta de examen.

**Idioma de salida:** siempre en español (o el idioma de la clase), con ortografía y tildes correctas.

## Flujo de trabajo (5 pasos)

### 1. Preparar herramientas (una sola vez)

Verifica e instala lo necesario. El modelo se descarga una vez y se reutiliza.

```bash
which whisper-cli ffmpeg || brew install whisper-cpp ffmpeg
MODEL=~/.cache/whisper/ggml-large-v3-turbo.bin
mkdir -p ~/.cache/whisper
[ -f "$MODEL" ] || curl -L -o "$MODEL" \
  "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin"
```

`large-v3-turbo` (~1.6 GB) es el mejor equilibrio velocidad/precisión para español en M1/M2/M3. Si el usuario prioriza máxima calidad usa `ggml-large-v3.bin`; si prioriza velocidad/espacio, `ggml-medium.bin`.

### 2. Convertir audio → WAV 16 kHz mono

whisper.cpp requiere WAV PCM 16 kHz. Comprueba la duración primero (`afinfo`).

```bash
WORK="$SCRATCH/clase"   # usa el scratchpad de la sesión
ffmpeg -y -i "RUTA_AUDIO.m4a" -ar 16000 -ac 1 -c:a pcm_s16le "$WORK.wav"
```

### 3. Transcribir (en segundo plano)

Ejecuta en background — clases de ~50 min tardan varios minutos aun con Metal. No hagas polling con `sleep` encadenado; usa `run_in_background` y espera la notificación, o un bucle `until [ -f salida.txt ]`.

```bash
whisper-cli -m "$MODEL" -f "$WORK.wav" -l es -otxt -of "$WORK" 2>&1 | tail -3
```

Resultado: `$WORK.txt` con la transcripción. Léela completa.

### 4. Destilar en resumen de estudio

Lee la transcripción y **redacta un resumen, no una transcripción limpia**. Reglas:

- **Filtra el ruido:** elimina divagaciones, anécdotas personales largas, pasar lista, bromas. Conserva SOLO el contenido académico y las anécdotas que ilustren un concepto.
- **Estructura por temas** con secciones numeradas y encabezados claros; usa tablas para comparaciones (p. ej. clasificaciones, tipos).
- **⭐ Preguntas de examen:** cuando el profesor diga "pregunta de examen", "va a venir en el examen" o similar, resáltalo como un bloque destacado con la pregunta y su respuesta.
- **Checklist de repaso final:** recopila todas las preguntas de examen con sus respuestas, como autoevaluación.
- Añade una nota inicial de "cómo usar este documento".

### 5. Generar el PDF con diseño

Usa la plantilla `assets/plantilla-resumen.html` (portada azul, secciones numeradas, bloques `EXAMEN` en dorado, notas azules, tablas, checklist). Rellena el contenido, luego convierte con Chrome headless — no requiere instalar convertidores.

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --disable-gpu --no-pdf-header-footer \
  --print-to-pdf="$HOME/Downloads/Resumen de estudio - TEMA.pdf" "resumen.html"
```

Guarda tanto el `.md` como el `.pdf` en `~/Downloads/` (o donde pida el usuario).

## Editar / añadir a un resumen existente

Si llega una segunda grabación (continuación de la misma clase):
1. Transcribe la nueva parte (pasos 2–3).
2. Integra el contenido nuevo en el HTML/Markdown existente **en la sección temática que corresponda**, no lo pegues al final sin más.
3. Regenera el PDF con el mismo nombre para reemplazarlo.

## Quick reference

| Necesidad | Comando / archivo |
|-----------|-------------------|
| Instalar | `brew install whisper-cpp ffmpeg` |
| Modelo | `~/.cache/whisper/ggml-large-v3-turbo.bin` |
| Duración audio | `afinfo "archivo.m4a"` |
| Convertir | `ffmpeg -i in.m4a -ar 16000 -ac 1 -c:a pcm_s16le out.wav` |
| Transcribir | `whisper-cli -m $MODEL -f out.wav -l es -otxt -of out` |
| Plantilla PDF | `assets/plantilla-resumen.html` |
| HTML→PDF | Chrome `--headless --print-to-pdf` |

## Errores comunes

- **No encadenar `sleep`** para esperar la transcripción — está bloqueado. Usa `run_in_background: true` o un bucle `until`.
- **No transcribir el `.m4a` directamente** con whisper-cli; conviértelo a WAV 16 kHz primero.
- **No entregar la transcripción cruda** como "resumen": el valor está en destilar, organizar y resaltar lo evaluable.
- **Rutas con espacios/acentos:** cita siempre las rutas entre comillas.
- Escribe el WAV y archivos temporales en el **scratchpad de la sesión**, no en el proyecto del usuario.
