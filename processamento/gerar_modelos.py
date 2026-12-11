"""Gera os modelos vazios de cada planilha e um guia com todas as colunas.

    python gerar_modelos.py ../modelos

Colunas obrigatórias saem com o cabeçalho azul, as opcionais em cinza.
"""
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from esquemas import PLANILHAS

destino = Path(sys.argv[1] if len(sys.argv) > 1 else "../modelos")
destino.mkdir(parents=True, exist_ok=True)
negrito = Font(bold=True, color="FFFFFF")
fundo_obrig = PatternFill("solid", fgColor="1B64BE")
fundo_opc = PatternFill("solid", fgColor="666666")

guia = Workbook()
g = guia.active
g.title = "Guia"
g.append(["planilha", "dashboards", "coluna", "tipo", "obrigatória", "descrição / exemplo"])
for c in g[1]:
    c.font = Font(bold=True)

for nome, esq in PLANILHAS.items():
    wb = Workbook()
    ws = wb.active
    ws.title = nome[:31]
    ws.append([c[0] for c in esq["colunas"]])
    for cel, (_, _, obrig, _) in zip(ws[1], esq["colunas"]):
        cel.font = negrito
        cel.fill = fundo_obrig if obrig else fundo_opc
        ws.column_dimensions[cel.column_letter].width = max(14, len(cel.value) + 4)
    wb.save(destino / f"{nome}.xlsx")
    for col, tipo, obrig, desc in esq["colunas"]:
        g.append([nome, ", ".join(esq["dashboards"]), col, tipo, "sim" if obrig else "não", desc])

for col, w in zip("ABCDEF", (24, 36, 26, 10, 12, 70)):
    g.column_dimensions[col].width = w
guia.save(destino / "_GUIA_DAS_PLANILHAS.xlsx")
print(f"{len(PLANILHAS)} modelos gerados em {destino}")
