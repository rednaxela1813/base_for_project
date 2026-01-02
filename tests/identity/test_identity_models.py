# tests/identity/test_models.py

import uuid

import pytest
from django.contrib.auth import get_user_model

from config.identity.models import Organization, OrganizationMember

User = get_user_model()


@pytest.mark.django_db
def test_organization_has_public_id_and_str():
    """
    Organization:
    - при создании получает public_id (UUID),
    - __str__ возвращает name.
    """
    org = Organization.objects.create(name="My First Org")

    assert org.public_id is not None
    assert isinstance(org.public_id, uuid.UUID)
    assert str(org) == "My First Org"


@pytest.mark.django_db
def test_organization_default_status_is_active():
    """
    По умолчанию организация активна (status='active').
    """
    org = Organization.objects.create(name="Active Org")

    assert org.status == Organization.Status.ACTIVE


@pytest.mark.django_db
def test_member_unique_per_org_and_user():
    """
    Один пользователь не может дублироваться в одной org.
    Т.е. (org, user) уникальная пара.
    """
    user = User.objects.create_user(email="user@example.com", password="pass123")
    org = Organization.objects.create(name="Org")

    OrganizationMember.objects.create(org=org, user=user, role=OrganizationMember.Role.MEMBER)

    with pytest.raises(Exception):
        # Вторая запись с тем же (org, user) должна упасть
        OrganizationMember.objects.create(org=org, user=user, role=OrganizationMember.Role.ADMIN)


@pytest.mark.django_db
def test_member_has_role_choices():
    """
    OrganizationMember.role должен поддерживать фиксированные роли:
    - owner
    - admin
    - member
    """
    user = User.objects.create_user(email="member@example.com", password="pass123")
    org = Organization.objects.create(name="Role Org")

    member = OrganizationMember.objects.create(
        org=org,
        user=user,
        role=OrganizationMember.Role.OWNER,
    )

    assert member.role == OrganizationMember.Role.OWNER
    assert OrganizationMember.Role.OWNER in OrganizationMember.Role.values
    assert OrganizationMember.Role.ADMIN in OrganizationMember.Role.values
    assert OrganizationMember.Role.MEMBER in OrganizationMember.Role.values
