import re

from pydantic import BaseModel, ConfigDict, EmailStr, Field

_EMAIL_MAX_LENGTH = 254


class LoginDTO(BaseModel):
    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", hide_input_in_errors=True
    )
    email: EmailStr = Field(max_length=_EMAIL_MAX_LENGTH)
    password: str = Field(pattern=re.compile(r"\S"), repr=False, exclude=True)
