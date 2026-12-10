from pydantic import Field

from marketplace.projects.dto.project_submission_dto import ProjectSubmissionDTO
from marketplace.projects.project_constraints import MIN_PROJECT_REVISION


class ProjectEditDTO(ProjectSubmissionDTO):
    expected_revision: int = Field(ge=MIN_PROJECT_REVISION)
