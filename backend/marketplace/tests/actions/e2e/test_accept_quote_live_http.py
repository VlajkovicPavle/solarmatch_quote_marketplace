from http import HTTPStatus

import pytest

pytestmark = pytest.mark.django_db(
    transaction=True, available_apps=["users", "marketplace", "django.contrib.sessions"]
)


def accept_reviewed_quote(owner, comparison_url, quote_id):
    comparison = owner.get(comparison_url)
    comparison.raise_for_status()
    quotes = comparison.json()["items"]
    reviewed = next(quote for quote in quotes if quote["id"] == quote_id)
    return owner.post(
        f"{comparison_url}/{quote_id}/accept",
        json={"expected_quote_revision": reviewed["revision"]},
    )


def test_owner_closes_project_and_declines_other_pending_quotes(
    api, owner, signed_in, submit_quote, comparison_url
):
    # Arrange
    winner = signed_in("installer", "winner")
    competitor = signed_in("installer", "competitor")
    selected = submit_quote(winner)
    alternative = submit_quote(winner)
    losing = submit_quote(competitor)
    withdrawn = submit_quote(competitor)
    withdrawn_quote_url = f"{api}/installer/v1/quotes/{withdrawn}"
    competitor.delete(f"{withdrawn_quote_url}/withdraw").raise_for_status()

    # Act
    accepted = accept_reviewed_quote(owner, comparison_url, selected)

    # Assert
    assert accepted.status_code == HTTPStatus.NO_CONTENT
    assert owner.get(f"{api}/v1/projects").json()["items"][0]["status"] == "closed"
    quotes = owner.get(comparison_url).json()["items"]
    assert {quote["id"]: quote["status"] for quote in quotes} == {
        selected: "accepted",
        alternative: "declined",
        losing: "declined",
    }
    assert competitor.get(withdrawn_quote_url).json()["status"] == "withdrawn"


def test_winner_gains_address_access_only_after_acceptance(
    api, owner, project, signed_in, submit_quote, comparison_url
):
    # Arrange
    winner = signed_in("installer", "winner")
    selected = submit_quote(winner)
    address_url = f"{api}/installer/v1/quotes/{selected}/address"
    assert winner.get(address_url).status_code == HTTPStatus.NOT_FOUND

    # Act
    accept_reviewed_quote(owner, comparison_url, selected).raise_for_status()

    # Assert
    address = winner.get(address_url).json()
    assert address == {"street_address": project["street_address"]}


def test_competitor_sees_declined_quote_but_not_address(
    api, owner, signed_in, submit_quote, comparison_url
):
    # Arrange
    selected = submit_quote(signed_in("installer", "winner"))
    competitor = signed_in("installer", "competitor")
    losing = submit_quote(competitor)
    quote_url = f"{api}/installer/v1/quotes/{losing}"

    # Act
    accept_reviewed_quote(owner, comparison_url, selected).raise_for_status()

    # Assert
    assert competitor.get(quote_url).json()["status"] == "declined"
    assert competitor.get(f"{quote_url}/address").status_code == HTTPStatus.NOT_FOUND
