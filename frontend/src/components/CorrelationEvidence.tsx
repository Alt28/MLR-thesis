import { useEffect, useState } from 'react'
import type { Experiment, Row } from '../types'
import { api } from '../services/api'
import { DataTable } from './DataTable'

const num = (v: unknown) => typeof v === 'number' && Number.isFinite(v) ? v : null
const r = (v: unknown) => { const x = num(v); return x === null ? '—' : `${x < 0 ? '−' : ''}${Math.abs(x).toFixed(2)}` }
const strength = (v: number) => { const a = Math.abs(v); return a >= 0.7 ? 'strong' : a >= 0.4 ? 'moderate' : a >= 0.2 ? 'weak' : 'very weak' }
const when = (g: unknown) => { const t = String(g).toLowerCase(); return ['night', 'midday'].includes(t) ? `at ${t}` : `in the ${t}` }
const PV_WAIT = 'r (Passenger Volume, wait)'
const SLOPE = 'Wait change per 100 passengers (min)'

/** SOP 2 evidence: correlations of the training rows that show why the interaction terms are needed. */
export function CorrelationEvidence({s}: {s: Experiment}) {
  const [matrix, setMatrix] = useState<Row[]>([])
  const [groups, setGroups] = useState<Row[]>([])
  const [screen, setScreen] = useState<Row[]>([])
  useEffect(() => {
    let active = true
    setMatrix([]); setGroups([]); setScreen([])
    api.table(s.id, 'interaction_correlation', '', 0, 20).then(t => {if (active) setMatrix(t.rows)}).catch(() => {})
    api.table(s.id, 'interaction_correlation_groups', '', 0, 50).then(t => {if (active) setGroups(t.rows)}).catch(() => {})
    api.table(s.id, 'interaction_screening', '', 0, 100).then(t => {if (active) setScreen(t.rows)}).catch(() => {})
    return () => {active = false}
  }, [s.id, s.revision])
  if (!matrix.length) return null

  const cell = (a: string, b: string) => num(matrix.find(row => row.Variable === a)?.[b])
  const pvvf = cell('Passenger Volume', 'Vehicle Frequency')
  const freq = groups.filter(g => String(g['Split by']).startsWith('Vehicle Frequency'))
  const [low, high] = freq
  const bands = groups.filter(g => g['Split by'] === 'Time of Day' && num(g[SLOPE]) !== null)
  const sorted = [...bands].sort((a, b) => Math.abs(num(b[SLOPE]) as number) - Math.abs(num(a[SLOPE]) as number))
  const strongest = sorted[0], weakest = sorted[sorted.length - 1]

  return <div className="correlation-evidence">
    <h3>Why the interaction terms are needed (training data)</h3>
    <ul className="correlation-reading">
      {pvvf !== null && <li><b>Passenger Volume and Vehicle Frequency are related</b> (r = {r(pvvf)}, {strength(pvvf)}): busy stations and stops also get more trips, so the two should not be read alone.</li>}
      {low && high && <li><b>The volume effect depends on frequency → Passenger Volume × Vehicle Frequency.</b> With {String(low.Group).toLowerCase()} vehicles/hour, 100 more passengers change the wait by {r(low[SLOPE])} min (r = {r(low[PV_WAIT])}); with {String(high.Group).toLowerCase()}, only {r(high[SLOPE])} min (r = {r(high[PV_WAIT])}).</li>}
      {strongest && weakest && strongest !== weakest && <li><b>It also changes by time of day → × Time of Day.</b> 100 more passengers change the wait by {r(strongest[SLOPE])} min {when(strongest.Group)} but only {r(weakest[SLOPE])} min {when(weakest.Group)}.</li>}
    </ul>
    <p className="section-caption">An interaction term is needed when one variable's relation to the wait changes across the levels of another. Correlation is supporting evidence; the terms themselves are chosen by the cross-validation screening below.</p>
    <CombinationMatrix rows={screen}/>
    <details className="disclosure"><summary>Correlations inside each group</summary><div className="disclosure-body">
      <DataTable s={s} name="interaction_correlation_groups"/></div></details>
  </div>
}

const SHORT: Record<string, string> = {'Passenger Volume': 'PV', 'Vehicle Frequency': 'VF', 'Station / Stop': 'Station', 'Time of Day': 'Time of Day', 'Day of Week': 'Day of Week', 'Month of Year': 'Month'}
const FACTORS = Object.keys(SHORT)

/** Every pairwise combination scored with one measure: how much it lowers the cross-validated error of the additive model. */
function CombinationMatrix({rows}: {rows: Row[]}) {
  const pairs = rows.filter(r => r.Order === 'pairwise')
  if (!pairs.length) return null
  const find = (a: string, b: string) => pairs.find(r => [`${a} × ${b}`, `${b} × ${a}`].includes(String(r.Interaction)))
  const pct = (row?: Row) => { const v = num(row?.['Change vs additive (%)']); return v === null ? null : -v }
  const triples = rows.filter(r => r.Order === 'three-way')
  const fittedTriples = triples.filter(r => pct(r) !== null).sort((a, b) => (pct(b) as number) - (pct(a) as number))
  // one colour scale for pairwise and three-way, so the two tables can be compared
  const best = Math.max(...[...pairs, ...triples].map(pct).filter((v): v is number => v !== null))
  const tint = (v: number | null) => { const strong = v !== null && v > 0 ? Math.min(1, v / Math.max(best, 1e-9)) : 0
    return strong ? {background: `rgba(96, 165, 250, ${(0.08 + strong * 0.42).toFixed(2)})`} : undefined }
  const chosen = (row?: Row) => row?.Selected === true || row?.Selected === 'True'
  const pctLabel = (v: number | null) => v === null ? 'not fitted' : `${v <= -0.05 ? '−' : ''}${Math.abs(v).toFixed(1)}%`
  return <>
    <h3>Every pairwise combination, compared with one measure</h3>
    <div className="table-scroll"><table className="combination-matrix" aria-label="Reduction in cross-validated error for every pairwise combination">
      <thead><tr><th/>{FACTORS.slice(0, -1).map(f => <th key={f} scope="col">{SHORT[f]}</th>)}</tr></thead>
      <tbody>{FACTORS.slice(1).map((rowF, i) => <tr key={rowF}><th scope="row">{SHORT[rowF]}</th>{FACTORS.slice(0, -1).map((colF, j) => {
        if (j > i) return <td key={colF} className="matrix-blank" aria-hidden="true"/>
        const row = find(rowF, colF), v = pct(row)
        const label = pctLabel(v)
        return <td key={colF} className={chosen(row) ? 'selected' : ''} style={tint(v)}
          title={`${rowF} × ${colF}: ${v === null ? 'not fitted (Station / Stop has hundreds of categories)' : `cross-validated MSE ${num(row?.['CV MSE'])?.toFixed(3)}, ${label} lower than the additive model`}`}>{label}</td>
      })}</tr>)}</tbody>
    </table></div>
    <p className="section-caption">Each cell is the percentage by which adding that one pair lowers the 5-fold cross-validated MSE of the MLR + IQR model (no interaction terms) on the IQR-controlled training rows (higher is better; a minus sign means the pair made it worse). Every pair is scored the same way, so the cells can be compared directly. The outlined cell is the selected pair.</p>
    {fittedTriples.length > 0 && <>
      <h3>Every three-way combination, compared with the same measure</h3>
      <div className="table-scroll"><table className="combination-matrix combination-list" aria-label="Reduction in cross-validated error for every three-way combination">
        <thead><tr><th scope="col">Three-way combination</th><th scope="col">Lower than additive</th></tr></thead>
        <tbody>{fittedTriples.map(row => { const v = pct(row)
          return <tr key={String(row.Interaction)}><th scope="row">{String(row.Interaction).split(' × ').map(f => SHORT[f] ?? f).join(' × ')}{chosen(row) ? ' (selected)' : ''}</th>
            <td className={chosen(row) ? 'selected' : ''} style={tint(v)} title={`cross-validated MSE ${num(row['CV MSE'])?.toFixed(3)}`}>{pctLabel(v)}</td></tr>})}</tbody>
      </table></div>
      <p className="section-caption">A three-way combination has three factors, so it cannot be a cell of a two-way grid; it is listed here instead, best first, scored exactly like the pairs (each added alone, with its lower-order parts). {triples.length - fittedTriples.length} more three-way combinations include Station / Stop and are not fitted. The colour scale is shared with the grid above.</p>
    </>}
  </>
}
