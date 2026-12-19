import pytest


@pytest.fixture
def account_factory(api_manager):
    def create(user_data):
        return api_manager.user_steps.create_account(user_data)
    return create


@pytest.fixture
def create_account(account_factory, create_user_request):
    return account_factory(create_user_request)


@pytest.fixture
def credit_account(account_factory, create_credit_user_request):
    return account_factory(create_credit_user_request)


@pytest.fixture
def funded_from_account(api_manager, account_deposit_request, create_user_request):
    response = api_manager.user_steps.account_deposit(account_deposit_request, create_user_request)
    return response


@pytest.fixture
def to_account(account_factory, create_user_request):
    return account_factory(create_user_request)




