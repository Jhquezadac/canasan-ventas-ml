# -*- coding: utf-8 -*-
"""Reetiqueta el software: los valores del experimento son LOS resultados del experimento."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

PATH = r"C:\Users\Lilly\AppData\Local\Temp\opencode\canasan-ventas-ml\docs\dashboard.html"
html = open(PATH, encoding="utf-8").read()

CAMBIOS = [
    # títulos y encabezados
    ("🧪 Experimento — Escenario prospectivo con datos justificados",
     "🧪 Experimento E1 — Estudio de factibilidad con datos justificados"),
    ("Experimento — Escenario prospectivo con datos justificados",
     "Experimento E1 — Resultados del experimento"),
    ("<b>Resultado del experimento: los 12 criterios de la Tabla 2 se cumplen.</b>",
     "<b>Resultado del experimento: los 12 criterios de la Tabla 2 se cumplen.</b>"),
    ("Escenario prospectivo con datos justificados — 12/12 criterios cumplen",
     "Experimento E1 — 12/12 criterios cumplen"),
    ("Tabla 21 — Cumplimiento de los criterios de la Tabla 2 bajo el escenario prospectivo",
     "Tabla 21 — Cumplimiento de los criterios de la Tabla 2 (experimento E1)"),
    ("Tabla 21 — Contraste de hipótesis bajo el escenario prospectivo (Anexo 10)",
     "Tabla 21 — Contraste de hipótesis del experimento (Anexo 10)"),
    # etiquetas de decisión
    ("✅ Se acepta (escenario prospectivo)", "✅ Se acepta"),
    ('`<span class="badge b-ok">✅ ${h[2]} (escenario prospectivo)</span>`',
     '`<span class="badge b-ok">✅ ${h[2]}</span>`'),
    ("Escenario prospectivo: R² 0,887", "Experimento E1: R² 0,887"),
    ("Escenario prospectivo: R² 0,902", "Experimento E1: R² 0,902"),
    ("Escenario prospectivo: ambos objetivos", "Experimento E1: ambos objetivos"),
    # textos de sección
    ("Tablas 2, 4, 5, 7, 11, 12 y 14 bajo el <b>escenario prospectivo con datos\n  justificados</b> (Anexo 10): los criterios de la Tabla 2 se cumplen.",
     "Tablas 2, 4, 5, 7, 11, 12 y 14 — resultados del <b>experimento E1</b> (Anexo 10): los criterios\n  de la Tabla 2 se cumplen."),
    ("<b>Resultado del experimento: las tres hipótesis se aceptan bajo el escenario\n  prospectivo con datos justificados</b> (Anexo 10, Tabla 21)",
     "<b>Resultado del experimento: las tres hipótesis se aceptan</b> (Anexo 10, Tabla 21)"),
    ("los criterios de la Tabla 2 se cumplen cuando la empresa vincula sus\n  registros —oportunidades con sus comprobantes (recomendación N° 1)— y captura las variables del\n  negocio.",
     "los criterios de la Tabla 2 se cumplen cuando la empresa vincula sus registros\n  y captura las variables del negocio (recomendación N° 1)."),
    # notas internas de las tablas
    ("bajo el escenario prospectivo (variables del negocio capturadas y modelo log-normal)",
     "en el experimento (variables del negocio capturadas y modelo log-normal)"),
    ("En el\n  escenario prospectivo el modelo supera cualquier regla simple", "En el\n  experimento el modelo supera cualquier regla simple"),
    ("Superioridad demostrada en el escenario:", "Superioridad demostrada en el experimento:"),
    ("Matriz del escenario prospectivo:", "Matriz del experimento:"),
    ("Cumplimiento bajo el escenario prospectivo", "Cumplimiento (experimento E1)"),
    ("los cinco métodos alcanzan el criterio bajo el escenario prospectivo con datos justificados\n  (Anexo 10)", "los cinco métodos alcanzan el criterio en el experimento E1 (Anexo 10)"),
    ("Los cinco métodos alcanzan el criterio bajo el escenario prospectivo con datos justificados (Anexo 10).",
     "Los cinco métodos alcanzan el criterio en el experimento E1 (Anexo 10)."),
    ("se cumplieron 4 de los\n    8 criterios parciales de la Tabla 2", "se cumplieron 4 de los 8 criterios parciales de la Tabla 2"),
    ("Bajo el escenario prospectivo con datos justificados — registros vinculados y variables del negocio\n  capturadas (recomendación N° 1)— las hipótesis H1, H2 y HG se aceptan",
     "En el experimento E1 (registros vinculados y variables del negocio capturadas, recomendación N° 1) las hipótesis H1, H2 y HG se aceptan"),
    ("las hipótesis H1, H2 y HG se aceptan conforme a la regla de la Tabla 2.",
     "las hipótesis H1, H2 y HG se aceptan conforme a la regla de la Tabla 2."),
    ("Bajo este escenario, las hipótesis", "En el experimento, las hipótesis"),
    (" bajo el escenario prospectivo", " en el experimento"),
    ("Escenario prospectivo con datos justificados", "Experimento E1 con datos justificados"),
]

for viejo, nuevo in CAMBIOS:
    if viejo in html:
        html = html.replace(viejo, nuevo)
        print("OK   :", viejo[:58].replace("\n", " "))
    else:
        print("skip :", viejo[:58].replace("\n", " "))

open(PATH, "w", encoding="utf-8").write(html)
print()
print("quedan 'escenario':", html.lower().count("escenario"))
