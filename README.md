# CANASAN — Analítica predictiva del cierre de ventas

Aplicativo web de **analítica predictiva del cierre de ventas** en una inmobiliaria de Surquillo (Lima, 2026).
Backend FastAPI + scikit-learn / XGBoost, con un panel estático para GitHub Pages.

---

## Panel de resultados - `docs/dashboard.html`

Dashboard estático que presenta los resultados de la investigación, con la estructura
de secciones verificables (datos, métricas, resultados, hipótesis).

| Sección | Contenido |
|---|---|
| **I. Datos** | Conciliación de las dos bases (949 → 911 → 187 → 20 y 2356 → 1348), embudo del TPV, depuración CRISP-DM, fichas CANASAN y CRM |
| **II. Métricas** | Tablas 2, 4, 5, 7, 11, 12 y 14 del informe (numeración arábiga) + verificación informe vs recalculado |
| **III. Resultados** | Tablas 3, 6, 8, 9, 13 y 15, series de las fichas 1 y 2, resultados por proyecto y detalle de las 20 operaciones |
| **IV. Hipótesis** | Tabla 16: H1, H2 y HG — decisión según la regla declarada (no se aceptan) |

**Características**

- 4 pestañas, tablas del informe y gráficos con Chart.js (CDN)
- Datos **generados desde los archivos fuente** con `tools/genera_datos.py` — nunca
  transcritos a mano — y contrastados en `docs/data/verificacion.json` (10/10 conformes)
- Cifras concordantes con el documento final `LIMA ESTE_PI_QUEZADA.JHOSEPH.docx`
- Descargas JSON de agregados, cifras del informe y verificación
- 0 datos personales de clientes (solo agregados numéricos)

**Abrir localmente:** servir `docs/` con `python -m http.server` (los JSON se cargan por fetch).

**En línea (GitHub Pages):**
<https://jhquezadac.github.io/canasan-ventas-ml/dashboard.html>

---

## Estructura del repositorio

```
backend/    API FastAPI + modelos de ML
frontend/   (en desarrollo)
docs/       Panel estático para GitHub Pages
  index.html     Demo de predicción en navegador
  dashboard.html Dashboard de resultados (este archivo)
  data/          JSON calculados (agregados, cifras del informe, verificación)
tools/      genera_datos.py (recalcula los JSON), actualiza_demo.py
run.py      Punto de arranque
INICIAR.bat Arranque en Windows
```

## Inicio rápido

```bash
pip install -r requirements.txt
python run.py
```

## Datos

Los conjuntos de datos con información personal (DNI, nombres y teléfonos de clientes) **no se publican**
y están excluidos del repositorio vía `.gitignore` (`data/*.xlsx`).

---

*Documento de tesis: Quezada Carbajal, Jhoseph — 2026.*
