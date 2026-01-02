# config/identity/models.py

from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Organization(models.Model):
    """
    Организация (бизнес / юрлицо).

    Инварианты:
    - идентификация во внешнем мире через public_id (UUID),
    - name — человеко-читаемое имя,
    - status — состояние организации (active / suspended / archived).
    """

    class Status(models.TextChoices):
        ACTIVE = "active", _("Active")
        SUSPENDED = "suspended", _("Suspended")
        ARCHIVED = "archived", _("Archived")

    id = models.BigAutoField(primary_key=True)

    # Внешний идентификатор для API и интеграций
    public_id = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        help_text=_("Public UUID used in external APIs."),
    )

    name = models.CharField(
        max_length=255,
        help_text=_("Organization name."),
    )

    # В будущем можно использовать для красивых URL:
    # slug = models.SlugField(max_length=255, unique=True, null=True, blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
        help_text=_("Organization status."),
    )

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "identity_organization"
        verbose_name = _("Organization")
        verbose_name_plural = _("Organizations")

    def __str__(self) -> str:
        return self.name


class OrganizationMember(models.Model):
    """
    Связь пользователь ↔ организация.

    Инварианты:
    - пара (org, user) уникальна,
    - пользователь может иметь одну роль в рамках организации.
    """

    class Role(models.TextChoices):
        OWNER = "owner", _("Owner")
        ADMIN = "admin", _("Admin")
        MEMBER = "member", _("Member")

    id = models.BigAutoField(primary_key=True)

    org = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="members",
        help_text=_("Organization."),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="org_memberships",
        help_text=_("User that belongs to the organization."),
    )

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.MEMBER,
        help_text=_("Role of the user in the organization."),
    )

    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "identity_organization_member"
        verbose_name = _("Organization member")
        verbose_name_plural = _("Organization members")
        # Один пользователь не может дублироваться в одной org
        constraints = [
            models.UniqueConstraint(
                fields=["org", "user"],
                name="uniq_org_member_per_user",
            )
        ]

    def __str__(self) -> str:
        return f"{self.user} in {self.org} ({self.role})"
