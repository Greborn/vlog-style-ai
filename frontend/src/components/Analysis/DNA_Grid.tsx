import { DNACard } from './DNA_Card'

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

type GridProps = {
  cards: StyleCard[]
  selectedCardId: string | null
  onSelect: (cardId: string) => void
}

export function DNAGrid({ cards, selectedCardId, onSelect }: GridProps) {
  if (!cards.length) {
    return <p>还没有分析结果，先提交一个参考片。</p>
  }

  return (
    <div className="card-list" style={{ marginTop: 16 }}>
      <h2>风格 DNA 卡片</h2>
      {cards.map((card) => (
        <DNACard key={card.id} card={card} selected={card.id === selectedCardId} onSelect={onSelect} />
      ))}
    </div>
  )
}
