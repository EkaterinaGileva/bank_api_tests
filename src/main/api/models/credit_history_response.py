from src.main.api.models.base_model import BaseModel
from typing import List


class Credit(BaseModel):
    creditId: int
    accountId: int
    balance: float


class CreditHistoryResponse(BaseModel):
    credits: List[Credit]