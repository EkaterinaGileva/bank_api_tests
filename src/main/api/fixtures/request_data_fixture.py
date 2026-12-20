import pytest
from src.main.api.models.credit_repay_request import CreditRepayRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.account_deposit_request import AccountDepositRequest
from src.main.api.models.account_transfer_request import AccountTransferRequest


@pytest.fixture
def account_deposit_request(create_account):
    deposit_request = RandomModelGenerator.generate(AccountDepositRequest)
    deposit_request.accountId = create_account.id
    return deposit_request


@pytest.fixture
def deposit_request_low_amount(create_account):
    constraints = {
        "amount": {"min": 1, "max": 999}
    }
    deposit_request = RandomModelGenerator.generate(AccountDepositRequest, constraints=constraints)
    deposit_request.accountId = create_account.id
    return deposit_request


@pytest.fixture
def account_transfer_request(funded_from_account, to_account):
    max_amount = min(funded_from_account.balance, 10000)
    constraints = {
        "amount": {"min": 500, "max": max_amount}
    }
    transfer_request = RandomModelGenerator.generate(
        AccountTransferRequest, constraints=constraints
    )
    transfer_request.fromAccountId = funded_from_account.id
    transfer_request.toAccountId = to_account.id
    return transfer_request


@pytest.fixture
def transfer_request_low_amount(funded_from_account, to_account):
    max_amount = min(funded_from_account.balance, 499)
    constraints = {
        "amount": {"min": 1, "max": max_amount}
    }
    transfer_request = RandomModelGenerator.generate(
        AccountTransferRequest, constraints=constraints
    )
    transfer_request.fromAccountId = funded_from_account.id
    transfer_request.toAccountId = to_account.id
    return transfer_request


@pytest.fixture
def credit_request_data(credit_account):
    credit_request = RandomModelGenerator.generate(CreditRequest)
    credit_request.accountId = credit_account.id
    return credit_request


@pytest.fixture
def credit_request_high_amount(credit_account):
    constraints = {
        "amount": {"min": 15001, "max": 20000 }
    }
    credit_request = RandomModelGenerator.generate(CreditRequest, constraints=constraints)
    credit_request.accountId = credit_account.id
    return credit_request


@pytest.fixture
def credit_repay_request_data(credit_response, credit_account):
    repay_request = RandomModelGenerator.generate(CreditRepayRequest)
    repay_request.creditId = credit_response.creditId
    repay_request.accountId = credit_account.id
    repay_request.amount = credit_response.amount
    return repay_request


@pytest.fixture
def credit_repay_request_low_amount(credit_response, credit_account):
    constraints = {
        "amount": {"min": 1, "max":credit_response.amount - 0.01}
    }
    repay_request = RandomModelGenerator.generate(CreditRepayRequest, constraints=constraints)
    repay_request.creditId = credit_response.creditId
    repay_request.accountId = credit_account.id
    return repay_request