"""Resumidor extractivo de texto (sin IA).

Lee archivos de texto desde la carpeta "TextosAResumir", genera un
resumen de cada uno basado en frecuencia de palabras y lo guarda en
"TextosResumidos".
"""

import os
import re
import string
from pathlib import Path

CARPETA_ENTRADA = "TextosAResumir"
CARPETA_SALIDA = "TextosResumidos"
EXTENSIONES_VALIDAS = {".txt", ".md"}
CANTIDAD_ORACIONES_RESUMEN = 3

PALABRAS_VACIAS = {
    "el", "la", "los", "las", "un", "una", "unos", "unas", "de", "del",
    "a", "ante", "bajo", "con", "contra", "en", "entre", "hacia", "hasta",
    "para", "por", "según", "sin", "sobre", "tras", "y", "o", "que", "se",
    "su", "sus", "es", "son", "fue", "fueron", "ser", "está", "están",
    "como", "más", "pero", "no", "lo", "le", "les", "mi", "tu", "al",
    "este", "esta", "esto", "esos", "esas", "yo", "tú", "él", "ella",
    "nosotros", "ustedes", "ellos", "también", "muy", "ya", "si",
}


def dividir_en_oraciones(texto: str) -> list[str]:
    """Divide un texto en oraciones usando puntuación básica."""
    oraciones = re.split(r"(?<=[.!?])\s+", texto.strip())
    return [o.strip() for o in oraciones if o.strip()]


def limpiar_palabra(palabra: str) -> str:
    """Quita puntuación y pasa a minúsculas."""
    return palabra.strip(string.punctuation).lower()


def calcular_frecuencias(oraciones: list[str]) -> dict[str, int]:
    """Cuenta la frecuencia de cada palabra relevante en el texto."""
    frecuencias: dict[str, int] = {}
    for oracion in oraciones:
        for palabra in oracion.split():
            palabra_limpia = limpiar_palabra(palabra)
            if palabra_limpia and palabra_limpia not in PALABRAS_VACIAS:
                frecuencias[palabra_limpia] = frecuencias.get(palabra_limpia, 0) + 1
    return frecuencias


def puntuar_oraciones(oraciones: list[str], frecuencias: dict[str, int]) -> dict[int, float]:
    """Asigna un puntaje a cada oración según sus palabras clave."""
    puntajes: dict[int, float] = {}
    for i, oracion in enumerate(oraciones):
        palabras = [limpiar_palabra(p) for p in oracion.split()]
        palabras = [p for p in palabras if p]
        if not palabras:
            continue
        puntaje = sum(frecuencias.get(p, 0) for p in palabras) / len(palabras)
        puntajes[i] = puntaje
    return puntajes


def resumir_texto(texto: str, cantidad_oraciones: int = CANTIDAD_ORACIONES_RESUMEN) -> str:
    """Genera un resumen extractivo de un texto."""
    oraciones = dividir_en_oraciones(texto)
    if len(oraciones) <= cantidad_oraciones:
        return texto.strip()

    frecuencias = calcular_frecuencias(oraciones)
    puntajes = puntuar_oraciones(oraciones, frecuencias)

    mejores_indices = sorted(
        sorted(puntajes, key=lambda i: puntajes[i], reverse=True)[:cantidad_oraciones]
    )
    return " ".join(oraciones[i] for i in mejores_indices)


def obtener_archivos_a_resumir(carpeta: Path) -> list[Path]:
    """Devuelve los archivos con extensión válida dentro de la carpeta."""
    return [
        archivo for archivo in carpeta.iterdir()
        if archivo.is_file() and archivo.suffix.lower() in EXTENSIONES_VALIDAS
    ]


def procesar_archivo(archivo: Path, carpeta_salida: Path) -> None:
    """Lee, resume y guarda el resumen de un archivo."""
    try:
        texto = archivo.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        texto = archivo.read_text(encoding="latin-1")

    if not texto.strip():
        print(f"  Vacío, se omite: {archivo.name}")
        return

    resumen = resumir_texto(texto)

    destino = carpeta_salida / f"{archivo.stem}_resumen{archivo.suffix}"
    destino.write_text(resumen, encoding="utf-8")
    print(f"  Resumido: {archivo.name} -> {destino.name}")


def main() -> None:
    base = Path(__file__).resolve().parent
    carpeta_entrada = base / CARPETA_ENTRADA
    carpeta_salida = base / CARPETA_SALIDA

    if not carpeta_entrada.is_dir():
        print(f"No existe la carpeta de entrada: {carpeta_entrada}")
        return

    carpeta_salida.mkdir(exist_ok=True)

    archivos = obtener_archivos_a_resumir(carpeta_entrada)
    if not archivos:
        print(f"No hay archivos de texto en: {carpeta_entrada}")
        return

    print(f"Procesando {len(archivos)} archivo(s)...")
    for archivo in archivos:
        procesar_archivo(archivo, carpeta_salida)

    print("Listo.")


if __name__ == "__main__":
    main()
