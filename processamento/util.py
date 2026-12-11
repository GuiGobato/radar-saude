"""Funções de apoio usadas pelos dashboards."""
from datetime import date

import pandas as pd

from esquemas import FAIXAS_ETARIAS

MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
FAIXAS = [rotulo for *_, rotulo in FAIXAS_ETARIAS]


def faixa_etaria(nasc: pd.Series, ref: date) -> pd.Series:
    idade = (pd.Timestamp(ref) - nasc).dt.days // 365.25
    rotulos = pd.Series("Sem informação", index=nasc.index)
    for ini, fim, rot in FAIXAS_ETARIAS:
        rotulos[(idade >= ini) & (idade <= fim)] = rot
    return pd.Series(pd.Categorical(rotulos, FAIXAS + ["Sem informação"], ordered=True), index=nasc.index)


def itens(contagem: pd.Series, top: int | None = None, com_pct=True, outros=True) -> list[dict]:
    contagem = contagem[contagem > 0]
    total = contagem.sum()
    if top and len(contagem) > top:
        principais = contagem.sort_values(ascending=False)
        resto = principais.iloc[top - 1:].sum()
        contagem = principais.iloc[: top - 1]
        if outros:
            contagem = pd.concat([contagem, pd.Series({"Outros": resto})])
    out = []
    for rot, v in contagem.items():
        d = {"rotulo": str(rot), "valor": int(v)}
        if com_pct and total:
            d["pct"] = round(100 * v / total, 1)
        out.append(d)
    return out


def mes_rotulo(p: pd.Period) -> str:
    return f"{MESES[p.month - 1]}/{str(p.year)[2:]}"


def kpi(titulo, valor, formato="inteiro", w=1, h=1, **extra):
    return {"tipo": "kpi", "titulo": titulo, "valor": valor, "formato": formato, "w": w, "h": h, **extra}


def explode_lista(s: pd.Series) -> pd.Series:
    return s.str.split(";").explode().str.strip().loc[lambda x: x != ""]


def meses_fechados(ref: date, n=12):
    # Só meses completos. Se o mês atual entrar pela metade, a linha despenca no fim
    # e quem olha a TV acha que o atendimento caiu.
    ultimo = pd.Period(ref, "M") - (0 if (pd.Timestamp(ref) + pd.Timedelta(days=1)).day == 1 else 1)
    return pd.period_range(end=ultimo, periods=n, freq="M")


def serie(df, col_data, meses, filtro=None, soma=None):
    d = df if filtro is None else df[filtro]
    g = d.groupby(d[col_data].dt.to_period("M"))
    s = (g[soma].sum() if soma else g.size()).reindex(meses, fill_value=0)
    return [round(float(x), 2) if soma else int(x) for x in s]


def cats(meses):
    return [mes_rotulo(m) for m in meses]


def pct(a, b):
    return round(100 * a / b, 1) if b else 0.0


def colunas_faixa(titulo, nasc, ref, w=2, h=2, nome="Pessoas"):
    vc = faixa_etaria(nasc.dropna(), ref).value_counts(sort=False).reindex(FAIXAS, fill_value=0)
    return {"tipo": "colunas", "titulo": titulo, "w": w, "h": h, "mostrar_pct": True, "categorias": FAIXAS,
            "series": [{"nome": nome, "valores": [int(v) for v in vc]}]}


def mapa_calor(titulo, df, linha, coluna, w=2, h=2, colunas_ordem=None, linhas_max=14, formato=None):
    t = df.groupby([linha, coluna]).size().unstack(fill_value=0)
    if colunas_ordem is not None:
        t = t.reindex(columns=colunas_ordem, fill_value=0)
    t = t.loc[t.sum(axis=1).sort_values(ascending=False).index[:linhas_max]]
    p = {"tipo": "mapa_calor", "titulo": titulo, "w": w, "h": h,
         "linhas": [str(x) for x in t.index], "colunas": [str(x) for x in t.columns], "valores": t.astype(int).values.tolist()}
    if formato:
        p["formato"] = formato
    return p


def nome_unidades(p):
    return p["unidades_saude"].set_index("cnes")["nome_unidade"] if p.get("unidades_saude") is not None else pd.Series(dtype=str)
