# tests/identity/test_identity_services.py

import pytest
from django.contrib.auth import get_user_model

from config.identity import services, exceptions
from config.identity.models import Organization, OrganizationMember

User = get_user_model()


@pytest.mark.django_db
def test_create_organization_creates_org_and_owner_member():
    """
    create_organization:
    - создаёт запись Organization,
    - создаёт OrganizationMember с ролью "owner" для переданного пользователя.
    """
    owner = User.objects.create_user(
        email="owner@example.com",
        password="ownerpass",
    )

    org = services.create_organization(name="My First Org", owner=owner)

    # Организация создана
    assert Organization.objects.count() == 1
    assert org.name == "My First Org"

    # Владелец добавлен как участник с ролью "owner"
    member = OrganizationMember.objects.get(org=org, user=owner)
    assert member.role == "owner"


@pytest.mark.django_db
def test_add_member_creates_member_with_default_role_member():
    """
    add_member:
    - добавляет пользователя в org,
    - по умолчанию роль "member".
    """
    owner = User.objects.create_user(
        email="owner2@example.com",
        password="ownerpass",
    )
    user = User.objects.create_user(
        email="user@example.com",
        password="userpass",
    )

    org = services.create_organization(name="Org With Members", owner=owner)

    member = services.add_member(org=org, user=user)

    assert OrganizationMember.objects.filter(org=org, user=user).count() == 1
    assert member.role == "member"


@pytest.mark.django_db
def test_add_member_raises_if_duplicate_in_same_org():
    """
    Нельзя дважды добавить одного и того же пользователя в одну и ту же org.
    Второй вызов add_member должен бросить доменное исключение
    OrgMemberAlreadyExistsError.
    """
    owner = User.objects.create_user(
        email="owner3@example.com",
        password="ownerpass",
    )
    user = User.objects.create_user(
        email="dupe@example.com",
        password="userpass",
    )

    org = services.create_organization(name="Org For Duplicates", owner=owner)

    services.add_member(org=org, user=user)

    with pytest.raises(exceptions.OrgMemberAlreadyExistsError):
        services.add_member(org=org, user=user)


@pytest.mark.django_db
def test_change_member_role_updates_role():
    """
    change_member_role:
    - меняет роль участника в рамках org,
    - сохраняет в базе.
    """
    owner = User.objects.create_user(
        email="owner4@example.com",
        password="ownerpass",
    )
    user = User.objects.create_user(
        email="member@example.com",
        password="userpass",
    )

    org = services.create_organization(name="Org For Role Change", owner=owner)
    member = services.add_member(org=org, user=user)

    assert member.role == "member"

    services.change_member_role(org=org, user=user, new_role="admin")

    member.refresh_from_db()
    assert member.role == "admin"
