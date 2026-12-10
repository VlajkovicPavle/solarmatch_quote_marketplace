from functools import partial

import pytest

from users.models import HomeownerUser, InstallerUser, User


@pytest.fixture
def project(create_project):
    return create_project(HomeownerUser.objects.create())


@pytest.fixture
def installer_account():
    return User.objects.create(
        installer=InstallerUser.objects.create(id=102),  # Distinct from the account ID.
        email="installer@example.com",
        name="Ben",
        surname="Lane",
    )


@pytest.fixture
def post_offer(client, installer_account, project):
    client.force_login(installer_account)
    url = f"/api/installer/v1/projects/{project.pk}/quotes"
    return partial(client.post, url, content_type="application/json")
