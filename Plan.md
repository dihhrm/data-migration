# Migration Plan: Legacy Clinical System → Internal System

## 1. Problem

Migrate ~50,000 patient records and their associated observations from a legacy clinical system into a new internal system. The legacy system exposes its data only through a FHIR R4 API (`Patient` and `Observation` resources). The target is an internal system with a simplified data shape (Django backend, SQLite, Vue frontend, per the raw plan) that only needs the fields relevant to the new application — not the full FHIR resource surface.

## 2. Technical Analysis and Architecture

> This section reproduces the content of `raw-plan.excalidraw` as written, unedited except for formatting into Markdown.

### 2.1 Requirements Analysis and Trade-offs

**1. As a starting point, in a real-world scenario I would first ask the following:**

- Do we have direct access to the original database containing the data to be migrated?
  - If so, would it make sense to use an external migration service instead?
  - For example, if we were using AWS, we could leverage services such as AWS DataSync or AWS Lambda functions to perform the migration.

**2. Analysis Based on the Challenge Description**

Given only the information provided in the exercise, I considered the following trade-offs:

- Is migration time a critical production requirement?
  - If yes, I would consider one of the approaches mentioned above or a batch-processing strategy.
  - Otherwise, a straightforward asynchronous API synchronization would be sufficient.
- Does the legacy API expose an endpoint that returns all records to be migrated?
  - If so, an ETL approach could be considered: export the records as a CSV through the endpoint, process them in the backend, and persist them to the database.
- Are there any API rate limits or throttling constraints?
  - If not, a simple streaming approach that fetches data directly from the API would be the simplest and fastest solution to implement while avoiding over-engineering.
- Will the new system use the same data shape as the legacy system?
  - Since the exercise requests only a simplified representation of the legacy models, I chose to keep only the fields required for the migration.
- Should we avoid writing intermediate data during the migration (database-to-database only)? Is ETL acceptable?
  - Considering the security concerns highlighted in the exercise, avoiding ETL would be a natural choice. Even temporary storage of sensitive data on disk introduces additional security and operational concerns, such as ensuring those files are securely deleted after the migration.

**3. Chosen Approach**

To meet the exercise objectives while avoiding over-engineering, I chose the simplest implementation. Although it requires a larger number of API requests, it is straightforward, maintainable, and efficient enough for the proposed scenario.

- Process each record from the Patient GET endpoint.
- For every patient, fetch the associated Observation records.

This approach also requires safeguards against creating duplicate records for data that has already been migrated. I chose an idempotent approach.

```python
# Eg.
def process_data(apps, schema_editor):
    Patient = apps.get_model("myapp", "Patient")
    Patient.objects.update_or_create(
        name="Default Variant",
        defaults={"external_id": "id"}
    )
```

**4. Rollback and Failure Handling**

For rollback and fault tolerance during the migration:

- I would use `transaction.atomic()` when writing to the database to ensure that both records are persisted within the same transaction, preventing partial writes and automatically rolling back if a database error occurs.
- In case of API connectivity issues, I would implement retries using a library such as `tenacity` to make the migration more resilient.

```python
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(multiplier=1, min=2, max=10), stop=stop_after_attempt(5))
def fetch_data():
    print("Fetching from api")
    raise ConnectionError("Server is busy")

fetch_data()
```

**5. Data Modeling**

To model my entities, I analyzed the structure returned by the legacy `Patient` and `Observation` resources and created simplified models containing only the fields necessary for the migration.

Full legacy FHIR shapes considered:

```ts
interface Patient {
  resourceType: "Patient";
  id?: string;
  meta?: { versionId?: string; lastUpdated?: string };
  identifier?: Identifier[];
  active?: boolean;
  name?: HumanName[];
  telecom?: ContactPoint[];
  gender?: "male" | "female" | "other" | "unknown";
  birthDate?: string;
  deceasedBoolean?: boolean;
  deceasedDateTime?: string;
  address?: Address[];
  maritalStatus?: CodeableConcept;
  multipleBirthBoolean?: boolean;
  multipleBirthInteger?: number;
  photo?: Attachment[];
  contact?: PatientContact[];
  communication?: PatientCommunication[];
  generalPractitioner?: Reference[];
  managingOrganization?: Reference[];
  link?: PatientLink[];
}
```

```ts
interface Observation {
  resourceType: "Observation";
  id?: string;
  meta?: { versionId?: string; lastUpdated?: string };
  identifier?: Identifier[];
  status:
    | "registered"
    | "preliminary"
    | "final"
    | "amended"
    | "corrected"
    | "cancelled"
    | "entered-in-error"
    | "unknown";
  category?: CodeableConcept[];
  code: CodeableConcept;
  subject?: Reference;
  encounter?: Reference;
  effectiveDateTime?: string;
  effectivePeriod?: Period;
  issued?: string;
  performer?: Reference[];
  valueQuantity?: Quantity;
  valueCodeableConcept?: CodeableConcept;
  valueString?: string;
  valueBoolean?: boolean;
  valueInteger?: number;
  valueRange?: Range;
  valueRatio?: Ratio;
  valueTime?: string;
  valueDateTime?: string;
  valuePeriod?: Period;
  interpretation?: CodeableConcept[];
  note?: Annotation[];
  bodySite?: CodeableConcept;
  method?: CodeableConcept;
  specimen?: Reference;
  device?: Reference;
  referenceRange?: ObservationReferenceRange[];
  component?: ObservationComponent[];
}
```

Since the objective is to create a simplified data model, I assumed that relationships with additional tables may exist in the real system but are outside the scope of this exercise. Therefore, I decided to keep the data model minimal and focused only on the entities required for the migration.

Simplified internal models:

```ts
interface Patient {
  id: number
  external_id: string
  identifier:
  first_name:
  surname:
  gender
  birth_date
  phone:
  address
}
```

```ts
interface Observation {
    id
    external_id:
    status
    category
    patient_id: Patient   // Relation 1-n
    date_time:
    updated_at:
    interpretation
    note
}
```

**6. Observability**

To improve observability, I would ensure that every successfully migrated record is also written to a temporary JSON log file on disk.

The goal is not to produce a large or permanent log, but rather to provide a lightweight audit trail during the migration process. This allows for validating the number of migrated records against the source API and simplifies troubleshooting if any issues arise.

```json
{
  "migration_id": "",
  "started_at": "",
  "finished_at": "",
  "duration_seconds": 742,
  "patients_processed": 10234,
  "patients_succeeded": 10218,
  "patients_failed": 16,
  "observations_migrated": 53481,
  "retries": 42,
  "last_patient_id": 41
}
```

### 2.2 Diagram Summary

- **Migration Legacy Data**: migrate ~50,000 records **from** the **Legacy FHIR API** (data shape: `Patient`, `Observation`) **to** the **Internal System** (Django Backend + SQLite + Vue Front).

## 3. Technical Refinement

The raw plan already lands on the right shape: streaming per-patient fetch, `update_or_create` for idempotency, `transaction.atomic()` per patient+observations, `tenacity` retries, and a minimal internal schema. It correctly avoids ETL/CSV export as the default path given the stated security concerns, and correctly flags batch/export as a fallback only if rate limits demand it. That's the right call — don't build a batch pipeline for a problem that streaming solves at this volume (~50k patients is not large). A few gaps against the five acceptance criteria:

- **Reliability / API limits (partially addressed):** Retries are covered, but there's no pagination handling (FHIR search results are paged via `Bundle.link.next`) and no rate-limit backoff distinct from connection-error retry (a `429`/`Retry-After` should be honored explicitly, not just treated as a generic exception). Also missing: making the _observation_ fetch failure not silently drop a patient — if `Observation` fetch fails after `Patient` is committed, the patient row exists without its observations and nothing flags it. Fix: track per-patient status (`succeeded` / `partial` / `failed`) in the run log rather than binary success/fail.

- **Data mapping (sound):** Flattening FHIR's polymorphic `value[x]`/`effective[x]` fields and resolving `subject`/`code` references into a flat `patient_id` FK is the correct simplification. One gap: the plan doesn't say what happens to non-primitive `value[x]` variants (e.g., `valueQuantity` vs `valueCodeableConcept`) — the internal model needs a `value` + `value_type` pair (or a `value_display` string) rather than assuming one shape, or numeric observations will be lossy.

- **Validation (underspecified):** The JSON audit log is a good instrumentation habit but is not itself a validation step — it's a count you _could_ check, not a check that runs. Add an explicit post-migration reconciliation: compare `patients_processed` against a `GET /Patient?_summary=count` (or equivalent) from the source, and spot-check a sample of migrated `Observation` field values against the source resource, not just counts.

- **Safety/PHI (correctly reasoned, needs one more step):** The reasoning to avoid ETL/disk intermediates for PHI is right. But the plan proposes writing a "temporary JSON log file" per record for observability — if that log includes any patient-identifying fields (name, DOB, address), it reintroduces the exact risk the plan avoided by skipping CSV/ETL. Fix: log only non-PHI identifiers (`external_id`, internal `id`, timestamps, counts) in the audit trail, never names/DOB/contact fields, and ensure the log file itself is deleted or access-controlled after the run — the plan doesn't currently say this file is cleaned up (contrast with the "securely deleted" note given for the CSV alternative, which should apply equally here).

- **Rollback (sound, minor gap):** Atomic transaction per patient+observations is correct and idempotent `update_or_create` means a full re-run is a safe rollback/retry strategy — no need for a separate rollback mechanism. One addition: since each patient is committed independently, a failure mid-migration leaves the target system in a valid partial state (already-migrated patients are correct), so "rollback" in the traditional sense isn't needed — re-running the job to pick up remaining patients is the recovery path. Worth stating explicitly so it isn't confused with an all-or-nothing migration.

**Net:** the architecture is appropriately simple and doesn't need a redesign — add pagination/`Retry-After` handling, a `value`/`value_type` pair on Observation, an explicit count+sample reconciliation step, and PHI-scrubbing on the audit log, and the plan meets all five criteria without added complexity.
