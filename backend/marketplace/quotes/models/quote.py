from decimal import Decimal

from django.db import models
from django.db.models.functions import Cast, Round

from infrastructure.models.base_entity import BaseEntity
from marketplace.quotes.models.enums import QuoteStatus
from marketplace.quotes.price_per_watt import CENT_PLACES, calculate_price_per_watt

NUMERIC_INFINITY = Cast(models.Value("Infinity"), models.DecimalField())
MIN_QUOTE_REVISION = 1


class Quote(BaseEntity):
    project = models.ForeignKey("marketplace.Project", on_delete=models.DB_CASCADE)
    installer = models.ForeignKey("users.InstallerUser", on_delete=models.DO_NOTHING)
    system_size_kw = models.DecimalField()
    total_price = models.DecimalField()
    panel_manufacturer = models.TextField()
    panel_count = models.PositiveIntegerField()
    warranty_years = models.PositiveIntegerField()
    estimated_annual_production_kwh = models.DecimalField()
    message = models.TextField(blank=True, default="", db_default="")
    status = models.CharField(
        choices=QuoteStatus, default=QuoteStatus.PENDING, db_default=QuoteStatus.PENDING
    )
    revision = models.BigIntegerField(
        default=MIN_QUOTE_REVISION, db_default=MIN_QUOTE_REVISION, editable=False
    )

    class Meta(BaseEntity.Meta):
        db_table = "quotes"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    system_size_kw__gt=0, system_size_kw__lt=NUMERIC_INFINITY
                ),
                name="quotes_system_size_positive_finite",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    total_price__gte=0,
                    total_price__lt=NUMERIC_INFINITY,
                    total_price=Round("total_price", CENT_PLACES),
                ),
                name="quotes_price_nonnegative_finite_cents",
            ),
            models.CheckConstraint(
                condition=models.Q(panel_manufacturer__regex=r"\S"),
                name="quotes_panel_manufacturer_not_blank",
            ),
            models.CheckConstraint(
                condition=models.Q(panel_count__gt=0),
                name="quotes_panel_count_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    estimated_annual_production_kwh__gt=0,
                    estimated_annual_production_kwh__lt=NUMERIC_INFINITY,
                ),
                name="quotes_annual_production_positive_finite",
            ),
            models.CheckConstraint(
                condition=models.Q(status__in=QuoteStatus.values),
                name="quotes_status_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(revision__gte=MIN_QUOTE_REVISION),
                name="quotes_revision_positive",
            ),
            models.UniqueConstraint(
                fields=["project"],
                condition=models.Q(status=QuoteStatus.ACCEPTED),
                name="quotes_one_accepted_per_project",
            ),
        ]

    @property
    def price_per_watt(self) -> Decimal:
        return calculate_price_per_watt(
            Decimal(self.total_price), Decimal(self.system_size_kw)
        )
