import type { Formato } from './tipos'

const inteiro = new Intl.NumberFormat('pt-BR')
const compacto = new Intl.NumberFormat('pt-BR', { notation: 'compact', maximumFractionDigits: 1 })
const moeda = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', maximumFractionDigits: 0 })

export const fmt = (v: number) => inteiro.format(v)
export const fmtCompacto = (v: number) => (Math.abs(v) >= 10000 ? compacto.format(v) : inteiro.format(v))
export const fmtPct = (v: number) => `${v.toLocaleString('pt-BR', { maximumFractionDigits: 1 })}%`
export const fmtMoeda = (v: number) => moeda.format(v)

export function fmtData(iso: string | null): string {
  if (!iso) return '—'
  const [a, m, d] = iso.slice(0, 10).split('-')
  return `${d}/${m}/${a}`
}

// Ticks do eixo Y em números redondos (0, 250, 500...) a partir do maior valor.
export function escala(max: number, nTicks = 4): number[] {
  if (max <= 0) return [0, 1]
  const bruto = max / nTicks
  const mag = 10 ** Math.floor(Math.log10(bruto))
  const passo = [1, 2, 2.5, 5, 10].map((f) => f * mag).find((p) => p >= bruto) ?? 10 * mag
  const ticks: number[] = []
  for (let t = 0; t <= max + passo * 0.001; t += passo) ticks.push(t)
  if (ticks[ticks.length - 1] < max) ticks.push(ticks[ticks.length - 1] + passo)
  return ticks
}

const decimal = new Intl.NumberFormat('pt-BR', { maximumFractionDigits: 1 })
const moedaCompacta = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL', notation: 'compact', maximumFractionDigits: 1 })

// compacto = true para rótulos curtos (eixos e barras): 12.345 vira "12,3 mil".
export function fmtValor(v: number, formato: Formato = 'inteiro', compacto = false): string {
  switch (formato) {
    case 'percentual': return fmtPct(v)
    case 'moeda': return compacto && Math.abs(v) >= 10000 ? moedaCompacta.format(v) : fmtMoeda(v)
    case 'decimal': return decimal.format(v)
    default: return compacto ? fmtCompacto(v) : fmt(v)
  }
}
