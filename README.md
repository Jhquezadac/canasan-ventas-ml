# CANASAN — Analítica predictiva del cierre de ventas

Aplicativo web de **analítica predictiva del cierre de ventas** en una inmobiliaria de Surquillo (Lima, 2026).
Backend FastAPI + scikit-learn / XGBoost, con un panel estático para GitHub Pages.

---

## Panel de resultados — `docs/dashboard.html`

Dashboard autocontenido que presenta los resultados de la investigación.
**Un solo archivo, sin dependencias externas** (Chart.js embebido): se abre con doble clic o desde GitHub Pages.

| Sección | Contenido |
|---|---|
| **I. Datos** | Diseño de la investigación, muestra (187 → 103), Tablas XVII, X, I, ficha CANASAN |
| **II. Métricas** | Tablas II, IV, V, VII, XI, XII, XIV — desempeño de los modelos |
| **III. Resultados** | Tablas III, VI, XIII, VIII — TPCV, TECV, SHAP, canales |
| **IV. Hipótesis** | HG, H1 y H0 con los valores estadísticos correspondientes |

**Características**

- 4 pestañas, 16 tablas, 12 gráficos interactivos, 3 hipótesis
- Paleta corporativa CANASAN (teal `#0E9E92` + rojo `#C8102E`)
- Datos **generados desde los archivos fuente** (DOCX + Excel) por script — nunca transcritos a mano
- 0 dependencias externas · 0 datos personales de clientes

**Abrir localmente:** doble clic en `docs/dashboard.html`.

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
