from src.models.tasks_exceptions import UserError
from src.user.user import User
from user.user_manager import UserManager
from src.utilis.id_generator import GenerateID

def print_menu_auth():
    print(f"Authorization Menu\n")
    print(f"'1' - Register")
    print(f"'2' - Log in")
    print(f"'0' - Exit\n")


async def authorization_menu(user_manager: UserManager) -> User | None:
    print_menu_auth()
    while True:
        choice = input("Enter your choice: ")
        try:
            match choice:
                case "1":
                    username = input("Coin your username: ")
                    password = input("Coin your password: ")
                    user_id = GenerateID.generate_random_id()
                    new_user = await user_manager.register_new_user(username, password, user_id)
                    return new_user

                case "2":
                    username = input("Enter your username: ")
                    password = input("Enter your password: ")
                    user = await user_manager.login(username, password)
                    return user

                case "0":
                    print("Thank you for choosing our application!")
                    return None

                case _:
                    print("Invalid input")

        except (UserError, ValueError) as e:
            print(e)
            continue
