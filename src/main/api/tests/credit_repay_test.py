import pytest
from sqlalchemy.orm import Session
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_response import CreditResponse
from src.main.api.classes.api_manager import ApiManager
from src.main.api.db.crud.account_crud import AccountCrudDb as Account
from src.main.api.db.crud.credit_crud import CreditCrudDb as Credit
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.utils.helpers import sub_amount, get_credit_balance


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
        response = api_manager.user_steps.repay_credit(
            credit_repay_request_data,
            create_credit_user_request
        )
        assert response.creditId == credit_repay_request_data.creditId, (
            'ID погашенного кредита не совпадает с ID из запроса'
        )
        assert response.amountDeposited == credit_repay_request_data.amount, (
            'Сумма погашения кредита не совпадает с суммой из запроса'
        )

        expected_balance = sub_amount(credit_response.balance, credit_repay_request_data.amount)

        account_after_response = api_manager.user_steps.account_transactions(
            credit_account.id,
            create_credit_user_request
        )
        assert account_after_response.balance == expected_balance, (
            'Баланс счёта после погашения кредита не соответствует ожидаемому'
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        assert account_from_db is not None, 'Счёт не найден в БД'
        assert account_from_db.balance == expected_balance, (
            'Баланс счёта в БД после погашения кредита не совпадает с ожидаемым'
        )

        credit_from_db = Credit.get_credit_by_id(db_session, credit_repay_request_data.creditId)
        assert credit_from_db is not None, 'Кредит не найден в БД'
        assert credit_from_db.balance == 0, (
            'Остаток кредита в БД после полного погашения не равен нулю'
        )
        assert credit_from_db.amount == credit_response.amount, (
            'Сумма кредита в БД не совпадает с первоначальной суммой кредита'
        )
        assert credit_from_db.term_months == credit_response.termMonths, (
            'Срок кредита в БД не совпадает с первоначальным сроком кредита'
        )

        credit = api_manager.user_steps.get_credit_by_id(
            credit_response.creditId,
            create_credit_user_request
        )
        assert credit.accountId == credit_account.id, 'Кредит привязан не к тому счёту'
        assert credit.balance == 0, (
            'Остаток кредита после полного погашения не равен нулю'
        )

    def test_credit_repay_invalid(
            self,
            api_manager: ApiManager,
            credit_repay_request_low_amount: CreditRepayRequest,
            create_credit_user_request: CreateUserRequest,
            credit_account: CreateAccountResponse,
            credit_response: CreditResponse,
            db_session: Session,
    ):
        expected_credit_balance = get_credit_balance(credit_response.amount)

        response = api_manager.user_steps.repay_credit_invalid(
            credit_repay_request_low_amount,
            create_credit_user_request
        )
        assert response.json().get("error") == (
            f"The amount is not enough. Credit balance: {int(expected_credit_balance)}"
        ), 'Текст ошибки при недостаточной сумме для погашения кредита не совпадает'

        account_after_response = api_manager.user_steps.account_transactions(
            credit_account.id,
            create_credit_user_request
        )
        assert account_after_response.balance == credit_response.balance, (
            'Баланс счёта изменился после отклонённого погашения кредита'
        )

        account_from_db = Account.get_account_by_id(db_session, credit_account.id)
        assert account_from_db is not None, 'Счет не найден в БД'
        assert account_from_db.balance == credit_response.balance, (
            'Баланс счёта в БД изменился после отклонённого погашения кредита'
        )

        credit = api_manager.user_steps.get_credit_by_id(
            credit_response.creditId,
            create_credit_user_request
        )
        assert credit.creditId == credit_response.creditId, (
            'ID кредита не совпадает с ID выданного кредита'
        )
        assert credit.accountId == credit_account.id, 'Кредит привязан не к тому счёту'
        assert credit.balance == expected_credit_balance, (
            'Остаток кредита изменился после отклонённого погашения'
        )

        credit_from_db = Credit.get_credit_by_id(db_session, credit_response.creditId)
        assert credit_from_db is not None, 'Кредит не найден в БД'
        assert credit_from_db.account_id == credit_account.id, (
            'Кредит в БД привязан не к тому счёту'
        )
        assert credit_from_db.balance == expected_credit_balance, (
            'Остаток кредита в БД изменился после отклонённого погашения'
        )










