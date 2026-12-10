from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

import pytest
from django.db import OperationalError, connection, transaction
from psycopg.errors import LockNotAvailable


def _attempt_write(write: Callable[[], object]) -> None:
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute("SET LOCAL lock_timeout = '1s'")
            write()
    finally:
        connection.close()


def assert_write_is_blocked(write: Callable[[], object]) -> None:
    """Attempt a write on a separate connection while the caller holds a lock.

    A PostgreSQL lock timeout proves the write could not acquire its lock.
    The worker rolls back its transaction before it closes the connection.
    """
    with ThreadPoolExecutor(max_workers=1) as worker:
        with pytest.raises(OperationalError) as error:
            worker.submit(_attempt_write, write).result()
    assert isinstance(error.value.__cause__, LockNotAvailable)
