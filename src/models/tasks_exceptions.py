class TaskError(Exception):...

class EmptyTitleError(TaskError):
    def __init__(self, message: str = "Title can not be empty") -> None:
        super().__init__(message)

class TaskNotFoundError(TaskError):
    def __init__(self, message: str = "Task not found") -> None:
        super().__init__(message)

class PermissionDeniedError(TaskError):
    def __init__(self, message: str = "You have not got permission to check this task") -> None:
        super().__init__(message)

class InvalidDeadlineError(TaskError):
    def __init__(self, message: str = "Incorrect date") -> None:
        super().__init__(message)

class InvalidStatusError(TaskError):
    def __init__(self, message: str = "Invalid status") -> None:
        super().__init__(message)

class UserError(Exception):...
class LoginError(UserError):...
class PasswordError(UserError):...
class InvalidUserNameError(UserError):...
class UserAlreadyExistsError(UserError): ...
class UserNotFound(UserError):...