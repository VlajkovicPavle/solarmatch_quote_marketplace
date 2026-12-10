from contextlib import ExitStack

import pytest
from django.test import override_settings
from requests import Session

from marketplace.models import State


@pytest.fixture(scope="session")
def live_server(request):
    # Django's live server installs file handlers even for an API-only project.
    with override_settings(STATIC_URL="/static/", MEDIA_URL="/media/"):
        return request.getfixturevalue("live_server")


@pytest.fixture
def api(live_server):
    return f"{live_server.url}/api"


@pytest.fixture
def signed_in(api):
    public = f"{api}/public/v1"
    with ExitStack() as sessions:

        def sign_in(role, name):
            session = sessions.enter_context(Session())
            session.get(f"{public}/csrf").raise_for_status()
            session.headers["X-CSRFToken"] = session.cookies["csrftoken"]
            credentials = {"email": f"{name}@example.com", "password": "test-password"}
            registration = {**credentials, "type": role, "name": name, "surname": "Lee"}
            session.post(f"{public}/register", json=registration).raise_for_status()
            session.post(f"{public}/login", json=credentials).raise_for_status()
            session.headers["X-CSRFToken"] = session.cookies["csrftoken"]
            return session

        yield sign_in


@pytest.fixture
def owner(signed_in):
    return signed_in("homeowner", "owner")


@pytest.fixture
def project(api, owner):
    State.objects.get_or_create(code="MA", defaults={"name": "Massachusetts"})
    project_fields = {
        "state": "MA",
        "zip_code": "02108",
        "street_address": "15 Private Street",
        "roof_type": "metal",
        "average_monthly_electric_bill": "125.50",
    }
    created = owner.post(f"{api}/homeowner/v1/projects", json=project_fields)
    created.raise_for_status()
    return created.json()


@pytest.fixture
def comparison_url(api, project):
    return f"{api}/homeowner/v1/projects/{project['id']}/quotes"


@pytest.fixture
def submit_quote(api, project, offer_fields):
    def submit(installer):
        offer = {**offer_fields, "expected_project_revision": project["revision"]}
        url = f"{api}/installer/v1/projects/{project['id']}/quotes"
        response = installer.post(url, json=offer)
        response.raise_for_status()
        return response.json()["id"]

    return submit
