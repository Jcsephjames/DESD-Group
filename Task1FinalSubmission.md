# DESD Sprint 3 submission

**Assessment Task 1 · Use Case 1 · Producer Product Listing and Inventory Management**

**Group:** Faris Drury, Billy Manzi, Joseph Moore and Leyla Ahmed

[Assessment brief](docs/assessment/UFCFTR-30-3%20-First%20Sit%20-%20Task%201%281%29.pdf) · [Sprint 3 evidence — Camunda runs and Trello board](sprint-3-evidence.md)

## What we built

The Task 1 demo runs in six containers managed by [Docker Compose](docker-compose.yml).

- **`camunda`** runs the Camunda 8 workflow engine, Tasklist and Operate.
- **`elasticsearch`** provides Camunda's secondary storage for workflow and task data.
- **`database`** runs PostgreSQL and stores producers, published listings, stock and seasonal dates.
- **`workers`** runs the Python job workers for F1 and F2.
- **`certification`** provides the mock organic certificate verification service.
- **`camunda-deploy`** is a one-off container that waits for Camunda to become healthy, then deploys the F1 and F2 BPMN files and the Camunda Forms together.

- **F1 — Product submission, validation and publication.** A producer enters a new listing in Camunda Tasklist. Python workers validate the details and use the mock certification service when the producer makes an organic claim. Invalid details or failed certification return to the producer for correction. An unavailable certification service leaves verification pending and triggers a retry. Successful submissions are published to PostgreSQL and acknowledged in Tasklist.
- **F2 — Stock and seasonal availability management.** A producer selects a published listing and edits its prefilled details, including the name, description, category, farm origin, price, stock quantity, availability dates, harvest and best-before dates, allergens, organic claim and certificate ID. Workers validate the edits and check any new or changed organic certificate. Invalid updates go back to the producer for correction, and valid updates are saved to the existing listing in PostgreSQL. The marketplace database view includes published listings during their season and flags zero-stock listings as unavailable for orders.

Both executable processes run on self-hosted Camunda 8. Camunda Forms collect producer input, process variables carry it through gateways and service tasks, and the Python workers use the Camunda REST API and PostgreSQL. F2 can update the same published listing created by F1. The Task 1 demo uses a manually entered producer ID. Integrating authenticated producer accounts and a customer-facing marketplace is Task 2 work.

## Artefacts

- **Analysis and backlog:** [Business and stakeholder analysis](docs/analysis/Business-Stakeholder.md), [wider marketplace process analysis](docs/analysis/SBPAnalysis.md), and [functional requirements, priorities and acceptance criteria](docs/analysis/FunctionalRequirements.md).
- **Project management:** [Trello board evidence](sprint-3-evidence.md#project-management) shows completed work across the three sprints.
- **i* models:** [Strategic Dependency](docs/models/I%20Star%20Models/sd-diagram.png) and [Strategic Rationale](docs/models/I%20Star%20Models/SR%20model.png).
- **BPMN:** [Strategic and operational diagrams, including earlier versions](#bpmn-models).
- **Implementation:** [Camunda Forms](src/camunda/form_files/), [F1 workers](src/workers/f1/), [F2 workers](src/workers/f2/), [worker runner](src/workers/runner.py), [mock certification service](src/certification/) and [database schema](src/database/init/schema.sql).
- **Legal, ethical, social and professional evaluation:** [Sprint 3 evaluation](docs/LegalEthicalSocialProfissional.docx), covering allergen information, personal data, organic claims, accessibility for producers and reliable inventory updates.

### BPMN models

- **Strategic BPMN** — [Diagram image](docs/models/BPMN%20Graphs/New%20Strategic%20BPMN.png) · [BPMN source](src/camunda/bpmn_files/New%20Strategic%20BPMN.bpmn)
- **F1 — Product submission, validation and publication** — [Current single-pool diagram](docs/models/BPMN%20Graphs/Product%20Submission%2C%20Validation%20and%20Publication%20%28f1%29.png) · [Earlier diagram](docs/models/BPMN%20Graphs/Old%20Product%20Submission%2C%20Validation%20and%20Publication%20%28f1%29.png) · [Executable BPMN](src/camunda/bpmn_files/New%20Product%20Submission%2C%20Validation%20and%20Publication%20%28f1%29%20%281%29.bpmn)
- **F2 — Stock and seasonal availability management** — [Current single-pool diagram](docs/models/BPMN%20Graphs/Product%20and%20Seasonal%20Availability%20Managment%20%28f2%29%20Single%20Pool.png) · [Earlier diagram](docs/models/BPMN%20Graphs/Old%20Product%20and%20Seasonal%20Availability%20Management%20%28f2%29.png) · [Executable BPMN](src/camunda/bpmn_files/Product%20and%20Seasonal%20Availability%20Management%20%28f2%29%20single%20pool.bpmn)

The earlier diagrams show how F1 and F2 were modelled before the single-pool revisions used for Sprint 3.

The [Camunda Web Modeler project](https://hub.camunda.io/workspaces/cf51ce12-8aa8-4d77-a2a5-a9155fec7edc/projects/ee5a4b87-ca22-455f-8557-5e4d4c802c56) is where the group modelled the BPMN workflows.

## Run and demonstrate

Start with the [repository setup](README.md#build--run) and the [Camunda walkthrough](src/camunda/README.md#run-f1). A fresh PostgreSQL volume starts with an empty schema. [Create a demo producer](src/database/README.md#demo-producer-for-f1), publish a listing through F1, then use the same producer ID to select that listing in F2. To demonstrate the correction path, submit an availability end date before the start date, then correct it and verify the saved stock and dates. The [certification walkthrough](src/certification/README.md) covers simulating an outage and observing the retry.

Run the [regression tests](tests/) with `python -m unittest discover -s tests -v` after installing `requirements.txt`. All 13 tests passed. A local Camunda REST API smoke test also confirmed F1 publication and F2 correction and resubmission, with the final values checked in PostgreSQL.

## Individual contribution evidence

See [GitHub Contributors](https://github.com/Jcsephjames/DESD-Group/graphs/contributors) for the repository's contributor activity.

The examples below come from the [commit history](https://github.com/Jcsephjames/DESD-Group/commits/main/).

- **Faris Drury** — [i* Strategic Rationale model](https://github.com/Jcsephjames/DESD-Group/commit/3b3cf40) and [F2 stock submission worker](https://github.com/Jcsephjames/DESD-Group/commit/a246b06).
- **Billy Manzi** — [i* Strategic Dependency model](https://github.com/Jcsephjames/DESD-Group/commit/c04d01f) and [correction worker](https://github.com/Jcsephjames/DESD-Group/commit/fcc0474).
- **Joseph Moore** — [F1 workflow refinements](https://github.com/Jcsephjames/DESD-Group/commit/9fdd9b1) and [self-hosted F2 integration](https://github.com/Jcsephjames/DESD-Group/commit/656e89d).
- **Leyla Ahmed** — [F2 single-pool BPMN](https://github.com/Jcsephjames/DESD-Group/commit/063781d) and [F2 product details and validation workers](https://github.com/Jcsephjames/DESD-Group/commit/9dc059e).

## Use of generative AI

We used generative AI to help draft parts of the automated tests, the Camunda Docker Compose setup and the PostgreSQL schema. We guided the changes, reviewed the output and tested the changes before pushing them to `main`.
