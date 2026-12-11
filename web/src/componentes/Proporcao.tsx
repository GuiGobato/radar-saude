import type { PainelProporcao } from '../tipos'
import { fmt, fmtPct, fmtValor } from '../formato'
import { CORES } from './comum'

export function Proporcao({ p }: { p: PainelProporcao }) {
  return (
    <div className={`proporcao${p.w === 1 ? ' estreita' : ''}`}>
      <div className="prop-barra">
        {p.itens.map((it, i) => (
          <span key={it.rotulo} style={{ flexGrow: it.pct ?? it.valor, background: CORES[i % CORES.length] }}
            title={`${it.rotulo}: ${fmt(it.valor)}`} />
        ))}
      </div>
      <div className="prop-rotulos">
        {p.itens.map((it, i) => (
          <div key={it.rotulo}>
            <div className="prop-nome"><i style={{ background: CORES[i % CORES.length] }} />{it.rotulo}</div>
            <div className="prop-pct">{fmtPct(it.pct ?? 0)}</div>
            <div className="prop-valor">{fmtValor(it.valor, p.formato)}</div>
          </div>
        ))}
      </div>
    </div>
  )
}
