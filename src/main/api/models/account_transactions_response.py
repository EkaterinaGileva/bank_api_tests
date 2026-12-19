from src.main.api.models.base_model import BaseModel


class AccountTransactionsResponse(BaseModel):
    id: int
    balance: float