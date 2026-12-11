import { useMemo, useRef, useState, type ReactNode } from 'react'
import { ArrowRight, Check, Info } from 'lucide-react'
import type { Cell, Experiment, PredictionSOPSummary, Row } from '../types'
import { LABELS } from '../types'
import { Modal } from './Common'
import { DataTable } from './DataTable'
import { CorrelationEvidence } from './CorrelationEvidence'
import { ENHANCED as ENH, OutputComparison, TRADITIONAL as TRAD, WITH_INTERACTIONS as ONLY, WITH_IQR as IQR } from './ModelComparison'
import { Compare, NO_ARM_D, TermList, errorLines, interactionOnlyTerms, pText, titles } from './SOPSolutions'
import { StationCondition } from './StationCondition'
import { stationLabel } from '../services/stationNames'

const fix = (v: number | null | undefined, d = 2) => typeof v === 'number' && Number.isFinite(v) ? v.toFixed(d) : '—'
const fence = (v: number) => Number.isInteger(v) ? v.toLocaleString() : v.toFixed(1)
const numeric = (v: Cell) => typeof v === 'number' && Number.isFinite(v) ? v : null
const text = (v: Cell) => v == null ? '' : String(v)
const shortId = (v: Cell) => { const id = text(v); return id.length > 18 ? `${id.slice(0, 16)}…` : id }
const LIMIT = 50

function Plain({heads, rows, label}: {heads: string[]; rows: ReactNode[][]; label: string}) {
  return <div className="table-scroll"><table className="prediction-evidence-table" aria-label={label}>
    <thead><tr>{heads.map(h => <th key={h}>{h}</th>)}</tr></thead>
    <tbody>{rows.map((r, i) => <tr key={i}>{r.map((c, k) => <td key={k}>{c}</td>)}</tr>)}</tbody>
  </table></div>
}

/** Traditional vs Enhanced, by problem, for new observations. Accuracy is shown only when the file records every actual wait. */
export function PredictionSOP({s, summary, rows: records}: {s: Experiment; summary: PredictionSOPSummary; rows: Row[]}) {
  const {sop1, sop2, sop3, rows} = summary
  const waits = summary.sop1_waits
  const [open, setOpen] = useState<number | null>(null)
  const [picked, setPicked] = useState<Row | null>(null)
  const breakdown = useRef<HTMLDivElement>(null)
  const outside = sop1.reduce((n, p) => n + p.above + p.below, 0)
  const terms = [...s.config.pairwise_interactions, ...s.config.higher_order_interactions]
  // SOP 2 tests the interaction terms without IQR control, so its terms were chosen on the original training data.
  const onlyTerms = interactionOnlyTerms(s)
  const enhCounts = sop3.enhanced_counts
  const shown = LABELS.filter(label => enhCounts[label])
  // SOP 3 examples: the first observation of each condition in this file.
  const examples = shown.map(label => records.find(row => row['Overall Station Classification'] === label)).filter((row): row is Row => !!row)

  // Evidence is built from this file's rows and the saved training run; nothing is refitted in the browser.
  const capped = useMemo(() => records.flatMap(row => {
    const changes = sop1.flatMap(p => {
      const v = numeric(row[p.predictor])
      return v === null || (v <= p.upper && v >= p.lower) ? [] : [`${p.predictor}: ${v.toLocaleString()} → ${fence(Math.min(Math.max(v, p.lower), p.upper))}`]
    })
    return changes.length ? [[shortId(row['Record ID']), stationLabel(row['Station / Stop']), <>{changes.map(c => <div key={c}>{c}</div>)}</>,
      fix(numeric(row[TRAD])), fix(numeric(row[IQR]))]] : []
  }), [records, sop1])
  const differences = useMemo(() => records.map(row => ({row, t: numeric(row[TRAD]), e: numeric(row[ONLY])}))
    .filter(x => x.t !== null && x.e !== null)
    .sort((a, b) => Math.abs((b.e as number) - (b.t as number)) - Math.abs((a.e as number) - (a.t as number))), [records])
  const explain = (row: Row) => {
    setPicked(row)
    requestAnimationFrame(() => breakdown.current?.scrollIntoView({behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start'}))
  }
  const where = (row: Row) => [stationLabel(row['Station / Stop']), text(row['Day of Week']), text(row['Time of Day'])].filter(Boolean).join(' · ')

  const ev = summary.evaluation && Object.keys(summary.evaluation.arms).length ? summary.evaluation : null
  const n = ev ? ev.rows : rows
  const gain = (a?: {RMSE: number | null} | null, b?: {RMSE: number | null} | null) =>
    a?.RMSE != null && b?.RMSE != null ? {diff: a.RMSE - b.RMSE, pct: (a.RMSE - b.RMSE) / a.RMSE * 100} : null
  const verdict = (g: {diff: number; pct: number} | null, what: string, test?: Record<string, number | null>) => g && <p className="sop-verdict">
    {g.diff > 0 ? <Check size={16} aria-hidden="true"/> : <Info size={16} aria-hidden="true"/>}<span>{what} {g.diff > 0 ? 'lowered' : 'did not lower'} the RMSE on these observations
    {g.diff > 0 ? <> by <b>{g.diff.toFixed(3)} min ({g.pct.toFixed(1)}%)</b></> : <> (change {(-g.diff).toFixed(3)} min)</>} · Wilcoxon {pText(test?.['Wilcoxon signed-rank'])}{(test?.['Wilcoxon signed-rank'] ?? 0) >= 0.05 ? ' (not significant at 0.05 for this many rows)' : ''}</span></p>
  const overall = gain(ev?.arms.A, ev?.arms.C)
  const agreement = (key: 'exact' | 'within_one' | 'kappa') => ({trad: ev?.classification.traditional?.[key], enh: ev?.classification.enhanced?.[key]})
  const sameRows = ev ? `same ${n.toLocaleString()} observations, scored against their recorded waits` : `same ${n.toLocaleString()} observations`

  return <section className="sop-solutions prediction-sop" aria-labelledby="prediction-sop-title">
    <div className="sop-heading"><span className="eyebrow">STATEMENT OF THE PROBLEM</span><h2 id="prediction-sop-title">Traditional vs Enhanced, by problem</h2>
      {ev ? <p>This file records the actual waiting time, so there is a basis for checking. The Traditional MLR has no IQR control, no interaction terms and no station condition; each panel adds one solution and <b>tests</b> it on the same {n.toLocaleString()} new observations. The actual waits were not used by either model.{ev.excluded_training_rows ? ` ${ev.excluded_training_rows.toLocaleString()} rows that were used to train this run were left out of the scores.` : ''}</p>
        : <p>These {rows.toLocaleString()} new observations have no recorded waits, so each panel compares the two models' <b>predictions</b> for the same rows. To test accuracy, upload a file with Actual Waiting Time filled in on every row.</p>}</div>
    <div className="sop-compare-list">

      <article className="panel sop-compare">
        <div className="sop-compare-head"><span className="sop-number">1</span><div><h3>{titles[0]}</h3>
          <p><strong>Problem:</strong> an extreme input can push a prediction far off. <strong>Enhancement:</strong> Passenger Volume and Vehicle Frequency outside the training IQR fences are capped at the fence before predicting.</p></div></div>
        {ev ? <Compare left="Traditional MLR · no IQR control" right="MLR + IQR · Solution 1" lines={errorLines(ev.arms.A, ev.arms.B)}/>
        : <Compare left="Traditional MLR · no IQR control" right="MLR + IQR · Solution 1" change={false} lines={[
          ...(waits ? [
            {label: 'Average predicted wait', unit: `minutes · all ${rows.toLocaleString()} observations`, trad: fix(waits.without_mean), enh: fix(waits.with_mean)},
            ...(waits.capped_rows ? [{label: 'Average predicted wait, extreme rows', unit: `minutes · the ${waits.capped_rows.toLocaleString()} observations with an extreme input`, trad: fix(waits.without_capped_mean), enh: fix(waits.with_capped_mean)}] : []),
          ] : []),
          {label: 'Extreme input values', unit: 'outside the training IQR fences', trad: `${outside.toLocaleString()} used as entered`, enh: `${outside.toLocaleString()} capped at the fence`},
        ]}/>}
        <p className="sop-facts">Both columns use the six predictors only, so only the IQR control differs · {sameRows} · Traditional: fitted on the original training data, inputs used as entered · MLR + IQR: fitted on the IQR-controlled data, inputs capped</p>
        {ev && verdict(gain(ev.arms.A, ev.arms.B), 'IQR control', ev.tests['A vs B'])}
        <p className="sop-verdict">{outside ? <Check size={16} aria-hidden="true"/> : <Info size={16} aria-hidden="true"/>}<span>{outside
          ? <><b>{outside.toLocaleString()}</b> input value{outside === 1 ? '' : 's'}{waits?.capped_rows ? ` in ${waits.capped_rows.toLocaleString()} observation${waits.capped_rows === 1 ? '' : 's'}` : ''} {outside === 1 ? 'was' : 'were'} outside the training fences and capped{waits ? <>. Across all {rows.toLocaleString()} observations, the two predictions differ by <b>{fix(waits.mean_abs_change)} min</b> on average (up to {fix(waits.max_abs_change)} min)</> : ''}.</>
          : <>All inputs are inside the training fences, so no value needed capping{waits ? <>; the predicted wait still differs by {fix(waits.mean_abs_change)} min on average because the MLR + IQR model was fitted on IQR-controlled training data</> : ''}.</>}</span></p>
        <button className="text-button sop-more" onClick={() => setOpen(0)}>View SOP 1 evidence<ArrowRight size={15}/></button>
      </article>

      <article className="panel sop-compare">
        <div className="sop-compare-head"><span className="sop-number">2</span><div><h3>{titles[1]}</h3>
          <p><strong>Problem:</strong> additive MLR gives each factor the same effect in every situation. <strong>Enhancement:</strong> interaction terms are added{onlyTerms.length ? `: ${onlyTerms.map(t => t.join(' × ')).join('; ')}` : ''}, so one factor's effect can depend on another.</p></div></div>
        {!sop2 ? <p className="decision-note">{NO_ARM_D}</p> : ev
          ? <Compare left="Traditional MLR · no interaction terms, no IQR" right="MLR + Interaction Terms · Solution 2, no IQR" lines={errorLines(ev.arms.A, ev.arms.D)}/>
          : <Compare left="Traditional MLR · no interaction terms, no IQR" right="MLR + Interaction Terms · Solution 2, no IQR" change={false} lines={[
            {label: 'Average predicted wait', unit: `minutes · all ${rows.toLocaleString()} observations`, trad: fix(sop2.traditional_mean), enh: fix(sop2.interaction_mean)},
          ]}/>}
        <p className="sop-facts">No IQR control in either model: inputs are used as entered, so only the interaction terms differ · {sameRows}</p>
        {ev ? verdict(gain(ev.arms.A, ev.arms.D), 'On their own, the interaction terms', ev.tests['A vs D'])
          : sop2 && <p className="sop-verdict"><Check size={16} aria-hidden="true"/><span>Adding the interaction terms to the Traditional MLR changes the prediction by <b>{fix(sop2.mean_abs_difference)} min</b> on average (up to {fix(sop2.max_abs_difference)} min); {fix(sop2.share_over_one_minute, 1)}% of observations differ by more than 1 minute. These are the situations where the combined effects matter.</span></p>}
        {overall && <p className="sop-verdict">{overall.diff > 0 ? <Check size={16} aria-hidden="true"/> : <Info size={16} aria-hidden="true"/>}<span>Both solutions together (IQR + interaction terms), <b>Traditional MLR vs Enhanced MLR</b>: RMSE {fix(ev?.arms.A?.RMSE, 3)} → {fix(ev?.arms.C?.RMSE, 3)} min, <b>{Math.abs(overall.pct).toFixed(1)}% {overall.diff > 0 ? 'lower' : 'higher'}</b> · Wilcoxon {pText(ev?.tests['A vs C']?.['Wilcoxon signed-rank'])}</span></p>}
        <button className="text-button sop-more" onClick={() => setOpen(1)}>View SOP 2 evidence<ArrowRight size={15}/></button>
      </article>

      <article className="panel sop-compare">
        <div className="sop-compare-head"><span className="sop-number">3</span><div><h3>{titles[2]}</h3>
          <p><strong>Problem:</strong> the Traditional MLR output is only a number of minutes, so staff cannot tell whether the station is normal or delayed. <strong>Enhancement:</strong> seven factors (the six predictors and the predicted wait) are scored 0–3 and averaged into Normal, Minor, Moderate or Severe.</p></div></div>
        <OutputComparison rows={examples} label="Traditional output and enhanced output, one example per condition"/>
        <p className="sop-facts">First observation of each condition in this file · all {rows.toLocaleString()} observations: {shown.map(label => `${label} ${(enhCounts[label] || 0).toLocaleString()}`).join(' · ')}</p>
        <p className="sop-verdict"><Check size={16} aria-hidden="true"/><span>{ev && agreement('exact').enh != null
          ? <>The Traditional MLR gives 0 conditions; the enhanced workflow gives one to every observation, and <b>{fix(agreement('exact').enh, 1)}%</b> match the condition obtained from the actual wait. The other checks are in the evidence.</>
          : <>The Traditional MLR gives 0 conditions; the enhanced workflow gives one to every observation.</>}</span></p>
        <button className="text-button sop-more" onClick={() => setOpen(2)}>View SOP 3 evidence<ArrowRight size={15}/></button>
      </article>
    </div>

    {open !== null && <Modal title={titles[open]} close={() => {setOpen(null); setPicked(null)}} className="wide-modal sop-evidence"><div className="modal-body">
      {open === 0 && <>
        <p>Fences are learned from the training data only: lower = Q1 − {s.config.iqr_multiplier} × IQR, upper = Q3 + {s.config.iqr_multiplier} × IQR, with IQR = Q3 − Q1. Passenger Volume and Vehicle Frequency of each new observation are capped at the nearest fence before the MLR + IQR and Enhanced models predict; the Traditional MLR uses them as entered.</p>
        <h3>IQR fences (training data)</h3>
        <DataTable s={s} name="bounds"/>
        <p className="section-caption">A negative lower fence means no count can fall below it (passengers and vehicles cannot be negative), so only the upper fence is used. The Actual Waiting Time fence applies to training rows only; new observations have no recorded wait.</p>
        <h3>Inputs capped in this file (entered → used)</h3>
        {capped.length ? <>
          <Plain label="Capped prediction inputs" heads={['Record ID', 'Station / Stop', 'Capped input (entered → used)', 'Traditional MLR (min)', 'MLR + IQR (min)']} rows={capped.slice(0, LIMIT)}/>
          {capped.length > LIMIT && <p className="section-caption">First {LIMIT} of {capped.length.toLocaleString()} observations with a capped input.</p>}
          <p className="section-caption">The two predictions come from different fits (original vs IQR-controlled training data), so they can differ in either direction, and they also differ slightly for observations that needed no capping.</p>
        </> : <p>No input in this file was outside the training fences.</p>}
      </>}
      {open === 1 && <>
        <h3>Interaction terms chosen without IQR control</h3>
        <TermList terms={onlyTerms}/>
        <p className="section-caption">All six predictors stay as main effects in both models. Only MLR + Interaction Terms has the combined factors, so the difference between the two predictions shows where they change the estimate.</p>
        {differences.length > 0 && <><h3>Largest differences made by the interaction terms</h3>
          <Plain label="Largest prediction differences" heads={['Record ID', 'Observation', 'Passenger Volume', 'Vehicle Frequency', 'Traditional (min)', '+ Interaction Terms (min)', 'Difference']}
            rows={differences.slice(0, 20).map(({row, t, e}) => [shortId(row['Record ID']), where(row), text(row['Passenger Volume']), text(row['Vehicle Frequency']),
              fix(t), fix(e), `${(e as number) - (t as number) >= 0 ? '+' : '−'}${Math.abs((e as number) - (t as number)).toFixed(2)}`])}/></>}
        {sop2 && <details className="disclosure"><summary>Combinations tested and fitted coefficients (original training data)</summary><div className="disclosure-body">
          {s.config.interaction_selection !== 'manual' && <><p className="section-caption">Each candidate was added alone to the Traditional MLR and scored by 5-fold cross-validated MSE on the original training rows (lower is better).</p>
            <DataTable s={s} name="interaction_only_screening"/></>}
          <DataTable s={s} name="interaction_only_coefficients"/></div></details>}
        <details className="disclosure"><summary>Interaction terms after IQR control (final Enhanced MLR)</summary><div className="disclosure-body">
          <p className="section-caption">The final Enhanced MLR repeats the selection on the IQR-controlled training data. Without capping, extreme passenger counts are multiplied inside the interaction terms, so the best combinations can change once they are capped.</p>
          <TermList terms={terms}/>
          {ev && <Compare left="MLR + IQR · no interaction terms" right="Enhanced MLR · IQR + interaction terms" lines={errorLines(ev.arms.B, ev.arms.C)}/>}
          <CorrelationEvidence s={s}/>
          {s.config.interaction_selection !== 'manual' && <DataTable s={s} name="interaction_screening"/>}
          <DataTable s={s} name="coefficients"/></div></details>
      </>}
      {open === 2 && <>
        {ev && <><h3>Agreement with the condition from the actual wait</h3>
          <p className="section-caption">The same seven-factor rules are applied with the recorded wait in place of the prediction; that gives the reference condition for the same {n.toLocaleString()} observations. The Traditional MLR has no condition of its own, so for this check only its minutes are passed through the same rules.</p>
          <Compare left="Using the Traditional MLR minutes" right="Using the Enhanced MLR minutes" lines={[
            {label: 'Same condition as the actual wait', unit: '% of observations', ...agreement('exact'), better: 'higher' as const, digits: 1, percent: true},
            {label: 'Within one level', unit: '% of observations', ...agreement('within_one'), better: 'higher' as const, digits: 1, percent: true},
            {label: "Cohen's kappa", unit: 'agreement beyond chance', ...agreement('kappa'), better: 'higher' as const},
          ]}/>
          <h3>How the condition is scored</h3></>}
        <p>Score = (six predictor severities + predicted-wait severity) ÷ 7, from 0 (normal) to 3 (severe). Condition boundaries: {s.config.station_thresholds.join(', ')}. Predicted-wait bands: {s.config.wait_thresholds.join(', ')} minutes.</p>
        <p>Select an observation to see its seven scores and the rule used for each.</p>
        <Plain label="Station conditions for these observations" heads={['Record ID', 'Observation', 'Traditional (min)', 'Enhanced (min)', 'Station condition', 'Score', '']}
          rows={records.slice(0, LIMIT).map(row => [shortId(row['Record ID']), where(row), fix(numeric(row[TRAD])), fix(numeric(row[ENH])),
            text(row['Overall Station Classification']), fix(numeric(row['Multi-Factor Station Score'])),
            <button type="button" className="text-button" onClick={() => explain(row)}>Explain scores</button>])}/>
        {records.length > LIMIT && <p className="section-caption">First {LIMIT} of {records.length.toLocaleString()} observations. Use Explain in the main table for any other row.</p>}
        <div ref={breakdown} className="sop-breakdown">{picked && <><p className="observation-label">Observation <strong>{text(picked['Record ID'])}</strong></p><StationCondition s={s} row={picked} expanded/></>}</div>
        <details className="disclosure"><summary>Training thresholds and category evidence</summary><div className="disclosure-body"><DataTable s={s} name="thresholds"/><DataTable s={s} name="evidence"/></div></details>
      </>}
    </div></Modal>}
  </section>
}
