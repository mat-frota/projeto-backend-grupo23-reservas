from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ReservaViewSet, ResumoReservasAPIView

router = DefaultRouter()
router.register(r"reservas", ReservaViewSet, basename="reserva")

urlpatterns = [
    path("reservas/resumo/", ResumoReservasAPIView.as_view(), name="reserva-resumo"),
    path("", include(router.urls)),
]
