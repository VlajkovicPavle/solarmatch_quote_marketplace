import re
from typing import Annotated, Literal

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    TypeAdapter,
)

_EMAIL_MAX_LENGTH = 254


def _reject_null_character(value: str) -> str:
    if "\x00" in value:
        raise ValueError("Name must not contain a null character")
    return value


_Name = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1),
    AfterValidator(_reject_null_character),
]
_NonBlankText = Annotated[str, Field(pattern=re.compile(r"\S"))]
_CompanyName = Annotated[_NonBlankText, AfterValidator(_reject_null_character)]


class _AccountFields(BaseModel):
    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", hide_input_in_errors=True
    )

    name: _Name
    surname: _Name
    email: EmailStr = Field(max_length=_EMAIL_MAX_LENGTH)
    password: _NonBlankText = Field(repr=False, exclude=True)


class CreateHomeownerDTO(_AccountFields):
    type: Literal["homeowner"]


class CreateInstallerDTO(_AccountFields):
    type: Literal["installer"]
    company_name: _CompanyName | None = None


CreateAccountDTO = Annotated[
    CreateHomeownerDTO | CreateInstallerDTO, Field(discriminator="type")
]
create_account_adapter: TypeAdapter[CreateAccountDTO] = TypeAdapter(
    CreateAccountDTO, config=ConfigDict(hide_input_in_errors=True)
)
