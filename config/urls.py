from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse
from django.db import connection
from django.views.decorators.http import require_GET


@require_GET
def health_check(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")

        return JsonResponse({
            "status": "ok",
            "database": "connected"
        })

    except Exception:
        return JsonResponse(
            {
                "status": "unhealthy",
                "database": "unavailable"
            },
            status=503
        )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("warehouse.urls")),
    path("health/", health_check, name="health-check"),
]