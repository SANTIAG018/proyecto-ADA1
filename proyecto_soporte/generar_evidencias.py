"""Ejecuta sesiones de consola con entradas predefinidas y guarda la
transcripción (con las respuestas visibles) en evidencias/sesion_*.txt.

Uso:  python generar_evidencias.py
"""
import os
import sys

from soporte.archivos import cargar_csv
from soporte.consola import Consola
from soporte.sistema import SistemaSoporte

RAIZ = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(RAIZ, "evidencias")
EJEMPLO = os.path.join("datos", "solicitudes_ejemplo.csv")
ERRORES = os.path.join("datos", "solicitudes_errores.csv")


def sesion(nombre, entradas, mostrar_menu=False):
    lineas = []
    it = iter(entradas)

    def salida(texto=""):
        texto = str(texto)
        if not mostrar_menu and texto.startswith("\n====="):
            return
        lineas.append(texto)

    def entrada(mensaje):
        try:
            r = next(it)
        except StopIteration:
            raise EOFError
        lineas.append(f"{mensaje}{r}")
        return r

    os.chdir(RAIZ)
    Consola(SistemaSoporte(), entrada, salida).ejecutar()
    texto = "\n".join(lineas) + "\n"
    with open(os.path.join(SALIDA, nombre), "w", encoding="utf-8") as f:
        f.write(texto)
    return texto


def main():
    os.makedirs(SALIDA, exist_ok=True)
    # 1) Flujo normal: carga, consulta, atención FIFO, cambios, cancelación.
    sesion("sesion_1_flujo_normal.txt", [
        "10", EJEMPLO,
        "9",
        "2", "105",
        "5", "5",                       # atiende 105 y 106 (FIFO)
        "3", "105", "resuelta",
        "4", "107",
        "1", "Rosa Medina", "estudiante", "equipos",
        "Monitor sin imagen en sala 5", "",
        "6", "pendiente",
        "9", "0"])
    # 2) Casos de error de operaciones.
    sesion("sesion_2_errores_operaciones.txt", [
        "10", EJEMPLO,
        "2", "999",                     # id inexistente
        "2", "abc",                     # id no numérico
        "1", "Ana", "estudiante", "equipos", "Falla duplicada", "101",
        "3", "101", "pendiente",        # cerrada: no admite cambios
        "3", "105", "resuelta",         # pendiente -> resuelta no permitido
        "4", "101",                     # cancelar una resuelta
        "4", "109",                     # cancelar una ya cancelada
        "3", "105", "archivada",        # estado inexistente
        "1", "", "estudiante", "equipos", "x", "",      # solicitante vacío
        "1", "Ana", "estudiante", "impresion", "x", "",  # tipo inválido
        "1", "Ana", "estudiante", "equipos", "x", "-4",  # id negativo
        "42", "10", "no_existe.csv",
        "0"])
    # 3) Cola vacía y sistema vacío.
    sesion("sesion_3_sistema_vacio.txt", [
        "9", "5", "6", "pendiente", "7", "8", "2", "1", "0"])
    # 4) Carga con filas erróneas.
    sesion("sesion_4_carga_con_errores.txt", [
        "10", ERRORES, "7", "9", "0"])
    # 5) Listados ordenados.
    sesion("sesion_5_listados.txt", [
        "10", EJEMPLO, "7", "8", "6", "en atención", "6", "cancelada",
        "0"])
    print("Evidencias generadas en", SALIDA)


if __name__ == "__main__":
    sys.exit(main())
