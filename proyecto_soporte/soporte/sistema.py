"""Núcleo del sistema: coordina las estructuras de datos.

Estructuras y su rol
--------------------
* `_por_id`    ArbolRojinegro  clave = id                 -> consulta por id,
                               validación de duplicados y listado por id.
* `_por_fecha` ArbolRojinegro  clave = (fecha, nº orden)  -> listado por
                               fecha de registro (el nº de orden desempata).
* `_por_estado` 4 ListaDoble   una lista por estado.  La de PENDIENTE es la
                               cola FIFO de atención.  Cada solicitud guarda
                               su nodo, de modo que moverla de estado
                               (o cancelarla) cuesta O(1).

Política de atención: orden de llegada (FIFO).  La siguiente solicitud a
atender es la pendiente más antigua en la cola.

Sea n = número de solicitudes registradas y k = tamaño del resultado.
"""
from datetime import datetime

from .arbol_rojinegro import ArbolRojinegro
from .lista_enlazada import ListaDoble
from .errores import (DatosInvalidos, IdDuplicado, SolicitudNoEncontrada,
                      TransicionInvalida, SinPendientes)
from .solicitud import (Solicitud, ESTADOS, PENDIENTE, EN_ATENCION,
                        CANCELADA, TRANSICIONES, TIPOS, ROLES,
                        MAX_DESCRIPCION, NOMBRE_ESTADO, normalizar)


class SistemaSoporte:
    def __init__(self):
        self._por_id = ArbolRojinegro()
        self._por_fecha = ArbolRojinegro()
        self._por_estado = {e: ListaDoble() for e in ESTADOS}
        self._proximo_id = 1      # siguiente id automático
        self._secuencia = 0       # nº de orden de registro

    # ---------------------------------------------------------- validaciones
    @staticmethod
    def _validar_id(id):
        if isinstance(id, bool) or not isinstance(id, int) or id <= 0:
            raise DatosInvalidos(
                f"identificador inválido '{id}': debe ser un entero positivo")
        return id

    @staticmethod
    def _validar_estado(estado):
        est = normalizar(estado)
        if est not in ESTADOS:
            raise DatosInvalidos(
                f"estado inválido '{estado}'. Opciones: "
                + ", ".join(NOMBRE_ESTADO[e] for e in ESTADOS))
        return est

    # -------------------------------------------------------------- registrar
    def registrar(self, solicitante, tipo, descripcion, rol="ESTUDIANTE",
                  id=None, fecha=None, estado=PENDIENTE):
        """Registra una nueva solicitud. O(log n).

        - `id=None`: se asigna automáticamente (siguiente libre).
        - `id=int`:  se valida que no exista (IdDuplicado si existe).
        - `fecha=None`: se usa la fecha/hora actual.
        - `estado`: normalmente PENDIENTE; otro valor solo se usa al
          importar datos históricos desde archivo.
        """
        solicitante = (solicitante or "").strip()
        descripcion = (descripcion or "").strip()
        tipo = normalizar(tipo or "")
        rol = normalizar(rol or "")
        estado = self._validar_estado(estado)
        if not solicitante:
            raise DatosInvalidos("el solicitante no puede estar vacío")
        if tipo not in TIPOS:
            raise DatosInvalidos(
                f"tipo inválido '{tipo}'. Opciones: " + ", ".join(TIPOS))
        if rol not in ROLES:
            raise DatosInvalidos(
                f"rol inválido '{rol}'. Opciones: " + ", ".join(ROLES))
        if not descripcion:
            raise DatosInvalidos("la descripción no puede estar vacía")
        if len(descripcion) > MAX_DESCRIPCION:
            raise DatosInvalidos(
                f"la descripción excede {MAX_DESCRIPCION} caracteres")
        if fecha is None:
            fecha = datetime.now().replace(microsecond=0)
        elif not isinstance(fecha, datetime):
            raise DatosInvalidos("la fecha debe ser un datetime")

        if id is None:
            id = self._proximo_id            # siempre libre (ver abajo)
        else:
            self._validar_id(id)
            if id in self._por_id:           # O(log n)
                raise IdDuplicado(f"ya existe una solicitud con id {id}")

        sol = Solicitud(id, fecha, solicitante, rol, tipo, descripcion,
                        estado, self._secuencia)
        self._por_id.insertar(id, sol)                          # O(log n)
        self._por_fecha.insertar((fecha, self._secuencia), sol)  # O(log n)
        sol._nodo = self._por_estado[estado].agregar_final(sol)  # O(1)
        self._secuencia += 1
        if id >= self._proximo_id:
            self._proximo_id = id + 1
        return sol

    # --------------------------------------------------------------- consultar
    def consultar(self, id):
        """Devuelve la solicitud con ese id. O(log n)."""
        self._validar_id(id)
        sol = self._por_id.buscar(id)
        if sol is None:
            raise SolicitudNoEncontrada(f"no existe la solicitud con id {id}")
        return sol

    # ------------------------------------------------------- cambios de estado
    def _mover(self, sol, nuevo):
        """Mueve la solicitud a la lista del nuevo estado. O(1)."""
        self._por_estado[sol.estado].quitar_nodo(sol._nodo)
        sol.estado = nuevo
        sol._nodo = self._por_estado[nuevo].agregar_final(sol)

    def cambiar_estado(self, id, nuevo_estado):
        """Cambia el estado respetando las transiciones válidas.
        O(log n) por la búsqueda + O(1) por el movimiento."""
        nuevo = self._validar_estado(nuevo_estado)
        sol = self.consultar(id)
        if nuevo == sol.estado:
            raise TransicionInvalida(
                f"la solicitud {id} ya está en estado "
                f"{NOMBRE_ESTADO[nuevo]}")
        if nuevo not in TRANSICIONES[sol.estado]:
            if not TRANSICIONES[sol.estado]:
                raise TransicionInvalida(
                    f"la solicitud {id} está cerrada "
                    f"({NOMBRE_ESTADO[sol.estado]}) y no admite cambios")
            raise TransicionInvalida(
                f"transición no permitida: {NOMBRE_ESTADO[sol.estado]} -> "
                f"{NOMBRE_ESTADO[nuevo]}. Desde "
                f"{NOMBRE_ESTADO[sol.estado]} solo se puede pasar a: "
                + ", ".join(NOMBRE_ESTADO[e]
                            for e in TRANSICIONES[sol.estado]))
        self._mover(sol, nuevo)
        return sol

    def cancelar(self, id):
        """Cancela una solicitud no resuelta. O(log n)."""
        sol = self.consultar(id)
        if sol.estado == CANCELADA:
            raise TransicionInvalida(f"la solicitud {id} ya está cancelada")
        if sol.estado not in (PENDIENTE, EN_ATENCION):
            raise TransicionInvalida(
                f"la solicitud {id} ya fue resuelta y no puede cancelarse")
        self._mover(sol, CANCELADA)
        return sol

    # ----------------------------------------------------------- siguiente
    def siguiente_pendiente(self):
        """Política FIFO: toma la pendiente más antigua y la pasa a
        EN_ATENCION. O(1)."""
        sol = self._por_estado[PENDIENTE].ver_primero()
        if sol is None:
            raise SinPendientes("no hay solicitudes pendientes")
        self._mover(sol, EN_ATENCION)
        return sol

    def ver_siguiente(self):
        """Consulta cuál sería la siguiente sin modificar nada. O(1)."""
        return self._por_estado[PENDIENTE].ver_primero()

    # ------------------------------------------------------------- listados
    def listar_por_estado(self, estado):
        """Solicitudes de un estado, en orden de llegada a ese estado.
        O(k)."""
        est = self._validar_estado(estado)
        return list(self._por_estado[est])

    def listar_por_id(self):
        """Todas las solicitudes ordenadas por id (recorrido inorden).
        O(n)."""
        return [s for _, s in self._por_id.en_orden()]

    def listar_por_fecha(self):
        """Todas las solicitudes ordenadas por fecha de registro. O(n)."""
        return [s for _, s in self._por_fecha.en_orden()]

    # --------------------------------------------------------------- resumen
    def resumen(self):
        """Total y cantidad por estado. O(1) (|estados| = 4 constante)."""
        por_estado = {e: len(self._por_estado[e]) for e in ESTADOS}
        return {"total": len(self._por_id), "por_estado": por_estado}

    def __len__(self):
        return len(self._por_id)

    # ---------------------------------------------------- diagnóstico/pruebas
    def verificar_invariantes(self):
        """Comprueba la consistencia entre todas las estructuras."""
        self._por_id.validar()
        self._por_fecha.validar()
        suma = sum(len(l) for l in self._por_estado.values())
        assert suma == len(self._por_id) == len(self._por_fecha), \
            "tamaños inconsistentes"
        for est, lista in self._por_estado.items():
            for sol in lista:
                assert sol.estado == est, "solicitud en lista equivocada"
                assert sol._nodo.valor is sol, "nodo desincronizado"
        return True
