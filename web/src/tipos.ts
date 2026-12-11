// Formato do painel.json. Se mudar algo aqui, mude também no processamento em Python.

export type Status = 'ok' | 'atencao' | 'critico'
export interface Item { rotulo: string; valor: number; pct?: number }
export interface Serie { nome: string; valores: number[] }

export type Formato = 'inteiro' | 'percentual' | 'moeda' | 'decimal'
interface Base { titulo: string; w: number; h: number; nota?: string; formato?: Formato }

export interface PainelKpi extends Base {
  tipo: 'kpi'
  valor: number
  sufixo?: string
  detalhe?: string
  detalhes?: Item[]
  status?: Status | null
}
export interface PainelBarrasH extends Base { tipo: 'barras_h'; itens: Item[]; rotulo_pct?: string }
export interface PainelProporcao extends Base { tipo: 'proporcao'; itens: Item[] }
export interface PainelColunas extends Base {
  tipo: 'colunas'; categorias: string[]; series: Serie[]; empilhado?: boolean; mostrar_pct?: boolean
}
export interface PainelLinha extends Base { tipo: 'linha'; categorias: string[]; series: Serie[] }
export interface PainelMapaCalor extends Base {
  tipo: 'mapa_calor'; linhas: string[]; colunas: string[]; valores: number[][]
}

export interface ColunaTabela { titulo: string; formato?: Formato | 'texto' | 'status' }
export interface PainelTabela extends Base {
  tipo: 'tabela'; colunas: ColunaTabela[]; linhas: (string | number | null)[][]
}

export type Painel = PainelTabela | PainelKpi | PainelBarrasH | PainelProporcao | PainelColunas | PainelLinha | PainelMapaCalor

export interface Tela { dashboard: string; titulo: string; paineis: Painel[]; rodape?: string }

export interface DadosPainel {
  gerado_em: string
  dados_ate: string | null
  planilhas_lidas: string[]
  telas: Tela[]
}

export interface Config {
  municipio: string
  segundos_por_tela: number
  atualizar_dados_minutos: number
  dashboards_ativos?: string[]
}
