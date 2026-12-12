from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ClienteViewSet,
    GarcomViewSet,
    MesaViewSet,
    ReservaViewSet,
    ResumoReservasAPIView,
)

router = DefaultRouter()
router.register(r"mesas", MesaViewSet, basename="mesa")
router.register(r"clientes", ClienteViewSet, basename="cliente")
router.register(r"garcons", GarcomViewSet, basename="garcom")
router.register(r"reservas", ReservaViewSet, basename="reserva")

urlpatterns = [
    path("reservas/resumo/", ResumoReservasAPIView.as_view(), name="reserva-resumo"),
    path("", include(router.urls)),
]
