import { useState, type ReactNode } from 'react'
import { Download, SlidersHorizontal } from 'lucide-react'
import type { Experiment } from '../types'
import { downloadUrl } from '../services/api'
import { displayValue } from '../services/presentation'
import { Chart, DownloadFile, Modal, format } from './Common'
import { DataTable } from './DataTable'

const studyTables = [
  ['closeness_summary','Overall: closer to the actual wait (Enhanced vs Traditional)','Counted over every held-out test observation. A single observation can go either way; this table shows which model is closer overall.'],
  ['closeness_by_observation','Closer model for each observation','How far each prediction is from the actual wait. Type Enhanced or Traditional in the search box to list only the observations where that model is closer.'],
  ['study_metrics','Performance of every model','A: Traditional MLR; B: MLR + IQR (Solution 1); D: MLR + Interaction Terms (Solution 2, no IQR); C: Enhanced MLR (Solutions 1 + 2). Same held-out observations.'],
  ['study_comparisons','Effect of each solution','A vs B: IQR control alone (Solution 1). A vs D: interaction terms alone (Solution 2). B vs C: interaction terms after IQR control. A vs C: Traditional vs Enhanced.'],
  ['study_predictions','Predictions of every model','Actual waits, predictions, and raw errors for every experiment on the same test rows.'],
  ['original_coefficients','Original-data model coefficients','Coefficients of arm A, the Traditional MLR, fitted on the original training data.'],
  ['interaction_only_coefficients','Interaction-terms-only coefficients','Coefficients of arm D: the Traditional MLR plus interaction terms, fitted on the original training data without IQR control.'],
  ['interaction_only_screening','Combinations tested without IQR control','Every pairwise and three-way combination scored by cross-validation on the original training data; arm D uses the best of each order.'],
  ['original_model_checks','Original-data model checks','Rank, conditioning, and training rows for arm A.'],
  ['source_notes','Workbook source notes','Declarations supplied with the original workbook, not independently verified evidence.'],
  ['research_documentation','Research documentation','Source status, observation definition, and researcher rationales recorded for this run.'],
]
const tables = [
  ['mode_metrics','Bus/train model performance','Separate MSE and RMSE computed on the held-out observations for each labeled transport mode.'],
  ['station_summary','Station-level summaries','Mean score across classifiable held-out observations per Station ID; unresolved observations are counted separately.'],
  ['coefficients','Model coefficients','Technical values showing how each variable contributes to the prediction, including the starting value (intercept).'],
  ['interaction_coefficients','Combined-factor coefficients','How combinations of variables contribute to the prediction.'],
  ['interaction_correlation','Correlation matrix','Pearson correlation of Passenger Volume, Vehicle Frequency and the actual wait on the IQR-controlled training rows.'],
  ['interaction_correlation_groups','Correlations inside each group','The volume-wait and frequency-wait correlations within low/high frequency and each level of the factors in the selected interaction terms.'],
  ['interaction_screening','All interaction combinations tested','Every pairwise and three-way combination scored by cross-validation on the IQR-controlled training data; the best of each order is selected.'],
  ['selected_interactions','Combined factors (interaction terms)','The combinations used by the enhanced model, including those added for hierarchy.'],
  ['capped','IQR-capped values','Training values outside the IQR fences and the fence value they were capped to.'],
  ['iqr_bounds','Unusual-value limits (IQR)','IQR describes the spread of the middle half of the training data. These limits flag unusual values for review.'],
  ['iqr_flags','Unusual observations','Training observations outside the IQR fences; their values are capped at the fence.'],
  ['review_audit','Review decisions','The recorded reasons for keeping, correcting, or excluding observations.'],
  ['reviewed_training','Data used for training','Training observations after recorded review decisions.'],
  ['split_membership','Training and evaluation groups','Which observations were used to learn and which were kept aside to evaluate predictions.'],
  ['category_encoding','Encoded variables','How text categories were represented numerically for the models.'],
  ['severity_thresholds','Station condition thresholds','Quartiles and directions learned only from IQR-controlled training data.'],
  ['category_evidence','Category scoring evidence','Descriptive training means and explicitly approved mappings; no automatic category scores.'],
  ['predictions','All prediction results','Actual waits, predictions, errors, and the seven-factor station scores.'],
  ['comparison','Model comparison differences','The differences between the models on the same evaluation observations.'],
  ['model_diagnostics','Model checks','Technical checks on model fitting and data suitability.'],
  ['vif','Multicollinearity (VIF)','Variance inflation factor of every model term. Above 10 means the term is strongly explained by other terms.'],
  ['interaction_centering','Interaction centering','Training means subtracted from numerical factors before forming interaction products.'],
  ['heldout_significance','Paired significance tests','Wilcoxon signed-rank and paired t-tests on per-observation squared errors for A vs B, B vs C, and A vs C.'],
  ['cv_summary','Cross-validation summary','Mean and standard deviation of MSE, RMSE, MAE, and R² across repeated folds of the IQR-controlled training data.'],
  ['cv_significance','Cross-validation significance','Corrected resampled t-test (Nadeau & Bengio) of the MLR + IQR vs Enhanced MSE difference across folds.'],
  ['cv_folds','Cross-validation folds','Metrics of both models for every repeat and fold.'],
  ['classification_agreement','Classification agreement','Agreement between station conditions computed from the actual wait and from the Enhanced MLR predicted wait.'],
  ['classification_confusion','Classification confusion matrix','Rows: condition from the actual wait. Columns: condition from the Enhanced MLR predicted wait.'],
  ['original_training','Original training observations','Training data before any review changes.'],
  ['original_test','Evaluation observations','Observations kept aside from training to check the predictions.'],
]
export function ResearchDetails({s, children, advanced}: {s:Experiment; children?: ReactNode; advanced?: ReactNode}) {
  const availableTables = s.study_available ? [...studyTables, ...tables] : tables
  const [open,setOpen]=useState(false)
  const [advancedLoaded,setAdvancedLoaded]=useState(false)
  const [table,setTable]=useState(s.study_available ? 'closeness_summary' : 'coefficients')
  const [figures,setFigures]=useState(false)
  const close = () => {setOpen(false);setAdvancedLoaded(false);setFigures(false)}
  return <><button className="button details-trigger" onClick={()=>setOpen(true)}><SlidersHorizontal size={16}/>View Details</button>
    {open && <Modal title="Analysis Details" className="wide-modal research-details-modal" close={close}>
      <div className="modal-body research-details">
        {children}
        <details className="disclosure advanced-research" onToggle={e=>{if(e.currentTarget.open)setAdvancedLoaded(true)}}>
          <summary>Advanced Research Details</summary>
          {advancedLoaded && <div className="disclosure-body">
            <p className="section-caption">Optional evidence for reviewing or documenting the analysis. You do not need these technical values to read the main result.</p>
            {advanced}
            <h3>How the data was used</h3>
            <dl className="research-facts"><div><dt>Training observations</dt><dd>{s.reviewed_training} used / {s.training} original</dd></div><div><dt>Evaluation observations</dt><dd>{s.test}</dd></div><div><dt>Test fraction / random seed</dt><dd>{s.config.test_size} / {s.config.random_state}</dd></div><div><dt>IQR bounds</dt><dd>Q1 - {s.config.iqr_multiplier} x IQR; Q3 + {s.config.iqr_multiplier} x IQR</dd></div><div><dt>Classification wait bounds (min)</dt><dd>{s.config.wait_thresholds.join(' / ')}</dd></div><div><dt>Overall score boundaries</dt><dd>{s.config.station_thresholds.join(' / ')}</dd></div></dl>
            <p className="section-caption"><strong>IQR (interquartile range)</strong> describes the spread of the middle half of the training data. It helps identify unusual observations for review; a flag does not automatically remove a row.</p>
            <p className="section-caption"><strong>Interaction terms</strong> let the enhanced model consider selected factors together. Only researcher-approved combinations are used.</p>
            <p className="section-caption">MSE = sum of squared errors / number of observations. RMSE = square root of MSE. Both use raw predictions on the same {s.test} evaluation observations. Evaluation data does not determine training thresholds.</p>
            <p className="section-caption">A vs C is the main comparison (Traditional vs Enhanced). A vs B tests the IQR control alone and A vs D the interaction terms alone, both against the same Traditional MLR. B vs C shows what the interaction terms add after the IQR control.</p>
            <label className="research-table-select">Explore research data<select aria-label="Research table" aria-describedby="research-table-help" value={table} onChange={e=>setTable(e.target.value)}>{availableTables.map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></label>
            <p id="research-table-help" className="section-caption">{availableTables.find(([id])=>id===table)?.[2]}</p>
            <DataTable s={s} name={table}/>
            <details className="disclosure"><summary>Station conditions across observations</summary><div className="disclosure-body"><table aria-label="Classification distribution"><thead><tr><th>Condition</th><th>Observations</th></tr></thead><tbody>{Object.entries(s.distribution).map(([label,count])=><tr key={label}><td>{String(displayValue(label))}</td><td>{count}</td></tr>)}</tbody></table></div></details>
            <details className="disclosure" onToggle={e=>setFigures(e.currentTarget.open)}><summary>Research figures</summary>{figures && <div className="research-figures">{s.figures.map(name=><Chart key={name} s={s} name={name} title={name.replaceAll('_',' ').replace('baseline','MLR + IQR')}/>)}</div>}</details>
            {s.warnings.length>0 && <details className="disclosure"><summary>Model notes & limitations ({s.warnings.length})</summary><ul className="warning-list">{s.warnings.map(text=><li key={text}>{text.replace('Original-data baseline','Traditional MLR')}</li>)}</ul></details>}
          </div>}
        </details>
      </div>
    </Modal>}
  </>
}

export function ExportResults({s}: {s:Experiment}) {
  const availableTables = s.study_available ? [...studyTables, ...tables] : tables
  const [open,setOpen]=useState(false)
  const [table,setTable]=useState('predictions')
  return <><button className="button export-trigger" onClick={()=>setOpen(true)}><Download size={16}/>Export Results</button>{open && <Modal title="Export Results" close={()=>setOpen(false)}><div className="modal-body"><p className="muted">{s.name} · {format(s.records)} observations</p><DownloadFile className="button primary export-workbook" href={downloadUrl(s,'excel')} filename="experiment.xlsx"><Download size={16}/>Download Excel workbook</DownloadFile><p className="section-caption">Includes all transport modes in this experiment, reviewed observations, decisions, predictions, errors, MSE/RMSE, coefficients, selected interactions, severity scores, and station classifications.</p><details className="disclosure"><summary>Other formats & reproducibility files</summary><div className="disclosure-body"><label>CSV table<select aria-label="CSV table" value={table} onChange={e=>setTable(e.target.value)}>{[['metrics','Model metrics'],...availableTables].map(([id,label])=><option key={id} value={id}>{label}</option>)}</select></label><DownloadFile className="button small" href={downloadUrl(s,'csv',table)} filename={`${table}.csv`}>Download CSV</DownloadFile><div className="export-links"><DownloadFile className="export-download-link" href={downloadUrl(s,'methodology')} filename="METHODOLOGY.md">Methodology as implemented (.md)</DownloadFile><DownloadFile className="export-download-link" href={downloadUrl(s,'bundle')} filename="experiment-bundle.zip">Complete bundle (.zip)</DownloadFile><DownloadFile className="export-download-link" href={downloadUrl(s,'config')} filename="config.json">Analysis configuration (.json)</DownloadFile><DownloadFile className="export-download-link" href={downloadUrl(s,'reviews')} filename="review_decisions.json">Review decisions (.json)</DownloadFile></div></div></details><p className="section-caption">Methodology as implemented records the split, IQR fences, interaction terms, OLS arms, classification thresholds, and limitations applied in this run, for your written methodology. In the research files, arm A is the Traditional MLR; “Baseline” is arm B (MLR + IQR, before the interaction terms). Undefined classifications are labeled “Pending configuration”; both mean Requires Researcher Decision. Downloaded charts use light backgrounds for reports.</p></div></Modal>}</>
}
