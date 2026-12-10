from decimal import Decimal

import pytest

from marketplace.models import Project, State
from marketplace.projects.models.enums import ProjectStatus, RoofType


@pytest.fixture
def create_project():
    # Transactional tests flush the states from the data migration.
    State.objects.get_or_create(code="MA", defaults={"name": "Massachusetts"})
    State.objects.get_or_create(code="NY", defaults={"name": "New York"})

    def create(owner, *, state="MA", status=ProjectStatus.OPEN):
        return Project.objects.create(
            owner=owner,
            state_id=state,
            zip_code="02108",
            street_address="15 Private Street",
            note="Use the entrance at 15 Private Street.",
            average_monthly_electric_bill=Decimal("125.50"),
            roof_type=RoofType.METAL,
            status=status,
        )

    return create


@pytest.fixture
def offer_fields():
    return {
        "expected_project_revision": 1,
        "system_size_kw": "6.0",
        "total_price": "15000.00",
        "panel_manufacturer": "Solar Example",
        "panel_count": 15,
        "warranty_years": 20,
        "estimated_annual_production_kwh": "7200",
    }
