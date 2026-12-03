import { useEffect, useState } from 'react'
import type { Experiment, Row } from '../types'
import { api } from '../services/api'
import { DataTable } from './DataTable'

const num = (v: unknown) => typeof v === 'number' && Number.isFinite(v) ? v : null
const r = (v: unknown) => { const x = num(v); return x === null ? '—' : `${x < 0 ? '−' : ''}${Math.abs(x).toFixed(2)}` }
const strength = (v: number) => { const a = Math.abs(v); return a >= 0.7 ? 'strong' : a >= 0.4 ? 'moderate' : a >= 0.2 ? 'weak' : 'very weak' }
const SHORT: Record<string, string> = {'Passenger Volume': 'Passenger Volume', 'Vehicle Frequency': 'Vehicle Frequency', 'Actual Waiting Time': 'Waiting Time'}
const when = (g: unknown) => { const t = String(g).toLowerCase(); return ['night', 'midday'].includes(t) ? `at ${t}` : `in the ${t}` }
const PV_WAIT = 'r (Passenger Volume, wait)'
const SLOPE = 'Wait change per 100 passengers (min)'

/** Cell tint: blue for negative, amber for positive, stronger for larger |r|; text keeps the normal ink. */
const tint = (v: number | null) => v === null ? undefined : {background: `rgba(${v < 0 ? '96, 165, 250' : '245, 176, 85'}, ${(Math.abs(v) * 0.55).toFixed(3)})`}

/** SOP 2 evidence: correlations of the training rows that show why the interaction terms are needed. */
export function CorrelationEvidence({s}: {s: Experiment}) {
  const [matrix, setMatrix] = useState<Row[]>([])
  const [groups, setGroups] = useState<Row[]>([])
  useEffect(() => {
    let active = true
    setMatrix([]); setGroups([])
    api.table(s.id, 'interaction_correlation', '', 0, 20).then(t => {if (active) setMatrix(t.rows)}).catch(() => {})
    api.table(s.id, 'interaction_correlation_groups', '', 0, 50).then(t => {if (active) setGroups(t.rows)}).catch(() => {})
    return () => {active = false}
  }, [s.id, s.revision])
  if (!matrix.length) return null

  const names = matrix.map(row => String(row.Variable))
  const cell = (a: string, b: string) => num(matrix.find(row => row.Variable === a)?.[b])
  const pvvf = cell('Passenger Volume', 'Vehicle Frequency')
  const freq = groups.filter(g => String(g['Split by']).startsWith('Vehicle Frequency'))
  const [low, high] = freq
  const bands = groups.filter(g => g['Split by'] === 'Time of Day' && num(g[SLOPE]) !== null)
  const sorted = [...bands].sort((a, b) => Math.abs(num(b[SLOPE]) as number) - Math.abs(num(a[SLOPE]) as number))
  const strongest = sorted[0], weakest = sorted[sorted.length - 1]

  return <div className="correlation-evidence">
    <h3>Correlation of the variables (training data)</h3>
    <p className="section-caption">Pearson r from −1 to +1 on the IQR-controlled training rows. Near +1: both rise together. Near −1: one rises while the other falls. Near 0: no straight-line relation.</p>
    <div className="table-scroll"><table className="correlation-matrix" aria-label="Correlation matrix">
      <thead><tr><th scope="col"><span className="sr-only">Variable</span></th>{names.map(n => <th key={n} scope="col">{SHORT[n] ?? n}</th>)}</tr></thead>
      <tbody>{names.map(a => <tr key={a}><th scope="row">{SHORT[a] ?? a}</th>{names.map(b => {
        const v = cell(a, b)
        return <td key={b} style={a === b ? undefined : tint(v)} className={a === b ? 'diagonal' : undefined}
          title={v === null ? undefined : `${SHORT[a] ?? a} and ${SHORT[b] ?? b}: r = ${r(v)} (${strength(v)} ${v < 0 ? 'negative' : 'positive'})`}>{r(v)}</td>
      })}</tr>)}</tbody>
    </table></div>
    <p className="correlation-legend" aria-hidden="true"><span className="swatch neg"/>negative<span className="swatch pos"/>positive · darker = stronger</p>

    <h3>What this says about the interaction terms</h3>
    <ul className="correlation-reading">
      {pvvf !== null && <li><b>Passenger Volume and Vehicle Frequency are related</b> (r = {r(pvvf)}, {strength(pvvf)}): busy stations and stops also get more trips, so the two should not be read alone.</li>}
      {low && high && <li><b>The volume effect depends on frequency → Passenger Volume × Vehicle Frequency.</b> With {String(low.Group).toLowerCase()} vehicles/hour, 100 more passengers change the wait by {r(low[SLOPE])} min (r = {r(low[PV_WAIT])}); with {String(high.Group).toLowerCase()}, only {r(high[SLOPE])} min (r = {r(high[PV_WAIT])}).</li>}
      {strongest && weakest && strongest !== weakest && <li><b>It also changes by time of day → × Time of Day.</b> 100 more passengers change the wait by {r(strongest[SLOPE])} min {when(strongest.Group)} but only {r(weakest[SLOPE])} min {when(weakest.Group)}.</li>}
    </ul>
    <p className="section-caption">An interaction term is needed when one variable's relation to the wait changes across the levels of another. Correlation is supporting evidence; the terms themselves are chosen by the cross-validation screening below.</p>
    <details className="disclosure"><summary>Correlations inside each group</summary><div className="disclosure-body">
      <DataTable s={s} name="interaction_correlation_groups"/></div></details>
  </div>
}
