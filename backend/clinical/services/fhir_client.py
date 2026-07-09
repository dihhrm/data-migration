"""Client for the legacy FHIR R4 API — scaffold only, see Plan.md."""

import requests
from requests.exceptions import RequestException
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type


class FHIRClient:
    """Fetches Patient/Observation resources from the legacy FHIR API."""

    # It can be extracted to config, but for time purpose I keep it simple. #TODO

    BASE_URL = "https://hapi.fhir.org/baseR4"

    def __init__(self, base_url: str | None = None):
        self.base_url = base_url or self.BASE_URL

    def get_patients(self, **params):
        return self._fetch("GET", "Patient", params=params or None)

    def get_observations(self, params=None):
        return self._fetch("GET", "Observation", params=params)

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def _fetch(
        self,
        action: str,
        endpoint: str,
        params: dict | None = None,
    ):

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
