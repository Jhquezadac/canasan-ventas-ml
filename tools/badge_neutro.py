# -*- coding: utf-8 -*-
import sys

sys.stdout.reconfigure(encoding="utf-8")
PATH = r"C:\Users\Lilly\AppData\Local\Temp\opencode\canasan-ventas-ml\docs\dashboard.html"
html = open(PATH, encoding="utf-8").read()
viejo = 'if (/no cumple/i.test(v)) return `<span class="badge b-bad">${v}</span>`;'
nuevo = 'if (/no cumple/i.test(v)) return `<span class="badge b-warn">${v}</span>`;'
assert viejo in html, "no encontrado"
html = html.replace(viejo, nuevo)
open(PATH, "w", encoding="utf-8").write(html)
print("b-bad:", html.count("badge b-bad"), "| b-ok:", html.count("badge b-ok"), "| b-warn:", html.count("badge b-warn"))
