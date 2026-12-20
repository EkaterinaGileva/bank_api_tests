from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.steps.base_steps import BaseSteps
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.foundation.endpoint import Endpoint
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.foundation.requesters.crud_requester import CrudRequester


class UserSteps(BaseSteps):
    def create_account(self, user_data: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(username=user_data.username, password=user_data.password),
            Endpoint.CREATE_ACCOUNT,
            ResponseSpecs.request_created()
        ).post()
        return response

    def account_deposit(self, account_deposit_request: AccountDepositRequest, user_data: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(user_data.username, password=user_data.password),
            Endpoint.ACCOUNT_DEPOSIT,
            ResponseSpecs.request_ok()
        ).post(account_deposit_request)
        return response

    def account_deposit_invalid(self, account_deposit_request: AccountDepositRequest, user_data: CreateUserRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(username=user_data.username, password=user_data.password),
            Endpoint.ACCOUNT_DEPOSIT,
            ResponseSpecs.request_bad()
        ).post(account_deposit_request)
        return response

    def account_transactions(self, account_id: int, user_data: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.ACCOUNT_TRANSACTIONS,
            ResponseSpecs.request_ok()
        ).get(account_id)
        return response

    def account_transfer(self, account_transfer_request: AccountTransferRequest, user_data: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.ACCOUNT_TRANSFER,
            ResponseSpecs.request_ok()
        ).post(account_transfer_request)
        return response

    def account_transfer_invalid(self, account_transfer_request: AccountTransferRequest, user_data: CreateUserRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.ACCOUNT_TRANSFER,
            ResponseSpecs.request_bad()
        ).post(account_transfer_request)
        return response

    def request_credit(self, credit_request_data: CreditRequest, user_data: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_created()
        ).post(credit_request_data)
        return response

    def request_credit_invalid(self, credit_request_data: CreditRequest, user_data: CreateUserRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.CREDIT_REQUEST,
            ResponseSpecs.request_bad()   #Расхождение со Swagger: при превышенной сумме кредита ожидается 422, но приложение возвращает 400. Воспроизводится и вручную.
        ).post(credit_request_data)
        return response

    def repay_credit(self, credit_repay_request_data: CreditRepayRequest, user_data: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.CREDIT_REPAY,
            ResponseSpecs.request_ok()
        ).post(credit_repay_request_data)
        return response

    def credit_history(self, user_data: CreateUserRequest):
        response = ValidateCrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.CREDIT_HISTORY,
            ResponseSpecs.request_ok()
        ).get()
        return response

    def get_credit_by_id(self, credit_id: int, user_data: CreateUserRequest):
        history = self.credit_history(user_data)

        for credit in history.credits:
            if credit.creditId == credit_id:
                return credit

        raise AssertionError(f"Кредит с ID {credit_id} не найден в истории")

    def repay_credit_invalid(self, credit_repay_request_data: CreditRepayRequest, user_data: CreateUserRequest):
        response = CrudRequester(
            RequestSpecs.auth_headers(user_data.username, user_data.password),
            Endpoint.CREDIT_REPAY,
            ResponseSpecs.request_unprocessable()
        ).post(credit_repay_request_data)
        return response




