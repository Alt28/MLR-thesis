import { useState } from 'react'
import type { Experiment, ResearchConfig } from '../types'
import type { Workspace } from '../hooks/useExperiment'
import { Modal } from './Common'

const fields = [
  ['source_reference', 'Dataset source / reference', 'Name the provider, file, URL, or collection record.'],
  ['observation_definition', 'What does one row represent?', 'Specify station/route, mode, observation interval, and how predictors match the measured wait.'],
  ['collection_period', 'Collection period', 'Record dates and coverage; identify train and bus coverage separately.'],
  ['split_rationale', 'Evaluation split rationale', 'The current split is random. Explain independence of rows; repeated stations/trips or time-dependent records may require a different approved design.'],
  ['interaction_rationale', 'Interaction-term rationale', 'Explain why the selected combinations are justified before inspecting test results.'],
  ['classification_rationale', 'Classification-rule rationale', 'Document score weights, thresholds, directions, units, and evidence or approval for their use.'],
]

export function ResearchDocumentation({s, w, close}: {s: Experiment; w: Workspace; close: () => void}) {
  const [notes, setNotes] = useState<NonNullable<ResearchConfig['research_notes']>>({...s.config.research_notes})
  const [targets, setTargets] = useState(s.config.observed_targets_confirmed)
  const [available, setAvailable] = useState(s.config.prediction_inputs_available)
  return <Modal title="Research documentation" close={close} canClose={!w.busy} className="wide-modal"><form onSubmit={e => {
    e.preventDefault()
    void w.configure({...s.config, observed_targets_confirmed:targets, prediction_inputs_available:available, research_notes: Object.fromEntries(Object.entries(notes).map(([key, value]) => [key, value.trim()]))}).then(close).catch(() => {})
  }}><div className="modal-body">
    <p className="muted">These notes are researcher declarations, not automatic verification. Saving records a new revision; analyze again to include them in the exported results.</p>
    {s.provenance?.workbook_declares_prototype && <p className="decision-note">The workbook declares prototype or simulated data. A recorded-data selection cannot override that declaration.</p>}
    <label>Data source type<select aria-label="Data source type" value={notes.source_type || 'unknown'} disabled={w.busy} onChange={e => setNotes({...notes, source_type: e.target.value})}><option value="unknown">Not documented yet</option><option value="recorded">Recorded observations (researcher declaration)</option><option value="simulated">Simulated / prototype data</option></select></label>
    <label>Dataset transport mode<select aria-label="Dataset transport mode" disabled={w.busy} value={notes.transport_mode || 'unknown'} onChange={e => setNotes({...notes, transport_mode: e.target.value})}><option value="unknown">Not specified</option><option value="bus">Bus only</option><option value="train">Train only</option></select><small>Use one mode per dataset and train separate Bus and Train models. Recorded row labels must match this declaration.</small></label>
    <label className="checkbox-line"><input type="checkbox" aria-label="Confirm recorded waiting times" checked={targets} onChange={e=>setTargets(e.target.checked)}/>Actual Waiting Time contains genuine recorded passenger waits, not estimates from frequency or simulated values.</label>
    <label className="checkbox-line"><input type="checkbox" aria-label="Confirm training input availability" checked={available} onChange={e=>setAvailable(e.target.checked)}/>Passenger Volume and Vehicle Frequency use completed observation windows available at the intended prediction time.</label>
    <p className="section-caption">NYC station-complex counts may span platforms. AC Transit APC may cover only equipped buses. SUNT presence counts need distinct arrival identification before they represent hourly service frequency. Document these limits in the row definition below.</p>
    {fields.map(([key, label, hint]) => <label key={key}>{label}<textarea aria-label={label} aria-describedby={`research-note-${key}`} rows={2} maxLength={4000} disabled={w.busy} value={notes[key] || ''} onChange={e => setNotes({...notes, [key]: e.target.value})}/><small id={`research-note-${key}`}>{hint}</small></label>)}
    {!!s.provenance?.workbook_notes.length && <details className="disclosure"><summary>Source notes supplied with the workbook</summary><div className="disclosure-body">{s.provenance.workbook_notes.map((row, index) => <p className="section-caption" key={index}>{Object.values(row).join(' | ')}</p>)}</div></details>}
    {w.error && <p className="inline-error" role="alert">{w.error}</p>}
  </div><div className="modal-footer"><button type="button" className="button" disabled={w.busy} onClick={close}>Cancel</button><button className="button primary" disabled={w.busy}>Save research notes</button></div></form></Modal>
}
