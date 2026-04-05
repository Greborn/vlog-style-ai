import { useMemo, useState } from 'react'

import { DNAGrid } from '../components/Analysis/DNA_Grid'
import { SummaryPanel } from '../components/Analysis/SummaryPanel'
import { ImportForm } from '../components/Ingest/ImportForm'
import { EvidencePlayer } from '../components/Player/EvidencePlayer'
import { AnalysisLoader } from '../components/UI/AnalysisLoader'
import { createProject, createReferenceAnalysis, fetchJob, fetchReport } from '../services/api'
import { useProjectStore } from '../store/useProjectStore'

type EditorProps = {
  onBack: () => void
}

function sleep(ms: number) {
  return new Promise((resolve) => window.setTimeout(resolve, ms))
}

export default function Editor({ onBack }: EditorProps) {
  const {
    projectId,
    setProjectId,
    jobStatus,
    jobDetail,
    setJobState,
    summary,
    profile,
    cards,
    sceneAnalysis,
    resolvedSourceValue,
    setReport,
    error,
    setError,
  } = useProjectStore()
  const [selectedCardId, setSelectedCardId] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const selectedCard = useMemo(
    () => cards.find((card) => card.id === selectedCardId) ?? null,
    [cards, selectedCardId],
  )

  async function handleAnalyze(sourceValue: string) {
    setLoading(true)
    setError('')
    try {
      const project = projectId ? { project_id: projectId } : await createProject('Outdoor Vlog Reference')
      const nextProjectId = project.project_id as string
      setProjectId(nextProjectId)

      const job = await createReferenceAnalysis(nextProjectId, sourceValue)
      setJobState(job.job_id, job.status, job.detail)

      let currentStatus = job.status
      let currentDetail = job.detail ?? ''
      while (currentStatus !== 'succeeded' && currentStatus !== 'failed') {
        await sleep(400)
        const polledJob = await fetchJob(nextProjectId, job.job_id)
        currentStatus = polledJob.status
        currentDetail = polledJob.detail ?? ''
        setJobState(polledJob.job_id, polledJob.status, polledJob.detail)
      }

      if (currentStatus === 'failed') {
        throw new Error(currentDetail || '分析失败，请检查后端日志。')
      }

      const report = await fetchReport(nextProjectId)
      setReport(
        report.summary,
        report.style_dna.profile,
        report.style_dna.cards,
        report.scene_analysis ?? null,
        report.resolved_source_value ?? null,
      )
      setSelectedCardId(report.style_dna.cards[0]?.id ?? null)
    } catch (error) {
      const message = error instanceof Error ? error.message : '分析失败，请检查链接或后端日志。'
      setError(message)
      setJobState(null, 'failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="layout grid">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>风格分析工作台</h1>
        <button onClick={onBack}>返回</button>
      </div>
      <div className="grid grid-2">
        <section className="panel">
          <ImportForm onSubmit={handleAnalyze} disabled={loading} />
          {error ? (
            <div className="panel" style={{ marginTop: 16, borderColor: '#7f1d1d' }}>
              <strong>分析失败</strong>
              <p>{error}</p>
            </div>
          ) : null}
          {loading ? (
            <AnalysisLoader jobStatus={jobStatus} detail={jobDetail} />
          ) : (
            <>
              <SummaryPanel
                summary={summary}
                profile={profile}
                sceneAnalysis={sceneAnalysis}
                resolvedSourceValue={resolvedSourceValue}
              />
              <DNAGrid cards={cards} onSelect={setSelectedCardId} selectedCardId={selectedCardId} />
            </>
          )}
        </section>
        <section className="panel">
          <EvidencePlayer card={selectedCard} />
        </section>
      </div>
    </main>
  )
}
