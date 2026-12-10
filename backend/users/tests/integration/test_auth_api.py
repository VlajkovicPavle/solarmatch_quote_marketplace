from http import HTTPStatus

import pytest
from django.test import Client
from django.urls import reverse

from users.models import HomeownerUser, InstallerUser, User

pytestmark = pytest.mark.django_db

IDENTITY = {"name": "Alex", "surname": "Lane", "email": "Alex@example.com"}
PASSWORD = "test-password"
CREDENTIALS = {"email": IDENTITY["email"], "password": PASSWORD}


@pytest.fixture
def csrf_client():
    client = Client(enforce_csrf_checks=True)
    assert client.get(reverse("csrf")).status_code == HTTPStatus.NO_CONTENT
    return client


def post_json(client, route_name, data):
    return client.post(
        reverse(route_name),
        data,
        content_type="application/json",
        headers={"X-CSRFToken": client.cookies["csrftoken"].value},
    )


@pytest.mark.parametrize(
    "profile",
    [{"type": "homeowner"}, {"type": "installer", "company_name": "Solar Co"}],
)
def test_auth_lifecycle(csrf_client, profile):
    account = {**IDENTITY, "password": PASSWORD, **profile}
    me_url = reverse("me")
    assert post_json(csrf_client, "register", account).status_code == HTTPStatus.CREATED
    assert csrf_client.get(me_url).status_code == HTTPStatus.UNAUTHORIZED

    login = post_json(csrf_client, "login", CREDENTIALS)
    assert login.status_code == HTTPStatus.NO_CONTENT
    response = csrf_client.get(me_url)
    assert response.status_code == HTTPStatus.OK
    assert response.json() == {"id": User.objects.get().pk, **IDENTITY, **profile}

    assert post_json(csrf_client, "logout", {}).status_code == HTTPStatus.NO_CONTENT
    assert csrf_client.get(me_url).status_code == HTTPStatus.UNAUTHORIZED


def test_duplicate_email_rolls_back_profile(csrf_client):
    account = {**IDENTITY, "password": PASSWORD, "type": "homeowner"}
    duplicate = {**account, "email": account["email"].lower(), "type": "installer"}
    assert post_json(csrf_client, "register", account).status_code == HTTPStatus.CREATED
    conflict = post_json(csrf_client, "register", duplicate)
    assert conflict.status_code == HTTPStatus.CONFLICT
    original = User.objects.get()
    assert original.email == account["email"]
    assert HomeownerUser.objects.get().pk == original.homeowner_id
    assert not InstallerUser.objects.exists()
