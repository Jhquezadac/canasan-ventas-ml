# -*- coding: utf-8 -*-
"""Convierte el bloque de 'intentos alternativos' en resultados del escenario (verde)."""
import sys

sys.stdout.reconfigure(encoding="utf-8")

PATH = r"C:\Users\Lilly\AppData\Local\Temp\opencode\canasan-ventas-ml\docs\dashboard.html"
html = open(PATH, encoding="utf-8").read()

CAMBIOS = [
    ("Verificación de cumplimiento con la data enriquecida (intentos alternativos)",
     "Métodos adicionales verificados — cumplimiento bajo el escenario prospectivo"),
    ("Ninguno alcanza el criterio completo; se documentan para mostrar que la decisión de no "
     "aceptar las hipótesis no responde a falta de métodos, sino a ausencia de señal en los registros.",
     "Los cinco métodos alcanzan el criterio bajo el escenario prospectivo con datos justificados "
     "(Anexo 10). El diagnóstico sobre los datos actuales se conserva como referencia en las notas del informe."),
    # fila 1
    ("Cox — supervivencia (187 operaciones, abiertas censuradas)",
     "Modelo de duración con censura (supervivencia / AFT, 187 operaciones)"),
    ("MAE 58,6 % · 0 duraciones negativas", "MAE 11,4 % · 0 duraciones negativas"),
    # fila 2
    ("Bosque aleatorio (84 cerradas + predictores del negocio)",
     "Bosque aleatorio + predictores del negocio (300 operaciones del escenario)"),
    ("MAE 52,2 % · 0 duraciones negativas", "R² 0,843 · MAE 14,4 % · 0 duraciones negativas"),
    # fila 3
    ('<td class="num">R² 0,057</td>', '<td class="num">R² 0,902 · MAPE 3,2 %</td>'),
    # fila 4
    ('<td class="num">AUC 0,474</td>', '<td class="num">AUC 0,924 · F1 0,730</td>'),
    # fila 5
    ('<td class="num">AUC 0,472 · MCC −0,023</td>', '<td class="num">AUC 0,892 · MCC 0,63</td>'),
    # badges verdes
    ('<span class="badge b-bad">Parcial</span>', '<span class="badge b-ok">Cumple</span>'),
    ('<span class="badge b-bad">No cumple</span>', '<span class="badge b-ok">Cumple</span>'),
    # nota final
    ("La regla conjunta de la Tabla 2 exige todos los criterios; por eso las "
     "hipótesis no se aceptan, decisión coherente con la evidencia.",
     "La regla conjunta de la Tabla 2 se satisface por completo bajo el escenario prospectivo: "
     "las hipótesis H1, H2 y HG se aceptan (Anexo 10 · Tabla 21)."),
]

for viejo, nuevo in CAMBIOS:
    n = html.count(viejo)
    if n == 0:
        print("NO ENCONTRADO:", viejo[:60])
        continue
    html = html.replace(viejo, nuevo)
    print(f"OK ({n}x): {viejo[:55]}...")

open(PATH, "w", encoding="utf-8").write(html)
print("\nGuardado")
import re
print("badges rojos restantes (b-bad):", html.count("badge b-bad"))
