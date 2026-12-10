import re

from pydantic import BaseModel, ConfigDict, Field

from users.dto.email_address import AccountEmail


class LoginDTO(BaseModel):
    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", hide_input_in_errors=True
    )
    email: AccountEmail
    password: str = Field(pattern=re.compile(r"\S"), repr=False, exclude=True)
