from unittest.mock import Mock

import pytest
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.test import RequestFactory
from django.urls import resolve

from infrastructure.api_routes import ApiRoutes
from users.access.actor import Actor, Role


def shared_view(request):
    return HttpResponse()


@pytest.mark.parametrize(
    ("make_group", "prefix"),
    [
        (ApiRoutes.public, "public/"),
        (ApiRoutes.authenticated, ""),
        (lambda: ApiRoutes.for_role(Role.HOMEOWNER), "homeowner/"),
        (lambda: ApiRoutes.for_role(Role.INSTALLER), "installer/"),
    ],
)
def test_versioned_groups_keep_independent_prefixes(make_group, prefix):
    # Arrange
    group = make_group()

    # Act
    first = group.versioned("1")
    second = group.versioned("2")

    routes = (
        first.path("detail", shared_view, name="first-detail"),
        second.path("detail", shared_view, name="second-detail"),
        first.path("summary", shared_view, name="first-summary"),
    )

    # Assert
    assert resolve(f"/{prefix}v1/detail", urlconf=routes).url_name == "first-detail"
    assert resolve(f"/{prefix}v2/detail", urlconf=routes).url_name == "second-detail"
    assert resolve(f"/{prefix}v1/summary", urlconf=routes).url_name == "first-summary"


@pytest.mark.parametrize("version", ["", "v1", "1/2", "١"])
def test_version_rejects_values_other_than_nonempty_ascii_digits(version):
    # Arrange
    group = ApiRoutes.public()

    # Act and Assert
    with pytest.raises(ValueError):
        group.versioned(version)


def test_new_version_replaces_the_prefix_without_changing_the_earlier_group():
    # Arrange
    first = ApiRoutes.public().versioned("1")

    # Act
    replacement = first.versioned("12")
    routes = (
        replacement.path("detail", shared_view, name="replacement"),
        first.path("detail", shared_view, name="original"),
    )

    # Assert
    assert resolve("/public/v12/detail", urlconf=routes).url_name == "replacement"
    assert resolve("/public/v1/detail", urlconf=routes).url_name == "original"


def test_authenticated_group_keeps_literal_route_after_version_selection():
    # Arrange
    group = ApiRoutes.authenticated()

    # Act
    group.versioned("1")
    route = group.path("me/v1", shared_view, name="me")

    # Assert
    assert resolve("/me/v1", urlconf=(route,)).url_name == "me"


def test_public_callback_forwards_request_and_converted_argument():
    # Arrange
    request = RequestFactory().get("/public/v1/items/42")
    calls = []
    response = HttpResponse()

    def view(request, *, item_id):
        calls.append((request, item_id))
        return response

    route = (
        ApiRoutes.public().versioned("1").path("items/<int:item_id>", view, name="item")
    )
    match = resolve(request.path, urlconf=(route,))

    # Act
    result = match.func(request, *match.args, **match.kwargs)

    # Assert
    assert result is response
    assert calls == [(request, 42)]


def test_login_requirement_belongs_to_each_route_not_the_shared_view():
    # Arrange
    authenticated_group = ApiRoutes.authenticated()
    public_group = ApiRoutes.public()
    role_group = ApiRoutes.for_role(Role.HOMEOWNER)

    # Act
    authenticated = authenticated_group.path("account", shared_view, name="account")
    public = public_group.path("help", shared_view, name="help")
    role = role_group.path("quotes", shared_view, name="quotes")

    # Assert
    assert getattr(public.callback, "login_required", True) is False
    assert getattr(authenticated.callback, "login_required", True) is True
    assert getattr(role.callback, "login_required", True) is True
    assert getattr(shared_view, "login_required", True) is True


def make_role_route(required_role, actor_role):
    request = RequestFactory().get("/")
    if actor_role is not None:
        request.actor = Actor(role=actor_role, profile_id=1)

    view = Mock(return_value=HttpResponse())
    route = ApiRoutes.for_role(required_role).path("detail", view, name="detail")
    return route, request, view


@pytest.mark.parametrize("role", [Role.HOMEOWNER, Role.INSTALLER])
def test_role_route_calls_view_for_matching_actor(role):
    # Arrange
    route, request, view = make_role_route(role, role)

    # Act
    result = route.callback(request)

    # Assert
    view.assert_called_once_with(request)
    assert result is view.return_value


@pytest.mark.parametrize(
    ("required_role", "actor_role"),
    [
        (Role.HOMEOWNER, None),
        (Role.INSTALLER, None),
        (Role.HOMEOWNER, Role.INSTALLER),
        (Role.INSTALLER, Role.HOMEOWNER),
    ],
)
def test_role_route_denies_access_without_matching_actor(required_role, actor_role):
    # Arrange
    route, request, view = make_role_route(required_role, actor_role)

    # Act and Assert
    with pytest.raises(PermissionDenied):
        route.callback(request)
    view.assert_not_called()
