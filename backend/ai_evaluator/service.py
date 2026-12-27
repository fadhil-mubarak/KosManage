from backend.ai_evaluator.interface import IAIEvaluator
from backend.ai_evaluator.mock_evaluator import MockAIEvaluator
from backend.ai_evaluator.schemas import EvaluasiKeluhan


class AIEvaluationService:
    def __init__(self, evaluator: IAIEvaluator):
        self.evaluator = evaluator

    def evaluate(self, isi_keluhan: str) -> dict:
        hasil = self.evaluator.evaluate(isi_keluhan)

        hasil_valid = EvaluasiKeluhan.model_validate(hasil)

        return hasil_valid.model_dump()


def get_ai_evaluation_service():
    return AIEvaluationService(MockAIEvaluator())