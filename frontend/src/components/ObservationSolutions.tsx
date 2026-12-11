import { useEffect, useState } from 'react'
import type { Cell, Experiment, Row } from '../types'
import { TARGET } from '../types'
import { api } from '../services/api'
import type { InteractionBreakdown as Breakdown } from '../services/api'
import { ConditionExplanation } from './ExplainDrawer'
import { InteractionBreakdown } from './InteractionBreakdown'
import { OutputComparison, TRADITIONAL, WITH_INTERACTIONS, WITH_IQR } from './ModelComparison'

const PREDICTORS = ['Passenger Volume', 'Vehicle Frequency', 'Station / Stop', 'Time of Day', 'Day of Week', 'Month of Year']
const num = (v: Cell | undefined) => typeof v === 'number' && Number.isFinite(v) ? v : null
const plain = (v: number) => v.toLocaleString(undefined, {maximumFractionDigits: 1})

/** View Details: how each of the three solutions worked on the selected observation. */
export function ObservationSolutions({s, row}: {s: Experiment; row: Row}) {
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
    return v === null ? null : <div><dt>{label}</dt><dd><strong>{v.toFixed(2)}</strong> min{actual !== null && <span>Off by <b>{Math.abs(actual - v).toFixed(2)} min</b></span>}</dd></div>
  }
  return <>
    {actual !== null && <p className="section-caption">These are the results for one observation. On a single row any model can be the closest by chance; the overall results use every observation.</p>}
    <section className="prediction-details">
      <h3>SOP 1: IQR control</h3>
      <p className="section-caption">Extreme values are capped in the training data and in this observation's inputs, so they cannot push the prediction far off.</p>
      {inputs && <details className="disclosure"><summary>Passenger Volume and Vehicle Frequency</summary><div className="disclosure-body"><dl className="research-facts">
        {Object.entries(inputs).map(([name, v]) => <div key={name}><dt>{name}</dt><dd>{v.capped != null
          ? <>{plain(v.value)} → <strong>capped at {plain(v.capped)}</strong></> : <>{plain(v.value)} <small>(not extreme, used as is)</small></>}</dd></div>)}
      </dl></div></details>}
      <dl className="prediction-boxes">
        {prediction('Traditional MLR (no IQR control)', row[TRADITIONAL])}
        {prediction('MLR + IQR (Solution 1)', row[WITH_IQR])}
      </dl>
    </section>
    <section className="prediction-details">
      <h3>SOP 2: interaction terms</h3>
      <p className="section-caption">Interaction terms (combined factors) are added to the Traditional MLR. Neither model has IQR control, so only the interaction terms differ. The prediction with both solutions is the Enhanced MLR above.</p>
      <dl className="prediction-boxes">
        {prediction('Traditional MLR (no IQR, no interaction terms)', row[TRADITIONAL])}
        {prediction('MLR + Interaction Terms (Solution 2, no IQR)', row[WITH_INTERACTIONS])}
      </dl>
      <InteractionBreakdown s={s} row={row}/>
    </section>
    <section className="prediction-details">
      <h3>SOP 3: station condition</h3>
      <p className="section-caption">The Traditional MLR gives only a number of minutes. The enhanced workflow scores that number together with the six factors, so the output is also a station condition.</p>
      <OutputComparison rows={[row]} label="Traditional output and enhanced output for this observation"/>
      <ConditionExplanation s={s} row={row} technical={false}/>
    </section>
  </>
}
