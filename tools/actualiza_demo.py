# -*- coding: utf-8 -*-
"""
actualiza_demo.py — Concilia el panel demo (index.html + app.js) con los
datos verificados de docs/data/datos.json y las tablas del informe final.

- Reemplaza el DATA embebido (fichas, métricas del modelo, holdout).
- Ajusta los textos de app.js para reflejar el diseño final (1348 registros
  del CRM; AUC 0,469 sin superioridad frente al azar).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parents[1]
DOCS = BASE / "docs"
DATOS = json.loads((DOCS / "data" / "datos.json").read_text(encoding="utf-8"))

CODIGOS = {"RUBI": "101", "ESMERALDA": "102", "CAPRI": "103", "ROMA": "104",
           "SANTORINI": "105", "POSITANO": "106", "MARBELLA": "107"}

html = (DOCS / "index.html").read_text(encoding="utf-8")
m = re.search(r"const DATA = (\{.*?\});", html, re.S)
data = json.loads(m.group(1))

# ------------------------------------------------------------------
# 1. Fichas verificadas (Ficha 1: 20 operaciones; Ficha 2: 23 cortes)
# ------------------------------------------------------------------
data["ficha"]["cabecera"].update({
    "fecha_inicio": "01/01/2021",
    "fecha_fin": "08/09/2026",
    "fecha_registro": "29/09/2026",
    "total_ops": 187,
})

filas1 = []
for r in DATOS["ficha1_tpv"]:
    filas1.append({
        "n": r["n"], "codigo": r["n"], "fecha_registro": "20260929",
        "fecha_sep": r["separacion"], "fecha_cie": r["cierre"],
        "proy_dpto": f'{CODIGOS.get(r["proyecto"], "")}. {r["proyecto"]} - {r["dpto"]}',
        "dias": r["dias"], "prom": r["promedio_acum"],
    })
data["ficha"]["ficha_tpv"].update({
    "promedio_general": DATOS["embudo_tpv"]["tpv_global"],
    "total_filas": 20,
    "filas": filas1,
})

filas2, acum = [], 0.0
for i, r in enumerate(DATOS["ficha2_tecv"], start=1):
    acum += r["tecv"]
    y, mo, d = r["corte"].split("/")[::-1]
    filas2.append({
        "n": i, "codigo": i, "fecha_registro": "20260929",
        "fecha_eval": f"{y}{mo}{d}",
        "anticipo": r["anticipos"], "cerradas": r["cerradas"],
        "pct": r["tecv"], "prom": round(acum / i, 1),
    })
data["ficha"]["ficha_tecv"].update({
    "promedio_general": filas2[-1]["prom"],
    "total_filas": 23,
    "filas": filas2,
})

# ------------------------------------------------------------------
# 2. Dashboard (métricas cabecera)
# ------------------------------------------------------------------
data["dashboard"].update({
    "tpv_global": DATOS["embudo_tpv"]["tpv_global"],
    "tecv_conservadora": 44.9,
    "total_ops": 187, "cerradas": 84, "anuladas": 19, "en_proceso": 84,
})

# ------------------------------------------------------------------
# 3. Modelo — Tablas 11, 12 y 13 del informe (clasificación complementaria)
# ------------------------------------------------------------------
data["modelo"].update({
    "activo": "Regresión logística",
    "n_registros": 1348,
    "tasa_cierre": 25.96,
    "tabla": [
        {"Modelo": "Regresión logística", "Accuracy": 0.505, "Precision": 0.246,
         "Recall": 0.441, "F1": 0.315, "AUC": 0.472},
        {"Modelo": "Random Forest", "Accuracy": 0.588, "Precision": 0.231,
         "Recall": 0.254, "F1": 0.241, "AUC": 0.464},
        {"Modelo": "Gradient Boosting", "Accuracy": 0.718, "Precision": 0.182,
         "Recall": 0.026, "F1": 0.045, "AUC": 0.457},
        {"Modelo": "SVM (RBF)", "Accuracy": 0.511, "Precision": 0.214,
         "Recall": 0.332, "F1": 0.260, "AUC": 0.433},
        {"Modelo": "k-NN (k = 15)", "Accuracy": 0.733, "Precision": 0.287,
         "Recall": 0.015, "F1": 0.028, "AUC": 0.454},
    ],
    "holdout": {
        "accuracy": 0.513, "precision": 0.252, "recall": 0.443, "f1": 0.321,
        "auc": 0.469,
        "matriz": [[537, 461], [195, 155]],
        "roc": None,
        "ic95": "0,433 a 0,504",
        "p_perm": 0.9652,
    },
    "importancias": [
        {"factor": "Mes de contacto", "peso_pct": 17.44},
        {"factor": "Proyecto", "peso_pct": 17.40},
        {"factor": "Dormitorios", "peso_pct": 15.38},
        {"factor": "Medio de captación", "peso_pct": 14.65},
        {"factor": "Estado del cliente", "peso_pct": 14.47},
        {"factor": "Estatus de seguimiento", "peso_pct": 12.62},
        {"factor": "Año", "peso_pct": 8.05},
    ],
    "features": ["Mes de contacto", "Año", "Proyecto", "Estado del cliente",
                 "Medio de captación", "Dormitorios", "Estatus de seguimiento"],
})

nuevo = "const DATA = " + json.dumps(data, ensure_ascii=False) + ";"
html = html[:m.start()] + nuevo + html[m.end():]

# ------------------------------------------------------------------
# 4. Textos de app.js
# ------------------------------------------------------------------
js = (DOCS / "app.js").read_text(encoding="utf-8")

js = js.replace(
    "Validación cruzada estratificada de 5 pliegues sobre ${m.n_registros} operaciones "
    "con desenlace conocido (tasa de cierre ${m.tasa_cierre}%). "
    "Demo web con <b>regresión logística</b> (AUC ${dec4(DATA.lr.holdout.auc)}), portable al navegador.",
    "Validación cruzada estratificada de 5 × 5 sobre ${m.n_registros} registros del registro "
    "comercial de clientes 2021–2025 (base de modelado; tasa de cierre ${m.tasa_cierre}%). "
    "Análisis complementario del informe: el AUC agrupado (${dec4(m.holdout.auc)}) "
    "<b>no supera al azar</b> (prueba de permutación p = ${m.holdout.p_perm}).",
)
js = js.replace('<h3>Rendimiento en holdout (25%)</h3>',
                '<h3>Rendimiento fuera de muestra (Tabla 12)</h3>')
js = js.replace('<thead><tr><th></th><th class="ctr">Pred. cerrada</th><th class="ctr">Pred. anulada</th></tr></thead>',
                '<thead><tr><th></th><th class="ctr">Pred. cierre</th><th class="ctr">Pred. no cierre</th></tr></thead>')
js = js.replace('<td><b>Real cerrada</b></td>', '<td><b>Real cierre</b></td>')
js = js.replace('<td><b>Real anulada</b></td>', '<td><b>Real no cierre</b></td>')
js = js.replace(
    '<h3>Curva ROC (holdout)</h3>\n        <canvas id="ch-roc" height="260"></canvas>',
    '<h3>Curva ROC y significancia (Tabla 14)</h3>\n'
    '        ${h.roc && h.roc.fpr && h.roc.fpr.length\n'
    '        ? \'<canvas id="ch-roc" height="260"></canvas>\'\n'
    '        : `<p class="nota">IC 95 % bootstrap (2000 réplicas): ${h.ic95 || "—"}. '
    'Prueba de permutación (200 réplicas): p = ${h.p_perm ?? "—"}. '
    'El intervalo incluye 0,5: <b>no se demostró superioridad frente al azar</b>.</p>`}',
)
js = js.replace("if (ctx && window.Chart) {",
                "if (ctx && window.Chart && roc && roc.fpr && roc.fpr.length) {")
js = js.replace(
    '<p class="nota">Selección del modelo activo por mayor AUC.',
    '<p class="nota"><b>Advertencia:</b> el clasificador es complementario y no sustenta ninguna '
    'hipótesis del informe (Tabla 16: H1, H2 y HG no se aceptan). '
    'Selección del modelo activo por mayor AUC.',
)
js = js.replace(
    '<p class="page-sub">Probabilidad de cierre de una operación con el modelo activo.</p>',
    '<p class="page-sub">Probabilidad de cierre de una operación con el modelo activo. '
    'Esta demostración ilustra el pipeline técnico en el navegador; según el informe final, '
    'el clasificador no alcanza capacidad de discriminación superior al azar '
    '(AUC 0,469; p = 0,9652) y sus resultados no deben usarse para decidir por sí solos.</p>',
)

(DOCS / "index.html").write_text(html, encoding="utf-8")
(DOCS / "app.js").write_text(js, encoding="utf-8")
print("index.html y app.js actualizados")
print("ficha TPV:", len(filas1), "filas | ficha TECV:", len(filas2), "filas")
print("modelo:", data["modelo"]["activo"], "| n_registros:", data["modelo"]["n_registros"])
