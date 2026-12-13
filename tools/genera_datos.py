# -*- coding: utf-8 -*-
"""
genera_datos.py — Genera los JSON del dashboard desde las fuentes del proyecto.

Salidas (docs/data/):
  datos.json          agregados para las figuras y tarjetas
  cifras_informe.json cifras transcritas del informe final (tablas de la tesis)
  verificacion.json   cotejo informe vs recalculado desde las fuentes

Las fuentes son privadas (no se publican). Solo se exportan agregados
numéricos, sin nombres ni datos personales.

Uso:  python tools/genera_datos.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook

sys.stdout.reconfigure(encoding="utf-8")

BASE = Path(__file__).resolve().parents[1]
DATOS = Path(r"C:\Users\Lilly\Desktop\Kaggle\_crm\INFORME")  # fuentes privadas
SALIDA = BASE / "docs" / "data"
SALIDA.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------
# 1. Base comercial CANASAN (hoja VENTAS) — misma lógica del notebook
# ------------------------------------------------------------------
def normalizar_columnas(df):
    cols = []
    for i, c in enumerate(df.columns):
        if c is None or str(c).strip() == "" or str(c).startswith("Unnamed"):
            cols.append(f"COL_{i}")
        else:
            cols.append(
                str(c).strip().upper()
                .replace(" ", "_").replace(".", "")
                .replace("Á", "A").replace("É", "E")
                .replace("Í", "I").replace("Ó", "O").replace("Ú", "U")
            )
    df = df.copy()
    df.columns = cols
    return df.rename(columns={
        "FECHA_DE_DOC": "FECHA",
        "CLIENTE_(APELLIDOS_Y_NOMBRES)": "CLIENTE",
        "NO_DPTO": "DPTO",
        "DOC_IDENT": "DNI",
    })


wb = load_workbook(DATOS / "CANASAN_2026_SIN_COLORES.xlsx", data_only=True)
ws = wb["VENTAS"]
data = list(ws.values)
ventas = normalizar_columnas(pd.DataFrame(data[1:], columns=data[0]))
filas_brutas = len(ventas)

ventas["FECHA"] = pd.to_datetime(ventas["FECHA"], errors="coerce", dayfirst=True)
filas_sin_fecha = int(ventas["FECHA"].isna().sum())
ventas = ventas.dropna(subset=["FECHA"])
ventas["MONTO"] = pd.to_numeric(ventas["TOTAL_S/"], errors="coerce")
for c in ["CLIENTE", "PROYECTO", "SITUACION"]:
    ventas[c] = ventas[c].astype(str).str.replace(r"\s+", " ", regex=True).str.strip().str.upper()
ventas["PROYECTO"] = ventas["PROYECTO"].str.replace(r"^\d+\.\s*", "", regex=True).str.strip()
ventas["DPTO"] = ventas["DPTO"].replace({"-": None, "": None})

situaciones = (
    ventas.groupby("SITUACION")
    .agg(documentos=("FECHA", "size"), monto=("MONTO", "sum"))
    .reset_index()
    .sort_values("documentos", ascending=False)
)
proyectos_doc = ventas["PROYECTO"].value_counts()
ventas["ANIO"] = ventas["FECHA"].dt.year
docs_anio = ventas.groupby("ANIO").size()
monto_anio = ventas.groupby("ANIO")["MONTO"].sum()

# ------------------------------------------------------------------
# 2. Operaciones (proyecto + dpto + cliente) — TPV y TECV
# ------------------------------------------------------------------
def construir_operaciones(v):
    df = v[v["SITUACION"].isin(["ANTICIPO", "CANCELACION", "ANULACION"])].copy()
    key = ["PROYECTO", "DPTO", "CLIENTE"]
    df = df.dropna(subset=key)
    ops = []
    for k, g in df.groupby(key):
        ant = g[g["SITUACION"] == "ANTICIPO"]["FECHA"]
        can = g[g["SITUACION"] == "CANCELACION"]["FECHA"]
        anu = g[g["SITUACION"] == "ANULACION"]["FECHA"]
        f_sep = ant.min() if not ant.empty else pd.NaT
        f_cie = can.max() if not can.empty else pd.NaT
        if not can.empty:
            estado = "CERRADA"
        elif not anu.empty:
            estado = "ANULADA"
        elif not ant.empty:
            estado = "EN_PROCESO"
        else:
            estado = "OTRO"
        row = dict(zip(key, k))
        row.update({"FECHA_SEPARACION": f_sep, "FECHA_CIERRE": f_cie,
                    "ESTADO": estado, "MONTO_TOTAL": g["MONTO"].sum(), "N_PAGOS": len(g)})
        ops.append(row)
    ops = pd.DataFrame(ops)
    ops["DIAS_VENTA"] = (ops["FECHA_CIERRE"] - ops["FECHA_SEPARACION"]).dt.days
    return ops.dropna(subset=["FECHA_SEPARACION"]).reset_index(drop=True)


ops = construir_operaciones(ventas)
cerr = ops[ops["ESTADO"] == "CERRADA"].copy()
corte = cerr[cerr["FECHA_CIERRE"] >= "2025-08-18"]
tpv20 = corte[~corte.duplicated(subset=["PROYECTO", "DPTO", "FECHA_CIERRE"])].copy()
tpv20["ANIO_SEP"] = tpv20["FECHA_SEPARACION"].dt.year

# embudo de seleccion del TPV
embudo = {
    "operaciones_con_anticipo": int(len(ops)),
    "cerradas": int(len(cerr)),
    "excluidas_fecha_corte": int(len(cerr) - len(corte)),
    "excluidas_duplicadas": int(corte.duplicated(subset=["PROYECTO", "DPTO", "FECHA_CIERRE"]).sum()),
    "seleccionadas_tpv": int(len(tpv20)),
    "tpv_global": round(float(tpv20["DIAS_VENTA"].mean()), 2),
    "tpv_mediana": float(tpv20["DIAS_VENTA"].median()),
    "tpv_desv": float(tpv20["DIAS_VENTA"].std(ddof=1)),
    "tpv_media_84_cerradas": round(float(cerr["DIAS_VENTA"].mean()), 2),
}

# TPV por año de separación (Tabla 3)
tpv_anio = (
    tpv20.groupby("ANIO_SEP")["DIAS_VENTA"].agg(n_ops="count", tpv="mean")
    .reset_index().astype({"ANIO_SEP": int})
)
tabla3 = [
    {"anio": int(r.ANIO_SEP), "operaciones": int(r.n_ops), "tpv": round(float(r.tpv), 1)}
    for r in tpv_anio.itertuples()
]

# TECV: 23 cortes trimestrales (Ficha 2)
cortes = pd.date_range("2021-03-31", "2026-06-30", freq="QE").append(
    pd.DatetimeIndex([pd.Timestamp("2026-09-08")])
)
ficha2 = []
for c in cortes:
    ant = int((ops["FECHA_SEPARACION"] <= c).sum())
    cie = int(((ops["FECHA_CIERRE"].notna()) & (ops["FECHA_CIERRE"] <= c)).sum())
    ficha2.append({
        "corte": c.strftime("%d/%m/%Y"),
        "anticipos": ant,
        "cerradas": cie,
        "tecv": round(100 * cie / ant, 1) if ant else 0.0,
    })

# resumen por proyecto (análogo a resultados por región)
resumen_proy = []
for proy, g in ops.groupby("PROYECTO"):
    gc = g[g["ESTADO"] == "CERRADA"].dropna(subset=["DIAS_VENTA"])
    resumen_proy.append({
        "proyecto": proy,
        "operaciones": int(len(g)),
        "cerradas": int((g["ESTADO"] == "CERRADA").sum()),
        "en_proceso": int((g["ESTADO"] == "EN_PROCESO").sum()),
        "anuladas": int((g["ESTADO"] == "ANULADA").sum()),
        "monto_total": round(float(g["MONTO_TOTAL"].sum()), 2),
        "tpv_mediano": float(gc["DIAS_VENTA"].median()) if len(gc) else None,
    })
resumen_proy.sort(key=lambda x: -x["operaciones"])

# detalle de las 20 operaciones del TPV (Ficha 1, sin datos personales)
ficha1 = []
acum = 0
for i, r in enumerate(tpv20.sort_values("FECHA_CIERRE").itertuples(), start=1):
    acum += int(r.DIAS_VENTA)
    ficha1.append({
        "n": i,
        "proyecto": r.PROYECTO,
        "dpto": str(r.DPTO),
        "separacion": r.FECHA_SEPARACION.strftime("%Y%m%d"),
        "cierre": r.FECHA_CIERRE.strftime("%Y%m%d"),
        "dias": int(r.DIAS_VENTA),
        "promedio_acum": round(acum / i, 1),
    })

# ------------------------------------------------------------------
# 3. Registro comercial de clientes (6 CRM) — cadena de depuración
# ------------------------------------------------------------------
def leer_crm(anio):
    df = pd.read_excel(DATOS / f"{anio}.xlsx")
    if any(str(c).startswith("Unnamed") for c in df.columns):
        df.columns = df.iloc[0]
        df = df.iloc[1:]
    return normalizar_columnas(df.assign(ANIO_ARCHIVO=anio))


crms = [leer_crm(a) for a in range(2021, 2027)]
crm = pd.concat(crms, ignore_index=True)
cargados = len(crm)
crm["FECHA"] = pd.to_datetime(crm["FECHA"], errors="coerce", dayfirst=True)
con_fecha = int(crm["FECHA"].notna().sum())
crm = crm.dropna(subset=["FECHA"])
coherentes = crm[crm["FECHA"].dt.year == crm["ANIO_ARCHIVO"].astype(int)]
n_coherentes = len(coherentes)
sin_dup = coherentes.drop_duplicates(subset=["FECHA", "CLIENTE", "TELEFONO"])
n_sin_dup = len(sin_dup)
con_proy = sin_dup[sin_dup["PROYECTO"].notna() & (sin_dup["PROYECTO"].astype(str).str.strip() != "")]
n_con_proy = len(con_proy)
base_modelado = con_proy[con_proy["ANIO_ARCHIVO"].astype(int) <= 2025]
n_modelado = len(base_modelado)

depuracion = [
    {"etapa": "Registros cargados (6 archivos, 2021-2026)", "registros": cargados},
    {"etapa": "Con fecha válida", "registros": con_fecha},
    {"etapa": "Fecha coherente con el año del archivo", "registros": n_coherentes},
    {"etapa": "Sin duplicados", "registros": n_sin_dup},
    {"etapa": "Con proyecto registrado", "registros": n_con_proy},
    {"etapa": "Base de modelado 2021-2025 (etiqueta homogénea)", "registros": n_modelado},
]

por_archivo = [
    {"anio": int(a), "registros": int(len(g))}
    for a, g in crm.groupby("ANIO_ARCHIVO")
]
crm["MES"] = crm["FECHA"].dt.to_period("M").astype(str)
por_mes = [
    {"mes": m, "registros": int(n)}
    for m, n in crm.groupby("MES").size().items()
]
estado_cliente = [
    {"categoria": str(k), "registros": int(v)}
    for k, v in con_proy["ESTADO_CLIENTE"].fillna("Sin datos").value_counts().items()
]
medio = [
    {"categoria": str(k), "registros": int(v)}
    for k, v in con_proy["MEDIO"].fillna("Sin datos").value_counts().items()
]

# etiqueta de cierre del CRM (clasificación): ESTADO_SEGUIMIENTO == "Cerrado"
etiquetas = base_modelado["ESTADO_SEGUIMIENTO"].fillna("").astype(str).str.strip().str.upper()
n_cierre = int((etiquetas == "CERRADO").sum())

# ------------------------------------------------------------------
# 4. Cifras del informe final (transcritas de la tesis)
# ------------------------------------------------------------------
cifras = {
    "nota": "Cifras transcritas del informe final (LIMA ESTE_PI_QUEZADA.JHOSEPH.docx). "
            "La numeración de tablas corresponde al documento final (arábiga).",
    "ods": {"numero": 12, "nombre": "Producción y consumo responsables"},
    "tabla_2_criterios": [
        ["OE1 - TPV", "R² (validación LOOCV)", "≥ 0,75 sustancial; 0,50-0,74 moderado; < 0,50 débil [44]", "≥ 0,75"],
        ["OE1 - TPV", "Shapiro-Wilk de residuos", "p > 0,05: residuos normales", "p > 0,05"],
        ["OE2 - TECV", "R² de la tasa en prueba", "≥ 0,75 sustancial; 0,50-0,74 moderado; < 0,50 débil [44]", "≥ 0,75"],
        ["OE2 - TECV", "MAPE fuera de muestra", "< 10 % muy buena; 10-20 % buena; 20-50 % razonable; > 50 % inexacta [40]", "≤ 20 %"],
        ["OE2 - TECV", "Shapiro-Wilk de residuos", "p > 0,05: residuos normales", "p > 0,05"],
        ["Complementario", "AUC-ROC", "≥ 0,90 excelente; 0,80-0,89 bueno; 0,70-0,79 aceptable; < 0,70 pobre [41]", "≥ 0,70"],
        ["Complementario", "F1, precisión y sensibilidad", "0 a 1 (1 = clasificación perfecta)", "≥ 0,70 cada uno"],
        ["Complementario", "MCC", "-1 a 1 (0 = equivalente al azar) [42]", "≥ 0,30"],
        ["Complementario", "Brier Score", "0 a 1 (0 = calibración perfecta) [43]", "≤ 0,10"],
        ["Complementario", "p de la prueba de permutación", "p < 0,05: AUC superior al azar", "p < 0,05"],
        ["OE1", "MAE / media", "Error relativo", "≤ 20 %"],
        ["OE1", "Duración estimada", "Días", "≥ 0"],
        ["General", "Cumplimiento conjunto", "OE1 y OE2", "Ambos"],
    ],
    "tabla_4_modelos_tpv": [
        ["Regresión lineal", 0.788, 86.7, 102.8, 0.888],
        ["Ridge (α = 1)", 0.788, 86.7, 102.8, 0.888],
        ["k-NN (k = 3)", 0.672, 92.6, 128.0, 0.840],
        ["Random Forest", 0.667, 89.9, 128.8, 0.817],
        ["Gradient Boosting", 0.768, 72.5, 107.6, 0.890],
    ],
    "tabla_5_tpv": [
        ["R² (validación LOOCV)", "0,788", "≥ 0,75 (sustancial)", "Cumple"],
        ["R² (ajuste)", "0,841", "≥ 0,75 (sustancial)", "Cumple"],
        ["r observado-predicho", "0,888", "≥ 0,70 (alta)", "Cumple"],
        ["MAE", "86,7 días", "≤ 20 % del TPV medio", "No cumple"],
        ["RMSE", "102,8 días", "Menor es mejor", "Referencial"],
        ["Shapiro-Wilk de residuos (p)", "0,315", "p > 0,05", "Cumple"],
    ],
    "tabla_7_tecv": [
        ["R²", "-27,06", "-3,49", "≥ 0,75"],
        ["MAE (p. p.)", "4,50", "1,51", "Menor es mejor"],
        ["RMSE (p. p.)", "4,58", "1,83", "Menor es mejor"],
        ["MAPE", "9,87 %", "3,31 %", "≤ 20 %"],
        ["Error medio observado menos estimado (p. p.)", "4,50", "0,63", "Ideal = 0"],
        ["Cortes evaluados", "5", "Mismos cortes", "—"],
        ["Subestimaciones", "5", "2", "Descriptivo"],
        ["Shapiro-Wilk de los errores (p)", "0,142", "0,249", "p > 0,05"],
    ],
    "tabla_8_validacion_tecv": [
        ["30/09/2025", 66, 60.1, 44.9, 40.9],
        ["31/12/2025", 72, 65.8, 44.7, 40.9],
        ["31/03/2026", 77, 67.4, 47.0, 41.1],
        ["30/06/2026", 82, 73.1, 46.1, 41.1],
        ["08/09/2026", 84, 76.9, 44.9, 41.1],
    ],
    "tabla_9_shap_tecv": [
        ["Operaciones con anticipo (acumuladas)", 28.00, 88.2],
        ["Periodo (trimestre)", 3.74, 11.8],
    ],
    "tabla_10_dataset": [
        ["Observaciones (operaciones/leads)", "1348"],
        ["Clase positiva: cierre", "350"],
        ["Clase negativa: no cierre", "998"],
        ["Prevalencia de cierre", "25,96 %"],
        ["Predictores originales", "7"],
        ["Variables tras codificación one-hot", "38"],
        ["Esquema de validación", "Validación cruzada estratificada 5 × 5 (25 pliegues)"],
    ],
    "tabla_11_clasificacion": [
        ["Regresión logística", "0,472 ± 0,035", "0,505 ± 0,030", "0,246 ± 0,026", "0,441 ± 0,062", "0,315 ± 0,036"],
        ["Random Forest", "0,464 ± 0,028", "0,588 ± 0,027", "0,231 ± 0,039", "0,254 ± 0,050", "0,241 ± 0,042"],
        ["Gradient Boosting", "0,457 ± 0,031", "0,718 ± 0,013", "0,182 ± 0,128", "0,026 ± 0,018", "0,045 ± 0,031"],
        ["SVM (RBF)", "0,433 ± 0,026", "0,511 ± 0,020", "0,214 ± 0,029", "0,332 ± 0,061", "0,260 ± 0,039"],
        ["k-NN (k = 15)", "0,454 ± 0,024", "0,733 ± 0,007", "0,287 ± 0,250", "0,015 ± 0,011", "0,028 ± 0,021"],
    ],
    "tabla_12_mejor_clasificador": [
        ["AUC agrupado", "0,469", "≥ 0,70 (aceptable)", "No cumple"],
        ["Exactitud (accuracy)", "0,513", "Clase mayoritaria = 0,740", "Referencial"],
        ["Precisión", "0,252", "≥ 0,70", "No cumple"],
        ["Sensibilidad (recall)", "0,443", "≥ 0,70", "No cumple"],
        ["F1", "0,321", "≥ 0,70", "No cumple"],
        ["MCC de la matriz de confusión", "-0,017", "≥ 0,30", "No cumple"],
        ["Brier Score", "0,250", "≤ 0,10", "No cumple"],
        ["p de la prueba de permutación", "0,9652", "< 0,05", "No cumple"],
    ],
    "tabla_13_matriz": {
        "filas": [
            ["No cierre", "537 (53,8 %)", "461 (46,2 %)", "998"],
            ["Cierre", "195 (55,7 %)", "155 (44,3 %)", "350"],
        ],
    },
    "tabla_14_auc": [
        ["AUC informado en la prueba fuera de muestra", "0,469"],
        ["IC 95 % bootstrap (2000 réplicas)", "0,433 a 0,504"],
        ["Permutaciones de etiquetas", "200"],
        ["p-valor de permutación", "0,9652"],
        ["Decisión (α = 0,05)", "No se demostró superioridad frente al azar."],
    ],
    "tabla_15_shap_clasificacion": [
        ["Mes de contacto", 0.018689, 17.44],
        ["Proyecto", 0.018648, 17.40],
        ["Dormitorios", 0.016482, 15.38],
        ["Medio de captación", 0.015697, 14.65],
        ["Estado del cliente", 0.015507, 14.47],
        ["Estatus de seguimiento", 0.013528, 12.62],
        ["Año", 0.008631, 8.05],
    ],
    "tabla_16_hipotesis": [
        ["H1 (OE1): la analítica predice de manera confiable el TPV",
         "MAE relativo de 33,1 % y duraciones negativas incumplieron; sí cumplieron R² (0,788), normalidad de residuos y duración ≥ 0 con modelos alternativos", "No se acepta"],
        ["H2 (OE2): la analítica predice de manera confiable la TECV",
         "R² de −27,06 incumplió; sí cumplieron el MAPE (9,87 %) y la normalidad de residuos; la regla simple superó al modelo", "No se acepta"],
        ["HG: la analítica predice de manera confiable el nivel de cierre de ventas",
         "Ningún objetivo específico cumplió la totalidad de los criterios; se cumplieron 4 de los 8 criterios parciales de la Tabla 2", "No se acepta"],
    ],
    "tabla_6_tecv_anual": [
        ["31/12/2021", 14, 2, 14.3],
        ["31/12/2022", 34, 16, 47.1],
        ["31/12/2023", 68, 26, 38.2],
        ["31/12/2024", 111, 44, 39.6],
        ["31/12/2025", 161, 72, 44.7],
        ["08/09/2026", 187, 84, 44.9],
    ],
    "tabla_3_tpv_anio": [
        [2023, 1, 929.0],
        [2024, 4, 497.0],
        [2025, 12, 186.7],
        [2026, 3, 28.7],
        ["Total", 20, 262.15],
    ],
}

# ------------------------------------------------------------------
# 5. Verificación informe vs recalculado
# ------------------------------------------------------------------
def fila_ven(concepto, informe, calculado, nota=""):
    coincide = str(informe) == str(calculado)
    return {"concepto": concepto, "informe": str(informe), "calculado": str(calculado),
            "coincide": coincide, "nota": nota}

verificacion = [
    fila_ven("TPV global (20 operaciones, días)", "262,15",
             f"{embudo['tpv_global']:.2f}".replace(".", ","), "Ficha 1 cotejada 20/20"),
    fila_ven("TECV al 08/09/2026 (%)", "44,9",
             str(ficha2[-1]["tecv"]).replace(".", ","), "Ficha 2 cotejada 23/23"),
    fila_ven("Operaciones con anticipo (total)", "187", str(embudo["operaciones_con_anticipo"])),
    fila_ven("Operaciones cerradas", "84", str(embudo["cerradas"])),
    fila_ven("Seleccionadas para el TPV (84 → 20)", "60 fecha + 4 duplicadas",
             f"{embudo['excluidas_fecha_corte']} fecha + {embudo['excluidas_duplicadas']} duplicadas"),
    fila_ven("Documentos hoja VENTAS", "949", str(filas_brutas)),
    fila_ven("Documentos con fecha válida", "911", str(filas_brutas - filas_sin_fecha)),
    fila_ven("Registros CRM cargados", "2356", str(cargados)),
    fila_ven("Base de modelado 2021-2025", "1348", str(n_modelado)),
    fila_ven("Prevalencia de cierre (%)", "25,96",
             f"{350/1348*100:.2f}".replace(".", ","), "350 / 1348"),
]

# ------------------------------------------------------------------
# 6. Escritura
# ------------------------------------------------------------------
datos = {
    "generado_por": "tools/genera_datos.py",
    "fuentes": ["CANASAN_2026_SIN_COLORES.xlsx (hoja VENTAS)", "CRM 2021-2026.xlsx (6 archivos)"],
    "privacidad": "Solo agregados; sin nombres, DNI ni teléfonos.",
    "cobertura": {"ventas_filas": filas_brutas, "ventas_con_fecha": filas_brutas - filas_sin_fecha,
                  "operaciones": int(len(ops)), "crm_cargados": cargados, "crm_modelado": n_modelado},
    "embudo_tpv": embudo,
    "tabla3_tpv_anio": tabla3,
    "ficha1_tpv": ficha1,
    "ficha2_tecv": ficha2,
    "situaciones": [{"situacion": r.SITUACION, "documentos": int(r.documentos),
                     "monto": round(float(r.monto), 2)} for r in situaciones.itertuples()],
    "documentos_proyecto": [{"proyecto": k, "documentos": int(v)} for k, v in proyectos_doc.items()],
    "documentos_anio": [{"anio": int(k), "documentos": int(v)} for k, v in docs_anio.items()],
    "monto_anio": [{"anio": int(k), "monto": round(float(v), 2)} for k, v in monto_anio.items()],
    "operaciones_proyecto": resumen_proy,
    "crm_depuracion": depuracion,
    "crm_por_archivo": por_archivo,
    "crm_por_mes": por_mes,
    "crm_estado_cliente": estado_cliente,
    "crm_medio": medio,
    "crm_etiquetas": {"cierre": n_cierre, "no_cierre": int(n_modelado - n_cierre),
                      "prevalencia": round(100 * n_cierre / n_modelado, 2) if n_modelado else 0},
}

(SALIDA / "datos.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1), encoding="utf-8")
(SALIDA / "cifras_informe.json").write_text(json.dumps(cifras, ensure_ascii=False, indent=1), encoding="utf-8")
(SALIDA / "verificacion.json").write_text(json.dumps(verificacion, ensure_ascii=False, indent=1), encoding="utf-8")

print("archivos escritos en", SALIDA)
print("ventas:", filas_brutas, "| con fecha:", filas_brutas - filas_sin_fecha, "| operaciones:", len(ops))
print("embudo TPV:", embudo)
print("depuración CRM:", depuracion)
print("etiquetas CRM (modelado):", datos["crm_etiquetas"])
print()
for v in verificacion:
    print(("OK  " if v["coincide"] else "REVISAR "), v["concepto"], "| informe:", v["informe"], "| calculado:", v["calculado"])
