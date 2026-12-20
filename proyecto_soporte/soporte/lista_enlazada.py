"""Lista doblemente enlazada implementada manualmente.

Se usa como cola FIFO (push_back / pop_front) y además permite quitar un
nodo arbitrario en O(1) cuando se tiene una referencia directa al nodo.
Esto es lo que permite cancelar una solicitud pendiente sin recorrer la cola.
"""


class Nodo:
    __slots__ = ("valor", "ant", "sig")

    def __init__(self, valor):
        self.valor = valor
        self.ant = None
        self.sig = None


class ListaDoble:
    def __init__(self):
        self._cabeza = None
        self._cola = None
        self._tamano = 0

    def __len__(self):
        return self._tamano

    def esta_vacia(self):
        return self._tamano == 0

    def agregar_final(self, valor):
        """Encola al final. O(1). Devuelve el nodo creado."""
        nodo = Nodo(valor)
        if self._cola is None:
            self._cabeza = self._cola = nodo
        else:
            nodo.ant = self._cola
            self._cola.sig = nodo
            self._cola = nodo
        self._tamano += 1
        return nodo

    def ver_primero(self):
        """Valor del frente sin quitarlo. O(1). None si está vacía."""
        return None if self._cabeza is None else self._cabeza.valor

    def quitar_primero(self):
        """Desencola el frente. O(1). Devuelve el valor (None si vacía)."""
        if self._cabeza is None:
            return None
        nodo = self._cabeza
        self.quitar_nodo(nodo)
        return nodo.valor

    def quitar_nodo(self, nodo):
        """Desenlaza un nodo que pertenece a esta lista. O(1)."""
        if nodo.ant is None:
            self._cabeza = nodo.sig
        else:
            nodo.ant.sig = nodo.sig
        if nodo.sig is None:
            self._cola = nodo.ant
        else:
            nodo.sig.ant = nodo.ant
        nodo.ant = nodo.sig = None
        self._tamano -= 1

    def __iter__(self):
        """Recorre de la cabeza a la cola. O(n) en total."""
        nodo = self._cabeza
        while nodo is not None:
            yield nodo.valor
            nodo = nodo.sig
