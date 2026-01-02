# config/identity/exceptions.py

from __future__ import annotations


class IdentityError(Exception):
    """
    Базовое исключение для домена Identity & Orgs.

    Каждое исключение имеет:
    - code: машинно-читаемый код (для API-ответов),
    - message: человеко-читаемое сообщение по умолчанию.

    Эти поля удобно использовать в DRF-обработчике ошибок:
    {
      "error": {
        "code": "...",
        "message": "..."
      }
    }
    """

    code = "IDENTITY_ERROR"
    message = "Identity error"

    def __init__(self, message: str | None = None):
        if message is not None:
            self.message = message
        super().__init__(self.message)


class OrgMemberAlreadyExistsError(IdentityError):
    """
    Попытка добавить пользователя в организацию,
    в которой он уже является участником.
    """

    code = "ORG_MEMBER_ALREADY_EXISTS"
    message = "Member already exists in this organization"


class OrgRoleInvalidError(IdentityError):
    """
    Передана некорректная роль участника организации.
    """

    code = "ORG_ROLE_INVALID"
    message = "Invalid organization member role"


class OrgMemberNotFoundError(IdentityError):
    """
    Участник организации не найден (org + user).
    """

    code = "ORG_MEMBER_NOT_FOUND"
    message = "Organization member not found"
