import type { PainelMapaCalor } from '../tipos'
import { fmt, fmtCompacto, fmtValor } from '../formato'

// Escala de um azul só: claro = pouco, escuro = muito.
const RAMPA = ['#e6f0fc', '#cce3fd', '#b6d5f8', '#9dc8f7', '#84b9f3', '#6aabf1', '#519ced', '#338ced', '#257de0', '#2370cd', '#1b64be', '#1757ac', '#0e3d7e']

export function MapaCalor({ p }: { p: PainelMapaCalor }) {
  const todos = p.valores.flat()
  const min = Math.min(...todos), max = Math.max(...todos)
  const cor = (v: number) => RAMPA[Math.round(((v - min) / Math.max(max - min, 1)) * (RAMPA.length - 1))]
  return (
    <div className="mapa-calor" style={{ gridTemplateColumns: `minmax(0, 11rem) repeat(${p.colunas.length}, 1fr)` }}>
      <span />
      {p.colunas.map((c) => <span key={c} className="mc-col">{c}</span>)}
      {p.linhas.map((l, i) => (
        <div className="mc-linha" key={l}>
          <span className="mc-rotulo">{l}</span>
          {p.valores[i].map((v, j) => {
            const idx = RAMPA.indexOf(cor(v))
            return (
              <span key={j} className="mc-celula" style={{ background: cor(v), color: idx >= 7 ? '#ffffff' : '#16191d' }}
                title={`${l} · ${p.colunas[j]}: ${fmt(v)}`}>
                {fmtValor(v, p.formato, true)}
              </span>
            )
          })}
        </div>
      ))}
      <div className="mc-escala">
        <span>{fmtCompacto(min)}</span>
        <span className="mc-gradiente" style={{ background: `linear-gradient(90deg, ${RAMPA.join(',')})` }} />
        <span>{fmtCompacto(max)}</span>
      </div>
    </div>
  )
}
