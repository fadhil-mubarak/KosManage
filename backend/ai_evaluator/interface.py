
from abc import ABC, abstractmethod


class IAIEvaluator(ABC):
    """
    Abstract Interface untuk AI Evaluator KosManage.

    Setiap evaluator wajib menyediakan metode evaluate().
    """

    @abstractmethod
    def evaluate(self, isi_keluhan: str) -> dict:
        """
        Mengevaluasi keluhan penghuni.

        Mengembalikan hasil evaluasi dalam bentuk dictionary.
        """
        pass
