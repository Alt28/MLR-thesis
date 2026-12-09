import { Activity, BusFront, CalendarDays, Clock3, Gauge, MapPin, UsersRound } from 'lucide-react'
import type { Experiment, Row } from '../types'
import { CATEGORICAL, LABELS, PREDICTORS } from '../types'
import { columnHelp } from '../services/presentation'
import { format } from './Common'
import { stationLabel } from '../services/stationNames'

const DECISION = 'Requires Researcher Decision'
const INSUFFICIENT = 'Insufficient Variation for Classification'
const SEVERITIES = ['Normal', 'Minor', 'Moderate', 'Severe']
const FACTORS = [...PREDICTORS, 'Predicted Waiting Time']
const fixed = (value: unknown, digits = 2) => typeof value === 'number' && Number.isFinite(value)
  ? value.toLocaleString(undefined, {minimumFractionDigits: digits, maximumFractionDigits: digits}) : '—'
const severityScore = (value: unknown) => typeof value === 'number' && Number.isInteger(value) && value >= 0 && value <= 3 ? value : null

// Explain the saved classifier output; never fit thresholds or classify again in the browser.
function factorRule(s: Experiment, row: Row, factor: string, score: number | null) {
  if (CATEGORICAL.includes(factor)) {
    const category = String(row[factor])
    const evidence = s.evidence.find(e => e.Factor === factor && e.Category === category)
    if (!evidence) return {condition: DECISION, source: `“${category}” has no training evidence or configured mapping.`}
    const mean = evidence['Training Count'] ? `Training category mean = ${format(evidence['Mean Actual Wait'], 6)} minutes.` : 'No training observations for this configured category.'
    const quart = typeof evidence.Q1 === 'number' ? ` Training wait quartiles: Q1 = ${format(evidence.Q1, 2)}, Q2 = ${format(evidence.Q2, 2)}, Q3 = ${format(evidence.Q3, 2)} min.` : ''
    const source = `${mean}${quart} ${evidence['Mapping Source']}.`
    return {condition: score == null ? DECISION : `${category}: ${SEVERITIES[score]} / ${score}`, source}
  }
  if (factor === 'Predicted Waiting Time') {
    const [a, b, c] = s.config.wait_thresholds
    const ranges = [`≤ ${format(a)} minutes`, `> ${format(a)} to ≤ ${format(b)} minutes`, `> ${format(b)} to ≤ ${format(c)} minutes`, `> ${format(c)} minutes`]
    return {
      condition: score == null ? DECISION : ranges[score],
      source: Number(row['Enhanced Predicted Waiting Time']) < 0
        ? `Classification uses ${format(row['Waiting Time Used for Classification'])} minutes; the original negative prediction is retained for evaluation.`
        : 'Waiting-time severity · one of seven factors',
    }
  }
  const q = s.thresholds.find(t => t.Factor === factor)
  if (!q || !['Q1', 'Q2', 'Q3'].every(k => typeof q[k] === 'number')) {
    return {condition: DECISION, source: 'Training quartiles unavailable.'}
  }
  const quartiles = `Training Q1 = ${format(q.Q1, 6)} · Q2 (median) = ${format(q.Q2, 6)} · Q3 = ${format(q.Q3, 6)}`
  if (q.Status === INSUFFICIENT) return {condition: INSUFFICIENT, source: `${quartiles}. Constant/effectively constant values or collapsed quartiles; no severity assigned, even with a configured direction.`}
  const adjustedNote = typeof q['Adjusted MLR Coefficient'] === 'number'
    ? ` Adjusted coefficient = ${format(q['Adjusted MLR Coefficient'], 6)} (p = ${format(q['Adjusted Effect p-value'], 4)}); raw Pearson r = ${format(q['Training Pearson Correlation'], 6)}.`
    : ` Training Pearson r = ${format(q['Training Pearson Correlation'], 6)}.`
  if (String(q['Direction Source'] ?? '').startsWith('No detectable adjusted effect') && score === 0) {
    return {condition: 'No detectable effect → Normal / 0', source: `${quartiles}. ${q['Direction Source']}.${adjustedNote}`}
  }
  if (score == null || !['higher', 'lower'].includes(String(q.Direction))) {
    return {condition: DECISION, source: `${quartiles}. No configured direction or usable training relationship with Actual Waiting Time.`}
  }
  const bin = q.Direction === 'lower' ? 3 - score : score
  const ranges = [
    `Value ≤ ${format(q.Q1, 6)} (Q1)`,
    `${format(q.Q1, 6)} (Q1) < value ≤ ${format(q.Q2, 6)} (Q2)`,
    `${format(q.Q2, 6)} (Q2) < value ≤ ${format(q.Q3, 6)} (Q3)`,
    `Value > ${format(q.Q3, 6)} (Q3)`,
  ]
  return {condition: ranges[bin], source: `${quartiles}. ${q.Direction === 'lower' ? 'Lower' : 'Higher'} values → higher severity. ${q['Direction Source']}.${adjustedNote}`}
}

export function StationCondition({s, row, summaryOnly = false, expanded = false}: {s: Experiment; row: Row; summaryOnly?: boolean; expanded?: boolean}) {
  const score = typeof row['Multi-Factor Station Score'] === 'number' ? row['Multi-Factor Station Score'] : null
  const label = score == null ? DECISION : String(row['Overall Station Classification'])
  const band = score == null ? -1 : LABELS.indexOf(label)
  const scores = FACTORS.map(f => severityScore(row[`${f} Severity`]))
  const signals: {factor: string; score: number; value: Row[string]}[] = FACTORS.flatMap((factor, index) => {
    const severity = scores[index]
    return severity !== null && severity >= 2
      ? [{factor, score: severity, value: row[factor === 'Predicted Waiting Time' ? 'Enhanced Predicted Waiting Time' : factor]}]
      : []
  }).sort((a, b) => b.score - a.score).slice(0, 3)
  const bounds = [0, ...s.config.station_thresholds, 3]
  const waitBounds = s.config.wait_thresholds
  const waitRanges = [`≤ ${format(waitBounds[0])}`, `> ${format(waitBounds[0])} to ≤ ${format(waitBounds[1])}`, `> ${format(waitBounds[1])} to ≤ ${format(waitBounds[2])}`, `> ${format(waitBounds[2])}`]
  const unit = (factor: string) => factor === 'Predicted Waiting Time' ? 'minutes'
    : factor === 'Vehicle Frequency' ? s.config.vehicle_frequency_unit
    : factor === 'Passenger Volume' ? 'passengers' : ''

  if (summaryOnly) return <section className={`station-brief station-band-${band}`} aria-label="Station Condition">
    <h3 title={columnHelp['Overall Station Classification']}>Station Condition</h3>
    <div className="station-condition"><strong className={score == null ? 'unresolved-condition' : 'condition-label'}>{label}</strong></div>
    {signals.length > 0 && <div className="condition-signals">
      <div className="signals-heading"><strong>Higher-threshold factors</strong><span>Classification inputs, not proven causes</span></div>
      <ul>{signals.map(({factor, score: factorScore, value}) => {
        const Icon = factor === 'Passenger Volume' ? UsersRound
          : factor === 'Station / Stop' ? MapPin
          : ['Day of Week', 'Month of Year'].includes(factor) ? CalendarDays
          : factor === 'Vehicle Frequency' ? BusFront
          : factor === 'Time of Day' ? Clock3
          : factor === 'Predicted Waiting Time' ? Gauge
          : Activity
        return <li key={factor} className={`signal-sev-${factorScore}`}>
          <span className="signal-icon"><Icon size={16} aria-hidden="true"/></span>
          <span className="signal-copy"><strong>{factor === 'Predicted Waiting Time' ? 'Enhanced MLR predicted wait' : factor}</strong><small>{SEVERITIES[factorScore]} · {factor === 'Station / Stop' ? stationLabel(value) : format(value, factor === 'Passenger Volume' ? 0 : 2)}{unit(factor) ? ` ${unit(factor)}` : ''}</small></span>
        </li>
      })}</ul>
    </div>}
    <p className="sr-only" role="status">Observation {String(row['Record ID'])}: {label}.</p>
  </section>

  return <section className={`station-section station-band-${band}`} aria-label="Station Condition">
    <div className="station-heading"><h3>Station Condition</h3></div>
    <div className="station-summary">
      <div className="station-condition"><span>Overall Station Condition</span><strong className={score == null ? 'unresolved-condition' : 'condition-label'}>{label}</strong></div>
      <div className="station-score"><span title={columnHelp['Multi-Factor Station Score']}>Multi-Factor Score</span><strong title={score == null ? DECISION : String(score)}>{fixed(score)}</strong><small>out of 3.00</small></div>
    </div>
    <p className="station-context">Based on the Enhanced MLR predicted wait and six transportation factors for this observation.</p>
    <p className="sr-only" role="status">Observation {String(row['Record ID'])}: {label}. Multi-factor score {fixed(score)}.</p>
    {score == null && <p className="decision-note">View Threshold Details for the unresolved factors. Constant variables require suitable varied observations; changing a direction cannot create variation. Undefined rules or units can be reviewed in Model settings.</p>}
    <details className="disclosure classification-details" open={expanded || undefined}>
      <summary>View Threshold Details</summary>
      <div className="disclosure-body">
        <p className="section-caption station-observation">Observation <strong>{String(row['Record ID'])}</strong> · Enhanced prediction + six transportation factors</p>
        {score == null && <p className="decision-note">{DECISION}: {String(row['Missing Classification Definitions'])}.</p>}
        <p className="threshold-source">All quartiles, category means, and inferred directions use IQR-controlled training data only. {(s.config.category_scoring ?? 'automatic') === 'automatic' ? 'Station and calendar categories are scored automatically: the category’s mean training wait is placed in the training wait quartiles (≤ Q1 = 0, Q1–Q2 = 1, Q2–Q3 = 2, > Q3 = 3); approved manual mappings take precedence.' : 'Category mappings are applied only after documented approval; category means never generate severity scores.'} A correlation direction describes this training sample; it is not a significance or causality claim.</p>
        <div className="table-scroll threshold-scroll" tabIndex={0} aria-label="Seven-factor threshold breakdown; scroll horizontally for all columns">
          <table aria-label="Classification factors">
            <thead><tr><th>Factor</th><th>Value</th><th>Condition</th><th>Severity Score</th></tr></thead>
            <tbody>{FACTORS.map((factor, i) => {
              const severity = scores[i]
              const rule = factorRule(s, row, factor, severity)
              return <tr key={factor}>
                <th scope="row"><small className="factor-index">S{i + 1}</small>{factor === 'Predicted Waiting Time' ? 'Enhanced MLR Predicted Waiting Time' : factor}</th>
                <td className="factor-value">{factor === 'Station / Stop' ? stationLabel(row[factor]) : format(row[factor === 'Predicted Waiting Time' ? 'Enhanced Predicted Waiting Time' : factor], 6)}{unit(factor) && <small>{unit(factor)}</small>}</td>
                <td className="factor-rule"><span>{rule.condition}</span><small>{rule.source}</small></td>
                <td><span className={`severity-label severity-${severity ?? 'pending'}`}>{severity == null ? String(row[`${factor} Classification Status`] || DECISION) : SEVERITIES[severity]}</span><strong className="factor-score">{severity ?? '—'}</strong></td>
              </tr>
            })}</tbody>
            <tfoot><tr><th colSpan={2} scope="row">Multi-Factor Score<strong className="breakdown-score" title={score == null ? DECISION : String(score)}>{score == null ? '—' : fixed(score, 6)}<small> / 3</small></strong></th><td colSpan={2}><span>Final Station Condition</span><strong>{label}</strong></td></tr></tfoot>
          </table>
        </div>
        <div className="score-calculation"><p>Multi-Factor Station Score = (S1 + S2 + S3 + S4 + S5 + S6 + S7) / 7</p><strong>{score == null ? 'All seven severity scores and required definitions must be available.' : `(${scores.join(' + ')}) / 7 = ${fixed(score, 6)}`}</strong><small>Every factor has weight 1/7. The final condition uses the unrounded score.</small></div>
        <ul className="station-bands" aria-label="Final station classification bands">{LABELS.map((name, i) => <li key={name} className={band === i ? 'current-band' : ''} aria-current={band === i ? 'true' : undefined}><span>{fixed(bounds[i])} to {i === 3 ? '' : '<'}{fixed(bounds[i + 1])}</span><strong>{name}</strong>{band === i && <small>Selected condition</small>}</li>)}</ul>
        <div className="waiting-bands"><h4>Predicted waiting-time severity</h4><ul>{SEVERITIES.map((name, i) => <li key={name}><span>{waitRanges[i]} minutes</span><strong>{name} / {i}</strong></li>)}</ul></div>
      </div>
    </details>
  </section>
}
