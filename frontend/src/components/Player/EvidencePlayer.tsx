type EvidenceRange = {
  start_sec: number
  end_sec: number
  reason: string
}

type StyleCard = {
  id: string
  title: string
  description: string
  evidence_ranges: EvidenceRange[]
}

type EvidencePlayerProps = {
  card: StyleCard | null
}

export function EvidencePlayer({ card }: EvidencePlayerProps) {
  if (!card) {
    return <p>选择一张风格卡片后，在这里查看证据片段。</p>
  }

  return (
    <div className="card-list">
      <h2>证据视图</h2>
      <div className="panel">
        <strong>{card.title}</strong>
        <p>{card.description}</p>
        {card.evidence_ranges.map((range) => (
          <div key={`${range.start_sec}-${range.end_sec}`}>
            <small>
              {range.start_sec}s - {range.end_sec}s · {range.reason}
            </small>
          </div>
        ))}
      </div>
    </div>
  )
}
