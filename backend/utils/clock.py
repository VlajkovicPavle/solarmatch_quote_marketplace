from datetime import UTC, datetime


class Clock:
    @staticmethod
    def now() -> datetime:
        return datetime.now(UTC)
