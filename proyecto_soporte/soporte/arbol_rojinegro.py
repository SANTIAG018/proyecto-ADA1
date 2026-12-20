"""Árbol rojinegro (red-black tree) implementado manualmente.

Se usa como índice ordenado: clave -> valor.  Soporta inserción y búsqueda
en O(log n) y recorrido en orden (inorden) en O(n) sin recursión ni pilas
auxiliares (se usan los punteros al padre para encontrar el sucesor).

No se implementa eliminación porque el sistema nunca borra solicitudes:
conserva el historial hasta su cierre (resuelta / cancelada).

Propiedades que se mantienen (CLRS, cap. 13):
  1. Cada nodo es rojo o negro.
  2. La raíz es negra.
  3. Las hojas (centinela NIL) son negras.
  4. Un nodo rojo solo tiene hijos negros.
  5. Todo camino de un nodo a sus hojas descendientes tiene el mismo
     número de nodos negros.
Consecuencia: altura <= 2 * log2(n + 1).
"""

ROJO = True
NEGRO = False


class _Nodo:
    __slots__ = ("clave", "valor", "color", "izq", "der", "padre")

    def __init__(self, clave, valor, color):
        self.clave = clave
        self.valor = valor
        self.color = color
        self.izq = None
        self.der = None
        self.padre = None


class ArbolRojinegro:
    def __init__(self):
        # Centinela NIL compartido por todas las hojas (negro).
        self._nil = _Nodo(None, None, NEGRO)
        self._nil.izq = self._nil.der = self._nil.padre = self._nil
        self._raiz = self._nil
        self._tamano = 0

    # ------------------------------------------------------------ utilidades
    def __len__(self):
        return self._tamano

    def __contains__(self, clave):
        return self._buscar_nodo(clave) is not self._nil

    # -------------------------------------------------------------- búsqueda
    def _buscar_nodo(self, clave):
        x = self._raiz
        while x is not self._nil:
            if clave < x.clave:
                x = x.izq
            elif x.clave < clave:
                x = x.der
            else:
                return x
        return self._nil

    def buscar(self, clave, defecto=None):
        """Devuelve el valor asociado a la clave o `defecto`. O(log n)."""
        nodo = self._buscar_nodo(clave)
        return defecto if nodo is self._nil else nodo.valor

    # ------------------------------------------------------------- rotaciones
    def _rotar_izq(self, x):
        y = x.der
        x.der = y.izq
        if y.izq is not self._nil:
            y.izq.padre = x
        y.padre = x.padre
        if x.padre is self._nil:
            self._raiz = y
        elif x is x.padre.izq:
            x.padre.izq = y
        else:
            x.padre.der = y
        y.izq = x
        x.padre = y

    def _rotar_der(self, x):
        y = x.izq
        x.izq = y.der
        if y.der is not self._nil:
            y.der.padre = x
        y.padre = x.padre
        if x.padre is self._nil:
            self._raiz = y
        elif x is x.padre.der:
            x.padre.der = y
        else:
            x.padre.izq = y
        y.der = x
        x.padre = y

    # -------------------------------------------------------------- inserción
    def insertar(self, clave, valor):
        """Inserta (clave, valor). Devuelve False si la clave ya existía
        (no modifica el árbol) y True si se insertó. O(log n)."""
        y = self._nil
        x = self._raiz
        while x is not self._nil:
            y = x
            if clave < x.clave:
                x = x.izq
            elif x.clave < clave:
                x = x.der
            else:
                return False
        z = _Nodo(clave, valor, ROJO)
        z.izq = z.der = self._nil
        z.padre = y
        if y is self._nil:
            self._raiz = z
        elif clave < y.clave:
            y.izq = z
        else:
            y.der = z
        self._tamano += 1
        self._reparar_insercion(z)
        return True

    def _reparar_insercion(self, z):
        while z.padre.color == ROJO:
            abuelo = z.padre.padre
            if z.padre is abuelo.izq:
                tio = abuelo.der
                if tio.color == ROJO:               # caso 1: recolorear
                    z.padre.color = NEGRO
                    tio.color = NEGRO
                    abuelo.color = ROJO
                    z = abuelo
                else:
                    if z is z.padre.der:            # caso 2: rotación doble
                        z = z.padre
                        self._rotar_izq(z)
                    z.padre.color = NEGRO           # caso 3
                    z.padre.padre.color = ROJO
                    self._rotar_der(z.padre.padre)
            else:
                tio = abuelo.izq
                if tio.color == ROJO:
                    z.padre.color = NEGRO
                    tio.color = NEGRO
                    abuelo.color = ROJO
                    z = abuelo
                else:
                    if z is z.padre.izq:
                        z = z.padre
                        self._rotar_der(z)
                    z.padre.color = NEGRO
                    z.padre.padre.color = ROJO
                    self._rotar_izq(z.padre.padre)
        self._raiz.color = NEGRO

    # ------------------------------------------------------------- recorridos
    def _minimo(self, x):
        while x.izq is not self._nil:
            x = x.izq
        return x

    def _sucesor(self, x):
        if x.der is not self._nil:
            return self._minimo(x.der)
        y = x.padre
        while y is not self._nil and x is y.der:
            x = y
            y = y.padre
        return y

    def en_orden(self):
        """Genera los pares (clave, valor) en orden ascendente de clave.
        O(n) en total y O(1) de memoria adicional."""
        if self._raiz is self._nil:
            return
        nodo = self._minimo(self._raiz)
        while nodo is not self._nil:
            yield nodo.clave, nodo.valor
            nodo = self._sucesor(nodo)

    # ------------------------------------------------------------ diagnóstico
    def altura(self):
        """Altura del árbol (nº de nodos en el camino más largo). O(n)."""
        def alt(nodo):
            if nodo is self._nil:
                return 0
            return 1 + max(alt(nodo.izq), alt(nodo.der))
        return alt(self._raiz)

    def validar(self):
        """Verifica las propiedades del árbol rojinegro y del ABB.
        Lanza AssertionError si alguna falla. Devuelve la altura negra."""
        assert self._raiz.color == NEGRO, "la raíz debe ser negra"
        assert self._nil.color == NEGRO, "NIL debe ser negro"

        def revisar(nodo, minimo, maximo):
            if nodo is self._nil:
                return 1
            if minimo is not None:
                assert minimo < nodo.clave, "viola orden ABB"
            if maximo is not None:
                assert nodo.clave < maximo, "viola orden ABB"
            if nodo.color == ROJO:
                assert nodo.izq.color == NEGRO and nodo.der.color == NEGRO, \
                    "nodo rojo con hijo rojo"
            if nodo.izq is not self._nil:
                assert nodo.izq.padre is nodo, "puntero padre incorrecto"
            if nodo.der is not self._nil:
                assert nodo.der.padre is nodo, "puntero padre incorrecto"
            bi = revisar(nodo.izq, minimo, nodo.clave)
            bd = revisar(nodo.der, nodo.clave, maximo)
            assert bi == bd, "altura negra distinta"
            return bi + (1 if nodo.color == NEGRO else 0)

        return revisar(self._raiz, None, None)
