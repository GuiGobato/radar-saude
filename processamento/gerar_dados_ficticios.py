"""Gera planilhas com dados inventados para demonstrar o sistema.

    python gerar_dados_ficticios.py ../planilhas

Nada aqui é dado real. A semente é fixa, então rodar duas vezes gera as mesmas planilhas.
"""
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from esquemas import ESTOQUE_PRODUTOS

rng = np.random.default_rng(42)
DESTINO = Path(sys.argv[1] if len(sys.argv) > 1 else "../planilhas")
DESTINO.mkdir(parents=True, exist_ok=True)
HOJE = date(2026, 12, 10)

BAIRROS = {
    "Centro": "Central", "Jardim América": "Norte", "Vila Nova": "Norte",
    "São José": "Sul", "Boa Vista": "Sul", "Industrial": "Leste",
    "Santa Rita": "Leste", "Planalto": "Oeste", "Bela Vista": "Oeste",
    "Zona Rural": "Rural",
}

UNIDADES = [
    ("2001001", "UBS Centro", "APS", "Centro"),
    ("2001002", "UBS Jardim América", "APS", "Jardim América"),
    ("2001003", "UBS Vila Nova", "APS", "Vila Nova"),
    ("2001004", "UBS São José", "APS", "São José"),
    ("2001005", "UBS Boa Vista", "APS", "Boa Vista"),
    ("2001006", "UBS Industrial", "APS", "Industrial"),
    ("2001007", "UBS Planalto", "APS", "Planalto"),
    ("2001008", "UBS Rural", "APS", "Zona Rural"),
    ("2001009", "Centro de Especialidades", "Especialidades", "Centro"),
    ("2001010", "Policlínica Sul", "Especialidades", "São José"),
    ("2001011", "Pronto Atendimento 24h", "PA", "Santa Rita"),
    ("2001012", "CAPS II", "CAPS", "Centro"),
    ("2001013", "CAPS AD", "CAPS", "Bela Vista"),
    ("2001014", "Laboratório Municipal", "Laboratório", "Centro"),
]


def unidades():
    df = pd.DataFrame(UNIDADES, columns=["cnes", "nome_unidade", "tipo_estabelecimento", "bairro"])
    df["regiao"] = df["bairro"].map(BAIRROS)
    df["latitude"] = -20.31 + rng.normal(0, 0.02, len(df)).round(4)
    df["longitude"] = -40.31 + rng.normal(0, 0.02, len(df)).round(4)
    df["prontuario_eletronico"] = rng.choice(["S", "N"], len(df), p=[0.85, 0.15])
    df["painel_senha"] = rng.choice(["S", "N"], len(df), p=[0.6, 0.4])
    df["totem_satisfacao"] = rng.choice(["S", "N"], len(df), p=[0.4, 0.6])
    return df


def nascimento(n):
    # idades puxadas para uma pirâmide parecida com a de um município médio
    idades = np.clip(rng.gamma(2.3, 15, n), 0, 100).astype(int)
    dias = rng.integers(0, 365, n)
    return [HOJE - timedelta(days=int(i * 365.25 + d)) for i, d in zip(idades, dias)]


def cidadaos(n=48_000):
    bairros = list(BAIRROS)
    pesos = np.array([14, 12, 11, 10, 9, 9, 8, 10, 9, 8], float)
    b = rng.choice(bairros, n, p=pesos / pesos.sum())
    aps = [u for u in UNIDADES if u[2] == "APS"]
    por_bairro = {u[3]: u[0] for u in aps}
    vinc = [por_bairro.get(x, "2001001") for x in b]
    condicoes = ["Hipertensão", "Diabetes", "Gestante", "Fumante", "Obesidade", "Saúde mental"]
    cond_p = [0.24, 0.09, 0.012, 0.11, 0.18, 0.06]
    conds = [";".join(c for c, p in zip(condicoes, cond_p) if rng.random() < p) for _ in range(n)]
    return pd.DataFrame({
        "id_cidadao": [f"C{i:06d}" for i in range(n)],
        "data_nascimento": nascimento(n),
        "sexo": rng.choice(["Feminino", "Masculino", "Não informado"], n, p=[0.515, 0.48, 0.005]),
        "bairro": b,
        "regiao": [BAIRROS[x] for x in b],
        "cnes_vinculo": vinc,
        "vinculo_aps": rng.choice(["S", "N"], n, p=[0.78, 0.22]),
        "id_familia": [f"F{i // 3:06d}" for i in range(n)],
        "condicoes_saude": conds,
    })


def atendimentos(cid, n=120_000):
    inicio = date(2025, 1, 1)
    dias_total = (HOJE - inicio).days
    d = rng.integers(0, dias_total, n)
    datas = [inicio + timedelta(days=int(x)) for x in d]
    unid = pd.DataFrame(UNIDADES, columns=["cnes", "nome", "tipo", "bairro"])
    unid = unid[unid.tipo != "Laboratório"]
    pesos = unid.tipo.map({"APS": 10, "Especialidades": 8, "PA": 22, "CAPS": 3}).to_numpy(float)
    u = unid.sample(n, replace=True, weights=pesos, random_state=1).reset_index(drop=True)
    pac = cid.sample(n, replace=True, random_state=2).reset_index(drop=True)
    esp_por_tipo = {
        "APS": ["Clínica Geral", "Enfermagem", "Odontologia", "Pediatria", "Ginecologia"],
        "Especialidades": ["Cardiologia", "Ortopedia", "Dermatologia", "Oftalmologia", "Neurologia", "Psiquiatria"],
        "PA": ["Clínica Geral", "Pediatria"],
        "CAPS": ["Psiquiatria", "Psicologia"],
    }
    esp = [rng.choice(esp_por_tipo[t]) for t in u.tipo]
    entrada = []
    local = []
    for t in u.tipo:
        if t == "PA":
            entrada.append("Porta aberta (PA)")
            local.append("Unidade")
        else:
            entrada.append(rng.choice(["Agendamento", "Encaixe", "Demanda espontânea"], p=[0.6, 0.15, 0.25]))
            local.append(rng.choice(["Unidade", "Domicílio", "Rua", "Escola"], p=[0.88, 0.08, 0.02, 0.02]) if t == "APS" else "Unidade")
    situacao = []
    for e in entrada:
        if e == "Porta aberta (PA)":
            situacao.append("Realizado")
        else:
            situacao.append(rng.choice(["Realizado", "Cancelado", "Falta do cidadão", "Falta do profissional"], p=[0.78, 0.06, 0.13, 0.03]))
    publico = []
    for c in pac.condicoes_saude:
        alvo = []
        if "Gestante" in c:
            alvo.append("Gestante")
        if "Hipertensão" in c:
            alvo.append("Hipertenso")
        if "Diabetes" in c:
            alvo.append("Diabético")
        publico.append(";".join(alvo))
    return pd.DataFrame({
        "id_atendimento": [f"A{i:07d}" for i in range(n)],
        "data": datas,
        "cnes_unidade": u.cnes,
        "especialidade": esp,
        "cbo_profissional": "",
        "id_cidadao": pac.id_cidadao,
        "sexo": pac.sexo,
        "data_nascimento": pac.data_nascimento,
        "bairro": pac.bairro,
        "regiao": pac.regiao,
        "local_atendimento": local,
        "tipo_entrada": entrada,
        "situacao": situacao,
        "publico_alvo_indicador": publico,
    }).sort_values("data")



# Daqui para baixo: as planilhas dos outros dashboards
INICIO = date(2025, 1, 1)
DIAS = (HOJE - INICIO).days
APS = [u for u in UNIDADES if u[2] == "APS"]


def datas_aleatorias(n, inicio=INICIO, dias=None):
    d = rng.integers(0, dias or DIAS, n)
    return pd.to_datetime([inicio + timedelta(days=int(x)) for x in d])


def escolha(opcoes, n, pesos=None):
    p = None if pesos is None else np.array(pesos, float) / sum(pesos)
    return rng.choice(opcoes, n, p=p)


def profissionais():
    linhas = []
    cbos = [("225142", "Médico da Estratégia de Saúde da Família", 1), ("223565", "Enfermeiro da ESF", 1),
            ("322245", "Técnico de Enfermagem da ESF", 2), ("515105", "Agente Comunitário de Saúde", 6),
            ("322255", "Técnico em Agente Comunitário de Saúde", 1), ("223293", "Cirurgião-Dentista da ESF", 1)]
    esp = [("225125", "Médico Clínico", 3), ("225124", "Médico Pediatra", 1), ("223505", "Enfermeiro", 2),
           ("322205", "Técnico de Enfermagem", 4), ("251510", "Psicólogo Clínico", 1)]
    i = 0
    for cnes, _, tipo, _ in UNIDADES:
        lista = cbos if tipo == "APS" else esp
        for cod, desc, qtd in lista:
            for _ in range(int(qtd * (3 if tipo == "PA" else 1) + rng.integers(0, 2))):
                linhas.append((f"P{i:05d}", cod, desc, cnes, "S"))
                i += 1
    return pd.DataFrame(linhas, columns=["id_profissional", "cbo_codigo", "cbo_descricao", "cnes_unidade", "ativo"])


def visitas_acs(cid, prof, n=60_000):
    acs = prof[prof.cbo_codigo.isin(["515105", "322255"])].reset_index(drop=True)
    a = acs.sample(n, replace=True, random_state=3).reset_index(drop=True)
    pac = cid.sample(n, replace=True, random_state=4).reset_index(drop=True)
    tipo = escolha(["Domiciliar", "Territorial"], n, [0.88, 0.12])
    desfecho = escolha(["Realizada", "Recusada", "Ausente"], n, [0.84, 0.04, 0.12])
    motivos = ["Cadastramento/atualização", "Visita periódica", "Busca ativa", "Acompanhamento", "Controle ambiental/vetorial", "Egresso de internação"]
    acomp = ["Hipertensão", "Diabetes", "Gestante", "Criança menor de 2 anos", "Idoso", "Acamado", "Saúde mental"]
    acomp_p = [0.3, 0.12, 0.03, 0.06, 0.25, 0.03, 0.06]
    acomp_col = [";".join(x for x, p in zip(acomp, acomp_p) if rng.random() < p) for _ in range(n)]
    publico = ["Gestante" if "Gestante" in x else ("Hipertenso" if "Hipertensão" in x else ("Diabético" if "Diabetes" in x else "")) for x in acomp_col]
    terr = tipo == "Territorial"
    df = pd.DataFrame({
        "id_visita": [f"V{i:07d}" for i in range(n)],
        "data": datas_aleatorias(n),
        "cnes_unidade": a.cnes_unidade,
        "id_profissional": a.id_profissional,
        "tipo_visita": tipo,
        "desfecho": desfecho,
        "id_cidadao": np.where(terr, "", pac.id_cidadao),
        "sexo": np.where(terr, "", pac.sexo),
        "data_nascimento": np.where(terr, None, pac.data_nascimento),
        "motivo": np.where(terr, "Controle ambiental/vetorial", escolha(motivos[:-2] + motivos[-1:], n, [0.25, 0.35, 0.12, 0.22, 0.06])),
        "tipo_acompanhamento": np.where(terr, "", acomp_col),
        "publico_alvo_indicador": np.where(terr, "", publico),
    })
    return df.sort_values("data")


def domicilios(cid):
    fam = cid.drop_duplicates("id_familia")[["id_familia", "bairro", "regiao"]].reset_index(drop=True)
    n = len(fam)
    rural = fam.bairro == "Zona Rural"
    sm = 1518
    return pd.DataFrame({
        "id_domicilio": [f"D{i:06d}" for i in range(n)],
        "id_familia": fam.id_familia,
        "bairro": fam.bairro,
        "regiao": fam.regiao,
        "localizacao": np.where(rural, "Rural", "Urbana"),
        "situacao_moradia": escolha(["Próprio", "Alugado", "Financiado", "Cedido", "Ocupação", "Outros"], n, [52, 24, 10, 8, 4, 2]),
        "tipo_domicilio": escolha(["Casa", "Apartamento", "Cômodo", "Outros"], n, [80, 14, 4, 2]),
        "tipo_acesso": np.where(rural, escolha(["Chão batido", "Pavimento", "Outros"], n, [70, 25, 5]), escolha(["Pavimento", "Chão batido"], n, [93, 7])),
        "abastecimento_agua": np.where(rural, escolha(["Poço", "Cisterna", "Rede encanada", "Carro-pipa"], n, [50, 25, 20, 5]), escolha(["Rede encanada", "Poço", "Outros"], n, [95, 4, 1])),
        "destino_lixo": np.where(rural, escolha(["Queimado", "Coletado", "Enterrado", "Céu aberto"], n, [45, 35, 10, 10]), escolha(["Coletado", "Queimado", "Céu aberto"], n, [96, 3, 1])),
        "escoamento_sanitario": np.where(rural, escolha(["Fossa rudimentar", "Fossa séptica", "Céu aberto"], n, [55, 35, 10]), escolha(["Rede coletora", "Fossa séptica", "Fossa rudimentar", "Céu aberto"], n, [78, 12, 8, 2])),
        "qtd_caes": rng.poisson(0.7, n),
        "qtd_gatos": rng.poisson(0.35, n),
        "qtd_outros_animais": np.where(rural, rng.poisson(2.5, n), rng.poisson(0.1, n)),
        "renda_familiar": np.round(rng.lognormal(np.log(1.9 * sm), 0.7, n), 2),
    })


PRODUTOS = [
    ("MED001", "Losartana 50mg", "Medicamento", 0.08), ("MED002", "Metformina 850mg", "Medicamento", 0.07),
    ("MED003", "Hidroclorotiazida 25mg", "Medicamento", 0.05), ("MED004", "Sinvastatina 20mg", "Medicamento", 0.09),
    ("MED005", "Omeprazol 20mg", "Medicamento", 0.06), ("MED006", "Amoxicilina 500mg", "Medicamento", 0.22),
    ("MED007", "Dipirona 500mg", "Medicamento", 0.05), ("MED008", "Paracetamol 500mg", "Medicamento", 0.04),
    ("MED009", "Insulina NPH 100UI", "Medicamento", 18.5), ("MED010", "Sertralina 50mg", "Medicamento", 0.15),
    ("MED011", "Fluoxetina 20mg", "Medicamento", 0.09), ("MED012", "Ácido fólico 5mg", "Medicamento", 0.03),
    ("MED013", "Sulfato ferroso 40mg", "Medicamento", 0.03), ("MED014", "Salbutamol spray", "Medicamento", 9.8),
    ("MED015", "Enalapril 10mg", "Medicamento", 0.06), ("MED016", "Levotiroxina 50mcg", "Medicamento", 0.12),
    ("ALT001", "Adalimumabe 40mg", "Medicamento", 1450.0), ("ALT002", "Etanercepte 50mg", "Medicamento", 820.0),
    ("ALT003", "Insulina glargina", "Medicamento", 62.0), ("ALT004", "Micofenolato 500mg", "Medicamento", 4.5),
    ("MAT001", "Seringa 3ml", "Material", 0.25), ("MAT002", "Luva de procedimento (cx)", "Material", 28.0),
    ("MAT003", "Gaze estéril (pct)", "Material", 1.2), ("MAT004", "Fita glicêmica (cx)", "Insumo", 32.0),
    ("MAT005", "Lanceta (cx)", "Insumo", 18.0), ("MAT006", "Máscara cirúrgica (cx)", "Material", 15.0),
]
LOCAIS = ["CAF Central", "Farmácia UBS Centro", "Farmácia UBS São José", "Farmácia UBS Planalto", "Farmácia Alto Custo"]


def estoque():
    linhas = []
    for cod, desc, cat, valor in PRODUTOS:
        idade_pedido = int(rng.choice([10, 25, 45, 75, 110, 160], p=[0.25, 0.25, 0.2, 0.15, 0.1, 0.05]))
        locais = ["Farmácia Alto Custo", "CAF Central"] if cod.startswith("ALT") else LOCAIS[:4]
        consumo_base = 6 if cod.startswith("ALT") else (900 if cat == "Medicamento" else 40)
        for loc in locais:
            for lote in range(rng.integers(1, 3)):
                consumo = consumo_base * rng.uniform(0.4, 1.4) * (3 if loc == "CAF Central" else 1) / 2
                qtd = int(consumo * rng.choice([5, 12, 25, 40, 70, 110], p=[0.12, 0.18, 0.25, 0.2, 0.15, 0.1]))
                minimo = int(consumo * 20)
                validade = HOJE + timedelta(days=int(rng.choice([-40, -10, 15, 45, 80, 200, 400, 600], p=[0.04, 0.04, 0.07, 0.08, 0.1, 0.25, 0.27, 0.15])) + int(rng.integers(0, 20)))
                ultima = HOJE - timedelta(days=idade_pedido + int(rng.integers(0, 15)))
                linhas.append((cod, desc, cat, loc, f"L{rng.integers(1000, 9999)}", validade, qtd, minimo, valor, ultima, round(consumo, 1)))
    prod = pd.DataFrame(linhas, columns=[c for c, *_ in ESTOQUE_PRODUTOS["colunas"]])

    n = 9000
    pr = rng.choice(len(PRODUTOS), n)
    tipos = escolha(["Entrada", "Saída", "Transferência", "Perda", "Quebra", "Avaria", "Vencimento"], n, [18, 55, 18, 2.5, 1.5, 1.5, 3.5])
    qtd = rng.integers(5, 800, n)
    mov = pd.DataFrame({
        "data": datas_aleatorias(n),
        "codigo_produto": [PRODUTOS[i][0] for i in pr],
        "tipo_movimento": tipos,
        "local_origem": np.where(tipos == "Entrada", "", escolha(LOCAIS, n, [40, 15, 15, 15, 15])),
        "local_destino": np.where(tipos == "Transferência", escolha(LOCAIS[1:], n), ""),
        "quantidade": qtd,
        "valor_total": np.round(qtd * np.array([PRODUTOS[i][3] for i in pr]), 2),
    }).sort_values("data")

    n = 4000
    pr = rng.choice(len(PRODUTOS), n)
    solicitada = rng.integers(20, 1500, n)
    atend = np.where(rng.random(n) < 0.82, solicitada, (solicitada * rng.uniform(0, 0.8, n)).astype(int))
    sol = pd.DataFrame({
        "data": datas_aleatorias(n), "codigo_produto": [PRODUTOS[i][0] for i in pr],
        "unidade_solicitante": escolha([u[1] for u in APS], n),
        "qtd_solicitada": solicitada, "qtd_atendida": atend,
    }).sort_values("data")
    return prod, mov, sol


def dispensacoes(cid, n=70_000):
    pesos = np.array([30 if p[0].startswith("MED") else (1.2 if p[0].startswith("ALT") else 0) for p in PRODUTOS], float)
    pr = rng.choice(len(PRODUTOS), n, p=pesos / pesos.sum())
    alto = np.array([PRODUTOS[i][0].startswith("ALT") for i in pr])
    cat_map = {"MED009": "Insulinas", "ALT003": "Insulinas", "MED010": "Controlados", "MED011": "Controlados"}
    cats = [cat_map.get(PRODUTOS[i][0], "Alto Custo" if PRODUTOS[i][0].startswith("ALT") else ("Antibióticos" if PRODUTOS[i][0] == "MED006" else "Básicos")) for i in pr]
    qtd = np.where(alto, rng.integers(1, 4, n), rng.choice([10, 14, 20, 28, 30, 60], n))
    pac = cid.sample(n, replace=True, random_state=5).reset_index(drop=True)
    farm = np.where(alto, "Farmácia Alto Custo", escolha(LOCAIS[1:4], n))
    return pd.DataFrame({
        "data": datas_aleatorias(n), "codigo_produto": [PRODUTOS[i][0] for i in pr],
        "descricao": [PRODUTOS[i][1] for i in pr], "categoria": cats, "id_paciente": pac.id_cidadao,
        "quantidade": qtd, "valor_unitario": [PRODUTOS[i][3] for i in pr],
        "farmacia": farm, "tipo_farmacia": np.where(alto, "Alto Custo", "UBS"),
    }).sort_values("data")


ESPECIALIDADES_REG = ["Cardiologia", "Ortopedia", "Oftalmologia", "Neurologia", "Dermatologia", "Urologia", "Ginecologia", "Otorrinolaringologia", "Endocrinologia", "Cirurgia geral"]


def regulacao(cid, n=14_000):
    tipo = escolha(["Consulta", "Exame", "Cirurgia"], n, [58, 34, 8])
    dsol = datas_aleatorias(n)
    sit = escolha(["Aprovada", "Pendente", "Negada"], n, [72, 22, 6])
    recente = (pd.Timestamp(HOJE) - dsol).days < 120
    sit = np.where(~recente & (sit == "Pendente") & (rng.random(n) < 0.7), "Aprovada", sit)
    espera1 = rng.gamma(2, np.where(tipo == "Cirurgia", 45, 18))
    espera2 = rng.gamma(2, np.where(tipo == "Cirurgia", 30, 9))
    dag = dsol + pd.to_timedelta(espera1.astype(int), unit="D")
    dre = dag + pd.to_timedelta(espera2.astype(int), unit="D")
    hoje = pd.Timestamp(HOJE)
    aprov = sit == "Aprovada"
    dag = pd.Series(np.where(aprov & (dag <= hoje), dag, pd.NaT))
    dre = pd.Series(np.where(aprov & (dre <= hoje) & dag.notna(), dre, pd.NaT))
    comp = np.where(dre.notna(), escolha(["S", "N"], n, [0.85, 0.15]), "")
    pac = cid.sample(n, replace=True, random_state=6).reset_index(drop=True)
    df = pd.DataFrame({
        "id_solicitacao": [f"R{i:06d}" for i in range(n)], "id_paciente": pac.id_cidadao,
        "data_solicitacao": dsol, "tipo_atendimento": tipo, "especialidade": escolha(ESPECIALIDADES_REG, n),
        "cnes_solicitante": escolha([u[0] for u in UNIDADES[:10]], n),
        "prioridade": escolha(["S", "N"], n, [0.18, 0.82]), "situacao": sit,
        "data_agendamento": dag, "data_realizacao": dre, "compareceu": comp,
    })
    meses = pd.period_range(INICIO, HOJE, freq="M")
    vagas = [(str(m), t, "", int(v)) for m in meses for t, v in
             [("Consulta", rng.normal(520, 40)), ("Exame", rng.normal(330, 30)), ("Cirurgia", rng.normal(60, 8))]]
    return df.sort_values("data_solicitacao"), pd.DataFrame(vagas, columns=["competencia", "tipo_atendimento", "especialidade", "vagas_ofertadas"])


def notificacoes(cid):
    linhas = []
    for m in pd.period_range(INICIO, HOJE, freq="M"):
        sazonal = 1 + 1.6 * np.exp(-((m.month - 3.5) ** 2) / 3)  # arboviroses sobem entre fevereiro e maio
        for agravo, base in [("Dengue", 60 * sazonal), ("Covid-19", 25 * (1.5 if m.month in (6, 7) else 1)), ("Chikungunya", 8 * sazonal),
                             ("Zika", 3 * sazonal), ("Influenza", 10 * (2 if m.month in (5, 6, 7) else 1)),
                             ("Leptospirose", 2), ("Hepatites virais", 3), ("Violência interpessoal", 9), ("Acidente com animal peçonhento", 5)]:
            for _ in range(rng.poisson(base)):
                dia = date(m.year, m.month, int(rng.integers(1, 28)))
                if dia <= HOJE:
                    linhas.append((dia, agravo))
    n = len(linhas)
    pac = cid.sample(n, replace=True, random_state=7).reset_index(drop=True)
    return pd.DataFrame({
        "id_notificacao": [f"N{i:06d}" for i in range(n)], "data_notificacao": [x[0] for x in linhas],
        "agravo": [x[1] for x in linhas], "sexo": pac.sexo, "data_nascimento": pac.data_nascimento,
        "bairro": pac.bairro, "cnes_notificante": escolha([u[0] for u in UNIDADES[:11]], n),
    }).sort_values("data_notificacao")


def exames(n=40_000):
    tipo = escolha(["Laboratorial", "Imagem", "Especializado"], n, [70, 22, 8])
    procs = {"Laboratorial": ["Hemograma", "Glicemia", "Colesterol total", "Creatinina", "TSH", "Urina tipo 1", "Hemoglobina glicada"],
             "Imagem": ["Raio-X de tórax", "Ultrassom abdominal", "Mamografia", "Tomografia", "Ressonância"],
             "Especializado": ["Eletrocardiograma", "Ecocardiograma", "Endoscopia", "Colonoscopia", "Espirometria"]}
    preco = {"Laboratorial": 6, "Imagem": 75, "Especializado": 140}
    prestador = {"Laboratorial": ["Laboratório Municipal", "Lab. Análises Vida"], "Imagem": ["Clínica Imagem Sul", "Hospital Regional"],
                 "Especializado": ["Hospital Regional", "Clínica Cardio+"]}
    dsol = datas_aleatorias(n)
    aval = rng.random(n) < 0.9
    dav = pd.Series(np.where(aval, dsol + pd.to_timedelta(rng.integers(0, 6, n), unit="D"), pd.NaT))
    dag = pd.Series(np.where(aval & (rng.random(n) < 0.88), dav + pd.to_timedelta(rng.gamma(2, 6, n).astype(int), unit="D"), pd.NaT))
    hoje = pd.Timestamp(HOJE)
    dag = dag.where(dag <= hoje)
    comp = np.where(dag.notna(), escolha(["S", "N"], n, [0.87, 0.13]), "")
    dre = pd.Series(np.where(comp == "S", dag, pd.NaT))
    unid = [u for u in UNIDADES if u[2] in ("APS", "Especialidades", "PA")]
    u = rng.choice(len(unid), n)
    esp_u = {"APS": ["Clínica Geral", "Ginecologia", "Pediatria"], "Especialidades": ["Cardiologia", "Ortopedia", "Endocrinologia", "Gastroenterologia"], "PA": ["Clínica Geral"]}
    cbo_por_esp = {"Clínica Geral": "225142 Médico da ESF", "Ginecologia": "225250 Ginecologista", "Pediatria": "225124 Pediatra",
                   "Cardiologia": "225120 Cardiologista", "Ortopedia": "225270 Ortopedista", "Endocrinologia": "225155 Endocrinologista",
                   "Gastroenterologia": "225165 Gastroenterologista"}
    esp = [rng.choice(esp_u[unid[i][2]]) for i in u]
    proc = [rng.choice(procs[t]) for t in tipo]
    return pd.DataFrame({
        "id_exame": [f"E{i:06d}" for i in range(n)], "data_solicitacao": dsol, "tipo_exame": tipo, "procedimento": proc,
        "cnes_solicitante": [unid[i][0] for i in u], "especialidade_solicitante": esp,
        "cbo_solicitante": [cbo_por_esp[e] for e in esp],
        "data_avaliacao": dav, "data_agendamento": dag, "data_realizacao": dre, "compareceu": comp,
        "prestador": [rng.choice(prestador[t]) for t in tipo],
        "valor": np.where(comp == "S", np.round([preco[t] * rng.uniform(0.6, 1.8) for t in tipo], 2), np.nan),
    }).sort_values("data_solicitacao")


def transporte(cid, n=3200):
    veic = ["Van RST-1A23", "Van QWE-4B56", "Micro-ônibus ABC-7C89", "Carro DEF-0D12", "Carro GHI-3E45", "Ambulância JKL-6F78", "Ambulância MNO-9G01"]
    destinos = ["Município Exemplo", "Capital", "Cidade Polo Norte", "Cidade Polo Sul"]
    dest = escolha(destinos, n, [35, 40, 15, 10])
    dentro = np.where(dest == "Município Exemplo", "S", "N")
    km = np.where(dentro == "S", rng.uniform(8, 45, n), np.where(dest == "Capital", rng.normal(240, 15, n), rng.normal(120, 12, n)))
    viagens = pd.DataFrame({
        "id_viagem": [f"T{i:05d}" for i in range(n)], "data_viagem": datas_aleatorias(n),
        "veiculo": escolha(veic, n, [22, 22, 14, 14, 12, 8, 8]), "municipio_destino": dest,
        "dentro_municipio": dentro, "km_percorrido": np.round(km, 1),
    }).sort_values("data_viagem")
    linhas = []
    for _, v in viagens.iterrows():
        cap = 1 if v.veiculo.startswith(("Carro", "Ambul")) else (8 if v.veiculo.startswith("Van") else 18)
        for _ in range(max(1, int(rng.integers(1, cap + 1)))):
            sol = pd.Timestamp(v.data_viagem) - pd.Timedelta(days=int(rng.integers(2, 12)), hours=int(rng.integers(0, 10)))
            conf = sol + pd.Timedelta(hours=float(rng.gamma(2, 14)))
            linhas.append((v.id_viagem, rng.choice(cid.id_cidadao), rng.choice(["Consulta", "Exame", "Hemodiálise", "Cirurgia", "Tratamento oncológico", "Fisioterapia"], p=[0.38, 0.25, 0.12, 0.07, 0.1, 0.08]),
                           sol.strftime("%Y-%m-%d %H:%M"), conf.strftime("%Y-%m-%d %H:%M"), rng.choice(["S", "N"], p=[0.92, 0.08])))
    return viagens, pd.DataFrame(linhas, columns=["id_viagem", "id_paciente", "tipo_atendimento", "data_hora_solicitacao", "data_hora_confirmacao", "compareceu"])


def gestao():
    indicadores = [("Gestantes com 6+ consultas pré-natal", 45), ("Gestantes com sífilis e HIV testados", 60), ("Gestantes com atendimento odontológico", 60),
                   ("Citopatológico em mulheres 25-64 anos", 40), ("Vacinação polio e penta em crianças", 95),
                   ("Hipertensos com PA aferida no semestre", 50), ("Diabéticos com hemoglobina glicada", 50)]
    prev = []
    for q in ["2025-Q1", "2025-Q2", "2025-Q3", "2026-Q1", "2026-Q2", "2026-Q3"]:
        for ind, meta in indicadores:
            prev.append((q, ind, meta, round(float(np.clip(meta * rng.uniform(0.55, 1.35), 5, 100)), 1)))
    envios = []
    for m in pd.period_range(date(2026, 1, 1), date(2026, 11, 1), freq="M"):
        envios += [(str(m), "e-SUS APS", "", int(rng.normal(26000, 1500))), (str(m), "BPA", "", int(rng.normal(14000, 900))), (str(m), "RAAS", "", int(rng.normal(900, 90)))]
    return (pd.DataFrame(prev, columns=["quadrimestre", "indicador", "meta_percentual", "resultado_percentual"]),
            pd.DataFrame(envios, columns=["competencia", "sistema", "cnes_unidade", "qtd_registros"]))


if __name__ == "__main__":
    u = unidades()
    c = cidadaos()
    a = atendimentos(c)
    p = profissionais()
    saidas = {
        "unidades_saude": u, "cidadaos": c, "atendimentos": a, "profissionais": p,
        "visitas_acs": visitas_acs(c, p), "domicilios": domicilios(c),
        "dispensacoes": dispensacoes(c), "notificacoes": notificacoes(c), "exames": exames(),
    }
    saidas["estoque_produtos"], saidas["estoque_movimentacoes"], saidas["estoque_solicitacoes"] = estoque()
    saidas["regulacao"], saidas["regulacao_vagas"] = regulacao(c)
    saidas["transporte_viagens"], saidas["transporte_passageiros"] = transporte(c)
    saidas["previne_indicadores"], saidas["envios_producao"] = gestao()
    for nome, df in saidas.items():
        if len(df) < 5000:
            df.to_excel(DESTINO / f"{nome}.xlsx", index=False)
        else:
            df.to_csv(DESTINO / f"{nome}.csv", index=False, sep=";", encoding="utf-8-sig")
        print(f"{nome}: {len(df)} linhas")
