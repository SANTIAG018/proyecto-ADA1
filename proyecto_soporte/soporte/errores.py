"""Excepciones propias del sistema (una por tipo de error de negocio)."""


class ErrorSoporte(Exception):
    """Clase base de los errores del sistema."""


class DatosInvalidos(ErrorSoporte):
    """Algún dato de entrada no cumple las reglas de validación."""


class IdDuplicado(ErrorSoporte):
    """Ya existe una solicitud con ese identificador."""


class SolicitudNoEncontrada(ErrorSoporte):
    """No existe una solicitud con ese identificador."""


class TransicionInvalida(ErrorSoporte):
    """El cambio de estado solicitado no está permitido."""


class SinPendientes(ErrorSoporte):
    """No hay solicitudes pendientes por atender."""
