import pytest


@pytest.fixture
def credit_response(api_manager, credit_request_data, create_credit_user_request):
    response = api_manager.user_steps.request_credit(credit_request_data, create_credit_user_request)
    return response

