import type { PainelBarrasH } from '../tipos'
import { fmtPct, fmtValor } from '../formato'

export function BarrasH({ p }: { p: PainelBarrasH }) {
  const max = Math.max(...p.itens.map((i) => i.valor), 1)
  return (
    <div className={`barras-h${p.h === 1 && p.itens.length >= 3 ? ' compacto' : p.itens.length <= 5 ? ' poucos' : ''}`}>
      {p.itens.map((it) => (
        <div className="bh-linha" key={it.rotulo} title={`${it.rotulo}: ${fmtValor(it.valor, p.formato)}`}>
          <div className="bh-topo">
            <span className="bh-rotulo">{it.rotulo}</span>
            <span className="bh-valor">
              {fmtValor(it.valor, p.formato, true)}
              {it.pct !== undefined && <small> · {fmtPct(it.pct)}{p.rotulo_pct ? ` ${p.rotulo_pct}` : ''}</small>}
            </span>
          </div>
          <span className="bh-trilho"><span className="bh-barra" style={{ width: `${(100 * it.valor) / max}%` }} /></span>
        </div>
      ))}
    </div>
  )
}
