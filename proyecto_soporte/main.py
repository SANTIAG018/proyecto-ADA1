"""Punto de entrada.

Uso:
    python main.py                       menú interactivo, sistema vacío
    python main.py --cargar datos/solicitudes_ejemplo.csv
"""
import argparse
import sys

from soporte.archivos import cargar_csv
from soporte.consola import Consola
from soporte.errores import ErrorSoporte
from soporte.sistema import SistemaSoporte


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Gestión de solicitudes de soporte técnico")
    parser.add_argument("--cargar", metavar="ARCHIVO.csv",
                        help="carga solicitudes desde un CSV al iniciar")
    args = parser.parse_args()

    sistema = SistemaSoporte()
    if args.cargar:
        try:
            n, errores = cargar_csv(sistema, args.cargar)
        except (OSError, ErrorSoporte) as e:
            print(f"✖ No se pudo cargar '{args.cargar}': {e}")
            return 1
        print(f"✔ {n} solicitudes cargadas, {len(errores)} filas con error.")
        for linea, msg in errores:
            print(f"  línea {linea}: {msg}")
    Consola(sistema).ejecutar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
