"""Entrada/salida CSV (carga masiva y persistencia opcional).

Formato (UTF-8, con encabezado, separador coma):
    id,fecha_registro,solicitante,rol,tipo,descripcion,estado

* id            opcional (vacío = asignar automáticamente)
* fecha_registro opcional, 'AAAA-MM-DD HH:MM:SS' (vacío = ahora)
* solicitante, rol, tipo, descripcion  obligatorios
* estado        opcional (vacío = PENDIENTE)

Las filas inválidas no detienen la carga: se informan con su número de línea.
Las descripciones con comas deben ir entre comillas dobles (estándar CSV).
"""
import csv

from .errores import ErrorSoporte
from .solicitud import parsear_fecha, FORMATO_FECHA, PENDIENTE

COLUMNAS = ["id", "fecha_registro", "solicitante", "rol", "tipo",
            "descripcion", "estado"]
OBLIGATORIAS = {"solicitante", "rol", "tipo", "descripcion"}


def cargar_csv(sistema, ruta):
    """Carga solicitudes desde un CSV. Devuelve (cargadas, errores) donde
    errores es una lista de (nº de línea, mensaje). Costo: O(m log n)
    para m filas."""
    cargadas = 0
    errores = []
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        lector = csv.DictReader(f)
        faltan = OBLIGATORIAS - set(lector.fieldnames or [])
        if faltan:
            raise ErrorSoporte(
                "el archivo no tiene las columnas obligatorias: "
                + ", ".join(sorted(faltan)))
        for fila in lector:
            linea = lector.line_num
            try:
                texto_id = (fila.get("id") or "").strip()
                if texto_id:
                    try:
                        id = int(texto_id)
                    except ValueError:
                        raise ErrorSoporte(
                            f"identificador inválido '{texto_id}'")
                else:
                    id = None
                texto_fecha = (fila.get("fecha_registro") or "").strip()
                fecha = parsear_fecha(texto_fecha) if texto_fecha else None
                estado = (fila.get("estado") or "").strip() or PENDIENTE
                sistema.registrar(
                    solicitante=fila.get("solicitante"),
                    tipo=fila.get("tipo"),
                    descripcion=fila.get("descripcion"),
                    rol=fila.get("rol"),
                    id=id, fecha=fecha, estado=estado)
                cargadas += 1
            except (ErrorSoporte, ValueError) as e:
                errores.append((linea, str(e)))
    return cargadas, errores


def guardar_csv(sistema, ruta):
    """Guarda todas las solicitudes (orden de registro). O(n)."""
    n = 0
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(COLUMNAS)
        for s in sistema.listar_por_fecha():
            escritor.writerow([s.id, s.fecha.strftime(FORMATO_FECHA),
                               s.solicitante, s.rol, s.tipo,
                               s.descripcion, s.estado])
            n += 1
    return n
