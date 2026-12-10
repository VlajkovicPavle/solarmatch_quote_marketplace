class ProjectWriteConflict(Exception):
    STALE_REVISION = "stale_revision"
    PROJECT_CLOSED = "project_closed"
    PROJECT_HAS_QUOTES = "project_has_quotes"

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)
