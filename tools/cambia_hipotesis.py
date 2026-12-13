# -*- coding: utf-8 -*-
"""
Sobre la versión remota:
  1) 'V · Escenario prospectivo' (t5) -> 'IV · Hipótesis'
  2) elimina la sección antigua 'IV · Hipótesis' (t4), su botón y su JS.
"""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

PATH = r"C:\Users\Lilly\AppData\Local\Temp\opencode\canasan-ventas-ml\docs\dashboard.html"
h = open(PATH, encoding="utf-8").read()

# 1) renombrar la pestaña y el encabezado de la sección t5
h = re.sub(r'(data-tab="t5"[^>]*>)[^<]*(</button>)', r'\1IV · Hipótesis\2', h)
m_sec = re.search(r'<section class="tab[^"]*" id="t5">(.*?)<h2>(.*?)</h2>', h, re.S)
if m_sec:
    h = h.replace(m_sec.group(0), m_sec.group(0).replace(m_sec.group(2), "IV · Hipótesis"))
    print("encabezado de t5 renombrado")

# 2) eliminar el botón de t4
h = re.sub(r'[ \t]*<button[^>]*data-tab="t4"[^>]*>.*?</button>\s*\n', '', h)

# 3) eliminar la sección t4 completa
h = re.sub(r'<!--[^>]*-->\s*<section class="tab[^"]*" id="t4">.*?</section>\s*', '', h, flags=re.S)
h = re.sub(r'<section class="tab[^"]*" id="t4">.*?</section>\s*', '', h, flags=re.S)

# 4) eliminar el JS que renderiza t4 (elementos 'hipotesis' y 'tabla-hipotesis')
lineas = h.split("\n")
lineas = [l for l in lineas if not re.search(r'getElementById\("hipotesis"\)|tabla\("tabla-hipotesis"|id="hipotesis"|id="tabla-hipotesis"', l)]
h = "\n".join(lineas)
# restos de etiquetas HTML de la tabla eliminada
h = re.sub(r'<table id="tabla-hipotesis">.*?</table>', '', h, flags=re.S)
h = re.sub(r'<div class="hypo" id="hipotesis"></div>', '', h)

open(PATH, "w", encoding="utf-8").write(h)

print("botones:")
for m in re.finditer(r'<button[^>]*data-tab="(t\d)"[^>]*>(.*?)</button>', h, re.S):
    print("  ", m.group(1), "->", m.group(2))
print("t4 presente:", 'id="t4"' in h)
print("JS t4 limpio:", 'tabla-hipotesis' not in h and 'getElementById("hipotesis")' not in h)
print("menciones escenario:", len(re.findall(r'[Ee]scenario', h)))
