from unittest.mock import patch, Mock
from clinical.services.fhir_client import FHIRClient


BASE_URL = "https://mock.test-url"


@patch("clinical.services.fhir_client.requests.get")
def test_get_patients_with_correct_response_shape(mock_get):
    fake_bundle = {
        "resourceType": "Bundle",
        "entry": [{"resource": {"id": "123", "resourceType": "Patient"}}],
    }
    mock_response = Mock()
    mock_response.json.return_value = fake_bundle
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = FHIRClient(base_url=BASE_URL)
    result = client.get_patients()

    assert result == fake_bundle
    mock_get.assert_called_once()


@patch("clinical.services.fhir_client.requests.get")
def test_get_observations_from_patient_with_correct_response_shape(mock_get):
    fake_bundle = {
        "resourceType": "Bundle",
        "entry": [{"resource": {"id": "123123", "resourceType": "Observation"}}],
    }
    mock_response = Mock()
    mock_response.json.return_value = fake_bundle
    mock_response.raise_for_status.return_value = None
    mock_get.return_value = mock_response

    client = FHIRClient(base_url=BASE_URL)
    client.get_observations(params={"subject": "Patient/123"})

    called_kwargs = mock_get.call_args.kwargs
    assert called_kwargs["params"] == {"subject": "Patient/123"}
