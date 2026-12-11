import type { PainelColunas } from '../tipos'
import { escala, fmtCompacto, fmtPct, fmtValor } from '../formato'
import { CORES, EixoY, Legenda, Plano, quebrar, retangulo } from './comum'

export function Colunas({ p }: { p: PainelColunas }) {
  const totais = p.categorias.map((_, i) => p.series.reduce((s, se) => s + se.valores[i], 0))
  const max = p.empilhado ? Math.max(...totais) : Math.max(...p.series.flatMap((s) => s.valores))
  const somaGeral = totais.reduce((a, b) => a + b, 0)
  const ticks = escala(max)
  const serieUnica = p.series.length === 1
  return (
    <>
      <Legenda series={p.series} />
      <Plano>
        {(w, h, r) => {
          const esq = (p.formato === 'moeda' ? 5 : 3.2) * r, dir = 0.5 * r, topo = (serieUnica ? 2.6 : 0.8) * r
          const banda0 = (w - esq - dir) / p.categorias.length
          const poucas = p.categorias.length <= 8
          const linhasRot = poucas ? p.categorias.map((c) => quebrar(c, Math.max(4, Math.floor(banda0 / (0.58 * r))))) : p.categorias.map((c) => [c])
          const nLinhas = Math.max(...linhasRot.map((l) => l.length))
          const base = (0.8 + 1.15 * nLinhas) * r
          const y = (v: number) => topo + (h - topo - base) * (1 - v / ticks[ticks.length - 1])
          const banda = (w - esq - dir) / p.categorias.length
          const nGrupo = p.empilhado ? 1 : p.series.length
          const larg = Math.min((banda * 0.72) / nGrupo, 4 * r)
          const rotularValores = serieUnica && banda > 3.4 * r
          const pulo = poucas ? 1 : Math.ceil((Math.max(...p.categorias.map((c) => c.length)) * 0.62 * r + 0.6 * r) / banda)
          return (
            <>
              <EixoY ticks={ticks} y={y} x0={esq} x1={w - dir} r={r} formato={p.formato} />
              {p.categorias.map((c, i) => {
                const cx = esq + banda * (i + 0.5)
                let acum = 0
                return (
                  <g key={c}>
                    {p.series.map((s, j) => {
                      const v = s.valores[i]
                      const x = p.empilhado ? cx - larg / 2 : cx - (larg * nGrupo) / 2 + j * larg
                      const y0 = p.empilhado ? y(acum) : y(0)
                      const y1 = p.empilhado ? y(acum + v) : y(v)
                      acum += p.empilhado ? v : 0
                      const topoSerie = !p.empilhado || j === p.series.length - 1
                      return (
                        <path key={s.nome} fill={CORES[j]} d={retangulo(x + 1, y1, larg - 2, y0 - y1 - (p.empilhado && j > 0 ? 2 : 0), topoSerie ? 4 : 0)}>
                          <title>{`${c} · ${s.nome}: ${fmtValor(v, p.formato)}`}</title>
                        </path>
                      )
                    })}
                    {rotularValores && (
                      <text x={cx} y={y(totais[i]) - 0.5 * r} textAnchor="middle" className="valor-col">
                        {p.mostrar_pct ? fmtPct(Math.round((1000 * totais[i]) / somaGeral) / 10) : fmtValor(totais[i], p.formato, true)}
                        {p.mostrar_pct && <tspan x={cx} dy="-1.15em" className="valor-col-sub">{fmtCompacto(totais[i])}</tspan>}
                      </text>
                    )}
                    {(p.categorias.length - 1 - i) % pulo === 0 && (
                      <text x={cx} y={h - base + 1.6 * r} textAnchor="middle" className="tick">
                        {linhasRot[i].map((l, k) => <tspan key={k} x={cx} dy={k ? '1.15em' : 0}>{l}</tspan>)}
                      </text>
                    )}
                  </g>
                )
              })}
            </>
          )
        }}
      </Plano>
    </>
  )
}
