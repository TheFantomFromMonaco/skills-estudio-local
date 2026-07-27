# Skills de estudio 100 % locales para Claude Code

Dos skills para [Claude Code](https://claude.com/claude-code) que convierten audio y vídeo en material de estudio en español: un documento estructurado en Markdown y PDF, y opcionalmente una narración en audio.

Todo se ejecuta en tu máquina. Sin servicios de pago, sin subir tus grabaciones a ningún sitio.

| Skill | Para qué |
|---|---|
| [`transcribir-clase`](transcribir-clase/) | Tu propia grabación de una clase en español (`.m4a` del móvil) → resumen de estudio con las preguntas de examen resaltadas. |
| [`estudiar-video-tecnico`](estudiar-video-tecnico/) | Una charla o entrevista publicada en otro idioma → documento de estudio en español con glosario, y narración en audio opcional. |

La segunda existe porque los subtítulos automáticos y el doblaje destrozan justo los términos técnicos que sostienen el argumento. La traducción la hace el modelo entendiendo el contenido, no palabra por palabra.

## Instalación

Copia las carpetas a tu directorio de skills:

```bash
git clone https://github.com/TheFantomFromMonaco/skills-estudio-local.git
cp -R skills-estudio-local/transcribir-clase ~/.claude/skills/
cp -R skills-estudio-local/estudiar-video-tecnico ~/.claude/skills/
```

Para instalarlas solo en un proyecto, cópialas a `.claude/skills/` dentro de ese proyecto.

Claude las invoca solo cuando hacen falta; también puedes pedirlas por su nombre.

## Requisitos

Pensado para macOS con Apple Silicon (whisper.cpp usa Metal), aunque los comandos son portables salvo el paso de HTML a PDF, que usa Chrome headless.

```bash
brew install whisper-cpp ffmpeg yt-dlp espeak-ng
```

Modelo de transcripción (~1,6 GB, se descarga una vez):

```bash
mkdir -p ~/.cache/whisper
curl -L -o ~/.cache/whisper/ggml-large-v3-turbo.bin \
  "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin"
```

Solo para la narración en audio de `estudiar-video-tecnico` — necesita Python 3.11, con el 3.9 del sistema no funciona:

```bash
/opt/homebrew/bin/python3.11 -m venv ~/.venvs/kokoro
~/.venvs/kokoro/bin/pip install "kokoro>=0.9.4" soundfile
```

## Qué tienen de particular

Lo que hace útiles a estas skills no son los comandos, que son cuatro, sino lo que aprendieron de fallar:

- **Whisper entra en bucles de alucinación** al final del audio y en tramos monótonos: repite una frase y se come lo siguiente. Se corta con `-mc 0`.
- **Kokoro duplica frases** si le pasas un párrafo largo y lo trocea él. `narrar_es.py` trocea por frases y avisa de cada llamada sospechosa.
- **Auditar un TTS con Whisper en tramos largos da falsos positivos.** El árbitro es la duración: en español la narración va a ~160 palabras por minuto.
- **Nunca narres la traducción literal**: obtienes exactamente el doblaje malo del que huías. El guion se reescribe para el oído.

## Licencia

MIT — ver [LICENSE](LICENSE).

Los modelos que usan tienen sus propias licencias: [whisper.cpp](https://github.com/ggerganov/whisper.cpp) (MIT) y [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0).
