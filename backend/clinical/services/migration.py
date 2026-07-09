from clinical.services.fhir_client import FHIRClient
from clinical.utils.logger import Logger
from clinical.utils.normalizers import normalize_observation, normalize_patient
from clinical.models import Observation, Patient
from django.db import transaction


def run_migration(apiClient=None):
    apiClient = apiClient or FHIRClient()
    print("Starting migration..")
    log = Logger()

    res = apiClient.get_patients()
    print("Fetching data from FHIR..")

    # Get the entries for patient
    patients_entries = [entry["resource"] for entry in res.get("entry", [])]

    for patient in patients_entries:
        try:
            patient_dto = normalize_patient(patient)
        except Exception as e:
            print(f"ERROR in normalize patient: {patient.get('id')} | error {e}")
            log.log_patient_failure(patient.get("id"))
            continue

        print(f"Processing creating/updating Patient: {patient_dto.external_id}")
        observations_migrated = 0

        try:
            with transaction.atomic():
                patient, _ = Patient.objects.update_or_create(
                    external_id=patient_dto.external_id,
                    defaults=patient_dto.__dict__,
                )

                print(f"Fetching observations from patient: {patient_dto.external_id}")
                observations_entries = apiClient.get_observations(
                    params={"subject": f"Patient/{patient_dto.external_id}"}
                )
                for observation in observations_entries.get("entry", []):
                    try:
                        observation_dto = normalize_observation(
                            observation, patient_dto
                        )

                        print(
                            f"Processing creating/updating Observation: {observation_dto.external_id} for Patient: {patient_dto.external_id}"
                        )
                        Observation.objects.update_or_create(
                            external_id=observation_dto.external_id,
                            defaults={**observation_dto.__dict__, "patient": patient},
                        )
                        observations_migrated += 1
                    except Exception as e:
                        print(
                            f"Error on saving observation: {observation.get('external_id')} | error: {e}"
                        )
            log.log_patient_success(
                patient_dto.external_id, observations_migrated=observations_migrated
            )
        except Exception as e:
            print(f"Error while saving patient: {patient_dto.external_id} | error: {e}")
            log.log_patient_failure(patient_dto.external_id)

    log_path = log.write_log()
    print(f"Migration concluded. Logs written to: {log_path}")
    return log_path
