import pytest
from sqlalchemy.orm import Session
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_response import CreditResponse
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.models.create_account_response import CreateAccountResponse


@pytest.mark.api
class TestCreditRepay:
    def test_credit_repay_valid(
            self,
            api_manager: ApiManager,
            credit_repay_request_data: CreditRepayRequest,
            create_credit_user_request: CreateUserRequest,
            credit_account: CreateAccountResponse,
            credit_response: CreditResponse,
            db_session: Session,
    ):
        response = api_manager.user_steps.repay_credit(credit_repay_request_data, create_credit_user_request)
        assert response.creditId == credit_repay_request_data.creditId
        assert response.amountDeposited == credit_repay_request_data.amount

        expected_balance = credit_response.balance - credit_repay_request_data.amount
        account_after_response = api_manager.user_steps.account_transactions(credit_account.id, create_credit_user_request)
        assert account_after_response.balance == expected_balance

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == expected_balance, 'Баланс счёта в БД не совпадает'

        credit_from_db = Credit.get_credit_by_id(db_session, credit_repay_request_data.creditId)
        assert credit_from_db is not None, 'Кредит не найден в БД'
        assert credit_from_db.balance == 0, 'Остаток кредита не совпадает'
        assert credit_from_db.amount == credit_response.amount, 'Сумма кредита не совпадает'
        assert credit_from_db.term_months == credit_response.termMonths, "Срок кредита не совпадает"

        credit = api_manager.user_steps.get_credit_by_id(credit_response.creditId, create_credit_user_request)
        assert credit.accountId == credit_account.id
        assert credit.balance == 0

    def test_credit_repay_invalid(
            self,
            api_manager: ApiManager,
            credit_repay_request_low_amount: CreditRepayRequest,
            create_credit_user_request: CreateUserRequest,
            credit_account: CreateAccountResponse,
            credit_response: CreditResponse,
            db_session: Session,
    ):
        response = api_manager.user_steps.repay_credit_invalid(credit_repay_request_low_amount, create_credit_user_request)
        assert response.json().get("error") == (
            f"The amount is not enough. Credit balance: {-int(credit_response.amount)}"
        )

        account_after_response = api_manager.user_steps.account_transactions(credit_account.id, create_credit_user_request)
        assert account_after_response.balance == credit_response.balance

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        assert account_from_db is not None, 'Счет не найден в БД'
        assert account_from_db.balance == credit_response.balance

        credit = api_manager.user_steps.get_credit_by_id(credit_response.creditId, create_credit_user_request)
        assert credit.creditId == credit_response.creditId
        assert credit.accountId == credit_account.id
        assert credit.balance == -credit_response.amount

        credit_from_db = Credit.get_credit_by_id(db_session, credit_response.creditId)
        assert credit_from_db is not None
        assert credit_from_db.account_id == credit_account.id
        assert credit_from_db.balance == -credit_response.amount










