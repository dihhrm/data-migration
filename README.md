# Clinical Migration Scaffold

Decoupled client/server scaffold: a Django REST Framework API (`backend/`, SQLite) and a Vue 3 app (`frontend/`, plain CSS/BEM, no UI framework, no store, `fetch` for API calls). See `Plan.md` for the underlying migration design.

## Setup

All commands run from the repository root via the `Makefile`:

| Command               | Description                                                                                                                         |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `make run`            | Installs `uv` (if missing), creates/activates the backend venv, installs dependencies, and runs both the Django and Vue dev servers |
| `make makemigrations` | Creates Django migrations for the `clinical` app                                                                                    |
| `make migrate`        | Applies Django migrations to the SQLite database                                                                                    |
| `make api`            | Opens the REST Framework API docs (Swagger UI) in your browser                                                                      |

Prerequisites: Python 3.11+, Node.js 18+, `curl`.

**macOS / Linux**: the commands above work as-is — `make run` installs [`uv`](https://astral.sh/uv) automatically via the official install script if it isn't already on your `PATH`.

**Not on macOS or Linux (e.g. Windows)**: the Makefile relies on a POSIX shell (`uv venv`, `. .venv/bin/activate`, `open`/`xdg-open`) and won't run under `cmd`/PowerShell directly. Run it under WSL or Git Bash, or mirror the steps manually: install `uv`, run `uv venv .venv` and activate it inside `backend/`, `uv pip install -r requirements.txt`, `python manage.py runserver`, and separately `npm install && npm run dev` inside `frontend/`.

## AI-Notes

I chose to persist every prompt submitted to the AI throughout the development process. The complete prompt history is available in the `.chat-history/log.md` file.

## What I'd do next?

Due to the 3-hour time limit, I prioritized the understanding, setting up the project structure, scaffolding, prompts sctructure.

If I had more time, What I'd do next will be:

1. Implement fetching workflow from FHIR API.
   [x] Retrieve patients from the FHIR API.
   [x] Retrieve observations for each patient.
   [x] Handle retries using tenacity and handling errors.
   [x] Implement the layer (serializer/normalization) for mapping the data from legacy to our new shape correctly after get the response data.
   [x] Use DTOs for help structing the Data correctly.
2. Functions to update and create patients
   [x] Create the logic to create or update patients.
   [x] Create observations linked to their corresponding patients.
   [x] Use idempotency based on the external identifiers to avoid duplicate resources.
   [x] Store them in a method using transaction.atomic as described at Plan.md insider create_or_update method
   [x] Store processed data in JSON log file using a hook after save the records, and dealing with fails.
     [x] Add integration tests using mocked HTTP.
     [x] Add unit tests to validate the data stored.
3. API
   - Create the API to frontend app get our migrated data using simple (No-auth) fetch data.
   - Fetch the data from the backend in the frontend using the fetch for simplicity, handling errors in the response object.
   - Create the <ul> list to show the patients with their associated observations.

