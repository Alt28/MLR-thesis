import { useEffect, useState } from 'react'
import type { Experiment, Row } from '../types'
import { api } from '../services/api'
import type { InteractionBreakdown as Breakdown, InteractionTerm } from '../services/api'

const PREDICTORS = ['Passenger Volume', 'Vehicle Frequency', 'Station / Stop', 'Time of Day', 'Day of Week', 'Month of Year']
const SHORT: Record<string, string> = {'Passenger Volume': 'PV', 'Vehicle Frequency': 'VF'}

const signed = (v: number, digits = 2) => Math.abs(v) < 0.5 * 10 ** -digits ? (0).toFixed(digits) : `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(digits)}`
const number = (v: number, digits = 2) => (v < 0 ? '−' : '') + Math.abs(v).toFixed(digits)
const coefficient = (v: number) => (v < 0 ? '−' : '') + Math.abs(v).toPrecision(3)

/** "(−57.06) × (−0.36) × 1" — the centered numbers and the category indicator that multiply into the term's value. */
function factors(t: InteractionTerm, b: Breakdown) {
  return t.factors.map(f => b.numeric[f] ? `(${number(b.numeric[f].centered)})` : '1').join(' × ')
}

function label(t: InteractionTerm) {
  return t.factors.map(f => SHORT[f] ?? f).join(' × ')
}

/** The Enhanced MLR's combination terms applied to this observation: value, coefficient and minutes added. */
export function InteractionBreakdown({s, row}: {s: Experiment; row: Row}) {
  const [data, setData] = useState<Breakdown | null>(null)
  const [error, setError] = useState('')
  const values = Object.fromEntries(PREDICTORS.map(p => [p, row[p]]))
  const key = JSON.stringify(values)
  useEffect(() => {
    let alive = true
    setData(null); setError('')
    if (PREDICTORS.some(p => values[p] == null || values[p] === '')) { setError('This row does not include all six predictors.'); return }
    api.interactions(s.id, values).then(r => { if (alive) setData(r) }).catch(e => { if (alive) setError(e instanceof Error ? e.message : 'Could not load the interaction terms.') })
    return () => { alive = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [s.id, key])
  const terms = data ? [...data.terms].sort((a, b) => Number(a.added_for_hierarchy) - Number(b.added_for_hierarchy)) : []
  return <details className="disclosure interaction-breakdown" open>
    <summary>Interaction terms used for this prediction</summary>
    <div className="disclosure-body">
      {error && <p className="decision-note">{error}</p>}
      {!data && !error && <p className="muted">Loading the interaction terms…</p>}
      {data && <>
        <p className="section-caption">The Enhanced MLR adds these combination terms to the six predictors. Passenger Volume and Vehicle Frequency are first centered at their training means, so a centered value of 0 means an average hour. Each term's value is multiplied by its coefficient from the training data; the result is the minutes that term adds to this prediction.</p>
        <dl className="research-facts interaction-inputs">
          {Object.entries(data.numeric).map(([name, v]) => <div key={name}><dt>{name}</dt><dd>
            {number(v.value, v.value % 1 ? 2 : 0)}{v.capped != null && <> → capped to {number(v.capped)}</>}
            <small> − training mean {number(v.center)} = <strong>{number(v.centered)}</strong></small>
          </dd></div>)}
          {Object.entries(terms.find(t => Object.keys(t.category).length)?.category ?? {}).map(([name, value]) => <div key={name}><dt>{name}</dt><dd>{value}</dd></div>)}
        </dl>
        <div className="table-scroll"><table className="interaction-table" aria-label="Interaction terms used for this prediction">
          <thead><tr><th>Combination</th><th>Applies as</th><th>Value for this observation</th><th>Coefficient</th><th>Minutes added</th></tr></thead>
          <tbody>{terms.map(t => {
            const ref = Object.entries(t.reference)
            return <tr key={t.term} className={t.added_for_hierarchy ? 'hierarchy-row' : ''}>
              <th scope="row">{label(t)}<small>{t.added_for_hierarchy ? 'Lower-order part (hierarchy principle)' : t.order === 'pairwise' ? 'Selected pairwise term' : 'Selected three-way term'}</small></th>
              <td>{Object.values(t.category).join(', ') || '—'}</td>
              <td>{ref.length ? <span className="muted">{ref.map(([f, c]) => `${c} is the reference ${f.toLowerCase()}`).join('; ')}, so this term is 0</span>
                : <>{factors(t, data)} = <strong>{number(t.value)}</strong></>}</td>
              <td>{t.coefficient == null ? '—' : coefficient(t.coefficient)}</td>
              <td className="interaction-effect">{signed(t.contribution, 3)}</td>
            </tr>
          })}</tbody>
          <tfoot><tr><th scope="row" colSpan={4}>Total from the combination terms</th><td className="interaction-effect">{signed(data.total, 3)} min</td></tr></tfoot>
        </table></div>
        <p className="section-caption">Enhanced MLR prediction: <strong>{number(data.enhanced)} min</strong>{data.traditional != null && <> · Traditional MLR: {number(data.traditional)} min</>}. The two models also estimate their own main effects from the same training data, so the gap between them is not only the total above. The same terms and coefficients are used for every observation, in training and in prediction; only the values change.</p>
      </>}
    </div>
  </details>
}
