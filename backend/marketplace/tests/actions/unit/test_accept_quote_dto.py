import json

import pytest
from pydantic import ValidationError

from marketplace.actions.dto.accept_quote_dto import AcceptQuoteDTO


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"expected_quote_revision": 1, "owner_id": 2},
        *(
            {"expected_quote_revision": invalid}
            for invalid in [None, True, "1", 1.0, 0, -1]
        ),
    ],
    ids=["missing", "extra", "null", "boolean", "string", "float", "zero", "negative"],
)
def test_requires_only_a_positive_integer_revision(body):
    # Arrange
    payload = json.dumps(body)

    # Act and Assert
    with pytest.raises(ValidationError):
        AcceptQuoteDTO.model_validate_json(payload)


def test_accepts_a_positive_integer_revision():
    # Arrange
    payload = '{"expected_quote_revision": 2}'

    # Act
    dto = AcceptQuoteDTO.model_validate_json(payload)

    # Assert
    assert dto.expected_quote_revision == 2
