from django.db import models

from infrastructure.models.base_entity import BaseEntity


class InstallerUser(BaseEntity):
    company_name = models.TextField(blank=True, null=True)

    class Meta(BaseEntity.Meta):
        db_table = "installer_users"
