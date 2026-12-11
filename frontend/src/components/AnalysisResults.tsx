import { useEffect, useState } from 'react'
import { ArrowRight, Clock3, Table2 } from 'lucide-react'
import type { Experiment, Row, TransportMode } from '../types'
import { TARGET } from '../types'
import { api } from '../services/api'
import { columnHelp } from '../services/presentation'
import { Modal } from './Common'
import { DataTable } from './DataTable'
import { StationCondition } from './StationCondition'
import { TransportOutputs, TransportContext, observationMode } from './TransportOutputs'
import { ExportResults, ResearchDetails } from './ResearchDetails'
import { PredictionExplanations } from './PredictionExplanations'
import { ObservationSolutions } from './ObservationSolutions'
import { OverallAccuracy, WaitComparison } from './ModelComparison'

const minutes = (value: unknown) => typeof value === 'number'
  ? value.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '—'

export function AnalysisResults({s}: {s: Experiment}) {
  const [row, setRow] = useState<Row | null>(null)
  const [full, setFull] = useState(false)
  const [predictionOffset, setPredictionOffset] = useState(0)
  const [error, setError] = useState('')
  const [mode, setMode] = useState<TransportMode>('all')
  const [loading, setLoading] = useState(true)
  useEffect(() => {
    let active = true
    setLoading(true); setRow(null); setError('')
    api.table(s.id, 'predictions', '', 0, 1, mode).then(data => {if (active) setRow(data.rows[0] || null)}).catch(e => {if (active) setError(e.message)}).finally(() => {if (active) setLoading(false)})
    return () => {active = false}
  }, [s.id, s.revision, mode])
  useEffect(() => {setPredictionOffset(0)}, [s.id, s.revision, mode])
  // A: Traditional MLR. C: Enhanced MLR.
  const arm = (name: string) => s.study_metrics?.find(m => m.Arm === name)
  const traditional = arm('A')
  const enhanced = arm('C') ?? s.metrics.find(m => m.Model === 'Enhanced MLR')
  const condition = typeof row?.['Multi-Factor Station Score'] === 'number' ? String(row['Overall Station Classification']) : 'Requires Researcher Decision'
  const missing = String(row?.['Missing Classification Definitions'] || '').split(';').map(text => text.trim()).filter(Boolean).map(text =>
    / unit: /.test(text) ? `${text.split(' unit:')[0]}: the measurement unit needs to be defined.` : text
      .replace(': Insufficient Variation for Classification', ': the training data does not vary enough to support a condition.')
      .replace(': Requires Researcher Decision', ': a scoring rule is still unavailable.'))

  return <div className={`analysis-results output-mode-${observationMode(s, row)}`}>
    <TransportOutputs s={s} mode={mode} select={value => {if (value !== mode) {setMode(value); setRow(null); setLoading(true)}}}/>
    <div className="observation-toolbar">
      <div className="selected-observation"><span>Selected observation</span><strong>{row ? String(row['Record ID']) : loading ? 'Loading...' : '—'}</strong></div>
    </div>
    <div className="result-overview" key={`${mode}:${String(row?.['Record ID'] || 'loading')}`} aria-busy={loading}>
      {row && <TransportContext s={s} row={row}/>}
      <section className="prediction-section primary-prediction">
        <div className="result-label"><Clock3 size={18} aria-hidden="true"/><h3 title={columnHelp['Enhanced Predicted Waiting Time']}>Enhanced MLR Predicted Waiting Time</h3></div>
        {error ? <p role="alert" className="inline-error">{error}</p> : row ? <>
          <div className="primary-wait"><strong>{minutes(row['Enhanced Predicted Waiting Time'])}</strong><small>min</small></div>
          <p className="result-observation">Enhanced MLR estimate for this observation</p>
          <WaitComparison row={row}/>
          {row['Enhanced Negative Prediction'] && <p className="result-note">Negative model estimate. See View Details.</p>}
        </> : loading ? <p role="status" className="muted">Loading prediction...</p> : <div className="transport-empty" role="status"><strong>No {mode === 'all' ? '' : mode === 'unspecified' ? 'unlabeled ' : `${mode} `}predictions in this test set</strong><p>Only labeled test observations appear in Bus and Train views. Use All to return to the complete results.</p></div>}
      </section>
      {row && <StationCondition s={s} row={row} summaryOnly/>}
    </div>
    <OverallAccuracy traditional={traditional} enhanced={enhanced} rows={s.test} what="test observations"/>
    <div className="result-actions">
    <button className="button predictions-trigger" disabled={!row} onClick={() => setFull(true)}><Table2 size={16}/>View Predictions<ArrowRight size={15}/></button>
    <ResearchDetails s={s} advanced={row && <StationCondition s={s} row={row}/>}>
      <section className="prediction-details">
        <div className="result-section-heading"><h3>Selected Observation</h3></div>
        {!row && <p className="muted">Select an observation once its prediction has loaded.</p>}
        {row && <><p className="observation-label">Observation <strong>{String(row['Record ID'])}</strong>{s.metadata.map(k => row[k] != null ? <span key={k}>{k}: {String(row[k])}</span> : null)}</p>
          <dl className="prediction-reference"><div><dt title={columnHelp[TARGET]}>Actual Waiting Time</dt><dd>{minutes(row[TARGET])} <small>min</small></dd></div><div><dt title={columnHelp['Traditional Predicted Waiting Time']}>Traditional MLR Prediction</dt><dd>{minutes(row['Traditional Predicted Waiting Time'])} <small>min</small></dd></div><div><dt title={columnHelp['Enhanced Predicted Waiting Time']}>Enhanced MLR Prediction</dt><dd>{minutes(row['Enhanced Predicted Waiting Time'])} <small>min</small></dd></div></dl>
          <details className="disclosure"><summary>What do these values mean?</summary><div className="disclosure-body"><PredictionExplanations/></div></details>
          {condition === 'Requires Researcher Decision' && <p className="decision-note">Some data or scoring rules need attention before a condition can be reported.</p>}
          {missing.length > 0 && <><ul className="summary-reasons">{missing.map(reason=><li key={reason}>{reason}</li>)}</ul><p className="section-caption">Rules and units can be reviewed in Model settings. Factors without enough variation need suitable recorded observations.</p></>}
          {(row['Baseline Negative Prediction'] || row['Enhanced Negative Prediction']) && <p className="decision-note">Negative estimates stay unchanged in the error calculation. For station scoring only, a negative enhanced wait is treated as zero.</p>}
          {row['Unseen Categories'] && <p className="decision-note">Some categories were not present in the training data: {String(row['Unseen Categories'])}. Interpret this prediction with care.</p>}
        </>}
      </section>
      {row && <ObservationSolutions s={s} row={row}/>}
    </ResearchDetails>
    <ExportResults s={s}/>
    </div>
    {full && <Modal title="Prediction results" close={() => setFull(false)} className="wide-modal predictions-modal"><div className="modal-body"><p className="muted">{mode === 'all' ? 'All test observations.' : `${mode === 'bus' ? 'Bus' : mode === 'train' ? 'Train' : 'Unspecified transport'} test observations.`} Select a row to update the main result.</p><p className="section-caption">Station Condition combines all six transportation factors and the Enhanced MLR predicted wait. The Multi-Factor Score is their average severity, from 0 to 3. See View Details for the threshold breakdown.</p><DataTable key={mode} variant="predictions" s={s} name="predictions" transportMode={mode} initialOffset={predictionOffset} onOffsetChange={setPredictionOffset} columns={['Record ID', TARGET, 'Traditional Predicted Waiting Time', 'Enhanced Predicted Waiting Time', 'Traditional Error (actual - predicted)', 'Enhanced Error (actual - predicted)', 'Overall Station Classification', 'Multi-Factor Station Score', ...s.metadata]} onRow={value => {setRow(value); setFull(false)}} actionLabel="Inspect"/><p className="section-caption">Waiting times and prediction errors are in minutes.</p><PredictionExplanations/></div></Modal>}
  </div>
}
