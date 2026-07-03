import pytest

from clinical.models import Observation, Patient


@pytest.mark.django_db
def test_patient_can_be_created():
    patient = Patient.objects.create()
    assert patient.pk is not None


@pytest.mark.django_db
def test_observation_can_be_created():
    observation = Observation.objects.create()
    assert observation.pk is not None
