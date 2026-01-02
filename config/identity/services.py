# config/identity/services.py

from __future__ import annotations

from django.db import transaction, IntegrityError
from django.core.exceptions import ObjectDoesNotExist

from .models import Organization, OrganizationMember
from . import exceptions


# Допустимый набор ролей участника организации.
# В будущем можно вынести в настройки/константы или модель словаря.
ALLOWED_ROLES: set[str] = {"owner", "admin", "member"}


@transaction.atomic
def create_organization(*, name: str, owner) -> Organization:
    """
    Создаёт организацию и добавляет владельца (owner) как участника с ролью "owner".

    Контракт (по identity.md):
    - создаётся запись Organization;
    - создаётся связанная запись OrganizationMember (org, owner, role="owner").

    Параметры:
        name: название новой организации.
        owner: пользователь (CustomUser), который станет владельцем организации.

    Возвращает:
        созданный экземпляр Organization.
    """
    org = Organization.objects.create(name=name)

    # Владелец сразу становится участником с ролью "owner".
    OrganizationMember.objects.create(
        org=org,
        user=owner,
        role="owner",
    )

    return org


@transaction.atomic
def add_member(*, org: Organization, user, role: str = "member") -> OrganizationMember:
    """
    Добавляет участника в организацию.

    Инварианты:
    - один пользователь не может дублироваться в одной org;
      при попытке дубликата кидаем OrgMemberAlreadyExistsError.
    - роль должна быть в ALLOWED_ROLES, иначе OrgRoleInvalidError.

    Параметры:
        org: организация, в которую добавляем участника.
        user: пользователь (CustomUser), которого добавляем.
        role: роль участника, по умолчанию "member".

    Возвращает:
        созданный OrganizationMember.
    """
    if role not in ALLOWED_ROLES:
        raise exceptions.OrgRoleInvalidError(f"Invalid role: {role!r}")

    # Явная проверка на дубликат, чтобы вместо IntegrityError выбросить
    # доменное исключение с понятным кодом.
    if OrganizationMember.objects.filter(org=org, user=user).exists():
        raise exceptions.OrgMemberAlreadyExistsError()

    try:
        member = OrganizationMember.objects.create(
            org=org,
            user=user,
            role=role,
        )
    except IntegrityError:
        # На случай, если уникальное ограничение сработало раньше,
        # дублируем поведение через доменное исключение.
        raise exceptions.OrgMemberAlreadyExistsError()

    return member


@transaction.atomic
def change_member_role(*, org: Organization, user, new_role: str) -> OrganizationMember:
    """
    Меняет роль участника в рамках организации.

    Инварианты:
    - new_role должна быть валидной ролью (из ALLOWED_ROLES),
      иначе OrgRoleInvalidError.
    - если участник (org, user) не найден — OrgMemberNotFoundError.

    Параметры:
        org: организация, в которой меняем роль.
        user: пользователь, чью роль меняем.
        new_role: новая роль ("owner" / "admin" / "member" и т.п.).

    Возвращает:
        обновлённый OrganizationMember.
    """
    if new_role not in ALLOWED_ROLES:
        raise exceptions.OrgRoleInvalidError(f"Invalid role: {new_role!r}")

    try:
        member = OrganizationMember.objects.get(org=org, user=user)
    except ObjectDoesNotExist:
        raise exceptions.OrgMemberNotFoundError()

    # Если роль уже такая же — можно сделать no-op, но тесты ожидают
    # просто корректного сохранения, без лишней логики.
    member.role = new_role
    member.save(update_fields=["role"])

    return member
