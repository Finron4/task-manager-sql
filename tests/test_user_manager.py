from contextlib import nullcontext as does_not_raise
from src.models.tasks_exceptions import PasswordError, InvalidUserNameError, UserAlreadyExistsError, UserNotFound, LoginError
from src.user.user_manager import UserManager
import pytest

class TestUserManager:

    @pytest.mark.parametrize(
        'username, password, expected',
        [   ("Cool Man", "1234567890", does_not_raise()),
            ("", "1234567890", pytest.raises(InvalidUserNameError)),
            ("Fin", "1234567890", pytest.raises(InvalidUserNameError)),
            ("Cool Man", "", pytest.raises(PasswordError)),
            ("Cool Man", "123456", pytest.raises(PasswordError)),
            ("User", "1234567890", pytest.raises(UserAlreadyExistsError)),
            ("Finr", "1234567890", does_not_raise()),
            ])

    async def test_register_user(self, user_manager: UserManager, username:str , password: str, expected):
        await user_manager.register_new_user("User", "123454321")
        with expected:
            user = await user_manager.register_new_user(username, password)
            assert user.username == username

    @pytest.mark.parametrize(
        'username, password, expected',
        [   ("User1", "123454321", does_not_raise()),
            ("User2", "12567890", pytest.raises(LoginError)),
            ("", "1234567890", pytest.raises(InvalidUserNameError)),
            ("", "", pytest.raises(InvalidUserNameError)),
            ("User2", "1234567890", does_not_raise()),
            ("Finr", "1234567890", pytest.raises(UserNotFound)),
            ])

    async def test_login(self, user_manager: UserManager, username: str, password: str, expected):
        await user_manager.register_new_user("User1", "123454321")
        await user_manager.register_new_user("User2", "1234567890")
        with expected:
            user = await user_manager.login(username, password)
            assert user.username == username

    async def test_delete_user(self, user_manager: UserManager):
        user1 = await user_manager.register_new_user("User1", "123454321")
        user2 = await user_manager.register_new_user("User2", "1234567890")
        deleted = await user_manager.delete_user(user1.user_id)
        assert await user_manager.storage.find_user_by_id(user1.user_id) is None
        assert await user_manager.storage.find_user_by_id(user2.user_id) is not None
        assert deleted.user_id == user1.user_id

    async def test_delete_non_existent_user(self, user_manager: UserManager):
        with pytest.raises(UserNotFound):
            await user_manager.delete_user("non-existent-id")