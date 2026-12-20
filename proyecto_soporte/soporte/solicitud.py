"""Modelo de datos: la solicitud de soporte, sus estados y transiciones."""
import unicodedata
from datetime import datetime

# --- Estados -----------------------------------------------------------
PENDIENTE = "PENDIENTE"
EN_ATENCION = "EN_ATENCION"
RESUELTA = "RESUELTA"
CANCELADA = "CANCELADA"
ESTADOS = (PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA)

NOMBRE_ESTADO = {
    PENDIENTE: "Pendiente",
    EN_ATENCION: "En atención",
    RESUELTA: "Resuelta",
    CANCELADA: "Cancelada",
}

# Transiciones válidas (autómata de estados).
#   PENDIENTE   -> EN_ATENCION | CANCELADA
#   EN_ATENCION -> RESUELTA    | CANCELADA
#   RESUELTA y CANCELADA son estados finales (solicitud cerrada).
TRANSICIONES = {
    PENDIENTE: (EN_ATENCION, CANCELADA),
    EN_ATENCION: (RESUELTA, CANCELADA),
    RESUELTA: (),
    CANCELADA: (),
}

# --- Catálogos ---------------------------------------------------------
TIPOS = ("EQUIPOS", "CONECTIVIDAD", "PLATAFORMAS", "SOFTWARE")
ROLES = ("ESTUDIANTE", "PROFESOR", "FUNCIONARIO")

FORMATO_FECHA = "%Y-%m-%d %H:%M:%S"
_FORMATOS_ACEPTADOS = (FORMATO_FECHA, "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d %H:%M")

MAX_DESCRIPCION = 200


def normalizar(texto):
    """'en atención ' -> 'EN_ATENCION' (sin tildes, mayúsculas, con _)."""
    sin_tildes = "".join(
        c for c in unicodedata.normalize("NFD", str(texto))
        if unicodedata.category(c) != "Mn"
    )
    return "_".join(sin_tildes.strip().upper().split())


def parsear_fecha(texto):
    texto = str(texto).strip()
    for fmt in _FORMATOS_ACEPTADOS:
        try:
            return datetime.strptime(texto, fmt)
        except ValueError:
            pass
    raise ValueError(
        f"fecha inválida '{texto}' (use AAAA-MM-DD HH:MM:SS)")


class Solicitud:
    """Una solicitud de soporte técnico.

    Atributos obligatorios del enunciado: id, fecha de registro,
    solicitante, tipo, descripción y estado.  Atributo adicional: `rol`
    (estudiante / profesor / funcionario), que el enunciado menciona como
    origen de las solicitudes y permite estadísticas por tipo de usuario.

    `_nodo` es un campo interno: referencia al nodo de la lista de estado
    en la que está la solicitud, para poder moverla en O(1).
    `_orden` es el número de secuencia de registro (desempata fechas).
    """
    __slots__ = ("id", "fecha", "solicitante", "rol", "tipo",
                 "descripcion", "estado", "_nodo", "_orden")

    def __init__(self, id, fecha, solicitante, rol, tipo, descripcion,
                 estado=PENDIENTE, orden=0):
        self.id = id
        self.fecha = fecha
        self.solicitante = solicitante
        self.rol = rol
        self.tipo = tipo
        self.descripcion = descripcion
        self.estado = estado
        self._nodo = None
        self._orden = orden

    def __repr__(self):
        return (f"Solicitud(id={self.id}, estado={self.estado}, "
                f"solicitante={self.solicitante!r})")
