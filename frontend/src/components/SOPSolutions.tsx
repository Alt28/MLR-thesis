import { useEffect, useRef, useState, type ReactNode } from 'react'
import { ArrowRight, Check } from 'lucide-react'
import type { Experiment, Row } from '../types'
import { LABELS } from '../types'
import { api } from '../services/api'
import { Modal, format } from './Common'
import { DataTable } from './DataTable'
import { StationCondition } from './StationCondition'
import { CorrelationEvidence } from './CorrelationEvidence'

export const titles = ['SOP 1: irregular observations (IQR control)', 'SOP 2: combined effects (interaction terms)', 'SOP 3: station condition (classification)']
const num = (v: unknown) => typeof v === 'number' && Number.isFinite(v) ? v : null
export const pText = (p: unknown) => { const v = num(p); return v === null ? '—' : v < 0.001 ? 'p < 0.001' : `p = ${v.toFixed(3)}` }

export type Line = {label: string; unit?: string; trad: unknown; enh: unknown; better?: 'lower' | 'higher'; digits?: number; percent?: boolean}

/** Two-column Traditional vs Enhanced table with a change column. */
export function Compare({left, right, lines, change = true}: {left: string; right: string; lines: Line[]; change?: boolean}) {
  const cell = (v: unknown, digits = 3) => typeof v === 'string' ? v : num(v) === null ? '—' : (num(v) as number).toFixed(digits)
  return <div className="table-scroll"><table className="sop-compare-table">
    <thead><tr><th>Measure</th><th>{left}</th><th className="enh">{right}</th>{change && <th>Change</th>}</tr></thead>
    <tbody>{lines.map(line => {
      const a = num(line.trad), b = num(line.enh)
      let delta: ReactNode = '—'
      if (a !== null && b !== null && line.better) {
        const d = b - a
        const good = line.better === 'lower' ? d < 0 : d > 0
        const text = line.percent || line.label.startsWith('R²') || line.label.includes('kappa')
          ? `${d >= 0 ? '+' : '−'}${Math.abs(d).toFixed(line.percent ? 1 : 3)}${line.percent ? ' pts' : ''}`
          : `${d >= 0 ? '+' : '−'}${Math.abs(d / a * 100).toFixed(1)}%`
        delta = Math.abs(d) < 1e-9 ? <span className="same">No change</span>
          : <span className={good ? 'better' : 'worse'}>{good && <Check size={13} aria-hidden="true"/>}{text}</span>
      }
      return <tr key={line.label}><th scope="row">{line.label}{line.unit && <small>{line.unit}</small>}</th>
        <td>{cell(line.trad, line.digits)}</td><td className="enh">{cell(line.enh, line.digits)}</td>{change && <td className="change">{delta}</td>}</tr>
    })}</tbody>
  </table></div>
}

export const errorLines = (a?: Record<string, unknown> | null, b?: Record<string, unknown> | null): Line[] => [
  {label: 'MSE', unit: 'squared minutes', trad: a?.MSE, enh: b?.MSE, better: 'lower'},
  {label: 'RMSE', unit: 'minutes', trad: a?.RMSE, enh: b?.RMSE, better: 'lower'},
]

export function SOPSolutions({s, busy}: {s: Experiment | null; busy: boolean; onReview?: () => void}) {
  const [open, setOpen] = useState<number | null>(null)
  const [row, setRow] = useState<Row | null>(null)
  const [error, setError] = useState('')
  const [tables, setTables] = useState<Record<string, Row[]>>({})
  const breakdown = useRef<HTMLDivElement>(null)
  const complete = s?.status === 'complete' && !s.classification_stale
  const terms = s ? [...s.config.pairwise_interactions, ...s.config.higher_order_interactions] : []
  const arm = (a: string) => s?.study_metrics?.find(r => r.Arm === a)

  // The comparison numbers come from the saved run; nothing is recomputed in the browser.
  useEffect(() => {
    let active = true
    setTables({})
    if (!complete || !s) return
    const names = ['heldout_significance', 'cv_summary', 'cv_significance', 'classification_comparison', 'interaction_screening', 'condition_counts']
    Promise.all(names.map(name => api.table(s.id, name, '', 0, 100).then(t => [name, t.rows] as const).catch(() => [name, []] as const)))
      .then(pairs => {if (active) setTables(Object.fromEntries(pairs))})
    return () => {active = false}
  }, [complete, s?.id, s?.revision])

  useEffect(() => {
    let active = true
    setRow(null); setError('')
    if (open === 2 && complete && s) api.table(s.id, 'predictions', '', 0, 1)
      .then(data => {if (active) setRow(data.rows[0] ?? null)})
      .catch(e => {if (active) setError(e.message)})
    return () => {active = false}
  }, [open, complete, s?.id, s?.revision])

  const explain = (picked: Row) => {
    setRow(picked)
    requestAnimationFrame(() => breakdown.current?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'}))
  }
  const sig = (comparison: string) => (tables.heldout_significance ?? []).find(r => r.Comparison === comparison && r.Test === 'Wilcoxon signed-rank')
  const cvMse = (tables.cv_summary ?? []).find(r => r.Metric === 'MSE')
  const cvSig = (tables.cv_significance ?? [])[0]
  const cls = (measure: string) => (tables.classification_comparison ?? []).find(r => r.Measure === measure)
  const screen = tables.interaction_screening ?? []
  const fitted = screen.filter(r => r.Order !== 'none' && num(r['CV MSE']) !== null).length
  const rmse = (a?: Row, b?: Row) => {
    const x = num(a?.RMSE), y = num(b?.RMSE)
    return x !== null && y !== null ? {diff: x - y, pct: (x - y) / x * 100} : null
  }
  const A = arm('A'), B = arm('B'), C = arm('C')
  const ab = rmse(A, B), bc = rmse(B, C)
  const exact = cls('Exact agreement (%)')
  const counts = tables.condition_counts ?? []
  const agreementLines: Line[] = [
    {label: 'Same condition as the actual wait', unit: '% of test observations', trad: cls('Exact agreement (%)')?.['Traditional MLR'], enh: exact?.['Enhanced MLR'], better: 'higher', digits: 1, percent: true},
    {label: 'Within one level', unit: '% of test observations', trad: cls('Agreement within one condition level (%)')?.['Traditional MLR'], enh: cls('Agreement within one condition level (%)')?.['Enhanced MLR'], better: 'higher', digits: 1, percent: true},
    {label: "Cohen's kappa", unit: 'agreement beyond chance', trad: cls("Cohen's kappa")?.['Traditional MLR'], enh: cls("Cohen's kappa")?.['Enhanced MLR'], better: 'higher'},
  ]

  return <section className="sop-solutions" aria-labelledby="sop-title">
    <div className="sop-heading"><span className="eyebrow">STATEMENT OF THE PROBLEM</span><h2 id="sop-title">Traditional vs Enhanced, by problem</h2>
      <p>Each panel compares the Traditional MLR with the enhanced workflow on the same {s ? s.test.toLocaleString() : ''} held-out test observations. Open the details only if you need the evidence tables.</p></div>
    {!complete ? <div className="panel sop-pending"><p>Train the models to see the Traditional vs Enhanced comparison for each problem.</p></div> : <div className="sop-compare-list">

      <article className="panel sop-compare">
        <div className="sop-compare-head"><span className="sop-number">1</span><div><h3>{titles[0]}</h3>
          <p><strong>Problem:</strong> extreme values pull the OLS line. <strong>Enhancement:</strong> values outside the IQR fences (learned from training data) are capped at the fence; nothing is deleted.</p></div></div>
        <Compare left="Traditional MLR · without IQR control" right="Traditional MLR · with IQR control" lines={errorLines(A, B)}/>
        <p className="sop-facts">{s!.flagged.toLocaleString()} training observations capped · 0 removed · both use Traditional MLR · same test observations</p>
        {ab && <p className="sop-verdict"><Check size={16} aria-hidden="true"/>IQR control lowered the RMSE by <b>{ab.diff.toFixed(3)} min ({ab.pct.toFixed(1)}%)</b> · Wilcoxon {pText(sig('A vs B')?.['p-value'])}</p>}
        <button className="text-button sop-more" disabled={busy} onClick={() => setOpen(0)}>View SOP 1 evidence<ArrowRight size={15}/></button>
      </article>

      <article className="panel sop-compare">
        <div className="sop-compare-head"><span className="sop-number">2</span><div><h3>{titles[1]}</h3>
          <p><strong>Problem:</strong> additive MLR cannot show that one factor's effect depends on another. <strong>Enhancement:</strong> {s!.config.interaction_selection === 'manual' ? 'the researcher-selected interaction terms are added' : `every pairwise and three-way combination was tested on the training data (${fitted} fitted); the best of each was added`}: {terms.map(t => t.join(' × ')).join('; ')}.</p></div></div>
        <Compare left="Traditional MLR · with IQR control" right="Enhanced MLR · with IQR control" lines={[...errorLines(B, C),
          {label: 'Cross-validation MSE', unit: '50 folds, training data', trad: cvMse?.['Baseline Mean'], enh: cvMse?.['Enhanced Mean'], better: 'lower'}]}/>
        <p className="sop-facts">Same IQR-controlled training data and same test observations · only the interaction terms differ</p>
        {bc && <p className="sop-verdict"><Check size={16} aria-hidden="true"/>The interaction terms lowered the RMSE by <b>{bc.diff.toFixed(3)} min ({bc.pct.toFixed(1)}%)</b> · Wilcoxon {pText(sig('B vs C')?.['p-value'])} · better in {format(cvMse?.['Folds Where Enhanced Is Better (%)'], 0)}% of folds ({pText(cvSig?.['p-value'])})</p>}
        <button className="text-button sop-more" disabled={busy} onClick={() => setOpen(1)}>View SOP 2 evidence<ArrowRight size={15}/></button>
      </article>

      <article className="panel sop-compare">
        <div className="sop-compare-head"><span className="sop-number">3</span><div><h3>{titles[2]}</h3>
          <p><strong>Problem:</strong> a prediction in minutes does not tell staff whether the station is normal or delayed. <strong>Enhancement:</strong> seven factors are scored 0–3 and averaged into Normal, Minor, Moderate or Severe.</p></div></div>
        <Compare left="Condition from Traditional MLR prediction" right="Condition from Enhanced MLR prediction" change={false} lines={counts.length
          ? counts.map(r => ({label: String(r.Condition), unit: 'test observations', trad: (num(r['Traditional MLR']) ?? 0).toLocaleString(), enh: (num(r['Enhanced MLR']) ?? 0).toLocaleString()}))
          : LABELS.map(label => ({label, unit: 'test observations', trad: '—', enh: (s!.distribution[label] || 0).toLocaleString()}))}/>
        <p className="sop-facts">Same seven-factor rules and same {s!.test.toLocaleString()} test observations · only the predicted wait differs</p>
        {num(exact?.['Enhanced MLR']) !== null && <p className="sop-verdict"><Check size={16} aria-hidden="true"/><span>Every test observation gets a station condition. With the Enhanced prediction, <b>{(num(exact?.['Enhanced MLR']) as number).toFixed(1)}%</b> match the condition from the actual wait (Traditional: {(num(exact?.['Traditional MLR']) ?? 0).toFixed(1)}%). Cohen's kappa and the other checks are in the evidence.</span></p>}
        <button className="text-button sop-more" disabled={busy} onClick={() => setOpen(2)}>View SOP 3 evidence<ArrowRight size={15}/></button>
      </article>
    </div>}

    {open !== null && s && <Modal title={titles[open]} close={() => setOpen(null)} className="wide-modal sop-evidence"><div className="modal-body">
      {open === 0 && <>
        <p>Fences are learned from the training data only: lower = Q1 − {s.config.iqr_multiplier} × IQR, upper = Q3 + {s.config.iqr_multiplier} × IQR, with IQR = Q3 − Q1. Values outside are capped at the nearest fence, and the same fences are applied to Passenger Volume and Vehicle Frequency of new observations. Actual test waits are never changed.</p>
        <h3>IQR fences</h3>
        <DataTable s={s} name="bounds"/>
        <h3>Capped values (before → after)</h3>
        <DataTable s={s} name="capped"/>
        <details className="disclosure"><summary>Actual waiting time vs predictions without (A) and with (B) IQR control</summary><div className="disclosure-body">
          <DataTable s={s} name="study_predictions" columns={['Record ID', 'Actual Waiting Time', 'A Predicted Wait', 'B Predicted Wait', 'A Error (actual - predicted)', 'B Error (actual - predicted)']}/></div></details>
      </>}
      {open === 1 && <>
        <h3>Selected interaction terms</h3>
        {terms.length ? <ul className="sop-terms">{terms.map(term => <li key={term.join('|')}>{term.join(' × ')}</li>)}</ul> : <p>No interactions selected.</p>}
        <p className="section-caption">All six predictors stay as main effects. The lower-order parts of a selected three-way term are added automatically (hierarchy principle), and numerical factors are centered at their training means.</p>
        <CorrelationEvidence s={s}/>
        {s.config.interaction_selection !== 'manual' && <><h3>All combinations tested</h3>
          <p className="section-caption">Each candidate was added alone to the Traditional model and scored by 5-fold cross-validated MSE on the IQR-controlled training rows (lower is better). Combinations with Station / Stop are listed but not fitted because of its hundreds of categories.</p>
          <DataTable s={s} name="interaction_screening"/></>}
        <details className="disclosure"><summary>Fitted coefficients of both models</summary><div className="disclosure-body"><DataTable s={s} name="coefficients"/></div></details>
      </>}
      {open === 2 && <>
        <h3>Agreement with the condition from the actual wait</h3>
        <p className="section-caption">The same seven-factor rules are applied with the actual waiting time in place of the prediction; each prediction's condition is compared with that condition on the same {s.test.toLocaleString()} test observations.</p>
        <Compare left="Condition from Traditional MLR prediction" right="Condition from Enhanced MLR prediction" lines={agreementLines}/>
        <h3>How the condition is scored</h3>
        <p>Score =(six predictor severities + predicted-wait severity) ÷ 7, from 0 (normal) to 3 (severe). Condition boundaries: {s.config.station_thresholds.join(', ')}. Predicted-wait bands: {s.config.wait_thresholds.join(', ')} minutes.</p>
        <p>Select an observation to see its seven scores and the rule used for each.</p>
        <DataTable s={s} name="classification" columns={['Record ID', 'Baseline Predicted Waiting Time', 'Enhanced Predicted Waiting Time', 'Overall Station Classification', 'Multi-Factor Station Score']} onRow={explain} actionLabel="Explain scores"/>
        {error && <p className="inline-error" role="alert">{error}</p>}
        <div ref={breakdown} className="sop-breakdown">{row && <><p className="observation-label">Observation <strong>{String(row['Record ID'])}</strong></p><StationCondition s={s} row={row} expanded/></>}</div>
        <details className="disclosure"><summary>Training thresholds and category evidence</summary><div className="disclosure-body"><DataTable s={s} name="thresholds"/><DataTable s={s} name="evidence"/></div></details>
      </>}
    </div></Modal>}
  </section>
}
