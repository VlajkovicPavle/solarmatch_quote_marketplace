from infrastructure.models.base_entity import BaseEntity


class HomeownerUser(BaseEntity):
    class Meta(BaseEntity.Meta):
        db_table = "homeowner_users"
