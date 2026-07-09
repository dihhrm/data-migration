# Clinical Migration Scaffold

Decoupled client/server scaffold: a Django REST Framework API (`backend/`, SQLite) and a Vue 3 app (`frontend/`, plain CSS/BEM, no UI framework, no store, `fetch` for API calls). See `Plan.md` for the underlying migration design.

## How it works

1. `FHIRClient` fetches `Patient`/`Observation` resources from the public HAPI FHIR R4 sandbox (`https://hapi.fhir.org/baseR4`), with retry/backoff via `tenacity`.
2. `normalizers.py` maps each raw FHIR resource into a `PatientDTO`/`ObservationDTO`, flattening the FHIR-specific shape into the internal schema.
3. `run_migration()` persists patients and observations idempotently (`update_or_create` by `external_id`), wrapped in a `transaction.atomic()` per patient, and writes a run summary to `backend/logs/migration_logs.json`.
4. The Django REST Framework API exposes the migrated data read/write at `/api/patients/` and `/api/observations/`.
5. The Vue frontend lists migrated patients and observations.

## Setup

All commands run from the repository root via the `Makefile`:

| Command                 | Description                                                                                                                         |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------ |
| `make run`               | Installs `uv` (if missing), creates/activates the backend venv, installs dependencies, and runs both the Django and Vue dev servers |
| `make makemigrations`    | Creates Django migrations for the `clinical` app                                                                                     |
| `make migrate`           | Applies Django migrations to the SQLite database                                                                                     |
| `make process-migration` | Runs the FHIR → internal schema migration (fetches Patient/Observation from the sandbox and persists them locally)                  |
| `make run-tests`         | Runs the backend test suite (`pytest`, unit + integration)                                                                           |
| `make api`               | Opens the REST Framework API docs (Swagger UI) in your browser                                                                       |

Once both dev servers are running (`make run`):
- Backend: `http://localhost:8000` (API docs at `http://localhost:8000/api/docs/`)
- Frontend: `http://localhost:5173`

Typical first run: `make run` (in one terminal, leave it running) → `make migrate` → `make process-migration` (in another terminal) → open `http://localhost:5173`.

Prerequisites: Python 3.11+, Node.js 18+, `curl`.

**macOS / Linux**: the commands above work as-is — `make run` installs [`uv`](https://astral.sh/uv) automatically via the official install script if it isn't already on your `PATH`.

**Not on macOS or Linux (e.g. Windows)**: the Makefile relies on a POSIX shell (`uv venv`, `. .venv/bin/activate`, `open`/`xdg-open`) and won't run under `cmd`/PowerShell directly. Run it under WSL or Git Bash, or mirror the steps manually: install `uv`, run `uv venv .venv` and activate it inside `backend/`, `uv pip install -r requirements.txt`, `python manage.py runserver`, and separately `npm install && npm run dev` inside `frontend/`.

## AI-Notes

I chose to persist every prompt submitted to the AI throughout the development process. The complete prompt history is available in the `.chat-history/log.md` file.

## What I'd do next?

Due to the 3-hour time limit, I prioritized the understanding, setting up the project structure, scaffolding, prompts sctructure.

### Known Limitations

Given the 3-hour scope, a few conscious simplifications were made and also in conformation with the Plan.md scope:

- **FHIR pagination not implemented**: `FHIRClient.get_patients()`/`get_observations()` fetch a single page per call. The HAPI sandbox paginates results via `Bundle.link[relation=next]`, so the current migration only processes the first page of each resource type, not the full ~50k dataset. Following `next` links in a loop is the immediate next step.
- **No post-migration reconciliation**: the JSON log file (`backend/logs/migration_logs.json`) records counts as instrumentation, but nothing currently compares the migrated count against the source (`GET /Patient?_summary=count`) or spot-checks field values.
- **UI has an minimal style implementation.**
- **Internal REST API has no pagination**: for demo purpose I do not implemented pagination on internal api, but `/api/patients/` returning all ~50k rows unpaginated would not scale to the real target volume.

If I had more time, What I'd do next will be:

1. **FHIR fetch robustness**
   - [ ] Follow `Bundle.link[relation=next]` to paginate through all Patient/Observation pages instead of fetching only the first page.
   - [ ] Add more unit tests.
2. **Data integrity**
   - [ ] Add a post-migration reconciliation step: compare migrated counts against source counts, spot-check a sample of records with migrated patients.
3. **Frontend**
   - [ ] Add pagination so as the API grows to real migration scale the frontend can handle it.
4. **Internal API**
   - [ ] Add pagination to `/api/patients/` and `/api/observations/` for real-scale data.

