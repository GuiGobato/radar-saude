# Radar Saúde

Painéis de indicadores de saúde do município para deixar passando numa TV, na sala do secretário ou da equipe de gestão.

Não tem banco de dados. Os dados chegam em planilhas com formato fixo, um script em Python faz as contas e grava um `painel.json`, e o front em React lê esse arquivo e vai trocando de tela sozinho.

```
planilhas/ (xlsx ou csv)  ->  processamento/processar.py  ->  web/public/dados/painel.json  ->  TV
```

## Dashboards

Populacional, Condições de Saúde, Atendimento, Agente Comunitário de Saúde, Condições das Moradias, Estoque, Dispensação, Regulação, Notificações, Exames, Transporte e Gestão e Recursos. Hoje são 22 telas no total.

## Como rodar

Precisa de Python 3.10+ e Node 20+.

```bash
# dados
cd processamento
pip install -r requirements.txt
python gerar_dados_ficticios.py ../planilhas      # só se quiser dados de exemplo
python processar.py ../planilhas ../web/public/dados/painel.json

# tela
cd ../web
npm install
npm run dev        # desenvolvimento
npm run build      # gera web/dist, que pode ir para qualquer servidor de arquivos estáticos
```

Na TV, abra a página no navegador e aperte **F** para tela cheia. As setas trocam de tela e o espaço pausa.

A página relê o `painel.json` a cada 5 minutos. Então, quando chegar planilha nova, é só rodar o `processar.py` de novo que a TV atualiza sozinha.

## Planilhas

Os modelos vazios estão em `modelos/`, junto com o `_GUIA_DAS_PLANILHAS.xlsx`, que explica cada coluna. Cabeçalho azul indica coluna obrigatória.

As colunas são definidas em `processamento/esquemas.py`. Se precisar mudar alguma, mude lá e rode `python gerar_modelos.py ../modelos` para refazer os modelos.

Nenhuma planilha leva nome, CPF ou CNS. O cidadão entra só com um código anonimizado.

## Onde mexer

| Quero... | Arquivo |
|---|---|
| mudar o tempo de cada tela, o nome do município ou quais dashboards aparecem | `web/public/config.json` |
| criar ou alterar um indicador | `processamento/dashboards.py` (uma função `montar_...` por dashboard) |
| mudar cores, fontes ou espaçamento | `web/src/estilo.css` |
| criar um tipo novo de gráfico | `web/src/componentes/` |

Os gráficos são genéricos (`kpi`, `barras_h`, `colunas`, `linha`, `proporcao`, `mapa_calor` e `tabela`), então quase sempre um indicador novo é só Python, sem mexer no front.
