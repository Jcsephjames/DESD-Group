# DESD Group

**Group members**

- Faris Drury
- Billy Manzi
- Joseph Moore
- Leyla Ahmed

**Task 1 use case** — Producer Product Listing and Inventory Management

[Sprint 3 submission guide](submission.md)

## Requirements

- Docker with Compose v2, such as Docker Desktop, running locally. The workflow stack uses host ports `8088`, `26500` and `5432`.
- Compose provides Camunda, Elasticsearch, PostgreSQL, the mock certification service and the Python 3.13 workers. The worker image installs `psycopg[binary]==3.3.6`, the project's only direct third-party Python dependency, from [the worker requirements file](src/workers/requirements.txt). The root [requirements.txt](requirements.txt) points to the same file for local development.
- For the standalone learning simulation, use Python 3. It uses only the standard library. Running the Docker demo requires no host Python or database installation.

## Build & Run

From the repository root, build and start the workflow stack. Compose deploys the BPMN processes and forms once Camunda is healthy.

```sh
docker compose up -d --build camunda-deploy workers
```

Open [Camunda Tasklist](http://localhost:8088/tasklist) and sign in with `demo` / `demo`. On a fresh database, [create a demo producer](src/database/README.md#demo-producer-for-f1) before starting F1. Use the same producer ID in F2 after publishing a product. See the [Camunda walkthrough](src/camunda/README.md#run-f1) for both workflows.

To run the standalone simulation, use `python3 simulation.py`. To stop the Docker stack, use `docker compose down`.

## Project Layout

- [`src/camunda/`](src/camunda/) — BPMN processes, forms and deployment configuration.
- [`src/workers/`](src/workers/) — Python workers that handle automated Camunda tasks.
- [`src/certification/`](src/certification/) — Mock organic certificate verification service.
- [`src/database/`](src/database/) — PostgreSQL schema and setup instructions.
- [`docs/analysis/`](docs/analysis/) — Business and stakeholder analysis, functional requirements and backlog.
- [Sprint 3 evidence](sprint-3-evidence.md#project-management) — Trello planning and completed work.
- [`docs/assessment/`](docs/assessment/) — Assessment brief, case study and use cases.
- [`docs/models/`](docs/models/) — Exported i* models and BPMN diagrams.
- [`tests/`](tests/) — F1 and F2 regression tests.
