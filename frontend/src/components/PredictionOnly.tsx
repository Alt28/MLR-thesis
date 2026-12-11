import { useMemo, useState } from 'react'
import { ArrowRight, ChevronLeft, ChevronRight, Clock3, Download, Info, Search, Table2 } from 'lucide-react'
import type { Cell, DatasetInspection, Experiment, PredictionOutput, Row } from '../types'
import { columnHelp, columnLabel, displayValue } from '../services/presentation'
import { Modal, format } from './Common'
import { TARGET } from '../types'
import { ResearchDetails } from './ResearchDetails'
import { Condition, station, when } from './PredictionTable'
import { StationCondition } from './StationCondition'
import { ObservationSolutions } from './ObservationSolutions'
import { ENHANCED, OverallAccuracy, TRADITIONAL, WaitComparison } from './ModelComparison'
import { TransportContext, observationMode } from './TransportOutputs'
import { stationName } from '../services/stationNames'

export interface PredictionDataset {file: File; inspection: DatasetInspection}

function csvCell(value: Cell) {
  let text = value == null ? '' : String(value)
  if (typeof value === 'string' && /^[=+\-@\t\r]/.test(value)) text = "'" + value
  return `"${text.replaceAll('"', '""')}"`
}

function downloadCsv(result: PredictionOutput) {
  const columns = [TARGET, ...result.columns.filter(column => column !== TARGET)]
  const content = [columns.map(columnLabel), ...result.rows.map(row => columns.map(column => row[column]))]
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
const offBy = (row: Row, column: string) => typeof row[TARGET] === 'number' && typeof row[column] === 'number' ? Math.abs((row[TARGET] as number) - (row[column] as number)) : null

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
  const evaluation = result.sop_summary?.evaluation
  const hasActual = result.rows.some(item => typeof item[TARGET] === 'number')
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
        <p className="result-observation">Enhanced MLR estimate for this observation</p>
        <WaitComparison row={row}/>
        {row['Enhanced Negative Prediction'] && <p className="result-note">Negative model estimate. See View Details.</p>}
      </section>
      <StationCondition s={s} row={row} summaryOnly/>
    </div>}
    {evaluation ? <OverallAccuracy traditional={evaluation.arms.A} enhanced={evaluation.arms.C} rows={evaluation.rows} what="observations in this file"/>
      : <p className="overall-accuracy no-basis"><Info size={16} aria-hidden="true"/><span><b>No actual waits in this file.</b> Both predictions are shown, but there is no basis to check which one is closer. Use a file with Actual Waiting Time to check them.</span></p>}
    <div className="result-actions">
      <button className="button predictions-trigger" onClick={() => setTable(true)}><Table2 size={16}/>View Predictions<ArrowRight size={15}/></button>
      <ResearchDetails s={s}>{row && <PredictionAnalysis s={s} row={row}/>}</ResearchDetails>
      <button className="button export-trigger" onClick={() => downloadCsv(result)}><Download size={16}/>Download Results</button>
    </div>

    {table && <Modal title="Prediction results" close={() => setTable(false)} className="wide-modal predictions-modal"><div className="modal-body">
      <p className="section-caption">Traditional MLR and Enhanced MLR are each model's predicted waiting time, in minutes.{hasActual && ' “Off by” is the distance from the actual wait.'} The station condition comes from the Enhanced prediction and the six factors. Choose <strong>Select</strong> to show an observation in the main result.</p>
      <div className="forecast-toolbar">
        <label className="search"><Search size={16}/><input aria-label="Search predictions" placeholder="Search station, day, month, time or ID…" value={query} onChange={e => {setQuery(e.target.value); setPage(0)}}/></label>
        <div className="forecast-filters" role="group" aria-label="Filter by station condition">{CONDITIONS.filter(c => c === 'All' || counts[c]).map(c =>
          <button key={c} type="button" className={`forecast-chip${condition === c ? ' active' : ''}`} aria-pressed={condition === c} onClick={() => {setCondition(c); setPage(0)}}>
            {c === 'All' ? 'All' : c.replace(' Operation', '')}<span>{(counts[c] || 0).toLocaleString()}</span></button>)}</div>
      </div>
      <div className="table-scroll" tabIndex={0} aria-label="Scroll forecast comparison"><table aria-label="Prediction-only results" className={`prediction-table forecast-table${hasActual ? ' with-actual' : ''}`}>
        <colgroup><col style={{width: hasActual ? '28%' : '36%'}}/>{hasActual && <col style={{width: '12%'}}/>}<col style={{width: '14%'}}/><col style={{width: '14%'}}/><col style={{width: '24%'}}/><col style={{width: '12%'}}/></colgroup>
        <thead><tr><th>Observation</th>{hasActual && <th className="num" title={columnHelp[TARGET]}>Actual (min)</th>}<th className="num" title={columnHelp[TRADITIONAL]}>Traditional (min)</th><th className="num" title={columnHelp['Enhanced Predicted Waiting Time']}>Enhanced (min)</th><th>Station condition</th><th><span className="visually-hidden">Select</span></th></tr></thead>
        <tbody>{visible.map(({row: item, index}) => { const id = String(item['Record ID'] ?? ''); return <tr key={id || index} className={index === selected ? 'selected' : ''}>
          <td><div className="pt-obs"><code title={id}>{id.length > 18 ? `${id.slice(0, 16)}…` : id}</code><strong>{station(item)}</strong><small>{when(item)}</small></div></td>
          {hasActual && <td className="num pt-act" data-label="Actual"><strong className="pt-actual">{minutes(item[TARGET])}</strong></td>}
          {([[TRADITIONAL, ENHANCED, 'pt-trad', 'Traditional'], [ENHANCED, TRADITIONAL, 'pt-enh', 'Enhanced']] as const).map(([column, other, name, label]) => { const off = offBy(item, column), otherOff = offBy(item, other); return <td key={name} className={`num ${name}`} data-label={label}><div className={`pt-prediction${off !== null && otherOff !== null && off < otherOff ? ' better' : ''}`}><strong>{minutes(item[column])}</strong>{off !== null && <small>off by {off.toFixed(2)}</small>}</div></td> })}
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

/** View Details: the selected new observation, then the three solutions. */
function PredictionAnalysis({s, row}: {s: Experiment; row: Row}) {
  const trad = row[TRADITIONAL], enh = row[ENHANCED]
  return <>
    <section className="prediction-details">
      <div className="result-section-heading"><h3>Selected Observation</h3></div>
      <p className="observation-label">Observation <strong>{String(row['Record ID'])}</strong>{s.metadata.map(k => row[k] != null ? <span key={k}>{k}: {String(row[k])}</span> : null)}</p>
      <dl className="prediction-reference">
        <div><dt>Actual Waiting Time</dt><dd>{typeof row[TARGET] === 'number' ? <>{minutes(row[TARGET])} <small>min</small></> : <>Not recorded <small>(new observation)</small></>}</dd></div>
        <div><dt title={columnHelp[TRADITIONAL]}>Traditional MLR Prediction</dt><dd>{minutes(trad)} <small>min</small></dd></div>
        <div><dt title={columnHelp['Enhanced Predicted Waiting Time']}>Enhanced MLR Prediction</dt><dd>{minutes(enh)} <small>min</small></dd></div>
      </dl>
      {row['Unseen Categories'] && <p className="decision-note">Some categories were not present in the training data: {String(row['Unseen Categories'])}. Interpret this prediction with care.</p>}
      {row['Enhanced Negative Prediction'] && <p className="decision-note">The model returned a negative estimate, so this is not a usable waiting-time forecast.</p>}
    </section>
    <ObservationSolutions s={s} row={row}/>
    <details className="disclosure explain-technical">
      <summary>Technical details (quartiles, coefficients, rule sources)</summary>
      <div className="disclosure-body"><StationCondition s={s} row={row} expanded/></div>
    </details>
  </>
}
