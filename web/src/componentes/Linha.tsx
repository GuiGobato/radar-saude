import type { PainelLinha } from '../tipos'
import { escala, fmt, fmtValor } from '../formato'
import { CORES, EixoY, Legenda, Plano } from './comum'

export function Linha({ p }: { p: PainelLinha }) {
  const max = Math.max(...p.series.flatMap((s) => s.valores))
  const ticks = escala(max)
  return (
    <>
      <Legenda series={p.series} />
      <Plano>
        {(w, h, r) => {
          const esq = (p.formato === 'moeda' ? 5 : 3.2) * r, dir = 12 * r, topo = 1 * r, base = 1.8 * r
          const y = (v: number) => topo + (h - topo - base) * (1 - v / ticks[ticks.length - 1])
          const x = (i: number) => esq + ((w - esq - dir) * i) / Math.max(p.categorias.length - 1, 1)
          // rótulos finais sem colisão
          const finais = p.series.map((s, j) => ({ j, y: y(s.valores[s.valores.length - 1]) })).sort((a, b) => a.y - b.y)
          for (let k = 1; k < finais.length; k++) finais[k].y = Math.max(finais[k].y, finais[k - 1].y + 1.3 * r)
          return (
            <>
              <EixoY ticks={ticks} y={y} x0={esq} x1={w - dir} r={r} formato={p.formato} />
              {p.categorias.map((c, i) => {
                const passo = (w - esq - dir) / Math.max(p.categorias.length - 1, 1)
                const pulo = Math.ceil((Math.max(...p.categorias.map((k) => k.length)) * 0.62 * r + 0.8 * r) / passo)
                return (p.categorias.length - 1 - i) % pulo === 0
                  ? <text key={c} x={x(i)} y={h - 0.4 * r} textAnchor="middle" className="tick">{c}</text>
                  : null
              })}
              {p.series.map((s, j) => (
                <g key={s.nome}>
                  <polyline fill="none" stroke={CORES[j]} strokeWidth={Math.max(2, 0.18 * r)} strokeLinejoin="round"
                    points={s.valores.map((v, i) => `${x(i)},${y(v)}`).join(' ')} />
                  {s.valores.map((v, i) => (
                    <circle key={i} cx={x(i)} cy={y(v)} r={Math.max(4, 0.3 * r)} fill={CORES[j]} stroke="var(--superficie)" strokeWidth={2}>
                      <title>{`${p.categorias[i]} · ${s.nome}: ${fmt(v)}`}</title>
                    </circle>
                  ))}
                </g>
              ))}
              {finais.map(({ j, y: yy }) => {
                const s = p.series[j]
                return (
                  <text key={s.nome} x={w - dir + 0.8 * r} y={yy} dy="0.35em" className="rotulo-fim">
                    {s.nome} <tspan className="rotulo-fim-valor">{fmtValor(s.valores[s.valores.length - 1], p.formato, true)}</tspan>
                  </text>
                )
              })}
            </>
          )
        }}
      </Plano>
    </>
  )
}
