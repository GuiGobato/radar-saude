import type { PainelKpi } from '../tipos'
import { fmt, fmtValor } from '../formato'
import { Selo } from './comum'

export function Kpi({ p }: { p: PainelKpi }) {
  const valor = fmtValor(p.valor, p.formato)
  const longo = valor.length > 9
  return (
    <div className={`kpi${longo ? ' kpi-pequeno' : ''}`}>
      <div className="kpi-valor">{valor}{p.sufixo && <span className="kpi-sufixo"> {p.sufixo}</span>}</div>
      {p.status && <Selo status={p.status} />}
      {p.detalhe && <div className="kpi-detalhe">{p.detalhe}</div>}
      {p.detalhes && (
        <div className="kpi-detalhes">
          {p.detalhes.map((d) => <span key={d.rotulo}><b>{fmt(d.valor)}</b> {d.rotulo}</span>)}
        </div>
      )}
    </div>
  )
}
