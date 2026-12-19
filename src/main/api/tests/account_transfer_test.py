import pytest
from sqlalchemy.orm import Session
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.transaction_crud import TransactionCrudDb as Transaction
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.account_deposit_response import AccountDepositResponse
from src.main.api.models.create_account_response import CreateAccountResponse


@pytest.mark.api
class TestAccountTransfer:
    def test_account_transfer_valid(
            self,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            account_transfer_request: AccountTransferRequest,
            funded_from_account: AccountDepositResponse,
            to_account: CreateAccountResponse,
            db_session: Session,
    ):
        expected_from_balance = funded_from_account.balance - account_transfer_request.amount
        expected_to_balance = to_account.balance + account_transfer_request.amount

        response = api_manager.user_steps.account_transfer(account_transfer_request, create_user_request)
        assert response.fromAccountIdBalance == pytest.approx(
            expected_from_balance, abs=0.001, rel=0
        )
        assert response.toAccountId == to_account.id
        assert response.fromAccountId == funded_from_account.id

        transaction_from_db = Transaction.get_transfer(
            db_session,
            funded_from_account.id,
            to_account.id,
            account_transfer_request.amount,
        )
        assert transaction_from_db is not None, 'Перевод не найден в БД'
        assert transaction_from_db.from_account_id == funded_from_account.id, 'Неверный счёт отправителя в БД'
        assert transaction_from_db.to_account_id == to_account.id, 'Неверный счёт получателя в БД'

        from_account_after_response = api_manager.user_steps.account_transactions(funded_from_account.id, create_user_request)
        assert from_account_after_response.balance == pytest.approx(
            expected_from_balance, abs=0.001, rel=0
        )

        to_account_after_response = api_manager.user_steps.account_transactions(to_account.id, create_user_request)
        assert to_account_after_response.balance == pytest.approx(
            expected_to_balance, abs=0.001, rel=0
        )

        account_from_db = Account.get_account_by_id(db_session, funded_from_account.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == pytest.approx(
            expected_from_balance, abs=0.001, rel=0
        ), 'Баланс отправителя в БД не соответствует ожидаемому после перевода'

        account_to_db = Account.get_account_by_id(db_session, to_account.id)
        assert account_to_db is not None, 'Счёт не найден в БД'
        assert account_to_db.balance == pytest.approx(
            expected_to_balance, abs=0.001, rel=0
        ), 'Баланс получателя в БД не соответствует ожидаемому после перевода'


    def test_account_transfer_invalid(
            self,
            api_manager: ApiManager,
            create_user_request: CreateUserRequest,
            transfer_request_low_amount: AccountTransferRequest,
            funded_from_account: AccountDepositResponse,
            to_account: CreateAccountResponse,
            db_session: Session,
    ):
        response = api_manager.user_steps.account_transfer_invalid(transfer_request_low_amount, create_user_request)
        assert response.json().get("error") == "Amount must be between 500 and 10000"

        from_account_after_response = api_manager.user_steps.account_transactions(funded_from_account.id, create_user_request)
        assert from_account_after_response.balance == funded_from_account.balance

        to_account_after_response = api_manager.user_steps.account_transactions(to_account.id, create_user_request)
        assert to_account_after_response.balance == to_account.balance

        account_from_db = Account.get_account_by_id(db_session, funded_from_account.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == funded_from_account.balance, 'Баланс отправителя в БД изменился после отклонённого перевода'

        account_to_db = Account.get_account_by_id(db_session, to_account.id)
        assert account_to_db is not None, 'Счёт не найден в БД'
        assert account_to_db.balance == to_account.balance, 'Баланс получателя в БД изменился после отклонённого перевода'
