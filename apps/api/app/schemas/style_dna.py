from pydantic import BaseModel


class EvidenceRange(BaseModel):
    start_sec: int
    end_sec: int
    reason: str


class StyleCard(BaseModel):
    id: str
    title: str
    dimension: str
    score: float
    description: str
    evidence_ranges: list[EvidenceRange]
    default_selected: bool


class StyleDNAResponse(BaseModel):
    profile: dict
    cards: list[StyleCard]
