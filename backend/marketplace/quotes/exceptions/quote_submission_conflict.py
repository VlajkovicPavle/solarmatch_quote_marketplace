class QuoteSubmissionConflict(Exception):
    STALE_REVISION = "stale_revision"
    PROJECT_CLOSED = "project_closed"
