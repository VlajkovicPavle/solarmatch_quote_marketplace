import json
import logging
from functools import partial

from django.contrib.auth.hashers import make_password
from django.db import IntegrityError, transaction
from django.db.models import Value
from django.db.models.functions import Lower
from psycopg.errors import UniqueViolation

from users.dto.create_account_dto import CreateAccountDTO, CreateHomeownerDTO
from users.dto.login_dto import LoginDTO
from users.exceptions.duplicate_email import DuplicateEmail
from users.models import HomeownerUser, InstallerUser, User
from users.models.users_models import EMAIL_UNIQUE_CONSTRAINT
from users.user_filters import UserFilter, UserFilters

logger = logging.getLogger("django.solarmatch.registration")


def create_account(dto: CreateAccountDTO) -> User:
    user = User(name=dto.name, surname=dto.surname, email=dto.email)
    user.set_password(dto.password)

    try:
        with transaction.atomic():
            if isinstance(dto, CreateHomeownerDTO):
                user.homeowner = HomeownerUser.objects.create()
            else:
                user.installer = InstallerUser.objects.create(
                    company_name=dto.company_name
                )
            user.save(force_insert=True)
    except IntegrityError as exc:
        cause = exc.__cause__
        if not isinstance(cause, UniqueViolation):
            raise
        if cause.diag.constraint_name != EMAIL_UNIQUE_CONSTRAINT:
            raise
        raise DuplicateEmail from exc

    record = {
        "event": "account_create",
        "outcome": "success",
        "user_id": user.pk,
        "role": dto.type,
    }
    transaction.on_commit(partial(logger.info, json.dumps(record)))
    return user


def find_user(criteria: UserFilter) -> User | None:
    match criteria:
        case UserFilters.ById(user_id=user_id):
            return User.objects.filter(pk=user_id).first()
        case UserFilters.ByEmail(email=email):
            try:
                return User.objects.alias(lower_email=Lower("email")).get(
                    lower_email=Lower(Value(email))
                )
            except User.DoesNotExist:
                return None
        case _:
            raise TypeError("Unsupported user filter.")


def verify_credentials(dto: LoginDTO) -> User | None:
    user = find_user(UserFilters.ByEmail(email=dto.email))
    if user is None:
        # NOTE: Reduce timing differences that could reveal whether an email has an account.
        make_password(dto.password)
        return None
    if not user.check_password(dto.password):
        return None
    return user
