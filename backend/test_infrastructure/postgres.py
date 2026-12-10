from unittest.mock import patch

import pytest
from django.conf import settings
from testcontainers.community.postgres import PostgresContainer


@pytest.fixture(scope="session")
def django_db_modify_db_settings():
    with PostgresContainer("postgres:17") as postgres:
        with patch.dict(
            settings.DATABASES["default"],
            HOST=postgres.get_container_host_ip(),
            PORT=postgres.get_exposed_port(postgres.port),
            NAME=postgres.dbname,
            USER=postgres.username,
            PASSWORD=postgres.password,
        ):
            yield
