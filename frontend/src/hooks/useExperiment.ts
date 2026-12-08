import { useCallback, useEffect, useState } from 'react'
import { api, ApiError } from '../services/api'
import type { Experiment, ExperimentListItem, ResearchConfig } from '../types'

export function useExperiment() {
  const [experiment, setExperiment] = useState<Experiment | null>(null)
  const [experiments, setExperiments] = useState<ExperimentListItem[]>([])
  const [working, setWorking] = useState(false)
  const [operation, setOperation] = useState<'upload' | 'analyze' | 'saving' | null>(null)
  const [connecting, setConnecting] = useState(true)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [connected, setConnected] = useState(false)
  const accept = useCallback((s: Experiment) => {
    setExperiment(s)
    setExperiments(items => items.map(item => item.id === s.id ? {id: s.id, name: s.name, created: s.created, revision: s.revision, status: s.status, compatible:s.compatible, transport_mode:s.transport_mode} : item))
    localStorage.setItem('transit-experiment', s.id); setConnected(true)
  }, [])
  useEffect(() => {
    let alive = true
    api.list().then(async list => {
      if (!alive) return
      setExperiments(list); setConnected(true)
      const remembered = localStorage.getItem('transit-experiment')
      const id = list.find(s => s.id === remembered && s.compatible)?.id ?? list.find(s=>s.compatible)?.id
      if (id) { const result = await api.get(id); if (alive) accept(result) }
    }).catch(e => { if (alive) setError(e.message) }).finally(() => { if (alive) setConnecting(false) })
    return () => { alive = false }
  }, [accept])
  useEffect(() => {
    if (experiment?.status !== 'running') return
    // Poll the small status endpoint, and load the full results only once training ends. A busy hosted server
    // (one shared CPU) can briefly answer 502/503 or drop a request while it trains; keep waiting through that
    // and report a problem only after it has been unreachable for several minutes.
    let active = true
    let timer: ReturnType<typeof setTimeout> | undefined
    let failingSince = 0
    const check = async () => {
      try {
        const state = await api.status(experiment.id)
        failingSince = 0
        if (!active) return
        if (state.status !== 'running') {
          const s = await api.get(experiment.id)
          if (!active) return
          accept(s)
          if (s.status === 'error') setError(s.error || 'Training failed.')
          if (s.status === 'complete') setNotice('Experiment complete. Results and export files are ready.')
          if (s.status === 'partial') setNotice('Model trained. Train the remaining model to complete the comparison.')
          return
        }
      } catch (e) {
        if (!active) return
        const status = e instanceof ApiError ? e.status : 0
        if (status && status < 500) { setError(e instanceof Error ? e.message : 'Training failed.'); return }
        failingSince ||= Date.now()
        if (Date.now() - failingSince > 5 * 60_000) setError('The server has not answered for several minutes. Training may still finish; reopen this experiment later to check.')
      }
      if (active) timer = setTimeout(check, 3000)
    }
    timer = setTimeout(check, 2000)
    return () => { active = false; clearTimeout(timer) }
  }, [experiment?.id, experiment?.status, accept])
  const perform = async (task: () => Promise<void>, operation: 'upload' | 'analyze' | 'saving' = 'saving') => {
    setWorking(true); setOperation(operation); setError(''); setNotice('')
    try { await task() } catch (e) { setError(e instanceof Error ? e.message : 'The operation failed.'); throw e } finally { setWorking(false); setOperation(null) }
  }
  const upload = (file: File) => perform(async () => { accept(await api.upload(file)); setExperiments(await api.list()); setNotice('Dataset ready. Select Train & evaluate to continue.') }, 'upload')
  const select = (id: string) => perform(async () => accept(await api.get(id)))
  const cloudImport = (provider: 'google' | 'onedrive', url: string) => perform(async () => {
    accept(await api.cloudImport(provider, url)); setExperiments(await api.list())
    setNotice('Cloud dataset imported. Select Train & evaluate to continue.')
  }, 'upload')

  const configure = (config: ResearchConfig, approve = false) => perform(async () => {
    if (!experiment) return
    accept(await api.configure(experiment, config, approve)); setNotice('Settings saved as a new revision. Train the models again to update results.')
  })
  // Training has started once the server accepts the request; if the busy server then misses the follow-up
  // request, show the experiment as running and let the status check pick it up.
  const started = async (s: Experiment) => {
    try { accept(await api.get(s.id)) } catch { accept({...s, status: 'running', error: null}) }
  }
  const train = (selection: string) => perform(async () => {
    if (!experiment) return
    await api.train(experiment, selection); await started(experiment)
  })
  const analyze = (approve = false, retain = false, reason = '', declare = false) => perform(async () => {
    if (!experiment) return
    await api.analyze(experiment, approve, retain, reason, declare)
    await started(experiment)
  }, 'analyze')
  const review = (id: string, action: string, reason: string, corrections: Record<string, string | number>) => perform(async () => {
    if (!experiment) return
    accept(await api.review(experiment, id, action, reason, corrections)); setNotice('Review decision recorded. Previous model results have been cleared.')
  })
  return { experiment, experiments, operation, upload, cloudImport, select, configure, train, analyze, review, working, connecting, connected, busy: working || experiment?.status === 'running', error, notice, setError, setNotice }
}
export type Workspace = ReturnType<typeof useExperiment>
