import pytest
from src.main.api.models.login_user_request import LoginUserRequest


@pytest.mark.api
class TestUserLogin:
    def test_login_admin(self, api_manager):
        login_user_request = LoginUserRequest(username="admin", password="123456")

        response = api_manager.admin_steps.login_user(login_user_request)
        assert login_user_request.username == response.user.username, 'Имя администратора не совпадает с именем из запроса'
        assert response.user.role == "ROLE_ADMIN", 'Роль авторизованного пользователя не соответствует роли администратора'

    def test_login_user(self, api_manager, create_user_request):
        response = api_manager.admin_steps.login_user(create_user_request)
        assert create_user_request.username == response.user.username, 'Имя пользователя не совпадает с именем из запроса'
        assert response.user.role == "ROLE_USER", 'Роль авторизованного пользователя не соответствует роли обычного пользователя'