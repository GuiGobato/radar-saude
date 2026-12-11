"""Colunas de cada planilha.

Os modelos em XLSX (gerar_modelos.py) e a validação do processar.py saem daqui,
então para mudar uma coluna basta mexer neste arquivo.

Formato de cada coluna: (nome, tipo, obrigatória, descrição ou exemplo)
Tipos: texto, inteiro, decimal, data (AAAA-MM-DD), sn (S/N) e lista (itens separados por ";").
"""

UNIDADES = {
    "dashboards": ["Populacional", "Atendimento", "Gestão e Recursos"],
    "descricao": "Cadastro das unidades de saúde do município (uma linha por unidade).",
    "colunas": [
        ("cnes", "texto", True, "Código CNES da unidade. Ex.: 2001234"),
        ("nome_unidade", "texto", True, "Ex.: UBS Centro"),
        ("tipo_estabelecimento", "texto", True, "APS, Especialidades, PA, CAPS, Hospital, Laboratório, Farmácia, Outros"),
        ("bairro", "texto", True, "Ex.: Centro"),
        ("regiao", "texto", True, "Região/distrito sanitário. Ex.: Norte"),
        ("latitude", "decimal", False, "Ex.: -20.3155"),
        ("longitude", "decimal", False, "Ex.: -40.3128"),
        ("prontuario_eletronico", "sn", False, "Usa prontuário eletrônico? S/N"),
        ("painel_senha", "sn", False, "Usa painel de senha? S/N"),
        ("totem_satisfacao", "sn", False, "Usa totem de pesquisa de satisfação? S/N"),
    ],
}

CIDADAOS = {
    "dashboards": ["Populacional", "Condições de Saúde"],
    "descricao": "Cadastro individual anonimizado (uma linha por cidadão). Não incluir nome, CPF ou CNS.",
    "colunas": [
        ("id_cidadao", "texto", True, "Identificador anonimizado. Ex.: C000123"),
        ("data_nascimento", "data", True, "Ex.: 1985-04-12"),
        ("sexo", "texto", True, "Feminino, Masculino, Não informado"),
        ("bairro", "texto", True, "Ex.: Centro"),
        ("regiao", "texto", True, "Ex.: Norte"),
        ("cnes_vinculo", "texto", False, "CNES da unidade de vínculo"),
        ("vinculo_aps", "sn", True, "Possui vínculo com equipe da APS? S/N"),
        ("id_familia", "texto", False, "Liga ao cadastro domiciliar"),
        ("condicoes_saude", "lista", False, "Ex.: Hipertensão;Diabetes;Gestante"),
    ],
}

ATENDIMENTOS = {
    "dashboards": ["Atendimento"],
    "descricao": "Agendamentos e atendimentos (uma linha por atendimento ou agendamento).",
    "colunas": [
        ("id_atendimento", "texto", True, "Ex.: A0000001"),
        ("data", "data", True, "Data do atendimento ou agendamento"),
        ("cnes_unidade", "texto", True, "CNES da unidade (liga a unidades_saude)"),
        ("especialidade", "texto", True, "Ex.: Clínica Geral, Pediatria, Odontologia"),
        ("cbo_profissional", "texto", False, "Código CBO. Ex.: 225142"),
        ("id_cidadao", "texto", False, "Identificador anonimizado"),
        ("sexo", "texto", True, "Feminino, Masculino, Não informado"),
        ("data_nascimento", "data", True, "Usada para calcular a faixa etária"),
        ("bairro", "texto", True, "Bairro de residência do cidadão"),
        ("regiao", "texto", False, "Região de residência"),
        ("local_atendimento", "texto", True, "UBS, Domicílio, Rua, Escola, Outros"),
        ("tipo_entrada", "texto", True, "Agendamento, Encaixe, Demanda espontânea, Porta aberta (PA)"),
        ("situacao", "texto", True, "Realizado, Cancelado, Falta do cidadão, Falta do profissional"),
        ("publico_alvo_indicador", "lista", False, "Ex.: Gestante;Hipertenso;Diabético;Criança;Mulher 25-64"),
    ],
}

VISITAS_ACS = {
    "dashboards": ["Agente Comunitário de Saúde"],
    "descricao": "Visitas domiciliares e territoriais (uma linha por visita).",
    "colunas": [
        ("id_visita", "texto", True, ""),
        ("data", "data", True, ""),
        ("cnes_unidade", "texto", True, ""),
        ("id_profissional", "texto", True, "Liga a profissionais"),
        ("tipo_visita", "texto", True, "Domiciliar, Territorial"),
        ("desfecho", "texto", True, "Realizada, Recusada, Ausente"),
        ("id_cidadao", "texto", False, ""),
        ("sexo", "texto", False, ""),
        ("data_nascimento", "data", False, ""),
        ("motivo", "lista", False, "Ex.: Cadastramento;Busca ativa;Acompanhamento"),
        ("tipo_acompanhamento", "lista", False, "Ex.: Gestante;Hipertensão;Criança"),
        ("publico_alvo_indicador", "lista", False, ""),
    ],
}

PROFISSIONAIS = {
    "dashboards": ["Agente Comunitário de Saúde", "Gestão e Recursos"],
    "descricao": "Profissionais ativos (uma linha por vínculo profissional x unidade).",
    "colunas": [
        ("id_profissional", "texto", True, "Identificador interno"),
        ("cbo_codigo", "texto", True, "Ex.: 515105 (ACS), 322255 (TACS)"),
        ("cbo_descricao", "texto", True, "Ex.: Agente Comunitário de Saúde"),
        ("cnes_unidade", "texto", True, ""),
        ("ativo", "sn", True, ""),
    ],
}

DOMICILIOS = {
    "dashboards": ["Condições das Moradias"],
    "descricao": "Cadastro domiciliar e territorial (uma linha por domicílio/família).",
    "colunas": [
        ("id_domicilio", "texto", True, ""),
        ("id_familia", "texto", False, ""),
        ("bairro", "texto", True, ""),
        ("regiao", "texto", False, ""),
        ("localizacao", "texto", True, "Urbana, Rural"),
        ("situacao_moradia", "texto", False, "Próprio, Alugado, Financiado, Cedido, Ocupação, Outros"),
        ("tipo_domicilio", "texto", False, "Casa, Apartamento, Cômodo, Outros"),
        ("tipo_acesso", "texto", False, "Pavimento, Chão batido, Fluvial, Outros"),
        ("abastecimento_agua", "texto", False, "Rede encanada, Poço, Cisterna, Carro-pipa, Outros"),
        ("destino_lixo", "texto", False, "Coletado, Queimado, Enterrado, Céu aberto, Outros"),
        ("escoamento_sanitario", "texto", False, "Rede coletora, Fossa séptica, Fossa rudimentar, Céu aberto, Outros"),
        ("qtd_caes", "inteiro", False, ""),
        ("qtd_gatos", "inteiro", False, ""),
        ("qtd_outros_animais", "inteiro", False, ""),
        ("renda_familiar", "decimal", False, "Renda mensal da família em R$"),
    ],
}

ESTOQUE_PRODUTOS = {
    "dashboards": ["Estoque"],
    "descricao": "Posição de estoque na data de referência (uma linha por produto x lote x local).",
    "colunas": [
        ("codigo_produto", "texto", True, ""),
        ("descricao", "texto", True, ""),
        ("categoria", "texto", True, "Medicamento, Material, Insumo, Outros"),
        ("local_estoque", "texto", True, "Ex.: CAF, Farmácia UBS Centro"),
        ("lote", "texto", False, ""),
        ("validade", "data", False, ""),
        ("quantidade_atual", "inteiro", True, ""),
        ("estoque_minimo", "inteiro", False, ""),
        ("valor_unitario", "decimal", True, ""),
        ("data_ultima_entrada", "data", False, ""),
        ("consumo_medio_diario", "decimal", False, "Se vazio, calculado pelas saídas"),
    ],
}

ESTOQUE_MOVIMENTACOES = {
    "dashboards": ["Estoque"],
    "descricao": "Entradas, saídas, transferências e perdas.",
    "colunas": [
        ("data", "data", True, ""),
        ("codigo_produto", "texto", True, ""),
        ("tipo_movimento", "texto", True, "Entrada, Saída, Transferência, Perda, Quebra, Avaria, Vencimento"),
        ("local_origem", "texto", False, ""),
        ("local_destino", "texto", False, ""),
        ("quantidade", "inteiro", True, ""),
        ("valor_total", "decimal", False, ""),
    ],
}

ESTOQUE_SOLICITACOES = {
    "dashboards": ["Estoque"],
    "descricao": "Pedidos das unidades ao almoxarifado/CAF.",
    "colunas": [
        ("data", "data", True, ""),
        ("codigo_produto", "texto", True, ""),
        ("unidade_solicitante", "texto", True, ""),
        ("qtd_solicitada", "inteiro", True, ""),
        ("qtd_atendida", "inteiro", True, ""),
    ],
}

DISPENSACOES = {
    "dashboards": ["Dispensação"],
    "descricao": "Medicamentos dispensados ao paciente (uma linha por item dispensado).",
    "colunas": [
        ("data", "data", True, ""),
        ("codigo_produto", "texto", True, ""),
        ("descricao", "texto", True, ""),
        ("categoria", "texto", True, "Ex.: Básico, Controlado, Alto Custo, Insulinas"),
        ("id_paciente", "texto", True, "Anonimizado"),
        ("quantidade", "inteiro", True, ""),
        ("valor_unitario", "decimal", True, ""),
        ("farmacia", "texto", True, "Nome da farmácia"),
        ("tipo_farmacia", "texto", True, "UBS, Alto Custo"),
    ],
}

REGULACAO = {
    "dashboards": ["Regulação"],
    "descricao": "Solicitações de regulação (uma linha por solicitação).",
    "colunas": [
        ("id_solicitacao", "texto", True, ""),
        ("id_paciente", "texto", True, ""),
        ("data_solicitacao", "data", True, ""),
        ("tipo_atendimento", "texto", True, "Consulta, Exame, Cirurgia, Outros"),
        ("especialidade", "texto", True, ""),
        ("cnes_solicitante", "texto", True, ""),
        ("prioridade", "sn", True, "Prioritária? S/N"),
        ("situacao", "texto", True, "Aprovada, Pendente, Negada"),
        ("data_agendamento", "data", False, ""),
        ("data_realizacao", "data", False, ""),
        ("compareceu", "sn", False, "Vazio se ainda não ocorreu"),
    ],
}

REGULACAO_VAGAS = {
    "dashboards": ["Regulação"],
    "descricao": "Vagas ofertadas por mês.",
    "colunas": [
        ("competencia", "texto", True, "AAAA-MM"),
        ("tipo_atendimento", "texto", True, ""),
        ("especialidade", "texto", False, ""),
        ("vagas_ofertadas", "inteiro", True, ""),
    ],
}

NOTIFICACOES = {
    "dashboards": ["Notificações"],
    "descricao": "Notificações de agravos (uma linha por notificação).",
    "colunas": [
        ("id_notificacao", "texto", True, ""),
        ("data_notificacao", "data", True, ""),
        ("agravo", "texto", True, "Dengue, Covid-19, Zika, Chikungunya, ..."),
        ("sexo", "texto", True, ""),
        ("data_nascimento", "data", True, ""),
        ("bairro", "texto", False, ""),
        ("cnes_notificante", "texto", False, ""),
    ],
}

EXAMES = {
    "dashboards": ["Exames"],
    "descricao": "Exames (uma linha por exame solicitado; as datas mostram o andamento).",
    "colunas": [
        ("id_exame", "texto", True, ""),
        ("data_solicitacao", "data", True, ""),
        ("tipo_exame", "texto", True, "Laboratorial, Imagem, Especializado"),
        ("procedimento", "texto", True, "Ex.: Hemograma, Raio-X de tórax"),
        ("cnes_solicitante", "texto", True, ""),
        ("especialidade_solicitante", "texto", False, ""),
        ("cbo_solicitante", "texto", False, ""),
        ("data_avaliacao", "data", False, "Vazio se não avaliado"),
        ("data_agendamento", "data", False, ""),
        ("data_realizacao", "data", False, ""),
        ("compareceu", "sn", False, ""),
        ("prestador", "texto", False, ""),
        ("valor", "decimal", False, "Valor pago ao prestador (R$)"),
    ],
}

TRANSPORTE_VIAGENS = {
    "dashboards": ["Transporte"],
    "descricao": "Viagens do transporte sanitário (uma linha por viagem).",
    "colunas": [
        ("id_viagem", "texto", True, ""),
        ("data_viagem", "data", True, ""),
        ("veiculo", "texto", True, "Placa ou identificação"),
        ("municipio_destino", "texto", True, ""),
        ("dentro_municipio", "sn", True, ""),
        ("km_percorrido", "decimal", False, ""),
    ],
}

TRANSPORTE_PASSAGEIROS = {
    "dashboards": ["Transporte"],
    "descricao": "Pacientes por viagem (uma linha por paciente agendado).",
    "colunas": [
        ("id_viagem", "texto", True, ""),
        ("id_paciente", "texto", True, ""),
        ("tipo_atendimento", "texto", True, "Consulta, Exame, Hemodiálise, Cirurgia, ..."),
        ("data_hora_solicitacao", "texto", True, "AAAA-MM-DD HH:MM"),
        ("data_hora_confirmacao", "texto", False, "AAAA-MM-DD HH:MM"),
        ("compareceu", "sn", False, ""),
    ],
}

PREVINE_INDICADORES = {
    "dashboards": ["Gestão e Recursos"],
    "descricao": "Resultado dos indicadores do antigo Previne Brasil por quadrimestre.",
    "colunas": [
        ("quadrimestre", "texto", True, "Ex.: 2026-Q2"),
        ("indicador", "texto", True, "Ex.: Gestantes com 6+ consultas"),
        ("meta_percentual", "decimal", True, ""),
        ("resultado_percentual", "decimal", True, ""),
    ],
}

ENVIOS_PRODUCAO = {
    "dashboards": ["Gestão e Recursos"],
    "descricao": "Registros enviados aos sistemas federais.",
    "colunas": [
        ("competencia", "texto", True, "AAAA-MM"),
        ("sistema", "texto", True, "e-SUS APS, BPA, RAAS"),
        ("cnes_unidade", "texto", False, ""),
        ("qtd_registros", "inteiro", True, ""),
    ],
}

PLANILHAS = {
    "unidades_saude": UNIDADES,
    "cidadaos": CIDADAOS,
    "atendimentos": ATENDIMENTOS,
    "visitas_acs": VISITAS_ACS,
    "profissionais": PROFISSIONAIS,
    "domicilios": DOMICILIOS,
    "estoque_produtos": ESTOQUE_PRODUTOS,
    "estoque_movimentacoes": ESTOQUE_MOVIMENTACOES,
    "estoque_solicitacoes": ESTOQUE_SOLICITACOES,
    "dispensacoes": DISPENSACOES,
    "regulacao": REGULACAO,
    "regulacao_vagas": REGULACAO_VAGAS,
    "notificacoes": NOTIFICACOES,
    "exames": EXAMES,
    "transporte_viagens": TRANSPORTE_VIAGENS,
    "transporte_passageiros": TRANSPORTE_PASSAGEIROS,
    "previne_indicadores": PREVINE_INDICADORES,
    "envios_producao": ENVIOS_PRODUCAO,
}

FAIXAS_ETARIAS = [
    (0, 4, "0-4"), (5, 9, "5-9"), (10, 19, "10-19"), (20, 29, "20-29"),
    (30, 39, "30-39"), (40, 49, "40-49"), (50, 59, "50-59"), (60, 69, "60-69"),
    (70, 200, "70+"),
]
