class QuoteAcceptanceConflict(Exception):
    PROJECT_CLOSED = "project_closed"
    QUOTE_NOT_PENDING = "quote_not_pending"
    STALE_REVISION = "stale_revision"
