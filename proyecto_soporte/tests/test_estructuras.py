"""Pruebas de las estructuras de datos implementadas a mano."""
import math
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from soporte.arbol_rojinegro import ArbolRojinegro
from soporte.lista_enlazada import ListaDoble


class PruebasArbol(unittest.TestCase):
    def test_vacio(self):
        a = ArbolRojinegro()
        self.assertEqual(len(a), 0)
        self.assertIsNone(a.buscar(1))
        self.assertEqual(list(a.en_orden()), [])
        a.validar()

    def test_un_elemento(self):
        a = ArbolRojinegro()
        self.assertTrue(a.insertar(5, "x"))
        self.assertEqual(a.buscar(5), "x")
        a.validar()

    def test_duplicado_no_se_inserta(self):
        a = ArbolRojinegro()
        self.assertTrue(a.insertar(1, "a"))
        self.assertFalse(a.insertar(1, "b"))
        self.assertEqual(a.buscar(1), "a")
        self.assertEqual(len(a), 1)

    def test_orden_ascendente_descendente_y_aleatorio(self):
        for datos in (list(range(500)), list(range(500, 0, -1)),
                      random.Random(1).sample(range(10000), 500)):
            a = ArbolRojinegro()
            for k in datos:
                a.insertar(k, k * 2)
                a.validar()                     # invariantes en cada paso
            self.assertEqual([k for k, _ in a.en_orden()], sorted(datos))
            for k in datos:
                self.assertEqual(a.buscar(k), k * 2)
            self.assertIsNone(a.buscar(-1))

    def test_altura_logaritmica_peor_caso_secuencial(self):
        """Insertar claves ordenadas degeneraría un ABB simple en lista
        (altura n); el árbol rojinegro garantiza altura <= 2 log2(n+1)."""
        n = 20000
        a = ArbolRojinegro()
        for k in range(n):
            a.insertar(k, k)
        self.assertLessEqual(a.altura(), 2 * math.log2(n + 1))
        a.validar()

    def test_claves_tupla(self):
        a = ArbolRojinegro()
        for k in [(3, 1), (1, 2), (1, 1), (2, 9)]:
            a.insertar(k, k)
        self.assertEqual([k for k, _ in a.en_orden()],
                         [(1, 1), (1, 2), (2, 9), (3, 1)])


class PruebasLista(unittest.TestCase):
    def test_fifo(self):
        l = ListaDoble()
        self.assertTrue(l.esta_vacia())
        self.assertIsNone(l.quitar_primero())
        for i in range(5):
            l.agregar_final(i)
        self.assertEqual(len(l), 5)
        self.assertEqual(l.ver_primero(), 0)
        self.assertEqual([l.quitar_primero() for _ in range(5)],
                         [0, 1, 2, 3, 4])
        self.assertTrue(l.esta_vacia())

    def test_quitar_nodo_cabeza_medio_y_cola(self):
        l = ListaDoble()
        nodos = [l.agregar_final(i) for i in range(5)]
        l.quitar_nodo(nodos[2])          # medio
        l.quitar_nodo(nodos[0])          # cabeza
        l.quitar_nodo(nodos[4])          # cola
        self.assertEqual(list(l), [1, 3])
        self.assertEqual(len(l), 2)
        l.agregar_final(9)
        self.assertEqual(list(l), [1, 3, 9])

    def test_quitar_unico_y_reusar(self):
        l = ListaDoble()
        n = l.agregar_final("a")
        l.quitar_nodo(n)
        self.assertEqual(len(l), 0)
        self.assertEqual(list(l), [])
        l.agregar_final("b")
        self.assertEqual(list(l), ["b"])


if __name__ == "__main__":
    unittest.main()
