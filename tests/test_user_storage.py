import pytest
from src.models.tasks_exceptions import UserAlreadyExistsError

class TestUserRepository:

    @pytest.mark.parametrize(
        "username, password_hash, user_id, telegram_id",
        [("Kirill", "password1", "1", None),
         ("Petya", "password2", "2", None),
         ("Vasya", "password3", "3", None),
         ("Nikolay", "password4", "4", None)])

    async def test_add_user(self, db_user_connection, username, password_hash, user_id, telegram_id):
        created_user = await db_user_connection.add_user(username, password_hash, user_id, telegram_id)
        assert created_user is not None
        assert created_user.username == username
        assert created_user.password_hash == password_hash
        assert created_user.user_id == user_id

    async def test_add_user_duplicate(self, db_user_connection):
        await db_user_connection.add_user("Kirill", "password1", "1", None)
        with pytest.raises(UserAlreadyExistsError):
            await db_user_connection.add_user("Kirill", "password2", "2", None)


    async def test_find_user_by_id(self, db_user_connection):
        await db_user_connection.add_user("Kirill", "password1", "1", None)
        await db_user_connection.add_user("Petya", "password2", "2", None)
        await db_user_connection.add_user("Vasya", "password3", "3", None)
        await db_user_connection.add_user("Nikolay", "password4", "4", None)
        created_user_1 = await db_user_connection.find_user_by_id("2")
        created_user_2 = await db_user_connection.find_user_by_id("4")
        created_user_not_existing = await db_user_connection.find_user_by_id("5")
        assert created_user_1 is not None
        assert created_user_2 is not None
        assert created_user_not_existing is None
        assert created_user_1.username == "Petya"
        assert created_user_1.password_hash == "password2"
        assert created_user_1.user_id == "2"
        assert created_user_2.username == "Nikolay"
        assert created_user_2.password_hash == "password4"
        assert created_user_2.user_id == "4"


    async def test_find_user_by_username(self, db_user_connection):
        await db_user_connection.add_user("Kirill", "password1", "1", None)
        await db_user_connection.add_user("Kirill228", "password2", "2", None)
        found_by_username = await db_user_connection.find_user_by_username("Kirill")
        user_not_found = await db_user_connection.find_user_by_username("Petya")
        assert found_by_username is not None
        assert found_by_username.username == "Kirill"
        assert found_by_username.user_id == "1"
        assert not found_by_username.username == "Kirill228"
        assert user_not_found is None

    @pytest.mark.parametrize(
        "user_id, expectation",
        [   ("1", True),
            ("2", False)])

    async def test_delete_user(self, db_user_connection, user_id, expectation):
        await db_user_connection.add_user("Kirill", "password1", "1", None)
        deleted_user = await db_user_connection.delete_user(user_id)
        if expectation:
            assert deleted_user is not None
            assert deleted_user.user_id == user_id
            assert await db_user_connection.find_user_by_id(deleted_user.user_id) is None
        else:
            assert deleted_user is None