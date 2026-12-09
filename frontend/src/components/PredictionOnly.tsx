import { useMemo, useState } from 'react'
import { ArrowRight, ChevronLeft, ChevronRight, Clock3, Download, Gauge, Search, Table2 } from 'lucide-react'
import type { Cell, DatasetInspection, Experiment, PredictionOutput, Row } from '../types'
import { columnHelp, displayValue } from '../services/presentation'
import { Modal, format } from './Common'
import { LABELS } from '../types'
import { ConditionExplanation } from './ExplainDrawer'
import { ResearchDetails } from './ResearchDetails'
import { Condition, station, when } from './PredictionTable'
import { StationCondition } from './StationCondition'
import { InteractionBreakdown } from './InteractionBreakdown'
import { TransportContext, observationMode } from './TransportOutputs'
import { stationName } from '../services/stationNames'

export interface PredictionDataset {file: File; inspection: DatasetInspection}

function csvCell(value: Cell) {
  let text = value == null ? '' : String(value)
  if (typeof value === 'string' && /^[=+\-@\t\r]/.test(value)) text = "'" + value
  return `"${text.replaceAll('"', '""')}"`
}

function downloadCsv(result: PredictionOutput) {
  const columns = ['Actual Waiting Time', ...result.columns]
  const content = [columns, ...result.rows.map(row => columns.map(column => row[column]))]
    .map(row => row.map(csvCell).join(',')).join('\r\n')
  const url = URL.createObjectURL(new Blob(['﻿', content], {type: 'text/csv;charset=utf-8'}))
  const link = document.createElement('a')
  link.href = url
  link.download = 'prediction_results.csv'
  link.click()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

const PAGE = 15
const CONDITIONS = ['All', 'Normal Operation', 'Minor Delay', 'Moderate Delay', 'Severe Delay']
const SEARCHABLE = ['Record ID', 'Station / Stop', 'Time of Day', 'Day of Week', 'Month of Year', 'Observation Hour Local', 'Overall Station Classification']
const minutes = (value: Cell | unknown) => typeof value === 'number' && Number.isFinite(value) ? value.toFixed(2) : '—'

/** Main prediction output: one selected observation in the same card as the Training page, with the table and details on demand. */
export function PredictionResults({s, result}: {s: Experiment; result: PredictionOutput}) {
  const [selected, setSelected] = useState(0)
  const [table, setTable] = useState(false)
  const [query, setQuery] = useState('')
  const [condition, setCondition] = useState('All')
  const [page, setPage] = useState(0)

  const indexed = useMemo(() => result.rows.map((row, index) => ({row, index,
    text: [...SEARCHABLE.map(c => row[c] == null ? '' : String(row[c])), stationName(row['Station / Stop']) ?? ''].join(' ').toLowerCase()})), [result])
  const counts = useMemo(() => {
    const c: Record<string, number> = {All: result.rows.length}
    for (const row of result.rows) { const k = String(row['Overall Station Classification'] ?? ''); c[k] = (c[k] || 0) + 1 }
    return c
  }, [result])
  const filtered = useMemo(() => {
    const terms = query.toLowerCase().split(/\s+/).filter(Boolean)
    return indexed.filter(item => (condition === 'All' || item.row['Overall Station Classification'] === condition)
      && terms.every(t => item.text.includes(t)))
  }, [indexed, query, condition])
  const pages = Math.max(1, Math.ceil(filtered.length / PAGE))
  const current = Math.min(page, pages - 1)
  const visible = filtered.slice(current * PAGE, current * PAGE + PAGE)
  const row: Row | undefined = result.rows[selected]
  const enhanced = s.metrics.find(m => m.Model === 'Enhanced MLR')
  const pick = (index: number) => {setSelected(index); setTable(false)}

  return <div className={`analysis-results prediction-output output-mode-${row ? observationMode(s, row) : 'unspecified'}`}>
    <div className="observation-toolbar prediction-toolbar">
      <div className="selected-observation"><span>Selected observation</span><strong>{row ? String(row['Record ID']) : '—'}</strong></div>
      <span className="prediction-meta" role="status">Model revision {result.model_revision}</span>
    </div>
    {row && <div className="result-overview" key={String(row['Record ID'] ?? selected)}>
      <TransportContext s={s} row={row}/>
      <section className="prediction-section primary-prediction">
        <div className="result-label"><Clock3 size={18} aria-hidden="true"/><h3 title={columnHelp['Enhanced Predicted Waiting Time']}>Enhanced MLR Predicted Waiting Time</h3></div>
        <div className="primary-wait"><strong>{minutes(row['Enhanced Predicted Waiting Time'])}</strong><small>min</small></div>
        <p className="result-observation">Enhanced MLR estimate for this observation · Traditional MLR: {minutes(row['Baseline Predicted Waiting Time'])} min</p>
        {row['Enhanced Negative Prediction'] && <p className="result-note">Negative model estimate. See View Details.</p>}
      </section>
      <StationCondition s={s} row={row} summaryOnly/>
      <section className="accuracy-summary">
        <div className="result-label"><Gauge size={18} aria-hidden="true"/><h3 title={columnHelp.RMSE}>Enhanced MLR RMSE</h3></div>
        <p><strong>{minutes(enhanced?.RMSE)}</strong> <span>min</span></p>
        <small className="accuracy-scope">Typical size of this model's prediction errors, in minutes, measured when it was trained.</small>
        <small className="accuracy-scope">Across {s.test.toLocaleString()} recorded test observations · these new rows have no recorded waits</small>
      </section>
    </div>}
    <div className="result-actions">
      <button className="button predictions-trigger" onClick={() => setTable(true)}><Table2 size={16}/>View Predictions<ArrowRight size={15}/></button>
      <ResearchDetails s={s}>{row && <PredictionAnalysis s={s} row={row}/>}</ResearchDetails>
      <button className="button export-trigger" onClick={() => downloadCsv(result)}><Download size={16}/>Download Results</button>
    </div>

    {table && <Modal title="Prediction results" close={() => setTable(false)} className="wide-modal predictions-modal"><div className="modal-body">
      <p className="section-caption">Traditional MLR and Enhanced MLR are each model's predicted waiting time, in minutes. The station condition comes from the Enhanced prediction and the six factors. Choose <strong>Select</strong> to show an observation in the main result.</p>
      <div className="forecast-toolbar">
        <label className="search"><Search size={16}/><input aria-label="Search predictions" placeholder="Search station, day, month, time or ID…" value={query} onChange={e => {setQuery(e.target.value); setPage(0)}}/></label>
        <div className="forecast-filters" role="group" aria-label="Filter by station condition">{CONDITIONS.filter(c => c === 'All' || counts[c]).map(c =>
          <button key={c} type="button" className={`forecast-chip${condition === c ? ' active' : ''}`} aria-pressed={condition === c} onClick={() => {setCondition(c); setPage(0)}}>
            {c === 'All' ? 'All' : c.replace(' Operation', '')}<span>{(counts[c] || 0).toLocaleString()}</span></button>)}</div>
      </div>
      <div className="table-scroll" tabIndex={0} aria-label="Scroll forecast comparison"><table aria-label="Prediction-only results" className="prediction-table forecast-table">
        <colgroup><col style={{width: '36%'}}/><col style={{width: '14%'}}/><col style={{width: '14%'}}/><col style={{width: '24%'}}/><col style={{width: '12%'}}/></colgroup>
        <thead><tr><th>Observation</th><th className="num" title={columnHelp['Baseline Predicted Waiting Time']}>Traditional (min)</th><th className="num" title={columnHelp['Enhanced Predicted Waiting Time']}>Enhanced (min)</th><th>Station condition</th><th><span className="visually-hidden">Select</span></th></tr></thead>
        <tbody>{visible.map(({row: item, index}) => { const id = String(item['Record ID'] ?? ''); return <tr key={id || index} className={index === selected ? 'selected' : ''}>
          <td><div className="pt-obs"><code title={id}>{id.length > 18 ? `${id.slice(0, 16)}…` : id}</code><strong>{station(item)}</strong><small>{when(item)}</small></div></td>
          <td className="num pt-trad" data-label="Traditional"><div className="pt-prediction"><strong>{minutes(item['Baseline Predicted Waiting Time'])}</strong></div></td>
          <td className="num pt-enh" data-label="Enhanced"><div className="pt-prediction"><strong>{minutes(item['Enhanced Predicted Waiting Time'])}</strong></div></td>
          <td className="pt-cond"><Condition label={item['Overall Station Classification']} score={item['Multi-Factor Station Score']}/></td>
          <td className="pt-action"><button type="button" className="text-button" aria-label={`Select ${id}`} onClick={() => pick(index)}>Select <span aria-hidden>↗</span></button></td>
        </tr>})}</tbody>
      </table></div>
      {!filtered.length && <p className="section-caption">No predictions match this search.</p>}
      <div className="table-footer"><span>{filtered.length ? `${(current * PAGE + 1).toLocaleString()}–${Math.min(filtered.length, current * PAGE + PAGE).toLocaleString()} of ${filtered.length.toLocaleString()}` : 'No rows'}{filtered.length !== result.rows.length ? ` (filtered from ${result.rows.length.toLocaleString()})` : ''}</span>
        <div><button className="icon-button" aria-label="Previous predictions page" disabled={current === 0} onClick={() => setPage(current - 1)}><ChevronLeft size={17}/></button><span className="forecast-page">Page {current + 1} of {pages.toLocaleString()}</span><button className="icon-button" aria-label="Next predictions page" disabled={current >= pages - 1} onClick={() => setPage(current + 1)}><ChevronRight size={17}/></button></div></div>
      <p className="section-caption">{result.station_aggregation.available ? `${result.station_aggregation.station_count} station summaries; ${result.station_aggregation.ungrouped_records} records without a station identifier.` : result.station_aggregation.reason}</p>
      {result.station_summary.length > 0 && <details className="disclosure prediction-station-summary"><summary>Station summaries</summary><div className="disclosure-body table-scroll">
        <table aria-label="Prediction-only station summaries">
          <thead><tr>{Object.keys(result.station_summary[0]).map(column => <th key={column}>{column}</th>)}</tr></thead>
          <tbody>{result.station_summary.slice(0, 10).map((summary: Row, index) => <tr key={index}>
            {Object.keys(result.station_summary[0]).map(column => <td key={column}>{format(displayValue(summary[column]))}</td>)}
          </tr>)}</tbody>
        </table>
        {result.station_summary.length > 10 && <p>First 10 stations. The downloaded results include every station's records.</p>}
      </div></details>}
    </div></Modal>}
  </div>
}

const RAW = 'Traditional Without IQR Control Predicted Waiting Time'

/** Analysis and prediction details for one new observation (no recorded wait, so no error for this row). */
function PredictionAnalysis({s, row}: {s: Experiment; row: Row}) {
  const score = typeof row['Multi-Factor Station Score'] === 'number' ? row['Multi-Factor Station Score'] as number : null
  const condition = score === null ? 'Requires Researcher Decision' : String(row['Overall Station Classification'])
  const trad = row['Baseline Predicted Waiting Time'], enh = row['Enhanced Predicted Waiting Time']
  const gap = typeof trad === 'number' && typeof enh === 'number' ? enh - trad : null
  return <>
    <section className="prediction-condition-top"><ConditionExplanation s={s} row={row} technical={false}/></section>
    <section className="plain-summary">
      <h3>Summary</h3>
      <p>For observation <strong>{String(row['Record ID'])}</strong>, the Enhanced MLR predicted waiting time is <strong>{minutes(enh)} minutes</strong>, and the station condition is <strong>{condition}</strong>.</p>
      {row['Enhanced Negative Prediction'] && <p className="decision-note">The model returned a negative estimate, so this is not a usable waiting-time forecast.</p>}
      <div className="details-tiles">
        <div><span>Enhanced MLR prediction</span><strong>{minutes(enh)}<small> min</small></strong></div>
        <div><span>Station condition</span><strong><span className={`condition-pill band-${LABELS.indexOf(condition)}`}>{condition}</span></strong></div>
        <div><span>Traditional MLR prediction</span><strong>{minutes(trad)}<small> min</small></strong>{gap !== null && <em>{gap >= 0 ? '+' : '−'}{Math.abs(gap).toFixed(2)} min Enhanced vs Traditional</em>}</div>
      </div>
      <p>The station condition combines the Enhanced MLR predicted wait with the six transportation factors for this observation.</p>
    </section>
    <section className="prediction-details">
      <div className="result-section-heading"><h3>Prediction Details</h3></div>
      <p className="observation-label">Observation <strong>{String(row['Record ID'])}</strong>{s.metadata.map(k => row[k] != null ? <span key={k}>{k}: {String(row[k])}</span> : null)}</p>
      <dl className="prediction-reference">
        <div><dt>Actual Waiting Time</dt><dd>Not recorded <small>(new observation)</small></dd></div>
        <div><dt title={columnHelp['Baseline Predicted Waiting Time']}>Traditional MLR Prediction</dt><dd>{minutes(trad)} <small>min</small></dd></div>
        <div><dt title={columnHelp['Enhanced Predicted Waiting Time']}>Enhanced MLR Prediction</dt><dd>{minutes(enh)} <small>min</small></dd></div>
      </dl>
      <dl className="research-facts prediction-errors">
        {typeof row[RAW] === 'number' && <div><dt>Traditional without IQR control (Arm A)</dt><dd>{minutes(row[RAW])} min</dd></div>}
        <div><dt title={columnHelp['Overall Station Classification']}>Station Condition</dt><dd><span className={`condition-pill band-${LABELS.indexOf(condition)}`}>{condition}</span></dd></div>
        <div><dt title={columnHelp['Multi-Factor Station Score']}>Multi-Factor Score</dt><dd>{score === null ? 'Requires Researcher Decision' : `${score.toFixed(2)} / 3`}</dd></div>
      </dl>
      {row['Unseen Categories'] && <p className="decision-note">Some categories were not present in the training data: {String(row['Unseen Categories'])}. Interpret this prediction with care.</p>}
      <InteractionBreakdown s={s} row={row}/>
    </section>
    <details className="disclosure explain-technical">
      <summary>Technical details (quartiles, coefficients, rule sources)</summary>
      <div className="disclosure-body"><StationCondition s={s} row={row} expanded/></div>
    </details>
  </>
}
