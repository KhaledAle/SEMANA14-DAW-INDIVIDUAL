from django.db import DatabaseError, connections
from django.http import JsonResponse
from django.views.decorators.http import require_GET


@require_GET
def health_check(request):
    try:
        with connections["default"].cursor() as cursor:
            cursor.execute("SELECT 1;")
            cursor.fetchone()
    except DatabaseError:
        return JsonResponse(
            {
                "status": "unhealthy",
                "service": "product_service",
                "database": "error",
            },
            status=503,
        )

    return JsonResponse(
        {
            "status": "healthy",
            "service": "product_service",
            "database": "ok",
        }
    )
