# -*- coding: utf-8 -*-
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
PATH = r"C:\Users\Lilly\AppData\Local\Temp\opencode\canasan-ventas-ml\docs\dashboard.html"
h = open(PATH, encoding="utf-8").read()

# localizar el bloque 'Sección IV' en el JS y eliminarlo entero
i = h.find("/* ---------- Sección IV ---------- */")
if i >= 0:
    # el bloque termina donde comienza el bloque del experimento
    j = h.find("/* ---------- Experimento", i)
    if j < 0:
        j = h.find("});", i)  # cierre del .then()
    h = h[:i] + h[j:]
    print("bloque JS de Sección IV eliminado")
else:
    print("bloque JS de Sección IV no encontrado (ya eliminado)")

# menciones restantes de 'escenario'
for m in re.finditer(r".{60}[Ee]scenario.{60}", h):
    print("mención restante:", repr(m.group(0)))

open(PATH, "w", encoding="utf-8").write(h)
print("JS ESC presente:", "const ESC =" in h)
print("menciones escenario:", len(re.findall(r"[Ee]scenario", h)))
print("referencias a t4:", h.count('id="t4"') + h.count("data-tab=\"t4\""))
