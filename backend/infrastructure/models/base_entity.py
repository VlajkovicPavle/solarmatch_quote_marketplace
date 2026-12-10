from django.db import models
from django.db.models.functions import Now


class BaseEntity(models.Model):
    id = models.AutoField(primary_key=True)
    created_at = models.DateTimeField(db_default=Now(), editable=False)

    class Meta:
        abstract = True
