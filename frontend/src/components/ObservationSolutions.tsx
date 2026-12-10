import { useEffect, useState } from 'react'
import type { Cell, Experiment, Row } from '../types'
import { TARGET } from '../types'
import { api } from '../services/api'
import type { InteractionBreakdown as Breakdown } from '../services/api'
import { ConditionExplanation } from './ExplainDrawer'
import { InteractionBreakdown } from './InteractionBreakdown'

const PREDICTORS = ['Passenger Volume', 'Vehicle Frequency', 'Station / Stop', 'Time of Day', 'Day of Week', 'Month of Year']
const num = (v: Cell | undefined) => typeof v === 'number' && Number.isFinite(v) ? v : null
const plain = (v: number) => v.toLocaleString(undefined, {maximumFractionDigits: 1})

/** View Details: how each of the three solutions worked on the selected observation. */
export function ObservationSolutions({s, row, withoutIqr}: {s: Experiment; row: Row; withoutIqr?: Cell}) {
  const [inputs, setInputs] = useState<Breakdown['numeric'] | null>(null)
  const values = Object.fromEntries(PREDICTORS.map(p => [p, row[p]]))
  const key = JSON.stringify(values)
  useEffect(() => {
    let alive = true
    setInputs(null)
    api.interactions(s.id, values).then(r => {if (alive) setInputs(r.numeric)}).catch(() => {})
    return () => {alive = false}
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [s.id, key])
  const actual = num(row[TARGET])
  const prediction = (label: string, value: Cell | undefined) => {
    const v = num(value)
    return v === null ? null : <div><dt>{label}</dt><dd><strong>{v.toFixed(2)}</strong> min{actual !== null && <small> · off by {Math.abs(actual - v).toFixed(2)} min</small>}</dd></div>
  }
  return <>
    <section className="prediction-details">
      <h3>SOP 1: IQR control</h3>
      <p className="section-caption">Extreme values are capped in the training data and in this observation's inputs, so they cannot push the prediction far off.</p>
      <dl className="research-facts">
        {inputs && Object.entries(inputs).map(([name, v]) => <div key={name}><dt>{name}</dt><dd>{v.capped != null
          ? <>{plain(v.value)} → <strong>capped at {plain(v.capped)}</strong></> : <>{plain(v.value)} <small>(not extreme, used as is)</small></>}</dd></div>)}
        {prediction('Traditional MLR, without IQR control', withoutIqr)}
        {prediction('Traditional MLR, with IQR control', row['Baseline Predicted Waiting Time'])}
      </dl>
    </section>
    <section className="prediction-details">
      <h3>SOP 2: interaction terms</h3>
      <p className="section-caption">The Enhanced MLR adds combined factors that the Traditional MLR does not have.</p>
      <dl className="research-facts">
        {prediction('Traditional MLR, no interaction terms', row['Baseline Predicted Waiting Time'])}
        {prediction('Enhanced MLR, with interaction terms', row['Enhanced Predicted Waiting Time'])}
      </dl>
      <InteractionBreakdown s={s} row={row}/>
    </section>
    <section className="prediction-details">
      <h3>SOP 3: station condition</h3>
      <p className="section-caption">The predicted minutes and the six factors become one station condition.</p>
      <ConditionExplanation s={s} row={row} technical={false}/>
    </section>
  </>
}
