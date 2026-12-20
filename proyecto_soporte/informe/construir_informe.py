"""Construye el informe final en PDF (informe/Informe_Proyecto_ADA1_2026-2.pdf).

Uso (desde la raíz del proyecto):
    python benchmark.py && python generar_evidencias.py
    python informe/construir_informe.py
Requiere: reportlab y matplotlib (solo para el informe, no para el sistema).
"""
import csv
import math
import os
import re
import subprocess
import sys
import unittest

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                Preformatted, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
EVID = os.path.join(RAIZ, "evidencias")
SALIDA = os.path.join(AQUI, "Informe_Proyecto_ADA1_2026-2.pdf")
sys.path.insert(0, RAIZ)
sys.path.insert(0, AQUI)

# ------------------------------------------------------------------ fuentes
TTF = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts",
                   "ttf")
for nombre, archivo in (("DV", "DejaVuSans.ttf"),
                        ("DV-B", "DejaVuSans-Bold.ttf"),
                        ("DV-I", "DejaVuSans-Oblique.ttf"),
                        ("DV-BI", "DejaVuSans-BoldOblique.ttf"),
                        ("DVM", "DejaVuSansMono.ttf")):
    pdfmetrics.registerFont(TTFont(nombre, os.path.join(TTF, archivo)))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I",
                              boldItalic="DV-BI")

AZUL = colors.HexColor("#2c5f8a")
GRIS_CLARO = colors.HexColor("#eef2f6")

# ------------------------------------------------------------------ estilos
cuerpo = ParagraphStyle("cuerpo", fontName="DV", fontSize=9, leading=13,
                        alignment=TA_JUSTIFY, spaceAfter=5)
celda = ParagraphStyle("celda", parent=cuerpo, fontSize=7.6, leading=9.8,
                       alignment=0, spaceAfter=0)
celda_b = ParagraphStyle("celda_b", parent=celda, fontName="DV-B",
                         textColor=colors.white)
h1 = ParagraphStyle("h1", fontName="DV-B", fontSize=14, leading=18,
                    textColor=AZUL, spaceBefore=12, spaceAfter=6)
h2 = ParagraphStyle("h2", fontName="DV-B", fontSize=10.5, leading=14,
                    textColor=AZUL, spaceBefore=8, spaceAfter=4)
pie = ParagraphStyle("pie", parent=cuerpo, fontSize=7.8, leading=10,
                     alignment=TA_CENTER, textColor=colors.HexColor("#555"))
portada_t = ParagraphStyle("pt", fontName="DV-B", fontSize=21, leading=27,
                           alignment=TA_CENTER, textColor=AZUL)
portada_s = ParagraphStyle("ps", fontName="DV", fontSize=11, leading=17,
                           alignment=TA_CENTER)
lista = ParagraphStyle("lista", parent=cuerpo, leftIndent=14,
                       bulletIndent=3, spaceAfter=2)


def P(t, e=cuerpo):
    return Paragraph(t, e)


def vineta(t):
    return Paragraph(t, lista, bulletText="•")


def codigo(texto, tam=7.2):
    est = ParagraphStyle("cod", fontName="DVM", fontSize=tam,
                         leading=tam + 2.3, backColor=GRIS_CLARO,
                         borderPadding=(4, 5, 4, 5), spaceBefore=3,
                         spaceAfter=8, leftIndent=4)
    return Preformatted(texto.strip("\n"), est)


def tabla(datos, anchos, enc=True, zebra=True):
    filas = []
    for i, f in enumerate(datos):
        est = celda_b if (enc and i == 0) else celda
        filas.append([c if not isinstance(c, str) else Paragraph(c, est)
                      for c in f])
    t = Table(filas, colWidths=[a * cm for a in anchos], repeatRows=1 if enc
              else 0)
    estilo = [("VALIGN", (0, 0), (-1, -1), "TOP"),
              ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c4d0")),
              ("LEFTPADDING", (0, 0), (-1, -1), 4),
              ("RIGHTPADDING", (0, 0), (-1, -1), 4),
              ("TOPPADDING", (0, 0), (-1, -1), 3),
              ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if enc:
        estilo.append(("BACKGROUND", (0, 0), (-1, 0), AZUL))
    if zebra:
        for i in range(1 if enc else 0, len(filas)):
            if i % 2 == 0:
                estilo.append(("BACKGROUND", (0, i), (-1, i), GRIS_CLARO))
    t.setStyle(TableStyle(estilo))
    return t


def figura(archivo, ancho_cm, leyenda):
    ruta = os.path.join(AQUI, archivo)
    from PIL import Image as PI
    w, h = PI.open(ruta).size
    img = Image(ruta, width=ancho_cm * cm, height=ancho_cm * cm * h / w)
    return KeepTogether([img, Spacer(1, 2), P(leyenda, pie), Spacer(1, 6)])


def pie_de_pagina(c, doc):
    c.saveState()
    c.setFont("DV", 7.5)
    c.setFillColor(colors.HexColor("#666"))
    c.drawString(2 * cm, 1.2 * cm,
                 "Análisis y Diseño de Algoritmos I · Proyecto 2026-2 · "
                 "Sede Tuluá")
    c.drawRightString(letter[0] - 2 * cm, 1.2 * cm, f"Página {doc.page}")
    c.restoreState()


# ------------------------------------------------------ datos del benchmark
def leer_benchmark():
    with open(os.path.join(EVID, "benchmark.csv"), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def correr_pruebas():
    """Ejecuta la suite y devuelve (total, resultado, por_clase)."""
    sys.path.insert(0, os.path.join(RAIZ, "tests"))
    cargador = unittest.TestLoader()
    suite = cargador.discover(os.path.join(RAIZ, "tests"),
                              top_level_dir=RAIZ)
    por_clase = {}

    def contar(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                contar(t)
            else:
                k = type(t).__name__
                por_clase[k] = por_clase.get(k, 0) + 1
    contar(suite)
    r = unittest.TextTestRunner(stream=open(os.devnull, "w"),
                                verbosity=0).run(suite)
    ok = r.wasSuccessful()
    return r.testsRun, ("OK" if ok else "FALLÓ"), por_clase


def leer(archivo):
    with open(os.path.join(EVID, archivo), encoding="utf-8") as f:
        return f.read()


# ================================================================ contenido
def construir():
    bench = leer_benchmark()
    total_pruebas, resultado, por_clase = correr_pruebas()
    bytes_sol = int(leer("memoria.txt").strip())
    s = []

    # ------------------------------------------------------------- portada
    s += [Spacer(1, 3.2 * cm),
          P("UNIVERSIDAD — SEDE TULUÁ", portada_s),
          P("Facultad de Ingeniería", portada_s),
          Spacer(1, 1.2 * cm),
          P("Análisis y Diseño de Algoritmos I", portada_s),
          P("Proyecto de curso · Período agosto – diciembre de 2026",
            portada_s),
          Spacer(1, 1.6 * cm),
          P("Sistema de gestión de solicitudes<br/>de soporte técnico "
            "universitario", portada_t),
          Spacer(1, 0.8 * cm),
          P("Informe final", portada_s),
          Spacer(1, 1.6 * cm),
          P("<b>Profesor:</b> Mauricio López Benítez", portada_s),
          Spacer(1, 0.5 * cm),
          P("<b>Integrantes del equipo:</b>", portada_s),
          P("[Nombre completo — código — Integrante 1]", portada_s),
          P("[Nombre completo — código — Integrante 2]", portada_s),
          P("[Nombre completo — código — Integrante 3]", portada_s),
          P("[Nombre completo — código — Integrante 4 (si aplica)]",
            portada_s),
          Spacer(1, 1.4 * cm),
          P("Tuluá, Valle del Cauca · Diciembre de 2026", portada_s),
          Spacer(1, 0.6 * cm),
          P("Lenguaje: Python 3.12 (solo biblioteca estándar) · "
            "Estructuras: árbol rojinegro y lista doblemente enlazada, "
            "implementados manualmente", pie),
          PageBreak()]

    # ------------------------------------------------------------ contenido
    s += [P("Contenido", h1),
          P("1. Descripción del problema y requerimientos implementados<br/>"
            "2. Análisis de requerimientos y justificación de las "
            "estructuras<br/>"
            "3. Diseño de la solución<br/>"
            "4. Funcionamiento de las operaciones y algoritmos<br/>"
            "5. Análisis de complejidad temporal<br/>"
            "6. Análisis cualitativo del uso de memoria<br/>"
            "7. Pruebas y resultados<br/>"
            "8. Conclusiones<br/>"
            "Anexo A. Evidencias de ejecución (sesiones de consola)<br/>"
            "Anexo B. Organización del código y ejecución", cuerpo),
          Spacer(1, 6)]

    # ===================================================================== 1
    s += [P("1. Descripción del problema y requerimientos implementados",
            h1),
          P("Una universidad recibe solicitudes de soporte técnico de "
            "estudiantes, profesores y funcionarios (fallas de equipos, "
            "conectividad, acceso a plataformas institucionales e "
            "instalación de software). Se requiere un sistema que "
            "administre cada solicitud desde su recepción hasta su cierre, "
            "garantizando identificadores únicos, transiciones de estado "
            "válidas, una política explícita para escoger la siguiente "
            "solicitud a atender y consultas/listados ordenados. El reto del "
            "curso consiste en <b>seleccionar justificadamente</b> las "
            "estructuras de datos adecuadas, <b>implementarlas "
            "manualmente</b> y <b>analizar su costo</b>."),
          P("<b>Decisiones de alcance.</b> Lenguaje Python 3.12 usando solo "
            "la biblioteca estándar (E/S, fechas, CSV y pruebas); interfaz de "
            "consola con menú; ingreso de datos por menú y por archivo CSV "
            "(formato documentado en el README y en <i>archivos.py</i>); "
            "información en memoria con <b>persistencia opcional en CSV</b> "
            "(implementada como valor agregado). Atributos de cada "
            "solicitud: los mínimos del enunciado (id, fecha y hora de "
            "registro, solicitante, tipo, descripción y estado) más "
            "<b>rol</b> del solicitante (estudiante, profesor o "
            "funcionario), que el enunciado cita como origen de las "
            "solicitudes y permite filtrar o estadificar por tipo de usuario."),
          P("Requerimientos implementados", h2),
          tabla([
              ["Requerimiento del enunciado", "Operación implementada",
               "Opción de menú"],
              ["Registrar solicitud y asignar o validar identificador único",
               "<i>SistemaSoporte.registrar</i> (id automático o validado; "
               "rechaza duplicados e ids inválidos)", "1 / CSV"],
              ["Consultar una solicitud por su identificador",
               "<i>consultar</i>", "2"],
              ["Cambiar estado respetando transiciones válidas",
               "<i>cambiar_estado</i> (autómata de la Figura 2)", "3"],
              ["Cancelar una solicitud no resuelta", "<i>cancelar</i>", "4"],
              ["Seleccionar la siguiente pendiente según una política",
               "<i>siguiente_pendiente</i> (política FIFO: la más antigua)",
               "5"],
              ["Consultar y presentar solicitudes según su estado",
               "<i>listar_por_estado</i>", "6"],
              ["Presentar solicitudes en un orden determinado",
               "<i>listar_por_id</i>, <i>listar_por_fecha</i>", "7, 8"],
              ["Resumen: total y cantidad por estado", "<i>resumen</i>",
               "9"],
              ["Datos por archivo CSV / persistencia (opcional)",
               "<i>cargar_csv</i>, <i>guardar_csv</i>", "10, 11"],
          ], [6.2, 8.2, 2.6]),
          Spacer(1, 6),
          P("<b>Condiciones y alcance cubiertos.</b> El menú se ejecuta en "
            "bucle (varias operaciones consecutivas). Se manejan "
            "identificadores inexistentes (<i>SolicitudNoEncontrada</i>) y "
            "duplicados (<i>IdDuplicado</i>), solicitudes cerradas y "
            "operaciones no permitidas según el estado "
            "(<i>TransicionInvalida</i>), datos inválidos "
            "(<i>DatosInvalidos</i>) y cola vacía (<i>SinPendientes</i>). "
            "Ningún error detiene el programa: la consola muestra el motivo "
            "y vuelve al menú.")]

    # ===================================================================== 2
    s += [P("2. Análisis de requerimientos y justificación de las "
            "estructuras", h1),
          P("2.1 Patrones de acceso que exigen los requerimientos", h2),
          tabla([
              ["Necesidad", "Qué debe ofrecer la estructura"],
              ["Validar que un id no exista y consultar por id",
               "Búsqueda por clave eficiente, también en el peor caso (los "
               "ids automáticos llegan <i>ordenados</i>, que es el peor caso "
               "de un ABB sin balance)."],
              ["Listar ordenado por id y por fecha de registro",
               "Estructura que conserve el orden por clave para recorrer sin "
               "reordenar en cada listado."],
              ["Elegir la siguiente solicitud pendiente",
               "Cola: extraer la más antigua en tiempo constante."],
              ["Cancelar o atender una solicitud que está en cualquier "
               "posición de la cola",
               "Poder desenlazar un elemento intermedio sin recorrer la cola: "
               "lista doblemente enlazada con acceso directo al nodo."],
              ["Listar por estado y contar por estado",
               "Una colección por estado con tamaño mantenido; mover una "
               "solicitud entre colecciones en O(1)."],
              ["Las solicitudes nunca se borran (solo cambian de estado)",
               "No se requiere eliminación en los árboles (simplifica el "
               "árbol rojinegro)."],
          ], [6.0, 11.0]),
          Spacer(1, 6),
          P("2.2 Estructuras seleccionadas", h2),
          vineta("<b>Árbol rojinegro #1 (clave = id).</b> Índice principal: "
                 "consulta, detección de duplicados y listado por id "
                 "(recorrido inorden). Garantiza búsqueda e inserción en "
                 "O(log n) <i>en el peor caso</i>, sin importar el orden de "
                 "llegada de los ids."),
          vineta("<b>Árbol rojinegro #2 (clave = (fecha, nº de orden)).</b> "
                 "Permite listar por fecha de registro en O(n). El número de "
                 "orden (secuencia de registro) desempata solicitudes con la "
                 "misma fecha y hace la clave única. Es la misma clase de "
                 "árbol reutilizada con otra clave."),
          vineta("<b>Cuatro listas doblemente enlazadas, una por estado.</b> "
                 "La lista de PENDIENTE funciona como <b>cola FIFO</b>: se "
                 "agrega al final al registrar y se extrae del frente al "
                 "atender. Cada solicitud guarda una referencia a su nodo "
                 "(<i>_nodo</i>), de modo que cancelar o cambiar de estado "
                 "desenlaza el nodo en O(1) una vez localizada la solicitud. "
                 "El tamaño de cada lista se mantiene en un contador, así el "
                 "resumen cuesta O(1)."),
          P("<b>Política de atención.</b> Orden de llegada (FIFO): se atiende "
            "la solicitud pendiente más antigua. Es justa (nadie espera "
            "indefinidamente), simple de explicar y de costo constante. "
            "Una solicitud pendiente cancelada sale de la cola y nunca se "
            "atiende. Si un operador pasa manualmente una pendiente a "
            "<i>en atención</i> (opción 3), también sale de la cola sin "
            "afectar el orden de las demás."),
          P("2.3 Estructuras estudiadas que no se eligieron y por qué", h2),
          tabla([
              ["Estructura", "Motivo por el que no resuelve el problema por "
                             "sí sola"],
              ["Pila", "Es LIFO: atendería primero a la solicitud más "
                       "reciente y dejaría las antiguas esperando "
                       "indefinidamente. Contradice una política de orden de "
                       "llegada. No se usa."],
              ["Cola sola (lista simple)", "Extrae en O(1) pero consultar o "
                       "cancelar por id exige recorrerla (O(n)) y no ordena "
                       "por id/fecha."],
              ["Lista enlazada ordenada", "Buscar y mantener el orden cuesta "
                       "O(n) por inserción; con 100 000 solicitudes sería "
                       "inviable."],
              ["ABB simple (sin balance)", "Con ids automáticos crecientes "
                       "(1, 2, 3, …) degenera en una lista: altura n y "
                       "búsqueda O(n). Se comprobó en las pruebas que el "
                       "rojinegro mantiene altura ≤ 2·log₂(n+1) para 20 000 "
                       "ids secuenciales."],
              ["Árbol rojinegro solo", "No ofrece extracción FIFO en O(1) ni "
                       "cancelar en O(1) desde la cola; extraer la más "
                       "antigua pendiente costaría O(log n) más filtrado "
                       "por estado."],
          ], [4.0, 13.0]),
          Spacer(1, 4),
          P("<b>Sobre el uso de contenedores del lenguaje.</b> Ningún índice "
            "de solicitudes se apoya en <i>dict</i>, <i>set</i>, "
            "<i>sorted</i>, <i>heapq</i> ni <i>collections</i>. Los únicos "
            "<i>dict</i> son tablas constantes de 4 entradas (estado → lista "
            "y transiciones válidas), que son configuración y no una "
            "estructura de datos de las solicitudes. Las listas de Python "
            "solo se usan para devolver resultados de los listados a la "
            "interfaz."),
          P("2.4 Comparación de costos (n solicitudes registradas)", h2),
          tabla([
              ["Operación", "Lista/cola enlazada sola", "ABB simple + cola",
               "<b>Elegida:</b> 2 rojinegros + listas dobles"],
              ["Registrar (validar id único)", "O(n)", "O(n) peor caso",
               "<b>O(log n)</b>"],
              ["Consultar por id", "O(n)", "O(n) peor caso", "<b>O(log n)</b>"],
              ["Siguiente pendiente (FIFO)", "O(1)", "O(1)", "<b>O(1)</b>"],
              ["Cancelar por id", "O(n) (buscar y quitar)",
               "O(n) peor caso (quitar de la cola)", "<b>O(log n)</b>"],
              ["Listar por id / fecha", "O(n log n) (ordenar)",
               "O(n) (solo una clave)", "<b>O(n)</b> ambas claves"],
              ["Listar por estado", "O(n) (filtrar)", "O(n) (filtrar)",
               "<b>O(k)</b>, k = tamaño del resultado"],
              ["Resumen por estado", "O(n)", "O(n)", "<b>O(1)</b>"],
          ], [4.2, 3.6, 4.0, 5.2])]

    # ===================================================================== 3
    s += [P("3. Diseño de la solución", h1),
          P("3.1 Componentes", h2),
          tabla([
              ["Módulo", "Responsabilidad"],
              ["<i>arbol_rojinegro.py</i>", "Árbol rojinegro genérico: "
               "<i>insertar</i>, <i>buscar</i>, <i>en_orden</i> (sucesor con "
               "punteros al padre), <i>altura</i> y <i>validar</i> "
               "(comprueba las 5 propiedades)."],
              ["<i>lista_enlazada.py</i>", "Lista doblemente enlazada: "
               "<i>agregar_final</i>, <i>quitar_primero</i>, "
               "<i>quitar_nodo</i>, <i>ver_primero</i>, iteración y tamaño."],
              ["<i>solicitud.py</i>", "Clase <i>Solicitud</i>, estados, "
               "autómata de transiciones, catálogos de tipo y rol, "
               "normalización de textos y fechas."],
              ["<i>sistema.py</i>", "Clase <i>SistemaSoporte</i>: coordina "
               "las estructuras, aplica validaciones y reglas de negocio, "
               "y expone las operaciones del enunciado."],
              ["<i>errores.py</i>", "Excepciones propias, una por tipo de "
               "error de negocio."],
              ["<i>archivos.py</i>", "Carga/guarda CSV; informa errores por "
               "número de línea sin detener la carga."],
              ["<i>consola.py</i>, <i>main.py</i>", "Menú interactivo y "
               "punto de entrada (<i>--cargar archivo.csv</i>)."],
          ], [4.2, 12.8]),
          Spacer(1, 6),
          figura("fig_arquitectura.png", 14.5,
                 "Figura 1. Arquitectura: la misma <i>Solicitud</i> es "
                 "referenciada por los dos árboles y por la lista de su "
                 "estado; ella guarda el nodo de esa lista."),
          P("3.2 Representación de los datos", h2),
          tabla([
              ["Campo", "Tipo", "Descripción / regla"],
              ["id", "entero > 0", "Único. Automático (último + 1) o "
               "indicado y validado."],
              ["fecha", "datetime", "Fecha y hora de registro (ahora, o la "
               "indicada en el CSV). Formato AAAA-MM-DD HH:MM:SS."],
              ["solicitante", "texto", "Nombre o identificación; no vacío."],
              ["rol", "ESTUDIANTE, PROFESOR, FUNCIONARIO", "Atributo "
               "adicional."],
              ["tipo", "EQUIPOS, CONECTIVIDAD, PLATAFORMAS, SOFTWARE",
               "Tipo de requerimiento."],
              ["descripcion", "texto ≤ 200 caracteres", "No vacía."],
              ["estado", "PENDIENTE, EN_ATENCION, RESUELTA, CANCELADA",
               "Estado actual."],
              ["_nodo, _orden", "interno", "Nodo en la lista de su estado; "
               "nº de secuencia de registro."],
          ], [3.0, 5.6, 8.4]),
          Spacer(1, 6),
          figura("fig_estados.png", 11.5,
                 "Figura 2. Transiciones válidas. Resuelta y Cancelada son "
                 "estados finales (solicitud cerrada)."),
          P("<b>Reglas de transición.</b> Pendiente → En atención | "
            "Cancelada; En atención → Resuelta | Cancelada. No se permite "
            "regresar a un estado anterior, saltar de Pendiente a Resuelta, "
            "ni modificar solicitudes cerradas. Los textos de tipo, rol y "
            "estado se normalizan (sin tildes, mayúsculas, espacios a "
            "guion bajo), por lo que \"en atención\" y \"EN_ATENCION\" son "
            "equivalentes."),
          P("<b>Invariantes</b> (verificados por <i>verificar_invariantes()</i> "
            "en las pruebas): (I1) cada solicitud está en exactamente una "
            "lista de estado y es la de su campo <i>estado</i>; (I2) está en "
            "los dos árboles; (I3) la suma de tamaños de las listas es igual "
            "al tamaño de cada árbol; (I4) se cumplen las propiedades "
            "rojinegras y el orden de ABB; (I5) los ids son únicos.")]

    # ===================================================================== 4
    s += [P("4. Funcionamiento de las operaciones y algoritmos", h1),
          P("Se presenta el pseudocódigo de las operaciones principales; el "
            "código real está en <i>sistema.py</i>, <i>arbol_rojinegro.py</i> "
            "y <i>lista_enlazada.py</i>."),
          P("Registrar", h2),
          codigo("""
REGISTRAR(solicitante, tipo, descripcion, rol, id, fecha):
 1  validar y normalizar campos                    // O(1): textos acotados
 2  si id = NULO: id <- proximo_id
    si no: exigir entero > 0
           si BUSCAR(arbol_id, id) existe: error IdDuplicado    // O(log n)
 3  s <- nueva Solicitud(id, fecha, ..., estado = PENDIENTE)
 4  INSERTAR(arbol_id, id, s)                      // O(log n)
 5  INSERTAR(arbol_fecha, (fecha, secuencia), s)   // O(log n)
 6  s.nodo <- AGREGAR_FINAL(lista[PENDIENTE], s)   // O(1)
 7  secuencia <- secuencia + 1; proximo_id <- max(proximo_id, id + 1)
"""),
          P("Consultar, cambiar estado y cancelar", h2),
          codigo("""
CONSULTAR(id):  s <- BUSCAR(arbol_id, id);  si s = NULO: error NoEncontrada

CAMBIAR_ESTADO(id, nuevo):
 1  s <- CONSULTAR(id)                              // O(log n)
 2  si nuevo no está en TRANSICIONES[s.estado]: error TransicionInvalida  // O(1)
 3  MOVER(s, nuevo)

MOVER(s, nuevo):                                    // O(1)
    QUITAR_NODO(lista[s.estado], s.nodo)            // reenlaza ant/sig
    s.estado <- nuevo
    s.nodo   <- AGREGAR_FINAL(lista[nuevo], s)

CANCELAR(id):
    s <- CONSULTAR(id)                              // O(log n)
    si s.estado en {RESUELTA, CANCELADA}: error TransicionInvalida
    MOVER(s, CANCELADA)
"""),
          P("Selección de la siguiente solicitud (política FIFO)", h2),
          codigo("""
SIGUIENTE_PENDIENTE():
    s <- VER_PRIMERO(lista[PENDIENTE])             // O(1)
    si s = NULO: error SinPendientes
    MOVER(s, EN_ATENCION)                          // O(1)
    devolver s
"""),
          P("Listados y resumen", h2),
          codigo("""
LISTAR_POR_ESTADO(e):   recorrer lista[e] de cabeza a cola         // O(k)
LISTAR_POR_ID():        INORDEN(arbol_id)                          // O(n)
LISTAR_POR_FECHA():     INORDEN(arbol_fecha)                       // O(n)
RESUMEN():              total <- TAMANO(arbol_id);
                        por_estado[e] <- TAMANO(lista[e]) para los 4 estados

INORDEN(arbol):         // iterativo, sin pila: usa el puntero al padre
    x <- MINIMO(raiz)
    mientras x != NIL:  emitir x;  x <- SUCESOR(x)
SUCESOR(x): si x tiene hijo derecho: MINIMO(x.der)
            si no: subir por padres hasta venir de un hijo izquierdo
"""),
          P("Inserción en el árbol rojinegro", h2),
          P("Se inserta como en un ABB (descenso comparando claves) y el nodo "
            "nuevo se colorea de <b>rojo</b>. Luego se repara mientras el "
            "padre sea rojo, según el color del tío: <b>caso 1</b> "
            "(tío rojo): se recolorean padre, tío y abuelo y se sube dos "
            "niveles; <b>caso 2</b> (tío negro y nodo \"interior\"): una "
            "rotación lo convierte en caso 3; <b>caso 3</b> (tío negro y "
            "nodo \"exterior\"): se recolorea y se rota el abuelo, y el "
            "ciclo termina. Al final la raíz se pinta de negro. Si la clave "
            "ya existe, <i>insertar</i> devuelve falso sin modificar el "
            "árbol (así el sistema detecta ids duplicados)."),
          P("Carga y guardado CSV", h2),
          P("<i>cargar_csv</i> lee con el módulo <i>csv</i>, valida cada fila "
            "con la misma lógica de <i>registrar</i> y acumula los errores "
            "con su número de línea; una fila errónea no impide cargar las "
            "demás. <i>guardar_csv</i> escribe todas las solicitudes en "
            "orden de registro (recorrido inorden del árbol de fechas). El "
            "formato es <font name='DVM'>id,fecha_registro,solicitante,rol,"
            "tipo,descripcion,estado</font>.")]

    # ===================================================================== 5
    filas_cota = []
    for r in bench:
        n = int(r["n"])
        lg = math.log2(n)
        filas_cota.append([
            f"{n:,}".replace(",", " "), f"{float(r['registrar_us']):.1f}",
            f"{float(r['consultar_us']):.2f}",
            f"{float(r['siguiente_us']):.2f}",
            f"{float(r['cancelar_us']):.2f}",
            f"{float(r['listar_id_ms']):.2f}",
            f"{float(r['listar_fecha_ms']):.2f}",
            f"{r['altura_arbol']} / {float(r['cota_2log2']):.1f}"])
    filas_razon = []
    for r in bench:
        n = int(r["n"])
        lg = math.log2(n)
        filas_razon.append([
            f"{n:,}".replace(",", " "), f"{lg:.1f}",
            f"{float(r['consultar_us']) / lg * 1000:.0f}",
            f"{float(r['registrar_us']) / lg * 1000:.0f}",
            f"{float(r['siguiente_us']) * 1000:.0f}",
            f"{float(r['listar_id_ms']) / n * 1e6:.0f}"])

    s += [P("5. Análisis de complejidad temporal", h1),
          P("5.1 Modelo de costo y tamaño de entrada", h2),
          P("Sea <b>n</b> el número de solicitudes registradas al momento de "
            "ejecutar la operación y <b>k</b> el número de solicitudes que "
            "devuelve un listado. Se cuenta como operación elemental una "
            "comparación de claves, una asignación de puntero o una "
            "actualización de color. Los textos de las solicitudes tienen "
            "longitud acotada (descripción ≤ 200 caracteres, catálogos de "
            "tamaño fijo), por lo que validarlos y normalizarlos cuesta "
            "O(1) respecto de n. Los costos son de <b>peor caso</b>."),
          P("5.2 Altura del árbol rojinegro", h2),
          P("<b>Lema.</b> Un árbol rojinegro con n nodos tiene altura "
            "h ≤ 2·log₂(n+1). <b>Prueba.</b> Por la propiedad 4, un nodo "
            "rojo solo tiene hijos negros, así que en todo camino de la raíz "
            "a una hoja al menos la mitad de los nodos son negros; la altura "
            "negra bh cumple bh ≥ h/2. Un subárbol con altura negra bh "
            "contiene al menos 2<super>bh</super> − 1 nodos (por inducción: "
            "cada hijo tiene altura negra ≥ bh − 1). Entonces "
            "n ≥ 2<super>h/2</super> − 1, es decir "
            "h ≤ 2·log₂(n+1). ∎"),
          P("5.3 Costo de cada operación", h2),
          tabla([
              ["Operación", "Conteo de operaciones (peor caso)",
               "Complejidad"],
              ["<b>Registrar</b>",
               "Validaciones: c₀ constantes. Búsqueda de duplicado: ≤ h "
               "iteraciones (2 comparaciones c/u). Inserción en árbol #1: "
               "descenso ≤ h + reparación. Inserción en árbol #2: igual. "
               "Agregar a la cola: ≤ 4 asignaciones. La reparación repite "
               "el caso 1 como máximo h/2 veces (cada vez sube dos niveles) "
               "y los casos 2 y 3 hacen ≤ 2 rotaciones de costo constante, "
               "luego es O(h). Total ≈ c₀ + 3·c·h + c₂ con "
               "h ≤ 2·log₂(n+1).", "<b>O(log n)</b>"],
              ["<b>Consultar por id</b>",
               "Descenso de la raíz hacia una hoja: ≤ h pasos, cada uno con "
               "≤ 2 comparaciones: ≤ 4·log₂(n+1) comparaciones.",
               "<b>O(log n)</b>"],
              ["<b>Cambiar estado</b>",
               "Consultar (O(log n)) + verificar la transición en una tabla "
               "de 4 entradas (O(1)) + mover: <i>quitar_nodo</i> (≤ 4 "
               "asignaciones) + <i>agregar_final</i> (≤ 4 asignaciones).",
               "<b>O(log n)</b>"],
              ["<b>Cancelar</b>",
               "Igual que cambiar estado. La búsqueda domina; quitar de la "
               "cola es O(1) gracias a <i>_nodo</i> (sin él sería O(n) por "
               "recorrer la cola).", "<b>O(log n)</b>"],
              ["<b>Siguiente pendiente</b>",
               "<i>ver_primero</i> (1 lectura) + mover (≤ 8 asignaciones). "
               "No depende de n ni requiere búsqueda.", "<b>O(1)</b>"],
              ["<b>Listar por estado</b>",
               "Se recorren exactamente los k nodos de la lista del estado "
               "(sin filtrar el resto).", "<b>Θ(k)</b> ≤ O(n)"],
              ["<b>Listar por id / por fecha</b>",
               "Recorrido inorden con sucesor: se baja al mínimo (≤ h) y "
               "cada arista del árbol se recorre a lo sumo dos veces (al "
               "bajar y al subir): ≤ 2(n−1) + h pasos.", "<b>Θ(n)</b>"],
              ["<b>Resumen</b>",
               "5 lecturas de contadores de tamaño (4 estados + total).",
               "<b>O(1)</b>"],
              ["Cargar CSV (m filas)",
               "m registros: cada uno O(log(n+m)); más la lectura del "
               "archivo, proporcional a su tamaño.", "O(m·log(n+m))"],
              ["Guardar CSV", "Un recorrido inorden y m escrituras.",
               "O(n)"],
          ], [3.3, 11.2, 2.5]),
          Spacer(1, 6),
          P("<b>Observaciones.</b> (a) El balanceo del árbol rojinegro es "
            "la razón por la que el peor caso de registrar y consultar es "
            "logarítmico aunque los ids lleguen ordenados. (b) El costo de "
            "mantener <i>dos</i> árboles es un factor constante (×2) en "
            "registrar, y evita pagar O(n log n) en cada listado por "
            "fecha. (c) Como los árboles no soportan eliminación, "
            "cancelar no toca los árboles: solo cambia de lista de estado."),
          P("5.4 Validación empírica", h2),
          P("<i>benchmark.py</i> llena el sistema con n ids aleatorios "
            "(n = 1 000 … 128 000) y mide el tiempo promedio por operación. "
            "Los valores absolutos dependen de la máquina; lo relevante es "
            "<b>cómo crecen</b> al duplicar n."),
          tabla([["n", "registrar (µs)", "consultar (µs)", "siguiente (µs)",
                  "cancelar (µs)", "listar id (ms)", "listar fecha (ms)",
                  "altura / cota"]] + filas_cota,
                [1.8, 2.0, 2.0, 2.0, 2.0, 2.0, 2.2, 3.0]),
          Spacer(1, 6),
          figura("fig_benchmark.png", 17.0,
                 "Figura 3. Resultados del benchmark. Izquierda: "
                 "registrar/consultar/cancelar crecen suavemente (log n) y "
                 "siguiente es constante. Centro: los listados crecen "
                 "linealmente. Derecha: la altura medida queda muy por "
                 "debajo de la cota teórica."),
          tabla([["n", "log₂ n", "consultar/log₂n (ns)",
                  "registrar/log₂n (ns)", "siguiente (ns)",
                  "listar id / n (ns)"]] + filas_razon,
                [1.9, 1.6, 3.4, 3.4, 2.8, 3.4]),
          Spacer(1, 6),
          P("<b>Lectura de los resultados.</b> Entre n = 1 000 y "
            "n = 128 000 (×128), log₂ n pasa de 10 a 17 (×1,7). El tiempo "
            "de <i>consultar</i> crece ×3,0 y el de <i>registrar</i> ×2,1: "
            "mucho menos que ×128 (lineal), consistente con O(log n); el "
            "exceso sobre ×1,7 se explica por la jerarquía de memoria "
            "(más fallos de caché al recorrer un árbol grande). "
            "<i>Siguiente</i> se mantiene entre 0,4 y 0,5 µs sin importar n: "
            "O(1). Los listados completos crecen de forma lineal (el "
            "tiempo por elemento solo se duplica al aumentar n ×128, de "
            "nuevo por efectos de caché, no por el algoritmo). La altura "
            "medida (12 a 21) es bastante menor que la cota "
            "2·log₂(n+1) (≈ 20 a 34).")]

    # ===================================================================== 6
    s += [P("6. Análisis cualitativo del uso de memoria", h1),
          P("<b>Por solicitud</b> se almacenan: (1) el objeto "
            "<i>Solicitud</i> con sus 9 campos (usa <i>__slots__</i> para "
            "evitar el diccionario por instancia); (2) un nodo en el árbol "
            "#1 y otro en el árbol #2, cada uno con clave, valor, color y "
            "tres punteros (izquierdo, derecho, padre); (3) un nodo de lista "
            "doble con valor y dos punteros. Los dos árboles y las listas "
            "<i>comparten</i> el mismo objeto Solicitud; no se duplican los "
            "datos."),
          P("<b>Orden de crecimiento:</b> Θ(n) en total, con constante "
            "pequeña (3 nodos auxiliares por solicitud: 2 de árbol y 1 de lista). En "
            "una medición con <i>tracemalloc</i> (20 000 solicitudes, "
            f"cadenas de texto compartidas) resultaron ≈ {bytes_sol} bytes "
            "por solicitud en CPython; con textos distintos para cada "
            "solicitud, las cadenas pasan a dominar el consumo."),
          P("<b>Memoria auxiliar de las operaciones:</b> registrar, "
            "consultar, cancelar y siguiente usan O(1) memoria adicional "
            "(las rotaciones y reparaciones son iterativas; no hay "
            "recursión). El recorrido inorden usa O(1) memoria extra gracias "
            "al puntero al padre (una solución recursiva o con pila "
            "necesitaría O(log n)). Los listados construyen una lista de "
            "resultado de tamaño k (O(k))."),
          P("<b>Compromisos.</b> Los punteros al padre y el color añaden "
            "memoria por nodo, a cambio de recorrer sin pila y de poder "
            "balancear. El segundo árbol añade un nodo de índice por solicitud "
            "para evitar ordenar en cada listado por fecha. Como no hay eliminación física, la memoria "
            "solo crece con los registros; en un servicio real se "
            "archivarían las solicitudes cerradas antiguas.")]

    # ===================================================================== 7
    s += [P("7. Pruebas y resultados", h1),
          P("Las pruebas están en <i>tests/</i> y se ejecutan con "
            "<font name='DVM'>python -m unittest discover -s tests</font>. "
            f"Resultado de la última ejecución: <b>{total_pruebas} pruebas, "
            f"{resultado}</b>."),
          tabla([["Clase de pruebas", "Cantidad", "Qué verifica"]] + [
              [k, str(por_clase[k]), d] for k, d in (
                  ("PruebasArbol", "Árbol rojinegro: vacío, 1 elemento, "
                   "duplicados, orden asc./desc./aleatorio con "
                   "<i>validar()</i> tras cada inserción, altura ≤ "
                   "2·log₂(n+1) con 20 000 ids secuenciales, claves tupla."),
                  ("PruebasLista", "Cola FIFO, quitar cabeza/medio/cola/"
                   "único, reutilizar tras vaciar."),
                  ("PruebasRegistro", "Ids automáticos y explícitos, "
                   "duplicados, ids ≤ 0 / no enteros / booleanos, textos "
                   "vacíos, catálogos, límite de 200 caracteres, "
                   "normalización."),
                  ("PruebasConsultaYEstados", "Consulta inexistente/inválida, "
                   "flujo válido, 7 transiciones prohibidas, cancelar "
                   "resuelta/cancelada/inexistente."),
                  ("PruebasSiguiente", "FIFO, cola vacía, cancelar primero/"
                   "medio/último, atención manual, <i>ver_siguiente</i> sin "
                   "efectos."),
                  ("PruebasListados", "Orden por id y por fecha (con "
                   "desempate), listados por estado, vacíos y resumen."),
                  ("PruebasArchivos", "CSV de ejemplo, CSV con 9 filas "
                   "erróneas, columnas faltantes, archivo inexistente, solo "
                   "encabezado, ida y vuelta (comas y comillas), 2 000 filas."),
                  ("PruebasConsola", "Sesión completa por menú, errores sin "
                   "detener el menú, fin de entrada."))
              if k in por_clase], [4.4, 1.7, 10.9]),
          Spacer(1, 8),
          P("7.1 Casos representativos (datos y resultados)", h2),
          tabla([
              ["Tipo", "Caso / datos de entrada", "Resultado esperado y "
                                                   "obtenido"],
              ["Normal", "Cargar <i>solicitudes_ejemplo.csv</i> (15 filas)",
               "15 cargadas, 0 errores; resumen 9 pend., 2 en atención, "
               "3 resueltas, 1 cancelada. ✔"],
              ["Normal", "Atender siguiente dos veces", "Atiende 105 y luego "
               "106 (orden de llegada). ✔"],
              ["Normal", "Cambiar 105 a Resuelta; cancelar 107; registrar "
               "sin id", "Estados actualizados; nuevo id = 116 (último + 1); "
               "total 16. ✔"],
              ["Normal", "Listar por id y por fecha con ids y fechas "
               "desordenadas", "Orden ascendente correcto en ambos. ✔"],
              ["Límite", "Descripción de exactamente 200 caracteres",
               "Aceptada. ✔ (201 → rechazada)"],
              ["Límite", "Dos solicitudes con la misma fecha",
               "Se ordenan por orden de registro. ✔"],
              ["Límite", "Sistema vacío: siguiente, listados, resumen, "
               "consultar", "Error “no hay solicitudes pendientes”; listados "
               "vacíos; resumen en 0. ✔"],
              ["Límite", "Cancelar el primero / el del medio / el último "
               "de la cola", "La cola conserva el orden del resto y las "
               "invariantes se cumplen. ✔"],
              ["Límite", "20 000 ids crecientes; CSV de 2 000 filas",
               "Altura del árbol ≤ cota; invariantes correctas. ✔"],
              ["Error", "Consultar id 999 / id “abc”", "“no existe la "
               "solicitud con id 999” / “no es un identificador válido”. ✔"],
              ["Error", "Registrar con id 101 ya existente", "IdDuplicado; "
               "no se agrega nada. ✔"],
              ["Error", "Cambiar estado de 101 (resuelta) a Pendiente",
               "“está cerrada (Resuelta) y no admite cambios”. ✔"],
              ["Error", "Pendiente → Resuelta (105)", "“transición no "
               "permitida… solo se puede pasar a: En atención, Cancelada”. "
               "✔"],
              ["Error", "Cancelar una resuelta (101) / una cancelada (109)",
               "Rechazado con mensaje específico. ✔"],
              ["Error", "Estado “archivada”, tipo “impresion”, solicitante "
               "vacío, id −4", "DatosInvalidos con el motivo. ✔"],
              ["Error", "<i>solicitudes_errores.csv</i> (12 filas)",
               "3 cargadas; 9 errores informados con su línea (4 a 12). ✔"],
              ["Error", "Archivo inexistente / sin columnas obligatorias",
               "Mensaje de error; el programa continúa. ✔"],
          ], [1.6, 6.8, 8.6]),
          Spacer(1, 6),
          P("<b>Archivos de datos de prueba</b> (carpeta <i>datos/</i>): "
            "<i>solicitudes_ejemplo.csv</i> (casos normales, 15 filas con "
            "los 4 estados), <i>solicitudes_errores.csv</i> (casos de error "
            "y límite), <i>solicitudes_volumen.csv</i> (2 000 filas "
            "generadas con <i>generar_datos.py</i>, semilla fija). Las "
            "transcripciones completas de las sesiones están en el Anexo A "
            "y en <i>evidencias/</i>.")]

    # ===================================================================== 8
    s += [P("8. Conclusiones", h1),
          P("<b>Cumplimiento.</b> Se implementaron todos los requerimientos "
            "funcionales, el manejo de ids inexistentes/duplicados, "
            "solicitudes cerradas y operaciones no permitidas, la entrada "
            "por menú y por CSV, y la persistencia opcional en CSV. Las "
            "estructuras (árbol rojinegro y lista doblemente enlazada) "
            "fueron implementadas manualmente y verificadas con "
            f"{total_pruebas} pruebas automáticas, incluida la "
            "comprobación de las propiedades rojinegras tras cada "
            "inserción."),
          P("<b>Ventajas del diseño.</b> (1) El peor caso de registrar, "
            "consultar y cancelar es O(log n) aunque los ids lleguen "
            "ordenados. (2) Elegir la siguiente solicitud es O(1). "
            "(3) Los listados ordenados cuestan O(n) sin reordenar. "
            "(4) El resumen es O(1). (5) Combinar estructuras "
            "(índice + cola con enlace directo al nodo) logra costos que "
            "ninguna estructura por sí sola ofrece. (6) La separación en "
            "módulos permite probar cada estructura de forma aislada."),
          P("<b>Limitaciones.</b> (1) La política es solo FIFO: no hay "
            "prioridades (p. ej., fallas de conectividad masivas). "
            "(2) No hay eliminación física de solicitudes; la memoria solo "
            "crece. (3) El segundo árbol añade memoria y trabajo a cada "
            "registro. (4) La persistencia es manual (carga/guardado de "
            "CSV), no incremental, y no hay concurrencia. (5) Los "
            "identificadores son enteros; ids alfanuméricos requerirían "
            "claves de texto. (6) Los catálogos de tipo y rol son fijos."),
          P("<b>Posibles mejoras.</b> Cola de prioridad (o una cola por "
            "nivel de prioridad con envejecimiento) para urgencias; "
            "asignación de solicitudes a técnicos; historial de cambios de "
            "estado con fechas para medir tiempos de atención; "
            "implementar la eliminación en el árbol rojinegro para "
            "archivar solicitudes cerradas; guardado automático; "
            "interfaz web o gráfica.")]

    # ================================================================ ANEXOS
    s += [PageBreak(), P("Anexo A. Evidencias de ejecución (consola)", h1),
          P("Transcripciones generadas con <i>generar_evidencias.py</i> "
            "(las líneas “Opción: …” muestran lo digitado). Los archivos "
            "originales están en <i>evidencias/</i>.")]
    for archivo, titulo in (
            ("sesion_1_flujo_normal.txt", "A.1 Flujo normal"),
            ("sesion_2_errores_operaciones.txt",
             "A.2 Errores de operación"),
            ("sesion_3_sistema_vacio.txt", "A.3 Sistema vacío"),
            ("sesion_4_carga_con_errores.txt",
             "A.4 Carga de un CSV con filas erróneas")):
        txt = leer(archivo)
        txt = re.sub(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?=  Rosa Medina)",
                     "fecha/hora actual  ", txt)
        s += [P(titulo, h2), codigo(txt, 6.4)]

    s += [P("Anexo B. Organización del código y ejecución", h1),
          codigo("""
proyecto_soporte/
├── main.py                    punto de entrada (menú de consola)
├── soporte/
│   ├── arbol_rojinegro.py     estructura 1 (implementada a mano)
│   ├── lista_enlazada.py      estructura 2 (implementada a mano)
│   ├── solicitud.py           modelo, estados y transiciones
│   ├── sistema.py             lógica de negocio (usa las estructuras)
│   ├── errores.py             excepciones propias
│   ├── archivos.py            entrada/salida CSV
│   └── consola.py             menú interactivo
├── tests/                     46 pruebas (unittest)
├── datos/                     CSV de prueba + generador de volumen
├── evidencias/                sesiones y resultados del benchmark
├── benchmark.py               mediciones de tiempo y memoria
├── generar_evidencias.py      regenera las sesiones del Anexo A
├── informe/                   este informe y su script de construcción
└── README.md                  instrucciones de instalación y uso
""", 7.4),
          P("<b>Ejecución:</b> <font name='DVM'>python main.py</font> "
            "(o <font name='DVM'>python main.py --cargar "
            "datos/solicitudes_ejemplo.csv</font>). "
            "<b>Pruebas:</b> <font name='DVM'>python -m unittest discover "
            "-s tests</font>. <b>Benchmark:</b> "
            "<font name='DVM'>python benchmark.py</font>. No requiere "
            "instalar paquetes (solo Python ≥ 3.8).")]

    doc = SimpleDocTemplate(SALIDA, pagesize=letter, leftMargin=2 * cm,
                            rightMargin=2 * cm, topMargin=1.8 * cm,
                            bottomMargin=2 * cm,
                            title="Informe final — Proyecto ADA I 2026-2",
                            author="Equipo del proyecto")
    doc.build(s, onFirstPage=lambda c, d: None, onLaterPages=pie_de_pagina)
    print("PDF generado:", SALIDA)


if __name__ == "__main__":
    os.chdir(RAIZ)
    construir()
