from src.main.api.models.base_model import BaseModel


class CreditResponse(BaseModel):
    id: int # Swagger описывает accountId, но приложение возвращает id.
# В модели CreditResponse и проверке использую id по фактическому ответу.
    amount: float
    termMonths: int
    balance: float
    creditId: int