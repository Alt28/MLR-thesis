import { useEffect, useRef, useState } from 'react'
import { BusFront, ChevronLeft, ChevronRight, CalendarDays, CalendarRange, CheckCircle2, Clock3, FileSpreadsheet, MapPin, Search, Upload, Users, type LucideIcon } from 'lucide-react'
import type { Workspace } from '../hooks/useExperiment'
import type { Row } from '../types'
import { PREDICTORS, TARGET } from '../types'
import { api } from '../services/api'
import { friendlyError } from '../services/presentation'
import { DataTable } from './DataTable'
import { DragScroll } from './DragScroll'
import { DatasetTransport } from './TransportOutputs'
import { CloudImport } from './CloudImport'
import { Modal, format } from './Common'
import type { PredictionDataset } from './PredictionOnly'

const VARIABLE_ICONS: Record<string, LucideIcon> = {
  'Passenger Volume': Users, 'Vehicle Frequency': BusFront, 'Station / Stop': MapPin,
  'Time of Day': Clock3, 'Day of Week': CalendarDays, 'Month of Year': CalendarRange,
}
const VARIABLE_HINTS: Record<string, string> = {
  'Passenger Volume': 'Passengers in the hour',
  'Vehicle Frequency': 'Trains or buses in the hour',
  'Station / Stop': 'Station or stop name',
  'Time of Day': 'Morning, Midday, Afternoon, Evening, Night',
  'Day of Week': 'Monday to Sunday',
  'Month of Year': 'January to December',
}

/** The six predictors and the target rule for this page. */
function RequiredVariables({context}: {context: 'training' | 'prediction'}) {
  return <>
    <dl className="required-grid">{PREDICTORS.map(c => {const Icon = VARIABLE_ICONS[c]; return <div key={c} className="required-item"><span className="required-icon" aria-hidden="true"><Icon size={16} strokeWidth={1.8}/></span><div><dt>{c}</dt><dd>{VARIABLE_HINTS[c]}</dd></div></div>})}</dl>
    <p className={`required-target ${context}`}>{context === 'training'
      ? <><strong>{TARGET} (minutes)</strong> must be recorded: it is what the models learn from and are tested on.</>
      : <><strong>{TARGET} (minutes)</strong> should be filled on every row: it is the basis for checking the Traditional and Enhanced predictions. It never enters either model. If the whole column is blank, the page can only predict.</>} Extra columns are kept as metadata.</p>
  </>
}
const FULL_PAGE = 25
/** Every row of an uploaded prediction file, paged in the browser (the file is not stored on the server). */
function FullRows({rows, columns}: {rows: Row[]; columns: string[]}) {
  const [page, setPage] = useState(0)
  const [query, setQuery] = useState('')
  const recorded = rows.some(r => r[TARGET] != null && String(r[TARGET]).trim() !== '')
  const shown = recorded ? columns : columns.filter(c => c !== TARGET)
  const matches = query.trim() ? rows.filter(r => shown.some(c => String(r[c] ?? '').toLowerCase().includes(query.trim().toLowerCase()))) : rows
  const pages = Math.max(1, Math.ceil(matches.length / FULL_PAGE)), current = Math.min(page, pages - 1)
  return <div className="data-table">
    <div className="table-toolbar"><label className="search"><Search size={16}/><input aria-label="Search dataset rows" placeholder="Search observations…" value={query} onChange={e => {setQuery(e.target.value); setPage(0)}}/></label><span className="muted">{matches.length.toLocaleString()} records</span></div>
    <DragScroll><table aria-label="Full prediction dataset"><thead><tr>{shown.map(c => <th key={c}>{c}</th>)}</tr></thead>
      <tbody>{matches.slice(current * FULL_PAGE, current * FULL_PAGE + FULL_PAGE).map((r, i) => <tr key={i}>{shown.map(c => <td key={c}>{format(r[c])}</td>)}</tr>)}</tbody></table></DragScroll>
    <div className="table-footer"><span>{matches.length ? `${(current * FULL_PAGE + 1).toLocaleString()}–${Math.min(matches.length, (current + 1) * FULL_PAGE).toLocaleString()} of ${matches.length.toLocaleString()}` : 'No rows'} · Actual Waiting Time is {recorded ? 'used only to check the predictions' : 'blank in this file'}</span>
      <div><button className="icon-button" aria-label="Previous rows" disabled={current === 0} onClick={() => setPage(current - 1)}><ChevronLeft size={17}/></button><button className="icon-button" aria-label="Next rows" disabled={current >= pages - 1} onClick={() => setPage(current + 1)}><ChevronRight size={17}/></button></div></div>
  </div>
}

/** Four counts that summarise an uploaded prediction file. */
function DatasetGlance({inspection}: {inspection: PredictionDataset['inspection']}) {
  const rows = inspection.all_rows ?? inspection.preview
  const distinct = (c: string) => new Set(rows.map(r => r[c]).filter(v => v != null && String(v).trim() !== '').map(String)).size
  const items = [
    ['Observations', inspection.rows.toLocaleString()],
    [inspection.transport_mode === 'train' ? 'Stations' : inspection.transport_mode === 'bus' ? 'Bus stops' : 'Stations / stops', distinct('Station / Stop').toLocaleString()],
    ['Months', distinct('Month of Year').toLocaleString()],
    ['Time bands', distinct('Time of Day').toLocaleString()],
  ]
  return <div className="dataset-glance" aria-label="Dataset at a glance">{items.map(([label, value]) => <div key={label}><strong>{value}</strong><span>{label}</span></div>)}</div>
}

export function DatasetInput({w, context = 'training', predictionDataset = null, rejected, upload, usePrevious}: {w: Workspace; context?: 'training' | 'prediction'; predictionDataset?: PredictionDataset | null; rejected: string; upload: (file: File) => Promise<boolean>; usePrevious: () => void}) {
  const sourceReview = predictionDataset?.inspection.purpose === 'source_review'
  const hasActual = !!predictionDataset && predictionDataset.inspection.recorded_waits === predictionDataset.inspection.rows
  const previewColumns = hasActual ? [TARGET, ...PREDICTORS] : PREDICTORS
  const s = w.experiment
  const hasDataset = !!s || !!predictionDataset
  const input = useRef<HTMLInputElement>(null)
  const [preview, setPreview] = useState<Row[]>([])
  const [previewError, setPreviewError] = useState('')
  const [full, setFull] = useState(false)
  useEffect(() => {
    let active = true; setPreview([]); setPreviewError('')
    if (s && !predictionDataset) api.table(s.id, 'dataset', '', 0, 6).then(data => {if(active) setPreview(data.rows)}).catch(e=>{if(active) setPreviewError(e.message)})
    return () => {active=false}
  }, [s?.id, predictionDataset])
  return <div className="dataset-input">
    <div className={`dataset-drop import-area ${hasDataset ? 'has-dataset' : ''}`} onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault(); if(!w.busy && e.dataTransfer.files[0]) upload(e.dataTransfer.files[0])}}>
      {!hasDataset && <div className="import-intro"><span className="upload-icon"><Upload size={25} strokeWidth={1.6}/></span><h3>Drop your {context === 'training' ? 'training dataset' : 'new observations'} here</h3><p>Choose a CSV or Excel file, or browse your dataset library.</p></div>}
      <div className="dataset-import-actions">
        <button className="button local-upload-trigger" disabled={w.busy} onClick={()=>input.current?.click()}><Upload size={17}/>{w.operation === 'upload' ? 'Checking file...' : hasDataset ? 'Replace Dataset' : 'Upload Dataset'}</button>
        <CloudImport w={w} upload={upload} context={context}/>
      </div>
      <div className="import-help"><span>CSV or XLSX · Up to 25 MB</span><details className="template-options"><summary>Templates</summary><div><a href="/api/templates/csv">Download CSV</a><a href="/api/templates/xlsx">Download Excel</a></div></details></div>
    </div>
    <input ref={input} className="sr-only" type="file" accept=".csv,.xlsx" aria-label="Upload transportation dataset" disabled={w.busy} onChange={e=>{const file=e.target.files?.[0]; if(file) upload(file); e.target.value=''}}/>
    {rejected && <div className="inline-error" role="alert"><strong>We couldn't use {rejected}</strong><p>{friendlyError(w.error, 'dataset')}</p>{hasDataset && <button className="text-button" onClick={usePrevious}>Use the previous valid dataset</button>}</div>}
    {predictionDataset && !rejected && <div className="dataset-file-card" role="status">
      <div className="file-summary"><FileSpreadsheet size={23}/><div><strong title={predictionDataset.file.name}>{predictionDataset.file.name}</strong><span>{predictionDataset.inspection.rows.toLocaleString()} observations</span></div></div>
      <div className="dataset-validation"><span className="validation-status"><CheckCircle2 size={14}/>{sourceReview ? "Imported for source review" : "Format valid"}</span><span className="validation-note">{sourceReview ? `${6 - Object.keys(predictionDataset.inspection.missing_predictors).length}/6 predictors complete` : hasActual ? "6/6 predictors + actual waits" : "6/6 predictors, no actual waits"}</span></div>
      {sourceReview && <div className="decision-note" role="status">{Object.entries(predictionDataset.inspection.missing_predictors).map(([name, count]) => <p key={name}>{name} is missing in {count.toLocaleString()} rows. These rows can be reviewed, but cannot train a model or produce predictions.</p>)}</div>}
      {hasActual ? <p className="section-caption"><strong>Actual Waiting Time is recorded.</strong> It will be used only to check the Traditional and Enhanced predictions; neither model sees it.</p>
        : <p className="section-caption">Actual Waiting Time is blank, so the page can predict but there is no basis to check the models. Choose a file with actual waits to check them.</p>}
    </div>}
    {predictionDataset && !rejected && <><div className="preview-heading"><h3>Dataset preview</h3>{!!predictionDataset.inspection.all_rows?.length && <button className="text-button" onClick={()=>setFull(true)}>View Full Dataset</button>}</div><div className="table-scroll preview-table" tabIndex={0} aria-label="Prediction dataset preview"><table><thead><tr>{previewColumns.map(c=><th key={c}>{c}</th>)}</tr></thead><tbody>{predictionDataset.inspection.preview.slice(0,3).map((row,i)=><tr key={i}>{previewColumns.map(c=><td key={c}>{format(row[c])}</td>)}</tr>)}</tbody></table></div><p className="section-caption">First {Math.min(3, predictionDataset.inspection.preview.length)} rows. Use View Full Dataset to see every row.</p><DatasetGlance inspection={predictionDataset.inspection}/></>}
    {s && !predictionDataset && !rejected && <>
      <div className="dataset-file-card">
        <div className="file-summary"><FileSpreadsheet size={23}/><div><strong title={s.name}>{s.name}</strong><span>{s.records.toLocaleString()} observations</span></div></div>
        <div className="dataset-validation"><span className="validation-status"><CheckCircle2 size={14}/> Format valid</span><span className="validation-note">6 predictors + recorded waiting time</span></div>
        <DatasetTransport s={s} w={w}/>
        {s.provenance && s.provenance.status !== 'recorded_declared' && <details className="dataset-source-note"><summary>Dataset source notes</summary><p>{s.provenance.message}</p><p>See Research documentation in Model settings for the source details.</p></details>}
      </div>
      <div className="preview-heading"><h3>Dataset preview</h3><button className="text-button" onClick={()=>setFull(true)}>View Full Dataset</button></div>
      {previewError ? <p className="inline-error" role="alert">{previewError}</p> : preview.length ? <div className="table-scroll preview-table" tabIndex={0} aria-label="Dataset preview, scroll to view all variables"><table><thead><tr>{[...PREDICTORS,TARGET].map(c=><th key={c}>{c}</th>)}</tr></thead><tbody>{preview.map((row,i)=><tr key={i}>{[...PREDICTORS,TARGET].map(c=><td key={c}>{format(row[c])}</td>)}</tr>)}</tbody></table></div> : <p role="status">Loading preview…</p>}<p className="small-text muted">First {preview.length} observations · Scroll to see all columns</p>
    </>}
    {hasDataset
      ? <details className="disclosure required-variables"><summary>Required variables</summary><div className="disclosure-body"><RequiredVariables context={context}/></div></details>
      : <section className="required-variables" aria-labelledby={`required-${context}`}><h3 id={`required-${context}`} className="required-title">Required variables</h3><RequiredVariables context={context}/></section>}
    {full && s && !predictionDataset && <Modal title="Dataset preview" close={()=>setFull(false)}><div className="modal-body"><DataTable s={s} name="dataset"/></div></Modal>}
    {full && predictionDataset?.inspection.all_rows && <Modal title={predictionDataset.file.name} close={()=>setFull(false)} className="wide-modal"><div className="modal-body"><FullRows rows={predictionDataset.inspection.all_rows} columns={predictionDataset.inspection.columns}/></div></Modal>}
  </div>
}
