from dataclasses import dataclass


@dataclass
class StyleCardModel:
    id: str
    title: str
    dimension: str
    score: float
