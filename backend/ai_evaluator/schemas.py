from typing import Literal
from pydantic import BaseModel, Field


class GradingSummary(BaseModel):
    grade: Literal["A", "B", "C", "D"]
    similarity_score: float = Field(ge=0.0, le=1.0)
    notes: str


class EvaluasiKeluhan(BaseModel):
    keluhan: str
    kategori: str
    prioritas: str
    rekomendasi: str
    grading: GradingSummary