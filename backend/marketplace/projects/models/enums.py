from django.db import models


class RoofType(models.TextChoices):
    ASPHALT_SHINGLE = "asphalt_shingle"
    METAL = "metal"
    TILE = "tile"
    FLAT = "flat"


class ProjectStatus(models.TextChoices):
    OPEN = "open"
    CLOSED = "closed"
