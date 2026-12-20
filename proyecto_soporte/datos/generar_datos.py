"""Genera un CSV grande (prueba de volumen) de forma reproducible.

Uso:  python datos/generar_datos.py [N] [semilla]
Escribe datos/solicitudes_volumen.csv con N solicitudes (por defecto 2000).
"""
import csv
import os
import random
import sys
from datetime import datetime, timedelta

N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 2026)
TIPOS = ["EQUIPOS", "CONECTIVIDAD", "PLATAFORMAS", "SOFTWARE"]
ROLES = ["ESTUDIANTE", "PROFESOR", "FUNCIONARIO"]
ESTADOS = ["PENDIENTE"] * 6 + ["EN_ATENCION"] * 2 + ["RESUELTA"] * 3 + ["CANCELADA"]
ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    "solicitudes_volumen.csv")
ids = random.sample(range(1, 10 * N), N)      # ids únicos y desordenados
t = datetime(2026, 8, 3, 7, 0, 0)
with open(ruta, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["id", "fecha_registro", "solicitante", "rol", "tipo",
                "descripcion", "estado"])
    for i in range(N):
        t += timedelta(minutes=random.randint(1, 15))
        w.writerow([ids[i], t.strftime("%Y-%m-%d %H:%M:%S"),
                    f"Usuario {i + 1}", random.choice(ROLES),
                    random.choice(TIPOS), f"Solicitud de prueba {i + 1}",
                    random.choice(ESTADOS)])
print(f"{N} solicitudes escritas en {ruta}")
