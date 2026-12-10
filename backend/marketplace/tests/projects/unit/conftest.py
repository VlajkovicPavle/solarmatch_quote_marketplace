import pytest


@pytest.fixture
def submission_fields():
    return {
        "street_address": "12 Oak Street",
        "zip_code": "02108",
        "state": "MA",
        "average_monthly_electric_bill": "125.500",
        "roof_type": "metal",
    }
