"""Client for the legacy FHIR R4 API — scaffold only, see Plan.md."""

import requests
from requests.exceptions import RequestException


class FHIRClient:
    """Fetches Patient/Observation resources from the legacy FHIR API."""

    # It can be extracted to config, but for time purpose I keep it simple. #TODO

    BASE_URL = "https://hapi.fhir.org/baseR4/"

    def __init__(self, base_url: str):

        self.base_url = base_url or self.BASE_URL

    def get_patients(self):
        return self._fetch("GET", "Patient")

    def get_observations(self, patient_id: str):
        pass

    def _fetch(self, action: str, endpoint: str, params: dict | None = None):

        url = f"{self.base_url}/{endpoint}"

        try:
            response = getattr(requests, action.lower())(
                url,
                params=params,
                timeout=10,
            )

            response.raise_for_status()

            return response.json()
        except RequestException as e:
            raise RuntimeError(f"Failed to fetch '{endpoint}' from API") from e
