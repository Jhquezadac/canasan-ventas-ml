# -*- coding: utf-8 -*-
"""Elimina los restos colgantes del bloque JS de la sección IV (causan el SyntaxError)."""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

P = r"C:\Users\Lilly\AppData\Local\Temp\opencode\canasan-ventas-ml\docs\dashboard.html"
h = open(P, encoding="utf-8").read()

lineas = h.split("\n")
salida = []
skip = False
eliminadas = 0
for l in lineas:
    st = l.strip()
    if st.startswith("/* ---------- Secci") and "IV" in st:
        skip = True
        eliminadas += 1
        continue
    if skip:
        eliminadas += 1
        if ".join" in st or st.endswith('");') or 'join("");' in st:
            skip = False
        continue
    salida.append(l)

h2 = "\n".join(salida)
open(P, "w", encoding="utf-8").write(h2)
print("líneas eliminadas:", eliminadas)

# balance del JS
m = re.search(r"<script>(.*?)</script>", h2, re.S)
js = m.group(1)
bal = {"(": 0, "{": 0, "[": 0}
pares = {")": "(", "}": "{", "]": "["}
for ch in js:
    if ch in bal:
        bal[ch] += 1
    elif ch in pares:
        bal[pares[ch]] -= 1
print("balance JS:", bal)
print("restos 'Sección IV':", "Secci" in js and "IV ---" in js)
print("restos 'hipotesis':", js.count("hipotesis"))
