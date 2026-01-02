# users/exceptions.py

class UserError(Exception):
    """
    Базовое исключение для ошибок домена Users.

    Каждое исключение имеет:
    - code: машинно-читаемый код (для API-ответов),
    - message: человеко-читаемое сообщение по умолчанию,
    - http_status: рекомендуемый HTTP-статус для ответа API.
    """

    code = "USER_ERROR"
    message = "User error"
    http_status = 400  # по умолчанию — "плохой запрос"

    def __init__(self, message: str | None = None):
        if message is not None:
            self.message = message
        super().__init__(self.message)

    def to_dict(self) -> dict:
        """
        Унифицированное тело ошибки для API-слоя.
        """
        return {
            "error": {
                "code": self.code,
                "message": self.message,
            }
        }


class UserAlreadyExistsError(UserError):
    code = "USER_ALREADY_EXISTS"
    message = "User with this email already exists"
    http_status = 400


class UserNotFoundError(UserError):
    code = "USER_NOT_FOUND"
    message = "User not found"
    http_status = 404


class UserInactiveError(UserError):
    code = "USER_INACTIVE"
    message = "User is inactive"
    http_status = 403


class UserOperationNotAllowedError(UserError):
    code = "USER_OPERATION_NOT_ALLOWED"
    message = "Operation is not allowed for this user"
    http_status = 403
