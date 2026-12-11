"""Lê as planilhas, valida as colunas e gera o painel.json que a TV mostra.

    python processar.py ../planilhas ../web/public/dados/painel.json [AAAA-MM-DD]

A data no final é opcional (padrão: hoje). Serve para reprocessar com uma data
de referência fixa, por exemplo ao gerar a demonstração.
"""
import json
import sys
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from dashboards import DASHBOARDS
from esquemas import PLANILHAS


class ErroPlanilha(Exception):
    pass


def ler(pasta: Path, nome: str) -> pd.DataFrame | None:
    """Lê uma planilha pelo nome (aceita .xlsx, .xls ou .csv) e já converte os tipos."""
    esquema = PLANILHAS[nome]
    arquivo = next((pasta / f"{nome}{ext}" for ext in (".xlsx", ".xls", ".csv") if (pasta / f"{nome}{ext}").exists()), None)
    if arquivo is None:
        return None
    if arquivo.suffix == ".csv":
        df = pd.read_csv(arquivo, sep=None, engine="python", dtype=str, encoding="utf-8-sig")
    else:
        df = pd.read_excel(arquivo, dtype=str)
    df.columns = [c.strip().lower() for c in df.columns]
    faltando = [c for c, _, obrig, _ in esquema["colunas"] if obrig and c not in df.columns]
    if faltando:
        raise ErroPlanilha(f"{arquivo.name}: faltam as colunas obrigatórias {faltando}")
    for col, tipo, _, _ in esquema["colunas"]:
        if col not in df.columns:
            df[col] = None
            continue
        if tipo == "data":
            df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=False)
        elif tipo in ("inteiro", "decimal"):
            df[col] = pd.to_numeric(df[col].str.replace(",", ".", regex=False), errors="coerce")
        elif tipo == "sn":
            df[col] = df[col].fillna("").str.strip().str.upper().str[:1]
        else:
            df[col] = df[col].fillna("").str.strip()
    return df


def main(pasta: str, saida: str, ref: date | None = None):
    pasta_p = Path(pasta)
    ref = ref or date.today()
    planilhas = {nome: ler(pasta_p, nome) for nome in PLANILHAS}
    lidas = [n for n, df in planilhas.items() if df is not None]
    telas = [t for montar in DASHBOARDS for t in montar(planilhas, ref)]
    # data mais recente entre as datas de evento (ignora validade e datas futuras de agendamento)
    datas = [df[c][df[c] <= pd.Timestamp(ref)].max() for df in planilhas.values() if df is not None
             for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c]) and c != "validade"]
    datas = [d for d in datas if pd.notna(d)]
    resultado = {
        "gerado_em": datetime.now().isoformat(timespec="minutes"),
        "dados_ate": max(datas).date().isoformat() if datas else None,
        "planilhas_lidas": lidas,
        "telas": telas,
    }
    Path(saida).parent.mkdir(parents=True, exist_ok=True)
    Path(saida).write_text(json.dumps(resultado, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"{len(telas)} telas geradas a partir de {lidas} -> {saida}")


if __name__ == "__main__":
    ref = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else None
    main(sys.argv[1], sys.argv[2], ref)
