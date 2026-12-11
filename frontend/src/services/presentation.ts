// Presentation names only. Existing scientific artifact keys remain compatible.
const columnLabels: Record<string, string> = {
  'Overall Station Classification': 'Station Condition',
  'Multi-Factor Station Score': 'Multi-Factor Score (0–3)',
  'Traditional Predicted Waiting Time': 'Traditional MLR Prediction',
  'Baseline Predicted Waiting Time': 'MLR + IQR Prediction (Solution 1)',
  'Interaction Terms Only Predicted Waiting Time': 'MLR + Interaction Terms Prediction (Solution 2, no IQR)',
  'Enhanced Predicted Waiting Time': 'Enhanced MLR Prediction',
  'Traditional Error (actual - predicted)': 'Traditional Prediction Error',
  'Baseline Error (actual - predicted)': 'MLR + IQR Prediction Error',
  'Enhanced Error (actual - predicted)': 'Enhanced Prediction Error',
  'A Predicted Wait': 'Traditional MLR (A)', 'B Predicted Wait': 'MLR + IQR (B)', 'D Predicted Wait': 'MLR + Interaction Terms (D)', 'C Predicted Wait': 'Enhanced MLR (C)',
  'A Error (actual - predicted)': 'Traditional error (A)', 'B Error (actual - predicted)': 'MLR + IQR error (B)', 'D Error (actual - predicted)': 'MLR + Interaction Terms error (D)', 'C Error (actual - predicted)': 'Enhanced error (C)',
}
export const columnLabel = (name: string) => columnLabels[name] ?? name.replace(/^Baseline/, 'MLR + IQR')

const predictionErrorHelp = 'Actual Waiting Time − Predicted Waiting Time. Negative = model predicted too high. Positive = model predicted too low. Closer to 0 = closer prediction for that observation.'
export const columnHelp: Record<string, string> = {
  'Actual Waiting Time': 'Recorded waiting time from the dataset.',
  'Traditional Predicted Waiting Time': 'Prediction of the Traditional MLR: the six predictors only, fitted on the original training data. No IQR control and no interaction terms.',
  'Baseline Predicted Waiting Time': 'Prediction after Solution 1 only: the same six-predictor MLR fitted on the IQR-controlled data. No interaction terms yet.',
  'Interaction Terms Only Predicted Waiting Time': 'Prediction after Solution 2 only: the Traditional MLR plus interaction terms, fitted on the original training data. No IQR control.',
  'Enhanced Predicted Waiting Time': 'Prediction of the Enhanced MLR: IQR control plus the selected interaction terms.',
  'Prediction Error': predictionErrorHelp,
  'Traditional Error (actual - predicted)': predictionErrorHelp,
  'Baseline Error (actual - predicted)': predictionErrorHelp,
  'Enhanced Error (actual - predicted)': predictionErrorHelp,
  'RMSE': 'Square root of the mean squared error, in minutes. It weights larger errors more heavily than a plain average error. Lower is better.',
  'MAE': 'Mean absolute error: the plain average size of the prediction errors, in minutes. Lower is better.',
  'R2': 'Coefficient of determination on the evaluation observations: the share of variation in actual waiting time explained by the model. Higher is better; it can be negative.',
  'Multi-Factor Station Score': 'Combined operational severity score from the six transportation predictors and the Enhanced MLR predicted waiting time.',
  'Overall Station Classification': 'Station condition based on Passenger Volume, Vehicle Frequency, Station / Stop, Time of Day, Day of Week, Month of Year, and Enhanced MLR Predicted Waiting Time.',
}

export const displayValue = (value: unknown) => value === 'Baseline MLR' ? 'MLR + IQR (Solution 1)' : value === 'Pending configuration' ? 'Requires Researcher Decision' : value === 'retain_unreviewed' ? 'Retain (default)' : value

export function friendlyError(value: string, context: 'dataset' | 'analysis' = 'analysis') {
  const message = value.replace(/^Could not import the dataset:\s*/, '')
  const missing = message.match(/Missing required columns:\s*(.+)/)
  if (missing) {
    const columns = missing[1].split(',').map(name => name.trim())
    return columns.length === 1 ? `${columns[0]} is missing from your dataset. Add that column and try again.`
      : `These columns are missing: ${columns.join(', ')}. Check the column names and upload the file again.`
  }
  const invalid = message.match(/^([^:]+): (missing values|empty category values|all values must be numerical|values must be finite and nonnegative)/)
  if (invalid) return `${invalid[1]} ${invalid[2].startsWith('all values') ? 'must contain numbers' : invalid[2].startsWith('values must') ? 'must contain valid numbers of zero or more' : 'contains blank values'}. Correct the file and upload it again.`
  if (/no observations/.test(message)) return 'This file is empty. Add recorded observations to the template, then upload it again.'
  if (/At least 10/.test(message)) return 'This file needs at least 10 observations before analysis can run. Add recorded data and try again.'
  if (/Duplicate column names/.test(message)) return 'Some columns have the same name. Give each required column a unique name and upload the file again.'
  if (/Record IDs/.test(message)) return 'Each observation needs a unique, non-empty Record ID. Check that column and try again.'
  if (/25 MB|too large|size limit/i.test(message)) return 'This file is too large. Upload a CSV or XLSX file smaller than 25 MB.'
  if (/changed in another tab|revision|stale/i.test(message)) return 'The dataset changed in another tab. Refresh this page before trying again.'
  if (/connect to Transit Lab/.test(message)) return message
  if (/^This file contains recorded Actual Waiting Time/.test(message)) return message
  if (/unexpected categories|Unseen station|predictor schema|separate Bus|transport mode|Transport Mode|prediction time|future-window|Confirm |recorded passenger|Source_Audit|incompatible unit|must measure actual|classification rationale/i.test(message)) return message
  if (context === 'dataset') return "We couldn't read this file. Check the required columns, save it as CSV or XLSX, and try again."
  return "We couldn't complete the analysis. Check your data and saved settings, then try again."
}
