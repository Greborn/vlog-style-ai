type EvidenceRange = {
  start_sec: number
  end_sec: number
  reason: string
}

type StyleCard = {
  id: string
  title: string
  dimension: string
  score: number
  description: string
  evidence_ranges: EvidenceRange[]
  default_selected: boolean
}

type CardProps = {
  card: StyleCard
  selected: boolean
  onSelect: (cardId: string) => void
}

export function DNACard({ card, selected, onSelect }: CardProps) {
  return (
    <button
      type="button"
      className="panel"
      style={{ textAlign: 'left', borderColor: selected ? '#60a5fa' : '#2a2f3a' }}
      onClick={() => onSelect(card.id)}
    >
      <strong>{card.title}</strong>
      <p>{card.description}</p>
      <small>{card.dimension} · 置信度 {Math.round(card.score * 100)}%</small>
    </button>
  )
}
