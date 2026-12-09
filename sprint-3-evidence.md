# Sprint 3 evidence

[Back to the submission guide](Task1FinalSubmission.md)

## Project management

The Trello board captures completed work across all three sprints, with team member initials on individual cards. The **Sprint 3 Completed Tasks** column includes the single-pool workflows, Camunda implementation, model consistency checks and preparation for Task 2 integration. See the [submission guide](Task1FinalSubmission.md#individual-contribution-evidence) for examples from the Git history.

![Trello board showing Sprint 1, Sprint 2 and Sprint 3 cards and team member initials](docs/evidence/sprint-3/trello-sprint-board.png)

## Camunda workflow runs

The Camunda Operate screenshots show completed process instances from 8 December 2026. The highlighted paths show which user tasks, service tasks and branches each run followed.

### F1 — Product submission, validation and publication

**Standard publication.** The listing passes validation and is published without an organic certification check.

![Completed F1 instance following the no-organic-claim branch to publication](docs/evidence/sprint-3/f1-standard-publication.png)

**Organic certification.** The workflow checks the organic certificate before publication.

![Completed F1 instance following the organic certificate verification branch](docs/evidence/sprint-3/f1-organic-verification.png)

**Listing correction.** The producer corrects invalid listing details and resubmits before publication.

![Completed F1 instance following the listing correction loop and publishing](docs/evidence/sprint-3/f1-listing-correction.png)

**Organic listing correction.** The run follows the organic verification and producer correction paths before reaching publication.

![Completed F1 instance highlighting the organic verification and correction paths](docs/evidence/sprint-3/f1-organic-correction.png)

**Certification service outage.** Verification goes pending, retries after a timer and then proceeds to publication.

![Completed F1 instance showing pending verification, the retry timer and publication](docs/evidence/sprint-3/f1-certification-outage-retry.png)

### F2 — Stock and seasonal availability management

**Stock and seasonal update.** The producer selects a published product, submits changes, and the workflow validates and saves them.

![Completed F2 instance showing product selection, validation and update](docs/evidence/sprint-3/f2-stock-update.png)

**Stock and seasonal correction.** An invalid update is routed back to the producer. The corrected values pass validation and the update completes.

![Completed F2 instance showing the correction loop followed by a successful update](docs/evidence/sprint-3/f2-stock-correction.png)

The [submission guide](Task1FinalSubmission.md#run-and-demonstrate) records the separate smoke test that checked the saved values in PostgreSQL.
