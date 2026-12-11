from django.db.models import QuerySet

from marketplace.projects.models.enums import ProjectStatus
from marketplace.quotes.models.enums import QuoteStatus
from marketplace.quotes.models.quote import Quote


def address_permitted_quotes(installer_id: int) -> QuerySet[Quote]:
    return Quote.objects.filter(
        installer_id=installer_id,
        status=QuoteStatus.ACCEPTED,
        project__status=ProjectStatus.CLOSED,
    )
