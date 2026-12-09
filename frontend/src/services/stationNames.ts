import NAMES from '../data/stationNames.json'

// Display only: the models and saved runs keep the original category value
// (e.g. "MTA Bus Stop 204074"), because the coefficients are keyed on it.
// Names come from the MTA subway station crosswalk (by complex) and the public
// MTA bus GTFS stops.txt; stops missing from both still show their code.
const names = NAMES as Record<string, string>

export function stationName(value: unknown): string | null {
  return names[String(value ?? '').trim()] ?? null
}

export function stationCode(value: unknown): string {
  return String(value ?? '').replace(/^MTA Subway Complex /, 'Complex ').replace(/^MTA Bus Stop /, 'Stop ')
}

/** "Church Av (Complex 44)" or the original value when no name is known. */
export function stationLabel(value: unknown): string {
  const name = stationName(value)
  return name ? `${name} (${stationCode(value)})` : String(value ?? '')
}
