from django.db import models

from marketplace.locations.state_code import STATE_CODE_PATTERN


class State(models.Model):
    code = models.CharField(primary_key=True, max_length=2, db_collation="C")
    name = models.TextField()

    class Meta:
        db_table = "states"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(code__regex=STATE_CODE_PATTERN),
                name="states_code_format",
            ),
            models.CheckConstraint(
                condition=models.Q(name__regex=r"\S"),
                name="states_name_not_blank",
            ),
        ]
