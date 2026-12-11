import type { Experiment, Row } from '../types'
import { CATEGORICAL } from '../types'
import { station } from './PredictionTable'
import { NO_ARM_D, interactionOnlyTerms } from './SOPSolutions'

/** The combined factors used for one station (Solution 2, no IQR), with the category that applies to it. */
export function InteractionBreakdown({s, row}: {s: Experiment; row: Row}) {
  const terms = interactionOnlyTerms(s)
  const name = (factor: string) => CATEGORICAL.includes(factor) && row[factor] ? `${factor} (${row[factor]})` : factor
  return <div className="interaction-breakdown">
    <h4>Interaction terms used for {station(row)}</h4>
    {terms.length ? <ul className="sop-terms">{terms.map(term => <li key={term.join('|')}>{term.map(name).join(' × ')}</li>)}</ul>
      : <p className="decision-note">{NO_ARM_D}</p>}
  </div>
}
