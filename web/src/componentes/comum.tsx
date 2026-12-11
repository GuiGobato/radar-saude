import { useLayoutEffect, useRef, useState, type ReactNode } from 'react'
import type { Formato, Status } from '../tipos'
import { fmtValor } from '../formato'

// Mesma ordem sempre: a cor acompanha a série, nunca a posição no ranking.
export const CORES = ['var(--serie-1)', 'var(--serie-2)', 'var(--serie-3)', 'var(--serie-4)']

export function useTamanho<T extends HTMLElement>() {
  const ref = useRef<T>(null)
  const [tam, setTam] = useState({ w: 0, h: 0 })
  useLayoutEffect(() => {
    if (!ref.current) return
    const ro = new ResizeObserver(([e]) => setTam({ w: e.contentRect.width, h: e.contentRect.height }))
    ro.observe(ref.current)
    return () => ro.disconnect()
  }, [])
  return [ref, tam] as const
}

// O CSS escala o rem pela altura da tela, então os gráficos SVG usam esse valor como unidade.
export const rem = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 16

export function Legenda({ series }: { series: { nome: string }[] }) {
  if (series.length < 2) return null
  return (
    <div className="legenda">
      {series.map((s, i) => (
        <span key={s.nome}><i style={{ background: CORES[i] }} />{s.nome}</span>
      ))}
    </div>
  )
}

const SELOS: Record<Status, [string, string]> = { ok: ['✓', 'Adequado'], atencao: ['▲', 'Atenção'], critico: ['●', 'Crítico'] }
export function Selo({ status, texto }: { status: Status; texto?: string }) {
  const [icone, rotulo] = SELOS[status]
  return <span className={`selo selo-${status}`}><span aria-hidden>{icone}</span> {texto ?? rotulo}</span>
}

export function Plano({ children }: { children: (w: number, h: number, r: number) => ReactNode }) {
  const [ref, { w, h }] = useTamanho<HTMLDivElement>()
  return <div className="plano" ref={ref}>{w > 0 && <svg width={w} height={h}>{children(w, h, rem())}</svg>}</div>
}

export function EixoY({ ticks, y, x0, x1, r, formato }: { ticks: number[]; y: (v: number) => number; x0: number; x1: number; r: number; formato?: Formato }) {
  return (
    <g>
      {ticks.map((t) => (
        <g key={t}>
          <line x1={x0} x2={x1} y1={y(t)} y2={y(t)} className={t === 0 ? 'base' : 'grade'} />
          <text x={x0 - 0.5 * r} y={y(t)} dy="0.35em" textAnchor="end" className="tick">{fmtValor(t, formato, true)}</text>
        </g>
      ))}
    </g>
  )
}

// Quebra o rótulo em duas linhas quando não cabe embaixo da coluna.
export function quebrar(texto: string, maxChars: number): string[] {
  if (texto.length <= maxChars) return [texto]
  const palavras = texto.split(' ')
  if (palavras.length === 1) return [texto]
  let melhor = [texto], pior = Infinity
  for (let i = 1; i < palavras.length; i++) {
    const a = palavras.slice(0, i).join(' '), b = palavras.slice(i).join(' ')
    const m = Math.max(a.length, b.length)
    if (m < pior) { pior = m; melhor = [a, b] }
  }
  return melhor
}

// Coluna com cantos arredondados só em cima, apoiada na linha de base.
export function retangulo(x: number, y: number, w: number, h: number, raio: number) {
  if (h <= 0 || w <= 0) return ''
  const r = Math.min(raio, w / 2, h)
  return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`
}
