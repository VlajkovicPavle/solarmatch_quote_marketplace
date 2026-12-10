from pydantic import BaseModel, ConfigDict, Field

from marketplace.quotes.models.quote import MIN_QUOTE_REVISION


class AcceptQuoteDTO(BaseModel):
    model_config = ConfigDict(
        strict=True, frozen=True, extra="forbid", hide_input_in_errors=True
    )

    expected_quote_revision: int = Field(ge=MIN_QUOTE_REVISION)
