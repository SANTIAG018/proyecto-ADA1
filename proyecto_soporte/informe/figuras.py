"""Genera las figuras del informe (arquitectura, estados, benchmark)."""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch

AQUI = os.path.dirname(os.path.abspath(__file__))
EVID = os.path.join(AQUI, "..", "evidencias")
AZUL, VERDE, NARANJA, GRIS = "#2c5f8a", "#2e7d4f", "#c46a1a", "#555555"


def caja(ax, x, y, w, h, texto, color, tam=9, alfa=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02",
                                fc=color, ec=color, alpha=alfa, lw=0))
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02",
                                fc="none", ec=color, lw=1.4))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center",
            fontsize=tam, color="#111")


def flecha(ax, p, q, color=GRIS, estilo="-|>", ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=estilo, mutation_scale=12,
                                 color=color, lw=1.3, ls=ls,
                                 connectionstyle=f"arc3,rad={rad}"))


def arquitectura():
    fig, ax = plt.subplots(figsize=(9.2, 5.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6.2); ax.axis("off")
    caja(ax, 0.3, 5.2, 9.4, 0.8,
         "Interfaz: consola.py (menú)   ·   main.py   ·   archivos.py (CSV)",
         GRIS)
    caja(ax, 0.3, 3.7, 9.4, 1.0,
         "SistemaSoporte (sistema.py): reglas de negocio, validaciones,\n"
         "transiciones de estado y política de atención FIFO", AZUL, 9.5)
    caja(ax, 0.3, 1.9, 2.9, 1.2,
         "Árbol rojinegro #1\nclave = id\n(buscar, duplicados,\nlistado por id)", VERDE, 8.5)
    caja(ax, 3.55, 1.9, 2.9, 1.2,
         "Árbol rojinegro #2\nclave = (fecha, nº orden)\n(listado por fecha)", VERDE, 8.5)
    caja(ax, 6.8, 1.9, 2.9, 1.2,
         "4 listas doblemente enlazadas\nPendiente (cola FIFO)\nEn atención · Resuelta · Cancelada", NARANJA, 8.5)
    caja(ax, 2.6, 0.15, 4.8, 1.0,
         "Solicitud: id, fecha, solicitante, rol, tipo,\ndescripción, estado, _nodo, _orden", GRIS, 8.5)
    flecha(ax, (5, 5.2), (5, 4.72))
    for x in (1.75, 5.0, 8.25):
        flecha(ax, (x, 3.7), (x, 3.12))
    flecha(ax, (1.75, 1.9), (3.6, 1.17), VERDE)
    flecha(ax, (5.0, 1.9), (5.0, 1.17), VERDE)
    flecha(ax, (8.25, 1.9), (6.4, 1.17), NARANJA)
    flecha(ax, (6.9, 0.65), (8.6, 1.88), NARANJA, ls="--", rad=-0.25)
    ax.text(8.55, 0.7, "_nodo: enlace directo al\nnodo de su lista de estado\n(mover/cancelar en O(1))",
            fontsize=7.5, color=NARANJA, ha="left", va="center")
    fig.savefig(os.path.join(AQUI, "fig_arquitectura.png"), dpi=200,
                bbox_inches="tight")
    plt.close(fig)


def estados():
    fig, ax = plt.subplots(figsize=(8.2, 3.3))
    ax.set_xlim(0, 10); ax.set_ylim(0, 4); ax.axis("off")
    pos = {"Pendiente": (1.4, 2.0), "En atención": (4.6, 2.0),
           "Resuelta": (8.4, 3.0), "Cancelada": (8.4, 0.9)}
    col = {"Pendiente": NARANJA, "En atención": AZUL, "Resuelta": VERDE,
           "Cancelada": "#a33"}
    for n, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.85, fc=col[n], alpha=0.15, ec=col[n],
                            lw=1.6))
        if n in ("Resuelta", "Cancelada"):
            ax.add_patch(Circle((x, y), 0.95, fc="none", ec=col[n], lw=1.2))
        ax.text(x, y, n.replace(" ", "\n") if n == "En atención" else n,
                ha="center", va="center", fontsize=9)
    flecha(ax, (2.25, 2.0), (3.75, 2.0), GRIS)
    ax.text(3.0, 2.2, "atender", fontsize=8, ha="center")
    flecha(ax, (5.4, 2.3), (7.6, 2.9), GRIS)
    ax.text(6.2, 2.95, "resolver", fontsize=8, ha="center")
    flecha(ax, (5.4, 1.7), (7.6, 1.1), GRIS)
    ax.text(6.3, 1.15, "cancelar", fontsize=8, ha="center")
    flecha(ax, (1.7, 1.2), (7.55, 0.7), GRIS, rad=0.25)
    ax.text(4.3, 0.85, "cancelar", fontsize=8, ha="center")
    ax.text(9.9, 1.95, "estados\nfinales", fontsize=7.5, ha="right",
            color=GRIS, va="center")
    fig.savefig(os.path.join(AQUI, "fig_estados.png"), dpi=200,
                bbox_inches="tight")
    plt.close(fig)


def benchmark():
    with open(os.path.join(EVID, "benchmark.csv"), encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    n = [int(r["n"]) for r in filas]
    g = lambda k: [float(r[k]) for r in filas]
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
    for k, et, c in (("registrar_us", "registrar", VERDE),
                     ("consultar_us", "consultar", AZUL),
                     ("cancelar_us", "cancelar", "#a33"),
                     ("siguiente_us", "siguiente", NARANJA)):
        ax[0].plot(n, g(k), "o-", label=et, color=c, ms=4)
    ax[0].set_xscale("log", base=2)
    ax[0].set_title("Tiempo por operación (µs)", fontsize=10)
    ax[0].set_xlabel("n (solicitudes)"); ax[0].legend(fontsize=8)
    ax[0].grid(alpha=0.3)
    for k, et, c in (("listar_id_ms", "por id", VERDE),
                     ("listar_fecha_ms", "por fecha", AZUL),
                     ("listar_estado_ms", "por estado (k≈n/4)", NARANJA)):
        ax[1].plot(n, g(k), "o-", label=et, color=c, ms=4)
    ax[1].set_title("Tiempo de listados completos (ms)", fontsize=10)
    ax[1].set_xlabel("n (solicitudes)"); ax[1].legend(fontsize=8)
    ax[1].grid(alpha=0.3)
    ax[2].plot(n, g("altura_arbol"), "o-", color=VERDE, label="altura medida",
               ms=4)
    ax[2].plot(n, g("cota_2log2"), "s--", color=GRIS,
               label="cota 2·log₂(n+1)", ms=4)
    ax[2].set_xscale("log", base=2)
    ax[2].set_title("Altura del árbol rojinegro", fontsize=10)
    ax[2].set_xlabel("n (solicitudes)"); ax[2].legend(fontsize=8)
    ax[2].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, "fig_benchmark.png"), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    arquitectura(); estados(); benchmark()
    print("figuras generadas")
