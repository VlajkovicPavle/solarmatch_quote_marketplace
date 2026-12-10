from django.db import models
from django.db.models.functions import Cast, Round

from infrastructure.models.base_entity import BaseEntity
from marketplace.projects.models.enums import ProjectStatus, RoofType
from marketplace.projects.project_constraints import (
    MAX_NOTE_LENGTH,
    MIN_PROJECT_REVISION,
    ZIP_CODE_PATTERN,
)
from utils.clock import Clock


class Project(BaseEntity):
    owner = models.ForeignKey("users.HomeownerUser", on_delete=models.DB_CASCADE)
    street_address = models.TextField()
    zip_code = models.CharField(max_length=5, db_collation="C")
    state = models.ForeignKey(
        "marketplace.State", on_delete=models.DO_NOTHING, db_column="state"
    )
    average_monthly_electric_bill = models.DecimalField()
    roof_type = models.CharField(choices=RoofType)
    note = models.CharField(
        max_length=MAX_NOTE_LENGTH, blank=True, default="", db_default=""
    )
    status = models.CharField(
        choices=ProjectStatus, default=ProjectStatus.OPEN, db_default=ProjectStatus.OPEN
    )
    revision = models.BigIntegerField(
        default=MIN_PROJECT_REVISION, db_default=MIN_PROJECT_REVISION, editable=False
    )
    updated_at = models.DateTimeField(default=Clock.now, editable=False)

    class Meta(BaseEntity.Meta):
        db_table = "projects"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(zip_code__regex=ZIP_CODE_PATTERN),
                name="projects_zip_code_format",
            ),
            models.CheckConstraint(
                condition=models.Q(street_address__regex=r"\S"),
                name="projects_street_address_not_blank",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    average_monthly_electric_bill__gte=0,
                    average_monthly_electric_bill__lt=Cast(
                        models.Value("Infinity"), models.DecimalField()
                    ),
                    average_monthly_electric_bill=Round(
                        "average_monthly_electric_bill", 2
                    ),
                ),
                name="projects_bill_nonnegative_finite_cents",
            ),
            models.CheckConstraint(
                condition=models.Q(roof_type__in=RoofType.values),
                name="projects_roof_type_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=ProjectStatus.values),
                name="projects_status_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(revision__gte=MIN_PROJECT_REVISION),
                name="projects_revision_positive",
            ),
        ]
