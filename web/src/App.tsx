import { useCallback, useEffect, useMemo, useState } from 'react'
import type { Config, DadosPainel, Painel } from './tipos'
import { BarrasH } from './componentes/BarrasH'
import { Colunas } from './componentes/Colunas'
import { Kpi } from './componentes/Kpi'
import { Linha } from './componentes/Linha'
import { MapaCalor } from './componentes/MapaCalor'
import { Proporcao } from './componentes/Proporcao'
import { Tabela } from './componentes/Tabela'
import { fmtData } from './formato'

const CONFIG_PADRAO: Config = { municipio: '', segundos_por_tela: 20, atualizar_dados_minutos: 5 }

function Conteudo({ p }: { p: Painel }) {
  switch (p.tipo) {
    case 'kpi': return <Kpi p={p} />
    case 'barras_h': return <BarrasH p={p} />
    case 'proporcao': return <Proporcao p={p} />
    case 'colunas': return <Colunas p={p} />
    case 'linha': return <Linha p={p} />
    case 'mapa_calor': return <MapaCalor p={p} />
    case 'tabela': return <Tabela p={p} />
  }
}

function Relogio() {
  const [agora, setAgora] = useState(new Date())
  useEffect(() => {
    const t = setInterval(() => setAgora(new Date()), 1000 * 15)
    return () => clearInterval(t)
  }, [])
  return (
    <div className="relogio">
      <b>{agora.toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}</b>
      <span>{agora.toLocaleDateString('pt-BR', { weekday: 'long', day: '2-digit', month: 'long' })}</span>
    </div>
  )
}

export default function App() {
  const [config, setConfig] = useState<Config>(CONFIG_PADRAO)
  const [dados, setDados] = useState<DadosPainel | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [indice, setIndice] = useState(0)
  const [pausado, setPausado] = useState(false)

  // carrega config e dados; recarrega os dados periodicamente (a TV fica ligada o dia todo)
  useEffect(() => {
    fetch('config.json').then((r) => r.json()).then((c) => setConfig({ ...CONFIG_PADRAO, ...c })).catch(() => {})
  }, [])
  const carregar = useCallback(() => {
    fetch(`dados/painel.json?t=${Date.now()}`)
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json() })
      .then((d: DadosPainel) => { setDados(d); setErro(null) })
      .catch((e) => setErro(String(e)))
  }, [])
  useEffect(() => {
    carregar()
    const t = setInterval(carregar, config.atualizar_dados_minutos * 60_000)
    return () => clearInterval(t)
  }, [carregar, config.atualizar_dados_minutos])

  const telas = useMemo(() => {
    const todas = dados?.telas ?? []
    const ativos = config.dashboards_ativos
    return ativos?.length ? todas.filter((t) => ativos.includes(t.dashboard)) : todas
  }, [dados, config.dashboards_ativos])
  const total = telas.length
  const atual = telas[indice % Math.max(total, 1)]

  const ir = useCallback((passo: number) => setIndice((i) => (i + passo + total) % Math.max(total, 1)), [total])

  // rotação automática
  useEffect(() => {
    if (pausado || total < 2) return
    const t = setTimeout(() => ir(1), config.segundos_por_tela * 1000)
    return () => clearTimeout(t)
  }, [indice, pausado, total, ir, config.segundos_por_tela])

  // controles: ← → navegam, espaço pausa, F tela cheia
  useEffect(() => {
    const tecla = (e: KeyboardEvent) => {
      if (e.key === 'ArrowRight') ir(1)
      else if (e.key === 'ArrowLeft') ir(-1)
      else if (e.key === ' ') { e.preventDefault(); setPausado((p) => !p) }
      else if (e.key.toLowerCase() === 'f') {
        if (document.fullscreenElement) document.exitFullscreen()
        else document.documentElement.requestFullscreen?.()
      }
    }
    window.addEventListener('keydown', tecla)
    return () => window.removeEventListener('keydown', tecla)
  }, [ir])

  if (!dados) {
    return <div className="aviso">{erro ? `Não foi possível carregar os dados (${erro}). Rode o processamento das planilhas.` : 'Carregando indicadores…'}</div>
  }
  if (!atual) return <div className="aviso">Nenhum dashboard ativo com dados.</div>

  const dashboards = [...new Set(telas.map((t) => t.dashboard))]
  const telasDoDash = telas.filter((t) => t.dashboard === atual.dashboard)
  const posNoDash = telasDoDash.indexOf(atual) + 1

  return (
    <div className="tv">
      <header>
        <div className="marca">
          <span className="logo" aria-hidden>◉</span>
          <div><b>Radar Saúde</b><span>{config.municipio}</span></div>
        </div>
        <div className="titulo-tela">
          <span className="dash-nome">
            Dashboard {atual.dashboard}
            {telasDoDash.length > 1 && <em> · {posNoDash} de {telasDoDash.length}</em>}
          </span>
          <h1>{atual.titulo}</h1>
        </div>
        <Relogio />
      </header>

      <main key={indice} className="grade">
        {atual.paineis.map((p, i) => (
          <section key={i} className={`painel painel-${p.tipo}`} style={{ gridColumn: `span ${p.w}`, gridRow: `span ${p.h}` }}>
            <h2>{p.titulo}</h2>
            <div className="painel-corpo"><Conteudo p={p} /></div>
            {p.nota && <div className="painel-nota">{p.nota}</div>}
          </section>
        ))}
      </main>

      <footer>
        <div className="rodape-info">
          <span>{atual.rodape ?? ''}</span>
          <span>
            {pausado && <b className="pausado">❚❚ Pausado · </b>}
            Dados até {fmtData(dados.dados_ate)} · Tela {(indice % total) + 1} de {total}
          </span>
        </div>
        <div className="navegacao">
          {dashboards.map((d) => (
            <span key={d} className={d === atual.dashboard ? 'ativo' : ''}>{d}</span>
          ))}
        </div>
        <div className="progresso">
          <span key={`${indice}-${pausado}`} className={pausado ? '' : 'andando'}
            style={{ animationDuration: `${config.segundos_por_tela}s` }} />
        </div>
      </footer>
    </div>
  )
}
