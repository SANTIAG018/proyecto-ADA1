"""Pruebas funcionales del sistema (casos normales, límite y de error)."""
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from soporte.archivos import cargar_csv, guardar_csv
from soporte.consola import Consola
from soporte.errores import (DatosInvalidos, IdDuplicado, SinPendientes,
                             SolicitudNoEncontrada, TransicionInvalida,
                             ErrorSoporte)
from soporte.sistema import SistemaSoporte
from soporte.solicitud import (PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA)

DATOS = os.path.join(os.path.dirname(__file__), "..", "datos")
T0 = datetime(2026, 11, 1, 8, 0, 0)


def nuevo(n=0):
    s = SistemaSoporte()
    for i in range(n):
        s.registrar(f"Usuario {i}", "SOFTWARE", f"caso {i}", "ESTUDIANTE",
                    fecha=T0 + timedelta(minutes=i))
    return s


class PruebasRegistro(unittest.TestCase):
    def test_registro_normal_asigna_ids_consecutivos(self):
        s = nuevo(3)
        self.assertEqual([x.id for x in s.listar_por_id()], [1, 2, 3])
        self.assertEqual(s.consultar(2).estado, PENDIENTE)
        s.verificar_invariantes()

    def test_id_explicito_y_siguiente_automatico(self):
        s = SistemaSoporte()
        s.registrar("A", "equipos", "x", "profesor", id=50)
        self.assertEqual(s.registrar("B", "equipos", "y", "profesor").id, 51)

    def test_id_duplicado(self):
        s = nuevo(1)
        with self.assertRaises(IdDuplicado):
            s.registrar("B", "SOFTWARE", "x", "ESTUDIANTE", id=1)
        self.assertEqual(len(s), 1)

    def test_datos_invalidos(self):
        s = SistemaSoporte()
        casos = [
            dict(solicitante="", tipo="SOFTWARE", descripcion="x"),
            dict(solicitante="A", tipo="IMPRESION", descripcion="x"),
            dict(solicitante="A", tipo="SOFTWARE", descripcion="  "),
            dict(solicitante="A", tipo="SOFTWARE", descripcion="x" * 201),
            dict(solicitante="A", tipo="SOFTWARE", descripcion="x", rol="X"),
            dict(solicitante="A", tipo="SOFTWARE", descripcion="x", id=0),
            dict(solicitante="A", tipo="SOFTWARE", descripcion="x", id=-3),
            dict(solicitante="A", tipo="SOFTWARE", descripcion="x", id="7"),
            dict(solicitante="A", tipo="SOFTWARE", descripcion="x",
                 id=True),
        ]
        for c in casos:
            with self.assertRaises(DatosInvalidos, msg=str(c)):
                s.registrar(**c)
        self.assertEqual(len(s), 0)

    def test_descripcion_limite_200(self):
        s = SistemaSoporte()
        s.registrar("A", "SOFTWARE", "x" * 200)
        self.assertEqual(len(s), 1)

    def test_normaliza_tipo_con_tildes_y_minusculas(self):
        s = SistemaSoporte()
        sol = s.registrar("A", " conectividad ", "x", "Estudiante")
        self.assertEqual((sol.tipo, sol.rol), ("CONECTIVIDAD", "ESTUDIANTE"))


class PruebasConsultaYEstados(unittest.TestCase):
    def test_consultar_inexistente(self):
        s = nuevo(2)
        with self.assertRaises(SolicitudNoEncontrada):
            s.consultar(99)
        with self.assertRaises(SolicitudNoEncontrada):
            nuevo().consultar(1)               # sistema vacío

    def test_consultar_id_invalido(self):
        with self.assertRaises(DatosInvalidos):
            nuevo(1).consultar("a")

    def test_flujo_completo_valido(self):
        s = nuevo(1)
        s.cambiar_estado(1, "en atención")
        self.assertEqual(s.consultar(1).estado, EN_ATENCION)
        s.cambiar_estado(1, "RESUELTA")
        self.assertEqual(s.consultar(1).estado, RESUELTA)
        s.verificar_invariantes()

    def test_transiciones_invalidas(self):
        s = nuevo(4)
        s.cambiar_estado(2, EN_ATENCION)
        s.cambiar_estado(3, EN_ATENCION)
        s.cambiar_estado(3, RESUELTA)
        s.cancelar(4)
        invalidas = [
            (1, RESUELTA),      # pendiente -> resuelta (salta atención)
            (1, PENDIENTE),     # mismo estado
            (2, PENDIENTE),     # no se regresa
            (3, EN_ATENCION),   # resuelta -> en atención
            (3, CANCELADA),     # resuelta no se cancela
            (4, EN_ATENCION),   # cancelada es final
            (4, PENDIENTE),
        ]
        for id, est in invalidas:
            with self.assertRaises(TransicionInvalida, msg=(id, est)):
                s.cambiar_estado(id, est)
        s.verificar_invariantes()

    def test_estado_inexistente(self):
        with self.assertRaises(DatosInvalidos):
            nuevo(1).cambiar_estado(1, "ARCHIVADA")

    def test_cambiar_estado_id_inexistente(self):
        with self.assertRaises(SolicitudNoEncontrada):
            nuevo(1).cambiar_estado(5, EN_ATENCION)

    def test_cancelar_pendiente_y_en_atencion(self):
        s = nuevo(2)
        s.cambiar_estado(2, EN_ATENCION)
        s.cancelar(1)
        s.cancelar(2)
        self.assertEqual(s.resumen()["por_estado"][CANCELADA], 2)
        s.verificar_invariantes()

    def test_cancelar_resuelta_o_cancelada_o_inexistente(self):
        s = nuevo(2)
        s.cambiar_estado(1, EN_ATENCION)
        s.cambiar_estado(1, RESUELTA)
        s.cancelar(2)
        with self.assertRaises(TransicionInvalida):
            s.cancelar(1)                        # resuelta
        with self.assertRaises(TransicionInvalida):
            s.cancelar(2)                        # ya cancelada
        with self.assertRaises(SolicitudNoEncontrada):
            s.cancelar(77)


class PruebasSiguiente(unittest.TestCase):
    def test_orden_de_llegada(self):
        s = nuevo(3)
        self.assertEqual([s.siguiente_pendiente().id for _ in range(3)],
                         [1, 2, 3])
        with self.assertRaises(SinPendientes):
            s.siguiente_pendiente()

    def test_vacio(self):
        with self.assertRaises(SinPendientes):
            nuevo().siguiente_pendiente()

    def test_cancelada_sale_de_la_cola(self):
        s = nuevo(3)
        s.cancelar(1)                       # cancelar el primero
        self.assertEqual(s.siguiente_pendiente().id, 2)
        s.cancelar(3)                       # cancelar el último
        with self.assertRaises(SinPendientes):
            s.siguiente_pendiente()

    def test_cancelar_en_el_medio_no_rompe_la_cola(self):
        s = nuevo(5)
        s.cancelar(3)
        self.assertEqual([s.siguiente_pendiente().id for _ in range(4)],
                         [1, 2, 4, 5])
        s.verificar_invariantes()

    def test_atencion_manual_saca_de_la_cola(self):
        s = nuevo(3)
        s.cambiar_estado(2, EN_ATENCION)
        self.assertEqual(s.siguiente_pendiente().id, 1)
        self.assertEqual(s.siguiente_pendiente().id, 3)

    def test_ver_siguiente_no_modifica(self):
        s = nuevo(2)
        self.assertEqual(s.ver_siguiente().id, 1)
        self.assertEqual(s.consultar(1).estado, PENDIENTE)
        self.assertIsNone(nuevo().ver_siguiente())


class PruebasListados(unittest.TestCase):
    def setUp(self):
        self.s = SistemaSoporte()
        # ids y fechas en orden distinto para distinguir ambos listados
        datos = [(30, 2), (10, 5), (20, 1), (40, 4), (5, 3)]
        for id, minuto in datos:
            self.s.registrar(f"U{id}", "EQUIPOS", "x", "PROFESOR", id=id,
                             fecha=T0 + timedelta(minutes=minuto))

    def test_por_id(self):
        self.assertEqual([x.id for x in self.s.listar_por_id()],
                         [5, 10, 20, 30, 40])

    def test_por_fecha(self):
        self.assertEqual([x.id for x in self.s.listar_por_fecha()],
                         [20, 30, 5, 40, 10])

    def test_misma_fecha_desempata_por_orden_de_registro(self):
        s = SistemaSoporte()
        for id in (9, 3, 7):
            s.registrar("U", "EQUIPOS", "x", "PROFESOR", id=id, fecha=T0)
        self.assertEqual([x.id for x in s.listar_por_fecha()], [9, 3, 7])

    def test_por_estado(self):
        self.s.cambiar_estado(10, EN_ATENCION)
        self.s.cancelar(40)
        ids = lambda e: [x.id for x in self.s.listar_por_estado(e)]
        self.assertEqual(ids(PENDIENTE), [30, 20, 5])
        self.assertEqual(ids("en atención"), [10])
        self.assertEqual(ids(RESUELTA), [])
        self.assertEqual(ids(CANCELADA), [40])

    def test_listados_vacios(self):
        s = SistemaSoporte()
        self.assertEqual(s.listar_por_id(), [])
        self.assertEqual(s.listar_por_fecha(), [])
        self.assertEqual(s.listar_por_estado(PENDIENTE), [])

    def test_listar_estado_invalido(self):
        with self.assertRaises(DatosInvalidos):
            self.s.listar_por_estado("XYZ")

    def test_resumen(self):
        self.s.cambiar_estado(10, EN_ATENCION)
        self.s.cambiar_estado(10, RESUELTA)
        self.s.cancelar(40)
        r = self.s.resumen()
        self.assertEqual(r["total"], 5)
        self.assertEqual(r["por_estado"], {PENDIENTE: 3, EN_ATENCION: 0,
                                           RESUELTA: 1, CANCELADA: 1})
        self.assertEqual(SistemaSoporte().resumen()["total"], 0)


class PruebasArchivos(unittest.TestCase):
    def test_cargar_ejemplo(self):
        s = SistemaSoporte()
        n, errores = cargar_csv(s, os.path.join(DATOS,
                                                "solicitudes_ejemplo.csv"))
        self.assertEqual((n, errores), (15, []))
        self.assertEqual(s.resumen()["por_estado"],
                         {PENDIENTE: 9, EN_ATENCION: 2, RESUELTA: 3,
                          CANCELADA: 1})
        self.assertEqual(s.siguiente_pendiente().id, 105)
        self.assertEqual(s.registrar("Z", "SOFTWARE", "x").id, 116)
        s.verificar_invariantes()

    def test_cargar_con_errores_continua(self):
        s = SistemaSoporte()
        n, errores = cargar_csv(s, os.path.join(DATOS,
                                                "solicitudes_errores.csv"))
        self.assertEqual(n, 3)
        self.assertEqual([l for l, _ in errores],
                         [4, 5, 6, 7, 8, 9, 10, 11, 12])
        self.assertEqual(s.consultar(3).estado, EN_ATENCION)
        s.verificar_invariantes()

    def test_columnas_faltantes(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "mal.csv")
            with open(ruta, "w", encoding="utf-8") as f:
                f.write("id,solicitante\n1,Ana\n")
            with self.assertRaises(ErrorSoporte):
                cargar_csv(SistemaSoporte(), ruta)

    def test_archivo_inexistente(self):
        with self.assertRaises(OSError):
            cargar_csv(SistemaSoporte(), "no_existe.csv")

    def test_archivo_vacio_solo_encabezado(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "v.csv")
            with open(ruta, "w", encoding="utf-8") as f:
                f.write("id,fecha_registro,solicitante,rol,tipo,"
                        "descripcion,estado\n")
            self.assertEqual(cargar_csv(SistemaSoporte(), ruta), (0, []))

    def test_guardar_y_recargar_conserva_todo(self):
        s = SistemaSoporte()
        cargar_csv(s, os.path.join(DATOS, "solicitudes_ejemplo.csv"))
        s.registrar("Con, coma", "SOFTWARE", 'dice "hola", ok', "PROFESOR")
        with tempfile.TemporaryDirectory() as d:
            ruta = os.path.join(d, "salida.csv")
            self.assertEqual(guardar_csv(s, ruta), 16)
            t = SistemaSoporte()
            n, errores = cargar_csv(t, ruta)
        self.assertEqual((n, errores), (16, []))
        self.assertEqual(
            [(x.id, x.estado, x.solicitante, x.descripcion)
             for x in s.listar_por_id()],
            [(x.id, x.estado, x.solicitante, x.descripcion)
             for x in t.listar_por_id()])

    def test_volumen(self):
        s = SistemaSoporte()
        n, errores = cargar_csv(s, os.path.join(DATOS,
                                                "solicitudes_volumen.csv"))
        self.assertEqual((n, errores), (2000, []))
        s.verificar_invariantes()
        fechas = [x.fecha for x in s.listar_por_fecha()]
        self.assertEqual(fechas, sorted(fechas))


class PruebasConsola(unittest.TestCase):
    def ejecutar(self, entradas, sistema=None):
        salida = []
        it = iter(entradas)

        def entrada(_mensaje):
            try:
                return next(it)
            except StopIteration:
                raise EOFError

        c = Consola(sistema or SistemaSoporte(), entrada=entrada,
                    salida=lambda t="": salida.append(str(t)))
        c.ejecutar()
        return "\n".join(salida)

    def test_sesion_completa(self):
        txt = self.ejecutar([
            "1", "Ana", "estudiante", "software", "No abre Office", "",
            "1", "Luis", "profesor", "equipos", "PC no enciende", "",
            "5", "3", "1", "resuelta", "4", "2", "9", "0"])
        self.assertIn("registrada con ID 1", txt)
        self.assertIn("registrada con ID 2", txt)
        self.assertIn("Solicitud en atención", txt)
        self.assertIn("Solicitud 1 ahora está Resuelta", txt)
        self.assertIn("Solicitud 2 cancelada", txt)
        self.assertIn("Total de solicitudes registradas: 2", txt)

    def test_errores_no_detienen_el_menu(self):
        txt = self.ejecutar(["2", "abc", "2", "9", "5", "4", "3",
                             "3", "1", "x", "99", "0"])
        self.assertIn("no es un identificador válido", txt)
        self.assertIn("no existe la solicitud con id 9", txt)
        self.assertIn("no hay solicitudes pendientes", txt)
        self.assertIn("Opción no válida", txt)
        self.assertIn("Hasta pronto", txt)

    def test_fin_de_entrada(self):
        self.assertIn("fin de la entrada", self.ejecutar(["9"]))


if __name__ == "__main__":
    unittest.main()
