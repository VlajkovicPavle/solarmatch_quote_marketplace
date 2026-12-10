from django.contrib.auth.base_user import AbstractBaseUser
from django.db import models
from django.db.models.functions import Lower
from django.db.models.lookups import Exact

from infrastructure.models.base_entity import BaseEntity
from users.models.homeowner_users_models import HomeownerUser
from users.models.installer_users_models import InstallerUser

EMAIL_UNIQUE_CONSTRAINT = "users_email_ci_unique"


class User(AbstractBaseUser, BaseEntity):
    last_login = None
    email = models.EmailField()
    name = models.TextField()
    surname = models.TextField()
    homeowner = models.OneToOneField(
        HomeownerUser,
        models.DB_CASCADE,
        null=True,
        blank=True,
        related_name="user",
    )
    installer = models.OneToOneField(
        InstallerUser,
        models.DB_CASCADE,
        null=True,
        blank=True,
        related_name="user",
    )

    USERNAME_FIELD = "email"

    class Meta(AbstractBaseUser.Meta, BaseEntity.Meta):
        db_table = '"public"."users"'
        constraints = [
            models.CheckConstraint(
                condition=Exact(
                    models.Func(
                        "homeowner",
                        "installer",
                        function="NUM_NONNULLS",
                        output_field=models.IntegerField(),
                    ),
                    1,
                ),
                name="users_exactly_one_profile",
            ),
            models.UniqueConstraint(Lower("email"), name=EMAIL_UNIQUE_CONSTRAINT),
            models.CheckConstraint(
                condition=~models.Q(name=""), name="users_name_not_empty"
            ),
            models.CheckConstraint(
                condition=~models.Q(surname=""), name="users_surname_not_empty"
            ),
        ]
