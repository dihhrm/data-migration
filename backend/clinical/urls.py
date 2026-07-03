from rest_framework.routers import DefaultRouter

from clinical.views import ObservationViewSet, PatientViewSet

router = DefaultRouter()
router.register("patients", PatientViewSet)
router.register("observations", ObservationViewSet)

urlpatterns = router.urls
