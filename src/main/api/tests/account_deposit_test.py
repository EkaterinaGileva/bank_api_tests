import pytest
from sqlalchemy.orm import Session
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.account_deposit_request import AccountDepositRequest


@pytest.mark.api
class TestAccountDeposit:
    def test_account_deposit_valid(
            self,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account: CreateAccountResponse,
            account_deposit_request: AccountDepositRequest,
            db_session: Session,
    ):
        expected_balance = create_account.balance + account_deposit_request.amount

        response = api_manager.user_steps.account_deposit(account_deposit_request, create_user_request)
        assert response.balance == expected_balance
        assert response.id == account_deposit_request.accountId

        account_after_response = api_manager.user_steps.account_transactions(account_deposit_request.accountId, create_user_request)
        assert account_after_response.balance == expected_balance
        assert account_after_response.id == account_deposit_request.accountId

        account_from_db = Account.get_account_by_id(db_session, response.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == expected_balance, 'Баланс счёта в БД не соответствует ожидаемому после пополнения'

    def test_account_deposit_invalid(
            self,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            create_account: CreateAccountResponse,
            account_deposit_request: AccountDepositRequest,
            db_session: Session,
    ):
        account_deposit_request.amount = 900

        response = api_manager.user_steps.account_deposit_invalid(account_deposit_request, create_user_request)
        assert response.json()["error"] == "Amount must be between 1000 and 9000"

        account_after_response = api_manager.user_steps.account_transactions(account_deposit_request.accountId, create_user_request)
        assert account_after_response.balance == create_account.balance

        account_from_db = Account.get_account_by_id(db_session, create_account.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == create_account.balance, 'Баланс счёта в БД изменился после отклонённого пополнения'



