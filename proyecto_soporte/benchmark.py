"""Medición empírica de las operaciones principales.

Uso:  python benchmark.py
Genera evidencias/benchmark.csv y, si hay matplotlib, evidencias/*.png.
Tiempos por operación en microsegundos (promedio sobre n operaciones).
"""
import csv
import math
import os
import random
import time
import tracemalloc
from datetime import datetime, timedelta

from soporte.sistema import SistemaSoporte
from soporte.solicitud import EN_ATENCION

TAMANOS = [1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000]
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "evidencias")
T0 = datetime(2026, 8, 1)


def llenar(n, rnd):
    s = SistemaSoporte()
    ids = rnd.sample(range(1, 10 * n), n)       # ids desordenados
    t = time.perf_counter()
    for i, id in enumerate(ids):
        s.registrar("Usuario", "SOFTWARE", "caso de prueba", "ESTUDIANTE",
                    id=id, fecha=T0 + timedelta(seconds=i))
    return s, ids, (time.perf_counter() - t) / n * 1e6


def medir(n, semilla=7):
    rnd = random.Random(semilla)
    s, ids, t_reg = llenar(n, rnd)
    fila = {"n": n, "registrar_us": t_reg}

    muestra = [rnd.choice(ids) for _ in range(n)]
    t = time.perf_counter()
    for id in muestra:
        s.consultar(id)
    fila["consultar_us"] = (time.perf_counter() - t) / n * 1e6

    k = n // 2
    t = time.perf_counter()
    for _ in range(k):
        s.siguiente_pendiente()
    fila["siguiente_us"] = (time.perf_counter() - t) / k * 1e6

    restantes = [x.id for x in s.listar_por_estado("PENDIENTE")]
    rnd.shuffle(restantes)
    c = len(restantes) // 2
    t = time.perf_counter()
    for id in restantes[:c]:
        s.cancelar(id)
    fila["cancelar_us"] = (time.perf_counter() - t) / c * 1e6

    t = time.perf_counter()
    s.listar_por_id()
    fila["listar_id_ms"] = (time.perf_counter() - t) * 1e3
    t = time.perf_counter()
    s.listar_por_fecha()
    fila["listar_fecha_ms"] = (time.perf_counter() - t) * 1e3
    t = time.perf_counter()
    s.listar_por_estado("CANCELADA")
    fila["listar_estado_ms"] = (time.perf_counter() - t) * 1e3
    t = time.perf_counter()
    for _ in range(10000):
        s.resumen()
    fila["resumen_us"] = (time.perf_counter() - t) / 10000 * 1e6

    fila["altura_arbol"] = s._por_id.altura()
    fila["cota_2log2"] = 2 * math.log2(n + 1)
    return fila


def memoria(n=20000):
    tracemalloc.start()
    base = tracemalloc.take_snapshot()
    s, _, _ = llenar(n, random.Random(1))
    actual = tracemalloc.take_snapshot()
    total = sum(e.size_diff for e in actual.compare_to(base, "filename"))
    tracemalloc.stop()
    return total / n


def main():
    os.makedirs(SALIDA, exist_ok=True)
    filas = []
    cab = None
    for n in TAMANOS:
        f = medir(n)
        filas.append(f)
        if cab is None:
            cab = list(f)
            print("  ".join(f"{c:>15}" for c in cab))
        print("  ".join(f"{v:>15.3f}" if isinstance(v, float)
                        else f"{v:>15}" for v in f.values()))
    with open(os.path.join(SALIDA, "benchmark.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cab)
        w.writeheader()
        w.writerows(filas)
    b = memoria()
    print(f"\nMemoria aproximada por solicitud registrada: {b:.0f} bytes")
    with open(os.path.join(SALIDA, "memoria.txt"), "w") as fh:
        fh.write(f"{b:.0f}\n")


if __name__ == "__main__":
    main()
