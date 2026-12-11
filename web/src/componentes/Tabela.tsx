import type { PainelTabela, Status } from '../tipos'
import { fmtValor } from '../formato'
import { Selo } from './comum'

export function Tabela({ p }: { p: PainelTabela }) {
  return (
    <div className="tabela-wrap">
      <table className="tabela">
        <thead><tr>{p.colunas.map((c) => <th key={c.titulo} className={c.formato && c.formato !== 'texto' && c.formato !== 'status' ? 'num' : ''}>{c.titulo}</th>)}</tr></thead>
        <tbody>
          {p.linhas.map((l, i) => (
            <tr key={i}>
              {l.map((v, j) => {
                const f = p.colunas[j].formato ?? 'texto'
                if (f === 'status') return <td key={j}>{v ? <Selo status={v as Status} /> : ''}</td>
                if (f === 'texto' || typeof v !== 'number') return <td key={j}>{v ?? '—'}</td>
                return <td key={j} className="num">{fmtValor(v, f)}</td>
              })}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
