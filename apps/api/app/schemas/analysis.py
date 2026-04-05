from pydantic import BaseModel


class AnalysisSummaryResponse(BaseModel):
    summary: str
    style_card_count: int
