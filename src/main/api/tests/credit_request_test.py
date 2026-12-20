import pytest
from sqlalchemy.orm import Session
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.classes.api_manager import ApiManager
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.utils.helpers import add_amount, get_credit_balance


@pytest.mark.api
class TestCreditRequest:
    def test_credit_request_valid(
            self,
            api_manager: ApiManager,
            credit_account: CreateAccountResponse,
            credit_request_data: CreditRequest,
            create_credit_user_request: CreateUserRequest,
            db_session: Session,
    ):
        expected_balance = add_amount(credit_account.balance, credit_request_data.amount)

        response = api_manager.user_steps.request_credit(
            credit_request_data,
            create_credit_user_request
        )
        assert response.balance == expected_balance, (
            'Баланс счёта после получения кредита не соответствует ожидаемому'
        )
        assert response.amount == credit_request_data.amount, (
            'Сумма кредита не совпадает с суммой из запроса'
        )
        assert response.termMonths == credit_request_data.termMonths, (
            'Срок кредита не совпадает со сроком из запроса'
        )
        assert response.id == credit_request_data.accountId, (
            'ID счёта не совпадает с ID из запроса на получение кредита'
        )

        account_after_response = api_manager.user_steps.account_transactions(
            credit_account.id,
            create_credit_user_request
        )
        assert account_after_response.balance == expected_balance, (
            'Баланс счёта при повторном запросе не соответствует ожидаемому'
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == expected_balance, (
            'Баланс счёта в БД не соответствует ожидаемому после получения кредита'
        )

        credit_from_db = Credit.get_credit_by_id(db_session, response.creditId)
        assert credit_from_db is not None, 'Кредит не найден в БД'
        assert credit_from_db.amount == credit_request_data.amount, (
            'Сумма кредита в БД не совпадает с суммой из запроса'
        )
        assert credit_from_db.term_months == credit_request_data.termMonths, (
            'Срок кредита в БД не совпадает со сроком в запросе'
        )
        assert credit_from_db.account_id == response.id, 'Кредит привязан не к тому счёту'
        assert credit_from_db.balance == get_credit_balance(credit_request_data.amount), (
            'Остаток кредита в БД не совпадает с суммой кредита'
        )

    def test_credit_request_invalid(
            self,
            api_manager: ApiManager,
            create_credit_user_request: CreateUserRequest,
            credit_account: CreateAccountResponse,
            credit_request_high_amount: CreditRequest,
            db_session: Session,
    ):
        response = api_manager.user_steps.request_credit_invalid(
            credit_request_high_amount,
            create_credit_user_request
        )
        assert response.json().get("error") == "Amount must be between 5000 and 15000", (
            'Текст ошибки при некорректной сумме кредита не совпадает'
        )

        credit_history = api_manager.user_steps.credit_history(create_credit_user_request)
        assert not credit_history.credits, 'После отказа кредит появился в истории'

        account_after_response = api_manager.user_steps.account_transactions(
            credit_account.id,
            create_credit_user_request
        )
        assert account_after_response.balance == credit_account.balance, (
            'Баланс счёта изменился после отклонённого запроса на кредит'
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == credit_account.balance, (
            'Баланс счёта в БД изменился после отклонённого запроса на кредит'
        )











