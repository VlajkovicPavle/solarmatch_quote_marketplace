from typing import NamedTuple

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models.functions import Lower

from marketplace.actions.accept_quote import accept_quote
from marketplace.projects.dto.project_list_response_dto import HomeownerProjectDTO
from marketplace.projects.dto.project_submission_dto import ProjectSubmissionDTO
from marketplace.projects.models.enums import RoofType
from marketplace.projects.projects_service import create_project
from marketplace.quotes.dto.quote_submission_dto import QuoteSubmissionDTO
from marketplace.quotes.quotes_service import create_quote, find_project_quotes
from users.access.actor import Role
from users.dto.create_account_dto import CreateHomeownerDTO, CreateInstallerDTO
from users.exceptions.duplicate_email import DuplicateEmail
from users.models import User
from users.users_service import create_account
from utils.pagination import PagedFilter, PageRequest

DEMO_PASSWORD = "123"
EMAIL_CONFLICT = "A reserved demo email already exists. No demo data was added."


def _homeowner(email: str, name: str, surname: str) -> CreateHomeownerDTO:
    return CreateHomeownerDTO(
        type=Role.HOMEOWNER,
        email=email,
        name=name,
        surname=surname,
        password=DEMO_PASSWORD,
    )


def _installer(email: str, name: str, surname: str, company: str) -> CreateInstallerDTO:
    return CreateInstallerDTO(
        type=Role.INSTALLER,
        email=email,
        name=name,
        surname=surname,
        password=DEMO_PASSWORD,
        company_name=company,
    )


class Installers(NamedTuple):
    elena: int
    noah: int
    zoe: int


class Offer(NamedTuple):
    size_kw: str
    price: str
    manufacturer: str
    panels: int
    warranty_years: int
    annual_kwh: str
    message: str


COMPACT = Offer("5.2", "15600", "Qcells", 13, 20, "6500", "Compact south roof array.")
EXPANDED = Offer("7.2", "19440", "Qcells", 18, 25, "9000", "Includes the west roof.")
VALUE = Offer("8.0", "20000", "REC", 20, 25, "10000", "More capacity per dollar.")
PREMIUM = Offer("6.0", "19200", "Maxeon", 15, 30, "7500", "Extended panel warranty.")


def _project(
    owner: int, state: str, street: str, zip_code: str, roof: RoofType, bill: str
) -> HomeownerProjectDTO:
    terms = ProjectSubmissionDTO.model_validate(
        {
            "state": state,
            "street_address": street,
            "zip_code": zip_code,
            "roof_type": roof,
            "average_monthly_electric_bill": bill,
        }
    )
    return create_project(owner, terms)


def _submit(installer: int, project: HomeownerProjectDTO, offer: Offer) -> int:
    terms = QuoteSubmissionDTO.model_validate(
        {
            "expected_project_revision": project["revision"],
            "system_size_kw": offer.size_kw,
            "total_price": offer.price,
            "panel_manufacturer": offer.manufacturer,
            "panel_count": offer.panels,
            "warranty_years": offer.warranty_years,
            "estimated_annual_production_kwh": offer.annual_kwh,
            "message": offer.message,
        }
    )
    return create_quote(installer, project["id"], terms)["id"]


def _seed_quotes(
    owner: int,
    installers: Installers,
    comparison: HomeownerProjectDTO,
    alternatives: HomeownerProjectDTO,
    closed: HomeownerProjectDTO,
    chosen_installer: int,
) -> None:
    _submit(installers.elena, comparison, COMPACT)
    _submit(installers.noah, comparison, VALUE)
    _submit(installers.zoe, comparison, PREMIUM)

    _submit(installers.elena, alternatives, COMPACT)
    _submit(installers.elena, alternatives, EXPANDED)
    _submit(installers.noah, alternatives, VALUE)

    closed_offers = {
        installers.elena: _submit(installers.elena, closed, EXPANDED),
        installers.noah: _submit(installers.noah, closed, VALUE),
    }
    chosen_id = closed_offers[chosen_installer]
    offers = find_project_quotes(owner, closed["id"], PagedFilter(PageRequest(1)))
    chosen = next(offer for offer in offers["items"] if offer["id"] == chosen_id)
    accept_quote(owner, closed["id"], chosen_id, chosen["revision"])


@transaction.atomic
def _seed_demo() -> str:
    maya = _homeowner("owner1@example.com", "Maya", "Chen")
    daniel = _homeowner("owner2@example.com", "Daniel", "Brooks")
    elena = _installer("installer1@example.com", "Elena", "Ruiz", "SunPeak Solar")
    noah = _installer("installer2@example.com", "Noah", "Patel", "BrightRoof Energy")
    zoe = _installer("installer3@example.com", "Zoe", "Carter", "ClearSky Solar")
    emails = [account.email for account in (maya, daniel, elena, noah, zoe)]
    users = User.objects.alias(lower_email=Lower("email"))
    existing = users.filter(lower_email__in=emails).count()
    if existing == len(emails):
        return "All five demo emails already exist. No demo data was added."
    if existing:
        raise CommandError(EMAIL_CONFLICT)

    maya_id = create_account(maya).homeowner_id
    daniel_id = create_account(daniel).homeowner_id
    installers = Installers(
        create_account(elena).installer_id,
        create_account(noah).installer_id,
        create_account(zoe).installer_id,
    )

    shingle = RoofType.ASPHALT_SHINGLE
    comparison = _project(maya_id, "MA", "14 Alder Lane", "02139", shingle, "180")
    alternatives = _project(
        maya_id, "MA", "26 Orchard Way", "02140", RoofType.METAL, "235"
    )
    _project(maya_id, "MA", "38 Beacon Court", "02141", RoofType.FLAT, "145")
    closed = _project(maya_id, "MA", "52 Cedar Road", "02138", RoofType.TILE, "210")
    _seed_quotes(
        maya_id, installers, comparison, alternatives, closed, installers.elena
    )

    comparison = _project(
        daniel_id, "CA", "17 Juniper Drive", "95814", RoofType.TILE, "260"
    )
    alternatives = _project(daniel_id, "CA", "29 Valley Way", "95816", shingle, "315")
    _project(daniel_id, "CA", "43 Olive Court", "95818", RoofType.METAL, "195")
    closed = _project(daniel_id, "CA", "65 Canyon Road", "95819", RoofType.FLAT, "275")
    _seed_quotes(
        daniel_id, installers, comparison, alternatives, closed, installers.noah
    )
    return "Created 5 demo accounts, 8 projects, and 16 quotes."


class Command(BaseCommand):
    help = "Create the five local demo accounts, eight projects, and sixteen quotes."

    def handle(self, *args: str, **options: object) -> str:
        try:
            return _seed_demo()
        except DuplicateEmail as exc:
            raise CommandError(EMAIL_CONFLICT) from exc
