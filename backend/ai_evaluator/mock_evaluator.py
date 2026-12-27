from backend.ai_evaluator.interface import IAIEvaluator
from backend.ai_evaluator.evaluator import evaluasi_keluhan
from backend.ai_evaluator.schemas import EvaluasiKeluhan


class MockAIEvaluator(IAIEvaluator):
    """
    Implementasi evaluator simulasi untuk menganalisis keluhan penghuni.
    """

    def evaluate(self, isi_keluhan: str) -> dict:
        hasil = evaluasi_keluhan(isi_keluhan)

        hasil_valid = EvaluasiKeluhan(
            keluhan=hasil["keluhan"],
            kategori=hasil["kategori"],
            prioritas=hasil["prioritas"],
            rekomendasi=hasil["rekomendasi"],
            grading={
                "grade": "A",
                "similarity_score": 0.95,
                "notes": "Hasil evaluasi berdasarkan aturan analisis keluhan."
            }
        )

        return hasil_valid.model_dump()