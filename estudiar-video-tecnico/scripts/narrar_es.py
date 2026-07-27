#!/usr/bin/env python3
"""Narra un guion en español con Kokoro-82M.

Uso:  ~/.venvs/kokoro/bin/python narrar_es.py GUION.txt [voz] [--muestras]

  GUION.txt   texto con párrafos separados por línea en blanco.
              Los que empiecen por "Parte " o "Repaso final" llevan pausa larga.
  voz         em_alex (por defecto) | em_santa | ef_dora
  --muestras  en vez de narrar el guion, genera una muestra corta de las tres
              voces en ~/Downloads/muestras-voz/ para que el usuario elija.

Salida: GUION-<voz>.wav junto al guion.

CLAVE: trocea por frases a propósito. Si se le pasa un párrafo largo, Kokoro lo
divide internamente y a veces DUPLICA frases. Cada llamada debe devolver
exactamente 1 segmento; si devuelve más, imprime AVISO y ese trozo es sospechoso.
"""
import os
import re
import sys
import warnings

warnings.filterwarnings("ignore")

import numpy as np
import soundfile as sf
from kokoro import KPipeline

SR = 24000
MAXLEN = 190          # caracteres por trozo; por encima, Kokoro parte por su cuenta
PAUSA_PARTE = 1.10    # antes de un encabezado de parte
PAUSA_PARRAFO = 0.40
PAUSA_TROZO = 0.16
VOCES = ["em_alex", "em_santa", "ef_dora"]


def sil(seg):
    return np.zeros(int(SR * seg), dtype=np.float32)


def trozos(parrafo):
    """Divide en frases y las reagrupa en bloques de hasta MAXLEN caracteres."""
    salida, actual = [], ""
    for frase in re.split(r"(?<=[.:?!])\s+", parrafo):
        frase = frase.strip()
        if not frase:
            continue
        if actual and len(actual) + len(frase) + 1 > MAXLEN:
            salida.append(actual)
            actual = frase
        else:
            actual = f"{actual} {frase}".strip()
    if actual:
        salida.append(actual)
    return salida


def pipeline():
    return KPipeline(lang_code="e", repo_id="hexgrad/Kokoro-82M")


def muestras():
    """Muestra corta de cada voz, para elegir antes de narrar 35 minutos."""
    destino = os.path.expanduser("~/Downloads/muestras-voz")
    os.makedirs(destino, exist_ok=True)
    texto = ("Esta es una muestra de la voz. Sirve para comprobar cómo suenan "
             "las palabras técnicas y los nombres propios antes de narrar el guion completo.")
    pipe = pipeline()
    for voz in VOCES:
        audio = np.concatenate([a for _, _, a in pipe(texto, voice=voz, speed=1.0)])
        sf.write(os.path.join(destino, f"{voz}.wav"), audio, SR)
        print(f"ok {voz} · {len(audio)/SR:.1f} s")
    print(f"LISTO muestras en {destino}")


def narrar(ruta_guion, voz):
    parrafos = [p.strip() for p in open(ruta_guion).read().split("\n\n") if p.strip()]
    pipe = pipeline()
    piezas, n = [], 0
    for i, parrafo in enumerate(parrafos):
        if re.match(r"^(Parte |Repaso final)", parrafo):
            piezas.append(sil(PAUSA_PARTE))
        elif i:
            piezas.append(sil(PAUSA_PARRAFO))
        for j, trozo in enumerate(trozos(parrafo)):
            if j:
                piezas.append(sil(PAUSA_TROZO))
            segmentos = [a for _, _, a in pipe(trozo, voice=voz, speed=1.0)]
            if len(segmentos) != 1:
                print(f"AVISO párrafo {i+1} trozo {j+1}: {len(segmentos)} segmentos "
                      f"(riesgo de duplicación) -> {trozo[:60]!r}", flush=True)
            if not segmentos:
                continue
            piezas.append(np.concatenate(segmentos))
            n += 1
        if (i + 1) % 25 == 0:
            mins = sum(len(x) for x in piezas) / SR / 60
            print(f"{i+1}/{len(parrafos)} párrafos · {mins:.1f} min", flush=True)

    audio = np.concatenate(piezas)
    salida = re.sub(r"\.txt$", "", ruta_guion) + f"-{voz}.wav"
    sf.write(salida, audio, SR)
    print(f"LISTO {salida} · {n} trozos · {len(audio)/SR/60:.1f} min", flush=True)


if __name__ == "__main__":
    if "--muestras" in sys.argv:
        muestras()
    elif len(sys.argv) < 2:
        sys.exit(__doc__)
    else:
        voz = sys.argv[2] if len(sys.argv) > 2 else "em_alex"
        narrar(sys.argv[1], voz)
