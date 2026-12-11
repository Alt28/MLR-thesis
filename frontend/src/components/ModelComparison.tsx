import { Check, Info } from 'lucide-react'
import type { Row } from '../types'
import { TARGET } from '../types'
import { Condition, station, when } from './PredictionTable'

// Arm A is the Traditional MLR. The stored "Baseline ..." columns are arm B (MLR + IQR, no interaction terms).
// Arm D is Solution 2 on its own: interaction terms added to the Traditional MLR, without IQR control.
export const TRADITIONAL = 'Traditional Predicted Waiting Time'
export const WITH_IQR = 'Baseline Predicted Waiting Time'
export const WITH_INTERACTIONS = 'Interaction Terms Only Predicted Waiting Time'
export const ENHANCED = 'Enhanced Predicted Waiting Time'

const num = (v: unknown) => typeof v === 'number' && Number.isFinite(v) ? v : null
const fixed = (v: unknown, digits = 2) => { const n = num(v); return n === null ? '—' : n.toFixed(digits) }

/** The selected observation: the recorded wait beside both predictions, with how far each one is off. */
export function WaitComparison({row}: {row: Row}) {
  const actual = num(row[TARGET])
  const cell = (label: string, value: unknown, tone = '') => {
    const v = num(value)
    return v === null ? null : <div className={tone}><dt>{label}</dt><dd><strong>{v.toFixed(2)}</strong> min{actual !== null && <small>off by {Math.abs(actual - v).toFixed(2)} min</small>}</dd></div>
  }
  return <dl className="wait-comparison" aria-label="Actual wait, Traditional MLR and Enhanced MLR">
    <div><dt>Actual wait</dt><dd>{actual !== null ? <><strong>{actual.toFixed(2)}</strong> min<small>recorded</small></> : <><strong>—</strong><small>not recorded in this file</small></>}</dd></div>
    {cell('Traditional MLR', row[TRADITIONAL])}
    {cell('Enhanced MLR', row[ENHANCED], 'enhanced')}
  </dl>
}

type Errors = {RMSE?: unknown} | null | undefined

/** Traditional (A) against Enhanced (C) over every scored observation, so one row is never the only basis. */
export function OverallAccuracy({traditional, enhanced, rows, what}: {traditional: Errors; enhanced: Errors; rows: number; what: string}) {
  const a = num(traditional?.RMSE), c = num(enhanced?.RMSE)
  if (a === null || c === null || a === 0) return null
  const pct = (a - c) / a * 100
  return <p className="overall-accuracy">{pct > 0 ? <Check size={16} aria-hidden="true"/> : <Info size={16} aria-hidden="true"/>}<span>
    <b>All {rows.toLocaleString()} {what}:</b> typical error (RMSE) Traditional {a.toFixed(3)} → Enhanced {c.toFixed(3)} min, <b>{Math.abs(pct).toFixed(1)}% {pct > 0 ? 'lower' : 'higher'}</b>.
    <small>A single observation can go either way; this line uses every one of them.</small></span></p>
}

/** SOP 3: the Traditional MLR stops at a number of minutes; the enhanced workflow also gives a station condition. */
export function OutputComparison({rows, label}: {rows: Row[]; label: string}) {
  const actual = rows.some(row => num(row[TARGET]) !== null)
  return <div className="table-scroll"><table className="sop-compare-table output-comparison" aria-label={label}>
    <thead><tr><th>Observation</th>{actual && <th>Actual wait</th>}<th className={actual ? 'trad' : undefined}>Traditional MLR output<small>number only</small></th><th className="enh">Enhanced MLR output<small>number + multi-factor threshold</small></th></tr></thead>
    <tbody>{rows.map((row, i) => <tr key={String(row['Record ID'] ?? i)}>
      <th scope="row">{station(row)}<small>{when(row)}</small></th>
      {actual && <td>{fixed(row[TARGET])} <small>min</small></td>}
      <td className={actual ? 'trad' : undefined}>{fixed(row[TRADITIONAL])}</td>
      <td className="enh"><div className="output-enhanced"><span>{fixed(row[ENHANCED])} <small>min</small></span><Condition label={row['Overall Station Classification']} score={row['Multi-Factor Station Score']}/></div></td>
    </tr>)}</tbody>
  </table></div>
}
