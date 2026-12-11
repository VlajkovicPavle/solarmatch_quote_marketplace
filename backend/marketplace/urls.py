from infrastructure.api_routes import ApiRoutes
from marketplace.actions.actions_view import accept_quote
from marketplace.locations.locations_view import list_states
from marketplace.projects.projects_view import (
    create_project,
    delete_project,
    edit_project,
    get_project,
    list_projects,
    list_roof_types,
)
from marketplace.quotes.quotes_view import (
    create_quote,
    edit_quote,
    get_quote,
    get_quote_address,
    list_project_quotes,
    list_quotes,
    withdraw_quote,
)
from users.access.actor import Role

homeowner_v1 = ApiRoutes.for_role(Role.HOMEOWNER).versioned("1")
installer_v1 = ApiRoutes.for_role(Role.INSTALLER).versioned("1")
authenticated_v1 = ApiRoutes.authenticated().versioned("1")

project_urls = [
    homeowner_v1.path("projects", create_project, name="project-create"),
    homeowner_v1.path(
        "projects/<int:project_id>/edit", edit_project, name="project-edit"
    ),
    homeowner_v1.path(
        "projects/<int:project_id>/delete", delete_project, name="project-delete"
    ),
    authenticated_v1.path("projects", list_projects, name="project-list"),
    authenticated_v1.path(
        "projects/<int:project_id>", get_project, name="project-detail"
    ),
    ApiRoutes.authenticated().path(
        "projects/v1/roof-types", list_roof_types, name="roof-type-list"
    ),
]

quote_urls = [
    homeowner_v1.path(
        "projects/<int:project_id>/quotes",
        list_project_quotes,
        name="project-quote-list",
    ),
    installer_v1.path("quotes", list_quotes, name="quote-list"),
    installer_v1.path("quotes/<int:quote_id>", get_quote, name="quote-detail"),
    installer_v1.path(
        "quotes/<int:quote_id>/address", get_quote_address, name="quote-address"
    ),
    installer_v1.path("quotes/<int:quote_id>/edit", edit_quote, name="quote-edit"),
    installer_v1.path(
        "quotes/<int:quote_id>/withdraw", withdraw_quote, name="quote-withdraw"
    ),
    installer_v1.path(
        "projects/<int:project_id>/quotes", create_quote, name="quote-create"
    ),
]

location_urls = [
    ApiRoutes.authenticated().path(
        "locations/v1/states", list_states, name="state-list"
    ),
]

action_urls = [
    homeowner_v1.path(
        "projects/<int:project_id>/quotes/<int:quote_id>/accept",
        accept_quote,
        name="quote-accept",
    ),
]

urlpatterns = [*project_urls, *quote_urls, *location_urls, *action_urls]
