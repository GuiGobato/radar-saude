"""Um montar_<dashboard>() por dashboard.

Cada função recebe as planilhas já lidas (dict nome -> DataFrame, ou None se o
arquivo não veio) e a data de referência, e devolve a lista de telas daquele
dashboard. Se faltar uma planilha essencial, devolve [] e o dashboard some da TV.
"""
import numpy as np
import pandas as pd

from util import (FAIXAS, cats, colunas_faixa, explode_lista, faixa_etaria, itens, kpi, mapa_calor,
                  mes_rotulo, meses_fechados, nome_unidades, pct, serie)


# Populacional
def montar_populacional(p, ref):
    cid, uni = p["cidadaos"], p["unidades_saude"]
    if cid is None or uni is None:
        return []
    nome_unidade = uni.set_index("cnes")["nome_unidade"]
    por_tipo = uni["tipo_estabelecimento"].value_counts()
    return [{
        "dashboard": "Populacional",
        "titulo": "Quem é a nossa população",
        "paineis": [
            kpi("População cadastrada", int(len(cid)), w=1, h=1,
                detalhe=f"{(cid['vinculo_aps'] == 'S').mean() * 100:.0f}% com vínculo na APS"),
            kpi("Unidades de saúde", int(len(uni)), w=1, h=1,
                detalhes=[{"rotulo": k, "valor": int(v)} for k, v in por_tipo.items()]),
            {"tipo": "proporcao", "titulo": "População por sexo", "w": 2, "h": 1,
             "itens": itens(cid["sexo"].value_counts())},
            {"tipo": "colunas", "titulo": "População por faixa etária", "w": 2, "h": 2, "mostrar_pct": True,
             "categorias": FAIXAS,
             "series": [{"nome": "Pessoas", "valores": [int(v) for v in faixa_etaria(cid["data_nascimento"], ref).value_counts(sort=False).iloc[:-1]]}]},
            {"tipo": "barras_h", "titulo": "População por bairro", "w": 1, "h": 2,
             "itens": itens(cid["bairro"].value_counts(), top=10)},
            {"tipo": "barras_h", "titulo": "População por unidade de vínculo", "w": 1, "h": 2,
             "itens": itens(cid["cnes_vinculo"].map(nome_unidade).fillna("Sem vínculo").value_counts(), top=10)},
        ],
    }]


# Atendimento
def montar_atendimento(p, ref):
    at, uni = p["atendimentos"], p["unidades_saude"]
    if at is None or uni is None:
        return []
    u = uni.set_index("cnes")
    at = at.assign(
        tipo=at["cnes_unidade"].map(u["tipo_estabelecimento"]).fillna("Outros"),
        unidade=at["cnes_unidade"].map(u["nome_unidade"]).fillna("Não identificada"),
        mes=at["data"].dt.to_period("M"),
        ano=at["data"].dt.year,
    )
    ano_ref = ref.year
    ultimos12 = meses_fechados(ref)
    cats12 = [mes_rotulo(m) for m in ultimos12]
    a12 = at[at["mes"].isin(ultimos12)]
    realizados = at[at["situacao"] == "Realizado"]
    r12 = realizados[realizados["mes"].isin(ultimos12)]
    r_ano = realizados[realizados["ano"] == ano_ref]
    tipos = [t for t in ["APS", "Especialidades", "PA", "CAPS"] if t in set(at["tipo"])]

    agendados = at[at["tipo_entrada"] != "Porta aberta (PA)"]
    ag_ano = agendados[agendados["ano"] == ano_ref]
    falta_c = (ag_ano["situacao"] == "Falta do cidadão").sum()
    falta_p = (ag_ano["situacao"] == "Falta do profissional").sum()
    pct_abs = 100 * (falta_c + falta_p) / max(len(ag_ano), 1)

    def serie_mensal(df, coluna, valor):
        s = df[df[coluna] == valor].groupby("mes").size().reindex(ultimos12, fill_value=0)
        return [int(x) for x in s]

    # absenteísmo por tipo de estabelecimento (ano)
    abs_tipo = []
    for t, g in ag_ano.groupby("tipo"):
        faltas = g["situacao"].isin(["Falta do cidadão", "Falta do profissional"]).sum()
        abs_tipo.append({"rotulo": t, "valor": int(faltas), "pct": round(100 * faltas / max(len(g), 1), 1)})
    abs_tipo.sort(key=lambda x: -x["valor"])

    # mapa de calor unidade x mês
    mc = r12.groupby(["unidade", "mes"]).size().unstack(fill_value=0).reindex(columns=ultimos12, fill_value=0)
    mc = mc.loc[mc.sum(axis=1).sort_values(ascending=False).index]

    anos = sorted(realizados["ano"].dropna().unique())[-3:]
    publico = explode_lista(r_ano["publico_alvo_indicador"])
    faixa = faixa_etaria(r_ano["data_nascimento"], ref)

    return [
        {
            "dashboard": "Atendimento",
            "titulo": "Atendimentos realizados: visão geral",
            "paineis": [
                kpi(f"Atendimentos em {ano_ref}", int(len(r_ano))),
                kpi(f"Atendimentos em {mes_rotulo(ultimos12[-1])}", int((realizados["mes"] == ultimos12[-1]).sum()),
                    detalhe=f"mês anterior: {int((realizados['mes'] == ultimos12[-2]).sum()):,}".replace(",", ".")),
                kpi(f"Cancelados em {ano_ref}", int((ag_ano["situacao"] == "Cancelado").sum()),
                    detalhe=f"{int((agendados[agendados['mes'] == ultimos12[-1]]['situacao'] == 'Cancelado').sum())} no último mês"),
                kpi(f"Absenteísmo em {ano_ref}", round(pct_abs, 1), formato="percentual",
                    detalhe=f"{falta_c:,} faltas do cidadão · {falta_p:,} do profissional".replace(",", "."), status="atencao" if pct_abs > 15 else None),
                {"tipo": "linha", "titulo": "Atendimentos por mês, por tipo de estabelecimento", "w": 3, "h": 2,
                 "categorias": cats12,
                 "series": [{"nome": t, "valores": serie_mensal(r12, "tipo", t)} for t in tipos]},
                {"tipo": "colunas", "titulo": "Atendimentos por ano, por tipo", "w": 1, "h": 2,
                 "nota": f"{ano_ref} parcial, até {ref:%d/%m}",
                 "categorias": tipos,
                 "series": [{"nome": str(a), "valores": [int(((realizados["ano"] == a) & (realizados["tipo"] == t)).sum()) for t in tipos]} for a in anos]},
            ],
        },
        {
            "dashboard": "Atendimento",
            "titulo": "Unidades, cancelamentos e absenteísmo",
            "paineis": [
                {"tipo": "mapa_calor", "titulo": "Atendimentos por unidade, por mês", "w": 2, "h": 2,
                 "linhas": list(mc.index), "colunas": cats12, "valores": mc.astype(int).values.tolist()},
                {"tipo": "barras_h", "titulo": f"Atendimentos por unidade em {ano_ref}", "w": 1, "h": 2,
                 "itens": itens(r_ano["unidade"].value_counts(), top=12, com_pct=False)},
                {"tipo": "colunas", "titulo": "Cancelados por mês", "w": 1, "h": 1,
                 "categorias": cats12, "series": [{"nome": "Cancelados", "valores": serie_mensal(a12, "situacao", "Cancelado")}]},
                {"tipo": "colunas", "titulo": "Absenteísmo por mês", "w": 1, "h": 1, "empilhado": True,
                 "categorias": cats12,
                 "series": [{"nome": "Falta do cidadão", "valores": serie_mensal(a12, "situacao", "Falta do cidadão")},
                            {"nome": "Falta do profissional", "valores": serie_mensal(a12, "situacao", "Falta do profissional")}]},
            ],
            "rodape": "Absenteísmo = faltas ÷ atendimentos agendados (Porta aberta do PA não entra na conta).",
        },
        {
            "dashboard": "Atendimento",
            "titulo": f"Quem foi atendido em {ano_ref}",
            "paineis": [
                {"tipo": "proporcao", "titulo": "Atendimentos por sexo", "w": 2, "h": 1, "itens": itens(r_ano["sexo"].value_counts())},
                {"tipo": "barras_h", "titulo": "Absenteísmo por tipo de estabelecimento", "w": 2, "h": 1, "itens": abs_tipo, "rotulo_pct": "faltas"},
                {"tipo": "colunas", "titulo": "Atendimentos por faixa etária", "w": 2, "h": 2, "mostrar_pct": True,
                 "categorias": FAIXAS,
                 "series": [{"nome": "Atendimentos", "valores": [int(v) for v in pd.Series(faixa).value_counts(sort=False).reindex(FAIXAS, fill_value=0)]}]},
                {"tipo": "barras_h", "titulo": "Atendimentos por bairro", "w": 1, "h": 2, "itens": itens(r_ano["bairro"].value_counts(), top=10)},
                {"tipo": "barras_h", "titulo": "Público-alvo dos indicadores de desempenho", "w": 1, "h": 2,
                 "itens": itens(publico.value_counts(), com_pct=False),
                 "nota": f"{len(r_ano[r_ano['publico_alvo_indicador'] != '']):,} atendimentos no público-alvo".replace(",", ".")},
            ],
        },
        {
            "dashboard": "Atendimento",
            "titulo": f"Como o cidadão chega ao atendimento em {ano_ref}",
            "paineis": [
                {"tipo": "barras_h", "titulo": "Por tipo de entrada", "w": 1, "h": 2, "itens": itens(r_ano["tipo_entrada"].value_counts())},
                {"tipo": "barras_h", "titulo": "Por local do atendimento", "w": 1, "h": 2, "itens": itens(r_ano["local_atendimento"].value_counts())},
                {"tipo": "barras_h", "titulo": "Por especialidade", "w": 2, "h": 2, "itens": itens(r_ano["especialidade"].value_counts(), top=12)},
            ],
        },
    ]


# Agente Comunitário de Saúde
def montar_acs(p, ref):
    v, prof, cid = p["visitas_acs"], p["profissionais"], p["cidadaos"]
    if v is None:
        return []
    nomes = nome_unidades(p)
    meses = meses_fechados(ref)
    v = v.assign(unidade=v["cnes_unidade"].map(nomes).fillna(v["cnes_unidade"]))
    v12 = v[v["data"].dt.to_period("M").isin(meses)]
    ano = v[v["data"].dt.year == ref.year]
    dom = ano[ano["tipo_visita"] == "Domiciliar"]
    dom_real = dom[dom["desfecho"] == "Realizada"]
    n_acs = n_tacs = 0
    if prof is not None:
        ativos = prof[prof["ativo"] == "S"]
        n_acs = int((ativos["cbo_codigo"] == "515105").sum())
        n_tacs = int((ativos["cbo_codigo"] == "322255").sum())
    acompanhada = None
    if cid is not None:
        vinc = cid[cid["vinculo_aps"] == "S"]["id_cidadao"]
        visitados = set(v12[(v12["desfecho"] == "Realizada")]["id_cidadao"])
        acompanhada = pct(vinc.isin(visitados).sum(), len(vinc))
    m_ult = meses[-1]
    tela1 = [
        kpi(f"Visitas em {ref.year}", int(len(ano)), detalhe=f"{int((ano['tipo_visita'] == 'Domiciliar').sum()):,} domiciliares · {int((ano['tipo_visita'] == 'Territorial').sum()):,} territoriais".replace(",", ".")),
        kpi("ACS cadastrados", n_acs, detalhe=f"{n_tacs} TACS cadastrados"),
        kpi("População acompanhada", acompanhada or 0, formato="percentual",
            detalhe="cadastros vinculados à APS visitados nos últimos 12 meses",
            status=("ok" if (acompanhada or 0) >= 70 else "atencao") if acompanhada is not None else None),
        {"tipo": "proporcao", "titulo": f"Visitas domiciliares em {ref.year}", "w": 1, "h": 1,
         "itens": itens(dom["desfecho"].value_counts().reindex(["Realizada", "Ausente", "Recusada"], fill_value=0))},
        {"tipo": "linha", "titulo": "Visitas por mês", "w": 2, "h": 2, "categorias": cats(meses),
         "series": [{"nome": t, "valores": serie(v12, "data", meses, v12["tipo_visita"] == t)} for t in ["Domiciliar", "Territorial"]]},
        mapa_calor("Visitas por unidade de saúde e mês", v12.assign(mes=v12["data"].dt.to_period("M").map(mes_rotulo)),
                   "unidade", "mes", colunas_ordem=cats(meses)),
    ]
    tela2 = [
        {"tipo": "proporcao", "titulo": "Visitas domiciliares realizadas por sexo", "w": 2, "h": 1, "itens": itens(dom_real["sexo"].replace("", np.nan).dropna().value_counts())},
        {"tipo": "barras_h", "titulo": "Por motivo", "w": 2, "h": 1, "itens": itens(explode_lista(dom_real["motivo"]).value_counts(), top=6)},
        colunas_faixa("Visitas domiciliares realizadas por faixa etária", dom_real["data_nascimento"], ref, nome="Visitas"),
        {"tipo": "barras_h", "titulo": "Por tipo de acompanhamento", "w": 1, "h": 2, "itens": itens(explode_lista(dom_real["tipo_acompanhamento"]).value_counts(), top=8)},
        {"tipo": "barras_h", "titulo": "No público-alvo dos indicadores", "w": 1, "h": 2, "itens": itens(explode_lista(dom_real["publico_alvo_indicador"]).value_counts(), com_pct=False),
         "nota": f"{int((dom_real['publico_alvo_indicador'] != '').sum()):,} visitas no público-alvo".replace(",", ".")},
    ]
    return [
        {"dashboard": "Agente Comunitário de Saúde", "titulo": "Visitas domiciliares e territoriais", "paineis": tela1,
         "rodape": f"Última competência fechada: {mes_rotulo(m_ult)}"},
        {"dashboard": "Agente Comunitário de Saúde", "titulo": f"Quem recebeu visita em {ref.year}", "paineis": tela2},
    ]


# Condições de Saúde
def montar_condicoes(p, ref):
    cid = p["cidadaos"]
    if cid is None:
        return []
    nomes = nome_unidades(p)
    cond = cid[["id_cidadao", "bairro", "cnes_vinculo", "condicoes_saude"]].assign(
        condicao=cid["condicoes_saude"].str.split(";")).explode("condicao")
    cond = cond[cond["condicao"].fillna("").str.strip() != ""]
    cond["unidade"] = cond["cnes_vinculo"].map(nomes).fillna("Sem vínculo")
    total, vinc = len(cid), int((cid["vinculo_aps"] == "S").sum())
    com_cond = cond["id_cidadao"].nunique()
    ordem = list(cond["condicao"].value_counts().index)
    return [
        {"dashboard": "Condições de Saúde", "titulo": "Condições de saúde da população cadastrada", "paineis": [
            kpi("População cadastrada", total),
            kpi("Com vínculo na APS", vinc, detalhe=f"{pct(vinc, total):.0f}% da população cadastrada".replace(".", ",")),
            kpi("Com ao menos uma condição", com_cond, detalhe=f"{pct(com_cond, total):.0f}% dos cadastros".replace(".", ",")),
            kpi("Condições registradas", int(len(cond)), detalhe=f"{len(ordem)} tipos de condição"),
            {"tipo": "barras_h", "titulo": "Cadastros por condição de saúde", "w": 1, "h": 2,
             "itens": [{"rotulo": c, "valor": int(n), "pct": pct(n, total)} for c, n in cond["condicao"].value_counts().items()], "rotulo_pct": "da pop."},
            mapa_calor("Mapa de calor: condição por bairro", cond, "bairro", "condicao", w=3, h=2, colunas_ordem=ordem),
        ]},
        {"dashboard": "Condições de Saúde", "titulo": "Condições de saúde por unidade de vínculo", "paineis": [
            mapa_calor("Cadastros por condição e unidade de saúde", cond, "unidade", "condicao", w=4, h=3, colunas_ordem=ordem),
        ]},
    ]


# Condições das Moradias
def montar_moradias(p, ref):
    d = p["domicilios"]
    if d is None:
        return []
    sm = 1518  # salário mínimo de referência
    faixas_renda = pd.cut(d["renda_familiar"], [-1, sm / 2, sm, 2 * sm, 3 * sm, 5 * sm, np.inf],
                          labels=["Até ½ SM", "½ a 1 SM", "1 a 2 SM", "2 a 3 SM", "3 a 5 SM", "Mais de 5 SM"])
    animais = {"Cães": int(d["qtd_caes"].sum()), "Gatos": int(d["qtd_gatos"].sum()), "Outros": int(d["qtd_outros_animais"].sum())}
    precario = d["escoamento_sanitario"].isin(["Céu aberto", "Fossa rudimentar"]) | d["destino_lixo"].isin(["Céu aberto", "Queimado", "Enterrado"])
    return [
        {"dashboard": "Condições das Moradias", "titulo": "Os imóveis do município", "paineis": [
            kpi("Imóveis cadastrados", int(len(d)), detalhe=f"{int(d['id_familia'].nunique()):,} famílias".replace(",", ".")),
            kpi("Renda familiar média", round(float(d["renda_familiar"].mean()), 0), formato="moeda",
                detalhe=f"mediana: R$ {d['renda_familiar'].median():,.0f}".replace(",", ".")),
            {"tipo": "proporcao", "titulo": "Por localização", "w": 2, "h": 1, "itens": itens(d["localizacao"].value_counts())},
            {"tipo": "barras_h", "titulo": "Por situação da moradia", "w": 1, "h": 2, "itens": itens(d["situacao_moradia"].value_counts())},
            {"tipo": "barras_h", "titulo": "Por tipo de domicílio", "w": 1, "h": 2, "itens": itens(d["tipo_domicilio"].value_counts())},
            {"tipo": "barras_h", "titulo": "Por tipo de acesso", "w": 1, "h": 2, "itens": itens(d["tipo_acesso"].value_counts())},
            {"tipo": "colunas", "titulo": "Famílias por faixa de renda", "w": 1, "h": 2, "mostrar_pct": True,
             "categorias": list(faixas_renda.cat.categories),
             "series": [{"nome": "Famílias", "valores": [int(x) for x in faixas_renda.value_counts(sort=False)]}],
             "nota": f"SM = salário mínimo (R$ {sm:,})".replace(",", ".")},
        ]},
        {"dashboard": "Condições das Moradias", "titulo": "Saneamento e animais nos domicílios", "paineis": [
            {"tipo": "barras_h", "titulo": "Abastecimento de água", "w": 1, "h": 2, "itens": itens(d["abastecimento_agua"].value_counts())},
            {"tipo": "barras_h", "titulo": "Destino do lixo", "w": 1, "h": 2, "itens": itens(d["destino_lixo"].value_counts())},
            {"tipo": "barras_h", "titulo": "Escoamento do banheiro ou sanitário", "w": 1, "h": 2, "itens": itens(d["escoamento_sanitario"].value_counts())},
            kpi("Imóveis com saneamento precário", int(precario.sum()), detalhe=f"{pct(precario.sum(), len(d)):.1f}% · esgoto a céu aberto/fossa rudimentar ou lixo não coletado".replace(".", ","),
                status="atencao" if pct(precario.sum(), len(d)) > 10 else "ok"),
            {"tipo": "barras_h", "titulo": "Animais nos domicílios", "w": 1, "h": 1,
             "itens": [{"rotulo": k, "valor": v} for k, v in animais.items()]},
        ]},
    ]


# Estoque
def montar_estoque(p, ref):
    prod, mov, sol = p["estoque_produtos"], p["estoque_movimentacoes"], p["estoque_solicitacoes"]
    if prod is None:
        return []
    hoje = pd.Timestamp(ref)
    prod = prod.assign(valor_estoque=prod["quantidade_atual"] * prod["valor_unitario"],
                       dias_validade=(prod["validade"] - hoje).dt.days)
    por_prod = prod.groupby(["codigo_produto", "descricao"]).agg(
        qtd=("quantidade_atual", "sum"), minimo=("estoque_minimo", "sum"), consumo=("consumo_medio_diario", "sum"),
        ultima=("data_ultima_entrada", "max"), valor=("valor_estoque", "sum")).reset_index()
    por_prod["cobertura"] = (por_prod["qtd"] / por_prod["consumo"].replace(0, np.nan)).round(0)
    por_prod["sem_renovar"] = (hoje - por_prod["ultima"]).dt.days
    abaixo = por_prod[por_prod["qtd"] < por_prod["minimo"]]
    vencidos = prod[prod["dias_validade"] < 0]
    faixa_val = pd.cut(prod["dias_validade"], [-np.inf, -1, 30, 60, 90, np.inf], labels=["Vencidos", "Até 30 dias", "31 a 60 dias", "61 a 90 dias", "Mais de 90 dias"])
    lotes_val = prod.groupby(faixa_val, observed=False)["quantidade_atual"].sum()
    ano = mov[mov["data"].dt.year == ref.year] if mov is not None else None
    transf = int((ano["tipo_movimento"] == "Transferência").sum()) if ano is not None else 0
    perdas = ano[ano["tipo_movimento"].isin(["Perda", "Quebra", "Avaria", "Vencimento"])] if ano is not None else pd.DataFrame()
    nao_atend = 0
    if sol is not None:
        s_ano = sol[sol["data"].dt.year == ref.year]
        nao_atend = int((s_ano["qtd_atendida"] < s_ano["qtd_solicitada"]).sum())
        pedidos = len(s_ano)
    criticos = por_prod.sort_values("cobertura").head(8)
    parados = por_prod.sort_values("sem_renovar", ascending=False).head(8)

    def st_cob(d):
        return "critico" if d < 15 else ("atencao" if d < 30 else "ok")

    return [
        {"dashboard": "Estoque", "titulo": "Situação do estoque hoje", "paineis": [
            kpi("Produtos em estoque", int((por_prod["qtd"] > 0).sum()), detalhe=f"{int(prod['quantidade_atual'].sum()):,} unidades".replace(",", ".")),
            kpi("Valor total do estoque", round(float(prod["valor_estoque"].sum()), 0), formato="moeda"),
            kpi("Abaixo do estoque mínimo", int(len(abaixo)), status="critico" if len(abaixo) else "ok",
                detalhe=", ".join(abaixo.sort_values("cobertura")["descricao"].head(3))),
            kpi("Lotes vencidos", int(len(vencidos)), status="critico" if len(vencidos) else "ok",
                detalhe=f"{int(vencidos['quantidade_atual'].sum()):,} unidades · R$ {vencidos['valor_estoque'].sum():,.0f}".replace(",", ".")),
            {"tipo": "tabela", "titulo": "Menor cobertura: dias que o estoque atende o consumo médio", "w": 2, "h": 2,
             "colunas": [{"titulo": "Produto"}, {"titulo": "Estoque", "formato": "inteiro"}, {"titulo": "Consumo/dia", "formato": "decimal"},
                         {"titulo": "Dias", "formato": "inteiro"}, {"titulo": "Situação", "formato": "status"}],
             "linhas": [[r.descricao, int(r.qtd), float(r.consumo), int(r.cobertura), st_cob(r.cobertura)] for r in criticos.itertuples()]},
            {"tipo": "colunas", "titulo": "Produtos vencidos e a vencer (unidades)", "w": 2, "h": 2,
             "categorias": [str(c) for c in lotes_val.index], "series": [{"nome": "Unidades", "valores": [int(x) for x in lotes_val]}]},
        ]},
        {"dashboard": "Estoque", "titulo": f"Movimentação do estoque em {ref.year}", "paineis": [
            kpi("Transferências realizadas", transf),
            kpi("Pedidos não atendidos (total ou parcial)", nao_atend, detalhe=f"{pct(nao_atend, pedidos):.1f}% dos {pedidos:,} pedidos".replace(".", ",") if sol is not None else None,
                status="atencao" if sol is not None and pct(nao_atend, pedidos) > 10 else None),
            kpi("Saídas por perda, quebra ou avaria", int(perdas["quantidade"].sum()) if len(perdas) else 0, sufixo="un.",
                detalhe=f"R$ {perdas['valor_total'].sum():,.0f} perdidos".replace(",", ".") if len(perdas) else None),
            {"tipo": "barras_h", "titulo": "Perdas por motivo (unidades)", "w": 1, "h": 1,
             "itens": itens(perdas.groupby("tipo_movimento")["quantidade"].sum().sort_values(ascending=False)) if len(perdas) else []},
            {"tipo": "tabela", "titulo": "Produtos há mais tempo sem renovação (sem nova entrada)", "w": 4, "h": 2,
             "colunas": [{"titulo": "Produto"}, {"titulo": "Última entrada"}, {"titulo": "Dias sem renovar", "formato": "inteiro"},
                         {"titulo": "Estoque atual", "formato": "inteiro"}, {"titulo": "Cobertura (dias)", "formato": "inteiro"}, {"titulo": "Situação", "formato": "status"}],
             "linhas": [[r.descricao, r.ultima.strftime("%d/%m/%Y"), int(r.sem_renovar), int(r.qtd), int(r.cobertura),
                         "critico" if r.sem_renovar > 120 else ("atencao" if r.sem_renovar > 60 else "ok")] for r in parados.itertuples()]},
        ]},
    ]


# Dispensação
def montar_dispensacao(p, ref):
    d = p["dispensacoes"]
    if d is None:
        return []
    d = d.assign(valor=d["quantidade"] * d["valor_unitario"])
    meses = meses_fechados(ref)
    ano = d[d["data"].dt.year == ref.year]
    d12 = d[d["data"].dt.to_period("M").isin(meses)]
    ranking = ano.groupby("descricao")["quantidade"].sum().sort_values(ascending=False).head(10)
    por_tipo = ano.groupby("tipo_farmacia")["valor"].sum()
    return [{"dashboard": "Dispensação", "titulo": f"Medicamentos dispensados em {ref.year}", "paineis": [
        kpi("Produtos dispensados", int(ano["quantidade"].sum()), sufixo="un.", detalhe=f"{len(ano):,} dispensações".replace(",", ".")),
        kpi("Pacientes atendidos", int(ano["id_paciente"].nunique())),
        kpi("Valor gasto pelo município", round(float(ano["valor"].sum()), 0), formato="moeda"),
        {"tipo": "proporcao", "titulo": "Gasto: farmácias das UBS x Alto Custo", "w": 1, "h": 1, "formato": "moeda",
         "itens": itens(por_tipo.reindex(["UBS", "Alto Custo"], fill_value=0))},
        {"tipo": "colunas", "titulo": "Valor gasto por mês: UBS x Alto Custo", "w": 2, "h": 2, "formato": "moeda", "empilhado": True,
         "categorias": cats(meses),
         "series": [{"nome": t, "valores": serie(d12, "data", meses, d12["tipo_farmacia"] == t, soma="valor")} for t in ["UBS", "Alto Custo"]]},
        {"tipo": "barras_h", "titulo": "Ranking: mais dispensados (unidades)", "w": 1, "h": 2, "itens": itens(ranking, com_pct=False)},
        {"tipo": "barras_h", "titulo": "Dispensados por categoria (unidades)", "w": 1, "h": 2,
         "itens": itens(ano.groupby("categoria")["quantidade"].sum().sort_values(ascending=False))},
    ]}]


# Regulação
def montar_regulacao(p, ref):
    r, vagas = p["regulacao"], p["regulacao_vagas"]
    if r is None:
        return []
    nomes = nome_unidades(p)
    meses = meses_fechados(ref)
    hoje = pd.Timestamp(ref)
    fila = r[(r["situacao"] == "Pendente") | ((r["situacao"] == "Aprovada") & r["data_realizacao"].isna())]
    espera1 = (r["data_agendamento"] - r["data_solicitacao"]).dt.days.dropna()
    espera2 = (r["data_realizacao"] - r["data_agendamento"]).dt.days.dropna()
    ocorridos = r[r["data_agendamento"].notna() & (r["data_agendamento"] <= hoje) & (r["compareceu"] != "")]
    ano = r[r["data_solicitacao"].dt.year == ref.year]
    abs_tipo = []
    for t, g in ocorridos.groupby("tipo_atendimento"):
        faltas = int((g["compareceu"] == "N").sum())
        abs_tipo.append({"rotulo": t, "valor": faltas, "pct": pct(faltas, len(g))})
    vagas_serie = []
    if vagas is not None:
        v = vagas.assign(mes=pd.PeriodIndex(vagas["competencia"], freq="M"))
        vagas_serie = [{"nome": t, "valores": [int(x) for x in v[v["tipo_atendimento"] == t].groupby("mes")["vagas_ofertadas"].sum().reindex(meses, fill_value=0)]}
                       for t in ["Consulta", "Exame", "Cirurgia"]]
    return [
        {"dashboard": "Regulação", "titulo": "Fila de espera e tempos", "paineis": [
            kpi("Pacientes na fila de espera", int(fila["id_paciente"].nunique()), detalhe=f"{len(fila):,} solicitações em aberto".replace(",", ".")),
            kpi("Solicitações prioritárias na fila", int((fila["prioridade"] == "S").sum()), status="atencao"),
            kpi("Espera: solicitação → agendamento", round(float(espera1.mean()), 0), sufixo="dias", formato="inteiro", detalhe="média das solicitações agendadas"),
            kpi("Espera: agendamento → realização", round(float(espera2.mean()), 0), sufixo="dias", formato="inteiro", detalhe=f"{int(r['data_realizacao'].notna().sum()):,} pacientes atendidos".replace(",", ".")),
            {"tipo": "proporcao", "titulo": f"Solicitações de {ref.year} por situação", "w": 2, "h": 1,
             "itens": itens(ano["situacao"].value_counts().reindex(["Aprovada", "Pendente", "Negada"], fill_value=0))},
            {"tipo": "barras_h", "titulo": "Absenteísmo por tipo de atendimento", "w": 2, "h": 1, "itens": sorted(abs_tipo, key=lambda x: -x["valor"]), "rotulo_pct": "faltas"},
            {"tipo": "colunas", "titulo": "Vagas ofertadas por mês", "w": 4, "h": 1, "empilhado": True, "categorias": cats(meses), "series": vagas_serie},
        ]},
        {"dashboard": "Regulação", "titulo": f"Solicitações de regulação em {ref.year}", "paineis": [
            kpi("Solicitações no ano", int(len(ano)), detalhe=f"{int((ano['prioridade'] == 'S').sum()):,} como prioridade".replace(",", ".")),
            {"tipo": "barras_h", "titulo": "Por tipo de atendimento", "w": 1, "h": 1, "itens": itens(ano["tipo_atendimento"].value_counts())},
            {"tipo": "barras_h", "titulo": "Por especialidade", "w": 1, "h": 3, "itens": itens(ano["especialidade"].value_counts(), top=12)},
            {"tipo": "barras_h", "titulo": "Por unidade solicitante", "w": 1, "h": 3, "itens": itens(ano["cnes_solicitante"].map(nomes).fillna("Outras").value_counts(), top=12)},
            {"tipo": "proporcao", "titulo": "Prioridade", "w": 2, "h": 1,
             "itens": itens(ano["prioridade"].map({"S": "Prioritária", "N": "Eletiva"}).value_counts())},
            {"tipo": "colunas", "titulo": "Solicitações por mês", "w": 2, "h": 1, "empilhado": True, "categorias": cats(meses),
             "series": [{"nome": t, "valores": serie(r, "data_solicitacao", meses, r["tipo_atendimento"] == t)} for t in ["Consulta", "Exame", "Cirurgia"]]},
        ]},
    ]


# Notificações
def montar_notificacoes(p, ref):
    n = p["notificacoes"]
    if n is None:
        return []
    meses = meses_fechados(ref)
    ano = n[n["data_notificacao"].dt.year == ref.year]
    n12 = n[n["data_notificacao"].dt.to_period("M").isin(meses)]
    top3 = list(n12["agravo"].value_counts().index[:3])
    series = [{"nome": a, "valores": serie(n12, "data_notificacao", meses, n12["agravo"] == a)} for a in top3]
    series.append({"nome": "Demais agravos", "valores": serie(n12, "data_notificacao", meses, ~n12["agravo"].isin(top3))})
    return [{"dashboard": "Notificações", "titulo": f"Notificações de agravos em {ref.year}", "paineis": [
        kpi(f"Notificações em {ref.year}", int(len(ano)), detalhe=f"{int((n['data_notificacao'].dt.to_period('M') == meses[-1]).sum())} em {mes_rotulo(meses[-1])}"),
        {"tipo": "proporcao", "titulo": "Por sexo", "w": 1, "h": 1, "itens": itens(ano["sexo"].value_counts())},
        {"tipo": "colunas", "titulo": "Notificações por mês", "w": 2, "h": 2, "empilhado": True, "categorias": cats(meses), "series": series},
        {"tipo": "barras_h", "titulo": "Por tipo de agravo", "w": 2, "h": 2, "itens": itens(ano["agravo"].value_counts(), top=9)},
        colunas_faixa("Por faixa etária", ano["data_nascimento"], ref, w=2, h=1, nome="Notificações"),
    ]}]


# Exames
def montar_exames(p, ref):
    e = p["exames"]
    if e is None:
        return []
    nomes = nome_unidades(p)
    meses = meses_fechados(ref)
    hoje = pd.Timestamp(ref)
    ano = e[e["data_solicitacao"].dt.year == ref.year].assign(unidade=lambda x: x["cnes_solicitante"].map(nomes).fillna(x["cnes_solicitante"]))
    aval = ano["data_avaliacao"].notna()
    agend = ano["data_agendamento"].notna()
    ocorr = agend & (ano["data_agendamento"] <= hoje) & (ano["compareceu"] != "")
    real = ano["data_realizacao"].notna()
    faltas = int((ano.loc[ocorr, "compareceu"] == "N").sum())
    tipos = ["Laboratorial", "Imagem", "Especializado"]

    def tabela(col, titulo, w=2, h=2, top=10):
        g = ano.groupby(col).agg(sol=("id_exame", "size"), av=("data_avaliacao", "count")).sort_values("sol", ascending=False).head(top)
        return {"tipo": "tabela", "titulo": titulo, "w": w, "h": h,
                "colunas": [{"titulo": col.replace("_", " ").replace("solicitante", "").strip().capitalize() or "Item"},
                            {"titulo": "Solicitados", "formato": "inteiro"}, {"titulo": "Avaliados", "formato": "inteiro"}, {"titulo": "% avaliados", "formato": "percentual"}],
                "linhas": [[str(i), int(r.sol), int(r.av), pct(r.av, r.sol)] for i, r in g.iterrows()]}

    e12 = e[e["data_realizacao"].dt.to_period("M").isin(meses)]
    tabela_unid = tabela("unidade", "Por unidade de saúde")
    tabela_unid["colunas"][0]["titulo"] = "Unidade"
    tabela_cbo = tabela("cbo_solicitante", "Por CBO do solicitante")
    tabela_cbo["colunas"][0]["titulo"] = "CBO"
    tabela_esp = tabela("especialidade_solicitante", "Por especialidade do solicitante", h=2)
    tabela_esp["colunas"][0]["titulo"] = "Especialidade"
    return [
        {"dashboard": "Exames", "titulo": f"Exames de {ref.year}: do pedido à realização", "paineis": [
            kpi("Exames solicitados", int(len(ano))),
            kpi("Exames avaliados", int(aval.sum()), detalhe=f"{pct(aval.sum(), len(ano)):.1f}% dos solicitados".replace(".", ",")),
            kpi("Exames realizados", int(real.sum()), detalhe=f"{pct(real.sum(), agend.sum()):.1f}% dos agendados".replace(".", ",")),
            kpi("Absenteísmo em exames", pct(faltas, ocorr.sum()), formato="percentual", detalhe=f"{faltas:,} faltas".replace(",", "."),
                status="atencao" if pct(faltas, ocorr.sum()) > 10 else "ok"),
            {"tipo": "colunas", "titulo": "Solicitados x agendados x realizados", "w": 1, "h": 2,
             "categorias": ["Solicitados", "Avaliados", "Agendados", "Realizados"],
             "series": [{"nome": "Exames", "valores": [int(len(ano)), int(aval.sum()), int(agend.sum()), int(real.sum())]}]},
            {"tipo": "colunas", "titulo": "Solicitados e avaliados por tipo", "w": 1, "h": 2, "categorias": tipos,
             "series": [{"nome": "Solicitados", "valores": [int((ano["tipo_exame"] == t).sum()) for t in tipos]},
                        {"nome": "Avaliados", "valores": [int(((ano["tipo_exame"] == t) & aval).sum()) for t in tipos]}]},
            {"tipo": "colunas", "titulo": "Valor gasto por mês e tipo de exame", "w": 2, "h": 2, "formato": "moeda", "empilhado": True,
             "categorias": cats(meses),
             "series": [{"nome": t, "valores": serie(e12, "data_realizacao", meses, e12["tipo_exame"] == t, soma="valor")} for t in tipos]},
        ]},
        {"dashboard": "Exames", "titulo": f"Quem pede e quem realiza os exames em {ref.year}", "paineis": [
            tabela_unid, tabela_cbo, tabela_esp,
            {"tipo": "barras_h", "titulo": "Exames realizados por prestador de serviço", "w": 2, "h": 2,
             "itens": itens(ano.loc[real, "prestador"].value_counts())},
        ]},
    ]


# Transporte
def montar_transporte(p, ref):
    v, pas = p["transporte_viagens"], p["transporte_passageiros"]
    if v is None:
        return []
    meses = meses_fechados(ref)
    ano = v[v["data_viagem"].dt.year == ref.year]
    v12 = v[v["data_viagem"].dt.to_period("M").isin(meses)]
    painel = [
        kpi(f"Viagens realizadas em {ref.year}", int(len(ano)),
            detalhe=f"{int((ano['dentro_municipio'] == 'S').sum()):,} dentro · {int((ano['dentro_municipio'] == 'N').sum()):,} fora do município".replace(",", ".")),
        kpi("Quilometragem no ano", round(float(ano["km_percorrido"].sum()), 0), sufixo="km"),
        kpi("Veículos utilizados", int(ano["veiculo"].nunique())),
    ]
    if pas is not None:
        pa = pas.merge(ano[["id_viagem"]], on="id_viagem")
        sol = pd.to_datetime(pa["data_hora_solicitacao"], errors="coerce")
        conf = pd.to_datetime(pa["data_hora_confirmacao"], errors="coerce")
        horas = ((conf - sol).dt.total_seconds() / 3600).dropna()
        faltas = int((pa["compareceu"] == "N").sum())
        painel += [
            kpi("Tempo médio até confirmar o transporte", round(float(horas.mean()), 1), formato="decimal", sufixo="horas"),
            {"tipo": "barras_h", "titulo": "Pacientes transportados por tipo de atendimento", "w": 1, "h": 2,
             "itens": itens(pa[pa["compareceu"] != "N"]["tipo_atendimento"].value_counts())},
            kpi("Absenteísmo no transporte agendado", pct(faltas, len(pa)), formato="percentual",
                detalhe=f"{faltas:,} de {len(pa):,} pacientes agendados".replace(",", "."), status="atencao" if pct(faltas, len(pa)) > 10 else "ok"),
        ]
    painel += [
        {"tipo": "colunas", "titulo": "Viagens por mês: dentro x fora do município", "w": 2, "h": 2, "empilhado": True, "categorias": cats(meses),
         "series": [{"nome": "Dentro do município", "valores": serie(v12, "data_viagem", meses, v12["dentro_municipio"] == "S")},
                    {"nome": "Fora do município", "valores": serie(v12, "data_viagem", meses, v12["dentro_municipio"] == "N")}]},
        {"tipo": "colunas", "titulo": "Quilometragem por mês", "w": 1, "h": 1, "categorias": cats(meses),
         "series": [{"nome": "km", "valores": [int(x) for x in serie(v12, "data_viagem", meses, soma="km_percorrido")]}]},
    ]
    return [{"dashboard": "Transporte", "titulo": f"Transporte sanitário em {ref.year}", "paineis": painel}]


# Gestão e Recursos
def montar_gestao(p, ref):
    uni, prof, cid, prev, env = p["unidades_saude"], p["profissionais"], p["cidadaos"], p["previne_indicadores"], p["envios_producao"]
    if uni is None:
        return []
    telas = []
    nomes = nome_unidades(p)
    paineis = []
    n = len(uni)
    for col, titulo in [("prontuario_eletronico", "Unidades com prontuário eletrônico"), ("painel_senha", "Unidades com painel de senha"),
                        ("totem_satisfacao", "Unidades com totem de satisfação")]:
        s = int((uni[col] == "S").sum())
        paineis.append(kpi(titulo, s, detalhe=f"de {n} unidades ({pct(s, n):.0f}%)".replace(".", ",")))
    if cid is not None:
        aps = uni[uni["tipo_estabelecimento"] == "APS"]
        cob_geo = pct(cid["bairro"].isin(set(aps["bairro"])).sum(), len(cid))
        cob_acomp = pct((cid["vinculo_aps"] == "S").sum(), len(cid))
        paineis.append(kpi("Cobertura geográfica das UBS", cob_geo, formato="percentual",
                           detalhe=f"população em bairros com UBS · acompanhamento: {cob_acomp:.1f}%".replace(".", ",")))
    if prof is not None:
        pr = prof[prof["ativo"] == "S"].assign(unidade=lambda x: x["cnes_unidade"].map(nomes).fillna(x["cnes_unidade"]))
        top_cbo = list(pr["cbo_descricao"].value_counts().index[:6])
        pr_top = pr.assign(cbo=pr["cbo_descricao"].where(pr["cbo_descricao"].isin(top_cbo), "Outros"))
        abrev = {c: c.replace("da Estratégia de Saúde da Família", "ESF").replace("da ESF", "ESF").replace("Agente Comunitário de Saúde", "ACS")
                 .replace("Técnico em ACS", "TACS").replace("Técnico de Enfermagem", "Téc. Enferm.") for c in top_cbo + ["Outros"]}
        pr_top["cbo"] = pr_top["cbo"].map(abrev)
        paineis.append(mapa_calor(f"Profissionais por CBO e unidade ({len(pr)} ativos)", pr_top, "unidade", "cbo", w=3, h=2,
                                  colunas_ordem=[abrev[c] for c in top_cbo] + ["Outros"]))
        paineis.append({"tipo": "barras_h", "titulo": "Profissionais por CBO", "w": 1, "h": 2, "itens": itens(pr["cbo_descricao"].map(lambda c: abrev.get(c, c)).value_counts(), top=8, com_pct=False)})
    telas.append({"dashboard": "Gestão e Recursos", "titulo": "Estrutura da rede de saúde", "paineis": paineis,
                  "rodape": "Cobertura geográfica = população residente em bairros com UBS ÷ população cadastrada."})
    p2 = []
    if prev is not None:
        q = sorted(prev["quadrimestre"].unique())[-1]
        ult = prev[prev["quadrimestre"] == q]
        p2.append({"tipo": "tabela", "titulo": f"Indicadores do antigo Previne Brasil ({q})", "w": 3, "h": 2,
                   "colunas": [{"titulo": "Indicador"}, {"titulo": "Meta", "formato": "percentual"}, {"titulo": "Resultado", "formato": "percentual"}, {"titulo": "Situação", "formato": "status"}],
                   "linhas": [[r.indicador, float(r.meta_percentual), float(r.resultado_percentual),
                               "ok" if r.resultado_percentual >= r.meta_percentual else ("atencao" if r.resultado_percentual >= 0.75 * r.meta_percentual else "critico")]
                              for r in ult.itertuples()]})
        atingidas = int((ult["resultado_percentual"] >= ult["meta_percentual"]).sum())
        p2.append(kpi("Metas atingidas", atingidas, detalhe=f"de {len(ult)} indicadores no {q}", status="ok" if atingidas == len(ult) else "atencao"))
    if env is not None:
        e = env.assign(mes=pd.PeriodIndex(env["competencia"], freq="M"))
        ms = sorted(e["mes"].unique())[-12:]
        ult_mes = ms[-1]
        p2.append(kpi(f"Registros enviados em {mes_rotulo(ult_mes)}", int(e[e["mes"] == ult_mes]["qtd_registros"].sum()),
                      detalhes=[{"rotulo": s, "valor": int(v)} for s, v in e[e["mes"] == ult_mes].groupby("sistema")["qtd_registros"].sum().items()]))
        p2.append({"tipo": "colunas", "titulo": "Registros enviados ao e-SUS, BPA e RAAS por competência", "w": 4, "h": 1, "empilhado": True,
                   "categorias": [mes_rotulo(m) for m in ms],
                   "series": [{"nome": s, "valores": [int(x) for x in e[e["sistema"] == s].groupby("mes")["qtd_registros"].sum().reindex(ms, fill_value=0)]}
                              for s in ["e-SUS APS", "BPA", "RAAS"]]})
    if p2:
        telas.append({"dashboard": "Gestão e Recursos", "titulo": "Resultados e produção enviada", "paineis": p2})
    return telas


# Ordem em que os dashboards aparecem na TV
DASHBOARDS = [
    montar_populacional,
    montar_condicoes,
    montar_atendimento,
    montar_acs,
    montar_moradias,
    montar_estoque,
    montar_dispensacao,
    montar_regulacao,
    montar_notificacoes,
    montar_exames,
    montar_transporte,
    montar_gestao,
]
