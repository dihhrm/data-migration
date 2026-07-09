import pytest

from clinical.models import Observation, Patient


@pytest.mark.django_db
def test_patient_can_be_created():
    patient = Patient.objects.create(
        external_id="123",
        identifier="4124124",
        first_name="Carlos",
        surname="Ramirez",
        gender="male",
        phone="123456",
    )
    assert patient.id is not None
    assert patient.external_id == "123"


@pytest.mark.django_db
def test_observation_can_be_created():
    patient = Patient.objects.create(
        external_id="123",
        identifier="4124124",
        first_name="Carlos",
        surname="Ramirez",
        gender="male",
        phone="123456",
    )
    observation = Observation.objects.create(
        external_id="14125",
        status="final",
        patient=patient,
    )
    assert observation.id is not None
    assert observation.patient == patient


@pytest.mark.django_db
def test_observation_requires_patient_relation():
    from django.db.utils import IntegrityError

    with pytest.raises(IntegrityError):
        Observation.objects.create(external_id="14125", status="final")
