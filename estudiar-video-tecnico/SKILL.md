---
name: estudiar-video-tecnico
description: Use when the user wants to deeply understand an online talk, lecture, interview, documentary or conference video that is in another language (typically English) or whose subtitles/dubbing are bad. Triggers include "entender este video a fondo", "la traducción es malísima", "resume esta charla", "quiero estudiar esta conferencia", "pásalo a español", "audio en español de este video", a YouTube URL plus a request to explain or study it.
---

# Estudiar un video técnico en otro idioma

## Overview

Convierte una charla o entrevista publicada en internet en material de estudio en español: un documento explicativo y, opcionalmente, una narración en audio. Todo local y gratis.

**Distinto de `transcribir-clase`:** esa skill es para *grabaciones propias de clases en español*, donde el valor está en filtrar divagaciones y marcar preguntas de examen. Esta es para *contenido publicado en otro idioma*, donde el valor está en **traducir entendiendo** — el problema que resuelve es una traducción automática mala, no el desorden de una clase.

| | `transcribir-clase` | `estudiar-video-tecnico` (esta) |
|---|---|---|
| Fuente | Audio propio (.m4a del móvil) | URL de YouTube u otro video publicado |
| Idioma original | Español | Otro idioma, normalmente inglés |
| Problema a resolver | La clase divaga y hay que destilarla | La traducción/doblaje es mala |
| Salida distintiva | Bloques ⭐ EXAMEN | Glosario de términos, bloques IDEA CLAVE, separación consenso/propuesta |
| Audio de salida | No | Sí, opcional (narración en español) |

## When to Use

- El usuario pasa un link de YouTube y quiere entenderlo a fondo, no un resumen de tres líneas.
- Se queja de la traducción, del doblaje o de los subtítulos automáticos.
- Pide un documento de estudio, un PDF, o audio en español a partir de un video.
- El contenido es denso: física, matemáticas, filosofía, ingeniería, economía.

**No usar cuando:** es una grabación propia de una clase en español (usa `transcribir-clase`), o el usuario solo quiere saber de qué va el video (contesta directamente).

## Preguntar antes de empezar

Dos decisiones cambian el trabajo. Pregunta con `AskUserQuestion` si no está claro:

1. **Alcance:** ¿solo el documento, o también la narración en audio? El documento es el valor garantizado; el audio cuesta 3 pasos más y el resultado suena sintético.
2. **Fuente:** URL o archivo local ya descargado.

Advierte de dos cosas antes de comprometerte al audio: ninguna voz abierta local suena humana, y escuchar 35 minutos de TTS cansa.

## Herramientas (verificar, no reinstalar)

```bash
which yt-dlp ffmpeg whisper-cli espeak-ng
ls ~/.cache/whisper/ggml-large-v3-turbo.bin
ls ~/.venvs/kokoro/bin/python
```

Si algo falta: `brew install yt-dlp ffmpeg whisper-cpp espeak-ng`, el modelo desde
`https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin`,
y el venv con **Python 3.11 de Homebrew** (Kokoro no funciona con el Python 3.9 del sistema):

```bash
/opt/homebrew/bin/python3.11 -m venv ~/.venvs/kokoro
~/.venvs/kokoro/bin/pip install "kokoro>=0.9.4" soundfile
```

## Flujo

### 1. Metadatos y capítulos oficiales — hazlo primero

```bash
yt-dlp --skip-download --print "%(title)s | %(duration_string)s | %(uploader)s" URL
yt-dlp --skip-download --print "%(description)s" URL | head -60
```

**La descripción casi siempre trae los capítulos con marcas de tiempo.** Eso te da la estructura real del video gratis, mucho mejor que la que puedas inferir de la transcripción — Whisper se come los títulos de capítulo hablados.

### 2. Descargar y transcribir

```bash
yt-dlp -f bestaudio -x --audio-format m4a -o "$W/audio.%(ext)s" URL
ffmpeg -y -i "$W/audio.m4a" -ar 16000 -ac 1 -c:a pcm_s16le "$W/audio.wav"
whisper-cli -m ~/.cache/whisper/ggml-large-v3-turbo.bin -f "$W/audio.wav" \
  -l en -mc 0 -otxt -osrt -of "$W/original" -pp
```

Transcribe en el **idioma original**, no uses el modo traducción de Whisper: su traducción es tan plana como la que molesta al usuario. La traducción la haces tú al redactar.

`-mc 0` es obligatorio — ver Errores comunes.

**Comprueba siempre el final de la transcripción.** Es donde aparecen los bucles.

Para trabajar con el texto, compacta el SRT en párrafos con marca de tiempo cada ~45 s: son las referencias que irán al documento.

### 3. Redactar el documento

No es un resumen ni una transcripción limpia: es **material de estudio**. Cinco elementos que lo distinguen:

- **Glosario del idioma original al español, al principio.** Es la pieza más valiosa: la traducción automática destroza justo los términos técnicos que sostienen el argumento. Tres columnas: término original, traducción correcta, qué significa. Incluye una nota con los errores típicos de traducción que el usuario ya habrá visto.
- **Marcas de tiempo** en cada sección, para poder volver al original.
- **Bloques IDEA CLAVE**, entre 4 y 8 en todo el documento: los pilares sin los cuales no se entiende nada.
- **Tabla «qué es consenso y qué no»** cuando el ponente mezcla ciencia establecida con su propia propuesta. Casi siempre lo hace y casi nunca lo señala. Esto es lo que convierte el documento en algo mejor que el video.
- **Checklist de autoevaluación** al final, con preguntas y respuestas.

Cita literalmente cuando la frase sea buena, traducida con cuidado. Sigue la estructura de capítulos del paso 1.

Genera Markdown y PDF. Plantilla: `assets/plantilla-documento.html`, con Chrome headless:

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --disable-gpu \
  --no-pdf-header-footer --print-to-pdf="$HOME/Downloads/NOMBRE.pdf" "$W/documento.html"
```

Verifica el PDF leyendo un par de páginas con la herramienta Read antes de darlo por bueno.

### 4. Guion narrable — reescribir, no traducir

**Si narras la traducción literal, obtienes exactamente el doblaje malo del que el usuario se queja.** Escribe un guion nuevo pensado para el oído:

- Reordena en partes numeradas que se construyan una sobre la anterior; anuncia cada una en voz alta («Parte cuatro. Qué significa computación»).
- Elimina toda referencia visual: «como ven aquí en pantalla» no significa nada en audio.
- Frases cortas. Una idea por frase.
- Repaso final con las ideas clave numeradas.
- Sale un 30-40 % más corto que el original, y mejor.

**Escribe para espeak-ng, que es tosco:**

| Problema | Escribe |
|---|---|
| Anglicismos | «aprendizaje automático», no *machine learning* |
| Números y años | «doscientos cincuenta y seis», «dos mil diez» |
| Símbolos | «pi», «un uno seguido de cuatrocientos ceros» — nunca `π`, `≠`, `10^400` |
| Nombres impronunciables | Omítelos: «un matemático de los años veinte» |
| Palabras inventadas | Acentúalas a mano: «Rúliad», o sonará «ruleád» |

### 5. Generar el audio

```bash
~/.venvs/kokoro/bin/python scripts/narrar_es.py "$W/guion.txt" em_alex
```

Voces españolas: `em_alex` y `em_santa` (masculinas), `ef_dora` (femenina). Genera muestras cortas de las tres en `~/Downloads/` y deja que el usuario elija; regenerar cuesta ~10 min.

El script trocea por frases a propósito — ver Errores comunes. Si imprime algún `AVISO`, hay riesgo de duplicación en ese trozo.

Convierte a MP3 con normalización de volumen y metadatos:

```bash
ffmpeg -y -i "$W/narracion-em_alex.wav" -af "loudnorm=I=-16:TP=-1.5:LRA=11" \
  -codec:a libmp3lame -b:a 128k -metadata title="TÍTULO" "$HOME/Downloads/NOMBRE.mp3"
```

### 6. Verificar el audio

No entregues 35 minutos de audio sin comprobarlos. Re-transcríbelo y compáralo con el guion:

```bash
scripts/verificar_narracion.sh "$W/narracion-em_alex.wav" "$W/guion.txt"
```

**Interpreta el resultado con cuidado, o te perseguirás la cola:**

- **Coincidencia >93 %** con repeticiones que existen de verdad en el guion: el audio está bien.
- **Antes de creerte un defecto, comprueba la duración**: en español la narración va a ~160 palabras/minuto. Si duración × 160 ≈ palabras del guion, el audio está completo y lo que falla es el verificador.
- **Confirma cada sospecha con una ventana corta** de 40-60 s alrededor del punto. Whisper es fiable en tramos cortos y poco fiable en tramos largos.

## Quick reference

| Paso | Comando |
|---|---|
| Capítulos oficiales | `yt-dlp --skip-download --print "%(description)s" URL` |
| Bajar audio | `yt-dlp -f bestaudio -x --audio-format m4a -o out.%(ext)s URL` |
| A WAV 16 kHz | `ffmpeg -i in.m4a -ar 16000 -ac 1 -c:a pcm_s16le out.wav` |
| Transcribir | `whisper-cli -m $MODEL -f out.wav -l en -mc 0 -otxt -osrt -of out -pp` |
| HTML → PDF | Chrome `--headless --print-to-pdf` |
| Narrar | `~/.venvs/kokoro/bin/python scripts/narrar_es.py guion.txt em_alex` |
| Verificar audio | `scripts/verificar_narracion.sh narracion.wav guion.txt` |

Duraciones en un M1 Pro, para un video de 55 min: transcripción ~5 min, narración ~12 min, verificación ~5 min.

## Errores comunes

- **Whisper entra en bucles de alucinación.** Repite una frase muchas veces y se come el contenido siguiente. Pasa sobre todo al final del audio y en tramos monótonos. **La solución es `-mc 0`** (contexto de texto en cero, corta el arrastre entre ventanas); `-bo 5 -bs 5` ya son el valor por defecto y no lo evitan. Revisa siempre el final.
- **Kokoro duplica frases** si le pasas un párrafo largo y lo parte él. Trocea tú por frases en bloques de ~190 caracteres y verifica que cada llamada devuelve exactamente 1 segmento.
- **Usar Whisper para auditar el TTS en tramos largos da falsos positivos.** Sus propios bucles y los cortes entre tramos parecen defectos del audio. Contrasta con la duración antes de tocar nada.
- **No traducir literalmente para el audio.** Es reproducir el problema original.
- **No entregar el documento sin el glosario.** Es lo que arregla la mala traducción; sin él es un resumen del montón.
- **No presentar la propuesta del ponente como consenso científico.** Investiga el estatus real de cada afirmación fuerte.
- **Rutas con espacios y acentos:** siempre entre comillas. Temporales en el scratchpad de la sesión, entregables en `~/Downloads/`.
- **No encadenar `sleep`** para esperar procesos largos: usa `run_in_background` o un bucle `until`.
