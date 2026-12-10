from django.urls import include, path

from infrastructure.views.health import health

urlpatterns = [
    path("api/public/v1/health", health, name="health"),
    path("api/", include("users.urls")),
    path("api/", include("marketplace.urls")),
]
