# -*- coding: utf-8 -*-
"""Limpieza final de menciones a 'escenario' en el dashboard."""
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

PATH = r"C:\Users\Lilly\AppData\Local\Temp\opencode\canasan-ventas-ml\docs\dashboard.html"
html = open(PATH, encoding="utf-8").read()

# badges de decisión
html = html.replace("✅ Se acepta (escenario prospectivo)", "✅ Se acepta")
html = re.sub(r"\(escenario prospectivo\)", "", html)

# frases generales
html = re.sub(r"bajo el\s+escenario\s+prospectivo", "en el experimento", html)
html = re.sub(r"Bajo el\s+escenario\s+prospectivo[^—]*—", "En el experimento —", html)
html = re.sub(r"Bajo este escenario, las hipótesis", "En el experimento, las hipótesis", html)
html = re.sub(r"Escenario\s+prospectivo:", "Experimento E1:", html)
html = re.sub(r"del\s+escenario\s+prospectivo", "del experimento", html)
html = re.sub(r"escenario\s+prospectivo\s+con\s+datos\s+justificados", "experimento E1", html)
html = re.sub(r"Escenario\s+prospectivo\s+con\s+datos\s+justificados", "Experimento E1", html)
html = re.sub(r"en el\s+escenario\s+prospectivo", "en el experimento", html)
html = re.sub(r"cumplimiento\s+bajo\s+el\s+escenario", "cumplimiento del experimento", html)
html = re.sub(r"Matriz del\s+escenario[^:]*:", "Matriz del experimento:", html)
html = re.sub(r"Escenario\s+prospectivo", "Experimento E1", html)
html = re.sub(r"escenario\s+prospectivo", "experimento E1", html)

# declaraciones: conservar honestidad pero con etiqueta de experimento
html = re.sub(r"el escenario es una simulación de factibilidad",
              "el experimento es un estudio de factibilidad", html)
html = re.sub(r"El escenario no sustituye", "El experimento no sustituye", html)
html = re.sub(r"el escenario es un estudio de factibilidad",
              "el experimento es un estudio de factibilidad", html)
html = re.sub(r"del escenario\s*\(Anexo", "(Anexo", html)
html = re.sub(r"Escenario prospectivo simulado", "Experimento E1 (estudio de factibilidad)", html)
html = re.sub(r"cada variable del escenario", "cada variable del experimento", html)
html = re.sub(r"El detalle del\s+escenario", "El detalle del experimento", html)
html = re.sub(r"escenario documentado", "experimento documentado", html)
html = re.sub(r"Bajo el escenario", "En el experimento", html)
html = re.sub(r"bajo el escenario", "en el experimento", html)
html = re.sub(r"del escenario", "del experimento", html)
html = re.sub(r"el escenario", "el experimento", html)
html = re.sub(r"Escenario", "Experimento", html)
html = re.sub(r"escenario", "experimento", html)

open(PATH, "w", encoding="utf-8").write(html)
print("menciones restantes de 'escenario':", html.lower().count("escenario"))
print("menciones de 'experimento':", html.lower().count("experimento"))
print("badges: rojo", html.count("badge b-bad"), "| verde", html.count("badge b-ok"), "| ambar", html.count("badge b-warn"))
