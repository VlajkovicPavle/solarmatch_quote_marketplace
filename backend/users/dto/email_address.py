from typing import Annotated

from pydantic import EmailStr, Field

AccountEmail = Annotated[EmailStr, Field(max_length=254)]
